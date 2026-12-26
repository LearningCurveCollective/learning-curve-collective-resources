# -*- coding: utf-8 -*-
"""Algebra Foundations 2: Fraction Operations.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  Problems are written in the short text
form that shell/frac.js reads, for example '12/18', '3/8 : 3/4' (a colon is a division), '-2/3 - (-1/6)',
'2/3 = ?/12', 'gcf(12, 18)', 'lcm(4, 6)' or 'rec(3/4)'; the page works out the steps, the answer and the
answers that common mistakes produce from that text, and ../verify_frac.py checks all of it with its own
reader and exact arithmetic.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 2,
    'storage': 'lcc:algebra-foundations-2',        # the browser storage key for a student's answers
    'kinds': ['frac'],                             # the problem model this sheet loads from shell/
    'figure': 'bars.js',                           # the See It figure, in this folder
    'next': 3,
    'leads': [],
    'description': 'Simplify fractions, multiply and divide them, add and subtract them with a common denominator, '
                   'and work with negative fractions, one step per line.',
    'exit_bar': 9,
    'exit_mode': 'one',                            # every Exit Ticket answer is a number
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Simplify fractions, multiply and divide them, add and subtract them with a common denominator, and work '
                   'with negative fractions. Each skill has worked examples with one step per line, then 25 practice problems '
                   'that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'pre-algebra', 'algebra 1', 'fractions', 'fraction operations', 'equivalent fractions',
             'simplifying fractions', 'simplest form', 'greatest common factor', 'GCF', 'multiplying fractions',
             'dividing fractions', 'reciprocal', 'adding fractions', 'subtracting fractions', 'common denominator',
             'least common multiple', 'LCM', 'least common denominator', 'negative fractions', 'fraction bars',
             'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json): the
# fifteen micro-skills it lists under Algebra Foundations 2, two skills of Algebra Foundations 1 and one
# Foundations skill, which the opening check uses.
# Mistake ids follow the shared tagging guide (/mnt/project-files/diagnostic-platform/mistakes.json).
# Six ids are new with this sheet and are proposed to the list in the sheet's tag file: they are marked NEW.
# To change an id, change it here and rebuild.
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key          id                                         short name                                        tab    sheet that teaches it (None: this one, or no sheet)
    ('equiv',     'equivalent-fractions',                    'Writing an equal fraction',                       's1',  None),
    ('gcf',       'greatest-common-factor',                  'The greatest common factor',                      's1',  None),
    ('simp',      'simplify-fraction',                       'Writing a fraction in simplest form',             's1',  None),
    ('rec',       'reciprocal',                              'The reciprocal of a number',                      's2',  None),
    ('mul',       'multiply-fractions',                      'Multiplying fractions',                           's2',  None),
    ('fracof',    'fraction-of-a-number',                    'A fraction of a whole number',                    's2',  None),
    ('div',       'divide-fractions',                        'Dividing by a fraction',                          's2',  None),
    ('muldiv',    'multiply-divide-fractions',               'Multiplying and dividing, whole numbers included', 's2', None),
    ('lcm',       'least-common-multiple',                   'The least common multiple',                       's3',  None),
    ('common',    'common-denominator-find',                 'Rewriting with a common denominator',             's3',  None),
    ('same',      'add-subtract-fractions-same-denominator', 'Adding and subtracting with the same denominator', 's3', None),
    ('addsub',    'add-subtract-fractions',                  'Adding and subtracting with different denominators', 's3', None),
    ('whole',     'whole-number-plus-fraction',              'A whole number and a fraction',                   's3',  None),
    ('negsign',   'negative-fraction-sign-placement',        'Where the negative sign of a fraction sits',      's4',  None),
    ('neg',       'negative-fractions',                      'Operations with negative fractions',              's4',  None),
    ('addsigned', 'add-signed-numbers',                      'Adding a positive and a negative',                None,  1),
    ('mulsigned', 'multiply-divide-signed-numbers',          'Multiplying and dividing negatives',              None,  1),
    ('factors',   'factors-of-a-number',                     'The factors of a number',                         None,  None),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'notSimplest': ('misread.stopped-early', 'The fraction was not written in simplest form.',
                    'Check for a common factor. Divide the numerator and the denominator by it until the only common factor is $1$.'),
    'notGreatest': ('misread.missed-condition', 'A common factor was chosen, but not the greatest one.',
                    'Check both lists of factors. Choose the largest number that is in both.'),
    'notLeast':    ('misread.missed-condition', 'A common multiple was chosen, but not the least one.',
                    'Check the smaller multiples. The least common multiple is the first one that both numbers divide evenly.'),
    'facMul':      ('concept.factor-and-multiple-mixed-up', 'A factor was given where a multiple is asked for, or the reverse.',            # NEW
                    'Check which one the question asks for. A factor divides a number evenly. A multiple is the number times a whole number.'),
    'addSame':     ('concept.equivalent-fraction-by-adding', 'The same number was added to the numerator and the denominator.',      # NEW
                    'Check how the denominator changed. An equal fraction comes from multiplying or dividing, not from adding.'),
    'denOnly':     ('procedure.denominators-changed-only', 'The denominator was changed and the numerator was kept.',
                    'Check each new fraction. Multiply the numerator by the same number as the denominator.'),
    'wholeBoth':   ('procedure.whole-times-top-and-bottom', 'The whole number multiplied the denominator too.',
                    'Check the denominator. A whole number is a fraction over $1$, so it multiplies the numerator only.'),
    'wholeTop':    ('procedure.whole-added-to-numerator', 'A whole number was added to the numerator.',                              # NEW
                    'Check the whole number. Write it as a fraction with the common denominator before you add or subtract.'),
    'noFlip':      ('procedure.divided-without-flipping', 'A division was worked without the reciprocal.',
                    'Check the division. Multiply by the reciprocal of the second fraction.'),
    'flipFirst':   ('procedure.flipped-the-first-fraction', 'The first fraction was flipped in a division.',                        # NEW
                    'Check which fraction you flipped. Keep the first fraction, and flip the one you divide by.'),
    'flipMul':     ('procedure.flipped-to-multiply', 'A fraction was flipped before a multiplication.',
                    'Check the operation. A fraction is flipped for a division, not for a multiplication.'),
    'keepDen':     ('procedure.denominator-kept-in-product', 'The denominator was kept in a multiplication.',                       # NEW
                    'Check the operation. A common denominator is kept when you add or subtract. When you multiply, the denominators are multiplied too.'),
    'addAcross':   ('procedure.fractions-added-across', 'The denominators were added or subtracted along with the numerators.',
                    'Check the denominator. Rewrite the fractions with a common denominator, then add or subtract the numerators only.'),
    'subNeg':      ('signs.subtract-negative', 'A subtracted negative was worked as a plain subtraction.',
                    'Check each subtraction of a negative. Subtracting a negative adds.'),
    'twoNeg':      ('signs.two-negatives-added-as-positive', 'Two negatives were added and the sum came out positive.',
                    'Check which rule you used. Two negatives make a positive when you multiply or divide. When you add them, the sum is negative.'),
    'sumSign':     ('signs.sum-of-signed-numbers', 'Two numbers with different signs were combined, and the sign or the size of the result is off.',
                    'Check the two numbers on a number line. Start at the first number and move by the second.'),
    'prodSign':    ('signs.product-sign', 'The sign of a product or a quotient was reversed.',
                    'Check the sign by counting the negatives. An even count gives a positive result.'),
    'recOpp':      ('concept.reciprocal-as-opposite', 'The opposite was given where the reciprocal is asked for.',                   # NEW
                    'Check the word. A reciprocal flips the fraction and keeps its sign. An opposite changes the sign.'),
    'opposite':    ('signs', 'The sign is the opposite of what it should be.',
                    'Check the signs in each line.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# The mistake ids above that are not in the shared list yet.  The sheet's tag file proposes them (new_mistakes),
# and the diagnostic thread merges them; take an id out of this list once it is in mistakes.json.
NEW_MISTAKES = ['concept.factor-and-multiple-mixed-up', 'concept.equivalent-fraction-by-adding', 'procedure.whole-added-to-numerator',
                'procedure.flipped-the-first-fraction', 'procedure.denominator-kept-in-product', 'concept.reciprocal-as-opposite']

# How the tag file proposes each of them to the shared list: id: (label, what happened, the skill it points to).
# The "Check ..." line is the one in the table above.
NEW_MISTAKE_TEXT = {
    'concept.factor-and-multiple-mixed-up': ('Gave a multiple for a factor, or a factor for a multiple',
        'A common multiple was given where the greatest common factor is asked for, or a common factor where the least common multiple is asked for.',
        'factors-of-a-number'),
    'concept.equivalent-fraction-by-adding': ('Added the same number to the top and the bottom',
        'An equal fraction was made by adding the same number to the numerator and the denominator, so 2/3 became 11/12.',
        'equivalent-fractions'),
    'procedure.whole-added-to-numerator': ('Added a whole number to the numerator',
        'A whole number was added to or subtracted from the numerator of a fraction, so 3/4 + 2 came out as 5/4.',
        'whole-number-plus-fraction'),
    'procedure.flipped-the-first-fraction': ('Flipped the first fraction in a division',
        'In a division of fractions the first fraction was flipped, not the one being divided by.',
        'divide-fractions'),
    'procedure.denominator-kept-in-product': ('Kept the denominator in a multiplication',
        'Two fractions with the same denominator were multiplied and the denominator was kept, as it is in an addition.',
        'multiply-fractions'),
    'concept.reciprocal-as-opposite': ('Gave the opposite for the reciprocal',
        'The reciprocal of a number was given as its opposite: the sign was changed and the fraction was not flipped.',
        'reciprocal'),
}

# Which skill a problem pattern practices (patterns are named in shell/frac_gen.js; the first two letters decide).
PATTERN_SKILL = {'eq': 'equiv', 'gc': 'gcf', 'sm': 'simp', 'rc': 'rec', 'mu': 'mul', 'fn': 'fracof', 'dv': 'div', 'dw': 'muldiv', 'md': 'muldiv',
                 'lc': 'lcm', 'as': 'same', 'cf': 'common', 'ad': 'addsub', 'wf': 'whole', 'ns': 'negsign', 'nf': 'neg'}

# Lines of the shared Practice and Check tabs that this sheet words its own way: it has fractions, not equations.
TEXT = {
    'practice_format': 'An answer on this sheet is a whole number or a fraction in simplest form, such as 12, 3/4 or -5/2. Type a fraction with a slash, '
                       'and put a negative sign in front. The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'find_intro': 'Each worked problem below has one line that does not follow from the line above it. Tap that line, then choose what went wrong. '
                  'The lines after it follow from the mistake, so look for the first line that is off.',
    'faded_intro': 'Each example below is partly worked. Fill in the missing numbers, one line at a time.',
    'quick_intro': '%s problems. The move for each line is named above it. Fill in each blank.',
    'word_intro': 'This tab is optional. Each problem is a short story that leads to a problem like the ones on this sheet.',
    'word_how': 'Write the problem for the story and work it out on paper, one step per line. Then enter your answer. '
                'There is no time limit. If an answer is not right, the steps show one way to write the problem and work it out.',
    'word_format': 'Enter the number only, without its unit. Type a fraction with a slash, such as 5/4, in simplest form.',
}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'Later in this series you will work with lines such as $y = -\dfrac{2}{3}x + \dfrac{5}{6}$. '
        r'To find $y$ when $x = \dfrac{3}{4}$, you replace $x$ with $\dfrac{3}{4}$ and find the value of $-\dfrac{2}{3} \cdot \dfrac{3}{4} + \dfrac{5}{6}$. '
        r'That takes no new algebra. It takes the four skills on this sheet, and each line below is marked with the skill that teaches it.',
    ],
    'src': '-2/3 * 3/4 + 5/6',
    # which skill each kind of move is marked with
    'marks': {'mul': 'mul', 'simp': 'simp', 'lcd': 'common', 'add': 'neg'},
    'after': r'The value of $y$ is $\dfrac{1}{3}$. Slopes, formulas and equations with fractions use these same moves, '
             r'so they are worth practicing until each one feels routine.',
    'check_title': 'Before You Start',
    'check_intro': 'These three questions use earlier skills that this sheet builds on: adding and multiplying negative numbers, '
                   'and finding the factors of a number. There is no time limit.',
}

# The three opening questions have a plain number answer.  'check' says what the question asks, so the checker
# can work the answer out on its own:  ('sum', a, b)   ('product', a, b)   ('factor', n): the largest factor of n below n
PREREQ = [
    {'kind': 'num', 'tex': r'-8 + 3', 'skill': 'addsigned',
     'prompt': 'Find the value.',
     'check': ('sum', -8, 3), 'answer': '-8 + 3', 'wrongs': [('sumSign', '-(8 + 3)'), ('opposite', '8 - 3')],
     'steps': [r'The signs are different, so subtract the smaller size from the larger size: $8 - 3$ is $5$.',
               r'The number with the larger size, $-8$, is negative, so the sum is $-5$.']},
    {'kind': 'num', 'tex': r'(-4)(-6)', 'skill': 'mulsigned',
     'prompt': 'Find the value.',
     'check': ('product', -4, -6), 'answer': '(-4) * (-6)', 'wrongs': [('prodSign', '-(4 * 6)')],
     'steps': [r'Multiply the sizes: $4 \cdot 6$ is $24$.',
               r'Both numbers are negative, so the product is positive: $(-4)(-6)$ is $24$.']},
    {'kind': 'num', 'tex': r'18', 'skill': 'factors',
     'prompt': 'A factor of a number divides it evenly. Type the largest factor of this number, other than the number itself.',
     'check': ('factor', 18), 'answer': '9', 'wrongs': [],
     'steps': [r'The factors of $18$ are $1$, $2$, $3$, $6$, $9$ and $18$: each of them divides $18$ evenly.',
               r'The largest one other than $18$ is $9$.']},
]

SEE = {
    'title': 'See It: Fraction Bars',
    'intro': 'A fraction names equal pieces of one whole. The denominator, the bottom number, says how many pieces the whole is cut into. '
             'The numerator, the top number, says how many of those pieces are counted. Pieces can be counted together only when they are the same size.',
    'howto': 'Choose two fractions. Each bar is one whole. Use the number buttons to cut each piece of a bar into smaller equal pieces: '
             'the fraction is written a new way, and the shaded amount stays the same. '
             'When every piece on both bars is the same size, drag the shaded pieces of the bottom bar onto the top bar, or press Add the pieces. '
             'If you are not sure how to cut, press Show a common denominator.',
    'presets': ['1/2 + 1/3', '1/4 + 2/3', '1/6 + 1/3', '1/2 + 1/4', '2/5 + 1/2', '1/6 + 1/4'],
    'try': r'Work through all six. Before you cut, say how many pieces each bar needs. '
           r'Then choose $\dfrac{1}{2} + \dfrac{1}{4}$ again and cut both bars into $8$ pieces: the pieces still match, and the sum is the same amount written with larger numbers.',
    'idea': 'Cutting every piece of a bar into the same number of smaller pieces multiplies the numerator and the denominator by that number, and the amount stays the same. '
            'Fractions can be added once their pieces are the same size, which means once they have the same denominator.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, 'L', place): the step number in the chain (from 0) and the place of a number in that line
# (from 0, counting every number, sign, bar and parenthesis; tools/show_frac.js prints the places).  A blank sits
# on a number the move of its line produced.  An item may name its own skill; otherwise it has the tab's.
# 'work': True shows the line of arithmetic above each result (a faded example shows it; a Quick Check does not).
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'simp', 'title': 'Skill 1: Simplify Fractions', 'short': 'Simplify',
        'intro': r'The numerator is the top number of a fraction and the denominator is the bottom number. '
                 r'Multiplying or dividing both of them by the same number gives an equal fraction: the same amount, written a new way. '
                 r'A fraction is in simplest form when $1$ is the only whole number that divides both the numerator and the denominator evenly.',
        'steps': [
            'To write an equal fraction, multiply or divide the numerator and the denominator by the same number.',
            'To simplify, find the greatest common factor (GCF) of the numerator and the denominator: the largest number that divides both of them evenly.',
            'Divide the numerator and the denominator by that number.',
            r'If the denominator becomes $1$, write the whole number: $\dfrac{12}{1}$ is $12$.',
        ],
        'note': r'Dividing by a smaller common factor also works, as long as you keep going until no common factor is left: $\dfrac{12}{18}$ is $\dfrac{6}{9}$, and then $\dfrac{2}{3}$. '
                r'Answers on this sheet are in simplest form. A fraction greater than $1$, such as $\dfrac{7}{2}$, stays a fraction: this sheet does not use mixed numbers.',
        'worked': [{'label': 'Worked example: an equal fraction', 'src': '3/4 = ?/20'},
                   {'label': 'Worked example: the greatest common factor', 'src': 'gcf(12, 18)'},
                   {'label': 'Worked example: simplify', 'src': '12/18'}],
        'mistakes': [
            ('The same number is added to the numerator and the denominator.',
             r'To write $\dfrac{2}{3}$ with the denominator $12$, it can seem natural to add $9$ to both numbers and write $\dfrac{11}{12}$. '
             r'Adding changes the amount: $\dfrac{11}{12}$ is almost a whole, and $\dfrac{2}{3}$ is not. '
             r'The denominator was multiplied by $4$, so the numerator is multiplied by $4$ too: $\dfrac{2}{3}$ is $\dfrac{8}{12}$.',
             r'Ask what the denominator was multiplied or divided by, and do the same to the numerator.'),
            ('The denominator is changed and the numerator is copied.',
             r'In $\dfrac{3}{4} = \dfrac{?}{20}$, copying the numerator gives $\dfrac{3}{20}$, which is much less than $\dfrac{3}{4}$. '
             r'The denominator was multiplied by $5$, so the numerator is multiplied by $5$ as well: $\dfrac{3}{4}$ is $\dfrac{15}{20}$.',
             r'Whatever you do to the denominator, do to the numerator.'),
            ('The fraction is simplified only part of the way.',
             r'Dividing the numerator and the denominator of $\dfrac{12}{18}$ by $2$ gives $\dfrac{6}{9}$. That fraction is equal to $\dfrac{12}{18}$, '
             r'but $3$ still divides both $6$ and $9$, so it is not in simplest form. Dividing by $3$ gives $\dfrac{2}{3}$.',
             r'After you divide, look for another common factor. Stop when the only common factor is $1$.'),
        ],
        'faded': [
            {'src': '2/5 = ?/20', 'skill': 'equiv', 'blanks': [(0, 'L', 1)], 'work': True},
            {'src': '24/36', 'blanks': [(0, 'L', 1), (0, 'L', 3)], 'work': True},
        ],
        'quick': [                                 # eight: equal fractions, the greatest common factor, then simplest form
            {'src': '3/5 = ?/15', 'skill': 'equiv', 'blanks': [(0, 'L', 1)]},
            {'src': '20/24 = ?/6', 'skill': 'equiv', 'blanks': [(0, 'L', 1)]},
            {'src': 'gcf(8, 12)', 'skill': 'gcf', 'blanks': [(2, 'L', 0)]},
            {'src': 'gcf(15, 45)', 'skill': 'gcf', 'blanks': [(2, 'L', 0)]},
            {'src': '6/10', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': '9/12', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': '16/40', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': '42/14', 'blanks': [(0, 'L', 0)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'muldiv', 'title': 'Skill 2: Multiply and Divide Fractions', 'short': 'Multiply and Divide',
        'intro': r'Multiplying fractions needs no common denominator: the numerators are multiplied, and the denominators are multiplied. '
                 r'A division is turned into a multiplication with a reciprocal. The reciprocal of a fraction is the fraction flipped, '
                 r'so the reciprocal of $\dfrac{3}{4}$ is $\dfrac{4}{3}$.',
        'steps': [
            r'Write each whole number as a fraction with the denominator $1$: $6$ is $\dfrac{6}{1}$.',
            'For a division, keep the first fraction, flip the second fraction, and change the division to a multiplication.',
            'Multiply the numerators, and multiply the denominators.',
            'Simplify the result.',
        ],
        'note': r'The word "of" after a fraction means multiplication, so $\dfrac{2}{3}$ of $12$ is $\dfrac{2}{3} \cdot 12$. '
                r'You may also divide a numerator and a denominator by a common factor before you multiply. The result is the same, and the numbers stay smaller.',
        'worked': [{'label': 'Worked example: multiply', 'src': '3/4 * 2/9'},
                   {'label': 'Worked example: a fraction of a whole number', 'src': '2/3 * 12'},
                   {'label': 'Worked example: divide', 'src': '3/8 : 3/4'}],
        'mistakes': [
            ('A division is worked without the reciprocal.',
             r'In $\dfrac{3}{8} \div \dfrac{3}{4}$, multiplying straight across gives $\dfrac{9}{32}$. '
             r'A division by a fraction is a multiplication by its reciprocal: $\dfrac{3}{8} \cdot \dfrac{4}{3}$ is $\dfrac{12}{24}$, which is $\dfrac{1}{2}$.',
             r'Rewrite the division as a multiplication before you compute anything. Flip the second fraction, not the first.'),
            ('A whole number is multiplied into the numerator and the denominator.',
             r'$6 \cdot \dfrac{2}{3}$ is not $\dfrac{12}{18}$. That fraction simplifies back to $\dfrac{2}{3}$, so nothing was multiplied. '
             r'The whole number $6$ is $\dfrac{6}{1}$, so it multiplies the numerator only: $\dfrac{6}{1} \cdot \dfrac{2}{3}$ is $\dfrac{12}{3}$, which is $4$.',
             r'Write the whole number over $1$ first.'),
            ('A fraction is flipped for a multiplication.',
             r'Flipping belongs to division. In $\dfrac{3}{4} \cdot \dfrac{2}{9}$ both fractions stay as they are: the product is $\dfrac{6}{36}$, which is $\dfrac{1}{6}$. '
             r'Flipping the second fraction gives $\dfrac{3}{4} \cdot \dfrac{9}{2}$, which is $\dfrac{27}{8}$, a different number.',
             r'Name the operation first. Flip a fraction only when you divide by it.'),
        ],
        'faded': [
            {'src': '5/6 * 3/10', 'skill': 'mul', 'blanks': [(0, 'L', 1), (0, 'L', 3), (1, 'L', 1), (1, 'L', 3)], 'work': True},
            {'src': '4/9 : 2/3', 'skill': 'div', 'blanks': [(0, 'L', 7), (0, 'L', 9), (1, 'L', 1), (1, 'L', 3), (2, 'L', 1), (2, 'L', 3)], 'work': True},
        ],
        'quick': [                                 # eight: reciprocals, products, a fraction of a number, then divisions
            {'src': 'rec(7/2)', 'skill': 'rec', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': 'rec(8)', 'skill': 'rec', 'blanks': [(0, 'L', 3), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '2/5 * 3/7', 'skill': 'mul', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': '3/4 * 8/9', 'skill': 'mul', 'blanks': [(0, 'L', 1), (0, 'L', 3), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '3/4 * 20', 'skill': 'fracof', 'blanks': [(0, 'L', 9), (1, 'L', 1), (1, 'L', 3), (2, 'L', 0)]},
            {'src': '2/3 : 5/7', 'skill': 'div', 'blanks': [(0, 'L', 7), (0, 'L', 9), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '5/8 : 15/16', 'skill': 'div', 'blanks': [(0, 'L', 7), (0, 'L', 9), (1, 'L', 1), (1, 'L', 3), (2, 'L', 1), (2, 'L', 3)]},
            {'src': '9 : 3/4', 'blanks': [(0, 'L', 3), (1, 'L', 7), (1, 'L', 9), (2, 'L', 1), (2, 'L', 3), (3, 'L', 0)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'addsub', 'title': 'Skill 3: Add and Subtract with a Common Denominator', 'short': 'Add and Subtract',
        'intro': r'Fractions with the same denominator count pieces of the same size, so they can be added or subtracted directly. '
                 r'When the denominators differ, each fraction is first rewritten as an equal fraction with a common denominator. '
                 r'The smallest one that works is the least common multiple of the denominators, which is called the least common denominator.',
        'steps': [
            'If the denominators differ, find their least common multiple (LCM).',
            'Rewrite each fraction with that denominator: multiply its numerator and its denominator by the same number.',
            'Add or subtract the numerators, and keep the denominator.',
            'Simplify the result.',
        ],
        'note': r'A whole number is a fraction with the denominator $1$, so $2$ is $\dfrac{2}{1}$, and with the denominator $5$ it is $\dfrac{10}{5}$. '
                r'Any common multiple of the denominators works as a common denominator. The least one keeps the numbers small.',
        'worked': [{'label': 'Worked example: the least common multiple', 'src': 'lcm(4, 6)'},
                   {'label': 'Worked example: the same denominator', 'src': '7/8 - 3/8'},
                   {'label': 'Worked example: different denominators', 'src': '3/4 + 1/6'},
                   {'label': 'Worked example: a whole number', 'src': '2 - 3/5'}],
        'mistakes': [
            ('The numerators are added and the denominators are added.',
             r'Working $\dfrac{1}{2} + \dfrac{1}{3}$ as $\dfrac{2}{5}$ adds halves and thirds as if they were pieces of the same size. '
             r'The result is less than $\dfrac{1}{2}$, so it cannot be the sum. With the common denominator $6$, the sum is $\dfrac{3}{6} + \dfrac{2}{6}$, which is $\dfrac{5}{6}$.',
             r'Before you add, check that the denominators match. The sum keeps the common denominator.'),
            ('The denominator is changed and the numerator is not.',
             r'Rewriting $\dfrac{3}{4} + \dfrac{1}{6}$ as $\dfrac{3}{12} + \dfrac{1}{12}$ changes both amounts: $\dfrac{3}{12}$ is not equal to $\dfrac{3}{4}$. '
             r'The denominator $4$ was multiplied by $3$, so the numerator is multiplied by $3$: $\dfrac{3}{4}$ is $\dfrac{9}{12}$. In the same way, $\dfrac{1}{6}$ is $\dfrac{2}{12}$.',
             r'For each fraction, multiply the numerator by the same number as the denominator.'),
            ('A whole number is added to the numerator.',
             r'$\dfrac{3}{4} + 2$ is not $\dfrac{5}{4}$. The whole number $2$ is $\dfrac{8}{4}$, so the sum is $\dfrac{3}{4} + \dfrac{8}{4}$, which is $\dfrac{11}{4}$.',
             r'Write the whole number as a fraction with the common denominator first.'),
        ],
        'faded': [
            {'src': '2/3 + 1/4', 'blanks': [(0, 'L', 1), (0, 'L', 7), (1, 'L', 1), (1, 'L', 3)], 'work': True},
            {'src': '5/6 - 3/10', 'blanks': [(0, 'L', 1), (0, 'L', 3), (0, 'L', 7), (1, 'L', 1), (2, 'L', 1), (2, 'L', 3)], 'work': True},
        ],
        'quick': [                                 # eight: a least common multiple, a rewrite, the same denominator, then different denominators
            {'src': 'lcm(6, 8)', 'skill': 'lcm', 'blanks': [(1, 'L', 0)]},
            {'src': '3/4 = ?/12', 'skill': 'common', 'blanks': [(0, 'L', 1)]},
            {'src': '2/9 + 5/9', 'skill': 'same', 'blanks': [(0, 'L', 1), (0, 'L', 3)]},
            {'src': '11/12 - 5/12', 'skill': 'same', 'blanks': [(0, 'L', 1), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '1/2 + 3/8', 'blanks': [(0, 'L', 1), (0, 'L', 3), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '3/4 - 2/5', 'blanks': [(0, 'L', 1), (0, 'L', 7), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '5/6 + 3/4', 'blanks': [(0, 'L', 1), (0, 'L', 3), (0, 'L', 7), (1, 'L', 1)]},
            {'src': '3 - 5/8', 'skill': 'whole', 'blanks': [(0, 'L', 3), (1, 'L', 1), (1, 'L', 3), (2, 'L', 1)]},
        ],
    },
    {
        'tab': 's4', 'skill': 'neg', 'title': 'Skill 4: Negative Fractions', 'short': 'Negative Fractions',
        'intro': r'A fraction bar means division, and one negative number in a division gives a negative result. '
                 r'So $-\dfrac{3}{4}$, $\dfrac{-3}{4}$ and $\dfrac{3}{-4}$ are three ways to write the same number. '
                 r'Answers are written with the sign in front. The arithmetic follows the sign rules for whole numbers.',
        'steps': [
            r'Move a negative sign out of a denominator. One negative sign makes the fraction negative, and two make it positive: $\dfrac{-3}{-4}$ is $\dfrac{3}{4}$.',
            'To multiply or divide, count the negative fractions: an even count gives a positive result, and an odd count gives a negative result.',
            'To add or subtract, rewrite a subtraction of a negative as an addition. Then find a common denominator, and let each numerator carry the sign of its fraction.',
            'Add or subtract the numerators as signed numbers, keep the denominator, and simplify.',
        ],
        'note': r'While you work, the sign of a fraction travels with its numerator, so $-\dfrac{2}{3}$ is worked as $\dfrac{-2}{3}$. '
                r'Flipping a fraction does not change its sign: the reciprocal of $-\dfrac{3}{4}$ is $-\dfrac{4}{3}$.',
        'worked': [{'label': 'Worked example: a negative denominator', 'src': '10/(-15)'},
                   {'label': 'Worked example: divide', 'src': '-3/5 : (-9/10)'},
                   {'label': 'Worked example: add', 'src': '-5/6 + 3/8'},
                   {'label': 'Worked example: subtract a negative', 'src': '1/2 - (-2/5)'}],
        'mistakes': [
            ('A fraction with two negative signs is left negative.',
             r'In $\dfrac{-6}{-8}$ a negative number is divided by a negative number, so the result is positive: $\dfrac{-6}{-8}$ is $\dfrac{6}{8}$, which is $\dfrac{3}{4}$. '
             r'Keeping one of the signs gives $-\dfrac{3}{4}$, the opposite number.',
             r'Count the negative signs of the fraction. Two of them make a positive fraction.'),
            ('Two negative fractions are added and the sum comes out positive.',
             r'"Two negatives make a positive" is a rule for multiplying and dividing. In $-\dfrac{1}{4} + \left(-\dfrac{2}{4}\right)$ the numerators are $-1$ and $-2$. '
             r'Their sum is $-3$, so the result is $-\dfrac{3}{4}$.',
             r'Name the operation first. When two negatives are added, the sum is negative.'),
            ('A subtracted negative fraction is worked as a plain subtraction.',
             r'$\dfrac{1}{2} - \left(-\dfrac{2}{5}\right)$ is not $\dfrac{1}{2} - \dfrac{2}{5}$. Subtracting a negative number is the same as adding its opposite, '
             r'so the expression is $\dfrac{1}{2} + \dfrac{2}{5}$, which is $\dfrac{9}{10}$.',
             r'Rewrite the subtraction as an addition before you look for a common denominator.'),
        ],
        'faded': [
            {'src': '-3/4 + 1/6', 'blanks': [(0, 'L', 2), (0, 'L', 8), (1, 'L', 2), (1, 'L', 4)], 'work': True},
            {'src': '3/4 : (-9/8)', 'blanks': [(0, 'L', 9), (0, 'L', 11), (1, 'L', 2), (1, 'L', 4), (2, 'L', 2), (2, 'L', 4)], 'work': True},
        ],
        'quick': [                                 # eight: the sign of a fraction, products and quotients, then sums and differences
            {'src': '5/(-9)', 'skill': 'negsign', 'blanks': [(0, 'L', 2)]},
            {'src': '(-4)/(-10)', 'skill': 'negsign', 'blanks': [(0, 'L', 1), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '-2/3 * 4/5', 'blanks': [(0, 'L', 2), (0, 'L', 4)]},
            {'src': '-3/8 * (-2/3)', 'blanks': [(0, 'L', 1), (0, 'L', 3), (1, 'L', 1), (1, 'L', 3)]},
            {'src': '1/2 : (-3/4)', 'blanks': [(0, 'L', 9), (0, 'L', 11), (1, 'L', 2), (2, 'L', 2), (2, 'L', 4)]},
            {'src': '-5/9 + 2/9', 'blanks': [(0, 'L', 2), (1, 'L', 2), (1, 'L', 4)]},
            {'src': '1/6 - 3/4', 'blanks': [(0, 'L', 1), (0, 'L', 7), (1, 'L', 2), (1, 'L', 4)]},
            {'src': '-1/2 - (-3/8)', 'blanks': [(0, 'L', 8), (1, 'L', 2), (2, 'L', 2), (2, 'L', 4)]},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/frac_gen.js
# that produces problems of the same kind, used for "Try a similar one" and More Practice.
# mode 'one': the answer is a number.
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'Simplify Fractions', 'one'),
    ('s2', 'Skill 2', 'Multiply and Divide Fractions', 'one'),
    ('s3', 'Skill 3', 'Add and Subtract with a Common Denominator', 'one'),
    ('s4', 'Skill 4', 'Negative Fractions', 'one'),
    ('mix', 'Mixed', 'Mixed Practice', 'one'),
]
SETS = {
    's1': [
        ('1/4 = ?/20', 'eq1'), ('3/5 = ?/10', 'eq1'), ('4/9 = ?/45', 'eq1'), ('9/12 = ?/4', 'eq2'), ('15/40 = ?/8', 'eq2'),
        ('gcf(10, 6)', 'gc1'), ('gcf(18, 15)', 'gc1'), ('gcf(56, 40)', 'gc1'), ('2/4', 'sm1'), ('4/6', 'sm1'),
        ('6/15', 'sm1'), ('10/12', 'sm1'), ('15/21', 'sm1'), ('15/24', 'sm1'), ('12/16', 'sm2'),
        ('20/28', 'sm2'), ('30/40', 'sm2'), ('36/45', 'sm2'), ('40/48', 'sm2'), ('36/81', 'sm2'),
        ('12/6', 'sm3'), ('60/20', 'sm3'), ('36/27', 'sm3'), ('48/40', 'sm3'), ('44/24', 'sm3'),
    ],
    's2': [
        ('rec(5/9)', 'rc1'), ('rec(4/3)', 'rc1'), ('rec(6)', 'rc2'), ('1/2 * 1/3', 'mu1'), ('2/3 * 2/9', 'mu1'),
        ('2/5 * 4/5', 'mu1'), ('1/2 * 2/3', 'mu2'), ('2/5 * 5/7', 'mu2'), ('3/4 * 5/6', 'mu2'), ('7/8 * 4/9', 'mu2'),
        ('12 * 2/3', 'fn1'), ('3/4 * 16', 'fn1'), ('1/4 * 5', 'fn2'), ('6 * 4/7', 'fn2'), ('1/2 : 2/5', 'dv1'),
        ('1/3 : 4/5', 'dv1'), ('5/6 : 4/7', 'dv1'), ('2/3 : 4/3', 'dv2'), ('5/9 : 2/3', 'dv2'), ('3/7 : 6/5', 'dv2'),
        ('3/5 : 4', 'dw1'), ('9/8 : 3', 'dw1'), ('4 : 2/3', 'dw2'), ('1/2 * 3/5 : 4/5', 'md1'), ('2/3 * 3/4 : 3/5', 'md1'),
    ],
    's3': [
        ('lcm(4, 12)', 'lc1'), ('lcm(6, 9)', 'lc2'), ('lcm(4, 10)', 'lc2'), ('2/3 = ?/18', 'cf1'), ('5/6 = ?/12', 'cf1'),
        ('1/7 + 3/7', 'as1'), ('6/8 + 3/8', 'as1'), ('1/4 + 1/4', 'as2'), ('7/12 + 11/12', 'as2'), ('4/5 - 1/5', 'as3'),
        ('9/12 - 6/12', 'as3'), ('1/2 + 3/4', 'ad1'), ('1/3 + 1/6', 'ad1'), ('5/9 + 2/3', 'ad1'), ('2/3 + 1/2', 'ad2'),
        ('1/2 + 4/5', 'ad2'), ('7/9 + 3/4', 'ad2'), ('1/6 + 3/8', 'ad3'), ('5/6 + 7/8', 'ad3'), ('3/4 - 1/2', 'ad4'),
        ('9/10 - 1/2', 'ad4'), ('2/3 - 1/2', 'ad5'), ('7/8 - 1/3', 'ad5'), ('2 + 1/3', 'wf1'), ('4 - 3/8', 'wf2'),
    ],
    's4': [
        ('7/(-6)', 'ns1'), ('(-2)/(-5)', 'ns1'), ('1/(-9)', 'ns1'), ('(-6)/(-10)', 'ns2'), ('18/(-30)', 'ns2'),
        ('(-4)/18', 'ns2'), ('-3/4 * 1/2', 'nf1'), ('2/3 * (-1/7)', 'nf1'), ('-1/2 * (-5/7)', 'nf1'), ('-2/3 * (-6/7)', 'nf1'),
        ('-2/3 : 3/4', 'nf2'), ('5/8 : (-5/7)', 'nf2'), ('-5/9 : (-7/9)', 'nf2'), ('-1/8 + 3/8', 'nf3'), ('5/9 - 7/9', 'nf3'),
        ('-2/3 + (-2/3)', 'nf3'), ('3/4 - (-1/4)', 'nf3'), ('-2/5 + 2/3', 'nf4'), ('1/2 + (-3/10)', 'nf4'), ('-3/4 - 2/3', 'nf4'),
        ('5/9 - (-2/3)', 'nf4'), ('-6 * 5/6', 'nf5'), ('1/2 - 6', 'nf5'), ('2/3 * (-3/4) + 1/6', 'nf6'), ('5/6 - 2/3 * (-1/2)', 'nf6'),
    ],
    'mix': [
        ('2/5 = ?/15', 'eq1'), ('1/5 * 3/4', 'mu1'), ('5/8 + 4/8', 'as1'), ('(-15)/(-35)', 'ns2'), ('10/18', 'sm1'),
        ('rec(3/8)', 'rc1'), ('5/6 - 1/6', 'as3'), ('-3/4 * (-2/9)', 'nf1'), ('gcf(16, 24)', 'gc1'), ('2/3 * 9/5', 'mu2'),
        ('lcm(8, 10)', 'lc2'), ('4/5 * 10', 'fn1'), ('7/10 + 1/5', 'ad1'), ('-2/9 : 4/3', 'nf2'), ('24/30', 'sm2'),
        ('2/3 : 5/4', 'dv1'), ('1/4 + 4/5', 'ad2'), ('-7/10 + 3/10', 'nf3'), ('6/7 : 9/7', 'dv2'), ('5/8 - 3/10', 'ad5'),
        ('20/12', 'sm3'), ('6/5 : 4', 'dw1'), ('3 - 1/6', 'wf2'), ('10 : 5/6', 'dw2'), ('-5/8 - (-1/4)', 'nf4'),
    ],
}

# ---------------------------------------------------------------------------------------------------------
# FIND THE MISTAKE.  inj is (mistake key, which place it can happen, counted from 0); the page makes that one
# mistake and carries it down the chain.  choices are four mistake keys, the right one among them.
# The right choice is not the longest of the four more than once, and its place changes from item to item.
# The wrong line is not always the first one: it sits on line 1, 2 or 3.
# A problem here is an expression: the lines of a greatest common factor, a least common multiple or a
# reciprocal are not joined by equals signs, so those problems are not used.
# ---------------------------------------------------------------------------------------------------------
FIND = [
    {'src': '6 : 4/5', 'inj': ('noFlip', 0), 'skill': 'div', 'choices': ['flipFirst', 'noFlip', 'wholeBoth', 'keepDen']},
    {'src': '4 * 3/8', 'inj': ('wholeBoth', 0), 'skill': 'fracof', 'choices': ['wholeBoth', 'flipMul', 'addAcross', 'noFlip']},
    {'src': '3/5 + 1/4', 'inj': ('denOnly', 0), 'skill': 'addsub', 'choices': ['addAcross', 'wholeTop', 'denOnly', 'sumSign']},
    {'src': '1/4 + 2/5', 'inj': ('addAcross', 1), 'skill': 'addsub', 'choices': ['denOnly', 'keepDen', 'flipMul', 'addAcross']},
    {'src': '8 : (-2/3)', 'inj': ('prodSign', 0), 'skill': 'neg', 'choices': ['twoNeg', 'subNeg', 'prodSign', 'noFlip']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional).  Two stories for each skill tab, in the order of the tabs.  Each story leads to
# one problem; the card asks for its answer by name.
#   story    every number is in math marks and is a number of the problem, once each
#   setup    says how the story becomes the problem; its last formula is the problem as the page writes it
#   answer   names the answer first; any other number in it is a story number or the value of a formula in 'also'
#            (in 'also', v is the answer)
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'one',
    'items': [
        {'skill': 'simp', 'src': '18/24', 'label': 'Fraction answered correctly',
         'story': r'A quiz has $24$ questions, and Maya answers $18$ of them correctly. In simplest form, what fraction of the questions does she answer correctly?',
         'setup': r'The fraction is the number of correct answers over the number of questions: $\dfrac{18}{24}$.',
         'answer': r'Maya answers $\dfrac{3}{4}$ of the questions correctly.',
         'also': []},
        {'skill': 'equiv', 'src': '2/3 = ?/12', 'label': 'Number of slices',
         'story': r'A pizza is cut into $12$ equal slices, so each slice is one twelfth of the pizza. Ana and her friends eat $\dfrac{2}{3}$ of the pizza. How many slices do they eat?',
         'setup': r'Write $\dfrac{2}{3}$ as an equal fraction with the denominator $12$. Its numerator counts the slices: $\dfrac{2}{3} = \dfrac{?}{12}$.',
         'answer': r'They eat $8$ slices, because $\dfrac{2}{3}$ of the pizza is $\dfrac{8}{12}$ of it.',
         'also': ['F(v, 12)']},
        {'skill': 'fracof', 'src': '5/8 * 24', 'label': 'Water in the tank, in liters',
         'story': r'A water tank holds $24$ liters when it is full. Right now it is $\dfrac{5}{8}$ full. How many liters of water are in the tank?',
         'setup': r'The word "of" means multiplication: $\dfrac{5}{8}$ of $24$ is $\dfrac{5}{8} \cdot 24$.',
         'answer': r'The tank holds $15$ liters of water.',
         'also': []},
        {'skill': 'div', 'src': '6 : 3/4', 'label': 'Number of pieces',
         'story': r'A ribbon is $6$ meters long. It is cut into pieces that are each $\dfrac{3}{4}$ of a meter long. How many pieces are there?',
         'setup': r'The number of pieces is the whole length divided by the length of one piece: $6 \div \dfrac{3}{4}$.',
         'answer': r'There are $8$ pieces.',
         'also': []},
        {'skill': 'addsub', 'src': '3/4 + 2/3', 'label': 'Distance, in miles',
         'story': r'Lena walks $\dfrac{3}{4}$ of a mile to the library and then $\dfrac{2}{3}$ of a mile to the park. How far does she walk in all?',
         'setup': r'The two distances are added: $\dfrac{3}{4} + \dfrac{2}{3}$.',
         'answer': r'Lena walks $\dfrac{17}{12}$ miles in all.',
         'also': []},
        {'skill': 'whole', 'src': '2 - 3/4', 'label': 'Juice left, in liters',
         'story': r'A full pitcher holds $2$ liters of juice. At breakfast, $\dfrac{3}{4}$ of a liter is poured out. How much juice is left in the pitcher?',
         'setup': r'The amount poured out is subtracted from the full amount: $2 - \dfrac{3}{4}$.',
         'answer': r'There are $\dfrac{5}{4}$ liters of juice left.',
         'also': []},
        {'skill': 'neg', 'src': '-3/2 - 3/4', 'label': 'Height, in meters',
         'story': r'Heights at a lake are measured from the surface, so a height below the surface is negative. A diver is at $-\dfrac{3}{2}$ meters and then moves down another $\dfrac{3}{4}$ of a meter. '
                  r'What is the height of the diver now?',
         'setup': r'Moving down subtracts from the height: $-\dfrac{3}{2} - \dfrac{3}{4}$.',
         'answer': r'The diver is at $-\dfrac{9}{4}$ meters, which is $\dfrac{9}{4}$ meters below the surface.',
         'also': ['-v']},
        {'skill': 'neg', 'src': '4 * (-3/8)', 'label': 'Change in height, in inches',
         'story': r'While a candle burns, its height changes by $-\dfrac{3}{8}$ of an inch each hour. What is the change in its height after $4$ hours?',
         'setup': r'The same change happens $4$ times: $4 \cdot \left(-\dfrac{3}{8}\right)$.',
         'answer': r'The height changes by $-\dfrac{3}{2}$ inches, so the candle is $\dfrac{3}{2}$ inches shorter.',
         'also': ['-v']},
    ],
}

# Exit Ticket: ten mixed problems, answered together.  At least two come from each skill tab.
EXIT = [
    ('5/6 = ?/30', 'eq1'), ('28/35', 'sm2'), ('3/7 * 5/9', 'mu2'), ('3/7 * 21', 'fn1'), ('4/5 : 6/7', 'dv2'),
    ('1/5 + 2/3', 'ad2'), ('4/5 - 1/4', 'ad5'), ('4/(-6)', 'ns2'), ('-1/2 : 3/7', 'nf2'), ('-1/3 + (-2/5)', 'nf4'),
]

# Formulas of the text that are not statements to work out: a line with letters, and a fraction with a missing number.
FORMULAS = {
    r'y = -\dfrac{2}{3}x + \dfrac{5}{6}': 'given', r'y': 'given', r'x = \dfrac{3}{4}': 'given', r'x': 'given',
    r'\dfrac{3}{4} = \dfrac{?}{20}': 'given', r'\dfrac{2}{3} = \dfrac{?}{12}': 'given',
}

# What the lesson text says about its numbers: (left, right, how they compare, the words that say so).
# The comparison is True (equal), False (not equal), '<' or '>'.  The checker works both sides out, and it looks
# for the words in the lesson, so a changed sentence has to be checked again here.  Every formula of the lesson
# that is not a plain whole number is a side of at least one line.
IDENTITIES = [
    # See It
    (r'\dfrac{1}{2} + \dfrac{1}{4}', r'\dfrac{4}{8} + \dfrac{2}{8}', True, r'choose $\dfrac{1}{2} + \dfrac{1}{4}$ again and cut both bars into $8$ pieces'),
    # Skill 1
    (r'\dfrac{12}{1}', r'12', True, r'$\dfrac{12}{1}$ is $12$'),
    (r'\dfrac{12}{18}', r'\dfrac{6}{9}', True, r'$\dfrac{12}{18}$ is $\dfrac{6}{9}$, and then $\dfrac{2}{3}$'),
    (r'\dfrac{6}{9}', r'\dfrac{2}{3}', True, r'$\dfrac{12}{18}$ is $\dfrac{6}{9}$, and then $\dfrac{2}{3}$'),
    (r'\dfrac{7}{2}', r'1', '>', r'A fraction greater than $1$, such as $\dfrac{7}{2}$'),
    (r'2 + 9', r'11', True, r'add $9$ to both numbers and write $\dfrac{11}{12}$'),
    (r'3 + 9', r'12', True, r'add $9$ to both numbers and write $\dfrac{11}{12}$'),
    (r'\dfrac{11}{12}', r'\dfrac{2}{3}', False, r'Adding changes the amount: $\dfrac{11}{12}$ is almost a whole, and $\dfrac{2}{3}$ is not'),
    (r'\dfrac{11}{12}', r'\dfrac{2}{3}', '>', r'Adding changes the amount: $\dfrac{11}{12}$ is almost a whole, and $\dfrac{2}{3}$ is not'),
    (r'3 \cdot 4', r'12', True, r'The denominator was multiplied by $4$, so the numerator is multiplied by $4$ too'),
    (r'2 \cdot 4', r'8', True, r'The denominator was multiplied by $4$, so the numerator is multiplied by $4$ too'),
    (r'\dfrac{2}{3}', r'\dfrac{8}{12}', True, r'$\dfrac{2}{3}$ is $\dfrac{8}{12}$'),
    (r'\dfrac{3}{20}', r'\dfrac{3}{4}', '<', r'copying the numerator gives $\dfrac{3}{20}$, which is much less than $\dfrac{3}{4}$'),
    (r'4 \cdot 5', r'20', True, r'The denominator was multiplied by $5$, so the numerator is multiplied by $5$ as well'),
    (r'3 \cdot 5', r'15', True, r'The denominator was multiplied by $5$, so the numerator is multiplied by $5$ as well'),
    (r'\dfrac{3}{4}', r'\dfrac{15}{20}', True, r'$\dfrac{3}{4}$ is $\dfrac{15}{20}$'),
    (r'12 \div 2', r'6', True, r'Dividing the numerator and the denominator of $\dfrac{12}{18}$ by $2$ gives $\dfrac{6}{9}$'),
    (r'18 \div 2', r'9', True, r'Dividing the numerator and the denominator of $\dfrac{12}{18}$ by $2$ gives $\dfrac{6}{9}$'),
    (r'\dfrac{6}{9}', r'\dfrac{12}{18}', True, r'That fraction is equal to $\dfrac{12}{18}$'),
    (r'6 \div 3', r'2', True, r'but $3$ still divides both $6$ and $9$'),
    (r'9 \div 3', r'3', True, r'but $3$ still divides both $6$ and $9$'),
    (r'\dfrac{6 \div 3}{9 \div 3}', r'\dfrac{2}{3}', True, r'Dividing by $3$ gives $\dfrac{2}{3}$'),
    # Skill 2
    (r'\dfrac{4}{3}', r'1 \div \dfrac{3}{4}', True, r'the reciprocal of $\dfrac{3}{4}$ is $\dfrac{4}{3}$'),
    (r'6', r'\dfrac{6}{1}', True, r'$6$ is $\dfrac{6}{1}$'),
    (r'\dfrac{2}{3} \cdot 12', r'8', True, r'$\dfrac{2}{3}$ of $12$ is $\dfrac{2}{3} \cdot 12$'),
    (r'\dfrac{3}{8} \cdot \dfrac{3}{4}', r'\dfrac{9}{32}', True, r'multiplying straight across gives $\dfrac{9}{32}$'),
    (r'\dfrac{3}{8} \div \dfrac{3}{4}', r'\dfrac{9}{32}', False, r'In $\dfrac{3}{8} \div \dfrac{3}{4}$, multiplying straight across gives $\dfrac{9}{32}$'),
    (r'\dfrac{3}{8} \div \dfrac{3}{4}', r'\dfrac{3}{8} \cdot \dfrac{4}{3}', True, r'A division by a fraction is a multiplication by its reciprocal'),
    (r'3 \cdot 4', r'12', True, r'$\dfrac{3}{8} \cdot \dfrac{4}{3}$ is $\dfrac{12}{24}$'),
    (r'8 \cdot 3', r'24', True, r'$\dfrac{3}{8} \cdot \dfrac{4}{3}$ is $\dfrac{12}{24}$'),
    (r'\dfrac{12}{24}', r'\dfrac{1}{2}', True, r'$\dfrac{3}{8} \cdot \dfrac{4}{3}$ is $\dfrac{12}{24}$, which is $\dfrac{1}{2}$'),
    (r'6 \cdot \dfrac{2}{3}', r'\dfrac{12}{18}', False, r'$6 \cdot \dfrac{2}{3}$ is not $\dfrac{12}{18}$'),
    (r'\dfrac{12}{18}', r'\dfrac{2}{3}', True, r'That fraction simplifies back to $\dfrac{2}{3}$'),
    (r'6', r'\dfrac{6}{1}', True, r'The whole number $6$ is $\dfrac{6}{1}$'),
    (r'6 \cdot 2', r'12', True, r'$\dfrac{6}{1} \cdot \dfrac{2}{3}$ is $\dfrac{12}{3}$'),
    (r'1 \cdot 3', r'3', True, r'$\dfrac{6}{1} \cdot \dfrac{2}{3}$ is $\dfrac{12}{3}$'),
    (r'\dfrac{6}{1} \cdot \dfrac{2}{3}', r'\dfrac{12}{3}', True, r'$\dfrac{6}{1} \cdot \dfrac{2}{3}$ is $\dfrac{12}{3}$, which is $4$'),
    (r'\dfrac{12}{3}', r'4', True, r'$\dfrac{6}{1} \cdot \dfrac{2}{3}$ is $\dfrac{12}{3}$, which is $4$'),
    (r'3 \cdot 2', r'6', True, r'the product is $\dfrac{6}{36}$'),
    (r'4 \cdot 9', r'36', True, r'the product is $\dfrac{6}{36}$'),
    (r'\dfrac{3}{4} \cdot \dfrac{2}{9}', r'\dfrac{6}{36}', True, r'In $\dfrac{3}{4} \cdot \dfrac{2}{9}$ both fractions stay as they are: the product is $\dfrac{6}{36}$'),
    (r'\dfrac{6}{36}', r'\dfrac{1}{6}', True, r'the product is $\dfrac{6}{36}$, which is $\dfrac{1}{6}$'),
    (r'3 \cdot 9', r'27', True, r'Flipping the second fraction gives $\dfrac{3}{4} \cdot \dfrac{9}{2}$, which is $\dfrac{27}{8}$'),
    (r'4 \cdot 2', r'8', True, r'Flipping the second fraction gives $\dfrac{3}{4} \cdot \dfrac{9}{2}$, which is $\dfrac{27}{8}$'),
    (r'\dfrac{3}{4} \cdot \dfrac{9}{2}', r'\dfrac{27}{8}', True, r'Flipping the second fraction gives $\dfrac{3}{4} \cdot \dfrac{9}{2}$, which is $\dfrac{27}{8}$'),
    (r'\dfrac{27}{8}', r'\dfrac{1}{6}', False, r'which is $\dfrac{27}{8}$, a different number'),
    # Skill 3
    (r'2', r'\dfrac{2}{1}', True, r'so $2$ is $\dfrac{2}{1}$'),
    (r'2', r'\dfrac{10}{5}', True, r'with the denominator $5$ it is $\dfrac{10}{5}$'),
    (r'\dfrac{1 + 1}{2 + 3}', r'\dfrac{2}{5}', True, r'Working $\dfrac{1}{2} + \dfrac{1}{3}$ as $\dfrac{2}{5}$'),
    (r'\dfrac{1}{2} + \dfrac{1}{3}', r'\dfrac{2}{5}', False, r'Working $\dfrac{1}{2} + \dfrac{1}{3}$ as $\dfrac{2}{5}$'),
    (r'\dfrac{2}{5}', r'\dfrac{1}{2}', '<', r'The result is less than $\dfrac{1}{2}$, so it cannot be the sum'),
    (r'\dfrac{1}{2}', r'\dfrac{3}{6}', True, r'With the common denominator $6$, the sum is $\dfrac{3}{6} + \dfrac{2}{6}$'),
    (r'\dfrac{1}{3}', r'\dfrac{2}{6}', True, r'With the common denominator $6$, the sum is $\dfrac{3}{6} + \dfrac{2}{6}$'),
    (r'\dfrac{3}{6} + \dfrac{2}{6}', r'\dfrac{5}{6}', True, r'the sum is $\dfrac{3}{6} + \dfrac{2}{6}$, which is $\dfrac{5}{6}$'),
    (r'\dfrac{1}{2} + \dfrac{1}{3}', r'\dfrac{5}{6}', True, r'the sum is $\dfrac{3}{6} + \dfrac{2}{6}$, which is $\dfrac{5}{6}$'),
    (r'\dfrac{3}{4} + \dfrac{1}{6}', r'\dfrac{3}{12} + \dfrac{1}{12}', False, r'Rewriting $\dfrac{3}{4} + \dfrac{1}{6}$ as $\dfrac{3}{12} + \dfrac{1}{12}$ changes both amounts'),
    (r'\dfrac{1}{12}', r'\dfrac{1}{6}', False, r'Rewriting $\dfrac{3}{4} + \dfrac{1}{6}$ as $\dfrac{3}{12} + \dfrac{1}{12}$ changes both amounts'),
    (r'\dfrac{3}{12}', r'\dfrac{3}{4}', False, r'$\dfrac{3}{12}$ is not equal to $\dfrac{3}{4}$'),
    (r'4 \cdot 3', r'12', True, r'The denominator $4$ was multiplied by $3$, so the numerator is multiplied by $3$'),
    (r'3 \cdot 3', r'9', True, r'The denominator $4$ was multiplied by $3$, so the numerator is multiplied by $3$'),
    (r'\dfrac{3}{4}', r'\dfrac{9}{12}', True, r'$\dfrac{3}{4}$ is $\dfrac{9}{12}$'),
    (r'\dfrac{1}{6}', r'\dfrac{2}{12}', True, r'In the same way, $\dfrac{1}{6}$ is $\dfrac{2}{12}$'),
    (r'\dfrac{3}{4} + 2', r'\dfrac{5}{4}', False, r'$\dfrac{3}{4} + 2$ is not $\dfrac{5}{4}$'),
    (r'2', r'\dfrac{8}{4}', True, r'The whole number $2$ is $\dfrac{8}{4}$'),
    (r'\dfrac{3}{4} + 2', r'\dfrac{3}{4} + \dfrac{8}{4}', True, r'so the sum is $\dfrac{3}{4} + \dfrac{8}{4}$'),
    (r'\dfrac{3}{4} + \dfrac{8}{4}', r'\dfrac{11}{4}', True, r'so the sum is $\dfrac{3}{4} + \dfrac{8}{4}$, which is $\dfrac{11}{4}$'),
    # Skill 4
    (r'-\dfrac{3}{4}', r'\dfrac{-3}{4}', True, r'So $-\dfrac{3}{4}$, $\dfrac{-3}{4}$ and $\dfrac{3}{-4}$ are three ways to write the same number'),
    (r'-\dfrac{3}{4}', r'\dfrac{3}{-4}', True, r'So $-\dfrac{3}{4}$, $\dfrac{-3}{4}$ and $\dfrac{3}{-4}$ are three ways to write the same number'),
    (r'\dfrac{-3}{-4}', r'\dfrac{3}{4}', True, r'$\dfrac{-3}{-4}$ is $\dfrac{3}{4}$'),
    (r'-\dfrac{2}{3}', r'\dfrac{-2}{3}', True, r'so $-\dfrac{2}{3}$ is worked as $\dfrac{-2}{3}$'),
    (r'-\dfrac{4}{3}', r'1 \div \left(-\dfrac{3}{4}\right)', True, r'the reciprocal of $-\dfrac{3}{4}$ is $-\dfrac{4}{3}$'),
    (r'\dfrac{-6}{-8}', r'\dfrac{6}{8}', True, r'$\dfrac{-6}{-8}$ is $\dfrac{6}{8}$, which is $\dfrac{3}{4}$'),
    (r'\dfrac{6}{8}', r'\dfrac{3}{4}', True, r'$\dfrac{-6}{-8}$ is $\dfrac{6}{8}$, which is $\dfrac{3}{4}$'),
    (r'\dfrac{-6}{-8}', r'-\dfrac{3}{4}', False, r'Keeping one of the signs gives $-\dfrac{3}{4}$, the opposite number'),
    (r'-1 + (-2)', r'-3', True, r'the numerators are $-1$ and $-2$. Their sum is $-3$'),
    (r'-\dfrac{1}{4} + \left(-\dfrac{2}{4}\right)', r'-\dfrac{3}{4}', True, r'Their sum is $-3$, so the result is $-\dfrac{3}{4}$'),
    (r'\dfrac{1}{2} - \left(-\dfrac{2}{5}\right)', r'\dfrac{1}{2} - \dfrac{2}{5}', False, r'$\dfrac{1}{2} - \left(-\dfrac{2}{5}\right)$ is not $\dfrac{1}{2} - \dfrac{2}{5}$'),
    (r'\dfrac{1}{2} - \left(-\dfrac{2}{5}\right)', r'\dfrac{1}{2} + \dfrac{2}{5}', True, r'so the expression is $\dfrac{1}{2} + \dfrac{2}{5}$'),
    (r'\dfrac{1}{2} + \dfrac{2}{5}', r'\dfrac{9}{10}', True, r'so the expression is $\dfrac{1}{2} + \dfrac{2}{5}$, which is $\dfrac{9}{10}$'),
]

# Sentences that say how a sign comes out: (words of the sentence, the case they speak of, True for a rule and
# False for a mistake the text shows).  The checker works the case out over many numbers and compares the result
# with the last "positive" or "negative" of the words.  It also looks for the words in the lesson, so a changed
# sentence has to be checked again here, and a new sentence of this kind has to be added.
#   'frac --'  a negative numerator over a negative denominator     'frac one'  one negative number in a division
#   'muldiv even' / 'muldiv odd'  fractions multiplied or divided, by how many of them are negative
#   'muldiv --'  two negative fractions multiplied or divided       'mul --'  two negative whole numbers multiplied
#   'add --'   two negative fractions added       'value ...'  the value of one number or problem       'none'  no rule is stated
SIGN_RULES = [
    (r'The number with the larger size, $-8$, is negative', 'value -8', True),
    ('Both numbers are negative', 'none', True),
    ('so the product is positive', 'mul --', True),
    ('one negative number in a division gives a negative result', 'frac one', True),
    ('One negative sign makes the fraction negative', 'frac one', True),
    ('and two make it positive', 'frac --', True),
    ('an even count gives a positive result', 'muldiv even', True),
    ('an odd count gives a negative result', 'muldiv odd', True),
    ('a negative number is divided by a negative number, so the result is positive', 'frac --', True),
    ('Two of them make a positive fraction', 'frac --', True),
    ('Two negative fractions are added and the sum comes out positive', 'add --', False),
    ('Two negatives make a positive', 'muldiv --', True),
    ('When two negatives are added, the sum is negative', 'add --', True),
    ('a height below the surface is negative', 'none', True),
    ('Two negatives were added and the sum came out positive', 'add --', False),
    ('When you add them, the sum is negative', 'add --', True),
]
