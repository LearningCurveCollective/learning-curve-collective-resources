#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-Systems-of-Equations.html from the linear-equations sheet's shell. Everything
visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the content swaps. This sheet covers
systems of two linear equations: substitution, elimination (add or subtract, multiply first), solving for the
expression a question asks for, the crossing point on a graph and in Desmos, word problems, the number of
solutions, a constant that sets the number of solutions (these seven starred), and a constant found from a known
solution (unstarred). All questions use original numbers.

Why this sheet exists: the SAT skills map (2026-12-25) found that systems are the most-tested math skill, about four
questions a test, and that no SAT sheet taught substitution, elimination or systems from words. Rule 5 of Linear
Equations keeps its short version of the solution count; Rules 6 and 7 here go further.

New on this sheet: skill tags and mistake tags. Every question carries the id of its micro-skill in the skills
map, every wrong choice carries a mistake id, and typed questions list the wrong answers the page can recognize.
The page shows a "What to check" line for a tagged wrong answer, and Results for your tutor counts the mistakes.
`python3 build_systems.py --tags` prints the tags as data for the question bank. Also new: stack(), two
equations added or subtracted in columns.
It was copied from build_inequalities.py (the Desmos badge, the voice pass, figures carried into the tutor report,
the grid). Figure specs are Python dicts here, so the answer checker can read them.
Answer key: verify_systems.py (same folder) recomputes every answer and every tagged wrong answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-Systems-of-Equations.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINEAR_URL = SITE + 'test-prep/sat/SAT-Math-1-Linear-Equations.html'
INEQ_URL = SITE + 'test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Quadratics'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# ---------------------------------------------------------------- text helpers
MATH_RE = re.compile(r'\$\$.*?\$\$|\$(?:\\.|[^$\\])+?\$', re.S)


def nw(s):
    """Keep inline math glued to the punctuation that follows it (house style), and write the less-than and
    greater-than signs inside math as character entities, so that the page never holds a bare angle bracket in its text."""
    out, pos = [], 0
    for m in MATH_RE.finditer(s):
        out.append(s[pos:m.start()])
        seg, end = m.group(0).replace('<', '&lt;').replace('>', '&gt;'), m.end()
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
        return {k: (v if k in ('desmos', 'accept', 'fig', 'type', 'diff', 'sec', 'skill', 'mt', 'miss') else nw_all(v)) for k, v in o.items()}
    return o


STAR = '<span class="star">&#9733;</span>'

# ---------------------------------------------------------------- the Desmos badge (shared with the other new SAT sheets: desmos_badge.py)
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', DESMOS1_URL),
    2: ('SAT Desmos 2: Next Steps', DESMOS2_URL),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')
# The move names as the Desmos sheets print them. verify_systems.py compares each badge on this sheet with this table.
DESMOS_MOVES = {
    (1, 3): 'Intersections solve systems, and many single equations',
    (1, 4): 'Count the solutions',
    (1, 5): 'Slide an unknown constant',
    (2, 3): 'Use square brackets for several equations at once',
}


def dbadge(sheet, move):
    """The badge for one move: dbadge(1, 3)."""
    title, url = DESMOS_SHEETS[sheet]
    move_name = DESMOS_MOVES[(sheet, move)]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')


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


