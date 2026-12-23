#!/usr/bin/env python3
"""Answer checker for the SAT Math sheet Center, Spread and Data Displays (build_statistics1.py, same folder).

Three layers, each reading the builder's own content:
1. Answers. Every keyed answer is recomputed here from data typed into THIS file (the checker's own copy of each
   list, table and figure), with Python's fractions and statistics modules. For a multiple-choice question whose
   choices are statements, each statement is evaluated from the data and exactly one may be true.
2. Numbers. Every number printed in a question, solution, explanation, rule example or common mistake has to be a
   value the checker can derive from that item's data (a data value, a count, a total, a mean, a median, a position,
   a quartile, a cutoff and so on). Figures: FIG_DATA has to match the checker's copy, and each description for
   screen readers has to state the same numbers.
3. Fingerprints. The ordered list of numbers in every text field is compared with the list recorded when the sheet
   was last checked by hand (FP at the foot of this file). This catches a wrong number that happens to equal some
   other value in the same item. Set VERIFY_NO_FINGERPRINTS=1 to switch this layer off.
   After an intended content change: python3 verify_statistics1.py --write-fingerprints

Run: python3 verify_statistics1.py     (exit code 0 and a count of checks when everything agrees)"""
import os, re, sys, json, hashlib, statistics
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import build_statistics1 as B

CHECKS = 0
FAILS = []


def ok(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(label)


# ---------------------------------------------------------------- reading numbers out of sheet text
WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}


def plain(text):
    t = re.sub(r'<[^>]+>|&#?\w+;', ' ', text)
    t = re.sub(r'Step \d+:|Rule \d+|Rules \d+ and \d+|Q_\d|Move \d+', ' ', t)
    return t.replace('−', '-')


