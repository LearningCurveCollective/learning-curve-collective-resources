#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet is Statistics 1: mean, median and mode, reading a dot plot, a frequency table
or a histogram, how a change moves the mean and the median, range and standard deviation (by comparison,
no formula), box plots, and (unstarred) quartiles from a list with the 1.5 IQR outlier check.
Studies, sampling and margin of error are Statistics 2 (Studies and Margin of Error), a separate sheet.

Source: Tips 54, 55 and 58 of the prep book Torin assigns (question types only, new numbers and wording).

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report). The
figures here are not coordinate graphs: statSVG draws dot plots, histograms and box plots from FIG_DATA.
Rules that have a calculator route carry the Desmos badge (shared/desmos_badge.py, pasted in below).
Answer key: verify_statistics1.py (same folder) recomputes every answer."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, 'catalog.js')):
    parent = os.path.dirname(ROOT)
    assert parent != ROOT, 'repo root with catalog.js not found above this script'
    ROOT = parent
sys.path.insert(0, HERE)
import series_links
try:
    import desmos_voice as voice                      # the LCC voice table for shell and results-kit copy
except ImportError:                                   # e.g. when this file sits in the skill folder without it
    sys.path.insert(0, os.path.join(ROOT, '_build', 'skill-update-sat-math-topic-sheet', 'scripts'))
    import desmos_voice as voice

SRC = ROOT + '/test-prep/sat/SAT-Math-1-Linear-Equations.html'
OUT = ROOT + '/test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
PCT_URL = SITE + 'test-prep/sat/SAT-Math-6-Percentages.html'
STATS2_URL = SITE + 'test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-4-Triangles.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Triangles'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# ---------------------------------------------------------------- the Desmos badge (from sat-math/shared/desmos_badge.py)
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', DESMOS1_URL),
    2: ('SAT Desmos 2: Next Steps', DESMOS2_URL),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')


def dbadge(sheet, move, move_name):
    """The badge for one move: dbadge(1, 8, 'Let lists do the statistics')."""
    title, url = DESMOS_SHEETS[sheet]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')

# ---------------------------------------------------------------- text helpers
MATH_RE = re.compile(r'\$\$.*?\$\$|\$(?:\\.|[^$\\])+?\$', re.S)


def nw(s):
    """Keep inline math glued to the punctuation that follows it (house style)."""
    out, pos = [], 0
    for m in MATH_RE.finditer(s):
        out.append(s[pos:m.start()])
        seg, end = m.group(0), m.end()
        if not seg.startswith('$$'):
            pm = re.match(r'[.,:;?!]+(?=\s|<|$)', s[end:])
            if pm:
                out.append('<span class="nw">' + seg + pm.group(0) + '</span>')
                pos = end + pm.end()
                continue
        out.append(seg)
        pos = end
    out.append(s[pos:])
    return ''.join(out)


def nw_all(o):
    if isinstance(o, str):
        return nw(o)
    if isinstance(o, list):
        return [nw_all(v) for v in o]
    if isinstance(o, dict):
        return {k: (v if k in ('desmos', 'accept', 'fig', 'type', 'diff', 'sec') else nw_all(v)) for k, v in o.items()}
    return o


STAR = '<span class="star">&#9733;</span>'


def rule(n, name, ess, body, badges=''):
    tag = (STAR if ess else '') + 'Rule ' + str(n)
    return ('<div class="ref-rule' + (' ess' if ess else '') + '"><div class="ref-rule-line"><span class="rtag">' + tag +
            '</span><span class="rname">' + name + '</span>' + badges + '</div>\n' + body.strip('\n') + '\n</div>\n')


def frow(label, math_):
    return '<div class="frow"><div class="flabel">' + label + '</div><div class="fmath">' + math_ + '</div></div>\n'


def ex(letter, text):
    return '<div class="ref-ex"><span class="exlab">Example ' + letter + '</span>' + text + '</div>\n'


def note(text):
    return '<div class="ref-note">' + text + '</div>\n'


def mistake(n, name, text):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake ' + str(n) + '</span><span class="rname">' +
            name + '</span></div><div class="ref-ex">' + text + '</div></div>\n')


