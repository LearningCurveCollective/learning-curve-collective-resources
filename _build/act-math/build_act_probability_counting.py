#!/usr/bin/env python3
"""Builds ACT-Math-Probability-and-Counting.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_probability_counting.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_exponents_radicals_logs.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_probability_counting.py imports this file and recomputes the answer key, the tables and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - the tutor report styles the axes and the second line color of a figure;
  - small tables inside a question (two-way tables, probability distributions) are written from the data lists below,
    so the numbers in a table and the totals printed with it cannot drift apart.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Probability and Counting'
KEY = 'act-probability-counting-sheet:rule'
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


def prob(n, d):
    """The ways to type the probability n/d that the sheet accepts: the fraction in lowest terms, the decimal and the percent.
    A decimal that does not end is listed rounded to three places and to two."""
    f = Fraction(n, d)
    out = ['%d/%d' % (f.numerator, f.denominator)]
    if (f * 10000).denominator == 1:
        out += [('%.4f' % f).rstrip('0').rstrip('.'), ('%.2f' % (100 * f)).rstrip('0').rstrip('.') + '%']
    else:
        out += ['%.3f' % f, '%.2f' % f, '%.1f%%' % (100 * f), '%.2f%%' % (100 * f), '%.0f%%' % (100 * f)]
    return out


# the two-way table in Rule 5: 200 students by grade and by how they get to school
BUS = dict(rows=['Juniors', 'Seniors'], cols=['Bus', 'Car'], cells=[[54, 36], [26, 84]])
# the survey in step 5: 150 readers by age group and by format
READERS = dict(rows=['Under 30', '30 or over'], cols=['Paper', 'E-book'], cells=[[15, 45], [63, 27]])
# practice 6: 80 students by grade and by part-time job
JOBS = dict(rows=['Grade 11', 'Grade 12'], cols=['Job', 'No job'], cells=[[12, 33], [18, 17]])
# the distribution in Rule 8 and the one in practice 10
POINTS = dict(name='Points', values=[0, 1, 2, 5], probs=['0.4', '0.3', '0.2', '0.1'])
GOALS = dict(name='Goals', values=[0, 1, 2, 3], probs=['0.2', '0.4', '0.3', '0.1'])


def two_way(t):
    """Rows of a two-way table with its totals."""
    c = t['cells']
    rows = [[t['rows'][i]] + c[i] + [sum(c[i])] for i in range(2)]
    rows.append(['Total', c[0][0] + c[1][0], c[0][1] + c[1][1], sum(c[0]) + sum(c[1])])
    return ['', t['cols'][0], t['cols'][1], 'Total'], [[r[0]] + [m(v) for v in r[1:]] for r in rows]


def dist(t):
    return [t['name']] + [m(v) for v in t['values']], [['Probability'] + [m(p) for p in t['probs']]]


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Probability questions belong to the Statistics and Probability reporting category, which ACT lists at '
    r'$12$ to $15$ percent of the scored math questions. The description that ACT publishes for that category includes calculating '
    r'probabilities and the related sample spaces. Most of these questions come down to two counts: the outcomes you want and the '
    r'outcomes that are possible. This sheet covers six skills that do most of that counting: the probability of one event, '
    r'complements, “and”, “or”, two-way tables, and the counting principle. Two less common skills complete the list: permutations '
    r'and combinations, and expected value. ACT states that knowledge of basic formulas is assumed, so the starred rules are worth '
    r'knowing from memory. As you practice, start by identifying the question type. Then decide whether to count, multiply or add, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'The probability of one event',
           r'A probability is a number from $0$ to $1$ that tells how likely an event is. When every outcome is equally likely, '
           r'count the outcomes you want and divide by the number of outcomes that are possible.',
           '<div class="fbox">\n'
           + frow('the formula', r'$P(\text{event}) = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}$')
           + frow('the range', r'$0 \leq P \leq 1$. An impossible event has probability $0$, and a certain event has probability $1$')
           + frow('three forms', r'$\dfrac{1}{4} = 0.25 = 25\%$. Answer choices can use any of the three')
           + frow('sample space', r'the set of all possible outcomes. One number cube has $6$ outcomes, and two number cubes have $6 \cdot 6 = 36$')
           + frow('area model', r'for a point chosen at random in a region, $P = \dfrac{\text{area you want}}{\text{total area}}$')
           + '</div>\n'
           + ex('A', r'A bag holds $5$ red, $4$ blue and $3$ green marbles, which is $12$ marbles. One marble is drawn at random: $P(\text{blue}) = \dfrac{4}{12} = \dfrac{1}{3}$.')
           + ex('B', r'A number cube with faces $1$ through $6$ is rolled. Three faces show a prime number: $2$, $3$ and $5$. So $P(\text{prime}) = \dfrac{3}{6} = \dfrac{1}{2}$.')
           + figslot('r_spin')
           + ex('C', r'The spinner above has $8$ equal sections. Three sections show a number greater than $5$, so $P(\text{greater than } 5) = \dfrac{3}{8}$.')
           + ex('D', r'Two number cubes are rolled. Four of the $36$ outcomes have a sum of $9$: $(3, 6)$, $(4, 5)$, $(5, 4)$ and $(6, 3)$. So $P(\text{sum of } 9) = \dfrac{4}{36} = \dfrac{1}{9}$.')
           + ex('E', r'A point is chosen at random inside a rectangle that is $10$ by $8$, and a region of area $20$ is shaded. $P(\text{shaded}) = \dfrac{20}{80} = \dfrac{1}{4}$.')
           + note(r'The formula counts outcomes, so the outcomes must be equally likely. If a spinner has sections of different sizes, compare the angles or the areas of the sections, not the number of sections.'))
    + rule(2, 'Complements',
           r'An event either happens or does not happen, so the two probabilities add to $1$. When the event you want has many cases, '
           r'it is often quicker to find the probability of the opposite event and subtract it from $1$.',
           '<div class="fbox">\n'
           + frow('complement', r'$P(\text{not } A) = 1 - P(A)$')
           + frow('all outcomes', r'the probabilities of all the outcomes in a sample space add to $1$')
           + frow('at least one', r'$P(\text{at least one}) = 1 - P(\text{none})$')
           + frow('words to watch', 'NOT, at least, at most, none: each one can point to a complement')
           + '</div>\n'
           + ex('A', r'The probability of rain tomorrow is $0.28$. The probability of no rain is $1 - 0.28 = 0.72$.')
           + ex('B', r'A bag holds $5$ red, $4$ blue and $3$ green marbles. $P(\text{not green}) = 1 - \dfrac{3}{12}$ $= \dfrac{9}{12} = \dfrac{3}{4}$. Counting the $9$ marbles that are not green gives the same result.')
           + ex('C', r'A spinner lands on red with probability $\dfrac{1}{2}$, on blue with probability $\dfrac{1}{3}$, and on yellow the rest of the time. $P(\text{yellow}) = 1 - \dfrac{1}{2} - \dfrac{1}{3} = \dfrac{1}{6}$.')
           + ex('D', r'A fair coin is tossed $3$ times. The only way to get no heads is three tails, and $P(\text{no heads}) = \dfrac{1}{2} \cdot \dfrac{1}{2} \cdot \dfrac{1}{2} = \dfrac{1}{8}$. So $P(\text{at least one head})$ $= 1 - \dfrac{1}{8} = \dfrac{7}{8}$. Rule 3 explains why the three probabilities multiply.')
           + note(r'The opposite of “at least one” is “none”, not “all”.'))
    + rule(3, '“And” means multiply',
           r'The probability that two events both happen is a product. If the first event does not change the second, the events are '
           r'independent, and you multiply their probabilities. If the first event changes what is left for the second, as in a draw '
           r'without replacement, update the counts before the second step.',
           '<div class="fbox">\n'
           + frow('independent events', r'$P(A \text{ and } B) = P(A) \cdot P(B)$')
           + frow('with replacement', 'the item goes back, so the second draw has the same counts as the first')
           + frow('without replacement', r'the item stays out, so the total drops by $1$, and so does the count for that kind of item')
           + frow('in general', r'$P(A \text{ and } B)$ $= P(A) \cdot P(B \text{ given } A)$')
           + '</div>\n'
           + ex('A', r'A fair coin is tossed and a number cube is rolled. $P(\text{heads and a } 6) = \dfrac{1}{2} \cdot \dfrac{1}{6} = \dfrac{1}{12}$.')
           + ex('B', r'A bag holds $5$ red and $3$ blue marbles. Two marbles are drawn <strong>with</strong> replacement. $P(\text{both red}) = \dfrac{5}{8} \cdot \dfrac{5}{8} = \dfrac{25}{64}$.')
           + ex('C', r'From the same bag, two marbles are drawn <strong>without</strong> replacement. After one red marble is out, $4$ of the $7$ marbles left are red. $P(\text{both red}) = \dfrac{5}{8} \cdot \dfrac{4}{7}$ $= \dfrac{20}{56} = \dfrac{5}{14}$.')
           + figslot('r_tree')
           + note(r'The tree shows the two draws in Example C, with R for red and B for blue. Multiply along a path to get the probability of that path. The four paths cover every possibility, so their probabilities add to $1$: $\dfrac{20}{56} + \dfrac{15}{56} + \dfrac{15}{56} + \dfrac{6}{56} = \dfrac{56}{56}$.')
           + ex('D', r'From the tree, $P(\text{red, then blue}) = \dfrac{5}{8} \cdot \dfrac{3}{7} = \dfrac{15}{56}$.')
           + ex('E', r'One marble of each color can happen in two orders: red then blue, or blue then red. Add the two paths: $\dfrac{15}{56} + \dfrac{15}{56} = \dfrac{30}{56} = \dfrac{15}{28}$.')
           + note(r'When two different people or items are chosen for a group, the same one cannot be picked twice. Treat that as a choice without replacement, even if the question does not use those words.'))
    + rule(4, '“Or” means add, then subtract the overlap',
           r'The probability that at least one of two events happens is a sum. If the two events cannot happen together, add their '
           r'probabilities. If they can happen together, the outcomes in both events are counted twice, so subtract the overlap once.',
           '<div class="fbox">\n'
           + frow('no overlap', r'$P(A \text{ or } B) = P(A) + P(B)$ &nbsp; (the events are mutually exclusive)')
           + frow('with an overlap', r'$P(A \text{ or } B)$ $= P(A) + P(B)$ ${} - P(A \text{ and } B)$')
           + frow('with counts', r'the number in $A$ or $B$ is the number in $A$, plus the number in $B$, minus the number in both')
           + frow('neither', r'$P(\text{neither}) = 1 - P(A \text{ or } B)$')
           + '</div>\n'
           + ex('A', r'A number cube is rolled. One roll cannot be both a $2$ and a $5$, so $P(2 \text{ or } 5) = \dfrac{1}{6} + \dfrac{1}{6} = \dfrac{1}{3}$.')
           + ex('B', r'An integer from $1$ through $20$ is chosen at random. There are $10$ multiples of $2$ and $4$ multiples of $5$, and two numbers, $10$ and $20$, are on both lists. The count is $10 + 4 - 2 = 12$, so the probability of a multiple of $2$ or $5$ is $\dfrac{12}{20} = \dfrac{3}{5}$.')
           + figslot('r_venn')
           + ex('C', r'The diagram shows a class of $36$ students: $20$ play a sport, $15$ play an instrument, and $8$ do both. The number who do at least one is $20 + 15 - 8 = 27$, so $P(\text{sport or instrument})$ $= \dfrac{27}{36} = \dfrac{3}{4}$.')
           + ex('D', r'In the same class, $36 - 27 = 9$ students do neither, so $P(\text{neither}) = \dfrac{9}{36} = \dfrac{1}{4}$.')
           + note(r'In probability, “or” includes the case where both events happen. The diagram also shows the “only” groups: $20 - 8 = 12$ students play only a sport, and $15 - 8 = 7$ play only an instrument.'))
    + rule(5, 'Two-way tables and “given”',
           r'A two-way table sorts one group by two questions at once. Every probability from the table is one count divided by another. '
           r'The work is in choosing the right total: the whole table, one row, or one column.',
           '<div class="fbox">\n'
           + frow('whole group', 'a question about everyone uses the grand total as the denominator')
           + frow('“given” or “of the”', 'the condition names a row or a column, and that row or column total is the denominator')
           + frow('formula', r'$P(A \text{ given } B) = \dfrac{\text{number in both}}{\text{number in } B}$')
           + frow('order matters', r'$P(A \text{ given } B)$ and $P(B \text{ given } A)$ are usually different numbers')
           + '</div>\n'
           + note(r'The table sorts $200$ students by grade and by how they get to school. The examples below use it.')
           + table(*two_way(BUS))
           + ex('A', r'One student is chosen at random from all $200$. $P(\text{senior}) = \dfrac{110}{200} = \dfrac{11}{20}$.')
           + ex('B', r'$P(\text{junior who takes the bus})$ $= \dfrac{54}{200} = \dfrac{27}{100}$. The count comes from one cell, and the group is still everyone.')
           + ex('C', r'A junior is chosen at random. Now the group is the $90$ juniors: $P(\text{bus given junior}) = \dfrac{54}{90} = \dfrac{3}{5}$.')
           + ex('D', r'A student who takes the bus is chosen at random. The group is the $80$ bus riders: $P(\text{junior given bus}) = \dfrac{54}{80} = \dfrac{27}{40}$.')
           + note(r'Examples C and D use the same cell, $54$, with different totals. Before you divide, name the group that the person is chosen from.'))
    + rule(6, 'The counting principle',
           r'When a choice is made in steps, multiply the number of options at each step. The same idea counts arrangements: each time '
           r'an item is placed, one fewer item is left for the next spot.',
           '<div class="fbox">\n'
           + frow('counting principle', r'$m$ options, then $n$ options, gives $m \cdot n$ outcomes')
           + frow('repeats allowed', r'the number of options stays the same at each step: a $4$-digit code has $10 \cdot 10 \cdot 10 \cdot 10 = 10{,}000$ possibilities')
           + frow('no repeats', r'the number of options drops by $1$ at each step')
           + frow('arranging $n$ items', r'$n! = n(n - 1)(n - 2) \cdots 1$, read “$n$ factorial”')
           + frow('factorials to know', r'$3! = 6$, &nbsp; $4! = 24$, &nbsp; $5! = 120$, &nbsp; $6! = 720$, &nbsp; and $0! = 1$')
           + '</div>\n'
           + ex('A', r'With $4$ shirts, $3$ pairs of pants and $2$ pairs of shoes, there are $4 \cdot 3 \cdot 2 = 24$ outfits.')
           + ex('B', r'A code has $2$ letters followed by $3$ digits, and repeats are allowed. There are $26 \cdot 26 \cdot 10 \cdot 10 \cdot 10 = 676{,}000$ codes.')
           + ex('C', r'Five different books can be arranged on a shelf in $5! = 5 \cdot 4 \cdot 3 \cdot 2 \cdot 1 = 120$ ways.')
           + ex('D', r'A $3$-digit number uses the digits $1$ through $7$ with no digit repeated. There are $7 \cdot 6 \cdot 5 = 210$ such numbers.')
           + ex('E', r'How many of the numbers in Example D are even? Fill the restricted spot first. The last digit must be $2$, $4$ or $6$, which is $3$ options. Then $6$ digits are left for the first spot and $5$ for the middle spot: $3 \cdot 6 \cdot 5 = 90$.')
           + note(r'Multiply when a result needs one choice from each step: a shirt and pants and shoes. Add when a result is one choice from separate lists: a dessert from $4$ pies or $3$ cakes is $4 + 3 = 7$ choices.'))
    + rule(7, 'Permutations and combinations',
           r'Both count the ways to choose $r$ items from $n$ different items. A permutation counts ordered choices, where a different '
           r'order is a different result. A combination counts groups, where the order does not matter.',
           '<div class="fbox">\n'
           + frow('permutation', r'order matters: ${}_nP_r = \dfrac{n!}{(n - r)!}$, which is the first $r$ factors of $n!$')
           + frow('combination', r'order does not matter: ${}_nC_r = \dfrac{n!}{r!\,(n - r)!} = \dfrac{{}_nP_r}{r!}$')
           + frow('which one', 'Would switching two of the chosen items give a different result? If yes, count a permutation. If no, count a combination')
           + frow('why divide by $r!$', r'each group of $r$ items can be listed in $r!$ orders, so the ordered count includes each group $r!$ times')
           + frow('calculator', 'many calculators have nPr and nCr functions. The products here are short enough to work by hand')
           + '</div>\n'
           + ex('A', r'Gold, silver and bronze medals go to $3$ of $9$ runners. Order matters, so there are $9 \cdot 8 \cdot 7 = 504$ ways.')
           + ex('B', r'A committee of $3$ is chosen from $9$ people. Order does not matter, and each committee appears $3! = 6$ times among the $504$ ordered choices: $\dfrac{504}{6} = 84$ committees.')
           + ex('C', r'Choosing $2$ toppings from $6$: $\dfrac{6 \cdot 5}{2 \cdot 1} = 15$ ways.')
           + ex('D', r'A club of $12$ members chooses a president and a vice president: $12 \cdot 11 = 132$ ways. If the club chooses $2$ members for a team instead, there are $\dfrac{132}{2} = 66$ ways.')
           + ex('E', r'Two people are chosen at random from $4$ juniors and $5$ seniors. The number of pairs is $\dfrac{9 \cdot 8}{2} = 36$, and the number of pairs of seniors is $\dfrac{5 \cdot 4}{2} = 10$. So $P(\text{both seniors}) = \dfrac{10}{36} = \dfrac{5}{18}$. Rule 3 gives the same result: $\dfrac{5}{9} \cdot \dfrac{4}{8} = \dfrac{20}{72} = \dfrac{5}{18}$.')
           + note(r'Words such as arrange, rank, schedule and code usually mean that order matters. Words such as committee, group, team and choose usually mean that it does not. When the wording is unclear, use the switching test.'),
           star=False)
    + rule(8, 'Expected value',
           r'The expected value of a random quantity is its long-run average: the average result per trial if the experiment is repeated '
           r'many times. To find it, multiply each possible value by its probability and add the products.',
           '<div class="fbox">\n'
           + frow('formula', r'$E = x_1p_1 + x_2p_2 + \cdots + x_np_n$')
           + frow('check first', r'the probabilities must add to $1$')
           + frow('what it means', 'an average over many trials. It does not have to be one of the possible values')
           + frow('fair game', r'a game is called fair when the expected net gain is $0$: the expected payout equals the cost to play')
           + '</div>\n'
           + table(*dist(POINTS))
           + ex('A', r'For the table above, $E = 0(0.4) + 1(0.3)$ ${} + 2(0.2) + 5(0.1)$ $= 0 + 0.3 + 0.4 + 0.5 = 1.2$ points.')
           + ex('B', r'For one roll of a number cube, each face has probability $\dfrac{1}{6}$, so $E = \dfrac{1 + 2 + 3 + 4 + 5 + 6}{6}$ $= \dfrac{21}{6} = 3.5$. No roll gives $3.5$. It is the average over many rolls.')
           + ex('C', r'A raffle sells $200$ tickets, and one ticket wins a $\$150$ prize. The expected prize for one ticket is $150 \cdot \dfrac{1}{200} = 0.75$ dollars. If a ticket costs $\$2$, the expected net gain is $0.75 - 2 = -1.25$ dollars.')
           + ex('D', r'A quantity takes the values $10$, $20$ and $30$ with probabilities $0.5$, $0.3$ and $p$. The probabilities add to $1$, so $p = 0.2$. Then $E = 10(0.5) + 20(0.3) + 30(0.2)$ $= 5 + 6 + 6 = 17$.')
           + note(r'Expected value is a weighted average. A plain average of the possible values is correct only when the values are equally likely.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'dividing by the outcomes you do not want', r'A bag holds $5$ red and $3$ blue marbles. $P(\text{red}) = \dfrac{5}{8}$, not $\dfrac{5}{3}$. The denominator is the total number of outcomes, and a probability is never greater than $1$.')
    + mistake(2, 'taking the complement of a different event', r'A shot goes in with probability $0.4$, and two shots are independent. $P(\text{at least one goes in})$ $= 1 - (0.6)(0.6) = 0.64$. Subtracting the probability that both go in, $1 - (0.4)(0.4) = 0.84$, answers a different question: the probability that at least one shot misses.')
    + mistake(3, 'keeping the same counts on the second draw', r'Two marbles are drawn without replacement from $5$ red and $3$ blue. $P(\text{both red})$ is $\dfrac{5}{8} \cdot \dfrac{4}{7}$, not $\dfrac{5}{8} \cdot \dfrac{5}{8}$. After the first red marble is out, the red count and the total are both smaller by $1$.')
    + mistake(4, 'adding where both events must happen', r'$P(\text{heads and a } 6) = \dfrac{1}{2} \cdot \dfrac{1}{6} = \dfrac{1}{12}$, not $\dfrac{1}{2} + \dfrac{1}{6} = \dfrac{2}{3}$. A quick check: two things both happening is less likely than either one alone, so the result should be smaller than both $\dfrac{1}{2}$ and $\dfrac{1}{6}$.')
    + mistake(5, 'counting the overlap twice', r'Among the integers $1$ through $20$, the number of multiples of $2$ or $5$ is $10 + 4 - 2 = 12$, not $14$. The numbers $10$ and $20$ are on both lists.')
    + mistake(6, 'using the grand total for a “given” question', r'In the table in Rule 5, $P(\text{bus given junior})$ is $\dfrac{54}{90}$, not $\dfrac{54}{200}$. The word “given” shrinks the group to the $90$ juniors.')
    + mistake(7, 'counting ordered choices when the order does not matter', r'A committee of $3$ from $9$ people can be chosen in $84$ ways, not $504$. The same three people in a different order are the same committee, so divide by $3! = 6$.')
    + mistake(8, 'averaging the values without their probabilities', r'For the table in Rule 8, the expected value is $1.2$, not $\dfrac{0 + 1 + 2 + 5}{4} = 2$. The value $5$ has probability $0.1$, so it counts much less than the value $0$, which has probability $0.4$.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: The probability of one event',
         rule=r'$P = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}$ &nbsp;·&nbsp; the outcomes must be equally likely',
         say='Count the whole sample space first. Then count the outcomes that fit the question. An organized list or a table helps you count each outcome once.',
         fig='s1',
         prob=r'A number cube with faces numbered $1$ through $6$ is rolled twice. The table above shows the sum for each of the $36$ equally likely outcomes. What is the probability that the sum is $8$? What is the probability that the sum is at least $10$?',
         sol=r'<strong>Given:</strong> $36$ equally likely outcomes, one for each pair of rolls.<br><strong>Step 1: count the outcomes with a sum of $8$.</strong> They are $(2, 6)$, $(3, 5)$, $(4, 4)$, $(5, 3)$ and $(6, 2)$, which is $5$ outcomes.<br><strong>Step 2: divide by the total.</strong> $P(\text{sum of } 8) = \dfrac{5}{36}$.<br><strong>Step 3: count the outcomes with a sum of at least $10$.</strong> A sum of $10$ happens $3$ ways, a sum of $11$ happens $2$ ways, and a sum of $12$ happens $1$ way: $3 + 2 + 1 = 6$ outcomes.<br><strong>Step 4: divide by the total.</strong> $P(\text{sum of at least } 10) = \dfrac{6}{36} = \dfrac{1}{6}$.',
         trap=r'Treating the $11$ possible sums, $2$ through $12$, as equally likely and answering $\dfrac{1}{11}$. A sum of $8$ can happen $5$ ways and a sum of $12$ only $1$ way, so the sums are not equally likely. Count the $36$ pairs of rolls.',
         micro=dict(q=r'A jar holds $6$ red, $9$ blue and $5$ green marbles. One marble is drawn at random. The probability that it is green is', accept=prob(5, 20),
                    exp=r'There are $6 + 9 + 5 = 20$ marbles, and $5$ are green: $\dfrac{5}{20} = \dfrac{1}{4}$.')),
    dict(ess=True, name='Rule 2: Complements',
         rule=r'$P(\text{not } A) = 1 - P(A)$ &nbsp;·&nbsp; $P(\text{at least one}) = 1 - P(\text{none})$',
         say='When a question says “at least one”, a direct count has many cases. Find the probability that the event does not happen at all, then subtract from 1.',
         prob=r'Each time Maya plays a certain game level, the probability that she clears it is $0.4$, and the attempts are independent. If she plays the level $3$ times, what is the probability that she clears it at least once?',
         sol=r'<strong>Given:</strong> $P(\text{clear}) = 0.4$ on each of $3$ independent attempts.<br><strong>Step 1: find the probability of one miss.</strong> $1 - 0.4 = 0.6$.<br><strong>Step 2: find the probability of no clears.</strong> All three attempts must miss: $(0.6)(0.6)(0.6) = 0.216$.<br><strong>Step 3: subtract from $1$.</strong> $P(\text{at least one clear})$ $= 1 - 0.216 = 0.784$.',
         trap=r'Multiplying $0.4$ by $3$ to get $1.2$. A probability cannot be greater than $1$. The three attempts overlap, because Maya can clear the level more than once, and the complement avoids counting those cases one by one.',
         micro=dict(q=r'The probability that a bus is late is $0.12$. The probability that it is not late is', accept=['0.88', '22/25', '88%'],
                    exp=r'$1 - 0.12 = 0.88$.')),
    dict(ess=True, name='Rule 3: “And” means multiply',
         rule=r'$P(A \text{ and } B)$ $= P(A) \cdot P(B \text{ given } A)$ &nbsp;·&nbsp; update the counts when an item is not replaced',
         say='Write one fraction for each draw, in order. Before the second fraction, ask what is left: the total is smaller by one, and so is the count for the kind of item that was taken.',
         fig='s3',
         prob=r'A drawer holds $6$ black socks and $3$ white socks. Two socks are taken at random, one after the other, without replacement. The tree above shows the possible results, with B for black and W for white. What is the probability that both socks are black? What is the probability that the two socks match?',
         sol=r'<strong>Given:</strong> $9$ socks, $6$ black and $3$ white, and the first sock is not put back.<br><strong>Step 1: both black.</strong> The first sock is black with probability $\dfrac{6}{9}$. Then $5$ of the $8$ socks left are black: $\dfrac{6}{9} \cdot \dfrac{5}{8} = \dfrac{30}{72} = \dfrac{5}{12}$.<br><strong>Step 2: both white.</strong> $\dfrac{3}{9} \cdot \dfrac{2}{8} = \dfrac{6}{72} = \dfrac{1}{12}$.<br><strong>Step 3: add the two ways to match.</strong> The socks match if both are black or both are white, and those two results cannot happen together: $\dfrac{5}{12} + \dfrac{1}{12} = \dfrac{6}{12} = \dfrac{1}{2}$.',
         trap=r'Using $\dfrac{6}{9} \cdot \dfrac{6}{9}$ for two black socks. That is the probability with replacement. Once a black sock is out of the drawer, $5$ black socks and $8$ socks in all are left.',
         micro=dict(q=r'A bag holds $3$ red and $2$ blue marbles. Two marbles are drawn without replacement. The probability that both are red is', accept=prob(3, 10),
                    exp=r'$\dfrac{3}{5} \cdot \dfrac{2}{4} = \dfrac{6}{20} = \dfrac{3}{10}$.')),
    dict(ess=True, name='Rule 4: “Or” means add, then subtract the overlap',
         rule=r'$P(A \text{ or } B)$ $= P(A) + P(B)$ ${} - P(A \text{ and } B)$',
         say='Count each list, then ask which outcomes are on both lists. Those were counted twice, so take them away once.',
         prob=r'Each of the integers $1$ through $40$ is written on a card, and one card is drawn at random. What is the probability that the number on the card is a multiple of $4$ or a multiple of $6$? What is the probability that it is neither?',
         sol=r'<strong>Given:</strong> $40$ equally likely cards.<br><strong>Step 1: count each list.</strong> The multiples of $4$ are $4$, $8$, $12$ and so on up to $40$, which is $10$ numbers. The multiples of $6$ are $6$, $12$, $18$, $24$, $30$ and $36$, which is $6$ numbers.<br><strong>Step 2: count the overlap.</strong> A number on both lists is a multiple of $12$: $12$, $24$ and $36$, which is $3$ numbers.<br><strong>Step 3: add and subtract.</strong> $10 + 6 - 3 = 13$, so $P(\text{multiple of } 4 \text{ or } 6) = \dfrac{13}{40}$.<br><strong>Step 4: neither.</strong> $1 - \dfrac{13}{40} = \dfrac{27}{40}$.',
         trap=r'Adding $10 + 6 = 16$ and stopping there. The numbers $12$, $24$ and $36$ are on both lists, so $16$ counts them twice. The overlap of “multiple of $4$” and “multiple of $6$” is “multiple of $12$”, not “multiple of $24$”.',
         micro=dict(q=r'$P(A) = 0.5$, $P(B) = 0.3$ and $P(A \text{ and } B) = 0.1$. Then $P(A \text{ or } B) =$', accept=['0.7', '7/10', '70%'],
                    exp=r'$0.5 + 0.3 - 0.1 = 0.7$.')),
    dict(ess=True, name='Rule 5: Two-way tables and “given”',
         rule=r'$P(A \text{ given } B)$ $= \dfrac{\text{number in both}}{\text{number in } B}$ &nbsp;·&nbsp; name the group first',
         say='Before you divide, say which group the person is chosen from. The total for that group is the denominator. It may be the grand total, a row total or a column total.',
         prob=r'The table shows the results of a survey of $150$ readers.' + vtab(*two_way(READERS))
              + r'One reader is chosen at random. What is the probability that the reader prefers e-books? Given that the reader is under $30$, what is the probability that the reader prefers e-books? Of the readers who prefer paper books, what fraction are $30$ or over?',
         sol=r'<strong>Given:</strong> the table of $150$ readers, sorted by age group and by format.<br><strong>Step 1: everyone.</strong> The group is all $150$ readers, and $72$ of them prefer e-books: $\dfrac{72}{150} = \dfrac{12}{25}$.<br><strong>Step 2: given under $30$.</strong> The group is the $60$ readers under $30$, and $45$ of them prefer e-books: $\dfrac{45}{60} = \dfrac{3}{4}$.<br><strong>Step 3: of the paper readers.</strong> The group is the $78$ readers who prefer paper books, and $63$ of them are $30$ or over: $\dfrac{63}{78} = \dfrac{21}{26}$.',
         trap=r'Using $150$ as the denominator every time. Only the first question is about everyone. The words “given that” and “of the” each name a smaller group, and the total for that group is the denominator.',
         micro=dict(q=r'Use the table above. A reader who prefers e-books is chosen at random. The probability that the reader is under $30$ is', accept=prob(45, 72),
                    exp=r'The group is the $72$ readers who prefer e-books, and $45$ of them are under $30$: $\dfrac{45}{72} = \dfrac{5}{8}$.')),
    dict(ess=True, name='Rule 6: The counting principle',
         rule='multiply the options at each step &nbsp;·&nbsp; with no repeats, one fewer option each time',
         say='Draw a blank for each step and write the number of options in each blank. Read the question for two things: whether repeats are allowed, and whether a spot has a restriction.',
         prob=r'A school ID code has $3$ characters: one of the letters A through E, followed by two digits from $0$ through $9$. How many codes are possible if the digits may repeat? How many are possible if the two digits must be different? If a code of the first kind is chosen at random, what is the probability that its two digits are the same?',
         sol=r'<strong>Given:</strong> $5$ options for the letter and $10$ options for each digit.<br><strong>Step 1: the digits may repeat.</strong> $5 \cdot 10 \cdot 10 = 500$ codes.<br><strong>Step 2: the digits must be different.</strong> The second digit has $9$ options left: $5 \cdot 10 \cdot 9 = 450$ codes.<br><strong>Step 3: the two digits are the same.</strong> $500 - 450 = 50$ codes have a repeated digit, so the probability is $\dfrac{50}{500} = \dfrac{1}{10}$.<br><strong>Check:</strong> whatever the first digit is, the second digit matches it with probability $\dfrac{1}{10}$. ✓',
         trap=r'Adding the options: $5 + 10 + 10 = 25$. A code needs a letter and a first digit and a second digit, so the options multiply. Adding is for one choice from separate lists.',
         micro=dict(q=r'A menu has $5$ sandwiches, $4$ sides and $3$ drinks. The number of different meals with one sandwich, one side and one drink is', accept=['60'],
                    exp=r'$5 \cdot 4 \cdot 3 = 60$.')),
    dict(ess=False, name='Rule 7: Permutations and combinations',
         rule=r'order matters: multiply down &nbsp;·&nbsp; order does not matter: also divide by $r!$',
         say='Start with the ordered count, since it is a short product. Then ask whether a different order is a different result. If it is not, divide by the number of orders.',
         prob=r'A club has $11$ members. In how many ways can the club choose a president, a secretary and a treasurer? In how many ways can it choose a committee of $3$ members?',
         sol=r'<strong>Given:</strong> $11$ members, and $3$ of them are chosen.<br><strong>Step 1: the officers.</strong> The three jobs are different, so order matters: $11 \cdot 10 \cdot 9 = 990$ ways.<br><strong>Step 2: the committee.</strong> The three seats on a committee are the same, so order does not matter. Each committee is counted $3! = 6$ times in Step 1.<br><strong>Step 3: divide.</strong> $\dfrac{990}{6} = 165$ committees.',
         trap=r'Answering $990$ for the committee. Choosing Ana, Ben and Cal is the same committee as choosing Cal, Ben and Ana, so the ordered count is $6$ times too large.',
         micro=dict(q=r'The number of ways to choose $2$ books from $7$ different books, when order does not matter, is', accept=['21'],
                    exp=r'$\dfrac{7 \cdot 6}{2} = 21$.')),
    dict(ess=False, name='Rule 8: Expected value',
         rule=r'$E = x_1p_1 + x_2p_2 + \cdots + x_np_n$',
         say='Make two rows: the values and their probabilities. Check that the probabilities add to 1. Then multiply down each column and add across.',
         prob=r'A game costs $\$2$ to play. The player spins a wheel that pays $\$0$ with probability $0.5$, $\$2$ with probability $0.3$, and $\$6$ with probability $0.2$. What is the expected payout for one game? What is the expected net gain for the player?',
         sol=r'<strong>Given:</strong> payouts of $0$, $2$ and $6$ dollars with probabilities $0.5$, $0.3$ and $0.2$, and a cost of $2$ dollars.<br><strong>Step 1: check the probabilities.</strong> $0.5 + 0.3 + 0.2 = 1$. ✓<br><strong>Step 2: multiply and add.</strong> $E = 0(0.5) + 2(0.3) + 6(0.2)$ $= 0 + 0.6 + 1.2 = 1.8$ dollars.<br><strong>Step 3: subtract the cost.</strong> $1.8 - 2 = -0.2$. On average, the player loses $\$0.20$ per game.',
         trap=r'Averaging the payouts: $\dfrac{0 + 2 + 6}{3}$ is about $2.67$, which makes the game look like a good deal. The payouts are not equally likely, so each one must be weighted by its probability.',
         micro=dict(q=r'A prize wheel pays $10$ points with probability $0.3$ and $4$ points with probability $0.7$. The expected number of points for one spin is', accept=['5.8', '29/5'],
                    exp=r'$10(0.3) + 4(0.7) = 3 + 2.8 = 5.8$.')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. One event and complements', items=[
        dict(q=r'A jar holds $8$ red, $7$ yellow and $5$ purple candies. One candy is chosen at random. $P(\text{yellow}) =$', accept=prob(7, 20),
             exp=r'There are $8 + 7 + 5 = 20$ candies, and $7$ are yellow: $\dfrac{7}{20}$.'),
        dict(q=r'A number cube with faces $1$ through $6$ is rolled. $P(\text{a number less than } 3) =$', accept=prob(2, 6),
             exp=r'Two faces, $1$ and $2$, are less than $3$: $\dfrac{2}{6} = \dfrac{1}{3}$.'),
        dict(q=r'The probability of snow tomorrow is $0.36$. The probability of no snow is', accept=['0.64', '16/25', '64%'],
             exp=r'$1 - 0.36 = 0.64$.'),
        dict(q=r'A spinner has $12$ equal sections numbered $1$ through $12$. $P(\text{a prime number}) =$', accept=prob(5, 12),
             exp=r'The prime numbers are $2$, $3$, $5$, $7$ and $11$, which is $5$ sections: $\dfrac{5}{12}$.'),
    ]),
    dict(sec='B. “And” and “or”', items=[
        dict(q=r'A fair coin is tossed and a number cube is rolled. <span class="tight">$P(\text{tails and a number greater than } 4) =$</span>', accept=prob(1, 6),
             exp=r'$\dfrac{1}{2} \cdot \dfrac{2}{6} = \dfrac{2}{12} = \dfrac{1}{6}$.'),
        dict(q=r'A bag holds $4$ green and $6$ orange tiles. Two tiles are drawn with replacement. $P(\text{both green}) =$', accept=prob(16, 100),
             exp=r'$\dfrac{4}{10} \cdot \dfrac{4}{10} = \dfrac{16}{100} = \dfrac{4}{25}$.'),
        dict(q=r'A bag holds $4$ green and $6$ orange tiles. Two tiles are drawn without replacement. $P(\text{both orange}) =$', accept=prob(30, 90),
             exp=r'$\dfrac{6}{10} \cdot \dfrac{5}{9} = \dfrac{30}{90} = \dfrac{1}{3}$.'),
        dict(q=r'$P(A) = 0.4$ and $P(B) = 0.25$, and the events $A$ and $B$ cannot happen together. $P(A \text{ or } B) =$', accept=['0.65', '13/20', '65%'],
             exp=r'With no overlap, add: $0.4 + 0.25 = 0.65$.'),
    ]),
    dict(sec='C. Overlaps and “given”', items=[
        dict(q=r'A class has $25$ students: $14$ take art, $12$ take music, and $6$ take both. The number of students who take art or music is', accept=['20'],
             exp=r'$14 + 12 - 6 = 20$.'),
        dict(q=r'A class has $25$ students, and $20$ of them take art or music. One student is chosen at random. $P(\text{takes neither}) =$', accept=prob(5, 25),
             exp=r'$25 - 20 = 5$ students take neither: $\dfrac{5}{25} = \dfrac{1}{5}$.'),
        dict(q=r'A club has $40$ students. Of the $25$ seniors in the club, $10$ play chess. A senior from the club is chosen at random. $P(\text{plays chess}) =$', accept=prob(10, 25),
             exp=r'The group is the $25$ seniors, not all $40$ students: $\dfrac{10}{25} = \dfrac{2}{5}$.'),
        dict(q=r'A lot holds $80$ cars. Of the $32$ red cars, $12$ are electric. A car is chosen at random from the lot. $P(\text{red and electric}) =$', accept=prob(12, 80),
             exp=r'The group is all $80$ cars, and $12$ are both red and electric: $\dfrac{12}{80} = \dfrac{3}{20}$.'),
    ]),
    dict(sec='D. Counting', items=[
        dict(q=r'A shop offers $7$ flavors of frozen yogurt and $4$ toppings. The number of ways to choose one flavor and one topping is', accept=['28'],
             exp=r'$7 \cdot 4 = 28$.'),
        dict(q=r'$\dfrac{6!}{4!} =$', accept=['30'],
             exp=r'$\dfrac{6!}{4!} = \dfrac{6 \cdot 5 \cdot 4!}{4!} = 6 \cdot 5 = 30$. The $4!$ cancels.'),
        dict(q=r'The number of ways to arrange the letters A, B, C and D in a row is', accept=['24'],
             exp=r'$4! = 4 \cdot 3 \cdot 2 \cdot 1 = 24$.'),
        dict(q=r'A $3$-letter code uses the letters A through F, and no letter is repeated. The number of possible codes is', accept=['120'],
             exp=r'$6 \cdot 5 \cdot 4 = 120$.'),
    ]),
    dict(sec='E. Permutations, combinations and expected value', items=[
        dict(mc=True, q='In which of these situations does the order of the choices matter?',
             opts=[r'Choosing $3$ friends to invite to a movie', r'Choosing $2$ toppings for a pizza',
                   r'Choosing a $4$-digit code for a lock', r'Choosing $5$ books to pack for a trip'], correct=2,
             exp=r'A code such as $1234$ is different from $4321$, so order matters. In the other three, the same items in a different order make the same group.'),
        dict(q=r'The number of $3$-person teams that can be formed from $6$ players is', accept=['20'],
             exp=r'Order does not matter: $\dfrac{6 \cdot 5 \cdot 4}{3!} = \dfrac{120}{6} = 20$.'),
        dict(q=r'The number of ways to award a first prize and a second prize among $9$ contestants is', accept=['72'],
             exp=r'Order matters: $9 \cdot 8 = 72$.'),
        dict(q=r'A quantity takes the values $2$, $4$ and $10$ with probabilities $0.5$, $0.25$ and $0.25$. Its expected value is', accept=['4.5', '9/2'],
             exp=r'$2(0.5) + 4(0.25) + 10(0.25)$ $= 1 + 1 + 2.5 = 4.5$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A bag contains $9$ red marbles, $6$ white marbles and $5$ blue marbles. One marble is drawn at random. What is the probability that the marble is NOT white?',
         options=[r'$\dfrac{3}{10}$', r'$\dfrac{3}{7}$', r'$\dfrac{9}{20}$', r'$\dfrac{7}{10}$'], correct=3,
         sol=r'<strong>Given:</strong> $9 + 6 + 5 = 20$ marbles, and $6$ of them are white.<br><br><strong>Count the marbles that are not white:</strong> $20 - 6 = 14$.<br><strong>Divide by the total:</strong> $\dfrac{14}{20} = \dfrac{7}{10}$.<br><strong>Or use the complement:</strong> $1 - \dfrac{6}{20} = \dfrac{14}{20}$.',
         trap=r'Choice A is the probability that the marble is white, and the question asks for NOT white. Choice B compares the $6$ white marbles with the $14$ others, but the denominator of a probability is the total, $20$. Choice C counts only the red marbles and leaves out the blue ones.'),
    dict(ess=True, type='mc', diff='Easy', fig='p2',
         stem=r'The rectangular board shown above is $12$ inches long and $10$ inches wide, and the shaded square has sides of $6$ inches. A point on the board is chosen at random. What is the probability that the point is in the shaded square?',
         options=[r'$\dfrac{1}{20}$', r'$\dfrac{3}{10}$', r'$\dfrac{1}{2}$', r'$\dfrac{3}{5}$'], correct=1,
         sol=r'<strong>Given:</strong> a board that is $12$ by $10$, with a shaded square of side $6$.<br><br><strong>Area of the board:</strong> $12 \cdot 10 = 120$ square inches.<br><strong>Area of the square:</strong> $6 \cdot 6 = 36$ square inches.<br><strong>Divide:</strong> $\dfrac{36}{120} = \dfrac{3}{10}$.',
         trap=r'Choices C and D compare lengths: $\dfrac{6}{12}$ and $\dfrac{6}{10}$. The point is chosen from a region, so compare areas. Choice A divides the side length $6$ by the area $120$.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'The probability that a certain machine part fails during a test is $0.3$, and the parts fail independently of one another. If $2$ parts are tested, what is the probability that at least one of them fails?',
         options=['$0.09$', '$0.49$', '$0.51$', '$0.60$'], correct=2,
         sol=r'<strong>Given:</strong> each part fails with probability $0.3$, so each part passes with probability $0.7$.<br><br><strong>Probability that neither part fails:</strong> $(0.7)(0.7) = 0.49$.<br><strong>Subtract from $1$:</strong> $1 - 0.49 = 0.51$.',
         trap=r'Choice D adds $0.3 + 0.3$, which counts the case where both parts fail twice. Choice B is the probability that neither part fails. Choice A is the probability that both parts fail.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A teacher has $12$ name cards: $7$ for juniors and $5$ for seniors. She draws $2$ cards at random, without replacement. What is the probability that both cards are for seniors?',
         options=[r'$\dfrac{5}{33}$', r'$\dfrac{25}{144}$', r'$\dfrac{25}{132}$', r'$\dfrac{5}{12}$'], correct=0,
         sol=r'<strong>Given:</strong> $12$ cards, $5$ of them for seniors, and the first card is not put back.<br><br><strong>First card:</strong> $\dfrac{5}{12}$.<br><strong>Second card:</strong> $4$ senior cards are left among $11$ cards, so $\dfrac{4}{11}$.<br><strong>Multiply:</strong> $\dfrac{5}{12} \cdot \dfrac{4}{11} = \dfrac{20}{132} = \dfrac{5}{33}$.',
         trap=r'Choice B is $\dfrac{5}{12} \cdot \dfrac{5}{12}$, the probability with replacement. Choice C lowers the total to $11$ but keeps $5$ senior cards. Both counts drop by $1$. Choice D is the probability for the first card alone.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'Of the $60$ members of a hiking club, $36$ own a tent, $27$ own a kayak, and $15$ own both. If one member is chosen at random, what is the probability that the member owns a tent or a kayak?',
         options=[r'$\dfrac{1}{5}$', r'$\dfrac{1}{4}$', r'$\dfrac{3}{5}$', r'$\dfrac{4}{5}$'], correct=3,
         sol=r'<strong>Given:</strong> $60$ members: $36$ with a tent, $27$ with a kayak, and $15$ with both.<br><br><strong>Add the two groups and subtract the overlap:</strong> $36 + 27 - 15 = 48$.<br><strong>Divide by the total:</strong> $\dfrac{48}{60} = \dfrac{4}{5}$.',
         trap=r'Adding $36 + 27$ gives $63$, which is more than the $60$ members. That is the sign that the $15$ members with both were counted twice. Choice A is the probability that a member owns neither. Choice B is the probability of both, and choice C is the probability of a tent.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The table below sorts $80$ students by grade and by whether they have a part-time job.' + vtab(*two_way(JOBS))
              + r'If a student in grade 11 is chosen at random, what is the probability that the student has a part-time job?',
         options=[r'$\dfrac{3}{20}$', r'$\dfrac{4}{15}$', r'$\dfrac{3}{8}$', r'$\dfrac{2}{5}$'], correct=1,
         sol=r'<strong>Given:</strong> the student is chosen from grade 11, so the group is the $45$ students in that row.<br><br><strong>Find the count:</strong> $12$ of the grade 11 students have a job.<br><strong>Divide by the row total:</strong> $\dfrac{12}{45} = \dfrac{4}{15}$.',
         trap=r'Choice A divides by all $80$ students: $\dfrac{12}{80}$. Choice D divides by the $30$ students with a job, which answers a different question: the probability that a student with a job is in grade 11. Choice C is the probability that any student has a job, $\dfrac{30}{80}$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A $4$-digit code is formed from the digits $1$ through $6$. No digit is used more than once, and the first digit must be even. How many different codes are possible?',
         options=['$60$', '$90$', '$180$', '$360$'], correct=2,
         sol=r'<strong>Given:</strong> $6$ digits, $4$ spots, no repeats, and an even digit in the first spot.<br><br><strong>Fill the restricted spot first:</strong> the first digit is $2$, $4$ or $6$, which is $3$ options.<br><strong>Fill the other spots:</strong> $5$ digits are left, then $4$, then $3$.<br><strong>Multiply:</strong> $3 \cdot 5 \cdot 4 \cdot 3 = 180$.',
         trap=r'Choice D is $6 \cdot 5 \cdot 4 \cdot 3$, which ignores the rule for the first digit. Choice A is $5 \cdot 4 \cdot 3$, which leaves out the $3$ options for the first digit. Choice B is $3 \cdot 6 \cdot 5$, which fills only three spots and forgets that the first digit has been used.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A bag contains $8$ red marbles and $12$ blue marbles. How many red marbles must be added to the bag so that the probability of drawing a red marble at random is $\dfrac{3}{5}$?',
         options=['$4$', '$10$', '$12$', '$18$'], correct=1,
         sol=r'<strong>Given:</strong> $8$ red and $12$ blue marbles. Let $x$ be the number of red marbles added.<br><br><strong>Write the new probability:</strong> the bag will hold $8 + x$ red marbles and $20 + x$ marbles in all, so $\dfrac{8 + x}{20 + x} = \dfrac{3}{5}$.<br><strong>Cross-multiply:</strong> $5(8 + x) = 3(20 + x)$, so $40 + 5x = 60 + 3x$.<br><strong>Solve:</strong> $2x = 20$, so $x = 10$.<br><strong>Check:</strong> $\dfrac{18}{30} = \dfrac{3}{5}$. ✓',
         trap=r'Choice A makes the red count $12$, which is $\dfrac{3}{5}$ of the old total, $20$. Adding marbles changes the total too, so $x$ belongs in the top and in the bottom of the fraction. Choice D is the number of red marbles after the change, not the number added. Choice C is the number of blue marbles.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'A coach will choose $4$ of the $7$ players on a team to be co-captains. The $4$ co-captains have the same role. How many different groups of $4$ co-captains are possible?',
         options=['$35$', '$210$', '$840$', r'$2{,}401$'], correct=0,
         sol=r'<strong>Given:</strong> $4$ players are chosen from $7$, and the order does not matter.<br><br><strong>Count the ordered choices:</strong> $7 \cdot 6 \cdot 5 \cdot 4 = 840$.<br><strong>Divide by the number of orders of $4$ players:</strong> $4! = 24$, and $\dfrac{840}{24} = 35$.<br><strong>A shortcut:</strong> choosing $4$ players to include is the same as choosing $3$ to leave out, and $\dfrac{7 \cdot 6 \cdot 5}{3!} = 35$.',
         trap=r'Choice C is the ordered count, which treats the same four players in a different order as a new group. Choice B divides $840$ by $4$ where it should divide by $4! = 24$. Choice D is $7^4$, which lets a player be chosen more than once.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The table below gives the probability of each possible number of goals that a team scores in a game.' + vtab(*dist(GOALS))
              + r'What is the expected number of goals that the team scores in a game?',
         options=['$0.4$', '$1$', '$1.3$', '$1.5$'], correct=2,
         sol=r'<strong>Given:</strong> the values $0$, $1$, $2$ and $3$ with probabilities $0.2$, $0.4$, $0.3$ and $0.1$, which add to $1$.<br><br><strong>Multiply each value by its probability:</strong> $0(0.2) = 0$, &nbsp; $1(0.4) = 0.4$, &nbsp; $2(0.3) = 0.6$ &nbsp; and &nbsp; $3(0.1) = 0.3$.<br><strong>Add:</strong> $0 + 0.4 + 0.6 + 0.3 = 1.3$.',
         trap=r'Choice D is the plain average of $0$, $1$, $2$ and $3$, which would be right only if the four values were equally likely. Choice B is the most likely number of goals, not the expected value. Choice A is the largest probability in the table.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'A bag contains $5$ red chips and $4$ blue chips. Two chips are drawn at random, without replacement. What is the probability that the two chips are different colors?',
         options=[r'$\dfrac{20}{81}$', r'$\dfrac{5}{18}$', r'$\dfrac{40}{81}$', r'$\dfrac{5}{9}$'], correct=3,
         sol=r'<strong>Given:</strong> $9$ chips, $5$ red and $4$ blue, drawn without replacement.<br><br><strong>Step 1: red, then blue.</strong> $\dfrac{5}{9} \cdot \dfrac{4}{8} = \dfrac{20}{72}$.<br><strong>Step 2: blue, then red.</strong> $\dfrac{4}{9} \cdot \dfrac{5}{8} = \dfrac{20}{72}$.<br><strong>Step 3: add the two orders.</strong> $\dfrac{20}{72} + \dfrac{20}{72} = \dfrac{40}{72} = \dfrac{5}{9}$.<br><strong>Check with the complement:</strong> the chips are the same color with probability $\dfrac{5}{9} \cdot \dfrac{4}{8} + \dfrac{4}{9} \cdot \dfrac{3}{8} = \dfrac{32}{72}$, and $1 - \dfrac{32}{72} = \dfrac{40}{72}$. ✓',
         trap=r'When a result can happen in more than one order, find each order and add. Choice B is one order only, $\dfrac{20}{72}$. Choices A and C use $\dfrac{5}{9} \cdot \dfrac{4}{9}$, which is the probability with replacement: A for one order and C for both.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'In a survey of $200$ students, half are in grade 9 and half are in grade 10. Of the grade 9 students, $30\%$ have a locker. Of the grade 10 students, $60\%$ have a locker. If a student with a locker is chosen at random, what is the probability that the student is in grade 9?',
         options=[r'$\dfrac{3}{20}$', r'$\dfrac{3}{10}$', r'$\dfrac{1}{3}$', r'$\dfrac{9}{20}$'], correct=2,
         sol=r'<strong>Given:</strong> $100$ students in each grade. The student is chosen from the students with a locker.<br><br><strong>Step 1: turn the percents into counts.</strong> In grade 9, $30\%$ of $100$ is $30$ students with a locker. In grade 10, $60\%$ of $100$ is $60$ students.<br><strong>Step 2: find the group.</strong> $30 + 60 = 90$ students have a locker.<br><strong>Step 3: divide.</strong> $\dfrac{30}{90} = \dfrac{1}{3}$.',
         trap=r'When a question gives percents of different groups, build the two-way table with counts, then read the “given” group from it. Choice B is $30\%$, the probability that a grade 9 student has a locker, which reverses the condition. Choice A divides the $30$ students by all $200$. Choice D is the probability that a student has a locker, $\dfrac{90}{200}$.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='c3',
         stem=r'In the figure above, a circle is inscribed in a square with sides of length $8$. A point inside the square is chosen at random. What is the probability that the point is NOT inside the circle?',
         options=[r'$1 - \dfrac{\pi}{4}$', r'$\dfrac{\pi}{8}$', r'$1 - \dfrac{\pi}{8}$', r'$\dfrac{\pi}{4}$'], correct=0,
         sol=r'<strong>Given:</strong> the square has side $8$, so the circle has diameter $8$ and radius $4$.<br><br><strong>Step 1: area of the square.</strong> $8^2 = 64$.<br><strong>Step 2: area of the circle.</strong> $\pi(4)^2 = 16\pi$.<br><strong>Step 3: probability that the point is inside the circle.</strong> $\dfrac{16\pi}{64} = \dfrac{\pi}{4}$, which is about $0.785$.<br><strong>Step 4: take the complement.</strong> $1 - \dfrac{\pi}{4}$, which is about $0.215$.',
         trap=r'For a random point, compare areas, and use the complement for NOT. Choice D is the probability that the point is inside the circle. Choices B and C use the circumference, $8\pi$, in place of the area, $16\pi$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'Ana, Ben and three other friends sit in a row of $5$ seats. In how many of the possible seating orders are Ana and Ben NOT next to each other?',
         options=['$48$', '$60$', '$72$', '$96$'], correct=2,
         sol=r'<strong>Given:</strong> $5$ people in $5$ seats. Counting the orders with Ana and Ben apart has many cases, so count the opposite and subtract.<br><br><strong>Step 1: all orders.</strong> $5! = 120$.<br><strong>Step 2: orders with Ana and Ben together.</strong> Treat the pair as one block. The block and the $3$ other friends make $4$ items, which can be arranged in $4! = 24$ ways. Inside the block, Ana and Ben can sit in $2$ orders: $24 \cdot 2 = 48$.<br><strong>Step 3: subtract.</strong> $120 - 48 = 72$.',
         trap=r'The complement works for counting too: all the arrangements minus the ones you do not want. Choice A is the number of orders with Ana and Ben together, which answers the opposite question. Choice D subtracts only $24$, which misses the $2$ orders inside the block. Choice B is half of $120$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'A committee of $3$ people is chosen at random from a group of $4$ teachers and $6$ students. What is the probability that the committee has exactly $2$ teachers?',
         options=[r'$\dfrac{1}{20}$', r'$\dfrac{3}{10}$', r'$\dfrac{2}{5}$', r'$\dfrac{3}{5}$'], correct=1,
         sol=r'<strong>Given:</strong> $10$ people and a committee of $3$, so order does not matter.<br><br><strong>Step 1: count all the committees.</strong> $\dfrac{10 \cdot 9 \cdot 8}{3!} = \dfrac{720}{6} = 120$.<br><strong>Step 2: choose $2$ of the $4$ teachers.</strong> $\dfrac{4 \cdot 3}{2} = 6$ ways.<br><strong>Step 3: choose $1$ of the $6$ students.</strong> $6$ ways.<br><strong>Step 4: multiply, then divide.</strong> $6 \cdot 6 = 36$ committees have exactly $2$ teachers, and $\dfrac{36}{120} = \dfrac{3}{10}$.',
         trap=r'A probability can be a count of groups over a count of groups, with combinations in the top and in the bottom. Choice A uses only the $6$ pairs of teachers and leaves out the choice of a student. Choice C is $\dfrac{4}{10}$, the fraction of the group who are teachers. Choice D is $\dfrac{6}{10}$, the fraction who are students.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'In a game, a player rolls a fair number cube with faces $1$ through $6$. The player wins $\$12$ for a $6$, wins $\$3$ for a $4$ or a $5$, and loses $x$ dollars for any other roll. For what value of $x$ is the expected value of the game $0$?',
         options=['$3$', '$6$', '$12$', '$15$'], correct=1,
         sol=r'<strong>Given:</strong> a win of $12$ with probability $\dfrac{1}{6}$, a win of $3$ with probability $\dfrac{2}{6}$, and a loss of $x$ with probability $\dfrac{3}{6}$.<br><br><strong>Step 1: write the expected value.</strong> $E = 12 \cdot \dfrac{1}{6} + 3 \cdot \dfrac{2}{6} - x \cdot \dfrac{3}{6}$.<br><strong>Step 2: simplify.</strong> $E = 2 + 1 - \dfrac{x}{2} = 3 - \dfrac{x}{2}$.<br><strong>Step 3: set the expected value equal to $0$.</strong> $3 - \dfrac{x}{2} = 0$, so $x = 6$.',
         trap=r'A loss enters the expected value as a negative amount, weighted by its own probability. Choice A stops at $3$, the expected winnings, without dividing by the probability of a loss, $\dfrac{1}{2}$. Choice D adds the two prizes, and choice C matches the largest prize. Neither one uses the probabilities.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'A box holds $7$ blue pens, $8$ black pens and $5$ red pens. One pen is chosen at random. What is the probability that the pen is NOT black?',
         opts=[r'$\dfrac{2}{5}$', r'$\dfrac{3}{5}$', r'$\dfrac{13}{20}$', r'$\dfrac{3}{4}$'], correct=1,
         exp=r'There are $20$ pens, and $20 - 8 = 12$ of them are not black: $\dfrac{12}{20} = \dfrac{3}{5}$. The value $\dfrac{2}{5}$ is the probability that the pen is black.'),
    dict(q=r'A bag holds $3$ red tiles and $7$ green tiles. Two tiles are drawn at random, without replacement. What is the probability that both tiles are green?',
         opts=[r'$\dfrac{7}{15}$', r'$\dfrac{49}{100}$', r'$\dfrac{2}{3}$', r'$\dfrac{7}{10}$'], correct=0,
         exp=r'$\dfrac{7}{10} \cdot \dfrac{6}{9} = \dfrac{42}{90} = \dfrac{7}{15}$. The value $\dfrac{49}{100}$ is the probability with replacement, and $\dfrac{7}{10}$ is the probability for the first tile alone.'),
    dict(q=r'A quiz has $3$ true-false questions followed by $2$ multiple-choice questions with $4$ choices each. In how many different ways can a student answer all $5$ questions?',
         opts=['$14$', '$48$', '$128$', r'$1{,}024$'], correct=2,
         exp=r'Multiply the options for each question: $2 \cdot 2 \cdot 2 \cdot 4 \cdot 4 = 128$. The value $14$ comes from adding the options, $2 + 2 + 2 + 4 + 4$, where the counting principle multiplies.'),
]


# ───────────────────────── Figures ─────────────────────────
def R3(v):
    return round(v, 3)


def spinner(labels, needle):
    """A circle cut into equal sections, labeled clockwise from the top, with a needle pointing into section `needle` (counted from 0)."""
    n, r = len(labels), 3
    ang = lambda k: math.radians(90 - 360 * k / n)                     # the boundary before section k
    mid = lambda k: math.radians(90 - 360 * (k + 0.5) / n)
    segs = [dict(a=[0, 0], b=[R3(r * math.cos(ang(k))), R3(r * math.sin(ang(k)))], cls='thin') for k in range(n)]
    segs.append(dict(a=[0, 0], b=[R3(1.4 * math.cos(mid(needle))), R3(1.4 * math.sin(mid(needle)))], cls='ln2'))
    texts = [dict(at=[R3(2.15 * math.cos(mid(k))), R3(2.15 * math.sin(mid(k)))], t=str(lab)) for k, lab in enumerate(labels)]
    return dict(box=[-3.3, -3.3, 3.3, 3.3], w=220, h=220, circles=[dict(c=[0, 0], r=r)], segs=segs, dots=[[0, 0]], texts=texts)


def tree(a, na, b, nb):
    """Two draws without replacement from na items of kind a and nb of kind b: branches, the fraction on each branch,
    and the product at the end of each path."""
    n = na + nb
    left = {a: na, b: nb}
    root, lvl1 = (0, 0), {a: (2.7, 1.9), b: (2.7, -1.9)}
    ends = [(a, a, (5.7, 2.9)), (a, b, (5.7, 0.9)), (b, a, (5.7, -0.9)), (b, b, (5.7, -2.9))]
    segs, texts, paths = [], [], []

    def branch(p, q, gap_p, label):
        """A branch from p toward q, with its fraction beside the middle: above a rising branch, below a falling one,
        pushed out along the normal far enough that the text clears the line."""
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        s = [R3(p[0] + ux * gap_p), R3(p[1] + uy * gap_p)]
        e = [R3(q[0] - ux * 0.42), R3(q[1] - uy * 0.42)]
        segs.append(dict(a=s, b=e, cls='thin'))
        half_w, half_h = 3.3 * len(label), 5.5                           # half of the label's box, in pixels
        d = half_w * abs(uy) + half_h * abs(ux) + 4.5                    # how far its center must sit from the line
        texts.append(dict(at=[R3((s[0] + e[0]) / 2), R3((s[1] + e[1]) / 2)], t=label, cls='up',
                          dx=round(-abs(uy) * d, 1), dy=round((-ux * d if uy > 0 else ux * d) - 0.5, 1)))

    for k in (a, b):
        branch(root, lvl1[k], 0.12, '%d/%d' % (left[k], n))
        texts.append(dict(at=list(lvl1[k]), t=k, cls='g'))
    for first, second, pos in ends:
        rest = dict(left)
        rest[first] -= 1
        branch(lvl1[first], pos, 0.42, '%d/%d' % (rest[second], n - 1))
        texts.append(dict(at=list(pos), t=second, cls='g'))
        num, den = left[first] * rest[second], n * (n - 1)
        texts.append(dict(at=[6.25, pos[1]], t='%d/%d · %d/%d = %d/%d' % (left[first], n, rest[second], n - 1, num, den), cls='up', anc='start'))
        paths.append((first, second, num, den))
    return dict(box=[-0.3, -3.5, 10.9, 3.5], w=356, h=226, segs=segs, dots=[list(root)], texts=texts), paths


FIGS = {}
TREES = {}

# --- Rule 1: a spinner with 8 equal sections
SPIN = [1, 2, 3, 4, 5, 6, 7, 8]
FIGS['r_spin'] = spinner(SPIN, 1)
FIGS['r_spin']['alt'] = 'a spinner: a circle divided into 8 equal sections numbered 1 through 8, with a needle at the center'

# --- Rule 3: two draws without replacement from 5 red and 3 blue marbles
FIGS['r_tree'], TREES['r_tree'] = tree('R', 5, 'B', 3)
FIGS['r_tree']['alt'] = ('a tree diagram for two draws without replacement from 5 red and 3 blue marbles: the first draw is red with probability 5/8 '
                         'or blue with probability 3/8; after red, the second is red with 4/7 or blue with 3/7; after blue, red with 5/7 or blue with 2/7; '
                         'the four paths have probabilities 20/56, 15/56, 15/56 and 6/56')

# --- Rule 4: a class of 36: 20 play a sport, 15 play an instrument, 8 do both
VENN = dict(total=36, a=20, b=15, both=8, a_name='Sport', b_name='Instrument')
_only_a, _only_b = VENN['a'] - VENN['both'], VENN['b'] - VENN['both']
_neither = VENN['total'] - _only_a - _only_b - VENN['both']
FIGS['r_venn'] = dict(box=[-4.6, -3.1, 4.6, 3.1], w=300, h=212,
    alt='a Venn diagram of 36 students: 12 play only a sport, 8 play a sport and an instrument, 7 play only an instrument, and 9 do neither',
    polys=[dict(pts=[[-4.45, -2.95], [4.45, -2.95], [4.45, 2.95], [-4.45, 2.95]], cls='tile')],
    circles=[dict(c=[-1.15, -0.25], r=2.05), dict(c=[1.15, -0.25], r=2.05)],
    texts=[dict(at=[-2.15, -0.25], t=str(_only_a)), dict(at=[0, -0.25], t=str(VENN['both'])), dict(at=[2.15, -0.25], t=str(_only_b)),
           dict(at=[3.85, -2.4], t=str(_neither)),
           dict(at=[-2.3, 2.35], t=VENN['a_name'], cls='note'), dict(at=[2.3, 2.35], t=VENN['b_name'], cls='note')])

# --- Step 1: the 36 sums for two rolls of a number cube
_g = dict(box=[0, 0, 7, 7], w=270, h=292, note='first roll across the top, second roll down',
    alt='a table of the 36 sums for two rolls of a number cube: the first roll is across the top, the second roll is down the side, and each cell shows the sum, from 2 through 12',
    polys=[dict(pts=[[0, 6], [7, 6], [7, 7], [0, 7]], cls='shade'), dict(pts=[[0, 0], [1, 0], [1, 6], [0, 6]], cls='shade')],
    segs=[dict(a=[k, 0], b=[k, 7], cls='thin') for k in range(8)] + [dict(a=[0, k], b=[7, k], cls='thin') for k in range(8)],
    texts=[dict(at=[0.5, 6.5], t='+')])
for i in range(1, 7):
    _g['texts'].append(dict(at=[i + 0.5, 6.5], t=str(i)))
    _g['texts'].append(dict(at=[0.5, 6.5 - i], t=str(i)))
    for j in range(1, 7):
        _g['texts'].append(dict(at=[i + 0.5, 6.5 - j], t=str(i + j)))
FIGS['s1'] = _g

# --- Step 3: two socks without replacement from 6 black and 3 white
FIGS['s3'], TREES['s3'] = tree('B', 6, 'W', 3)
FIGS['s3']['alt'] = ('a tree diagram for two socks taken without replacement from 6 black and 3 white: the first sock is black with probability 6/9 '
                     'or white with probability 3/9; after black, the second is black with 5/8 or white with 3/8; after white, black with 6/8 or white with 2/8; '
                     'the four paths have probabilities 30/72, 18/72, 18/72 and 6/72')

# --- Practice 2: a 12 by 10 board with a shaded square of side 6
BOARD = dict(w=12, h=10, side=6, at=(3, 2))
_x, _y, _s = BOARD['at'][0], BOARD['at'][1], BOARD['side']
_sq = [[_x, _y], [_x + _s, _y], [_x + _s, _y + _s], [_x, _y + _s]]
FIGS['p2'] = dict(box=[-0.6, -1.9, BOARD['w'] + 2.6, BOARD['h'] + 0.4], w=300, h=250,
    alt='a rectangle 12 inches long and 10 inches wide with a shaded square inside it whose sides are 6 inches',
    polys=[dict(pts=[[0, 0], [BOARD['w'], 0], [BOARD['w'], BOARD['h']], [0, BOARD['h']]], cls='tile'), dict(pts=_sq, cls='shade')],
    segs=[dict(a=_sq[k], b=_sq[(k + 1) % 4], cls='thin') for k in range(4)],
    sides=[dict(a=[0, 0], b=[BOARD['w'], 0], t='12 in', off=-15, cls='g'), dict(a=[BOARD['w'], 0], b=[BOARD['w'], BOARD['h']], t='10 in', off=-26, cls='g'),
           dict(a=_sq[3], b=_sq[2], t='6 in', off=-14, cls='g'), dict(a=_sq[1], b=_sq[2], t='6 in', off=24, cls='g')])

# --- Challenge 3: a circle inscribed in a square of side 8
SQUARE = 8
FIGS['c3'] = dict(box=[-0.6, -1.5, SQUARE + 0.6, SQUARE + 0.5], w=230, h=244,
    alt='a circle inscribed in a square with sides of length 8: the circle touches the middle of each side of the square',
    polys=[dict(pts=[[0, 0], [SQUARE, 0], [SQUARE, SQUARE], [0, SQUARE]], cls='tile')],
    circles=[dict(c=[SQUARE / 2, SQUARE / 2], r=SQUARE / 2)],
    sides=[dict(a=[0, 0], b=[SQUARE, 0], t=str(SQUARE), off=-15)])



# extra cases for the browser test of the typed-answer grader: a probability as a fraction, a decimal or a percent
TEST = dict(grader=[
    ('1/4', prob(1, 4), True), ('2/8', prob(1, 4), True), ('0.25', prob(1, 4), True), ('.25', prob(1, 4), True), ('25%', prob(1, 4), True), ('25 %', prob(1, 4), True),
    ('25', prob(1, 4), False), ('0.3', prob(1, 4), False), ('4/1', prob(1, 4), False), ('75%', prob(1, 4), False), ('2.5%', prob(1, 4), False),
    ('1/3', prob(1, 3), True), ('2/6', prob(1, 3), True), ('0.333', prob(1, 3), True), ('0.3333', prob(1, 3), True), ('0.33', prob(1, 3), True), ('33.3%', prob(1, 3), True),
    ('33.33%', prob(1, 3), True), ('33%', prob(1, 3), True), ('0.3', prob(1, 3), False), ('33', prob(1, 3), False), ('30%', prob(1, 3), False), ('3/1', prob(1, 3), False), ('0.34', prob(1, 3), False),
    ('5/12', prob(5, 12), True), ('0.417', prob(5, 12), True), ('0.42', prob(5, 12), True), ('41.7%', prob(5, 12), True), ('42%', prob(5, 12), True), ('0.4', prob(5, 12), False), ('12/5', prob(5, 12), False),
    ('0.88', ['0.88', '22/25', '88%'], True), ('88%', ['0.88', '22/25', '88%'], True), ('44/50', ['0.88', '22/25', '88%'], True), ('0.12', ['0.88', '22/25', '88%'], False), ('88', ['0.88', '22/25', '88%'], False),
], not_accepted=[('f0_0', '13/20'), ('f1_1', '0.4'), ('f2_0', '26'), ('f3_3', '216'), ('f4_3', '5.33')])


# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for probability and counting',
    chip='PROBABILITY, COUNTING',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>a probability is a fraction, the outcomes you want over the outcomes that are possible.</strong> '
               r'A bag with $3$ red marbles and $5$ blue marbles has $8$ equally likely outcomes, so the probability of drawing a red marble is $\dfrac{3}{8}$. '
               r'Most of the rules on this sheet are ways to find one of those two counts. A complement counts what is left over, “and” and “or” combine events, '
               r'a two-way table changes the total, and the counting rules handle a sample space that is too large to list. '
               r'Each question asks you to decide what is being counted, and what it is being counted out of.</p>'),
    note3='There is no time limit here. Each answer is a number. You can enter a probability as a fraction such as 3/8, as a decimal such as 0.375, '
          'or as a percent such as 37.5%; all three are accepted.',
    ask='Before you compute, note what the question asks for: a probability, a count or an expected value. Then note the group that the outcomes come from: the whole sample space, or only part of it.',
    calc='These questions can be worked by hand, and the calculator can help you check a product or reduce a fraction.',
    second_ideas='a result that can happen in two orders, a table built from percents, a random point in a region, a count found by subtracting, '
                 'a probability built from two counts of groups, an expected value with an unknown',
    shape='When a probability question names a smaller group, I ______ before I divide.',
    next_time='a probability or counting question shows up',
    links=[
        'For a one-page list of statistics and probability formulas, see ' + link('test-prep/act/ACT-Stats-Probability-Review.html', 'ACT Math: Statistics &amp; Probability Review') + '. '
        'For more practice turning fractions into percents and back, see ' + link('test-prep/sat/SAT-Math-6-Percentages.html', 'SAT Math: Percentages'),
        'For other ACT Math topics, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions') + ', '
        + link('test-prep/act/ACT-Math-Trigonometry.html', 'ACT Math: Trigonometry') + ', '
        + link('test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', 'ACT Math: Complex Numbers, Matrices and Vectors') + ' and '
        + link('test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html', 'ACT Math: Exponents, Radicals and Logarithms'),
    ],
)
# keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
PAGE['page_css'] = PAGE.get('page_css', '') + '\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }'
PAGE['report_css'] = PAGE.get('report_css', '') + 'mjx-container[jax="SVG"] > svg{margin-top:4px}'
PAGE['page_css'] = PAGE.get('page_css', '') + '\n@media (max-width: 380px) { .tight { font-size: 0.9em; } }'      # one long label is set a little smaller on a narrow phone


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
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
