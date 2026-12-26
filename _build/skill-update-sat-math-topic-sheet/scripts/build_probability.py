#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-15-Probability-and-Two-Way-Tables.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet covers probability as part over whole, reading a two-way table, conditional
probability ("given that" chooses the total), the addition rule for "or", and three unstarred ideas:
building a table from fractions, two picks (with and without replacement) and probability from area.
All questions use original numbers.

Source: Tips 44, 52, 53, 59 and 60 of the prep book Torin assigns (question types only, new numbers).
Torin's asks (2026-12-22): two-way tables and "given that" are the centre of the sheet, the addition rule
P(A or B) = P(A) + P(B) - P(A and B) is taught with a table and a Venn picture, and the sheet stays lean.

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report). New here:
tw() prints a two-way table and computes its totals, prob() lists the typed forms of a probability, the
figures are plain SVG drawn from FIG_SPECS, a Skill Practice section can show one table for all its items
(`pre`), and rules carry the Desmos badge from sat-math/shared/desmos_badge.py.
Answer key: verify_probability.py (same folder) recomputes every answer."""
import json, os, re, sys
from fractions import Fraction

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
OUT = ROOT + '/test-prep/sat/SAT-Math-15-Probability-and-Two-Way-Tables.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
RATIO_URL = SITE + 'test-prep/sat/SAT-Math-5-Ratios-Rates-Proportions.html'
PCT_URL = SITE + 'test-prep/sat/SAT-Math-6-Percentages.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Radical and Rational Equations'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# ---------------------------------------------------------------- the Desmos badge (sat-math/shared/desmos_badge.py)
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'),
    2: ('SAT Desmos 2: Next Steps', SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')


def dbadge(sheet, move, move_name):
    """The badge for one move: dbadge(1, 7, 'Shade the inequalities')."""
    title, url = DESMOS_SHEETS[sheet]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''

# A sample badge (not a link) plus one sentence, for the legend at the top of the Rules tab.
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

# ---------------------------------------------------------------- two-way tables and typed probabilities
def _cell(v, kind):
    if isinstance(v, str):
        return v
    if kind == 'dec':
        return '%.2f' % v
    if kind == 'pct':
        return '%d%%' % v
    return '{:,}'.format(v)


def tw(corner, cols, rows, kind='count', totals=True, hl_rows=(), hl_cols=(), hot=()):
    """A two-way table the way the SAT prints one. rows = [(name, [values])]. With totals=True the Total column
    and Total row are computed here, so a table cannot disagree with itself. hl_rows / hl_cols shade a group
    (the denominator of a "given" question) and hot marks single cells as (row, col)."""
    body = [list(r[1]) for r in rows]
    names = [r[0] for r in rows]
    cols = list(cols)
    if totals:
        s = (lambda xs: round(sum(xs), 2)) if kind == 'dec' else sum
        body = [r + [s(r)] for r in body]
        body.append([s(c) for c in zip(*body)])
        names.append('Total')
        cols.append('Total')
    out = "<table class='vtab tw'><tr><th class='rh'>" + corner + "</th>" + ''.join('<th>' + c + '</th>' for c in cols) + '</tr>'
    for i, r in enumerate(body):
        out += "<tr><th class='rh'>" + names[i] + '</th>'
        for j, v in enumerate(r):
            cls = 'hot' if (i, j) in hot else ('grp' if (i in hl_rows or j in hl_cols) else '')
            out += ('<td' + (" class='" + cls + "'" if cls else '') + '>' + _cell(v, kind) + '</td>')
        out += '</tr>'
    return out + '</table>'


def prob(n, d):
    """The ways to type the probability n/d: the fraction in lowest terms and the decimal. A decimal that does
    not end is listed to four places and to three, the way a student-produced response is entered."""
    f = Fraction(n, d)
    out = ['%d/%d' % (f.numerator, f.denominator)] if f.denominator != 1 else [str(f.numerator)]
    if (f * 10000).denominator == 1:
        dec = ('%.4f' % float(f)).rstrip('0').rstrip('.')
        if dec not in out:
            out.append(dec)
    else:
        out += ['%.4f' % float(f), '%.3f' % float(f)]
    return out


# The tables used on the Rules tab. Each later question builds its own table where it is asked.
ELECT_COLS = ['Art', 'Music', 'Theater']
ELECT_ROWS = [('Juniors', [42, 63, 35]), ('Seniors', [28, 57, 25])]
PLANT_COLS = ['Flowered', 'Did not flower']
PLANT_ROWS = [('Sun', [0.36, 0.24]), ('Shade', [0.12, 0.28])]
LANG_COLS = ['Spanish', 'French']
LANG_ROWS = [('Sophomores', [18, 10]), ('Juniors', [7, 5])]

# ---------------------------------------------------------------- TAB 1: RULES
RATIO_LINK = '<a href="' + RATIO_URL + '" ' + A_STYLE + '>Ratios, Rates and Proportions</a>'
B_TYPE = dbadge(1, 1, 'Type it the way the test prints it')

RULES = ''.join([
    r'''
<p class="ref-intro">A probability is a fraction: the part you want, over the whole group you are choosing from. On the SAT, the numbers usually come from a two-way table, and the main decision is which total goes in the denominator. This sheet starts with the fraction, spends most of its time on two-way tables, and ends with three ideas that come up less often.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Probability is part over whole', True,
         lead(r'When each outcome is equally likely, the probability of an event is the number of outcomes you want, divided by the number of outcomes that are possible. Count the whole group first. Then count the part.') +
         fbox(frow('the fraction', r'$P = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}$'),
              frow('the range', r'a probability is between $0$ and $1$. A value of $0$ means the event cannot happen, and $1$ means it is certain'),
              frow('three forms', r'$\dfrac{7}{8} = 0.875$, which is $87.5\%$. A fraction, a decimal and a percent can name the same probability'),
              frow('the complement', r'$P(\text{not } A) = 1 - P(A)$'),
              frow('selected at random', r'this phrase tells you that each member of the group is equally likely to be chosen')) +
         ex('A', r'A playlist has $32$ songs: $12$ pop, $14$ rock and $6$ jazz. One song plays at random. $P(\text{rock}) = \dfrac{14}{32}$, which is $\dfrac{7}{16}$.') +
         ex('B', r'For the same playlist, $P(\text{not jazz}) = 1 - \dfrac{6}{32}$, which is $\dfrac{26}{32}$. In lowest terms that is $\dfrac{13}{16}$. You get the same result by counting: $12 + 14 = 26$ songs are not jazz.') +
         ex('C', r'One integer from $1$ to $30$ is chosen at random. The multiples of $4$ are $4$, $8$, $12$, $16$, $20$, $24$ and $28$. That is $7$ outcomes, so the probability is $\dfrac{7}{30}$.') +
         note(r'Answer choices often leave a probability unreduced, such as $\dfrac{14}{32}$, so that you can see which counts were used. Compare the numerator and the denominator with the counts in the question before you reduce.')),
    rule(2, 'Read a two-way table', True,
         lead(r'A two-way table sorts one group in two ways at the same time. Each inside cell counts the members that fit its row and its column. The Total column and the Total row count one category each, and the corner cell counts the whole group. Before you compute, say in words what each number you plan to use counts.') +
         tw('', ELECT_COLS, ELECT_ROWS) + '\n' +
         '<p class="tw-cap">The elective chosen by each of the $250$ juniors and seniors at a school.</p>\n' +
         fbox(frow('an inside cell', r'$63$ students are juniors and take Music. A cell answers a question with “and” in it'),
              frow('a row total', r'$140$ students are juniors, whatever their elective'),
              frow('a column total', r'$120$ students take Music, whatever their grade'),
              frow('the grand total', r'$250$ students in all. Each row adds across, and each column adds down'),
              frow('probability from the table', r'the part is a cell or a total. The whole is $250$ when the question chooses from all the students')) +
         ex('A', r'One of the $250$ students is selected at random. $P(\text{junior}) = \dfrac{140}{250}$, which is $0.56$. The part is a row total.') +
         ex('B', r'$P(\text{senior and Music}) = \dfrac{57}{250}$. The part is one inside cell. There is nothing to multiply, because the cell already counts the students who fit both descriptions.') +
         ex('C', r'How many students do not take Art? Subtract from the grand total: $250 - 70 = 180$. You can also add the other two column totals: $120 + 60 = 180$.') +
         note(r'A missing cell can be found by subtraction. If the Juniors row showed $42$, a blank and $35$ with a total of $140$, the blank would be $140 - 42 - 35 = 63$.')),
    rule(3, '“Given that” chooses the total', True,
         lead(r'Many table questions choose from part of the group and not from all of it. The words tell you which part: “given that the student is a junior,” “of the students who take Music,” “if a senior is selected at random.” That part becomes the whole. Its total is the denominator, and the numerator is the cell inside it.') +
         '<div class="tw-row"><div>' + tw('', ELECT_COLS, ELECT_ROWS, hl_rows=(0,), hot=((0, 1),)) + r'<p class="tw-cap">Given a junior: use the Juniors row. $\dfrac{63}{140}$</p></div><div>' +
         tw('', ELECT_COLS, ELECT_ROWS, hl_cols=(1,), hot=((0, 1),)) + r'<p class="tw-cap">Given Music: use the Music column. $\dfrac{63}{120}$</p></div></div>' + '\n' +
         fbox(frow('conditional probability', r'$P(B \text{ given } A)$ $= \dfrac{\text{number in both}}{\text{number in } A}$'),
              frow('words that name the group', r'“given that” &nbsp;·&nbsp; “of the” &nbsp;·&nbsp; “among the” &nbsp;·&nbsp; “if a junior is selected”'),
              frow('the order matters', r'$P(\text{Music given junior})$ and $P(\text{junior given Music})$ share a numerator, but their denominators are different totals'),
              frow('percent and decimal tables', r'the method is the same: divide the cell by the total of the given group')) +
         ex('A', r'A junior is selected at random. $P(\text{Music}) = \dfrac{63}{140}$, which is $0.45$. The group is the $140$ juniors.') +
         ex('B', r'A student who takes Music is selected at random. $P(\text{junior}) = \dfrac{63}{120}$, which is $0.525$. The group is the $120$ Music students.') +
         ex('C', r'Of the seniors, what fraction take Theater? $\dfrac{25}{110}$, which is $\dfrac{5}{22}$. The words “of the seniors” name the group.') +
         tw('', PLANT_COLS, PLANT_ROWS, kind='dec') + '\n' +
         '<p class="tw-cap">Each cell is the fraction of all the plants in a study, so the corner is $1.00$.</p>\n' +
         ex('D', r'In the plant table, the probability that a plant flowered, given that it grew in sun, is $\dfrac{0.36}{0.60}$, which is $0.6$. The probability that a plant grew in sun, given that it flowered, is $\dfrac{0.36}{0.48}$, which is $0.75$.') +
         note(r'A fraction such as $\dfrac{63}{140}$ can be typed into Desmos as it is printed, and Desmos shows its decimal value. That helps when the choices are decimals or percents. Choosing the right total is still your decision.'),
         badges=B_TYPE),
    rule(4, '“Or”: add, then subtract the overlap', True,
         lead(r'“$A$ or $B$” includes each member that is in $A$, in $B$, or in both. If you add the two totals, the members in both are counted twice. Subtract the overlap once to correct the count. This is the addition rule.') +
         fbox(frow('the addition rule', r'$P(A \text{ or } B)$ $= P(A) + P(B)$ $- P(A \text{ and } B)$'),
              frow('with counts', r'number in $A$ or $B$ $=$ number in $A$ $+$ number in $B$ $-$ number in both'),
              frow('no overlap', r'if $A$ and $B$ cannot both happen, then $P(A \text{ and } B) = 0$ and the two probabilities add'),
              frow('at least one, and neither', r'“at least one of $A$ and $B$” means $A$ or $B$. Neither is the complement: $1 - P(A \text{ or } B)$')) +
         '<div class="tw-row"><div>' + tw('', ELECT_COLS, ELECT_ROWS, hl_rows=(0,), hl_cols=(1,), hot=((0, 1),)) + '<p class="tw-cap">The Juniors row and the Music column share one cell.</p></div>' + figslot('r_venn').strip() + '</div>\n' +
         ex('A', r'One of the $250$ students is selected at random. The Juniors row has $140$ students and the Music column has $120$. The cell with $63$ is in both, so the count is $140 + 120 - 63 = 197$. $P(\text{junior or Music}) = \dfrac{197}{250}$, which is $0.788$.') +
         ex('B', r'The diagram shows the same count in three pieces: $77$ juniors who do not take Music, $63$ juniors who take Music, and $57$ Music students who are not juniors. $77 + 63 + 57 = 197$.') +
         ex('C', r'The remaining students are neither juniors nor Music students: $250 - 197 = 53$. In the table they are the seniors in Art and Theater: $28 + 25 = 53$.') +
         ex('D', r'With probabilities: if $P(A) = 0.4$, $P(B) = 0.5$ and $P(A \text{ and } B) = 0.2$, then $P(A \text{ or } B) = 0.4 + 0.5 - 0.2$, which is $0.7$.') +
         note(r'On a two-way table, you can also add the cells directly. Count each cell in the row or the column once.')),
    rule(5, 'Build your own table', False,
         lead(r'Some questions describe a group that is sorted in two ways but give only fractions or ratios. Draw the table yourself. If the question gives no total, choose a convenient one: a number that each denominator divides evenly. Then fill in the cells one fact at a time.') +
         fbox(frow('the setup', r'one way of sorting goes on the rows, the other on the columns, with a Total row and a Total column'),
              frow('a convenient total', r'choose a number that works with each fraction. Fractions of the whole group with denominators $8$ and $10$ suggest $40$'),
              frow('a fraction of a part', r'“$\dfrac{1}{3}$ of the French students” means $\dfrac{1}{3}$ of the French total, not of the whole group'),
              frow('fill by subtraction', r'each row and each column has to add to its total')) +
         ex('A', r'In a group of sophomores and juniors, $\dfrac{5}{8}$ of the students take Spanish and the rest take French. $\dfrac{7}{10}$ of the students are sophomores. $\dfrac{1}{3}$ of the French students are juniors. What fraction of the sophomores take Spanish?') +
         tw('', LANG_COLS, LANG_ROWS) + '\n' +
         ex('B', r'Use a total of $40$. Spanish: $25$. French: $15$. Sophomores: $28$. Juniors: $12$. Juniors in French: $15 \div 3 = 5$. The rest follow by subtraction: $15 - 5 = 10$, then $28 - 10 = 18$, then $25 - 18 = 7$. The answer is $\dfrac{18}{28}$, which is $\dfrac{9}{14}$.') +
         note(r'The answer does not depend on the total you choose. A total of $80$ would double each cell, and $\dfrac{36}{56}$ is also $\dfrac{9}{14}$. For more practice with fractions of a group, see ' + RATIO_LINK + '.')),
    rule(6, 'Two picks: multiply', False,
         lead(r'When a question asks for one event and then another, multiply the probabilities. For the second pick, first ask whether the first pick changed the group. If the first item is put back, the group is the same. If it is not put back, one item is gone, and both counts for the second fraction may change.') +
         fbox(frow('independent events', r'$P(A \text{ and } B) = P(A) \cdot P(B)$ when one event does not affect the other'),
              frow('with replacement', r'the first item goes back, so the second fraction uses the same counts'),
              frow('without replacement', r'the group is one smaller for the second pick. If the first pick was one you wanted, that count is one smaller as well'),
              frow('either order', r'“one of each” can happen in two orders. Find the probability of each order and add them')) +
         ex('A', r'A fair coin is flipped and a number cube is rolled. The probability of heads and a number greater than $4$ is $\dfrac{1}{2} \cdot \dfrac{2}{6}$, which is $\dfrac{1}{6}$.') +
         ex('B', r'A bag holds $4$ green tiles and $8$ purple tiles. A tile is drawn, put back, and a second tile is drawn. $P(\text{both green}) = \dfrac{4}{12} \cdot \dfrac{4}{12}$, which is $\dfrac{1}{9}$.') +
         ex('C', r'Same bag, but the first tile is not put back. $P(\text{both green}) = \dfrac{4}{12} \cdot \dfrac{3}{11}$, which is $\dfrac{1}{11}$. After one green tile is drawn, $3$ of the remaining $11$ tiles are green.') +
         ex('D', r'Same bag, without replacement: one tile of each color. Green then purple is $\dfrac{4}{12} \cdot \dfrac{8}{11}$, which is $\dfrac{8}{33}$. Purple then green is $\dfrac{8}{12} \cdot \dfrac{4}{11}$, which is also $\dfrac{8}{33}$. The sum is $\dfrac{16}{33}$.') +
         note(r'Desmos can multiply the fractions for you: type the product as it is written. You still decide what the second fraction is.'),
         badges=B_TYPE),
    rule(7, 'Probability from area', False,
         lead(r'When a point is chosen at random inside a figure, the outcomes are areas and not counts. The probability is the area of the region you want, divided by the area of the whole figure.') +
         '<div class="fig-row">' + figslot('r_rect').strip() + figslot('r_rings').strip() + '</div>\n' +
         fbox(frow('the fraction', r'$P = \dfrac{\text{area you want}}{\text{whole area}}$'),
              frow('areas you need', r'rectangle: length times width &nbsp;·&nbsp; circle: $\pi r^2$'),
              frow('circles', r'in a ratio of two circle areas, $\pi$ cancels, so compare the squares of the radii'),
              frow('outside a region', r'use the complement: $1 - P(\text{inside})$')) +
         ex('A', r'A rectangle is $12$ by $8$, and a square with side $4$ lies inside it. The areas are $96$ and $16$. A point chosen at random in the rectangle is in the square with probability $\dfrac{16}{96}$, which is $\dfrac{1}{6}$.') +
         ex('B', r'A circle with radius $3$ lies inside a circle with radius $6$. The areas are $9\pi$ and $36\pi$, so the probability that a random point of the large circle is in the small one is $\dfrac{9\pi}{36\pi}$, which is $\dfrac{1}{4}$.') +
         note(r'Half the radius gives one fourth of the area, not one half. Compare areas, not lengths.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'dividing by the grand total when the question names a group', r'“If a junior is selected at random” chooses from the $140$ juniors, not from all $250$ students. $P(\text{Music})$ for a junior is $\dfrac{63}{140}$, not $\dfrac{63}{250}$. Underline the words that name the group.'),
    mistake(2, 'reversing the condition', r'“Of the juniors, what fraction take Music?” is $\dfrac{63}{140}$. “Of the Music students, what fraction are juniors?” is $\dfrac{63}{120}$. The cell is the same, and the total changes. Reread which group comes after “of the” or “given that.”'),
    mistake(3, 'counting the overlap twice', r'Juniors or Music students: $140 + 120 = 260$ is more than the $250$ students in the school, so something was counted twice. Subtract the $63$ students who are in both: $197$.'),
    mistake(4, 'multiplying when the cell already answers the question', r'$P(\text{senior and Music})$ is the cell over the grand total, $\dfrac{57}{250}$. Multiplying $\dfrac{110}{250}$ by $\dfrac{120}{250}$ gives a different number, because grade and elective are not independent in this table.'),
    mistake(5, 'keeping the same counts for a second pick', r'Without replacement, the group is one smaller for the second pick. For two green tiles from $4$ green and $8$ purple, the second fraction is $\dfrac{3}{11}$, not $\dfrac{4}{12}$.'),
    mistake(6, 'comparing lengths when the question is about area', r'A circle with radius $3$ inside a circle with radius $6$ covers $\dfrac{9}{36}$ of the area, which is $\dfrac{1}{4}$. The ratio of the radii, $\dfrac{1}{2}$, is not the probability.'),
    mistake(7, 'answering a different question from the one asked', r'A question may ask for a count, a fraction of a group, or the probability of “not.” After you compute, reread the last sentence of the question and check that your answer matches it.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
VET = tw('', ['Checkup', 'Vaccine'], [('Dogs', [38, 52]), ('Cats', [27, 43])])
LIBR = tw('', ['Print', 'E-book'], [('Adults', [96, 84]), ('Teens', [44, 76])])
STEPS = [
 {"ess": True, "name": "Rule 1: Probability is part over whole",
  "rule": r"$P = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}$ &nbsp;·&nbsp; $P(\text{not } A) = 1 - P(A)$",
  "say": r"Find the whole first: how many items could be chosen? Then count the part the question asks about. When the question says “not,” you can count the rest directly or subtract from $1$.",
  "prob": r"A box holds $45$ tickets: $18$ for a concert, $15$ for a play and $12$ for a game. One ticket is drawn at random. What is the probability that the ticket is not for a play?",
  "sol": r"<strong>Given:</strong> $45$ tickets in all, and $15$ of them are for a play.<br><strong>Step 1: the part.</strong> The tickets that are not for a play: $45 - 15 = 30$.<br><strong>Step 2: the fraction.</strong> $\dfrac{30}{45}$, which is $\dfrac{2}{3}$.<br><strong>Check:</strong> $1 - \dfrac{15}{45} = \dfrac{30}{45}$. ✓",
  "trap": r"Answering $\dfrac{15}{45}$. That is the probability that the ticket is for a play. The question asks for the complement.",
  "micro": {"q": r"A bin holds $24$ markers, and $9$ of them are green. One marker is chosen at random. $P(\text{not green}) =$", "accept": prob(15, 24),
            "exp": r"$24 - 9 = 15$ markers are not green, and $\dfrac{15}{24}$ is $\dfrac{5}{8}$."}},
 {"ess": True, "name": "Rule 2: Read a two-way table",
  "rule": r"inside cell: both descriptions &nbsp;·&nbsp; row or column total: one description &nbsp;·&nbsp; corner: the whole group",
  "say": r"Read the question before the table. Decide which description the part needs, and whether the whole is the grand total. Then find those two numbers in the table.",
  "prob": r"The table shows the visits to a veterinary clinic in one week, by animal and by reason." + VET + r"If one of these visits is selected at random, what is the probability that it was for a vaccine?",
  "sol": r"<strong>Given:</strong> a two-way table of $160$ visits.<br><strong>Step 1: the whole.</strong> The question chooses from all the visits, so the denominator is the grand total, $160$.<br><strong>Step 2: the part.</strong> “For a vaccine” is one description, so use the Vaccine column total: $52 + 43 = 95$.<br><strong>Step 3: the fraction.</strong> $\dfrac{95}{160}$, which is $\dfrac{19}{32}$.",
  "trap": r"Using a single cell, such as $\dfrac{52}{160}$. That is the probability of a dog visit for a vaccine. The question does not mention the animal, so both rows count.",
  "micro": {"q": r"In a two-way table, the Dogs row reads $38$, $52$ and then its total. The row total is", "accept": ["90"],
            "exp": r"A row total is the sum of the cells in its row: $38 + 52 = 90$."}},
 {"ess": True, "name": "Rule 3: “Given that” chooses the total",
  "rule": r"$P(B \text{ given } A) = \dfrac{\text{number in both}}{\text{number in } A}$ &nbsp;·&nbsp; the given group is the denominator",
  "say": r"Find the words that name the group being chosen from. Cover the rest of the table and keep that one row or column. Its total is the denominator.",
  "prob": r"A library asked $300$ members which format they prefer. The results are in the table." + LIBR + r"If a teen member is selected at random, what is the probability that the member prefers e-books?",
  "sol": r"<strong>Given:</strong> the member is a teen, so the group is the Teens row.<br><strong>Step 1: the total.</strong> The Teens row has $44 + 76 = 120$ members.<br><strong>Step 2: the cell.</strong> $76$ teens prefer e-books.<br><strong>Step 3: the fraction.</strong> $\dfrac{76}{120}$, which is $\dfrac{19}{30}$.",
  "trap": r"Dividing by $300$ or by $160$. $\dfrac{76}{300}$ chooses from all the members, and $\dfrac{76}{160}$ chooses from the members who prefer e-books. The question chooses from the teens.",
  "micro": {"q": r"Of the $50$ seniors in a club, $20$ walk to school. Of the $80$ juniors, $28$ walk. A senior is chosen at random. $P(\text{walks}) =$", "accept": prob(20, 50),
            "exp": r"The group is the $50$ seniors, and $20$ of them walk: $\dfrac{20}{50}$, which is $\dfrac{2}{5}$. The juniors are not part of this question."}},
 {"ess": True, "name": "Rule 4: “Or”: add, then subtract the overlap",
  "rule": r"$P(A \text{ or } B)$ $= P(A) + P(B)$ $- P(A \text{ and } B)$",
  "say": r"Add the two groups, then ask whether anyone was counted twice. The members in both groups were, so subtract that count once.",
  "prob": r"Of the $90$ campers at a summer camp, $48$ signed up for canoeing, $37$ signed up for archery, and $16$ signed up for both. If a camper is selected at random, what is the probability that the camper signed up for canoeing or archery?",
  "sol": r"<strong>Given:</strong> $48$ in canoeing, $37$ in archery, $16$ in both, and $90$ campers in all.<br><strong>Step 1: add.</strong> $48 + 37 = 85$.<br><strong>Step 2: subtract the overlap.</strong> $85 - 16 = 69$ campers signed up for at least one of the two.<br><strong>Step 3: the fraction.</strong> $\dfrac{69}{90}$, which is $\dfrac{23}{30}$.",
  "trap": r"Stopping at $\dfrac{85}{90}$. The $16$ campers who signed up for both are inside the $48$ and inside the $37$, so they were counted twice.",
  "micro": {"q": r"$P(A) = 0.5$, $P(B) = 0.3$ and $P(A \text{ and } B) = 0.1$. Then $P(A \text{ or } B) =$", "accept": prob(7, 10),
            "exp": r"$0.5 + 0.3 - 0.1$ is $0.7$."}},
 {"ess": False, "name": "Rule 5: Build your own table",
  "rule": r"two ways of sorting &nbsp;·&nbsp; choose a convenient total &nbsp;·&nbsp; fill the cells one fact at a time",
  "say": r"Draw a table with a Total row and a Total column. Choose a total that the denominators divide evenly, write in each fact, and find the remaining cells by subtraction.",
  "prob": r"At a bookstore event, $\dfrac{3}{4}$ of the people are adults and the rest are children. $\dfrac{2}{5}$ of the children bought a book, and $\dfrac{3}{10}$ of all the people at the event bought a book. What fraction of the adults bought a book?",
  "sol": r"<strong>Given:</strong> two ways of sorting (adult or child, bought or did not buy) and three fractions.<br><strong>Step 1: a convenient total.</strong> Use $20$ people. Then there are $15$ adults and $5$ children.<br><strong>Step 2: the facts.</strong> Children who bought a book: $\dfrac{2}{5}$ of $5$ is $2$. All the people who bought a book: $\dfrac{3}{10}$ of $20$ is $6$.<br><strong>Step 3: subtract.</strong> Adults who bought a book: $6 - 2 = 4$.<br><strong>Step 4: the fraction.</strong> The group is the $15$ adults, so the answer is $\dfrac{4}{15}$.",
  "trap": r"Answering $\dfrac{4}{20}$, which is $\dfrac{1}{5}$. That is the fraction of all the people who are adults with a book. “Of the adults” makes $15$ the denominator.",
  "micro": {"q": r"A club has $30$ people, and $\dfrac{3}{5}$ of them are members. Of the members, $\dfrac{1}{6}$ are new. The number of new members is", "accept": ["3"],
            "exp": r"$\dfrac{3}{5}$ of $30$ is $18$ members, and $\dfrac{1}{6}$ of $18$ is $3$."}},
 {"ess": False, "name": "Rule 6: Two picks: multiply",
  "rule": r"multiply the two probabilities &nbsp;·&nbsp; without replacement, the second fraction uses the counts that are left",
  "say": r"Write the fraction for the first pick. Then picture the group after that pick and write the second fraction from what is left. Multiply.",
  "prob": r"A deck has $15$ cards: $6$ are marked with a star and $9$ are marked with a circle. Two cards are drawn at random, and the first card is not put back. What is the probability that both cards are marked with a star?",
  "sol": r"<strong>Given:</strong> $6$ star cards among $15$, drawn without replacement.<br><strong>Step 1: the first card.</strong> $\dfrac{6}{15}$.<br><strong>Step 2: the second card.</strong> One star card is gone, so $5$ of the remaining $14$ cards have a star: $\dfrac{5}{14}$.<br><strong>Step 3: multiply.</strong> $\dfrac{6}{15} \cdot \dfrac{5}{14} = \dfrac{30}{210}$, which is $\dfrac{1}{7}$.",
  "trap": r"Using $\dfrac{6}{15}$ for both cards. That product is $\dfrac{4}{25}$, the answer when the first card is put back.",
  "micro": {"q": r"A fair coin is flipped $3$ times. $P(\text{heads each time}) =$", "accept": prob(1, 8),
            "exp": r"The flips do not affect each other: $\dfrac{1}{2} \cdot \dfrac{1}{2} \cdot \dfrac{1}{2}$ is $\dfrac{1}{8}$."}},
 {"ess": False, "name": "Rule 7: Probability from area", "fig": "s7",
  "rule": r"$P = \dfrac{\text{area of the region you want}}{\text{area of the whole figure}}$",
  "say": r"Write the area of the whole figure and the area of the region the question asks about. With circles, keep $\pi$ as a symbol. It cancels in the fraction.",
  "prob": r"The circular target above has a radius of $10$ inches. The unshaded circle at its center has a radius of $4$ inches. A point on the target is chosen at random. What is the probability that the point is in the shaded ring?",
  "sol": r"<strong>Given:</strong> an outer radius of $10$ and an inner radius of $4$.<br><strong>Step 1: the whole.</strong> The area of the target is $100\pi$.<br><strong>Step 2: the part.</strong> The inner circle has area $16\pi$, so the ring has area $100\pi - 16\pi = 84\pi$.<br><strong>Step 3: the fraction.</strong> $\dfrac{84\pi}{100\pi}$, which is $\dfrac{21}{25}$.",
  "trap": r"Comparing the radii: $1 - \dfrac{4}{10}$ is $\dfrac{3}{5}$. The probability depends on area, and area uses the square of the radius.",
  "micro": {"q": r"A square with side $2$ lies inside a square with side $6$. A point in the large square is chosen at random. $P(\text{in the small square}) =$", "accept": prob(4, 36),
            "exp": r"The areas are $4$ and $36$, and $\dfrac{4}{36}$ is $\dfrac{1}{9}$."}},
]
LAST_STARRED_STEP_INDEX = 3  # 0-based index of the last starred step (Rule 4)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
MUSEUM = tw('', ['Adult', 'Child'], [('Saturday', [85, 55]), ('Sunday', [75, 45])])
CAFE = tw('', ['Small', 'Large'], [('Coffee', [45, 75]), ('Tea', [36, 24])])
FLUENCY = [
 {"sec": "A. Part over whole", "items": [
   {"q": r"A jar holds $8$ red, $14$ yellow and $18$ blue beads. One bead is chosen at random. $P(\text{yellow}) =$", "accept": prob(14, 40), "exp": r"There are $8 + 14 + 18 = 40$ beads, and $\dfrac{14}{40}$ is $\dfrac{7}{20}$."},
   {"q": r"The probability of rain tomorrow is $0.28$. The probability of no rain is", "accept": prob(72, 100), "exp": r"The complement: $1 - 0.28$ is $0.72$."},
   {"q": r"One integer from $1$ to $50$ is chosen at random. $P(\text{a multiple of } 8) =$", "accept": prob(6, 50), "exp": r"The multiples are $8$, $16$, $24$, $32$, $40$ and $48$. That is $6$ outcomes, and $\dfrac{6}{50}$ is $\dfrac{3}{25}$."},
   {"mc": True, "q": r"Which number cannot be a probability?", "opts": ["$0$", "$0.02$", r"$\dfrac{7}{8}$", "$1.2$"], "correct": 3,
    "exp": r"A probability is between $0$ and $1$, and $1.2$ is greater than $1$."},
 ]},
 {"sec": "B. Read a two-way table", "pre": r"<p class='tw-cap'>The table shows the visitors to a museum on one weekend. Use it for this section.</p>" + MUSEUM, "items": [
   {"q": r"The number of visitors on Sunday was", "accept": ["120"], "exp": r"The Sunday row total: $75 + 45 = 120$."},
   {"q": r"The number of adults who visited on Saturday was", "accept": ["85"], "exp": r"The cell in the Saturday row and the Adult column is $85$."},
   {"q": r"One visitor is chosen at random. $P(\text{child}) =$", "accept": prob(100, 260), "exp": r"The Child column total is $100$ and the grand total is $260$. $\dfrac{100}{260}$ is $\dfrac{5}{13}$."},
   {"q": r"One visitor is chosen at random. $P(\text{an adult who came on Sunday}) =$", "accept": prob(75, 260), "exp": r"One cell over the grand total: $\dfrac{75}{260}$, which is $\dfrac{15}{52}$."},
   {"q": r"The fraction of all the visitors who came on Saturday is", "accept": prob(140, 260), "exp": r"The Saturday row total over the grand total: $\dfrac{140}{260}$, which is $\dfrac{7}{13}$."},
 ]},
 {"sec": "C. “Given that” chooses the total", "pre": r"<p class='tw-cap'>The table shows the drinks sold at a cafe in one morning. Use it for this section.</p>" + CAFE, "items": [
   {"q": r"A coffee order is chosen at random. $P(\text{large}) =$", "accept": prob(75, 120), "exp": r"The group is the $120$ coffee orders: $\dfrac{75}{120}$, which is $\dfrac{5}{8}$."},
   {"q": r"A large drink is chosen at random. $P(\text{coffee}) =$", "accept": prob(75, 99), "exp": r"The group is the $99$ large drinks: $\dfrac{75}{99}$, which is $\dfrac{25}{33}$."},
   {"q": r"Of the tea orders, the fraction that were small is", "accept": prob(36, 60), "exp": r"The group is the $60$ tea orders: $\dfrac{36}{60}$, which is $\dfrac{3}{5}$."},
   {"q": r"Given that a drink was small, the probability that it was tea is", "accept": prob(36, 81), "exp": r"The group is the $81$ small drinks: $\dfrac{36}{81}$, which is $\dfrac{4}{9}$."},
   {"mc": True, "q": r"“Of the customers who ordered tea, what fraction ordered a large?” Which number is the denominator?", "opts": ["$24$", "$60$", "$99$", "$180$"], "correct": 1,
    "exp": r"“Of the customers who ordered tea” names the group, and the Tea row total is $60$. The fraction is $\dfrac{24}{60}$."},
   {"q": r"In a table of relative frequencies, the cell for $A$ and $B$ is $0.18$ and the total for $A$ is $0.45$. $P(B \text{ given } A) =$", "accept": prob(18, 45), "exp": r"Divide the cell by the total of the given group: $\dfrac{0.18}{0.45}$, which is $0.4$."},
 ]},
 {"sec": "D. “Or”: add, then subtract the overlap", "items": [
   {"q": r"$P(A) = 0.6$, $P(B) = 0.25$ and $P(A \text{ and } B) = 0.1$. Then $P(A \text{ or } B) =$", "accept": prob(75, 100), "exp": r"$0.6 + 0.25 - 0.1$ is $0.75$."},
   {"q": r"In a class of $30$ students, $17$ play a sport, $12$ play an instrument and $5$ do both. The number who do at least one of the two is", "accept": ["24"], "exp": r"$17 + 12 - 5 = 24$."},
   {"q": r"In the same class of $30$, a student is chosen at random. The probability that the student does neither is", "accept": prob(6, 30), "exp": r"$30 - 24 = 6$ students do neither, and $\dfrac{6}{30}$ is $\dfrac{1}{5}$."},
   {"q": r"Events $A$ and $B$ cannot both happen. $P(A) = 0.2$ and $P(B) = 0.45$. Then $P(A \text{ or } B) =$", "accept": prob(65, 100), "exp": r"There is no overlap to subtract: $0.2 + 0.45$ is $0.65$."},
   {"q": r"$P(A \text{ or } B) = 0.9$, $P(A) = 0.5$ and $P(B) = 0.6$. Then $P(A \text{ and } B) =$", "accept": prob(2, 10), "exp": r"$0.5 + 0.6 = 1.1$, and $1.1 - 0.9$ is $0.2$. The overlap is the amount that was counted twice."},
 ]},
 {"sec": "E. Less common: build a table, two picks, area", "items": [
   {"q": r"In a group, $\dfrac{1}{2}$ of the people are adults, and $\dfrac{2}{5}$ of the adults wear glasses. The fraction of the whole group that is adults with glasses is", "accept": prob(1, 5), "exp": r"$\dfrac{2}{5}$ of $\dfrac{1}{2}$ is $\dfrac{1}{5}$. With $10$ people: $5$ adults, and $2$ of them wear glasses."},
   {"q": r"Of $50$ people at a show, $30$ are members and $20$ are guests. In all, $24$ people have tickets, and $9$ of those are guests. The number of members without tickets is", "accept": ["15"], "exp": r"Members with tickets: $24 - 9 = 15$. Members without tickets: $30 - 15 = 15$."},
   {"q": r"A spinner has $5$ equal sections numbered $1$ to $5$. It is spun twice. $P(\text{both numbers are odd}) =$", "accept": prob(9, 25), "exp": r"Three of the five numbers are odd, and the spins do not affect each other: $\dfrac{3}{5} \cdot \dfrac{3}{5}$ is $\dfrac{9}{25}$."},
   {"q": r"A bag holds $9$ lemon candies and $3$ mint candies. Two are taken at random without replacement. $P(\text{both mint}) =$", "accept": prob(6, 132), "exp": r"$\dfrac{3}{12} \cdot \dfrac{2}{11} = \dfrac{6}{132}$, which is $\dfrac{1}{22}$."},
   {"q": r"A $9$ by $4$ rectangle contains a shaded square with side $3$. A point in the rectangle is chosen at random. $P(\text{in the square}) =$", "accept": prob(9, 36), "exp": r"The areas are $9$ and $36$, and $\dfrac{9}{36}$ is $\dfrac{1}{4}$."},
   {"q": r"A circle with radius $2$ lies inside a circle with radius $5$. A point in the large circle is chosen at random. $P(\text{in the small circle}) =$", "accept": prob(4, 25), "exp": r"The areas are $4\pi$ and $25\pi$. The $\pi$ cancels: $\dfrac{4}{25}$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
T_PLANT = tw('', ['Small pot', 'Large pot'], [('Ferns', [21, 14]), ('Succulents', [39, 16])])
T_WORK = tw('', ['Remote', 'Office'], [('Sales', [18, 42]), ('Support', [30, 20])])
T_SHELTER = tw('', ['Adopted', 'Not adopted'], [('Dogs', [56, 24]), ('Cats', [39, 36])])
T_CLUB = tw('', ['Chess', 'Debate'], [('Grade 9', [14, 22]), ('Grade 10', [21, 28])])
T_POLL = tw('', ['Yes', 'No'], [('Under 30', [25, 15]), ('30 and over', [20, 40])], kind='pct')
T_PHONE = tw('', ['Silver', 'Black'], [('Model X', [18, 30]), ('Model Y', [27, '$k$'])], totals=False)
T_SLEEP = tw('', ['Less than 6', '6 to 8', 'More than 8'], [('Grade 11', [15, 52, 23]), ('Grade 12', [27, 54, 31])])
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"The table shows the plants in a greenhouse, by type and by pot size." + T_PLANT + r"If one of these plants is selected at random, what is the probability that it is a succulent in a small pot?",
  "options": [r"$\dfrac{39}{55}$", r"$\dfrac{39}{60}$", r"$\dfrac{39}{90}$", r"$\dfrac{55}{90}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a two-way table of $90$ plants, and a plant chosen from all of them.<br><br>The whole is the grand total, $90$. The part fits two descriptions, succulent and small pot, so it is one inside cell: $39$. The probability is $\dfrac{39}{90}$.",
  "trap": r"Choice A divides by the $55$ succulents and choice B divides by the $60$ small pots. Each of those answers a “given” question. This question chooses from all $90$ plants."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"A box contains $60$ light bulbs, and $9$ of them are defective. If one bulb is selected at random, what is the probability that it is not defective?",
  "label": "Probability $=$", "accept": prob(51, 60), "desmos": ["51/60"],
  "sol": r"<strong>Given:</strong> $60$ bulbs, of which $9$ are defective.<br><br>The bulbs that are not defective: $60 - 9 = 51$. The probability is $\dfrac{51}{60}$, which is $\dfrac{17}{20}$. As a decimal, that is $0.85$.<br><strong>Check:</strong> $1 - \dfrac{9}{60} = \dfrac{51}{60}$. ✓",
  "trap": r"Entering $\dfrac{9}{60}$, which is $0.15$. That is the probability that the bulb is defective."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"The table shows where the employees of two departments work." + T_WORK + r"If an employee from Support is selected at random, what is the probability that the employee works remotely?",
  "options": [r"$\dfrac{3}{11}$", r"$\dfrac{5}{11}$", r"$\dfrac{3}{5}$", r"$\dfrac{5}{8}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> the employee is from Support, so the group is the Support row.<br><br>The Support row has $30 + 20 = 50$ employees, and $30$ of them work remotely. The probability is $\dfrac{30}{50}$, which is $\dfrac{3}{5}$.",
  "trap": r"Choice A is $\dfrac{30}{110}$, which chooses from all the employees. Choice D is $\dfrac{30}{48}$, which chooses from the remote employees. The words “from Support” make $50$ the denominator."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"The table shows the animals at a shelter last year." + T_SHELTER + r"One of the animals that was adopted is selected at random. What is the probability that it is a cat?",
  "options": [r"$\dfrac{39}{75}$", r"$\dfrac{39}{95}$", r"$\dfrac{39}{155}$", r"$\dfrac{75}{155}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> the animal was adopted, so the group is the Adopted column.<br><br>The Adopted column has $56 + 39 = 95$ animals, and $39$ of them are cats. The probability is $\dfrac{39}{95}$.",
  "trap": r"Choice A, $\dfrac{39}{75}$, is the probability that a cat was adopted. That reverses the condition: it chooses from the $75$ cats. Here the group is the $95$ adopted animals."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"The table shows the members of two clubs, by grade." + T_CLUB + r"If one of these students is selected at random, what is the probability that the student is in grade 9 or is in Debate?",
  "label": "Probability $=$", "accept": prob(64, 85), "desmos": ["(36+50-22)/85"],
  "sol": r"<strong>Given:</strong> a two-way table of $85$ students, and an “or” question.<br><br><strong>Add.</strong> The Grade 9 row has $36$ students and the Debate column has $50$.<br><strong>Subtract the overlap.</strong> The $22$ students in grade 9 and in Debate are in both totals, so the count is $36 + 50 - 22 = 64$.<br><strong>The fraction.</strong> $\dfrac{64}{85}$, which is about $0.753$.<br><strong>Check:</strong> add the three cells directly: $14 + 22 + 28 = 64$. ✓",
  "trap": r"Entering $\dfrac{86}{85}$. A probability greater than $1$ is a sign that the overlap was counted twice."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A poll asked adults one yes-or-no question. The table shows the percent of all the respondents in each category." + T_POLL + r"Of the respondents who answered Yes, what fraction were under 30?",
  "options": [r"$\dfrac{1}{4}$", r"$\dfrac{9}{20}$", r"$\dfrac{5}{9}$", r"$\dfrac{5}{8}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a table of percents, and the group “respondents who answered Yes.”<br><br>The Yes column total is $25\% + 20\% = 45\%$ of the respondents, and $25\%$ are under 30 and answered Yes. Divide the cell by the total of the group: $\dfrac{25}{45}$, which is $\dfrac{5}{9}$.",
  "trap": r"Choice A reads the cell alone: $25\%$ is $\dfrac{1}{4}$ of all the respondents. Choice D is $\dfrac{25}{40}$, the fraction of the respondents under 30 who answered Yes."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"The table shows the phones in a store display, by model and by color. In the table, $k$ is a constant." + T_PHONE + r"If one of the black phones is selected at random, the probability that it is a Model X is $\dfrac{2}{5}$. What is the value of $k$?",
  "label": "$k =$", "accept": ["45"],
  "sol": r"<strong>Given:</strong> the group is the black phones, and $P(\text{Model X}) = \dfrac{2}{5}$ in that group.<br><br><strong>Write the fraction.</strong> The Black column has $30 + k$ phones, and $30$ of them are Model X: $\dfrac{30}{30 + k} = \dfrac{2}{5}$.<br><strong>Solve.</strong> Cross-multiply: $150 = 60 + 2k$, so $2k = 90$ and $k = 45$.<br><strong>Check:</strong> $\dfrac{30}{75} = \dfrac{2}{5}$. ✓",
  "trap": r"Setting $\dfrac{30}{k}$ equal to $\dfrac{2}{5}$, which gives $75$. That is the total number of black phones. The $30$ Model X phones are part of that total, so $k = 75 - 30$."},
 {"ess": False, "type": "mc", "diff": "Medium",
  "stem": r"A part passes inspection only if it passes two independent tests. The probability that a part passes the first test is $0.9$, and the probability that it passes the second test is $0.8$. What is the probability that a part passes both tests?",
  "options": ["$0.1$", "$0.72$", "$0.85$", "$0.98$"], "correct": 1,
  "sol": r"<strong>Given:</strong> two independent events with probabilities $0.9$ and $0.8$.<br><br>For independent events, multiply: $0.9 \cdot 0.8 = 0.72$.",
  "trap": r"Choice D is $0.9 + 0.8 - 0.72$, the probability that a part passes at least one test. “Both” means “and,” so multiply."},
 {"ess": False, "type": "ne", "diff": "Medium",
  "stem": r"A crate holds $16$ oranges, and $6$ of them are bruised. Two oranges are taken from the crate at random, one after the other, without replacement. What is the probability that neither orange is bruised?",
  "label": "Probability $=$", "accept": prob(90, 240), "desmos": ["10/16*9/15"],
  "sol": r"<strong>Given:</strong> $16$ oranges, $10$ of them not bruised, and two picks without replacement.<br><br><strong>First orange.</strong> $\dfrac{10}{16}$.<br><strong>Second orange.</strong> One good orange is gone, so $9$ of the remaining $15$ are not bruised: $\dfrac{9}{15}$.<br><strong>Multiply.</strong> $\dfrac{10}{16} \cdot \dfrac{9}{15} = \dfrac{90}{240}$, which is $\dfrac{3}{8}$. As a decimal, that is $0.375$.",
  "trap": r"Using the $6$ bruised oranges in the numerators. “Neither is bruised” means that both picks come from the $10$ good oranges."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A survey asked students in two grades how many hours they sleep on a school night." + T_SLEEP + r"Of the students who sleep at least $6$ hours, what fraction are in grade 11?",
  "options": [r"$\dfrac{26}{53}$", r"$\dfrac{15}{32}$", r"$\dfrac{5}{6}$", r"$\dfrac{75}{202}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> the group is the students who sleep at least $6$ hours. That is two columns: “6 to 8” and “More than 8.”<br><br><strong>The total of the group.</strong> $106 + 54 = 160$.<br><strong>The part.</strong> Grade 11 students in those two columns: $52 + 23 = 75$.<br><strong>The fraction.</strong> $\dfrac{75}{160}$, which is $\dfrac{15}{32}$.",
  "trap": r"Choice A uses only the “6 to 8” column: $\dfrac{52}{106}$. “At least $6$” includes more than $8$. Choice C is $\dfrac{75}{90}$, which chooses from the grade 11 students."},
 {"ess": False, "type": "ne", "diff": "Medium-hard",
  "stem": r"Of the visitors to a park one day, $\dfrac{5}{8}$ were local residents. Of the visitors who were not local residents, $\dfrac{1}{3}$ arrived by train. In all, $\dfrac{1}{4}$ of the visitors arrived by train. What fraction of the local residents arrived by train?",
  "label": "Fraction $=$", "accept": prob(3, 15),
  "sol": r"<strong>Given:</strong> two ways of sorting (local or not, train or not) and three fractions.<br><br><strong>A convenient total.</strong> Use $24$ visitors. Then $15$ are local and $9$ are not.<br><strong>The facts.</strong> Visitors who are not local and arrived by train: $\dfrac{1}{3}$ of $9$ is $3$. All the visitors who arrived by train: $\dfrac{1}{4}$ of $24$ is $6$.<br><strong>Subtract.</strong> Local residents who arrived by train: $6 - 3 = 3$.<br><strong>The fraction.</strong> The group is the $15$ local residents: $\dfrac{3}{15}$, which is $\dfrac{1}{5}$.",
  "trap": r"Entering $\dfrac{3}{24}$, which is $\dfrac{1}{8}$. That is the fraction of all the visitors. The question asks about the local residents only."},
 {"ess": False, "type": "mc", "diff": "Medium-hard",
  "stem": r"A rectangular field is $15$ meters long and $8$ meters wide. A square sandbox with sides of $6$ meters lies inside the field. If a point in the field is chosen at random, what is the probability that the point is not in the sandbox?",
  "options": [r"$\dfrac{3}{10}$", r"$\dfrac{2}{5}$", r"$\dfrac{7}{10}$", r"$\dfrac{3}{4}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a $15$ by $8$ rectangle and a square with side $6$ inside it.<br><br><strong>The areas.</strong> The field is $15 \cdot 8 = 120$ square meters and the sandbox is $36$ square meters.<br><strong>The region outside the sandbox.</strong> $120 - 36 = 84$ square meters.<br><strong>The fraction.</strong> $\dfrac{84}{120}$, which is $\dfrac{7}{10}$.",
  "trap": r"Choice A is $\dfrac{36}{120}$, the probability that the point is in the sandbox. Choice B compares lengths: $\dfrac{6}{15}$."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
T_GYM = tw('', ['Yoga', 'Cycling'], [('Morning', [36, '$a$']), ('Evening', ['$b$', 60])], totals=False)
T_BIKE = tw('', ['Owns a bike', 'Does not'], [('Urban', [0.42, 0.20]), ('Rural', [0.14, 0.24])], kind='dec')
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A gym has $180$ members. Each member takes one class, either Yoga or Cycling, in the morning or in the evening. In the table, $a$ and $b$ are constants." + T_GYM + r"If a Yoga member is selected at random, the probability that the member takes the morning class is $0.45$. If a morning member is selected at random, what is the probability that the member takes Cycling?",
  "label": "Probability $=$", "accept": prob(40, 76),
  "sol": r"<strong>Given:</strong> $180$ members, $P(\text{morning given Yoga}) = 0.45$, and two unknown cells.<br><br><strong>The Yoga total.</strong> $\dfrac{36}{\text{Yoga total}} = 0.45$, so the Yoga total is $36 \div 0.45 = 80$.<br><strong>Find $b$.</strong> $b = 80 - 36 = 44$.<br><strong>Find $a$.</strong> The four cells add to $180$: $a = 180 - 36 - 44 - 60 = 40$.<br><strong>Answer the question.</strong> The morning row has $36 + 40 = 76$ members, and $40$ of them take Cycling: $\dfrac{40}{76}$, which is $\dfrac{10}{19}$.",
  "trap": r"Treating $0.45$ as a fraction of all $180$ members. It describes the Yoga members only, so it gives the Yoga column total."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"In a group of $140$ students, $85$ study French, $70$ study German, and $15$ study neither language. If one of the students who study French is selected at random, what is the probability that the student also studies German?",
  "label": "Probability $=$", "accept": prob(30, 85),
  "sol": r"<strong>Given:</strong> $140$ students, $85$ in French, $70$ in German and $15$ in neither.<br><br><strong>At least one language.</strong> $140 - 15 = 125$ students.<br><strong>Both languages.</strong> By the addition rule, $85 + 70 - \text{both} = 125$, so $30$ students study both.<br><strong>The condition.</strong> The group is the $85$ students who study French, and $30$ of them study German: $\dfrac{30}{85}$, which is $\dfrac{6}{17}$.",
  "trap": r"Dividing $30$ by $140$. That is the probability for a student chosen from the whole group. The question chooses from the French students."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A survey of $350$ people recorded where each person lives and whether the person owns a bike. Each cell of the table shows the fraction of all the people surveyed." + T_BIKE + r"How many more urban bike owners than rural bike owners were surveyed?",
  "label": "$=$", "accept": ["98"], "desmos": ["0.42*350-0.14*350"],
  "sol": r"<strong>Given:</strong> a table of relative frequencies for $350$ people.<br><br><strong>Urban bike owners.</strong> $0.42 \cdot 350 = 147$.<br><strong>Rural bike owners.</strong> $0.14 \cdot 350 = 49$.<br><strong>The difference.</strong> $147 - 49 = 98$.<br><strong>Check:</strong> the difference of the two cells is $0.28$, and $0.28 \cdot 350 = 98$. ✓",
  "trap": r"Entering $0.28$. That is a difference of relative frequencies. The question asks for a number of people, so multiply by $350$."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"A drawer holds $8$ batteries, and $3$ of them are dead. Two batteries are taken from the drawer at random without replacement. What is the probability that at least one of the two is dead?",
  "label": "Probability $=$", "accept": prob(36, 56), "desmos": ["1-5/8*4/7"],
  "sol": r"<strong>Given:</strong> $8$ batteries, $5$ of them good, and two picks without replacement.<br><br><strong>Use the complement.</strong> “At least one is dead” is the opposite of “both are good.”<br><strong>Both good.</strong> $\dfrac{5}{8} \cdot \dfrac{4}{7} = \dfrac{20}{56}$.<br><strong>Subtract from $1$.</strong> $1 - \dfrac{20}{56} = \dfrac{36}{56}$, which is $\dfrac{9}{14}$.",
  "trap": r"Finding only the probability that both are dead, $\dfrac{3}{8} \cdot \dfrac{2}{7}$. “At least one” also includes the two ways to get one dead battery and one good one."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"Each member of a choir is an alto or a soprano, and each is in grade 11 or grade 12. The ratio of grade 11 members to grade 12 members is $2$ to $3$. $\dfrac{7}{10}$ of the members are sopranos, and $\dfrac{1}{4}$ of the grade 11 members are altos. What fraction of the sopranos are in grade 12?",
  "label": "Fraction $=$", "accept": prob(8, 14),
  "sol": r"<strong>Given:</strong> a ratio of $2$ to $3$ for the grades, and two fractions.<br><br><strong>A convenient total.</strong> Use $20$ members. The ratio $2$ to $3$ gives $8$ in grade 11 and $12$ in grade 12.<br><strong>The voices.</strong> Sopranos: $\dfrac{7}{10}$ of $20$ is $14$.<br><strong>Grade 11.</strong> Altos: $\dfrac{1}{4}$ of $8$ is $2$. So $8 - 2 = 6$ grade 11 members are sopranos.<br><strong>Grade 12 sopranos.</strong> $14 - 6 = 8$.<br><strong>The fraction.</strong> The group is the $14$ sopranos: $\dfrac{8}{14}$, which is $\dfrac{4}{7}$.",
  "trap": r"Answering $\dfrac{8}{12}$, which is $\dfrac{2}{3}$. That is the fraction of the grade 12 members who are sopranos. The question chooses from the sopranos."},
 {"ess": False, "type": "ne", "diff": "Hard · geometry blend", "fig": "c6",
  "stem": r"The dartboard above is made of three circles with the same center. Their radii are $2$, $6$ and $9$ inches. A dart lands at a random point on the board. What is the probability that it lands in the shaded ring?",
  "label": "Probability $=$", "accept": prob(32, 81),
  "sol": r"<strong>Given:</strong> circles with radii $2$, $6$ and $9$. The shaded ring lies between the first two.<br><br><strong>The whole.</strong> The board has area $81\pi$.<br><strong>The ring.</strong> $36\pi - 4\pi = 32\pi$.<br><strong>The fraction.</strong> $\dfrac{32\pi}{81\pi}$, which is $\dfrac{32}{81}$. As a decimal, that is about $0.395$.",
  "trap": r"Comparing widths: the ring is $4$ inches wide and the radius of the board is $9$ inches, which suggests $\dfrac{4}{9}$. The probability depends on area, so use the squares of the radii."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
T_EXIT = tw('', ['Morning', 'Afternoon'], [('Members', [44, 66]), ('Guests', [30, 22])])
EXIT = [
 {"q": r"The table shows the people who visited a pool one day." + T_EXIT + r"If a guest is selected at random, what is the probability that the guest came in the morning?",
  "opts": [r"$\dfrac{5}{27}$", r"$\dfrac{15}{26}$", r"$\dfrac{15}{37}$", r"$\dfrac{26}{81}$"], "correct": 1,
  "exp": r"The group is the Guests row, which has $30 + 22 = 52$ people. $\dfrac{30}{52}$ is $\dfrac{15}{26}$."},
 {"q": r"$P(A) = 0.4$, $P(B) = 0.35$ and $P(A \text{ and } B) = 0.15$. What is $P(A \text{ or } B)$?", "opts": ["$0.75$", "$0.9$", "$0.6$", "$0.14$"], "correct": 2,
  "exp": r"Add, then subtract the overlap: $0.4 + 0.35 - 0.15$ is $0.6$."},
 {"q": r"A question about a two-way table begins “Of the students who ride the bus.” Which number is the denominator?", "opts": [r"the total for the students who ride the bus", r"the grand total", r"the cell the question asks about", r"the total for the students who do not ride the bus"], "correct": 0,
  "exp": r"The words after “of the” name the group being chosen from. That group’s total is the denominator."},
]

# ---------------------------------------------------------------- FIGURES (plain SVG, written here and not drawn by the shell's graphSVG)
# Each figure is described by numbers in FIG_SPECS, and the SVG is drawn from those numbers, so the checker can
# compare a figure with the question it belongs to. Figure text is plain SVG and not MathJax.
def _svg(w, h, alt, body):
    return ('<svg class="fig" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">' % (w, h, w, h, alt)) + body + '</svg>'


def _ring_path(cx, cy, r_out, r_in):
    def circ(r):
        return 'M%g,%g a%g,%g 0 1,0 %g,0 a%g,%g 0 1,0 %g,0 z' % (cx - r, cy, r, r, 2 * r, r, r, -2 * r)
    return '<path class="hot" fill-rule="evenodd" d="' + circ(r_out) + ' ' + circ(r_in) + '"/>'


def venn_svg(spec):
    """Two overlapping circles in a box: only-A, both, only-B, and the count outside both."""
    w, h, r, cy = 300, 196, 62, 100
    ax, bx = 115, 185
    half = (r * r - ((bx - ax) / 2) ** 2) ** 0.5
    top, bot, mid = cy - half, cy + half, (ax + bx) / 2
    b = '<rect class="box" x="6" y="6" width="%d" height="%d" rx="6"/>' % (w - 12, h - 12)
    b += '<circle class="reg" cx="%d" cy="%d" r="%d"/><circle class="reg" cx="%d" cy="%d" r="%d"/>' % (ax, cy, r, bx, cy, r)
    b += '<path class="hot" d="M%g,%.1f A%d,%d 0 0,1 %g,%.1f A%d,%d 0 0,1 %g,%.1f z"/>' % (mid, top, r, r, mid, bot, r, r, mid, top)
    b += '<text class="lab" text-anchor="middle" x="%d" y="28">%s</text><text class="lab" text-anchor="middle" x="%d" y="28">%s</text>' % (ax - 22, spec['a'], bx + 22, spec['b'])
    b += '<text class="num" text-anchor="middle" x="%d" y="%d">%d</text>' % (ax - 26, cy + 5, spec['only_a'])
    b += '<text class="num" text-anchor="middle" x="%g" y="%d">%d</text>' % (mid, cy + 5, spec['both'])
    b += '<text class="num" text-anchor="middle" x="%d" y="%d">%d</text>' % (bx + 26, cy + 5, spec['only_b'])
    b += '<text class="sm" text-anchor="end" x="%d" y="%d">neither: %d</text>' % (w - 16, h - 16, spec['neither'])
    return _svg(w, h, spec['alt'], b)


def rect_svg(spec):
    """A rectangle with a shaded square inside it, with the three lengths labeled."""
    k = spec['scale']
    W, H, S = spec['w'] * k, spec['h'] * k, spec['side'] * k
    x0, y0 = 14, 26
    sx, sy = x0 + spec['at'][0] * k, y0 + spec['at'][1] * k
    b = '<rect class="reg" x="%g" y="%g" width="%g" height="%g"/><rect class="hot" x="%g" y="%g" width="%g" height="%g"/>' % (x0, y0, W, H, sx, sy, S, S)
    b += '<text text-anchor="middle" x="%g" y="%g">%d</text>' % (x0 + W / 2, y0 - 8, spec['w'])
    b += '<text x="%g" y="%g">%d</text>' % (x0 + W + 8, y0 + H / 2 + 4, spec['h'])
    b += '<text text-anchor="middle" x="%g" y="%g">%d</text>' % (sx + S / 2, sy + S + 15, spec['side'])
    return _svg(int(x0 + W + 30), int(y0 + H + 12), spec['alt'], b)


def rings_svg(spec):
    """Circles with the same center. radii are in order from the inside; `shade` is the index of the shaded
    region (0 is the inner circle, 1 the first ring, and so on). Each radius is drawn and labeled."""
    k = spec['scale']
    radii = spec['radii']
    R = radii[-1] * k
    cx = cy = R + 12
    b = '<circle class="reg" cx="%g" cy="%g" r="%g"/>' % (cx, cy, R)
    i = spec['shade']
    if i == 0:
        b += '<circle class="hot" cx="%g" cy="%g" r="%g"/>' % (cx, cy, radii[0] * k)
    else:
        b += _ring_path(cx, cy, radii[i] * k, radii[i - 1] * k)
    for r in radii[:-1]:
        b += '<circle class="ln" cx="%g" cy="%g" r="%g"/>' % (cx, cy, r * k)
    b += '<circle class="pt" cx="%g" cy="%g" r="2.6"/>' % (cx, cy)
    import math
    for r, deg in zip(radii, spec['angles']):
        t = math.radians(deg)
        ex, ey = cx + r * k * math.cos(t), cy - r * k * math.sin(t)
        b += '<line class="dash" x1="%g" y1="%g" x2="%.1f" y2="%.1f"/>' % (cx, cy, ex, ey)
        lx, ly = cx + (r * k * spec.get('lab_at', 0.6)) * math.cos(t), cy - (r * k * spec.get('lab_at', 0.6)) * math.sin(t)
        b += '<text class="num2" text-anchor="middle" x="%.1f" y="%.1f">%d</text>' % (lx - 9 * math.sin(t), ly - 9 * math.cos(t) + 4, r)
    return _svg(int(2 * R + 24), int(2 * R + 24), spec['alt'], b)


FIG_SPECS = {
    'r_venn': {'kind': 'venn', 'a': 'Juniors', 'b': 'Music', 'only_a': 77, 'both': 63, 'only_b': 57, 'neither': 53,
               'alt': 'two overlapping circles labeled Juniors and Music: 77 in Juniors only, 63 in the overlap, 57 in Music only, and 53 outside both circles'},
    'r_rect': {'kind': 'rect', 'w': 12, 'h': 8, 'side': 4, 'at': (2, 2), 'scale': 16,
               'alt': 'a rectangle 12 units long and 8 units wide with a shaded square of side 4 inside it'},
    'r_rings': {'kind': 'rings', 'radii': [3, 6], 'shade': 0, 'angles': [35, 150], 'scale': 13,
                'alt': 'a shaded circle of radius 3 inside a larger circle of radius 6 with the same center'},
    's7': {'kind': 'rings', 'radii': [4, 10], 'shade': 1, 'angles': [20, 140], 'scale': 9, 'lab_at': 0.55,
           'alt': 'a circular target of radius 10 with an unshaded circle of radius 4 at its center; the ring between the two circles is shaded'},
    'c6': {'kind': 'rings', 'radii': [2, 6, 9], 'shade': 1, 'angles': [80, 15, 145], 'scale': 10, 'lab_at': 0.62,
           'alt': 'a dartboard of three circles with the same center and radii 2, 6 and 9; the ring between the circles of radius 2 and radius 6 is shaded'},
}
_DRAW = {'venn': venn_svg, 'rect': rect_svg, 'rings': rings_svg}
FIG_SVG = {name: _DRAW[spec['kind']](spec) for name, spec in FIG_SPECS.items()}
FIGS_JS = ('var FIGS = ' + json.dumps({k: {'svg': v} for k, v in FIG_SVG.items()}, ensure_ascii=False).replace('</', '<\\/') + ';\n' +
           "function fig(name) { return FIGS[name] ? FIGS[name].svg : ''; }")
N_FIGS = len(FIG_SPECS)

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>a probability is a part over a whole, and the question tells you which whole to use.</strong> '
              r'On a two-way table, the whole is the grand total when the question chooses from the full group. It is a row total or a column total when the question names a smaller group. '
              r'The addition rule, the multiplication for two picks, and area probability each start from the same fraction.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter a probability as a fraction or as a decimal, such as 5/8 or 0.625; both are accepted, and a fraction does not need to be reduced. '
                'Sections A to D use the starred rules, and section E covers the unstarred ones. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Seven of them are built on a two-way table. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: is the item chosen from the whole group or from a named part of it, and does the question say “and,” “or” or “given”? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s arithmetic in the expression list when it has some. '
              r'Use Desmos when it helps: turning a fraction into a decimal to compare with the choices, or multiplying fractions. '
              r'Choosing the numerator and the denominator is the part to do yourself, and for most of these questions it is most of the work.')
TAB5_INTRO = (r'These six questions build on the practice set, with hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (a table with two unknown cells, an overlap you have to find first, relative frequencies turned back into counts, '
              r'a complement with two picks, a table built from a ratio, three circles with one center). '
              r'The last question blends geometry into the probability: it uses the area of a circle. '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the ones marked <em>extra</em> lean on the unstarred rules.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a two-way table shows up. Make it an if-then. '
                   r'(Shape: “When a question says given that, I ______ before I write the fraction.”)')

# figure and table classes on top of the shell's styles
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .box { fill: none; stroke: #9a9a9a; stroke-width: 1.2; }",
    ".fig .reg { fill: rgba(57,134,78,0.08); stroke: #21442B; stroke-width: 2; }",
    ".fig .hot { fill: rgba(221,162,94,0.45); stroke: #21442B; stroke-width: 2; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11.5px; font-style: normal; fill: #5A5A5A; }",
    ".fig text.lab { font-family: 'Inter', sans-serif; font-size: 12.5px; font-weight: 700; fill: #21442B; }",
    ".fig text.num { font-size: 17px; }",
    ".fig text.num2 { font-size: 14px; }",
]
TW_RULES = [
    ".vtab.tw th.rh { text-align: left; }",
    ".vtab.tw td.grp { background: rgba(221,162,94,0.22); }",
    ".vtab.tw td.hot { background: rgba(221,162,94,0.6); font-weight: 700; }",
]
FIG_CSS = '\n'.join(FIG_RULES + TW_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
.tw-row { display: flex; flex-wrap: wrap; gap: 4px 26px; align-items: flex-start; margin: 4px 0 8px 24px; }
.tw-row .fig { margin: 6px 0; }
.ref-page > .ref-rule > .vtab.tw, .ref-page .ref-rule > .vtab.tw { margin-left: 24px; }
.tw-cap { font-family: 'Inter', sans-serif; font-size: 13px; color: var(--text-medium); margin: -4px 0 12px 24px; max-width: 520px; }
.tw-row .tw-cap { margin-left: 0; }
.drill-pre .tw-cap, p.tw-cap.pre { margin: 0 0 4px 0; }
.drill-pre { margin: 0 0 14px; }
@media (max-width: 768px) { .ref-page .fig-row, .tw-row { margin-left: 0; } .ref-page .ref-rule > .vtab.tw, .tw-cap { margin-left: 0; }
  .vtab.tw { font-size: 15px; } .vtab.tw th, .vtab.tw td { padding: 4px 7px; } }
@media (max-width: 400px) { .vtab.tw { font-size: 14px; } .vtab.tw th, .vtab.tw td { padding: 3px 5px; } }'''
# the same figure and table styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES + TW_RULES) +
                  ".tw-cap{font-size:12px;color:#5A5A5A;margin:0 0 2px}")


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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Probability and Two-Way Tables</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Probability and Two-Way Tables</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; PROBABILITY AND TWO-WAY TABLES')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Probability and Two-Way Tables')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Probability Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Probability rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">For fractions of a group, ratios and proportions, see <a href="' + RATIO_URL + '" ' + A_STYLE + '>Ratios, Rates and Proportions &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For percents, including tables that report percents, see <a href="' + PCT_URL + '" ' + A_STYLE + '>Percentages &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: this sheet's figures are finished SVG, so FIGS and fig() are replaced and graphSVG is left unused
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + DZ_BADGE_CSS)

    # --- Skill Practice: a section can show one table for all its items (`pre`), and an item can carry a figure
    html = replace_once(html, "' + sec.sec + '</h3>';", "' + sec.sec + '</h3>' + (sec.pre ? '<div class=\"drill-pre\">' + sec.pre + '</div>' : '');")
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report, and a section's table with the first of its items listed
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, "FLUENCY.forEach(function(sec, si) { sec.items.forEach(function(it, ii) {\n        n++; f.total++;",
                        "FLUENCY.forEach(function(sec, si) { var preShown = false; sec.items.forEach(function(it, ii) {\n        n++; f.total++;")
    html = replace_once(html, ": it.accept[0], q: it.q }); }",
                        ": it.accept[0], q: (sec.pre && !preShown ? sec.pre : '') + it.q + (it.fig ? fig(it.fig) : '') }); preShown = true; }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-probability-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The next three cover ideas that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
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
TAG_SOURCE = 'sat-math-probability-and-two-way-tables'
TAG_TITLE = 'SAT Math 19: Probability and Two-Way Tables'
TAG_DIFFICULTY = {
    'medium': 'Q3 Q4 Q5 F8 F11 F13 F15 F18 F20 F21 F22 F24 F26',
}
_GRAND = 'Divided by the grand total. The words name a smaller group.'
_REV = 'Chose from the other group: the condition is the wrong way round.'
_GIVEN = 'gap:conditional-probability-given'
TAGS = {
    'Q1': 'probability-complement',
    'Q2': 'two-way-table-read',
    'Q3': 'conditional-probability-given',
    'Q4': 'probability-or-overlap',
    'Q5': 'two-way-table-build',
    'Q6': 'probability-two-picks',
    'Q7': 'probability-from-area',
    'F1': 'probability-part-over-whole',
    'F2': 'probability-complement',
    'F3': 'probability-part-over-whole',
    'F4': ('probability-part-over-whole', {'A': ('concept', 'Thought 0 cannot be a probability. An event that cannot happen has probability 0.'),
            'B': ('concept', 'Thought a small decimal cannot be a probability.'),
            'C': ('concept', 'Thought a fraction cannot be a probability.')}),
    'F5': 'two-way-table-read',
    'F6': 'two-way-table-read',
    'F7': 'two-way-table-probability',
    'F8': 'two-way-table-probability',
    'F9': 'two-way-table-probability',
    'F10': 'conditional-probability-given',
    'F11': 'conditional-probability-given',
    'F12': 'conditional-probability-given',
    'F13': 'conditional-probability-given',
    'F14': ('conditional-probability-given', {'A': ('setup', 'Took the cell, 24, as the denominator.'),
            'C': ('setup.other-total', 'Divided by the Large column total. The group named is tea.'),
            'D': ('setup.other-total', _GRAND)}),
    'F15': 'conditional-probability-from-percents',
    'F16': 'probability-or-overlap',
    'F17': 'probability-or-overlap',
    'F18': 'probability-or-overlap',
    'F19': 'probability-or-overlap',
    'F20': 'probability-or-overlap',
    'F21': 'two-way-table-build',
    'F22': 'two-way-table-build',
    'F23': 'probability-two-picks',
    'F24': 'probability-two-picks',
    'F25': 'probability-from-area',
    'F26': 'probability-from-area',
    'P1': ('two-way-table-probability', {'A': ('setup.other-total', 'Divided by the 55 succulents, as for a "given" question.'),
            'B': ('setup.other-total', 'Divided by the 60 small pots, as for a "given" question.'),
            'D': ('misread.other-quantity', 'Gave the probability of a succulent in any pot.')}),
    'P2': 'probability-complement',
    'P3': ('conditional-probability-given', {'A': ('setup.other-total', _GRAND),
            'B': ('misread.other-quantity', 'Gave the fraction of employees in Support, 50/110.'),
            'D': ('setup.other-total', 'Divided by the remote employees, 30/48. ' + _REV)}),
    'P4': ('conditional-probability-direction', {'A': ('setup.other-total', 'Divided by the 75 cats. ' + _REV),
            'C': ('setup.other-total', _GRAND, _GIVEN),
            'D': ('misread.other-quantity', 'Gave the fraction of the animals that are cats.')}),
    'P5': 'probability-or-overlap',
    'P6': ('conditional-probability-from-percents', {'A': ('setup.other-total', 'Read the 25% cell alone, out of all the respondents.', _GIVEN),
            'B': ('misread.other-quantity', 'Gave the Yes total, 45%.'),
            'D': ('setup.other-total', 'Divided by the under-30 total, 25/40. ' + _REV)}),
    'P7': 'conditional-probability-given',
    'P8': ('probability-two-picks', {'A': ('unclassified', 'Possibly 1 - 0.9, the chance of failing the first test.'),
            'C': ('setup', 'Averaged the two probabilities.'),
            'D': ('concept', 'Found the chance of passing at least one test. "Both" means "and", so multiply.')}),
    'P9': 'probability-two-picks',
    'P10': ('conditional-probability-given', {'A': ('misread.missed-condition', 'Used only the "6 to 8" column. "At least 6" also takes in more than 8.'),
            'C': ('setup.other-total', 'Divided by the grade 11 students, 75/90. ' + _REV),
            'D': ('setup.other-total', _GRAND)}),
    'P11': 'conditional-probability-from-percents',
    'P12': ('probability-from-area', {'A': ('misread.other-quantity', 'Gave the chance the point is in the sandbox, 36/120.', 'gap:probability-complement'),
            'B': ('concept.perimeter-area-volume-mixed', 'Compared lengths, 6/15, not areas.'),
            'D': ('unclassified', 'No common path to 3/4 found.')}),
    'C1': 'conditional-probability-given',
    'C2': 'conditional-probability-given',
    'C3': 'conditional-probability-from-percents',
    'C4': 'probability-two-picks',
    'C5': 'conditional-probability-from-percents',
    'C6': 'probability-from-area',
    'X1': ('conditional-probability-given', {'A': ('setup.other-total', _GRAND),
            'C': ('setup.other-total', 'Divided by the morning total, 30/74. ' + _REV),
            'D': ('misread.other-quantity', 'Gave the fraction of the visitors who are guests.')}),
    'X2': ('probability-or-overlap', {'A': ('setup.overlap-counted-twice', 'Added the two probabilities without taking off the overlap.'),
            'B': ('procedure', 'Added the overlap where it is subtracted.'),
            'D': ('concept', 'Multiplied the probabilities, as for "and".')}),
    'X3': ('conditional-probability-given', {'B': ('setup.other-total', _GRAND),
            'C': ('setup', 'Took the cell as the denominator.'),
            'D': ('setup.other-total', 'Took the total of the students who do not ride the bus.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
