# -*- coding: utf-8 -*-
"""Algebra Foundations: the series table, shared by every sheet.

One place for the 21 sheet titles, their units, their file names and whether each is in the library yet.
A sheet that names another sheet (the prerequisite check, the Exit Ticket) reads the title from here,
and links to it only when `built` is True.  When a sheet is filed, set its `built` flag and rebuild the
sheets that name it.
"""

SERIES = 'Algebra Foundations'
FOLDER = 'algebra-foundations'            # the library folder the sheets live in
SUBJECT_KEY = 'algebra-foundations'       # the catalog subject

UNITS = [
    ('A', 'Numbers Algebra Runs On'),
    ('B', 'Expressions and Equations'),
    ('C', 'Lines and Systems'),
    ('D', 'Exponents, Polynomials and Factoring'),
    ('E', 'Radicals, Quadratics and Functions'),
    ('F', 'Rational Expressions and Final Review'),
]

# number: (unit, title, built)
SHEETS = {
    1: ('A', 'Signed Numbers and Order of Operations', False),
    2: ('A', 'Fraction Operations', False),
    3: ('B', 'Expressions: Evaluate, Combine, Distribute', False),
    4: ('B', 'One- and Two-Step Equations', False),
    5: ('B', 'Multi-Step Equations', True),
    6: ('B', 'Rearranging Formulas', False),
    7: ('B', 'Inequalities and Absolute Value', False),
    8: ('C', 'Slope and Graphing Lines', False),
    9: ('C', 'Writing Equations of Lines', False),
    10: ('C', 'Systems of Linear Equations', False),
    11: ('D', 'Exponent Rules', False),
    12: ('D', 'Adding, Subtracting and Multiplying Polynomials', False),
    13: ('D', 'Factoring: GCF, the X Method and Difference of Squares', False),
    14: ('D', 'Factoring: The Box Method and Factoring Completely', False),
    15: ('D', 'Solving Quadratics by Factoring', False),
    16: ('E', 'Radicals and Rational Exponents', False),
    17: ('E', 'Completing the Square and the Quadratic Formula', False),
    18: ('E', 'Function Notation', False),
    19: ('F', 'Rational Expressions', False),
    20: ('F', 'Radical and Rational Equations', False),
    21: ('F', 'Skills Check and Final Review', False),
}

# ---- what the library catalog says about the series (filing/file_sheet.py writes these into catalog.js) ----
SUBJECT_NAME = SERIES
SUBJECT_AREA = 'math'
SUBJECT_TAG = 'AlgF'                       # the letters on the subject's tile
SUBJECT_BEFORE = 'algebra'                 # the tile sits in front of this subject
SUBJECT_BLURB = ('The procedures of Algebra 1 and early Algebra 2, one sheet per topic: worked steps, common mistakes '
                 'to check, and practice that checks your answers. Sheets are added as they are finished.')
UNIT_BLURBS = {
    'A': 'Signed numbers, order of operations, and fraction operations.',
    'B': 'Simplifying expressions, then solving equations and inequalities one move at a time.',
    'C': 'Slope, graphing and writing equations of lines, and systems of two equations.',
    'D': 'Exponent rules, polynomial operations, and factoring with the X method and the box method.',
    'E': 'Radicals, completing the square, the quadratic formula, and function notation.',
    'F': 'Rational expressions, radical and rational equations, and a final skills check.',
}
LEVELS = ['Foundations', 'High School']
FORMAT = 'Interactive worksheet'
CONTENT = 'theory+practice'


def unit_name(letter):
    return dict(UNITS)[letter]


def full_title(n):
    return '%s %d: %s' % (SERIES, n, SHEETS[n][1])


def file_name(n):
    """Algebra-Foundations-5-Multi-Step-Equations.html"""
    words = SHEETS[n][1]
    for ch in ':,':
        words = words.replace(ch, '')
    words = '-'.join(words.replace('- ', ' ').split())      # "One- and Two-Step" becomes "One-and-Two-Step"
    return 'Algebra-Foundations-%d-%s.html' % (n, words)


def sheet_ref(n):
    """What a page needs to name another sheet: its title, and its file when it is in the library."""
    return {'n': n, 'title': full_title(n), 'href': file_name(n) if SHEETS[n][2] else None}