def figrow(*names):
    return '<div class="fig-row">' + ''.join(figslot(n).strip() for n in names) + '</div>\n'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell. Each other cell carries its column's heading
    in a small label (class tl) that shows only on a phone, where the rows stack and the heading row is hidden."""
    return ('<div class="tbl-wrap"><table class="cases stack"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td><span class="tl">' + h + '</span>' + c + '</td>' for h, c in zip(head[1:], r[1:])) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


STACK_CSS = (".tl { display: none; }\n"
             "@media (max-width: 600px) { table.cases.stack thead { display: none; } "
             "table.cases.stack, table.cases.stack tbody, table.cases.stack tr, table.cases.stack td { display: block; } "
             "table.cases.stack tr { padding: 8px 0 9px; border-top: 1.5px solid var(--gold-light); } table.cases.stack tr:first-child { border-top: none; } "
             "table.cases.stack td { border-top: none; padding: 2px 12px; } "
             "table.cases.stack td.fname { white-space: normal; font-size: 14.5px; padding-bottom: 3px; } "
             "table.cases.stack .tl { display: block; font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; text-transform: uppercase; "
             "letter-spacing: 0.6px; color: #A8894F; line-height: 1.5; margin-top: 4px; } }")


def dz(rows, cap='Type this in Desmos'):
    """Mock of the Desmos expression list (the markup of desmos_common.dz, so it matches the Desmos sheets).
    rows: list of dicts {x: latex, see: text}"""
    h = '<div class="dz" role="group" aria-label="Lines to type in Desmos and what to look for"><div class="dz-cap">' + cap + '</div>'
    for i, r in enumerate(rows, 1):
        h += '<div class="dz-row"><span class="dz-n">' + str(i) + '</span><div class="dz-main"><div class="dz-x">$' + r['x'] + '$</div>'
        if r.get('see'):
            h += '<div class="dz-see">' + r['see'] + '</div>'
        h += '</div></div>'
    return h + '</div>\n'


def load_btn(lines, text):
    """A Load into Desmos button for the Rules tab (the shell's loadDesmos opens the calculator panel with these lines).
    Each line is Desmos LaTeX. Backslashes are doubled for the script string, and angle brackets are written as entities for the attribute."""
    js = ', '.join("'" + l.replace('\\', '\\\\').replace('<', '&lt;').replace('>', '&gt;') + "'" for l in lines)
    return ('<div class="dz-try"><button class="btn btn-ghost btn-sm" onclick="loadDesmos([' + js +
            '])" title="Load these lines into the calculator">&#128202; Load into Desmos</button><span>' + text + '</span></div>\n')



def stack(e1, e2, e3, op):
    """Two equations written one above the other, a rule under them, and their sum (op '+') or their difference (op '-').
    Each equation is (left side, right side). verify_systems.py reads these blocks and adds or subtracts the two rows itself."""
    assert op in '+-'
    return (r'$$\begin{array}{rrcr} & %s & = & %s \\ %s & %s & = & %s \\ \hline & %s & = & %s \end{array}$$'
            % (e1[0], e1[1], op, e2[0], e2[1], e3[0], e3[1]))


LINEAR_LINK = '<a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations</a>'
D1_LINK = '<a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves</a>'
D2_LINK = '<a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps</a>'

# ---------------------------------------------------------------- SKILL TAGS AND MISTAKE TAGS
# Torin, 2026-12-25: every question carries a skill tag and every wrong choice carries a mistake tag, for the question
# bank and the skill tree. The skill ids are the micro-skill ids of the SAT skills map (skill-map.json, draft 2 of
# 2026-12-25, which took in the id this sheet proposed for Rule 8 and added system-check-point). Every question below has a "skill" key. A multiple-choice question has
# "mt": one mistake key for each choice, None for the correct one. A typed question may have "miss": wrong answers the
# page can recognize, each with its mistake key. All names live in the tables below, so a rename happens in one place.
# The rules for the tags are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7). The tag file
# of this sheet, tags/sat-math-systems-of-equations.json in the diagnostic platform's project files, is what
# "python3 build_systems.py --tags" prints.
SOURCE = 'sat-math-systems-of-equations'      # the sheet's name in a question id and in the name of its tag file: no number, so it survives a renumbering
SKILLS = {
    'system-check-point': 'Test whether a point solves a system (it has to make both equations true)',
    'system-solve-substitution': 'Solve a system by substitution',
    'system-solve-elimination': 'Solve a system by elimination (add or subtract the equations)',
    'system-elimination-multiply-first': 'Multiply one or both equations first, then eliminate',
    'system-choose-method': 'Choose substitution, elimination or a graph',
    'system-solve-for-an-expression': 'Add or subtract the equations to get the asked expression directly',
    'system-solve-by-graph': 'Solve a system from a graph or in Desmos (the intersection point)',
    'system-from-words': 'Write a system from a word problem (two unknowns, two facts)',
    'system-interpret-solution': 'Say what the solution of a system means in the situation',
    'line-equation-from-words': 'Write Ax + By = C from a word problem (two kinds of items, one total)',
    'line-equation-interpret': 'Say what a coefficient, a term or a solution means in a two-variable equation',
    'system-solution-count-from-equations': 'Tell from the equations whether a system has no, one or infinitely many solutions',
    'system-solution-count-from-graph': 'Tell the number of solutions from a graph (cross, parallel, same line)',
    'system-find-constant-no-solution': 'Find the constant that makes a system have no solution',
    'system-find-constant-infinite-solutions': 'Find the constants that make a system have infinitely many solutions',
    'system-find-constant-from-solution': 'Find a constant from a known solution of a system (run the point through)',
}
NEW_SKILLS = []          # ids this sheet uses that skill-map.json does not have yet (none since draft 2 of the map)

# key: (what happened, for the tutor report; what to check, shown to the student under a wrong answer that matches;
#       the mistake in the shared LCC mistake list, mistakes.json version 1 of 2026-12-25: a named mistake, written
#       type.name, or a type alone when no named mistake produces the answer).
# The keys are this page's own short names. One listed mistake can carry more than one check line here, each sharpened
# for a kind of question: "Answered a different quantity" (misread.other-quantity) is five keys on this sheet. The tag
# file and the data of the tutor report carry the list ids, and an id in the list does not change once a filed sheet
# uses it. A label does not use the word "wrong".
MISTAKES = {
    'other-variable': ('Answered with the other variable', r'Check which variable the question names. This answer goes with the other one.', 'misread.other-quantity'),
    'variable-not-expression': ('Stopped at one variable when the question asks for an expression', r'This is the value of one variable or constant. The question asks for an expression, so there is one more step.', 'misread.stopped-early'),
    'other-expression': ('Found a different expression from the one asked for', r'Compare your expression with the one in the question. They are close, but they are not the same.', 'misread.other-quantity'),
    'swap-coordinates': ('Used the two values in the reverse order', r'A point is written $(x, y)$, with the $x$-value first. Check which number belongs to which variable.', 'concept.input-output-swapped'),
    'ratio-upside-down': ('Wrote the ratio upside down', r'Check which quantity is on top. $\dfrac{a}{b}$ and $\dfrac{b}{a}$ are reciprocals.', 'misread.other-quantity'),
    'distribute-negative': ('Lost a negative sign in front of parentheses', r'A negative number in front of parentheses stays negative for each term inside: $-2(5 - 2x)$ is $-10 + 4x$.', 'signs.distribute-negative'),
    'subtract-equations': ('Subtracted only some of the terms of an equation', r'When you subtract an equation, subtract each of its terms: $5y - y$ is $4y$.', 'signs.distribute-negative'),
    'subtract-negative-term': ('Subtracted a negative term as if it were positive', r'Subtracting a negative term adds it: $5y - (-3y)$ is $8y$.', 'signs.subtract-negative'),
    'add-vs-subtract': ('Subtracted where the equations need to be added, or the reverse', r'Opposite coefficients cancel when you add. Equal coefficients cancel when you subtract.', 'signs'),
    'move-term': ('Moved a term across the equal sign without changing its sign', r'To move a term to the other side, do the opposite operation on both sides. A term that is subtracted on one side is added on the other.', 'signs.moved-term'),
    'dropped-negative': ('Lost a negative sign', r'Check the sign of each term as you copy it. A negative sign is easy to drop.', 'signs'),
    'multiplier-sign': ('Matched the size of a coefficient but not its sign', r'The multiplier carries a sign. Check whether the matching coefficients have the same sign or opposite signs.', 'signs.product-sign'),
    'reversed-subtraction': ('Subtracted in the reverse order', r'$x - y$ and $y - x$ are opposites. Check the order in the question.', 'misread.other-quantity'),
    'partial-distribute': ('Multiplied only the first term in the parentheses', r'The number in front of the parentheses multiplies each term inside: $2(3y - 2)$ is $6y - 4$.', 'procedure.distributed-first-term-only'),
    'dropped-term': ('Left a term out of the substitution', r'Write the substituted expression in parentheses and copy each of its terms, including the constant.', 'procedure'),
    'multiply-one-side': ('Multiplied only part of an equation', r'When you multiply an equation by a number, multiply each term on both sides, including the constant.', 'procedure.not-every-term'),
    'multipliers-no-match': ('Chose multipliers that do not make a pair of coefficients match', r'After you multiply, one variable needs the same coefficient, or opposite coefficients, in both equations.', 'arithmetic'),
    'isolate-incomplete': ('Isolated a multiple of the variable, not the variable', r'The expression you substitute has to equal the variable itself. If it equals $2y$, divide by $2$ first.', 'procedure'),
    'unfinished': ('Stopped one step early', r'There is one more step. Compare your last line with what the question asks for.', 'misread.stopped-early'),
    'multiplier-upside-down': ('Used the multiplier upside down', r'Find the multiplier by dividing a coefficient in the second equation by the matching coefficient in the first. Then multiply by it.', 'procedure.multiply-divide-reversed'),
    'add-not-multiply': ('Added the same amount where the pattern multiplies', r'Equations of the same line, or of parallel lines, are related by multiplying, not by adding. Find the multiplier.', 'setup.added-for-multiplied'),
    'fraction-division': ('Multiplied where the step divides by a fraction', r'Dividing by a fraction is the same as multiplying by its reciprocal: $3 \div \dfrac{1}{2}$ is $6$.', 'procedure.divided-without-flipping'),
    'swap-rates': ('Attached each price to the other unknown', r'Check which price belongs to which unknown. Each term is (price of one) times (how many).', 'setup.rates-on-other-unknowns'),
    'swap-totals': ('Swapped the two totals', r'The count equation ends with the number of items. The value equation ends with the total amount.', 'setup.count-and-amount-mixed'),
    'combined-rates': ('Added the two prices into one rate', r'Each kind of item has its own price, so each unknown keeps its own coefficient.', 'setup.averaged-rates'),
    'count-for-value': ('Wrote a count where the total is an amount of money', r'A total in dollars needs a price on each unknown.', 'setup.count-and-amount-mixed'),
    'substitute-other-variable': ('Substituted the expression for the other variable', r'The expression equals one variable, so it replaces that variable and no other.', 'procedure'),
    'intercept-for-solution': ('Gave an intercept where the question asks for the crossing point', r'The solution is the point where the two lines cross each other, not a point where one line crosses an axis.', 'data'),
    'slope-sign': ('Read the slope with the opposite sign', r'A line that falls from left to right has a negative slope.', 'data'),
    'run-over-rise': ('Computed the slope as run over rise', r'Slope is the change in $y$ divided by the change in $x$.', 'formula'),
    'point-one-equation': ('Chose a point that fits only one of the equations', r'A solution has to make both equations true. Substitute the point into each one.', 'misread.missed-condition'),
    'same-slope-no-solution': ('Decided on no solution from equal slopes alone', r'Equal slopes mean parallel lines or the same line. Compare the constants, or the $y$-intercepts, to tell which.', 'concept.same-slope-not-checked'),
    'infinite-vs-none': ('Mixed up no solution and infinitely many solutions', r'Parallel lines never meet: no solution. Two equations of the same line share each of its points: infinitely many solutions.', 'concept.no-solution-all-solutions-swapped'),
    'one-for-special-case': ('Chose exactly one solution for lines with equal slopes', r'Compare the slopes first. Lines with equal slopes are parallel or the same line, so they do not cross at exactly one point.', 'concept.number-for-special-case'),
    'special-case-for-one': ('Chose no solution or infinitely many solutions for lines that cross', r'Compare the slopes first. Lines with different slopes cross at exactly one point.', 'concept.special-case-for-one-solution'),
    'two-lines-two-points': ('Chose exactly two solutions for two lines', r'Two different lines meet at most once. A linear system has one solution, none, or infinitely many.', 'concept.two-solutions-for-two-lines'),
    'perpendicular-for-parallel': ('Used the negative reciprocal slope', r'No solution means parallel lines, and parallel lines have equal slopes. The negative reciprocal belongs to perpendicular lines.', 'concept'),
    'matched-constants': ('Matched the constants where the coefficients need to match', r'For no solution, the $x$ and $y$ coefficients share one multiplier. The constants do not.', 'concept'),
    'count-conditions-mixed': ('Matched a different condition to the number of solutions', r'One solution: different slopes. No solution: equal slopes and different $y$-intercepts. Infinitely many: equal slopes and equal $y$-intercepts.', 'concept'),
    'term-meaning': ('Misread what a term of the equation stands for', r'Read the term as (price of one) times (how many). Its unit tells you what it measures.', 'misread.other-quantity'),
    'solution-meaning': ('Misread what the solution stands for', r'The solution gives the value of each unknown. Go back to what $x$ and $y$ were defined to count.', 'concept'),
}


def miss(tag, *answers):
    """One recognized wrong answer (or several that come from the same mistake) of a typed question."""
    assert tag in MISTAKES, tag
    return {'a': [str(a) for a in answers], 't': tag}


LIST_TYPES = ('misread', 'data', 'tool', 'signs', 'solutions', 'setup', 'concept', 'formula', 'procedure', 'arithmetic')     # the ten math types of the list
# Mistakes this sheet teaches or uses on several questions that the list did not have on 2026-12-25. They travel in the
# tag file under new_mistakes, and the thread that keeps the skills map adds them to mistakes.json.
NEW_MISTAKES = [
    {'id': 'concept.two-solutions-for-two-lines', 'label': 'Chose two solutions for two lines',
     'what': 'Exactly two solutions was chosen for a system of two linear equations, as if two lines could meet at two points.',
     'check': 'Check how two lines can meet: at one point, at no point, or along the whole line. A linear system does not have exactly two solutions.'},
    {'id': 'setup.count-and-amount-mixed', 'label': 'Mixed a count and an amount in one equation',
     'what': 'In a system taken from words, the number of items was set equal to an expression in dollars, or the dollar total was set equal to a plain count.',
     'check': 'Check the units of each equation. The count equation ends with the number of items, and the value equation ends with the total amount.'},
    {'id': 'setup.rates-on-other-unknowns', 'label': 'Attached each rate to the other unknown',
     'what': 'In an equation taken from words, each price or rate multiplies the unknown that belongs to the other item.',
     'check': 'Check which price belongs to which unknown. Each term is the price of one item times how many of that item.'},
]
assert all(m[2] in LIST_TYPES or m[2].split('.')[0] in LIST_TYPES for m in MISTAKES.values())
assert {n['id'] for n in NEW_MISTAKES} <= {m[2] for m in MISTAKES.values()}, 'a proposed mistake no key uses'

# Difficulty, the writer's call (the tagging guide: easy is one idea used the way the lesson shows it; medium is two or
# three steps, or one twist on the lesson; hard is several ideas together, an unfamiliar form, or a choice that sits
# close to the answer). Q is the Quick Check of a worked step, F a Skill Practice question, X an Exit Ticket question.
# The practice and challenge questions carry "diff" in their own data, and a challenge question's extra reps are medium.
DIFFICULTY = {
    'easy': 'Q1 Q2 Q5 Q6 Q7 Q9 F1 F2 F3 F4 F5 F7 F8 F9 F16 F19 F20 F21 F22 F23 F25 F28 F30 F31 F35 F36 F37 F40 F42 X1',
    'medium': 'Q3 Q4 Q8 F6 F10 F11 F12 F13 F14 F15 F17 F18 F24 F26 F27 F29 F32 F33 F34 F38 F39 F41 F43 X2 X3',
}
DIFF_OF = {k: d for d, ks in DIFFICULTY.items() for k in ks.split()}
DIFF_WORD = {'Easy': 'easy', 'Medium': 'medium', 'Medium-hard': 'hard', 'Hard': 'hard'}
# The strategy keys of the skills map for the codes of series_links.QTAGS (a strategy sits beside the skill tag).
STRATEGY_OF = {'d1.3': 'desmos-intersection', 'd1.4': 'desmos-intersection', 'd1.5': 'desmos-slider', 'match': 'pattern-match', 'point': 'points-currency',
               'choices': 'backsolve', 'pick': 'pick-number'}


# ---------------------------------------------------------------- TAB 1: RULES
RULES = ''.join([
    r'''
<p class="ref-intro">A system of equations is a pair of equations that share the same two variables. A solution is a pair $(x, y)$ that makes both equations true, and on a graph it is the point where the two lines cross. Systems of linear equations come up often on the SAT, so this sheet gives them their own rules. Rules 1 and 2 are the two algebra methods: substitution and elimination. Rule 3 covers questions that ask for an expression such as $x + y$. Rule 4 is the graph and Desmos route. Rule 5 turns a word problem into a system. Rules 6 and 7 cover the number of solutions and the constants that control it. Rule 8 comes up less often: finding a constant from a known solution. As you practice, start by identifying the question type. Then decide whether Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Substitution: replace one variable', True,
         lead(r'Use substitution when one equation already has a variable alone, such as $y = 2x - 5$, or can get there in one step. Replace that variable in the other equation with the expression it equals. That leaves one equation with one variable.') +
         fbox(frow('when it fits', r'one equation reads $y = \ldots$ or $x = \ldots$'),
              frow('substitute', r'in the other equation, write the expression in parentheses in place of the variable'),
              frow('solve', r'the new equation has one variable. Solve it'),
              frow('go back', r'put that value into the equation with the variable alone to find the second value'),
              frow('check', r'the pair has to make both original equations true'),
              frow(r'both equations read $y = \ldots$', r'set the two expressions equal to each other')) +
         ex('A', r'$y = 2x - 5$ and $3x + 2y = 32$. Substitute: $3x + 2(2x - 5) = 32$. Distribute: $3x + 4x - 10 = 32$, so $7x = 42$ and $x = 6$. Go back: $y = 2(6) - 5 = 7$. The solution is $(6, 7)$. Check: $3(6) + 2(7) = 32$. ✓') +
         ex('B', r'$y = 3x - 8$ and $y = -2x + 7$. Both expressions equal $y$, so $3x - 8 = -2x + 7$. Then $5x = 15$, so $x = 3$ and $y = 3(3) - 8 = 1$. The solution is $(3, 1)$.') +
         ex('C', r'$x - 4y = 3$ and $2x + 3y = 28$. Add $4y$ to both sides of the first equation: $x = 4y + 3$. Substitute: $2(4y + 3) + 3y = 28$, so $11y + 6 = 28$ and $y = 2$. Then $x = 4(2) + 3 = 11$. The solution is $(11, 2)$.') +
         note(r'Keep the parentheses when you substitute. The number in front multiplies each term inside: $2(2x - 5)$ is $4x - 10$.')),
    rule(2, 'Elimination: add or subtract the equations', True,
         lead(r'Use elimination when both equations are lined up in the form $ax + by = c$. Add or subtract the equations so that one variable cancels. If no variable cancels yet, multiply one or both equations by a number first.') +
         fbox(frow('opposite coefficients', r'add the equations: $+3y$ and $-3y$ cancel'),
              frow('equal coefficients', r'subtract the equations: $5x$ and $5x$ cancel'),
              frow('no match yet', r'multiply one equation by a number so that one pair of coefficients matches'),
              frow('still no match', r'multiply both equations, each by its own number'),
              frow('multiply the whole equation', r'each term on both sides, including the constant'),
              frow('why it works', r'the two sides of an equation are equal, so adding them to the two sides of another equation keeps it balanced'),
              frow('finish', r'put the value you found into either original equation to get the other variable')) +
         ex('A', r'$2x + 3y = 12$ and $4x - 3y = 6$. The $y$ terms are opposites, so add:' + stack(('2x + 3y', '12'), ('4x - 3y', '6'), ('6x', '18'), '+') +
            r'So $x = 3$. Then $2(3) + 3y = 12$ gives $y = 2$. The solution is $(3, 2)$.') +
         ex('B', r'$5x + 2y = 26$ and $5x - y = 17$. The $x$ terms are equal, so subtract the second equation from the first:' + stack(('5x + 2y', '26'), ('5x - y', '17'), ('3y', '9'), '-') +
            r'The $y$ terms give $2y - (-y) = 3y$. So $y = 3$, and $5x + 2(3) = 26$ gives $x = 4$.') +
         ex('C', r'$3x + 2y = 4$ and $5x + 6y = 28$. Multiply the first equation by $3$ to get $9x + 6y = 12$. Now the $y$ terms are equal. Subtract the second equation: $4x = -16$, so $x = -4$. Then $3(-4) + 2y = 4$ gives $y = 8$.') +
         ex('D', r'$2x + 3y = 7$ and $3x - 4y = 19$. Multiply the first equation by $4$ and the second by $3$: $8x + 12y = 28$ and $9x - 12y = 57$. Add: $17x = 85$, so $x = 5$. Then $2(5) + 3y = 7$ gives $y = -1$.') +
         note(r'When you subtract an equation, each of its terms changes sign. One way to stay accurate: multiply that equation by $-1$ first, then add.')),
    rule(3, 'Solve for what the question asks', True,
         lead(r'Many SAT systems ask for an expression such as $x + y$ or $x - y$, not for $x$ or $y$ alone. Before you solve, check whether adding or subtracting the two equations gives that expression in one step. If it does not, solve for both variables and then build the expression.') +
         fbox(frow('add the equations', r'$4x + y = 17$ plus $x + 4y = 8$ gives $5x + 5y = 25$, so $x + y = 5$'),
              frow('subtract the equations', r'the same pair gives $3x - 3y = 9$, so $x - y = 3$'),
              frow('a multiple', r'once you know $x + y = 5$, you also know $2x + 2y = 10$ and $3x + 3y = 15$'),
              frow('only one variable', r'if the question asks only for $y$, eliminate $x$ and stop when you have $y$'),
              frow('choose a method', r'a variable alone: substitution. Both equations lined up: elimination. Awkward numbers: a graph in Desmos'),
              frow('last step', r'read the question again: $x$, $y$, the pair $(x, y)$, or an expression?')) +
         ex('A', r'$4x + y = 17$ and $x + 4y = 8$. What is $x + y$? Add the equations: $5x + 5y = 25$. Divide by $5$: $x + y = 5$. You do not need $x$ or $y$ alone.') +
         ex('B', r'$5x - 2y = 21$ and $2x + y = 12$. What is $x - y$? Subtract the second equation from the first: $3x - 3y = 9$, so $x - y = 3$.') +
         ex('C', r'$y = 4x - 1$ and $3x + y = 13$. What is $xy$? There is no shortcut here, so solve: $3x + (4x - 1) = 13$ gives $x = 2$, and $y = 4(2) - 1 = 7$. Then $xy = 14$.') +
         ex('D', r'$2x + 5y = 24$ and $2x - y = 12$. What is $y$? Subtract: $6y = 12$, so $y = 2$. The question asks only for $y$, so you can stop. The value of $x$ is $7$, and it may be among the answer choices, so check which variable the question names.') +
         note(r'After you get a number, read the last line of the question again. A system has several values that a question could ask for.')),
    rule(4, 'The crossing point: graphs and Desmos', True,
         lead(r'Each equation of a linear system graphs as a line. A point on a line makes that line&rsquo;s equation true, so the point where two lines cross makes both equations true. That point is the solution. A printed graph can show it, and Desmos can draw the graph for you.') +
         figrow('r4') +
         fbox(frow('the solution', r'the point $(x, y)$ where the two lines cross'),
              frow('in Desmos', r'type each equation the way it is printed. You do not need to solve for $y$ first'),
              frow('read the point', r'click where the lines cross. A gray dot appears with its coordinates'),
              frow('other letters', r'Desmos graphs equations in $x$ and $y$. Retype any other pair of letters as $x$ and $y$'),
              frow('large numbers', r'if you do not see a crossing point, zoom out. The lines may cross outside the window'),
              frow('check', r'substitute the point into both equations')) +
         ex('A', r'The graph shows $y = x + 1$ and $y = -2x + 7$. The lines cross at $(2, 3)$, so the solution is $x = 2$ and $y = 3$. Check: $3 = 2 + 1$ and $3 = -2(2) + 7$. ✓') +
         dz([{'x': r'5x - 3y = 19'}, {'x': r'2x + 7y = -17', 'see': 'click the point where the two lines cross'}]) +
         load_btn(['5x-3y=19', '2x+7y=-17'], 'Then click the point where the two lines cross.') +
         ex('B', r'$5x - 3y = 19$ and $2x + 7y = -17$. By hand, elimination needs two multipliers. In Desmos, type both equations and click the crossing point. The lines cross at $(2, -3)$. Check: $5(2) - 3(-3) = 19$ and $2(2) + 7(-3) = -17$. ✓') +
         ex('C', r'The same system, but the question asks for $x - y$. The crossing point gives $x = 2$ and $y = -3$, so $x - y = 2 - (-3) = 5$. Finding the point is only one step.') +
         ex('D', r'$y = 3x$ and $x + y = 20$. Substitution takes one line: $x + 3x = 20$, so $x = 5$. Use Desmos when it helps. For a system like this one, algebra may be quicker.') +
         note(r'When the gray dot shows a decimal such as $2.333$, the exact value may be a fraction such as $\dfrac{7}{3}$. Solving by hand gives the exact value. Move 3 of ' + D1_LINK + r' has more practice with intersections.'),
         dbadge(1, 3)),
    rule(5, 'From words to a system', True,
         lead(r'A word problem with two unknown amounts usually gives you two facts, and each fact becomes one equation. Most of the work is the translation. Name the two unknowns, then write one equation for each fact.') +
         fbox(frow('name the unknowns', r'say what each letter counts: $s$ is the number of small drinks, $l$ is the number of large drinks'),
              frow('the count equation', r'how many there are in all: $s + l = 46$'),
              frow('the value equation', r'(price of one) $\times$ (how many), added up: $3s + 5l = 178$'),
              frow('like with like', r'each equation adds one kind of thing: drinks with drinks, dollars with dollars'),
              frow('a comparison', r'“the length is $4$ more than twice the width” is $l = 2w + 4$'),
              frow('what a term means', r'in $3s + 5l = 178$, the term $5l$ is the dollars from large drinks, and $178$ is the total in dollars'),
              frow('answer the question', r'the question may ask for either unknown, so check which one before you answer')) +
         ex('A', r'A cafe sold $46$ drinks for a total of $\$178$. A small drink costs $\$3$ and a large drink costs $\$5$. With $s$ small drinks and $l$ large drinks: $s + l = 46$ and $3s + 5l = 178$. Substitute $s = 46 - l$: $3(46 - l) + 5l = 178$, so $138 + 2l = 178$ and $l = 20$. Then $s = 26$. Check: $3(26) + 5(20) = 178$. ✓') +
         ex('B', r'The length of a rectangle is $4$ more than twice its width, and its perimeter is $62$. The two facts are $l = 2w + 4$ and $2l + 2w = 62$. Substitute: $2(2w + 4) + 2w = 62$, so $6w + 8 = 62$ and $w = 9$. Then $l = 2(9) + 4 = 22$.') +
         ex('C', r'A store sells notebooks for $\$2.50$ each and binders for $\$4$ each. The system $x + y = 30$ and $2.5x + 4y = 96$ models an order of $x$ notebooks and $y$ binders. Here $x + y = 30$ says that the order has $30$ items, $4y$ is the dollars spent on binders, and $96$ is the total cost in dollars. The solution $(16, 14)$ means $16$ notebooks and $14$ binders.') +
         load_btn(['x+y=46', '3x+5y=178'], 'The cafe system from Example A, with $x$ for small drinks and $y$ for large drinks. Zoom out until you see the lines cross at $(26, 20)$.') +
         note(r'Many SAT questions stop at the translation: they ask which system models the situation, and no solving is needed. When you do solve, either algebra method works. So does a graph in Desmos, once you retype the system with $x$ and $y$. Move 3 of ' + D2_LINK + r' shows a way to keep the letters of the problem.'),
         dbadge(2, 3)),
    rule(6, 'One solution, no solution, or infinitely many', True,
         lead(r'Two lines in a plane can cross once, never meet, or be the same line. So a system of two linear equations has exactly one solution, no solution, or infinitely many solutions. Compare the slopes first. If the slopes are equal, compare the $y$-intercepts.') +
         figrow('r6a', 'r6b', 'r6c') +
         table(['The lines', 'Slopes and $y$-intercepts', 'Solutions', 'What the algebra gives'],
               [['cross at one point', 'different slopes', 'exactly one', r'one value, such as $x = 3$'],
                ['are parallel', r'equal slopes, different $y$-intercepts', 'none', r'a false statement, such as $0 = 5$'],
                ['are the same line', r'equal slopes, equal $y$-intercepts', 'infinitely many', r'a true statement, such as $0 = 0$']]) +
         fbox(frow('standard form', r'for $ax + by = c$ and $dx + ey = f$, compare the ratios $\dfrac{a}{d}$, $\dfrac{b}{e}$ and $\dfrac{c}{f}$'),
              frow('all three ratios equal', r'one equation is a multiple of the other: the same line, infinitely many solutions'),
              frow('first two equal, third different', r'parallel lines: no solution'),
              frow('first two different', r'the lines cross: exactly one solution'),
              frow('infinitely many', r'each point on the line is a solution. A point off the line is not'),
              frow('in Desmos', r'two lines that cross, two lines that never meet, or one line drawn on top of the other')) +
         ex('A', r'$y = 2x + 3$ and $y = 2x - 1$. The slopes are equal and the $y$-intercepts are different, so the lines are parallel and there is no solution. The algebra agrees: $2x + 3 = 2x - 1$ becomes $3 = -1$, which is false.') +
         ex('B', r'$x + 4y = 6$ and $3x + 12y = 18$. Multiply the first equation by $3$ and you get the second one. They are the same line, so there are infinitely many solutions.') +
         ex('C', r'$x + 4y = 6$ and $3x + 12y = 10$. The left side of the second equation is $3$ times the left side of the first, but $10$ is not $3 \times 6$. The lines are parallel: no solution.') +
         ex('D', r'$5x + 2y = 9$ and $3x - 2y = 7$. The ratios $\dfrac{5}{3}$ and $\dfrac{2}{-2}$ are different, so the slopes are different. The system has exactly one solution.') +
         load_btn(['x+4y=6', '3x+12y=10'], 'Example C in Desmos: two parallel lines. Change the $10$ to $18$ and the second line lands on the first.') +
         note(r'Equal slopes do not settle the question. They leave two cases, parallel lines or the same line, so compare the constants as well. Move 4 of ' + D1_LINK + r' has more practice with counting solutions on a graph.'),
         dbadge(1, 4)),
    rule(7, 'A constant that sets the number of solutions', True,
         lead(r'A harder question puts a constant such as $k$ in one equation and tells you how many solutions the system has. This is Rule 6 used backward: the number of solutions tells you how the coefficients have to match.') +
         fbox(frow('no solution', r'the $x$ and $y$ coefficients share one multiplier, and the constants do not'),
              frow('infinitely many solutions', r'all three share one multiplier: one equation is a multiple of the other'),
              frow('find the multiplier', r'divide a coefficient in the second equation by the matching coefficient in the first. Use a pair that has no unknown constant'),
              frow('apply it', r'multiply the other coefficient, or the constant, by the same multiplier'),
              frow('exactly one solution', r'the constant can be any value except the one that makes the slopes equal'),
              frow('slope-intercept form', r'no solution: equal slopes, different $y$-intercepts. Infinitely many: equal slopes, equal $y$-intercepts')) +
         ex('A', r'$3x + 2y = 8$ and $12x + ky = 5$ have no solution. From the $x$ terms, the multiplier is $12 \div 3 = 4$. So $k = 2 \times 4 = 8$. The constants confirm it: $8 \times 4 = 32$, which is not $5$, so the lines are parallel.') +
         dz([{'x': r'3x + 2y = 8'}, {'x': r'12x + ky = 5', 'see': 'click <em>add slider: k</em>'}, {'x': r'k = 8', 'see': 'drag until the two lines are parallel'}]) +
         load_btn(['3x+2y=8', '12x+ky=5', 'k=1'], 'Example A in Desmos. Drag the slider for $k$ until the lines look parallel, then confirm the value with the multiplier.') +
         ex('B', r'$8x - 6y = 14$ and $12x - 9y = c$ have infinitely many solutions. The multiplier is $12 \div 8 = \dfrac{3}{2}$, and $-6 \times \dfrac{3}{2} = -9$ agrees. So $c = 14 \times \dfrac{3}{2} = 21$.') +
         ex('C', r'$3x - 5y = 4$ and $ax + by = 12$ have infinitely many solutions. The constants give the multiplier: $12 \div 4 = 3$. So $a = 3 \times 3 = 9$ and $b = -5 \times 3 = -15$.') +
         ex('D', r'$y = 3x - 2$ and $6x - 2y = c$. Solve the second equation for $y$: $y = 3x - \dfrac{c}{2}$. The slopes are equal for each value of $c$. If $\dfrac{c}{2} = 2$, which means $c = 4$, the lines are the same: infinitely many solutions. For any other value of $c$, there is no solution.') +
         note(r'A slider shows roughly where the answer is, and the multiplier confirms it. Move 5 of ' + D1_LINK + r' has more practice with sliders.'),
         dbadge(1, 5)),
    rule(8, 'A constant from a known solution', False,
         lead(r'Sometimes a question gives you the solution, or part of it, and asks for a constant in one of the equations. A solution makes each equation of the system true. So substitute the point into the equation that has the constant, and solve for the constant. Each unknown constant needs one fact.') +
         fbox(frow('a full point', r'substitute $x$ and $y$ into the equation that has the constant'),
              frow('half a point', r'use the complete equation to find the missing coordinate, then substitute both'),
              frow('two constants', r'run the point through each equation that has a constant'),
              frow('the order', r'in $(4, 3)$, $x = 4$ and $y = 3$')) +
         ex('A', r'The solution of the system $2x + y = 11$ and $kx - 3y = 7$ is $(4, 3)$. Substitute into the second equation: $4k - 3(3) = 7$, so $4k = 16$ and $k = 4$. The first equation checks the point: $2(4) + 3 = 11$. ✓') +
         ex('B', r'The system $x + 2y = 13$ and $3x + cy = 7$ has a solution with $x = 5$. The first equation is complete, so use it first: $5 + 2y = 13$ gives $y = 4$. Then $3(5) + 4c = 7$, so $4c = -8$ and $c = -2$.') +
         ex('C', r'$(2, -1)$ is the solution of $ax + 3y = 5$ and $4x + by = 6$. First equation: $2a - 3 = 5$, so $a = 4$. Second equation: $8 - b = 6$, so $b = 2$.') +
         note(r'The same step finds a constant in a single equation: if the line $y = mx + 4$ passes through $(2, 10)$, then $10 = 2m + 4$ and $m = 3$.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'answering with the other variable', r'For $2x + 5y = 24$ and $2x - y = 12$, the solution is $x = 7$ and $y = 2$. If the question asks for $y$, the answer is $2$. Read the last line of the question again before you choose.'),
    mistake(2, 'substituting without parentheses', r'With $y = 2x - 5$, the term $2y$ becomes $2(2x - 5)$, which is $4x - 10$. Writing $2 \cdot 2x - 5$ leaves the $-5$ unmultiplied.'),
    mistake(3, 'substituting into the equation the expression came from', r'If you solve $x - 4y = 3$ for $x$ and put $x = 4y + 3$ back into $x - 4y = 3$, you get $3 = 3$ and learn nothing new. Substitute into the other equation.'),
    mistake(4, 'subtracting only some of the terms', r'$5x + 2y = 26$ minus $5x - y = 17$ gives $3y = 9$, because $2y - (-y) = 3y$. Subtracting $y$ where the equation has $-y$ gives $y = 9$, which does not check.'),
    mistake(5, 'multiplying only one side of an equation', r'$3$ times $3x + 2y = 4$ is $9x + 6y = 12$. If the right side stays $4$, the new equation is a different line.'),
    mistake(6, 'reading the point backward', r'A crossing point of $(2, -3)$ means $x = 2$ and $y = -3$. The $x$-value comes first.'),
    mistake(7, 'mixing counts and amounts in one equation', r'For $46$ drinks worth $\$178$, the equations are $s + l = 46$ and $3s + 5l = 178$. An equation such as $3s + 5l = 46$ sets dollars equal to a number of drinks.'),
    mistake(8, 'deciding on no solution from equal slopes alone', r'$x + 4y = 6$ and $3x + 12y = 18$ have equal slopes, but they are the same line, so they have infinitely many solutions. Compare the constants before you decide.'),
    mistake(9, 'reading “infinitely many” as “any point”', r'For $x + 4y = 6$ and $3x + 12y = 18$, the solutions are the points on the line $x + 4y = 6$. The point $(0, 0)$ is not a solution, because $0 + 4(0)$ is not $6$.'),
    mistake(10, 'matching the size of a coefficient but not its sign', r'For $5x - 2y = 7$ and $kx + 6y = 11$ to have no solution, the multiplier is $6 \div (-2) = -3$, so $k = -15$. With $k = 15$, the lines cross.'),
    mistake(11, 'using the multiplier upside down', r'For $8x - 6y = 14$ and $12x - 9y = c$, the multiplier from the first equation to the second is $\dfrac{3}{2}$, so $c = 21$. Multiplying by $\dfrac{2}{3}$ would give $\dfrac{28}{3}$.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Substitution", "skill": "system-solve-substitution",
  "rule": r"one variable alone &nbsp;·&nbsp; substitute it, in parentheses, into the other equation",
  "say": r"Look for an equation that already reads $y = \ldots$ or $x = \ldots$. That expression can stand in for the variable in the other equation. Keep it in parentheses, so that the number in front multiplies each term.",
  "prob": r"$$y = 3x - 4$$ $$2x + 5y = 31$$ What is the solution $(x, y)$ to the system of equations above?",
  "sol": r"<strong>Given:</strong> the first equation has $y$ alone.<br><strong>Step 1: substitute.</strong> $2x + 5(3x - 4) = 31$<br><strong>Step 2: distribute and solve.</strong> $2x + 15x - 20 = 31$, so $17x = 51$ and $x = 3$.<br><strong>Step 3: go back.</strong> $y = 3(3) - 4 = 5$.<br><strong>Answer:</strong> $(3, 5)$.<br><strong>Check:</strong> $2(3) + 5(5) = 31$. ✓",
  "trap": r"Writing $2x + 15x - 4 = 31$. The $5$ multiplies both terms of $3x - 4$, so the constant becomes $-20$.",
  "micro": {"q": r"If $x = 2y + 1$ and $3x - 4y = 11$, then $y =$", "accept": ["4"],
            "miss": [miss('other-variable', 9), miss('partial-distribute', 5)],
            "exp": r"Substitute: $3(2y + 1) - 4y = 11$. Then $6y + 3 - 4y = 11$, so $2y = 8$ and $y = 4$."}},
 {"ess": True, "name": "Rule 2: Elimination", "skill": "system-solve-elimination",
  "rule": r"opposite coefficients: add &nbsp;·&nbsp; equal coefficients: subtract",
  "say": r"Line the equations up and look at the coefficients. If one variable has the same coefficient in both equations, subtracting removes it. If the coefficients are opposites, adding removes it.",
  "prob": r"$$4x + 3y = 30$$ $$4x - 5y = 14$$ What is the solution $(x, y)$ to the system of equations above?",
  "sol": r"<strong>Given:</strong> both equations have $4x$.<br><strong>Step 1: subtract the second equation from the first.</strong>" + stack(('4x + 3y', '30'), ('4x - 5y', '14'), ('8y', '16'), '-') +
         r"<strong>Step 2: solve.</strong> $y = 2$.<br><strong>Step 3: go back.</strong> $4x + 3(2) = 30$, so $4x = 24$ and $x = 6$.<br><strong>Answer:</strong> $(6, 2)$.<br><strong>Check:</strong> $4(6) - 5(2) = 14$. ✓",
  "trap": r"Getting $-2y = 16$ from the subtraction. Subtracting $-5y$ adds $5y$: $3y - (-5y) = 8y$.",
  "micro": {"q": r"If $7x + 2y = 26$ and $3x - 2y = 14$, then $x =$", "accept": ["4"],
            "miss": [miss('other-variable', -1)],
            "exp": r"The $y$ terms are opposites, so add: $10x = 40$, and $x = 4$."}},
 {"ess": True, "name": "Rule 2, continued: multiply first", "skill": "system-elimination-multiply-first",
  "rule": r"no matching coefficients: multiply one or both equations, then add or subtract",
  "say": r"When no variable is ready to cancel, choose one to eliminate and make its coefficients match. Multiply each equation by the number that gets you there, on both sides.",
  "prob": r"$$5x + 3y = 5$$ $$3x - 4y = -26$$ What is the solution $(x, y)$ to the system of equations above?",
  "sol": r"<strong>Given:</strong> no pair of coefficients matches yet. The $y$ coefficients are $3$ and $-4$, and both divide $12$.<br><strong>Step 1: multiply.</strong> The first equation times $4$ is $20x + 12y = 20$. The second equation times $3$ is $9x - 12y = -78$.<br><strong>Step 2: add.</strong>" +
         stack(('20x + 12y', '20'), ('9x - 12y', '-78'), ('29x', '-58'), '+') +
         r"<strong>Step 3: solve.</strong> $x = -2$.<br><strong>Step 4: go back.</strong> $5(-2) + 3y = 5$, so $3y = 15$ and $y = 5$.<br><strong>Answer:</strong> $(-2, 5)$.<br><strong>Check:</strong> $3(-2) - 4(5) = -26$. ✓",
  "trap": r"Multiplying only the left side. If the first equation becomes $20x + 12y = 5$, it is no longer the same line.",
  "micro": {"q": r"If $3x + 2y = 11$ and $5x - 6y = 37$, then $x =$", "accept": ["5"],
            "miss": [miss('other-variable', -2), miss('multiply-one-side', '24/7')],
            "exp": r"Multiply the first equation by $3$: $9x + 6y = 33$. Add the second equation: $14x = 70$, so $x = 5$."}},
 {"ess": True, "name": "Rule 3: Solve for what the question asks", "skill": "system-solve-for-an-expression",
  "rule": r"asked for $x + y$ or $x - y$? &nbsp;·&nbsp; try adding or subtracting the equations first",
  "say": r"Read the question before you choose a method. If it asks for an expression, look at what the sum and the difference of the two equations give you. One of them is often a multiple of the expression you need.",
  "prob": r"$$5x + 2y = 31$$ $$2x + 5y = 18$$ If $(x, y)$ is the solution to the system of equations above, what is the value of $x + y$?",
  "sol": r"<strong>Given:</strong> the question asks for $x + y$, not for $x$ or $y$.<br><strong>Step 1: add the equations.</strong>" + stack(('5x + 2y', '31'), ('2x + 5y', '18'), ('7x + 7y', '49'), '+') +
         r"<strong>Step 2: divide by $7$.</strong> $x + y = 7$.<br><strong>Answer:</strong> $7$.<br><strong>Check:</strong> solving the system gives $x = \dfrac{17}{3}$ and $y = \dfrac{4}{3}$, and $\dfrac{17}{3} + \dfrac{4}{3} = 7$. ✓",
  "trap": r"Solving for $x$ and $y$ one at a time. That works, but here both values are fractions, and the direct route takes two lines.",
  "micro": {"q": r"If $3x - y = 14$ and $x - 3y = 2$, then $x - y =$", "accept": ["4"],
            "miss": [miss('unfinished', 16), miss('other-expression', 6), miss('variable-not-expression', 5, 1)],
            "exp": r"Add the equations: $4x - 4y = 16$. Divide by $4$: $x - y = 4$."}},
 {"ess": True, "name": "Rule 4: The crossing point", "fig": "s5", "skill": "system-solve-by-graph",
  "rule": r"the solution is the point where the lines cross &nbsp;·&nbsp; read it as $(x, y)$",
  "say": r"On a graph, solving a system means finding one point. Follow each line to the place where they meet, read the $x$-value first and the $y$-value second, and then check the point in both equations.",
  "prob": r"The lines $y = 3x - 5$ and $x - 3y = -9$ are graphed in the $xy$-plane above. What is the solution $(x, y)$ to the system?",
  "sol": r"<strong>Given:</strong> the graphs of both equations.<br><strong>Step 1: find the crossing point.</strong> The lines meet $3$ units to the right of the $y$-axis and $4$ units above the $x$-axis.<br><strong>Step 2: write it as a pair.</strong> $(3, 4)$<br><strong>Answer:</strong> $(3, 4)$.<br><strong>Check:</strong> $4 = 3(3) - 5$ and $3 - 3(4) = -9$. ✓",
  "trap": r"Writing the point as $(4, 3)$. The first number is the $x$-value, which you read along the horizontal axis.",
  "micro": {"mc": True, "q": r"In Desmos, the lines $y = 3x - 2$ and $y = -x + 6$ cross at one point. Which point is it?",
            "opts": [r"$(4, 2)$", r"$(0, 6)$", r"$(2, 4)$", r"$(0, -2)$"], "correct": 2,
            "mt": ['swap-coordinates', 'intercept-for-solution', None, 'intercept-for-solution'],
            "exp": r"Set the expressions equal: $3x - 2 = -x + 6$ gives $4x = 8$, so $x = 2$ and $y = 4$. The points $(0, 6)$ and $(0, -2)$ are $y$-intercepts."}},
 {"ess": True, "name": "Rule 5: From words to a system", "skill": "system-from-words",
  "rule": r"two unknowns, two facts &nbsp;·&nbsp; a count equation and a value equation",
  "say": r"Start by writing down what each letter counts. Then turn each fact into its own equation: one for how many items there are, one for what they are worth.",
  "prob": r"A food truck sold $60$ tacos and burritos in one evening for a total of $\$306$. A taco costs $\$4$ and a burrito costs $\$7$. How many burritos did the truck sell?",
  "sol": r"<strong>Given:</strong> $60$ items, $\$306$ in all, $\$4$ for a taco, $\$7$ for a burrito. Let $t$ be the number of tacos and $b$ the number of burritos.<br><strong>Step 1: the count equation.</strong> $t + b = 60$<br><strong>Step 2: the value equation.</strong> $4t + 7b = 306$<br><strong>Step 3: substitute $t = 60 - b$.</strong> $4(60 - b) + 7b = 306$, so $240 + 3b = 306$ and $b = 22$.<br><strong>Answer:</strong> $22$ burritos.<br><strong>Check:</strong> $t = 38$, and $4(38) + 7(22) = 306$. ✓",
  "trap": r"Answering $38$, the number of tacos. The question asks for burritos, so check which unknown your last line gives.",
  "micro": {"mc": True, "q": r"A club sold $x$ adult tickets at $\$9$ each and $y$ student tickets at $\$5$ each. It sold $75$ tickets for a total of $\$515$. Which system models this?",
            "opts": [r"$x + y = 515$ and $9x + 5y = 75$", r"$x + y = 75$ and $9x + 5y = 515$", r"$x + y = 75$ and $5x + 9y = 515$", r"$x + y = 75$ and $14(x + y) = 515$"], "correct": 1,
            "mt": ['swap-totals', None, 'swap-rates', 'combined-rates'],
            "exp": r"The count equation is $x + y = 75$. The value equation multiplies each price by its number of tickets: $9x + 5y = 515$."}},
 {"ess": True, "name": "Rule 6: One solution, no solution, or infinitely many", "skill": "system-solution-count-from-equations",
  "rule": r"different slopes: one solution &nbsp;·&nbsp; equal slopes: compare the $y$-intercepts",
  "say": r"Put both equations in the same form so that you can compare them. Then ask two questions in order: are the slopes equal, and if so, are the $y$-intercepts equal?",
  "prob": r"$$y = \dfrac{3}{4}x - 2$$ $$3x - 4y = 12$$ How many solutions does the system of equations above have?",
  "sol": r"<strong>Given:</strong> one equation in slope-intercept form and one in standard form.<br><strong>Step 1: solve the second equation for $y$.</strong> $-4y = -3x + 12$, so $y = \dfrac{3}{4}x - 3$.<br><strong>Step 2: compare the slopes.</strong> Both are $\dfrac{3}{4}$.<br><strong>Step 3: compare the $y$-intercepts.</strong> They are $-2$ and $-3$, which are different.<br><strong>Answer:</strong> the lines are parallel, so the system has no solution.<br><strong>Check:</strong> substitute the first equation into the second. $3x - 4\left(\dfrac{3}{4}x - 2\right) = 12$ becomes $8 = 12$, which is false. ✓",
  "trap": r"Assuming one solution because the two equations look different. The form can hide equal slopes, so rewrite one equation before you compare.",
  "micro": {"mc": True, "q": r"How many solutions does the system $2x + 5y = 8$ and $6x + 15y = 24$ have?",
            "opts": ["Zero", "Exactly one", "Exactly two", "Infinitely many"], "correct": 3,
            "mt": ['same-slope-no-solution', 'one-for-special-case', 'two-lines-two-points', None],
            "exp": r"Multiply the first equation by $3$: $6x + 15y = 24$, which is the second equation. The two equations describe the same line, so there are infinitely many solutions."}},
 {"ess": True, "name": "Rule 7: A constant that sets the number of solutions", "skill": "system-find-constant-no-solution",
  "rule": r"no solution: the $x$ and $y$ coefficients share a multiplier, the constants do not",
  "say": r"Find the multiplier from the pair of coefficients that has no unknown in it. Apply the same multiplier to the pair that does. Then look at the constants to confirm which case you have.",
  "prob": r"$$5x - 2y = 7$$ $$kx + 6y = 11$$ In the system of equations above, $k$ is a constant. If the system has no solution, what is the value of $k$?",
  "sol": r"<strong>Given:</strong> no solution, so the lines are parallel.<br><strong>Step 1: find the multiplier from the $y$ terms.</strong> $6 \div (-2) = -3$<br><strong>Step 2: apply it to the $x$ term.</strong> $k = 5 \times (-3) = -15$<br><strong>Step 3: confirm with the constants.</strong> $7 \times (-3) = -21$, which is not $11$. The lines are parallel and not the same line.<br><strong>Answer:</strong> $k = -15$.<br><strong>Check:</strong> the slopes are $\dfrac{5}{2}$ and $\dfrac{15}{6}$, and $\dfrac{15}{6} = \dfrac{5}{2}$. ✓",
  "trap": r"Answering $15$. The $y$ coefficients $-2$ and $6$ have opposite signs, so the multiplier is negative, and the $x$ coefficients have opposite signs too.",
  "micro": {"q": r"The system $4x + 10y = 6$ and $6x + 15y = c$ has infinitely many solutions. Then $c =$", "accept": ["9"], "skill": "system-find-constant-infinite-solutions",
            "miss": [miss('multiplier-upside-down', 4), miss('add-not-multiply', 8, 11)],
            "exp": r"The multiplier is $6 \div 4 = \dfrac{3}{2}$, and $10 \times \dfrac{3}{2} = 15$ agrees. So $c = 6 \times \dfrac{3}{2} = 9$."}},
 {"ess": False, "name": "Rule 8: A constant from a known solution", "skill": "system-find-constant-from-solution",
  "rule": r"a solution makes each equation true &nbsp;·&nbsp; substitute the point, then solve for the constant",
  "say": r"When the question tells you the solution, use it. If you have only one coordinate, the equation with no unknown constant gives you the other one. Then the point goes into the equation that has the constant.",
  "prob": r"$$3x - 2y = 16$$ $$ax + 5y = 2$$ In the system of equations above, $a$ is a constant. The solution to the system is $(4, y)$. What is the value of $a$?",
  "sol": r"<strong>Given:</strong> the solution has $x = 4$. The first equation has no unknown constant.<br><strong>Step 1: find $y$ from the first equation.</strong> $3(4) - 2y = 16$, so $-2y = 4$ and $y = -2$.<br><strong>Step 2: run the point $(4, -2)$ through the second equation.</strong> $4a + 5(-2) = 2$<br><strong>Step 3: solve.</strong> $4a = 12$, so $a = 3$.<br><strong>Answer:</strong> $a = 3$.<br><strong>Check:</strong> with $a = 3$, the second equation is $3x + 5y = 2$, and $3(4) + 5(-2) = 2$. ✓",
  "trap": r"Trying to solve for $a$ with $x = 4$ alone. The second equation still has two unknowns, $a$ and $y$, until the first equation gives you $y$.",
  "micro": {"q": r"$(3, 2)$ is the solution of the system $x + 4y = 11$ and $kx - 5y = 8$. Then $k =$", "accept": ["6"],
            "miss": [miss('swap-coordinates', '23/2'), miss('move-term', '-2/3')],
            "exp": r"Substitute $x = 3$ and $y = 2$: $3k - 10 = 8$, so $3k = 18$ and $k = 6$. The first equation checks the point: $3 + 4(2) = 11$."}},
]
LAST_STARRED_STEP_INDEX = 7  # 0-based index of the last starred step (Rule 7)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
SUB, ELIM, MULT, EXPR, CHOOSE, GRAPH = ('system-solve-substitution', 'system-solve-elimination', 'system-elimination-multiply-first',
                                        'system-solve-for-an-expression', 'system-choose-method', 'system-solve-by-graph')
WORDS, MEANS, LINEW, LINEM = 'system-from-words', 'system-interpret-solution', 'line-equation-from-words', 'line-equation-interpret'
CHECKPT = 'system-check-point'
COUNT, COUNTG, NOSOL, INF, POINT = ('system-solution-count-from-equations', 'system-solution-count-from-graph', 'system-find-constant-no-solution',
                                    'system-find-constant-infinite-solutions', 'system-find-constant-from-solution')
FLUENCY = [
 {"sec": "A. Substitution", "items": [
   {"skill": SUB, "q": r"If $y = 4x$ and $x + y = 30$, then $x =$", "accept": ["6"], "miss": [miss('other-variable', 24)],
    "exp": r"Substitute: $x + 4x = 30$, so $5x = 30$ and $x = 6$."},
   {"skill": SUB, "q": r"If $y = x + 5$ and $2x + y = 20$, then $x =$", "accept": ["5"], "miss": [miss('other-variable', 10), miss('move-term', '25/3')],
    "exp": r"Substitute: $2x + (x + 5) = 20$, so $3x = 15$ and $x = 5$."},
   {"skill": SUB, "q": r"If $x = 3y - 2$ and $2x + y = 17$, then $y =$", "accept": ["3"], "miss": [miss('other-variable', 7), miss('partial-distribute', '19/7')],
    "exp": r"Substitute: $2(3y - 2) + y = 17$. Then $7y - 4 = 17$, so $y = 3$."},
   {"skill": SUB, "q": r"If $y = 2x - 9$ and $y = -3x + 11$, then $x =$", "accept": ["4"], "miss": [miss('other-variable', -1), miss('move-term', '2/5')],
    "exp": r"Set the expressions equal: $2x - 9 = -3x + 11$. Then $5x = 20$, so $x = 4$."},
   {"skill": SUB, "mc": True, "q": r"$y = 5 - 2x$ and $3x - 2y = 11$. Which equation do you get when you substitute for $y$?",
    "opts": [r"$3x - 2 \cdot 5 - 2x = 11$", r"$3(5 - 2x) - 2y = 11$", r"$3x - 2(5 - 2x) = 11$", r"$3x + 2(5 - 2x) = 11$"], "correct": 2,
    "mt": ['partial-distribute', 'substitute-other-variable', None, 'distribute-negative'],
    "exp": r"Replace $y$ with $(5 - 2x)$ and keep the parentheses: $3x - 2(5 - 2x) = 11$. This simplifies to $7x - 10 = 11$, so $x = 3$."},
   {"skill": SUB, "q": r"If $x - 2y = 4$ and $3x + y = 33$, then $x =$", "accept": ["10"], "miss": [miss('other-variable', 3)],
    "exp": r"Solve the first equation for $x$: $x = 2y + 4$. Substitute: $3(2y + 4) + y = 33$, so $7y = 21$ and $y = 3$. Then $x = 2(3) + 4 = 10$."},
 ]},
 {"sec": "B. Elimination", "items": [
   {"skill": ELIM, "q": r"If $x + y = 12$ and $x - y = 4$, then $x =$", "accept": ["8"], "miss": [miss('other-variable', 4)],
    "exp": r"Add the equations: $2x = 16$, so $x = 8$."},
   {"skill": ELIM, "q": r"If $3x + 2y = 18$ and $5x - 2y = 14$, then $x =$", "accept": ["4"], "miss": [miss('other-variable', 3)],
    "exp": r"The $y$ terms are opposites, so add: $8x = 32$, and $x = 4$."},
   {"skill": ELIM, "q": r"If $6x + 5y = 28$ and $6x + y = 20$, then $y =$", "accept": ["2"], "miss": [miss('other-variable', 3), miss('subtract-equations', '4/3')],
    "exp": r"The $x$ terms are equal, so subtract: $4y = 8$, and $y = 2$."},
   {"skill": ELIM, "q": r"If $2x - 3y = 4$ and $2x + 5y = 36$, then $y =$", "accept": ["4"], "miss": [miss('other-variable', 8), miss('subtract-negative-term', 16)],
    "exp": r"Subtract the first equation from the second. The $y$ terms give $5y - (-3y) = 8y$, and the constants give $36 - 4 = 32$. So $8y = 32$, and $y = 4$."},
   {"skill": MULT, "q": r"If $x + 3y = 11$ and $4x - y = 18$, then $x =$", "accept": ["5"], "miss": [miss('other-variable', 2), miss('multiply-one-side', '29/13')],
    "exp": r"Multiply the second equation by $3$: $12x - 3y = 54$. Add the first equation: $13x = 65$, so $x = 5$."},
   {"skill": MULT, "q": r"If $3x + 4y = 5$ and $2x + 3y = 2$, then $y =$", "accept": ["-4"], "miss": [miss('other-variable', 7), miss('dropped-negative', 4)],
    "exp": r"Multiply the first equation by $2$ and the second by $3$: $6x + 8y = 10$ and $6x + 9y = 6$. Subtract the first of these from the second: $y = -4$."},
   {"skill": MULT, "mc": True, "q": r"To eliminate $x$ from $4x + 3y = 10$ and $6x - 5y = 34$, multiply",
    "opts": [r"the first equation by $5$ and the second by $3$", r"the first equation by $3$ and the second by $2$", r"the first equation by $2$ and the second by $3$", r"the first equation by $4$ and the second by $6$"], "correct": 1,
    "mt": ['other-variable', None, 'multipliers-no-match', 'multipliers-no-match'],
    "exp": r"$3$ times the first equation and $2$ times the second both start with $12x$, so subtracting removes $x$. Multiplying by $5$ and by $3$ would line up the $y$ terms instead."},
 ]},
 {"sec": "C. Solve for what the question asks", "items": [
   {"skill": EXPR, "q": r"If $2x + 3y = 13$ and $3x + 2y = 22$, then $x + y =$", "accept": ["7"], "miss": [miss('unfinished', 35), miss('other-expression', 9)],
    "exp": r"Add the equations: $5x + 5y = 35$. Divide by $5$: $x + y = 7$."},
   {"skill": EXPR, "q": r"If $5x + y = 23$ and $x + 5y = 7$, then $x - y =$", "accept": ["4"], "miss": [miss('unfinished', 16), miss('other-expression', 5)],
    "exp": r"Subtract the second equation from the first: $4x - 4y = 16$. Divide by $4$: $x - y = 4$."},
   {"skill": EXPR, "q": r"If $4x - 3y = 11$ and $x + 3y = 9$, then $5x =$", "accept": ["20"], "miss": [miss('variable-not-expression', 4)],
    "exp": r"Add the equations: the $y$ terms cancel, and $5x = 20$. The question asks for $5x$, so stop there."},
   {"skill": EXPR, "q": r"If $x + 2y = 9$ and $3x + 2y = 19$, then $2x + 2y =$", "accept": ["14"], "miss": [miss('unfinished', 28), miss('other-expression', 7)],
    "exp": r"Add the equations: $4x + 4y = 28$. Divide by $2$: $2x + 2y = 14$."},
   {"skill": EXPR, "q": r"If $y = 6 - x$ and $5x + 2y = 24$, then $xy =$", "accept": ["8"], "miss": [miss('variable-not-expression', 4, 2), miss('other-expression', 6)],
    "exp": r"Substitute: $5x + 2(6 - x) = 24$, so $3x = 12$ and $x = 4$. Then $y = 2$, and $xy = 8$."},
   {"skill": CHOOSE, "mc": True, "q": r"For the system $3x + 2y = 12$ and $5x - 2y = 4$, which step removes a variable right away?",
    "opts": ["Subtract the second equation from the first", r"Multiply the first equation by $5$", "Add the two equations", r"Substitute $12 - 3x$ for $y$"], "correct": 2,
    "mt": ['add-vs-subtract', 'multipliers-no-match', None, 'isolate-incomplete'],
    "exp": r"The $y$ terms are $2y$ and $-2y$. Adding the equations cancels them and leaves $8x = 16$."},
 ]},
 {"sec": "D. The crossing point", "items": [
   {"skill": GRAPH, "fig": "f_d1", "q": r"The graph shows the two lines of a system. If $(x, y)$ is the solution, then $x =$", "accept": ["-1"],
    "miss": [miss('other-variable', 2), miss('dropped-negative', 1)],
    "exp": r"The lines cross at $(-1, 2)$, so $x = -1$ and $y = 2$."},
   {"skill": GRAPH, "q": r"The lines $2x + y = 11$ and $x - y = 4$ cross at $(5, 1)$. The value of $3x - y$ at that point is", "accept": ["14"],
    "miss": [miss('swap-coordinates', -2), miss('variable-not-expression', 5, 1)],
    "exp": r"$x = 5$ and $y = 1$, so $3x - y = 15 - 1 = 14$."},
   {"skill": CHECKPT, "mc": True, "q": r"Which point is the solution of the system $x + y = 7$ and $2x - y = 8$?",
    "opts": [r"$(2, 5)$", r"$(4, 0)$", r"$(3, 4)$", r"$(5, 2)$"], "correct": 3,
    "mt": ['swap-coordinates', 'point-one-equation', 'point-one-equation', None],
    "exp": r"$(5, 2)$ makes both equations true: $5 + 2 = 7$ and $2(5) - 2 = 8$. The points $(4, 0)$ and $(3, 4)$ each fit only one equation."},
   {"skill": GRAPH, "q": r"In Desmos, the lines $y = \dfrac{1}{2}x + 3$ and $y = -x + 9$ cross at the point $(x, y)$. Then $y =$", "accept": ["5"],
    "miss": [miss('other-variable', 4)],
    "exp": r"The lines cross at $(4, 5)$. By hand: $\dfrac{1}{2}x + 3 = -x + 9$ gives $\dfrac{3}{2}x = 6$, so $x = 4$ and $y = 5$."},
   {"skill": CHECKPT, "mc": True, "q": r"Which system has the solution $(2, -1)$?",
    "opts": [r"$x + y = 1$ and $3x + y = 7$", r"$x + y = 1$ and $3x - y = 7$", r"$x - y = 1$ and $3x - y = 7$", r"$x + y = 3$ and $3x - y = 5$"], "correct": 1,
    "mt": ['point-one-equation', None, 'point-one-equation', 'dropped-negative'],
    "exp": r"Substitute $x = 2$ and $y = -1$ into each equation. $2 + (-1) = 1$ and $3(2) - (-1) = 7$ are both true."},
 ]},
 {"sec": "E. From words to a system", "items": [
   {"skill": LINEW, "mc": True, "q": r"Pencils cost $\$2$ each and notebooks cost $\$5$ each. Jo spends $\$40$ on $p$ pencils and $n$ notebooks. Which equation models this?",
    "opts": [r"$5p + 2n = 40$", r"$p + n = 40$", r"$7(p + n) = 40$", r"$2p + 5n = 40$"], "correct": 3,
    "mt": ['swap-rates', 'count-for-value', 'combined-rates', None],
    "exp": r"Each term is a price times a number of items: $2p$ dollars for pencils and $5n$ dollars for notebooks. Together they make $40$ dollars."},
   {"skill": WORDS, "q": r"Two numbers have a sum of $41$ and a difference of $9$. The larger number is", "accept": ["25"], "miss": [miss('other-variable', 16)],
    "exp": r"$x + y = 41$ and $x - y = 9$. Add: $2x = 50$, so the larger number is $25$. The smaller one is $16$."},
   {"skill": WORDS, "q": r"A farm stand sold $30$ baskets, small ones for $\$6$ and large ones for $\$10$. The total was $\$228$. The number of large baskets was", "accept": ["12"],
    "miss": [miss('other-variable', 18)],
    "exp": r"$s + l = 30$ and $6s + 10l = 228$. Substitute $s = 30 - l$: $180 + 4l = 228$, so $l = 12$."},
   {"skill": LINEM, "mc": True, "q": r"The equation $9a + 4c = 510$ models one day of ticket sales: $a$ adult tickets at $\$9$ each and $c$ child tickets at $\$4$ each. What does $4c$ represent?",
    "opts": ["The number of child tickets sold", "The dollars from child tickets", "The price of one child ticket", "The dollars from all tickets"], "correct": 1,
    "mt": ['term-meaning', None, 'term-meaning', 'term-meaning'],
    "exp": r"$4$ dollars for each ticket times $c$ tickets gives the dollars from child tickets."},
   {"skill": WORDS, "q": r"A rectangle has a perimeter of $46$. Its length is $5$ more than its width. The length is", "accept": ["14"], "miss": [miss('other-variable', 9)],
    "exp": r"$2l + 2w = 46$ and $l = w + 5$. Substitute: $2(w + 5) + 2w = 46$, so $4w = 36$ and $w = 9$. Then $l = 14$."},
   {"skill": MEANS, "mc": True, "q": r"A gym sold $x$ day passes at $\$15$ each and $y$ week passes at $\$40$ each. The system $x + y = 50$ and $15x + 40y = 1{,}250$ has the solution $(30, 20)$. What does the solution mean?",
    "opts": [r"The gym sold $30$ week passes and $20$ day passes.", r"The gym earned $\$30$ from day passes and $\$20$ from week passes.", r"The gym sold $30$ day passes and $20$ week passes.", r"A day pass costs $\$30$ and a week pass costs $\$20$."], "correct": 2,
    "mt": ['swap-coordinates', 'solution-meaning', None, 'solution-meaning'],
    "exp": r"$x$ counts day passes and $y$ counts week passes, so $(30, 20)$ means $30$ day passes and $20$ week passes. Check: $15(30) + 40(20) = 1{,}250$."},
 ]},
 {"sec": "F. How many solutions", "items": [
   {"skill": COUNT, "mc": True, "q": r"How many solutions does the system $y = 3x + 2$ and $y = 3x - 5$ have?",
    "opts": ["Exactly one", "None", "Infinitely many", "Exactly two"], "correct": 1,
    "mt": ['one-for-special-case', None, 'infinite-vs-none', 'two-lines-two-points'],
    "exp": r"The slopes are equal and the $y$-intercepts are different, so the lines are parallel. There is no solution."},
   {"skill": COUNT, "mc": True, "q": r"How many solutions does the system $2x + y = 7$ and $6x + 3y = 21$ have?",
    "opts": ["Infinitely many", "None", "Exactly one", "Exactly two"], "correct": 0,
    "mt": [None, 'same-slope-no-solution', 'one-for-special-case', 'two-lines-two-points'],
    "exp": r"$3$ times the first equation is the second equation. They are the same line, so there are infinitely many solutions."},
   {"skill": COUNT, "mc": True, "q": r"How many solutions does the system $8x - 2y = 10$ and $4x - y = 3$ have?",
    "opts": ["Exactly one", "Exactly two", "None", "Infinitely many"], "correct": 2,
    "mt": ['one-for-special-case', 'two-lines-two-points', None, 'infinite-vs-none'],
    "exp": r"$2$ times the second equation is $8x - 2y = 6$. The left side matches the first equation, but $6$ is not $10$. The lines are parallel: no solution."},
   {"skill": COUNT, "mc": True, "q": r"How many solutions does the system $3x + 2y = 12$ and $2x + 3y = 12$ have?",
    "opts": ["None", "Exactly one", "Infinitely many", "Exactly two"], "correct": 1,
    "mt": ['special-case-for-one', None, 'special-case-for-one', 'two-lines-two-points'],
    "exp": r"The ratios $\dfrac{3}{2}$ and $\dfrac{2}{3}$ are different, so the slopes are different. The lines cross once: exactly one solution."},
   {"skill": COUNTG, "mc": True, "fig": "f_f5", "q": r"The graph shows the two lines of a system. How many solutions does the system have?",
    "opts": ["None", "Exactly one", "Exactly two", "Infinitely many"], "correct": 0,
    "mt": [None, 'one-for-special-case', 'two-lines-two-points', 'infinite-vs-none'],
    "exp": r"The lines are parallel, so they never cross. The system has no solution."},
   {"skill": COUNTG, "mc": True, "q": r"In Desmos, the two equations of a system draw the same line: the second graph lies on top of the first. How many solutions does the system have?",
    "opts": ["Exactly one", "Exactly two", "None", "Infinitely many"], "correct": 3,
    "mt": ['one-for-special-case', 'two-lines-two-points', 'infinite-vs-none', None],
    "exp": r"Each point on that line makes both equations true, so there are infinitely many solutions."},
 ]},
 {"sec": "G. Finding a constant", "items": [
   {"skill": NOSOL, "q": r"The system $y = -3x + 7$ and $y = mx - 2$ has no solution. Then $m =$", "accept": ["-3"],
    "miss": [miss('perpendicular-for-parallel', '1/3'), miss('dropped-negative', 3)],
    "exp": r"No solution means parallel lines, so the slopes are equal: $m = -3$. The $y$-intercepts, $7$ and $-2$, are different."},
   {"skill": NOSOL, "q": r"The system $2x + 3y = 5$ and $8x + ky = 9$ has no solution. Then $k =$", "accept": ["12"],
    "miss": [miss('multiplier-upside-down', '3/4'), miss('add-not-multiply', 9), miss('multiplier-sign', -12)],
    "exp": r"The multiplier from the $x$ terms is $8 \div 2 = 4$. So $k = 3 \times 4 = 12$. The constants do not match: $5 \times 4 = 20$, not $9$."},
   {"skill": NOSOL, "q": r"The system $x - 4y = 3$ and $3x + ky = 2$ has no solution. Then $k =$", "accept": ["-12"],
    "miss": [miss('multiplier-sign', 12), miss('multiplier-upside-down', '-4/3')],
    "exp": r"The multiplier is $3$, so $k = -4 \times 3 = -12$. The constants do not match: $3 \times 3 = 9$, not $2$."},
   {"skill": INF, "q": r"The system $5x + 2y = 4$ and $15x + 6y = c$ has infinitely many solutions. Then $c =$", "accept": ["12"],
    "miss": [miss('multiplier-upside-down', '4/3'), miss('add-not-multiply', 14, 8)],
    "exp": r"The multiplier is $15 \div 5 = 3$, and $2 \times 3 = 6$ agrees. So $c = 4 \times 3 = 12$."},
   {"skill": INF, "q": r"The system $2x - 6y = 8$ and $ax - 9y = 12$ has infinitely many solutions. Then $a =$", "accept": ["3"],
    "miss": [miss('multiplier-upside-down', '4/3'), miss('add-not-multiply', 6, -1)],
    "exp": r"The multiplier is $12 \div 8 = \dfrac{3}{2}$, and $-6 \times \dfrac{3}{2} = -9$ agrees. So $a = 2 \times \dfrac{3}{2} = 3$."},
   {"skill": POINT, "q": r"$(2, 5)$ is the solution of the system $3x + y = 11$ and $4x + ky = 23$. Then $k =$", "accept": ["3"],
    "miss": [miss('swap-coordinates', '3/2')],
    "exp": r"Substitute $x = 2$ and $y = 5$ into the second equation: $8 + 5k = 23$, so $k = 3$."},
   {"skill": POINT, "q": r"The system $x + y = 9$ and $2x - cy = 3$ has the solution $(6, y)$. Then $c =$", "accept": ["3"],
    "miss": [miss('dropped-negative', -3)],
    "exp": r"The first equation gives $y = 3$. Substitute $(6, 3)$ into the second equation: $12 - 3c = 3$, so $c = 3$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy", "skill": SUB,
  "stem": r"$$y = 2x - 6$$ $$x + y = 9$$ What is the solution $(x, y)$ to the system of equations above?",
  "options": [r"$(1, -4)$", r"$(5, 4)$", r"$(3, 0)$", r"$(4, 5)$"], "correct": 1,
  "mt": ['move-term', None, 'dropped-term', 'swap-coordinates'],
  "desmos": ["y=2x-6", "x+y=9"],
  "sol": r"<strong>Given:</strong> the first equation has $y$ alone.<br><br>Substitute it into the second equation: $x + (2x - 6) = 9$. Then $3x - 6 = 9$, so $3x = 15$ and $x = 5$. Go back: $y = 2(5) - 6 = 4$. The solution is $(5, 4)$.<br><strong>Check:</strong> $5 + 4 = 9$. ✓",
  "trap": r"Choice D has the two values in the wrong order. Choice A comes from $3x = 9 - 6$, where the $6$ needs to be added. Choice C leaves the $-6$ out of the substitution."},
 {"ess": True, "type": "ne", "diff": "Easy", "skill": ELIM,
  "stem": r"$$3x + y = 17$$ $$x - y = 3$$ If $(x, y)$ is the solution to the system of equations above, what is the value of $x$?",
  "label": "$x =$", "accept": ["5"], "miss": [miss('other-variable', 2)],
  "desmos": ["3x+y=17", "x-y=3"],
  "sol": r"<strong>Given:</strong> the $y$ terms are $+y$ and $-y$.<br><br>Add the equations: $4x = 20$, so $x = 5$.<br><strong>Check:</strong> $y = 17 - 3(5) = 2$, and $5 - 2 = 3$. ✓",
  "trap": r"Entering $2$, the value of $y$. The question asks for $x$."},
 {"ess": True, "type": "mc", "diff": "Easy", "skill": WORDS,
  "stem": r"A school store sells pencils for $\$0.50$ each and pens for $\$1.25$ each. A student buys $14$ items for a total of $\$11.50$. Which system of equations represents this situation, where $p$ is the number of pencils and $n$ is the number of pens?",
  "options": [r"$p + n = 11.5$ and $0.5p + 1.25n = 14$", r"$p + n = 14$ and $1.25p + 0.5n = 11.5$", r"$p + n = 14$ and $0.5p + 1.25n = 11.5$", r"$p + n = 14$ and $1.75(p + n) = 11.5$"], "correct": 2,
  "mt": ['swap-totals', 'swap-rates', None, 'combined-rates'],
  "sol": r"<strong>Given:</strong> $14$ items, $\$11.50$ in all, $\$0.50$ for a pencil, $\$1.25$ for a pen.<br><br>The count equation is $p + n = 14$. The value equation multiplies each price by its number of items: $0.5p + 1.25n = 11.5$.<br><strong>Check:</strong> the system has the solution $p = 8$ and $n = 6$, and $0.5(8) + 1.25(6) = 11.5$. ✓",
  "trap": r"Choice A swaps the two totals. Choice B attaches each price to the other item. Choice D adds the two prices into one rate, which would charge $\$1.75$ for each item."},
 {"ess": True, "type": "mc", "diff": "Easy", "skill": COUNT,
  "stem": r"$$y = -2x + 5$$ $$4x + 2y = 10$$ How many solutions does the system of equations above have?",
  "options": ["Zero", "Exactly one", "Exactly two", "Infinitely many"], "correct": 3,
  "mt": ['same-slope-no-solution', 'one-for-special-case', 'two-lines-two-points', None],
  "desmos": ["y=-2x+5", "4x+2y=10"],
  "sol": r"<strong>Given:</strong> one equation in slope-intercept form and one in standard form.<br><br>Solve the second equation for $y$: $2y = -4x + 10$, so $y = -2x + 5$. That is the first equation. The two equations describe the same line, so the system has infinitely many solutions.<br><strong>Check:</strong> the point $(0, 5)$ is on the first line, and $4(0) + 2(5) = 10$. The point $(1, 3)$ is too, and $4(1) + 2(3) = 10$. ✓",
  "trap": r"Choosing zero because the slopes are equal. Equal slopes leave two cases. Here the $y$-intercepts are equal as well, so the lines are the same."},
 {"ess": True, "type": "ne", "diff": "Medium", "skill": EXPR,
  "stem": r"$$4x + 3y = 21$$ $$2x + 3y = 9$$ If $(x, y)$ is the solution to the system of equations above, what is the value of $x + y$?",
  "label": "$x + y =$", "accept": ["5"], "miss": [miss('unfinished', 30), miss('variable-not-expression', 6, -1), miss('other-expression', 7)],
  "desmos": ["4x+3y=21", "2x+3y=9"],
  "sol": r"<strong>Given:</strong> the question asks for $x + y$.<br><br>Add the equations: $6x + 6y = 30$. Divide by $6$: $x + y = 5$.<br><strong>Check:</strong> subtracting the equations gives $2x = 12$, so $x = 6$ and $y = -1$. Then $6 + (-1) = 5$. ✓",
  "trap": r"Entering $6$, the value of $x$, or $30$, the value of $6x + 6y$. Compare your last line with the expression in the question."},
 {"ess": True, "type": "mc", "diff": "Medium", "skill": GRAPH, "fig": "p6",
  "stem": r"The graph of a system of two linear equations is shown above. If $(x, y)$ is the solution to the system, what is the value of $x - y$?",
  "options": [r"$-5$", r"$-2$", r"$1$", r"$5$"], "correct": 0,
  "mt": [None, 'variable-not-expression', 'other-expression', 'reversed-subtraction'],
  "sol": r"<strong>Given:</strong> two lines that cross at one point.<br><br>The lines cross at $(-2, 3)$, so $x = -2$ and $y = 3$. Then $x - y = -2 - 3 = -5$.<br><strong>Check:</strong> the point is $2$ units to the left of the $y$-axis and $3$ units above the $x$-axis, and both lines pass through it. ✓",
  "trap": r"Choice D is $y - x$. Choice C is $x + y$. Choice B is the $x$-value alone."},
 {"ess": True, "type": "mc", "diff": "Medium", "skill": MULT,
  "stem": r"$$2x + 5y = 4$$ $$3x - 2y = 25$$ What is the solution $(x, y)$ to the system of equations above?",
  "options": [r"$(7, -2)$", r"$(-2, 7)$", r"$(2, 0)$", r"$(7, 2)$"], "correct": 0,
  "mt": [None, 'swap-coordinates', 'point-one-equation', 'dropped-negative'],
  "desmos": ["2x+5y=4", "3x-2y=25"],
  "sol": r"<strong>Given:</strong> no pair of coefficients matches yet.<br><br>Multiply the first equation by $2$ and the second by $5$: $4x + 10y = 8$ and $15x - 10y = 125$. Add: $19x = 133$, so $x = 7$. Then $2(7) + 5y = 4$ gives $5y = -10$ and $y = -2$.<br><strong>Check:</strong> $3(7) - 2(-2) = 25$. ✓",
  "trap": r"Choice C fits the first equation but not the second. With answer choices like these, you can also test each point in both equations, or graph the system in Desmos and click the crossing point."},
 {"ess": True, "type": "ne", "diff": "Medium", "skill": WORDS,
  "stem": r"A hardware store sells a box of nails for $\$3$ and a box of screws for $\$8$. One day the store sold $85$ boxes of nails and screws for a total of $\$410$. How many boxes of screws did the store sell that day?",
  "label": "Boxes of screws $=$", "accept": ["31"], "miss": [miss('other-variable', 54)],
  "desmos": ["x+y=85", "3x+8y=410"],
  "sol": r"<strong>Given:</strong> $85$ boxes, $\$410$ in all, $\$3$ for nails, $\$8$ for screws. Let $n$ be the number of boxes of nails and $s$ the number of boxes of screws.<br><br>The facts are $n + s = 85$ and $3n + 8s = 410$. Substitute $n = 85 - s$: $3(85 - s) + 8s = 410$, so $255 + 5s = 410$ and $s = 31$.<br><strong>Check:</strong> $n = 54$, and $3(54) + 8(31) = 410$. ✓",
  "trap": r"Entering $54$, the number of boxes of nails. In Desmos, type the system with $x$ for nails and $y$ for screws, then zoom out to find the crossing point $(54, 31)$."},
 {"ess": True, "type": "mc", "diff": "Medium", "skill": NOSOL,
  "stem": r"$$6x + 4y = 9$$ $$kx + 6y = 5$$ In the system of equations above, $k$ is a constant. If the system has no solution, what is the value of $k$?",
  "options": [r"$-9$", r"$4$", r"$8$", r"$9$"], "correct": 3,
  "mt": ['multiplier-sign', 'multiplier-upside-down', 'add-not-multiply', None],
  "desmos": ["6x+4y=9", "kx+6y=5", "k=1"],
  "sol": r"<strong>Given:</strong> no solution, so the $x$ and $y$ coefficients share a multiplier and the constants do not.<br><br>From the $y$ terms, the multiplier is $6 \div 4 = \dfrac{3}{2}$. So $k = 6 \times \dfrac{3}{2} = 9$. The constants: $9 \times \dfrac{3}{2} = 13.5$, which is not $5$, so the lines are parallel.<br><strong>Check:</strong> the slopes are $-\dfrac{6}{4}$ and $-\dfrac{9}{6}$, and both equal $-\dfrac{3}{2}$. ✓",
  "trap": r"Choice B uses the multiplier upside down: $6 \times \dfrac{2}{3} = 4$. Choice C adds $2$ because $4 + 2 = 6$, but the pattern multiplies."},
 {"ess": True, "type": "mc", "diff": "Medium", "skill": MEANS,
  "stem": r"$$x + y = 26$$ $$2x + 5y = 100$$ A quiz has $x$ questions worth $2$ points each and $y$ questions worth $5$ points each. The system of equations above models the quiz, and its solution is $(10, 16)$. Which statement is the best interpretation of the solution?",
  "options": [r"The quiz has $10$ questions worth $5$ points each and $16$ questions worth $2$ points each.", r"The quiz has $10$ questions worth $2$ points each and $16$ questions worth $5$ points each.", r"The $2$-point questions are worth $10$ points in all, and the $5$-point questions are worth $16$ points in all.", r"The quiz has $26$ questions, and together they are worth a total of $100$ points."], "correct": 1,
  "mt": ['swap-coordinates', None, 'solution-meaning', 'solution-meaning'],
  "sol": r"<strong>Given:</strong> $x$ counts the $2$-point questions and $y$ counts the $5$-point questions.<br><br>The solution $(10, 16)$ means $x = 10$ and $y = 16$: the quiz has $10$ questions worth $2$ points each and $16$ questions worth $5$ points each.<br><strong>Check:</strong> $10 + 16 = 26$ and $2(10) + 5(16) = 100$. ✓",
  "trap": r"Choice D is true, but it restates the two equations. The solution tells you how many questions of each kind there are."},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "skill": INF,
  "stem": r"$$ax + 4y = 10$$ $$6x + by = 15$$ In the system of equations above, $a$ and $b$ are constants. If the system has infinitely many solutions, what is the value of $a + b$?",
  "label": "$a + b =$", "accept": ["10"], "miss": [miss('variable-not-expression', 4, 6), miss('multiplier-upside-down', '35/3')],
  "sol": r"<strong>Given:</strong> infinitely many solutions, so the second equation is a multiple of the first.<br><br>The constants give the multiplier: $15 \div 10 = \dfrac{3}{2}$. Then $a \times \dfrac{3}{2} = 6$, so $a = 4$. And $b = 4 \times \dfrac{3}{2} = 6$. So $a + b = 10$.<br><strong>Check:</strong> $\dfrac{3}{2}$ times $4x + 4y = 10$ is $6x + 6y = 15$. ✓",
  "trap": r"Using the multiplier in the wrong direction for $a$. The multiplier takes the first equation to the second, so $a$ is $6$ divided by $\dfrac{3}{2}$."},
 {"ess": False, "type": "mc", "diff": "Medium-hard", "skill": POINT,
  "stem": r"$$x - 2y = 11$$ $$2x + ky = 4$$ In the system of equations above, $k$ is a constant. The solution to the system is $(5, y)$. What is the value of $k$?",
  "options": [r"$-\dfrac{14}{3}$", r"$-3$", r"$-2$", r"$2$"], "correct": 3,
  "mt": ['move-term', 'other-variable', 'dropped-negative', None],
  "sol": r"<strong>Given:</strong> the solution has $x = 5$. The first equation has no unknown constant.<br><br>First equation: $5 - 2y = 11$, so $-2y = 6$ and $y = -3$. Run the point $(5, -3)$ through the second equation: $2(5) + k(-3) = 4$, so $10 - 3k = 4$ and $k = 2$.<br><strong>Check:</strong> with $k = 2$, $2(5) + 2(-3) = 4$. ✓",
  "trap": r"Choice B is the value of $y$, which is a step on the way. Choice C comes from using $y = 3$. Choice A comes from $-3k = 4 + 10$, where the $10$ needs to be subtracted."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Hard", "skill": ELIM,
  "stem": r"$$\dfrac{1}{2}x + \dfrac{1}{3}y = 7$$ $$\dfrac{1}{6}x - \dfrac{1}{3}y = 1$$ If $(x, y)$ is the solution to the system of equations above, what is the value of $x$?",
  "label": "$x =$", "accept": ["12"], "miss": [miss('other-variable', 3), miss('unfinished', 8)],
  "desmos": [r"\frac{1}{2}x+\frac{1}{3}y=7", r"\frac{1}{6}x-\frac{1}{3}y=1"],
  "sol": r"<strong>Given:</strong> fraction coefficients, with $+\dfrac{1}{3}y$ and $-\dfrac{1}{3}y$.<br><br><strong>Route 1: add the equations as they are.</strong> The $y$ terms cancel: $\dfrac{1}{2}x + \dfrac{1}{6}x = 8$, which is $\dfrac{2}{3}x = 8$. So $x = 12$.<br><strong>Route 2: clear the fractions first.</strong> Multiply each equation by $6$: $3x + 2y = 42$ and $x - 2y = 6$. Add: $4x = 48$, so $x = 12$.<br><strong>Check:</strong> $y = 3$, and $\dfrac{1}{6}(12) - \dfrac{1}{3}(3) = 1$. ✓",
  "trap": r"Fractions do not change the method. Multiplying an equation by a common denominator turns it into one with whole-number coefficients, and then elimination works as usual.",
  "extrasIntro": r"Fraction and decimal coefficients, where the two equations are ready to add. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"If $\dfrac{x}{2} + \dfrac{y}{5} = 6$ and $\dfrac{x}{2} - \dfrac{y}{5} = 2$, then $x =$", "label": "$=$", "accept": ["8"], "miss": [miss('other-variable', 10)],
    "exp": r"Add the equations: $\dfrac{x}{2} + \dfrac{x}{2} = 8$, so $x = 8$."},
   {"type": "ne", "q": r"If $\dfrac{1}{3}x + y = 7$ and $x - y = 5$, then $x =$", "label": "$=$", "accept": ["9"], "miss": [miss('other-variable', 4), miss('unfinished', 12)],
    "exp": r"Add the equations: $\dfrac{4}{3}x = 12$, so $x = 9$."},
   {"type": "ne", "q": r"If $0.5x + 0.2y = 4.4$ and $x - 0.2y = 1.6$, then $x =$", "label": "$=$", "accept": ["4"], "miss": [miss('other-variable', 12), miss('unfinished', 6)],
    "exp": r"Add the equations: $1.5x = 6$, so $x = 4$."}]},
 {"ess": True, "type": "mc", "diff": "Hard", "skill": NOSOL,
  "stem": r"$$\dfrac{2}{3}x - \dfrac{1}{2}y = 4$$ $$ax - 3y = 5$$ In the system of equations above, $a$ is a constant. If the system has no solution, what is the value of $a$?",
  "options": [r"$-4$", r"$\dfrac{1}{9}$", r"$1$", r"$4$"], "correct": 3,
  "mt": ['multiplier-sign', 'multiplier-upside-down', 'fraction-division', None],
  "desmos": [r"\frac{2}{3}x-\frac{1}{2}y=4", "ax-3y=5", "a=1"],
  "sol": r"<strong>Given:</strong> no solution, so the $x$ and $y$ coefficients share a multiplier.<br><br>From the $y$ terms, the multiplier is $-3 \div \left(-\dfrac{1}{2}\right) = 6$. So $a = \dfrac{2}{3} \times 6 = 4$. The constants: $4 \times 6 = 24$, which is not $5$, so the lines are parallel.<br><strong>Check:</strong> multiply the first equation by $6$: $4x - 3y = 24$. With $a = 4$, the second equation is $4x - 3y = 5$. The left sides match and the right sides do not. ✓",
  "trap": r"Dividing by a fraction is the step to slow down for: $-3 \div \left(-\dfrac{1}{2}\right)$ is $-3 \times (-2)$, which is $6$. Clearing the fractions first, by multiplying the first equation by $6$, avoids that division."},
 {"ess": True, "type": "ne", "diff": "Hard", "skill": EXPR,
  "stem": r"At a deli, $3$ sandwiches and $2$ salads cost $\$41$. At the same prices, $5$ sandwiches and $4$ salads cost $\$73$. What is the cost, in dollars, of $1$ sandwich and $1$ salad together?",
  "label": "Cost in dollars $=$", "accept": ["16"], "miss": [miss('variable-not-expression', 9, 7), miss('unfinished', 32)],
  "desmos": ["3x+2y=41", "5x+4y=73"],
  "sol": r"<strong>Given:</strong> two orders at the same prices. Let $s$ be the price of a sandwich and $d$ the price of a salad, in dollars.<br><br>The facts are $3s + 2d = 41$ and $5s + 4d = 73$. The question asks for $s + d$. Subtract the first equation from the second: $2s + 2d = 32$. Divide by $2$: $s + d = 16$.<br><strong>Check:</strong> solving the system gives $s = 9$ and $d = 7$. Then $3(9) + 2(7) = 41$ and $5(9) + 4(7) = 73$. ✓",
  "trap": r"Write the system from the words, then look at what the question asks for before you solve. Here the difference of the two equations is a multiple of $s + d$.",
  "extrasIntro": r"The sum or the difference of the two equations gives the expression. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"$2$ pens and $3$ notebooks cost $\$13$. At the same prices, $4$ pens and $5$ notebooks cost $\$23$. The cost in dollars of $1$ pen and $1$ notebook together is", "label": "$=$", "accept": ["5"],
    "miss": [miss('unfinished', 10), miss('variable-not-expression', 2, 3)],
    "exp": r"$2p + 3n = 13$ and $4p + 5n = 23$. Subtract: $2p + 2n = 10$, so $p + n = 5$."},
   {"type": "ne", "q": r"$5$ apples and $2$ pears weigh $39$ ounces. $2$ apples and $5$ pears weigh $45$ ounces. Each apple has the same weight, and so does each pear. The weight in ounces of $1$ apple and $1$ pear together is", "label": "$=$", "accept": ["12"],
    "miss": [miss('unfinished', 84), miss('variable-not-expression', 5, 7)],
    "exp": r"$5a + 2p = 39$ and $2a + 5p = 45$. Add: $7a + 7p = 84$, so $a + p = 12$."},
   {"type": "ne", "q": r"If $7x + 3y = 50$ and $3x + 7y = 30$, then $x - y =$", "label": "$=$", "accept": ["5"],
    "miss": [miss('unfinished', 20), miss('other-expression', 8)],
    "exp": r"Subtract the second equation from the first: $4x - 4y = 20$, so $x - y = 5$."}]},
 {"ess": True, "type": "mc", "diff": "Hard", "skill": NOSOL, "fig": "c4",
  "stem": r"The graph of one equation of a system is the line shown above. The other equation of the system is $y = kx - 3$, where $k$ is a constant. If the system has no solution, what is the value of $k$?",
  "options": [r"$-2$", r"$-\dfrac{1}{2}$", r"$\dfrac{1}{2}$", r"$2$"], "correct": 0,
  "mt": [None, 'run-over-rise', 'perpendicular-for-parallel', 'slope-sign'],
  "sol": r"<strong>Given:</strong> a line through the marked points $(1, 3)$ and $(2, 1)$, and a second line with slope $k$ and $y$-intercept $-3$.<br><br>No solution means that the lines are parallel, so they have the same slope. The line in the graph falls $2$ units for each $1$ unit to the right: its slope is $\dfrac{1 - 3}{2 - 1} = -2$. So $k = -2$. The line in the graph crosses the $y$-axis at $5$, not at $-3$, so the lines are parallel and not the same line.<br><strong>Check:</strong> setting $-2x + 5$ equal to $-2x - 3$ gives $5 = -3$, which is false. ✓",
  "trap": r"Parallel lines have equal slopes. Read the slope from two clear points on the graph, with its sign, and that slope is $k$."},
 {"ess": True, "type": "ne", "diff": "Hard", "skill": NOSOL,
  "stem": r"$$4x - 6y = 9$$ $$ax + by = 2$$ In the system of equations above, $a$ and $b$ are constants, and $b$ is not $0$. If the system has no solution, what is the value of $\dfrac{a}{b}$?",
  "label": r"$\dfrac{a}{b} =$", "accept": ["-2/3"], "miss": [miss('dropped-negative', '2/3'), miss('ratio-upside-down', '-3/2')],
  "sol": r"<strong>Given:</strong> no solution, so the lines are parallel.<br><br>Parallel lines have $x$ and $y$ coefficients that share one multiplier. Call it $m$: $a = 4m$ and $b = -6m$. Then $\dfrac{a}{b} = \dfrac{4m}{-6m}$, which is $-\dfrac{2}{3}$. The multiplier cancels, so you do not need its value.<br><strong>Check:</strong> try $m = 2$. The second equation is $8x - 12y = 2$, and twice the first equation is $8x - 12y = 18$, so the lines are parallel. And $\dfrac{8}{-12} = -\dfrac{2}{3}$. ✓",
  "trap": r"When a question asks for a ratio of two constants, look for a multiplier that cancels. You may not be able to find $a$ or $b$, and you do not need to."},
 {"ess": False, "type": "ne", "diff": "Hard", "skill": POINT,
  "stem": r"$$ax + by = 11$$ $$bx - ay = 13$$ In the system of equations above, $a$ and $b$ are constants. The solution to the system is $(3, 1)$. What is the value of $a + b$?",
  "label": "$a + b =$", "accept": ["7"], "miss": [miss('variable-not-expression', 2, 5)],
  "sol": r"<strong>Given:</strong> the solution $(3, 1)$, so $x = 3$ and $y = 1$ make both equations true.<br><br>Run the point through each equation: $3a + b = 11$ and $3b - a = 13$. This is a new system, in $a$ and $b$. From the first equation, $b = 11 - 3a$. Substitute: $3(11 - 3a) - a = 13$, so $33 - 10a = 13$ and $a = 2$. Then $b = 11 - 3(2) = 5$, and $a + b = 7$.<br><strong>Check:</strong> with $a = 2$ and $b = 5$: $2(3) + 5(1) = 11$ and $5(3) - 2(1) = 13$. ✓",
  "trap": r"A known solution turns the constants into the unknowns. Substitute the point first, then solve the system you get.",
  "extrasIntro": r"Run the point through each equation, then finish. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"$(2, 3)$ is the solution of the system $ax + y = 11$ and $x + by = 14$. Then $a + b =$", "label": "$=$", "accept": ["8"], "miss": [miss('variable-not-expression', 4)],
    "exp": r"$2a + 3 = 11$ gives $a = 4$, and $2 + 3b = 14$ gives $b = 4$. So $a + b = 8$."},
   {"type": "ne", "q": r"$(1, -2)$ is the solution of the system $ax + by = 8$ and $ax - by = 0$. Then $a =$", "label": "$=$", "accept": ["4"], "miss": [miss('other-variable', -2)],
    "exp": r"The point gives $a - 2b = 8$ and $a + 2b = 0$. Add: $2a = 8$, so $a = 4$."},
   {"type": "ne", "q": r"$(4, 1)$ is the solution of the system $kx - 3y = 9$ and $2x + my = 13$. Then $km =$", "label": "$=$", "accept": ["15"],
    "miss": [miss('variable-not-expression', 3, 5), miss('other-expression', 8)],
    "exp": r"$4k - 3 = 9$ gives $k = 3$, and $8 + m = 13$ gives $m = 5$. So $km = 15$."}]},
 {"ess": True, "type": "mc", "diff": "Hard", "skill": COUNT,
  "stem": r"$$y = 3x + c$$ $$y = mx + 5$$ In the system of equations above, $c$ and $m$ are constants. Which condition means that the system has exactly one solution?",
  "options": [r"$m = 3$ and $c = 5$", r"$m = 3$ and $c \neq 5$", r"$m \neq 3$", r"$c \neq 5$"], "correct": 2,
  "mt": ['count-conditions-mixed', 'count-conditions-mixed', None, 'count-conditions-mixed'],
  "sol": r"<strong>Given:</strong> two lines in slope-intercept form, with slopes $3$ and $m$ and $y$-intercepts $c$ and $5$.<br><br>Two lines cross exactly once when their slopes are different. So the condition is $m \neq 3$, and the value of $c$ does not matter.<br><strong>Check:</strong> if $m = 3$ and $c = 5$, the lines are the same: infinitely many solutions. If $m = 3$ and $c \neq 5$, the lines are parallel: no solution. ✓",
  "trap": r"The slopes decide whether there is exactly one solution. The $y$-intercepts matter only when the slopes are equal."},
]
for _p in CHALLENGE:                                  # an extra rep practices the skill of its question
    for _x in _p.get('extras', []):
        _x.setdefault('skill', _p['skill'])

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"skill": SUB, "q": r"If $y = x + 2$ and $3x + 2y = 24$, what is the value of $x$?", "opts": [r"$4$", r"$\dfrac{22}{5}$", r"$\dfrac{28}{5}$", r"$6$"], "correct": 0,
  "mt": [None, 'partial-distribute', 'move-term', 'other-variable'],
  "exp": r"Substitute: $3x + 2(x + 2) = 24$. Then $5x + 4 = 24$, so $x = 4$."},
 {"skill": EXPR, "q": r"If $5x + 3y = 34$ and $x + 3y = 14$, what is the value of $x + y$?", "opts": [r"$2$", r"$5$", r"$8$", r"$48$"], "correct": 2,
  "mt": ['other-expression', 'variable-not-expression', None, 'unfinished'],
  "exp": r"Add the equations: $6x + 6y = 48$. Divide by $6$: $x + y = 8$."},
 {"skill": NOSOL, "q": r"The system $3x - y = 4$ and $6x + ky = 10$ has no solution. What is the value of $k$?", "opts": [r"$-\dfrac{5}{2}$", r"$-2$", r"$-\dfrac{1}{2}$", r"$2$"], "correct": 1,
  "mt": ['matched-constants', None, 'multiplier-upside-down', 'multiplier-sign'],
  "exp": r"The multiplier from the $x$ terms is $6 \div 3 = 2$. So $k = -1 \times 2 = -2$. The constants do not match: $4 \times 2 = 8$, not $10$."},
]

# ---------------------------------------------------------------- FIGURES
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character. Each coordinate graph is
# described by its math: the lines as (slope, y-intercept) and the marked points. plane() turns that description
# into the drawing, and verify_systems.py reads the same descriptions (FIG_SRC) to check them against the questions.
FIG_SRC = {}     # name -> the description as typed below
FIGS = {}        # name -> the spec that the page's graphSVG draws


def plane(name, box, size, lines, alt, points=(), labels=(), grid=None, extra=None):
    """A coordinate graph of one or more lines. lines: each {'m': slope, 'b': y-intercept}, with an optional class
    ('ln' dark green, 'ln2' copper, 'ln2d' copper dashes) and an optional label placed at (lx, ly) plus (dx, dy) pixels."""
    FIG_SRC[name] = {'box': box, 'lines': [(l['m'], l['b']) for l in lines], 'points': [(p['x'], p['y']) for p in points]}
    xmin, xmax, ymin, ymax = box
    o = {'xmin': xmin, 'xmax': xmax, 'ymin': ymin, 'ymax': ymax, 'w': size[0], 'h': size[1], 'alt': alt}
    if grid:
        o['grid'] = grid
    o['lines'] = [dict(l) for l in lines]
    if points:
        o['points'] = [dict(p) for p in points]
    if labels:
        o['labels'] = [dict(t) for t in labels]
    o.update(extra or {})
    FIGS[name] = o


def cap(box, text):
    """A caption under a small graph."""
    return {'x': box[0], 'y': box[2], 'text': text, 'cls': 'lbl', 'dx': 0, 'dy': 17}


G12 = {'step': 1, 'label': 2}
R13 = 1 / 3      # a slope of one third, for the drawing
# --- rules
plane('r4', (-2.5, 6.5, -2.5, 8.5), (250, 300),
      [{'m': 1, 'b': 1, 'label': 'y = x + 1', 'lx': 5, 'ly': 6, 'dx': -78, 'dy': -4}, {'m': -2, 'b': 7, 'cls': 'ln2', 'label': 'y = −2x + 7', 'lx': 3, 'ly': 1, 'dx': 12, 'dy': -4}],
      'the lines y = x + 1 and y = -2x + 7 on a grid; they cross at the marked point (2, 3)',
      points=[{'x': 2, 'y': 3, 'label': '(2, 3)', 'dx': 12, 'dy': 4}], grid=dict(G12, nudge={'4': 6, '-2': -5}, skip=[8]), extra={'ox': 6})
_S = (-4.5, 4.5, -4.5, 4.5)
plane('r6a', _S, (176, 190), [{'m': 2, 'b': -1}, {'m': -1, 'b': 2, 'cls': 'ln2'}],
      'two lines that cross at one point: exactly one solution', points=[{'x': 1, 'y': 1}], labels=[cap(_S, 'one solution')])
plane('r6b', _S, (176, 190), [{'m': 1, 'b': 2}, {'m': 1, 'b': -2, 'cls': 'ln2'}],
      'two parallel lines that never meet: no solution', labels=[cap(_S, 'no solution')])
plane('r6c', _S, (176, 190), [{'m': 0.5, 'b': 1}, {'m': 0.5, 'b': 1, 'cls': 'ln2d'}],
      'one line drawn twice, the second on top of the first: infinitely many solutions', labels=[dict(cap(_S, 'infinitely many solutions'), dx=-12)])

# --- worked steps
plane('s5', (-2.5, 6.5, -2.5, 6.5), (262, 262), [{'m': 3, 'b': -5}, {'m': R13, 'b': 3, 'cls': 'ln2'}],
      'a grid with a steep rising line through (1, -2) and (2, 1) and a less steep rising line through (0, 3) and (6, 5); the lines cross at one point',
      grid=dict(G12))

# --- skill practice
plane('f_d1', (-4.5, 4.5, -3.5, 6.5), (240, 266), [{'m': 1, 'b': 3}, {'m': -2, 'b': 0, 'cls': 'ln2'}],
      'a grid with a rising line through (0, 3) and (-3, 0) and a falling line through the origin and (1, -2); the lines cross at one point to the left of the y-axis',
      grid=dict(G12, nudge={'-4': -6}))
plane('f_f5', (-4.5, 4.5, -4.5, 4.5), (230, 230), [{'m': 0.5, 'b': 3}, {'m': 0.5, 'b': -1, 'cls': 'ln2'}],
      'a grid with two rising lines that have the same steepness, one through (0, 3) and one through (0, -1); the lines do not meet',
      grid=dict(G12))

# --- practice
plane('p6', (-5.5, 3.5, -2.5, 6.5), (262, 262), [{'m': -1, 'b': 1}, {'m': 1, 'b': 5, 'cls': 'ln2'}],
      'a grid with a falling line through (0, 1) and (1, 0) and a rising line through (0, 5) and (-5, 0); the lines cross at one point to the left of the y-axis',
      grid=dict(G12))

# --- challenge
plane('c4', (-3.5, 5.5, -3.5, 6.5), (250, 276), [{'m': -2, 'b': 5}],
      'a grid with one falling line through the marked points (1, 3) and (2, 1)',
      points=[{'x': 1, 'y': 3}, {'x': 2, 'y': 1}], grid=dict(G12, skip=[6]))
N_FIGS = len(FIGS)

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>a solution of a system makes both equations true at the same time, and on a graph it is the point where the two lines cross.</strong> '
              r'Substitution and elimination both turn two equations with two variables into one equation with one variable. A graph shows the same answer as a point. '
              r'The number of solutions follows from how the two lines sit: crossing, parallel, or the same line. '
              r'Each question asks you to notice what it wants: one variable, the pair, an expression, a count of solutions, or a constant.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter fractions as 3/2 or 1.5; both are accepted. Negative answers need the minus sign. '
                'Sections A to F use the starred rules. Section G covers constants, including the unstarred Rule 8. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. One includes a graph. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: are you solving for a variable, building an expression, translating words, counting solutions, or finding a constant? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s equations in the graph when it has them. '
              r'Use Desmos when it helps: for a system with awkward numbers, clicking the crossing point can be quicker than elimination. '
              r'For a system that is ready to add or to substitute, working by hand is usually quicker.')
TAB5_INTRO = (r'These seven questions build on the practice set, with hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (fraction coefficients, a multiplier that is a fraction, an expression inside a word problem, '
              r'a slope read from a graph, a ratio of two constants, a solution that turns the constants into unknowns, a condition in place of a number). '
              r'The fourth question blends in a skill from Linear Equations: reading a slope from a graph. '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the one marked <em>extra</em> leans on the unstarred rule.')
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a system of equations shows up. Make it an if-then. '
                   r'(Shape: “When a system question asks for $x + y$, I ______ before I solve for $x$.”)')

# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS ON THE PAGE
# The tags travel in the data (skill, mt, miss). On the page they do two things. A wrong answer that matches a known
# mistake shows a "What to check" line. And Results for your tutor counts the mistakes and lists the skills practiced;
# the file it downloads carries the ids in its embedded data. The checks are patched into the shell's own functions,
# because the results kit replays saved answers through those.
TAG_JS = r'''/* ================= Skill tags and mistake tags ================= */
function tagOf(q, ans) {
    // q: a question. ans: the number of the chosen option, or the text typed. Returns a mistake key of this page, or ''.
    if (!q || ans == null) return '';
    if (typeof ans === 'number') return (q.mt && q.mt[ans]) || '';
    var m = q.miss || [];
    for (var i = 0; i < m.length; i++) if (answerMatches(String(ans), m[i].a)) return m[i].t;
    return '';
}
function tagNote(q, ans) {
    var t = tagOf(q, ans), m = t && MISTAKES[t];
    return m ? '<div class="mt-note"><strong>What to check:</strong> ' + m.c + '</div>' : '';
}
function mtShow(id, html) {
    var el = document.getElementById('mt-' + id);
    if (!el) return;
    el.innerHTML = html;
    if (html) typeset(el);
}
function qById(id) {
    if (id.charAt(0) === 'x') return EXIT[+id.slice(1)];
    var k = id.slice(1).split('_');
    return FLUENCY[+k[0]].items[+k[1]];
}
function rkTags(d) {
    var s = d.sections, skills = {}, mistakes = {};
    var add = function(where, items, counts) {
        items.forEach(function(i) {
            if (!counts(i)) return;
            if (i.skill) { var k = skills[i.skill] = skills[i.skill] || { tried: 0, correct: 0 }; k.tried++; if (i.ok) k.correct++; }
            if (i.mt) (mistakes[i.mt] = mistakes[i.mt] || []).push(where + i.n);
        });
    };
    var yes = function() { return true; };
    add('Practice Q', s.practice.items, function(i) { return i.answered; });
    add('Challenge ', s.challenge.items, function(i) { return i.checked; });
    add('Challenge extra ', s.challenge.extras, yes);
    add('Skill Practice ', s.fluency.items, yes);
    add('Quick Check ', s.quick.items, yes);
    add('Exit Ticket ', s.exit.items, yes);
    var ids = {};          // each key of this page with its id in the shared mistake list
    Object.keys(mistakes).forEach(function(k) { ids[k] = MISTAKES[k] ? MISTAKES[k].m : ''; });
    return { skills: skills, mistakes: mistakes, list_ids: ids };
}
function rkMistakeOrder(t) {
    return Object.keys(t.mistakes).sort(function(a, b) { return t.mistakes[b].length - t.mistakes[a].length || (a < b ? -1 : 1); });
}
function rkTagHtml(d, table, row, esc) {
    var t = d.tags || { skills: {}, mistakes: {} }, h = '';
    var mk = rkMistakeOrder(t);
    if (mk.length) h += '<h2>Mistakes to review</h2>' + table(['Mistake', 'Times', 'Where', 'What to check'], mk.map(function(k) {
        var m = MISTAKES[k] || { n: k, c: '' };
        return row([m.n, t.mistakes[k].length, esc(t.mistakes[k].join(', ')), m.c], '');
    }));
    var sk = Object.keys(SKILLS).filter(function(k) { return t.skills[k]; });
    if (sk.length) h += '<h2>Skills practiced</h2>' + table(['Skill', 'Tried', 'Correct'], sk.map(function(k) {
        return row([esc(SKILLS[k]), t.skills[k].tried, t.skills[k].correct], '');
    }));
    return h;
}

'''
TAG_CSS = (".mt-note { margin: 8px 0 2px; padding: 8px 12px; border-left: 4px solid var(--gold); background: #FFFCF6; border-radius: 6px; "
           "font-family: 'Inter', sans-serif; font-size: 13.5px; line-height: 1.55; color: var(--text-medium); }\n"
           ".mt-note strong { color: var(--brown-dark); }\n"
           ".mt-slot:empty { display: none; }")

# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'

# The shell draws lines, dashed segments, points and polygons. This sheet adds an optional labeled grid.
GRID_JS = r'''    if (o.grid) {
        var gs = o.grid.step || 1, gl = o.grid.label || 0, gn = o.grid.nudge || {}, gy = o.grid.ynudge || {}, gk = o.grid.skip || [], k;   // nudge, ynudge: move one axis number sideways, in pixels, where a line would cross it; skip: y-axis numbers to leave out
        for (k = Math.ceil(xmin / gs); k * gs <= xmax + 1e-9; k++) s += '<line class="grid" x1="' + X(k * gs) + '" y1="' + Y(ymin) + '" x2="' + X(k * gs) + '" y2="' + Y(ymax) + '"/>';
        for (k = Math.ceil(ymin / gs); k * gs <= ymax + 1e-9; k++) s += '<line class="grid" x1="' + X(xmin) + '" y1="' + Y(k * gs) + '" x2="' + X(xmax) + '" y2="' + Y(k * gs) + '"/>';
        if (gl && ymin <= 0 && ymax >= 0) for (k = Math.ceil(xmin / gl); k * gl <= xmax - 0.5; k++) if (k !== 0) s += '<text class="sm" text-anchor="middle" x="' + (X(k * gl) + (gn[k * gl] || 0)) + '" y="' + (Y(0) + 14) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
        if (gl && xmin <= 0 && xmax >= 0) for (k = Math.ceil(ymin / gl); k * gl <= ymax - 0.5; k++) if (k !== 0 && gk.indexOf(k * gl) === -1) s += '<text class="sm" text-anchor="end" x="' + (X(0) - 5 + (gy[k * gl] || 0)) + '" y="' + (Y(k * gl) + 4) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
    }
'''


# figure classes on top of the shell's figure styles
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .ln2d { stroke: #BC6C26; stroke-width: 2.4; stroke-dasharray: 8 7; fill: none; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
    ".fig text.lbl { font-family: 'Inter', sans-serif; font-size: 12px; font-style: normal; font-weight: 600; fill: #21442B; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }
.dz { border: 1.5px solid #C9C9C9; border-radius: 8px; overflow: hidden; background: #fff; margin: 10px 0 12px; max-width: 470px; font-size: 15px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.ref-page .dz { margin-left: 24px; }
.dz-cap { background: #F1F1F1; border-bottom: 1px solid #DCDCDC; padding: 5px 12px; font: 700 10.5px 'Inter', sans-serif; letter-spacing: 0.8px; text-transform: uppercase; color: #5A5A5A; }
.dz-row { display: flex; align-items: stretch; border-bottom: 1px solid #E4E4E4; }
.dz-row:last-child { border-bottom: none; }
.dz-n { flex: 0 0 28px; background: #F1F1F1; border-right: 1px solid #E4E4E4; color: #8A8A8A; font: 600 11px 'Inter', sans-serif; padding: 9px 0 0 7px; }
.dz-main { flex: 1; padding: 8px 12px; min-width: 0; }
.dz-x { color: #1E1E1E; overflow-x: auto; }
.dz-see { margin-top: 5px; font: 500 12.5px 'Inter', sans-serif; color: var(--text-medium); line-height: 1.45; }
.dz-try { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; margin: 0 0 12px 24px; font: 500 13px 'Inter', sans-serif; color: var(--text-medium); }
@media (max-width: 768px) { .ref-page .dz, .dz-try { margin-left: 0; } }
''' + DZ_BADGE_CSS
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}.fig .shade{fill:rgba(221,162,94,0.25);stroke:none}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}.fig text.it{font-style:italic}" +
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




def check_tags():
    """Every question has a skill from SKILLS; every choice of a multiple-choice question has a mistake key, None for the
    correct one; every recognized wrong answer of a typed question has one. Returns the questions, for the tag file."""
    out = []

    def one(where, q, opts=None, correct=None, typed=None, diff=None, text=None):
        assert q.get('skill') in SKILLS, where + ': skill ' + repr(q.get('skill'))
        row = {'key': where, 'skill': q['skill'], 'difficulty': diff or DIFF_OF[where], 'text': text if text is not None else q['q']}
        if opts is not None:
            mt = q.get('mt')
            assert mt is not None and len(mt) == len(opts), where + ': one mistake tag for each choice'
            assert mt[correct] is None and all(t in MISTAKES for i, t in enumerate(mt) if i != correct), where + ': mistake tags ' + repr(mt)
            assert 'miss' not in q, where
            row.update(opts=opts, correct=correct, choices=mt)
        else:
            assert 'mt' not in q, where
            for m in q.get('miss', []):
                assert m['t'] in MISTAKES and m['a'], where
                assert not set(m['a']) & set(typed), where + ': a recognized wrong answer equals the answer'
            row.update(accept=typed, wrong_answers=[{'answers': m['a'], 'mistake': m['t']} for m in q.get('miss', [])])
        out.append(row)

    for i, s in enumerate(STEPS):
        m = dict(s['micro'])
        m.setdefault('skill', s.get('skill'))
        if m.get('mc'):
            one('Q%d' % (i + 1), m, m['opts'], m['correct'])
        else:
            one('Q%d' % (i + 1), m, typed=m['accept'])
    n = 0
    for sec in FLUENCY:
        for it in sec['items']:
            n += 1
            if it.get('mc'):
                one('F%d' % n, it, it['opts'], it['correct'])
            else:
                one('F%d' % n, it, typed=it['accept'])
    for pre, arr in (('P', GAUNTLET), ('C', CHALLENGE)):
        for i, p in enumerate(arr):
            if p['type'] == 'mc':
                one('%s%d' % (pre, i + 1), p, p['options'], p['correct'], diff=DIFF_WORD[p['diff']], text=p['stem'])
            else:
                one('%s%d' % (pre, i + 1), p, typed=p['accept'], diff=DIFF_WORD[p['diff']], text=p['stem'])
            if p.get('extras'):
                out[-1]['family'] = True
            for j, x in enumerate(p.get('extras', [])):
                one('%s%d%s' % (pre, i + 1, chr(97 + j)), x, typed=x['accept'], diff='medium')
                out[-1]['family'] = True
    for i, it in enumerate(EXIT):
        one('X%d' % (i + 1), it, it['opts'], it['correct'])
    used = {t for r in out for t in r.get('choices', []) if t} | {w['mistake'] for r in out for w in r.get('wrong_answers', [])}
    assert used == set(MISTAKES), 'mistake keys no question uses: %r' % sorted(set(MISTAKES) - used)
    assert {r['skill'] for r in out} == set(SKILLS), 'skills no question uses: %r' % sorted(set(SKILLS) - {r['skill'] for r in out})
    assert set(DIFF_OF) == {r['key'] for r in out if r['key'][0] in 'QFX'}, 'DIFFICULTY names each Quick Check, Skill Practice and Exit Ticket question once'
    return out


def plain(s):
    """A question as plain text, for the preview line of the tag file."""
    s = re.sub(r'\$\$(.+?)\$\$\s*', lambda m: m.group(1).strip() + '; ', s, flags=re.S)        # the two display equations of a stem
    s = re.sub(r'<[^>]+>', ' ', s).replace(r'\$', '\x00').replace('$', '').replace('\x00', '$')
    for _ in range(3):
        s = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}(?=[A-Za-z(])', r'(\1/\2)', s)
        s = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', s)
    for a, c in ((r'\neq', '≠'), ('{,}', ','), (r'\left', ''), (r'\right', ''), (r'\cdot', '·'), (r'\times', '×'), (r'\div', '÷'), (r'\,', ' ')):
        s = s.replace(a, c)
    return re.sub(r'\s+', ' ', s).strip()


TAG_KEY = {'Q': 'quick', 'F': 'skill', 'P': 'practice', 'C': 'challenge', 'X': 'exit'}


def tag_key(where):
    """quick-04, skill-17, practice-03, challenge-02, challenge-02a, exit-01: a question's key on the page."""
    m = re.fullmatch(r'([QFPCX])(\d+)([a-c]?)', where)
    return '%s-%02d%s' % (TAG_KEY[m.group(1)], int(m.group(2)), m.group(3))


def tag_export():
    """The tag file of this sheet, in the format of the tagging guide: python3 build_systems.py --tags
    Every question on a free sheet belongs to the practice set (Torin, 2026-12-25). A wrong choice or a recognized wrong
    answer names its mistake in the shared list; the note beside it is this sheet's own label for what happened."""
    qtags = series_links.QTAGS.get(os.path.splitext(os.path.basename(OUT))[0], {})
    questions = []
    for r in check_tags():
        where = r['key']
        q = {'id': SOURCE + ':' + tag_key(where), 'skill': r['skill'], 'format': 'choice' if 'choices' in r else 'typed',
             'difficulty': r['difficulty'], 'set': 'practice'}
        if r.get('family'):
            q['family'] = SOURCE + ':' + tag_key(re.match(r'[A-Z]\d+', where).group(0))
        codes = qtags.get(where, '').split()
        if codes:
            q['strategies'] = sorted(set(STRATEGY_OF[c] for c in codes), key=[STRATEGY_OF[c] for c in codes].index)
        text = plain(r['text'])
        if 'choices' in r:
            letters = 'ABCD'
            with_choices = text + '  ' + '  '.join('%s) %s' % (letters[i], plain(o)) for i, o in enumerate(r['opts']))
            q['preview'] = with_choices if len(with_choices) <= 300 else (text if len(text) <= 300 else text[:297] + '...')
            q['answer'] = letters[r['correct']]
            q['choices'] = {letters[i]: {'mistake': MISTAKES[t][2], 'note': MISTAKES[t][0] + '.'} for i, t in enumerate(r['choices']) if t}
        else:
            q['preview'] = text if len(text) <= 300 else text[:297] + '...'
            q['answer'] = str(r['accept'][0])
            q['wrong'] = [{'value': str(a), 'mistake': MISTAKES[w['mistake']][2], 'note': MISTAKES[w['mistake']][0] + '.'}
                          for w in r['wrong_answers'] for a in w['answers']]
        questions.append(q)
    return {'guide': 1, 'source': SOURCE, 'title': 'SAT Math: Systems of Equations', 'file': 'test-prep/sat/' + os.path.basename(OUT),
            'published': True, 'tagged_by': 'builder',
            'note': ('Written by build_systems.py. The tags were chosen while the sheet was built (Fable, 2026-12-25), and the sheet\'s checker, '
                     'verify_systems.py, recomputes each tagged wrong answer from the mistake it names. Keys: quick is the Quick Check of a worked step, '
                     'skill is Skill Practice, practice is SAT-Style Practice, challenge-02a is an extra rep of challenge question 2, exit is the Exit Ticket.'),
            'new_mistakes': NEW_MISTAKES, 'questions': questions}


def build(out=OUT):
    check_tags()
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Systems of Equations</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Systems of Equations</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; SYSTEMS OF EQUATIONS')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Systems of Equations')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. System Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>System rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">For slope, intercepts and the forms of a line, see <a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For systems of inequalities, see <a href="' + INEQ_URL + '" ' + A_STYLE + '>Inequalities and Absolute Value &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice with intersections and sliders, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS (as data) and fig(); then the grid and the origin label inside the shell's graphSVG
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    figs_js = 'var FIGS = ' + json.dumps(FIGS, ensure_ascii=False, separators=(', ', ': ')).replace('</', '<\\/') + ';\n' + tail
    html = html[:start] + figs_js + html[end:]
    html = replace_once(html, "    if (o.poly) {\n", GRID_JS + "    if (o.poly) {\n")
    html = replace_once(html, """'<text class="it" x="' + (X(0) - 12) + '" y="' + (Y(0) + 14) + '">O</text>'""", """'<text class="it" x="' + (X(0) + (o.ox == null ? -12 : o.ox)) + '" y="' + (Y(0) + 14) + '">O</text>'""")
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + TAG_CSS + '\n' + STACK_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- skill tags and mistake tags: the two tables, the helpers, a "What to check" line in each place an answer is checked
    tags_js = ('var SKILLS = ' + json.dumps(SKILLS, ensure_ascii=False) + ';\n' +
               'var MISTAKES = ' + json.dumps({k: {'n': v[0], 'c': nw(v[1]), 'm': v[2]} for k, v in MISTAKES.items()}, ensure_ascii=False).replace('</', '<\\/') + ';\n' + TAG_JS)
    html = replace_once(html, "/* ================= Rule stepper ================= */", tags_js + "/* ================= Rule stepper ================= */")
    # the Quick Check of a worked step
    html = replace_once(html, """        '<div class="fb-exp" id="exp-' + mid + '">' + m.exp + '</div></div>';""",
                        """        '<div class="mt-slot" id="mt-' + mid + '"></div><div class="fb-exp" id="exp-' + mid + '">' + m.exp + '</div></div>';""")
    html = replace_once(html, "    fb.textContent = ok ? '✓ got it' : '✗ not yet';\n",
                        "    fb.textContent = ok ? '✓ got it' : '✗ not yet';\n    mtShow(mid, ok ? '' : tagNote(s.micro, document.getElementById('in-' + mid).value));\n")
    html = replace_once(html, "    if (!ok) opts[s.micro.correct].classList.add('right');\n",
                        "    if (!ok) opts[s.micro.correct].classList.add('right');\n    mtShow(mid, ok ? '' : tagNote(s.micro, chosen));\n")
    # Skill Practice and the Exit Ticket
    html = replace_once(html, """            html += '<div class="fb-exp" id="exp-' + id + '">' + it.exp + '</div></div>';""",
                        """            html += '<div class="mt-slot" id="mt-' + id + '"></div><div class="fb-exp" id="exp-' + id + '">' + it.exp + '</div></div>';""")
    html = replace_once(html, """        html += '</div><div class="fb-exp" id="exp-' + id + '">' + it.exp + '</div></div>';""",
                        """        html += '</div><div class="mt-slot" id="mt-' + id + '"></div><div class="fb-exp" id="exp-' + id + '">' + it.exp + '</div></div>';""")
    html = replace_once(html, "    fb.textContent = ok ? '✓ correct' : '✗ not yet: retry, or peek below';\n",
                        "    fb.textContent = ok ? '✓ correct' : '✗ not yet: retry, or peek below';\n    mtShow(id, ok ? '' : tagNote(it, document.getElementById('in-' + id).value));\n")
    html = replace_once(html, "    if (chosen !== correct) opts[correct].classList.add('right');\n",
                        "    if (chosen !== correct) opts[correct].classList.add('right');\n    mtShow(id, chosen === correct ? '' : tagNote(qById(id), chosen));\n")
    # the scored practice set, the challenge questions and their extra reps
    html = replace_once(html, """            '<p style="font-size:14px; margin:8px 0;"><strong>Correct answer:</strong> ' + gCorrectText(i) + '</p>' +\n""",
                        """            '<p style="font-size:14px; margin:8px 0;"><strong>Correct answer:</strong> ' + gCorrectText(i) + '</p>' + (ok ? '' : tagNote(p, gState.answers[i])) +\n""")
    html = replace_once(html, """            html += '<div class="sol-block"><div class="sol-label">How it works</div>' + p.sol + '</div>' +""",
                        """            html += (st.ok ? '' : tagNote(p, st.pick)) + '<div class="sol-block"><div class="sol-label">How it works</div>' + p.sol + '</div>' +""")
    html = replace_once(html, """            if (st.checked) h += '<div class="fb-exp show">' + x.exp + '</div>';""",
                        """            if (st.checked) h += (st.ok ? '' : tagNote(x, String(st.pick))) + '<div class="fb-exp show">' + x.exp + '</div>';""")
    # Results for your tutor: the skill of each question and the mistake behind each wrong answer
    html = replace_once(html, "g.items.push({ n: i + 1, diff: p.diff || '', starred: !!p.ess, type: p.type,",
                        "g.items.push({ n: i + 1, skill: p.skill || '', mt: has && !ok ? tagOf(p, gState.answers[i]) : '', diff: p.diff || '', starred: !!p.ess, type: p.type,")
    html = replace_once(html, "c.items.push({ n: i + 1, diff: p.diff || '', starred: !!p.ess, checked: !!st.checked,",
                        "c.items.push({ n: i + 1, skill: p.skill || '', mt: st.checked && !st.ok ? tagOf(p, st.pick) : '', diff: p.diff || '', starred: !!p.ess, checked: !!st.checked,")
    html = replace_once(html, "c.extras.push({ n: (i + 1) + String.fromCharCode(97 + j), ok: !!xs.ok,",
                        "c.extras.push({ n: (i + 1) + String.fromCharCode(97 + j), skill: x.skill || '', mt: xs.ok ? '' : tagOf(x, String(xs.pick)), ok: !!xs.ok,")
    html = replace_once(html, "f.items.push({ n: n, sec: sec.sec, ok: !!r.ok,",
                        "f.items.push({ n: n, sec: sec.sec, skill: it.skill || '', mt: r.ok ? '' : tagOf(it, it.mc ? r.c : String(r.v)), ok: !!r.ok,")
    html = replace_once(html, "m.items.push({ n: i + 1, name: s.name, ok: !!r.ok });",
                        "m.items.push({ n: i + 1, name: s.name, skill: s.micro.skill || s.skill || '', mt: r.ok ? '' : tagOf(s.micro, r.c != null ? r.c : String(r.v)), ok: !!r.ok });")
    html = replace_once(html, "x.items.push({ n: i + 1, ok: !!r.ok,", "x.items.push({ n: i + 1, skill: it.skill || '', mt: r.ok ? '' : tagOf(it, r.c), ok: !!r.ok,")
    html = replace_once(html, "    var rb = document.getElementById('ruleBox'); d.takeaway = rb ? rb.value.trim() : '';\n",
                        "    var rb = document.getElementById('ruleBox'); d.takeaway = rb ? rb.value.trim() : '';\n    d.tags = rkTags(d);\n")
    html = replace_once(html, """    if (d.takeaway) L.push('Takeaway: "' + d.takeaway + '"');\n""",
                        """    var mk = d.tags ? rkMistakeOrder(d.tags) : [];\n"""
                        """    if (mk.length) L.push('Mistakes to review: ' + mk.slice(0, 3).map(function(k) { return (MISTAKES[k] ? MISTAKES[k].n : k) + ' (' + d.tags.mistakes[k].length + ')'; }).join('; '));\n"""
                        """    if (d.takeaway) L.push('Takeaway: "' + d.takeaway + '"');\n""")
    html = replace_once(html, """    if (d.takeaway) h += '<div class="take"><b>Key takeaway (in the student\\'s words):</b> ' + esc(d.takeaway) + '</div>';\n""",
                        """    if (d.takeaway) h += '<div class="take"><b>Key takeaway (in the student\\'s words):</b> ' + esc(d.takeaway) + '</div>';\n    h += rkTagHtml(d, table, row, esc);\n""")
    html = replace_once(html, """ + '</div><div class="trap"><b>The trap:</b> '""",
                        """ + '</div>' + (r.i.mt && MISTAKES[r.i.mt] ? '<div class="trap" style="margin-bottom:6px"><b>What to check:</b> ' + MISTAKES[r.i.mt].c + '</div>' : '') + '<div class="trap"><b>The trap:</b> '""")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-systems-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The next one covers an idea that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))

    # --- LCC voice pass: visible shell and results-kit copy (the last entry renames a column for the Desmos sheets only)
    html = voice.apply(html, voice.SHELL[:-1], 'shell')

    dash = chr(8212)                                  # the em dash, written this way so this file contains none
    if dash in html:
        i = html.index(dash)
        sys.exit('em dash found: ' + html[max(0, i - 80):i + 40])
    # A less-than sign inside math is written as an entity (see nw), so the page text never opens a tag by accident.
    body = html[html.index('<div class="ref-page">'):html.index('<!-- ============ TAB 2')]
    for m in MATH_RE.finditer(re.sub(r'<[a-zA-Z/][^<>]*>', ' ', body)):
        if '<' in m.group(0) or '>' in m.group(0):
            sys.exit('bare angle bracket inside math on the rules tab: ' + m.group(0)[:80])
    html = series_links.apply(html, os.path.basename(OUT)[:-len('.html')])          # anchors, badges, links between sheets and question tags
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', N_FIGS, 'figures')


if __name__ == '__main__':
    if '--tags' in sys.argv:
        print(json.dumps(tag_export(), ensure_ascii=False, indent=1))
    else:
        build(sys.argv[1] if len(sys.argv) > 1 else OUT)
