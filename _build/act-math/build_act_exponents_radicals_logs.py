#!/usr/bin/env python3
"""Builds ACT-Math-Exponents-Radicals-and-Logarithms.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_exponents_radicals_logs.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_complex_matrices_vectors.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_exponents_radicals_logs.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - the coordinate-figure renderer draws exponential curves (y = a * b^(x/k)) and logarithm curves (y = log_b x),
    and can leave off the x, y and O labels so that a figure can name its own axes;
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it.
"""
import json, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links

TITLE = 'ACT Math: Exponents, Radicals and Logarithms'
KEY = 'act-exponents-radicals-logs-sheet:rule'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'
FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'          # one formula; \$ inside it is a dollar sign, not the end


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis."""
    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or len(re.findall(r'\\.|[^$\\]', m_.group(1))) > 28:     # long formulas may wrap on a phone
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


# the four lines of the table in Rule 6: exponential form, logarithmic form, and the sentence that reads it
LOG_TABLE = [
    (r'$2^3 = 8$', r'$\log_2 8 = 3$', r'the exponent on $2$ that gives $8$ is $3$'),
    (r'$10^2 = 100$', r'$\log 100 = 2$', r'the exponent on $10$ that gives $100$ is $2$'),
    (r'$5^0 = 1$', r'$\log_5 1 = 0$', r'the exponent on $5$ that gives $1$ is $0$'),
    (r'$4^{-1} = \dfrac{1}{4}$', r'$\log_4 \dfrac{1}{4} = -1$', r'the exponent on $4$ that gives $\dfrac{1}{4}$ is $-1$'),
]

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Exponents, radicals and logarithms come up in three reporting categories of the ACT Math test: '
    r'Number and Quantity, Algebra, and Functions. The test description that ACT publishes names integer and rational exponents, '
    r'radical and exponential relationships, and logarithmic functions. The questions draw on a short list of skills: the exponent '
    r'laws, fractional exponents, simplifying a radical, rewriting an equation with one base, reading a growth or decay model, and '
    r'the meaning of a logarithm. Two less common skills complete the list: the log laws and radical equations. ACT states that '
    r'knowledge of basic formulas is assumed, so the starred rules are worth knowing from memory. '
    r'As you practice, start by identifying the question type. Then decide whether to rewrite the expression by hand or to check '
    r'values with a calculator, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'The exponent laws',
           r'An exponent counts repeated multiplication: $2^5 = 2 \cdot 2 \cdot 2 \cdot 2 \cdot 2$. Each law below comes from '
           r'counting factors, so if you forget one, write out a small case and count. The laws need a shared base or a shared exponent.',
           '<div class="fbox">\n'
           + frow('multiply, same base', r'$a^m \cdot a^n = a^{m + n}$ &nbsp; (add the exponents)')
           + frow('divide, same base', r'$\dfrac{a^m}{a^n} = a^{m - n}$ &nbsp; (subtract the exponents)')
           + frow('power of a power', r'$\left(a^m\right)^n = a^{mn}$ &nbsp; (multiply the exponents)')
           + frow('power of a product', r'$(ab)^n = a^n b^n$, &nbsp; and &nbsp; $\left(\dfrac{a}{b}\right)^n = \dfrac{a^n}{b^n}$')
           + frow('zero exponent', r'$a^0 = 1$ for $a \neq 0$')
           + frow('negative exponent', r'$a^{-n} = \dfrac{1}{a^n}$, &nbsp; and &nbsp; $\dfrac{1}{a^{-n}} = a^n$')
           + frow('scientific notation', r'$a \times 10^n$ with $1 \leq a < 10$: the same laws apply to the powers of $10$')
           + '</div>\n'
           + ex('A', r'$y^8 \cdot y^3 = y^{11}$, and $\dfrac{y^8}{y^3} = y^5$. Multiplying adds the exponents, and dividing subtracts them.')
           + ex('B', r'$\left(4a^5\right)^3 = 4^3 \cdot a^{15} = 64a^{15}$. The power applies to the coefficient as well as the variable.')
           + ex('C', r'$\dfrac{a^{-3}b^2}{a^2b^{-4}} = \dfrac{b^2 \cdot b^4}{a^2 \cdot a^3} = \dfrac{b^6}{a^5}$. Each negative power crosses the fraction bar, and its exponent turns positive.')
           + ex('D', r'$7^0 = 1$, $7^{-2} = \dfrac{1}{49}$, and $\left(\dfrac{2}{3}\right)^{-2} = \left(\dfrac{3}{2}\right)^2 = \dfrac{9}{4}$. A negative exponent on a fraction flips the fraction.')
           + ex('E', r'$\left(3 \times 10^4\right)\left(5 \times 10^{-7}\right)$ $= 15 \times 10^{-3}$ $= 1.5 \times 10^{-2}$. Multiply the front numbers and add the exponents. Then move the decimal point so that the front number is between $1$ and $10$.')
           + note(r'There is no law for a sum: $x^2 + x^3$ does not combine, and $(a + b)^2$ is not $a^2 + b^2$. A negative exponent does not make a value negative: $3^{-2}$ is $\dfrac{1}{9}$, a positive number.'))
    + rule(2, 'Fractional exponents and roots',
           r'A fractional exponent is a power and a root written together. The numerator is the power, and the denominator is the root. '
           r'Rewriting a radical as a fractional exponent lets you use the laws from Rule 1.',
           '<div class="fbox">\n'
           + frow('one over $n$', r'$a^{\frac{1}{n}} = \sqrt[n]{a}$, so $a^{\frac{1}{2}} = \sqrt{a}$ and $a^{\frac{1}{3}} = \sqrt[3]{a}$')
           + frow('$m$ over $n$', r'$a^{\frac{m}{n}} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m$')
           + frow('how to remember it', r'Power over root. In $a^{\frac{m}{n}}$, the top number is the power and the bottom number is the root')
           + frow('negative fraction', r'$a^{-\frac{m}{n}} = \dfrac{1}{a^{m/n}}$')
           + frow('why it works', r'$\left(a^{\frac{1}{2}}\right)^2 = a^1$, so $a^{\frac{1}{2}}$ is the number whose square is $a$')
           + '</div>\n'
           + ex('A', r'$32^{\frac{3}{5}} = \left(\sqrt[5]{32}\right)^3 = 2^3 = 8$. Taking the root first keeps the numbers small.')
           + ex('B', r'$\sqrt[3]{x^7} = x^{\frac{7}{3}}$, and $\sqrt{x^9} = x^{\frac{9}{2}}$.')
           + ex('C', r'$x^{\frac{1}{2}} \cdot x^{\frac{1}{3}} = x^{\frac{1}{2} + \frac{1}{3}} = x^{\frac{5}{6}}$. The bases match, so add the exponents.')
           + ex('D', r'$25^{-\frac{3}{2}} = \dfrac{1}{25^{3/2}} = \dfrac{1}{5^3} = \dfrac{1}{125}$. Handle the negative sign first, then the fraction.')
           + note(r'A calculator can check a value. On a handheld calculator, put the exponent in parentheses: 32^(3/5). Without them, many calculators find $32^3$ first and then divide by $5$.'))
    + rule(3, 'Simplifying radicals',
           r'A square root is in simplest form when the number under the radical sign has no perfect square factor other than $1$. '
           r'To simplify, split off the largest perfect square. Radicals combine the way like terms do: a sum or a difference becomes '
           r'one term only when the radicals have the same number under the sign.',
           '<div class="fbox">\n'
           + frow('product and quotient', r'$\sqrt{ab} = \sqrt{a} \cdot \sqrt{b}$ &nbsp; and &nbsp; $\sqrt{\dfrac{a}{b}} = \dfrac{\sqrt{a}}{\sqrt{b}}$ &nbsp; (for positive $a$ and $b$)')
           + frow('simplify', r'split off the largest perfect square: $\sqrt{72} = \sqrt{36} \cdot \sqrt{2} = 6\sqrt{2}$')
           + frow('add or subtract', r'like radicals only: $3\sqrt{5} + 4\sqrt{5} = 7\sqrt{5}$')
           + frow('multiply', r'$\left(a\sqrt{b}\right)\left(c\sqrt{d}\right) = ac\sqrt{bd}$')
           + frow('rationalize', r'$\dfrac{a}{\sqrt{b}} = \dfrac{a}{\sqrt{b}} \cdot \dfrac{\sqrt{b}}{\sqrt{b}} = \dfrac{a\sqrt{b}}{b}$')
           + frow('perfect squares', r'$4$, $9$, $16$, $25$, $36$, $49$, $64$, $81$, $100$, $121$, $144$')
           + '</div>\n'
           + ex('A', r'$\sqrt{48} = \sqrt{16} \cdot \sqrt{3} = 4\sqrt{3}$.')
           + ex('B', r'$\sqrt{20} + \sqrt{45} = 2\sqrt{5} + 3\sqrt{5}$ $= 5\sqrt{5}$. Simplify each radical first, then combine.')
           + ex('C', r'$\left(2\sqrt{6}\right)\left(5\sqrt{3}\right) = 10\sqrt{18}$ $= 10 \cdot 3\sqrt{2} = 30\sqrt{2}$.')
           + ex('D', r'$\dfrac{6}{\sqrt{3}} = \dfrac{6\sqrt{3}}{3} = 2\sqrt{3}$. Multiplying the top and the bottom by $\sqrt{3}$ clears the radical from the bottom.')
           + ex('E', r'For $x \geq 0$, $\sqrt{18x^5} = \sqrt{9x^4} \cdot \sqrt{2x} = 3x^2\sqrt{2x}$.')
           + ex('F', r'$\sqrt[3]{54} = \sqrt[3]{27} \cdot \sqrt[3]{2} = 3\sqrt[3]{2}$. For a cube root, split off a perfect cube.')
           + note(r'A root does not split over a sum: $\sqrt{9 + 16} = \sqrt{25} = 5$, but $\sqrt{9} + \sqrt{16} = 7$. For a denominator with two terms, such as $5 + \sqrt{2}$, multiply the top and the bottom by its conjugate, $5 - \sqrt{2}$. The product $(5 + \sqrt{2})(5 - \sqrt{2})$ $= 25 - 2 = 23$ has no radical.'))
    + rule(4, 'One base, then compare exponents',
           r'If two powers of the same base are equal, their exponents are equal. When an equation mixes bases such as $4$, $8$ and $2$, '
           r'rewrite every number as a power of one base before you do anything else.',
           '<div class="fbox">\n'
           + frow('the idea', r'if $b^x = b^y$, then $x = y$ &nbsp; (for $b > 0$ and $b \neq 1$)')
           + frow('powers of $2$', r'$4 = 2^2$, &nbsp; $8 = 2^3$, &nbsp; $16 = 2^4$, &nbsp; $32 = 2^5$, &nbsp; $64 = 2^6$')
           + frow('powers of $3$ and $5$', r'$9 = 3^2$, &nbsp; $27 = 3^3$, &nbsp; $81 = 3^4$, &nbsp; $25 = 5^2$, &nbsp; $125 = 5^3$')
           + frow('fractions and roots', r'$\dfrac{1}{8} = 2^{-3}$ &nbsp; and &nbsp; $\sqrt{2} = 2^{\frac{1}{2}}$')
           + frow('a sum in the exponent', r'$b^{x + n} = b^x \cdot b^n$, so $3^{x + 2} = 9 \cdot 3^x$')
           + '</div>\n'
           + ex('A', r'$8^x = 4^6$. Write both sides in base $2$: $2^{3x} = 2^{12}$, so $3x = 12$ and $x = 4$.')
           + ex('B', r'$3^{2x - 1} = \dfrac{1}{27}$. Since $\dfrac{1}{27} = 3^{-3}$, the exponents give $2x - 1 = -3$, so $x = -1$.')
           + ex('C', r'$5^{x + 4} = 25^{x - 1}$. The right side is $5^{2x - 2}$, so $x + 4 = 2x - 2$ and $x = 6$.')
           + ex('D', r'If $2^x = 5$, then $2^{x + 3} = 2^x \cdot 2^3 = 5 \cdot 8 = 40$. You do not need to find $x$.')
           + note(r'When the two sides cannot be written with one base, as in $2^x = 10$, the solution is a logarithm. Rules 6 and 7 cover that case.'))
    + rule(5, 'Exponential growth and decay',
           r'When a quantity is multiplied by the same number each period, it changes exponentially. In the model $y = a \cdot b^t$, '
           r'the number $a$ is the starting value and $b$ is the factor for one period. A factor greater than $1$ means growth, and a '
           r'factor between $0$ and $1$ means decay.',
           '<div class="fbox">\n'
           + frow('the model', r'$y = a \cdot b^t$: &nbsp; $a$ is the value when $t = 0$, and $b$ is the factor for one period')
           + frow('percent growth', r'$y = a(1 + r)^t$, with the rate $r$ as a decimal: growth of $8\%$ has the factor $1.08$')
           + frow('percent decay', r'$y = a(1 - r)^t$: a decrease of $15\%$ has the factor $0.85$')
           + frow('doubling and halving', r'doubling every $k$ periods: $y = a \cdot 2^{t/k}$. A half-life of $h$ periods: $y = a\left(\dfrac{1}{2}\right)^{t/h}$')
           + frow('linear or exponential', r'adding the same amount each period is linear; multiplying by the same factor, or changing by the same percent, is exponential')
           + '</div>\n'
           + figslot('r_graph')
           + note(r'The figure shows $y = 2^x$, a growth curve, and $y = 8\left(\dfrac{1}{2}\right)^x$, a decay curve. Each curve meets the $y$-axis at its starting value, $1$ and $8$. The growth curve rises faster and faster. The decay curve falls toward the $x$-axis without reaching it.')
           + ex('A', r'A town of $18{,}000$ people grows by $2\%$ each year. Its population after $t$ years is $P = 18{,}000(1.02)^t$.')
           + ex('B', r'A car bought for $\$24{,}000$ loses $15\%$ of its value each year. Its value after $t$ years is $V = 24{,}000(0.85)^t$. After $2$ years, the value is $24{,}000(0.7225) = 17{,}340$ dollars.')
           + ex('C', r'A culture of $500$ bacteria doubles every $3$ hours: $N = 500 \cdot 2^{t/3}$. After $12$ hours, there are $500 \cdot 2^4 = 8{,}000$ bacteria.')
           + ex('D', r'$y = 360(0.75)^t$: the starting value is $360$, and $y$ falls by $25\%$ each period, because $1 - 0.75 = 0.25$.')
           + note(r'The factor and the rate are different numbers. In $y = 360(0.75)^t$ the factor is $0.75$, and the percent decrease is $25\%$. Check which one the question asks for.'))
    + rule(6, 'What a logarithm means',
           r'A logarithm is an exponent. The expression $\log_b a$ asks a question: what exponent on $b$ gives $a$? Many logarithm '
           r'questions can be answered by rewriting the equation in exponential form.',
           '<div class="fbox">\n'
           + frow('definition', r'$\log_b a = c$ means $b^c = a$ &nbsp; (for $b > 0$, $b \neq 1$ and $a > 0$)')
           + frow('values to know', r'$\log_b 1 = 0$, &nbsp; $\log_b b = 1$ &nbsp; and &nbsp; $\log_b b^n = n$')
           + frow('no base written', r'$\log x$ means $\log_{10} x$, the common logarithm')
           + frow('natural logarithm', r'$\ln x$ means $\log_e x$, where $e$ is a constant that is about $2.718$')
           + '</div>\n'
           + table(['Exponential form', 'Logarithmic form', 'In words'], [list(r) for r in LOG_TABLE])
           + ex('A', r'$\log_2 32 = 5$, because $2^5 = 32$.')
           + ex('B', r'$\log_5 \dfrac{1}{25} = -2$, because $5^{-2} = \dfrac{1}{25}$.')
           + ex('C', r'$\log_9 3 = \dfrac{1}{2}$, because $9^{\frac{1}{2}} = \sqrt{9} = 3$.')
           + ex('D', r'Solve $\log_3 x = 4$. Rewrite it as $3^4 = x$, so $x = 81$.')
           + ex('E', r'Solve $\log_x 64 = 3$. Rewrite it as $x^3 = 64$, so $x = 4$.')
           + figslot('r_log')
           + note(r'The figure shows $y = \log_2 x$. It passes through $(1, 0)$, $(2, 1)$, $(4, 2)$ and $(8, 3)$: each time $x$ doubles, $y$ goes up by $1$. The graph has no points with $x \leq 0$, because no exponent on $2$ gives zero or a negative number.')
           + note(r'The base of the logarithm is the base of the power. In $\log_2 8 = 3$, the base is $2$, the exponent is $3$, and $8$ is the result. On a calculator, the LOG key uses base $10$ and the LN key uses base $e$.'))
    + rule(7, 'The log laws',
           r'Logarithms are exponents, so they follow the exponent laws in a new form. A product inside a logarithm becomes a sum, '
           r'a quotient becomes a difference, and an exponent moves to the front as a multiplier. The logarithms must share a base.',
           '<div class="fbox">\n'
           + frow('product', r'$\log_b (xy) = \log_b x + \log_b y$')
           + frow('quotient', r'$\log_b \dfrac{x}{y} = \log_b x - \log_b y$')
           + frow('power', r'$\log_b x^n = n\log_b x$')
           + frow('change of base', r'$\log_b a = \dfrac{\log a}{\log b}$, which lets a calculator find a logarithm with any base')
           + frow('where they come from', r'$b^m \cdot b^n = b^{m + n}$: multiplying powers adds exponents, and logarithms are the exponents')
           + '</div>\n'
           + ex('A', r'$\log_4 2 + \log_4 8 = \log_4 16 = 2$.')
           + ex('B', r'$\log_2 48 - \log_2 3 = \log_2 16 = 4$.')
           + ex('C', r'$\log_3 9^5 = 5\log_3 9 = 5 \cdot 2 = 10$.')
           + ex('D', r'$\log_b \dfrac{x^2}{y} = \log_b x^2 - \log_b y$ $= 2\log_b x - \log_b y$. Use the quotient law first, then the power law.')
           + ex('E', r'Solve $2^x = 10$. By the definition, $x = \log_2 10$. The change of base formula gives $x = \dfrac{\log 10}{\log 2}$, which is about $3.32$.')
           + note(r'There is no law for the logarithm of a sum: $\log_b (x + y)$ is not $\log_b x + \log_b y$. A quotient of two logarithms is not a difference either: $\dfrac{\log_2 8}{\log_2 2} = 3$, but $\log_2 8 - \log_2 2 = 2$.'),
           star=False)
    + rule(8, 'Radical equations',
           r'To solve an equation with the variable under a radical sign, get the radical alone on one side, then square both sides. '
           r'Squaring can produce a result that does not work in the original equation, so check each result before you answer.',
           '<div class="fbox">\n'
           + frow('step 1', 'get the radical alone on one side')
           + frow('step 2', 'square both sides (for a cube root, cube both sides)')
           + frow('step 3', 'solve the equation that is left')
           + frow('step 4', 'check each result in the original equation. A result that fails is called extraneous, and it is not a solution')
           + frow('no solution', r'a square root is never negative, so an equation such as $\sqrt{x} = -3$ has no real solution')
           + '</div>\n'
           + ex('A', r'$\sqrt{x + 5} = 4$. Square both sides: $x + 5 = 16$, so $x = 11$. Check: $\sqrt{11 + 5} = \sqrt{16} = 4$. ✓')
           + ex('B', r'$2\sqrt{x} - 3 = 7$. Get the radical alone first: $2\sqrt{x} = 10$, so $\sqrt{x} = 5$ and $x = 25$.')
           + ex('C', r'$\sqrt{x + 6} = x$. Squaring gives $x + 6 = x^2$, so $x^2 - x - 6 = 0$ and $(x - 3)(x + 2) = 0$. Check both results. For $x = 3$: $\sqrt{9} = 3$. ✓ For $x = -2$: $\sqrt{4} = 2$, which is not $-2$. The only solution is $x = 3$.')
           + ex('D', r'$\sqrt[3]{x - 1} = 2$. Cube both sides: $x - 1 = 8$, so $x = 9$. Cubing both sides does not add extraneous results, because two different numbers cannot have the same cube.')
           + note('On a multiple-choice question, you can also test each choice in the original equation. That finds the solution and rules out extraneous results in one pass.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'multiplying exponents where the law adds them', r'$x^4 \cdot x^6 = x^{10}$, not $x^{24}$. Multiplying powers adds the exponents. The exponents multiply only for a power of a power: $\left(x^4\right)^6 = x^{24}$.')
    + mistake(2, 'reading a negative exponent as a negative number', r'$5^{-2} = \dfrac{1}{25}$, not $-25$ and not $-10$. The negative sign moves the power across the fraction bar. It does not change the sign of the value.')
    + mistake(3, 'leaving the coefficient out of a power', r'$\left(2x^4\right)^3 = 8x^{12}$, not $2x^{12}$ and not $6x^{12}$. The outside exponent applies to every factor inside the parentheses, so the coefficient becomes $2^3$.')
    + mistake(4, 'adding the numbers under two radical signs', r'$\sqrt{2} + \sqrt{3}$ is not $\sqrt{5}$. A calculator shows the difference: $\sqrt{2} + \sqrt{3}$ is about $3.15$, and $\sqrt{5}$ is about $2.24$. In the same way, $\sqrt{x^2 + 9}$ is not $x + 3$.')
    + mistake(5, 'stopping before a radical is fully simplified', r'$\sqrt{72} = \sqrt{4} \cdot \sqrt{18} = 2\sqrt{18}$ is true, but $18$ still has the perfect square factor $9$. Keep going: $2\sqrt{18} = 2 \cdot 3\sqrt{2} = 6\sqrt{2}$. Splitting off the largest perfect square, $36$, gets there in one step.')
    + mistake(6, 'using the rate as the factor', r'Growth of $5\%$ each year means a factor of $1.05$, not $0.05$ and not $1.5$. A decrease of $5\%$ each year means a factor of $0.95$.')
    + mistake(7, 'switching the base and the exponent of a logarithm', r'$\log_2 8 = 3$ because $2^3 = 8$. It is not $2^8$, and it is not $8 \div 2$. Say it as a question: what exponent on $2$ gives $8$?')
    + mistake(8, 'keeping an extraneous result', r'Squaring both sides of $\sqrt{x} = x - 2$ leads to $x = 1$ and $x = 4$. Only $x = 4$ works in the original equation: $x = 1$ gives $\sqrt{1} = 1$ on the left and $1 - 2 = -1$ on the right.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: The exponent laws',
         rule=r'$a^m \cdot a^n = a^{m + n}$ &nbsp;·&nbsp; $\left(a^m\right)^n = a^{mn}$ &nbsp;·&nbsp; $a^{-n} = \dfrac{1}{a^n}$',
         say='Simplify in a fixed order: apply the outside power to every factor, combine like bases, then move any negative power across the fraction bar.',
         prob=r'Simplify $\dfrac{\left(2a^{-3}b^2\right)^3}{4a^2b^{-1}}$. Write the result without negative exponents.',
         sol=r'<strong>Given:</strong> a power of a product over a single term, with negative exponents on $a$ and $b$.<br><strong>Step 1: apply the outside power to every factor.</strong> $\left(2a^{-3}b^2\right)^3 = 2^3 \cdot a^{-9} \cdot b^6$ $= 8a^{-9}b^6$.<br><strong>Step 2: divide the coefficients and subtract the exponents.</strong> $\dfrac{8a^{-9}b^6}{4a^2b^{-1}} = 2a^{-9 - 2}b^{6 - (-1)}$ $= 2a^{-11}b^7$.<br><strong>Step 3: move the negative power.</strong> $2a^{-11}b^7 = \dfrac{2b^7}{a^{11}}$.',
         trap=r'Writing the coefficient as $2 \cdot 3 = 6$ in Step 1, or the exponent on $b$ as $6 - 1 = 5$ in Step 2. The outside power raises $2$ to the third power, and subtracting $-1$ adds $1$.',
         micro=dict(q=r'$\dfrac{\left(x^5\right)^2}{x^{-4}} = x^n$. Then $n =$', accept=['14'],
                    exp=r'$\left(x^5\right)^2 = x^{10}$, and dividing by $x^{-4}$ subtracts $-4$ from the exponent: $10 - (-4) = 14$.')),
    dict(ess=True, name='Rule 2: Fractional exponents and roots',
         rule=r'$a^{\frac{m}{n}} = \left(\sqrt[n]{a}\right)^m$ &nbsp;·&nbsp; power over root',
         say='When an expression mixes radicals, rewrite each one as a fractional exponent. After that, the question is an exponent-law question about fractions.',
         prob=r'For $x > 0$, the expression $\dfrac{\sqrt{x^3}}{\sqrt[4]{x}}$ is equal to $x^n$. What is the value of $n$? What is the value of the expression when $x = 16$?',
         sol=r'<strong>Given:</strong> a quotient of two radicals with the same base, where $x > 0$.<br><strong>Step 1: rewrite each radical as a power.</strong> $\sqrt{x^3} = x^{\frac{3}{2}}$ and $\sqrt[4]{x} = x^{\frac{1}{4}}$.<br><strong>Step 2: subtract the exponents.</strong> $\dfrac{3}{2} - \dfrac{1}{4} = \dfrac{6}{4} - \dfrac{1}{4} = \dfrac{5}{4}$, so $n = \dfrac{5}{4}$.<br><strong>Step 3: evaluate.</strong> $16^{\frac{5}{4}} = \left(\sqrt[4]{16}\right)^5 = 2^5 = 32$.<br><strong>Check:</strong> $\sqrt{16^3} = \sqrt{4{,}096} = 64$ and $\sqrt[4]{16} = 2$, and $64 \div 2 = 32$. ✓',
         trap=r'Dividing the exponents: $\dfrac{3}{2} \div \dfrac{1}{4} = 6$. A quotient of powers subtracts the exponents. Dividing the exponents is not one of the laws.',
         micro=dict(q=r'$125^{\frac{2}{3}} =$', accept=['25'],
                    exp=r'The cube root of $125$ is $5$, and $5^2 = 25$.')),
    dict(ess=True, name='Rule 3: Simplifying radicals',
         rule='split off the largest perfect square &nbsp;·&nbsp; combine like radicals only',
         say='Radicals with different numbers under the sign may still combine. Simplify each one first, and then see which ones match.',
         prob=r'What is $3\sqrt{50} - \sqrt{98} + \sqrt{8}$ in simplest radical form?',
         sol=r'<strong>Given:</strong> three radicals with different numbers under the radical sign.<br><strong>Step 1: simplify each radical.</strong> $\sqrt{50} = \sqrt{25} \cdot \sqrt{2} = 5\sqrt{2}$, &nbsp; $\sqrt{98} = \sqrt{49} \cdot \sqrt{2} = 7\sqrt{2}$ &nbsp; and &nbsp; $\sqrt{8} = \sqrt{4} \cdot \sqrt{2} = 2\sqrt{2}$.<br><strong>Step 2: rewrite the expression.</strong> $3\left(5\sqrt{2}\right) - 7\sqrt{2} + 2\sqrt{2}$ $= 15\sqrt{2} - 7\sqrt{2} + 2\sqrt{2}$.<br><strong>Step 3: combine the like radicals.</strong> $(15 - 7 + 2)\sqrt{2} = 10\sqrt{2}$.<br><strong>Check with a calculator:</strong> the original expression and $10\sqrt{2}$ are both about $14.14$. ✓',
         trap=r'Adding before simplifying, such as treating $\sqrt{50} + \sqrt{8}$ as $\sqrt{58}$. A sum of square roots is not the square root of the sum. Simplify each radical, then combine the numbers in front.',
         micro=dict(q=r'$\sqrt{80} = k\sqrt{5}$. Then $k =$', accept=['4'],
                    exp=r'$80 = 16 \cdot 5$, so $\sqrt{80} = \sqrt{16} \cdot \sqrt{5} = 4\sqrt{5}$.')),
    dict(ess=True, name='Rule 4: One base, then compare exponents',
         rule=r'if $b^x = b^y$, then $x = y$',
         say='Look at the bases before you look at the exponents. If every base is a power of the same number, rewrite each side with that number as the base.',
         prob=r'If $9^{x + 1} = 27^{x - 1}$, what is the value of $x$?',
         sol=r'<strong>Given:</strong> powers of $9$ and $27$, which are both powers of $3$.<br><strong>Step 1: rewrite each side with base $3$.</strong> $9^{x + 1} = \left(3^2\right)^{x + 1} = 3^{2x + 2}$ &nbsp; and &nbsp; $27^{x - 1} = \left(3^3\right)^{x - 1} = 3^{3x - 3}$.<br><strong>Step 2: set the exponents equal.</strong> $2x + 2 = 3x - 3$.<br><strong>Step 3: solve.</strong> $x = 5$.<br><strong>Check:</strong> $9^6 = 531{,}441$ and $27^4 = 531{,}441$. ✓',
         trap=r'Writing $9^{x + 1}$ as $3^{2x + 1}$. The $2$ multiplies the whole exponent, so use parentheses: $2(x + 1) = 2x + 2$.',
         micro=dict(q=r'$4^x = 32$. Then $x =$', accept=['5/2', '2.5'],
                    exp=r'Write both sides in base $2$: $2^{2x} = 2^5$, so $2x = 5$ and $x = \dfrac{5}{2}$.')),
    dict(ess=True, name='Rule 5: Exponential growth and decay',
         rule=r'$y = a \cdot b^t$ &nbsp;·&nbsp; starting value $a$ &nbsp;·&nbsp; factor $b$ for one period',
         say='Find two things in the question: the starting value and the factor. Then check how long one period is, because the exponent counts periods.',
         fig='s5',
         prob=r'A culture starts with $300$ bacteria, and the number of bacteria doubles every $4$ hours, as the graph above shows. Write a model for the number of bacteria $N$ after $t$ hours. How many bacteria are there after $12$ hours? After how many hours are there $9{,}600$ bacteria?',
         sol=r'<strong>Given:</strong> the starting value is $300$, and the factor is $2$ for each period of $4$ hours.<br><strong>Step 1: write the model.</strong> In $t$ hours there are $\dfrac{t}{4}$ doubling periods, so $N = 300 \cdot 2^{t/4}$.<br><strong>Step 2: evaluate at $t = 12$.</strong> $N = 300 \cdot 2^3 = 2{,}400$.<br><strong>Step 3: set $N$ equal to $9{,}600$.</strong> $300 \cdot 2^{t/4} = 9{,}600$, so $2^{t/4} = 32 = 2^5$. Then $\dfrac{t}{4} = 5$ and $t = 20$ hours.<br><strong>Check by doubling:</strong> $300$, $600$, $1{,}200$, $2{,}400$, $4{,}800$, $9{,}600$ is five doublings, which take $20$ hours. ✓',
         trap=r'Writing the model as $300 \cdot 2^{4t}$, which doubles the count four times every hour. The exponent counts periods, and one period is $4$ hours, so the exponent is $\dfrac{t}{4}$.',
         micro=dict(q=r'A quantity falls by $35\%$ each year. Each year it is multiplied by', accept=['0.65'],
                    exp=r'$1 - 0.35 = 0.65$. The quantity keeps $65\%$ of its value each year.')),
    dict(ess=True, name='Rule 6: What a logarithm means',
         rule=r'$\log_b a = c$ means $b^c = a$',
         say='Read a logarithm as a question about an exponent. When the unknown is inside the logarithm, rewrite the equation in exponential form, and the logarithm is gone.',
         prob=r'What is the value of $\log_6 216$? If $\log_2 (x - 3) = 5$, what is the value of $x$?',
         sol=r'<strong>Given:</strong> one logarithm to evaluate, and one equation with the unknown inside a logarithm.<br><strong>Step 1: read the first logarithm as a question.</strong> $\log_6 216$ asks for the exponent on $6$ that gives $216$. Since $6^3 = 216$, the value is $3$.<br><strong>Step 2: rewrite the equation in exponential form.</strong> $\log_2 (x - 3) = 5$ means $2^5 = x - 3$.<br><strong>Step 3: solve.</strong> $32 = x - 3$, so $x = 35$.<br><strong>Check:</strong> $\log_2 (35 - 3) = \log_2 32 = 5$. ✓',
         trap=r'Writing $5^2 = x - 3$. The base of the logarithm, $2$, is the base of the power, and the value of the logarithm, $5$, is the exponent.',
         micro=dict(q=r'$\log_3 243 =$', accept=['5'],
                    exp=r'The powers of $3$ are $3$, $9$, $27$, $81$, $243$. Since $3^5 = 243$, the value is $5$.')),
    dict(ess=False, name='Rule 7: The log laws',
         rule=r'$\log_b (xy) = \log_b x + \log_b y$ &nbsp;·&nbsp; $\log_b x^n = n\log_b x$',
         say='To write one logarithm in terms of others, factor the number inside it. Each factor becomes its own logarithm, and each exponent becomes a multiplier.',
         prob=r'If $\log_b 2 = p$ and $\log_b 5 = q$, what is $\log_b 50$ in terms of $p$ and $q$?',
         sol=r'<strong>Given:</strong> $\log_b 2 = p$ and $\log_b 5 = q$.<br><strong>Step 1: factor $50$ using only $2$ and $5$.</strong> $50 = 2 \cdot 5^2$.<br><strong>Step 2: use the product law.</strong> $\log_b \left(2 \cdot 5^2\right) = \log_b 2 + \log_b 5^2$.<br><strong>Step 3: use the power law.</strong> $\log_b 5^2 = 2\log_b 5$.<br><strong>Step 4: substitute.</strong> $\log_b 50 = p + 2q$.<br><strong>Check with base $10$:</strong> $\log 2$ is about $0.301$ and $\log 5$ is about $0.699$, so $p + 2q$ is about $1.699$, which matches $\log 50$. ✓',
         trap=r'Writing $\log_b 50$ as $p \cdot q^2$. A product inside a logarithm becomes a sum of logarithms, and an exponent becomes a multiplier, so the result is $p + 2q$.',
         micro=dict(q=r'$\log 250 + \log 4 =$', accept=['3'],
                    exp=r'$\log 250 + \log 4 = \log (250 \cdot 4)$ $= \log 1{,}000$. No base is written, so the base is $10$, and $10^3 = 1{,}000$. The value is $3$.')),
    dict(ess=False, name='Rule 8: Radical equations',
         rule='get the radical alone &nbsp;·&nbsp; square both sides &nbsp;·&nbsp; check each result',
         say='Squaring both sides removes the radical, but it can also add a result that does not work. Checking is part of the solution, so plan time for it.',
         prob=r'What is the solution set of the equation $\sqrt{2x + 7} = x + 2$?',
         sol=r'<strong>Given:</strong> the radical is already alone on the left side.<br><strong>Step 1: square both sides.</strong> $2x + 7 = (x + 2)^2 = x^2 + 4x + 4$.<br><strong>Step 2: write the equation in standard form.</strong> $x^2 + 2x - 3 = 0$.<br><strong>Step 3: factor.</strong> $(x + 3)(x - 1) = 0$, so $x = -3$ or $x = 1$.<br><strong>Step 4: check each result.</strong> For $x = 1$: $\sqrt{9} = 3$ and $1 + 2 = 3$. ✓ For $x = -3$: $\sqrt{1} = 1$, but $-3 + 2 = -1$. The result $-3$ is extraneous.<br>The solution set is $\{1\}$.',
         trap=r'Keeping both results. Squaring both sides can add a result that only works after squaring. Here $x = -3$ makes the left side $1$ and the right side $-1$.',
         micro=dict(q=r'$\sqrt{3x + 1} = 5$. Then $x =$', accept=['8'],
                    exp=r'Square both sides: $3x + 1 = 25$, so $3x = 24$ and $x = 8$. Check: $\sqrt{25} = 5$. ✓')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. The exponent laws', items=[
        dict(q=r'$\dfrac{x^{12}}{x^5} \cdot x^2 = x^n$. Then $n =$', accept=['9'],
             exp=r'Dividing subtracts the exponents, and multiplying adds them: $12 - 5 + 2 = 9$.'),
        dict(q=r'$\left(2x^3\right)^5 = cx^{15}$. Then $c =$', accept=['32'],
             exp=r'The outside power applies to the coefficient: $2^5 = 32$. The variable part is $\left(x^3\right)^5 = x^{15}$.'),
        dict(q=r'$\left(\dfrac{3}{4}\right)^{-2} =$', accept=['16/9', '1.78', '1.778'],
             exp=r'A negative exponent flips the fraction: $\left(\dfrac{4}{3}\right)^2 = \dfrac{16}{9}$.'),
        dict(q=r'$\left(6 \times 10^5\right)\left(4 \times 10^{-2}\right) = 2.4 \times 10^n$. Then $n =$', accept=['4'],
             exp=r'$6 \cdot 4 = 24$ and $10^5 \cdot 10^{-2} = 10^3$, so the product is $24 \times 10^3$. Moving the decimal point one place gives $2.4 \times 10^4$.'),
    ]),
    dict(sec='B. Fractional exponents and radicals', items=[
        dict(q=r'$64^{\frac{2}{3}} =$', accept=['16'],
             exp=r'The cube root of $64$ is $4$, and $4^2 = 16$.'),
        dict(q=r'For $x > 0$, $\sqrt[3]{x^{12}} \cdot \sqrt{x} = x^n$. Then $n =$', accept=['9/2', '4.5'],
             exp=r'$\sqrt[3]{x^{12}} = x^4$ and $\sqrt{x} = x^{\frac{1}{2}}$. Add the exponents: $4 + \dfrac{1}{2} = \dfrac{9}{2}$.'),
        dict(q=r'$\sqrt{28} + \sqrt{63} = k\sqrt{7}$. Then $k =$', accept=['5'],
             exp=r'$\sqrt{28} = 2\sqrt{7}$ and $\sqrt{63} = 3\sqrt{7}$, so the sum is $5\sqrt{7}$.'),
        dict(q=r'$\dfrac{10}{\sqrt{5}} = k\sqrt{5}$. Then $k =$', accept=['2'],
             exp=r'Multiply the top and the bottom by $\sqrt{5}$: $\dfrac{10\sqrt{5}}{5} = 2\sqrt{5}$.'),
    ]),
    dict(sec='C. Exponential equations and radical equations', items=[
        dict(q=r'$5^{2x} = 125$. Then $x =$', accept=['3/2', '1.5'],
             exp=r'$125 = 5^3$, so $2x = 3$ and $x = \dfrac{3}{2}$.'),
        dict(q=r'$16^x = 8^4$. Then $x =$', accept=['3'],
             exp=r'Write both sides in base $2$: $2^{4x} = 2^{12}$, so $4x = 12$ and $x = 3$.'),
        dict(q=r'$\sqrt{x - 4} = 6$. Then $x =$', accept=['40'],
             exp=r'Square both sides: $x - 4 = 36$, so $x = 40$. Check: $\sqrt{36} = 6$. ✓'),
        dict(q=r'$\sqrt{x + 12} = x$. Then $x =$', accept=['4'],
             exp=r'Squaring gives $x + 12 = x^2$, so $x^2 - x - 12 = 0$ and $(x - 4)(x + 3) = 0$. Check both results: $\sqrt{16} = 4$ works, but $x = -3$ gives $\sqrt{9} = 3$, which is not $-3$. The solution is $x = 4$.'),
    ]),
    dict(sec='D. Growth and decay', items=[
        dict(mc=True, q='Which of these situations is modeled by an exponential function?',
             opts=[r'A tank loses $5$ gallons of water each minute.', r'A plant grows $2$ centimeters each week.',
                   r'An account balance grows by $3\%$ each year.', r'A taxi ride costs $\$2.50$ for each mile.'], correct=2,
             exp=r'A change by the same percent each period multiplies the quantity by the same factor, here $1.03$. That is exponential. The other three add or subtract the same amount each period, which is linear.'),
        dict(q=r'$y = 480(0.92)^t$. Each period, $y$ decreases by what percent? (Enter the number without the percent sign.)', accept=['8'],
             exp=r'$1 - 0.92 = 0.08$, so $y$ decreases by $8\%$ each period.'),
        dict(q=r'$N = 150 \cdot 3^{t/2}$. The value of $N$ when $t = 4$ is', accept=['1350'],
             exp=r'The exponent is $\dfrac{4}{2} = 2$, so $N = 150 \cdot 3^2 = 150 \cdot 9 = 1{,}350$.'),
        dict(q=r'A sample of $80$ grams has a half-life of $6$ days. The mass left after $18$ days, in grams, is', accept=['10'],
             exp=r'$18$ days is $3$ half-lives, so the mass is $80\left(\dfrac{1}{2}\right)^3 = \dfrac{80}{8} = 10$ grams.'),
    ]),
    dict(sec='E. Logarithms', items=[
        dict(q=r'$\log_2 128 =$', accept=['7'],
             exp=r'$2^7 = 128$, so the exponent is $7$.'),
        dict(q=r'$\log 0.01 =$', accept=['-2'],
             exp=r'No base is written, so the base is $10$. Since $10^{-2} = 0.01$, the value is $-2$.'),
        dict(q=r'$\log_x 32 = 5$. Then $x =$', accept=['2'],
             exp=r'Rewrite the equation as $x^5 = 32$. Since $2^5 = 32$, $x = 2$.'),
        dict(q=r'$\log_3 54 - \log_3 2 =$', accept=['3'],
             exp=r'The quotient law gives $\log_3 \dfrac{54}{2} = \log_3 27$. Since $3^3 = 27$, the value is $3$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'For all nonzero values of $x$, which of the following is equivalent to $\dfrac{\left(3x^4\right)^2}{x^5}$?',
         options=[r'$3x^3$', r'$6x^3$', r'$9x$', r'$9x^3$'], correct=3,
         sol=r'<strong>Given:</strong> a power of a product, divided by a power of $x$.<br><br><strong>Apply the outside power:</strong> $\left(3x^4\right)^2 = 3^2 \cdot x^8 = 9x^8$.<br><strong>Divide:</strong> $\dfrac{9x^8}{x^5} = 9x^{8 - 5} = 9x^3$.',
         trap=r'Choice A leaves the coefficient $3$ unsquared, and choice B doubles it. The outside power raises $3$ to the second power, which is $9$. Choice C adds the exponents $4$ and $2$ where they should be multiplied.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'What is the value of $100^{\frac{3}{2}}$?',
         options=['$30$', '$150$', r'$1{,}000$', r'$1{,}000{,}000$'], correct=2,
         sol=r'<strong>Given:</strong> the base $100$ with the exponent $\dfrac{3}{2}$: the power is $3$ and the root is $2$.<br><br><strong>Take the root first:</strong> $\sqrt{100} = 10$.<br><strong>Then the power:</strong> $10^3 = 1{,}000$.',
         trap=r'Choice B multiplies $100$ by $\dfrac{3}{2}$, but an exponent is not a multiplier. Choice A multiplies the square root by $3$ where it should be cubed. Choice D cubes $100$ and leaves out the square root.'),
    dict(ess=True, type='mc', diff='Easy to medium', fig='p3',
         stem=r'The rectangle shown above has a length of $\sqrt{75}$ inches and a width of $\sqrt{27}$ inches. What is the perimeter of the rectangle, in inches?',
         options=[r'$8\sqrt{3}$', r'$16\sqrt{3}$', r'$2\sqrt{102}$', '$45$'], correct=1,
         sol=r'<strong>Given:</strong> the length is $\sqrt{75}$ and the width is $\sqrt{27}$. The perimeter is twice the sum of the length and the width.<br><br><strong>Simplify each radical:</strong> $\sqrt{75} = \sqrt{25} \cdot \sqrt{3} = 5\sqrt{3}$ and $\sqrt{27} = \sqrt{9} \cdot \sqrt{3} = 3\sqrt{3}$.<br><strong>Add the length and the width:</strong> $5\sqrt{3} + 3\sqrt{3} = 8\sqrt{3}$.<br><strong>Double the sum:</strong> $2 \cdot 8\sqrt{3} = 16\sqrt{3}$, which is about $27.7$ inches.',
         trap=r'Choice A is the length plus the width, which is half of the perimeter. Choice C adds the numbers under the radical signs, $75 + 27 = 102$, but a sum of square roots is not the square root of the sum. Choice D is the area: $\sqrt{75} \cdot \sqrt{27} = \sqrt{2{,}025} = 45$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'If $2^{x + 5} = 16^{x - 1}$, what is the value of $x$?',
         options=[r'$\dfrac{13}{7}$', '$2$', '$3$', '$4$'], correct=2,
         sol=r'<strong>Given:</strong> powers of $2$ and $16$, where $16 = 2^4$.<br><br><strong>Rewrite the right side with base $2$:</strong> $16^{x - 1} = \left(2^4\right)^{x - 1} = 2^{4x - 4}$.<br><strong>Set the exponents equal:</strong> $x + 5 = 4x - 4$.<br><strong>Solve:</strong> $9 = 3x$, so $x = 3$.<br><strong>Check:</strong> $2^8 = 256$ and $16^2 = 256$. ✓',
         trap=r'Choice B comes from writing $16^{x - 1}$ as $2^{4x - 1}$. The $4$ multiplies the whole exponent: $4(x - 1) = 4x - 4$. Choice D uses $2^3$ for $16$, but $2^3$ is $8$. Choice A divides $16$ by $2$ and multiplies the exponent by the result, $8$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'If $\log_5 (2x + 5) = 2$, what is the value of $x$?',
         options=[r'$\dfrac{5}{2}$', '$10$', r'$\dfrac{25}{2}$', r'$\dfrac{27}{2}$'], correct=1,
         sol=r'<strong>Given:</strong> a logarithm with base $5$ whose value is $2$.<br><br><strong>Rewrite in exponential form:</strong> $5^2 = 2x + 5$.<br><strong>Solve:</strong> $25 = 2x + 5$, so $2x = 20$ and $x = 10$.<br><strong>Check:</strong> $\log_5 (20 + 5) = \log_5 25 = 2$. ✓',
         trap=r'Choice D uses $2^5 = 32$, which switches the base and the exponent. The base of the logarithm, $5$, is the base of the power. Choice A multiplies $5$ by $2$ where the definition calls for $5^2$. Choice C solves $2x = 25$ and leaves out the $+5$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A laptop is bought for $\$1{,}200$. Its value decreases by $20\%$ each year. What is the value of the laptop $3$ years after it is bought?',
         options=[r'$\$480.00$', r'$\$614.40$', r'$\$768.00$', r'$\$960.00$'], correct=1,
         sol=r'<strong>Given:</strong> the starting value is $\$1{,}200$. A decrease of $20\%$ each year means a factor of $0.8$, and the time is $3$ years.<br><br><strong>Write the model:</strong> $V = 1{,}200(0.8)^t$.<br><strong>Evaluate at $t = 3$:</strong> $0.8^3 = 0.512$, and $1{,}200(0.512) = 614.40$.<br>The laptop is worth $\$614.40$.',
         trap=r'Choice A subtracts $20\%$ of the original price three times: $3 \cdot 240 = 720$, and $1{,}200 - 720 = 480$. That is a linear model. Each year the laptop loses $20\%$ of its current value, so the amount it loses gets smaller. Choices C and D are the values after $2$ years and after $1$ year.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A data center stores $4 \times 10^6$ files. Each file uses an average of $3.5 \times 10^{-2}$ gigabytes of storage. Which of the following is the total storage used, in gigabytes?',
         options=[r'$1.4 \times 10^{-11}$', r'$1.4 \times 10^{3}$', r'$1.4 \times 10^{4}$', r'$1.4 \times 10^{5}$'], correct=3,
         sol=r'<strong>Given:</strong> $4 \times 10^6$ files at $3.5 \times 10^{-2}$ gigabytes each. The total is the product.<br><br><strong>Multiply the front numbers:</strong> $4 \cdot 3.5 = 14$.<br><strong>Add the exponents:</strong> $10^6 \cdot 10^{-2} = 10^4$.<br><strong>Write the result in scientific notation:</strong> $14 \times 10^4 = 1.4 \times 10^5$, which is $140{,}000$ gigabytes.',
         trap=r'Choice C moves the decimal point in $14$ but leaves the exponent at $4$. Making the front number $10$ times smaller makes the power of $10$ one step larger. Choice A multiplies the exponents $6$ and $-2$ where they should be added. Choice B lowers the exponent by one where it should be raised.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'For positive real numbers $x$ and $y$, which of the following is equivalent to $\left(x^6y^{-4}\right)^{\frac{1}{2}}$?',
         options=[r'$\dfrac{x^3}{y^2}$', r'$x^3y^2$', r'$\dfrac{x^{12}}{y^8}$', r'$\dfrac{x^{13/2}}{y^{7/2}}$'], correct=0,
         sol=r'<strong>Given:</strong> a product raised to the power $\dfrac{1}{2}$, where $x$ and $y$ are positive.<br><br><strong>Multiply each exponent by $\dfrac{1}{2}$:</strong> $x^{6 \cdot \frac{1}{2}}y^{-4 \cdot \frac{1}{2}} = x^3y^{-2}$.<br><strong>Move the negative power:</strong> $x^3y^{-2} = \dfrac{x^3}{y^2}$.',
         trap=r'Choice B drops the negative sign on the exponent of $y$. Choice C multiplies each exponent by $2$, which squares the expression. A power of $\dfrac{1}{2}$ is a square root, so each exponent is halved. Choice D adds $\dfrac{1}{2}$ to each exponent where it should multiply.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'What is the value of $\log_6 9 + 2\log_6 2$?',
         options=['$2$', r'$\log_6 13$', r'$\log_6 18$', '$36$'], correct=0,
         sol=r'<strong>Given:</strong> two logarithms with base $6$, one of them multiplied by $2$.<br><br><strong>Power law:</strong> $2\log_6 2 = \log_6 2^2 = \log_6 4$.<br><strong>Product law:</strong> $\log_6 9 + \log_6 4 = \log_6 36$.<br><strong>Evaluate:</strong> $6^2 = 36$, so the value is $2$.',
         trap=r'Choice D stops at $36$, the number inside the logarithm. The question asks for the value of the logarithm, which is the exponent $2$. Choice B adds $9$ and $4$, but a sum of logarithms is the logarithm of a product. Choice C leaves the multiplier $2$ out of the power law and uses $9 \cdot 2$.'),
    dict(ess=False, type='mc', diff='Medium-hard', desmos=[r'y=\sqrt{x+10}', 'y=x-2'],
         stem=r'What is the solution set of the equation $\sqrt{x + 10} = x - 2$?',
         options=[r'$\{-6, 1\}$', r'$\{-1\}$', r'$\{6\}$', r'$\{-1, 6\}$'], correct=2,
         sol=r'<strong>Given:</strong> the radical is already alone on the left side.<br><br><strong>Square both sides:</strong> $x + 10 = (x - 2)^2 = x^2 - 4x + 4$.<br><strong>Standard form:</strong> $x^2 - 5x - 6 = 0$.<br><strong>Factor:</strong> $(x - 6)(x + 1) = 0$, so $x = 6$ or $x = -1$.<br><strong>Check each result:</strong> for $x = 6$, $\sqrt{16} = 4$ and $6 - 2 = 4$. ✓ For $x = -1$, $\sqrt{9} = 3$, but $-1 - 2 = -3$. The result $-1$ is extraneous.<br>The solution set is $\{6\}$.',
         trap=r'Choice D keeps both results from the quadratic equation without checking them. Choice B keeps the extraneous result and drops the solution. Choice A has the signs of the two factors reversed. If you graph both sides of the equation in the calculator, the graphs cross once, at $x = 6$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'If $3^x = 4$, what is the value of $3^{2x + 1}$?',
         options=['$19$', '$24$', '$48$', '$144$'], correct=2,
         sol=r'<strong>Given:</strong> $3^x = 4$. The question does not ask for $x$.<br><br><strong>Step 1: split the exponent.</strong> $3^{2x + 1} = 3^{2x} \cdot 3^1$.<br><strong>Step 2: write $3^{2x}$ with $3^x$.</strong> $3^{2x} = \left(3^x\right)^2 = 4^2 = 16$.<br><strong>Step 3: multiply.</strong> $16 \cdot 3 = 48$.',
         trap=r'When a question gives the value of a power, rewrite the target with that power as a building block. You do not need to solve for $x$. Choice B doubles $4$ where it should be squared: $2 \cdot 4 \cdot 3 = 24$. Choice A adds $3$ where it should multiply: $16 + 3 = 19$. Choice D multiplies by $3^2$ where the exponent calls for $3^1$.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'If $x$ is a positive real number and $x^{\frac{3}{4}} = 8$, what is the value of $x$?',
         options=[r'$\dfrac{32}{3}$', '$16$', '$512$', r'$4{,}096$'], correct=1,
         sol=r'<strong>Given:</strong> $x^{\frac{3}{4}} = 8$, where $x$ is positive.<br><br><strong>Step 1: raise both sides to the power $\dfrac{4}{3}$.</strong> The exponents multiply, and $\dfrac{3}{4} \cdot \dfrac{4}{3} = 1$, so $x = 8^{\frac{4}{3}}$.<br><strong>Step 2: evaluate.</strong> $8^{\frac{4}{3}} = \left(\sqrt[3]{8}\right)^4 = 2^4 = 16$.<br><strong>Check:</strong> $16^{\frac{3}{4}} = \left(\sqrt[4]{16}\right)^3 = 2^3 = 8$. ✓',
         trap=r'To undo a fractional exponent, raise both sides to its reciprocal. Choice A multiplies $8$ by $\dfrac{4}{3}$, which treats the exponent as a multiplier. Choice D raises $8$ to the fourth power and leaves out the cube root. Choice C raises $8$ to the third power.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='c3',
         stem=r'The graph of the exponential function $y = a \cdot b^x$ is shown in the standard $(x, y)$ coordinate plane above, where $a$ and $b$ are positive constants. The graph passes through $(0, 2)$ and $(2, 18)$. What is the value of $y$ when $x = 3$?',
         options=['$26$', '$27$', '$54$', '$162$'], correct=2,
         sol=r'<strong>Given:</strong> the points $(0, 2)$ and $(2, 18)$ are on the graph of $y = a \cdot b^x$.<br><br><strong>Step 1: use the $y$-intercept.</strong> When $x = 0$, $y = a \cdot b^0 = a$, so $a = 2$.<br><strong>Step 2: use the second point.</strong> $2b^2 = 18$, so $b^2 = 9$. Since $b$ is positive, $b = 3$.<br><strong>Step 3: evaluate at $x = 3$.</strong> $y = 2 \cdot 3^3 = 2 \cdot 27 = 54$.',
         trap=r'Two points are enough to find an exponential model: the $y$-intercept gives $a$, and the second point gives $b$. Choice A treats the graph as a line with slope $8$: $2 + 3(8) = 26$. Choice B is $3^3$ and leaves out the factor $a = 2$. Choice D multiplies $18$ by $b^2 = 9$, which gives the value at $x = 4$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'If $\log_3 \left(\log_2 x\right) = 2$, what is the value of $x$?',
         options=['$64$', '$81$', '$256$', '$512$'], correct=3,
         sol=r'<strong>Given:</strong> a logarithm inside a logarithm.<br><br><strong>Step 1: rewrite the outside logarithm.</strong> It has base $3$ and value $2$, so the expression inside it equals $3^2$: $\log_2 x = 9$.<br><strong>Step 2: rewrite the logarithm that is left.</strong> $\log_2 x = 9$ means $x = 2^9 = 512$.<br><strong>Check:</strong> $\log_2 512 = 9$ and $\log_3 9 = 2$. ✓',
         trap=r'Work from the outside in, and rewrite one logarithm at a time in exponential form. Choice C uses $2^3 = 8$ in the first step, which switches the base and the exponent. Choice B uses $9^2$ in the second step. Choice A multiplies $3$ by $2$ in the first step and then finds $2^6$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'What is the solution set of the equation $\log_2 x + \log_2 (x - 2) = 3$?',
         options=[r'$\left\{\dfrac{5}{2}\right\}$', r'$\{4\}$', r'$\{5\}$', r'$\{-2, 4\}$'], correct=1,
         sol=r'<strong>Given:</strong> a sum of two logarithms with base $2$.<br><br><strong>Step 1: use the product law.</strong> $\log_2 \left[x(x - 2)\right] = 3$.<br><strong>Step 2: rewrite in exponential form.</strong> $x(x - 2) = 2^3 = 8$.<br><strong>Step 3: solve the quadratic equation.</strong> $x^2 - 2x - 8 = 0$, so $(x - 4)(x + 2) = 0$ and $x = 4$ or $x = -2$.<br><strong>Step 4: check each result.</strong> A logarithm needs a positive number inside it, so $x = -2$ is not a solution. For $x = 4$: $\log_2 4 + \log_2 2 = 2 + 1 = 3$. ✓<br>The solution set is $\{4\}$.',
         trap=r'Combine the logarithms into one, rewrite in exponential form, and then check each result in the original equation. Choice D keeps $-2$, but $\log_2 (-2)$ is not defined. Choice C adds the numbers inside the logarithms: $x + (x - 2) = 8$. Choice A drops the logarithms and solves $x + (x - 2) = 3$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'Which of the following is equal to $\dfrac{6}{3 - \sqrt{3}}$?',
         options=[r'$3 + \sqrt{3}$', r'$3 - \sqrt{3}$', r'$\dfrac{3 + \sqrt{3}}{2}$', r'$2 - 2\sqrt{3}$'], correct=0,
         sol=r'<strong>Given:</strong> a fraction whose bottom has two terms. The conjugate of the bottom is $3 + \sqrt{3}$.<br><br><strong>Step 1: multiply the top and the bottom by $3 + \sqrt{3}$.</strong><br><strong>Step 2: the bottom.</strong> $(3 - \sqrt{3})(3 + \sqrt{3}) = 9 - 3 = 6$.<br><strong>Step 3: the top.</strong> $6(3 + \sqrt{3})$.<br><strong>Step 4: divide.</strong> $\dfrac{6(3 + \sqrt{3})}{6} = 3 + \sqrt{3}$.<br><strong>Check with a calculator:</strong> the original fraction and $3 + \sqrt{3}$ are both about $4.73$. ✓',
         trap=r'A denominator with two terms and a radical is cleared by its conjugate, because $(a - \sqrt{b})(a + \sqrt{b}) = a^2 - b$. Choice D splits the fraction into $\dfrac{6}{3} - \dfrac{6}{\sqrt{3}}$, but a fraction does not split over a difference in the bottom. Choice C uses $9 + 3 = 12$ for the bottom. Choice B has the sign of the conjugate reversed.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'For all nonzero values of $x$, which of the following is equivalent to $\left(2x^{-3}\right)^2 \cdot x^{10}$?',
         opts=[r'$2x^4$', r'$4x^4$', r'$4x^9$', r'$4x^{16}$'], correct=1,
         exp=r'$\left(2x^{-3}\right)^2 = 4x^{-6}$, and $4x^{-6} \cdot x^{10} = 4x^4$. The expression $2x^4$ leaves the coefficient unsquared, and $4x^{16}$ loses the negative sign on the exponent.'),
    dict(q=r'What is $\sqrt{32} + \sqrt{18}$ in simplest radical form?',
         opts=[r'$5\sqrt{2}$', r'$7\sqrt{2}$', r'$12\sqrt{2}$', '$24$'], correct=1,
         exp=r'$\sqrt{32} = 4\sqrt{2}$ and $\sqrt{18} = 3\sqrt{2}$, so the sum is $7\sqrt{2}$. The value $5\sqrt{2}$ is $\sqrt{50}$, which comes from adding under the radical sign, and $24$ is the product of the two radicals.'),
    dict(q=r'If $\log_3 x = -2$, what is the value of $x$?',
         opts=[r'$\dfrac{1}{9}$', r'$\dfrac{1}{6}$', '$-6$', '$-9$'], correct=0,
         exp=r'Rewrite the equation as $x = 3^{-2} = \dfrac{1}{9}$. A negative exponent gives a fraction, not a negative number, so $-6$ and $-9$ cannot be right.'),
]


# ───────────────────────── Figures ─────────────────────────
def num(v):
    """A number as figure text, with a true minus sign and a comma in the thousands."""
    return (MINUS if v < 0 else '') + format(abs(v), ',')


def graph(x0, x1, y0, y1, ux, uy, **k):
    """A coordinate figure with ux pixels per unit across and uy pixels per unit up. The renderer pads 22 px on each side."""
    d = dict(xmin=x0, xmax=x1, ymin=y0, ymax=y1, w=round(44 + (x1 - x0) * ux), h=round(44 + (y1 - y0) * uy))
    d.update(k)
    return d


def ticks(xs=(), ys=(), ymul=1):
    """Tick marks with labels. ymul scales the y labels (a figure drawn in hundreds can print 300, 600, ...)."""
    return [dict(x=v, label=num(v)) for v in xs] + [dict(y=v, label=num(v * ymul)) for v in ys]


def text(p, t, dx=0, dy=0, cls='up'):
    return dict(x=p[0], y=p[1], text=t, cls=cls, dx=dx, dy=dy)


def dot(p):
    return dict(x=p[0], y=p[1])


def curve_y(c, x):
    """The height of a curve at x, the same way the page computes it."""
    import math
    if c.get('log'):
        return math.log(x) / math.log(c['log'])
    return c['a'] * c['b'] ** (x / c.get('k', 1))


FIGS = {}

# --- Rule 5: growth y = 2^x and decay y = 8 (1/2)^x
FIGS['r_graph'] = graph(-0.55, 4.6, -0.9, 9.7, 62, 25,
    alt='two curves in the coordinate plane: the growth curve y = 2 to the power x starts at 1 on the y-axis and rises faster and faster; the decay curve y = 8 times one half to the power x starts at 8 on the y-axis and falls toward the x-axis',
    curves=[dict(a=1, b=2, x0=0, x1=3.25), dict(a=8, b=0.5, x0=0, x1=4.45, cls='ln2')],
    points=[dot((0, 1)), dot((0, 8))],
    ticks=ticks((1, 2, 3, 4), (2, 4, 6, 8)),
    labels=[text((2.5, 5.657), 'growth', dx=-48, dy=-2, cls='note'), text((3.5, 0.707), 'decay', dx=-12, dy=-12, cls='note'),
            text((0, 1), '(0, 1)', dx=10, dy=17), text((0, 8), '(0, 8)', dx=10, dy=-7)])

# --- Rule 6: y = log base 2 of x
FIGS['r_log'] = graph(-1, 9.6, -2.6, 4.2, 32, 32,
    alt='the graph of y = log base 2 of x: it rises from far below the x-axis near x = 0, crosses the x-axis at (1, 0), and passes through (2, 1), (4, 2) and (8, 3), rising more and more slowly',
    curves=[dict(log=2, x0=0.17, x1=9.4)],
    points=[dot((1, 0)), dot((2, 1)), dot((4, 2)), dot((8, 3))],
    ticks=ticks((4, 6, 8), (-2, -1, 1, 2, 3)),
    labels=[text((1, 0), '(1, 0)', dx=7, dy=17), text((2, 1), '(2, 1)', dx=-42, dy=-8),
            text((4, 2), '(4, 2)', dx=-38, dy=-8), text((8, 3), '(8, 3)', dx=-38, dy=-9)])

# --- Step 5: N = 300 * 2^(t/4), drawn in hundreds
f = graph(-1.5, 9.9, -1.7, 14.6, 30, 15, plain=True,
    alt='a growth curve with time t in hours on the horizontal axis and the number of bacteria N on the vertical axis; the curve passes through (0, 300), (4, 600) and (8, 1,200), so the number doubles every 4 hours',
    curves=[dict(a=3, b=2, k=4, x0=0, x1=8.8)],
    points=[dot((0, 3)), dot((4, 6)), dot((8, 12))],
    ticks=ticks((2, 4, 6, 8), (3, 6, 9, 12), ymul=100))
f['labels'] = [text((f['xmax'], 0), 't (hours)', dx=-50, dy=-8, cls='note'), text((0, f['ymax']), 'N (bacteria)', dx=9, dy=9, cls='note'),
               text((0, 3), '(0, 300)', dx=9, dy=14), text((4, 6), '(4, 600)', dx=9, dy=13), text((8, 12), '(8, 1,200)', dx=-74, dy=-3)]
FIGS['s5'] = f

# --- Practice 3: a rectangle with sides root 75 and root 27 (drawn in proportion, 5 to 3)
L_, W_ = 8.66, 5.196
FIGS['p3'] = dict(box=[-0.9, -1.3, L_ + 2.2, W_ + 0.7], w=330, h=215,
    alt='a rectangle whose length is labeled the square root of 75 and whose width is labeled the square root of 27',
    polys=[dict(pts=[[0, 0], [L_, 0], [L_, W_], [0, W_]], cls='shade')],
    segs=[dict(a=[0, 0], b=[L_, 0]), dict(a=[L_, 0], b=[L_, W_]), dict(a=[L_, W_], b=[0, W_]), dict(a=[0, W_], b=[0, 0])],
    rights=[dict(at=[0, 0], a=[L_, 0], b=[0, W_], s=8), dict(at=[L_, 0], a=[0, 0], b=[L_, W_], s=8),
            dict(at=[L_, W_], a=[0, W_], b=[L_, 0], s=8), dict(at=[0, W_], a=[0, 0], b=[L_, W_], s=8)],
    sides=[dict(a=[0, 0], b=[L_, 0], t='√75', off=-15), dict(a=[L_, 0], b=[L_, W_], t='√27', off=-22)])

# --- Challenge 3: y = 2 * 3^x through (0, 2) and (2, 18)
FIGS['c3'] = graph(-1.7, 3.3, -3, 24.5, 62, 9,
    alt='an exponential curve in the coordinate plane that stays just above the x-axis on the left, crosses the y-axis at (0, 2), and rises steeply through the point (2, 18)',
    curves=[dict(a=2, b=3, x0=-1.7, x1=2.25)],
    points=[dot((0, 2)), dot((2, 18))],
    ticks=ticks((-1, 1, 2, 3), (6, 12, 18)),
    labels=[text((0, 2), '(0, 2)', dx=-46, dy=-7), text((2, 18), '(2, 18)', dx=-52, dy=-3)])

# exponential and logarithm curves for the shell's coordinate-figure renderer, which has only straight lines
CURVES_JS = r"""    (o.curves || []).forEach(function(c) {
        var d = '', pen = false, n = 400;
        var x0 = c.x0 == null ? xmin : c.x0, x1 = c.x1 == null ? xmax : c.x1;
        for (var k = 0; k <= n; k++) {
            var x = x0 + (x1 - x0) * k / n, y;
            if (c.log) y = Math.log(x) / Math.log(c.log);            /* y = log base c.log of x */
            else y = c.a * Math.pow(c.b, x / (c.k || 1));            /* y = a * b^(x/k) */
            if (!isFinite(y) || y < ymin - 1e-9 || y > ymax + 1e-9) { pen = false; continue; }
            d += (pen ? ' L' : ' M') + X(x).toFixed(1) + ',' + Y(y).toFixed(1); pen = true;
        }
        s += '<path class="' + (c.cls || 'ln') + '" d="' + d + '"/>';
    });
