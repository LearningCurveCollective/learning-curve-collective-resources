#!/usr/bin/env python3
"""Builds ACT-Math-Statistics-and-Data.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_statistics_data.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_probability_counting.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_statistics_data.py imports this file and recomputes the answer key, the tables and the graphs.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - bar graphs, dot plots, circle graphs and scatterplots are drawn by the shell's geometry-figure renderer from the
    data lists below (bar_chart, dot_plot, circle_graph, scatter), so a graph and the numbers in its question
    cannot drift apart; the page and the tutor report get a style for the bars and the grid lines;
  - frequency tables and the stem-and-leaf plot are written from the same data lists.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Statistics and Data'
KEY = 'act-statistics-data-sheet:rule'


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


# ───────────────────────── Data behind the tables and graphs ─────────────────────────
RATINGS = dict(name='Rating', values=[1, 2, 3, 4, 5], freqs=[2, 3, 5, 6, 4])                  # Rule 3: 20 ratings
STEMS = [(6, [4, 8]), (7, [1, 5, 5, 9]), (8, [0, 2, 6]), (9, [3])]                            # Rule 5: 10 test scores
ABSENCES = dict(name='Absences', values=[0, 1, 2, 3, 4], freqs=[9, 6, 4, 4, 2])               # challenge 2: 25 students
CARS = dict(cats=['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], vals=[6, 9, 4, 11, 10], step=2, top=12)   # Rule 5: cars sold each day
BOOKS = dict(cats=['0', '1', '2', '3', '4'], vals=[3, 6, 5, 4, 2], step=1, top=7)               # step 5: books read by 20 members
CUSTOMERS = dict(cats=['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], vals=[40, 55, 30, 65, 60], step=10, top=70)   # practice 6
PETS = {0: 3, 1: 5, 2: 4, 3: 2, 4: 0, 5: 1}                                                  # Rule 5: pets in 15 households
QUIZ = {6: 2, 7: 3, 8: 4, 9: 2, 10: 1}                                                       # Skill Practice 13: 12 quiz scores
SIBLINGS = {0: 3, 1: 2, 2: 2, 3: 3, 4: 5}                                                    # practice 8: 15 students
TEN = {2: 1, 3: 2, 4: 3, 5: 1, 6: 1, 7: 1, 8: 0, 9: 0, 10: 0, 11: 0, 12: 1}                  # challenge 4: 10 values
SET_A = [5, 5, 6, 6, 6, 7, 7]                                                                # Rule 6: same mean, small spread
SET_B = [1, 3, 5, 6, 7, 9, 11]                                                               # Rule 6: same mean, large spread
SCHOOL = dict(total=240, parts=[('Bus', 40), ('Car', 25), ('Walk', 20), ('Bike', 15)])       # Rule 5: how 240 students get to school
BUDGET = dict(total=600, parts=[('Food', 35), ('Supplies', 30), ('Travel', 20), ('Other', 15)])   # Skill Practice 15
# scatterplots: the points, and the line of best fit y = m x + b (the least-squares line for these points)
STUDY = dict(m=4, b=56, pts=[(1, 61), (2, 66), (3, 65), (4, 69), (5, 79), (6, 78), (7, 87), (8, 87)])
COURSE = dict(m=-3, b=75, pts=[(2, 68), (3, 69), (4, 60), (5, 62), (6, 56), (7, 52), (8, 54), (9, 47)])
VALUE = dict(m=-2, b=24, pts=[(1, 23), (2, 21), (3, 16), (4, 15), (5, 16), (6, 10), (7, 9), (8, 10)])
# box plots: five = (least, first quartile, median, third quartile, greatest); the number line runs from lo to hi
BOX_SCORES = dict(five=(40, 55, 65, 80, 95), lo=40, hi=100, label=10, tick=5)                    # Rule 8: test scores
BOX_HOURS = dict(five=(2, 6, 8, 14, 18), lo=0, hi=20, label=2, tick=2)                           # Skill Practice 23: hours volunteered
BOX_EXAM = dict(five=(45, 60, 70, 85, 90), lo=40, hi=100, label=10, tick=5)                      # practice 11: exam scores of 80 students


def freq_table(t, label='Frequency'):
    return [t['name']] + [m(v) for v in t['values']], [[label] + [m(v) for v in t['freqs']]]


def stem_table():
    """The stem-and-leaf plot as a narrow two-column table with a rule between the stems and the leaves."""
    t = table(['Stem', 'Leaf'], [[m(s), ' &nbsp;'.join(m(v) for v in leaves)] for s, leaves in STEMS])
    assert t.count('<div class="tbl-wrap">') == 1
    return t.replace('<div class="tbl-wrap">', '<div class="tbl-wrap stem">')


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Statistics questions belong to the Statistics and Probability reporting category, which ACT lists at '
    r'$12$ to $15$ percent of the scored math questions. The description that ACT publishes for that category begins with the '
    r'center and spread of distributions, and it also names data collection methods and relationships in bivariate data. Averages and medians appear again in '
    r'ACT’s description of the Integrating Essential Skills category, which is $20$ percent of the scored questions. This sheet covers '
    r'five skills that these questions use most: the three measures of center, the total behind an average, weighted averages, the '
    r'effect of a new value, and reading tables and graphs. Four less common skills complete the list: range and standard '
    r'deviation, scatterplots with a line of best fit, quartiles and box plots, and samples and surveys. ACT states that knowledge of basic formulas is assumed, so the starred '
    r'rules are worth knowing from memory. As you practice, start by identifying the question type. Then decide whether you need '
    r'a total, a middle value or a reading from a graph, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Mean, median and mode',
           r'Three numbers describe the center of a data set. The mean is the sum of the values divided by how many there are. '
           r'The median is the middle value once the data are in order. The mode is the value that appears most often.',
           '<div class="fbox">\n'
           + frow('mean', r'$\text{mean} = \dfrac{\text{sum of the values}}{\text{number of values}}$')
           + frow('median', 'put the values in order first. With an odd number of values, it is the middle one. With an even number, it is the mean of the two middle values')
           + frow('where to look', r'in an ordered list of $n$ values, the median is at position $\dfrac{n + 1}{2}$. A position such as $4.5$ means halfway between the $4$th and $5$th values')
           + frow('mode', 'the most common value. A data set can have one mode, more than one mode, or no mode')
           + frow('“average”', 'in these questions, “average” means the mean')
           + '</div>\n'
           + ex('A', r'The data are $4$, $9$, $6$, $13$ and $8$. The sum is $4 + 9 + 6 + 13 + 8 = 40$, so the mean is $\dfrac{40}{5} = 8$.')
           + ex('B', r'The data are $12$, $3$, $15$, $8$ and $7$. In order they are $3$, $7$, $8$, $12$, $15$. The middle value is the third one, so the median is $8$. The mean is $\dfrac{45}{5} = 9$, which is a different number.')
           + ex('C', r'The data are $6$, $10$, $2$, $14$, $11$ and $7$. In order they are $2$, $6$, $7$, $10$, $11$, $14$. There are six values, so the median is the mean of the third and fourth: $\dfrac{7 + 10}{2} = 8.5$.')
           + ex('D', r'In the list $4$, $7$, $7$, $9$, $10$, $10$, $10$, $12$, the value $10$ appears three times, more than any other value, so the mode is $10$. The list $3$, $3$, $5$, $8$, $8$ has two modes, $3$ and $8$.')
           + ex('E', r'A runner’s times for four races are $52$, $49$, $55$ and $48$ seconds. The mean time is $\dfrac{52 + 49 + 55 + 48}{4} = \dfrac{204}{4} = 51$ seconds.')
           + note(r'The median depends on order, not on where a value sits in the list as written. The median also does not have to be one of the data values, as Example C shows.'))
    + rule(2, 'The total behind an average',
           r'A mean hides a total. Multiply the mean by the number of values to get the sum. Most questions about a missing value '
           r'or about a score that is needed are questions about that sum.',
           '<div class="fbox">\n'
           + frow('the total', r'$\text{sum} = \text{mean} \cdot \text{number of values}$')
           + frow('a missing value', 'find the total that the mean requires, then subtract the values you know')
           + frow('a needed score', 'find the total for the target mean, then subtract the total so far')
           + frow('a value removed', 'subtract it from the total, and divide by one fewer value')
           + frow('balance check', 'the distances above the mean and the distances below the mean add to the same amount')
           + '</div>\n'
           + ex('A', r'The mean of $5$ numbers is $12$. Their sum is $5 \cdot 12 = 60$.')
           + ex('B', r'Four of a student’s five test scores are $82$, $90$, $76$ and $88$, and the mean of all five is $85$. The total must be $5 \cdot 85 = 425$. The four known scores add to $336$, so the fifth score is $425 - 336 = 89$.')
           + ex('C', r'After $3$ quizzes, a student’s mean is $84$, so the total so far is $3 \cdot 84 = 252$. For a mean of $86$ after $4$ quizzes, the total must be $4 \cdot 86 = 344$. The fourth quiz needs $344 - 252 = 92$.')
           + ex('D', r'The mean of $6$ numbers is $15$, so their sum is $90$. One of the numbers, $25$, is removed. The other five add to $90 - 25 = 65$, and their mean is $\dfrac{65}{5} = 13$.')
           + ex('E', r'The scores $70$, $83$ and $x$ have a mean of $80$. The score $70$ is $10$ below the mean and $83$ is $3$ above it, so $x$ must be $7$ above the mean: $x = 87$. Check: $\dfrac{70 + 83 + 87}{3} = \dfrac{240}{3} = 80$.')
           + note(r'A mean of $85$ on five tests does not say that any one score was $85$. It says that the five scores add to $425$.'))
    + rule(3, 'Weighted averages',
           r'When groups of different sizes are combined, the mean of the whole is usually not the mean of the group means. '
           r'Go back to totals: add the totals of the groups, then divide by the total count.',
           '<div class="fbox">\n'
           + frow('combined mean', r'$\text{mean} = \dfrac{\text{sum of the group totals}}{\text{total number of values}}$')
           + frow('frequency table', 'multiply each value by its frequency, add the products, and divide by the total frequency')
           + frow('percent weights', 'multiply each score by its weight written as a decimal, then add')
           + frow('quick check', 'the combined mean is between the group means, and closer to the mean of the larger group')
           + '</div>\n'
           + ex('A', r'One class has $20$ students with a mean score of $80$. Another class has $30$ students with a mean score of $90$. The totals are $20 \cdot 80 = 1{,}600$ and $30 \cdot 90 = 2{,}700$, so the mean for all $50$ students is $\dfrac{4{,}300}{50} = 86$. It is closer to $90$ because more students are in that class.')
           + note(r'The table shows $20$ ratings of a movie, from $1$ star to $5$ stars. Example B uses it.')
           + table(*freq_table(RATINGS))
           + ex('B', r'The sum of the $20$ ratings is $1(2) + 2(3) + 3(5) + 4(6) + 5(4)$ $= 2 + 6 + 15 + 24 + 20 = 67$. The mean rating is $\dfrac{67}{20} = 3.35$.')
           + ex('C', r'A course grade is $20\%$ homework, $30\%$ quizzes and $50\%$ final exam. A student has $90$ on homework, $80$ on quizzes and $86$ on the final exam. The grade is $0.2(90) + 0.3(80) + 0.5(86)$ $= 18 + 24 + 43 = 85$.')
           + ex('D', r'A mix uses $3$ pounds of nuts that cost $\$4$ per pound and $2$ pounds of dried fruit that costs $\$9$ per pound. The mix costs $3(4) + 2(9) = 30$ dollars for $5$ pounds, which is $\dfrac{30}{5} = 6$ dollars per pound.')
           + ex('E', r'A class of $20$ students has a mean score of $74$, and the $12$ students in the morning group have a mean of $70$. The class total is $20 \cdot 74 = 1{,}480$ and the morning total is $12 \cdot 70 = 840$. The other $8$ students have a total of $1{,}480 - 840 = 640$, so their mean is $\dfrac{640}{8} = 80$.')
           + note(r'A plain average of the group means is correct only when the groups are the same size.'))
    + rule(4, 'How a new value moves the mean and the median',
           r'A new value pulls the mean toward itself. A value above the mean raises the mean, and a value below the mean lowers it. '
           r'The median responds only to the order of the values, so one extreme value moves it very little.',
           '<div class="fbox">\n'
           + frow('new value above the mean', 'the mean goes up')
           + frow('new value below the mean', 'the mean goes down')
           + frow('new value equal to the mean', 'the mean stays the same')
           + frow('new mean', r'$\text{new mean}$ $= \dfrac{\text{old total} + \text{new value}}{\text{old count} + 1}$')
           + frow('add $k$ to every value', r'the mean and the median both go up by $k$')
           + frow('multiply every value by $k$', r'the mean and the median are both multiplied by $k$')
           + '</div>\n'
           + ex('A', r'The data $10$, $12$, $14$, $16$, $18$ have a mean of $14$ and a median of $14$. Add the value $44$. The new mean is $\dfrac{70 + 44}{6} = 19$, and the new median is $\dfrac{14 + 16}{2} = 15$. The mean rose by $5$, and the median rose by $1$.')
           + ex('B', r'Five scores have a mean of $80$, so their total is $400$. A sixth score of $92$ makes the total $492$, and the new mean is $\dfrac{492}{6} = 82$.')
           + ex('C', r'Seven values have a mean of $30$. If the value $30$ is added, the total becomes $210 + 30 = 240$ and the mean is $\dfrac{240}{8} = 30$. A new value equal to the mean leaves the mean where it was.')
           + ex('D', r'Eight numbers have a mean of $25$, so their total is $200$. One number, $41$, is replaced by $17$. The total drops by $24$ to $176$, and the new mean is $\dfrac{176}{8} = 22$. A shortcut: the mean drops by $\dfrac{24}{8} = 3$.')
           + ex('E', r'Every worker at a shop gets a raise of $\$500$ a year. The mean salary and the median salary each go up by $\$500$.')
           + note(r'When a data set has a few values that are much larger or much smaller than the rest, the median is often the better description of a typical value.'))
    + rule(5, 'Reading tables and graphs',
           r'A graph is a table drawn as a picture. Before you compute, read the title, the labels and the scale. Then take from '
           r'the graph only the numbers that the question needs.',
           '<div class="fbox">\n'
           + frow('bar graph', r'the height of a bar is the amount for its category. Check the scale: one grid line may stand for $2$, $5$ or $10$')
           + frow('dot plot', 'each dot is one data value, so the number of dots above a value is its frequency')
           + frow('frequency table', 'the frequencies add to the number of data values')
           + frow('circle graph', r'each sector is a percent of the whole, and the percents add to $100$. Multiply the percent, as a decimal, by the total to get the amount')
           + frow('stem-and-leaf plot', r'the stem is the tens digit and each leaf is a ones digit, so stem $6$ with leaf $4$ is the value $64$')
           + '</div>\n'
           + figslot('r_bar')
           + ex('A', r'The bar graph shows the number of cars a dealer sold each day. The scale goes up by $2$, and the bar for Thursday ends halfway between $10$ and $12$, so it stands for $11$. The total for the week is $6 + 9 + 4 + 11 + 10 = 40$ cars, and the mean is $\dfrac{40}{5} = 8$ cars per day.')
           + ex('B', r'From the same graph, Thursday’s sales were $11 - 4 = 7$ more than Wednesday’s. Friday’s sales were $\dfrac{10}{40} = \dfrac{1}{4}$ of the week’s total, which is $25\%$.')
           + figslot('r_dot')
           + ex('C', r'The dot plot shows the number of pets in each of $15$ households: $3 + 5 + 4 + 2 + 1 = 15$ dots. The median is the $8$th value. Counting from the left, the first $3$ values are $0$ and the next $5$ values are $1$, so the median is $1$. The mode is also $1$, the tallest column.')
           + ex('D', r'For the mean of the same data, multiply each value by its number of dots: $0(3) + 1(5) + 2(4)$ ${} + 3(2) + 5(1) = 24$ pets. The mean is $\dfrac{24}{15} = 1.6$ pets.')
           + figslot('r_circle')
           + ex('E', r'The circle graph shows how the $240$ students at a school get there. The number who walk is $0.20 \cdot 240 = 48$. The bus sector is $40 - 25 = 15$ percentage points larger than the car sector, which is $0.15 \cdot 240 = 36$ more students.')
           + note(r'The stem-and-leaf plot shows $10$ test scores, from $64$ to $93$. Example F uses it.')
           + stem_table()
           + ex('F', r'The plot lists the scores in order, so the median of the $10$ scores is the mean of the $5$th and $6$th: $\dfrac{75 + 79}{2} = 77$. The mode is $75$, and the range is $93 - 64 = 29$.')
           + note(r'A graph of frequencies shows how many times each value appears. To find a mean or a median from it, count each value as many times as its bar or column shows.'))
    + rule(6, 'Range and standard deviation',
           r'The center does not tell the whole story. Two data sets can have the same mean and look very different. The range and '
           r'the standard deviation both measure how spread out the values are.',
           '<div class="fbox">\n'
           + frow('range', r'$\text{range} = \text{greatest value}$ ${} - \text{least value}$')
           + frow('standard deviation', 'a typical distance between a data value and the mean. Values packed close to the mean give a small standard deviation, and values far from the mean give a large one')
           + frow('all values equal', r'the range and the standard deviation are both $0$')
           + frow('add $k$ to every value', 'the center moves, and the range and the standard deviation stay the same')
           + frow('multiply every value by $k$', r'for a positive number $k$, the range and the standard deviation are multiplied by $k$')
           + frow('on this sheet', 'the questions ask you to compare standard deviations from the data or from a graph. No formula is needed')
           + '</div>\n'
           + ex('A', r'The range of $12$, $7$, $19$, $4$ and $15$ is $19 - 4 = 15$.')
           + figslot('r_sd')
           + ex('B', r'Set A and Set B above each have $7$ values and a mean of $6$. The range of Set A is $7 - 5 = 2$, and the range of Set B is $11 - 1 = 10$. The values in Set B are farther from the mean, so Set B has the greater standard deviation.')
           + ex('C', r'Each of these data sets has a mean of $10$: $\{10, 10, 10, 10\}$, $\{8, 9, 11, 12\}$ and $\{2, 6, 14, 18\}$. The first has a standard deviation of $0$. The third has the greatest standard deviation, because its values are farthest from $10$.')
           + ex('D', r'Add $5$ to every value in $\{2, 6, 14, 18\}$ to get $\{7, 11, 19, 23\}$. The mean goes from $10$ to $15$. The range is still $23 - 7 = 16$, and the standard deviation does not change, because each value is as far from the new mean as it was from the old one.')
           + ex('E', r'Multiply every value in $\{8, 9, 11, 12\}$ by $3$ to get $\{24, 27, 33, 36\}$. The range goes from $4$ to $36 - 24 = 12$, three times as large, and so does the standard deviation.')
           + note(r'A single value far from the others increases the range and the standard deviation. Removing that value makes both smaller.'),
           star=False)
    + rule(7, 'Scatterplots and lines of best fit',
           r'A scatterplot shows two measurements for each person or item, as one point. A line of best fit runs through the middle '
           r'of the points and describes the trend. Its equation turns an $x$-value into a predicted $y$-value.',
           '<div class="fbox">\n'
           + frow('positive association', r'the points rise from left to right: as $x$ increases, $y$ tends to increase')
           + frow('negative association', r'the points fall from left to right: as $x$ increases, $y$ tends to decrease')
           + frow('prediction', r'substitute the $x$-value into the equation of the line, or read the height of the line at that $x$')
           + frow('slope', r'the predicted change in $y$ for each increase of $1$ in $x$')
           + frow('$y$-intercept', r'the predicted value of $y$ when $x = 0$')
           + frow('above or below', 'a point above the line has an actual value that is greater than the predicted value. A point below the line has an actual value that is less')
           + '</div>\n'
           + figslot('r_scatter')
           + ex('A', r'The scatterplot shows hours of study and test scores for $8$ students, with the line of best fit $y = 4x + 56$. The points rise from left to right, so the association is positive.')
           + ex('B', r'For a student who studies $6$ hours, the line predicts a score of $4(6) + 56 = 80$.')
           + ex('C', r'The slope is $4$: each additional hour of study goes with a predicted score that is $4$ points higher. The $y$-intercept is $56$: the predicted score for a student who does not study.')
           + ex('D', r'One student studied $5$ hours and scored $79$. The line predicts $4(5) + 56 = 76$, so the actual score is $79 - 76 = 3$ points above the prediction. That point is above the line.')
           + ex('E', r'For $x = 12$ hours the line gives $4(12) + 56 = 104$, which is more than a perfect score of $100$. The data stop at $8$ hours, and a prediction far outside the data may not make sense.')
           + note(r'A line of best fit describes a trend. It does not show that one quantity causes the other.'),
           star=False)
    + rule(8, 'Quartiles and box plots',
           r'The median splits an ordered data set into a lower half and an upper half. The quartiles are the medians of those two '
           r'halves. A box plot draws the least value, the two quartiles, the median and the greatest value on one number line.',
           '<div class="fbox">\n'
           + frow('first quartile', r'$Q_1$ is the median of the lower half of the ordered data')
           + frow('third quartile', r'$Q_3$ is the median of the upper half of the ordered data')
           + frow('odd number of values', 'the middle value is the median, and it is left out of both halves')
           + frow('interquartile range', r'$\text{IQR} = Q_3 - Q_1$, the spread of the middle half of the data')
           + frow('box plot', r'the box runs from $Q_1$ to $Q_3$, with a line inside it at the median. The two whiskers reach out to the least value and the greatest value')
           + frow('four parts', 'each whisker and each part of the box holds about a quarter of the values')
           + '</div>\n'
           + ex('A', r'The $11$ values $2$, $4$, $5$, $7$, $8$, $10$, $11$, $14$, $15$, $18$, $21$ are in order. The median is the $6$th value, $10$. The lower half is $2$, $4$, $5$, $7$, $8$, so $Q_1 = 5$. The upper half is $11$, $14$, $15$, $18$, $21$, so $Q_3 = 15$. The interquartile range is $15 - 5 = 10$.')
           + ex('B', r'The $8$ values $12$, $15$, $16$, $20$, $22$, $25$, $29$, $31$ are in order. The median is $\dfrac{20 + 22}{2} = 21$. The lower half is $12$, $15$, $16$, $20$, so $Q_1 = \dfrac{15 + 16}{2} = 15.5$. The upper half is $22$, $25$, $29$, $31$, so $Q_3 = \dfrac{25 + 29}{2} = 27$. The interquartile range is $27 - 15.5 = 11.5$.')
           + figslot('r_box')
           + ex('C', r'In the box plot above, the least score is $40$, the first quartile is $55$, the median is $65$, the third quartile is $80$ and the greatest score is $95$. The interquartile range is $80 - 55 = 25$, and the range is $95 - 40 = 55$.')
           + ex('D', r'In the same box plot, about half of the scores are between $55$ and $80$, and about a quarter of the scores are $80$ or greater.')
           + note(r'A box plot shows five numbers, not the individual values. It does not show the mean or how many values there are.'),
           star=False)
    + rule(9, 'Samples and surveys',
           r'A survey usually measures a sample, which is a part of the whole group. The whole group is called the population. '
           r'What a sample can tell you about the population depends on how the sample was chosen.',
           '<div class="fbox">\n'
           + frow('population', 'the whole group that the question is about')
           + frow('sample', 'the part of the population that is measured')
           + frow('random sample', 'every member of the population has the same chance of being chosen. Results from a random sample can be applied to the population it was drawn from')
           + frow('biased sample', 'some members are more likely to be chosen than others, as with volunteers or one convenient group. Its results may not match the population')
           + frow('estimate', 'multiply the fraction found in a random sample by the size of the population')
           + '</div>\n'
           + ex('A', r'A county has $15{,}000$ households. In a random sample of $250$ households, $90$ have a vegetable garden. The fraction in the sample is $\dfrac{90}{250} = 0.36$, so about $0.36 \cdot 15{,}000 = 5{,}400$ households in the county are expected to have one.')
           + ex('B', 'To learn which sport the students of a school like best, a reporter asks only the members of the soccer team. That sample is likely to favor soccer, so its results do not describe the whole school. Students chosen at random from a list of all the students would give a sample that can stand for the school.')
           + note('A larger random sample usually gives a closer estimate. A larger sample does not repair a method that favors one part of the population.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and reading mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'finding the middle before putting the values in order', r'The median of $12$, $3$, $15$, $8$, $7$ is $8$, not $15$. The value $15$ is in the middle of the list as written, but the ordered list is $3$, $7$, $8$, $12$, $15$.')
    + mistake(2, 'averaging group means when the groups have different sizes', r'A class of $20$ with a mean of $80$ and a class of $30$ with a mean of $90$ have a combined mean of $86$, not $85$. Add the totals, $1{,}600 + 2{,}700$, and divide by $50$.')
    + mistake(3, 'dividing by the number of different values in a frequency table', r'For the ratings table in Rule 3, the mean is $\dfrac{67}{20} = 3.35$, not $\dfrac{67}{5} = 13.4$. The table lists $5$ different ratings, but it stands for $20$ ratings in all.')
    + mistake(4, 'dividing by the old count after a value is added', r'Five scores total $400$, and a sixth score of $92$ is added. The new mean is $\dfrac{492}{6} = 82$, not $\dfrac{492}{5} = 98.4$. The count went up by one.')
    + mistake(5, 'reading a bar without checking the scale', r'In the graph in Rule 5, the grid lines are $2$ cars apart. The bar for Tuesday ends halfway between $8$ and $10$, so it stands for $9$ cars, not $8.5$.')
    + mistake(6, 'treating a percent on a circle graph as a count', r'In the circle graph in Rule 5, the Walk sector is $20\%$. That is $0.20 \cdot 240 = 48$ students, not $20$ students.')
    + mistake(7, 'reading the line as the actual data', r'In the scatterplot in Rule 7, the line gives $76$ for $5$ hours of study. That is a prediction. The student who studied $5$ hours scored $79$.')
    + mistake(8, 'reading a longer part of a box plot as more values', r'In the box plot in Rule 8, the left whisker runs from $40$ to $55$, and the left part of the box runs from $55$ to $65$. The whisker is longer, but each part holds about a quarter of the scores. A longer part means that those scores are more spread out.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Mean, median and mode',
         rule=r'mean: add, then divide by the count &nbsp;·&nbsp; median: order, then find the middle &nbsp;·&nbsp; mode: most common',
         say='Write the values in order before anything else. The ordered list gives you the median and the mode at a glance, and it makes the sum easier to check.',
         prob=r'The weights, in pounds, of $7$ packages are $14$, $9$, $21$, $9$, $12$, $17$ and $23$. What are the mean, the median and the mode of the weights?',
         sol=r'<strong>Given:</strong> $7$ weights, listed in no particular order.<br><strong>Step 1: put the values in order.</strong> $9$, $9$, $12$, $14$, $17$, $21$, $23$.<br><strong>Step 2: find the mean.</strong> The sum is $9 + 9 + 12 + 14$ ${} + 17 + 21 + 23 = 105$, so the mean is $\dfrac{105}{7} = 15$ pounds.<br><strong>Step 3: find the median.</strong> With $7$ values, the median is the $4$th value in order, which is $14$ pounds.<br><strong>Step 4: find the mode.</strong> The value $9$ appears twice and every other value appears once, so the mode is $9$ pounds.',
         trap=r'Taking the $4$th number in the list as written, which is $9$, as the median. The list in the question is not in order. After ordering, the $4$th value is $14$.',
         micro=dict(q=r'The median of $8$, $3$, $10$, $5$, $12$ and $6$ is', accept=['7'],
                    exp=r'In order the values are $3$, $5$, $6$, $8$, $10$, $12$. The median is the mean of the two middle values: $\dfrac{6 + 8}{2} = 7$.')),
    dict(ess=True, name='Rule 2: The total behind an average',
         rule=r'$\text{sum}$ $= \text{mean} \cdot \text{number of values}$ &nbsp;·&nbsp; needed score = target total − total so far',
         say='Turn each mean into a total as soon as you see it. Then the question becomes a subtraction.',
         prob=r'After $4$ games, a bowler’s mean score is $132$. What score does she need in her fifth game to raise her mean score to $136$?',
         sol=r'<strong>Given:</strong> a mean of $132$ for $4$ games, and a target mean of $136$ for $5$ games.<br><strong>Step 1: find the total so far.</strong> $4 \cdot 132 = 528$.<br><strong>Step 2: find the total she needs.</strong> $5 \cdot 136 = 680$.<br><strong>Step 3: subtract.</strong> $680 - 528 = 152$.<br><strong>Check with balance:</strong> each of the first $4$ games is $4$ points below the target, which is $16$ points in all. The fifth game must be $16$ above the target: $136 + 16 = 152$. ✓',
         trap=r'Answering $140$, on the idea that one game $4$ points above the target makes up for a mean that is $4$ points below it. The fifth game has to make up $4$ points for each of the $4$ earlier games.',
         micro=dict(q=r'The mean of $6$ numbers is $9$. Five of the numbers are $4$, $7$, $9$, $12$ and $14$. The sixth number is', accept=['8'],
                    exp=r'The sum must be $6 \cdot 9 = 54$. The five known numbers add to $46$, so the sixth is $54 - 46 = 8$.')),
    dict(ess=True, name='Rule 3: Weighted averages',
         rule=r'$\text{mean}$ $= \dfrac{\text{sum of the group totals}}{\text{total number of values}}$',
         say='Find a total for each group, then add the totals. Divide by the number of items in all the groups together.',
         prob=r'A store sold $40$ shirts at a mean price of $\$18$ and $10$ jackets at a mean price of $\$48$. What was the mean price of the $50$ items?',
         sol=r'<strong>Given:</strong> $40$ items with a mean of $18$ dollars and $10$ items with a mean of $48$ dollars.<br><strong>Step 1: find each total.</strong> Shirts: $40 \cdot 18 = 720$ dollars. Jackets: $10 \cdot 48 = 480$ dollars.<br><strong>Step 2: add the totals.</strong> $720 + 480 = 1{,}200$ dollars.<br><strong>Step 3: divide by the total count.</strong> $\dfrac{1{,}200}{50} = 24$ dollars.<br><strong>Check:</strong> $24$ is between $18$ and $48$, and closer to $18$, the mean of the larger group. ✓',
         trap=r'Averaging the two prices: $\dfrac{18 + 48}{2} = 33$. That treats the shirts and the jackets as equal groups, but there are four times as many shirts.',
         micro=dict(q=r'A class of $12$ students has a mean score of $75$. A class of $18$ students has a mean score of $85$. The mean score of all $30$ students is', accept=['81'],
                    exp=r'The totals are $12 \cdot 75 = 900$ and $18 \cdot 85 = 1{,}530$. The combined mean is $\dfrac{2{,}430}{30} = 81$.')),
    dict(ess=True, name='Rule 4: How a new value moves the mean and the median',
         rule=r'$\text{new mean}$ $= \dfrac{\text{old total} + \text{new value}}{\text{old count} + 1}$ &nbsp;·&nbsp; the median follows the order',
         say='Work with the total for the mean and with the ordered list for the median. They respond to a new value in different ways.',
         prob=r'The $7$ values $3$, $5$, $6$, $8$, $9$, $10$ and $15$ have a mean of $8$ and a median of $8$. The value $40$ is added to the data. What are the new mean and the new median?',
         sol=r'<strong>Given:</strong> $7$ values in order, with a total of $7 \cdot 8 = 56$.<br><strong>Step 1: find the new mean.</strong> The new total is $56 + 40 = 96$, and there are now $8$ values: $\dfrac{96}{8} = 12$.<br><strong>Step 2: find the new median.</strong> The ordered list is now $3$, $5$, $6$, $8$, $9$, $10$, $15$, $40$. With $8$ values, the median is the mean of the $4$th and $5$th: $\dfrac{8 + 9}{2} = 8.5$.<br><strong>Step 3: compare.</strong> The mean rose by $4$, and the median rose by $0.5$.',
         trap=r'Averaging the old mean with the new value: $\dfrac{8 + 40}{2} = 24$. The old mean stands for $7$ values, so it has to count $7$ times. Use the totals.',
         micro=dict(q=r'Six numbers have a mean of $15$. A seventh number, $29$, is added. The new mean is', accept=['17'],
                    exp=r'The old total is $6 \cdot 15 = 90$. The new mean is $\dfrac{90 + 29}{7} = \dfrac{119}{7} = 17$.')),
    dict(ess=True, name='Rule 5: Reading tables and graphs',
         rule='read the labels and the scale first &nbsp;·&nbsp; in a graph of frequencies, each bar counts data values',
         say='Decide what the bars count before you use them. Here each bar tells how many members read that number of books, so the data values are along the bottom.',
         fig='s5',
         prob=r'The bar graph above shows the number of books read last month by each of the $20$ members of a club. What is the mean number of books read? What is the median?',
         sol=r'<strong>Given:</strong> $3$ members read $0$ books, $6$ read $1$, $5$ read $2$, $4$ read $3$ and $2$ read $4$.<br><strong>Step 1: check the count.</strong> $3 + 6 + 5 + 4 + 2 = 20$ members. ✓<br><strong>Step 2: find the total number of books.</strong> $0(3) + 1(6) + 2(5) + 3(4) + 4(2)$ $= 0 + 6 + 10 + 12 + 8 = 36$.<br><strong>Step 3: find the mean.</strong> $\dfrac{36}{20} = 1.8$ books.<br><strong>Step 4: find the median.</strong> With $20$ values, the median is the mean of the $10$th and $11$th. The first $3$ values are $0$ and the next $6$ are $1$, which covers $9$ values. The $10$th through $14$th values are $2$, so the median is $2$ books.',
         trap=r'Averaging the heights of the bars: $\dfrac{3 + 6 + 5 + 4 + 2}{5} = 4$. The heights are frequencies. They tell how many members, not how many books.',
         micro=dict(q=r'Use the bar graph above. The number of members who read at least $3$ books is', accept=['6'],
                    exp=r'Add the last two bars: $4 + 2 = 6$ members.')),
    dict(ess=False, name='Rule 6: Range and standard deviation',
         rule=r'$\text{range} = \text{greatest value}$ ${} - \text{least value}$ &nbsp;·&nbsp; standard deviation: how far the values are from the mean',
         say='To compare standard deviations, find the mean of each set and look at how far the values sit from it. You do not need a formula.',
         prob=r'Data set P is $20$, $22$, $24$, $26$, $28$. Data set Q is $4$, $14$, $24$, $34$, $44$. Compare the means, the ranges and the standard deviations of the two sets. Then suppose every value in set Q is increased by $10$. What happens to its mean, its range and its standard deviation?',
         sol=r'<strong>Given:</strong> two sets of $5$ values, each in order.<br><strong>Step 1: compare the means.</strong> Each set is evenly spaced around its middle value, $24$, so both means are $24$.<br><strong>Step 2: compare the ranges.</strong> For P, $28 - 20 = 8$. For Q, $44 - 4 = 40$.<br><strong>Step 3: compare the standard deviations.</strong> The values of P are $0$, $2$ or $4$ away from the mean. The values of Q are $0$, $10$ or $20$ away. Set Q has the greater standard deviation.<br><strong>Step 4: shift set Q.</strong> The new set is $14$, $24$, $34$, $44$, $54$. The mean goes up by $10$ to $34$. The range is still $54 - 14 = 40$, and the standard deviation does not change.',
         trap=r'Deciding that the two sets have the same spread because they have the same mean and the same median. Center and spread are separate questions. Check the distances from the mean.',
         micro=dict(mc=True, q='Which of these data sets has the greatest standard deviation?',
                    opts=[r'$\{5, 5, 5, 5\}$', r'$\{4, 5, 5, 6\}$', r'$\{1, 3, 7, 9\}$', r'$\{3, 4, 6, 7\}$'], correct=2,
                    exp=r'Each set has a mean of $5$. The values $1$, $3$, $7$ and $9$ are the farthest from $5$, so that set has the greatest standard deviation. The set $\{5, 5, 5, 5\}$ has a standard deviation of $0$.')),
    dict(ess=False, name='Rule 7: Scatterplots and lines of best fit',
         rule=r'prediction: put $x$ into the equation of the line &nbsp;·&nbsp; slope: predicted change in $y$ when $x$ goes up by $1$',
         say='Keep two kinds of values apart: the actual values are the points, and the predicted values are on the line.',
         fig='s7',
         prob=r'The scatterplot above shows, for $8$ runners, the hours of practice per week, $x$, and the time in seconds to finish an obstacle course, $y$. The line of best fit is $y = -3x + 75$. What time does the line predict for a runner who practices $7$ hours per week? What does the slope mean here? The runner in the data who practiced $7$ hours finished in $52$ seconds. How does that compare with the prediction?',
         sol=r'<strong>Given:</strong> the line $y = -3x + 75$, and the data point $(7, 52)$.<br><strong>Step 1: predict.</strong> $-3(7) + 75 = 54$ seconds.<br><strong>Step 2: read the slope.</strong> The slope is $-3$. Each additional hour of practice per week goes with a predicted time that is $3$ seconds shorter.<br><strong>Step 3: compare actual and predicted.</strong> $54 - 52 = 2$. The runner finished $2$ seconds faster than the line predicts, so the point $(7, 52)$ is below the line.',
         trap=r'Dropping the negative sign and computing $3(7) + 75 = 96$. The points fall from left to right, so more practice goes with a shorter time. A prediction of $96$ seconds would be far above every point on the graph.',
         micro=dict(q=r'A line of best fit is $y = 1.5x + 20$. The predicted value of $y$ when $x = 12$ is', accept=['38'],
                    exp=r'$1.5(12) + 20 = 18 + 20 = 38$.')),
    dict(ess=False, name='Rule 8: Quartiles and box plots',
         rule=r'$\text{IQR} = Q_3 - Q_1$ &nbsp;·&nbsp; box: from $Q_1$ to $Q_3$, with a line at the median &nbsp;·&nbsp; whiskers: out to the least and greatest values',
         say='Put the values in order and find the median. Then find the median of each half. A box plot shows five numbers: the least value, the first quartile, the median, the third quartile and the greatest value.',
         prob=r'The numbers of points that a team scored in its $10$ games are $31$, $18$, $24$, $40$, $27$, $22$, $36$, $29$, $25$ and $33$. Find the median, the first quartile, the third quartile and the interquartile range. Then describe the box plot of these data.',
         sol=r'<strong>Given:</strong> $10$ values, not in order.<br><strong>Step 1: put the values in order.</strong> $18$, $22$, $24$, $25$, $27$, $29$, $31$, $33$, $36$, $40$.<br><strong>Step 2: find the median.</strong> With $10$ values, it is the mean of the $5$th and $6$th: $\dfrac{27 + 29}{2} = 28$.<br><strong>Step 3: find the quartiles.</strong> The lower half is $18$, $22$, $24$, $25$, $27$, so $Q_1 = 24$. The upper half is $29$, $31$, $33$, $36$, $40$, so $Q_3 = 33$.<br><strong>Step 4: subtract.</strong> The interquartile range is $33 - 24 = 9$.<br><strong>Step 5: describe the box plot.</strong> The box runs from $24$ to $33$, with a line at $28$. The whiskers run from $18$ to $24$ and from $33$ to $40$.',
         trap=r'Giving the range in place of the interquartile range. The range is $40 - 18 = 22$, the spread of all the values. The interquartile range, $9$, is the spread of the middle half.',
         micro=dict(q=r'The first quartile of $5$, $8$, $10$, $15$, $19$, $23$ and $30$ is', accept=['8'],
                    exp=r'The median is the $4$th value, $15$. The lower half is $5$, $8$, $10$, and its middle value is $8$.')),
    dict(ess=False, name='Rule 9: Samples and surveys',
         rule='random sample: every member has the same chance of being chosen &nbsp;·&nbsp; estimate: the fraction in the sample times the size of the population',
         say='Ask two questions. How was the sample chosen? If it was chosen at random, what fraction of the sample has the property?',
         prob=r'A factory makes $6{,}000$ batteries in a day. An inspector tests a random sample of $120$ of them and finds that $9$ are defective. About how many of the batteries made that day would be expected to be defective? A second inspector tests only the last $120$ batteries made that day. Why might that sample give a different result?',
         sol=r'<strong>Given:</strong> a population of $6{,}000$ batteries, and a random sample of $120$ with $9$ defective.<br><strong>Step 1: find the fraction in the sample.</strong> $\dfrac{9}{120} = 0.075$.<br><strong>Step 2: apply it to the population.</strong> $0.075 \cdot 6{,}000 = 450$ batteries.<br><strong>Step 3: look at the second sample.</strong> The last $120$ batteries come from one part of the day. If the machines run differently late in the day, those batteries would not match the rest. That sample is not random, so its result may not describe all $6{,}000$ batteries.',
         trap=r'Reporting the $9$ as the answer. The $9$ describes the sample of $120$. The estimate for all $6{,}000$ batteries uses the fraction $\dfrac{9}{120}$.',
         micro=dict(q=r'In a random sample of $40$ of the $1{,}000$ customers of a store, $14$ paid with cash. Based on the sample, the expected number of the $1{,}000$ customers who paid with cash is', accept=['350'],
                    exp=r'The fraction in the sample is $\dfrac{14}{40} = 0.35$, and $0.35 \cdot 1{,}000 = 350$.')),
]
LAST_STARRED_STEP_INDEX = 4

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Mean, median and mode', items=[
        dict(q=r'The mean of $15$, $22$, $18$ and $25$ is', accept=['20'],
             exp=r'$\dfrac{15 + 22 + 18 + 25}{4} = \dfrac{80}{4} = 20$.'),
        dict(q=r'The median of $31$, $12$, $25$, $18$ and $40$ is', accept=['25'],
             exp=r'In order the values are $12$, $18$, $25$, $31$, $40$. The middle value is $25$.'),
        dict(q=r'The mode of $6$, $9$, $9$, $11$, $6$, $9$ and $14$ is', accept=['9'],
             exp=r'The value $9$ appears three times, more than any other value.'),
        dict(q=r'The median of $2.5$, $4$, $1.5$, $6$, $3$ and $5$ is', accept=['3.5', '7/2'],
             exp=r'In order the values are $1.5$, $2.5$, $3$, $4$, $5$, $6$. The median is $\dfrac{3 + 4}{2} = 3.5$.'),
    ]),
    dict(sec='B. Totals and missing values', items=[
        dict(q=r'The mean of $8$ numbers is $12.5$. The sum of the $8$ numbers is', accept=['100'],
             exp=r'$8 \cdot 12.5 = 100$.'),
        dict(q=r'Four numbers have a mean of $30$. Three of them are $24$, $35$ and $28$. The fourth number is', accept=['33'],
             exp=r'The sum must be $4 \cdot 30 = 120$. The three known numbers add to $87$, so the fourth is $120 - 87 = 33$.'),
        dict(q=r'A student scores $70$, $85$ and $91$ on three tests. For a mean of $85$ on four tests, the fourth score must be', accept=['94'],
             exp=r'The total must be $4 \cdot 85 = 340$. The three scores add to $246$, so the fourth must be $340 - 246 = 94$.'),
        dict(q=r'The mean of $5$ numbers is $16$. One number is removed, and the mean of the other four is $14$. The number that was removed is', accept=['24'],
             exp=r'The five numbers add to $5 \cdot 16 = 80$, and the four that are left add to $4 \cdot 14 = 56$. The removed number is $80 - 56 = 24$.'),
    ]),
    dict(sec='C. Weighted averages and new values', items=[
        dict(q=r'A group of $10$ students has a mean of $60$ points, and a group of $30$ students has a mean of $80$ points. The mean for all $40$ students is', accept=['75'],
             exp=r'$\dfrac{10 \cdot 60 + 30 \cdot 80}{40} = \dfrac{3{,}000}{40} = 75$.'),
        dict(q=r'In a list of $10$ values, the value $2$ appears $5$ times, the value $4$ appears $3$ times and the value $7$ appears $2$ times. The mean of the $10$ values is', accept=['3.6', '18/5'],
             exp=r'$\dfrac{2(5) + 4(3) + 7(2)}{10} = \dfrac{36}{10} = 3.6$.'),
        dict(q=r'Nine numbers have a mean of $40$. A tenth number, $60$, is added. The new mean is', accept=['42'],
             exp=r'The old total is $9 \cdot 40 = 360$. The new mean is $\dfrac{360 + 60}{10} = 42$.'),
        dict(mc=True, q=r'The values $5$, $8$, $9$, $10$ and $13$ have a mean of $9$. If the value $13$ is replaced by $33$, which statement is true?',
             opts=['The mean and the median both increase.', 'The mean increases, and the median stays the same.',
                   'The mean stays the same, and the median increases.', 'The mean and the median both stay the same.'], correct=1,
             exp=r'The total rises by $20$, so the mean rises to $\dfrac{65}{5} = 13$. The middle value in order is still $9$, so the median does not change.'),
    ]),
    dict(sec='D. Graphs and tables', items=[
        dict(q=r'The dot plot shows the quiz scores of $12$ students. The number of students who scored $8$ or higher is', fig='f_dot', accept=['7'],
             exp=r'Count the dots above $8$, $9$ and $10$: $4 + 2 + 1 = 7$.'),
        dict(q=r'Use the dot plot in question 13. The median quiz score is', accept=['8'],
             exp=r'With $12$ scores, the median is the mean of the $6$th and $7$th. The first $2$ scores are $6$ and the next $3$ are $7$, which covers $5$ scores. The $6$th through $9$th scores are $8$, so the median is $8$.'),
        dict(q=r'The circle graph shows how a club spent its budget of $\$600$. The amount spent on travel, in dollars, is', fig='f_circle', accept=['120'],
             exp=r'Travel is $20\%$ of the budget: $0.20 \cdot 600 = 120$ dollars.'),
        dict(q=r'Use the circle graph in question 15. The amount spent on food was how many dollars more than the amount spent on supplies?', accept=['30'],
             exp=r'Food is $35 - 30 = 5$ percentage points more than supplies, and $0.05 \cdot 600 = 30$ dollars.'),
    ]),
    dict(sec='E. Spread and scatterplots', items=[
        dict(q=r'The range of $14$, $30$, $9$, $22$ and $17$ is', accept=['21'],
             exp=r'The greatest value is $30$ and the least is $9$: $30 - 9 = 21$.'),
        dict(mc=True, q='Each of these data sets has a mean of $10$. Which one has the smallest standard deviation?',
             opts=[r'$\{2, 10, 18\}$', r'$\{9, 10, 11\}$', r'$\{5, 10, 15\}$', r'$\{1, 10, 19\}$'], correct=1,
             exp=r'The values $9$, $10$ and $11$ are the closest to the mean, $10$, so that set has the smallest standard deviation.'),
        dict(q=r'A line of best fit is $y = 2.5x + 10$. The predicted value of $y$ when $x = 8$ is', accept=['30'],
             exp=r'$2.5(8) + 10 = 20 + 10 = 30$.'),
        dict(q=r'A line of best fit is $y = 0.5x + 3$, and one of the data points is $(10, 11)$. The actual value of $y$ at that point is how much greater than the predicted value?', accept=['3'],
             exp=r'The predicted value is $0.5(10) + 3 = 8$. The actual value, $11$, is $11 - 8 = 3$ greater.'),
    ]),
    dict(sec='F. Quartiles and box plots', items=[
        dict(q=r'The first quartile of $4$, $7$, $9$, $12$, $13$, $17$ and $22$ is', accept=['7'],
             exp=r'The median is the $4$th value, $12$. The lower half is $4$, $7$, $9$, and its middle value is $7$.'),
        dict(q=r'The interquartile range of $3$, $6$, $11$, $14$, $19$, $24$, $26$, $30$ and $35$ is', accept=['19.5', '39/2'],
             exp=r'The median is the $5$th value, $19$. The lower half is $3$, $6$, $11$, $14$, so $Q_1 = \dfrac{6 + 11}{2} = 8.5$. The upper half is $24$, $26$, $30$, $35$, so $Q_3 = \dfrac{26 + 30}{2} = 28$. Then $28 - 8.5 = 19.5$.'),
        dict(q=r'The box plot shows the numbers of hours that the members of a club volunteered last month. The interquartile range, in hours, is', fig='f_box', accept=['8'],
             exp=r'The box runs from $Q_1 = 6$ to $Q_3 = 14$, and $14 - 6 = 8$.'),
        dict(q=r'Use the box plot in question 23. About what percent of the members volunteered $14$ hours or more? Enter the number without the percent sign.', accept=['25', '25%'],
             exp=r'The third quartile is $14$. About a quarter of the values are at or above the third quartile, and a quarter is $25$ percent.'),
    ]),
    dict(sec='G. Samples and surveys', items=[
        dict(mc=True, q=r'A principal wants to estimate the fraction of the $900$ students in a school who eat breakfast. Which sample is most likely to represent the school?',
             opts=[r'the first $45$ students who arrive in the morning', r'$45$ students chosen at random from a list of all the students', r'the $45$ members of the cooking club', r'$45$ students who volunteer to answer'], correct=1,
             exp=r'In a random sample, each of the $900$ students has the same chance of being chosen. Each of the other samples comes from one part of the school, so it may not match the whole school.'),
        dict(q=r'In a random sample of $50$ of the $2{,}000$ trees in an orchard, $3$ have a leaf disease. Based on the sample, the expected number of trees in the orchard with the disease is', accept=['120'],
             exp=r'The fraction in the sample is $\dfrac{3}{50} = 0.06$, and $0.06 \cdot 2{,}000 = 120$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'The numbers of points a player scored in $5$ games were $18$, $24$, $15$, $27$ and $21$. What was the mean number of points per game?',
         options=['$20$', '$21$', '$24$', '$26.25$'], correct=1,
         sol=r'<strong>Given:</strong> $5$ scores.<br><br><strong>Add the scores:</strong> $18 + 24 + 15 + 27 + 21 = 105$.<br><strong>Divide by the number of games:</strong> $\dfrac{105}{5} = 21$.',
         trap=r'Choice D divides the total by $4$ in place of $5$: count the values before you divide. Choice C is the second number in the list, not a mean. Choice A comes from a sum of $100$: add the five scores again to check the total.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'The ages of the $8$ members of a chess team are $14$, $17$, $15$, $14$, $16$, $18$, $15$ and $17$. What is the median age?',
         options=['$16$', '$15.75$', '$15.5$', '$15$'], correct=2,
         sol=r'<strong>Given:</strong> $8$ ages, not in order.<br><br><strong>Put the ages in order:</strong> $14$, $14$, $15$, $15$, $16$, $17$, $17$, $18$.<br><strong>Find the middle:</strong> with $8$ values, the median is the mean of the $4$th and $5$th values, $15$ and $16$.<br><strong>Average them:</strong> $\dfrac{15 + 16}{2} = 15.5$.',
         trap=r'Choice D averages the $4$th and $5$th ages in the list as written, $14$ and $16$. Order the list first. Choice B is the mean, $\dfrac{126}{8}$. Choice A is the $5$th value alone.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'The mean of $5$ numbers is $22$. Four of the numbers are $25$, $27$, $20$ and $28$. What is the fifth number?',
         options=['$10$', '$20$', '$22$', '$25$'], correct=0,
         sol=r'<strong>Given:</strong> a mean of $22$ for $5$ numbers, and four of the numbers.<br><br><strong>Find the total:</strong> $5 \cdot 22 = 110$.<br><strong>Add the known numbers:</strong> $25 + 27 + 20 + 28 = 100$.<br><strong>Subtract:</strong> $110 - 100 = 10$.',
         trap=r'Choice D is the mean of the four known numbers, $\dfrac{100}{4}$. Choice B divides the known sum by $5$. Choice C is the mean itself. A missing value can be far from the mean: here it has to pull the mean down from $25$ to $22$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'Luis has a mean score of $78$ on his first $4$ exams. What score does he need on the fifth exam to have a mean of $80$ for all $5$ exams?',
         options=['$80$', '$82$', '$86$', '$88$'], correct=3,
         sol=r'<strong>Given:</strong> a mean of $78$ on $4$ exams, and a target mean of $80$ on $5$ exams.<br><br><strong>Total so far:</strong> $4 \cdot 78 = 312$.<br><strong>Total needed:</strong> $5 \cdot 80 = 400$.<br><strong>Subtract:</strong> $400 - 312 = 88$.',
         trap=r'Choice B adds only $2$ points to the target, but the fifth exam has to make up $2$ points for each of the $4$ earlier exams: $80 + 8 = 88$. Choice A is the target mean. Choice C makes up only $6$ of the $8$ points.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A company has $30$ part-time workers with a mean hourly wage of $\$14$ and $20$ full-time workers with a mean hourly wage of $\$24$. What is the mean hourly wage of all $50$ workers?',
         options=[r'$\$17$', r'$\$18$', r'$\$19$', r'$\$20$'], correct=1,
         sol=r'<strong>Given:</strong> $30$ workers with a mean of $14$ dollars and $20$ workers with a mean of $24$ dollars.<br><br><strong>Find each total:</strong> $30 \cdot 14 = 420$ and $20 \cdot 24 = 480$.<br><strong>Add:</strong> $420 + 480 = 900$.<br><strong>Divide by the total count:</strong> $\dfrac{900}{50} = 18$ dollars.',
         trap=r'Choice C is the plain average of $14$ and $24$, which would be right only if the two groups were the same size. Choice D switches the group sizes: $\dfrac{20 \cdot 14 + 30 \cdot 24}{50}$. The combined mean is closer to $14$ because more workers are part-time. Choice A leans too far toward $14$: the totals give $18$.'),
    dict(ess=True, type='mc', diff='Medium', fig='p6',
         stem=r'The bar graph above shows the number of customers at a bakery on each of $5$ days. On how many of the $5$ days was the number of customers greater than the mean for the $5$ days?',
         options=['$1$', '$2$', '$3$', '$4$'], correct=2,
         sol=r'<strong>Given:</strong> the bars show $40$, $55$, $30$, $65$ and $60$ customers.<br><br><strong>Find the mean:</strong> $\dfrac{40 + 55 + 30 + 65 + 60}{5}$ $= \dfrac{250}{5} = 50$.<br><strong>Compare each day with $50$:</strong> Tuesday ($55$), Thursday ($65$) and Friday ($60$) are greater.<br><strong>Count:</strong> $3$ days.',
         trap=r'The grid lines are $10$ customers apart, so a bar that ends halfway between two lines stands for a number that ends in $5$. Choice B compares each day with the median, $55$, in place of the mean: only Thursday and Friday are greater than $55$. Choice A counts only the tallest bar, and choice D counts every day except the lowest.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The mean of $6$ numbers is $14$. When a seventh number is added, the mean of the $7$ numbers is $16$. What is the seventh number?',
         options=['$16$', '$18$', '$28$', '$30$'], correct=2,
         sol=r'<strong>Given:</strong> a mean of $14$ for $6$ numbers, and a mean of $16$ for $7$ numbers.<br><br><strong>Old total:</strong> $6 \cdot 14 = 84$.<br><strong>New total:</strong> $7 \cdot 16 = 112$.<br><strong>Subtract:</strong> $112 - 84 = 28$.',
         trap=r'Choice B adds $2$ to the new mean. The seventh number has to sit above the new mean by $2$ for each of the other $6$ numbers: $16 + 12 = 28$. Choice A is the new mean, which would raise a mean of $14$ only a little. Choice D adds the two means.'),
    dict(ess=True, type='mc', diff='Medium', fig='p8',
         stem=r'The dot plot above shows the number of siblings of each of the $15$ students in a class. What is the median number of siblings?',
         options=['$2$', '$3$', '$4$', '$5$'], correct=1,
         sol=r'<strong>Given:</strong> $15$ dots: $3$ at $0$, $2$ at $1$, $2$ at $2$, $3$ at $3$ and $5$ at $4$.<br><br><strong>Find the position:</strong> with $15$ values, the median is the $8$th value.<br><strong>Count from the left:</strong> $3 + 2 + 2 = 7$ values are $2$ or less, so the $8$th value is in the next column.<br><strong>Read the value:</strong> the median is $3$.',
         trap=r'Choice A is the middle of the number line, not the middle of the data. Choice C is the mode, the tallest column. Choice D is the height of the tallest column, which is a number of students, not a number of siblings.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Each of the following data sets has a mean of $50$. Which data set has the greatest standard deviation?',
         options=[r'$\{50, 50, 50, 50, 50\}$', r'$\{40, 45, 50, 55, 60\}$', r'$\{48, 49, 50, 51, 52\}$', r'$\{20, 35, 50, 65, 80\}$'], correct=3,
         sol=r'<strong>Given:</strong> four data sets with the same mean, $50$.<br><br><strong>Look at the distances from the mean:</strong> in choice A every distance is $0$. In choice C the distances are at most $2$. In choice B they are at most $10$. In choice D they are $30$, $15$, $0$, $15$ and $30$.<br><strong>Compare:</strong> the values in choice D are the farthest from $50$, so that set has the greatest standard deviation.',
         trap=r'Standard deviation measures distance from the mean, so the set with the widest spread has the greatest value. Choice A has no spread at all: its standard deviation is $0$, the smallest possible. Choices B and C are spread out, but their values stay closer to $50$.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p10',
         stem=r'The scatterplot above shows the age, $x$ years, and the value, $y$ thousand dollars, of each of $8$ used cars, along with the line of best fit, $y = -2x + 24$. For the car that is $5$ years old, the actual value is how much greater than the value that the line predicts?',
         options=[r'$\$1{,}000$', r'$\$2{,}000$', r'$\$14{,}000$', r'$\$16{,}000$'], correct=1,
         sol=r'<strong>Given:</strong> the line $y = -2x + 24$, with $y$ in thousands of dollars, and the point $(5, 16)$ for the car that is $5$ years old.<br><br><strong>Find the predicted value:</strong> $-2(5) + 24 = 14$, which is $\$14{,}000$.<br><strong>Read the actual value:</strong> the point is at $y = 16$, which is $\$16{,}000$.<br><strong>Subtract:</strong> $16 - 14 = 2$ thousand dollars.',
         trap=r'Choice C is the predicted value and choice D is the actual value. The question asks for the difference between them. Choice A is the gap for a different car.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p11',
         stem=r'The box plot above summarizes the exam scores of the $80$ students in a course. About how many of the students scored $85$ or higher?',
         options=['$20$', '$25$', '$40$', '$60$'], correct=0,
         sol=r'<strong>Given:</strong> a box plot of $80$ scores. The right end of the box is at $85$, so the third quartile is $85$.<br><br><strong>Use the four parts:</strong> about a quarter of the values are at or above the third quartile.<br><strong>Count:</strong> $\dfrac{1}{4} \cdot 80 = 20$ students.',
         trap=r'Choice B reads $25$ percent as $25$ students. A quarter of $80$ students is $20$. Choice C is half of the students, the number at or above the median. Choice D is the number of students below $85$. The right whisker is the shortest part of this plot, and it still holds about a quarter of the scores.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'A town has $8{,}400$ registered voters. In a random sample of $150$ of them, $54$ said that they do not support a plan for a new park, and the rest said that they support it. Based on the sample, about how many of the town’s registered voters would be expected to support the plan?',
         options=[r'$2{,}352$', r'$3{,}024$', r'$5{,}280$', r'$5{,}376$'], correct=3,
         sol=r'<strong>Given:</strong> a random sample of $150$ voters, with $54$ who do not support the plan, from a population of $8{,}400$.<br><br><strong>Step 1: count the supporters in the sample.</strong> $150 - 54 = 96$.<br><strong>Step 2: find the fraction.</strong> $\dfrac{96}{150} = 0.64$.<br><strong>Step 3: apply it to the population.</strong> $0.64 \cdot 8{,}400 = 5{,}376$ voters.',
         trap=r'Choice B uses the $54$ voters who do not support the plan: $\dfrac{54}{150} = 0.36$ and $0.36 \cdot 8{,}400 = 3{,}024$. Choice A is the difference between the two groups, $5{,}376 - 3{,}024 = 2{,}352$. Choice C takes the sample out of the population first: $0.64 \cdot 8{,}250 = 5{,}280$. The fraction applies to all $8{,}400$ voters.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The mean of the numbers $a$ and $b$ is $12$. The mean of the numbers $a$, $b$ and $c$ is $15$. What is the value of $c$?',
         options=['$15$', '$18$', '$21$', '$27$'], correct=2,
         sol=r'<strong>Given:</strong> two means that share the numbers $a$ and $b$.<br><br><strong>Step 1: turn the first mean into a total.</strong> $a + b = 2 \cdot 12 = 24$.<br><strong>Step 2: turn the second mean into a total.</strong> $a + b + c = 3 \cdot 15 = 45$.<br><strong>Step 3: subtract.</strong> $c = 45 - 24 = 21$.',
         trap=r'You do not need $a$ or $b$ separately. Their sum is enough. Choice B is $2 \cdot 15 - 12$, which treats the mean of two numbers as if it were one number. Choice D adds the two means. Choice A is the second mean itself.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The table below shows the number of days that each of the $25$ students in a class was absent last month.' + vtab(*freq_table(ABSENCES, 'Students'))
              + r'The mean number of absences is how much greater than the median number of absences?',
         options=['$0.36$', '$0.64$', '$1$', '$1.36$'], correct=0,
         sol=r'<strong>Given:</strong> a frequency table for $25$ students.<br><br><strong>Step 1: find the total number of absences.</strong> $0(9) + 1(6) + 2(4) + 3(4) + 4(2)$ $= 0 + 6 + 8 + 12 + 8 = 34$.<br><strong>Step 2: find the mean.</strong> $\dfrac{34}{25} = 1.36$.<br><strong>Step 3: find the median.</strong> With $25$ values, the median is the $13$th. The first $9$ values are $0$ and the next $6$ are $1$, so the $13$th value is $1$.<br><strong>Step 4: subtract.</strong> $1.36 - 1 = 0.36$.',
         trap=r'In a frequency table, each value counts as many times as its frequency, for the mean and for the median. Choice D is the mean, and choice C is the median. Choice B uses $2$, the middle of the top row, as the median: $2 - 1.36$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'The $24$ students in a class have a mean test score of $75$. After $6$ more students take the test, the mean score for all $30$ students is $76$. What is the mean score of the $6$ students who took the test later?',
         options=['$76$', '$77$', '$80$', '$81$'], correct=2,
         sol=r'<strong>Given:</strong> $24$ students with a mean of $75$, and $30$ students with a mean of $76$.<br><br><strong>Step 1: old total.</strong> $24 \cdot 75 = 1{,}800$.<br><strong>Step 2: new total.</strong> $30 \cdot 76 = 2{,}280$.<br><strong>Step 3: total for the $6$ students.</strong> $2{,}280 - 1{,}800 = 480$.<br><strong>Step 4: their mean.</strong> $\dfrac{480}{6} = 80$.',
         trap=r'A small group has to be well above the old mean to move a large group’s mean by one point. Choice B places the $6$ students only $2$ points above the old mean, which is too little to lift $30$ scores to $76$. Choice A is the new mean itself. Choice D is one point too high.'),
    dict(ess=True, type='mc', diff='Hard', fig='c4',
         stem=r'The dot plot above shows $10$ data values. An eleventh value is added to the data, and the mean does not change. What is the eleventh value?',
         options=['$4$', '$5$', '$6$', '$7$'], correct=1,
         sol=r'<strong>Given:</strong> the dots show $2$, $3$, $3$, $4$, $4$, $4$, $5$, $6$, $7$ and $12$.<br><br><strong>Step 1: find the sum.</strong> $2 + 3 + 3 + 4 + 4 + 4$ ${} + 5 + 6 + 7 + 12 = 50$.<br><strong>Step 2: find the mean.</strong> $\dfrac{50}{10} = 5$.<br><strong>Step 3: use the idea of balance.</strong> A new value above the mean raises it, and a new value below the mean lowers it. Only a value equal to the mean leaves it unchanged, so the eleventh value is $5$.<br><strong>Check:</strong> $\dfrac{50 + 5}{11} = 5$. ✓',
         trap=r'A new value leaves the mean unchanged only when it equals the mean. Choice A is the median and the mode of the data, not the mean. The value $12$ pulls the mean above the median. Choice D is the middle of the number line, and choice C is between the two.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'A data set has a mean of $20$ and a standard deviation of $4$. Each value in the data set is multiplied by $3$, and then $5$ is added to each result. What are the mean and the standard deviation of the new data set?',
         options=[r'Mean $60$, standard deviation $12$', r'Mean $65$, standard deviation $4$', r'Mean $65$, standard deviation $17$', r'Mean $65$, standard deviation $12$'], correct=3,
         sol=r'<strong>Given:</strong> a mean of $20$ and a standard deviation of $4$. Every value is multiplied by $3$, then increased by $5$.<br><br><strong>Step 1: the mean.</strong> The mean goes through the same steps as the values: $3(20) + 5 = 65$.<br><strong>Step 2: the standard deviation after multiplying.</strong> Every distance from the mean is $3$ times as large, so the standard deviation is $3 \cdot 4 = 12$.<br><strong>Step 3: the standard deviation after adding.</strong> Adding $5$ moves every value and the mean by the same amount, so the distances stay the same. The standard deviation is still $12$.',
         trap=r'Multiplying changes the center and the spread. Adding changes only the center. Choice C adds $5$ to the standard deviation, and choice B leaves the standard deviation at $4$. Choice A leaves the $5$ out of the mean.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The line of best fit for a scatterplot passes through the points $(2, 30)$ and $(10, 54)$. What value of $y$ does the line predict when $x = 14$?',
         options=['$42$', '$66$', '$68$', '$75.6$'], correct=1,
         sol=r'<strong>Given:</strong> two points on the line, $(2, 30)$ and $(10, 54)$.<br><br><strong>Step 1: find the slope.</strong> $\dfrac{54 - 30}{10 - 2} = \dfrac{24}{8} = 3$.<br><strong>Step 2: find the $y$-intercept.</strong> From $(2, 30)$, go back $2$ units in $x$: $30 - 3(2) = 24$. The line is $y = 3x + 24$.<br><strong>Step 3: predict.</strong> $3(14) + 24 = 66$.<br><strong>A shortcut:</strong> from $x = 10$ to $x = 14$ is $4$ more units, so $y$ rises by $3 \cdot 4 = 12$: $54 + 12 = 66$.',
         trap=r'A prediction needs the slope and a starting point. Choice A uses the slope without the intercept: $3 \cdot 14$. Choice C adds $14$ to $54$. Choice D uses $\dfrac{54}{10}$ as the slope, as if the line passed through the origin.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'What is the median of the data $4$, $10$, $6$, $4$ and $11$?',
         opts=['$4$', '$6$', '$7$', '$10$'], correct=1,
         exp=r'In order the values are $4$, $4$, $6$, $10$, $11$, and the middle value is $6$. The value $7$ is the mean, and $4$ is the mode.'),
    dict(q=r'The mean of $4$ numbers is $18$. Three of the numbers are $12$, $20$ and $23$. What is the fourth number?',
         opts=['$17$', '$18$', '$19$', '$21$'], correct=0,
         exp=r'The sum must be $4 \cdot 18 = 72$. The three known numbers add to $55$, so the fourth is $72 - 55 = 17$.'),
    dict(q=r'A team scores a mean of $3$ goals per game in its first $4$ games and a mean of $6$ goals per game in its next $2$ games. What is its mean number of goals per game for all $6$ games?',
         opts=['$5$', '$4.5$', '$4$', '$3$'], correct=2,
         exp=r'The totals are $4 \cdot 3 = 12$ and $2 \cdot 6 = 12$, so the mean is $\dfrac{24}{6} = 4$. The value $4.5$ is the plain average of $3$ and $6$, which ignores that the first group has twice as many games.'),
]


# ───────────────────────── Figures ─────────────────────────
# Every chart is drawn by the shell's geometry-figure renderer. The box is set so that one unit is one pixel, with the
# origin at the lower left of the drawing area, and the helpers below place bars, dots, sectors and points in it.
def R1(v):
    return round(v, 1)


def frame(w, h, note=None):
    """An empty chart w by h pixels. The renderer pads 22 pixels on each side and keeps 22 more for a caption."""
    d = dict(box=[0, 0, w - 44, h - 44 - (22 if note else 0)], w=w, h=h, polys=[], segs=[], texts=[], dots=[])
    if note:
        d['note'] = note
    return d


def bar_chart(data, w=300, h=236, note=None):
    """A bar graph: categories along the bottom, a scale with a grid line at every step, one bar for each category.
    The grid lines are thin polygons, because the renderer draws polygons in order and line segments after them."""
    f = frame(w, h, note)
    W, H = f['box'][2], f['box'][3]
    L, Bm, top = 32, 14, data['top']
    PW, PH = W - L, H - Bm - 6
    n = len(data['cats'])
    X = lambda i: L + PW * (i + 0.5) / n
    Y = lambda v: Bm + PH * v / top
    for v in range(0, top + 1, data['step']):
        if v:
            f['polys'].append(dict(pts=[[L, R1(Y(v) - 0.5)], [W, R1(Y(v) - 0.5)], [W, R1(Y(v) + 0.5)], [L, R1(Y(v) + 0.5)]], cls='grid'))   # drawn first, so the bars cover it
        f['texts'].append(dict(at=[L - 7, R1(Y(v))], t=str(v), cls='up', anc='end'))
    bw = PW / n * 0.56
    for i, v in enumerate(data['vals']):
        f['polys'].append(dict(pts=[[R1(X(i) - bw / 2), Bm], [R1(X(i) + bw / 2), Bm], [R1(X(i) + bw / 2), R1(Y(v))], [R1(X(i) - bw / 2), R1(Y(v))]], cls='bar'))
        f['texts'].append(dict(at=[R1(X(i)), Bm - 13], t=data['cats'][i], cls='up'))
    f['segs'] += [dict(a=[L, Bm], b=[W, Bm], cls='ax'), dict(a=[L, Bm], b=[L, H], cls='ax')]
    return f


def dot_plot(rows, lo, hi, w=300, note=None, step=1):
    """One or more dot plots on the same scale. rows is a list of (label, {value: count}); a label of None draws no label."""
    gap, tallest = 10, [max(c.values()) for _, c in rows]
    row_h = [30 + gap * t for t in tallest]
    f = frame(w, 32 + sum(row_h) + (22 if note else 0) + 6 * (len(rows) - 1), note)      # 12 less than the rows need: the labels of the last row use the margin
    W, H = f['box'][2], f['box'][3]
    L = 46 if any(lab for lab, _ in rows) else 12
    X = lambda v: L + (W - L - 12) * (v - lo) / (hi - lo)
    base = H + 12
    for (lab, counts), rh in zip(rows, row_h):
        base -= rh
        y0 = base + 22                                                   # the number line of this row
        f['segs'].append(dict(a=[R1(X(lo)) - 8, y0], b=[R1(X(hi)) + 8, y0], cls='ax'))
        for v in range(lo, hi + 1, step):
            f['segs'].append(dict(a=[R1(X(v)), y0 - 3], b=[R1(X(v)), y0 + 3], cls='thin'))
            f['texts'].append(dict(at=[R1(X(v)), y0 - 15], t=str(v), cls='up'))
        for v, c in sorted(counts.items()):
            for k in range(c):
                f['dots'].append([R1(X(v)), y0 + 9 + gap * k])
        if lab:
            f['texts'].append(dict(at=[0, y0 + 9], t=lab, cls='note', anc='start'))
        base -= 6
    return f


def box_plot(data, w=320, note=None):
    """A box plot above a number line. data: five = (least, Q1, median, Q3, greatest), lo and hi for the number line,
    a tick every `tick` and a number every `label`."""
    f = frame(w, 32 + 76 + (22 if note else 0), note)
    W = f['box'][2]
    lo, hi = data['lo'], data['hi']
    X = lambda v: R1(14 + (W - 28) * (v - lo) / (hi - lo))
    y0, yb, yt = 22, 38, 62                                              # the number line, the bottom and the top of the box
    ym = (yb + yt) / 2
    f['segs'].append(dict(a=[X(lo) - 8, y0], b=[X(hi) + 8, y0], cls='ax'))
    for v in range(lo, hi + 1, data['tick']):
        f['segs'].append(dict(a=[X(v), y0 - 3], b=[X(v), y0 + 3], cls='thin'))
        if (v - lo) % data['label'] == 0:
            f['texts'].append(dict(at=[X(v), y0 - 15], t=str(v), cls='up'))
    mn, q1, md, q3, mx = data['five']
    f['polys'].append(dict(pts=[[X(q1), yb], [X(q3), yb], [X(q3), yt], [X(q1), yt]], cls='bar'))
    f['segs'] += [dict(a=[X(md), yb], b=[X(md), yt], cls='ln'),
                  dict(a=[X(mn), ym], b=[X(q1), ym], cls='ln'), dict(a=[X(q3), ym], b=[X(mx), ym], cls='ln'),
                  dict(a=[X(mn), ym - 6], b=[X(mn), ym + 6], cls='ln'), dict(a=[X(mx), ym - 6], b=[X(mx), ym + 6], cls='ln')]
    return f


def circle_graph(data, w=236, h=236):
    """A circle graph: sectors clockwise from the top, each labeled with its name and its percent."""
    f = frame(w, h)
    W, H = f['box'][2], f['box'][3]
    cx, cy, r = W / 2, H / 2, min(W, H) / 2 - 1
    f['circles'] = [dict(c=[cx, cy], r=r)]
    start = 0
    for name, pct in data['parts']:
        a = math.radians(90 - 3.6 * start)
        f['segs'].append(dict(a=[cx, cy], b=[R1(cx + r * math.cos(a)), R1(cy + r * math.sin(a))], cls='thin'))
        mid = math.radians(90 - 3.6 * (start + pct / 2))
        px, py = R1(cx + 0.6 * r * math.cos(mid)), R1(cy + 0.6 * r * math.sin(mid))
        f['texts'].append(dict(at=[px, py], t=name, cls='note', dy=-7))
        f['texts'].append(dict(at=[px, py], t='%d%%' % pct, cls='up', dy=8))
        start += pct
    return f


def scatter(data, xr, yr, xname, yname, w=320, h=262):
    """A scatterplot with its line of best fit. xr and yr are (first tick, last tick, step); the axes run half a step past them."""
    f = frame(w, h)
    W, H = f['box'][2], f['box'][3]
    L, Bm, Tm = 36, 34, 16
    x0, x1, y0, y1 = xr[0] - xr[2] / 2, xr[1] + xr[2] / 2, yr[0] - yr[2] / 2, yr[1] + yr[2] / 2
    X = lambda v: L + (W - L - 6) * (v - x0) / (x1 - x0)
    Y = lambda v: Bm + (H - Bm - Tm) * (v - y0) / (y1 - y0)
    v = xr[0]
    while v <= xr[1]:
        f['segs'].append(dict(a=[R1(X(v)), Bm - 3], b=[R1(X(v)), Bm + 3], cls='thin'))
        f['texts'].append(dict(at=[R1(X(v)), Bm - 15], t=str(v), cls='up'))
        v += xr[2]
    v = yr[0]
    while v <= yr[1]:
        f['segs'].append(dict(a=[L - 3, R1(Y(v))], b=[L + 3, R1(Y(v))], cls='thin'))
        f['texts'].append(dict(at=[L - 8, R1(Y(v))], t=str(v), cls='up', anc='end'))
        v += yr[2]
    f['segs'] += [dict(a=[L, Bm], b=[W, Bm], cls='ax'), dict(a=[L, Bm], b=[L, H - Tm + 2], cls='ax')]
    m_, b_ = data['m'], data['b']
    xa, xb = data['pts'][0][0] - xr[2] * 0.4, data['pts'][-1][0] + xr[2] * 0.4
    f['segs'].append(dict(a=[R1(X(xa)), R1(Y(m_ * xa + b_))], b=[R1(X(xb)), R1(Y(m_ * xb + b_))], cls='ln2'))
    f['dots'] = [[R1(X(px)), R1(Y(py))] for px, py in data['pts']]
    f['texts'].append(dict(at=[(L + W) / 2, Bm - 33], t=xname, cls='note'))
    f['texts'].append(dict(at=[L - 30, H - 2], t=yname, cls='note', anc='start'))
    return f


FIGS = {}
FIGS['r_bar'] = bar_chart(CARS, note='Cars sold each day')
FIGS['r_bar']['alt'] = 'a bar graph of cars sold each day, with a scale that goes up by 2: Monday 6, Tuesday 9, Wednesday 4, Thursday 11, Friday 10'
FIGS['r_dot'] = dot_plot([(None, PETS)], 0, 5, w=250, note='Number of pets')
FIGS['r_dot']['alt'] = 'a dot plot of the number of pets in 15 households: 3 dots at 0, 5 dots at 1, 4 dots at 2, 2 dots at 3, no dots at 4 and 1 dot at 5'
FIGS['r_circle'] = circle_graph(SCHOOL)
FIGS['r_circle']['alt'] = 'a circle graph of how students get to school: Bus 40 percent, Car 25 percent, Walk 20 percent, Bike 15 percent'
FIGS['r_sd'] = dot_plot([('Set A', {v: SET_A.count(v) for v in set(SET_A)}), ('Set B', {v: SET_B.count(v) for v in set(SET_B)})], 0, 12, w=330)
FIGS['r_sd']['alt'] = ('two dot plots on number lines from 0 to 12. Set A has two dots at 5, three dots at 6 and two dots at 7. '
                       'Set B has one dot at each of 1, 3, 5, 6, 7, 9 and 11')
FIGS['r_scatter'] = scatter(STUDY, (1, 8, 1), (55, 90, 5), 'Hours of study', 'Test score')
FIGS['r_scatter']['alt'] = ('a scatterplot of test score against hours of study for 8 students, with points at (1, 61), (2, 66), (3, 65), (4, 69), (5, 79), (6, 78), (7, 87) and (8, 87), '
                            'and a line of best fit that rises from left to right')
FIGS['s5'] = bar_chart(BOOKS, w=290, h=250, note='Books read (bar height: number of members)')
FIGS['s5']['alt'] = 'a bar graph of the number of club members who read each number of books: 3 members read 0 books, 6 read 1, 5 read 2, 4 read 3 and 2 read 4'
FIGS['s7'] = scatter(COURSE, (2, 9, 1), (45, 70, 5), 'Hours of practice per week', 'Time (seconds)')
FIGS['s7']['alt'] = ('a scatterplot of time in seconds against hours of practice per week for 8 runners, with points at (2, 68), (3, 69), (4, 60), (5, 62), (6, 56), (7, 52), (8, 54) and (9, 47), '
                     'and a line of best fit that falls from left to right')
FIGS['f_dot'] = dot_plot([(None, QUIZ)], 5, 10, w=250, note='Quiz score')
FIGS['f_dot']['alt'] = 'a dot plot of 12 quiz scores: 2 dots at 6, 3 dots at 7, 4 dots at 8, 2 dots at 9 and 1 dot at 10, with no dots at 5'
FIGS['f_circle'] = circle_graph(BUDGET)
FIGS['f_circle']['alt'] = 'a circle graph of a club budget: Food 35 percent, Supplies 30 percent, Travel 20 percent, Other 15 percent'
FIGS['p6'] = bar_chart(CUSTOMERS, note='Customers each day')
FIGS['p6']['alt'] = 'a bar graph of customers each day, with a scale that goes up by 10: Monday 40, Tuesday 55, Wednesday 30, Thursday 65, Friday 60'
FIGS['p8'] = dot_plot([(None, SIBLINGS)], 0, 4, w=230, note='Number of siblings')
FIGS['p8']['alt'] = 'a dot plot of the number of siblings of 15 students: 3 dots at 0, 2 dots at 1, 2 dots at 2, 3 dots at 3 and 5 dots at 4'
FIGS['p10'] = scatter(VALUE, (1, 8, 1), (5, 25, 5), 'Age (years)', 'Value (thousands of dollars)')
FIGS['p10']['alt'] = ('a scatterplot of value in thousands of dollars against age in years for 8 used cars, with points at (1, 23), (2, 21), (3, 16), (4, 15), (5, 16), (6, 10), (7, 9) and (8, 10), '
                      'and a line of best fit that falls from left to right')
def box_alt(data):
    return ('a box plot above a number line from %d to %d. The left whisker starts at %d, the box runs from %d to %d with a line at %d, '
            'and the right whisker ends at %d') % (data['lo'], data['hi'], data['five'][0], data['five'][1], data['five'][3], data['five'][2], data['five'][4])


for name_, data_, w_, note_ in (('r_box', BOX_SCORES, 320, 'Test score'), ('f_box', BOX_HOURS, 300, 'Hours volunteered'), ('p11', BOX_EXAM, 320, 'Exam score')):
    FIGS[name_] = box_plot(data_, w=w_, note=note_)
    FIGS[name_]['alt'] = box_alt(data_)
FIGS['c4'] = dot_plot([(None, TEN)], 2, 12, w=300)
FIGS['c4']['alt'] = 'a dot plot of 10 values on a number line from 2 to 12: 1 dot at 2, 2 dots at 3, 3 dots at 4, 1 dot at 5, 1 dot at 6, 1 dot at 7 and 1 dot at 12'

# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('3.5', ['3.5', '7/2'], True), ('7/2', ['3.5', '7/2'], True), ('3.50', ['3.5', '7/2'], True), ('14/4', ['3.5', '7/2'], True), ('3', ['3.5', '7/2'], False), ('4', ['3.5', '7/2'], False),
    ('3.6', ['3.6', '18/5'], True), ('36/10', ['3.6', '18/5'], True), ('3.60', ['3.6', '18/5'], True), ('4.33', ['3.6', '18/5'], False), ('36', ['3.6', '18/5'], False),
    ('100', ['100'], True), ('100.0', ['100'], True), ('1.5625', ['100'], False), ('20.5', ['100'], False),
], not_accepted=[('f0_1', '31'), ('f1_1', '29'), ('f2_0', '70'), ('f3_1', '7.5'), ('f4_0', '18.4')])


# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for statistics and data',
    chip='STATISTICS, DATA',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>a mean stands for a total, and a median stands for a position.</strong> '
               r'If $5$ quiz scores have a mean of $8$, the scores add to $40$, whatever the individual scores are. If the same $5$ scores have a median of $9$, '
               r'the third score in order is $9$. Most questions on this sheet ask you to move between an average and its total, or to find the middle of an ordered list. '
               r'Sometimes the data arrive as a table or a graph in place of a list, and the first job is to read the values correctly. '
               r'Each question asks you to decide whether you need a total, a position or a reading from a graph.</p>'),
    note3='There is no time limit here. Each answer is a number. Write the values in order before you look for a median. '
          'You can enter an answer such as 3.5 as a decimal or as a fraction such as 7/2; both are accepted.',
    ask='Before you compute, note what the question asks for: a mean, a median, a total or a reading from a graph. For a table or a graph, read the labels and the scale first.',
    calc='These questions can be worked by hand, and the calculator can help you check a sum or a division.',
    second_ideas='two means that share the same numbers, a mean and a median from one table, a group that joins later, '
                 'a new value that leaves the mean unchanged, two changes made to every value, a line built from two points',
    shape='When a question gives me a mean, I ______ before I do anything else.',
    next_time='a statistics or data question shows up',
    links=[
        'For a one-page list of statistics and probability formulas, see ' + link('test-prep/act/ACT-Stats-Probability-Review.html', 'ACT Math: Statistics &amp; Probability Review') + '. '
        'For more practice with the percents that a circle graph uses, see ' + link('test-prep/sat/SAT-Math-6-Percentages.html', 'SAT Math: Percentages'),
        'For other ACT Math topics, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions') + ', '
        + link('test-prep/act/ACT-Math-Trigonometry.html', 'ACT Math: Trigonometry') + ', '
        + link('test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', 'ACT Math: Complex Numbers, Matrices and Vectors') + ' and '
        + link('test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html', 'ACT Math: Exponents, Radicals and Logarithms'),
    ],
    page_css='\n.fig .grid { fill: #D8CDB5; stroke: none; }\n.fig .bar { fill: #E6BC85; stroke: #21442B; stroke-width: 1.3; }\n'
             '.tbl-wrap.stem { max-width: 250px; margin-left: 48px; }\n.tbl-wrap.stem table.cases th + th, .tbl-wrap.stem table.cases td + td { border-left: 1.5px solid var(--gold-light); }\n'
             '@media (max-width: 768px) { .tbl-wrap.stem { margin-left: 16px; } }',
    report_css='.fig .grid{fill:#D8CDB5;stroke:none}.fig .bar{fill:#E6BC85;stroke:#21442B;stroke-width:1.3}',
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
