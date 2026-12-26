# -*- coding: utf-8 -*-
"""Algebra Foundations 3: Expressions: Evaluate, Combine, Distribute.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  Problems are written in the short text
form that shell/expr.js reads:
    '3x^2 - 2x + 1 ; x = -2'              a value to find (the values follow the semicolon)
    'A = frac(b h, 2) ; b = 6, h = 5'     a formula
    '2(x + 3) - 4(x - 1)'                 an expression to simplify
    'coef(x, 3x^2 - 5x + 7)'              a coefficient to name;  'const(4x - 9)'  a constant term to name
The page works out the steps, the answer and the answers that common mistakes produce from that text, and
../verify_expr.py checks all of it with its own reader, a second model and sympy.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 3,
    'storage': 'lcc:algebra-foundations-3',        # the browser storage key for a student's answers
    'kinds': ['expr'],                             # the problem model this sheet loads from shell/
    'uses': ['signed.js'],                         # expr.js hands the arithmetic of a value to the signed-number model
    'figure': 'tiles.js',                          # the See It figure, in this folder
    'next': 4,
    'leads': [],
    'description': 'Substitute values with parentheses, combine like terms, distribute, and handle a minus sign '
                   'in front of parentheses, one move per line.',
    'exit_bar': 9,
    'exit_mode': 'one',                            # every Exit Ticket answer is typed: a number or an expression
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Substitute values with parentheses, combine like terms, distribute, and handle a minus sign in front of '
                   'parentheses. Each skill has worked examples with one move per line, then 25 practice problems that check '
                   'your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'pre-algebra', 'algebra 1', 'expressions', 'evaluating expressions', 'substitution',
             'formulas', 'terms', 'coefficients', 'constants', 'like terms', 'combining like terms', 'simplifying expressions',
             'distributive property', 'distributing a negative', 'negative in front of parentheses', 'algebra tiles',
             'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json): the
# fourteen micro-skills it lists under Algebra Foundations 3, and three from Algebra Foundations 1 that the
# opening check uses.  Mistake ids follow the shared tagging guide (/mnt/project-files/diagnostic-platform/
# mistakes.json, version 1).  Six ids are new with this sheet and are proposed to the list in the sheet's tag
# file: they are marked NEW.  To change an id, change it here and rebuild.
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key         id                                 short name                                    tab    sheet that teaches it (None: this one)
    ('notation', 'algebra-notation-read',           'Reading algebra notation',                   's1',  None),
    ('subst',    'substitute-into-expression',      'Substituting a value',                       's1',  None),
    ('subneg',   'substitute-negative-value',       'Substituting a negative value',              's1',  None),
    ('formula',  'substitute-into-formula',         'Substituting into a formula',                's1',  None),
    ('parts',    'terms-coefficients-constants',    'Terms, coefficients and constants',          's2',  None),
    ('coefone',  'coefficient-of-one',              'A letter with no number in front',           's2',  None),
    ('like',     'like-terms-identify',             'Telling like terms apart',                   's2',  None),
    ('keeps',    'term-keeps-its-sign',             'A term keeps its sign',                      's2',  None),
    ('combine',  'combine-like-terms',              'Combining like terms',                       's2',  None),
    ('multerm',  'multiply-term-by-number',         'Multiplying a term by a number',             's3',  None),
    ('dist',     'distribute-over-parentheses',     'Distributing a positive number',             's3',  None),
    ('distneg',  'distribute-negative-number',      'Distributing a negative number',             's3',  None),
    ('minus',    'minus-before-parentheses',        'A minus sign in front of parentheses',       's4',  None),
    ('distcomb', 'distribute-then-combine',         'Distributing, then combining',               's4',  None),
    ('subsigned', 'subtract-signed-numbers',        'Subtracting by adding the opposite',         None,  1),
    ('mulsigned', 'multiply-divide-signed-numbers', 'Multiplying and dividing negatives',         None,  1),
    ('negbase',  'negative-base-powers',            'Powers of negative numbers',                 None,  1),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'negDist':   ('signs.distribute-negative', 'The negative did not reach each term in the parentheses.',
                  'Check the sign of each term after you distribute the negative.'),
    'firstOnly': ('procedure.distributed-first-term-only', 'Only the first term inside the parentheses was multiplied.',
                  'Check that each term inside the parentheses was multiplied.'),
    'prodSign':  ('signs.product-sign', 'The sign of a product or a quotient was reversed.',
                  'Check the sign by counting the negatives. An even count gives a positive result.'),
    'signLost':  ('signs.term-moved-without-its-sign', 'A term was read or moved without the minus sign in front of it.',     # NEW
                  'Check that each term kept the sign in front of it.'),
    'coefOne':   ('concept.letter-alone-not-counted-as-one', 'A letter with no number in front was not counted as one.',      # NEW
                  'Check for a letter with no number in front. Its coefficient is $1$, so $x$ means $1x$.'),
    'unlike':    ('procedure.unlike-terms-combined', 'Terms that are not like terms were combined.',
                  'Check that the terms you combine have the same letter and the same power.'),
    'notDone':   ('misread.stopped-early', 'The expression still has like terms to combine.',
                  'Check for like terms that are left. Combine them so that each kind of term appears once.'),
    'jux':       ('concept.number-next-to-letter-not-multiplied', 'A number next to a letter was not multiplied by the value.',  # NEW
                  'Check what a number next to a letter means. $3x$ means $3$ times $x$.'),
    'swap':      ('misread.value-for-another-letter', 'A value was put in for a different letter.',                          # NEW
                  'Check each letter against its value before you compute.'),
    'oppNeg':    ('signs.opposite-of-negative-value', 'The minus sign in front of a letter was dropped when the value was negative.',  # NEW
                  'Check the minus sign in front of the letter. Write the value in parentheses and keep that sign: $-(-3)$ is $3$.'),
    'otherTerm': ('misread.number-from-another-term', 'The number was read from a different term.',                          # NEW
                  'Check which term the question names, then read the number in that term, with its sign.'),
    'negPow':    ('signs.negative-base-power', 'The negative sign was left out of the base, or put into it.',
                  'Check for parentheses. In $(-3)^2$ the negative is squared too, and in $-3^2$ it is not.'),
    'powMul':    ('concept.exponent-as-multiplier', 'The base was multiplied by the exponent.',
                  'Check what the exponent counts. It tells how many copies of the base are multiplied together.'),
    'order':     ('procedure.order-of-operations', 'The operations were done in a different order.',
                  'Check the order: parentheses, powers, multiplication and division, then addition and subtraction.'),
    'subNeg':    ('signs.subtract-negative', 'A subtracted negative was worked as a plain subtraction.',
                  'Check each subtraction of a negative. Subtracting a negative adds.'),
    'sumSign':   ('signs.sum-of-signed-numbers', 'A positive and a negative were added, and the sign or the size of the sum is off.',
                  'Check the sum on a number line. Start at the first number and move by the second.'),
    'twoNeg':    ('signs.two-negatives-added-as-positive', 'Two negatives were added and the sum came out positive.',
                  'Check which rule you used. Two negatives make a positive when you multiply or divide. When you add them, the sum is negative.'),
    'opposite':  ('signs', 'The sign is the opposite of what it should be.',
                  'Check the signs in each line.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# The mistake ids above that are not in the shared list yet.  The sheet's tag file proposes them (new_mistakes),
# and the diagnostic thread merges them; take an id out of this list once it is in mistakes.json.
NEW_MISTAKES = ['signs.term-moved-without-its-sign', 'concept.letter-alone-not-counted-as-one', 'concept.number-next-to-letter-not-multiplied',
                'misread.value-for-another-letter', 'signs.opposite-of-negative-value', 'misread.number-from-another-term']

# How the tag file proposes each of them to the shared list: id: (label, what happened, the skill it points to).
# The "Check ..." line is the one in the table above.
NEW_MISTAKE_TEXT = {
    'signs.term-moved-without-its-sign': (
        'Moved or read a term without its sign',
        'A term was moved, regrouped or named and the minus sign in front of it was left behind, so 7 - 2x + 6 became 2x + 7 + 6, '
        'or the coefficient of x in 7 - 2x was given as 2.',
        'term-keeps-its-sign'),
    'concept.letter-alone-not-counted-as-one': (
        'Did not count a letter alone as one',
        'A letter with no number in front was counted as none of that letter, so 4x + x came out as 4x, or its coefficient was named as 0.',
        'coefficient-of-one'),
    'concept.number-next-to-letter-not-multiplied': (
        'Did not multiply a number next to a letter',
        'A number written next to a letter was joined to the value as digits or added to it, so 3x at x = 4 came out as 34 or 7.',
        'algebra-notation-read'),
    'misread.value-for-another-letter': (
        'Put a value in for another letter',
        'A value was substituted for a different letter than the one it was given for.',
        'substitute-into-formula'),
    'signs.opposite-of-negative-value': (
        'Opposite of a negative value left negative',
        'A minus sign in front of a letter was dropped when the value of the letter was negative, so -x at x = -3 came out as -3.',
        'opposite-of-a-number'),
    'misread.number-from-another-term': (
        'Read the number from another term',
        'The coefficient or the constant was read from a different term of the expression.',
        'terms-coefficients-constants'),
}

# Which skill a problem pattern practices (patterns are named in shell/expr_gen.js; the first two letters decide).
PATTERN_SKILL = {'nr': 'notation', 'se': 'subst', 'sn': 'subneg', 'sf': 'formula', 'tc': 'parts', 'co': 'coefone', 'li': 'like',
                 'ks': 'keeps', 'cl': 'combine', 'mt': 'multerm', 'dp': 'dist', 'dn': 'distneg', 'mb': 'minus', 'dc': 'distcomb'}

# Lines of the shared Practice and Check tabs that this sheet words its own way: it has expressions, not equations.
TEXT = {
    'practice_format': 'An answer is a whole number, such as 12 or -7, or an expression typed without parentheses, such as 3x - 5 or -2x + 7. '
                       'Type a power with ^, as in x^2. The terms can be in any order. '
                       'The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'find_intro': 'Each worked problem below has one line that does not follow from the line above it. Tap that line, then choose what went wrong. '
                  'The lines after it follow from the mistake, so look for the first line that is off.',
    'faded_intro': 'Each example below is partly worked. Fill in the missing numbers and terms, one line at a time.',
    'word_intro': 'This tab is optional. Each problem is a short story that leads to an expression like the ones on this sheet.',
    'word_how': 'Write an expression for the story on paper. Then find its value or simplify it, as the question asks, with one move per line, and enter your answer. '
                'There is no time limit. If an answer is not right, the steps show one way to write the expression and work it out.',
    'word_format': 'Enter a value as a number only, without its unit. Enter an expression without parentheses, such as 5x + 12.',
}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'In a later algebra course, solving an equation such as $5(x + 2) - 3(x - 4) = 40$ starts with simplifying its left side. '
        r'That first step takes no new ideas. It takes the skills on this sheet, and each line below is marked with the skill that teaches it.',
    ],
    'src': '5(x + 2) - 3(x - 4)',
    # which skill each kind of move is marked with
    'marks': {'dist': 'dist', 'group': 'keeps', 'combine': 'combine'},
    'after': r'The left side simplifies to $2x + 22$, so the equation becomes $2x + 22 = 40$, and its solution is $x = 9$. '
             r'Substituting is how a solution is checked: with $x = 9$, the left side is $5(9 + 2) - 3(9 - 4)$, which is $55 - 15$, or $40$. '
             r'Formulas in science and business use the same skills each time a value is substituted.',
    'check_title': 'Before You Start',
    'check_intro': 'These three questions use signed numbers, which this sheet builds on: subtracting, multiplying two negatives, '
                   'and squaring a negative number. There is no time limit.',
}

# The three opening questions are problems of Algebra Foundations 1, which the page's model also reads.
PREREQ = [
    {'kind': 'value', 'src': '3 - 8', 'prompt': 'Find the value.', 'skill': 'subsigned'},
    {'kind': 'value', 'src': '-2 * (-5)', 'prompt': 'Find the value.', 'skill': 'mulsigned'},
    {'kind': 'value', 'src': '(-3)^2', 'prompt': 'Find the value.', 'skill': 'negbase'},
]

SEE = {
    'title': 'See It: Algebra Tiles',
    'intro': r'An expression is a sum of terms, and tiles make the terms something you can count. A long tile stands for $x$ and a small square stands for $1$. '
             r'Tiles of the same shape can be counted together, and tiles of different shapes cannot. That is the idea behind like terms.',
    'howto': 'Choose an expression. If it has parentheses, press the button above the mat first: the number in front says how many copies of the box to make, '
             'and a minus sign flips every tile to its opposite. Then drag each tile to the tray for its shape. '
             'You can also press Move one tile or Sort all the tiles. '
             'A positive tile and a negative tile of the same shape add to zero, so they leave the tray together. '
             'The expression under the mat is rewritten as you go.',
    'presets': ['2x + 3 + x + 1', '3x + 2 - x - 4', '2(x + 3)', '3(x - 1)', '-(x - 2)', '4 - 2(x - 1)'],
    'try': r'Work through all six. Before you sort, say what each tray will show at the end. '
           r'Then compare $2(x + 3)$ with $-(x - 2)$: in both, every tile inside the box is changed, not only the first one.',
    'idea': r'Combining like terms is counting tiles of the same shape, so $2x + x$ is $3x$, and $3x + 4$ cannot be combined any further. '
            r'Distributing makes copies of everything inside the parentheses, and a minus sign in front changes the sign of everything inside.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, 'L', place): the step number in the chain (from 0) and the place of a number or a term in
# that line (from 0; tools/show_expr.js prints the places).  A blank sits on a number or a term the move of its
# line produced or moved.  An item may name its own skill; otherwise it has the tab's.
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'subst', 'title': 'Skill 1: Substitute with Parentheses', 'short': 'Substitute',
        'intro': r'A letter in an expression stands for a number. To find the value of the expression, put the number in place of the letter and work out the arithmetic. '
                 r'Algebra writes multiplication with no sign: $3x$ means $3$ times $x$, $xy$ means $x$ times $y$, and $2(x + 1)$ means $2$ times the sum in parentheses. '
                 r'A power is a repeated multiplication, so $x^2$ means $x$ times $x$, and a fraction bar is a division, so $\dfrac{x}{4}$ means $x$ divided by $4$.',
        'steps': [
            'Write the expression again with parentheses in place of each letter.',
            r'Put each value inside its parentheses. A number next to parentheses is multiplied, so $3(4)$ is $12$.',
            'Work out the arithmetic in order: powers, then multiplication and division, then addition and subtraction, with one operation per line.',
            'For a formula, substitute for each letter on the right side. The value you find belongs to the letter on the left.',
        ],
        'note': r'The parentheses matter most when a value is negative. With $x = -3$, the expression $x^2$ becomes $(-3)^2$, which is $9$. '
                r'Without the parentheses it would read $-3^2$, which is $-9$.',
        'worked': [{'label': 'Worked example', 'src': '3x^2 - 2x + 1 ; x = -2'},
                   {'label': 'Worked example: a formula', 'src': 'A = frac(b h, 2) ; b = 6, h = 5'}],
        'mistakes': [
            ('A negative value is substituted without parentheses.',
             r'With $x = -3$, writing $x^2$ as $-3^2$ gives $-9$. The whole value is squared, so the expression is $(-3)^2$, which is $9$.',
             r'Write the parentheses first, then put the value inside them.'),
            ('A number next to a letter is not multiplied.',
             r'With $x = 4$, the term $3x$ is $3(4)$, which is $12$. Writing the digits side by side gives $34$, and adding gives $7$. Neither one is the product.',
             r'Read a number next to a letter as "times". The parentheses around the value keep the multiplication in view.'),
            ('A minus sign in front of a letter is dropped.',
             r'With $x = -5$, the expression $-x$ is $-(-5)$, which is $5$. The minus sign in the expression and the negative sign of the value are two separate signs, and both stay.',
             r'Keep the sign that is written in the expression, and put the value in parentheses after it.'),
        ],
        'faded': [
            {'src': 'x^2 - 4x ; x = -3', 'skill': 'subneg', 'blanks': [(1, 'L', 0), (2, 'L', 3), (3, 'L', 2), (4, 'L', 0)]},
            {'src': 'P = 2l + 2w ; l = 9, w = 4', 'skill': 'formula', 'blanks': [(1, 'L', 0), (2, 'L', 2), (3, 'L', 0)]},
        ],
        'quick': [                                 # eight, from one multiplication to a formula with three letters
            {'src': '5x ; x = 7', 'skill': 'notation', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': 'x^2 ; x = 6', 'skill': 'notation', 'blanks': [(0, 'L', 1), (1, 'L', 0)]},
            {'src': '4x + 3 ; x = 5', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'L', 0)]},
            {'src': 'x^2 + 2x ; x = 4', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'L', 2), (3, 'L', 0)]},
            {'src': '-x + 6 ; x = -4', 'skill': 'subneg', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'L', 0)]},
            {'src': 'x^2 - 5 ; x = -3', 'skill': 'subneg', 'blanks': [(0, 'L', 1), (1, 'L', 0), (2, 'L', 0)]},
            {'src': '8 - 3x ; x = -2', 'skill': 'subneg', 'blanks': [(0, 'L', 4), (1, 'L', 3), (2, 'L', 2), (3, 'L', 0)]},
            {'src': 'y = m x + b ; m = -3, x = 2, b = 7', 'skill': 'formula', 'blanks': [(0, 'L', 1), (0, 'L', 4), (0, 'L', 8), (1, 'L', 0), (2, 'L', 0)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'combine', 'title': 'Skill 2: Combine Like Terms', 'short': 'Combine Like Terms',
        'intro': r'The terms of an expression are the parts that are added. In $3x^2 - 5x + 7$ the terms are $3x^2$, $-5x$ and $7$: each term takes the sign in front of it. '
                 r'The number in a term is its coefficient, and a term with no letter is a constant. '
                 r'Like terms have the same letter raised to the same power, so $3x$ and $-5x$ are like terms, and $3x$ and $3x^2$ are not.',
        'steps': [
            'Read each term with the sign in front of it.',
            'Put like terms next to each other. Each term keeps its sign when it moves.',
            'Add the coefficients of the like terms. The letter part stays the same.',
            'Write each kind of term once. Terms that are not like terms stay separate.',
        ],
        'note': r'A letter with no number in front has a coefficient of $1$, so $x$ means $1x$ and $-x$ means $-1x$. '
                r'This sheet writes the highest power first and the constant last. You can type the terms of an answer in any order.',
        'worked': [{'label': 'Worked example', 'src': '5x - 3 - 2x + 7'},
                   {'label': 'Worked example: two kinds of letter terms', 'src': 'x^2 + 4x - 3x^2 + x'},
                   {'label': 'Worked example: naming a coefficient', 'src': 'coef(x, 3x^2 - x + 7)'}],
        'mistakes': [
            ('Terms that are not like terms are combined.',
             r'$3x + 4$ is not $7x$. The term $3x$ counts $x$ tiles and the term $4$ counts unit tiles, so there is nothing to add, and $3x + 4$ is already simplified. '
             r'In the same way, $2x^2 + 3x$ stays as it is.',
             r'Before you add two coefficients, check that the letter and the power match.'),
            ('A term is moved without its sign.',
             r'In $7 - 2x + 6$, the term is $-2x$, not $2x$. With the like terms next to each other, the expression is $-2x + 7 + 6$, which is $-2x + 13$.',
             r'Read the sign in front of a term as part of the term, and move the two together.'),
            ('A letter with no number in front is counted as zero.',
             r'In $4x + x$, the second term is $1x$. The sum is $5x$, not $4x$.',
             r'Write the $1$ in front of a letter that stands alone before you add the coefficients.'),
        ],
        'faded': [
            {'src': '4x + 9 + 2x - 5', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (1, 'L', 1)]},
            {'src': '8 - 3x - 2 + x', 'skill': 'keeps', 'blanks': [(0, 'L', 0), (0, 'L', 3), (1, 'L', 0), (1, 'L', 1)]},
        ],
        'quick': [                                 # eight, from naming a part to four terms with two minus signs
            {'src': 'coef(x, 4x - 9)', 'skill': 'parts', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': 'const(2x^2 + 5x - 8)', 'skill': 'parts', 'blanks': [(0, 'L', 4), (1, 'L', 0)]},
            {'src': 'coef(x, x^2 - x + 6)', 'skill': 'coefone', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': '6x + x', 'skill': 'coefone', 'blanks': [(0, 'L', 0)]},
            {'src': '3x + 5 + 4x', 'skill': 'like', 'blanks': [(0, 'L', 1), (1, 'L', 0)]},
            {'src': '2x^2 + 3x + 4x^2', 'skill': 'like', 'blanks': [(0, 'L', 1), (1, 'L', 0)]},
            {'src': '9 - 4x + 2', 'skill': 'keeps', 'blanks': [(0, 'L', 0), (1, 'L', 1)]},
            {'src': '5x - 7 - 8x + 3', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (1, 'L', 1)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'dist', 'title': 'Skill 3: Distribute', 'short': 'Distribute',
        'intro': r'A number in front of parentheses multiplies everything inside them. To remove the parentheses, multiply each term inside by that number. '
                 r'This move is called distributing. It rests on a smaller move: a number times a term multiplies the coefficient, so $3 \cdot 2x$ is $6x$.',
        'steps': [
            'Find the number in front of the parentheses, with its sign.',
            'Multiply each term inside the parentheses by that number. Multiply the numbers, and keep the letter.',
            'Find the sign of each product. Two numbers with the same sign give a positive product, and two with different signs give a negative product.',
            'Write the products as a sum of terms, with no parentheses.',
        ],
        'note': r'When the number in front is negative, every term inside changes its sign as it is multiplied: $-2(x - 3)$ is $-2x + 6$. '
                r'A minus sign between a term and the parentheses, as in $6 - 2(x + 4)$, belongs to the number that follows it.',
        'worked': [{'label': 'Worked example', 'src': '3(2x - 5)'},
                   {'label': 'Worked example: a negative number in front', 'src': '-2(x - 3)'},
                   {'label': 'Worked example: a number times one term', 'src': '-4(-3x)'}],
        'mistakes': [
            ('Only the first term is multiplied.',
             r'$3(x + 4)$ is $3x + 12$. Writing $3x + 4$ multiplies the first term and copies the second. The $3$ multiplies each term inside the parentheses.',
             r'Count the terms inside the parentheses, then count the products you wrote. The two counts match.'),
            ('The negative is not carried to each term.',
             r'$-2(x - 3)$ is $-2x + 6$. Writing $-2x - 6$ multiplies the sizes and leaves the sign of $-3$ alone. The second product is $(-2)(-3)$, which is $6$.',
             r'Write each product with both of its signs before you work it out.'),
            ('The sign of a product is reversed.',
             r'$4(-3x)$ is $-12x$: the signs differ, so the product is negative. And $-4(-3x)$ is $12x$: the signs match, so the product is positive.',
             r'Count the negatives in each product. An even count gives a positive result.'),
        ],
        'faded': [
            {'src': '5(2x - 3)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '-2(x^2 - 3x + 5)', 'skill': 'distneg', 'blanks': [(0, 'L', 0), (0, 'L', 1), (0, 'L', 2)]},
        ],
        'quick': [                                 # eight, from a number times a term to a negative number in front
            {'src': '3 * 4x', 'skill': 'multerm', 'blanks': [(0, 'L', 0)]},
            {'src': '-5(2x)', 'skill': 'multerm', 'blanks': [(0, 'L', 0)]},
            {'src': '6(x + 2)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '2(4x - 7)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '3(2x - y + 4)', 'blanks': [(0, 'L', 0), (0, 'L', 1), (0, 'L', 2)]},
            {'src': '-4(x + 5)', 'skill': 'distneg', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '-2(3x - 8)', 'skill': 'distneg', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '-5(-x + 2)', 'skill': 'distneg', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
        ],
    },
    {
        'tab': 's4', 'skill': 'minus', 'title': 'Skill 4: A Minus Sign in Front of Parentheses', 'short': 'Minus Before Parentheses',
        'intro': r'A minus sign in front of parentheses means the opposite of everything inside. It works like multiplying by $-1$: each term inside changes its sign. '
                 r'This is one of the most common places for a sign slip, so the move gets a line of its own. '
                 r'Once the parentheses are gone, the like terms can be combined.',
        'steps': [
            r'Read a minus sign in front of parentheses as $-1$ times the parentheses.',
            r'Multiply each term inside by $-1$. Every term changes its sign.',
            'Remove any other parentheses the same way, one set per line, from left to right.',
            'Put like terms next to each other, then combine them.',
        ],
        'note': r'A plus sign in front of parentheses changes nothing: $5 + (x - 3)$ is $5 + x - 3$. '
                r'Only a minus sign, or a negative number, changes the signs inside.',
        'worked': [{'label': 'Worked example', 'src': '5 - (x - 3)'},
                   {'label': 'Worked example: distribute, then combine', 'src': '2(x + 3) - 4(x - 1)'}],
        'mistakes': [
            ('The minus sign changes only the first term.',
             r'$5 - (x - 3)$ is $5 - x + 3$. Writing $5 - x - 3$ changes the sign of $x$ and leaves $-3$ as it was. The opposite of $-3$ is $3$.',
             r'After you remove the parentheses, check the sign of every term that was inside them.'),
            ('A minus sign in front of a number is left out of the multiplication.',
             r'In $8 - 3(x - 2)$, the number that multiplies the parentheses is $-3$. The products are $-3x$ and $6$, so the expression is $8 - 3x + 6$. '
             r'Multiplying by $3$ instead gives $8 - 3x - 6$, where the last sign is off.',
             r'Circle the number in front of the parentheses together with the sign in front of it.'),
            ('The like terms are left uncombined.',
             r'$2x + 6 - 4x + 4$ has no parentheses, and it is not finished. Its like terms combine to $-2x + 10$.',
             r'When the parentheses are gone, look for like terms once more.'),
        ],
        'faded': [
            {'src': '7 - (2x - 4)', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (2, 'L', 1)]},
            {'src': '3(x + 2) - 2(x - 5)', 'skill': 'distcomb', 'blanks': [(0, 'L', 1), (1, 'L', 2), (1, 'L', 3), (2, 'L', 1), (3, 'L', 0), (3, 'L', 1)]},
        ],
        'quick': [                                 # eight, from a minus sign alone to two sets of parentheses
            {'src': '-(x + 6)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '-(3x - 5)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '-(-2x + 9)', 'blanks': [(0, 'L', 0), (0, 'L', 1)]},
            {'src': '9 - (x + 4)', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (2, 'L', 1)]},
            {'src': '4x - (x - 7)', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0)]},
            {'src': '2(x + 5) + 3x', 'skill': 'distcomb', 'blanks': [(0, 'L', 0), (0, 'L', 1), (1, 'L', 1), (2, 'L', 0)]},
            {'src': '10 - 2(x + 3)', 'skill': 'distcomb', 'blanks': [(0, 'L', 1), (0, 'L', 2), (1, 'L', 0), (2, 'L', 1)]},
            {'src': '4(x - 1) - (x + 6)', 'skill': 'distcomb', 'blanks': [(0, 'L', 1), (1, 'L', 2), (1, 'L', 3), (2, 'L', 1), (3, 'L', 0), (3, 'L', 1)]},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/expr_gen.js
# that produces problems of the same kind, used for "Try a similar one" and More Practice.
# mode 'one': the answer is typed, a number or an expression.
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'Substitute with Parentheses', 'one'),
    ('s2', 'Skill 2', 'Combine Like Terms', 'one'),
    ('s3', 'Skill 3', 'Distribute', 'one'),
    ('s4', 'Skill 4', 'A Minus Sign in Front of Parentheses', 'one'),
    ('mix', 'Mixed', 'Mixed Practice', 'one'),
]
SETS = {
    's1': [
        ('7x ; x = 4', 'nr1'), ('y^2 ; y = 6', 'nr1'), ('frac(k, 4) ; k = 24', 'nr1'), ('3t^2 ; t = 4', 'nr2'), ('2(k + 1) ; k = 8', 'nr2'),
        ('2x y ; x = 5, y = 3', 'nr2'), ('5p + 10 ; p = 7', 'se1'), ('27 - 2n ; n = 6', 'se1'), ('a^2 + 5a ; a = 3', 'se2'), ('3m + 4n ; m = 4, n = 7', 'se2'),
        ('2k^2 + 4k + 5 ; k = 3', 'se3'), ('4(t + 3) - 7 ; t = 6', 'se3'), ('7p + 2 ; p = -2', 'sn1'), ('9 - t ; t = -5', 'sn1'), ('-k^2 ; k = -5', 'sn2'),
        ('-m + 3 ; m = -9', 'sn2'), ('3x - y ; x = 5, y = -3', 'sn2'), ('x^2 - 5x - 5 ; x = -2', 'sn3'), ('a^2 - b^2 ; a = -3, b = -4', 'sn3'), ('2n^2 - 6n + 7 ; n = -2', 'sn3'),
        ('d = r t ; r = 50, t = 6', 'sf1'), ('P = 2l + 2w ; l = 12, w = 8', 'sf1'), ('y = m x + b ; m = -3, x = 4, b = 5', 'sf1'), ('A = frac(b h, 2) ; b = 12, h = 7', 'sf2'), ('C = frac(5(F - 32), 9) ; F = 95', 'sf2'),
    ],
    's2': [
        ('coef(x, 6x + 4)', 'tc1'), ('const(3p^2 - 3p + 10)', 'tc1'), ('coef(y^2, -6y^2 + 3y + 10)', 'tc1'), ('coef(n, n + 12)', 'co1'), ('coef(x, 4x^2 - x + 5)', 'co1'),
        ('a + 6a', 'co2'), ('4y - y', 'co2'), ('3k + 5 + 5k', 'li1'), ('7p + 9q + 4p', 'li1'), ('3m^2 + 8m + 6m^2', 'li2'),
        ('6mn + 3m + 4mn', 'li2'), ('4 - 4t + 7', 'ks1'), ('9n - 6 - 4n', 'ks1'), ('-10 + 8x + 4 - 5x', 'ks2'), ('7x - 12 - 4x - 1', 'ks2'),
        ('-6 - 6m - 3 - 3m', 'ks2'), ('2n + 12 + 4n + 1', 'cl1'), ('3 + 9x + 6 + 7x', 'cl1'), ('9m + 10 + 2m + 6', 'cl1'), ('-6k + 8 + 8k - 11', 'cl2'),
        ('2s - 12t + 7s + 3t', 'cl2'), ('-3x - y - 9x - 2y', 'cl2'), ('5x^2 - 7x + 7 - 2x^2 + 8x', 'cl3'), ('7p - q + 8 + p + 8q - 3', 'cl3'), ('-4a^2 + a + 2 + 9a^2 - 8a + 1', 'cl3'),
    ],
    's3': [
        ('7 * 2k', 'mt1'), ('2(9a)', 'mt1'), ('9 * 4p^2', 'mt1'), ('-8 * 2x', 'mt2'), ('4 * (-3k)', 'mt2'),
        ('-2(-6y)', 'mt2'), ('5(y + 5)', 'dp1'), ('3(2a + 8)', 'dp1'), ('7(1 + 4x)', 'dp1'), ('4(3m - 8)', 'dp2'),
        ('5(5 - 2t)', 'dp2'), ('9(-3x + 8)', 'dp2'), ('4(5m - n)', 'dp3'), ('2(6s - 3t + 2)', 'dp3'), ('2(6x^2 + 5x + 8)', 'dp3'),
        ('-3(3x + 8)', 'dn1'), ('-7(3n + 2)', 'dn1'), ('-5(4a + 5)', 'dn1'), ('-4(3x - 3)', 'dn2'), ('-7(6n - 2)', 'dn2'),
        ('-4(-a + 4)', 'dn2'), ('-6(2 - 6a)', 'dn2'), ('-3(-4y - 1)', 'dn3'), ('-3(3p + 2q)', 'dn3'), ('-2(3x^2 - 4x + 5)', 'dn3'),
    ],
    's4': [
        ('-(4n + 9)', 'mb1'), ('-(2x - 9)', 'mb1'), ('-(-6k + 4)', 'mb1'), ('-(8 - 7x)', 'mb1'), ('12 - (3m + 10)', 'mb2'),
        ('5 - (6k - 4)', 'mb2'), ('8a - (3a + 4)', 'mb2'), ('3y - (6y - 10)', 'mb2'), ('-(3k^2 - 5k - 10)', 'mb3'), ('5n - (12 - 3n)', 'mb3'),
        ('-(x - 8) + 3', 'mb3'), ('2(x + 2) + 8x', 'dc1'), ('4(5t + 5) + 4', 'dc1'), ('6(a - 6) + 5', 'dc1'), ('3(3x + 6) - 3x', 'dc1'),
        ('2p + 3(p - 6)', 'dc2'), ('4y + 2(5y - 3)', 'dc2'), ('7 - 2(x + 5)', 'dc2'), ('9m - 4(m - 1)', 'dc2'), ('11 - 4(4t + 2)', 'dc2'),
        ('3(2n + 7) + 4(n - 3)', 'dc3'), ('2(x + 8) - 5(x - 5)', 'dc3'), ('3(2t - 7) - (4t + 5)', 'dc3'), ('5(2a - 8) - 2(3a - 5)', 'dc3'), ('-(x - 6) + 3(2x + 1)', 'dc3'),
    ],
    'mix': [
        ('4(k + 3) ; k = 5', 'nr2'), ('coef(x, 5x - 8)', 'tc1'), ('-6 * 3x', 'mt2'), ('-(5y + 2)', 'mb1'), ('x y + 6 ; x = 4, y = 5', 'se2'),
        ('9x - x', 'co2'), ('6(2a - 5)', 'dp2'), ('11 - (2n + 9)', 'mb2'), ('6 - n ; n = -8', 'sn1'), ('4x^2 + 3x + 2x^2', 'li2'),
        ('-5(2k - 3)', 'dn2'), ('3(x + 4) + 2x', 'dc1'), ('n^2 + 4n ; n = -6', 'sn2'), ('8 - 5x - 3 + 2x', 'ks2'), ('3(2p - q + 4)', 'dp3'),
        ('d = r t ; r = 45, t = 4', 'sf1'), ('4a - 7b - a + 2b', 'cl2'), ('7m - (4 - 2m)', 'mb3'), ('10 - 3(x + 2)', 'dc2'), ('t^2 - 4t - 5 ; t = -2', 'sn3'),
        ('-4(-2x + 7)', 'dn2'), ('A = frac(b h, 2) ; b = 10, h = 9', 'sf2'), ('2y^2 - 6y + 3 + 4y^2 + y - 8', 'cl3'), ('-2(3x^2 - x + 4)', 'dn3'), ('4(2x - 3) - 3(x - 5)', 'dc3'),
    ],
}

# ---------------------------------------------------------------------------------------------------------
# FIND THE MISTAKE.  inj is (mistake key, which place it can happen, counted from 0); the page makes that one
# mistake and carries it down the chain.  choices are four mistake keys, the right one among them.
# The right choice is not the longest of the four more than once, and its place changes from item to item.
# ---------------------------------------------------------------------------------------------------------
FIND = [
    {'src': 'x^2 - 2x ; x = -5', 'inj': ('negPow', 0), 'skill': 'subneg', 'choices': ['oppNeg', 'negPow', 'powMul', 'subNeg']},
    {'src': '6 - 2x + 9 + 5x', 'inj': ('signLost', 0), 'skill': 'keeps', 'choices': ['signLost', 'coefOne', 'unlike', 'firstOnly']},
    {'src': '2(x + 4) - 3(x - 2)', 'inj': ('negDist', 0), 'skill': 'distcomb', 'choices': ['firstOnly', 'unlike', 'negDist', 'coefOne']},
    {'src': '2(x + 3) + 4x', 'inj': ('unlike', 0), 'skill': 'distcomb', 'choices': ['coefOne', 'signLost', 'firstOnly', 'unlike']},
    {'src': '5x + 2 + x - 6', 'inj': ('coefOne', 0), 'skill': 'coefone', 'choices': ['unlike', 'signLost', 'coefOne', 'notDone']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional).  Two stories for each skill tab, in the order of the tabs.  Each story leads to
# one expression; the card asks for its value, or for the simplified expression, by name.
#   story    every number is in math marks and is a number of the expression, once each ('words' lists a
#            number the story writes as a word)
#   setup    says how the story becomes the expression; its last formula is the expression itself
#   answer   names the answer first; any other number in it is a story number or the value of a formula in 'also'
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'one',
    'items': [
        {'skill': 'subst', 'src': '2g + 15 ; g = 6', 'label': 'Cost, in dollars',
         'story': r'A phone plan costs $15$ dollars a month plus $2$ dollars for each gigabyte of data, so a month with $g$ gigabytes costs $2g + 15$ dollars. '
                  r'What does a month with $6$ gigabytes cost?',
         'setup': r'Write $6$ in place of $g$, in parentheses: $2(6) + 15$.',
         'answer': r'The month costs $27$ dollars: $12$ dollars for the data and $15$ dollars for the plan.',
         'also': ['2 * 6']},
        {'skill': 'formula', 'src': 'C = frac(5(F - 32), 9) ; F = 14', 'label': 'Temperature, in degrees Celsius',
         'story': r'A temperature in degrees Fahrenheit, $F$, is changed to degrees Celsius, $C$, with the formula $C = \dfrac{5(F - 32)}{9}$. '
                  r'A winter morning is $14$ degrees Fahrenheit. What is that temperature in degrees Celsius?',
         'setup': r'Write $14$ in place of $F$, in parentheses: $\dfrac{5((14) - 32)}{9}$.',
         'answer': r'The temperature is $-10$ degrees Celsius. Inside the parentheses, $14 - 32$ is $-18$, and $5(-18)$ is $-90$.',
         'also': ['14 - 32', '5 * (14 - 32)']},
        {'skill': 'combine', 'src': '3n + 4 + 2n + 6', 'label': 'Total, in dollars',
         'story': r'A notebook costs $n$ dollars. On Monday Maya buys $3$ notebooks and a pen that costs $4$ dollars. '
                  r'On Tuesday she buys $2$ more notebooks and a binder that costs $6$ dollars. Write a simplified expression for the total she spends.',
         'setup': r'Monday costs $3n + 4$ dollars and Tuesday costs $2n + 6$ dollars. Together that is $3n + 4 + 2n + 6$.',
         'answer': r'The total is $5n + 10$ dollars: $5$ notebooks, and $10$ dollars for the pen and the binder.',
         'also': ['3 + 2', '4 + 6']},
        {'skill': 'keeps', 'src': '20 - 3x + 15 - x', 'label': 'Money left, in dollars',
         'story': r'Ana starts the week with $20$ dollars. A lunch costs $x$ dollars. She buys $3$ lunches, earns $15$ dollars for mowing a lawn, and then buys one more lunch. '
                  r'Write a simplified expression for the money she has left.',
         'words': {'one': 1},
         'setup': r'Start with $20$. Each lunch is subtracted and the earnings are added: $20 - 3x + 15 - x$.',
         'answer': r'She has $-4x + 35$ dollars left, which can also be written $35 - 4x$: $35$ dollars, less the cost of $4$ lunches.',
         'also': ['20 + 15', '3 + 1']},
        {'skill': 'dist', 'src': '4(x + 3)', 'label': 'Cost, in dollars',
         'story': r'A concert ticket costs $x$ dollars, and each ticket has a fee of $3$ dollars. Write a simplified expression for the cost of $4$ tickets.',
         'setup': r'One ticket with its fee costs $x + 3$ dollars, and there are $4$ of them: $4(x + 3)$.',
         'answer': r'The cost is $4x + 12$ dollars: $4$ tickets, and $12$ dollars of fees.',
         'also': ['4 * 3']},
        {'skill': 'distneg', 'src': '-2(n + 3)', 'label': 'Change in the score, in points',
         'story': r'In a quiz game, each missed question changes the score by $-2$ points. A team misses $n$ questions in the first round and $3$ questions in the second round. '
                  r'Write a simplified expression for the change in its score.',
         'setup': r'The team misses $n + 3$ questions, and each one changes the score by $-2$: $-2(n + 3)$.',
         'answer': r'The score changes by $-2n - 6$ points.',
         'also': []},
        {'skill': 'minus', 'src': '50 - (x - 8)', 'label': 'Money left, in dollars',
         'story': r'Sam has $50$ dollars. He buys a game with a price of $x$ dollars, and a coupon takes $8$ dollars off that price. '
                  r'Write a simplified expression for the money he has left.',
         'setup': r'With the coupon the game costs $x - 8$ dollars, and that whole amount is subtracted from $50$: $50 - (x - 8)$.',
         'answer': r'He has $-x + 58$ dollars left, which can also be written $58 - x$. The coupon puts $8$ dollars back.',
         'also': ['50 + 8']},
        {'skill': 'distcomb', 'src': '2(x + 4) + 3(x - 5)', 'label': 'Cost, in dollars',
         'story': r'An adult ticket costs $x + 4$ dollars and a child ticket costs $x - 5$ dollars. '
                  r'Write a simplified expression for the cost of $2$ adult tickets and $3$ child tickets.',
         'setup': r'The adult tickets cost $2(x + 4)$ dollars and the child tickets cost $3(x - 5)$ dollars. Together that is $2(x + 4) + 3(x - 5)$.',
         'answer': r'The cost is $5x - 7$ dollars.',
         'also': []},
    ],
}

# Exit Ticket: ten mixed problems, answered together.
EXIT = [
    ('x^2 + 3x ; x = -5', 'sn2'), ('A = frac(b h, 2) ; b = 8, h = 5', 'sf2'), ('coef(x, 2x^2 - x + 9)', 'co1'), ('6x - 4 - 9x + 10', 'ks2'), ('3a + 2b - a + 5b', 'cl2'),
    ('4(2x - 3)', 'dp2'), ('-5(x - 4)', 'dn2'), ('9 - (x - 6)', 'mb2'), ('2(x + 4) + 3x', 'dc1'), ('3(x + 2) - 2(x - 4)', 'dc3'),
]

# ---------------------------------------------------------------------------------------------------------
# Formulas in the lesson text.  The checker reads every formula in the built page.  One with an equals sign
# has to be a true statement about numbers unless it is listed here:
#   'given'   an equation or a formula with letters, as it is posed; nothing to confirm
#   'false'   a statement the text shows as a mistake; the checker confirms that it is false
# ---------------------------------------------------------------------------------------------------------
FORMULAS = {
    r'5(x + 2) - 3(x - 4) = 40': 'given', r'2x + 22 = 40': 'given', r'x = 9': 'given', r'x = -3': 'given', r'x = 4': 'given', r'x = -5': 'given',
    r'C = \dfrac{5(F - 32)}{9}': 'given',
}

# Pairs of expressions the lesson text says are equal ("$3(x + 4)$ is $3x + 12$") or says are not ("$3x + 4$ is not $7x$").
# The checker confirms each one at several values of the letters, and reads the page to see that both formulas are in it.
IDENTITIES = [
    # (left, right, equal?)
    (r'2x + x', r'3x', True), (r'3 \cdot 2x', r'6x', True),
    (r'3(x + 4)', r'3x + 12', True), (r'3(x + 4)', r'3x + 4', False),
    (r'-2(x - 3)', r'-2x + 6', True), (r'-2(x - 3)', r'-2x - 6', False),
    (r'4(-3x)', r'-12x', True), (r'-4(-3x)', r'12x', True),
    (r'5 + (x - 3)', r'5 + x - 3', True), (r'5 - (x - 3)', r'5 - x + 3', True), (r'5 - (x - 3)', r'5 - x - 3', False),
    (r'8 - 3(x - 2)', r'8 - 3x + 6', True), (r'8 - 3(x - 2)', r'8 - 3x - 6', False),
    (r'2x + 6 - 4x + 4', r'-2x + 10', True), (r'3x + 4', r'7x', False), (r'4x + x', r'5x', True), (r'4x + x', r'4x', False),
    (r'7 - 2x + 6', r'-2x + 7 + 6', True), (r'-2x + 7 + 6', r'-2x + 13', True),
    (r'5(x + 2) - 3(x - 4)', r'2x + 22', True), (r'-4x + 35', r'35 - 4x', True), (r'-x + 58', r'58 - x', True),
    (r'x', r'1x', True), (r'-x', r'-1x', True), (r'5(9 + 2) - 3(9 - 4)', r'55 - 15', True),
]

# Values the lesson text states: (expression, the values of its letters, the value the text gives).
VALUES = [
    (r'x^2', {'x': -3}, 9), (r'-x', {'x': -5}, 5), (r'3x', {'x': 4}, 12), (r'5(x + 2) - 3(x - 4)', {'x': 9}, 40), (r'2x + 22', {'x': 9}, 40),
    (r'(-2)(-3)', {}, 6), (r'(-3)^2', {}, 9), (r'-3^2', {}, -9), (r'3(4)', {}, 12), (r'-(-5)', {}, 5), (r'-(-3)', {}, 3),
    (r'55 - 15', {}, 40),
]

# The terms the lesson text lists for an expression: (expression, its terms).
TERMS = [
    (r'3x^2 - 5x + 7', [r'3x^2', r'-5x', r'7']),
]

# Pairs of terms the lesson text calls like terms, or says are not: (one, the other, like?).
LIKE = [
    (r'3x', r'-5x', True), (r'3x', r'3x^2', False),
]

# Formulas the lesson text only names, without saying anything about them that can be worked out.
NAMED = [r'2(x + 3)', r'-(x - 2)', r'xy', r'2(x + 1)', r'\dfrac{x}{4}', r'2x^2 + 3x', r'-2x', r'2x', r'-3x', r'6 - 2(x + 4)']

# Sentences that say how a sign comes out: (the words, the case the checker tries on many numbers, a rule or a mistake).
SIGN_RULES = [
    ('Two numbers with the same sign give a positive product', 'muldiv same', True),
    ('two with different signs give a negative product', 'muldiv diff', True),
    ('the signs differ, so the product is negative', 'muldiv diff', True),
    ('the signs match, so the product is positive', 'muldiv same', True),
    ('An even count gives a positive result', 'count even', True),
    ('Two negatives were added and the sum came out positive', 'add --', False),
    ('Two negatives make a positive', 'muldiv --', True),
    ('When you add them, the sum is negative', 'add --', True),
    # said of the values and numbers a student meets, not of how a sign comes out: the identities above confirm the examples
    ('when a value is negative', 'none', True),
    ('When the number in front is negative, every term inside changes its sign', 'none', True),
]
