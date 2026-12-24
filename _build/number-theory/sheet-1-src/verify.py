#!/usr/bin/env python3
"""Check the mathematics in Number Theory 1: Modular Arithmetic.

1. Structured data: every drill answer is recomputed from its numbers; proof-builder orders are valid.
2. Scanner: every purely numeric statement inside $...$ anywhere in the sheet source is evaluated:
   arithmetic chains (53 - 18 = 35 = 5 \\cdot 7), division lines (-17 = (-4)(5) + 3),
   remainders (-17 \\bmod 5 = 3) and numeric congruences (100 \\equiv 16 \\pmod{12}).
   Statements that are false on purpose (quiz distractors, labelled non-examples) must be listed in
   INTENDED_FALSE, so an accidental false statement is reported.
3. Hand-written assertions for claims the scanner cannot read (word problems, tables, chains).
Usage: python3 verify.py     (exit code 1 on any failure)"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content_data as C

fails, checks = [], 0
def check(cond, label):
    global checks
    checks += 1
    if not cond:
        fails.append(label)

# ───────── 1. structured data ─────────
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k = d['kind']
    if k == 'mod':
        check(d['ans'] == d['a'] % d['n'] and 0 <= d['ans'] < d['n'], lab)
    elif k == 'qr':
        check(d['q_ans'] * d['n'] + d['r_ans'] == d['a'] and 0 <= d['r_ans'] < d['n'], lab)
        check((d['q_ans'], d['r_ans']) == divmod(d['a'], d['n']), lab + ' divmod')
    elif k == 'cong':
        check(d['ans'] == ((d['a'] - d['b']) % d['n'] == 0), lab)
    elif k == 'k':
        check((d['a'] - d['b']) == d['ans'] * d['n'], lab)
    elif k == 'expr':
        check(d['ans'] == eval(d['expr'], {'__builtins__': {}}) % d['n'], lab)
    else:
        check(False, lab + ' unknown kind')
    check(d['type'] in ('num', 'qr', 'tf'), lab + ' type')
    if d['type'] == 'num':
        check(d['kind'] in C.DRILL_HINT, lab + ' has a hint')
# Quiz options are shuffled on screen, so an explanation must not point at an option by its position.
import re as _re
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        check(not _re.search(r'\b(first|second|third|fourth|last) (option|statement|set|choice|one)\b|\bthe (third|fourth) ', q['exp'], flags=_re.I),
              '%s q%d explanation refers to an option by position' % (qid, i + 1))
# For each proof: line -> the lines that must already be on the page.
DEPS = [
    {1: [0], 2: [1], 3: [2], 4: [3], 5: [4]},                      # transitive: a straight chain
    {1: [0], 2: [1], 3: [2], 4: [3], 5: [4], 6: [5]},              # product rule: a straight chain
    {1: [0], 2: [1], 3: [0], 4: [2, 3], 5: [4]},                   # remainder unique: the bound (3) only needs the givens
    {1: [0], 2: [1], 4: [3], 5: [2, 4]},                           # n classes: two independent halves, then the conclusion
]
import itertools
for pi, p in enumerate(C.PROOFS):
    n = len(p['steps'])
    for alt in p['alt']:
        check(sorted(alt) == list(range(n)) and alt != list(range(n)), p['title'] + ' alt order is a permutation')
    # the accepted orders must be exactly the orders in which each line comes after the lines it depends on
    valid = [list(o) for o in itertools.permutations(range(n)) if all(o.index(d) < o.index(i) for i, ds in DEPS[pi].items() for d in ds)]
    accepted = [list(range(n))] + [list(a) for a in p['alt']]
    check(sorted(valid) == sorted(accepted), p['title'] + ': accepted orders match the valid ones (%d valid, %d accepted)' % (len(valid), len(accepted)))
    check(p['ref'] in ('t1', 't2', 't3', 't4'), p['title'] + ' ref')
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        lens = [len(re.sub(r'\\[a-z]+|[${}]', '', o)) for o in q['opts']]
        check(lens[0] <= max(lens[1:]) + 6, '%s q%d: the correct option is noticeably the longest %s' % (qid, i + 1, lens))
        check(len(set(q['opts'])) == 4, '%s q%d options are distinct' % (qid, i + 1))
check(len(C.CHECKLIST) == 12, 'checklist has 12 items (the tab text says 12)')
check(len(C.DRILL) == 20, 'drill has 20 items (the tab text says 20)')

# ───────── 2. scanner ─────────
def py(expr):
    """LaTeX numeric expression -> Python expression, or None if it is not purely numeric."""
    e = expr.strip()
    e = e.replace('{,}', '').replace('\\,', '').replace('\\ ', ' ').replace('\\big', '').replace('\\cdot', '*').replace('\\times', '*')
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d)', r'**\1', e)
    if not re.fullmatch(r'[0-9+\-*() ]+', e) or not re.search(r'\d', e):
        return None
    e = re.sub(r'(\d|\))\s*\(', r'\1*(', e)          # 3(7) and (-4)(5) mean multiplication
    return e

def val(expr):
    e = py(expr)
    if e is None:
        return None
    try:
        return eval(e, {'__builtins__': {}})
    except Exception:
        return None

INTENDED_FALSE = {
    # labelled as false or as a non-example in the sheet itself
    r'3 \equiv 0 \pmod 6',            # tab 4 and quiz explanation: the false conclusion of cancelling
    r'15 = 3',                        # tab 1: "15 = 3 is false"
    r'7 \mid 12',                     # tab 1: shown and labelled as false
    r'1234 \equiv 34 \pmod 7',        # Example 2(b): a question whose answer is no
    r'-11 \equiv 11 \pmod 4',         # flashcard question whose answer is no
}

def scan(text, where):
    for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        m = (seg[0] or seg[1]).replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&').strip()
        m = re.sub(r'\\boxed\{(.*)\}', r'\1', m)
        m = re.sub(r'\\(?:quad|qquad)\b|\\text\{[^}]*\}', ' ; ', m)
        for part in re.split(r';|,(?!\})', m):
            stmt = part.strip().rstrip('.')
            if not stmt or not re.search(r'\d', stmt):
                continue
            ok = None
            mm = re.fullmatch(r'(.+?)\\(not\\)?equiv(.+?)\\pmod\s*\{?(\d+)\}?', stmt)
            if mm:
                a, b, n = val(mm.group(1)), val(mm.group(3)), int(mm.group(4))
                if a is None or b is None:
                    continue
                ok = ((a - b) % n == 0) != bool(mm.group(2))
            elif '\\bmod' in stmt:
                mm = re.fullmatch(r'\(?(.+?)\)?\s*\\bmod\s*(\d+)\s*=\s*(-?\d+)', stmt)
                if not mm:
                    continue
                a = val(mm.group(1))
                if a is None:
                    continue
                ok = (a % int(mm.group(2)) == int(mm.group(3)))
            elif re.search(r'\\n?mid', stmt):
                mm = re.fullmatch(r'(\d+)\s*\\(n?)mid\s*(.+)', stmt)
                if not mm:
                    continue
                b = val(mm.group(3))
                if b is None:
                    continue
                ok = (b % int(mm.group(1)) == 0) != (mm.group(2) == 'n')
            elif '=' in stmt and '\\' not in stmt.replace('\\cdot', '').replace('\\,', '').replace('\\big', '').replace('\\ ', '') and not re.search(r'[<>]|\\l[et]|\\g[et]', stmt):
                sides = [val(s) for s in stmt.split('=')]
                if any(s is None for s in sides):
                    continue
                ok = all(s == sides[0] for s in sides)
            else:
                continue
            global checks
            checks += 1
            if not ok and stmt not in INTENDED_FALSE:
                fails.append('%s: false statement  $%s$' % (where, stmt))

for name in ('body_top.html', 'tabs_a.html', 'tabs_b.html', 'practice.html', 'fc_data.txt'):
    scan(open(os.path.join(HERE, name), encoding='utf-8').read(), name)
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        scan(q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'], '%s q%d' % (qid, i + 1))   # distractors are skipped on purpose
for i, d in enumerate(C.DRILL):
    if d['type'] != 'tf':
        scan(d['q'], 'drill %d question' % (i + 1))
    scan(d['sol'], 'drill %d solution' % (i + 1))
for p in C.PROOFS:
    for s in p['steps']:
        scan(s[0] + ' ' + s[1], p['title'])

# ───────── 3. hand-written assertions ─────────
A = check
# symbol key, cheat sheet and facts box
A(21 % 7 == 0 and 0 % 7 == 0 and -7 % 7 == 0 and 12 % 7 != 0, 'divides examples')
A((-2 - 5) == 7 * (-1), '-2 = 5 mod 7 example')
A((15 - 3) % 12 == 0, '15 and 3 on a 12-hour clock')
A(23 == 3 * 7 + 2, '23 = 3*7 + 2')
A(-2 % 7 == 5 and -17 % 5 == 3 and -15 % 5 == 0, 'facts box remainders')
A(17 % 5 == 2 and (17 - 7) % 5 == 0, 'two uses of mod examples')
A([(-9 + 7 * k) for k in range(5)] == [-9, -2, 5, 12, 19], '[5] mod 7 members')
A((38 % 7, 45 % 7, 17 % 7) == (3, 3, 3) and (38 * 45 + 17) % 7 == 5 and 3 * 3 + 3 == 12 and 12 % 7 == 5, 'reduce-first example')
A(38 * 45 + 17 == 1727 == 246 * 7 + 5, 'long way 1727')
A(pow(6, 100, 7) == 1 and (6 - (-1)) % 7 == 0, '6^100 mod 7')
A((2 * 3 - 2 * 0) % 6 == 0 and (3 - 0) % 6 != 0, 'cancel counterexample 1')
A((2 * 4 - 2 * 1) % 6 == 0 and (4 - 1) % 6 != 0, 'cancel counterexample 2')
A(all((x * x) % 4 in (0, 1) for x in range(-50, 50)), 'squares mod 4')
# tab 1
A(53 - 18 == 35 == 5 * 7 and 53 == 7 * 7 + 4 and 18 == 2 * 7 + 4, '53 and 18 mod 7')
A((9 - 4) % 3 != 0 and (9 - 4) % 5 == 0 and 5 == 1 * 3 + 2, '9 and 4')
A((-11 + 11) == 0 and (-11 - 11) == -22 and -22 % 4 != 0, '-11 and 11 mod 4')
# tab 2
for a, n, q, r in [(23, 7, 3, 2), (14, 7, 2, 0), (3, 7, 0, 3), (-2, 7, -1, 5), (-17, 5, -4, 3)]:
    A(divmod(a, n) == (q, r), 'division table row %d' % a)
A(-20 == -4 * 5 and -17 - (-20) == 3, 'method A')
A([-17 + 5 * i for i in range(1, 5)] == [-12, -7, -2, 3], 'method B')
A(17 == 3 * 5 + 2 and 5 - 2 == 3 and -15 % 5 == 0, 'method C')
A(-17 // 5 == -4 and -17 / 5 == -3.4 and -17 + 20 == 3, 'floor shortcut')
A(-17 == -3 * 5 - 2 and 14 == 1 * 7 + 7 and 14 == 2 * 7, 'mistake lines are correct arithmetic')
A(23 % 7 == 2 and 7 % 23 == 7, 'swapped roles')
A(divmod(-38, 9) == (-5, 7), '-38 mod 9')
A(min({12, 5, 40, 9}) == 5, 'well-ordering example')
import math
A(int(math.fmod(-17, 5)) == -2, 'truncating remainder (JavaScript, C, Java) is -2')
# proof of Theorem 2 (floor version) and the drop-down on why the floor exists
A(math.floor(3.4) == 3 and math.floor(5) == 5 and math.floor(-3.4) == -4, 'floor examples')
A(-17 / 5 == -3.4 and math.floor(-3.4) == -4 and -4 <= -3.4 < -3 and -20 <= -17 < -15 and 0 <= 3 < 5 and -17 == -4 * 5 + 3,
  'floor proof followed with a = -17 and n = 5')
RNG = [(a, n) for a in range(-60, 61) for n in range(1, 13)]
A(all(math.floor(a / n) == a // n for a, n in RNG), 'floor of a/n is integer floor division')
A(all((a // n) <= a / n < (a // n) + 1 and (a // n) * n <= a < (a // n) * n + n and 0 <= a - (a // n) * n < n for a, n in RNG),
  'floor proof steps 1 to 4 for a from -60 to 60 and n from 1 to 12')
A(all(a + abs(a) * n >= a + abs(a) >= 0 for a, n in RNG), 'S is not empty: k = -|a|')
A(all(max(k for k in range(-80, 81) if a - k * n >= 0) == a // n
      and min(a - k * n for k in range(-80, 81) if a - k * n >= 0) == a - (a // n) * n for a, n in RNG),
  'smallest element of S comes from the largest k, which is the floor')
# the printed numbers of the floor proof, rebuilt from the computation and matched against the page source
_t2 = open(os.path.join(HERE, 'tabs_a.html'), encoding='utf-8').read()
_a, _n = -17, 5; _x = _a / _n; _q = math.floor(_x); _r = _a - _q * _n
for _s in ['$a = %d$ and $n = %d$, so $a/n = %s$ and $q = \\lfloor %s \\rfloor = %d$' % (_a, _n, _x, _x, _q),
           'Step 1 reads $%d \\le %s &lt; %d$' % (_q, _x, _q + 1),
           'Step 2 reads $%d \\le %d &lt; %d$' % (_q * _n, _a, _q * _n + _n),
           'Step 3 reads $0 \\le %d &lt; %d$' % (_r, _n),
           'So $r = %d$, and the line is $%d = (%d)(%d) + %d$' % (_r, _a, _q, _n, _r),
           '$\\lfloor 3.4 \\rfloor = %d$, $\\lfloor 5 \\rfloor = %d$ and $\\lfloor -3.4 \\rfloor = %d$' % (math.floor(3.4), math.floor(5), math.floor(-3.4)),
           'For $%s$ you can see that it is $%d$' % (_x, _q),
           'For $a = %d$ and $n = %d$: $a/n = %s$, so $q = %d$ and $r = %d + %d = %d$' % (_a, _n, _x, _q, _a, -_q * _n, _r)]:
    A(_t2.count(_s) == 1, 'printed line matches the computation: ' + _s)
A(-17 % 5 == 3 and ((int(math.fmod(-17, 5)) + 5) % 5) == 3, 'Python result and the fix')
# tab 3
A([k * 7 for k in range(-2, 3)] == [-14, -7, 0, 7, 14], '[0] mod 7')
A((5 - 12) % 7 == 0 and (5 + 2) % 7 == 0, '[5] = [12] = [-2]')
A(-3 % 10 == 7, '-3 is in [7] mod 10')
A(all(len({x % n for x in range(-100, 100)}) == n for n in range(1, 13)), 'exactly n classes')
# tab 4
A((3 + 5) % 7 == 1 and (3 * 5) % 7 == 1 and (10 + 12) % 7 == 1 and (10 * 12) % 7 == 1 and 10 % 7 == 3 and 12 % 7 == 5, 'class arithmetic mod 7')
A(5 % 3 == 2 and pow(2, 5, 3) == 2 and pow(2, 2, 3) == 1, 'exponent cannot be reduced')
A((pow(6, 100) + 15) % 7 == 2 and 15 % 7 == 1, 'writing-it-up example')
A([((3 + 7 * s) + (5 + 7 * t)) % 7 for s, t in [(0, 0), (1, 1), (-1, -2)]] == [1, 1, 1], 'widget start rows, sums')
A([((3 + 7 * s) * (5 + 7 * t)) % 7 for s, t in [(0, 0), (1, 1), (-1, -2)]] == [1, 1, 1], 'widget start rows, products')
# tab 5
A(divmod(100, 7) == (14, 2) and divmod(-100, 7) == (-15, 5) and -105 == -15 * 7 and -98 == -14 * 7, 'example 1')
A((1234 - 34) == 1200 == 12 * 100 and divmod(1200, 7) == (171, 3), 'example 2')
A(divmod(110, 12) == (9, 2) and 100 % 12 == 4 and 14 % 12 == 2, 'example 3')
days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
A(days[(days.index('Wednesday') + 100) % 7] == 'Friday', 'example 4')
A((52 % 9, 31 % 9, 19 % 9) == (7, 4, 1) and 7 * 4 - 1 == 27 and 52 * 31 - 19 == 1593 == 177 * 9, 'example 5')
A([pow(7, k, 10) for k in (1, 2, 3, 4)] == [7, 9, 3, 1] and 123 == 4 * 30 + 3 and pow(7, 123, 10) == 3, 'example 6')
A(5 + 2 + 7 + 4 == 18 and 5274 == 586 * 9 and all(n % 9 == sum(map(int, str(n))) % 9 for n in range(1, 20000)), 'example 7')
A((1 - 9) % 8 == 0 and (1 - 3) % 8 != 0, 'example 8')
A(1000003 == 4 * 250000 + 3 and math.isqrt(1000003) ** 2 != 1000003, 'example 9')
A((5 + 9) % 12 == 2 and sorted(x for x in range(6) if (2 * x) % 6 == 4) == [2, 5], 'example 10')
A([(2 * x) % 6 for x in range(6)] == [0, 2, 4, 0, 2, 4], 'example 10 table')
# quizzes
A(divmod(-2, 7) == (-1, 5), 'qa3')
A(-38 == -5 * 9 + 7 == -4 * 9 - 2 == -6 * 9 + 16 and -4 * 9 + 2 == -34, 'qb1 options')
A([(100 - 16) % 12, (100 - 18) % 12 != 0, (50 - 15) % 12 != 0, (-7 - 7) % 12 != 0] == [0, True, True, True], 'qb2 exactly one true')
A(days[(days.index('Saturday') + 200) % 7] == 'Wednesday' and 200 == 28 * 7 + 4, 'qb3')
A(pow(3, 50, 10) == 9 and [pow(3, k, 10) for k in (1, 2, 3, 4)] == [3, 9, 7, 1] and 50 == 4 * 12 + 2, 'qb4')
A((64 * 23 + 11) % 6 == 1 and (64 % 6, 23 % 6, 11 % 6) == (4, 5, 5), 'qb5')
A((-3 - 7) % 10 == 0 and (-3 - 3) % 10 != 0 and (13 - 31) % 10 != 0, 'qb6')
A((2 * 4 - 2 * 1) % 6 == 0 and (4 - 1) % 6 != 0 and (2 * 4 - 2 * 1) % 7 != 0 and (2 + 4 - 2 - 1) % 3 == 0 and (4 - 1) % 3 == 0, 'qb8')
A([x for x in range(11) if (x - 4 - 10) % 11 == 0] == [3], 'qb9')
A([5551 % 4, 5541 % 4, 5544 % 4, 5545 % 4] == [3, 1, 0, 1], 'qb10')
A((6 - 0) % 6 == 0 and (3 - 0) % 6 != 0, 'qa8 explanation')
# flashcards and drill word problems
A((10 + 100) % 12 == 2 and (9 + 50) % 12 == 11 and (1 + 45) % 7 == 4 and days[4] == 'Thursday', 'clock and day cards')
A(pow(10, 33, 11) == 10 and pow(2, 7, 9) == 2 and 128 == 14 * 9 + 2 and (47 % 5, 29 % 5, 13 % 5) == (2, 4, 3), 'drill powers and reductions')

# The induction proof of rule (4) writes out the inductive hypothesis and the goal in full ("That is, assume: ..."),
# so that a reader can match them against the last line of the step. The same wording is used in every sheet.
_ind = open(os.path.join(HERE, 'tabs_b.html'), encoding='utf-8').read()
_ind = _ind[_ind.index('Proof of (4), by induction'):]
_ind = _ind[:_ind.index('End of proof')]
_seq = ['Assume $P(k)$ is true for some integer $k \\ge 1$. That is, assume:', '$$a^k \\equiv b^k \\pmod n.$$',
        'This assumption is called the inductive hypothesis. The goal is to show $P(k+1)$, that is:', '$$a^{k+1} \\equiv b^{k+1} \\pmod n.$$',
        '$$a^k \\cdot a \\equiv b^k \\cdot b \\pmod n.$$', 'so $a^{k+1} \\equiv b^{k+1} \\pmod n$. That is the statement of $P(k+1)$, so $P(k+1)$ is true.']
_pos = [_ind.find(t) for t in _seq]
check(all(q >= 0 for q in _pos) and _pos == sorted(_pos), 'induction proof of rule (4): the hypothesis and the goal are written out in full, in order: %s' % _pos)
check(_ind.count('Base case') == 1 and _ind.count('Inductive step') == 1 and _ind.count('Conclusion') == 1, 'induction proof of rule (4): base case, inductive step, conclusion')

# ───────── the proof kit: layout done while the page is assembled ─────────
# assemble.py hands every static part to the shell's proof kit, which stacks each Key, turns each citation of a theorem
# into a link that shows the statement, and stacks long chains of equalities (see the notes at the top of proofkit.py).
# The sources checked above keep their plain form. This block runs the same layout on them and checks the result:
# every citation finds its theorem, every link has a target, no Key with a "name: meaning" part is left on one line,
# and the numbers below are the ones that were read through when they were pinned. When a number changes, read the
# new layout (python3 <shell>/proofkit.py --report <this folder>), look at the page, and then update KIT_COUNTS.
# NT_SHELL names the shell folder when the sources are checked away from it (the planted-error tests do that).
SHELL = os.environ.get('NT_SHELL') or next(p for p in (os.path.join(HERE, '..', d) for d in ('shell', 'build', '_build')) if os.path.isfile(os.path.join(p, 'head.html')))
sys.path.insert(1, SHELL)
import proofkit
KIT_COUNTS = {'keys': 15,
              'key rows': 45,
              'key notes': 4,
              'keys left as sentences': 1,
              'links': 10,
              'links to other sheets': 0,
              'citations left as text': 12,
              'statements stored': 0,
              'chains stacked': 0}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=1)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

print('%d checks run' % checks)
if fails:
    print('%d FAILED:' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('all checks passed')