def numbers(text):
    return [Fr(x) for x in re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?', plain(text))]


def val(s):
    """A typed answer or a one-number choice as a Fraction."""
    s = plain(s).replace('$', '').replace('\\%', '').replace(',', '').strip()
    if '/' in s:
        a, b = s.split('/')
        return Fr(a) / Fr(b)
    return Fr(s)


# ---------------------------------------------------------------- statistics, done the checker's way
def mean(v): return Fr(sum(v), len(v))


def median(v):
    s = sorted(v); n = len(s)
    return Fr(s[n // 2]) if n % 2 else Fr(s[n // 2 - 1] + s[n // 2], 2)


def modes(v):
    top = max(v.count(x) for x in v)
    return sorted(set(x for x in v if v.count(x) == top))


def quartiles(v):
    s = sorted(v); n = len(s)
    return median(s[:n // 2]), median(s[(n + 1) // 2:])


def sd(v): return statistics.pstdev([float(x) for x in v])


def expand(freq): return [x for x, c in freq for _ in range(c)]


def derived(v, freq=None):
    """Every number a worked solution could fairly print about the list v."""
    s = sorted(v); n = len(s)
    out = set(Fr(x) for x in s)
    out |= {Fr(n), Fr(sum(s)), mean(s), median(s), Fr(s[0]), Fr(s[-1]), Fr(s[-1] - s[0]), Fr(n + 1, 2), Fr(n + 1), Fr(n // 2), Fr(n // 2 + 1), Fr((n + 1) // 2)}
    out |= set(Fr(m) for m in modes(s)) | set(Fr(s.count(x)) for x in s)
    out |= set(abs(Fr(x) - mean(s)) for x in s)
    if n >= 4:
        q1, q3 = quartiles(s); iqr = q3 - q1
        out |= {q1, q3, iqr, Fr(3, 2), Fr(3, 2) * iqr, q1 - Fr(3, 2) * iqr, q3 + Fr(3, 2) * iqr}
    if freq:
        run = 0
        for x, c in freq:
            out |= {Fr(c), Fr(x * c), Fr(run + 1), Fr(run + c)}
            run += c
    return out


def within(text, allowed, label):
    bad = [str(x) for x in numbers(text) if x not in allowed]
    ok(not bad, label + ': number(s) the checker cannot derive: ' + ', '.join(bad))


def F(*xs): return set(Fr(str(x)) for x in xs)


FIELDS = {}          # label -> text, for the fingerprint layer


def field(label, text, allowed):
    FIELDS[label] = text
    within(text, allowed, label)


def typed(label, accept, answer):
    ok(len(accept) >= 1 and all(val(a) == answer for a in accept), label + ': accepted answers %r do not all equal %s' % (accept, answer))
    ok(len(set(accept)) == len(accept), label + ': a repeated accepted answer')


def choice(label, opts, correct, truths):
    """truths: one boolean per choice, worked out by the checker."""
    ok(len(opts) == 4 and len(set(opts)) == 4, label + ': four different choices expected')
    ok(len(truths) == len(opts) and sum(1 for t in truths if t) == 1, label + ': the checker finds %d true choice(s)' % sum(1 for t in truths if t))
    ok(0 <= correct < len(truths) and truths[correct], label + ': the keyed choice is not the one the checker finds')


def numeric_choice(label, opts, correct, answer):
    choice(label, opts, correct, [val(o) == answer for o in opts])


# ---------------------------------------------------------------- the checker's own copy of every figure
FIGS = {
    'r_dot': ('dot', [[(1, 1), (2, 4), (3, 2), (4, 2), (7, 1)]], (1, 7)),
    'r_sdA': ('dot', [[(4, 1), (5, 2), (6, 4), (7, 2), (8, 1)]], (2, 10)),
    'r_sdB': ('dot', [[(2, 2), (3, 1), (4, 1), (6, 2), (8, 1), (9, 1), (10, 2)]], (2, 10)),
    's2': ('dot', [[(1, 4), (2, 3), (3, 2), (4, 1), (5, 1), (7, 2)]], (1, 7)),
    'f_dot': ('dot', [[(5, 1), (6, 2), (7, 6), (8, 3), (9, 2), (10, 1)]], (5, 10)),
    'p2': ('dot', [[(0, 3), (1, 4), (2, 3), (3, 1), (4, 1)]], (0, 4)),
    'p6': ('dot', [[(10, 1), (11, 2), (12, 4), (13, 2), (14, 1)], [(10, 3), (11, 1), (12, 2), (13, 1), (14, 3)]], (10, 14)),
    'r_hist': ('hist', [0, 10, 20, 30, 40, 50], [3, 8, 6, 2, 1]),
    'p8': ('hist', [60, 65, 70, 75, 80, 85], [2, 5, 9, 6, 3]),
    'c4': ('hist', [0, 10, 20, 30, 40, 50], [4, 7, 5, 3, 1]),
    'r_box': ('box', [(12, 18, 24, 33, 40)], (10, 42)),
    's5': ('box', [(14, 20, 26, 30, 44), (18, 22, 24, 34, 38)], (10, 46)),
    'f_box': ('box', [(5, 9, 16, 21, 32)], (0, 35)),
    'p5': ('box', [(20, 26, 32, 38, 46), (24, 28, 34, 36, 50)], (18, 52)),
}


def check_figures():
    ok(sorted(B.FIG_DATA) == sorted(FIGS), 'figures: the builder and the checker list different figures')
    ok(B.N_FIGS == len(FIGS), 'figures: N_FIGS')
    for name, spec in FIGS.items():
        d = B.FIG_DATA.get(name)
        if not d:
            continue
        lab = 'figure ' + name
        ok(d['kind'] == spec[0], lab + ': kind')
        alt_nums = [int(x) for x in re.findall(r'\d+', d['alt'])]
        alt_words = [WORDS[w] for w in re.findall(r'\b(' + '|'.join(WORDS) + r')\b(?= dots?)', d['alt'])]
        if spec[0] == 'dot':
            sets = [sorted((int(k), c) for k, c in st['counts'].items()) for st in d['sets']]
            ok(sets == [sorted(s) for s in spec[1]], lab + ': dots do not match the checker\'s data')
            ok((d['lo'], d['hi']) == spec[2], lab + ': axis ends')
            ok(all(d['lo'] <= x <= d['hi'] for s in spec[1] for x, _ in s), lab + ': a dot is off the axis')
            ok(alt_words == [c for s in spec[1] for _, c in s], lab + ': the description states different dot counts')
            values = [x for s in spec[1] for x, _ in s]
            tail = alt_nums[len(alt_nums) - len(values):]
            ok(tail == values, lab + ': the description states different values')
            FIELDS[lab + ' alt'] = d['alt']
        elif spec[0] == 'hist':
            ok(d['edges'] == spec[1] and d['counts'] == spec[2], lab + ': bars do not match the checker\'s data')
            ok(len(d['edges']) == len(d['counts']) + 1 and max(d['counts']) <= d['ymax'], lab + ': bar count or height of the axis')
            ok(d['ymax'] % d['ystep'] == 0 and all(c % d['ystep'] == 0 for c in d['counts']), lab + ': a bar top is not on a grid line')
            want = [sum(spec[2])] if sum(spec[2]) in alt_nums[:1] else []
            for k, c in enumerate(spec[2]):
                want += [c, spec[1][k], spec[1][k + 1]]
            ok(alt_nums == want, lab + ': the description states different numbers')
            FIELDS[lab + ' alt'] = d['alt']
        else:
            boxes = [(b['min'], b['q1'], b['med'], b['q3'], b['max']) for b in d['boxes']]
            ok(boxes == spec[1], lab + ': boxes do not match the checker\'s data')
            ok((d['lo'], d['hi']) == spec[2], lab + ': axis ends')
            ok(all(list(b) == sorted(b) and d['lo'] <= b[0] and b[4] <= d['hi'] for b in spec[1]), lab + ': five values out of order or off the axis')
            if not d.get('show'):
                ok(all((x - d['lo']) % d['tick'] == 0 for b in spec[1] for x in b), lab + ': a value is not on a tick mark')
            want = [x for b in spec[1] for x in b]
            ok(alt_nums[len(alt_nums) - len(want):] == want, lab + ': the description states different numbers')
            FIELDS[lab + ' alt'] = d['alt']
    used = set(re.findall(r'data-fig="(\w+)"', B.RULES)) | set(s['fig'] for s in B.STEPS if s.get('fig'))
    used |= set(it['fig'] for sec in B.FLUENCY for it in sec['items'] if it.get('fig')) | set(q['fig'] for q in B.GAUNTLET + B.CHALLENGE if q.get('fig'))
    ok(used == set(FIGS), 'figures: used %s, defined %s' % (sorted(used), sorted(FIGS)))


def dots(name, k=0): return expand(FIGS[name][1][k])


def dotfreq(name, k=0): return list(FIGS[name][1][k])


def hist_positions(name, extra=0):
    edges, counts = FIGS[name][1], FIGS[name][2]
    out = set(Fr(e) for e in edges) | set(Fr(c) for c in counts)
    run = 0
    for c in counts:
        out |= {Fr(run + 1), Fr(run + c)}
        run += c
    n = run + extra
    out |= {Fr(run), Fr(n), Fr(n // 2), Fr(n // 2 + 1), Fr((n + 1) // 2), Fr(extra)}
    return out


def hist_median_interval(name, extra_last=0):
    """Index of the bar that holds the median (both middle values, when the count is even)."""
    edges, counts = FIGS[name][1], list(FIGS[name][2])
    counts[-1] += extra_last
    n = sum(counts)
    spots = [(n + 1) // 2] if n % 2 else [n // 2, n // 2 + 1]
    found = set()
    for p in spots:
        run = 0
        for k, c in enumerate(counts):
            run += c
            if p <= run:
                found.add(k); break
    assert len(found) == 1
    return found.pop()


def box(name, k=0): return FIGS[name][1][k]


def boxset(name):
    out = set()
    for b in FIGS[name][1]:
        out |= set(Fr(x) for x in b) | {Fr(b[4] - b[0]), Fr(b[3] - b[1])}
    return out


PCT = F(25, 50, 75)

# ---------------------------------------------------------------- TAB 1: the rules
def rule_blocks():
    parts = re.split(r'(?=<div class="ref-rule(?: ess)?">)|(?=<hr class="ref-divider">)', B.RULES)
    rules = [p for p in parts if p.startswith('<div class="ref-rule')]
    cases = re.findall(r'<div class="ref-case">.*?</div></div>', B.RULES, flags=re.S)
    return parts[0], rules, cases


def examples(block):
    return dict(re.findall(r'<span class="exlab">Example ([A-E])</span>(.*?)</div>\n', block, flags=re.S))


def check_rules():
    intro, rules, cases = rule_blocks()
    ok(len(rules) == 6 and len(cases) == 8, 'rules tab: 6 rules and 8 common mistakes expected, found %d and %d' % (len(rules), len(cases)))
    ok([('ess' in r[:28]) for r in rules] == [True, True, True, True, True, False], 'rules tab: Rules 1 to 5 starred, Rule 6 unstarred')
    ok(B.RULES.count('class="dz-badge"') == 3 and 'move-8' in rules[0] and 'move-7' in rules[1], 'rules tab: Desmos badges on Rules 1 and 2 and in the legend')
    field('rules intro', intro, F(1, 2, 3, 4, 5, 6))

    # Rule 1
    r, e = rules[0], examples(rules[0])
    a = [5, 14, 8, 21, 8, 16]
    ok(sum(a) == 72 and mean(a) == 12 and median(a) == 11 and modes(a) == [8], 'Rule 1 Example A: mean 12, median 11, mode 8')
    field('Rule 1 Example A', e['A'], derived(a))
    known = [76, 85, 90, 79]
    ok(82 * 5 - sum(known) == 80 and mean(known + [80]) == 82, 'Rule 1 Example B: the fifth score is 80')
    field('Rule 1 Example B', e['B'], F(82, 5, 410, 330, 80) | set(map(Fr, known)))
    ok(8 * 15 == 120 and Fr(120 + 33, 9) == 17, 'Rule 1 Example C: new mean 17')
    field('Rule 1 Example C', e['C'], F(8, 15, 120, 33, 153, 9, 17))
    head = r[:r.index('<div class="ref-ex">')]
    ok(Fr(9 + 1, 2) == 5 and Fr(10 + 1, 2) == Fr(11, 2), 'Rule 1: middle positions for 9 and 10 values')
    field('Rule 1 rows', head, F(1, 2, 9, 5, 10, 5.5, 6, 8))
    field('Rule 1 note', r[r.index('<div class="ref-note">'):], F(8, 1))

    # Rule 2
    r, e = rules[1], examples(rules[1])
    d = dots('r_dot')
    ok(len(d) == 10 and sum(d) == 30 and mean(d) == 3 and median(d) == Fr(5, 2), 'Rule 2 Example A: 10 values, mean 3, median 2.5')
    field('Rule 2 Example A', e['A'], derived(d, dotfreq('r_dot')))
    pets = [(0, 6), (1, 9), (2, 7), (3, 2), (4, 1)]
    p = expand(pets)
    ok(len(p) == 25 and sum(p) == 33 and mean(p) == Fr('1.32') and median(p) == 1, 'Rule 2 Example B: 25 households, mean 1.32, median 1')
    ok(numbers(e['B'])[:10] == [Fr(x) for x, _ in pets] + [Fr(c) for _, c in pets], 'Rule 2 Example B: the table does not match the checker\'s data')
    field('Rule 2 Example B', e['B'], derived(p, pets))
    ok(sum(FIGS['r_hist'][2]) == 20 and hist_median_interval('r_hist') == 1, 'Rule 2 Example C: 20 workers, median in the second interval')
    field('Rule 2 Example C', e['C'], hist_positions('r_hist'))
    field('Rule 2 note', r[r.index('<div class="ref-note">'):], F(7, 2))

    # Rule 3
    r, e = rules[2], examples(rules[2])
    a = [12, 15, 16, 18, 19]; b = [12, 15, 16, 18, 49]
    ok(sum(a) == 80 and mean(a) == 16 and median(a) == 16 and sum(b) == 110 and mean(b) == 22 and median(b) == 16, 'Rule 3 Example A')
    field('Rule 3 Example A', e['A'], derived(a) | derived(b))
    s = [38, 41, 44, 45, 47, 52, 160]
    ok(sum(s) == 427 and mean(s) == 61 and median(s) == 45 and sum(1 for x in s if x < mean(s)) == 6, 'Rule 3 Example B: mean 61, median 45, six below the mean')
    field('Rule 3 Example B', e['B'], derived(s) | F(6))
    ok(5 * 30 == 150 and Fr(150 + 30, 6) == 30 and Fr(150 + 42, 6) == 32, 'Rule 3 Example C')
    field('Rule 3 Example C', e['C'], F(5, 30, 150, 180, 42, 192, 32))
    field('Rule 3 rows and note', r[:r.index('<div class="ref-ex">')] + r[r.index('<div class="ref-note">'):], F(3))

    # Rule 4
    r, e = rules[3], examples(rules[3])
    A, Bset = dots('r_sdA'), dots('r_sdB')
    ok(len(A) == 10 and len(Bset) == 10 and mean(A) == 6 and mean(Bset) == 6 and sd(Bset) > sd(A), 'Rule 4 Example A: equal means, Set B more spread out')
    ok(sum(1 for x in A if abs(x - 6) <= 1) > 5 and sum(1 for x in Bset if abs(x - 6) >= 2) > 5, 'Rule 4 Example A: "most values" claims')
    ok(max(A) - min(A) == 4 and max(Bset) - min(Bset) == 8, 'Rule 4 Example A: ranges 4 and 8')
    field('Rule 4 Example A', e['A'], derived(A) | derived(Bset))
    ok(sd([20] * 4) == 0, 'Rule 4 Example B')
    field('Rule 4 Example B', e['B'], F(20, 0))
    u, v = [1, 5, 5, 5, 9], [1, 1, 5, 9, 9]
    ok(mean(u) == 5 and mean(v) == 5 and max(u) - min(u) == 8 == max(v) - min(v) and sd(v) > sd(u), 'Rule 4 Example C')
    field('Rule 4 Example C', e['C'], derived(u) | derived(v))
    w = [37, 40, 43]
    ok(abs(sd([x + 5 for x in w]) - sd(w)) < 1e-12 and mean([x + 5 for x in w]) == mean(w) + 5 and 40 + 5 == 45, 'Rule 4 Example D: adding 5 keeps the spread')
    field('Rule 4 Example D', e['D'], F(40, 3, 5, 45))
    ok(abs(sd([101, 102, 103]) - sd([1, 2, 3])) < 1e-12, 'Rule 4 note: 101, 102, 103 is as spread out as 1, 2, 3')
    field('Rule 4 note', r[r.index('<div class="ref-note">'):], F(101, 102, 103, 1, 2, 3))
    field('Rule 4 rows', r[:r.index('<div class="ref-ex">')], F(4, 0))
    ok(abs(sd([3 * x for x in u]) - 3 * sd(u)) < 1e-12, 'Rule 4: multiplying by k multiplies the standard deviation by k')

    # Rule 5
    r, e = rules[4], examples(rules[4])
    mn, q1, md, q3, mx = box('r_box')
    ok((md, mx - mn, q3 - q1) == (24, 28, 15), 'Rule 5 Example A: median 24, range 28, IQR 15')
    field('Rule 5 Example A', e['A'], boxset('r_box'))
    field('Rule 5 Example B', e['B'], boxset('r_box') | PCT)
    field('Rule 5 rows', r[:r.index('<div class="ref-ex">')], F(25) | F(5))

    # Rule 6
    r, e = rules[5], examples(rules[5])
    a = [4, 9, 11, 15, 17, 22, 24, 30, 35]
    ok(median(a) == 17 and quartiles(a) == (10, 27), 'Rule 6 Example A: median 17, quartiles 10 and 27')
    field('Rule 6 Example A', e['A'], derived(a))
    b = [21, 23, 24, 26, 27, 29, 30, 58]
    q1, q3 = quartiles(b)
    ok((q1, q3) == (Fr('23.5'), Fr('29.5')) and q3 + Fr(3, 2) * (q3 - q1) == Fr('38.5') and [x for x in b if x > Fr('38.5')] == [58], 'Rule 6 Example B: 58 is the one outlier')
    field('Rule 6 Example B', e['B'], derived(b))
    field('Rule 6 rows', r[:r.index('<div class="ref-ex">')], F(1.5, 2))
    field('Rule 5 and 6 notes', rules[4][rules[4].index('<div class="ref-note">'):] + r[r.index('<div class="ref-note">'):], set())

    # common mistakes
    c = cases
    m1 = [9, 2, 7, 4, 6]
    ok(m1[2] == 7 and median(m1) == 6, 'Common mistake 1')
    field('Common mistake 1', c[0], derived(m1))
    ok(median([3, 5, 8, 12]) == Fr('6.5'), 'Common mistake 2')
    field('Common mistake 2', c[1], derived([3, 5, 8, 12]) | F(2))
    ok(5 + 2 + 2 + 1 == 10, 'Common mistake 3')
    field('Common mistake 3', c[2], F(3, 4, 5, 2, 1, 10))
    field('Common mistake 4', c[3], F(4))
    field('Common mistake 5', c[4], F(5))
    field('Common mistake 6', c[5], F(6))
    field('Common mistake 7', c[6], F(7, 25))
    field('Common mistake 8', c[7], F(8))


# ---------------------------------------------------------------- TAB 2: the steps
def check_steps():
    S = B.STEPS
    ok(len(S) == 6 and [s['ess'] for s in S] == [True] * 5 + [False] and B.LAST_STARRED_STEP_INDEX == 4, 'steps: six steps, the first five starred')
    for i, s in enumerate(S):
        ok(s['name'].startswith('Rule %d: ' % (i + 1)), 'step %d: name' % (i + 1))
        for k in ('rule', 'say'):
            FIELDS['step %d %s' % (i + 1, k)] = s[k]

    s = S[0]
    seventh = 7 * 15 - 6 * 14
    ok(seventh == 21, 'step 1: the seventh number is 21')
    field('step 1 problem', s['prob'], F(6, 14, 7, 15))
    field('step 1 solution', s['sol'], F(6, 14, 7, 15, 84, 105, 21))
    field('step 1 mistake', s['trap'], F(15, 16))
    x = 15 * 4 - (9 + 13 + 20)
    typed('step 1 quick check', s['micro']['accept'], Fr(x))
    field('step 1 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], F(9, 13, 20, 15, 4, 60, 42, x))

    s = S[1]
    d = dots('s2')
    ok(s.get('fig') == 's2' and len(d) == 13 and median(d) == 2 and mean(d) == 3 and sum(d) == 39, 'step 2: 13 dots, median 2, mean 3')
    field('step 2 problem', s['prob'], F(13))
    field('step 2 solution', s['sol'], derived(d, dotfreq('s2')) | F(1, 2, 3))
    field('step 2 mistake', s['trap'], F(4))
    ok((d[0] + d[-1]) / 2 == 4, 'step 2 mistake: 4 is the middle of the axis')
    t = [(10, 4), (20, 5), (40, 1)]
    typed('step 2 quick check', s['micro']['accept'], mean(expand(t)))
    field('step 2 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], derived(expand(t), t))

    s = S[2]
    a = [22, 25, 27, 28, 31, 35]; b = a[:-1] + [95]
    ok(mean(a) == 28 and mean(b) == 38 and median(a) == median(b) == Fr('27.5') and sum(a) == 168 and sum(b) == 228, 'step 3: mean 28 to 38, median 27.5')
    field('step 3 problem', s['prob'], derived(a) | derived(b))
    field('step 3 solution', s['sol'], derived(a) | derived(b) | F(60, 10))
    c = [4, 6, 8, 10, 12]; c2 = c[:-1] + [42]
    ok(mean(c) == 8, 'step 3 quick check: the stated mean')
    typed('step 3 quick check', s['micro']['accept'], mean(c2))
    field('step 3 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], derived(c) | derived(c2) | F(30))

    s = S[3]
    A = [70, 78, 80, 80, 82, 90]; Bc = [62, 70, 80, 80, 90, 98]
    ok(max(A) - min(A) == 20 and max(Bc) - min(Bc) == 36 and sum(A) == sum(Bc) == 480 and sd(Bc) > sd(A), 'step 4: ranges 20 and 36, Class B more spread out')
    ok(all(abs(y - 80) >= abs(x - 80) for x, y in zip(A, Bc)), 'step 4 check line: each distance in Class B is at least as large')
    field('step 4 problem', s['prob'], derived(A) | derived(Bc))
    field('step 4 solution', s['sol'], derived(A) | derived(Bc))
    ok(numbers(s['sol'])[-12:] == [abs(Fr(x) - 80) for x in A + Bc], 'step 4: the listed distances from 80')
    typed('step 4 quick check', s['micro']['accept'], Fr(6))
    ok(abs(sd([x + 10 for x in A]) - sd(A)) < 1e-12, 'step 4 quick check: adding 10 keeps the spread')
    field('step 4 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], F(6, 10))

    s = S[4]
    a, b = box('s5', 0), box('s5', 1)
    ok(s.get('fig') == 's5' and a[4] - a[0] == 30 and b[4] - b[0] == 20 and a[3] - a[1] == 10 and b[3] - b[1] == 12, 'step 5: ranges 30 and 20, IQRs 10 and 12')
    field('step 5 solution', s['sol'], boxset('s5'))
    ok(numbers(s['sol'])[:10] == [Fr(x) for x in a + b], 'step 5: the five values listed for each route')
    typed('step 5 quick check', s['micro']['accept'], Fr(52 - 35))
    field('step 5 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], F(35, 52, 17))

    s = S[5]
    a = [3, 8, 10, 13, 14, 16, 19, 21, 23, 26, 50]
    q1, q3 = quartiles(a); cut = q3 + Fr(3, 2) * (q3 - q1)
    ok(numbers(s['prob'])[:11] == [Fr(x) for x in a], 'step 6: the list')
    ok(median(a) == 16 and (q1, q3) == (10, 23) and cut == Fr('42.5') and [x for x in a if x > cut] == [50] and not [x for x in a if x < q1 - Fr(3, 2) * (q3 - q1)], 'step 6: 50 is the one outlier')
    field('step 6 problem', s['prob'], derived(a))
    field('step 6 solution', s['sol'], derived(a))
    field('step 6 mistake', s['trap'], F(1.5))
    typed('step 6 quick check', s['micro']['accept'], 60 + Fr(3, 2) * (60 - 40))
    field('step 6 quick check', s['micro']['q'] + ' | ' + s['micro']['exp'], F(40, 60, 1.5, 20, 30, 90))


# ---------------------------------------------------------------- TAB 3: skill practice
def check_fluency():
    secs = B.FLUENCY
    ok([len(s['items']) for s in secs] == [6, 6, 5, 5, 4, 3], 'skill practice: items per section')
    ok([s['sec'][0] for s in secs] == list('ABCDEF'), 'skill practice: section letters')

    def item(sec, j): return secs[sec]['items'][j]

    def run(label, it, answer, allowed, truths=None):
        if it.get('mc'):
            if truths is None: numeric_choice(label, it['opts'], it['correct'], answer)
            else: choice(label, it['opts'], it['correct'], truths)
            field(label, it['q'] + ' | ' + ' ; '.join(it['opts']) + ' | ' + it['exp'], allowed)
        else:
            typed(label, it['accept'], answer)
            field(label, it['q'] + ' | ' + it['exp'], allowed)

    def listed(label, it, v):
        ok(numbers(it['q'])[:len(v)] == [Fr(x) for x in v], label + ': the list in the question')

    v = [13, 17, 24, 26]; listed('A1', item(0, 0), v); run('A1', item(0, 0), mean(v), derived(v))
    v = [31, 12, 19, 45, 27]; listed('A2', item(0, 1), v); run('A2', item(0, 1), median(v), derived(v))
    v = [6, 15, 9, 22, 11, 30]; listed('A3', item(0, 2), v); run('A3', item(0, 2), median(v), derived(v))
    v = [3, 7, 7, 2, 9, 7, 2]; listed('A4', item(0, 3), v); ok(modes(v) == [7] and v.count(7) == 3, 'A4: 7 appears three times'); run('A4', item(0, 3), Fr(7), derived(v))
    run('A5', item(0, 4), Fr(25 * 3 - 19 - 32), F(3, 25, 19, 32, 75, 24))
    run('A6', item(0, 5), Fr(8 * 11 + 29, 9), F(8, 11, 29, 88, 117, 9, 13))

    d = dots('f_dot'); fr = dotfreq('f_dot')
    ok(item(1, 0).get('fig') == 'f_dot', 'B1: figure')
    run('B1', item(1, 0), Fr(len(d)), derived(d, fr))
    ok(numbers(item(1, 0)['exp'])[:6] == [Fr(c) for _, c in fr], 'B1: the counts in the explanation')
    run('B2', item(1, 1), median(d), derived(d, fr))
    run('B3', item(1, 2), mean(d), derived(d, fr))
    ok(numbers(item(1, 2)['exp'])[:6] == [Fr(x * c) for x, c in fr], 'B3: the products in the explanation')
    t = [(10, 5), (20, 2), (30, 2), (40, 1)]; tv = expand(t)
    ok(numbers(item(1, 3)['q'])[:8] == [Fr(x) for x, _ in t] + [Fr(c) for _, c in t], 'B4: the table')
    run('B4', item(1, 3), mean(tv), derived(tv, t))
    run('B5', item(1, 4), median(tv), derived(tv, t))
    h = ([0, 5, 10, 15, 20], [4, 7, 6, 4])
    FIGS['_b6'] = ('hist', h[0], h[1])
    ok(sum(h[1]) == 21 and numbers(item(1, 5)['q'])[:1] == [Fr(21)], 'B6: 21 values')
    k = hist_median_interval('_b6')
    run('B6', item(1, 5), None, hist_positions('_b6'), [i == k for i in range(4)])
    ok([numbers(o) for o in item(1, 5)['opts']] == [[Fr(h[0][i]), Fr(h[0][i + 1])] for i in range(4)], 'B6: the choices are the four intervals')
    del FIGS['_b6']

    base = [3, 8, 11, 14, 20, 21, 25, 30, 36]; up = base[:-1] + [base[-1] + 40]
    tr = [mean(up) != mean(base) and median(up) == median(base), median(up) != median(base) and mean(up) == mean(base),
          mean(up) != mean(base) and median(up) != median(base), mean(up) == mean(base) and median(up) == median(base)]
    ok(item(2, 0)['opts'] == ["the mean, but not the median", "the median, but not the mean", "both the mean and the median", "neither the mean nor the median"], 'C1: the wording of the choices')
    run('C1', item(2, 0), None, F(9, 40), tr)
    run('C2', item(2, 1), Fr(50 + 7), F(50, 7, 57))
    ok(mean([x + 7 for x in base]) == mean(base) + 7, 'C2: adding 7 to each value adds 7 to the mean')
    run('C3', item(2, 2), Fr(2 * 34), F(34, 2, 68))
    ok(median([2 * x for x in base]) == 2 * median(base), 'C3: doubling doubles the median')
    v = [2, 4, 6, 8, 100]; listed('C4', item(2, 3), v); run('C4', item(2, 3), mean(v) - median(v), derived(v) | {mean(v) - median(v)})
    run('C5', item(2, 4), Fr(5 * 12 - 20, 4), F(5, 12, 20, 60, 40, 4, 10))

    v = [14, 3, 27, 9, 21]; listed('D1', item(3, 0), v); run('D1', item(3, 0), Fr(max(v) - min(v)), derived(v))
    sets = [[5, 5, 5, 5], [4, 5, 5, 6], [1, 5, 5, 9], [3, 5, 5, 7]]
    ok([numbers(o) for o in item(3, 1)['opts']] == [[Fr(x) for x in s] for s in sets] and all(mean(s) == 5 for s in sets), 'D2: the four sets, each with mean 5')
    sds = [sd(s) for s in sets]
    run('D2', item(3, 1), None, F(1, 3, 4, 5, 6, 7, 9), [x == max(sds) and sds.count(x) == 1 for x in sds])
    v = [9] * 5; listed('D3', item(3, 2), v); run('D3', item(3, 2), Fr(0) if sd(v) == 0 else None, F(9, 0))
    run('D4', item(3, 3), Fr(15 * 3), F(15, 3, 45))
    P = [10, 20, 30, 40, 50]; Q = [110, 120, 130, 140, 150]
    ok(numbers(item(3, 4)['q']) == [Fr(x) for x in P + Q] and [q - p for p, q in zip(P, Q)] == [100] * 5, 'D5: the two sets, 100 apart')
    eq = abs(sd(P) - sd(Q)) < 1e-12
    ok(item(3, 4)['opts'] == ["Set Q has the greater standard deviation.", "Set P has the greater standard deviation.", "The standard deviations are equal.", "The means are equal."], 'D5: the wording of the choices')
    run('D5', item(3, 4), None, F(100) | set(map(Fr, P + Q)), [sd(Q) > sd(P) and not eq, sd(P) > sd(Q) and not eq, eq, mean(P) == mean(Q)])

    mn, q1, md, q3, mx = box('f_box')
    ok(item(4, 0).get('fig') == 'f_box', 'E1: figure')
    run('E1', item(4, 0), Fr(md), boxset('f_box'))
    run('E2', item(4, 1), Fr(mx - mn), boxset('f_box'))
    run('E3', item(4, 2), Fr(q3 - q1), boxset('f_box'))
    ok(numbers(item(4, 3)['q']) == [Fr(q3)], 'E4: the question names the third quartile')
    run('E4', item(4, 3), Fr(25), boxset('f_box') | PCT)

    v = [2, 5, 9, 12, 14, 18, 25]; q1, q3 = quartiles(v)
    listed('F1', item(5, 0), v); run('F1', item(5, 0), q1, derived(v))
    run('F2', item(5, 1), q3, derived(v))
    run('F3', item(5, 2), 30 - Fr(3, 2) * (44 - 30), F(30, 44, 1.5, 14, 21, 9))


# ---------------------------------------------------------------- TAB 4 and TAB 5
def q_text(q): return q['stem'] + ' | ' + ' ; '.join(q.get('options', [])) + ' | ' + q.get('label', '')


def check_question(label, q, answer=None, allowed=None, truths=None, kind=None, ess=True, fig=None):
    ok(q['type'] == kind and q['ess'] == ess and q.get('fig') == fig, label + ': type, star or figure')
    ok(q['sol'].startswith('<strong>Given:</strong>') and '<strong>Check:</strong>' in q['sol'], label + ': the solution opens with Given and has a Check')
    if kind == 'mc':
        if truths is None: numeric_choice(label, q['options'], q['correct'], answer)
        else: choice(label, q['options'], q['correct'], truths)
    else:
        typed(label, q['accept'], answer)
    field(label + ' question', q_text(q), allowed)
    field(label + ' solution', q['sol'], allowed)
    field(label + ' mistake', q['trap'], allowed)


def check_practice():
    G = B.GAUNTLET
    ok(len(G) == 11, 'practice: 11 questions')
    ok(sum(1 for q in G if q.get('fig') or 'vtab' in q['stem']) == 5 and 'Five include' in B.TAB4_INTRO and B.TAB4_INTRO.startswith('Eleven '), 'practice intro: eleven questions, five with a display')

    known = [24, 30, 15, 27]; x = 25 * 5 - sum(known)
    ok(numbers(G[0]['stem'])[:4] == [Fr(v) for v in known], 'Q1: the list')
    check_question('Q1', G[0], Fr(x), derived(known + [x]) | F(sum(known), mean(known), 4), kind='ne')

    d = dots('p2')
    ok(len(d) == 12, 'Q2: 12 dots')
    check_question('Q2', G[1], median(d), derived(d, dotfreq('p2')) | F(1.5), kind='mc', fig='p2')
    ok(sum(1 for v in d if v <= 1) == 7 and Fr(d[0] + d[-1], 2) == 2 and max(d) == 4, 'Q2: the check line and the two distractors named')

    base = list(range(1, 10)); up = base[:-1] + [59]
    tr = [mean(up) == mean(base), median(up) == median(base), max(up) - min(up) == max(base) - min(base), abs(sd(up) - sd(base)) < 1e-12]
    ok(G[2]['options'] == ["The mean", "The median", "The range", "The standard deviation"] and base[-1] + 50 == 59 and median(base) == 5, 'Q3: choices and the check line')
    check_question('Q3', G[2], None, F(9, 50, 5, 1, 59), tr, kind='mc')

    t = [(1, 5), (2, 8), (3, 6), (4, 4), (5, 2)]; tv = expand(t)
    ok(numbers(G[3]['stem'])[:11] == [Fr(a) for a, _ in t] + [Fr(c) for _, c in t] + [Fr(25)] and len(tv) == 25, 'Q4: the table and the count')
    ok(numbers(G[3]['sol'])[1:6] == [Fr(a * c) for a, c in t] and mean([a for a, _ in t]) == 3 and sorted(modes(tv) + [3]) == [2, 3], 'Q4: the products, and the first-row average of 3')
    check_question('Q4', G[3], mean(tv), derived(tv, t), kind='ne')

    X, Y = box('p5', 0), box('p5', 1)
    rX, rY, iX, iY = X[4] - X[0], Y[4] - Y[0], X[3] - X[1], Y[3] - Y[1]
    tr = [rX == rY and iX > iY, rX == rY and iY > iX, X[2] == Y[2] and rX > rY, X[2] > Y[2] and rX > rY]
    ok(G[4]['options'] == ["The ranges are equal, and Team X has the greater interquartile range.", "The ranges are equal, and Team Y has the greater interquartile range.",
                           "The medians are equal, and Team X has the greater range.", "Team X has the greater median and the greater range."], 'Q5: the wording of the choices')
    ok(numbers(G[4]['sol'])[:10] == [Fr(v) for v in X + Y] and Y[1] > X[1] and Y[3] < X[3], 'Q5: the five values of each team')
    check_question('Q5', G[4], None, boxset('p5'), tr, kind='mc', fig='p5')

    A, S2 = dots('p6', 0), dots('p6', 1)
    eq = abs(sd(A) - sd(S2)) < 1e-12
    tr = [mean(A) == mean(S2) and sd(A) < sd(S2) and not eq, mean(A) == mean(S2) and sd(A) > sd(S2) and not eq, mean(S2) > mean(A) and sd(S2) > sd(A), mean(A) == mean(S2) and eq]
    ok(G[5]['options'] == ["The means are equal, and Set A has the smaller standard deviation.", "The means are equal, and Set A has the greater standard deviation.",
                           "Set B has the greater mean and the greater standard deviation.", "The means are equal, and the standard deviations are equal."], 'Q6: the wording of the choices')
    ok(len(A) == len(S2) == 10 and mean(A) == 12 and A.count(12) == 4 and A.count(10) + A.count(14) == 2 and S2.count(10) + S2.count(14) == 6 and
       all(A.count(12 - k) == A.count(12 + k) and S2.count(12 - k) == S2.count(12 + k) for k in (1, 2)), 'Q6: symmetric about 12, with the counts the solution states')
    check_question('Q6', G[5], None, derived(A) | derived(S2) | F(6), tr, kind='mc', fig='p6')

    check_question('Q7', G[6], Fr(5 * 46 + 3 * 62, 8), F(5, 46, 3, 62, 8, 230, 186, 416, 52, Fr(46 + 62, 2)), kind='ne')

    k = hist_median_interval('p8'); e = FIGS['p8'][1]
    ok(sum(FIGS['p8'][2]) == 25 and (e[k], e[k + 1]) == (70, 75), 'Q8: 25 players, median from 70 to 75')
    ok(sum(FIGS['p8'][2][:2]) == 7 and sum(FIGS['p8'][2][3:]) == 9 and FIGS['p8'][2][k] == max(FIGS['p8'][2]), 'Q8: the counts in the check line')
    check_question('Q8', G[7], None, hist_positions('p8') | F(68, 72, 76, 81), [e[k] <= val(o) < e[k + 1] for o in G[7]['options']], kind='mc', fig='p8')

    check_question('Q9', G[8], Fr(12 * 35 - 21 - 29, 10), F(12, 35, 21, 29, 10, 420, 370, 37), kind='ne')

    a = [8, 12, 13, 15, 22]; b = sorted(a + [62])
    dm, dmed = mean(b) - mean(a), median(b) - median(a)
    ok(numbers(G[9]['stem'])[:7] == [Fr(v) for v in a] + [Fr(14), Fr(62)] and mean(a) == 14, 'Q10: the list, its mean and the new value')
    tr = [(dm, dmed) == (8, 1), (dm, dmed) == (8, 0), (dm, dmed) == (1, 8), (dm, dmed) == (8, 8)]
    ok(G[9]['options'] == ["The mean increases by $8$, and the median increases by $1$.", "The mean increases by $8$, and the median does not change.",
                           "The mean increases by $1$, and the median increases by $8$.", "The mean and the median each increase by $8$."], 'Q10: the wording of the choices')
    check_question('Q10', G[9], None, derived(a) | derived(b) | {dm, dmed} | F(3, 4), tr, kind='mc')

    cut = 60 + Fr(3, 2) * (60 - 48)
    check_question('Q11', G[10], cut + 1, F(48, 60, 1.5, 12, 18, 78, 79), kind='ne', ess=False)
    ok(cut == 78 and cut.denominator == 1, 'Q11: the cutoff is the whole number 78')


def check_challenge():
    C = B.CHALLENGE
    ok(len(C) == 5 and all(q['ess'] for q in C) and B.TAB5_INTRO.startswith('These five '), 'challenge: five questions, all starred')

    t = [(2, 3), (4, 4), (5, 2)]
    x = Fr('4.5') * 10 - sum(a * c for a, c in t)
    ok(numbers(C[0]['stem'])[:9] == [Fr(2), Fr(4), Fr(5), Fr(3), Fr(4), Fr(2), Fr(1), Fr(10), Fr('4.5')] and sum(c for _, c in t) + 1 == 10, 'challenge 1: the table')
    check_question('challenge 1', C[0], x, F(2, 4, 5, 3, 1, 10, 4.5, 45, 6, 16, 32, x), kind='ne')

    t = [(0, 9), (1, 7), (2, 5), (3, 3), (4, 1)]
    ok(numbers(C[1]['stem'])[:11] == [Fr(a) for a, _ in t] + [Fr(c) for _, c in t] + [Fr(25)] and sum(c for _, c in t) == 25, 'challenge 2: the table')
    lo_case, hi_case = expand(t), expand(t[:-1] + [(40, 1)])
    can_mean, can_median, can_range = mean(lo_case) == mean(hi_case), median(lo_case) == median(hi_case), (max(lo_case) - min(lo_case)) == (max(hi_case) - min(hi_case))
    ok(median(lo_case) == 1, 'challenge 2: the median is 1')
    tr = [can_mean and not can_median and not can_range, can_median and not can_mean and not can_range, can_mean and can_median and not can_range, can_median and can_range and not can_mean]
    ok(C[1]['options'] == ["I only", "II only", "I and II only", "II and III only"] and 'I. The mean' in C[1]['stem'] and 'II. The median' in C[1]['stem'] and 'III. The range' in C[1]['stem'], 'challenge 2: statements and choices')
    check_question('challenge 2', C[1], None, derived(lo_case, t) | F(40), tr, kind='mc')

    best = max(e for a in range(1, 15) for b in range(a + 1, 15) for d in range(16, 60) for e in [60 - a - b - 15 - d] if e > d)
    check_question('challenge 3', C[2], Fr(best), F(12, 15, 5, 60, 1, 2, 16, 26, 3, 4), kind='ne')
    ok(12 * 5 == 60 and best == 60 - 1 - 2 - 15 - 16, 'challenge 3: the working')

    k0, k1 = hist_median_interval('c4'), hist_median_interval('c4', 6)
    e = FIGS['c4'][1]
    ok(sum(FIGS['c4'][2]) == 20 and k0 == 1 and [numbers(o) for o in C[3]['options']] == [[Fr(e[i]), Fr(e[i + 1])] for i in (1, 2, 3, 4)], 'challenge 4: 20 values, old median in the second bar, choices are intervals')
    check_question('challenge 4', C[3], None, hist_positions('c4', 6) | hist_positions('c4'), [i + 1 == k1 for i in range(4)], kind='mc', fig='c4')

    temps = [9, 13, 15, 17, 21]
    ratio = sd([1.8 * c + 32 for c in temps]) / sd(temps)
    ok(abs(ratio - 1.8) < 1e-9, 'challenge 5: converting multiplies the standard deviation by 1.8')
    check_question('challenge 5', C[4], Fr('1.8') * 4, F(15, 4, 1.8, 32, 7.2, 59, 39.2), kind='ne')
    ok(Fr('1.8') * 15 + 32 == 59 and Fr('1.8') * 4 + 32 == Fr('39.2'), 'challenge 5: the mean of 59 and the distractor 39.2')


def check_exit():
    X = B.EXIT
    ok(len(X) == 3, 'exit: three questions')
    numeric_choice('exit 1', X[0]['opts'], X[0]['correct'], Fr(4 * 30 + 50, 5))
    field('exit 1', X[0]['q'] + ' | ' + ' ; '.join(X[0]['opts']) + ' | ' + X[0]['exp'], F(30, 50, 4, 5, 120, 170, 34, 32, 40, 42.5))
    b = (8, 15, 19, 27, 41)
    ok(numbers(X[1]['q']) == [Fr(v) for v in b], 'exit 2: the five values')
    numeric_choice('exit 2', X[1]['opts'], X[1]['correct'], Fr(b[3] - b[1]))
    field('exit 2', X[1]['q'] + ' | ' + ' ; '.join(X[1]['opts']) + ' | ' + X[1]['exp'], set(map(Fr, b)) | F(b[3] - b[1], b[4] - b[0]))
    sets = [[2, 9, 16], [8, 9, 10], [1, 9, 17], [5, 9, 13]]
    ok([numbers(o) for o in X[2]['opts']] == [[Fr(v) for v in s] for s in sets] and all(mean(s) == 9 for s in sets), 'exit 3: the four sets, each with mean 9')
    sds = [sd(s) for s in sets]
    choice('exit 3', X[2]['opts'], X[2]['correct'], [v == min(sds) and sds.count(v) == 1 for v in sds])
    field('exit 3', X[2]['q'] + ' | ' + ' ; '.join(X[2]['opts']) + ' | ' + X[2]['exp'], F(1, 2, 5, 8, 9, 10, 13, 16, 17))


# ---------------------------------------------------------------- page copy and the built page
def check_labels():
    """Numbers that are labels, not data: rule, mistake and step numbers, quartile subscripts, badge targets."""
    ok(re.findall(r'Rule (\d+)</span>', B.RULES) == [str(i) for i in range(1, 7)], 'rules tab: rule tags run 1 to 6')
    ok(re.findall(r'Common mistake (\d+)</span>', B.RULES) == [str(i) for i in range(1, 9)], 'rules tab: common mistakes run 1 to 8')
    ok(re.findall(r'Desmos (\d) &middot; Move (\d)</a>', B.RULES) == [('1', '8'), ('2', '7')] and re.findall(r'#move-(\d)"', B.RULES) == ['8', '7'] and
       re.findall(r', Move (\d)[:,]', B.RULES) == ['8', '8', '7', '7'], 'rules tab: badges point to Desmos 1 Move 8 and Desmos 2 Move 7')
    ok(B.DESMOS_SHEETS[1][1].endswith('SAT-Desmos-1-Core-Moves.html') and B.DESMOS_SHEETS[2][1].endswith('SAT-Desmos-2-Next-Steps.html'), 'badge links')
    intro = B.RULES[:B.RULES.index('<div class="legend">')]
    ok(re.findall(r'Rules? (\d)(?: and (\d))?', intro) == [('1', ''), ('2', ''), ('3', ''), ('4', '5'), ('6', '')], 'rules intro: the rules are named in order')
    everything = B.RULES + json.dumps([B.STEPS, B.FLUENCY, B.GAUNTLET, B.CHALLENGE, B.EXIT], ensure_ascii=False)
    ok(set(re.findall(r'Q_(\d)', everything)) == {'1', '3'}, 'quartile subscripts are 1 and 3 only')
    ok(all(1 <= int(n) <= 6 for n in re.findall(r'Rule (\d+)', everything)), 'a reference to a rule that does not exist')
    ok('use Rule 1.' in B.RULES and 'which fits Rule 3.' in B.STEPS[1]['sol'], 'cross references: Rule 2 points to Rule 1, step 2 points to Rule 3')
    for i, s in enumerate(B.STEPS):
        got = re.findall(r'Step (\d+):', s['sol'])
        ok(got == [str(k) for k in range(1, len(got) + 1)] and len(got) >= 2, 'step %d: the solution steps are numbered in order' % (i + 1))
        ok(s['sol'].startswith('<strong>Given:</strong>') and '<strong>Check:</strong>' in s['sol'], 'step %d: the solution opens with Given and has a Check' % (i + 1))
    for sec in B.FLUENCY:
        FIELDS['section name ' + sec['sec'][0]] = sec['sec']


def check_page():
    for name in ('TAB2_INTRO', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
        FIELDS[name] = getattr(B, name)
    ok(numbers(B.TAB3_TOOLBAR) == [Fr('7.4'), Fr(37), Fr(5)] and Fr(37, 5) == Fr('7.4'), 'tab 3 toolbar: 7.4 and 37/5 are the same number')
    dash = chr(8212)
    text = B.RULES + json.dumps([B.STEPS, B.FLUENCY, B.GAUNTLET, B.CHALLENGE, B.EXIT, B.FIG_DATA], ensure_ascii=False) + B.TAB2_INTRO + B.TAB3_TOOLBAR + B.TAB4_INTRO + B.TAB5_INTRO + B.TAKEAWAY_PROMPT
    ok(dash not in text, 'an em dash in the sheet copy')
    ok('!' not in re.sub(r'<[^>]+>', '', text), 'an exclamation point in the sheet copy')
    n_typed = sum(1 for s in B.FLUENCY for it in s['items'] if not it.get('mc'))
    ok(n_typed == 24, 'skill practice: 24 typed items (found %d)' % n_typed)
    keys = ''.join('ABCD'[q['correct']] for q in B.GAUNTLET + B.CHALLENGE if q['type'] == 'mc')
    ok(keys == 'ABAABABB', 'multiple-choice key for practice and challenge: ' + keys)


def fingerprint():
    # every digit run in the text as printed, labels such as "Rule 3", "Step 2" and the 1 of Q_1 included
    return {k: hashlib.sha1(' '.join(re.findall(r'\d+(?:\.\d+)?', re.sub(r'<[^>]+>|&#?\w+;', ' ', v))).encode()).hexdigest()[:10] for k, v in sorted(FIELDS.items())}


def main():
    check_figures(); check_rules(); check_steps(); check_fluency(); check_practice(); check_challenge(); check_exit(); check_labels(); check_page()
    if '--write-fingerprints' in sys.argv:
        src = open(__file__, encoding='utf-8').read()
        head = src[:src.index('\nFP = ')]
        open(__file__, 'w', encoding='utf-8').write(head + '\nFP = ' + json.dumps(fingerprint(), indent=1, ensure_ascii=False) + '\n\nif __name__ == \'__main__\':\n    main()\n')
        print('fingerprints written for', len(FIELDS), 'text fields')
        return
    if not os.environ.get('VERIFY_NO_FINGERPRINTS'):
        now = fingerprint()
        ok(sorted(now) == sorted(FP), 'fingerprints: the list of text fields changed (run --write-fingerprints after checking by hand)')
        for k, v in now.items():
            ok(FP.get(k) == v, 'fingerprint: the numbers in "%s" changed since the last hand check' % k)
    if FAILS:
        for f in FAILS:
            print('FAIL', f, file=sys.stderr)
        sys.exit('%d of %d checks failed' % (len(FAILS), CHECKS))
    print('all %d checks passed' % CHECKS)


FP = {
 "A1": "deb4ba5936",
 "A2": "c2ba0d4cdd",
 "A3": "2187b0c374",
 "A4": "4501635269",
 "A5": "6e60055756",
 "A6": "e8fb749ee2",
 "B1": "1e22bbadc8",
 "B2": "9e8e525543",
 "B3": "6cfe88730d",
 "B4": "6e2d882970",
 "B5": "5b8f565be1",
 "B6": "a990d16e37",
 "C1": "606914bac7",
 "C2": "7860dbe617",
 "C3": "f4676d6e91",
 "C4": "0aa989dfac",
 "C5": "6b1843397a",
 "Common mistake 1": "9ccf838534",
 "Common mistake 2": "a3eceae09d",
 "Common mistake 3": "c7476ede8c",
 "Common mistake 4": "1b64538924",
 "Common mistake 5": "ac3478d69a",
 "Common mistake 6": "c1dfd96eea",
 "Common mistake 7": "3711b7f05e",
 "Common mistake 8": "fe5dbbcea5",
 "D1": "ade70be145",
 "D2": "b533f3284e",
 "D3": "88da1ed209",
 "D4": "c5cd3971cb",
 "D5": "00416e141c",
 "E1": "1574bddb75",
 "E2": "06a0efa772",
 "E3": "9e2f87fd64",
 "E4": "97d8b063d2",
 "F1": "84be4e68fb",
 "F2": "2dbcb83f64",
 "F3": "02c7f9c67d",
 "Q1 mistake": "b3216aebe6",
 "Q1 question": "dc41eb2493",
 "Q1 solution": "79a3027bb6",
 "Q10 mistake": "da39a3ee5e",
 "Q10 question": "16668a6f54",
 "Q10 solution": "49ebd111d6",
 "Q11 mistake": "eb4ac3033e",
 "Q11 question": "07fbd02186",
 "Q11 solution": "a40f2dea6f",
 "Q2 mistake": "da39a3ee5e",
 "Q2 question": "90c5bbd3f2",
 "Q2 solution": "d5f965dd40",
 "Q3 mistake": "e1822db470",
 "Q3 question": "612045a960",
 "Q3 solution": "b8f0284df8",
 "Q4 mistake": "77de68daec",
 "Q4 question": "5583f94243",
 "Q4 solution": "9ace72e25d",
 "Q5 mistake": "da39a3ee5e",
 "Q5 question": "da39a3ee5e",
 "Q5 solution": "1121f0d813",
 "Q6 mistake": "da39a3ee5e",
 "Q6 question": "b1d5781111",
 "Q6 solution": "de18addd97",
 "Q7 mistake": "80e28a51cb",
 "Q7 question": "ab088e1161",
 "Q7 solution": "416d0ff8e8",
 "Q8 mistake": "c097638f92",
 "Q8 question": "90f50c0745",
 "Q8 solution": "e30467bc15",
 "Q9 mistake": "c225dd0f84",
 "Q9 question": "b2ab39c935",
 "Q9 solution": "06d291c351",
 "Rule 1 Example A": "206211d369",
 "Rule 1 Example B": "3732b833dd",
 "Rule 1 Example C": "414912521b",
 "Rule 1 note": "4c86a7e881",
 "Rule 1 rows": "1e2667d553",
 "Rule 2 Example A": "7c22bf69ca",
 "Rule 2 Example B": "566015716b",
 "Rule 2 Example C": "5fc6194b87",
 "Rule 2 note": "ce2b106d5f",
 "Rule 3 Example A": "360e6ba843",
 "Rule 3 Example B": "a7da5a22e3",
 "Rule 3 Example C": "532eb87231",
 "Rule 3 rows and note": "77de68daec",
 "Rule 4 Example A": "f1955154e2",
 "Rule 4 Example B": "ba1ae12527",
 "Rule 4 Example C": "ce6e0b8dde",
 "Rule 4 Example D": "f1a1007dec",
 "Rule 4 note": "ead1c2a891",
 "Rule 4 rows": "311411a573",
 "Rule 5 Example A": "c5792f37b0",
 "Rule 5 Example B": "ce19ba14cd",
 "Rule 5 and 6 notes": "da39a3ee5e",
 "Rule 5 rows": "c1077ac414",
 "Rule 6 Example A": "953dbdb140",
 "Rule 6 Example B": "1ddfe0bb56",
 "Rule 6 rows": "7e854dc3b3",
 "TAB2_INTRO": "da39a3ee5e",
 "TAB3_TOOLBAR": "fd6b14ee59",
 "TAB4_INTRO": "356a192b79",
 "TAB5_INTRO": "da39a3ee5e",
 "TAKEAWAY_PROMPT": "da39a3ee5e",
 "challenge 1 mistake": "73c023e5eb",
 "challenge 1 question": "9b14cac3c2",
 "challenge 1 solution": "5f0ea70320",
 "challenge 2 mistake": "07c89019d7",
 "challenge 2 question": "e4d2f361a5",
 "challenge 2 solution": "d47f345894",
 "challenge 3 mistake": "477cb981cd",
 "challenge 3 question": "678f077481",
 "challenge 3 solution": "f2cd877ee4",
 "challenge 4 mistake": "da39a3ee5e",
 "challenge 4 question": "1bf0401128",
 "challenge 4 solution": "cbbaad1f1d",
 "challenge 5 mistake": "9e19ef3f7c",
 "challenge 5 question": "c56e048e1a",
 "challenge 5 solution": "8ba778ea2d",
 "exit 1": "f5ea1b711b",
 "exit 2": "a86a227f13",
 "exit 3": "0afe362c8a",
 "figure c4 alt": "3a3e0df062",
 "figure f_box alt": "2921f5e7c7",
 "figure f_dot alt": "56b2912b86",
 "figure p2 alt": "930ceee7c2",
 "figure p5 alt": "51cea60dfe",
 "figure p6 alt": "d635a7839c",
 "figure p8 alt": "d9dcb23af5",
 "figure r_box alt": "ff23d9507e",
 "figure r_dot alt": "b4d331fc69",
 "figure r_hist alt": "7ef52468f4",
 "figure r_sdA alt": "54ba721278",
 "figure r_sdB alt": "290c3da865",
 "figure s2 alt": "e7ff9ed097",
 "figure s5 alt": "4a7ab44a5d",
 "rules intro": "a39100d513",
 "section name A": "da39a3ee5e",
 "section name B": "da39a3ee5e",
 "section name C": "da39a3ee5e",
 "section name D": "da39a3ee5e",
 "section name E": "da39a3ee5e",
 "section name F": "da39a3ee5e",
 "step 1 mistake": "2197df890f",
 "step 1 problem": "d438ef2146",
 "step 1 quick check": "5f385a18a7",
 "step 1 rule": "da39a3ee5e",
 "step 1 say": "da39a3ee5e",
 "step 1 solution": "d948ba7bad",
 "step 2 mistake": "1b64538924",
 "step 2 problem": "bd307a3ec3",
 "step 2 quick check": "772cfa0f56",
 "step 2 rule": "da39a3ee5e",
 "step 2 say": "da39a3ee5e",
 "step 2 solution": "f4de7fe9c1",
 "step 3 problem": "767909b0b6",
 "step 3 quick check": "4aafdd781c",
 "step 3 rule": "da39a3ee5e",
 "step 3 say": "da39a3ee5e",
 "step 3 solution": "ff724606a6",
 "step 4 problem": "c0d6e8acf3",
 "step 4 quick check": "aa56643fd5",
 "step 4 rule": "da39a3ee5e",
 "step 4 say": "da39a3ee5e",
 "step 4 solution": "9e17cef232",
 "step 5 quick check": "a687f27c1a",
 "step 5 rule": "d15d96c726",
 "step 5 say": "da39a3ee5e",
 "step 5 solution": "2aac79d030",
 "step 6 mistake": "aa8f289ebe",
 "step 6 problem": "fcbdb150ea",
 "step 6 quick check": "985b86621c",
 "step 6 rule": "fbcbb26e0a",
 "step 6 say": "aa8f289ebe",
 "step 6 solution": "a9e81e1e39"
}

if __name__ == '__main__':
    main()
