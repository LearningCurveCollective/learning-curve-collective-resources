# -*- coding: utf-8 -*-
"""Algebra Foundations 4: One- and Two-Step Equations.  Everything this sheet says and asks.

The shared builder (../build.py) turns this file into the page.  Problems are written in the short text
form that shell/first.js reads (it works with shell/linear.js):

    '3x + 5 = 20'                    an equation, solved in the undo order
    'move: x - 6 = 10'               the student picks the move that gets the variable alone
    'do: 3x + 4 = 19'                the first move is named; the student gives the number side after it
    'check: 3x - 5 = 13 ; x = 6'     the student substitutes the value and says whether it is a solution

The page works out the steps, the answer and the answers that common mistakes produce from that text, and
../verify_first.py checks all of it with exact arithmetic, sympy and a second model.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import series

SHEET = {
    'number': 4,
    'storage': 'lcc:algebra-foundations-4',        # the browser storage key for a student's answers
    'kinds': ['first'],                            # the problem model this sheet loads from shell/
    'uses': ['linear.js'],                         # first.js is built on the model of linear equations
    'figure': 'scale.js',                          # the See It figure, in this folder
    'next': 5,
    'leads': [],
    'description': 'Solve one-step and two-step equations by undoing one operation at a time, with the same move '
                   'on both sides, and check an answer by substituting it.',
    'exit_bar': 9,
    'exit_mode': 'one',                            # each Exit Ticket answer is a number or a choice
}

# The sheet's card in the library catalog (filing/file_sheet.py writes it into catalog.js).
CATALOG = {
    'description': 'Solve one-step and two-step equations by undoing one operation at a time, with the same move on both '
                   'sides: choose the inverse operation, solve one-step equations, solve two-step equations, and check an '
                   'answer by substituting it. Each skill has a worked solution with one move per line, then 25 practice '
                   'problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.',
    'tags': ['algebra foundations', 'algebra 1', 'pre-algebra', 'one-step equations', 'two-step equations', 'solving equations',
             'inverse operations', 'balance scale', 'same operation on both sides', 'negative coefficient',
             'checking a solution', 'substitution', 'find the mistake', 'word problems'],
}

# ---------------------------------------------------------------------------------------------------------
# THE TAG TABLE.  Every skill tag and every mistake tag this sheet uses is named here and nowhere else.
# Skill ids come from the diagnostic skill map (/mnt/project-files/diagnostic-platform/skill-map.json), and
# mistake ids from the shared list (/mnt/project-files/diagnostic-platform/mistakes.json).  An id is type.name,
# or a type alone when no named mistake fits (signs).  To change an id, change it here and rebuild.
# ---------------------------------------------------------------------------------------------------------
SKILLS = [
    # key        id                                          short name                                     tab    sheet that teaches it (None: this one)
    ('inverse',  'inverse-operations',                       'Choosing the move that undoes an operation',  's1',  None),
    ('balance',  'keep-equation-balanced',                   'Doing the same move to both sides',           's1',  None),
    ('oneadd',   'solve-one-step-add-subtract',              'Undoing an addition or a subtraction',        's2',  None),
    ('onemul',   'solve-one-step-multiply-divide',           'Undoing a multiplication or a division',      's2',  None),
    ('onestep',  'solve-one-step-equation',                  'One step, with the variable on the right',    's2',  None),
    ('negcoef',  'solve-equation-negative-coefficient',      'A negative sign in front of the variable',    's2',  None),
    ('two',      'solve-two-step-equation',                  'Two-step equations',                          's3',  None),
    ('whole',    'solve-two-step-whole-side-divided',        'A whole side divided or in parentheses',      's3',  None),
    ('subvar',   'solve-two-step-variable-term-subtracted',  'A subtracted variable term',                  's3',  None),
    ('check',    'check-solution',                           'Checking an answer',                          's4',  None),
    ('addsigned', 'add-subtract-signed-numbers',             'Adding and subtracting signed numbers',       None,  1),
    ('mulsigned', 'multiply-divide-signed-numbers',          'Multiplying and dividing signed numbers',     None,  1),
    ('subst',    'substitute-into-expression',               'Substituting a value into an expression',     None,  3),
]

MISTAKES = {
    # key: (id, what went wrong (a choice in Find the Mistake and a line in Results), what to check (after "Not quite."))
    'sameOp':    ('signs.moved-term', 'A number was removed by repeating its operation, not by undoing it.',
                  'Check the move. A number that is added is removed by subtracting, and a number that is subtracted is removed by adding.'),
    'oneSide':   ('procedure.one-side-only', 'A move was done to one side of the equation only.',
                  'Check both sides of the line. The same move goes on the left side and on the right side.'),
    'mulDiv':    ('procedure.multiply-divide-reversed', 'Multiplying and dividing were swapped, or a division was done upside down.',
                  'Check the move. A number that multiplies the variable is removed by dividing, and a number that divides it is removed by multiplying.'),
    'order':     ('procedure.not-every-term', 'The multiplying or dividing came first, and one term was left out of it.',
                  'Check the order. Remove the number that is added or subtracted first, then multiply or divide.'),
    'negLost':   ('signs.divided-without-the-negative-sign', 'The negative sign was left out of the division.',            # NEW
                  'Check the number in front of the variable. Divide both sides by that number with its sign.'),
    'otherKind': ('procedure.undid-with-the-other-kind-of-operation',                                                       # NEW
                  'The move was the other kind of operation, such as dividing to undo an addition.',
                  'Check how the number is attached to the variable. Adding and subtracting undo each other, and multiplying and dividing undo each other.'),
    'checkSlip': ('arithmetic.slip-in-a-check', 'The value was substituted, and the arithmetic went off along the way.',   # NEW
                  'Check the substitution one operation at a time. Write the value in parentheses, multiply or divide, then add or subtract.'),
    'opposite':  ('signs', 'The sign is the opposite of what it should be.',
                  'Check the signs in each line.'),
    'sumSign':   ('signs.sum-of-signed-numbers', 'Two numbers with different signs were combined, and the sign or the size of the result is off.',
                  'Check the two numbers on a number line. Start at the first number and move by the second.'),
    'prodSign':  ('signs.product-sign', 'The sign of a product or a quotient was reversed.',
                  'Check the sign by counting the negatives. An even count gives a positive result.'),
    'unclassified': ('unclassified', 'A different slip.',
                     'Compare your work with the steps below, one line at a time.'),
}

# The mistake ids above that are not in the shared list yet.  The sheet's tag file proposes them (new_mistakes),
# and the diagnostic thread merges them; take an id out of this list once it is in mistakes.json.
NEW_MISTAKES = []          # the three this sheet proposed were merged into the shared list on 2026-12-26

# How the tag file proposes each of them to the shared list: id: (label, what happened, the skill it points to).
# The "Check ..." line is the one in the table above.
NEW_MISTAKE_TEXT = {}

# Which skill a problem pattern practices (patterns are named in shell/first_gen.js; the first two letters decide).
PATTERN_SKILL = {'mv': 'inverse', 'do': 'balance', 'oa': 'oneadd', 'om': 'onemul', 'of': 'onestep', 'on': 'negcoef',
                 'tw': 'two', 'tg': 'whole', 'tv': 'subvar', 'ck': 'check'}

# Lines of the shared Practice and Check tabs that this sheet words its own way: some of its answers are picked.
TEXT = {
    'practice_format': 'Some questions give you answers to choose from. For the others, enter a number. You can enter fractions as 7/3 or 2.333; '
                       'both are accepted. The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'quick_intro': '%s problems. The move for each line is named above it. Fill in each blank, and choose an answer where the question gives a choice.',
    'faded_intro': 'Each example below is partly worked. Fill in the missing numbers, one line at a time, and choose an answer where the example gives a choice.',
    'word_how': 'Choose a letter for the unknown number, write an equation, and work on paper with one move per line. Then enter your answer, '
                'or choose one where the problem gives a choice. There is no time limit. If an answer is not right, the steps show one way to write the equation and work with it.',
}

# ---------------------------------------------------------------------------------------------------------
# START
# ---------------------------------------------------------------------------------------------------------
WHY = {
    'paras': [
        r'In a physics course, a cart that starts at $5$ meters per second and gains $4$ meters per second each second has speed $v = 5 + 4t$ after $t$ seconds. '
        r'The time when the cart reaches $25$ meters per second is the solution of $25 = 5 + 4t$. '
        r'Writing the equation is the physics. Solving it uses the skills on this sheet, and each move below is marked with the skill that teaches it.',
    ],
    'src': '25 = 5 + 4t',
    # which skill each kind of move is marked with
    'marks': {'const': 'two', 'div': 'two', 'flip': 'onestep'},
    'after': r'The cart reaches $25$ meters per second after $5$ seconds. '
             r'Chemistry, economics and statistics problems end in equations like this one too.',
    'check_title': 'Before You Start',
    'check_intro': 'These three questions use skills from earlier sheets. There is no time limit. '
                   'If one gives you trouble, the note under it names the sheet that teaches the skill.',
}

# The three opening questions have a plain number answer.  'check' says what the question asks, so the checker
# can work the answer out on its own:  ('sum', a, b)   ('quotient', a, b)   ('value', expression, letter, number)
PREREQ = [
    {'kind': 'num', 'tex': r'-9 + 4', 'skill': 'addsigned',
     'prompt': 'Find the value.',
     'check': ('sum', -9, 4), 'answer': '-9 + 4', 'wrongs': [('sumSign', '-(9 + 4)'), ('opposite', '9 - 4')],
     'steps': [r'The signs are different, so subtract the smaller size from the larger size: $9 - 4$ is $5$.',
               r'The number with the larger size, $-9$, is negative, so the sum is $-5$.']},
    {'kind': 'num', 'tex': r'-28 \div 4', 'skill': 'mulsigned',
     'prompt': 'Find the value.',
     'check': ('quotient', -28, 4), 'answer': 'F(-28, 4)', 'wrongs': [('prodSign', 'F(28, 4)')],
     'steps': [r'Divide the sizes: $28 \div 4$ is $7$.',
               r'One number is negative and the other is positive, so the quotient is negative: $-28 \div 4$ is $-7$.']},
    {'kind': 'num', 'tex': r'3x - 5', 'skill': 'subst',
     'prompt': 'Find the value of this expression when $x$ is $4$.',
     'check': ('value', '3x - 5', 'x', 4), 'answer': '3 * 4 - 5', 'wrongs': [],
     'steps': [r'Write the value in parentheses in place of $x$: $3(4) - 5$.',
               r'Multiply first: $3(4)$ is $12$.',
               r'Then subtract: $12 - 5$ is $7$.']},
]

SEE = {
    'title': 'See It: The Balance Scale',
    'intro': 'An equation says that two amounts are equal, like two pans that balance. '
             'On this scale, each bag marked $x$ holds the same unknown number of blocks, and each small square is one block.',
    'howto': 'Choose an equation. Drag a block or a bag off a pan, or press a button to take one from each pan at once. '
             'When only one pan changes, the scale tips. Take the same thing from both pans until the bags sit alone on one pan, '
             'then split both pans into equal groups to see what one bag holds. You can also drag a spare bag or block from the shelf under the scale onto a pan. '
             'The line under the scale is the equation for what is on the pans.',
    'presets': ['x + 3 = 7', '2x = 8', '2x + 1 = 7'],
    'try': 'Solve all three equations. In the third one, take the loose block off both pans first, then split the pans into two equal groups. '
           'Then drag one block off one pan only, and watch what the scale does.',
    'idea': 'An equation stays true when you do the same thing to both sides.',
}

# ---------------------------------------------------------------------------------------------------------
# LEARN: one entry per skill tab.
# A blank is (step, side, place): the step number in the chain (from 0), 'L' or 'R', and the place of the
# term on that side (from 0).  'concl' asks for the answer that is picked: the move, or yes or no.
# ---------------------------------------------------------------------------------------------------------
LEARN = [
    {
        'tab': 's1', 'skill': 'inverse', 'title': 'Skill 1: Inverse Operations', 'short': 'Inverse Operations',
        'intro': 'Solving an equation means getting the variable alone on one side. To remove a number from the side that holds the variable, '
                 'undo what that number does, and do the same move to both sides.',
        'steps': [
            'Find the number on the same side as the variable. Say what it does to the variable: it is added, subtracted, multiplied or divided.',
            'Choose the move that undoes it. Subtracting undoes adding, and adding undoes subtracting. Dividing undoes multiplying, and multiplying undoes dividing.',
            'Do that move to both sides of the equation, on the same line.',
        ],
        'note': 'These pairs are called inverse operations. Doing the same move to both sides keeps the two sides equal, '
                'like taking the same thing off both pans of the scale.',
        'worked': [{'label': 'Worked example', 'src': 'move: x - 6 = 10'},
                   {'label': 'The same idea with a multiplication', 'src': 'move: 4x = 28'}],
        'mistakes': [
            ('The same operation is repeated.',
             r'In $x + 5 = 12$, the $5$ is added to $x$. Adding $5$ to both sides again gives $x + 10 = 17$, and the variable is still not alone.',
             r'Say what the number does to the variable, then choose the opposite operation. Subtracting $5$ from both sides gives $x = 7$.'),
            ('The move is done to one side only.',
             r'From $x - 3 = 8$, adding $3$ on the left only gives $x = 8$. The left side grew by $3$ and the right side did not, so the two sides are no longer equal.',
             r'Write the move on both sides of the same line: $x - 3 + 3 = 8 + 3$, so $x = 11$.'),
            ('The other kind of operation is used.',
             r'In $3x = 12$, the $3$ multiplies $x$. Subtracting $3$ from both sides gives $3x - 3 = 9$, and $x$ is still multiplied by $3$.',
             r'Look at how the number is attached. A number written next to the variable multiplies it, so dividing removes it: $x = 4$.'),
        ],
        'faded': [
            {'src': 'move: x + 7 = 12', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'move: x/4 = 3', 'blanks': ['concl', (0, 'R', 0)]},
        ],
        'quick': [                                 # five that ask for the move, then three where the move is named and done
            {'src': 'move: x - 9 = 4', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'move: 5x = 35', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'move: x/6 = 2', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'move: 12 + x = 5', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'move: -4x = 28', 'blanks': ['concl', (0, 'R', 0)]},
            {'src': 'do: 2x + 9 = 21', 'skill': 'balance', 'blanks': [(0, 'R', 0)]},
            {'src': 'do: x/3 - 4 = 2', 'skill': 'balance', 'blanks': [(0, 'R', 0)]},
            {'src': 'do: 18 = 3(x + 2)', 'skill': 'balance', 'blanks': [(0, 'L', 0)]},
        ],
    },
    {
        'tab': 's2', 'skill': 'oneadd', 'title': 'Skill 2: One-Step Equations', 'short': 'One-Step Equations',
        'intro': 'A one-step equation has one number with the variable. One move removes that number and leaves the variable alone.',
        'steps': [
            'Find the number on the same side as the variable.',
            'If it is added or subtracted, undo it: subtract it from both sides, or add it to both sides.',
            'If it multiplies or divides the variable, undo it: divide both sides by it, or multiply both sides by it.',
            r'If the variable ends up on the right, as in $-2 = x$, write the equation the other way around: $x = -2$.',
        ],
        'note': r'A negative sign in front of the variable stands for a multiplication by $-1$. To solve $-x = 5$, divide both sides by $-1$: $x = -5$.',
        'worked': [{'label': 'Worked example: undo an addition', 'src': 'x + 9 = 4'},
                   {'label': 'Worked example: undo a multiplication', 'src': '-3x = 12'}],
        'mistakes': [
            ('A negative answer is written without its sign.',
             r'In $x + 9 = 4$, subtracting $9$ from both sides gives $x = 4 - 9$, which is $-5$. The answer to an equation can be negative.',
             r'Work out the number side with the rules for signed numbers, then check it: $-5 + 9$ is $4$.'),
            ('The division is done upside down.',
             r'From $4x = 20$, dividing both sides by $4$ gives $x = 5$. Dividing $4$ by $20$ gives $\dfrac{1}{5}$, and that value does not check.',
             r'Divide the number side by the number in front of the variable: $20 \div 4$.'),
            ('The negative sign is left out of the division.',
             r'In $-3x = 12$, the number in front of $x$ is $-3$. Dividing both sides by $3$ leaves $-x = 4$, and the variable is not alone yet.',
             r'Divide both sides by the number with its sign: $12 \div (-3)$ is $-4$, so $x = -4$.'),
        ],
        'faded': [
            {'src': 'x - 6 = 15', 'blanks': [(0, 'R', 0)]},
            {'src': 'x/5 = -4', 'skill': 'onemul', 'blanks': [(0, 'R', 0)]},
        ],
        'quick': [                                 # adding and subtracting, multiplying and dividing, a negative sign, the variable on the right
            {'src': 'x + 8 = 3', 'blanks': [(0, 'R', 0)]},
            {'src': 'x - 12 = -5', 'blanks': [(0, 'R', 0)]},
            {'src': '7x = -42', 'skill': 'onemul', 'blanks': [(0, 'R', 0)]},
            {'src': 'x/3 = 9', 'skill': 'onemul', 'blanks': [(0, 'R', 0)]},
            {'src': '-x = 6', 'skill': 'negcoef', 'blanks': [(0, 'R', 0)]},
            {'src': '-6x = 48', 'skill': 'negcoef', 'blanks': [(0, 'R', 0)]},
            {'src': '15 = x + 4', 'skill': 'onestep', 'blanks': [(0, 'L', 0), (1, 'R', 0)]},
            {'src': '-24 = 8x', 'skill': 'onestep', 'blanks': [(0, 'L', 0), (1, 'R', 0)]},
        ],
    },
    {
        'tab': 's3', 'skill': 'two', 'title': 'Skill 3: Two-Step Equations', 'short': 'Two-Step Equations',
        'intro': r'A two-step equation has two numbers with the variable, as in $3x + 5 = 20$. Undo them one at a time, in the reverse of the order of operations: '
                 r'the adding or subtracting first, then the multiplying or dividing.',
        'steps': [
            'Find the number that is added to the variable term or subtracted from it. Remove it from both sides.',
            'Find the number that multiplies or divides the variable. Remove it: divide both sides by it, or multiply both sides by it.',
            r'If a whole side is divided by a number or sits in parentheses, as in $\dfrac{x + 2}{3} = 5$, undo that outside number first.',
            'Check: substitute your answer into the original equation.',
        ],
        'note': r'In $10 - 2x = 4$, the variable term is subtracted, so the number in front of $x$ is $-2$. '
                r'Subtract $10$ from both sides, then divide both sides by $-2$.',
        'worked': [{'label': 'Worked example', 'src': '3x + 5 = 20'},
                   {'label': 'A whole side is divided', 'src': '(x - 4)/3 = 2'},
                   {'label': 'The variable term is subtracted', 'src': '10 - 2x = 4'}],
        'mistakes': [
            ('The division comes first, and one term is left out of it.',
             r'From $2x + 6 = 18$, dividing by $2$ before the $6$ is removed often gives $x + 6 = 9$. The $6$ was not divided, so this is a different equation.',
             r'Remove the added number first: $2x = 12$. Then one division finishes the work: $x = 6$.'),
            ('The outside number is not undone first.',
             r'In $\dfrac{x + 2}{3} = 5$, the whole left side is divided by $3$. The $2$ sits inside the fraction, so it cannot be subtracted from both sides yet.',
             r'Multiply both sides by $3$ first: $x + 2 = 15$. Then subtract $2$ from both sides: $x = 13$.'),
            ('A subtracted variable term loses its sign.',
             r'From $10 - 2x = 4$, subtracting $10$ from both sides gives $-2x = -6$. Writing $2x = -6$ drops the sign that belongs to the term.',
             r'Keep the sign with the variable term, then divide both sides by $-2$: $x = 3$.'),
        ],
        'faded': [
            {'src': '4x - 7 = 21', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': 'x/2 + 6 = 1', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
        ],
        'quick': [                                 # the plain form, a division, negative numbers, a whole side, a subtracted variable term
            {'src': '5x + 3 = 28', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': '2x - 9 = -15', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': 'x/4 - 2 = 3', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': '-3x + 4 = 19', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'R', 0)]},
            {'src': '(x + 5)/2 = 6', 'skill': 'whole', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': '4(x - 3) = 20', 'skill': 'whole', 'blanks': [(0, 'R', 0), (1, 'R', 0)]},
            {'src': '12 - 5x = 2', 'skill': 'subvar', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'R', 0)]},
            {'src': '9 - x = 14', 'skill': 'subvar', 'blanks': [(0, 'L', 0), (0, 'R', 0), (1, 'R', 0)]},
        ],
    },
    {
        'tab': 's4', 'skill': 'check', 'title': 'Skill 4: Checking an Answer', 'short': 'Checking an Answer',
        'intro': 'A solution is a value that makes the two sides of an equation equal. To check a value, substitute it for the variable '
                 'and work out the side that holds the variable.',
        'steps': [
            'Write the value in parentheses in place of the variable.',
            'Work out that side with the order of operations: parentheses, then multiplying and dividing, then adding and subtracting.',
            'Compare the result with the other side. If the two sides are equal, the value is a solution. If they are not equal, it is not a solution.',
        ],
        'note': 'A check takes little time, and it can catch a slip with a sign or with arithmetic. Use the original equation, not a later line of your work.',
        'worked': [{'label': 'Worked example: the value is a solution', 'src': 'check: 3x - 5 = 13 ; x = 6'},
                   {'label': 'Worked example: the value is not a solution', 'src': 'check: 2x + 7 = 15 ; x = 5'}],
        'mistakes': [
            ('A negative value is substituted without parentheses.',
             r'For $x = -3$ in $2x + 9$, writing $2 - 3 + 9$ turns the multiplication into a subtraction. With parentheses it reads $2(-3) + 9$, which is $-6 + 9$, or $3$.',
             r'Write the value in parentheses each time, then multiply before you add.'),
            ('The check uses a later line.',
             r'If a slip happens in the first move, the lines after it carry the slip along. A value can fit a later line and still not fit the equation you started with.',
             r'Substitute into the original equation.'),
            ('A value that does not check is kept.',
             r'For $4x - 1 = 15$, the value $x = 2$ gives $4(2) - 1$, which is $7$. The other side is $15$, so $2$ is not a solution.',
             r'When the two sides differ, go back through your moves one line at a time and look for the slip.'),
        ],
        'faded': [
            {'src': 'check: 4x + 3 = 23 ; x = 5', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
            {'src': 'check: x/3 - 2 = 4 ; x = 12', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
        ],
        'quick': [                                 # four values that are solutions and four that are not
            {'src': 'check: x + 8 = 15 ; x = 7', 'blanks': [(1, 'L', 0), 'concl']},
            {'src': 'check: 5x = 30 ; x = 5', 'blanks': [(1, 'L', 0), 'concl']},
            {'src': 'check: 3x + 4 = 19 ; x = 7', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
            {'src': 'check: 2x - 3 = 9 ; x = 6', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
            {'src': 'check: -2x + 5 = 11 ; x = -3', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
            {'src': 'check: x/4 + 6 = 3 ; x = 12', 'blanks': [(1, 'L', 0), (2, 'L', 0), 'concl']},
            {'src': 'check: 3(x - 2) = 12 ; x = 6', 'blanks': [(2, 'L', 0), 'concl']},
            {'src': 'check: 8 - x = 11 ; x = 3', 'blanks': [(1, 'L', 0), 'concl']},
        ],
    },
]

# ---------------------------------------------------------------------------------------------------------
# PRACTICE.  Fixed, numbered problems: (problem, pattern).  The pattern is the maker in shell/first_gen.js
# that produces problems of the same shape, used for "Try a similar one" and More Practice.
# mode 'one': the answer is a number, or one of the answers the card offers.
# ---------------------------------------------------------------------------------------------------------
SET_INFO = [
    ('s1', 'Skill 1', 'Inverse Operations', 'one'),
    ('s2', 'Skill 2', 'One-Step Equations', 'one'),
    ('s3', 'Skill 3', 'Two-Step Equations', 'one'),
    ('s4', 'Skill 4', 'Checking an Answer', 'one'),
    ('mix', 'Mixed', 'Mixed Practice', 'one'),
]

SETS = {
    's1': [
        ('move: x + 13 = 19', 'mv1'), ('move: x - 7 = 4', 'mv1'), ('move: y + 8 = 23', 'mv1'), ('move: x - 5 = 6', 'mv1'),
        ('move: w + 3 = -5', 'mv1'), ('move: t - 15 = -30', 'mv1'),
        ('move: 6k = 30', 'mv2'), ('move: k/5 = 6', 'mv2'), ('move: 9x = 63', 'mv2'), ('move: a/4 = 8', 'mv2'),
        ('move: m/9 = -2', 'mv2'), ('move: 3w = -30', 'mv2'),
        ('move: 6 + a = 16', 'mv4'), ('move: 45 = 5x', 'mv4'), ('move: -11 = k - 7', 'mv4'),
        ('move: -7y = 28', 'mv3'), ('move: -4m = -20', 'mv3'),
        ('do: 5k + 10 = 45', 'do1'), ('do: 2x - 4 = -22', 'do1'), ('do: 3a + 12 = -3', 'do1'),
        ('do: 3w = 30', 'do2'), ('do: -7p = 35', 'do2'), ('do: k/3 = 7', 'do3'), ('do: 4 = x - 2', 'do4'),
        ('do: (x + 1)/5 = 4', 'do5'),
    ],
    's2': [
        ('x + 4 = 10', 'oa1'), ('t + 9 = 22', 'oa1'), ('m - 6 = 10', 'oa2'), ('x - 3 = 19', 'oa2'), ('t - 9 = -2', 'oa2'),
        ('12 + x = 17', 'oa4'), ('6 + w = 24', 'oa4'), ('x + 2 = -4', 'oa3'), ('a + 15 = 12', 'oa3'), ('k - 11 = -27', 'oa3'),
        ('5x = 40', 'om1'), ('12k = 120', 'om1'), ('w/2 = 3', 'om2'), ('y/5 = 6', 'om2'), ('a/4 = 7', 'om2'),
        ('4k = -32', 'om3'), ('m/4 = -3', 'om3'), ('-x = -6', 'on1'), ('-k = 9', 'on1'), ('-3x = 21', 'on2'), ('-12p = 72', 'on2'),
        ('7 = k + 3', 'of1'), ('-3 = x - 13', 'of1'), ('-36 = 3x', 'of2'), ('4y = 18', 'om4'),
    ],
    's3': [
        ('4n + 1 = 13', 'tw1'), ('5m + 7 = 32', 'tw1'), ('3p + 13 = 34', 'tw1'),
        ('4y - 2 = 18', 'tw2'), ('2n - 5 = 13', 'tw2'), ('7x - 3 = 25', 'tw2'),
        ('6 + 3y = 15', 'tw6'), ('15 + 4t = 39', 'tw6'),
        ('t/3 + 2 = 7', 'tw4'), ('x/2 - 7 = -4', 'tw4'), ('n/5 + 6 = 5', 'tw4'),
        ('-4m - 2 = -18', 'tw3'), ('-2x + 3 = -19', 'tw3'),
        ('29 = 7k + 8', 'tw5'), ('-18 = 2x - 12', 'tw5'),
        ('(x + 4)/4 = 3', 'tg1'), ('(x - 9)/2 = 4', 'tg1'), ('2(x + 4) = 14', 'tg2'), ('4(m - 5) = 8', 'tg2'),
        ('6(k - 1) = -54', 'tg3'), ('(x + 10)/5 = -6', 'tg3'),
        ('15 - 3x = -6', 'tv1'), ('7 - 3k = 13', 'tv1'), ('3 - x = -10', 'tv2'),
        ('6a + 4 = 13', 'tw7'),
    ],
    's4': [
        ('check: n + 11 = 14 ; n = 3', 'ck1'), ('check: w + 5 = -2 ; w = 3', 'ck1'), ('check: x - 5 = 6 ; x = 11', 'ck1'),
        ('check: 10p = 20 ; p = -2', 'ck1'), ('check: y/2 = -5 ; y = 10', 'ck1'), ('check: k/6 = 9 ; k = 54', 'ck1'),
        ('check: x - 6 = -17 ; x = -11', 'ck1'), ('check: 3x = -24 ; x = -27', 'ck1'),
        ('check: x/3 + 5 = 11 ; x = 18', 'ck2'), ('check: 8p - 5 = 75 ; p = -10', 'ck2'), ('check: m/7 - 4 = -7 ; m = 21', 'ck2'),
        ('check: 3p - 15 = -27 ; p = -4', 'ck2'), ('check: -2m + 12 = 10 ; m = 1', 'ck2'), ('check: 13 - 3x = 34 ; x = 7', 'ck2'),
        ('check: 10 + 3x = -8 ; x = -6', 'ck2'), ('check: -9x + 8 = -28 ; x = -4', 'ck2'), ('check: 6 - 6x = 42 ; x = -6', 'ck2'),
        ('check: 8 - 5a = -32 ; a = -8', 'ck2'), ('check: p/4 + 2 = -2 ; p = -16', 'ck2'),
        ('check: 3(m - 8) = 24 ; m = 16', 'ck3'), ('check: 4(a - 4) = 20 ; a = -9', 'ck3'), ('check: (x - 8)/2 = -4 ; x = 6', 'ck3'),
        ('check: (x - 2)/6 = 6 ; x = 38', 'ck3'), ('check: 6(k - 3) = 18 ; k = 15', 'ck3'), ('check: 2(p - 2) = -18 ; p = -7', 'ck3'),
    ],
    'mix': [
        ('move: x + 11 = 20', 'mv1'), ('x + 6 = 11', 'oa1'), ('8t = 24', 'om1'), ('do: 3p + 15 = 33', 'do1'), ('n - 11 = 14', 'oa2'),
        ('check: t + 6 = 15 ; t = 9', 'ck1'), ('3a + 4 = 28', 'tw1'), ('x/8 = 2', 'om2'), ('move: x/5 = -3', 'mv2'), ('p + 9 = -11', 'oa3'),
        ('3t - 7 = 17', 'tw2'), ('-n = 13', 'on1'), ('x/4 + 3 = 9', 'tw4'), ('check: 9w = 72 ; w = -8', 'ck1'), ('20 = m + 9', 'of1'),
        ('-6x = 30', 'on2'), ('(p + 6)/3 = 9', 'tg1'), ('do: -12 = 3x', 'do4'), ('18 - 5x = 8', 'tv1'), ('13 + 3y = 46', 'tw6'),
        ('check: x/5 - 9 = -7 ; x = 10', 'ck2'), ('2(m - 1) = 14', 'tg2'), ('-7m + 4 = 53', 'tw3'), ('9 - k = 5', 'tv2'),
        ('check: 2(x + 6) = 8 ; x = 10', 'ck3'),
    ],
}

# Find the Mistake: a problem, the mistake made in its solution (key, which place it can happen), the skill,
# and the four choices for what went wrong (mistake keys; the first listed need not be the right one).
FIND = [
    {'src': '2x + 6 = 14', 'inj': ('order', 0), 'skill': 'two', 'choices': ['sameOp', 'order', 'oneSide', 'mulDiv']},
    {'src': 'x/2 - 3 = 5', 'inj': ('mulDiv', 0), 'skill': 'two', 'choices': ['mulDiv', 'sameOp', 'order', 'negLost']},
    {'src': '3(x - 2) + 5 = 20', 'inj': ('sameOp', 1), 'skill': 'whole', 'choices': ['otherKind', 'oneSide', 'mulDiv', 'sameOp']},
    {'src': '7 - 3x = 19', 'inj': ('negLost', 0), 'skill': 'subvar', 'choices': ['sameOp', 'mulDiv', 'negLost', 'order']},
    {'src': 'x + 7 = 2', 'inj': ('oneSide', 0), 'skill': 'oneadd', 'choices': ['otherKind', 'oneSide', 'negLost', 'sameOp']},
]

# ---------------------------------------------------------------------------------------------------------
# WORD PROBLEMS (optional, the last Practice tab).  Two per skill tab, in the order of the tabs.
# The checker ties each part to the equation:
#   story    its numbers are the numbers of the equation, once each ('words' gives the number a word stands for);
#            the story of a check also names the value to check
#   label    what the answer box is called (a problem with answers to choose from has no box)
#   let      names the variable;  setup: each formula in it is a piece of the equation
#   answer   names the answer; any other number in it is a story number or the value of a formula in 'also'
# Write money as "dollars": the dollar sign marks math on this page.
# ---------------------------------------------------------------------------------------------------------
WORD = {
    'mode': 'one',
    'items': [
        {'skill': 'balance', 'src': 'do: n + 5 = 17', 'label': 'Marbles on the right pan',
         'story': r'A bag of marbles and $5$ loose marbles sit on the left pan of a scale. They balance $17$ loose marbles on the right pan. '
                  r'You take the loose marbles off the left pan, and the same number of marbles off the right pan. How many marbles are on the right pan now?',
         'let': r'Let $n$ be the number of marbles in the bag.',
         'setup': r'The left pan holds $n + 5$ marbles and the right pan holds $17$ marbles, so the equation is $n + 5 = 17$. '
                  r'Taking the loose marbles off the left pan subtracts $5$, so $5$ comes off the right pan too.',
         'answer': r'The right pan holds $12$ marbles. The bag is alone on the left pan and the pans still balance, so the bag holds $12$ marbles.',
         'also': []},
        {'skill': 'inverse', 'src': 'move: 6n = 54', 'label': '',
         'story': r'Sam picks a number and multiplies it by $6$. The result is $54$. Which move undoes what Sam did and finds the number?',
         'let': r'Let $n$ be the number Sam picked.',
         'setup': r'Sam multiplied the number by $6$ and got $54$, so the equation is $6n = 54$.',
         'answer': r'Dividing both sides by $6$ undoes the multiplication. It gives $n = 9$, so Sam picked $9$.',
         'also': ['54 / 6']},
        {'skill': 'oneadd', 'src': 'b + 45 = 120', 'label': 'Amount before the deposit, in dollars',
         'story': r'After a deposit of $45$ dollars, a bank account holds $120$ dollars. How much did the account hold before the deposit?',
         'let': r'Let $b$ be the amount before the deposit, in dollars.',
         'setup': r'The amount before the deposit plus $45$ dollars is the amount after it: $b + 45$ dollars is $120$ dollars.',
         'answer': r'The account held $75$ dollars before the deposit.',
         'also': []},
        {'skill': 'onemul', 'src': 'b/4 = 18', 'label': 'The bill, in dollars',
         'story': r'Four friends split a restaurant bill equally. Each friend pays $18$ dollars. How much is the bill?',
         'words': {'Four': 4},
         'let': r'Let $b$ be the bill, in dollars.',
         'setup': r'One share is the bill divided by $4$, which is $\dfrac{b}{4}$ dollars. One share is $18$ dollars.',
         'answer': r'The bill is $72$ dollars.',
         'also': []},
        {'skill': 'two', 'src': '3g + 20 = 41', 'label': 'Number of gigabytes',
         'story': r'A phone plan costs $20$ dollars each month plus $3$ dollars for each gigabyte of data. One month the bill is $41$ dollars. '
                  r'How many gigabytes of data were used that month?',
         'let': r'Let $g$ be the number of gigabytes.',
         'setup': r'The data costs $3g$ dollars, so the bill is $3g + 20$ dollars.',
         'answer': r'The plan used $7$ gigabytes that month. The data cost $21$ dollars, and the monthly charge brings the bill to $41$ dollars.',
         'also': ['3*g']},
        {'skill': 'subvar', 'src': '30 - 2h = 12', 'label': 'Number of hours',
         'story': r'A candle is $30$ centimeters tall. It burns down $2$ centimeters each hour. After how many hours is the candle $12$ centimeters tall?',
         'let': r'Let $h$ be the number of hours.',
         'setup': r'After $h$ hours the candle has lost $2h$ centimeters, so its height is $30 - 2h$ centimeters.',
         'answer': r'After $9$ hours the candle is $12$ centimeters tall. By then it has burned down $18$ centimeters.',
         'also': ['2*h']},
        {'skill': 'check', 'src': 'check: 6t + 4 = 52 ; t = 9', 'label': '',
         'story': r'Tickets to a school play cost $6$ dollars each, and an order also has a fee of $4$ dollars. One order comes to $52$ dollars. '
                  r"Leo says the order was for $9$ tickets. Write an equation for the number of tickets, then check Leo's number in it. Is Leo's number a solution?",
         'let': r'Let $t$ be the number of tickets.',
         'setup': r'The tickets cost $6t$ dollars, so the order comes to $6t + 4$ dollars, and that is $52$ dollars.',
         'answer': r"An order for $9$ tickets comes to $58$ dollars, not $52$ dollars. Leo's number is not a solution, so Leo is not right.",
         'also': ['6*9 + 4']},
        {'skill': 'check', 'src': 'check: 2m + 3 = 17 ; m = 7', 'label': '',
         'story': r"A taxi ride costs $3$ dollars to start plus $2$ dollars for each mile. Maya paid $17$ dollars and says the ride was $7$ miles long. Write an equation for the number of miles, then check Maya's number in it. Is Maya's number a solution?",
         'let': r'Let $m$ be the number of miles.',
         'setup': r'The miles cost $2m$ dollars, so the ride costs $2m + 3$ dollars, and that is $17$ dollars.',
         'answer': r"A ride of $7$ miles costs $14$ dollars for the miles, and the starting charge brings it to $17$ dollars. Maya's number is a solution, so Maya is right.",
         'also': ['2*7']},
    ],
}

# Exit Ticket: ten problems, one for each skill of the sheet, answered together.
EXIT = [
    ('move: 7p = 63', 'mv2'), ('do: 5x - 1 = 44', 'do1'), ('k + 5 = -2', 'oa3'), ('x/4 = -7', 'om3'), ('2 = x + 10', 'of1'),
    ('-4w = 12', 'on2'), ('2t - 13 = 1', 'tw2'), ('(x - 1)/7 = 2', 'tg1'), ('10 - 2p = 16', 'tv1'),
    ('check: -5x - 4 = -54 ; x = -10', 'ck2'),
]

# ---------------------------------------------------------------------------------------------------------
# Formulas with an equals sign in the lesson text, and what each one claims.  The checker reads every formula
# in the built page, requires each one that has an equals sign to be listed here, and confirms the claim.
#   'given'            an equation or a model as it is posed; nothing to confirm
#   ('same', base)     has the same solutions as the base equation
#   ('differs', base)  does not have the same solutions as the base equation (shown as a mistake, or a value that does not fit)
#   ('solves', base)   the value that solves the base equation
# ---------------------------------------------------------------------------------------------------------
FORMULAS = {
    r'v = 5 + 4t': 'given', r'25 = 5 + 4t': 'given',
    r'x + 5 = 12': 'given', r'x + 10 = 17': ('same', r'x + 5 = 12'), r'x = 7': ('solves', r'x + 5 = 12'),
    r'x - 3 = 8': 'given', r'x = 8': ('differs', r'x - 3 = 8'), r'x - 3 + 3 = 8 + 3': ('same', r'x - 3 = 8'), r'x = 11': ('solves', r'x - 3 = 8'),
    r'3x = 12': 'given', r'3x - 3 = 9': ('same', r'3x = 12'), r'x = 4': ('solves', r'3x = 12'),
    r'-2 = x': 'given', r'x = -2': ('solves', r'-2 = x'),
    r'-x = 5': 'given', r'x = -5': ('solves', r'-x = 5'),
    r'x + 9 = 4': 'given', r'x = 4 - 9': ('same', r'x + 9 = 4'),
    r'4x = 20': 'given', r'x = 5': ('solves', r'4x = 20'),
    r'-3x = 12': 'given', r'-x = 4': ('same', r'-3x = 12'), r'x = -4': ('solves', r'-3x = 12'),
    r'3x + 5 = 20': 'given', r'\dfrac{x + 2}{3} = 5': 'given', r'10 - 2x = 4': 'given',
    r'2x + 6 = 18': 'given', r'x + 6 = 9': ('differs', r'2x + 6 = 18'), r'2x = 12': ('same', r'2x + 6 = 18'), r'x = 6': ('solves', r'2x + 6 = 18'),
    r'x + 2 = 15': ('same', r'\dfrac{x + 2}{3} = 5'), r'x = 13': ('solves', r'\dfrac{x + 2}{3} = 5'),
    r'-2x = -6': ('same', r'10 - 2x = 4'), r'2x = -6': ('differs', r'10 - 2x = 4'), r'x = 3': ('solves', r'10 - 2x = 4'),
    r'x = -3': 'given',
    r'4x - 1 = 15': 'given', r'x = 2': ('differs', r'4x - 1 = 15'),
    # the word problems
    r'n + 5 = 17': 'given', r'6n = 54': 'given', r'n = 9': ('solves', r'6n = 54'),
}

# Numbers the lesson text says are equal: (left, right, equal?, the words that say so).
# The checker works out both sides, and it looks for the words in the lesson, so a changed sentence has to be checked again here.
IDENTITIES = [
    (r'5 + 4 \cdot 5', r'25', True, r'The cart reaches $25$ meters per second after $5$ seconds'),
    (r'9 - 4', r'5', True, r'$9 - 4$ is $5$'),
    (r'28 \div 4', r'7', True, r'$28 \div 4$ is $7$'),
    (r'-28 \div 4', r'-7', True, r'$-28 \div 4$ is $-7$'),
    (r'3(4)', r'12', True, r'$3(4)$ is $12$'),
    (r'12 - 5', r'7', True, r'$12 - 5$ is $7$'),
    (r'4 - 9', r'-5', True, r'gives $x = 4 - 9$, which is $-5$'),
    (r'-5 + 9', r'4', True, r'$-5 + 9$ is $4$'),
    (r'4 \div 20', r'\dfrac{1}{5}', True, r'Dividing $4$ by $20$ gives $\dfrac{1}{5}$'),
    (r'12 \div (-3)', r'-4', True, r'$12 \div (-3)$ is $-4$'),
    (r'2(-3) + 9', r'3', True, r'it reads $2(-3) + 9$, which is $-6 + 9$, or $3$'),
    (r'-6 + 9', r'3', True, r'which is $-6 + 9$, or $3$'),
    (r'4(2) - 1', r'7', True, r'gives $4(2) - 1$, which is $7$'),
]