def figslot(name):
    return '<div class="fig-slot" data-fig="' + name + '"></div>\n'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell."""
    return ('<div class="tbl-wrap"><table class="cases"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td>' + c + '</td>' for c in r[1:]) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


def vtab(xname, xs, yname, ys):
    """A small table of values, the way the SAT prints one inside a question."""
    return ("<table class='vtab'><tr><th>" + xname + "</th>" + ''.join('<td>' + v + '</td>' for v in xs) + "</tr><tr><th>" + yname + "</th>" +
            ''.join('<td>' + v + '</td>' for v in ys) + "</tr></table>")

# ---------------------------------------------------------------- TAB 1: RULES
D1_LINK = '<a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves</a>'
D2_LINK = '<a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">A statistics question gives you a set of numbers, often inside a dot plot, a table, a histogram or a box plot, and asks you to describe it. Two ideas cover most of these questions. The center is a typical value: the mean or the median. The spread is how far apart the values are: the range or the standard deviation. Rule 1 covers the center, and Rule 2 covers reading a display. Rule 3 shows how a change in the data moves the mean and the median. Rules 4 and 5 cover spread and box plots, and Rule 6 adds quartiles from a list, which come up less often. As you practice, start by identifying the question type. Then decide whether Desmos or a short calculation by hand makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Mean, median and mode', True,
         lead(r'The mean, the median and the mode each describe the center of a data set in one number. The mean shares the total equally among the values. The median is the middle value after you sort. The mode is the value that appears most often.') +
         fbox(frow('mean', r'the sum of the values, divided by the number of values'),
              frow('the total', r'sum = mean &times; number of values. Use this when a value is missing, added or removed'),
              frow('median', r'sort the values first. With an odd number of values, the median is the middle one. With an even number, it is the mean of the two middle values'),
              frow('where the median sits', r'with $n$ sorted values, the middle position is $\dfrac{n + 1}{2}$. For $9$ values that is the 5th. For $10$ values it is $5.5$: halfway between the 5th and the 6th'),
              frow('mode', r'the value that appears most often. A data set can have more than one mode, or none')) +
         ex('A', r'For $5$, $14$, $8$, $21$, $8$, $16$: the sum is $72$, so the mean is $72 \div 6 = 12$. Sorted, the values are $5$, $8$, $8$, $14$, $16$, $21$. The two middle values are $8$ and $14$, so the median is $11$. The mode is $8$.') +
         ex('B', r'The mean of five quiz scores is $82$. Four of the scores are $76$, $85$, $90$ and $79$. The total is $82 \times 5 = 410$, and the four known scores add to $330$. The fifth score is $410 - 330 = 80$.') +
         ex('C', r'Eight values have a mean of $15$, so their total is $120$. A ninth value, $33$, joins the set. The new total is $153$, and the new mean is $153 \div 9 = 17$.') +
         note(r'Desmos has these functions built in: type mean( or median( and then the values, separated by commas. Move 8 of ' + D1_LINK + r' shows how. You still need to read the right values from the question, and a missing value question is usually quicker with the total.'),
         dbadge(1, 8, 'Let lists do the statistics')),
    rule(2, 'Read the display, then compute', True,
         lead(r'Many questions show the data in a display instead of a list. Each display tells you how many times each value occurs. Read the title, the axis labels and any notes first. Then find the number of values and use Rule 1.') +
         '<div class="fig-row">' + figslot('r_dot').strip() + figslot('r_hist').strip() + '</div>\n' +
         fbox(frow('dot plot', r'each dot is one data value. The number of dots is the number of values'),
              frow('frequency table', r'the frequencies add up to the number of values. For the total, multiply each value by its frequency and add the products'),
              frow('median from counts', r'find the middle position, then add the frequencies in order until you reach it'),
              frow('histogram', r'each bar counts the values in an interval. The individual values are not shown, so you can find the interval that contains the median, but not the exact mean, median or range')) +
         ex('A', r'The dot plot shows the books read by $10$ students. The total is $1 + 8 + 6 + 8 + 7 = 30$, so the mean is $30 \div 10 = 3$. The median is halfway between the 5th and 6th values. Counting from the left, the 5th value is $2$ and the 6th is $3$, so the median is $2.5$.') +
         ex('B', vtab('Pets', ['0', '1', '2', '3', '4'], 'Households', ['6', '9', '7', '2', '1']) + r'The table shows the number of pets in $25$ households. The total is $0 + 9 + 14 + 6 + 4 = 33$ pets, so the mean is $33 \div 25 = 1.32$. The median is the 13th value. The first row covers positions $1$ to $6$, and the second covers positions $7$ to $15$, so the median is $1$.') +
         ex('C', r'The histogram shows the commute times of $20$ workers. Each interval includes its left endpoint but not its right endpoint. The median is halfway between the 10th and 11th values. The first bar holds $3$ values and the second holds $8$, which covers positions $4$ to $11$. So the median is at least $10$ minutes and less than $20$ minutes.') +
         note(r'For a long frequency table, Desmos can weight each value by its count. Move 7 of ' + D2_LINK + r' covers that route.'),
         dbadge(2, 7, 'Lists for statistics')),
    rule(3, 'How a change moves the mean and the median', True,
         lead(r'The mean uses every value, so one unusual value can pull it a long way. The median depends only on the middle of the sorted list, so it often stays where it is, or moves a little. A value far from the rest of the data is called an outlier.') +
         fbox(frow('a high outlier', r'pulls the mean up. The median changes little or not at all'),
              frow('a low outlier', r'pulls the mean down. The median changes little or not at all'),
              frow('mean and median compared', r'a few values far above the rest: the mean is greater than the median. A few values far below the rest: the mean is less than the median. A symmetric data set: the two are equal'),
              frow('add a value', r'above the mean: the mean rises. Below the mean: the mean falls. Equal to the mean: the mean stays the same'),
              frow('add $c$ to every value', r'the mean and the median both rise by $c$'),
              frow('multiply every value by $k$', r'the mean and the median are both multiplied by $k$')) +
         ex('A', r'$12$, $15$, $16$, $18$, $19$ has a sum of $80$, a mean of $16$ and a median of $16$. Replace $19$ with $49$. The sum becomes $110$ and the mean becomes $22$. The median is still $16$.') +
         ex('B', r'Seven salaries, in thousands of dollars: $38$, $41$, $44$, $45$, $47$, $52$, $160$. The sum is $427$, so the mean is $61$. The median is $45$. Six of the seven salaries are below the mean, so the median describes a typical salary better here.') +
         ex('C', r'Five values have a mean of $30$, so their total is $150$. Add a sixth value of $30$: the total is $180$, and the mean is still $30$. Add $42$ instead: the total is $192$, and the mean is $32$.') +
         note(r'When a question asks which measure better describes a typical value, look for an outlier. With one, the median is usually the better choice.')),
    rule(4, 'Range and standard deviation', True,
         lead(r'The range and the standard deviation each describe the spread of a data set. The range uses only the greatest and least values. The standard deviation uses every value: it measures how far the values typically are from the mean. The questions on this sheet ask you to compare standard deviations, so you do not need a formula.') +
         '<div class="fig-row">' + figslot('r_sdA').strip() + figslot('r_sdB').strip() + '</div>\n' +
         fbox(frow('range', r'the greatest value minus the least value'),
              frow('standard deviation', r'values close to the mean: a small standard deviation. Values far from the mean: a large one'),
              frow('all values equal', r'the standard deviation is $0$, and so is the range'),
              frow('compare by eye', r'find the center of each set, then ask which set has more of its values far from that center'),
              frow('add $c$ to every value', r'the whole set slides by $c$. The range and the standard deviation stay the same'),
              frow('multiply every value by $k$', r'for a positive number $k$, the range and the standard deviation are both multiplied by $k$')) +
         ex('A', r'Each dot plot shows $10$ values with a mean of $6$. In Set A, most values are within $1$ of the mean. In Set B, most values are $2$ or more away from it. So Set B has the greater standard deviation. The ranges are $8 - 4 = 4$ for Set A and $10 - 2 = 8$ for Set B.') +
         ex('B', r'$20$, $20$, $20$, $20$: each value equals the mean, so the standard deviation is $0$.') +
         ex('C', r'$1$, $5$, $5$, $5$, $9$ and $1$, $1$, $5$, $9$, $9$ both have a mean of $5$ and a range of $8$. The second set has more values far from $5$, so its standard deviation is greater. Equal ranges do not mean equal standard deviations.') +
         ex('D', r'A data set has a mean of $40$ and a standard deviation of $3$. If $5$ is added to each value, the mean becomes $45$ and the standard deviation is still $3$.') +
         note(r'A set of large numbers does not have a large standard deviation just because the numbers are large. $101$, $102$, $103$ is as spread out as $1$, $2$, $3$.')),
    rule(5, 'Box plots', True,
         lead(r'A box plot shows five values on a number line: the minimum, the first quartile $Q_1$, the median, the third quartile $Q_3$ and the maximum. The quartiles and the median cut the sorted data into four parts, and each part holds about one fourth of the values.') +
         figslot('r_box') +
         fbox(frow('the five values', r'left end of the line: minimum. Left side of the box: $Q_1$. Line inside the box: median. Right side of the box: $Q_3$. Right end of the line: maximum'),
              frow('range', r'the maximum minus the minimum'),
              frow('interquartile range', r'$\text{IQR} = Q_3 - Q_1$: the length of the box, and the spread of the middle half of the data'),
              frow('fourths', r'about $25\%$ of the values lie in each of the four sections. A longer section is more spread out. It does not hold more values'),
              frow('not shown', r'the mean, the mode and the number of values')) +
         ex('A', r'In the box plot above, the median is $24$. The range is $40 - 12 = 28$, and the interquartile range is $33 - 18 = 15$.') +
         ex('B', r'In the same plot, about $25\%$ of the values are $33$ or more, because $33$ is $Q_3$. About half of the values are between $18$ and $33$. About $75\%$ are $18$ or more.') +
         note(r'To compare two box plots drawn on one number line, compare the same feature in each: median with median, box length with box length, full length with full length.')),
    rule(6, 'Quartiles from a list and the outlier check', False,
         lead(r'A box plot usually gives you the quartiles. To find them from a list, sort the values and find the median. Then $Q_1$ is the median of the lower half, and $Q_3$ is the median of the upper half. A common check for outliers uses $1.5$ times the interquartile range.') +
         fbox(frow('odd number of values', r'leave the median out of both halves'),
              frow('even number of values', r'the lower half is the first $\dfrac{n}{2}$ values, and the upper half is the rest'),
              frow('the outlier check', r'a value is an outlier if it is less than $Q_1 - 1.5 \times \text{IQR}$ or greater than $Q_3 + 1.5 \times \text{IQR}$')) +
         ex('A', r'$4$, $9$, $11$, $15$, $17$, $22$, $24$, $30$, $35$: the median is the 5th value, $17$. The lower half is $4$, $9$, $11$, $15$, so $Q_1 = 10$. The upper half is $22$, $24$, $30$, $35$, so $Q_3 = 27$. The interquartile range is $17$.') +
         ex('B', r'$21$, $23$, $24$, $26$, $27$, $29$, $30$, $58$: the lower half is $21$, $23$, $24$, $26$, so $Q_1 = 23.5$. The upper half is $27$, $29$, $30$, $58$, so $Q_3 = 29.5$. The interquartile range is $6$, and $1.5 \times 6 = 9$. The upper cutoff is $29.5 + 9 = 38.5$, so $58$ is an outlier.') +
         note(r'Textbooks and calculators do not all find quartiles the same way, so results can differ slightly. When a question shows a box plot, read the quartiles from the plot.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'finding the median before sorting', r'In $9$, $2$, $7$, $4$, $6$ the middle number as written is $7$. Sorted, the list is $2$, $4$, $6$, $7$, $9$, and the median is $6$.'),
    mistake(2, 'choosing one of the two middle values', r'$3$, $5$, $8$, $12$ has an even number of values. The median is halfway between $5$ and $8$, which is $6.5$, not $5$ and not $8$.'),
    mistake(3, 'dividing by the number of rows', r'In a frequency table, the number of values is the sum of the frequencies, not the number of rows. A table with $4$ rows and frequencies $5$, $2$, $2$, $1$ describes $10$ values.'),
    mistake(4, 'reading a count as a value', r'In a dot plot or a histogram, the height tells you how many values there are. The data values are on the horizontal axis. The tallest stack shows the mode, not the greatest value.'),
    mistake(5, 'expecting the median to follow an outlier', r'If the greatest value in a set becomes much greater, the mean and the range rise. The median stays the same, because the middle of the sorted list has not changed.'),
    mistake(6, 'judging the standard deviation by the range alone', r'Two sets can share a range and still differ in spread. Look at where most of the values sit: near the center, or near the ends.'),
    mistake(7, 'reading a longer box section as more values', r'Each of the four sections of a box plot holds about $25\%$ of the values. A longer section means those values are more spread out.'),
    mistake(8, 'reading the mean from a box plot', r'The line inside the box is the median. A box plot does not show the mean.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Mean, median and mode",
  "rule": r"sum = mean &times; number of values &nbsp;·&nbsp; sort before you find the median",
  "say": r"When a question gives you a mean, turn it into a total right away. Totals can be added and subtracted. Means cannot.",
  "prob": r"The mean of $6$ numbers is $14$. When a seventh number is included, the mean of the $7$ numbers is $15$. What is the seventh number?",
  "sol": r"<strong>Given:</strong> $6$ numbers with a mean of $14$, and $7$ numbers with a mean of $15$.<br><strong>Step 1: the first total.</strong> $6 \times 14 = 84$.<br><strong>Step 2: the second total.</strong> $7 \times 15 = 105$.<br><strong>Step 3: subtract.</strong> $105 - 84 = 21$.<br><strong>Answer:</strong> the seventh number is $21$.<br><strong>Check:</strong> $21$ is above the old mean of $14$, so the mean should rise, and it does. ✓",
  "trap": r"Answering $15$ or $16$. The new number has to lift all seven values to a mean of $15$, so it is well above $15$.",
  "micro": {"q": r"The mean of $9$, $13$, $20$ and $x$ is $15$. Then $x =$", "accept": ["18"],
            "exp": r"The total is $15 \times 4 = 60$. The three known values add to $42$, so $x = 60 - 42 = 18$."}},
 {"ess": True, "name": "Rule 2: Read the display, then compute", "fig": "s2",
  "rule": r"each dot is one value &nbsp;·&nbsp; count the values &nbsp;·&nbsp; then find the total or the middle position",
  "say": r"Count the dots first. Then decide what you need: for a mean, the total, and for a median, the middle position.",
  "prob": r"The dot plot above shows the number of hours that each of $13$ band members practiced last week. What is the median number of hours? What is the mean?",
  "sol": r"<strong>Given:</strong> a dot plot with $13$ dots.<br><strong>Step 1: the middle position.</strong> $\dfrac{13 + 1}{2} = 7$, so the median is the 7th value.<br><strong>Step 2: count to it.</strong> The value $1$ covers positions $1$ to $4$, and the value $2$ covers positions $5$ to $7$. The median is $2$ hours.<br><strong>Step 3: the total.</strong> $4 + 6 + 6 + 4 + 5 + 14 = 39$ hours.<br><strong>Step 4: the mean.</strong> $39 \div 13 = 3$ hours.<br><strong>Check:</strong> the two values of $7$ pull the mean above the median, which fits Rule 3. ✓",
  "trap": r"Using $4$, the middle of the axis, as the median. The median is the middle dot, not the middle label on the number line.",
  "micro": {"q": r"A data set has the value $10$ four times, the value $20$ five times and the value $40$ once. The mean is", "accept": ["18"],
            "exp": r"The total is $40 + 100 + 40 = 180$, and there are $4 + 5 + 1 = 10$ values. The mean is $180 \div 10 = 18$."}},
 {"ess": True, "name": "Rule 3: How a change moves the mean and the median",
  "rule": r"the mean uses every value &nbsp;·&nbsp; the median uses only the middle of the sorted list",
  "say": r"Ask two separate questions. Did the total change? Then the mean changed. Did the middle of the sorted list change? Only then did the median change.",
  "prob": r"A data set is $22$, $25$, $27$, $28$, $31$, $35$. The value $35$ was recorded incorrectly, and the correct value is $95$. How do the mean and the median change when the value is corrected?",
  "sol": r"<strong>Given:</strong> six sorted values, and the greatest one rises from $35$ to $95$.<br><strong>Step 1: the old mean.</strong> The sum is $168$, and $168 \div 6 = 28$.<br><strong>Step 2: the new mean.</strong> The sum rises by $60$ to $228$, and $228 \div 6 = 38$.<br><strong>Step 3: the median.</strong> The two middle values are still $27$ and $28$, so the median is still $27.5$.<br><strong>Answer:</strong> the mean rises by $10$, and the median does not change.<br><strong>Check:</strong> a change of $60$ shared among $6$ values is $10$ each. ✓",
  "trap": r"Saying that both measures rise. The corrected value is still the greatest one, so the order of the middle values is the same.",
  "micro": {"q": r"The mean of $4$, $6$, $8$, $10$ and $12$ is $8$. If $12$ is replaced by $42$, the new mean is", "accept": ["14"],
            "exp": r"The sum rises by $30$, from $40$ to $70$. The new mean is $70 \div 5 = 14$."}},
 {"ess": True, "name": "Rule 4: Range and standard deviation",
  "rule": r"range: greatest minus least &nbsp;·&nbsp; standard deviation: how far the values typically are from the mean",
  "say": r"Find the mean of each set first. Then compare how far the values sit from it. The set with more values far from its mean has the greater standard deviation.",
  "prob": r"Class A quiz scores: $70$, $78$, $80$, $80$, $82$, $90$. Class B quiz scores: $62$, $70$, $80$, $80$, $90$, $98$. Which class has the greater range? Which has the greater standard deviation?",
  "sol": r"<strong>Given:</strong> two sets of six scores.<br><strong>Step 1: the ranges.</strong> Class A: $90 - 70 = 20$. Class B: $98 - 62 = 36$.<br><strong>Step 2: the means.</strong> Each set has a sum of $480$, so each mean is $80$.<br><strong>Step 3: distances from $80$.</strong> Class A: $10$, $2$, $0$, $0$, $2$, $10$. Class B: $18$, $10$, $0$, $0$, $10$, $18$.<br><strong>Answer:</strong> Class B has the greater range and the greater standard deviation.<br><strong>Check:</strong> each distance in Class B is at least as large as the matching distance in Class A. ✓",
  "trap": r"Saying the standard deviations are equal because the means are equal. The mean describes the center. The standard deviation describes the spread around it.",
  "micro": {"q": r"A data set has a standard deviation of $6$. Each value is increased by $10$. The new standard deviation is", "accept": ["6"],
            "exp": r"Adding $10$ to each value slides the whole set. The distances from the mean do not change, so the standard deviation is still $6$."}},
 {"ess": True, "name": "Rule 5: Box plots", "fig": "s5",
  "rule": r"range: maximum minus minimum &nbsp;·&nbsp; $\text{IQR} = Q_3 - Q_1$ &nbsp;·&nbsp; the line in the box is the median",
  "say": r"Read the five values of each plot from the number line before you compare anything. Then compare one feature at a time.",
  "prob": r"The box plots above summarize the delivery times, in minutes, on Route A and Route B. Which route has the greater range? Which has the greater interquartile range?",
  "sol": r"<strong>Given:</strong> Route A has the five values $14$, $20$, $26$, $30$, $44$. Route B has $18$, $22$, $24$, $34$, $38$.<br><strong>Step 1: the ranges.</strong> Route A: $44 - 14 = 30$. Route B: $38 - 18 = 20$.<br><strong>Step 2: the interquartile ranges.</strong> Route A: $30 - 20 = 10$. Route B: $34 - 22 = 12$.<br><strong>Answer:</strong> Route A has the greater range, and Route B has the greater interquartile range.<br><strong>Check:</strong> Route A has the longer plot from end to end, and Route B has the longer box. ✓",
  "trap": r"Assuming that the plot with the greater range also has the greater interquartile range. The range uses the two ends. The interquartile range uses the box.",
  "micro": {"q": r"A box plot has $Q_1 = 35$ and $Q_3 = 52$. The interquartile range is", "accept": ["17"],
            "exp": r"$\text{IQR} = Q_3 - Q_1 = 52 - 35 = 17$."}},
 {"ess": False, "name": "Rule 6: Quartiles from a list and the outlier check",
  "rule": r"$Q_1$: median of the lower half &nbsp;·&nbsp; $Q_3$: median of the upper half &nbsp;·&nbsp; cutoffs: $1.5 \times \text{IQR}$ beyond the quartiles",
  "say": r"Sort the list and mark the median. Find the median of each half. Then measure $1.5$ interquartile ranges out from each quartile.",
  "prob": r"A data set is $3$, $8$, $10$, $13$, $14$, $16$, $19$, $21$, $23$, $26$, $50$. Using the $1.5 \times \text{IQR}$ check, is $50$ an outlier?",
  "sol": r"<strong>Given:</strong> $11$ sorted values.<br><strong>Step 1: the median.</strong> The 6th value is $16$. Leave it out of both halves.<br><strong>Step 2: the quartiles.</strong> The lower half is $3$, $8$, $10$, $13$, $14$, so $Q_1 = 10$. The upper half is $19$, $21$, $23$, $26$, $50$, so $Q_3 = 23$.<br><strong>Step 3: the cutoff.</strong> The interquartile range is $13$, and $1.5 \times 13 = 19.5$. The upper cutoff is $23 + 19.5 = 42.5$.<br><strong>Answer:</strong> $50$ is greater than $42.5$, so it is an outlier.<br><strong>Check:</strong> the lower cutoff is $10 - 19.5 = -9.5$, and no value is below it. ✓",
  "trap": r"Measuring $1.5$ interquartile ranges from the median. The cutoffs start at the quartiles.",
  "micro": {"q": r"A data set has $Q_1 = 40$ and $Q_3 = 60$. The upper cutoff for outliers, $Q_3 + 1.5 \times \text{IQR}$, is", "accept": ["90"],
            "exp": r"The interquartile range is $20$, and $1.5 \times 20 = 30$. The cutoff is $60 + 30 = 90$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. Mean, median and mode", "items": [
   {"q": r"The mean of $13$, $17$, $24$ and $26$ is", "accept": ["20"], "exp": r"The sum is $80$, and $80 \div 4 = 20$."},
   {"q": r"The median of $31$, $12$, $19$, $45$, $27$ is", "accept": ["27"], "exp": r"Sorted: $12$, $19$, $27$, $31$, $45$. The middle value is $27$."},
   {"q": r"The median of $6$, $15$, $9$, $22$, $11$, $30$ is", "accept": ["13"], "exp": r"Sorted: $6$, $9$, $11$, $15$, $22$, $30$. The two middle values are $11$ and $15$, and halfway between them is $13$."},
   {"q": r"The mode of $3$, $7$, $7$, $2$, $9$, $7$, $2$ is", "accept": ["7"], "exp": r"$7$ appears three times, more than any other value."},
   {"q": r"Three numbers have a mean of $25$. Two of them are $19$ and $32$. The third number is", "accept": ["24"], "exp": r"The total is $25 \times 3 = 75$. Then $75 - 19 - 32 = 24$."},
   {"q": r"Eight values have a mean of $11$. A ninth value, $29$, is added. The new mean is", "accept": ["13"], "exp": r"The old total is $88$. The new total is $117$, and $117 \div 9 = 13$."},
 ]},
 {"sec": "B. Reading a display", "items": [
   {"q": r"The dot plot shows the quiz scores of a class. How many scores are shown?", "fig": "f_dot", "accept": ["15"], "exp": r"Count the dots: $1 + 2 + 6 + 3 + 2 + 1 = 15$."},
   {"q": r"In the dot plot from the question above, the median score is", "accept": ["7"], "exp": r"The median of $15$ values is the 8th. The scores $5$ and $6$ cover positions $1$ to $3$, and the score $7$ covers positions $4$ to $9$."},
   {"q": r"In the same dot plot, the mean score is", "accept": ["7.4", "37/5"], "exp": r"The total is $5 + 12 + 42 + 24 + 18 + 10 = 111$, and $111 \div 15 = 7.4$."},
   {"q": vtab('Value', ['10', '20', '30', '40'], 'Frequency', ['5', '2', '2', '1']) + r"The mean of the data in the table is", "accept": ["19"], "exp": r"The total is $50 + 40 + 60 + 40 = 190$, and there are $5 + 2 + 2 + 1 = 10$ values. The mean is $19$."},
   {"q": r"For the table in the question above, the median is", "accept": ["15"], "exp": r"With $10$ values, the median is halfway between the 5th and 6th. The 5th value is $10$ and the 6th is $20$, so the median is $15$."},
   {"mc": True, "q": r"A histogram shows $21$ values: $4$ in the interval from $0$ to $5$, $7$ from $5$ to $10$, $6$ from $10$ to $15$ and $4$ from $15$ to $20$. Which interval contains the median?", "opts": ["$0$ to $5$", "$5$ to $10$", "$10$ to $15$", "$15$ to $20$"], "correct": 1,
    "exp": r"The median of $21$ values is the 11th. The first two bars hold $4 + 7 = 11$ values, so the 11th value is in the interval from $5$ to $10$."},
 ]},
 {"sec": "C. How a change moves the center", "items": [
   {"mc": True, "q": r"A data set has $9$ different values. The greatest value is increased by $40$. Which of these changes?", "opts": ["the mean, but not the median", "the median, but not the mean", "both the mean and the median", "neither the mean nor the median"], "correct": 0,
    "exp": r"The total rises by $40$, so the mean rises. The middle value of the sorted list is the same, so the median does not change."},
   {"q": r"Ten values have a mean of $50$. Each value is increased by $7$. The new mean is", "accept": ["57"], "exp": r"Adding $7$ to each value adds $7$ to the mean."},
   {"q": r"A data set has a median of $34$. Each value is doubled. The new median is", "accept": ["68"], "exp": r"Doubling each value doubles the median: $2 \times 34 = 68$."},
   {"q": r"For $2$, $4$, $6$, $8$, $100$, the mean minus the median is", "accept": ["18"], "exp": r"The sum is $120$, so the mean is $24$. The median is $6$. The difference is $18$."},
   {"q": r"Five values have a mean of $12$. The value $20$ is removed. The mean of the four values that are left is", "accept": ["10"], "exp": r"The total falls from $60$ to $40$, and $40 \div 4 = 10$."},
 ]},
 {"sec": "D. Range and standard deviation", "items": [
   {"q": r"The range of $14$, $3$, $27$, $9$, $21$ is", "accept": ["24"], "exp": r"The greatest value is $27$ and the least is $3$. The range is $27 - 3 = 24$."},
   {"mc": True, "q": r"Which data set has the greatest standard deviation?", "opts": ["$5$, $5$, $5$, $5$", "$4$, $5$, $5$, $6$", "$1$, $5$, $5$, $9$", "$3$, $5$, $5$, $7$"], "correct": 2,
    "exp": r"Each set has a mean of $5$. In the third set, the values $1$ and $9$ are the farthest from $5$."},
   {"q": r"The standard deviation of $9$, $9$, $9$, $9$, $9$ is", "accept": ["0"], "exp": r"Each value equals the mean, so there is no spread."},
   {"q": r"A data set has a range of $15$. Each value is multiplied by $3$. The new range is", "accept": ["45"], "exp": r"Multiplying each value by $3$ multiplies the range by $3$."},
   {"mc": True, "q": r"Set P is $10$, $20$, $30$, $40$, $50$. Set Q is $110$, $120$, $130$, $140$, $150$. Which statement is true?", "opts": ["Set Q has the greater standard deviation.", "Set P has the greater standard deviation.", "The standard deviations are equal.", "The means are equal."], "correct": 2,
    "exp": r"Set Q is Set P with $100$ added to each value. The whole set slides, so the spread is the same."},
 ]},
 {"sec": "E. Box plots", "items": [
   {"q": r"The median of the data in the box plot is", "fig": "f_box", "accept": ["16"], "exp": r"The line inside the box is at $16$."},
   {"q": r"For the box plot in the question above, the range is", "accept": ["27"], "exp": r"The maximum is $32$ and the minimum is $5$. The range is $32 - 5 = 27$."},
   {"q": r"For the same box plot, the interquartile range is", "accept": ["12"], "exp": r"$Q_3 = 21$ and $Q_1 = 9$, so the interquartile range is $21 - 9 = 12$."},
   {"mc": True, "q": r"For the same box plot, about what percent of the values are greater than $21$?", "opts": [r"$21\%$", r"$25\%$", r"$50\%$", r"$75\%$"], "correct": 1,
    "exp": r"$21$ is the third quartile, and about one fourth of the values lie above it."},
 ]},
 {"sec": "F. Less common: quartiles from a list", "items": [
   {"q": r"For $2$, $5$, $9$, $12$, $14$, $18$, $25$, the first quartile is $Q_1 =$", "accept": ["5"], "exp": r"The median is $12$. The lower half is $2$, $5$, $9$, and its median is $5$."},
   {"q": r"For the same data set, the third quartile is $Q_3 =$", "accept": ["18"], "exp": r"The upper half is $14$, $18$, $25$, and its median is $18$."},
   {"q": r"A data set has $Q_1 = 30$ and $Q_3 = 44$. The lower cutoff for outliers, $Q_1 - 1.5 \times \text{IQR}$, is", "accept": ["9"], "exp": r"The interquartile range is $14$, and $1.5 \times 14 = 21$. The cutoff is $30 - 21 = 9$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"The mean of $24$, $30$, $15$, $27$ and $x$ is $25$. What is the value of $x$?",
  "label": "$x =$", "accept": ["29"],
  "sol": r"<strong>Given:</strong> five values with a mean of $25$, and four of them are known.<br><br>The total is $25 \times 5 = 125$. The four known values add to $96$. So $x = 125 - 96 = 29$.<br><strong>Check:</strong> $96 + 29 = 125$, and $125 \div 5 = 25$. ✓",
  "trap": r"Dividing $96$ by $4$. That gives the mean of the four known values, which is $24$, and not the missing value."},
 {"ess": True, "type": "mc", "diff": "Easy", "fig": "p2",
  "stem": r"The dot plot above shows the number of siblings of each of $12$ students. What is the median number of siblings?",
  "options": ["$1$", "$1.5$", "$2$", "$4$"], "correct": 0,
  "sol": r"<strong>Given:</strong> a dot plot with $12$ dots.<br><br>The median of $12$ values is halfway between the 6th and 7th. The value $0$ covers positions $1$ to $3$, and the value $1$ covers positions $4$ to $7$. The 6th and 7th values are both $1$, so the median is $1$.<br><strong>Check:</strong> $7$ of the $12$ students have $1$ sibling or none, which is more than half. ✓",
  "trap": r"Choice C is the middle of the number line, not the middle of the data. Choice D is the greatest value."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A data set consists of $9$ different integers. If the greatest integer is increased by $50$, which of the following does not change?",
  "options": ["The mean", "The median", "The range", "The standard deviation"], "correct": 1,
  "sol": r"<strong>Given:</strong> $9$ different values, and only the greatest one changes.<br><br>The median is the 5th value of the sorted list. The greatest value is the 9th, and it is still the 9th after the increase, so the median stays the same. The total rises by $50$, so the mean rises. The greatest value is farther from the rest, so the range and the standard deviation rise as well.<br><strong>Check:</strong> try $1$ through $9$. The median is $5$ before and after $9$ becomes $59$. ✓",
  "trap": r"Choosing the mean. The mean uses every value, so a change of $50$ in one value moves it."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": vtab('Books', ['1', '2', '3', '4', '5'], 'Students', ['5', '8', '6', '4', '2']) + r"The table above shows the number of books that each of $25$ students read over the summer. What is the mean number of books per student?",
  "label": "Mean $=$", "accept": ["2.6", "13/5"],
  "sol": r"<strong>Given:</strong> a frequency table for $25$ students.<br><br><strong>The total.</strong> Multiply each number of books by its frequency: $5 + 16 + 18 + 16 + 10 = 65$ books.<br><strong>The mean.</strong> $65 \div 25 = 2.6$.<br><strong>Check:</strong> the mean is between $1$ and $5$, and close to the most common values, $2$ and $3$. ✓",
  "trap": r"Averaging the first row, which gives $3$. That ignores how many students read each number of books."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p5",
  "stem": r"The box plots above summarize the points scored per game by Team X and by Team Y. Which statement is true?",
  "options": ["The ranges are equal, and Team X has the greater interquartile range.", "The ranges are equal, and Team Y has the greater interquartile range.", "The medians are equal, and Team X has the greater range.", "Team X has the greater median and the greater range."], "correct": 0,
  "sol": r"<strong>Given:</strong> Team X has the five values $20$, $26$, $32$, $38$, $46$. Team Y has $24$, $28$, $34$, $36$, $50$.<br><br><strong>The ranges.</strong> Team X: $46 - 20 = 26$. Team Y: $50 - 24 = 26$. They are equal.<br><strong>The interquartile ranges.</strong> Team X: $38 - 26 = 12$. Team Y: $36 - 28 = 8$. Team X has the greater one.<br><strong>Check:</strong> the medians are $32$ and $34$, so choices C and D do not fit. ✓",
  "trap": r"Comparing the boxes by position. Team Y's box sits farther right, but Team X's box is longer, and the length is what the interquartile range measures."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p6",
  "stem": r"The dot plots above show two data sets with $10$ values each. Which statement correctly compares the two data sets?",
  "options": ["The means are equal, and Set A has the smaller standard deviation.", "The means are equal, and Set A has the greater standard deviation.", "Set B has the greater mean and the greater standard deviation.", "The means are equal, and the standard deviations are equal."], "correct": 0,
  "sol": r"<strong>Given:</strong> two dot plots on the same scale, from $10$ to $14$.<br><br><strong>The means.</strong> Each plot is symmetric about $12$, so each mean is $12$.<br><strong>The spread.</strong> Set A has $4$ values at $12$ and only $2$ values at the ends. Set B has $6$ values at the ends, $10$ and $14$. More of Set B is far from the mean, so Set B has the greater standard deviation.<br><strong>Check:</strong> both ranges are $14 - 10 = 4$, so the range alone does not separate the sets. ✓",
  "trap": r"Choice D follows from the equal ranges. The standard deviation depends on every value, not only on the two ends."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"The mean of $5$ values is $46$. The mean of $3$ other values is $62$. What is the mean of all $8$ values?",
  "label": "Mean $=$", "accept": ["52"],
  "sol": r"<strong>Given:</strong> two groups, with their sizes and their means.<br><br><strong>The totals.</strong> $5 \times 46 = 230$ and $3 \times 62 = 186$.<br><strong>Combine.</strong> $230 + 186 = 416$, and $416 \div 8 = 52$.<br><strong>Check:</strong> $52$ is between $46$ and $62$, and closer to $46$, the mean of the larger group. ✓",
  "trap": r"Averaging the two means, which gives $54$. That works only when the groups are the same size."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p8",
  "stem": r"The histogram above shows the heights, in inches, of $25$ players. Each interval includes its left endpoint but not its right endpoint. Which of the following could be the median height, in inches?",
  "options": ["$68$", "$72$", "$76$", "$81$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a histogram of $25$ values.<br><br>The median is the 13th value. The first two bars hold $2 + 5 = 7$ values. The third bar holds the next $9$, which covers positions $8$ to $16$. So the median is at least $70$ and less than $75$. Of the choices, only $72$ is in that interval.<br><strong>Check:</strong> $7$ values are below $70$ and $9$ values are $75$ or more. Neither group reaches the 13th position. ✓",
  "trap": r"Choosing $72$ only because the third bar is the tallest. The tallest bar and the median are in the same interval here, but that is not true for each histogram. Count positions."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"The mean of $12$ values is $35$. Two of the values, $21$ and $29$, are removed. What is the mean of the $10$ values that are left?",
  "label": "Mean $=$", "accept": ["37"],
  "sol": r"<strong>Given:</strong> $12$ values with a mean of $35$, and two values to remove.<br><br><strong>The total.</strong> $12 \times 35 = 420$.<br><strong>Remove.</strong> $420 - 21 - 29 = 370$.<br><strong>The new mean.</strong> $370 \div 10 = 37$.<br><strong>Check:</strong> both removed values are below $35$, so the mean should rise. ✓",
  "trap": r"Dividing $370$ by $12$. After two values are removed, $10$ values are left."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"The data set $8$, $12$, $13$, $15$, $22$ has a mean of $14$. The value $62$ is added to the data set. Which statement describes the change?",
  "options": ["The mean increases by $8$, and the median increases by $1$.", "The mean increases by $8$, and the median does not change.", "The mean increases by $1$, and the median increases by $8$.", "The mean and the median each increase by $8$."], "correct": 0,
  "sol": r"<strong>Given:</strong> five values with a sum of $70$, and a sixth value of $62$.<br><br><strong>The mean.</strong> The new sum is $132$, and $132 \div 6 = 22$. The mean rises from $14$ to $22$, an increase of $8$.<br><strong>The median.</strong> It was $13$, the 3rd of five values. With six values it is halfway between the 3rd and 4th, $13$ and $15$, which is $14$. That is an increase of $1$.<br><strong>Check:</strong> the new value is far above the others, so the mean should move much more than the median. ✓",
  "trap": r"Choice B assumes that the median stays the same when a value is added. Adding a value changes the number of values, so the middle position moves."},
 {"ess": False, "type": "ne", "diff": "Medium",
  "stem": r"A data set has a first quartile of $48$ and a third quartile of $60$. A value is an outlier if it is more than $1.5$ times the interquartile range above the third quartile. What is the least integer that is an outlier in this data set?",
  "label": "Least integer $=$", "accept": ["79"],
  "sol": r"<strong>Given:</strong> $Q_1 = 48$ and $Q_3 = 60$.<br><br><strong>The interquartile range.</strong> $60 - 48 = 12$.<br><strong>The cutoff.</strong> $1.5 \times 12 = 18$, and $60 + 18 = 78$.<br><strong>Read the wording.</strong> An outlier is more than $78$, so the least integer is $79$.<br><strong>Check:</strong> $78$ is on the cutoff and is not above it. ✓",
  "trap": r"Entering $78$. The cutoff itself is not an outlier, because the question says more than."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": vtab('Value', ['2', '4', '5', '$x$'], 'Frequency', ['3', '4', '2', '1']) + r"The table above shows a data set of $10$ values. The mean of the data set is $4.5$. What is the value of $x$?",
  "label": "$x =$", "accept": ["13"],
  "sol": r"<strong>Given:</strong> a frequency table with one unknown value, and a mean of $4.5$ for $10$ values.<br><br><strong>The total from the mean.</strong> $4.5 \times 10 = 45$.<br><strong>The total from the table.</strong> $6 + 16 + 10 + x = 32 + x$.<br><strong>Solve.</strong> $32 + x = 45$, so $x = 13$.<br><strong>Check:</strong> $6 + 16 + 10 + 13 = 45$. ✓",
  "trap": r"Dividing by $4$, the number of rows. The frequencies add to $10$, and that is the number of values."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": ("<table class='vtab'><tr><th>Absences</th><td>0</td><td>1</td><td>2</td><td>3</td><td>4 or more</td></tr><tr><th>Students</th><td>9</td><td>7</td><td>5</td><td>3</td><td>1</td></tr></table>" +
           r"The table above shows the number of absences for each of $25$ students. Which of the following can be found from the table?<br>I. The mean number of absences<br>II. The median number of absences<br>III. The range of the number of absences"),
  "options": ["I only", "II only", "I and II only", "II and III only"], "correct": 1,
  "sol": r"<strong>Given:</strong> a frequency table whose last column is open-ended.<br><br><strong>The median.</strong> It is the 13th value. The first column covers positions $1$ to $9$, and the second covers positions $10$ to $16$. So the median is $1$, and it can be found.<br><strong>The mean and the range.</strong> One student has $4$ or more absences, and the exact number is not given. The total and the greatest value are unknown, so the mean and the range cannot be found.<br><strong>Check:</strong> the median would be $1$ whether that student had $4$ absences or $40$. ✓",
  "trap": r"Treating “$4$ or more” as $4$. The table does not say that, so any measure that needs the exact value is out of reach."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"Five different positive integers have a mean of $12$ and a median of $15$. What is the greatest possible value of the largest integer?",
  "label": "Greatest value $=$", "accept": ["26"],
  "sol": r"<strong>Given:</strong> five different positive integers, a mean of $12$ and a median of $15$.<br><br><strong>The total.</strong> $12 \times 5 = 60$.<br><strong>The middle.</strong> The 3rd integer is $15$.<br><strong>Make the others as small as possible.</strong> The two smallest are $1$ and $2$. The 4th has to be greater than $15$, so it is $16$.<br><strong>The largest.</strong> $60 - 1 - 2 - 15 - 16 = 26$.<br><strong>Check:</strong> $1$, $2$, $15$, $16$, $26$ are different, the middle one is $15$, and the sum is $60$. ✓",
  "trap": r"Using $1$ and $1$, or making the 4th integer $15$. The integers are different, so each one has to be greater than the one before it."},
 {"ess": True, "type": "mc", "diff": "Hard", "fig": "c4",
  "stem": r"The histogram above shows a data set of $20$ values. Each interval includes its left endpoint but not its right endpoint. Six new values, each between $40$ and $50$, are added to the data set. Which interval contains the median of the new data set?",
  "options": ["At least $10$ and less than $20$", "At least $20$ and less than $30$", "At least $30$ and less than $40$", "At least $40$ and less than $50$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a histogram of $20$ values, and $6$ new values in the last interval.<br><br><strong>The new count.</strong> $20 + 6 = 26$ values, so the median is halfway between the 13th and 14th.<br><strong>Count positions.</strong> The first two bars hold $4 + 7 = 11$ values. The third bar holds $5$, which covers positions $12$ to $16$.<br><strong>Answer.</strong> The 13th and 14th values are both in the interval from $20$ to $30$.<br><strong>Check:</strong> before the change, the median was halfway between the 10th and 11th values, both in the second bar. The new values are high, so the median moved up one interval. ✓",
  "trap": r"Choice A is the interval of the old median. The new values are all above it, so the middle position moves to the right."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"The daily high temperatures in a city for one month have a mean of $15$ degrees Celsius and a standard deviation of $4$ degrees Celsius. Each temperature is converted to degrees Fahrenheit with the formula $F = 1.8C + 32$. What is the standard deviation of the temperatures in degrees Fahrenheit?",
  "label": "Standard deviation $=$", "accept": ["7.2", "36/5"],
  "sol": r"<strong>Given:</strong> a standard deviation of $4$, and a conversion that multiplies by $1.8$ and then adds $32$.<br><br><strong>Multiplying.</strong> Multiplying each value by $1.8$ multiplies the standard deviation by $1.8$: $1.8 \times 4 = 7.2$.<br><strong>Adding.</strong> Adding $32$ to each value slides the whole set, so the spread stays at $7.2$.<br><strong>Check:</strong> the mean does use both steps: $1.8 \times 15 + 32 = 59$. The spread uses only the multiplying step. ✓",
  "trap": r"Entering $39.2$, which is $1.8 \times 4 + 32$. Adding the same number to each value does not change the spread."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"Four numbers have a mean of $30$. A fifth number, $50$, is added. What is the new mean?", "opts": ["$32$", "$34$", "$40$", "$42.5$"], "correct": 1,
  "exp": r"The total is $30 \times 4 = 120$. The new total is $170$, and $170 \div 5 = 34$."},
 {"q": r"A box plot has a minimum of $8$, a first quartile of $15$, a median of $19$, a third quartile of $27$ and a maximum of $41$. What is the interquartile range?", "opts": ["$8$", "$12$", "$19$", "$33$"], "correct": 1,
  "exp": r"$\text{IQR} = Q_3 - Q_1 = 27 - 15 = 12$. The range is $41 - 8 = 33$."},
 {"q": r"Which data set has the smallest standard deviation?", "opts": ["$2$, $9$, $16$", "$8$, $9$, $10$", "$1$, $9$, $17$", "$5$, $9$, $13$"], "correct": 1,
  "exp": r"Each set has a mean of $9$. In $8$, $9$, $10$ the values are closest to $9$."},
]

# ---------------------------------------------------------------- FIGURES (dot plots, histograms and box plots, drawn by statSVG)
# The data for each figure is kept here in Python so that the answer checker can read it.
FIG_DATA = {
    "r_dot": {"kind": "dot", "lo": 1, "hi": 7, "w": 250, "xl": "Books read", "sets": [{"counts": {"1": 1, "2": 4, "3": 2, "4": 2, "7": 1}}],
              "alt": "a dot plot of books read by 10 students: one dot at 1, four dots at 2, two dots at 3, two dots at 4 and one dot at 7"},
    "r_hist": {"kind": "hist", "edges": [0, 10, 20, 30, 40, 50], "counts": [3, 8, 6, 2, 1], "ymax": 10, "ystep": 1, "ylab": 2, "w": 280, "h": 200, "xl": "Commute time (minutes)", "yl": "Workers",
               "alt": "a histogram of commute times for 20 workers: 3 workers from 0 to 10 minutes, 8 from 10 to 20, 6 from 20 to 30, 2 from 30 to 40 and 1 from 40 to 50"},
    "r_sdA": {"kind": "dot", "lo": 2, "hi": 10, "w": 250, "sets": [{"label": "Set A", "counts": {"4": 1, "5": 2, "6": 4, "7": 2, "8": 1}}],
              "alt": "a dot plot of Set A: one dot at 4, two dots at 5, four dots at 6, two dots at 7 and one dot at 8"},
    "r_sdB": {"kind": "dot", "lo": 2, "hi": 10, "w": 250, "sets": [{"label": "Set B", "counts": {"2": 2, "3": 1, "4": 1, "6": 2, "8": 1, "9": 1, "10": 2}}],
              "alt": "a dot plot of Set B: two dots at 2, one dot at 3, one dot at 4, two dots at 6, one dot at 8, one dot at 9 and two dots at 10"},
    "r_box": {"kind": "box", "lo": 10, "hi": 42, "tick": 2, "lab": 10, "w": 330, "show": True, "boxes": [{"min": 12, "q1": 18, "med": 24, "q3": 33, "max": 40}],
              "alt": "a box plot with its five values labeled: minimum 12, first quartile 18, median 24, third quartile 33 and maximum 40"},
    "s2": {"kind": "dot", "lo": 1, "hi": 7, "w": 270, "xl": "Hours of practice", "sets": [{"counts": {"1": 4, "2": 3, "3": 2, "4": 1, "5": 1, "7": 2}}],
           "alt": "a dot plot of hours of practice for 13 band members: four dots at 1, three dots at 2, two dots at 3, one dot at 4, one dot at 5 and two dots at 7"},
    "s5": {"kind": "box", "lo": 10, "hi": 46, "tick": 2, "lab": 4, "w": 330, "xl": "Delivery time (minutes)",
           "boxes": [{"label": "Route A", "min": 14, "q1": 20, "med": 26, "q3": 30, "max": 44}, {"label": "Route B", "min": 18, "q1": 22, "med": 24, "q3": 34, "max": 38}],
           "alt": "two box plots on one number line. Route A: minimum 14, first quartile 20, median 26, third quartile 30, maximum 44. Route B: minimum 18, first quartile 22, median 24, third quartile 34, maximum 38"},
    "f_dot": {"kind": "dot", "lo": 5, "hi": 10, "w": 250, "xl": "Quiz score", "sets": [{"counts": {"5": 1, "6": 2, "7": 6, "8": 3, "9": 2, "10": 1}}],
              "alt": "a dot plot of quiz scores: one dot at 5, two dots at 6, six dots at 7, three dots at 8, two dots at 9 and one dot at 10"},
    "f_box": {"kind": "box", "lo": 0, "hi": 35, "tick": 1, "lab": 5, "w": 330, "boxes": [{"min": 5, "q1": 9, "med": 16, "q3": 21, "max": 32}],
              "alt": "a box plot on a number line from 0 to 35: minimum 5, first quartile 9, median 16, third quartile 21 and maximum 32"},
    "p2": {"kind": "dot", "lo": 0, "hi": 4, "w": 230, "xl": "Number of siblings", "sets": [{"counts": {"0": 3, "1": 4, "2": 3, "3": 1, "4": 1}}],
           "alt": "a dot plot of the number of siblings of 12 students: three dots at 0, four dots at 1, three dots at 2, one dot at 3 and one dot at 4"},
    "p5": {"kind": "box", "lo": 18, "hi": 52, "tick": 2, "lab": 4, "w": 330, "xl": "Points per game",
           "boxes": [{"label": "Team X", "min": 20, "q1": 26, "med": 32, "q3": 38, "max": 46}, {"label": "Team Y", "min": 24, "q1": 28, "med": 34, "q3": 36, "max": 50}],
           "alt": "two box plots on one number line. Team X: minimum 20, first quartile 26, median 32, third quartile 38, maximum 46. Team Y: minimum 24, first quartile 28, median 34, third quartile 36, maximum 50"},
    "p6": {"kind": "dot", "lo": 10, "hi": 14, "w": 230, "sets": [{"label": "Set A", "counts": {"10": 1, "11": 2, "12": 4, "13": 2, "14": 1}}, {"label": "Set B", "counts": {"10": 3, "11": 1, "12": 2, "13": 1, "14": 3}}],
           "alt": "dot plots of Set A and Set B, each on a number line from 10 to 14. Set A: one dot at 10, two dots at 11, four dots at 12, two dots at 13 and one dot at 14. Set B: three dots at 10, one dot at 11, two dots at 12, one dot at 13 and three dots at 14"},
    "p8": {"kind": "hist", "edges": [60, 65, 70, 75, 80, 85], "counts": [2, 5, 9, 6, 3], "ymax": 10, "ystep": 1, "ylab": 2, "w": 290, "h": 220, "xl": "Height (inches)", "yl": "Players",
           "alt": "a histogram of the heights of 25 players: 2 players from 60 to 65 inches, 5 from 65 to 70, 9 from 70 to 75, 6 from 75 to 80 and 3 from 80 to 85"},
    "c4": {"kind": "hist", "edges": [0, 10, 20, 30, 40, 50], "counts": [4, 7, 5, 3, 1], "ymax": 8, "ystep": 1, "ylab": 2, "w": 290, "h": 210, "xl": "Value", "yl": "Frequency",
           "alt": "a histogram of 20 values: 4 values from 0 to 10, 7 from 10 to 20, 5 from 20 to 30, 3 from 30 to 40 and 1 from 40 to 50"},
}
N_FIGS = len(FIG_DATA)

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>describe a data set with a center and a spread, and know which values each measure uses.</strong> '
              r'The mean and the standard deviation use every value. The median and the quartiles use positions in the sorted list. The range uses only the two ends. '
              r'That is why one unusual value can move some measures a long way and leave others where they were.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter decimals such as 7.4 or fractions such as 37/5; both are accepted. '
                'Sections A to E use the starred rules, and section F covers the unstarred one. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Eleven SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Five include a dot plot, a table, a histogram or a box plot. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: are you finding a center, comparing spreads, or deciding how a change affects a measure? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it. '
              r'Use Desmos when it helps, such as finding the mean or the median of a list. '
              r'For a missing value, or for a comparison of two displays, working by hand is usually quicker.')
TAB5_INTRO = (r'These five questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (an unknown value in a table, a table with an open-ended column, the greatest possible value, '
              r'new values added to a histogram, a change of units). '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules.')
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a statistics question shows up. Make it an if-then. '
                   r'(Shape: “When one value in a data set changes, I ask ______ before I decide which measures move.”)')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'

# statSVG draws the three statistics displays from FIG_DATA. Figure text is plain SVG, not MathJax.
#   dot:  lo, hi, sets [{label, counts {value: number of dots}}], xl
#   hist: edges, counts, ymax, ystep (grid lines), ylab (which grid lines get a number), xl, yl
#   box:  lo, hi, tick, lab (which ticks get a number), boxes [{label, min, q1, med, q3, max}], show (print the five values), xl
STAT_JS = r'''function statSVG(o) {
    var w = o.w || 300, body = '', h, i, v, y;
    var lo = o.kind === 'hist' ? o.edges[0] : o.lo, hi = o.kind === 'hist' ? o.edges[o.edges.length - 1] : o.hi;
    var named = (o.boxes || []).some(function(b) { return b.label; });
    var padL = o.kind === 'hist' ? 44 : (named ? 66 : 20), padR = 20;
    function X(val) { return Math.round((padL + (val - lo) / (hi - lo) * (w - padL - padR)) * 10) / 10; }
    function num(val) { return val < 0 ? '−' + (-val) : String(val); }
    function sm(x, yy, t, anchor) { return '<text class="sm" text-anchor="' + (anchor || 'middle') + '" x="' + x + '" y="' + yy + '">' + t + '</text>'; }
    var mid = (padL + w - padR) / 2;
    if (o.kind === 'dot') {
        var gap = 13;
        y = 4;
        o.sets.forEach(function(st) {
            var mx = 0, key;
            for (key in st.counts) mx = Math.max(mx, st.counts[key]);
            if (st.label) { body += '<text class="ttl" x="' + (padL - 12) + '" y="' + (y + 11) + '">' + st.label + '</text>'; y += 16; }
            var base = y + mx * gap + 6;
            for (key in st.counts) for (i = 0; i < st.counts[key]; i++) body += '<circle class="pt" cx="' + X(+key) + '" cy="' + (base - 8 - i * gap) + '" r="4.6"/>';
            body += '<line class="ax" x1="' + (padL - 12) + '" y1="' + base + '" x2="' + (w - padR + 12) + '" y2="' + base + '"/>';
            for (v = lo; v <= hi; v++) body += '<line class="ax" x1="' + X(v) + '" y1="' + base + '" x2="' + X(v) + '" y2="' + (base + 4) + '"/>' + sm(X(v), base + 17, num(v));
            y = base + 24;
        });
        if (o.xl) { body += sm(mid, y + 9, o.xl); y += 16; }
        h = y + 2;
    } else if (o.kind === 'hist') {
        h = o.h || 200;
        var top = 10, bot = h - 40;
        var Y = function(c) { return Math.round((bot - c / o.ymax * (bot - top)) * 10) / 10; };
        for (i = 0; i <= o.ymax; i += o.ystep) {
            if (i > 0) body += '<line class="grid" x1="' + padL + '" y1="' + Y(i) + '" x2="' + (w - padR) + '" y2="' + Y(i) + '"/>';
            if (i % (o.ylab || o.ystep) === 0) body += sm(padL - 6, Y(i) + 4, i, 'end');
        }
        o.counts.forEach(function(c, k) {
            body += '<rect class="bar" x="' + X(o.edges[k]) + '" y="' + Y(c) + '" width="' + Math.round((X(o.edges[k + 1]) - X(o.edges[k])) * 10) / 10 + '" height="' + Math.round((bot - Y(c)) * 10) / 10 + '"/>';
        });
        body += '<line class="ax" x1="' + padL + '" y1="' + top + '" x2="' + padL + '" y2="' + bot + '"/><line class="ax" x1="' + padL + '" y1="' + bot + '" x2="' + (w - padR) + '" y2="' + bot + '"/>';
        o.edges.forEach(function(e) { body += '<line class="ax" x1="' + X(e) + '" y1="' + bot + '" x2="' + X(e) + '" y2="' + (bot + 4) + '"/>' + sm(X(e), bot + 17, num(e)); });
        if (o.xl) body += sm(mid, h - 5, o.xl);
        if (o.yl) body += '<text class="sm" text-anchor="middle" transform="rotate(-90 11 ' + ((top + bot) / 2) + ')" x="11" y="' + ((top + bot) / 2 + 4) + '">' + o.yl + '</text>';
    } else {
        y = 4;
        o.boxes.forEach(function(b) {
            var c = y + 16;
            if (o.show) { ['min', 'q1', 'med', 'q3', 'max'].forEach(function(k) { body += sm(X(b[k]), y + 10, num(b[k])); }); c = y + 30; }
            if (b.label) body += '<text class="ttl" x="2" y="' + (c + 4) + '">' + b.label + '</text>';
            body += '<line class="wh" x1="' + X(b.min) + '" y1="' + c + '" x2="' + X(b.q1) + '" y2="' + c + '"/><line class="wh" x1="' + X(b.q3) + '" y1="' + c + '" x2="' + X(b.max) + '" y2="' + c + '"/>';
            body += '<line class="wh" x1="' + X(b.min) + '" y1="' + (c - 6) + '" x2="' + X(b.min) + '" y2="' + (c + 6) + '"/><line class="wh" x1="' + X(b.max) + '" y1="' + (c - 6) + '" x2="' + X(b.max) + '" y2="' + (c + 6) + '"/>';
            body += '<rect class="box" x="' + X(b.q1) + '" y="' + (c - 12) + '" width="' + Math.round((X(b.q3) - X(b.q1)) * 10) / 10 + '" height="24"/>';
            body += '<line class="wh" x1="' + X(b.med) + '" y1="' + (c - 12) + '" x2="' + X(b.med) + '" y2="' + (c + 12) + '"/>';
            y = c + 20;
        });
        var base = y + 4;
        body += '<line class="ax" x1="' + (padL - 12) + '" y1="' + base + '" x2="' + (w - padR + 12) + '" y2="' + base + '"/>';
        for (v = lo; v <= hi; v += o.tick) {
            var major = v % o.lab === 0;
            body += '<line class="ax" x1="' + X(v) + '" y1="' + base + '" x2="' + X(v) + '" y2="' + (base + (major ? 6 : 3)) + '"/>';
            if (major) body += sm(X(v), base + 19, num(v));
        }
        y = base + 26;
        if (o.xl) { body += sm(mid, y + 9, o.xl); y += 16; }
        h = y + 2;
    }
    return '<svg class="fig" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" role="img" aria-label="' + o.alt + '">' + body + '</svg>';
}
function fig(name) { return FIGS[name] ? statSVG(FIGS[name]) : ''; }'''
FIGS_JS = 'var FIGS = ' + json.dumps(FIG_DATA, ensure_ascii=False) + ';\n' + STAT_JS

# figure classes on top of the shell's figure styles (also carried into the downloaded report)
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.14); stroke-width: 1; }",
    ".fig .bar { fill: #C4DAC8; stroke: #21442B; stroke-width: 1.3; }",
    ".fig .box { fill: rgba(221,162,94,0.30); stroke: #21442B; stroke-width: 1.6; }",
    ".fig .wh { stroke: #21442B; stroke-width: 1.6; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #4A4A4A; }",
    ".fig text.ttl { font-family: 'Inter', sans-serif; font-size: 11.5px; font-weight: 700; font-style: normal; fill: #21442B; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-end; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
.ref-ex .vtab { margin: 2px 0 8px; }
.drill-q .vtab { margin: 2px 0 8px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } .vtab { font-size: 15px; } .vtab th, .vtab td { padding: 4px 8px; } }
''' + DZ_BADGE_CSS
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}"
                  ".fig .pt{fill:#21442B}.fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES))



def _clean(o):
    """Content strings may arrive with backslash+quote from r-strings; drop the backslash."""
    if isinstance(o, str): return o.replace('\\"', '"')
    if isinstance(o, list): return [_clean(v) for v in o]
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    return o

def js_data(name, data):
    return 'var ' + name + ' = ' + json.dumps(_clean(nw_all(data)), ensure_ascii=False).replace('</', '<\\/') + ';\n'

def sub1(src, pattern, repl, flags=0, count=1):
    new, n = re.subn(pattern, (repl if callable(repl) else (lambda m: repl)), src, count=count, flags=flags)
    if n != count:
        sys.exit('pattern not found (%d of %d): %r' % (n, count, pattern[:80]))
    return new

def replace_once(src, old, new):
    if src.count(old) != 1:
        sys.exit('expected exactly one occurrence (%d): %r' % (src.count(old), old[:100]))
    return src.replace(old, new)

def replace_n(src, old, new, n):
    if src.count(old) != n:
        sys.exit('expected %d occurrences (%d): %r' % (n, src.count(old), old[:100]))
    return src.replace(old, new)


def build(out=OUT):
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Center, Spread and Data Displays</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Center, Spread and Data Displays</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; CENTER, SPREAD AND DATA DISPLAYS')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Center, Spread and Data Displays')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Statistics Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Statistics rules</h2>')

    # --- tab 1 body
    start = html.index('<div class="ref-page">') + len('<div class="ref-page">')
    end = html.index('</div>\n    </div>\n\n    <!-- ============ TAB 2')
    html = html[:start] + nw(RULES).rstrip('\n') + '\n' + html[end:]

    # --- tab 2 intro card
    html = replace_once(html,
        '<p>Everything on the rules tab runs on one idea: <strong>a line is a starting value plus a constant rate.</strong> The intercept is where you start, the slope is how fast you move, and every SAT question about lines is asking you to find one of those two numbers, or to compare them across two lines.</p>',
        '<p>' + nw(TAB2_INTRO) + '</p>')
    html = replace_once(html,
        "The walkthrough below takes the rules one at a time, each with a worked example, the trap it pairs with, and a quick check. The starred steps are the essentials. Reading a rule isn't knowing it; the check is the point.",
        "The walkthrough covers each rule with a worked example, a common mistake to watch for, and a short check for understanding. Start with the starred rules, and try each problem on paper before you reveal the solution.")

    # --- tab 3 toolbar
    html = replace_once(html,
        'Untimed. Fractions can be entered as 7/3 or 2.333; both count. Negative slopes need the minus sign.',
        TAB3_TOOLBAR)

    # --- tab 4 and tab 5 intro cards (whole paragraphs)
    html = sub1(html, r'(<div id="tab-gauntlet".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB4_INTRO) + m.group(3), flags=re.S)
    html = sub1(html, r'(<div id="tab-challenge".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB5_INTRO) + m.group(3), flags=re.S)

    # --- tab 6: takeaway prompt and the extra-reps card
    html = replace_once(html,
        'One sentence you will say to yourself the next time a line shows up. Make it an if-then. (Shape: “When a system question says no solution, I ______ before I touch the constants.”)',
        nw(TAKEAWAY_PROMPT))
    html = sub1(html,
        r'<p style="font-size:14px; margin-top:10px;">For skill-by-skill reps.*?</p>\s*<p style="font-size:14px; margin-top:10px;">For the calculator side.*?</p>',
        '<p style="font-size:14px; margin-top:10px;">Statistics continues with samples, studies and margin of error in <a href="' + STATS2_URL + '" ' + A_STYLE + '>Studies and Margin of Error &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For the mean and the median of a list in the calculator, see Move 8 of <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For a frequency table in the calculator, see Move 7 of <a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Data questions often use percents as well. For those, see <a href="' + PCT_URL + '" ' + A_STYLE + '>Percentages &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS, statSVG and fig() replace the shell's coordinate-graph figures
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-statistics1-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The last one covers an idea that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))

    # --- LCC voice pass: visible shell and results-kit copy (the last entry renames a column for the Desmos sheets only)
    html = voice.apply(html, voice.SHELL[:-1], 'shell')

    dash = chr(8212)                                  # the em dash, written this way so this file contains none
    if dash in html:
        i = html.index(dash)
        sys.exit('em dash found: ' + html[max(0, i - 80):i + 40])
    html = series_links.apply(html, os.path.basename(OUT)[:-len('.html')])          # anchors, badges, links between sheets and question tags
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', N_FIGS, 'figures')


# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS
# Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
# wrong choice a mistake tag (an id of the shared mistake list, mistakes.json), for the question bank, the skill tree and
# the diagnostic. The rules are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7); the format of
# this table, and the command that prints the sheet's tag file, are in sat_tags.py. The table is data only: the page this
# builder writes does not change with it. Tagged by Opus 5.5 (high effort) on 2026-12-26, after the sheet was built.
TAG_SOURCE = 'sat-math-center-spread-and-data-displays'
TAG_TITLE = 'SAT Math 11: Center, Spread and Data Displays'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q3 Q6 F6 F9 F10 F11 F12 F13 F16 F17 F22 F26 F27 F28 F29 X1',
}
_FAR = 'Its values sit closer to the mean than 1, 5, 5, 9 do.'
TAGS = {
    'Q1': 'mean-from-total',
    'Q2': 'mean-from-frequency-table',
    'Q3': 'mean-from-total',
    'Q4': 'standard-deviation-effect-of-change',
    'Q5': 'box-plot-read',
    'Q6': 'outlier-check',
    'F1': 'mean-compute',
    'F2': 'median-compute',
    'F3': 'median-compute',
    'F4': 'mode-compute',
    'F5': 'mean-from-total',
    'F6': 'mean-from-total',
    'F7': 'dot-plot-read',
    'F8': 'dot-plot-read',
    'F9': 'dot-plot-read',
    'F10': 'mean-from-frequency-table',
    'F11': 'median-from-frequency-table',
    'F12': ('histogram-read', {'A': ('data', 'Took the first interval without counting to the 11th value.'),
            'C': ('data', 'Took the middle of the axis, not the interval that holds the 11th value.'),
            'D': ('data', 'Took the last interval without counting to the 11th value.')}),
    'F13': ('outlier-effect-mean-median', {'B': ('concept.median-follows-outlier', 'Expected the median to move and the mean to stay.'),
            'C': ('concept.median-follows-outlier', 'Expected the median to move with the greatest value.'),
            'D': ('concept', 'The mean uses every value, so a larger greatest value raises it.')}),
    'F14': 'change-every-value-effect',
    'F15': 'change-every-value-effect',
    'F16': 'outlier-effect-mean-median',
    'F17': 'mean-from-total',
    'F18': 'range-compute',
    'F19': ('standard-deviation-compare', {'A': ('concept', 'All values equal: no spread, the smallest standard deviation.'),
            'B': ('concept', _FAR), 'D': ('concept', _FAR)}),
    'F20': 'standard-deviation-compare',
    'F21': 'change-every-value-effect',
    'F22': ('standard-deviation-effect-of-change', {'A': ('concept', 'Took larger values as more spread out. Adding 100 to each value slides the set.'),
            'B': ('concept', 'Expected the smaller values to spread more. Adding 100 to each value slides the set.'),
            'D': ('concept', 'Adding 100 to each value moves the mean by 100.')}),
    'F23': 'box-plot-read',
    'F24': 'box-plot-read',
    'F25': 'box-plot-read',
    'F26': ('box-plot-read', {'A': ('data.count-read-as-value', 'Used the value 21 as the percent.'),
            'C': ('data', 'Read 21 as the median. It is the third quartile.'),
            'D': ('data', 'About 75% of the values are below the third quartile, not above it.')}),
    'F27': 'quartiles-iqr',
    'F28': 'quartiles-iqr',
    'F29': 'outlier-check',
    'P1': 'mean-from-total',
    'P2': ('dot-plot-read', {'B': ('data', 'Averaged a pair of values that are not the two middle ones.'),
            'C': ('data', 'The middle of the number line, not of the data.'),
            'D': ('misread.other-quantity', 'The greatest value.')}),
    'P3': ('outlier-effect-mean-median', {'A': ('concept', 'The mean uses every value, so a change of 50 in one value moves it.'),
            'C': ('concept', 'The range uses the greatest value, so it grows by 50.'),
            'D': ('concept', 'Moving a value farther from the mean raises the standard deviation.')}),
    'P4': 'mean-from-frequency-table',
    'P5': ('box-plot-compare', {'B': ('data', 'Compared the boxes by position. Team X has the longer box, so the greater interquartile range.'),
            'C': ('data', 'The medians are not equal.'),
            'D': ('data', 'Team Y has the greater median, and the ranges are equal.')}),
    'P6': ('standard-deviation-compare', {'B': ('concept', 'Set A has more values near the mean, so the smaller standard deviation.'),
            'C': ('concept', 'The means are equal.'),
            'D': ('concept.spread-judged-by-range', 'Equal ranges, but Set A has more values near the mean.')}),
    'P7': 'mean-from-total',
    'P8': ('histogram-read', {'A': ('data', 'Not in the interval that holds the 13th value.'),
            'C': ('data', 'Not in the interval that holds the 13th value.'),
            'D': ('data', 'Not in the interval that holds the 13th value.')}),
    'P9': 'mean-from-total',
    'P10': ('outlier-effect-mean-median', {'B': ('concept', 'Expected the median to stay. Adding a value moves the middle position.'),
            'C': ('misread', 'Swapped the changes of the mean and the median.'),
            'D': ('concept.median-follows-outlier', 'Expected the median to rise as much as the mean.')}),
    'P11': 'outlier-check',
    'C1': 'mean-from-frequency-table',
    'C2': ('median-from-frequency-table', {'A': ('concept', 'Treated "4 or more" as 4, so the mean looked possible; the median can be found.'),
            'C': ('concept', 'Treated "4 or more" as 4, so the mean looked possible.'),
            'D': ('concept', 'Treated "4 or more" as 4, so the range looked possible.')}),
    'C3': 'mean-from-total',
    'C4': ('histogram-read', {'A': ('concept', 'Kept the interval of the old median. The new values are all above it, so the middle moves right.'),
            'C': ('data', 'Counted past the middle position of the 26 values.'),
            'D': ('data', 'Took the interval of the new values.')}),
    'C5': 'standard-deviation-effect-of-change',
    'X1': ('mean-from-total', {'A': ('unclassified', 'No one slip clearly gives 32.'),
            'C': ('setup', 'Averaged 30 and 50 as if the old mean were one value.'),
            'D': ('setup.other-total', 'Divided the new total by 4, the old count.')}),
    'X2': ('box-plot-read', {'A': ('misread.other-quantity', 'Q1 minus the minimum.'),
            'C': ('misread.other-quantity', 'The median.'),
            'D': ('misread.other-quantity', 'The range, 41 - 8.')}),
    'X3': ('standard-deviation-compare', {'A': ('concept', 'Its values sit farther from 9.'),
            'C': ('concept', 'Its values sit the farthest from 9: the greatest standard deviation.'),
            'D': ('concept', 'Its values sit farther from 9 than 8, 9, 10 do.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
