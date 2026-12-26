# -*- coding: utf-8 -*-
"""Algebra Foundations 5: Multi-Step Equations.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  Problems are written in the short text
form that shell/linear.js reads, for example '8 - 3(x - 2) = 5'; the page works out the steps, the answer
and the answers that common mistakes produce from that text, and ../verify.py checks all of it with sympy.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 5,
    'storage': 'lcc:algebra-foundations-5',        # the browser storage key for a student's answers
    'kinds': ['linear'],                           # the problem models this sheet loads from shell/
    'figure': 'scale.js',                          # the See It figure, in this folder
    'next': 6,
    'leads': [{'title': 'SAT Math 1: Linear Equations', 'href': '../test-prep/sat/SAT-Math-1-Linear-Equations.html'}],
    'description': 'Solve linear equations that take several moves: variables on both sides, parentheses, '
                   'fractions and decimals, and the special cases with no solution or all real numbers.',
    'exit_bar': 9,
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Solve linear equations that take several moves: variables on both sides, parentheses, fractions and '
                   'decimals, proportions, and the special cases with no solution or all real numbers. Each skill has a '
                   'worked solution with one move per line, then 25 practice problems that check your answers, a mixed '
                   'set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'algebra 1', 'multi-step equations', 'linear equations', 'solving equations',
             'variables on both sides', 'distributive property', 'negative in front of parentheses', 'clearing fractions',
             'least common denominator', 'decimals', 'proportions', 'cross-multiplication', 'no solution',
             'all real numbers', 'infinitely many solutions', 'identity', 'balance scale', 'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Mistake ids follow the shared tagging guide: /mnt/project-files/diagnostic-platform/mistakes.json, version 1
# (renamed from this sheet's first ids on 2026-12-25 with that file's table of older ids).  An id is type.name,
# or a type alone when no named mistake fits (signs).  To change an id, change it here and rebuild.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json).
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key      id                                         short name                               tab    sheet that teaches it (None: this one)
    ('both',  'solve-linear-equation-both-sides',        'Variables on both sides',                's1',  None),
    ('dist',  'solve-linear-equation-distribute-first',  'Distribute first',                       's2',  None),
    ('clear', 'clear-fractions-linear-equation',         'Clear fractions and decimals',           's3',  None),
    ('prop',  'solve-proportion-equation',               'Proportions',                            's3',  None),
    ('count', 'linear-equation-solution-count',          'No solution or all real numbers',        's4',  None),
    ('two',     'solve-two-step-equation',               'Two-step equations',                     None,  4),
    ('minus',   'minus-before-parentheses',              'A minus sign in front of parentheses',   None,  3),
    ('fracmul', 'multiply-divide-fractions',             'Multiplying a whole number by a fraction', None, 2),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'negDist':   ('signs.distribute-negative', 'A negative was not carried to every term inside the parentheses.',
                  'Check the sign of each term after you distribute the negative.'),
    'firstOnly': ('procedure.distributed-first-term-only', 'Only the first term inside the parentheses was multiplied.',
                  'Check that each term inside the parentheses was multiplied.'),
    'skipTerm':  ('procedure.not-every-term', 'A whole-number term was not multiplied when the fractions were cleared.',
                  'Check that each term on both sides was multiplied, whole numbers included.'),
    'straight':  ('procedure.proportion-straight-across', 'The proportion was multiplied straight across.',
                  'Check the cross-multiplication: each numerator times the denominator on the other side.'),
    'sameOp':    ('signs.moved-term', 'A term changed sides without the opposite operation.',
                  'Check the line where a term leaves one side. The same operation goes on both sides.'),
    'inverted':  ('procedure.multiply-divide-reversed', 'The last division was done upside down.',
                  'Check the last step: divide both sides by the number in front of the variable.'),
    'opposite':  ('signs', 'The sign is the opposite of what it should be.',
                  'Check the signs in each line.'),
    'zeroNone':  ('concept.zero-read-as-no-solution', 'An answer of 0 was read as no solution.',
                  'Check the last line. Zero is a number, so an answer of 0 is one solution.'),
    'swapTF':    ('concept.no-solution-all-solutions-swapped', 'No solution and all real numbers were swapped.',
                  'Check the statement that is left. A true statement means all real numbers, and a false statement means no solution.'),
    'missedOne': ('concept.special-case-for-one-solution', 'The equation has one solution, and a special case was chosen.',
                  'Check whether a variable term is left after you collect the variable terms. If one is left, there is one solution.'),
    'gaveNumber': ('concept.number-for-special-case', 'The variable terms cancel, and one solution was given anyway.',
                   'Check what is left after the variable terms cancel. With no variable left, the answer is no solution or all real numbers.'),
    'fracTopBottom': ('procedure.whole-times-top-and-bottom', 'Both the top and the bottom of the fraction were multiplied.',
                      'Check the bottom of the fraction. A whole number multiplies the top only.'),
    'fracFlip':  ('procedure.flipped-to-multiply', 'The fraction was flipped before multiplying.',
                  'Check the fraction. It is flipped for division, not for multiplication.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# Which skill a problem pattern practices (patterns are named in shell/linear_gen.js; the first two letters decide).
PATTERN_SKILL = {'ts': 'two', 'vb': 'both', 'df': 'dist', 'cf': 'clear', 'dc': 'clear', 'pr': 'prop', 'sp': 'count'}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'In an economics course, a market settles at the price where the quantity buyers want equals the quantity sellers offer. '
        r'With demand $Q = 120 - 2P$ and supply $Q = 3(P - 10)$, that price is the solution of $120 - 2P = 3(P - 10)$. '
        r'Setting up the equation is the economics. Solving it uses the skills on this sheet, and each move below is marked with the skill that teaches it.',
    ],
    'src': '120 - 2P = 3(P - 10)',
    # which skill each kind of move is marked with
    'marks': {'dist': 'dist', 'var': 'both', 'const': 'both', 'div': 'both', 'flip': 'both'},
    'after': r'At a price of $30$, buyers want $60$ units and sellers offer $60$ units. '
             r'Chemistry, physics and statistics problems end in equations like this one too.',
    'check_title': 'Before You Start',
    'check_intro': 'These three questions use skills from earlier sheets. There is no time limit. '
                   'If one gives you trouble, the note under it names the sheet that teaches the skill.',
}

PREREQ = [
    {'kind': 'linear', 'src': '3x + 5 = 20', 'prompt': 'Solve for $x$.', 'skill': 'two'},
    {'kind': 'linear', 'src': '-2(x - 4)', 'prompt': 'Remove the parentheses.', 'skill': 'minus'},
    {'kind': 'num', 'tex': r'12 \cdot \dfrac{5}{6}', 'prompt': 'Multiply.', 'skill': 'fracmul',
     # the answer and each recognized wrong answer are formulas, worked out by the builder and again by the checker
     'answer': '12 * F(5, 6)',
     'wrongs': [('fracTopBottom', 'F(12 * 5, 12 * 6)'), ('fracFlip', '12 * F(6, 5)')],
     'steps': [r'Multiply the whole number by the top of the fraction: $12 \cdot 5 = 60$.',
               r'Divide by the bottom: $60 \div 6 = 10$.']},
]

SEE = {
    'title': 'See It: The Balance Scale',
    'intro': 'An equation says that two amounts are equal, like two pans that balance. '
             'On this scale, each bag marked $x$ holds the same unknown number of blocks, and each small square is one block.',
    'howto': 'Choose an equation. Drag a bag or a block off a pan, or press a button to take one from each pan at once. '
             'When only one pan changes, the scale tips. Take the same thing from both pans until the bags sit on one pan and the loose blocks on the other, '
             'then split both pans into equal groups to see what one bag holds. You can also drag a spare bag or block from the shelf under the scale onto a pan. '
             'The line under the scale is the equation for what is on the pans.',
    'presets': ['3x + 2 = x + 8', '4x + 1 = 2x + 7', '2x + 7 = 5x + 1'],
    'try': 'Solve all three equations. In the third one, the right pan has more bags, so the bags end up on the right. '
           'Then drag one block from one pan across to the other, and watch what the scale does.',
    'idea': 'An equation stays true when you do the same thing to both sides.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, side, place): the step number in the chain (from 0), 'L' or 'R', and the place of the
# term on that side (from 0).  'concl' asks for the conclusion: one solution, no solution or all real numbers.
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'both', 'title': 'Skill 1: Variables on Both Sides', 'short': 'Variables on Both Sides',
        'intro': 'When the variable appears on both sides, collect the variable terms on one side first. '
                 'What is left is a two-step equation.',
        'steps': [
            'Remove the smaller variable term from both sides. Subtract it if it is added, and add it if it is subtracted.',
            'Remove the number that sits with the variable term, from both sides.',
            'Divide both sides by the number in front of the variable.',
            'Check: substitute your answer into the original equation.',
        ],
        'note': 'Removing the smaller variable term keeps the number in front of the variable positive. '
                'Removing the other one also works, and the answer is the same.',
        'worked': [{'label': 'Worked example', 'src': '5x + 3 = 2x + 18'}],
        'mistakes': [
            ('A term changes sides without the opposite operation.',
             r'From $5x + 3 = 2x + 18$, writing $7x + 3 = 18$ adds $2x$ on the left and takes it away on the right. '
             r'Those are two different operations, so the new equation is not the same as the old one.',
             r'Write the operation on both sides of the same line. Subtracting $2x$ from both sides gives $3x + 3 = 18$.'),
            ('A subtracted term is removed by subtracting again.',
             r'In $9 - 2x = 3x - 16$, the term $2x$ is subtracted on the left. Adding $2x$ to both sides removes it and gives $9 = 5x - 16$.',
             r'A term that is added is removed by subtracting. A term that is subtracted is removed by adding.'),
            ('The last division is done upside down.',
             r'From $4x = 20$, dividing both sides by $4$ gives $x = 5$. Dividing $4$ by $20$ gives $\dfrac{1}{5}$, and that answer does not check.',
             r'Divide both sides by the number in front of the variable, then substitute your answer to check it.'),
        ],
        'faded': [
            {'src': '7x + 2 = 3x + 26', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '2x + 9 = 6x - 7', 'blanks': [(0, 'R', 0), (1, 'L', 0), (2, 'L', 0), (3, 'R', 0)]},
        ],
        'quick': [                                 # eight, from the plainest form to the ones with more to watch
            {'src': '6x + 5 = 2x + 29', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '8x + 3 = 5x + 24', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '4x - 9 = x + 6', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '3x - 8 = 7x + 12', 'blanks': [(0, 'R', 0), (1, 'L', 0), (2, 'L', 0), (3, 'R', 0)]},
            {'src': '2x + 20 = 7x - 10', 'blanks': [(0, 'R', 0), (1, 'L', 0), (2, 'L', 0), (3, 'R', 0)]},
            {'src': '9 - 2x = 3x - 16', 'blanks': [(0, 'R', 0), (1, 'L', 0), (2, 'L', 0), (3, 'R', 0)]},
            {'src': '5 - 3x = 2x + 30', 'blanks': [(0, 'R', 0), (1, 'L', 0), (2, 'L', 0), (3, 'R', 0)]},
            {'src': '6x + 1 = 2x + 4', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'dist', 'title': 'Skill 2: Distribute First', 'short': 'Distribute First',
        'intro': 'When an equation has parentheses, distribute first. Multiply each term inside the parentheses by the number in front, '
                 'and carry the sign of that number with it.',
        'steps': [
            'Distribute: multiply each term inside the parentheses by the number in front. A negative number in front changes the sign of each term inside.',
            'Combine like terms on each side.',
            'Solve as in Skill 1: variable terms on one side, numbers on the other, then divide.',
            'Check: substitute your answer into the original equation.',
        ],
        'note': r'A minus sign alone in front of parentheses stands for $-1$. Distribute it the same way.',
        'worked': [{'label': 'Worked example', 'src': '8 - 3(x - 2) = 5'}],
        'mistakes': [
            ('The negative reaches only the first term.',
             r'$-3(x - 2)$ is $-3x + 6$, because $-3$ times $-2$ is $+6$. Writing $-3x - 6$ changes the equation and the answer.',
             r'After you distribute a negative number, each sign inside the parentheses has changed.'),
            ('Only the first term is multiplied.',
             r'$3(x + 4)$ is $3x + 12$. Writing $3x + 4$ leaves the second term out of the multiplication.',
             r'Count the terms inside the parentheses, then count the products you wrote. The two counts match.'),
            ('A minus sign in front of parentheses is skipped.',
             r'$-(x - 4)$ means $-1$ times each term inside, so it is $-x + 4$. Writing $-x - 4$ changes only the first sign.',
             r'Read the minus sign as $-1$ and distribute it to each term.'),
        ],
        'faded': [
            {'src': '4(x - 3) = 20', 'blanks': [(0, 'L', 1), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '7 - 2(x + 5) = 9', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
        ],
        'quick': [
            {'src': '3(x + 4) = 27', 'blanks': [(0, 'L', 1), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '5(x - 2) = 3x + 6', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
            {'src': '2(3x - 1) = 4x + 10', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
            {'src': '-4(x - 1) = 20', 'blanks': [(0, 'L', 1), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '6 - (2x + 3) = 9', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
            {'src': '10 - 2(x - 3) = 4', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
            {'src': '-(x - 5) = 2x - 7', 'blanks': [(0, 'L', 1), (1, 'R', 0), (2, 'L', 0), (3, 'L', 0), (4, 'R', 0)]},
            {'src': '3(x - 1) + 2(x + 4) = 20', 'blanks': [(0, 'L', 1), (1, 'L', 3), (2, 'L', 0), (3, 'R', 0), (4, 'R', 0)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'clear', 'title': 'Skill 3: Clear Fractions and Decimals', 'short': 'Clear Fractions and Decimals',
        'intro': 'An equation with fractions or decimals can be turned into one with whole numbers. '
                 'Multiply both sides by one number that clears each denominator. This is its own move, and it comes first.',
        'steps': [
            r'Find the number to multiply by. For fractions, use the LCD: the smallest number that each denominator divides. '
            r'For decimals, use $10$, $100$ or $1000$: enough to move each decimal point to the end of its number.',
            'Multiply each term on both sides by that number, whole numbers included.',
            'Solve the whole-number equation with Skills 1 and 2.',
            'Check: substitute your answer into the original equation.',
        ],
        'note': 'A proportion is one fraction equal to one fraction. Cross-multiplying is the same move done once: '
                'it multiplies both sides by both denominators.',
        'worked': [
            {'label': 'Worked example', 'src': 'x/4 + 3 = x/2 - 1'},
            {'label': 'The same move with decimals', 'src': '0.5x + 1.2 = 2.7'},
            {'label': 'The same move with a proportion', 'src': '(x + 1)/4 = 3/2'},
        ],
        'mistakes': [
            ('Only the fractions are multiplied.',
             r'In $\dfrac{x}{4} + 3 = \dfrac{x}{2} - 1$, multiplying both sides by $4$ turns $3$ into $12$ and $1$ into $4$. '
             r'Leaving them as $3$ and $1$ applies the move to part of each side.',
             r'Each term on both sides was multiplied, whole numbers included.'),
            ('A fraction with two terms on top loses its parentheses.',
             r'$-\dfrac{x - 1}{3}$ times $6$ is $-2(x - 1)$, and that is $-2x + 2$. Without the parentheses, the negative reaches only the first term.',
             r'Keep the top of the fraction in parentheses when you multiply, then distribute the negative to each term.'),
            ('A proportion is multiplied straight across.',
             r'For $\dfrac{x}{6} = \dfrac{5}{3}$, cross-multiplying gives $3x = 30$. Multiplying top by top and bottom by bottom gives $5x = 18$, which is a different equation.',
             r'Each numerator is multiplied by the denominator on the other side.'),
        ],
        'faded': [
            {'src': 'x/3 + 2 = 6', 'blanks': [(0, 'L', 1), (0, 'R', 0), (1, 'R', 0)]},
            {'src': '2x/3 - 1 = x/2 + 1', 'blanks': [(0, 'L', 0), (0, 'L', 1), (0, 'R', 0), (0, 'R', 1), (1, 'R', 0), (2, 'R', 0)]},
        ],
        'quick': [                                 # fractions, then decimals, then proportions
            {'src': 'x/5 + 2 = 4', 'blanks': [(0, 'L', 1), (0, 'R', 0), (1, 'R', 0)]},
            {'src': 'x/2 + x/4 = 9', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'L', 0), (2, 'R', 0)]},
            {'src': 'x/3 - 1 = x/6 + 2', 'blanks': [(0, 'L', 0), (0, 'L', 1), (0, 'R', 1), (1, 'L', 0), (2, 'R', 0)]},
            {'src': 'x/2 - (x - 1)/3 = 2', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'L', 2), (2, 'L', 0), (3, 'R', 0)]},
            {'src': '0.3x + 1.5 = 3.6', 'blanks': [(0, 'L', 1), (0, 'R', 0), (1, 'R', 0), (2, 'R', 0)]},
            {'src': '1.2x + 0.4 = 0.8x + 2', 'blanks': [(0, 'L', 0), (0, 'R', 1), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0)]},
            {'src': 'x/8 = 3/4', 'skill': 'prop', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'R', 0)]},
            {'src': '(x + 3)/6 = 2/3', 'skill': 'prop', 'blanks': [(0, 'R', 0), (1, 'L', 1), (2, 'R', 0), (3, 'R', 0)]},
        ],
    },
    {
        'tab': 's4', 'skill': 'count', 'title': 'Skill 4: No Solution or All Real Numbers', 'short': 'No Solution or All Real Numbers',
        'intro': 'Most linear equations have one solution. Sometimes the variable terms cancel while you solve, '
                 'and what is left is a statement about numbers. Whether that statement is true or false gives the answer.',
        'steps': [
            'Simplify each side: distribute, then combine like terms.',
            'Remove the smaller variable term from both sides.',
            'If a variable term is left, keep solving. The equation has one solution.',
            r'If the variable terms are gone, read the statement that is left. A false statement, such as $6 = 5$, means no solution. '
            r'A true statement, such as $6 = 6$, means the solution is all real numbers.',
        ],
        'note': 'All real numbers means that any number you substitute makes the two sides equal.',
        'worked': [
            {'label': 'Worked example: no solution', 'src': '2(x + 3) = 2x + 5'},
            {'label': 'Worked example: all real numbers', 'src': '3(x + 2) = 3x + 6'},
        ],
        'mistakes': [
            ('An answer of 0 is read as no solution.',
             r'$3x + 5 = 5$ leads to $3x = 0$, and dividing both sides by $3$ gives $x = 0$. Zero is a number, so this equation has one solution.',
             r'Look for the variable. If it is still in the equation, keep solving.'),
            ('The two special cases are swapped.',
             r'A true statement such as $4 = 4$ means all real numbers. A false statement such as $4 = 7$ means no solution.',
             r'Read the statement that is left and ask whether it is true.'),
            ('The variable terms cancel, and a number is given anyway.',
             r'From $2x + 6 = 2x + 5$, subtracting $2x$ from both sides leaves $6 = 5$. No $x$ is left to solve for.',
             r'When the variable is gone, the answer is no solution or all real numbers, not a number.'),
        ],
        'faded': [
            {'src': '4x + 7 = 4x - 2', 'blanks': [(0, 'L', 0), (0, 'R', 0), 'concl']},
            {'src': '5(x - 1) + 2 = 5x - 3', 'blanks': [(0, 'L', 1), (1, 'L', 1), (2, 'L', 0), (2, 'R', 0), 'concl']},
        ],
        'quick': [                                 # three with no solution, three with all real numbers, two with one solution
            {'src': '6x - 4 = 6x + 1', 'blanks': [(0, 'L', 0), (0, 'R', 0), 'concl']},
            {'src': '2(x + 4) = 2x + 8', 'blanks': [(0, 'L', 1), (1, 'L', 0), (1, 'R', 0), 'concl']},
            {'src': '7x + 3 = 4x + 3', 'blanks': [(0, 'L', 0), (1, 'R', 0), (2, 'R', 0), 'concl']},
            {'src': '4(x + 1) = 4x + 9', 'blanks': [(0, 'L', 1), (1, 'L', 0), (1, 'R', 0), 'concl']},
            {'src': '5x - 10 = 5(x - 2)', 'blanks': [(0, 'R', 1), (1, 'L', 0), (1, 'R', 0), 'concl']},
            {'src': '4(x - 1) = 2x + 6', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'R', 0), (3, 'R', 0), 'concl']},
            {'src': 'x + 2(x + 1) = 3x + 5', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'L', 0), (2, 'R', 0), 'concl']},
            {'src': '6x - 2(3x - 1) = 2', 'blanks': [(0, 'L', 2), (1, 'L', 0), 'concl']},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/linear_gen.js
# that produces problems of the same shape, used for "Try a similar one" and More Practice.
# mode 'one': the answer is a number.  mode 'sol': a number, "No solution" or "All real numbers".
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'Variables on Both Sides', 'one'),
    ('s2', 'Skill 2', 'Distribute First', 'one'),
    ('s3', 'Skill 3', 'Clear Fractions and Decimals', 'one'),
    ('s4', 'Skill 4', 'No Solution or All Real Numbers', 'sol'),
    ('mix', 'Mixed', 'Mixed Practice', 'sol'),
]

SETS = {
    's1': [
        ('4x = 3x + 12', 'vb0'), ('3x = 2x - 4', 'vb0'), ('8x = 5x + 9', 'vb1'), ('7x = 4x + 21', 'vb1'), ('10x = 4x + 36', 'vb1'),
        ('7x + 9 = 3x + 45', 'vb2'), ('11x + 10 = 6x + 30', 'vb2'), ('4x + 12 = x + 15', 'vb2'), ('4x + 6 = 2x + 10', 'vb2'),
        ('9x + 3 = 4x - 7', 'vb3'), ('12x + 10 = 6x - 8', 'vb3'), ('12x + 2 = 6x - 4', 'vb3'), ('7y + 11 = 3y - 13', 'vb3'),
        ('x - 31 = 5x - 11', 'vb4'), ('3x + 27 = 6x + 15', 'vb4'), ('2t + 25 = 6t + 1', 'vb4'),
        ('-12 - 4k = 7k - 67', 'vb5'), ('-14 + x = -6x + 42', 'vb5'), ('2x + 14 = -58 - 7x', 'vb5'), ('-1 + 2y = -6y - 33', 'vb5'),
        ('5x - 8 - x = x - 35', 'vb6'), ('4x + 7 + 5x = 4x - 18', 'vb6'),
        ('7a - 1 + a = -12 - a + 2', 'vb7'), ('5x - 1 - 4x = 15 - 3x - 8', 'vb7'),
        ('11k + 4 = 5k - 5', 'vb8'),
    ],
    's2': [
        ('3(x + 8) = 48', 'df1'), ('6(x + 5) = 42', 'df1'), ('6(x + 1) = 60', 'df1'),
        ('3(3x + 7) = 57', 'df2'), ('6(5x + 3) = 48', 'df2'), ('2(5x - 2) = -34', 'df2'),
        ('3(x - 7) + 3 = -21', 'df3'), ('-12 + 4(x + 9) = 16', 'df3'), ('7 + 5(x + 2) = -18', 'df3'),
        ('6(x + 2) = 4x + 16', 'df4'), ('2(x - 6) = 4x - 2', 'df4'), ('7(x + 6) = 3x + 70', 'df4'),
        ('-3(t - 6) = 42', 'df5'), ('-6(w - 4) = 18', 'df5'),
        ('-(x - 9) = 4', 'df6'), ('-(4x + 1) = 3', 'df6'),
        ('11 - 4(x - 3) = 7', 'df7'), ('12 - 4(m - 9) = 60', 'df7'), ('9 - 4(p - 1) = 1', 'df7'),
        ('3 - (n + 4) = -6', 'df8'), ('8 - (2m - 2) = 24', 'df8'),
        ('7(n + 4) = 3(n + 12)', 'df9'), ('4(m - 2) = 6(m - 1)', 'df9'),
        ('6(w - 3) - 4(w - 7) = -6', 'df10'), ('4(n + 5) - 6(n - 1) = 12', 'df10'),
    ],
    's3': [
        ('y/3 + 4 = 11', 'cf1'), ('y/5 - 5 = -11', 'cf1'), ('3y/4 = -9', 'cf2'), ('2t/3 = 4', 'cf2'),
        ('(x + 6)/2 = 8', 'cf3'), ('(a + 9)/6 = 3', 'cf3'), ('4n/5 + 5 = 9', 'cf5'), ('4k/5 - 2 = 18', 'cf5'),
        ('x/5 - x/2 = 12', 'cf4'), ('w/2 - w/6 = -6', 'cf4'), ('p/3 + 3/4 = 13/12', 'cf7'),
        ('3/2 x + 8 = 5/6 x + 16', 'cf6'), ('2/3 m + 3 = 1/2 m + 2', 'cf6'),
        ('0.7y + 1.2 = 6.8', 'dc1'), ('0.5a + 0.2 = 2.2', 'dc1'), ('0.15w + 0.5 = 0.8', 'dc4'),
        ('0.4x + 1.2 = 0.1x + 0.3', 'dc2'), ('0.2(k + 6) = 2.2', 'dc3'),
        ('p/10 = 3/5', 'pr1'), ('w/15 = 3/5', 'pr1'), ('4/3 = 16/n', 'pr2'), ('6/x = 3/4', 'pr2'),
        ('(x + 4)/6 = 7/3', 'pr3'), ('6/(t - 3) = 3/2', 'pr5'),
        ('x/2 - (x - 1)/5 = -1', 'cf8'),
    ],
    's4': [
        ('5t - 6 = 5t + 8', 'sp1n'), ('4m - 9 = -9 + 4m', 'sp1a'), ('7x - 9 = 5x - 9', 'sp3z'), ('3n - 2 = -2 + 3n', 'sp1a'),
        ('4y + 7 = 4y - 10', 'sp1n'), ('4(p + 7) = 4p - 13', 'sp2n'), ('5(x + 4) = 5x + 20', 'sp2a'), ('7(x + 4) = 3x + 24', 'sp6'),
        ('2(m - 3) = 2m - 6', 'sp2a'), ('2(x - 2) = 2x - 6', 'sp2n'), ('4(x + 6) = 2x + 24', 'sp3y'),
        ('4x + 8 + 3x = 7x + 12', 'sp4n'), ('6x - 2 + 3x = 2 + 9x - 4', 'sp4a'), ('4(x + 4) + 6 = 4x + 22', 'sp7a'),
        ('3(x + 5) = 5x + 11', 'sp6'), ('5(t + 4) - 6 = 5t + 17', 'sp7n'), ('4(3x - 4) = 3(4x - 5)', 'sp5n'),
        ('4k - 4 = 2k - 4', 'sp3z'), ('4(2n - 1) = 2(4n - 2)', 'sp5a'), ('4(p - 2) - 9 = 4p + 9', 'sp7n'),
        ('6(k - 4) + 6 = 6k - 18', 'sp7a'), ('m/3 + 6 = (m + 18)/3', 'sp8a'), ('2(p - 5) = 5p - 16', 'sp6'),
        ('p/4 + 1 = (p + 8)/4', 'sp8n'), ('4(2x - 5) = 2(4x - 10)', 'sp5a'),
    ],
    'mix': [
        ('8x + 5 = 6x - 5', 'vb3'), ('4(3x + 8) = 44', 'df2'), ('n/3 - 3 = -8', 'cf1'), ('6x + 3 = 6x + 9', 'sp1n'),
        ('5x + 11 = 10x - 4', 'vb4'), ('-5(x - 9) = 35', 'df5'), ('2x/5 - 3 = -1', 'cf5'), ('x/12 = 9/4', 'pr1'),
        ('5(k + 3) = 5k + 15', 'sp2a'), ('-2x - 10 = 20 + 4x', 'vb5'), ('3 - 4(n - 1) = 43', 'df7'), ('0.2w + 1.1 = 1.3', 'dc1'),
        ('x/3 + x/5 = -8', 'cf4'), ('7t - 3 = 2t - 3', 'sp3z'), ('5/2 = 10/n', 'pr2'), ('6(t + 2) = 4t + 4', 'df4'),
        ('3x - 10 + 2x = 45 - 5x + 5', 'vb7'), ('1/2 x + 9 = 1/6 x + 3', 'cf6'), ('5(n + 8) + 4 = 5n - 1', 'sp7n'),
        ('2(t + 1) = 5(t + 4)', 'df9'), ('0.5a + 2.6 = 0.2a + 3.5', 'dc2'), ('(m + 4)/4 = 1/2', 'pr3'),
        ('a/2 - (a - 1)/4 = -1', 'cf8'), ('2(2y + 4) = 4(y + 2)', 'sp5a'), ('4(x + 2) - 2(x - 3) = 32', 'df10'),
    ],
}

# Find the Mistake: a problem, the mistake made in its solution (key, which place it can happen), the skill,
# and the four choices for what went wrong (mistake keys; the first listed need not be the right one).
FIND = [
    {'src': '3(x + 2) - 2(x - 3) = 4', 'inj': ('negDist', 0), 'skill': 'dist', 'choices': ['firstOnly', 'negDist', 'sameOp', 'inverted']},
    {'src': '6x + 4 = 2x + 24', 'inj': ('sameOp', 1), 'skill': 'both', 'choices': ['sameOp', 'inverted', 'negDist', 'zeroNone']},
    {'src': 'x/2 + 3 = x/3 + 5', 'inj': ('skipTerm', 0), 'skill': 'clear', 'choices': ['straight', 'sameOp', 'skipTerm', 'firstOnly']},
    {'src': 'x/10 = 3/2', 'inj': ('inverted', 0), 'skill': 'prop', 'choices': ['straight', 'skipTerm', 'sameOp', 'inverted']},
    {'src': '4(x - 2) = -8', 'inj': ('zeroNone', 0), 'skill': 'count', 'choices': ['firstOnly', 'zeroNone', 'swapTF', 'sameOp']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional, the last Practice tab).  Two per skill tab, in the order of the tabs.
# The number the story asks for is the variable of 'src', so the answer is graded and tagged like any other
# problem.  The checker ties each part to the equation:
#   story    its numbers are the numbers of the equation, once each ('words' gives the number a word stands for)
#   label    what the answer box is called
#   let      names the variable;  setup: each formula in it is a piece of the equation
#   answer   names the solution; any other number in it is a story number or the value of a formula in 'also'
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'sol',                                 # each card also offers No solution and All real numbers
    'items': [
        {'skill': 'both', 'src': '5n + 20 = 3n + 44', 'label': 'Number of visits',
         'story': r'A gym has two plans. Plan A costs $20$ dollars to join and $5$ dollars for each visit. '
                  r'Plan B costs $44$ dollars to join and $3$ dollars for each visit. For how many visits do the two plans cost the same?',
         'let': r'Let $n$ be the number of visits.',
         'setup': r'Plan A costs $5n + 20$ dollars and Plan B costs $3n + 44$ dollars. The two costs are equal.',
         'answer': r'The two plans cost the same at $12$ visits. Each plan then costs $80$ dollars.',
         'also': ['5*n + 20', '3*n + 44']},
        {'skill': 'both', 'src': '90 - 4t = 30 + 2t', 'label': 'Number of minutes',
         'story': r'A tank holds $90$ liters of water and drains $4$ liters each minute. A second tank holds $30$ liters and gains $2$ liters each minute. '
                  r'After how many minutes do the two tanks hold the same amount of water?',
         'let': r'Let $t$ be the number of minutes.',
         'setup': r'After $t$ minutes, the first tank holds $90 - 4t$ liters and the second tank holds $30 + 2t$ liters. The two amounts are equal.',
         'answer': r'The tanks hold the same amount after $10$ minutes. Each one then holds $50$ liters.',
         'also': ['90 - 4*t', '30 + 2*t']},
        {'skill': 'dist', 'src': '4(p + 3) = 60', 'label': 'Advance price, in dollars',
         'story': r'A ticket to the school play costs $3$ dollars more at the door than in advance. A family buys $4$ tickets at the door and pays $60$ dollars in all. '
                  r'What is the price of one ticket bought in advance?',
         'let': r'Let $p$ be the price of an advance ticket, in dollars.',
         'setup': r'A ticket at the door costs $p + 3$ dollars, so $4$ tickets at the door cost $4(p + 3)$ dollars.',
         'answer': r'An advance ticket costs $12$ dollars. A ticket at the door costs $15$ dollars, and $4$ of them cost $60$ dollars.',
         'also': ['p + 3']},
        {'skill': 'dist', 'src': '50 - 3(p - 2) = 26', 'label': 'Regular price, in dollars',
         'story': r'Dana has a gift card worth $50$ dollars. She buys $3$ notebooks, and each one is $2$ dollars off its regular price. '
                  r'After the purchase, $26$ dollars are left on the card. What is the regular price of one notebook?',
         'let': r'Let $p$ be the regular price of a notebook, in dollars.',
         'setup': r'Each notebook costs $p - 2$ dollars, so the $3$ notebooks take $3(p - 2)$ dollars off the card.',
         'answer': r'The regular price is $10$ dollars. On sale, each notebook costs $8$ dollars, so the $3$ notebooks cost $24$ dollars and leave $26$ dollars on the card.',
         'also': ['p - 2', '3*(p - 2)']},
        {'skill': 'clear', 'src': 'n/3 + n/4 + 10 = 150', 'label': 'Number of pages',
         'story': r'Mia is reading a book. She reads one third of the pages on Monday and one fourth of the pages on Tuesday. '
                  r'On Wednesday she reads $10$ more pages, and by then she has read $150$ pages in all. How many pages does the book have?',
         'words': {'one third': 3, 'one fourth': 4},
         'let': r'Let $n$ be the number of pages in the book.',
         'setup': r'Monday is $\dfrac{n}{3}$ pages, Tuesday is $\dfrac{n}{4}$ pages and Wednesday is $10$ pages. Together they are $150$ pages.',
         'answer': r'The book has $240$ pages. Mia read $80$ pages on Monday, $60$ on Tuesday and $10$ on Wednesday, for $150$ in all.',
         'also': ['n/3', 'n/4']},
        {'skill': 'prop', 'src': 'g/200 = 3/80', 'label': 'Number of gallons',
         'story': r'A car uses $3$ gallons of gas to travel $80$ miles. At the same rate, how many gallons does it use to travel $200$ miles?',
         'let': r'Let $g$ be the number of gallons for the longer trip.',
         'setup': r'The rate is the same on both trips, so gallons over miles is the same: $\dfrac{g}{200}$ for the longer trip and $\dfrac{3}{80}$ for the shorter one.',
         'answer': r'The car uses $7.5$ gallons to travel $200$ miles.',
         'also': []},
        {'skill': 'count', 'src': '25 + 4w = 30 + 4w', 'label': 'Number of weeks',
         'story': r'Lena has $25$ dollars and saves $4$ dollars each week. Omar has $30$ dollars and saves $4$ dollars each week too. '
                  r'After how many weeks do they have the same amount of money?',
         'let': r'Let $w$ be the number of weeks.',
         'setup': r'After $w$ weeks, Lena has $25 + 4w$ dollars and Omar has $30 + 4w$ dollars. The two amounts are equal.',
         'answer': r'There is no week when they have the same amount. Omar stays $5$ dollars ahead.',
         'also': ['30 - 25']},
        {'skill': 'count', 'src': '3n + 6 = 3(n + 2)', 'label': 'Starting number',
         'story': r'Maya and Leo each start with the same number. Maya triples it and then adds $6$. Leo adds $2$ to it and then triples the result. '
                  r'For which starting numbers do they end with the same result?',
         'words': {'triples': 3},
         'let': r'Let $n$ be the starting number.',
         'setup': r'Maya ends with $3n + 6$, and Leo ends with $3(n + 2)$. The two results are equal.',
         'answer': r'They end with the same result for every starting number. Distributing shows why: $3(n + 2)$ is $3n + 6$.',
         'also': []},
    ],
}

# Exit Ticket: ten mixed problems, answered together.
EXIT = [
    ('4x - 3 = x + 15', 'vb3'), ('2(w - 3) - 7 = -25', 'df3'), ('4x/3 + 7 = -13', 'cf5'), ('-n + 3 = 7 + n', 'vb5'),
    ('5(x - 8) = 5x - 14', 'sp2n'), ('17 - 3(x - 7) = 53', 'df7'), ('5/4 = 15/n', 'pr2'), ('0.6t + 1.4 = 5.6', 'dc1'),
    ('2(y - 5) + 6 = 2y - 4', 'sp7a'), ('4(x - 6) = 6(x - 1)', 'df9'),
]

# ---------------------------------------------------------------------------------------------------------
# Formulas with an equals sign in the lesson text, and what each one claims.  The checker reads every formula
# in the built page, requires each one that has an equals sign to be listed here, and confirms the claim.
#   'given'            an equation or a model as it is posed; nothing to confirm
#   ('same', base)     has the same solutions as the base equation
#   ('differs', base)  does not have the same solutions as the base equation (shown as a mistake)
#   'true' / 'false'   a statement about numbers
#   ('solves', base)   the value that solves the base equation
# ---------------------------------------------------------------------------------------------------------
FORMULAS = {
    r'Q = 120 - 2P': 'given', r'Q = 3(P - 10)': 'given', r'120 - 2P = 3(P - 10)': 'given',
    r'12 \cdot 5 = 60': 'true', r'60 \div 6 = 10': 'true',
    r'5x + 3 = 2x + 18': 'given', r'7x + 3 = 18': ('differs', r'5x + 3 = 2x + 18'), r'3x + 3 = 18': ('same', r'5x + 3 = 2x + 18'),
    r'9 - 2x = 3x - 16': 'given', r'9 = 5x - 16': ('same', r'9 - 2x = 3x - 16'),
    r'4x = 20': 'given', r'x = 5': ('solves', r'4x = 20'),
    r'\dfrac{x}{4} + 3 = \dfrac{x}{2} - 1': 'given',
    r'\dfrac{x}{6} = \dfrac{5}{3}': 'given', r'3x = 30': ('same', r'\dfrac{x}{6} = \dfrac{5}{3}'), r'5x = 18': ('differs', r'\dfrac{x}{6} = \dfrac{5}{3}'),
    r'6 = 5': 'false', r'6 = 6': 'true', r'4 = 4': 'true', r'4 = 7': 'false',
    r'3x + 5 = 5': 'given', r'3x = 0': ('same', r'3x + 5 = 5'), r'x = 0': ('solves', r'3x + 5 = 5'),
    r'2x + 6 = 2x + 5': 'given',
}

# Expressions the lesson text says are equal, or says are not: (left, right, equal?, the words that say so).
# The checker expands both sides, and it looks for the words in the lesson, so a changed sentence has to be checked again here.
IDENTITIES = [
    (r'-3(x - 2)', r'-3x + 6', True, r'$-3(x - 2)$ is $-3x + 6$'),
    (r'-3 \cdot (-2)', r'6', True, r'because $-3$ times $-2$ is $+6$'),
    (r'-3(x - 2)', r'-3x - 6', False, r'Writing $-3x - 6$ changes the equation and the answer'),
    (r'3(x + 4)', r'3x + 12', True, r'$3(x + 4)$ is $3x + 12$'),
    (r'3(x + 4)', r'3x + 4', False, r'Writing $3x + 4$ leaves the second term out of the multiplication'),
    (r'-(x - 4)', r'-x + 4', True, r'$-(x - 4)$ means $-1$ times each term inside, so it is $-x + 4$'),
    (r'-(x - 4)', r'-x - 4', False, r'Writing $-x - 4$ changes only the first sign'),
    (r'6 \cdot \left(-\dfrac{x - 1}{3}\right)', r'-2(x - 1)', True, r'$-\dfrac{x - 1}{3}$ times $6$ is $-2(x - 1)$'),
    (r'-2(x - 1)', r'-2x + 2', True, r'and that is $-2x + 2$'),
    (r'4 \cdot 3', r'12', True, r'multiplying both sides by $4$ turns $3$ into $12$'),
    (r'4 \cdot 1', r'4', True, r'and $1$ into $4$'),
    (r'4 \div 20', r'\dfrac{1}{5}', True, r'Dividing $4$ by $20$ gives $\dfrac{1}{5}$'),
    # the numbers in the Why It Matters paragraph: at a price of 30, both quantities are 60
    (r'120 - 2 \cdot 30', r'60', True, r'At a price of $30$, buyers want $60$ units'),
    (r'3(30 - 10)', r'60', True, r'sellers offer $60$ units'),
    # the last word problem
    (r'3(n + 2)', r'3n + 6', True, r'Distributing shows why: $3(n + 2)$ is $3n + 6$'),
]
