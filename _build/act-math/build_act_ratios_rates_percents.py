#!/usr/bin/env python3
"""Builds ACT-Math-Ratios-Rates-and-Percents.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_ratios_rates_percents.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_statistics_data.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_ratios_rates_percents.py imports this file and recomputes the answer key, the tables and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - the tape diagram, the blueprint, the price bars, the two variation graphs and the trip graph are drawn by the
    shell's geometry-figure renderer from the data lists below, so a figure and the numbers in its question cannot
    drift apart; the page and the tutor report get a style for the second fill color and the grid lines;
  - the enrollment table and the variation table are written from the same data lists.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Ratios, Rates and Percents'
KEY = 'act-ratios-rates-percents-sheet:rule'


SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'
FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'          # one formula; \$ inside it is a dollar sign, not the end


def link(path, text):
    return '<a href="%s%s" %s>%s &#8594;</a>' % (SITE, path, LINK, text)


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




def vtab(head, rows):
    """A small bordered table inside a question. The shell styles .vtab on the page and in the tutor report."""
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr><th>%s</th>%s</tr>' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in rows)
    return '<table class="vtab"><tr>%s</tr>%s</table>' % (h, b)


def m(v):
    """A number as math text."""
    return '$%s$' % v


# ───────────────────────── Data behind the tables and figures ─────────────────────────
BEADS = dict(a=3, b=5, total=40, names=('gold', 'green'))                                    # Rule 1: tape diagram
PLAN = dict(w=9, h=6, scale_in=2, scale_ft=5)                                                # step 2: blueprint, 2 inches = 5 feet
PRICE = dict(old=80, new=100)                                                                # Rule 5: price bars
ENROLL = dict(years=['2021', '2022', '2023', '2024'], students=[450, 480, 552, 540])         # practice 5
VAR = dict(x=[2, 4, 6], direct=[5, 10, 15], inverse=[12, 6, 4])                              # Rule 8: y = 2.5x and y = 24/x
TRIP = dict(pts=[(0, 0), (2, 30), (3, 30), (5, 70)], xmax=5, ymax=70, ystep=10)              # challenge 3: hours, miles from home


def enroll_table():
    return vtab(['Year'] + ENROLL['years'], [['Students'] + [m(v) for v in ENROLL['students']]])


def var_table():
    return table(['Value of $x$', '$y$ in the direct variation', '$y$ in the inverse variation'], [[m(x_), m(d_), m(i_)] for x_, d_, i_ in zip(VAR['x'], VAR['direct'], VAR['inverse'])])


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Ratios, rates and percents appear across the ACT Math test, and most often in the Integrating Essential Skills '
    r'reporting category, which ACT lists at $20$ percent of the scored math questions. The description that ACT publishes for that category '
    r'names rates and percentages and proportional relationships. This sheet covers six skills that these questions use most: ratios, '
    r'proportions and unit rates, unit conversion, percent of a number, percent change, and distance, rate and time. Four less common skills '
    r'complete the list: percent changes in a row, direct and inverse variation, working together, and mixtures. ACT states that knowledge of basic formulas is assumed, '
    r'so the starred rules are worth knowing from memory. As you practice, start by identifying the question type. Then decide which two '
    r'quantities are being compared, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Ratios: part to part and part to whole',
           r'A ratio compares two quantities. A ratio of $3 : 5$ says that for every $3$ of one thing there are $5$ of the other. '
           r'It does not say how many there are in all until you know the total or the size of one part.',
           '<div class="fbox">\n'
           + frow('parts', r'a ratio of $a : b$ splits the total into $a + b$ equal parts')
           + frow('part to whole', r'the first quantity is $\dfrac{a}{a + b}$ of the total, and the second is $\dfrac{b}{a + b}$ of the total')
           + frow('one part', r'$\text{one part} = \dfrac{\text{total}}{\text{number of parts}}$')
           + frow('three quantities', r'a ratio of $a : b : c$ works the same way, with $a + b + c$ parts')
           + frow('same ratio', r'multiplying or dividing every term by the same number does not change a ratio, so $6 : 10$ is the same ratio as $3 : 5$')
           + '</div>\n'
           + figslot('r_tape')
           + ex('A', r'The ratio of gold beads to green beads in a jar is $3 : 5$, and the jar holds $40$ beads. There are $3 + 5 = 8$ parts, so one part is $\dfrac{40}{8} = 5$ beads. The jar holds $3 \cdot 5 = 15$ gold beads and $5 \cdot 5 = 25$ green beads.')
           + ex('B', r'In the same jar, the gold beads are $\dfrac{3}{8}$ of the total, not $\dfrac{3}{5}$. As a percent, $\dfrac{3}{8} = 0.375 = 37.5\%$ of the beads are gold.')
           + ex('C', r'The ratio of adults to children on a field trip is $3 : 11$, and there are $12$ adults. One part is $\dfrac{12}{3} = 4$ people, so there are $11 \cdot 4 = 44$ children.')
           + ex('D', r'A paint color mixes blue, yellow and white paint in the ratio $4 : 3 : 1$. For $24$ quarts of the color there are $4 + 3 + 1 = 8$ parts, and one part is $\dfrac{24}{8} = 3$ quarts. The mix uses $12$ quarts of blue, $9$ quarts of yellow and $3$ quarts of white.')
           + ex('E', r'A team’s wins and losses are in the ratio $7 : 4$, and the team won $12$ more games than it lost. The difference is $7 - 4 = 3$ parts, so one part is $\dfrac{12}{3} = 4$ games. The team won $7 \cdot 4 = 28$ games and lost $4 \cdot 4 = 16$.')
           + note(r'Find the size of one part first. Once you know it, every other quantity in the question is one multiplication away.'))
    + rule(2, 'Proportions and unit rates',
           r'Two equal ratios form a proportion. Write the same units in the same places on both sides, then cross-multiply. '
           r'A unit rate is the amount for one unit, such as the price of one item, and it is often the quickest route.',
           '<div class="fbox">\n'
           + frow('proportion', r'if $\dfrac{a}{b} = \dfrac{c}{d}$, then $ad = bc$')
           + frow('unit rate', 'divide to find the amount for one: dollars per pound, miles per gallon, pages per minute')
           + frow('scale', 'on a map, a blueprint or a model, every length is multiplied by the same number')
           + frow('units', 'label both ratios. The same unit goes across the top, and the same unit goes across the bottom')
           + frow('check', 'more items should cost more, and a longer trip should take more gas. If your answer moves the other way, the proportion is upside down')
           + '</div>\n'
           + ex('A', r'Solve $\dfrac{x}{12} = \dfrac{15}{20}$. Cross-multiply: $20x = 12 \cdot 15 = 180$, so $x = 9$.')
           + ex('B', r'Eight notebooks cost $\$14$. One notebook costs $\dfrac{14}{8} = 1.75$ dollars, so $20$ notebooks cost $20 \cdot 1.75 = 35$ dollars.')
           + ex('C', r'A recipe uses $2.5$ cups of flour to make $30$ cookies. For $72$ cookies, set up cups over cookies on both sides: $\dfrac{2.5}{30} = \dfrac{x}{72}$. Then $30x = 2.5 \cdot 72 = 180$, so $x = 6$ cups.')
           + ex('D', r'A $12$-ounce box of cereal costs $\$3.00$, and an $18$-ounce box costs $\$4.14$. The unit prices are $\dfrac{3.00}{12} = 0.25$ dollars per ounce and $\dfrac{4.14}{18} = 0.23$ dollars per ounce. The larger box costs less per ounce.')
           + ex('E', r'A model car is built at a scale of $1 : 24$. The real car is $180$ inches long, so the model is $\dfrac{180}{24} = 7.5$ inches long.')
           + note(r'A proportion fits a situation of the form “so much for each one.” If a ride costs a flat fee plus an amount per mile, doubling the miles does not double the cost, and a proportion does not apply.'))
    + rule(3, 'Unit conversion',
           r'To change units, multiply by a fraction that equals $1$, with the unit you want on top and the unit you have on the bottom. '
           r'The old unit cancels, and the amount itself does not change.',
           '<div class="fbox">\n'
           + frow('conversion factor', r'$12$ inches is the same length as $1$ foot, so the fraction $\dfrac{12 \text{ inches}}{1 \text{ foot}}$ equals $1$')
           + frow('a chain', 'use one factor for each unit that changes, and cancel as you go')
           + frow('a rate', 'a rate has two units. Convert the top unit and the bottom unit one at a time')
           + frow('area', r'square units use the factor twice: $1$ square yard is $3 \cdot 3 = 9$ square feet, and $1$ square foot is $12 \cdot 12 = 144$ square inches')
           + frow('worth knowing', r'$12$ inches in a foot, $3$ feet in a yard, $5{,}280$ feet in a mile, $60$ seconds in a minute, $60$ minutes in an hour')
           + '</div>\n'
           + ex('A', r'To convert $6.5$ feet to inches, multiply by $12$ inches per foot: $6.5 \cdot 12 = 78$ inches.')
           + ex('B', r'To convert $54$ inches to yards, divide by $12$ to get feet and by $3$ to get yards: $\dfrac{54}{12} = 4.5$ feet, and $\dfrac{4.5}{3} = 1.5$ yards.')
           + ex('C', r'A car travels at $60$ miles per hour. In one hour it covers $60 \cdot 5{,}280 = 316{,}800$ feet, and one hour is $60 \cdot 60 = 3{,}600$ seconds. Its speed is $\dfrac{316{,}800}{3{,}600} = 88$ feet per second.')
           + ex('D', r'A room is $12$ feet by $15$ feet, so its area is $12 \cdot 15 = 180$ square feet. One square yard is $9$ square feet, so the area is $\dfrac{180}{9} = 20$ square yards.')
           + ex('E', r'A race is $10$ kilometers long, and the question states that $1$ kilometer is about $0.62$ mile. The race is about $10 \cdot 0.62 = 6.2$ miles long.')
           + note(r'Check the size of your answer. A length has fewer yards than feet, and more inches than feet. If the number moved the other way, the factor is upside down. A conversion that is less familiar, such as kilometers to miles, is usually given in the question.'))
    + rule(4, 'Percent of: translate the sentence',
           r'Percent means “per hundred.” Most percent questions are one sentence with three numbers: a part, a percent and a whole. '
           r'Read “of” as times and “is” as equals, and write the percent as a decimal.',
           '<div class="fbox">\n'
           + frow('the sentence', r'$\text{part} = \text{percent} \cdot \text{whole}$')
           + frow('find the part', 'multiply the whole by the percent, written as a decimal')
           + frow('find the percent', 'divide the part by the whole, then move the decimal point two places to the right')
           + frow('find the whole', 'divide the part by the percent, written as a decimal')
           + frow('percent to decimal', r'$35\% = 0.35$, $4\% = 0.04$, $150\% = 1.5$ and $0.5\% = 0.005$')
           + '</div>\n'
           + ex('A', r'What is $35\%$ of $80$? Multiply: $0.35 \cdot 80 = 28$.')
           + ex('B', r'$18$ is what percent of $72$? Divide the part by the whole: $\dfrac{18}{72} = 0.25 = 25\%$.')
           + ex('C', r'$45$ is $60\%$ of what number? Divide the part by the percent: $\dfrac{45}{0.60} = 75$.')
           + ex('D', r'A team won $21$ of its $28$ games. It won $\dfrac{21}{28} = 0.75 = 75\%$ of its games, and it lost the other $25\%$.')
           + ex('E', r'The sales tax on a $\$45$ purchase is $8\%$. The tax is $0.08 \cdot 45 = 3.60$ dollars, and the total is $45 + 3.60 = 48.60$ dollars.')
           + ex('F', r'A percent can be more than $100$. To find $150\%$ of $64$, multiply: $1.5 \cdot 64 = 96$.')
           + note(r'“Percent of” and “percent greater than” are different phrases. The number that is $120\%$ of $50$ is $60$. The number that is $120\%$ greater than $50$ is $50 + 60 = 110$.'))
    + rule(5, 'Percent change and the multiplier',
           r'A percent change compares the amount of change with the original value. A multiplier makes the change in one step: '
           r'to raise a number by $20\%$, multiply it by $1.20$, and to lower it by $20\%$, multiply it by $0.80$.',
           '<div class="fbox">\n'
           + frow('percent change', r'the change divided by the original value, written as a percent: $\text{percent change} = \dfrac{\text{new} - \text{original}}{\text{original}}$')
           + frow('increase', r'to increase by $r\%$, multiply by $1 + \dfrac{r}{100}$')
           + frow('decrease', r'to decrease by $r\%$, multiply by $1 - \dfrac{r}{100}$')
           + frow('working backward', 'divide the new value by the multiplier to get the original value')
           + frow('everyday words', 'tax, tip and markup are increases. Discount and sale are decreases')
           + '</div>\n'
           + figslot('r_bars')
           + ex('A', r'A price rises from $\$80$ to $\$100$. The change is $100 - 80 = 20$ dollars, and $\dfrac{20}{80} = 0.25$, so the price rose by $25\%$.')
           + ex('B', r'The price then falls from $\$100$ back to $\$80$. The change is still $20$ dollars, but now the original value is $100$: $\dfrac{20}{100} = 0.20$, a decrease of $20\%$.')
           + ex('C', r'A $\$60$ jacket is marked $15\%$ off. The multiplier is $1 - 0.15 = 0.85$, and the sale price is $0.85 \cdot 60 = 51$ dollars.')
           + ex('D', r'A meal costs $\$32$, and the customer adds an $18\%$ tip. The multiplier is $1.18$, and the total is $1.18 \cdot 32 = 37.76$ dollars.')
           + ex('E', r'After a $25\%$ increase, a club has $450$ members. The number before the increase was $\dfrac{450}{1.25} = 360$.')
           + ex('F', r'A coat costs $\$63$ after a $30\%$ discount. The multiplier was $0.70$, so the original price was $\dfrac{63}{0.70} = 90$ dollars.')
           + note(r'A percent change is measured against the original value. Examples A and B describe the same $\$20$ change, and the percents differ because the starting values differ.'))
    + rule(6, 'Distance, rate and time',
           r'Distance equals rate times time. The same pattern fits any steady rate, such as pages per minute or gallons per hour. '
           r'For a trip with more than one part, the average speed is the total distance divided by the total time.',
           '<div class="fbox">\n'
           + frow('the formula', r'$d = rt$, so $r = \dfrac{d}{t}$ and $t = \dfrac{d}{r}$')
           + frow('average speed', r'$\text{average speed} = \dfrac{\text{total distance}}{\text{total time}}$')
           + frow('units', 'miles per hour times hours gives miles. Check that the time units match before you multiply')
           + frow('other rates', 'amount of work equals rate times time: pages printed, gallons pumped, rooms painted')
           + frow('hours and minutes', r'a time of $2.5$ hours is $2$ hours $30$ minutes, because $0.5 \cdot 60 = 30$')
           + '</div>\n'
           + ex('A', r'A train travels $195$ miles in $3$ hours. Its average speed is $\dfrac{195}{3} = 65$ miles per hour.')
           + ex('B', r'At $52$ miles per hour, a trip of $182$ miles takes $\dfrac{182}{52} = 3.5$ hours, which is $3$ hours $30$ minutes.')
           + ex('C', r'A cyclist rides $30$ miles in the first $2$ hours and $18$ miles in the next $2$ hours. The average speed for the ride is $\dfrac{30 + 18}{2 + 2} = \dfrac{48}{4} = 12$ miles per hour.')
           + ex('D', r'A driver goes $120$ miles to a city at $60$ miles per hour and returns at $40$ miles per hour. The times are $\dfrac{120}{60} = 2$ hours and $\dfrac{120}{40} = 3$ hours. The average speed for the round trip is $\dfrac{240}{5} = 48$ miles per hour, not $50$.')
           + ex('E', r'A printer prints $24$ pages per minute. A job of $300$ pages takes $\dfrac{300}{24} = 12.5$ minutes.')
           + note(r'In Example D the slower part of the trip takes more time, so it counts for more. When the two distances are equal, the average speed is closer to the slower speed.'))
    + rule(7, 'Percent changes in a row',
           r'When one percent change follows another, the second change applies to the new amount, not to the original. '
           r'Multiply the multipliers. Adding the percents gives a different number.',
           '<div class="fbox">\n'
           + frow('two changes', r'up $20\%$ and then up $10\%$ is $1.20 \cdot 1.10 = 1.32$, an increase of $32\%$')
           + frow('up, then down', r'up $10\%$ and then down $10\%$ is $1.10 \cdot 0.90 = 0.99$, a decrease of $1\%$. The two changes do not cancel')
           + frow('any order', r'a discount and a tax can be applied in either order: $0.80 \cdot 1.05 = 1.05 \cdot 0.80$')
           + frow('repeated change', r'the same change $n$ times uses the multiplier $n$ times')
           + '</div>\n'
           + ex('A', r'A $\$200$ price goes up $10\%$, and then the new price goes up $10\%$ again. The final price is $200 \cdot 1.1 \cdot 1.1 = 242$ dollars, an increase of $21\%$, not $20\%$.')
           + ex('B', r'A stock price falls $50\%$ and then rises $50\%$. The multipliers give $0.5 \cdot 1.5 = 0.75$, so the price ends $25\%$ below where it started.')
           + ex('C', r'A store takes $40\%$ off a price and then an additional $25\%$ off the sale price. The multipliers give $0.60 \cdot 0.75 = 0.45$. The customer pays $45\%$ of the first price, which is $55\%$ off, not $65\%$ off.')
           + ex('D', r'A $\$50$ item is $20\%$ off, and a $6\%$ sales tax is added to the sale price. The total is $50 \cdot 0.80 \cdot 1.06 = 42.40$ dollars.')
           + ex('E', r'A town’s population grows $5\%$ each year for $3$ years. The overall multiplier is $1.05 \cdot 1.05 \cdot 1.05 = 1.157625$, an increase of about $15.8\%$, a little more than $15\%$.')
           + note(r'A percent change is always a percent of the current amount. After a decrease, the next percent is taken from a smaller number. After an increase, it is taken from a larger one.'),
           star=False)
    + rule(8, 'Direct and inverse variation',
           r'Two quantities vary directly when their ratio stays the same. They vary inversely when their product stays the same. '
           r'In both cases one known pair of values gives the constant $k$, and the constant gives every other pair.',
           '<div class="fbox">\n'
           + frow('direct variation', r'$y = kx$. When $x$ doubles, $y$ doubles. The graph is a line through the origin')
           + frow('inverse variation', r'$y = \dfrac{k}{x}$, which is the same as $xy = k$. When $x$ doubles, $y$ is cut in half')
           + frow('with a square', r'“$y$ varies directly as the square of <span class="nw">$x$”</span> means $y = kx^2$')
           + frow('more than one variable', r'“$z$ varies directly as $x$ and inversely as <span class="nw">$y$”</span> means $z = \dfrac{kx}{y}$')
           + frow('the method', r'substitute the known pair to find $k$, write the equation, then substitute the new value')
           + '</div>\n'
           + figslot('r_var')
           + ex('A', r'$y$ varies directly as $x$, and $y = 18$ when $x = 6$. Then $k = \dfrac{18}{6} = 3$, so $y = 3x$. When $x = 10$, $y = 3 \cdot 10 = 30$.')
           + ex('B', r'$y$ varies inversely as $x$, and $y = 8$ when $x = 6$. Then $k = 8 \cdot 6 = 48$, so $y = \dfrac{48}{x}$. When $x = 16$, $y = \dfrac{48}{16} = 3$.')
           + ex('C', r'The distance $d$, in feet, that a dropped object falls varies directly as the square of the time $t$, in seconds. An object falls $64$ feet in $2$ seconds, so $64 = k \cdot 2^2$ and $k = 16$. In $5$ seconds it falls $16 \cdot 5^2 = 400$ feet.')
           + ex('D', r'The time needed to fill a pool varies inversely as the number of pumps. With $4$ pumps the pool fills in $9$ hours, so $k = 4 \cdot 9 = 36$. With $6$ pumps it fills in $\dfrac{36}{6} = 6$ hours.')
           + ex('E', r'$z$ varies directly as $x$ and inversely as $y$, and $z = 10$ when $x = 4$ and $y = 2$. Then $10 = \dfrac{4k}{2}$, so $k = 5$. When $x = 9$ and $y = 15$, $z = \dfrac{5 \cdot 9}{15} = 3$.')
           + note(r'A table shows which kind of variation it is. In the table below, the quotient $\dfrac{y}{x}$ is $2.5$ in every row for the direct variation, and the product $xy$ is $24$ in every row for the inverse variation.')
           + var_table(),
           star=False)
    + rule(9, 'Working together',
           r'When two people or machines work on the same job at the same time, their rates add. Their times do not add. '
           r'Write each rate as the part of the job that is finished in one unit of time.',
           '<div class="fbox">\n'
           + frow('one worker', r'a job that takes $a$ hours is done at a rate of $\dfrac{1}{a}$ of the job per hour')
           + frow('working together', r'$\dfrac{1}{a} + \dfrac{1}{b} = \dfrac{1}{t}$, where $t$ is the time for the job when both work')
           + frow('shortcut for two', r'$t = \dfrac{ab}{a + b}$')
           + frow('filling and draining', 'a drain works against a pipe, so its rate is subtracted')
           + frow('a check', 'the time together is shorter than the shorter of the two times')
           + '</div>\n'
           + ex('A', r'One hose fills a pool in $6$ hours, and a second hose fills it in $3$ hours. In one hour they fill $\dfrac{1}{6} + \dfrac{1}{3} = \dfrac{1}{2}$ of the pool, so together they fill the pool in $2$ hours.')
           + ex('B', r'One printer finishes a job in $20$ minutes, and another finishes it in $30$ minutes. With the shortcut, the time together is $\dfrac{20 \cdot 30}{20 + 30} = \dfrac{600}{50} = 12$ minutes.')
           + ex('C', r'Two painters working together paint a house in $6$ days. One of them, working alone, takes $10$ days. The rate of the other is $\dfrac{1}{6} - \dfrac{1}{10} = \dfrac{1}{15}$ of the house per day, so that painter takes $15$ days alone.')
           + ex('D', r'A pipe fills a tank in $9$ hours, and an open drain empties the full tank in $18$ hours. With both open, the tank gains $\dfrac{1}{9} - \dfrac{1}{18} = \dfrac{1}{18}$ of its volume each hour, so it fills in $18$ hours.')
           + ex('E', r'One machine makes $40$ parts per hour, and another makes $60$ parts per hour. Together they make $40 + 60 = 100$ parts per hour, so an order of $450$ parts takes $\dfrac{450}{100} = 4.5$ hours.')
           + note('Example E gives the rates directly, so they are added as they are. When a question gives times, as in Examples A to D, turn each time into a rate first.'),
           star=False)
    + rule(10, 'Mixtures',
           r'A mixture question tracks two amounts: the total, and the part of it that is the ingredient the question asks about, such as salt, acid or juice. '
           r'When two mixtures are combined, the amounts of the ingredient add and the totals add. The percents do not add.',
           '<div class="fbox">\n'
           + frow('amount of the ingredient', 'the percent, written as a decimal, times the total amount of the mixture')
           + frow('combining two mixtures', 'add the amounts of the ingredient, add the totals, then divide')
           + frow('adding water', 'the amount of the ingredient stays the same, and the total goes up')
           + frow('an unknown amount', r'call it $x$, and set the ingredient before mixing equal to the ingredient after mixing')
           + frow('a check', 'the percent of the mixture is between the two starting percents')
           + '</div>\n'
           + ex('A', r'A batch of $40$ kilograms of a $15\%$ salt solution contains $0.15 \cdot 40 = 6$ kilograms of salt.')
           + ex('B', r'A chemist mixes $10$ liters of a $20\%$ acid solution with $30$ liters of a $40\%$ acid solution. The acid is $0.20 \cdot 10 + 0.40 \cdot 30 = 14$ liters, and the total is $10 + 30 = 40$ liters. The mixture is $\dfrac{14}{40} = 35\%$ acid.')
           + ex('C', r'A pitcher holds $9$ liters of a drink that is $40\%$ juice, and $3$ liters of water are added. The juice is still $0.40 \cdot 9 = 3.6$ liters, and the total is now $9 + 3 = 12$ liters. The drink is $\dfrac{3.6}{12} = 30\%$ juice.')
           + ex('D', r'How many liters of a $50\%$ acid solution should be added to $10$ liters of a $20\%$ acid solution to make a $30\%$ acid solution? Call the amount $x$. The acid gives $0.20 \cdot 10 + 0.50x = 0.30(10 + x)$, which is $2 + 0.5x = 3 + 0.3x$. Then $0.2x = 1$, so $x = 5$ liters.')
           + ex('E', r'A store mixes $6$ pounds of peanuts that cost $\$3$ per pound with $4$ pounds of cashews that cost $\$8$ per pound. The mixture costs $6 \cdot 3 + 4 \cdot 8 = 50$ dollars for $10$ pounds, which is $\dfrac{50}{10} = 5$ dollars per pound.')
           + note('The percent of a mixture is a weighted average of the starting percents. It is closer to the percent of the larger amount, as in Example B.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'using a part-to-part ratio as a fraction of the whole', r'With gold beads and green beads in the ratio $3 : 5$, the gold beads are $\dfrac{3}{8}$ of the jar, not $\dfrac{3}{5}$. The denominator is the total number of parts, $3 + 5$.')
    + mistake(2, 'putting the units in different places', r'Eight notebooks cost $\$14$. For the cost of $20$ notebooks, $\dfrac{8}{14} = \dfrac{20}{x}$ keeps notebooks on top on both sides and gives $x = 35$. The setup $\dfrac{8}{14} = \dfrac{x}{20}$ mixes the units and gives about $11.43$, less than the cost of $8$ notebooks.')
    + mistake(3, 'using a conversion factor upside down', r'$54$ inches is $\dfrac{54}{36} = 1.5$ yards, not $54 \cdot 36 = 1{,}944$ yards. A yard is longer than an inch, so the number of yards has to be smaller.')
    + mistake(4, 'converting an area with the length factor', r'An area of $180$ square feet is $\dfrac{180}{9} = 20$ square yards, not $\dfrac{180}{3} = 60$. A square yard is $3$ feet on each side, so it holds $9$ square feet.')
    + mistake(5, 'dividing by the new value in a percent change', r'A price that rises from $\$80$ to $\$100$ rises by $\dfrac{20}{80} = 25\%$, not by $\dfrac{20}{100} = 20\%$. Divide by the value you started from.')
    + mistake(6, 'undoing a percent increase by subtracting the same percent', r'A club has $450$ members after a $25\%$ increase. The earlier number is $\dfrac{450}{1.25} = 360$, not $450 - 0.25 \cdot 450 = 337.5$. The $25\%$ was a percent of the earlier number, not of $450$.')
    + mistake(7, 'averaging two speeds', r'Driving $120$ miles at $60$ miles per hour and $120$ miles at $40$ miles per hour gives an average speed of $\dfrac{240}{5} = 48$ miles per hour, not $50$. Use the total distance and the total time.')
    + mistake(8, 'adding the percents of two changes', r'Two increases of $10\%$ in a row multiply to $1.1 \cdot 1.1 = 1.21$, an increase of $21\%$, not $20\%$. The second increase is taken on the larger amount.')
    + mistake(9, 'adding the times of two workers', r'Two hoses that fill a pool in $6$ hours and in $3$ hours fill it together in $2$ hours, not in $6 + 3 = 9$ hours. Add the rates: $\dfrac{1}{6} + \dfrac{1}{3} = \dfrac{1}{2}$ of the pool per hour. Working together takes less time than either hose takes alone.')
    + mistake(10, 'averaging the percents of two mixtures', r'Mixing $10$ liters of a $20\%$ acid solution with $30$ liters of a $40\%$ acid solution gives a $35\%$ solution, not a $30\%$ solution. The acid is $2 + 12 = 14$ liters out of $40$ liters. The two percents count equally only when the two amounts are equal.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Ratios: part to part and part to whole',
         rule=r'a ratio of $a : b$ makes $a + b$ equal parts &nbsp;·&nbsp; $\text{one part} = \dfrac{\text{total}}{\text{number of parts}}$',
         say='Count the parts, then find the size of one part. Every quantity in the question is a number of parts.',
         prob=r'A fruit drink mixes juice and sparkling water in the ratio $2 : 7$. How many ounces of juice are in $63$ ounces of the drink? How many more ounces of sparkling water than juice does it contain?',
         sol=r'<strong>Given:</strong> a ratio of $2 : 7$, juice to sparkling water, and $63$ ounces in all.<br><strong>Step 1: count the parts.</strong> $2 + 7 = 9$ parts.<br><strong>Step 2: find one part.</strong> $\dfrac{63}{9} = 7$ ounces.<br><strong>Step 3: find the juice.</strong> $2 \cdot 7 = 14$ ounces.<br><strong>Step 4: find the difference.</strong> The sparkling water is $7 \cdot 7 = 49$ ounces, which is $49 - 14 = 35$ ounces more than the juice. A shortcut: the difference is $7 - 2 = 5$ parts, and $5 \cdot 7 = 35$.',
         trap=r'Taking $\dfrac{2}{7}$ of $63$, which gives $18$ ounces of juice. The ratio $2 : 7$ compares the juice with the sparkling water, not with the whole drink. The juice is $\dfrac{2}{9}$ of the drink.',
         micro=dict(q=r'The ratio of cars to trucks in a parking lot is $5 : 3$, and the lot holds $96$ vehicles. The number of trucks is', accept=['36'],
                    exp=r'There are $5 + 3 = 8$ parts, and one part is $\dfrac{96}{8} = 12$ vehicles. The trucks are $3 \cdot 12 = 36$.')),
    dict(ess=True, name='Rule 2: Proportions and unit rates',
         rule=r'if $\dfrac{a}{b} = \dfrac{c}{d}$, then $ad = bc$ &nbsp;·&nbsp; a scale multiplies every length by the same number',
         say='Find what one inch on the drawing stands for. Then each length is one multiplication.',
         fig='s2',
         prob=r'The blueprint above shows a rectangular room. On the blueprint, $2$ inches represents $5$ feet. What are the actual length and width of the room, in feet? What is the actual area of the room, in square feet?',
         sol=r'<strong>Given:</strong> a blueprint that is $9$ inches by $6$ inches, and a scale of $2$ inches to $5$ feet.<br><strong>Step 1: find the unit rate.</strong> One inch represents $\dfrac{5}{2} = 2.5$ feet.<br><strong>Step 2: convert the length.</strong> $9 \cdot 2.5 = 22.5$ feet.<br><strong>Step 3: convert the width.</strong> $6 \cdot 2.5 = 15$ feet.<br><strong>Step 4: find the area.</strong> $22.5 \cdot 15 = 337.5$ square feet.',
         trap=r'Finding the area on the blueprint, $9 \cdot 6 = 54$ square inches, and multiplying it by $2.5$ to get $135$. The scale applies to lengths. Convert each length first, then multiply the lengths.',
         micro=dict(q=r'Six concert tickets cost $\$87$. At the same price per ticket, the cost, in dollars, of $10$ tickets is', accept=['145', '145.00'],
                    exp=r'One ticket costs $\dfrac{87}{6} = 14.50$ dollars, so $10$ tickets cost $10 \cdot 14.50 = 145$ dollars.')),
    dict(ess=True, name='Rule 3: Unit conversion',
         rule=r'multiply by a fraction that equals $1$ &nbsp;·&nbsp; a rate has two units: convert them one at a time',
         say='Write the units at each step. If the unit you want to remove does not cancel, the factor is upside down.',
         prob=r'A cyclist rides at a steady $22$ feet per second. What is this speed in miles per hour? Use the facts that $1$ mile is $5{,}280$ feet and $1$ hour is $3{,}600$ seconds.',
         sol=r'<strong>Given:</strong> a speed of $22$ feet per second, with $5{,}280$ feet in a mile and $3{,}600$ seconds in an hour.<br><strong>Step 1: convert the time unit.</strong> In one hour the cyclist rides $22 \cdot 3{,}600 = 79{,}200$ feet.<br><strong>Step 2: convert the distance unit.</strong> $\dfrac{79{,}200}{5{,}280} = 15$ miles.<br><strong>Step 3: state the rate.</strong> The speed is $15$ miles per hour.<br><strong>Check:</strong> $79{,}200$ is close to $80{,}000$, and $5{,}280$ is close to $5{,}000$. Since $\dfrac{80{,}000}{5{,}000} = 16$, an answer of $15$ is reasonable. ✓',
         trap=r'Multiplying by $5{,}280$ where the conversion calls for dividing. That gives a number in the hundreds of millions. A mile is much longer than a foot, so the number of miles is much smaller than the number of feet.',
         micro=dict(q=r'A rug has an area of $54$ square feet. Its area in square yards is', accept=['6'],
                    exp=r'One square yard is $3 \cdot 3 = 9$ square feet, so the area is $\dfrac{54}{9} = 6$ square yards.')),
    dict(ess=True, name='Rule 4: Percent of: translate the sentence',
         rule=r'$\text{part} = \text{percent} \cdot \text{whole}$ &nbsp;·&nbsp; “of” means times, “is” means equals',
         say='Name the part and the whole before you divide. The whole is the number that follows the word “of.”',
         prob=r'In a class of $32$ students, $24$ have a pet. What percent of the class has a pet? Of the $24$ students with a pet, $37.5\%$ have a cat. How many students have a cat?',
         sol=r'<strong>Given:</strong> $24$ of $32$ students have a pet, and $37.5\%$ of those $24$ have a cat.<br><strong>Step 1: find the percent.</strong> The part is $24$ and the whole is $32$: $\dfrac{24}{32} = 0.75 = 75\%$.<br><strong>Step 2: find the part.</strong> Now the whole is $24$: $0.375 \cdot 24 = 9$ students.<br><strong>Check:</strong> $37.5\%$ is a little more than one third, and one third of $24$ is $8$. ✓',
         trap=r'Dividing the whole by the part: $\dfrac{32}{24}$ is about $1.33$, or $133\%$. A part of a class cannot be more than $100\%$ of it. The whole goes in the denominator.',
         micro=dict(q=r'$42$ is $28\%$ of what number?', accept=['150'],
                    exp=r'Divide the part by the percent: $\dfrac{42}{0.28} = 150$.')),
    dict(ess=True, name='Rule 5: Percent change and the multiplier',
         rule=r'$\text{percent change}$ $= \dfrac{\text{new} - \text{original}}{\text{original}}$ &nbsp;·&nbsp; a $20\%$ decrease multiplies by $0.80$',
         say='Decide which value is the original before you divide. For the second part, the original is the price the sale starts from.',
         prob=r'A store buys a lamp for $\$40$ and sets its price at $\$58$. By what percent did the store mark up the lamp? During a sale, the store takes $20\%$ off the $\$58$ price. What is the sale price?',
         sol=r'<strong>Given:</strong> a cost of $40$ dollars, a price of $58$ dollars, and a sale of $20\%$ off the price.<br><strong>Step 1: find the change.</strong> $58 - 40 = 18$ dollars.<br><strong>Step 2: divide by the original.</strong> $\dfrac{18}{40} = 0.45$, a markup of $45\%$.<br><strong>Step 3: use a multiplier for the sale.</strong> $20\%$ off leaves $80\%$: $0.80 \cdot 58 = 46.40$ dollars.',
         trap=r'Dividing the change by the new value: $\dfrac{18}{58}$ is about $0.31$, or $31\%$. The markup is measured against the cost, $\$40$, which is where the price started.',
         micro=dict(q=r'After a $15\%$ discount, a bike costs $\$238$. The original price, in dollars, was', accept=['280', '280.00'],
                    exp=r'The multiplier for a $15\%$ discount is $0.85$. The original price was $\dfrac{238}{0.85} = 280$ dollars.')),
    dict(ess=True, name='Rule 6: Distance, rate and time',
         rule=r'$d = rt$ &nbsp;·&nbsp; $\text{average speed}$ $= \dfrac{\text{total distance}}{\text{total time}}$',
         say='Find the time for each part of the trip. The average speed needs the total time, and the question does not give it directly.',
         prob=r'A delivery van drives $180$ miles on a highway at $60$ miles per hour and then $40$ miles through a city at $20$ miles per hour. What is the van’s average speed for the whole trip?',
         sol=r'<strong>Given:</strong> $180$ miles at $60$ miles per hour, then $40$ miles at $20$ miles per hour.<br><strong>Step 1: find each time.</strong> Highway: $\dfrac{180}{60} = 3$ hours. City: $\dfrac{40}{20} = 2$ hours.<br><strong>Step 2: find the totals.</strong> The distance is $180 + 40 = 220$ miles, and the time is $3 + 2 = 5$ hours.<br><strong>Step 3: divide.</strong> $\dfrac{220}{5} = 44$ miles per hour.',
         trap=r'Averaging the two speeds: $\dfrac{60 + 20}{2} = 40$. The van spends $3$ hours at the faster speed and $2$ hours at the slower one, so the two speeds do not count equally.',
         micro=dict(q=r'A boat travels $45$ miles in $2.5$ hours. Its average speed, in miles per hour, is', accept=['18'],
                    exp=r'$\dfrac{45}{2.5} = 18$ miles per hour.')),
    dict(ess=False, name='Rule 7: Percent changes in a row',
         rule=r'multiply the multipliers &nbsp;·&nbsp; the second percent applies to the new amount',
         say='Write one multiplier for each change. Their product tells you the final price and the overall percent change.',
         prob=r'A store marks a $\$240$ coat $30\%$ off. At the register, the store takes an additional $20\%$ off the sale price. What is the final price? What single percent discount gives the same final price?',
         sol=r'<strong>Given:</strong> a price of $240$ dollars, a $30\%$ discount, then a $20\%$ discount on the new price.<br><strong>Step 1: apply the first discount.</strong> $0.70 \cdot 240 = 168$ dollars.<br><strong>Step 2: apply the second discount.</strong> $0.80 \cdot 168 = 134.40$ dollars.<br><strong>Step 3: find the overall multiplier.</strong> $0.70 \cdot 0.80 = 0.56$, so the customer pays $56\%$ of the first price.<br><strong>Step 4: state the single discount.</strong> $100\% - 56\% = 44\%$ off.',
         trap=r'Adding the two discounts to get $50\%$ off, for a final price of $\$120$. The second discount is $20\%$ of $\$168$, not $20\%$ of $\$240$, so it removes fewer dollars than that.',
         micro=dict(q=r'A value increases by $50\%$ and then decreases by $20\%$. The overall percent increase is', accept=['20', '20%'],
                    exp=r'The multipliers give $1.5 \cdot 0.8 = 1.2$, which is an increase of $20\%$.')),
    dict(ess=False, name='Rule 8: Direct and inverse variation',
         rule=r'direct: $y = kx$ &nbsp;·&nbsp; inverse: $xy = k$ &nbsp;·&nbsp; one known pair gives $k$',
         say='Read the sentence for the word “directly” or “inversely” before you set anything up. Inverse means the product stays the same.',
         prob=r'The pressure of a gas in a sealed container varies inversely as its volume. When the volume is $12$ liters, the pressure is $150$ kilopascals. What is the pressure when the volume is $18$ liters? What volume gives a pressure of $200$ kilopascals?',
         sol=r'<strong>Given:</strong> pressure times volume is constant, and one pair is $150$ kilopascals at $12$ liters.<br><strong>Step 1: find the constant.</strong> $k = 150 \cdot 12 = 1{,}800$.<br><strong>Step 2: find the pressure at $18$ liters.</strong> $\dfrac{1{,}800}{18} = 100$ kilopascals.<br><strong>Step 3: find the volume at $200$ kilopascals.</strong> $\dfrac{1{,}800}{200} = 9$ liters.<br><strong>Check:</strong> a larger volume gave a smaller pressure, and a larger pressure gave a smaller volume. ✓',
         trap=r'Setting up a direct proportion, $\dfrac{150}{12} = \dfrac{P}{18}$, which gives $P = 225$. That would mean the pressure rises as the gas gets more room. In an inverse variation the product stays the same, not the quotient.',
         micro=dict(q=r'$y$ varies directly as $x$, and $y = 35$ when $x = 14$. When $x = 22$, $y =$', accept=['55'],
                    exp=r'$k = \dfrac{35}{14} = 2.5$, so $y = 2.5 \cdot 22 = 55$.')),
    dict(ess=False, name='Rule 9: Working together',
         rule=r'rates add: $\dfrac{1}{a} + \dfrac{1}{b} = \dfrac{1}{t}$ &nbsp;·&nbsp; the time together is less than each time alone',
         say='Turn each time into a rate, the part of the job done in one hour. Add the rates, then turn the total back into a time.',
         prob=r'Maya can stock the shelves of a store in $12$ hours. Leo can stock them in $24$ hours. Working together at these rates, how many hours do they need to stock the shelves?',
         sol=r'<strong>Given:</strong> $12$ hours for Maya alone and $24$ hours for Leo alone.<br><strong>Step 1: write each rate.</strong> Maya does $\dfrac{1}{12}$ of the job per hour, and Leo does $\dfrac{1}{24}$.<br><strong>Step 2: add the rates.</strong> $\dfrac{1}{12} + \dfrac{1}{24} = \dfrac{3}{24} = \dfrac{1}{8}$ of the job per hour.<br><strong>Step 3: turn the rate into a time.</strong> At $\dfrac{1}{8}$ of the job per hour, the job takes $8$ hours.<br><strong>Check:</strong> $8$ hours is less than the $12$ hours that Maya needs alone. ✓',
         trap=r'Averaging the two times: $\dfrac{12 + 24}{2} = 18$ hours. That is longer than Maya needs alone. Two people working together finish sooner than either one alone, so the answer has to be less than $12$.',
         micro=dict(q=r'One pump fills a tank in $4$ hours, and another fills it in $12$ hours. The number of hours they need together is', accept=['3'],
                    exp=r'$\dfrac{1}{4} + \dfrac{1}{12} = \dfrac{4}{12} = \dfrac{1}{3}$ of the tank per hour, so the tank fills in $3$ hours.')),
    dict(ess=False, name='Rule 10: Mixtures',
         rule=r'amount of the ingredient: percent times total &nbsp;·&nbsp; amounts add, totals add, percents do not',
         say='Find how much of the ingredient there is before anything is added. Water changes the total, not the amount of acid.',
         prob=r'A lab has $8$ liters of a $30\%$ acid solution. How many liters of water should be added to make a $20\%$ acid solution?',
         sol=r'<strong>Given:</strong> $8$ liters of a $30\%$ acid solution, and a target of $20\%$.<br><strong>Step 1: find the acid.</strong> $0.30 \cdot 8 = 2.4$ liters. Adding water does not change this amount.<br><strong>Step 2: find the new total.</strong> The $2.4$ liters are $20\%$ of the new total, so the new total is $\dfrac{2.4}{0.20} = 12$ liters.<br><strong>Step 3: find the water added.</strong> $12 - 8 = 4$ liters.<br><strong>Check:</strong> $\dfrac{2.4}{12} = 20\%$. ✓',
         trap=r'Stopping at $12$ liters. That is the total after the water is added. The question asks for the water, which is $12 - 8 = 4$ liters.',
         micro=dict(q=r'A cook mixes $6$ liters of a $50\%$ juice drink with $4$ liters of a $25\%$ juice drink. The percent of juice in the mixture is', accept=['40', '40%'],
                    exp=r'The juice is $0.50 \cdot 6 + 0.25 \cdot 4 = 4$ liters out of $10$ liters, and $\dfrac{4}{10} = 40\%$.')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Ratios and proportions', items=[
        dict(q=r'Red tiles and white tiles are in the ratio $4 : 9$, and there are $65$ tiles in all. The number of red tiles is', accept=['20'],
             exp=r'There are $4 + 9 = 13$ parts, and one part is $\dfrac{65}{13} = 5$ tiles. The red tiles are $4 \cdot 5 = 20$.'),
        dict(q=r'Three partners share $\$480$ in the ratio $5 : 2 : 1$. The largest share, in dollars, is', accept=['300', '300.00'],
             exp=r'There are $5 + 2 + 1 = 8$ parts, and one part is $\dfrac{480}{8} = 60$ dollars. The largest share is $5 \cdot 60 = 300$ dollars.'),
        dict(q=r'If $\dfrac{9}{x} = \dfrac{6}{14}$, then $x =$', accept=['21'],
             exp=r'Cross-multiply: $6x = 9 \cdot 14 = 126$, so $x = 21$.'),
        dict(q=r'A truck uses $3$ gallons of fuel for every $2$ hours that it runs. In $7$ hours, the number of gallons it uses is', accept=['10.5', '21/2'],
             exp=r'The truck uses $\dfrac{3}{2} = 1.5$ gallons per hour, so $7$ hours use $7 \cdot 1.5 = 10.5$ gallons.'),
    ]),
    dict(sec='B. Unit rates and conversions', items=[
        dict(q=r'A $15$-ounce can of soup costs $\$2.70$. The cost per ounce, in dollars, is', accept=['0.18', '9/50'],
             exp=r'$\dfrac{2.70}{15} = 0.18$ dollars per ounce, which is $18$ cents.'),
        dict(q=r'The number of inches in $2.5$ yards is', accept=['90'],
             exp=r'One yard is $3 \cdot 12 = 36$ inches, so $2.5$ yards is $2.5 \cdot 36 = 90$ inches.'),
        dict(q=r'A speed of $45$ miles per hour is how many feet per second?', accept=['66'],
             exp=r'In one hour the distance is $45 \cdot 5{,}280 = 237{,}600$ feet, and one hour is $3{,}600$ seconds: $\dfrac{237{,}600}{3{,}600} = 66$ feet per second.'),
        dict(q=r'An area of $3$ square feet is how many square inches?', accept=['432'],
             exp=r'One square foot is $12 \cdot 12 = 144$ square inches, so $3$ square feet is $3 \cdot 144 = 432$ square inches.'),
    ]),
    dict(sec='C. Percent of', items=[
        dict(q=r'$15\%$ of $240$ is', accept=['36'],
             exp=r'$0.15 \cdot 240 = 36$.'),
        dict(q=r'$27$ is what percent of $60$?', accept=['45', '45%'],
             exp=r'$\dfrac{27}{60} = 0.45 = 45\%$.'),
        dict(q=r'$56$ is $70\%$ of what number?', accept=['80'],
             exp=r'$\dfrac{56}{0.70} = 80$.'),
        dict(q=r'A shirt costs $\$24$, and the sales tax is $7.5\%$. The total cost, in dollars, is', accept=['25.80', '25.8'],
             exp=r'The tax is $0.075 \cdot 24 = 1.80$ dollars, so the total is $24 + 1.80 = 25.80$ dollars. In one step, $1.075 \cdot 24 = 25.80$.'),
    ]),
    dict(sec='D. Percent change and changes in a row', items=[
        dict(q=r'A value goes from $64$ to $80$. The percent increase is', accept=['25', '25%'],
             exp=r'The change is $80 - 64 = 16$, and $\dfrac{16}{64} = 0.25 = 25\%$.'),
        dict(q=r'A value goes from $250$ to $210$. The percent decrease is', accept=['16', '16%'],
             exp=r'The change is $250 - 210 = 40$, and $\dfrac{40}{250} = 0.16 = 16\%$.'),
        dict(q=r'After a $40\%$ increase, a value is $91$. The original value was', accept=['65'],
             exp=r'The multiplier for a $40\%$ increase is $1.40$. The original value was $\dfrac{91}{1.40} = 65$.'),
        dict(mc=True, q=r'A price is increased by $20\%$, and then the new price is decreased by $20\%$. Compared with the original price, the final price is',
             opts=[r'$4\%$ lower.', 'the same.', r'$4\%$ higher.', r'$20\%$ lower.'], correct=0,
             exp=r'The multipliers give $1.20 \cdot 0.80 = 0.96$, so the final price is $96\%$ of the original, which is $4\%$ lower.'),
    ]),
    dict(sec='E. Rates and variation', items=[
        dict(q=r'A plane flies $1{,}450$ miles in $2.5$ hours. Its average speed, in miles per hour, is', accept=['580'],
             exp=r'$\dfrac{1{,}450}{2.5} = 580$ miles per hour.'),
        dict(q=r'A bus travels $90$ miles at $45$ miles per hour and then $60$ miles at $60$ miles per hour. Its average speed for the $150$ miles, in miles per hour, is', accept=['50'],
             exp=r'The times are $\dfrac{90}{45} = 2$ hours and $\dfrac{60}{60} = 1$ hour. The average speed is $\dfrac{150}{3} = 50$ miles per hour.'),
        dict(q=r'$y$ varies inversely as $x$, and $y = 12$ when $x = 5$. When $x = 20$, $y =$', accept=['3'],
             exp=r'$k = 12 \cdot 5 = 60$, so $y = \dfrac{60}{20} = 3$.'),
        dict(q=r'$y$ varies directly as the square of $x$, and $y = 20$ when $x = 2$. When $x = 6$, $y =$', accept=['180'],
             exp=r'$20 = k \cdot 2^2$, so $k = 5$. Then $y = 5 \cdot 6^2 = 180$.'),
    ]),
    dict(sec='F. Working together', items=[
        dict(q=r'One worker can finish a job in $6$ hours, and another can finish it in $12$ hours. The number of hours they need together is', accept=['4'],
             exp=r'$\dfrac{1}{6} + \dfrac{1}{12} = \dfrac{3}{12} = \dfrac{1}{4}$ of the job per hour, so the job takes $4$ hours.'),
        dict(q=r'Two machines working together finish a job in $4$ hours. One of them, working alone, takes $5$ hours. The number of hours the other needs alone is', accept=['20'],
             exp=r'$\dfrac{1}{4} - \dfrac{1}{5} = \dfrac{1}{20}$ of the job per hour, so the other machine takes $20$ hours.'),
        dict(q=r'One machine labels $30$ bottles per minute, and another labels $45$ bottles per minute. The number of minutes they need together to label $600$ bottles is', accept=['8'],
             exp=r'Together they label $30 + 45 = 75$ bottles per minute, and $\dfrac{600}{75} = 8$ minutes.'),
        dict(q=r'A pipe fills a tank in $8$ hours, and an open drain empties the full tank in $12$ hours. With both open, the number of hours needed to fill the tank is', accept=['24'],
             exp=r'$\dfrac{1}{8} - \dfrac{1}{12} = \dfrac{1}{24}$ of the tank per hour, so the tank fills in $24$ hours.'),
    ]),
    dict(sec='G. Mixtures', items=[
        dict(q=r'The number of liters of acid in $25$ liters of a $12\%$ acid solution is', accept=['3'],
             exp=r'$0.12 \cdot 25 = 3$ liters.'),
        dict(q=r'A chemist mixes $4$ liters of a $10\%$ acid solution with $6$ liters of a $35\%$ acid solution. The percent of acid in the mixture is', accept=['25', '25%'],
             exp=r'The acid is $0.10 \cdot 4 + 0.35 \cdot 6 = 2.5$ liters out of $10$ liters, and $\dfrac{2.5}{10} = 25\%$.'),
        dict(q=r'A drink of $16$ ounces is $25\%$ juice. After $4$ ounces of water are added, the percent of juice in the drink is', accept=['20', '20%'],
             exp=r'The juice is $0.25 \cdot 16 = 4$ ounces, and the new total is $16 + 4 = 20$ ounces. The drink is $\dfrac{4}{20} = 20\%$ juice.'),
        dict(q=r'A store mixes $6$ pounds of raisins that cost $\$2$ per pound with $2$ pounds of almonds that cost $\$10$ per pound. The cost of the mixture, in dollars per pound, is', accept=['4'],
             exp=r'The cost is $6 \cdot 2 + 2 \cdot 10 = 32$ dollars for $8$ pounds, and $\dfrac{32}{8} = 4$ dollars per pound.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A recipe uses flour and sugar in the ratio $3 : 2$ by weight. If the recipe uses $30$ ounces of flour, how many ounces of sugar does it use?',
         options=['$10$', '$12$', '$20$', '$45$'], correct=2,
         sol=r'<strong>Given:</strong> flour to sugar is $3 : 2$, and the flour weighs $30$ ounces.<br><br><strong>Find one part:</strong> the flour is $3$ parts, so one part is $\dfrac{30}{3} = 10$ ounces.<br><strong>Find the sugar:</strong> $2 \cdot 10 = 20$ ounces.',
         trap=r'The $30$ ounces is the flour, not the total. Choice B treats $30$ as the whole mix and takes $\dfrac{2}{5}$ of it. Choice A stops at the size of one part. Choice D turns the ratio upside down: $30 \cdot \dfrac{3}{2}$.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A school has $850$ students, and $34\%$ of them ride a bus to school. How many students ride a bus to school?',
         options=['$289$', '$561$', '$816$', '$2{,}500$'], correct=0,
         sol=r'<strong>Given:</strong> $850$ students, and $34\%$ ride a bus.<br><br><strong>Write the percent as a decimal:</strong> $34\% = 0.34$.<br><strong>Multiply:</strong> $0.34 \cdot 850 = 289$ students.',
         trap=r'Choice B is the number of students who do not ride a bus, $850 - 289$. Choice C subtracts $34$ from $850$, which treats the percent as a number of students. Choice D divides by the percent: $\dfrac{850}{0.34}$. A part of the school cannot be larger than the school.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'A hose fills a $15$-gallon bucket in $2.5$ minutes. At this rate, how many minutes does the hose take to fill a $240$-gallon tank?',
         options=['$6$', '$16$', '$37.5$', '$40$'], correct=3,
         sol=r'<strong>Given:</strong> $15$ gallons in $2.5$ minutes, and a tank of $240$ gallons.<br><br><strong>Find the unit rate:</strong> $\dfrac{15}{2.5} = 6$ gallons per minute.<br><strong>Divide the amount by the rate:</strong> $\dfrac{240}{6} = 40$ minutes.',
         trap=r'Choice A is the rate, in gallons per minute, not a time. Choice B is the number of buckets that fit in the tank, $\dfrac{240}{15}$. Each bucket takes $2.5$ minutes, and $16 \cdot 2.5 = 40$. Choice C multiplies the two given numbers, $15 \cdot 2.5$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A bamboo plant grows $1.5$ inches per hour. At that rate, how many feet does it grow in $2$ days?',
         options=['$3$', '$6$', '$36$', '$72$'], correct=1,
         sol=r'<strong>Given:</strong> $1.5$ inches per hour, for $2$ days.<br><br><strong>Convert the time:</strong> $2$ days is $2 \cdot 24 = 48$ hours.<br><strong>Find the growth in inches:</strong> $1.5 \cdot 48 = 72$ inches.<br><strong>Convert to feet:</strong> $\dfrac{72}{12} = 6$ feet.',
         trap=r'The question asks for feet, and the rate is in inches. Choice D is the growth in inches. Choice A is the growth in feet for one day. Choice C is the growth in inches for one day.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The table below shows the number of students enrolled at a school in each of $4$ years.' + enroll_table()
              + r'What was the percent increase in enrollment from 2022 to 2023?',
         options=[r'$13\%$', r'$15\%$', r'$72\%$', r'$115\%$'], correct=1,
         sol=r'<strong>Given:</strong> $480$ students in 2022 and $552$ students in 2023.<br><br><strong>Find the change:</strong> $552 - 480 = 72$ students.<br><strong>Divide by the original value:</strong> $\dfrac{72}{480} = 0.15$.<br><strong>Write it as a percent:</strong> $15\%$.',
         trap=r'Choice A divides the change by the new value, $\dfrac{72}{552}$, which is about $13\%$. Choice C is the change in students, not a percent. Choice D is the new enrollment as a percent of the old one: $\dfrac{552}{480} = 1.15$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A restaurant bill is $\$54.00$ after a $20\%$ tip is added to the cost of the food. What was the cost of the food before the tip?',
         options=[r'$\$34.00$', r'$\$43.20$', r'$\$45.00$', r'$\$64.80$'], correct=2,
         sol=r'<strong>Given:</strong> a total of $54$ dollars, which includes a $20\%$ tip.<br><br><strong>Write the multiplier:</strong> adding $20\%$ multiplies the cost by $1.20$.<br><strong>Work backward:</strong> $\dfrac{54}{1.20} = 45$ dollars.<br><strong>Check:</strong> $1.20 \cdot 45 = 54$. ✓',
         trap=r'Choice B takes $20\%$ off the total: $0.80 \cdot 54$. The tip was $20\%$ of the food cost, not $20\%$ of $\$54$. Choice D adds another $20\%$ to the total. Choice A subtracts $20$ dollars.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A train leaves a station at 9:15 a.m. and travels $210$ miles at an average speed of $56$ miles per hour. At what time does it arrive?',
         options=['12:45 p.m.', '1:00 p.m.', '1:15 p.m.', '1:30 p.m.'], correct=1,
         sol=r'<strong>Given:</strong> a distance of $210$ miles at $56$ miles per hour, starting at 9:15 a.m.<br><br><strong>Find the time:</strong> $\dfrac{210}{56} = 3.75$ hours.<br><strong>Change the decimal to minutes:</strong> $0.75 \cdot 60 = 45$, so the trip takes $3$ hours $45$ minutes.<br><strong>Add to the starting time:</strong> 9:15 a.m. plus $3$ hours is 12:15 p.m., and $45$ more minutes is 1:00 p.m.',
         trap=r'A time of $3.75$ hours is not $3$ hours $75$ minutes. Reading it that way gives choice D. Choice A uses $3.5$ hours, and choice C uses $4$ hours. Multiply the decimal part by $60$ to get minutes.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'Carlos jogs $3$ miles at $6$ miles per hour and then walks $3$ miles at $3$ miles per hour. What is his average speed, in miles per hour, for the $6$ miles?',
         options=['$4$', '$4.5$', '$5$', '$9$'], correct=0,
         sol=r'<strong>Given:</strong> $3$ miles at $6$ miles per hour, then $3$ miles at $3$ miles per hour.<br><br><strong>Find each time:</strong> $\dfrac{3}{6} = 0.5$ hour and $\dfrac{3}{3} = 1$ hour.<br><strong>Find the total time:</strong> $0.5 + 1 = 1.5$ hours.<br><strong>Divide the total distance by the total time:</strong> $\dfrac{6}{1.5} = 4$ miles per hour.',
         trap=r'Choice B averages the two speeds, $\dfrac{6 + 3}{2}$. Carlos spends twice as long walking as jogging, so the walking speed counts twice: $\dfrac{6 + 3 + 3}{3} = 4$. Choice C counts the jogging speed twice in its place, $\dfrac{6 + 6 + 3}{3}$. Choice D adds the speeds.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'A store raises the price of a $\$160$ pair of boots by $25\%$. During a sale, the store reduces the new price by $25\%$. What is the sale price?',
         options=[r'$\$120$', r'$\$150$', r'$\$160$', r'$\$200$'], correct=1,
         sol=r'<strong>Given:</strong> a price of $160$ dollars, raised by $25\%$ and then reduced by $25\%$.<br><br><strong>Apply the increase:</strong> $1.25 \cdot 160 = 200$ dollars.<br><strong>Apply the decrease to the new price:</strong> $0.75 \cdot 200 = 150$ dollars.<br><strong>In one step:</strong> $1.25 \cdot 0.75 = 0.9375$, and $0.9375 \cdot 160 = 150$.',
         trap=r'Choice C assumes that the two changes cancel. The decrease is $25\%$ of $\$200$, which is $\$50$, and the increase was $25\%$ of $\$160$, which is $\$40$. Choice D stops after the increase. Choice A applies only the decrease.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The frequency at which a string vibrates varies inversely as its length. A string that is $60$ centimeters long vibrates at $240$ hertz. At what frequency, in hertz, does the string vibrate when its length is shortened to $45$ centimeters?',
         options=['$180$', '$225$', '$255$', '$320$'], correct=3,
         sol=r'<strong>Given:</strong> frequency times length is constant, and one pair is $240$ hertz at $60$ centimeters.<br><br><strong>Find the constant:</strong> $k = 240 \cdot 60 = 14{,}400$.<br><strong>Divide by the new length:</strong> $\dfrac{14{,}400}{45} = 320$ hertz.<br><strong>Check:</strong> a shorter string gives a higher frequency. ✓',
         trap=r'Choice A uses a direct proportion, $240 \cdot \dfrac{45}{60}$, which makes the frequency fall as the string gets shorter. Choice B subtracts $15$ from the frequency, and choice C adds $15$. In an inverse variation the product of the two quantities stays the same.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Pump A can fill a tank in $12$ hours, and pump B can fill the same tank in $6$ hours. Pump A runs alone for $3$ hours, and then pump B is turned on as well. How many more hours do the two pumps need to finish filling the tank?',
         options=['$3$', '$4$', '$4.5$', '$9$'], correct=0,
         sol=r'<strong>Given:</strong> pump A fills the tank in $12$ hours, pump B fills it in $6$ hours, and pump A runs alone for the first $3$ hours.<br><br><strong>Find the part that pump A fills alone:</strong> $3 \cdot \dfrac{1}{12} = \dfrac{1}{4}$ of the tank, so $\dfrac{3}{4}$ of the tank is left.<br><strong>Add the rates:</strong> $\dfrac{1}{12} + \dfrac{1}{6} = \dfrac{3}{12} = \dfrac{1}{4}$ of the tank per hour.<br><strong>Divide the part that is left by the rate:</strong> $\dfrac{3}{4} \div \dfrac{1}{4} = 3$ hours.',
         trap=r'Choice B is the time the two pumps would need for the whole tank, $4$ hours. A quarter of the tank is already full when pump B starts. Choice C has pump B fill the rest alone: $\dfrac{3}{4} \cdot 6 = 4.5$. Choice D is the time pump A would still need alone, $12 - 3 = 9$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'How many liters of a $60\%$ acid solution should be added to $20$ liters of a $15\%$ acid solution to make a solution that is $30\%$ acid?',
         options=['$5$', '$6$', '$10$', '$30$'], correct=2,
         sol=r'<strong>Given:</strong> $20$ liters of a $15\%$ acid solution, a $60\%$ acid solution to add, and a target of $30\%$.<br><br><strong>Name the unknown:</strong> $x$ liters of the $60\%$ solution are added.<br><strong>Write the acid before and after:</strong> $0.15 \cdot 20 + 0.60x = 0.30(20 + x)$.<br><strong>Simplify:</strong> $3 + 0.6x = 6 + 0.3x$, so $0.3x = 3$ and $x = 10$ liters.<br><strong>Check:</strong> the acid is $3 + 6 = 9$ liters out of $30$ liters, and $\dfrac{9}{30} = 30\%$. ✓',
         trap=r'Choice A leaves $x$ out of the new total: $3 + 0.6x = 0.30 \cdot 20$ gives $x = 5$. The total grows when the solution is added. Choice B is the acid that is added, $0.60 \cdot 10 = 6$ liters, not the solution. Choice D is the total after mixing, $20 + 10 = 30$ liters.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The ratio of boys to girls in a chess club is $3 : 4$. After $6$ more girls join the club, the ratio of boys to girls is $3 : 5$. How many boys are in the club?',
         options=['$12$', '$18$', '$24$', '$30$'], correct=1,
         sol=r'<strong>Given:</strong> a ratio of $3 : 4$ that becomes $3 : 5$ when $6$ girls join. The number of boys does not change.<br><br><strong>Step 1: compare the two ratios.</strong> The boys are $3$ parts both times, so a part is the same size before and after.<br><strong>Step 2: use the change.</strong> The girls go from $4$ parts to $5$ parts, so one part is $6$ students.<br><strong>Step 3: find the boys.</strong> $3 \cdot 6 = 18$ boys.<br><strong>Check:</strong> there were $4 \cdot 6 = 24$ girls, then $30$, and $18 : 30$ is $3 : 5$. ✓',
         trap=r'The boys stay at $3$ parts, which is what lets you compare the ratios directly. Choice C is the number of girls at the start, and choice D is the number of girls at the end. Choice A would give $16$ girls at the start and $22$ at the end, and $12 : 22$ is not $3 : 5$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'A store reduces the price of a jacket by $40\%$ for a sale. A customer uses a coupon for $\$15$ off the sale price and pays $\$57$. What was the price of the jacket before the sale?',
         options=[r'$\$95.00$', r'$\$100.80$', r'$\$110.00$', r'$\$120.00$'], correct=3,
         sol=r'<strong>Given:</strong> a $40\%$ discount, then $15$ dollars off, for a final price of $57$ dollars.<br><br><strong>Step 1: undo the coupon.</strong> The sale price was $57 + 15 = 72$ dollars.<br><strong>Step 2: write the multiplier.</strong> A $40\%$ discount multiplies the price by $0.60$.<br><strong>Step 3: undo the discount.</strong> $\dfrac{72}{0.60} = 120$ dollars.<br><strong>Check:</strong> $0.60 \cdot 120 = 72$, and $72 - 15 = 57$. ✓',
         trap=r'Undo the steps in reverse order: the coupon came last, so remove it first. Choice A divides $\$57$ by $0.60$ and leaves out the coupon. Choice C adds the coupon after dividing. Choice B adds $40\%$ to the sale price, $1.40 \cdot 72$, but the discount was $40\%$ of the original price.'),
    dict(ess=True, type='mc', diff='Hard', fig='c_trip',
         stem=r'The graph above shows Dana’s distance from home during a $5$-hour bike trip, including a rest stop. What was her average speed, in miles per hour, for the whole trip?',
         options=['$14$', '$15$', '$17.5$', '$20$'], correct=0,
         sol=r'<strong>Given:</strong> the graph starts at $(0, 0)$ and ends at $(5, 70)$, with a flat part from $2$ hours to $3$ hours.<br><br><strong>Step 1: read the total distance.</strong> Dana ends $70$ miles from home, and she never turns back.<br><strong>Step 2: read the total time.</strong> The trip takes $5$ hours, including the rest stop.<br><strong>Step 3: divide.</strong> $\dfrac{70}{5} = 14$ miles per hour.',
         trap=r'The average speed for the whole trip uses the whole time, including the hour of rest. Choice C leaves out the rest stop: $\dfrac{70}{4}$. Choice B is her speed for the first $2$ hours, $\dfrac{30}{2}$, and choice D is her speed for the last $2$ hours, $\dfrac{40}{2}$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'A machine paints a stripe that is $4$ inches wide. The machine moves forward at $3$ feet per second. How many square feet of stripe does it paint in $2$ minutes?',
         options=['$2$', '$24$', '$120$', '$1{,}440$'], correct=2,
         sol=r'<strong>Given:</strong> a width of $4$ inches, a speed of $3$ feet per second, and a time of $2$ minutes.<br><br><strong>Step 1: convert the time.</strong> $2$ minutes is $120$ seconds.<br><strong>Step 2: find the length.</strong> $3 \cdot 120 = 360$ feet.<br><strong>Step 3: convert the width.</strong> $4$ inches is $\dfrac{4}{12} = \dfrac{1}{3}$ foot.<br><strong>Step 4: find the area.</strong> $360 \cdot \dfrac{1}{3} = 120$ square feet.',
         trap=r'Two units have to change before you multiply: minutes to seconds, and inches to feet. Choice D leaves the width in inches: $4 \cdot 360$. Choice A leaves the time in minutes: $\dfrac{1}{3} \cdot 3 \cdot 2$. Choice B converts nothing: $4 \cdot 3 \cdot 2$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The price of a phone was increased by $25\%$. The new price was then decreased by $p\%$, which brought the price back to its original value. What is the value of $p$?',
         options=['$20$', '$25$', '$75$', '$80$'], correct=0,
         sol=r'<strong>Given:</strong> an increase of $25\%$, then a decrease of $p\%$, with no overall change.<br><br><strong>Step 1: choose a starting price.</strong> Use $\$100$. After the increase the price is $\$125$.<br><strong>Step 2: find the decrease in dollars.</strong> The price must fall by $125 - 100 = 25$ dollars.<br><strong>Step 3: divide by the value before the decrease.</strong> $\dfrac{25}{125} = 0.20$, so $p = 20$.<br><strong>With multipliers:</strong> $1.25 \cdot 0.80 = 1$.',
         trap=r'The decrease is a percent of the raised price, which is larger than the original, so a smaller percent removes the same number of dollars. Choice B assumes that the same percent undoes the change. Choice D is the multiplier, $0.80$, written as a percent. Choice C is $100 - 25$, the percent that is left after a $25\%$ decrease.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The brightness of the light that reaches a screen varies inversely as the square of the distance between the lamp and the screen. When the lamp is $2$ meters from the screen, the brightness is $90$ units. What is the brightness, in the same units, when the lamp is $6$ meters from the screen?',
         options=['$10$', '$30$', '$270$', '$810$'], correct=0,
         sol=r'<strong>Given:</strong> brightness times the square of the distance is constant, and one pair is $90$ units at $2$ meters.<br><br><strong>Step 1: find the constant.</strong> $k = 90 \cdot 2^2 = 360$.<br><strong>Step 2: use the new distance.</strong> $\dfrac{360}{6^2} = \dfrac{360}{36} = 10$ units.<br><strong>A shortcut:</strong> the distance is $3$ times as great, so the brightness is divided by $3^2 = 9$: $\dfrac{90}{9} = 10$.',
         trap=r'Two words in the sentence matter: “inversely” and “square.” Choice B varies inversely without the square: $\dfrac{90}{3}$. Choice C varies directly: $90 \cdot 3$. Choice D varies directly as the square: $90 \cdot 9$.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'The sopranos and altos in a choir are in the ratio $7 : 5$, and the choir has $48$ singers in these two groups. How many altos are in the choir?',
         opts=['$4$', '$12$', '$20$', '$28$'], correct=2,
         exp=r'There are $7 + 5 = 12$ parts, and one part is $\dfrac{48}{12} = 4$ singers. The altos are $5 \cdot 4 = 20$. The value $28$ is the number of sopranos, $12$ is the number of parts, and $4$ is one part.'),
    dict(q=r'A tablet priced at $\$260$ is on sale for $35\%$ off. What is the sale price?',
         opts=[r'$\$169$', r'$\$225$', r'$\$250.90$', r'$\$351$'], correct=0,
         exp=r'The multiplier is $0.65$, and $0.65 \cdot 260 = 169$ dollars. The value $\$225$ subtracts $35$ dollars, $\$250.90$ takes off $3.5\%$, and $\$351$ adds $35\%$ to the price.'),
    dict(q=r'A cyclist rides $24$ miles at $12$ miles per hour and then $24$ miles at $8$ miles per hour. What is the average speed, in miles per hour, for the $48$ miles?',
         opts=['$5$', '$9.6$', '$10$', '$20$'], correct=1,
         exp=r'The times are $\dfrac{24}{12} = 2$ hours and $\dfrac{24}{8} = 3$ hours, so the average speed is $\dfrac{48}{5} = 9.6$ miles per hour. The value $10$ is the plain average of the two speeds.'),
]


# ───────────────────────── Figures ─────────────────────────
# Every figure is drawn by the shell's geometry-figure renderer. Where the box is in pixels, one unit is one pixel, with
# the origin at the lower left of the drawing area.
def R1(v):
    return round(v, 1)


def frame(w, h, note=None):
    """An empty drawing w by h pixels. The renderer pads 22 pixels on each side and keeps 22 more for a caption."""
    d = dict(box=[0, 0, w - 44, h - 44 - (22 if note else 0)], w=w, h=h, polys=[], segs=[], texts=[], dots=[])
    if note:
        d['note'] = note
    return d


def rect(x0, y0, x1, y1, cls):
    return dict(pts=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], cls=cls)


def tape(data, w=320, h=132):
    """A tape diagram: one box for each part of the ratio, in two colors, with the size of one part in each box."""
    n = data['a'] + data['b']; one = data['total'] // n
    f = frame(w, h, '%d equal parts hold %d beads, so 1 part is %d beads' % (n, data['total'], one))
    W = f['box'][2]; bw = (W - 4) / n
    for i in range(n):
        f['polys'].append(rect(R1(2 + bw * i), 6, R1(2 + bw * (i + 1)), 36, 'tile' if i < data['a'] else 'tile2'))
        f['texts'].append(dict(at=[R1(2 + bw * (i + 0.5)), 21], t=str(one), cls='up'))
    f['texts'].append(dict(at=[R1(2 + bw * data['a'] / 2), 50], t='%s: %d parts' % (data['names'][0], data['a']), cls='note'))
    f['texts'].append(dict(at=[R1(2 + bw * (data['a'] + data['b'] / 2)), 50], t='%s: %d parts' % (data['names'][1], data['b']), cls='note'))
    return f


def blueprint(data, w=290, h=200):
    """A rectangle drawn to scale, with its two blueprint lengths in inches."""
    f = dict(box=[0, 0, data['w'], data['h']], w=w, h=h, note='Scale: %d inches = %d feet' % (data['scale_in'], data['scale_ft']),
             polys=[rect(0, 0, data['w'], data['h'], 'tile')],
             sides=[dict(a=[0, 0], b=[data['w'], 0], t='%d in' % data['w'], off=-14, cls='up'), dict(a=[0, 0], b=[0, data['h']], t='%d in' % data['h'], off=18, cls='up')])
    return f


def price_bars(data, w=300, h=152):
    """Two bars on the same scale: the original price, and the new price with the increase in the second color."""
    f = frame(w, h, 'The increase is %d percent of the original price' % round(100 * (data['new'] - data['old']) / data['old']))
    k = 2                                                                    # pixels per dollar
    f['polys'] += [rect(0, 50, k * data['old'], 74, 'tile'), rect(0, 10, k * data['old'], 34, 'tile'), rect(k * data['old'], 10, k * data['new'], 34, 'tile2')]
    f['texts'] += [dict(at=[k * data['old'] + 8, 62], t='original: %d' % data['old'], cls='up', anc='start'),
                   dict(at=[k * data['new'] + 8, 22], t='new: %d' % data['new'], cls='up', anc='start'),
                   dict(at=[k * (data['old'] + data['new']) / 2, 22], t='+%d' % (data['new'] - data['old']), cls='up')]
    return f


def variation_panels(w=340, h=196):
    """Two small graphs side by side: a direct variation (a line through the origin) and an inverse variation (a curve)."""
    f = frame(w, h)
    H = f['box'][3]
    for k, (x0, title) in enumerate(((14, 'Direct: y = kx'), (170, 'Inverse: xy = k'))):
        y0 = 16
        f['segs'] += [dict(a=[x0, y0], b=[x0 + 118, y0], cls='ax'), dict(a=[x0, y0], b=[x0, y0 + 108], cls='ax')]
        f['texts'] += [dict(at=[x0 + 126, y0], t='x'), dict(at=[x0, y0 + 118], t='y'), dict(at=[x0 + 64, H - 2], t=title, cls='note')]
        if k == 0:
            f['segs'].append(dict(a=[x0, y0], b=[x0 + 108, y0 + 97.2], cls='ln'))
        else:
            us = [12 + 4 * i for i in range(26)]                              # 12 to 112 pixels right of the axis
            pts = [[x0 + u, R1(y0 + 1150 / u)] for u in us]
            f['segs'] += [dict(a=pts[i], b=pts[i + 1], cls='ln') for i in range(len(pts) - 1)]
    return f


def trip_graph(data, w=330, h=276):
    """A distance-time graph on a grid: hours across, miles up, the trip as connected line segments."""
    f = frame(w, h)
    W, H = f['box'][2], f['box'][3]
    L, Bm, Tm = 40, 34, 18
    X = lambda v: L + (W - L - 8) * v / data['xmax']
    Y = lambda v: Bm + (H - Bm - Tm) * v / data['ymax']
    for v in range(0, data['xmax'] + 1):
        if v:
            f['polys'].append(rect(R1(X(v) - 0.5), Bm, R1(X(v) + 0.5), R1(Y(data['ymax'])), 'grid'))
        f['texts'].append(dict(at=[R1(X(v)), Bm - 15], t=str(v), cls='up'))
    for v in range(0, data['ymax'] + 1, data['ystep']):
        if v:
            f['polys'].append(rect(L, R1(Y(v) - 0.5), R1(X(data['xmax'])), R1(Y(v) + 0.5), 'grid'))
        f['texts'].append(dict(at=[L - 8, R1(Y(v))], t=str(v), cls='up', anc='end'))
    f['segs'] += [dict(a=[L, Bm], b=[R1(X(data['xmax'])) + 6, Bm], cls='ax'), dict(a=[L, Bm], b=[L, R1(Y(data['ymax'])) + 6], cls='ax')]
    p = data['pts']
    f['segs'] += [dict(a=[R1(X(p[i][0])), R1(Y(p[i][1]))], b=[R1(X(p[i + 1][0])), R1(Y(p[i + 1][1]))], cls='ln') for i in range(len(p) - 1)]
    f['dots'] = [[R1(X(a)), R1(Y(b))] for a, b in p]
    f['texts'].append(dict(at=[(L + W) / 2, Bm - 33], t='Time (hours)', cls='note'))
    f['texts'].append(dict(at=[L - 30, H - 2], t='Distance from home (miles)', cls='note', anc='start'))
    return f


FIGS = {}
FIGS['r_tape'] = tape(BEADS)
FIGS['r_tape']['alt'] = 'a tape diagram with 8 equal boxes, each holding 5 beads: 3 boxes for gold beads and 5 boxes for green beads'
FIGS['r_bars'] = price_bars(PRICE)
FIGS['r_bars']['alt'] = 'two bars on the same scale: the original price, 80, and the new price, 100, with the added 20 in a second color'
FIGS['r_var'] = variation_panels()
FIGS['r_var']['alt'] = ('two small graphs. The first, labeled direct variation, is a straight line that rises from the origin. '
                        'The second, labeled inverse variation, is a curve that falls quickly and then levels off without touching either axis')
FIGS['s2'] = blueprint(PLAN)
FIGS['s2']['alt'] = 'a rectangle on a blueprint, 9 inches long and 6 inches wide, with the scale 2 inches = 5 feet'
FIGS['c_trip'] = trip_graph(TRIP)
FIGS['c_trip']['alt'] = ('a graph of distance from home in miles against time in hours. The line rises from (0, 0) to (2, 30), '
                         'stays level to (3, 30), and rises to (5, 70)')

# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('10.5', ['10.5', '21/2'], True), ('21/2', ['10.5', '21/2'], True), ('10.50', ['10.5', '21/2'], True), ('10', ['10.5', '21/2'], False), ('11', ['10.5', '21/2'], False),
    ('45', ['45', '45%'], True), ('45%', ['45', '45%'], True), ('0.45', ['45', '45%'], False), ('54', ['45', '45%'], False),
    ('25.80', ['25.80', '25.8'], True), ('$25.80', ['25.80', '25.8'], True), ('25.8', ['25.80', '25.8'], True), ('1.80', ['25.80', '25.8'], False), ('24', ['25.80', '25.8'], False),
    ('0.18', ['0.18', '9/50'], True), ('.18', ['0.18', '9/50'], True), ('18', ['0.18', '9/50'], False), ('5.56', ['0.18', '9/50'], False),
], not_accepted=[('f0_0', '45'), ('f1_1', '30'), ('f2_2', '39.2'), ('f3_0', '20'), ('f4_1', '52.5')])


# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for ratios, rates and percents',
    chip='RATIOS, RATES, PERCENTS',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>compare two quantities by multiplying or dividing, not by adding or subtracting.</strong> '
               r'A ratio, a rate and a percent each say how many times as large one quantity is as another. If a recipe for $4$ people uses $6$ eggs, '
               r'the same recipe for $8$ people uses $12$ eggs, not $10$: the number of people doubled, so the number of eggs doubles. '
               r'Most questions on this sheet ask you to find that multiplier, such as the size of one part, a unit rate or a percent written as a decimal, and then use it. '
               r'Each question asks you to decide which two quantities are being compared, and which one is the whole or the original value.</p>'),
    note3='There is no time limit here. Most answers are numbers. Write the units beside your work so that you can see them cancel. '
          'For an answer that is a percent or a dollar amount, enter the number. A percent sign or a dollar sign is optional, so 45 and 45% are both accepted.',
    ask='Before you compute, name the two quantities that the question compares, and decide which one is the whole or the original value. '
        'Then check the units of the answer the question asks for.',
    calc='These questions can be worked by hand, and the calculator can help with a division or a multiplier. Desmos also reads a percent the way the question writes it: type the percent sign, and Desmos writes the word “of” for you.',
    second_ideas='a ratio that changes when a group grows, a discount followed by a coupon, a trip read from a graph, '
                 'a width in inches with a speed in feet per second, a decrease that undoes an increase, a variation with a square',
    shape='When a question gives me a percent change, I ______ before I do anything else.',
    next_time='a ratio, rate or percent question shows up',
    links=[
        'For more practice with these skills, see ' + link('test-prep/sat/SAT-Math-5-Ratios-Rates-Proportions.html', 'SAT Math: Ratios, Rates and Proportions') + ' and '
        + link('test-prep/sat/SAT-Math-6-Percentages.html', 'SAT Math: Percentages'),
        'For other ACT Math topics, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions') + ', '
        + link('test-prep/act/ACT-Math-Trigonometry.html', 'ACT Math: Trigonometry') + ', '
        + link('test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', 'ACT Math: Complex Numbers, Matrices and Vectors') + ' and '
        + link('test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html', 'ACT Math: Exponents, Radicals and Logarithms'),
    ],
    page_css='\n.fig .tile2 { fill: rgba(57,134,78,0.16); stroke: #21442B; stroke-width: 1.4; }\n.fig .grid { fill: #D8CDB5; stroke: none; }',
    report_css='.fig .tile2{fill:rgba(57,134,78,0.16);stroke:#21442B;stroke-width:1.4}.fig .grid{fill:#D8CDB5;stroke:none}',
    gone=('Similar Figures', 'Official extra reps'),      # this sheet's own title has the words "Ratios, Rates", so the shell's link is checked by its neighbor
)
# keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
PAGE['page_css'] = PAGE.get('page_css', '') + '\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }'
PAGE['report_css'] = PAGE.get('report_css', '') + 'mjx-container[jax="SVG"] > svg{margin-top:4px}'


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


NUMBER_WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen'}


def count_words(n, one, many):
    return '%s %s' % (NUMBER_WORDS[n], one if n == 1 else many)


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
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>' + NUMBER_WORDS[len(GAUNTLET)].capitalize() + ' ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end'
           + (', and ' + ' and '.join(parts) if parts else '') + '. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           + PAGE['ask'] + ' '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. ' + PAGE['calc'] + ' '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        nw('<p>These ' + NUMBER_WORDS[len(CHALLENGE)] + ' questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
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
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