"""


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

    # the coordinate-figure renderer: curves, and an option to leave off the x, y and O labels
    swap("""    if (ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(xmax) - 2)""",
         """    if (!o.plain && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(xmax) - 2)""")
    swap("""    if (xmin <= 0 && xmax >= 0) s += '<text class="it" x="' + (X(0) + 7)""",
         """    if (!o.plain && xmin <= 0 && xmax >= 0) s += '<text class="it" x="' + (X(0) + 7)""")
    swap("""    if (xmin <= 0 && xmax >= 0 && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(0) - 12)""",
         """    if (!o.plain && xmin <= 0 && xmax >= 0 && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(0) - 12)""")
    swap("    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)",
         CURVES_JS + "    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)")
    # the tutor report has no style for the axes or for the second curve color
    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}')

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

    # on a phone, tighter cells let the table of exponential and logarithmic forms fit the screen
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } .tbl-wrap table.cases td { padding: 9px 5px; font-size: 14px; } }')

    # keeps two stacked fractions on neighbouring lines from touching, in the page and in the tutor report
    # (a margin below a formula would lift it off the line of text)
    swap('.nw { white-space: nowrap; }', '.nw { white-space: nowrap; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }')
    swap('.nw{white-space:nowrap}', '.nw{white-space:nowrap}mjx-container[jax="SVG"] > svg{margin-top:4px}')

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>Rules for exponents, radicals and logarithms</h2>')
    swap('>1. Triangle Rules</button>', '>1. The Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; EXPONENTS, RADICALS, LOGARITHMS')
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>',
        nw(r'<p>The main idea behind these rules is simple: <strong>an exponent counts factors, and a root or a logarithm undoes a power.</strong> '
           r'Start from $2^3 = 8$. The cube root of $8$ gives back the base, $2$, and the logarithm $\log_2 8$ gives back the exponent, $3$. '
           r'A fractional exponent, a radical and a logarithm are three ways to write facts about powers, and many questions get easier once you move from one form to another. '
           r'Each question asks you to notice which form you have been given, then choose the form that makes the answer easier to see.</p>'))
    n_extra = len(STEPS) - 1 - LAST_STARRED_STEP_INDEX
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next %s cover rules that come up less often.' : '')"
         % (LAST_STARRED_STEP_INDEX, {2: 'two', 3: 'three'}[n_extra]))
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         'There is no time limit here. Each answer is a number. You can enter a fraction as 5/2 or as 2.5; both are accepted.')

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    n_figs = sum(1 for q in GAUNTLET if q.get('fig'))
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>Ten ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end, '
           'and %s a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           'Before you compute, note what the question asks for: an equivalent expression, the value of an exponent, a solution or a value of a model. '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. These questions can be worked by hand, and the calculator can help you check a value or test an answer choice. '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'
           % {1: 'one includes', 2: 'two include', 3: 'three include'}[n_figs]))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        '<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
        'Each is a rule you already have, paired with a second idea (an exponent split into two factors, a fractional power to undo, a model built from two points on a graph, '
        'a logarithm inside a logarithm, a logarithm equation that leads to a quadratic equation, a denominator with two terms). Work each one, then check it right away. '
        'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
        'the ones marked <em>extra</em> lean on the unstarred rules or on a note.</p>')

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)',
        '(Shape: “When an equation has powers with different bases, I ______ before I solve.”)')
    swap('the next time a triangle shows up', 'the next time an exponent, a radical or a logarithm shows up')
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For more practice with the exponent laws and with growth and decay models, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-7-Exponents-and-Exponential-Models.html" ' + LINK + '>SAT Math: Exponents and Exponential Models &#8594;</a>. '
        'For factoring the quadratic equations that radical equations lead to, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html" ' + LINK + '>SAT Math: Quadratics &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For other ACT Math topics, see '
        '<a href="' + SITE + 'test-prep/act/ACT-Math-Algebra-and-Functions.html" ' + LINK + '>ACT Math: Algebra and Functions &#8594;</a>, '
        '<a href="' + SITE + 'test-prep/act/ACT-Math-Trigonometry.html" ' + LINK + '>ACT Math: Trigonometry &#8594;</a> and '
        '<a href="' + SITE + 'test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html" ' + LINK + '>ACT Math: Complex Numbers, Matrices and Vectors &#8594;</a></p>\n'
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
