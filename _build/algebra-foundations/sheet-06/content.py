# -*- coding: utf-8 -*-
"""Algebra Foundations 6: Rearranging Formulas.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  A problem is a formula and the variable to
solve it for, in the short text form that shell/formula.js reads, for example 'y = mx + b ; x' or
'A = (1/2)bh ; h'.  The page works out the steps, the answer and the answers that common mistakes produce
from that text, and ../verify.py (verify_formula.py) checks all of it with its own model and with sympy.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 6,
    'storage': 'lcc:algebra-foundations-6',        # the browser storage key for a student's answers
    'kinds': ['formula'],                          # the problem model this sheet loads from shell/
    'figure': 'peel.js',                           # the See It figure, in this folder
    'figure_css': 'peel.css',                      # the figure is drawn with boxes, so it brings its own styles
    'next': 7,
    'leads': [],
    'description': 'Solve a formula for one of its variables: in one move, in several moves, and when the variable '
                   'sits in a fraction.',
    'exit_bar': 9,
    'exit_mode': 'one',                            # each Exit Ticket answer is one formula
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Solve a formula for one of its variables: in one move, in several moves, and when the variable sits in '
                   'a fraction or a denominator. The formulas come from science, geometry and money, such as d = rt, '
                   'y = mx + b and A = (1/2)bh. Each skill has a worked solution with one move per line, then 25 practice '
                   'problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'algebra 1', 'rearranging formulas', 'literal equations', 'solving for a variable',
             'formulas', 'inverse operations', 'same operation on both sides', 'clearing fractions',
             'variable in the denominator', 'slope-intercept form', 'physics formulas', 'chemistry formulas',
             'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json), and
# mistake ids from the shared list (/mnt/project-files/diagnostic-platform/mistakes.json).  An id is type.name.
# To change an id, change it here and rebuild.
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key        id                                         short name                                  tab    sheet that teaches it (None: this one)
    ('one',      'rearrange-formula-one-move',              'Solving a formula in one move',            's1',  None),
    ('several',  'rearrange-formula-several-moves',         'Solving a formula in several moves',       's2',  None),
    ('frac',     'rearrange-formula-variable-in-fraction',  'A variable in a fraction',                 's3',  None),
    ('two',      'solve-two-step-equation',                 'Two-step equations',                       None,  4),
    ('whole',    'solve-two-step-whole-side-divided',       'A whole side divided or in parentheses',   None,  4),
    ('formula',  'substitute-into-formula',                 'Substituting into a formula',              None,  3),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'sameOp':    ('signs.moved-term', 'A term was removed by repeating its operation, not by undoing it.',
                  'Check the move. A term that is added is removed by subtracting, and a term that is subtracted is removed by adding.'),
    'oneSide':   ('procedure.one-side-only', 'A move was done to one side of the formula only.',
                  'Check both sides of the line. The same move goes on the left side and on the right side.'),
    'mulDiv':    ('procedure.multiply-divide-reversed', 'Multiplying and dividing were swapped, or a division was done upside down.',
                  'Check the move. Something that multiplies the variable is removed by dividing, and something that divides it is removed by multiplying.'),
    'order':     ('procedure.not-every-term', 'The moves were done out of order, and a term was left out of one of them.',
                  'Check the order. Undo the last operation first, and apply each move to the whole side.'),
    'negLost':   ('signs.divided-without-the-negative-sign', 'The negative sign in front of the variable was left out of the move.',
                  'Check the sign in front of the variable. A subtracted variable takes one more move: multiply both sides by negative 1, or divide by the negative number.'),
    'negDist':   ('signs.distribute-negative', 'A negative was not carried to every term.',
                  'Check the sign of each term after you multiply or divide a side by a negative. Each term on that side changes its sign.'),
    'otherKind': ('procedure.undid-with-the-other-kind-of-operation',
                  'The move was the other kind of operation, such as dividing to undo an addition.',
                  'Check how the term is attached to the variable. Adding and subtracting undo each other, and multiplying and dividing undo each other.'),
    'notAlone':  ('procedure.variable-still-in-the-answer', 'The variable to solve for is still in the answer.',                           # NEW
                  'Check your answer for the variable you are solving for. It belongs alone on one side, and the other side has none of it.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# The mistake ids above that are not in the shared list yet.  The sheet's tag file proposes them (new_mistakes),
# and the diagnostic thread merges them; take an id out of this list once it is in mistakes.json.
NEW_MISTAKES = []          # the one this sheet proposed (procedure.variable-still-in-the-answer) was merged into the shared list on 2026-12-26

# How the tag file proposes each of them to the shared list: id: (label, what happened, the skill it points to).
# The "Check ..." line is the one in the table above.
NEW_MISTAKE_TEXT = {}

# Which skill a problem pattern practices (patterns are named in shell/formula_gen.js; the first two letters decide).
PATTERN_SKILL = {'oa': 'one', 'om': 'one', 'od': 'one', 'sa': 'several', 'sp': 'several', 'st': 'several', 'sn': 'several',
                 'fc': 'frac', 'fn': 'frac', 'fw': 'frac', 'fd': 'frac', 'fp': 'frac'}

# Lines of the shared Practice and Check tabs that this sheet words its own way: its answers are formulas.
TEXT = {
    'practice_format': 'Enter what the variable equals. Use / for a fraction, and put parentheses around a top or a bottom that has more than one term: '
                       'type (y - b)/m. Other correct forms are accepted too, such as y/m - b/m. '
                       'The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'quick_intro': '%s problems. The move for each line is named above it. Fill in each blank.',
    'word_intro': 'This tab is optional. Each problem is a short story about a formula like the ones on this sheet.',
    'word_how': 'Find the formula in the story and the variable the question asks for. Solve the formula for that variable on paper, '
                'with one move per line, then enter what the variable equals. There is no time limit. '
                'If an answer is not right, the steps show one way to solve the formula.',
    'word_format': 'Enter the side without the variable, such as d/r. Put parentheses around a top or a bottom that has more than one term.',
}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'In a physics course, a car that starts at speed $u$ and gains speed at a steady rate $a$ for a time $t$ reaches the speed $v = u + at$. '
        r'A lab question may give the two speeds and the rate, and ask for the time. '
        r'Solving the formula for $t$ once gives the time for any set of measurements. '
        r'The physics is in the formula. Getting $t$ alone uses the skills on this sheet, and each move below is marked with the skill that teaches it.',
    ],
    'src': 'v = u + at ; t',
    # which skill each kind of move is marked with
    'marks': {'sub': 'several', 'div': 'one', 'flip': 'one'},
    'after': r'With $t$ alone, each new set of measurements takes one substitution. '
             r'A car that goes from $5$ meters per second to $25$ meters per second, gaining $4$ meters per second each second, '
             r'takes $\dfrac{25 - 5}{4} = 5$ seconds. Chemistry, economics and statistics courses use formulas the same way.',
    'check_title': 'Before You Start',
    'check_intro': 'These three questions use skills from earlier sheets. There is no time limit. '
                   'If one gives you trouble, the note under it names the sheet that teaches the skill.',
}

# The three opening questions have a plain number answer.  'check' says what the question asks, so the checker
# can work the answer out on its own:  ('solve', equation, letter)   ('value', expression, {letter: number})
PREREQ = [
    {'kind': 'num', 'tex': r'4x - 7 = 21', 'skill': 'two',
     'prompt': 'Solve for $x$.',
     'check': ('solve', r'4x - 7 = 21', 'x'), 'answer': 'F(21 + 7, 4)', 'wrongs': [('sameOp', 'F(21 - 7, 4)'), ('mulDiv', '(21 + 7) * 4')],
     'steps': [r'Add $7$ to both sides: $4x = 28$.',
               r'Divide both sides by $4$: $x = 7$.']},
    {'kind': 'num', 'tex': r'\dfrac{x + 3}{2} = 7', 'skill': 'whole',
     'prompt': 'Solve for $x$.',
     'check': ('solve', r'\dfrac{x + 3}{2} = 7', 'x'), 'answer': '7 * 2 - 3',
     'wrongs': [('order', '(7 - 3) * 2'), ('mulDiv', 'F(7, 2) - 3'), ('sameOp', '7 * 2 + 3')],
     'steps': [r'The whole top is divided by $2$, so multiply both sides by $2$ first: $x + 3 = 14$.',
               r'Subtract $3$ from both sides: $x = 11$.']},
    {'kind': 'num', 'tex': r'\dfrac{1}{2}bh', 'skill': 'formula',
     'prompt': 'Find the value of this expression when $b$ is $6$ and $h$ is $5$.',
     'check': ('value', r'\dfrac{1}{2}bh', {'b': 6, 'h': 5}), 'answer': 'F(1, 2) * 6 * 5', 'wrongs': [],
     'steps': [r'Write each value in parentheses in place of its letter: $\dfrac{1}{2}(6)(5)$.',
               r'Multiply: $6 \cdot 5$ is $30$, and half of $30$ is $15$.']},
]

SEE = {
    'title': 'See It: Layers Around a Variable',
    'intro': 'A formula builds an expression around a variable one operation at a time. In this figure, each operation is a layer around the variable. '
             'The first operation is the inside layer, and the last one is the outside layer.',
    'howto': 'Choose a formula. The row under it lists operations you can do to both sides. Press one, or drag it onto the formula. '
             'The operation that undoes the outside layer takes that layer off, and the other side of the formula changes with it. '
             'Any other operation is turned away, and the note under the figure says why. Take the layers off until the variable is alone. '
             'The line under the figure is the formula as it stands, and each move is listed below it.',
    'presets': ['y = mx + b ; x', 'm = (a + b)/2 ; a', 'y = m(x - h) + k ; x'],
    'try': 'Solve all three formulas. In the second one, the division is the outside layer, so it comes off first. '
           'In the third one, choose an operation for an inside layer first, and read the note. Then press Undo and watch a layer go back on.',
    'idea': 'Undo the operations in the reverse of the order they were done. The last one done is the first one undone.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, side, place): the step number in the chain (from 0), 'L' or 'R', and the place of the
# piece on that side (from 0).  tools/show_formula.js lists the places of a problem.
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'one', 'title': 'Skill 1: One Move', 'short': 'One Move',
        'intro': 'A formula relates several variables. Solving it for one variable means getting that variable alone on one side. '
                 'The other letters stay as letters: treat each one like a number you do not know yet. '
                 'When one operation stands between the variable and being alone, one move is enough.',
        'steps': [
            'Find the variable you are solving for, and name what is done to it: something is added to it, subtracted from it, multiplied by it, or it is divided by something.',
            'Undo that operation on both sides. Subtracting undoes adding, adding undoes subtracting, dividing undoes multiplying, and multiplying undoes dividing.',
            'If the variable ends up alone on the right, write the formula again with the variable on the left.',
            'Check: the variable you solved for appears once, alone on its side.',
        ],
        'note': r'Dividing by a letter is written as a fraction: $d$ divided by $r$ is $\dfrac{d}{r}$. '
                r'The answer to a formula problem is another formula, not a number.',
        'worked': [
            {'label': 'Worked example: undo a multiplication', 'src': 'd = rt ; t'},
            {'label': 'Worked example: undo an addition', 'src': 'K = C + 273 ; C'},
        ],
        'mistakes': [
            ('A term changes sides without the opposite operation.',
             r'In $K = C + 273$, the $273$ is added to $C$. Subtracting $273$ from both sides gives $K - 273 = C$. '
             r'Writing $K + 273 = C$ repeats the addition and does not undo it.',
             r'Name the operation that is done to the variable, then do the opposite one on both sides.'),
            ('A multiplication is undone by subtracting.',
             r'In $d = rt$, the $r$ multiplies $t$. Dividing both sides by $r$ gives $\dfrac{d}{r} = t$. '
             r'Writing $d - r = t$ uses the other kind of operation.',
             r'Letters written side by side are multiplied, and division undoes multiplication.'),
            ('The division is written upside down.',
             r'From $d = rt$, dividing both sides by $r$ puts $r$ on the bottom: $t = \dfrac{d}{r}$. '
             r'Writing $t = \dfrac{r}{d}$ divides the other way.',
             r'The side you divide goes on top, and what you divide by goes on the bottom.'),
        ],
        'faded': [
            {'src': 'A = lw ; w', 'blanks': [(0, 'L', 3)]},
            {'src': 's = d/t ; d', 'blanks': [(0, 'L', 0)]},
        ],
        'quick': [                                 # the four operations in turn, then products of three
            {'src': 'T = p + x ; p', 'blanks': [(0, 'L', 1)]},
            {'src': 'F = ma ; a', 'blanks': [(0, 'L', 3)]},
            {'src': 'N = G - d ; G', 'blanks': [(0, 'L', 1)]},
            {'src': 'P = W/t ; W', 'blanks': [(0, 'L', 0)]},
            {'src': 'V = IR ; R', 'blanks': [(0, 'L', 3)]},
            {'src': 'p = mv ; m', 'blanks': [(0, 'L', 3)]},
            {'src': 'W = Fd ; F', 'blanks': [(0, 'L', 3)]},
            {'src': 'I = Prt ; r', 'blanks': [(0, 'L', 3)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'several', 'title': 'Skill 2: Several Moves', 'short': 'Several Moves',
        'intro': 'Most formulas do more than one thing to the variable. Undo the operations one at a time, in the reverse of the order they were done: '
                 'the last operation done to the variable is the first one to undo.',
        'steps': [
            r'Read what happens to the variable, in order. In $y = mx + b$, the variable $x$ is multiplied by $m$ first, and then $b$ is added.',
            r'Undo the last operation first, on both sides. Here that is the addition, so subtract $b$ from both sides.',
            r'Undo the next operation, and keep going until the variable is alone. Write one move per line.',
            r'If a negative sign is left in front of the variable, multiply both sides by $-1$. Each term on the other side changes its sign.',
        ],
        'note': r'When you divide a side that has two terms, the whole side is divided. Write it as one fraction, such as $\dfrac{y - b}{m}$. '
                r'Parentheses change the order: in $P = 2(l + w)$, the multiplication by $2$ was done last, so it is undone first.',
        'worked': [
            {'label': 'Worked example', 'src': 'y = mx + b ; x'},
            {'label': 'Worked example: parentheses', 'src': 'P = 2(l + w) ; w'},
            {'label': 'Worked example: a subtracted variable', 'src': '2x - 5y = 10 ; y'},
        ],
        'mistakes': [
            ('The division comes first and reaches only one term.',
             r'From $y = mx + b$, dividing by $m$ before removing $b$ can end as $x = \dfrac{y}{m} - b$, where $y$ is divided and $b$ is not. '
             r'Subtracting $b$ first gives $y - b = mx$, and then the whole left side is divided: $x = \dfrac{y - b}{m}$.',
             r'Undo the addition or the subtraction first. When you divide, draw one fraction bar under the whole side.'),
            ('A negative sign reaches only the first term.',
             r'From $P = R - C$, subtracting $R$ from both sides gives $P - R = -C$. Multiplying both sides by $-1$ changes the sign of each term: '
             r'$-P + R = C$, which is $C = R - P$. Writing $C = -P - R$ changes only the first sign.',
             r'After you multiply a side by $-1$, check the sign of each term on that side.'),
            ('The negative sign in front of the variable is dropped.',
             r'From $P - R = -C$, writing $C = P - R$ leaves out the last move. The variable still has a negative sign in front, '
             r'so both sides are multiplied by $-1$ to get $C = R - P$.',
             r'Look at the sign in front of the variable before you write the answer.'),
        ],
        'faded': [
            {'src': 'v = u + at ; t', 'blanks': [(0, 'L', 1), (1, 'L', 4)]},
            {'src': 'P = R - C ; C', 'blanks': [(0, 'L', 1), (1, 'L', 0), (1, 'L', 1)]},
        ],
        'quick': [                                 # two moves, parentheses, three terms, then a subtracted variable
            {'src': 'C = 25 + 3n ; n', 'blanks': [(0, 'L', 1), (1, 'L', 4)]},
            {'src': 'y = mx - c ; x', 'blanks': [(0, 'L', 1), (1, 'L', 4)]},
            {'src': '3x + 4y = 12 ; y', 'blanks': [(0, 'R', 1), (1, 'R', 4)]},
            {'src': 'k = 2(T + r) ; T', 'blanks': [(0, 'L', 3), (1, 'L', 5)]},
            {'src': 'P = a + b + c ; a', 'blanks': [(0, 'L', 1), (1, 'L', 2)]},
            {'src': 'x - y = 5 ; y', 'blanks': [(0, 'R', 1), (1, 'R', 0), (1, 'R', 1)]},
            {'src': 'y = 8 - 2x ; x', 'blanks': [(0, 'L', 1), (1, 'L', 4), (2, 'L', 1), (2, 'L', 2)]},
            {'src': '3x - 4y = 12 ; y', 'blanks': [(0, 'R', 1), (1, 'R', 4), (2, 'R', 1), (2, 'R', 2)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'frac', 'title': 'Skill 3: The Variable in a Fraction', 'short': 'The Variable in a Fraction',
        'intro': 'When the variable sits in a fraction, clear the fraction: multiply both sides by the denominator. '
                 'This is its own move. When the fraction is a whole side of the formula, it is the first move.',
        'steps': [
            'Find the fraction that holds the variable, and read its denominator.',
            'If a term is added to that fraction or subtracted from it, remove the term first, as in Skill 2. '
            'The term is outside the fraction, so it was done last.',
            'Multiply both sides by the denominator. On the side with the fraction, the denominator cancels. '
            'On the other side, it multiplies the whole side, so use parentheses when that side has two terms.',
            'Solve what is left with Skills 1 and 2.',
            'If the variable was in the denominator, it is now multiplied by the other side. Divide both sides by what multiplies it.',
        ],
        'note': r'A fraction in front of a product, as in $A = \dfrac{1}{2}bh$, divides the whole product by $2$. '
                r'Multiplying both sides by $2$ clears it.',
        'worked': [
            {'label': 'Worked example', 'src': 'A = (1/2)bh ; h'},
            {'label': 'Worked example: a whole side over a number', 'src': 'm = (a + b)/2 ; a'},
            {'label': 'Worked example: the variable in the denominator', 'src': 'I = V/R ; R'},
        ],
        'mistakes': [
            ('The denominator multiplies one side only.',
             r'From $A = \dfrac{1}{2}bh$, multiplying both sides by $2$ gives $2A = bh$. '
             r'Writing $A = bh$ clears the fraction on the right and leaves the left side as it was.',
             r'Write the multiplication on both sides of the same line.'),
            ('A term on the top of the fraction is removed before the fraction is cleared.',
             r'In $m = \dfrac{a + b}{2}$, the whole sum $a + b$ is divided by $2$. Subtracting $b$ first leads to $a = 2(m - b)$, '
             r'which treats $b$ as if it were not divided. Multiplying both sides by $2$ first gives $2m = a + b$, and then $a = 2m - b$.',
             r'A fraction bar groups its whole top. Clear the fraction, then remove the term.'),
            ('A variable in the denominator ends up on the bottom again.',
             r'From $I = \dfrac{V}{R}$, multiplying both sides by $R$ gives $IR = V$, and dividing both sides by $I$ gives $R = \dfrac{V}{I}$. '
             r'Writing $R = \dfrac{I}{V}$ turns the fraction upside down.',
             r'Multiply both sides by the denominator first, so the variable is on top before you divide.'),
        ],
        'faded': [
            {'src': 'V = (1/3)Bh ; h', 'blanks': [(0, 'L', 0), (1, 'L', 3)]},
            {'src': 'D = m/V ; V', 'blanks': [(0, 'L', 0), (1, 'R', 3)]},
        ],
        'quick': [                                 # a fraction in front, a whole side divided, a denominator, then a term to remove
            {'src': 'A = bh/2 ; b', 'blanks': [(0, 'L', 0), (1, 'L', 3)]},
            {'src': 'K = (1/2)mv^2 ; m', 'blanks': [(0, 'L', 0)]},
            {'src': 'z = (x - m)/s ; x', 'blanks': [(0, 'L', 0), (1, 'L', 1)]},
            {'src': 'p = (a - k)/2 ; k', 'blanks': [(0, 'L', 0), (1, 'L', 1), (2, 'L', 0), (2, 'L', 1)]},
            {'src': 'a = F/m ; m', 'blanks': [(0, 'L', 0), (1, 'R', 3)]},
            {'src': 'P = nRT/V ; V', 'blanks': [(0, 'L', 0), (1, 'R', 3)]},
            {'src': 'T = n/4 + 40 ; n', 'blanks': [(0, 'L', 1), (1, 'L', 0)]},
            {'src': 'F = (9/5)C + 32 ; C', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'L', 7)]},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/formula_gen.js
# that produces problems of the same shape, used for "Try a similar one" and More Practice.
# mode 'one': the answer is one formula.
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'One Move', 'one'),
    ('s2', 'Skill 2', 'Several Moves', 'one'),
    ('s3', 'Skill 3', 'The Variable in a Fraction', 'one'),
    ('mix', 'Mixed', 'Mixed Practice', 'one'),
]

SETS = {
    's1': [
        ('S = C + m ; m', 'oa1'), ('T = p + x ; x', 'oa1'), ('w = F + 25 ; F', 'oa1'), ('s + n = h ; n', 'oa1'),
        ('P = R - C ; R', 'oa2'), ('C = K - 273 ; K', 'oa2'), ('t - 3 = V ; t', 'oa2'), ('r - T = d ; r', 'oa2'),
        ('d = rt ; r', 'om1'), ('A = bh ; h', 'om1'), ('V = IR ; I', 'om1'), ('F = ma ; m', 'om1'), ('W = Fd ; d', 'om1'), ('P = IV ; V', 'om1'),
        ('D = m/V ; m', 'od1'), ('P = F/A ; F', 'od1'), ('a = F/m ; F', 'od1'), ('I = V/R ; V', 'od1'),
        ('P = 4s ; s', 'om2'), ('C = 2πr ; r', 'om2'), ('I = Prt ; t', 'om2'), ('V = lwh ; h', 'om2'), ('E = mc^2 ; m', 'om2'),
        ('A = 2πrh ; h', 'om2'), ('V = πr^2h ; h', 'om2'),
    ],
    's2': [
        ('y = mx + b ; m', 'sa1'), ('v = u + at ; a', 'sa1'), ('P = 2l + 2w ; l', 'sa1'), ('b = 3t + d ; t', 'sa1'),
        ('P = nc - f ; n', 'sa2'), ('S = 180n - 360 ; n', 'sa2'), ('w = sF - 17 ; F', 'sa2'),
        ('Ax + By = C ; y', 'sa3'), ('5x + 2y = 9 ; x', 'sa3'), ('2x + 5y = 20 ; y', 'sa3'),
        ('P = 2(l + w) ; l', 'sp1'), ('S = 180(n - 2) ; n', 'sp1'), ('7(u - V) = A ; u', 'sp1'), ('y - k = m(x - h) ; x', 'sp1'),
        ('P = a + b + c ; b', 'st1'), ('h = y - m - z ; y', 'st1'),
        ('N = G - d ; d', 'sn1'), ('t = 11 - s ; s', 'sn1'), ('k - v = z ; v', 'sn1'),
        ('C = 10 - 4m ; m', 'sn2'), ('4x - 3y = 24 ; y', 'sn2'), ('u = A - dP ; P', 'sn2'), ('h - Tb = a ; b', 'sn2'),
        ('A = P + Prt ; r', 'sa1'), ('T = 2πr^2 + 2πrh ; h', 'sa1'),
    ],
    's3': [
        ('A = (1/2)bh ; b', 'fc1'), ('V = (1/3)Bh ; B', 'fc1'), ('d = (1/2)at^2 ; a', 'fc1'),
        ('A = bh/2 ; h', 'fn1'), ('P = nRT/V ; T', 'fn1'), ('F = mv^2/r ; m', 'fn1'),
        ('m = (a + b)/2 ; b', 'fw1'), ('a = (v - u)/t ; v', 'fw1'), ('(d + p)/6 = c ; d', 'fw1'),
        ('A = (a + b + c)/3 ; b', 'fw2'), ('w = (P + y + b)/3 ; y', 'fw2'),
        ('a = (v - u)/t ; u', 'fw3'), ('z = (x - m)/s ; m', 'fw3'),
        ('P = F/A ; A', 'fd1'), ('8/C = u ; C', 'fd1'), ('P = W/t ; t', 'fd1'), ('13/a = T ; a', 'fd1'),
        ('F = mv^2/r ; r', 'fd2'), ('a = v^2/r ; r', 'fd2'),
        ('a = (v - u)/t ; t', 'fd3'), ('R = (B - A)/n ; n', 'fd3'),
        ('y = x/a + b ; x', 'fp1'), ('y = (2/3)x + b ; x', 'fp2'),
        ('C = (5/9)(F - 32) ; F', 'fn2'), ('A = (1/2)h(a + b) ; b', 'fc2'),
    ],
    'mix': [
        ('A = lw ; l', 'om1'), ('F + 11 = s ; F', 'oa1'), ('P = nRT/V ; n', 'fn1'), ('C = a + bn ; n', 'sa1'),
        ('B = n - 26 ; n', 'oa2'), ('s = (d + z)/4 ; d', 'fw1'), ('v - p = d ; p', 'sn1'), ('W = mg ; m', 'om1'),
        ('r/z = w ; z', 'fd1'), ('R = 6p - c ; p', 'sa2'), ('Q = mcT ; c', 'om2'), ('V = (1/3)πr^2h ; h', 'fc1'),
        ('3x + 4y = 12 ; x', 'sa3'), ('p = w/3 ; w', 'od1'), ('T = (a - b)/c ; b', 'fw3'), ('6(s + u) = C ; s', 'sp1'),
        ('y = mx + b ; b', 'oa1'), ('t = xz/u ; u', 'fd2'), ('u = 12 - 7n ; n', 'sn2'), ('h = PB/8 ; B', 'fn1'),
        ('T = x + y + z ; z', 'st1'), ('m/5 - r = A ; m', 'fp1'), ('A = (a + b + c)/3 ; a', 'fw2'), ('p = (2/5)u + 14 ; u', 'fp2'),
        ('A = (1/2)h(a + b) ; a', 'fc2'),
    ],
}

# Find the Mistake: a formula, the mistake made in its solution (key, which place it can happen), the skill,
# and the four choices for what went wrong (mistake keys; the first listed need not be the right one).
FIND = [
    {'src': 'c = 2y + T ; y', 'inj': ('sameOp', 0), 'skill': 'several', 'choices': ['oneSide', 'sameOp', 'mulDiv', 'order']},
    {'src': 'k = (p + c)/8 ; p', 'inj': ('order', 0), 'skill': 'frac', 'choices': ['order', 'mulDiv', 'sameOp', 'negDist']},
    {'src': 'g - q = d ; q', 'inj': ('negDist', 0), 'skill': 'several', 'choices': ['negLost', 'sameOp', 'oneSide', 'negDist']},
    {'src': 'm = (3/2)T - R ; T', 'inj': ('mulDiv', 1), 'skill': 'frac', 'choices': ['otherKind', 'oneSide', 'mulDiv', 'sameOp']},
    {'src': 'Ad = V ; A', 'inj': ('otherKind', 0), 'skill': 'one', 'choices': ['otherKind', 'mulDiv', 'negLost', 'sameOp']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional, the last Practice tab).  Two per skill tab, in the order of the tabs.
# Each story gives a formula and asks for one of its variables, so the answer is graded and tagged like any
# other problem.  The checker ties each part to the formula:
#   story    shows the formula as the page writes it, and says "Solve the formula for" the variable; a number
#            in the story is a number of the formula ('words' gives the number a word stands for)
#   label    what the answer box is called
#   setup    shows the formula again and names the first move
#   answer   shows the solved formula as the page writes it; 'example' is the worked case it closes with:
#            the value of each other variable, the value the variable then has, and each number as the text shows it
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'one',
    'items': [
        {'skill': 'one', 'src': 'I = Prt ; P', 'label': 'What P equals',
         'story': r'Simple interest on a loan is $I = Prt$: the amount borrowed $P$, times the yearly rate $r$, times the number of years $t$. '
                  r'A lender knows the interest, the rate and the time, and needs the amount borrowed. Solve the formula for $P$.',
         'setup': r'In $I = Prt$, the variable $P$ is multiplied by $r$ and by $t$. One division undoes both: divide both sides by $rt$.',
         'answer': r'The amount borrowed is the interest divided by the rate and the time: $P = \dfrac{I}{rt}$. '
                   r'For example, $120$ dollars of interest at a rate of $0.05$ for $3$ years means that $800$ dollars were borrowed.',
         'example': ({'I': '120', 'r': '0.05', 't': '3'}, '800')},
        {'skill': 'one', 'src': 'S = L - D ; L', 'label': 'What L equals',
         'story': r'A store finds a sale price with $S = L - D$: the list price $L$ minus the discount $D$. '
                  r'A shopper reads the sale price and the discount on a tag and wants the list price. Solve the formula for $L$.',
         'setup': r'In $S = L - D$, the discount $D$ is subtracted from $L$. Adding $D$ to both sides undoes the subtraction.',
         'answer': r'The list price is the sale price plus the discount: $L = S + D$. '
                   r'A sale price of $42$ dollars with a discount of $8$ dollars means a list price of $50$ dollars.',
         'example': ({'S': '42', 'D': '8'}, '50')},
        {'skill': 'several', 'src': 'C = 3 + 2m ; m', 'label': 'What m equals',
         'story': r'A ride service charges $3$ dollars to start a ride and $2$ dollars for each mile, so a ride of $m$ miles costs $C = 3 + 2m$ dollars. '
                  r'A rider has a set amount to spend and wants the number of miles it covers. Solve the formula for $m$.',
         'setup': r'In $C = 3 + 2m$, the variable $m$ is multiplied by $2$, and then $3$ is added. Undo the addition first, then the multiplication.',
         'answer': r'The number of miles is $m = \dfrac{C - 3}{2}$. With $15$ dollars to spend, the ride can be $6$ miles long.',
         'example': ({'C': '15'}, '6')},
        {'skill': 'several', 'src': 'P = 2l + 2w ; w', 'label': 'What w equals',
         'story': r'The perimeter of a rectangle is $P = 2l + 2w$, where $l$ is the length and $w$ is the width. '
                  r'A gardener has a fixed amount of fence for the perimeter and has chosen the length. Solve the formula for $w$ to get the width.',
         'setup': r'In $P = 2l + 2w$, the variable $w$ is multiplied by $2$, and then $2l$ is added. '
                  r'Subtract $2l$ from both sides first, then divide both sides by $2$.',
         'answer': r'The width is $w = \dfrac{P - 2l}{2}$. With $40$ feet of fence and a length of $12$ feet, the width is $8$ feet.',
         'example': ({'P': '40', 'l': '12'}, '8')},
        {'skill': 'frac', 'src': 'A = (a + b + c)/3 ; c', 'label': 'What c equals',
         'story': r'The mean of three test scores $a$, $b$ and $c$ is $A = \dfrac{a + b + c}{3}$. '
                  r'A student knows the first two scores and the mean they are aiming for. Solve the formula for $c$, the third score.',
         'words': {'three': 3},
         'setup': r'In $A = \dfrac{a + b + c}{3}$, the whole sum is divided by $3$. Clear the fraction first: multiply both sides by $3$. Then remove $a$ and $b$.',
         'answer': r'The third score is $c = 3A - a - b$. With scores of $82$ and $90$ and a goal of $88$ for the mean, the third score has to be $92$.',
         'example': ({'a': '82', 'b': '90', 'A': '88'}, '92')},
        {'skill': 'frac', 'src': 's = d/t ; t', 'label': 'What t equals',
         'story': r'Average speed is $s = \dfrac{d}{t}$: the distance $d$ divided by the time $t$. '
                  r'A driver knows the distance of a trip and the average speed to expect, and wants the time. Solve the formula for $t$.',
         'setup': r'In $s = \dfrac{d}{t}$, the variable $t$ is in the denominator. Multiply both sides by $t$ first, so that $t$ is on top. Then divide both sides by $s$.',
         'answer': r'The time is the distance divided by the speed: $t = \dfrac{d}{s}$. A trip of $150$ miles at $50$ miles per hour takes $3$ hours.',
         'example': ({'d': '150', 's': '50'}, '3')},
    ],
}

# Exit Ticket: ten problems that touch the three skills of the sheet, answered together.
EXIT = [
    ('F = kx ; x', 'om1'), ('h = tk + C ; k', 'sa1'), ('B = (1/2)vz ; v', 'fc1'), ('R = x - 16 ; x', 'oa2'), ('P = 2(b + w) ; b', 'sp1'),
    ('F = b/P ; P', 'fd1'), ('3x - 2y = 6 ; y', 'sn2'), ('r = C/n ; C', 'od1'), ('(h + d)/4 = T ; h', 'fw1'), ('t = (2/3)C - 9 ; C', 'fp2'),
]

# ---------------------------------------------------------------------------------------------------------
# Formulas with an equals sign in the lesson text, and what each one claims.  The checker reads every formula
# in the built page, requires each one that has an equals sign to be listed here, and confirms the claim.
#   'given'                    a formula or an equation as it is posed; nothing to confirm
#   ('same', base, letter)     solved for that letter, it gives what the base formula gives
#   ('differs', base, letter)  solved for that letter, it does not give what the base formula gives (shown as a mistake)
#   'true'                     a statement about numbers that holds
# ---------------------------------------------------------------------------------------------------------
FORMULAS = {
    r'v = u + at': 'given', r'\dfrac{25 - 5}{4} = 5': 'true',
    r'4x - 7 = 21': 'given', r'4x = 28': ('same', r'4x - 7 = 21', 'x'), r'x = 7': ('same', r'4x - 7 = 21', 'x'),
    r'\dfrac{x + 3}{2} = 7': 'given', r'x + 3 = 14': ('same', r'\dfrac{x + 3}{2} = 7', 'x'), r'x = 11': ('same', r'\dfrac{x + 3}{2} = 7', 'x'),
    r'K = C + 273': 'given', r'K - 273 = C': ('same', r'K = C + 273', 'C'), r'K + 273 = C': ('differs', r'K = C + 273', 'C'),
    r'd = rt': 'given', r'\dfrac{d}{r} = t': ('same', r'd = rt', 't'), r'd - r = t': ('differs', r'd = rt', 't'),
    r't = \dfrac{d}{r}': ('same', r'd = rt', 't'), r't = \dfrac{r}{d}': ('differs', r'd = rt', 't'),
    r'y = mx + b': 'given', r'x = \dfrac{y}{m} - b': ('differs', r'y = mx + b', 'x'), r'y - b = mx': ('same', r'y = mx + b', 'x'),
    r'x = \dfrac{y - b}{m}': ('same', r'y = mx + b', 'x'),
    r'P = 2(l + w)': 'given',
    r'P = R - C': 'given', r'P - R = -C': ('same', r'P = R - C', 'C'), r'-P + R = C': ('same', r'P = R - C', 'C'),
    r'C = R - P': ('same', r'P = R - C', 'C'), r'C = -P - R': ('differs', r'P = R - C', 'C'), r'C = P - R': ('differs', r'P = R - C', 'C'),
    r'A = \dfrac{1}{2}bh': 'given', r'2A = bh': ('same', r'A = \dfrac{1}{2}bh', 'h'), r'A = bh': ('differs', r'A = \dfrac{1}{2}bh', 'h'),
    r'm = \dfrac{a + b}{2}': 'given', r'a = 2(m - b)': ('differs', r'm = \dfrac{a + b}{2}', 'a'), r'2m = a + b': ('same', r'm = \dfrac{a + b}{2}', 'a'),
    r'a = 2m - b': ('same', r'm = \dfrac{a + b}{2}', 'a'),
    r'I = \dfrac{V}{R}': 'given', r'IR = V': ('same', r'I = \dfrac{V}{R}', 'R'), r'R = \dfrac{V}{I}': ('same', r'I = \dfrac{V}{R}', 'R'),
    r'R = \dfrac{I}{V}': ('differs', r'I = \dfrac{V}{R}', 'R'),
}

# Expressions the lesson text says are equal: (left, right, equal?, the words that say so).
# The checker works out both sides, and it looks for the words in the lesson, so a changed sentence has to be checked again here.
IDENTITIES = [
    (r'6 \cdot 5', r'30', True, r'$6 \cdot 5$ is $30$'),
    (r'\dfrac{1}{2} \cdot 30', r'15', True, r'half of $30$ is $15$'),
    (r'\dfrac{1}{2}(6)(5)', r'15', True, r'$\dfrac{1}{2}(6)(5)$'),
    (r'-1(P - R)', r'-P + R', True, r'Multiplying both sides by $-1$ changes the sign of each term'),
    (r'-1(P - R)', r'-P - R', False, r'Writing $C = -P - R$ changes only the first sign'),
    (r'd \div r', r'\dfrac{d}{r}', True, r'$d$ divided by $r$ is $\dfrac{d}{r}$'),
]
