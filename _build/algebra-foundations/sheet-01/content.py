# -*- coding: utf-8 -*-
"""Algebra Foundations 1: Signed Numbers and Order of Operations.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  Problems are written in the short text
form that shell/signed.js reads, for example '8 - 2(3 - 5)' or '(-3)^2 - 4(2)(-5)'; the page works out the
steps, the answer and the answers that common mistakes produce from that text, and ../verify_signed.py
checks all of it with its own reader, exact arithmetic and sympy.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 1,
    'storage': 'lcc:algebra-foundations-1',        # the browser storage key for a student's answers
    'kinds': ['signed'],                           # the problem model this sheet loads from shell/
    'figure': 'numberline.js',                     # the See It figure, in this folder
    'next': 2,
    'leads': [],
    'description': 'Add, subtract, multiply and divide negative numbers, tell -3 squared from (-3) squared, '
                   'and work an expression out in the right order, one operation per line.',
    'exit_bar': 9,
    'exit_mode': 'one',                            # every Exit Ticket answer is a number
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Add, subtract, multiply and divide negative numbers, tell -3 squared from (-3) squared, and use the '
                   'order of operations. Each skill has a worked example with one operation per line, then 25 practice '
                   'problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'pre-algebra', 'algebra 1', 'signed numbers', 'negative numbers', 'integers',
             'adding negatives', 'subtracting negatives', 'adding the opposite', 'multiplying negatives', 'dividing negatives',
             'exponents', 'powers of negative numbers', 'order of operations', 'PEMDAS', 'parentheses', 'fraction bar',
             'number line', 'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json): the
# thirteen micro-skills it lists under Algebra Foundations 1, and two Foundations skills the opening check uses.
# Mistake ids follow the shared tagging guide (/mnt/project-files/diagnostic-platform/mistakes.json, version 1).
# Three ids are new with this sheet and are proposed to the list in the sheet's tag file: they are marked NEW.
# To change an id, change it here and rebuild.
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key         id                                      short name                                  tab    sheet that teaches it (None: this one, or no sheet)
    ('opp',      'opposite-of-a-number',                 'The opposite of a number',                  's1',  None),
    ('add',      'add-signed-numbers',                   'Adding a positive and a negative, or two negatives', 's1', None),
    ('sub',      'subtract-signed-numbers',              'Subtracting by adding the opposite',        's1',  None),
    ('subneg',   'subtract-a-negative',                  'Subtracting a negative',                    's1',  None),
    ('chain',    'add-subtract-signed-numbers',          'Adding and subtracting several numbers',    's1',  None),
    ('muldiv',   'multiply-divide-signed-numbers',       'Multiplying and dividing negatives',        's2',  None),
    ('several',  'sign-of-product-several-negatives',    'The sign of a product of several numbers',  's2',  None),
    ('power',    'exponent-as-repeated-multiplication',  'A power as repeated multiplication',        's3',  None),
    ('negbase',  'negative-base-powers',                 'Powers of negative numbers',                's3',  None),
    ('group',    'order-of-operations-grouping-first',   'Parentheses and fraction bars first',       's4',  None),
    ('powfirst', 'order-of-operations-powers-first',     'Powers before multiplying and dividing',    's4',  None),
    ('ltr',      'order-of-operations-left-to-right',    'Working from left to right',                's4',  None),
    ('order',    'order-of-operations',                  'Order of operations, every step',           's4',  None),
    ('line',     'number-line-order',                    'Numbers on a number line',                  None,  None),
    ('abs',      'absolute-value-of-a-number',           'Distance from zero',                        None,  None),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'subNeg':   ('signs.subtract-negative', 'A subtracted negative was worked as a plain subtraction.',
                 'Check each subtraction of a negative. Subtracting a negative adds.'),
    'sumSign':  ('signs.sum-of-signed-numbers', 'A positive and a negative were added, and the sign or the size of the sum is off.',
                 'Check the sum on a number line. Start at the first number and move by the second.'),
    'twoNeg':   ('signs.two-negatives-added-as-positive', 'Two negatives were added and the sum came out positive.',          # NEW
                 'Check which rule you used. Two negatives make a positive when you multiply or divide. When you add them, the sum is negative.'),
    'prodSign': ('signs.product-sign', 'The sign of a product or a quotient was reversed.',
                 'Check the sign by counting the negatives. An even count gives a positive result.'),
    'negPow':   ('signs.negative-base-power', 'The negative sign was put into the base, or left out of it.',
                 'Check for parentheses. In $(-3)^2$ the negative is squared too, and in $-3^2$ it is not.'),
    'powMul':   ('concept.exponent-as-multiplier', 'The base was multiplied by the exponent.',                              # NEW
                 'Check what the exponent counts. It tells how many copies of the base are multiplied together.'),
    'order':    ('procedure.order-of-operations', 'The operations were done in a different order.',
                 'Check the order: parentheses, powers, multiplication and division, then addition and subtraction.'),
    'opposite': ('signs', 'The sign is the opposite of what it should be.',
                 'Check the signs in each line.'),
    'lineSize': ('concept.negative-order-by-size', 'The negative number with the larger size was read as the greater one.',  # NEW
                 'Check the positions on a number line. The greater number is the one further to the right.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# The mistake ids above that are not in the shared list yet.  The sheet's tag file proposes them (new_mistakes),
# and the diagnostic thread merges them; take an id out of this list once it is in mistakes.json.
NEW_MISTAKES = ['signs.two-negatives-added-as-positive', 'concept.exponent-as-multiplier', 'concept.negative-order-by-size']

# How the tag file proposes each of them to the shared list: id: (label, what happened).  The "Check ..." line is the one in the table above.
NEW_MISTAKE_TEXT = {
    'signs.two-negatives-added-as-positive': ('Added two negatives and got a positive',
        'Two negative numbers were added and the sum was given as positive, as if the rule for multiplying two negatives applied.'),
    'concept.exponent-as-multiplier': ('Multiplied the base by the exponent',
        'A power was worked as the base times the exponent, so 3^2 came out as 6.'),
    'concept.negative-order-by-size': ('Ordered negative numbers by size',
        'Of two negative numbers, the one further from zero was taken as the greater one.'),
}

# Which skill a problem pattern practices (patterns are named in shell/signed_gen.js; the first two letters decide).
PATTERN_SKILL = {'op': 'opp', 'ad': 'add', 'sb': 'sub', 'sn': 'subneg', 'ch': 'chain', 'md': 'muldiv', 'sv': 'several',
                 'ex': 'power', 'nb': 'negbase', 'og': 'group', 'ow': 'powfirst', 'ol': 'ltr', 'oo': 'order'}

# Lines of the shared Practice and Check tabs that this sheet words its own way: it has expressions, not equations.
TEXT = {
    'practice_format': 'Every answer on this sheet is a whole number, such as 12, or a negative whole number, such as -7. '
                       'The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'find_intro': 'Each worked problem below has one line that does not follow from the line above it. Tap that line, then choose what went wrong. '
                  'The lines after it follow from the mistake, so look for the first line that is off.',
    'faded_intro': 'Each example below is partly worked. Fill in the missing numbers, one line at a time.',
    'word_intro': 'This tab is optional. Each problem is a short story that leads to an expression like the ones on this sheet.',
    'word_how': 'Write an expression for the story and find its value on paper, one operation per line. Then enter your answer. '
                'There is no time limit. If an answer is not right, the steps show one way to write the expression and work it out.',
    'word_format': 'Enter the number only, without its unit. Type the negative sign when the answer is negative.',
}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'In a later algebra course, the quadratic formula has the expression $b^2 - 4ac$ inside it. '
        r'For the equation $2x^2 - 3x - 5 = 0$, the numbers are $a = 2$, $b = -3$ and $c = -5$, so the expression becomes $(-3)^2 - 4(2)(-5)$. '
        r'Finding its value takes no new algebra. It takes the skills on this sheet, and each line below is marked with the skill that teaches it.',
    ],
    'src': '(-3)^2 - 4(2)(-5)',
    # which skill each kind of move is marked with
    'marks': {'pow': 'negbase', 'mul': 'muldiv', 'opp': 'subneg', 'add': 'add'},
    'after': r'The value is $49$. The order of the lines is a skill too: the power first, then the multiplications, then the subtraction. '
             r'Formulas in physics, chemistry and statistics ask for the same care with signs and with order.',
    'check_title': 'Before You Start',
    'check_intro': 'This is the first sheet in the series, so these three questions are about the number line, which the whole sheet builds on. '
                   'There is no time limit.',
}

# The three opening questions have a plain number answer.  'check' says what the question asks, so the checker
# can work the answer out on its own:  ('move', start, change)   ('distance', number)   ('greater', a, b)
PREREQ = [
    {'kind': 'num', 'tex': r'\text{start at } 2, \ \text{move left } 5', 'skill': 'line',
     'prompt': 'A dot starts at $2$ on a number line and moves $5$ units to the left. Type the number where it lands.',
     'check': ('move', 2, -5), 'answer': '2 - 5', 'wrongs': [('opposite', '5 - 2')],
     'steps': [r'Moving left makes a number smaller. Count $5$ units to the left of $2$: the dot passes $1$, $0$, $-1$ and $-2$, and lands on $-3$.']},
    {'kind': 'num', 'tex': r'-6', 'skill': 'abs',
     'prompt': 'How many units is this number from $0$ on a number line?',
     'check': ('distance', -6), 'answer': '6', 'wrongs': [('opposite', '-6')],
     'steps': [r'A distance is never negative. From $-6$ it takes $6$ units to reach $0$.',
               r'This distance is called the size of the number. The size of $-6$ is $6$.']},
    {'kind': 'num', 'tex': r'-9 \qquad {-4}', 'skill': 'line',
     'prompt': 'Type the greater of these two numbers.',
     'check': ('greater', -9, -4), 'answer': '-4', 'wrongs': [('lineSize', '-9')],
     'steps': [r'On a number line, the greater number is the one further to the right.',
               r'$-4$ is to the right of $-9$, so $-4$ is greater, even though $-9$ has the larger size.']},
]

SEE = {
    'title': 'See It: Jumps on a Number Line',
    'intro': 'Adding and subtracting are movements on a number line. The dot starts at the first number, '
             'and each operation is a jump to the left or to the right.',
    'howto': 'Choose a line of numbers. Drag the dot to where you think the next jump lands, or tap that number on the line. '
             'You can also move the dot one step at a time with the buttons and then press Land here. '
             'The figure tells you whether the landing is the one the operation gives, and each finished jump is written under the line. '
             'If you are not sure about a jump, press Show this jump.',
    'presets': ['-3 + 7', '5 - 8', '-6 + (-3)', '4 - (-3)', '-2 - 4', '-3 + 7 - (-2)'],
    'try': 'Work through all six. Before each jump, say which way the dot will move and how far. '
           'Then compare $5 - 8$ with $4 - (-3)$: both are subtractions, and the dot moves in opposite directions.',
    'idea': 'Adding a positive number moves right, adding a negative number moves left, and subtracting a number moves the same way as adding its opposite.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, 'L', place): the step number in the chain (from 0) and the place of a number in that line
# (from 0, counting every number, sign and parenthesis; tools/show_signed.js prints the places).  A blank sits
# on a number the move of its line produced.  An item may name its own skill; otherwise it has the tab's.
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'chain', 'title': 'Skill 1: Add and Subtract Negatives', 'short': 'Add and Subtract',
        'intro': r'The size of a number is its distance from zero, so the size of $-7$ is $7$ and the size of $7$ is $7$. '
                 r'Two rules cover the additions on this sheet, and one move turns each subtraction into an addition.',
        'steps': [
            r'Rewrite each subtraction as adding the opposite: $5 - 8$ becomes $5 + (-8)$, and $4 - (-3)$ becomes $4 + 3$.',
            'To add two numbers with the same sign, add their sizes and keep that sign.',
            'To add two numbers with different signs, subtract the smaller size from the larger size. Keep the sign of the number with the larger size.',
            'With more than two numbers, add from left to right.',
        ],
        'note': r'A subtraction of whole numbers that stays at zero or above, such as $8 - 5$, can be done directly. '
                r'The opposite of a negative number is positive, so $-(-5)$ is $5$.',
        'worked': [{'label': 'Worked example', 'src': '-3 + 7 - (-2)'}],
        'mistakes': [
            ('A subtracted negative is worked as a plain subtraction.',
             r'In $4 - (-3)$, the two signs side by side are easy to read as one. Working it as $4 - 3$ gives $1$. '
             r'Subtracting $-3$ is the same as adding $3$, so the value is $4 + 3$, which is $7$.',
             r'Rewrite the subtraction as adding the opposite before you compute anything.'),
            ('A positive and a negative are added like two positives.',
             r'In $-3 + 7$, adding the sizes gives $10$. The signs differ, so the sizes are subtracted instead: $7 - 3$ is $4$. '
             r'The number with the larger size, $7$, is positive, so the sum is $4$.',
             r'Picture the number line. Start at $-3$ and move $7$ to the right: the jump crosses zero and lands on $4$.'),
            ('Two negatives are added and the sum comes out positive.',
             r'"Two negatives make a positive" is a rule for multiplying and dividing. It does not apply to adding: '
             r'$-6 + (-3)$ starts at $-6$, moves $3$ further left and lands on $-9$.',
             r'Name the operation first. When two negatives are added, the sum is negative.'),
        ],
        'faded': [
            {'src': '-8 + 3 - (-6)', 'blanks': [(0, 'L', 4), (1, 'L', 0), (2, 'L', 0)]},
            {'src': '6 - 11 - 4', 'blanks': [(0, 'L', 3), (0, 'L', 7), (1, 'L', 0), (2, 'L', 0)]},
        ],
        'quick': [                                 # eight, from one addition to a line of three numbers
            {'src': '-4 + 9', 'skill': 'add', 'blanks': [(0, 'L', 0)]},
            {'src': '6 + (-10)', 'skill': 'add', 'blanks': [(0, 'L', 0)]},
            {'src': '-7 + (-5)', 'skill': 'add', 'blanks': [(0, 'L', 0)]},
            {'src': '3 - 8', 'skill': 'sub', 'blanks': [(0, 'L', 3), (1, 'L', 0)]},
            {'src': '-2 - 6', 'skill': 'sub', 'blanks': [(0, 'L', 3), (1, 'L', 0)]},
            {'src': '5 - (-4)', 'skill': 'subneg', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': '-(-6) + (-9)', 'skill': 'opp', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
            {'src': '-5 - (-9) + 3', 'blanks': [(0, 'L', 2), (1, 'L', 0), (2, 'L', 0)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'several', 'title': 'Skill 2: Multiply and Divide Negatives', 'short': 'Multiply and Divide',
        'intro': 'For a multiplication or a division, find the size and the sign separately. '
                 'The size comes from the facts you already know. The sign depends only on how many of the numbers are negative.',
        'steps': [
            'Multiply or divide the sizes.',
            'Two numbers with the same sign give a positive result. Two numbers with different signs give a negative result.',
            'With more than two numbers, work from left to right, one multiplication or division per line.',
            'Check the sign at the end by counting the negatives: an even count gives a positive result, and an odd count gives a negative result.',
        ],
        'note': r'Parentheses side by side mean multiplication, so $(-2)(3)$ is $-2 \cdot 3$. '
                r'A fraction bar means division, so $\dfrac{-12}{3}$ is $-12 \div 3$.',
        'worked': [{'label': 'Worked example', 'src': '(-2)(3)(-4)'}],
        'mistakes': [
            ('Two negatives are given a negative product.',
             r'In $(-4)(-5)$ the signs match, so the product is positive: $(-4)(-5)$ is $20$. Writing $-20$ keeps a negative sign that the second negative has already reversed.',
             r'Count the negatives before you write the sign. Two negatives give a positive product.'),
            ('A division is not given the sign a multiplication would get.',
             r'Division follows the same sign rule as multiplication. In $24 \div (-6)$ the signs differ, so the quotient is negative: $24 \div (-6)$ is $-4$.',
             r'Use one sign rule for both operations: same signs give a positive result, and different signs give a negative result.'),
            ('The sign of a long product is guessed.',
             r'In $(-2)(-3)(-5)$ there are three negatives. Three is an odd count, so the product is negative: $(-2)(-3)(-5)$ is $-30$.',
             r'Count the negatives. An even count gives a positive result, and an odd count gives a negative result.'),
        ],
        'faded': [
            {'src': '(-3)(-4)(2)', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
            {'src': '-48 / 6 * (-2)', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
        ],
        'quick': [
            {'src': '-6 * 7', 'skill': 'muldiv', 'blanks': [(0, 'L', 0)]},
            {'src': '(-8)(-5)', 'skill': 'muldiv', 'blanks': [(0, 'L', 0)]},
            {'src': '-45 / 9', 'skill': 'muldiv', 'blanks': [(0, 'L', 0)]},
            {'src': '-56 / (-8)', 'skill': 'muldiv', 'blanks': [(0, 'L', 0)]},
            {'src': 'frac(36, -4)', 'skill': 'muldiv', 'blanks': [(0, 'L', 0)]},
            {'src': '(-2)(5)(-3)', 'blanks': [(0, 'L', 1), (1, 'L', 0)]},
            {'src': '(-1)(-4)(-2)(3)', 'blanks': [(0, 'L', 0), (1, 'L', 0), (2, 'L', 0)]},
            {'src': '-30 / (-5) * (-4)', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'negbase', 'title': 'Skill 3: Powers of Negatives', 'short': 'Powers of Negatives',
        'intro': r'An exponent tells how many copies of the base are multiplied together. The base is only what the exponent touches: '
                 r'a number, or everything inside a pair of parentheses. That is why $-3^2$ and $(-3)^2$ are different numbers.',
        'steps': [
            'Find the base. Without parentheses, the base is the number alone, and a negative sign in front is not part of it.',
            'Write the power as a multiplication. The exponent counts the copies of the base.',
            'Multiply. A negative base gives a positive result for an even exponent and a negative result for an odd exponent.',
            'Put back a negative sign that was waiting in front of the power.',
        ],
        'note': r'It helps to read the two forms aloud. $-3^2$ is "the opposite of $3$ squared", and $(-3)^2$ is "negative $3$, squared".',
        'worked': [{'label': 'Worked example: no parentheses', 'src': '-3^2'},
                   {'label': 'Worked example: parentheses', 'src': '(-3)^2'},
                   {'label': 'Worked example: an odd exponent', 'src': '(-2)^3'}],
        'mistakes': [
            ('The negative sign is squared when it is outside the base.',
             r'$-5^2$ is $-25$. The exponent touches $5$ only, so the power is $5 \cdot 5$, and the negative sign is put back afterward. '
             r'The answer $25$ belongs to $(-5)^2$, where the parentheses put the negative sign inside the base.',
             r'Look for parentheses around the negative number. With no parentheses, the sign waits outside the power.'),
            ('The base is multiplied by the exponent.',
             r'$2^3$ means $2 \cdot 2 \cdot 2$, which is $8$. Multiplying the base by the exponent gives $2 \cdot 3$, which is $6$, a different number.',
             r'Write out the copies of the base, then multiply them.'),
            ('An odd power of a negative number is made positive.',
             r'$(-2)^3$ means $(-2)(-2)(-2)$. Three negatives give a negative product, so $(-2)^3$ is $-8$.',
             r'Count the copies of the negative base. An odd count gives a negative result.'),
        ],
        'faded': [
            {'src': '-5^2 + (-4)^2', 'blanks': [(0, 'L', 0), (1, 'L', 2), (2, 'L', 0)]},
            {'src': '3(-2)^3', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
        ],
        'quick': [
            {'src': '2^5', 'skill': 'power', 'blanks': [(0, 'L', 0)]},
            {'src': '-6^2', 'blanks': [(0, 'L', 0)]},
            {'src': '(-6)^2', 'blanks': [(0, 'L', 0)]},
            {'src': '(-10)^3', 'blanks': [(0, 'L', 0)]},
            {'src': '-2^3', 'blanks': [(0, 'L', 0)]},
            {'src': '(-1)^4', 'blanks': [(0, 'L', 0)]},
            {'src': '-3^2 + (-5)^2', 'blanks': [(0, 'L', 0), (1, 'L', 2), (2, 'L', 0)]},
            {'src': '2(-5)^2', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
        ],
    },
    {
        'tab': 's4', 'skill': 'order', 'title': 'Skill 4: Order of Operations', 'short': 'Order of Operations',
        'intro': 'When an expression has several operations, everyone has to do them in the same order to reach the same value. '
                 'The order has four levels. Inside a level, work from left to right.',
        'steps': [
            'Grouping: work inside parentheses first. A fraction bar groups its top and its bottom.',
            'Powers.',
            'Multiplication and division, from left to right.',
            'Addition and subtraction, from left to right.',
        ],
        'note': 'Multiplication and division share a level, so neither one comes first: the one on the left does. '
                'Addition and subtraction share a level in the same way.',
        'worked': [{'label': 'Worked example', 'src': '20 - 3(2 - 4)^2'},
                   {'label': 'Worked example: a fraction bar', 'src': 'frac(6 + 3 * 4, 2 - 5)'}],
        'mistakes': [
            ('Working from left to right through a multiplication.',
             r'In $3 + 4 \cdot 2$, adding first gives $7 \cdot 2$, which is $14$. Multiplication comes before addition, so the expression is $3 + 8$, which is $11$.',
             r'Before each line, look for the operation on the highest level that is still left.'),
            ('Multiplying before a power.',
             r'In $2 \cdot 3^2$, multiplying first gives $6^2$, which is $36$. The power comes first, so the expression is $2 \cdot 9$, which is $18$.',
             r'Work out each power before the multiplication or division next to it.'),
            ('Doing a multiplication before the division to its left.',
             r'In $24 \div 4 \cdot 2$, the division is on the left, so it goes first: $6 \cdot 2$ is $12$. Multiplying first gives $24 \div 8$, which is $3$.',
             r'Inside a level, go from left to right. The same holds for addition and subtraction: $10 - 4 + 3$ is $6 + 3$, which is $9$.'),
        ],
        'faded': [
            {'src': '7 - 2 * 5', 'skill': 'ltr', 'blanks': [(0, 'L', 2), (1, 'L', 3), (2, 'L', 0)]},
            {'src': '4(3 - 6) + 5^2', 'blanks': [(0, 'L', 5), (1, 'L', 2), (2, 'L', 5), (3, 'L', 0), (4, 'L', 0)]},
        ],
        'quick': [
            {'src': '6 + 3 * 4', 'skill': 'ltr', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': '20 / 5 * 2', 'skill': 'ltr', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
            {'src': '11 - 6 + 2', 'skill': 'ltr', 'blanks': [(0, 'L', 0), (1, 'L', 0)]},
            {'src': '3 * 2^3', 'skill': 'powfirst', 'blanks': [(0, 'L', 2), (1, 'L', 0)]},
            {'src': '12 - 2 * 3^2', 'skill': 'powfirst', 'blanks': [(0, 'L', 4), (1, 'L', 2), (2, 'L', 3), (3, 'L', 0)]},
            {'src': '2(4 - 9)', 'skill': 'group', 'blanks': [(0, 'L', 5), (1, 'L', 2), (2, 'L', 0)]},
            {'src': '(3 - 5)^2 + 1', 'skill': 'group', 'blanks': [(0, 'L', 4), (1, 'L', 1), (2, 'L', 0), (3, 'L', 0)]},
            {'src': '(-2)^2 - 4(1)(-3)', 'blanks': [(0, 'L', 0), (1, 'L', 2), (2, 'L', 3), (3, 'L', 2), (4, 'L', 0)]},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/signed_gen.js
# that produces problems of the same kind, used for "Try a similar one" and More Practice.
# mode 'one': the answer is a number.
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'Add and Subtract Negatives', 'one'),
    ('s2', 'Skill 2', 'Multiply and Divide Negatives', 'one'),
    ('s3', 'Skill 3', 'Powers of Negatives', 'one'),
    ('s4', 'Skill 4', 'Order of Operations', 'one'),
    ('mix', 'Mixed', 'Mixed Practice', 'one'),
]
SETS = {
    's1': [
        ('-(-9)', 'op1'), ('-5 + 10', 'ad1'), ('-11 + 7', 'ad1'), ('9 + (-4)', 'ad2'), ('3 + (-9)', 'ad2'),
        ('-6 + (-2)', 'ad3'), ('-13 + (-8)', 'ad3'), ('4 - 9', 'sb1'), ('7 - 10', 'sb1'), ('6 - 18', 'sb1'),
        ('-4 - 6', 'sb2'), ('-9 - 5', 'sb2'), ('8 - (-3)', 'sn1'), ('2 - (-12)', 'sn1'), ('10 - (-10)', 'sn1'),
        ('-5 - (-3)', 'sn2'), ('-6 - (-10)', 'sn2'), ('-(-2) + 11', 'op2'), ('-(-3) + (-8)', 'op2'), ('8 + (-2) - 11', 'ch1'),
        ('7 - (-2) - 5', 'ch1'), ('-3 - (-9) + 3', 'ch1'), ('-12 - 6 + (-5)', 'ch1'), ('2 - (-2) - 1 - 8', 'ch2'), ('-9 + (-4) - (-9) - 6', 'ch2'),
    ],
    's2': [
        ('-2 * 9', 'md1'), ('6(-2)', 'md1'), ('(-8)(5)', 'md1'), ('10 * (-5)', 'md1'), ('3(-12)', 'md1'),
        ('-3 * (-4)', 'md2'), ('(-5)(-10)', 'md2'), ('(-9)(-7)', 'md2'), ('-8 * (-12)', 'md2'), ('-54 / 9', 'md3'),
        ('12 / (-2)', 'md3'), ('frac(-35, 5)', 'md3'), ('frac(24, -4)', 'md3'), ('-40 / (-5)', 'md4'), ('-81 / (-9)', 'md4'),
        ('frac(-72, -6)', 'md4'), ('2(-5)(-3)', 'sv1'), ('(-2)(4)(-4)', 'sv1'), ('-5 * (-2) * (-3)', 'sv1'), ('(-2)(-6)(-6)', 'sv1'),
        ('-6 * 3 / 2', 'sv3'), ('24 / (-6) * 6', 'sv3'), ('-27 / (-9) * (-5)', 'sv3'), ('2(-4)(2)(-3)', 'sv2'), ('(-1)(-3)(3)(-5)', 'sv2'),
    ],
    's3': [
        ('2^3', 'ex1'), ('7^2', 'ex1'), ('3^4', 'ex1'), ('10^3', 'ex1'), ('-4^2', 'nb1'),
        ('-9^2', 'nb1'), ('-1^4', 'nb1'), ('-2^6', 'nb1'), ('(-7)^2', 'nb2'), ('(-10)^2', 'nb2'),
        ('(-3)^4', 'nb2'), ('(-1)^2', 'nb2'), ('(-3)^3', 'nb3'), ('(-5)^3', 'nb3'), ('(-2)^5', 'nb3'),
        ('-4^3', 'nb4'), ('-1^5', 'nb4'), ('5(-2)^2', 'nb6'), ('2 * (-3)^3', 'nb6'), ('-3^2 * 4', 'nb6'),
        ('-6^2 + (-2)^2', 'nb5'), ('(-5)^2 - 3^2', 'nb5'), ('(-2)^3 + 4^2', 'nb5'), ('-2^2 - (-7)^2', 'nb5'), ('(-4)^2 + (-3)^3', 'nb5'),
    ],
    's4': [
        ('15 + 4 * 7', 'ol1'), ('20 - 3 * 4', 'ol1'), ('9 + 24 / 6', 'ol1'), ('3 - 6 * 7', 'ol1'), ('42 / 6 * 5', 'ol2'),
        ('4 * 9 / 6', 'ol2'), ('17 - 9 + 5', 'ol2'), ('8 * 3^2', 'ow1'), ('30 - 5^2', 'ow1'), ('48 / 4^2', 'ow1'),
        ('8(8 - 1)', 'og1'), ('(5 - 8) * 8', 'og1'), ('(8 + 2)(3 - 9)', 'og1'), ('7 * 3 - 9 * 7', 'ol3'), ('28 / 4 + 9 * 8', 'ol3'),
        ('14 - 3 * 2^2', 'ow2'), ('5 * 4^2 - 21', 'ow2'), ('11 - 4(2 + 6)', 'og2'), ('6 + 5(4 - 6)', 'og2'), ('frac(26 - 2, 5 - 1)', 'og3'),
        ('frac(6 * 8, 3 + 5)', 'og3'), ('8 - (7 - 1)^2', 'og4'), ('(-5)^2 - 4(2)(2)', 'oo1'), ('12 - 2(3 - 9)^2', 'oo2'), ('4(3 - 4) - 5(5 - 7)', 'oo5'),
    ],
    'mix': [
        ('-8 + 13', 'ad1'), ('(-7)(-6)', 'md2'), ('-8^2', 'nb1'), ('18 + 9 * 2', 'ol1'), ('2 - 13', 'sb1'),
        ('80 / (-8)', 'md3'), ('(-12)^2', 'nb2'), ('2 * 5^2', 'ow1'), ('-11 - (-4)', 'sn2'), ('(-6)(4)(-2)', 'sv1'),
        ('-5^3', 'nb4'), ('3(4 - 9)', 'og1'), ('11 - 9 + (-4)', 'ch1'), ('16 * (-3) / 8', 'sv3'), ('4(-3)^2', 'nb6'),
        ('32 / 4 + 6 * 4', 'ol3'), ('-1 - (-8) + 9 + (-10)', 'ch2'), ('(-2)(-2)(-3)(-5)', 'sv2'), ('-3^2 + (-9)^2', 'nb5'), ('10 - 5 * 2^2', 'ow2'),
        ('19 - 6(4 + 8)', 'og2'), ('frac(-5 - 4, 2 - 5)', 'og3'), ('-4^2 + 2(5 - 8)', 'oo3'), ('frac(27 - 3^2, 6)', 'oo4'), ('13 + 6 * (-3) - 2^2', 'oo6'),
    ],
}

# ---------------------------------------------------------------------------------------------------------
# FIND THE MISTAKE.  inj is (mistake key, which place it can happen, counted from 0); the page makes that one
# mistake and carries it down the chain.  choices are four mistake keys, the right one among them.
# The right choice is not the longest of the four more than once, and its place changes from item to item.
# ---------------------------------------------------------------------------------------------------------
FIND = [
    {'src': '-7 - 5 + 3', 'inj': ('twoNeg', 0), 'skill': 'chain', 'choices': ['sumSign', 'twoNeg', 'subNeg', 'order']},
    {'src': '(-2)(-3)(-1)(4)', 'inj': ('prodSign', 2), 'skill': 'several', 'choices': ['prodSign', 'twoNeg', 'subNeg', 'order']},
    {'src': '-4^2 + 20', 'inj': ('negPow', 0), 'skill': 'negbase', 'choices': ['powMul', 'order', 'sumSign', 'negPow']},
    {'src': '4^2 - 6 / 2 * 3', 'inj': ('order', 1), 'skill': 'ltr', 'choices': ['prodSign', 'subNeg', 'order', 'powMul']},
    {'src': '18 - 3(2 - 6)', 'inj': ('subNeg', 0), 'skill': 'order', 'choices': ['sumSign', 'subNeg', 'order', 'twoNeg']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional).  Two stories for each skill tab, in the order of the tabs.  Each story leads to
# one expression; the card asks for its value by name.
#   story    every number is in math marks and is a number of the expression, once each ('words' lists a
#            number the story writes as a word)
#   setup    says how the story becomes the expression; its formulas are pieces of the expression
#   answer   names the value first; any other number in it is a story number or the value of a formula in 'also'
#            (in 'also', v is the value of the expression)
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'one',
    'items': [
        {'skill': 'chain', 'src': '-8 + 13 - 9', 'label': 'Temperature at night, in degrees',
         'story': r'On a winter morning the temperature was $-8$ degrees. By noon it had risen $13$ degrees, and by night it had fallen $9$ degrees from there. '
                  r'What was the temperature at night?',
         'setup': r'Start at $-8$. A rise is added and a fall is subtracted: $-8 + 13 - 9$.',
         'answer': r'The temperature at night was $-4$ degrees.',
         'also': []},
        {'skill': 'subneg', 'src': '12 - (-15)', 'label': 'Distance, in meters',
         'story': r'The surface of a mountain lake is $12$ meters above sea level. The lowest point a diver reaches is at $-15$ meters, which is below sea level. '
                  r'How many meters is the surface above that lowest point?',
         'setup': r'The distance between two heights is the higher one minus the lower one: $12 - (-15)$.',
         'answer': r'The surface is $27$ meters above the lowest point: $12$ meters down to sea level and $15$ more below it.',
         'also': []},
        {'skill': 'muldiv', 'src': '8(-6)', 'label': 'Change in height, in meters',
         'story': r'A submarine goes down at a steady rate, so its height changes by $-6$ meters each minute. What is the change in its height after $8$ minutes?',
         'setup': r'The same change, $-6$, happens $8$ times: $8(-6)$.',
         'answer': r'The height changes by $-48$ meters, so the submarine is $48$ meters lower.',
         'also': ['-v']},
        {'skill': 'muldiv', 'src': '-35 / 5', 'label': 'Change each day, in centimeters',
         'story': r'Over $5$ days with no rain, the water level of a pond changed by $-35$ centimeters in all, by the same amount each day. What was the change each day?',
         'setup': r'The total change is shared equally among the days: $-35 \div 5$.',
         'answer': r'The level changed by $-7$ centimeters each day, so it fell $7$ centimeters a day.',
         'also': ['-v']},
        {'skill': 'negbase', 'src': '-7^2', 'label': 'Number that comes out',
         'story': r'A number machine squares the number it is given and then takes the opposite of the result. What comes out when the number $7$ goes in?',
         'setup': r'The squaring happens first and the opposite is taken afterward, so the negative sign stays outside the power: $-7^2$.',
         'answer': r'The machine gives $-49$. The square of $7$ is $49$, and its opposite is $-49$.',
         'also': ['-v']},
        {'skill': 'negbase', 'src': '(-9)^2', 'label': 'Number the rule gives',
         'story': r'The rule for a table of values is "square the number". What does the rule give for the number $-9$?',
         'setup': r'The whole number $-9$ is squared, negative sign included, so it goes in parentheses: $(-9)^2$.',
         'answer': r'The rule gives $81$.',
         'also': []},
        {'skill': 'ltr', 'src': '50 - 3 * 12', 'label': 'Money left, in dollars',
         'story': r'Sam has $50$ dollars. He buys $3$ books that cost $12$ dollars each. How much money does he have left?',
         'setup': r'The books cost $3 \cdot 12$ dollars, and that amount is subtracted from what Sam has: $50 - 3 \cdot 12$.',
         'answer': r'Sam has $14$ dollars left. The books cost $36$ dollars, and the multiplication is done before the subtraction.',
         'also': ['3 * 12']},
        {'skill': 'group', 'src': 'frac(4 + (-10), 2)', 'label': 'Average temperature, in degrees',
         'story': r'The temperature was $4$ degrees at noon and $-10$ degrees at midnight. What is the average of the two temperatures?',
         'words': {'two': 2},
         'setup': r'An average of two numbers is their sum divided by $2$. The fraction bar groups the sum: $\dfrac{4 + (-10)}{2}$.',
         'answer': r'The average is $-3$ degrees. The sum on top is $-6$, and half of it is $-3$.',
         'also': ['4 + (-10)']},
    ],
}

# Exit Ticket: ten mixed problems, answered together.
EXIT = [
    ('-7 - (-4)', 'sn2'), ('(-9)(-6)', 'md2'), ('-5^2', 'nb1'), ('5 + 3 * 6', 'ol1'), ('6 - 15 + (-3)', 'ch1'),
    ('-63 / 7', 'md3'), ('(-4)^3', 'nb3'), ('4 * 3^2 - 40', 'ow2'), ('(-3)(2)(-5)', 'sv1'), ('(-6)^2 - 4(1)(-4)', 'oo1'),
]

# ---------------------------------------------------------------------------------------------------------
# Formulas in the lesson text.  The checker reads every formula in the built page.  One with an equals sign
# has to be a true statement about numbers unless it is listed here:
#   'given'   an equation or a formula with letters, as it is posed; nothing to confirm
#   'false'   a statement the text shows as a mistake; the checker confirms that it is false
# ---------------------------------------------------------------------------------------------------------
FORMULAS = {
    r'b^2 - 4ac': 'given', r'2x^2 - 3x - 5 = 0': 'given', r'a = 2': 'given', r'b = -3': 'given', r'c = -5': 'given',
}

# Expressions the lesson text says are equal, or says are not: (left, right, equal?, the words that say so).
# The checker works both sides out, and it looks for the words in the lesson, so a changed sentence has to be checked again here.
IDENTITIES = [
    (r'5 - 8', r'5 + (-8)', True, r'$5 - 8$ becomes $5 + (-8)$'),
    (r'4 - (-3)', r'4 + 3', True, r'$4 - (-3)$ becomes $4 + 3$'),
    (r'8 - 5', r'3', True, r'such as $8 - 5$, can be done directly'),
    (r'-(-5)', r'5', True, r'so $-(-5)$ is $5$'),
    (r'4 - 3', r'1', True, r'Working it as $4 - 3$ gives $1$'),
    (r'4 - (-3)', r'1', False, r'Working it as $4 - 3$ gives $1$'),
    (r'4 - (-3)', r'7', True, r'so the value is $4 + 3$, which is $7$'),
    (r'-3 + 7', r'10', False, r'In $-3 + 7$, adding the sizes gives $10$'),
    (r'7 - 3', r'4', True, r'$7 - 3$ is $4$'),
    (r'-3 + 7', r'4', True, r'so the sum is $4$'),
    (r'-6 + (-3)', r'-9', True, r'$-6 + (-3)$ starts at $-6$, moves $3$ further left and lands on $-9$'),
    (r'(-2)(3)', r'-2 \cdot 3', True, r'so $(-2)(3)$ is $-2 \cdot 3$'),
    (r'\dfrac{-12}{3}', r'-12 \div 3', True, r'so $\dfrac{-12}{3}$ is $-12 \div 3$'),
    (r'(-4)(-5)', r'20', True, r'$(-4)(-5)$ is $20$'),
    (r'(-4)(-5)', r'-20', False, r'Writing $-20$ keeps a negative sign'),
    (r'24 \div (-6)', r'-4', True, r'$24 \div (-6)$ is $-4$'),
    (r'(-2)(-3)(-5)', r'-30', True, r'$(-2)(-3)(-5)$ is $-30$'),
    (r'-3^2', r'(-3)^2', False, r'That is why $-3^2$ and $(-3)^2$ are different numbers'),
    (r'-5^2', r'-25', True, r'$-5^2$ is $-25$'),
    (r'-5^2', r'-(5 \cdot 5)', True, r'so the power is $5 \cdot 5$, and the negative sign is put back afterward'),
    (r'5^2', r'5 \cdot 5', True, r'so the power is $5 \cdot 5$'),
    (r'(-5)^2', r'25', True, r'The answer $25$ belongs to $(-5)^2$'),
    (r'2^3', r'2 \cdot 2 \cdot 2', True, r'$2^3$ means $2 \cdot 2 \cdot 2$, which is $8$'),
    (r'2^3', r'8', True, r'$2^3$ means $2 \cdot 2 \cdot 2$, which is $8$'),
    (r'2 \cdot 3', r'6', True, r'gives $2 \cdot 3$, which is $6$, a different number'),
    (r'2^3', r'6', False, r'gives $2 \cdot 3$, which is $6$, a different number'),
    (r'(-2)^3', r'(-2)(-2)(-2)', True, r'$(-2)^3$ means $(-2)(-2)(-2)$'),
    (r'(-2)^3', r'-8', True, r'so $(-2)^3$ is $-8$'),
    (r'7 \cdot 2', r'14', True, r'adding first gives $7 \cdot 2$, which is $14$'),
    (r'3 + 4 \cdot 2', r'14', False, r'adding first gives $7 \cdot 2$, which is $14$'),
    (r'3 + 4 \cdot 2', r'3 + 8', True, r'so the expression is $3 + 8$, which is $11$'),
    (r'3 + 8', r'11', True, r'so the expression is $3 + 8$, which is $11$'),
    (r'6^2', r'36', True, r'multiplying first gives $6^2$, which is $36$'),
    (r'2 \cdot 3^2', r'36', False, r'multiplying first gives $6^2$, which is $36$'),
    (r'2 \cdot 3^2', r'2 \cdot 9', True, r'so the expression is $2 \cdot 9$, which is $18$'),
    (r'2 \cdot 9', r'18', True, r'so the expression is $2 \cdot 9$, which is $18$'),
    (r'24 \div 4 \cdot 2', r'6 \cdot 2', True, r'so it goes first: $6 \cdot 2$ is $12$'),
    (r'6 \cdot 2', r'12', True, r'so it goes first: $6 \cdot 2$ is $12$'),
    (r'24 \div 8', r'3', True, r'Multiplying first gives $24 \div 8$, which is $3$'),
    (r'24 \div 4 \cdot 2', r'3', False, r'Multiplying first gives $24 \div 8$, which is $3$'),
    (r'10 - 4 + 3', r'6 + 3', True, r'$10 - 4 + 3$ is $6 + 3$, which is $9$'),
    (r'6 + 3', r'9', True, r'$10 - 4 + 3$ is $6 + 3$, which is $9$'),
    # the Why It Matters line
    (r'(-3)^2 - 4(2)(-5)', r'49', True, r'The value is $49$'),
    # the opening questions
    (r'2 - 5', r'-3', True, r'and lands on $-3$'),
    # the word problems
    (r'3 \cdot 12', r'36', True, r'The books cost $36$ dollars'),
    (r'4 + (-10)', r'-6', True, r'The sum on top is $-6$'),
    (r'-6 \div 2', r'-3', True, r'and half of it is $-3$'),
    (r'12 + 15', r'27', True, r'$12$ meters down to sea level and $15$ more below it'),
    (r'7^2', r'49', True, r'The square of $7$ is $49$'),
]

# Sentences in the lesson that say how a sign comes out: (the words, as they stand in the lesson; the case they are about;
# True for a rule, False for a mistake the text shows).  The checker works the case out over many numbers and compares
# the result with the last "positive" or "negative" of the words.  It also looks for the words in the lesson, so a changed
# sentence has to be checked again here, and a new sentence of this kind has to be added.
#   'add --'  two negatives added          'mul --'  two negatives multiplied      'muldiv --'  multiplied or divided
#   'muldiv same' / 'muldiv diff'  two numbers with the same sign, or with different signs, multiplied or divided
#   'count even' / 'count odd'     a product of several numbers, by how many of them are negative
#   'pow even' / 'pow odd'         a negative base, by its exponent      'opp -'  the opposite of a negative number
#   'dist'    a distance from zero         'value ...'  the value of one expression      'none'  no rule is stated
SIGN_RULES = [
    ('A distance is never negative', 'dist', True),
    ('The opposite of a negative number is positive', 'opp -', True),
    (r'The number with the larger size, $7$, is positive', 'value 7', True),
    ('Two negatives are added and the sum comes out positive', 'add --', False),
    ('Two negatives were added and the sum came out positive', 'add --', False),
    ('When two negatives are added, the sum is negative', 'add --', True),
    ('When you add them, the sum is negative', 'add --', True),
    ('Two negatives make a positive', 'muldiv --', True),
    ('The sign depends only on how many of the numbers are negative', 'none', True),
    ('Two numbers with the same sign give a positive result', 'muldiv same', True),
    ('Two numbers with different signs give a negative result', 'muldiv diff', True),
    ('same signs give a positive result', 'muldiv same', True),
    ('different signs give a negative result', 'muldiv diff', True),
    ('an even count gives a positive result', 'count even', True),
    ('an odd count gives a negative result', 'count odd', True),
    ('Two negatives are given a negative product', 'mul --', False),
    ('Two negatives give a positive product', 'mul --', True),
    ('the signs match, so the product is positive', 'value (-4)(-5)', True),
    ('the signs differ, so the quotient is negative', 'value 24 / (-6)', True),
    ('Three is an odd count, so the product is negative', 'value (-2)(-3)(-5)', True),
    ('A negative base gives a positive result for an even exponent', 'pow even', True),
    ('a negative result for an odd exponent', 'pow odd', True),
    ('An odd power of a negative number is made positive', 'pow odd', False),
    ('Three negatives give a negative product', 'value (-2)(-2)(-2)', True),
    ('Type the negative sign when the answer is negative', 'none', True),
]
