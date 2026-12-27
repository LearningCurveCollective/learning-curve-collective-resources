#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Modeling and Scatterplots (standard library only).
Run: python3 verify_modeling.py   -> prints the number of checks; exits non-zero on any failure.
     python3 verify_modeling.py --audit   -> lists every problem instead of stopping at the first one,
                                              and the equations on the page that were not tested.

Three layers, so that a number cannot change in build_modeling.py without this script noticing:

1. ANSWERS AND NUMBERS. Every question is typed again here as its givens, and every answer is
   recomputed from them and compared with what the builder stores: the accepted typed forms, the index
   of the correct choice and the choice values. Each multiple-choice item is checked to have one correct
   choice. Then every number printed on the page is accounted for: the numbers in a question, an
   explanation, an example, a note or a common mistake must be exactly the givens and the values
   recomputed here, each printed as many times as this script expects. A piece of text with a number
   that this script did not derive fails.
2. EQUATIONS AND DATA. Every equation printed on the page whose sides can be evaluated (numbers, or
   letters that the question gives a value to) is read from the page text and tested. The scatterplot
   data are typed again here: the least-squares line of each data set is computed and compared with the
   line that the figure draws, and each sentence about the figure (which points lie above the line, what
   the line predicts, which graph passes through the origin) is tested against the drawing instructions.
3. FINGERPRINTS. A short fingerprint of every piece of text and every figure, taken when it was last
   read and checked. If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_modeling.py --fingerprints` and paste it over FINGERPRINTS near the end of this file.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 and 2.)"""
import contextlib, hashlib, io, json, math, os, re, shutil, sys, tempfile
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_modeling as B

AUDIT = '--audit' in sys.argv
n_checks = 0
problems = []
def ok(cond, what):
    global n_checks
    n_checks += 1
    if AUDIT:
        if not cond: problems.append(what)
        return
    assert bool(cond), 'FAILED: ' + what

def fr(v):
    """A value as an exact fraction. Decimals are given as strings or as fractions, never as the result of float arithmetic."""
    if isinstance(v, F): return v
    assert not isinstance(v, float) or len(repr(v)) < 12, v
    return F(str(v))
D = fr

def val(s):
    """A typed answer as an exact fraction: '4/3', '-.5', '1.333'."""
    s = s.strip()
    neg = s.startswith('-')
    s = s.lstrip('-')
    if '/' in s:
        t, w = s.split('/'); v = F(t) / F(w)
    else:
        v = F('0' + s if s.startswith('.') else s)
    return -v if neg else v

def grid(item, true, what):
    """The accept list is exactly: the true value first, then any decimal forms (exact, or cut or rounded at 3 or more places)."""
    acc = item['accept']; true = fr(true)
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    for s in acc[1:]:
        ok(abs(val(s) - true) < F(1, 1000) and ('.' in s) and (val(s) == true or len(s.split('.')[1]) >= 3), what + ': accepted form ' + s)
    ok(len(set(acc)) == len(acc), what + ': no accepted form is listed twice')

def mc(item, values, true, what):
    """`values` are the four choices as numbers; exactly one equals `true`."""
    hits = [i for i, v in enumerate(values) if fr(v) == fr(true)]
    ok(len(values) == 4 and len(hits) == 1, what + ': four choices, one correct (found %d)' % len(hits))
    ok(hits and item['correct'] == hits[0], what + ': the builder marks choice %s' % (hits[0] if hits else '?'))

def mc_flags(item, flags, what):
    """For choices that are statements: `flags` says which choices are true; one should be."""
    ok(len(flags) == 4 and flags.count(True) == 1, what + ': four choices, one correct')
    ok(True in flags and item['correct'] == flags.index(True), what + ': the builder marks the correct choice')

def says(uid, piece, what=''):
    ok(UNITS[uid].count(piece) == 1, '%s says: %s %s' % (uid, piece, what))

# =====================================================================================================
# The page text, cut into units: one unit per formula row, example, caption, note, mistake and question field.
# =====================================================================================================
def plain(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'&#?\w+;', ' ', t)

def numbers(t):
    """Every number printed in a piece of text, as exact fractions, smallest first. Signs are left to the equation tests."""
    t = re.sub(r'Step \d+:', ' ', plain(t))            # step labels are checked for their order separately
    return sorted(F(v) for v in re.findall(r'\d+(?:\.\d+)?', t.replace('{,}', '')))

UNITS = {}
def unit(uid, text):
    assert uid not in UNITS, uid
    UNITS[uid] = text

_rules = B.RULES
unit('intro', re.search(r'<p class="ref-intro">(.*?)</p>', _rules, re.S).group(1))
unit('legend', re.search(r'<div class="legend">(.*?)</div>\n', _rules, re.S).group(1))
_starts = [mt.start() for mt in re.finditer(r'<div class="ref-rule(?: ess)?">', _rules)] + [_rules.index('<hr class="ref-divider">')]
_cards = [_rules[_starts[i]:_starts[i + 1]] for i in range(len(_starts) - 1)]
ok(len(_cards) == 7, 'rules tab: seven rule cards')
ok([('ref-rule ess' in c_[:30]) for c_ in _cards] == [True] * 5 + [False] * 2, 'rules tab: Rules 1 to 5 are starred, Rules 6 and 7 are not')
RULE_FIGS = {}
for i, card in enumerate(_cards, 1):
    left = card
    def cut(uid, raw, text):
        global left
        assert left.count(raw) == 1, (uid, raw[:60])
        left = left.replace(raw, ' ')
        unit(uid, text)
    head = re.search(r'<span class="rtag">(.*?)</span><span class="rname">(.*?)</span>(.*?)</div>\n', card, re.S)
    ok(plain(head.group(1)).strip() == 'Rule %d' % i, 'rule card %d is numbered %d' % (i, i))
    cut('R%d.name' % i, '<span class="rname">' + head.group(2) + '</span>', head.group(2))
    if head.group(3):
        cut('R%d.badges' % i, head.group(3), head.group(3))
    for j, lead in enumerate(re.findall(r'(<p class="ref-lead"[^>]*>(.*?)</p>)', card, re.S), 1):
        cut('R%d.lead%s' % (i, '' if j == 1 else j), lead[0], lead[1])
    for j, row in enumerate(re.findall(r'(<div class="frow"><div class="flabel">(.*?)</div><div class="fmath">(.*?)</div></div>)', card, re.S), 1):
        cut('R%d.row%d' % (i, j), row[0], row[1] + ' | ' + row[2])
    for raw, letter, text in re.findall(r'(<div class="ref-ex"><span class="exlab">Example (\w)</span>(.*?)</div>\n)', card, re.S):
        cut('R%d.%s' % (i, letter), raw, text)
    for j, cap in enumerate(re.findall(r'(<div class="cap">(.*?)</div>)', card, re.S), 1):
        cut('R%d.cap%d' % (i, j), cap[0], cap[1])
    for raw, text in re.findall(r'(<div class="tbl-wrap">(.*?)</div>\n)', card, re.S):
        cut('R%d.table' % i, raw, text)
    note = re.search(r'(<div class="ref-note">(.*?)</div>\n)</div>\s*$', card, re.S)
    cut('R%d.note' % i, note.group(1), note.group(2))
    RULE_FIGS[i] = re.findall(r'data-fig="(\w+)"', card)
    rest = re.sub(r'Rule \d+', ' ', plain(left)).strip()
    ok(rest == '', 'rule card %d: every piece of its text is read by this script (left over: %r)' % (i, rest[:80]))
_cases = re.findall(r'<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _rules, re.S)
ok([int(c_[0]) for c_ in _cases] == list(range(1, 11)), 'rules tab: common mistakes 1 to 10')
ok(_rules.count('<div class="ref-case">') == 10, 'rules tab: ten common mistake cards')
for num, name, text in _cases:
    unit('M%s' % num, name + ' | ' + text)

S, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT
for i, s in enumerate(S, 1):
    for key in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        unit('S%d.%s' % (i, key), s[key])
    unit('S%d.micro.q' % i, s['micro']['q']); unit('S%d.micro.exp' % i, s['micro']['exp'])
    ok(sorted(s) == sorted(['ess', 'name', 'rule', 'say', 'prob', 'sol', 'trap', 'micro'] + (['fig'] if 'fig' in s else [])) and sorted(s['micro']) == ['accept', 'exp', 'q'], 'step %d: no field that this script does not read' % i)
SEC = {}
for sec in B.FLUENCY:
    L = sec['sec'][0]
    SEC[L] = sec['items']
    unit('K%s.sec' % L, sec['sec'])
    for j, it in enumerate(sec['items'], 1):
        unit('K%s%d.q' % (L, j), it['q']); unit('K%s%d.exp' % (L, j), it['exp'])
        ok(sorted(it) == ['accept', 'exp', 'q'], 'skill practice %s%d: a typed item with no field that this script does not read' % (L, j))
def _question(uid, it):
    unit(uid + '.stem', it['stem']); unit(uid + '.sol', it['sol']); unit(uid + '.trap', it['trap'])
    if 'label' in it: unit(uid + '.label', it['label'])
    for o, opt in enumerate(it.get('options', [])):
        unit('%s.opt%d' % (uid, o), opt)
    if 'extrasIntro' in it: unit(uid + '.xintro', it['extrasIntro'])
    for j, e in enumerate(it.get('extras', []), 1):
        unit('%s.x%d.q' % (uid, j), e['q']); unit('%s.x%d.exp' % (uid, j), e['exp']); unit('%s.x%d.label' % (uid, j), e['label'])
        ok(sorted(e) == ['accept', 'exp', 'label', 'q', 'type'] and e['type'] == 'ne', '%s extra %d: a typed item' % (uid, j))
    base = ['ess', 'type', 'diff', 'stem', 'sol', 'trap'] + (['options', 'correct'] if it['type'] == 'mc' else ['label', 'accept'])
    extra = [k_ for k_ in ('fig', 'desmos', 'extrasIntro', 'extras') if k_ in it]
    ok(sorted(it) == sorted(base + extra), uid + ': no field that this script does not read')
for i, it in enumerate(G, 1): _question('P%d' % i, it)
for i, it in enumerate(Cq, 1):
    _question('H%d' % i, it); unit('H%d.diff' % i, it['diff'])
for i, it in enumerate(X, 1):
    unit('X%d.q' % i, it['q']); unit('X%d.exp' % i, it['exp'])
    for o, opt in enumerate(it['opts']):
        unit('X%d.opt%d' % (i, o), opt)
    ok(sorted(it) == ['correct', 'exp', 'opts', 'q'], 'exit %d: no field that this script does not read' % i)
unit('page.tab2', B.TAB2_INTRO); unit('page.toolbar', B.TAB3_TOOLBAR); unit('page.tab4', B.TAB4_INTRO); unit('page.tab5', B.TAB5_INTRO); unit('page.takeaway', B.TAKEAWAY_PROMPT)
for _name, _f in B.FIGS.items():
    unit('fig.%s.alt' % _name, _f['alt'])

EXACT, ENV = {}, {}
def q(uid, *vals):
    """The numbers printed in this unit are exactly these, with repeats."""
    assert uid not in EXACT, uid
    EXACT[uid] = sorted(fr(v) for v in vals)
def k(uid, *vals, n):
    """A worked solution prints exactly these values; `n` says how many times each one is printed, in the same order."""
    counts = [int(c_) for c_ in n.split()]
    assert uid not in EXACT and len(counts) == len(vals) and len(set(fr(v) for v in vals)) == len(vals), uid
    EXACT[uid] = sorted(sum(([fr(v)] * c_ for v, c_ in zip(vals, counts)), []))
def env(uid, **letters):
    """Letters (and functions) that this unit's question gives a value to, for the equation tests."""
    assert uid not in ENV, uid
    ENV[uid] = {name: (v if callable(v) else fr(v)) for name, v in letters.items()}

def lsq(pts):
    """The least-squares line and the correlation coefficient of a data set: slope and intercept exact, r as a float."""
    n = len(pts); mx = sum(fr(p[0]) for p in pts) / n; my = sum(fr(p[1]) for p in pts) / n
    sxx = sum((fr(p[0]) - mx) ** 2 for p in pts); sxy = sum((fr(p[0]) - mx) * (fr(p[1]) - my) for p in pts); syy = sum((fr(p[1]) - my) ** 2 for p in pts)
    m = sxy / sxx
    return m, my - m * mx, float(sxy) / math.sqrt(float(sxx) * float(syy))

def through(p1, p2):
    """Slope and intercept of the line through two points."""
    m = (fr(p2[1]) - fr(p1[1])) / (fr(p2[0]) - fr(p1[0]))
    return m, fr(p1[1]) - m * fr(p1[0])

# =====================================================================================================
# The scatterplot data, typed again. Each LINE is (slope, intercept) of the line the figure draws.
# =====================================================================================================
SEED = [(1, 15), (2, 14), (3, 17), (4, 24), (5, 23), (6, 30), (7, 29), (8, 36), (9, 35), (10, 42)]
CARS = [(1, 24), (2, 20), (3, 21), (4, 17), (5, 15), (6, 16), (7, 13), (8, 13), (9, 9), (10, 10), (11, 7)]
ADS = [(1, 29), (2, 30), (3, 41), (4, 41), (5, 54), (6, 53), (7, 66), (8, 63), (9, 72), (10, 83)]
STUDY = [(1, 44), (2, 60), (3, 51), (4, 54), (5, 61), (6, 67), (7, 81), (8, 84), (9, 84), (10, 89)]
ok(B.SEED == SEED and B.CARS == CARS and B.ADS == ADS and B.STUDY == STUDY, 'the four scatterplot data sets are the ones checked here')
SEED_L, CARS_L, ADS_L, STUDY_L = through((0, 10), (10, 40)), through((0, 24), (8, 12)), through((0, 20), (5, 50)), through((0, 40), (10, 90))
ok(tuple(fr(v) for v in B.SEED_LINE) == SEED_L == (3, 10), 'seedlings: the drawn line is y = 3x + 10, through (0, 10) and (10, 40)')
ok(tuple(fr(v) for v in B.CARS_LINE) == CARS_L == (D('-1.5'), 24), 'cars: the drawn line is y = -1.5x + 24, through (0, 24) and (8, 12)')
ok(tuple(fr(v) for v in B.ADS_LINE) == ADS_L == (6, 20), 'advertising: the drawn line is y = 6x + 20, through (0, 20) and (5, 50)')
ok(tuple(fr(v) for v in B.STUDY_LINE) == STUDY_L == (5, 40), 'study hours: the drawn line is y = 5x + 40, through (0, 40) and (10, 90)')

def at(line, x): return line[0] * x + line[1]
def actual(data, x):
    hits = [p[1] for p in data if p[0] == x]
    ok(len(hits) == 1, 'one data point at x = %s' % x)
    return hits[0]
def fits(name, data, line, sy, r_min):
    """The drawn line is close to the least-squares line of the data: slope within 5 percent, intercept within half a grid step."""
    m, b, r = lsq(data)
    ok(abs(m - line[0]) <= abs(line[0]) * F(5, 100), '%s: the drawn slope %s is within 5 percent of the least-squares slope %.3f' % (name, line[0], m))
    ok(abs(b - line[1]) <= F(sy, 2), '%s: the drawn intercept %s is within half a grid step of the least-squares intercept %.3f' % (name, line[1], b))
    ok(abs(r) >= r_min and (r > 0) == (line[0] > 0), '%s: the association is strong and has the sign of the slope (r = %.3f)' % (name, r))
    ok(len(set(p[0] for p in data)) == len(data), '%s: one data point for each x' % name)
fits('seedlings', SEED, SEED_L, 5, 0.95); fits('cars', CARS, CARS_L, 2, 0.95); fits('advertising', ADS, ADS_L, 10, 0.95); fits('study hours', STUDY, STUDY_L, 10, 0.9)
ok(lsq(STUDY)[:2] == STUDY_L, 'study hours: the least-squares line is exactly y = 5x + 40')

# =====================================================================================================
# RULES: the numbers in every row, example, caption, note and common mistake
# =====================================================================================================
q('intro', 1, 4, 5, 6, 7)
ok(B.RULES.count(B.DZ_LEGEND) == 1 and 'Desmos route' in UNITS['legend'], 'rules tab: the legend explains the Desmos badge')

# ---- Rule 1: the plumber C = 58h + 45, the balloon A = 1,350 - 45t, the tank from two data points
PL = lambda h: 58 * h + 45
q('R1.badges', 2, 1)
q('R1.lead', 0, 1)
q('R1.row1', 0, 58, 45, 0, PL(0))
q('R1.row2', 1)
q('R1.row3', 1350, 45, 45, 1)
q('R1.row4', 1)
q('R1.row5', 6, PL(6), 6, PL(6)); env('R1.row5', C=PL)
ok(PL(6) == 393, 'Rule 1: C(6) = 393')
q('R1.A', 58, 45, PL(0), 0, 58)
land = F(1350, 45)
q('R1.B', 1350, 45, 1350, 45, 1350, 45, 0, land); env('R1.B', t=land)
ok(land == 30, 'Rule 1 B: the balloon lands at t = 30')
tank_m, tank_b = through((2, 340), (5, 460))
q('R1.C', 340, 2, 460, 5, 460, 340, 5, 2, tank_m, 340, tank_m, 2, tank_b, tank_m, tank_b); env('R1.C', b=tank_b)
ok((tank_m, tank_b) == (40, 260), 'Rule 1 C: V = 40t + 260')
q('R1.D', 3, 58, 3, PL(9) - PL(6), PL(0))
ok(PL(9) - PL(6) == 58 * 3 == 174, 'Rule 1 D: three more hours cost 174')
q('R1.row7')                          # an equation from a word problem: words only
gym_n = F(233 - 35, 22)
q('R1.E', 35, 22, 233, 22, 35, 22, 233, 22, 233 - 35, gym_n); env('R1.E', n=gym_n)
ok(gym_n == 9 and 35 + 22 * gym_n == 233, 'Rule 1 Example E: 35 + 22n = 233 gives n = 9')
q('R1.note', 3, 1, 2)                 # Rule 3 of Linear Equations; Move 1 of SAT Desmos 2 (links name SAT Math sheets by topic, with no number)

# ---- Rule 2: direct variation
q('R2.lead', 0)
q('R2.cap1', D('0.75')); q('R2.cap2', D('0.5'), 1); q('R2.cap3', D('0.25'), 2, 2)
q('R2.row4', 1, 1, 2, 2)
q('R2.row6', 2, 2, 2 ** 2)
k2a = F(21, 6)
q('R2.A', 21, 6, 21, 6, k2a, k2a, 14, k2a * 14)
ok(k2a == D('3.5') and k2a * 14 == 49, 'Rule 2 A: k = 3.5 and y = 49')
rate = F(96, 4)
q('R2.B', 96, 4, 96, 4, rate, 264, 264, rate, 264 / rate)
ok(rate == 24 and 264 / rate == 11, 'Rule 2 B: 24 pages per minute, 11 minutes')
xs, ys = [3, 7, 12], [D('13.5'), D('31.5'), 54]
ratios = [y_ / x_ for x_, y_ in zip(xs, ys)]
ok(len(set(ratios)) == 1 and ratios[0] == D('4.5'), 'Rule 2 C: every ratio y/x is 4.5')
q('R2.C', *(xs + ys + [ratios[0], ratios[0]]))
xs, ys = [2, 4, 6], [9, 13, 17]
ok(ys == [2 * x_ + 5 for x_ in xs] and ys[1] - ys[0] == ys[2] - ys[1] == 4, 'Rule 2 D: the table is y = 2x + 5, rising by 4')
rs = [F(y_, x_) for x_, y_ in zip(xs, ys)]
ok(rs[0] == D('4.5') and rs[1] == D('3.25') and round(float(rs[2]), 2) == 2.83 and len(set(rs)) == 3, 'Rule 2 D: the ratios are 4.5, 3.25 and about 2.83')
q('R2.D', *(xs + ys + [4, 2, 5, rs[0], rs[1], D('2.83')]))
k2e = F(45, 3 ** 2)
q('R2.E', 2, 45, 3, 45, 3, 2, k2e, 6, k2e, 6 ** 2, k2e * 36, F(k2e * 36, 45), 45); env('R2.E', k=k2e)
ok(k2e == 5 and k2e * 36 == 180 and F(180, 45) == (F(6, 3)) ** 2 == 4, 'Rule 2 E: k = 5, y = 180, which is 4 times 45')
q('R2.note', 3)

# ---- Rule 3: inverse variation
q('R3.row3', 1, 1, 2, 2)
k3a = 6 * 17
q('R3.A', 6, 17, k3a, 34, k3a, 34, F(k3a, 34))
ok(k3a == 102 and F(k3a, 34) == 3, 'Rule 3 A: k = 102 and y = 3')
job = 9 * 14
q('R3.B', 9, 14, 9, 14, job, 6, job, 6, F(job, 6))
ok(job == 126 and F(job, 6) == 21, 'Rule 3 B: 126 machine-hours, 21 hours')
dist = D('3.5') * 48
q('R3.C', D('3.5'), 48, D('3.5'), 48, dist, 56, dist, 56, dist / 56)
ok(dist == 168 and dist / 56 == 3, 'Rule 3 C: 168 miles, 3 hours')
xs, ys = [2, 6, 9], [27, 9, 6]
ok(set(x_ * y_ for x_, y_ in zip(xs, ys)) == {54}, 'Rule 3 D: every product xy is 54')
q('R3.D', *(xs + ys + [54, 54]))
q('R3.note', 5)

# ---- Rule 4: linear or exponential
q('R4.row3', 12, 12, 1 + D('0.12'))
q('R4.row4', D('3.5'), 1, D('3.5') / 100, 1 - D('3.5') / 100)
ok(1 + D('0.12') == D('1.12') and 1 - D('0.035') == D('0.965'), 'Rule 4: the factors 1.12 and 0.965')
q('R4.row6', 0)
ts, vs = [0, 1, 2, 3], [500, 540, 580, 620]
ok([vs[i + 1] - vs[i] for i in range(3)] == [40] * 3 and vs == [500 + 40 * t_ for t_ in ts], 'Rule 4 A: differences of 40, V = 500 + 40t')
q('R4.A', *(ts + vs + [40, 500, 40]))
vs = [500, 600, 720, 864]
diffs = [vs[i + 1] - vs[i] for i in range(3)]; rts = [F(vs[i + 1], vs[i]) for i in range(3)]
ok(diffs == [100, 120, 144] and set(rts) == {D('1.2')} and vs == [500 * D('1.2') ** t_ for t_ in ts], 'Rule 4 B: differences 100, 120, 144; ratios 1.2; V = 500(1.2)^t')
q('R4.B', *(ts + vs + diffs + [D('1.2'), 500, D('1.2'), (D('1.2') - 1) * 100]))
f4c = 1 - D('0.18')
q('R4.C', 1500, 18, 1, D('0.18'), f4c, 1500, f4c, 2, 1500, f4c ** 2, 1500 * f4c ** 2)
ok(f4c == D('0.82') and f4c ** 2 == D('0.6724') and 1500 * f4c ** 2 == D('1008.60'), 'Rule 4 C: factor 0.82, value 1,008.60 after 2 years')
planA = lambda m_: 400 + 20 * m_
planB = lambda m_: 400 * D('1.05') ** m_
q('R4.D', 400, 20, 400, 20, 5, 400, D('1.05'), 1, planA(1), 2, planA(2), 400, D('1.05') ** 2, planB(2), 5)
ok(planA(1) == planB(1) == 420 and planA(2) == 440 and planB(2) == 441 and all(planB(m_) > planA(m_) for m_ in range(2, 40)), 'Rule 4 D: 420 and 420, then 440 and 441, and Plan B stays ahead')
says('R4.table', r'$y = mx + b$'); says('R4.table', r'$y = kx$'); says('R4.table', r'$xy = k$'); says('R4.table', r'$y = a \cdot c^x$')
q('R4.note', 5, 7)

# ---- Rule 5: the seedling scatterplot, with the line y = 3x + 10
q('R5.badges', 1, 9)
q('R5.lead', 1)
q('R5.row6', 1)
q('R5.A', len(SEED), 0, 10, 10, 40, 40, 10, 10, 0, SEED_L[0], SEED_L[1], SEED_L[0], SEED_L[1])
q('R5.B', SEED_L[0], SEED_L[0], SEED_L[1], 0)
q('R5.C', 6, SEED_L[0], 6, SEED_L[1], at(SEED_L, 6), 6, 6, actual(SEED, 6), actual(SEED, 6) - at(SEED_L, 6))
ok(at(SEED_L, 6) == 28 and actual(SEED, 6) == 30, 'Rule 5 C: predicted 28, actual 30')
above = [p for p in SEED if p[1] > at(SEED_L, p[0])]; below = [p for p in SEED if p[1] < at(SEED_L, p[0])]
ok(len(above) == 5 and len(below) == 5 and len(SEED) == 10, 'Rule 5 D: five of the ten points are above the line and five are below it')
ok(min(abs(p[1] - at(SEED_L, p[0])) for p in SEED) >= 2, 'Rule 5: every point is at least 2 centimeters from the line, so above and below can be read from the figure')
says('R5.D', 'Five of the ten points lie above the line'); says('R5.D', 'For the five below the line')
q('R5.E', 14, SEED_L[0], 14, SEED_L[1], at(SEED_L, 14))
ok(at(SEED_L, 14) == 52 and 14 > max(p[0] for p in SEED), 'Rule 5 E: 52 at x = 14, which is beyond the data')
q('R5.note', 9, 1)

# ---- Rule 6: the correlation coefficient
q('R6.badges', 1, 9)
q('R6.lead', 1, 1, 0)
q('R6.cap1', 1); q('R6.cap2', 0); q('R6.cap3', 1)
q('R6.row1', 1, 1); q('R6.row3', 1, 1, 0); q('R6.row4', 1, 1); q('R6.row6', 1, 1)
pts = [(1, 2), (2, 4), (3, 6), (4, 8)]
m6, b6, r6 = lsq(pts)
ok((m6, b6) == (2, 0) and abs(r6 - 1) < 1e-12, 'Rule 6 A: the four points lie on y = 2x, so r = 1')
q('R6.A', 1, 2, 2, 4, 3, 6, 4, 8, 2, 1, 2, 2)
q('R6.B', D('4.2'), 90, 1, D('0.95'), D('0.95'), D('4.2'))
xs, ys = [1, 2, 3, 4, 5], [4, 9, 11, 16, 20]
m6, b6, r6 = lsq(list(zip(xs, ys)))
ok((m6, b6) == (D('3.9'), D('0.3')) and round(r6, 2) == 0.99, 'Rule 6 C: the least-squares line is y = 3.9x + 0.3 and r is about 0.99 (r = %.4f)' % r6)
q('R6.C', *(xs + ys + [m6, b6, D('0.99'), m6, 8, b6, m6 * 8 + b6, 8]))
ok(m6 * 8 + b6 == D('31.5'), 'Rule 6 C: the line predicts 31.5 at x = 8')
q('R6.note', D('0.8'), D('0.8'), 9, 1)
for name_, data_, test_ in (('rc_pos', B.RC_POS, lambda r_: r_ > 0.95), ('rc_none', B.RC_NONE, lambda r_: abs(r_) < 0.2), ('rc_neg', B.RC_NEG, lambda r_: r_ < -0.95)):
    ok(test_(lsq(data_)[2]), 'Rule 6: the picture %s has the r that its caption says (r = %.3f)' % (name_, lsq(data_)[2]))

# ---- Rule 7: a constant in a model, and average rate of change
q('R7.badges', 1, 5, 2, 1)
k7 = 95 - F(72 * 40 + 480, 40)
C7 = lambda x_: F(72 * x_ + 480, 1) / x_ + k7
q('R7.A', 72, 480, 40, 95, 72, 40, 480, 40, 95, 72 * 40 + 480, 40, F(72 * 40 + 480, 40), F(72 * 40 + 480, 40), 95, k7); env('R7.A', C=C7, k=k7)
ok(72 * 40 + 480 == 3360 and F(3360, 40) == 84 and k7 == 11, 'Rule 7 A: 3,360 / 40 = 84 and k = 11')
h7 = lambda t_: -5 * t_ ** 2 + 30 * t_
q('R7.B', 5, 2, 30, 1, 3, 3, 1, 3, 1, h7(3), h7(1), 3 - 1, F(h7(3) - h7(1), 2), 3, 5, h7(5), h7(3), 5 - 3, abs(F(h7(5) - h7(3), 2))); env('R7.B', h=h7)
ok((h7(1), h7(3), h7(5)) == (25, 45, 25) and F(h7(3) - h7(1), 2) == 10 and F(h7(5) - h7(3), 2) == -10, 'Rule 7 B: rates of 10 and -10 meters per second')
a7 = 40; c7sq = D('57.6') / a7
q('R7.C', 0, 40, 2, D('57.6'), a7, a7, 2, D('57.6'), 2, c7sq, D('1.2')); env('R7.C', a=a7, c=D('1.2'))
ok(c7sq == D('1.44') == D('1.2') ** 2, 'Rule 7 C: c squared is 1.44, so c = 1.2')
q('R7.D', 620, 4, 530, 10, 530, 620, 10, 4, abs(F(530 - 620, 10 - 4)))
ok(F(530 - 620, 10 - 4) == -15, 'Rule 7 D: -15 million liters per day')
q('R7.note', 8, 5, 1, 1, 2)

# ---- common mistakes
q('M1', 58, 45, PL(0), 58)
q('M2', 1, 35, 35, 4, 35 * 4, 4, 35)
ok(35 * 4 == 140, 'mistake 2: 140 in 4 weeks')
q('M3', 2, 5, 2, 4, 2 * 2 + 5, 2 * 4 + 5, 0)
ok((2 * 2 + 5, 2 * 4 + 5) == (9, 13) and 13 != 2 * 9, 'mistake 3: y goes from 9 to 13, which is not double')
q('M4', 9, 14, 14, 6, 9, 6, D('9.3'), job, 6, F(job, 6))
ok(round(float(14 * F(6, 9)), 1) == 9.3, 'mistake 4: 14 scaled by 6/9 is about 9.3')
q('M5', 18, f4c, D('0.18'), 12, D('1.12'), D('0.12'), 12)
q('M6', 40, 40, 40, 1 + D('0.40'))
ok(1 + D('0.40') == D('1.4'), 'mistake 6: the factor 1.4')
q('M7', 6, at(SEED_L, 6), actual(SEED, 6))
q('M8', 1, 1, D('4.2'), D('4.2'))
q('M10', 1, 3, 3, 1, 3, 1, 1, 3, 3, 3)

# =====================================================================================================
# STEPS
# =====================================================================================================
for i, s in enumerate(S, 1):
    labels = re.findall(r'<strong>Step (\d+):', s['sol'])
    ok(labels == [str(n_) for n_ in range(1, len(labels) + 1)], 'step %d: the solution numbers its steps in order' % i)
    ok(s['sol'].startswith('<strong>Given:</strong>') and '<strong>Check:</strong>' in s['sol'] and s['sol'].rstrip().endswith('✓'), 'step %d: the solution opens with Given and closes with a Check' % i)
    q('S%d.name' % i, i)
ok([s['ess'] for s in S] == [True] * 5 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 4, 'steps 1 to 5 are starred, and the hint follows step 5')
ok([s.get('fig') for s in S] == [None, None, None, None, 's5', None, None], 'only step 5 has a figure')

# step 1: the gym, T = 32m + 75
T1 = lambda m_: 32 * m_ + 75
q('S1.rule', 0, 1)
q('S1.prob', 32, 75, 75, 6)
k('S1.sol', 32, 75, 0, 6, 32 * 6, T1(6), n='3 4 2 3 2 1'); env('S1.sol', T=T1)
q('S1.trap', 75, 6, T1(6) - T1(0), T1(6))
ok(T1(6) - T1(0) == 192 and T1(6) == 267, 'step 1: six more months cost 192, and T(6) = 267')
q('S1.micro.q', 860, 43, 5); q('S1.micro.exp', 43, 43, 5, 43, 5, 43 * 5)
grid(S[0]['micro'], 43 * 5, 'step 1 quick check')
ok(43 * 5 == 215 and 860 - 43 * 5 > 0, 'step 1 quick check: 215 liters, and the tank is not empty by then')
# step 2: copper wire, 14 m has 91 g
k2 = F(91, 14)
q('S2.prob', 14, 91, 22)
k('S2.sol', 14, 91, k2, 22, k2 * 22, n='3 3 3 2 2')
q('S2.trap', 22 - 14, 91, 22 - 14, k2)
ok(k2 == D('6.5') and k2 * 22 == 143, 'step 2: 6.5 grams per meter, 143 grams')
kq = F(34, 8)
q('S2.micro.q', 34, 8, 20); q('S2.micro.exp', 34, 8, kq, kq, 20, kq * 20)
grid(S[1]['micro'], kq * 20, 'step 2 quick check')
ok(kq == D('4.25') and kq * 20 == 85, 'step 2 quick check: k = 4.25, y = 85')
# step 3: 5 pumps, 24 hours
job3 = 5 * 24
q('S3.prob', 5, 24, 8)
k('S3.sol', 5, 24, job3, 8, F(job3, 8), n='1 2 2 1 2')
q('S3.trap', 5, 24, 8, F(8 * 24, 5)); env('S3.trap', h=F(8 * 24, 5))
ok(job3 == 120 and F(job3, 8) == 15 and F(8 * 24, 5) == D('38.4'), 'step 3: 120 pump-hours, 15 hours; the direct setup gives 38.4')
q('S3.micro.q', 16, 5, 20); q('S3.micro.exp', 16, 5, 16 * 5, 16 * 5, 20, F(16 * 5, 20))
grid(S[2]['micro'], F(16 * 5, 20), 'step 3 quick check')
# step 4: the town, 24,000 residents
A4 = lambda t_: 24000 + 600 * t_
B4 = lambda t_: 24000 * D('1.025') ** t_
q('S4.say', 1)
q('S4.prob', 24000, 2020, 600, D('2.5'), 2020, 2)
k('S4.sol', 24000, 600, D('1.025'), 2, A4(2), D('1.025') ** 2, B4(2), B4(2) - A4(2), 1, D('2.5'), n='5 2 1 3 1 1 1 1 1 2'); env('S4.sol', A=A4, B=B4)
ok(A4(2) == 25200 and D('1.025') ** 2 == D('1.050625') and B4(2) == 25215 and B4(2) - A4(2) == 15 and A4(1) == B4(1) and 24000 * D('2.5') / 100 == 600, 'step 4: 25,200 and 25,215, a difference of 15; the models agree at t = 1')
q('S4.trap', 24000, D('0.025'), 24000, D('0.025'), 1, D('0.025'), D('1.025'))
q('S4.micro.q', 6, 800); q('S4.micro.exp', 1, D('0.06'), 1 - D('0.06'), (1 - D('0.06')) * 100)
grid(S[3]['micro'], 1 - D('0.06'), 'step 4 quick check')
ok(S[3]['micro']['accept'] == ['0.94', '.94'], 'step 4 quick check accepts 0.94 and .94')
# step 5: cars, the line y = -1.5x + 24
q('S5.say', 1)
q('S5.prob', len(CARS), 0, 24, 8, 12, 6)
k('S5.sol', 12, 24, 8, 0, abs(CARS_L[0]), 6, at(CARS_L, 6), at(CARS_L, 6) * 1000, abs(CARS_L[0]) * 1000, n='3 5 2 1 3 2 1 1 1')
q('S5.trap', 6, 6, actual(CARS, 6), at(CARS_L, 6), 6)
ok(at(CARS_L, 6) == 15 and actual(CARS, 6) == 16 and at(CARS_L, 8) == 12, 'step 5: the line predicts 15 at x = 6, and the data point there is (6, 16)')
q('S5.micro.q', 10); q('S5.micro.exp', abs(CARS_L[0]), 10, CARS_L[1], at(CARS_L, 10), at(CARS_L, 10) * 1000)
grid(S[4]['micro'], at(CARS_L, 10), 'step 5 quick check')
# step 6: which value could be r
cands = [D('-1.3'), D('-0.93'), D('-0.12'), D('0.93')]
fit6 = [c_ for c_ in cands if -1 <= c_ <= 1 and c_ < 0 and abs(c_) >= D('0.8')]
ok(fit6 == [D('-0.93')], 'step 6: -0.93 is the one candidate in range, negative and close to -1')
q('S6.rule', 1, 1, 0); q('S6.say', 1, 1, 1, 1)
q('S6.prob', 20, D('2.6'), 50, *[abs(c_) for c_ in cands])
k('S6.sol', 1, D('1.3'), D('0.93'), 0, D('0.12'), n='4 1 3 1 1')
q('S6.trap', D('2.6'))
q('S6.micro.q', 7, 2); q('S6.micro.exp', 1)
ok(abs(lsq([(x_, 7 - 2 * x_) for x_ in range(6)])[2] + 1) < 1e-12, 'step 6 quick check: six points on y = 7 - 2x have r = -1')
grid(S[5]['micro'], -1, 'step 6 quick check')
# step 7: d(t) = k t^2, d(3) = 18
k7s = F(18, 3 ** 2)
d7 = lambda t_: k7s * t_ ** 2
q('S7.prob', 2, 18, 3, 3, 5)
k('S7.sol', 3, 18, k7s, 3 ** 2, 5, 5 ** 2, d7(5), F(d7(5) - d7(3), 5 - 3), 0, F(d7(3) - d7(0), 3), n='7 6 3 1 3 1 2 1 1 1'); env('S7.sol', d=d7, k=k7s)
q('S7.trap', 5, 5, F(d7(5), 5), 0, 5, 3, 5, 5 - 3)
ok(k7s == 2 and d7(5) == 50 and F(d7(5) - d7(3), 2) == 16 and F(d7(5), 5) == 10 and F(d7(3), 3) == 6, 'step 7: k = 2, d(5) = 50, a rate of 16; d(5)/5 = 10')
f7 = lambda x_: x_ ** 2 + 3 * x_
q('S7.micro.q', 2, 3, 2, 5); q('S7.micro.exp', 5, f7(5), 2, f7(2), f7(5), f7(2), 5, 2, F(f7(5) - f7(2), 5 - 2)); env('S7.micro.exp', f=f7)
grid(S[6]['micro'], F(f7(5) - f7(2), 5 - 2), 'step 7 quick check')
ok((f7(5), f7(2)) == (40, 10) and F(40 - 10, 3) == 10, 'step 7 quick check: 40, 10 and a rate of 10')

# =====================================================================================================
# SKILL PRACTICE: 38 typed items
# =====================================================================================================
ok([sec['sec'] for sec in B.FLUENCY] == ['A. The slope and the intercept in a model', 'B. Direct variation', 'C. Inverse variation', 'D. Linear or exponential',
    'E. Scatterplots and the line of best fit', 'F. The correlation coefficient and regression', 'G. A constant, and average rate of change', 'H. Write and solve an equation from a word problem'], 'skill practice: sections A to G in the order of the rules, then H (Rule 1, added 2026-12-26)')
ok([len(sec['items']) for sec in B.FLUENCY] == [5, 5, 5, 5, 6, 4, 5, 3], 'skill practice: 38 items')
def item(uid, qnums, expnums, answer, **letters):
    L, j = uid[1], int(uid[2:])
    q(uid + '.q', *qnums); q(uid + '.exp', *expnums)
    grid(SEC[L][j - 1], answer, 'skill practice ' + uid[1:])
    if letters: env(uid + '.exp', **letters)
# A
item('KA1', [28, 6, 0], [0, 28], 28 + 6 * 0)
item('KA2', [28, 6], [6], 6)
item('KA3', [5400, 150, 5], [150, 150, 5, 150 * 5], 150 * 5)
item('KA4', [5400, 150], [5400, 150, 0, 5400, 150, F(5400, 150)], F(5400, 150), t=F(5400, 150))
item('KA5', [9, 2, 25, 6], [25, 9, 6, 2, F(25 - 9, 6 - 2)], F(25 - 9, 6 - 2))
ok(150 * 5 == 750 and F(5400, 150) == 36 and F(25 - 9, 6 - 2) == 4, 'skill practice A: 750, 36 and 4')
# B
item('KB1', [28, 4], [28, 4, F(28, 4)], F(28, 4))
kb = F(18, 12)
item('KB2', [18, 12, 30], [18, 12, kb, kb, 30, kb * 30], kb * 30)
rb = F(150, 6)
item('KB3', [150, 6, 16], [150, 6, rb, rb, 16, rb * 16], rb * 16)
kb4 = F(32, 4 ** 2)
item('KB4', [2, 32, 4, 7], [32, 4, 2, kb4, kb4, 7 ** 2, kb4 * 49], kb4 * 49, k=kb4)
item('KB5', [8, 6], [6, 8, 3, 4], F(6, 8))
ok(F(28, 4) == 7 and kb == D('1.5') and kb * 30 == 45 and rb == 25 and rb * 16 == 400 and kb4 == 2 and kb4 * 49 == 98 and F(6, 8) == F(3, 4), 'skill practice B: 7, 45, 400, 98 and 3/4')
ok(SEC['B'][4]['accept'] == ['3/4', '0.75', '.75'], 'skill practice B5 accepts 3/4, 0.75 and .75')
# C
item('KC1', [11, 4], [4, 11, 4 * 11], 4 * 11)
item('KC2', [9, 10, 15], [9, 10, 9 * 10, 9 * 10, 15, F(9 * 10, 15)], F(9 * 10, 15))
item('KC3', [8, 12, 6], [8, 12, 8 * 12, 8 * 12, 6, F(8 * 12, 6)], F(8 * 12, 6))
item('KC4', [4, 54, 72], [4, 54, 4 * 54, 4 * 54, 72, F(4 * 54, 72)], F(4 * 54, 72))
item('KC5', [1260, 14], [1260, 14, F(1260, 14)], F(1260, 14))
ok((4 * 11, F(90, 15), F(96, 6), F(216, 72), F(1260, 14)) == (44, 6, 16, 3, 90), 'skill practice C: 44, 6, 16, 3 and 90')
# D
item('KD1', [7, 300], [1, D('0.07'), 1 + D('0.07')], 1 + D('0.07'))
item('KD2', [15, 300], [1, D('0.15'), 1 - D('0.15')], 1 - D('0.15'))
ok(SEC['D'][1]['accept'] == ['0.85', '.85'], 'skill practice D2 accepts 0.85 and .85')
gf = F(100, 80)
ok(gf == F(125, 100) == D('1.25'), 'skill practice D3: both ratios are 1.25')
item('KD3', [80, 100, 125, 0, 1, 2], [100, 80, gf, 125, 100, gf], gf)
ok(SEC['D'][2]['accept'] == ['5/4', '1.25'], 'skill practice D3 accepts 5/4 and 1.25')
fd = 1 - D('0.10')
item('KD4', [600, 10, 2], [600, fd, 2, 600, fd ** 2, 600 * fd ** 2], 600 * fd ** 2)
item('KD5', [250, 40, 6], [250, 40, 6, 250 + 40 * 6], 250 + 40 * 6)
ok(600 * fd ** 2 == 486 and fd ** 2 == D('0.81') and 250 + 40 * 6 == 490, 'skill practice D: 486 and 490')
# E
item('KE1', [D('2.5'), 12, 8], [D('2.5'), 8, 12, D('2.5') * 8 + 12], D('2.5') * 8 + 12)
me, be = through((0, 18), (6, 42))
item('KE2', [0, 18, 6, 42], [42, 18, 6, 0, me], me)
ok((me, be) == (4, 18), 'skill practice E2 and E3: the line through (0, 18) and (6, 42) is y = 4x + 18')
item('KE3', [me, be, me * 5 + be, 5, 5, 41], [41, me * 5 + be, 41 - (me * 5 + be), 41 - (me * 5 + be)], 41 - (me * 5 + be))
xe = (30 - 21) / D('0.5')
item('KE4', [30, D('0.5'), 21], [30, D('0.5'), 21, D('0.5'), 30 - 21, xe], xe, x=xe)
item('KE5', [D('0.75'), 14, 4], [D('0.75'), 4, D('0.75') * 4], D('0.75') * 4)
item('KE6', [7, 4, 5, 2], [7, 5, 4, 7 * 5 + 4, 7 * 5 + 4, 2, 7 * 5 + 4 - 2], 7 * 5 + 4 - 2)
ok((D('2.5') * 8 + 12, me * 5 + be, xe, D('0.75') * 4, 7 * 5 + 4 - 2) == (32, 38, 18, 3, 37), 'skill practice E: 32, 38, 18, 3 and 37')
# F
ok(abs(lsq([(x_, 3 * x_ + 2) for x_ in range(5)])[2] - 1) < 1e-12 and abs(lsq([(x_, 10 - 4 * x_) for x_ in range(5)])[2] + 1) < 1e-12, 'skill practice F1 and F2: points on a rising line have r = 1, on a falling line r = -1')
item('KF1', [3, 2], [1, 3], 1)
item('KF2', [10, 4], [1], -1)
item('KF3', [D('1.8'), D('6.5'), 15], [D('1.8'), 15, D('6.5'), D('1.8') * 15, D('6.5'), D('1.8') * 15 + D('6.5')], D('1.8') * 15 + D('6.5'))
mf, bf, _r = lsq([(1, 3), (2, 5), (3, 10)])
ok((mf, bf) == (D('3.5'), -1), 'skill practice F4: the least-squares line for (1, 3), (2, 5), (3, 10) is y = 3.5x - 1')
xf = (20 - bf) / mf
item('KF4', [1, 3, 2, 5, 3, 10, mf, abs(bf), 20], [mf, abs(bf), 20, mf, 20 - bf, xf], xf, x=xf)
ok(D('1.8') * 15 == 27 and D('1.8') * 15 + D('6.5') == D('33.5') and xf == 6, 'skill practice F: 33.5 and 6')
# G
kg1 = F(37 - 9, 4)
item('KG1', [9, 4, 37], [4, 9, 37, 4, 37 - 9, kg1], kg1, k=kg1)
kg2 = F(40, 2 ** 3)
item('KG2', [2, 3, 40], [2 ** 3, 40, kg2], kg2, k=kg2)
item('KG3', [2, 3, 7], [7 ** 2, 3 ** 2, 7, 3, F(7 ** 2 - 3 ** 2, 7 - 3)], F(7 ** 2 - 3 ** 2, 7 - 3))
hg = lambda t_: 80 - 5 * t_ ** 2
item('KG4', [80, 5, 2, 0, 4], [4, hg(4), 0, hg(0), hg(4), hg(0), 4, 0, abs(F(hg(4) - hg(0), 4 - 0))], F(hg(4) - hg(0), 4 - 0), h=hg)
kg5 = 40 - F(300, 12)
item('KG5', [300, 12, 40], [300, 12, F(300, 12), F(300, 12), 40, kg5], kg5, k=kg5)
# H. Write and solve an equation from a word problem (Rule 1; added 2026-12-26)
kh1 = F(31 - 4, 3)
item('KH1', [4, 3, 31], [4, 3, 31, 3, 31 - 4, kh1], kh1, d=kh1)
kh2 = F(150 - 54, 12)
item('KH2', [150, 12, 54], [150, 12, 54, 12, 150 - 54, kh2], kh2, w=kh2)
kh3 = F(44 + 7, 3)
item('KH3', [7, 44], [3, 7, 44, 3, 44 + 7, kh3], kh3, x=kh3)
ok((kh1, kh2, kh3) == (9, 8, 17), 'section H: 9 miles, 8 weeks, the number 17')
ok((kg1, kg2, F(49 - 9, 4), F(hg(4) - hg(0), 4), kg5) == (7, 5, 10, -20, 15), 'skill practice G: 7, 5, 10, -20 and 15')
N_TYPED_SKILL = sum(len(sec['items']) for sec in B.FLUENCY)

# =====================================================================================================
# SAT-STYLE PRACTICE: 12 questions
# =====================================================================================================
def optval(s):
    """A numeric choice as a fraction: '$6$', '$10\\dfrac{2}{3}$', '$\\dfrac{98}{3}$'."""
    s = s.strip().strip('$')
    mt = re.fullmatch(r'(\d+)\\dfrac\{(\d+)\}\{(\d+)\}', s)
    if mt: return int(mt.group(1)) + F(int(mt.group(2)), int(mt.group(3)))
    mt = re.fullmatch(r'\\dfrac\{(\d+)\}\{(\d+)\}', s)
    if mt: return F(int(mt.group(1)), int(mt.group(2)))
    return F(s)
for i, it in enumerate(G, 1):
    ok(it['sol'].startswith('<strong>Given:</strong>') and '<strong>Check:</strong>' in it['sol'] and it['sol'].rstrip().endswith('✓'), 'practice %d: the solution opens with Given and closes with a Check' % i)
ok([it['type'] for it in G] == ['mc', 'ne', 'mc', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'ne', 'mc', 'ne'], 'practice: six multiple-choice and six typed questions, in this order')
ok([it['diff'] for it in G] == ['Easy'] * 3 + ['Medium'] * 6 + ['Medium-hard'] * 3, 'practice: Easy, then Medium, then Medium-hard')
ok([it['ess'] for it in G] == [True] * 9 + [False] + [True] * 2, 'practice: question 10 is the one that uses an unstarred rule')
ok([it.get('fig') for it in G] == [None, None, None, 'p4', None, None, 'p7'] + [None] * 5, 'practice: questions 4 and 7 have a graph')

# P1: f(t) = 18t + 250, what 18 means
f1 = lambda t_: 18 * t_ + 250
q('P1.stem', 18, 250, 18)
ok(G[0]['options'] == ["The amount in the account, in dollars, when it was opened", "The number of weeks until the account holds $\\$250$", "The amount added to the account, in dollars, each week", "The total amount in the account, in dollars, after $18$ weeks"], 'practice 1: the four choices are the ones judged here')
q('P1.opt1', f1(0)); q('P1.opt3', 18)
# choice 0 describes f(0) = 250; choice 1: the account holds 250 from the start; choice 2 is the slope; choice 3: f(18) is not 18
mc_flags(G[0], [f1(0) == 18, False, f1(1) - f1(0) == 18 and f1(8) - f1(7) == 18, f1(18) == 18], 'practice 1')
k('P1.sol', 18, 1, 0, f1(1), f1(0), n='3 2 1 1 1'); env('P1.sol', f=f1)
q('P1.trap', f1(0), 0)
# P2: y = 26 when x = 8
kp2 = F(26, 8)
q('P2.stem', 26, 8, 20)
k('P2.sol', 26, 8, kp2, 20, kp2 * 20, F(20, 8), n='2 2 2 3 2 2')
q('P2.trap', 20 - 8, 26, 20 - 8, kp2)
grid(G[1], kp2 * 20, 'practice 2')
ok(kp2 == D('3.25') and kp2 * 20 == 65 and F(20, 8) == F(65, 26) == D('2.5'), 'practice 2: k = 3.25, y = 65, both scaled by 2.5')
# P3: 9 volunteers, 8 hours; 12 volunteers
jobp = 9 * 8
q('P3.stem', 9, 8, 12)
vals3 = [optval(o_) for o_ in G[2]['options']]
mc(G[2], vals3, F(jobp, 12), 'practice 3')
ok(vals3 == [8 - (12 - 9), 6, F(8, 9) * 12, 8 + (12 - 9)], 'practice 3: the other choices are 8 - 3, the direct proportion 8/9 x 12, and 8 + 3')
q('P3.opt0', 5); q('P3.opt1', 6); q('P3.opt2', 10, 2, 3); q('P3.opt3', 11)
k('P3.sol', 9, 8, jobp, 12, F(jobp, 12), n='1 2 2 2 2')
q('P3.trap', 8, 9, 12, 12 - 9, 12 - 9)
# P4: which graph is directly proportional (flags computed from the drawing instructions, below)
q('P4.trap', 0, 0, 2)
ok(G[3]['options'] == ['Graph A', 'Graph B', 'Graph C', 'Graph D'], 'practice 4: the choices name the four graphs')
# P5: 12,500 falling 8 percent a year
c5 = 1 - F(8, 100)
q('P5.stem', 12500, 8, 12500)
k('P5.sol', 8, 100, 100 - 8, c5, 1, 12500, 12500 * c5, 12500 - 12500 * c5, n='3 1 1 2 1 2 1 2')
ok(c5 == D('0.92') and 12500 * c5 == 11500 and 12500 * F(8, 100) == 1000, 'practice 5: c = 0.92; 11,500 after a year, which is 1,000 less')
q('P5.trap', D('0.08'), 1 + D('0.08'), D('0.08'), 1 + D('0.08'), 8, 92)
grid(G[4], c5, 'practice 5')
ok(G[4]['accept'] == ['0.92', '.92'], 'practice 5 accepts 0.92 and .92')
# P6: the table 64, 48, 36, 27
xs, fs = [0, 1, 2, 3], [64, 48, 36, 27]
q('P6.stem', *(xs + fs))
dif = [fs[i + 1] - fs[i] for i in range(3)]; rat = [F(fs[i + 1], fs[i]) for i in range(3)]
ok(dif == [-16, -12, -9] and set(rat) == {D('0.75')}, 'practice 6: differences -16, -12, -9; every ratio is 0.75')
linear, expo = len(set(dif)) == 1, len(set(rat)) == 1
drop = (1 - rat[0]) * 100
claims = [('linear', 16), ('linear', 12), ('exponential', 75), ('exponential', 25)]
ok(G[5]['options'] == [r"$f$ is %s: $f(x)$ decreases by $%d%s$ for each increase of $1$ in $x$." % (kind, n_, '' if kind == 'linear' else r'\%') for kind, n_ in claims], 'practice 6: the four choices are the ones judged here')
mc_flags(G[5], [(kind == 'linear' and linear and n_ == -dif[0]) or (kind == 'exponential' and expo and n_ == drop) for kind, n_ in claims], 'practice 6')
for o, (kind, n_) in enumerate(claims): q('P6.opt%d' % o, n_, 1)
k('P6.sol', 48, 64, 16, 36, 12, 27, 9, rat[0], rat[0] * 100, drop, n='5 4 3 4 1 2 1 3 1 2')
q('P6.trap', rat[0] * 100, drop)
ok(G[5]['desmos'] == [','.join('(%d,%d)' % p for p in zip(xs, fs))], 'practice 6: Load into Desmos places the four table points')
# P7: advertising, the line y = 6x + 20
q('P7.stem', len(ADS), 0, 20, 5, 50, 1200)
x7 = F(1200, 100)
k('P7.sol', 50, 20, 5, 0, ADS_L[0], 1200, x7, at(ADS_L, x7), ADS_L[0] * 5, n='2 5 2 1 3 1 2 1 1')
q('P7.trap', 1200, 1200, x7)
grid(G[6], at(ADS_L, x7), 'practice 7')
ok(at(ADS_L, x7) == 92 and at(ADS_L, 5) == 50 and ADS_L[0] * 5 == 30, 'practice 7: 92 units; the line passes through (5, 50)')
# P8: taxi fares, y = 0.45x + 3.20
fare = lambda x_: D('0.45') * x_ + D('3.20')
q('P8.stem', 40, D('0.45'), D('3.20'), D('0.45'))
ok(G[7]['options'] == ["The predicted fare, in dollars, for a ride of $0$ minutes", "The predicted increase in the fare, in dollars, for each additional minute", "The predicted increase in the length of a ride, in minutes, for each additional dollar", "The average fare, in dollars, of the $40$ rides"], 'practice 8: the four choices are the ones judged here')
q('P8.opt0', 0); q('P8.opt3', 40)
# choice 0 is fare(0) = 3.20; choice 1 is the slope; choice 2 is the reciprocal 1/0.45; choice 3 is not given by a slope
mc_flags(G[7], [fare(0) == D('0.45'), fare(11) - fare(10) == D('0.45'), 1 / D('0.45') == D('0.45'), False], 'practice 8')
k('P8.sol', D('0.45'), 1, 10, fare(10), 11, fare(11), n='3 1 1 1 1 1')
ok(fare(10) == D('7.70') and fare(11) == D('8.15'), 'practice 8: 7.70 and 8.15')
q('P8.trap', fare(0))
# P9: the inverse table
prod = 4 * 36
ok(16 * 9 == prod == 144, 'practice 9: both known pairs have the product 144')
q('P9.stem', 4, 6, 16, 36, 9)
k('P9.sol', 4, 36, prod, 16, 9, 6, F(prod, 6), n='2 2 3 2 2 2 2'); env('P9.sol', a=F(prod, 6))
q('P9.trap', 36, 9)
grid(G[8], F(prod, 6), 'practice 9')
ok(G[8]['desmos'] == ['(4,36),(16,9)'] and '24' not in G[8]['desmos'][0], 'practice 9: Load into Desmos places the two known pairs, not the answer')
# P10: C(x) = (45x + 360)/x + k, C(24) = 68
k10 = 68 - F(45 * 24 + 360, 24)
C10 = lambda x_: F(45 * x_ + 360, 1) / x_ + k10
q('P10.stem', 45, 360, 24, 68)
k('P10.sol', 24, 68, 45, 360, 45 * 24, 45 * 24 + 360, F(45 * 24 + 360, 24), k10, F(360, 24), n='5 4 2 2 1 2 2 2 1'); env('P10.sol', C=C10, k=k10)
q('P10.trap', 360, 24, 45, 24, 45, F(360, 24), 45 + F(360, 24))
grid(G[9], k10, 'practice 10')
ok(45 * 24 == 1080 and 1080 + 360 == 1440 and F(1440, 24) == 60 and k10 == 8 and 45 + 15 + 8 == 68, 'practice 10: 1,440 / 24 = 60 and k = 8')
# P11: the candle, 20.4 cm at 3 hours and 14.4 cm at 8 hours
mc_, bc_ = through((3, D('20.4')), (8, D('14.4')))
ok((mc_, bc_) == (D('-1.2'), 24), 'practice 11: the line is h = 24 - 1.2t')
q('P11.stem', D('20.4'), 3, D('14.4'), 8)
cho = [(D('20.4'), D('-1.2')), (24, -6), (24, D('1.2')), (24, D('-1.2'))]         # (starting height, rate) of each choice
def _lin(b_, m_): return '$h(t) = %s %s %st$' % (b_ if b_ == int(b_) else float(b_), '-' if m_ < 0 else '+', abs(m_) if abs(m_) == int(abs(m_)) else float(abs(m_)))
ok(G[10]['options'] == [_lin(b_, m_) for b_, m_ in cho], 'practice 11: the four choices are the ones tested here')
mc_flags(G[10], [b_ + m_ * 3 == D('20.4') and b_ + m_ * 8 == D('14.4') for b_, m_ in cho], 'practice 11')
for o, (b_, m_) in enumerate(cho): q('P11.opt%d' % o, b_, abs(m_))
k('P11.sol', 3, D('20.4'), 8, D('14.4'), abs(mc_), abs(mc_) * 3, bc_, abs(mc_) * 8, n='3 4 3 3 3 1 3 1'); env('P11.sol', h=lambda t_: bc_ + mc_ * t_, b=bc_)
q('P11.trap', 3, 0, bc_ - D('20.4'), D('20.4') - D('14.4'), 8 - 3)
ok(bc_ - D('20.4') == D('3.6') and D('20.4') - D('14.4') == 6, 'practice 11: the starting height is 3.6 more than 20.4, and the change in height is 6')
ok(G[10]['desmos'] == ['(3,20.4),(8,14.4)'], 'practice 11: Load into Desmos places the two data points')
# P12: distance proportional to time squared, 44.1 m in 3 s
k12 = D('44.1') / 3 ** 2
q('P12.stem', D('44.1'), 3, 5)
k('P12.sol', 2, 3, D('44.1'), 3 ** 2, k12, 5, 5 ** 2, k12 * 25, n='2 2 4 2 3 1 2 2'); env('P12.sol', k=k12)
q('P12.trap', D('44.1'), 3, D('44.1') / 3, D('44.1') / 3, 5, D('44.1') / 3 * 5)
grid(G[11], k12 * 25, 'practice 12')
ok(k12 == D('4.9') and k12 * 25 == D('122.5') and D('44.1') / 3 == D('14.7') and D('14.7') * 5 == D('73.5'), 'practice 12: k = 4.9 and 122.5 meters; the plain proportion gives 73.5')

# =====================================================================================================
# CHALLENGE: 7 questions
# =====================================================================================================
for i, it in enumerate(Cq, 1):
    ok(it['sol'].startswith('<strong>Given:</strong>') and '<strong>Check:</strong>' in it['sol'] and it['sol'].rstrip().endswith('✓'), 'challenge %d: the solution opens with Given and closes with a Check' % i)
ok([it['diff'] for it in Cq] == ['Medium-hard · percent blend', 'Medium-hard', 'Medium-hard', 'Hard', 'Hard', 'Hard', 'Hard'], 'challenge: Medium-hard, then Hard; the blend is named on its chip')
ok([it['ess'] for it in Cq] == [True] * 5 + [False] * 2, 'challenge: the last two are marked extra')
ok([it['type'] for it in Cq] == ['ne'] * 6 + ['mc'] and [it.get('fig') for it in Cq] == ['c1'] + [None] * 6, 'challenge: six typed questions and one multiple-choice; question 1 has a graph')
# H1: study hours, the line y = 5x + 40; the student at x = 2
pred, act = at(STUDY_L, 2), actual(STUDY, 2)
pct = F(act - pred, pred)
q('H1.stem', len(STUDY), 0, 40, 10, 90, 2)
k('H1.sol', 2, 90, 40, 10, 0, STUDY_L[0], pred, act, pct, pct * 100, n='5 1 4 3 1 3 5 3 1 2')
q('H1.trap', act, D('16.7'), pred)
grid(Cq[0], pct * 100, 'challenge 1')
ok((pred, act) == (50, 60) and pct == D('0.20') and round(float(F(act - pred, act)) * 100, 1) == 16.7, 'challenge 1: predicted 50, actual 60, 20 percent greater; dividing by 60 gives about 16.7')
def extra(uid, qnums, expnums, answer, **letters):
    h, j = int(uid[1]), int(uid.split('x')[1])
    q(uid + '.q', *qnums); q(uid + '.exp', *expnums)
    grid(Cq[h - 1]['extras'][j - 1], answer, 'challenge %d extra %d' % (h, j))
    ok(Cq[h - 1]['extras'][j - 1]['label'] == '$=$', 'challenge %d extra %d: the answer box is labelled with an equals sign' % (h, j))
    if letters: env(uid + '.exp', **letters)
extra('H1.x1', [80, 92], [92, 80, 80, F(92 - 80, 80), F(92 - 80, 80) * 100], F(92 - 80, 80) * 100)
extra('H1.x2', [250, 235], [250, 235, 250, F(250 - 235, 250), F(250 - 235, 250) * 100], F(250 - 235, 250) * 100)
px = 12 * 10 + 30
extra('H1.x3', [12, 30, 10, 165], [12, 10, 30, px, 165, px, px, F(165 - px, px), F(165 - px, px) * 100], F(165 - px, px) * 100)
ok((F(12, 80) * 100, F(15, 250) * 100, px, F(15, 150) * 100) == (15, 6, 150, 10), 'challenge 1 extras: 15, 6 and 10 percent')
# H2: the table (3, a), (a, 48), direct
def root(n_):
    r_ = math.isqrt(n_); assert r_ * r_ == n_; return r_
a2 = root(3 * 48)
q('H2.stem', 3, 48)
k('H2.sol', 3, 48, 2, 3 * 48, a2, F(a2, 3), n='2 2 1 1 3 1'); env('H2.sol', a=a2)
q('H2.trap', 3)
grid(Cq[1], a2, 'challenge 2')
ok(a2 == 12 and F(a2, 3) == F(48, a2) == 4, 'challenge 2: a = 12, and each y is 4 times its x')
extra('H2.x1', [2, 50], [2, 50, 2, 2 * 50, root(2 * 50)], root(2 * 50), a=root(2 * 50))
extra('H2.x2', [5, 45], [5, 45, 2, 5 * 45, root(5 * 45)], root(5 * 45), a=root(5 * 45))
extra('H2.x3', [4, 9], [4, 9, 2, 4 * 9, root(4 * 9)], root(4 * 9), a=root(4 * 9))
ok((root(100), root(225), root(36)) == (10, 15, 6), 'challenge 2 extras: 10, 15 and 6')
# H3: 10 workers, 39 days; after 6 days, 5 more join
whole = 10 * 39; done = 10 * 6; left3 = whole - done; crew = 10 + 5
q('H3.stem', 10, 39, 6, 5)
k('H3.sol', 10, 39, whole, 6, done, left3, 5, crew, F(left3, crew), 39 - 6, n='3 1 2 1 2 2 1 2 2 2')
q('H3.trap', whole, crew, F(whole, crew), 6, 10)
grid(Cq[2], F(left3, crew), 'challenge 3')
ok((whole, done, left3, crew, F(left3, crew), F(whole, crew), 39 - 6) == (390, 60, 330, 15, 22, 26, 33), 'challenge 3: 330 worker-days left, 22 more days; the original crew would need 33')
# H4: f(x) = a b^x, f(1) = 48, f(3) = 108
b4sq = F(108, 48); b4 = F(3, 2); a4 = 48 / b4
ok(b4 ** 2 == b4sq == D('2.25') and a4 == 32, 'challenge 4: b squared is 2.25, b = 1.5, a = 32')
f4 = lambda x_: a4 * b4 ** int(x_)
ok([f4(x_) for x_ in range(4)] == [32, 48, 72, 108], 'challenge 4: the outputs are 32, 48, 72, 108')
q('H4.stem', 1, 48, 3, 108, 0); q('H4.label', 0)
k('H4.sol', 1, 3, 2, 108, 48, b4sq, b4, a4, 0, f4(2), n='2 1 1 2 3 1 3 3 1 1'); env('H4.sol', a=a4, b=b4, f=f4)
ml, bl = through((1, 48), (3, 108))
q('H4.trap', 1, 48, 3, 108, ml, 0, bl)
ok((ml, bl) == (30, 18), 'challenge 4: the linear reading has slope 30 and gives 18')
grid(Cq[3], f4(0), 'challenge 4')
ok(Cq[3]['desmos'] == ['(1,48),(3,108)'], 'challenge 4: Load into Desmos places the two known points')
# H5: y = 2.4x + 31, an increase of 18 feet
yrs = 18 / D('2.4')
q('H5.stem', D('2.4'), 31, 18)
k('H5.sol', D('2.4'), 18, yrs, n='4 3 2')
q('H5.trap', D('2.4'), 31, 18, 18, 18)
grid(Cq[4], yrs, 'challenge 5')
ok(yrs == D('7.5') and Cq[4]['accept'] == ['15/2', '7.5'] and (18 - 31) / D('2.4') < 0, 'challenge 5: 7.5 years; solving 2.4x + 31 = 18 gives a negative age')
# H6: f(x) = a x^2 + 5, average rate of change 20 from 1 to 4
a6 = F(20 * (4 - 1), 4 ** 2 - 1 ** 2)
f6 = lambda x_: a6 * x_ ** 2 + 5
q('H6.stem', 2, 5, 1, 4, 20)
# 15a / 3 = 5a: that 5 is counted with the constant 5
k('H6.sol', 4, 4 ** 2, 5, 1, 4 ** 2 - 1, 4 - 1, 20, f6(4), f6(1), n='5 2 6 3 1 2 2 2 2'); env('H6.sol', a=a6, f=f6)
q('H6.trap', 4, 20, 20, 4, 1, 4, 1)
grid(Cq[5], a6, 'challenge 6')
ok(a6 == 4 and (f6(4), f6(1)) == (69, 9) and F(f6(4) - f6(1), 3) == 20, 'challenge 6: a = 4; f(4) = 69, f(1) = 9, rate 20')
# H7: add 10 to every y-value
q('H7.stem', D('3.1'), 82, D('0.88'), 10)
base = [(1, 80), (2, 74), (3, 75), (4, 68), (5, 69), (6, 61), (7, 63), (8, 55)]          # any data set serves: shifting it up is tested here
m0, b0, r0 = lsq(base); m1, b1, r1 = lsq([(x_, y_ + 10) for x_, y_ in base])
ok(m1 == m0 and b1 == b0 + 10 and abs(r1 - r0) < 1e-12, 'challenge 7: adding 10 to every y keeps the slope and r, and raises the intercept by 10')
cho7 = [(D('-3.1'), 92, 'closer'), (D('-3.1'), 92, D('-0.88')), (D('6.9'), 82, D('-0.88')), (D('-3.1'), 82, D('0.88'))]      # (slope, intercept, r) that each choice states
words7 = {'closer': r"$r$ is closer to $0$ than before", D('-0.88'): r"$r$ is still $-0.88$", D('0.88'): r"$r$ is now $0.88$"}
ok(Cq[6]['options'] == [r"The line of best fit is $y = %sx + %d$, and %s." % (float(m_), b_, words7[r_]) for m_, b_, r_ in cho7], 'challenge 7: the four choices are the ones judged here')
mc_flags(Cq[6], [m_ == D('-3.1') and b_ == 82 + 10 and r_ == D('-0.88') for m_, b_, r_ in cho7], 'challenge 7')
q('H7.opt0', D('3.1'), 92, 0); q('H7.opt1', D('3.1'), 92, D('0.88')); q('H7.opt2', D('6.9'), 82, D('0.88')); q('H7.opt3', D('3.1'), 82, D('0.88'))
k('H7.sol', 10, D('3.1'), 82, 82 + 10, D('0.88'), 2, n='3 1 1 1 1 2')

# =====================================================================================================
# EXIT
# =====================================================================================================
w1 = lambda x_: 220 - 12 * x_
q('X1.q', 220, 12, 12)
ok(X[0]['opts'] == ["The liters of water in the tank when the valve is opened", "The liters of water that leave the tank each minute", "The number of minutes until the tank is empty", "The liters of water left in the tank after $12$ minutes"], 'exit 1: the four choices are the ones judged here')
q('X1.opt3', 12)
# choice 0 is w(0) = 220; choice 1 is the rate; choice 2 is 220/12; choice 3 is w(12) = 76
mc_flags(X[0], [w1(0) == 12, w1(0) - w1(1) == 12, F(220, 12) == 12, w1(12) == 12], 'exit 1')
q('X1.exp', 12, 12, w1(0))
prod2 = 14 * 3
q('X2.q', 14, 3, 7)
vals = [optval(o_) for o_ in X[1]['opts']]
mc(X[1], vals, F(prod2, 7), 'exit 2')
ok(vals == [F(14, 7), 6, F(14, 3) * 7, prod2], 'exit 2: the other choices are 14/7, the direct proportion 98/3, and the product 42')
q('X2.opt0', 2); q('X2.opt1', 6); q('X2.opt2', 98, 3); q('X2.opt3', 42)
q('X2.exp', 14, 3, prod2, prod2, 7, F(prod2, 7), 98, 3, prod2)
p3 = D('1.6') * 5 + 9
q('X3.q', D('1.6'), 9, 5)
vals = [optval(o_) for o_ in X[2]['opts']]
ok(vals == [9, 15, 17, 20], 'exit 3: the choices are 9, 15, 17 and 20')
mc_flags(X[2], [v_ > p3 for v_ in vals], 'exit 3')
for o, v_ in enumerate(vals): q('X3.opt%d' % o, v_)
q('X3.exp', D('1.6'), 5, 9, p3, p3, 20)
ok(p3 == 17, 'exit 3: the line predicts 17')

# ---- the page copy
q('page.toolbar', 3, 4, D('0.75'), 1)
q('page.tab4', 1)
q('page.tab5')
ok(B.TAB4_INTRO.startswith('Twelve SAT-style questions') and len(G) == 12 and 'Two include a graph, and two include a table.' in B.TAB4_INTRO and sum(1 for it in G if it.get('fig')) == 2 and sum(1 for it in G if '<table' in it['stem']) == 2, 'tab 4 intro: twelve questions, two with a graph and two with a table')
ok(B.TAB5_INTRO.startswith('These seven questions') and len(Cq) == 7 and 'the two marked <em>extra</em>' in B.TAB5_INTRO and sum(1 for it in Cq if not it['ess']) == 2, 'tab 5 intro: seven questions, two marked extra')
ok('The first question blends a percent comparison into a scatterplot' in B.TAB5_INTRO and 'percent blend' in Cq[0]['diff'], 'tab 5 intro names the blend in question 1')
ok('Sections A to E use the starred rules, and sections F and G cover the unstarred ones' in B.TAB3_TOOLBAR and [sec['sec'][0] for sec in B.FLUENCY] == list('ABCDEFGH') and 'Section H returns to Rule 1: writing an equation from a word problem.' in B.TAB3_TOOLBAR, 'tab 3 toolbar: sections A to E starred, F and G unstarred, H back to Rule 1')
ok('Rules 1 to 4 cover four kinds of model' in UNITS['intro'] and 'Rule 5 covers scatterplots' in UNITS['intro'] and 'Rules 6 and 7 add the correlation coefficient' in UNITS['intro'], 'intro: the rules are described in their order')

# ---- figure alt text
q('fig.r_direct.alt', D('0.75'), 4, 3, 8, 6)
q('fig.r_notdirect.alt', D('0.5'), 1, 1)
q('fig.r_square.alt', D('0.25'), 2, 1, 4, 4)
q('fig.r_inverse.alt', 24, 2, 12, 4, 6, 8, 3)
q('fig.r_scatter.alt', len(SEED), 0, 10, 10, 40)
ok('five points are above the line and five are below it' in UNITS['fig.r_scatter.alt'], 'the seedling figure is described with five points above the line and five below')
q('fig.rc_pos.alt', 1); q('fig.rc_none.alt', 0); q('fig.rc_neg.alt', 1)
ok(all(UNITS['fig.%s.alt' % n_].startswith('nine points') and len(d_) == 9 for n_, d_ in (('rc_pos', B.RC_POS), ('rc_none', B.RC_NONE), ('rc_neg', B.RC_NEG))), 'the three pictures of r have nine points each')
q('fig.s5.alt', len(CARS), 0, 24, 8, 12, 6, 6, actual(CARS, 6))
q('fig.p7.alt', len(ADS), 0, 20, 5, 50)
q('fig.c1.alt', len(STUDY), 0, 40, 10, 90, 2, 2, actual(STUDY, 2))

# =====================================================================================================
# Every number on the page is one that this script derived
# =====================================================================================================
for uid in list(EXACT) + list(ENV):
    ok(uid in UNITS, 'this script names a piece of text that is not on the page: ' + uid)
def _show(vals): return ', '.join(str(float(v)) if v.denominator != 1 else str(v) for v in vals)
for uid, text in UNITS.items():
    found = numbers(text)
    if uid in EXACT:
        ok(found == EXACT[uid], 'numbers in %s: the page prints [%s]; recomputed here: [%s]' % (uid, _show(found), _show(EXACT[uid])))
    else:
        ok(not found, 'numbers in %s that this script did not derive: [%s]' % (uid, _show(found)))

# =====================================================================================================
# Layer 2: every equation printed on the page whose sides can be evaluated
# =====================================================================================================
class Unreadable(Exception):
    pass

_TOK = re.compile(r'\s*(\d+(?:\.\d+)?|\\[a-zA-Z]+|[a-zA-Z]|\S)')
def _prep(s):
    s = s.replace('{,}', '').replace('\\$', '').replace('\\left', '').replace('\\right', '').replace('&nbsp;', ' ')
    s = s.replace('\\cdot', '*').replace('\\times', '*').replace('\\div', '/').replace('\\%', '%')
    return re.sub(r'\\[,;! ]', ' ', s)

class _Reader:
    """Reads one side of a printed equation as an exact number. Letters need a value from the question (ENV)."""
    def __init__(self, s, letters):
        self.t = _TOK.findall(_prep(s)); self.i = 0; self.letters = letters
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None
    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want is not None and tok != want): raise Unreadable('expected %s, found %s' % (want, tok))
        self.i += 1
        return tok
    def expr(self):
        v = self.term()
        while self.peek() in ('+', '-'):
            op = self.take(); w = self.term()
            v = v + w if op == '+' else v - w
        return v
    def starts(self, tok):
        return tok is not None and (tok[0].isdigit() or tok in ('(', '\\dfrac', '\\tfrac', '\\frac') or (len(tok) == 1 and tok.isalpha()))
    def term(self):
        v = self.unary()
        while True:
            tok = self.peek()
            if tok == '*':
                self.take(); v = v * self.unary()
            elif tok == '/':
                self.take(); w = self.unary()
                if w == 0: raise Unreadable('division by zero')
                v = v / w
            elif self.starts(tok):
                v = v * self.power()
            else:
                return v
    def unary(self):
        if self.peek() == '-':
            self.take(); return -self.unary()
        return self.power()
    def power(self):
        v = self.atom()
        if self.peek() == '^':
            self.take(); e = self.atom()
            if e.denominator != 1 or abs(e) > 12: raise Unreadable('a power that is not a small whole number')
            v = v ** int(e)
        if self.peek() == '%':
            self.take(); v = v / 100
        return v
    def atom(self):
        tok = self.take()
        if tok[0].isdigit(): return F(tok)
        if tok == '(':
            v = self.expr(); self.take(')'); return v
        if tok == '{':
            v = self.expr(); self.take('}'); return v
        if tok in ('\\dfrac', '\\tfrac', '\\frac'):
            self.take('{'); a_ = self.expr(); self.take('}'); self.take('{'); b_ = self.expr(); self.take('}')
            if b_ == 0: raise Unreadable('division by zero')
            return a_ / b_
        if len(tok) == 1 and tok.isalpha():
            if tok not in self.letters: raise Unreadable('the letter ' + tok)
            v = self.letters[tok]
            if callable(v):
                self.take('('); a_ = self.expr(); self.take(')')
                return fr(v(a_))
            return v
        raise Unreadable(tok)

def read(side, letters):
    r_ = _Reader(side, letters)
    v = r_.expr()
    if r_.peek() is not None: raise Unreadable('left over: ' + str(r_.peek()))
    return v

def equations(text):
    """Each printed formula that has an equals sign, as (formula, [sides])."""
    for piece in re.findall(r'\$((?:\\.|[^$\\])+?)\$', text):
        if '=' in piece:
            yield piece, [s_.strip() for s_ in piece.split('=')]

EQ = {'tested': 0}
UNTESTED = []
for uid, text in UNITS.items():
    letters = ENV.get(uid, {})
    for piece, sides in equations(text):
        vals = []
        for sd in sides:
            try:
                vals.append(read(sd, letters))
            except (Unreadable, ZeroDivisionError, ValueError, TypeError):
                vals.append(None)
        runs, run = [], []
        for v in vals + [None]:
            if v is None:
                if len(run) > 1: runs.append(run)
                run = []
            else:
                run.append(v)
        if not runs:
            UNTESTED.append((uid, piece)); continue
        for run in runs:
            ok(all(v == run[0] for v in run[1:]), 'the equation in %s does not hold: $%s$ (its sides are %s)' % (uid, piece, _show(run)))
            EQ['tested'] += 1
for uid, letters in ENV.items():
    hit = any(re.search(r'(?<![a-zA-Z\\])%s(?![a-zA-Z])' % name, piece) for name in letters for piece, _sides in equations(UNITS.get(uid, '')))
    ok(hit, 'the values given to letters in %s are used by an equation there' % uid)
ok(EQ['tested'] >= 200, 'equation tests: %d printed equations were evaluated' % EQ['tested'])

# =====================================================================================================
# FIGURES, read from the drawing instructions
# =====================================================================================================
FIGS = B.FIGS
def dots(name): return [(fr(p['x']), fr(p['y'])) for p in FIGS[name].get('points', [])]
def inside(name):
    f = FIGS[name]
    return all(f['xmin'] < x_ < f['xmax'] and f['ymin'] < y_ < f['ymax'] for x_, y_ in dots(name))
for name, f in FIGS.items():
    if 'panels' not in f:
        ok(inside(name), 'figure %s: every point is inside the drawing window' % name)
        ok(len(f['alt']) > 30, 'figure %s has a description for screen readers' % name)
# Rule 2: the three graphs match their captions
f = FIGS['r_direct']
ok(f['lines'] == [dict(m=0.75, b=0)] and all(y_ == D('0.75') * x_ for x_, y_ in dots('r_direct')) and dots('r_direct') == [(4, 3), (8, 6)], 'figure r_direct: the line y = 0.75x through the origin, with points (4, 3) and (8, 6)')
f = FIGS['r_notdirect']
ok(f['lines'] == [dict(m=0.5, b=1)] and all(y_ == D('0.5') * x_ + 1 for x_, y_ in dots('r_notdirect')) and (0, 1) in dots('r_notdirect'), 'figure r_notdirect: the line y = 0.5x + 1, which crosses the y-axis at 1')
f = FIGS['r_square']
ok(f['curves'] == [dict(a=0.25, b=0, c=0)] and all(y_ == D('0.25') * x_ ** 2 for x_, y_ in dots('r_square')) and dots('r_square') == [(2, 1), (4, 4)], 'figure r_square: the parabola y = 0.25x^2 with points (2, 1) and (4, 4)')
ok(all(FIGS[n_]['grid'] == dict(step=1, label=2) for n_ in ('r_direct', 'r_notdirect', 'r_square')) and FIGS['r_inverse']['grid'] == dict(step=2, label=4), 'the Rule 2 graphs have grid lines every 1 and numbers every 2; the Rule 3 graph every 2 and 4, so each named point sits where two grid lines cross')
ok(RULE_FIGS[2] == ['r_direct', 'r_notdirect', 'r_square'] and RULE_FIGS[3] == ['r_inverse'] and RULE_FIGS[5] == ['r_scatter'] and RULE_FIGS[6] == ['rc_pos', 'rc_none', 'rc_neg'] and RULE_FIGS[1] == RULE_FIGS[4] == RULE_FIGS[7] == [], 'rules tab: each figure sits in its rule, in the order of the captions')
# Rule 3: the curve xy = 24
f = FIGS['r_inverse']
ok(f['curves'][0]['inv'] == 24 and all(x_ * y_ == 24 for x_, y_ in dots('r_inverse')) and dots('r_inverse') == [(2, 12), (4, 6), (8, 3)], 'figure r_inverse: the curve xy = 24 through (2, 12), (4, 6) and (8, 3)')
ok([p['label'] for p in f['points']] == ['(%d, %d)' % (p['x'], p['y']) for p in f['points']] and [l_['text'] for l_ in f['labels']] == ['xy = 24'], 'figure r_inverse: each point is labelled with its own coordinates, and the curve with xy = 24')
ok(f['curves'][0]['from'] * f['ymax'] > 24 * 0.95 and f['curves'][0]['from'] > 0, 'figure r_inverse: the curve is drawn for positive x and starts near the top of the window')
# the four scatterplots
def scatter_ok(name, data, line, sx, sy, lx, ly, named, xt, yt):
    f = FIGS[name]
    ok(dots(name) == [(fr(x_), fr(y_)) for x_, y_ in data], 'figure %s: the points are the data set' % name)
    sg = f['segs']
    ok(len(sg) == 1 and sg[0]['x1'] == 0 and fr(sg[0]['y1']) == line[1] and fr(sg[0]['y2']) == at(line, fr(sg[0]['x2'])) and sg[0]['cls'] == 'ln', 'figure %s: the drawn segment lies on the line of best fit and starts on the y-axis' % name)
    ok(fr(sg[0]['x2']) >= max(p[0] for p in data) and fr(sg[0]['x2']) < f['xmax'] and at(line, fr(sg[0]['x2'])) < f['ymax'] and at(line, fr(sg[0]['x2'])) > 0, 'figure %s: the line runs past the last data point and stays inside the window' % name)
    ok(f['grid'] == dict(sx=sx, sy=sy, lx=lx, ly=ly) and f.get('q1') is True, 'figure %s: a first-quadrant grid with lines every %s and %s, numbered every %s and %s' % (name, sx, sy, lx, ly))
    for px_, py_ in named:
        ok(px_ % sx == 0 and py_ % sy == 0 and 0 <= px_ <= math.floor(f['xmax'] / sx) * sx and 0 <= py_ <= math.floor(f['ymax'] / sy) * sy, 'figure %s: the point (%s, %s) named in the text sits where two grid lines cross' % (name, px_, py_))
    ok(all(p[0] % sx == 0 for p in data), 'figure %s: every data point sits on a vertical grid line' % name)
    ok(f['xt'] == xt and f['yt'] == yt and f['xl'] == '' and f['yl'] == '', 'figure %s: the axes are titled %s and %s' % (name, xt, yt))
    ok(math.floor(f['ymax'] / sy) * sy >= max(p[1] for p in data) and f['ymax'] - math.floor(f['ymax'] / ly) * ly >= 0.04 * (f['ymax'] - f['ymin']), 'figure %s: the grid reaches the highest point, and the top number clears the arrowhead' % name)
scatter_ok('r_scatter', SEED, SEED_L, 1, 5, 2, 10, [(0, 10), (10, 40), (6, 30)], 'Age (weeks)', 'Height (cm)')
scatter_ok('s5', CARS, CARS_L, 1, 2, 2, 4, [(0, 24), (8, 12), (6, 16)], 'Age (years)', 'Resale value (thousands of dollars)')
scatter_ok('p7', ADS, ADS_L, 1, 10, 2, 20, [(0, 20), (5, 50)], 'Advertising (hundreds of dollars)', 'Units sold')
scatter_ok('c1', STUDY, STUDY_L, 1, 10, 2, 20, [(0, 40), (10, 90), (2, 60)], 'Hours studied', 'Test score')
ok('in weeks' in UNITS['R5.A'] and 'in centimeters' in UNITS['R5.A'] and 'in years' in UNITS['S5.prob'] and 'in thousands of dollars' in UNITS['S5.prob'] and 'in hundreds of dollars' in UNITS['P7.stem'], 'the units in each question match the axis titles of its scatterplot')
ok(abs(actual(STUDY, 2) - at(STUDY_L, 2)) >= 10 and abs(actual(CARS, 6) - at(CARS_L, 6)) >= 1 and abs(actual(SEED, 6) - at(SEED_L, 6)) >= 2, 'the data points that the questions ask about are clearly off the line')
RC_POS = [(1, 1.5), (2, 2.2), (3, 3.6), (4, 3.9), (5, 5.4), (6, 5.8), (7, 7.3), (8, 7.9), (9, 9.2)]
RC_NONE = [(1, 5), (2, 8), (3, 2.5), (4, 6.5), (5, 4), (6, 8.5), (7, 3), (8, 6), (9, 5.2)]
RC_NEG = [(1, 9), (2, 8.4), (3, 6.9), (4, 6.6), (5, 5.1), (6, 4.3), (7, 3.2), (8, 2.4), (9, 1.1)]
ok((B.RC_POS, B.RC_NONE, B.RC_NEG) == (RC_POS, RC_NONE, RC_NEG), 'the three small data sets for the pictures of r are the ones whose r was computed here')
for name, data in (('rc_pos', B.RC_POS), ('rc_none', B.RC_NONE), ('rc_neg', B.RC_NEG)):
    ok(dots(name) == [(fr(x_), fr(y_)) for x_, y_ in data] and 'grid' not in FIGS[name] and 'segs' not in FIGS[name] and FIGS[name].get('q1') is True, 'figure %s: nine points in the first quadrant, no grid and no line' % name)
# Practice 4: four small graphs; a direct proportion is the line through the origin
panels = FIGS['p4']['panels']
ok([p['t'] for p in panels] == ['A', 'B', 'C', 'D'] and [p['fig'] for p in panels] == ['p4a', 'p4b', 'p4c', 'p4d'], 'figure p4: four graphs labelled A to D')
def proportional(f): return len(f.get('lines', [])) == 1 and f['lines'][0]['b'] == 0 and f['lines'][0]['m'] != 0 and not f.get('curves')
mc_flags(G[3], [proportional(FIGS[p['fig']]) for p in panels], 'practice 4')
ok(FIGS['p4a']['lines'] == [dict(m=0.7, b=1.3)] and FIGS['p4b']['curves'][0]['inv'] == 1.5 and FIGS['p4b']['curves'][0]['from'] > 0 and FIGS['p4c']['lines'] == [dict(m=1.2, b=0)] and FIGS['p4d']['curves'] == [dict(a=0.45, b=0, c=0)],
   'figure p4: A is a line that crosses the y-axis above the origin, B is an inverse variation for positive x, D is a parabola with its vertex at the origin')
used = set(sum(RULE_FIGS.values(), [])) | set(s['fig'] for s in S if 'fig' in s) | set(it['fig'] for it in G + Cq if 'fig' in it)
ok(used | set(p['fig'] for p in panels) == set(FIGS) and B.N_FIGS == len(used) == 12, 'every figure is used once, and the builder counts 12 pictures')

# ---- the Desmos badges, and the rule and move names that the notes point to
MOVES = {'points': (2, 1, 'Use a tilde to find the constants: a function through given points'), 'slider': (1, 5, 'Slide an unknown constant'), 'fit': (1, 9, 'A table and a tilde: the line of best fit')}
ok((B.MOVE_POINTS, B.MOVE_SLIDER, B.MOVE_FIT) == (MOVES['points'], MOVES['slider'], MOVES['fit']), 'the three Desmos moves that the badges name')
ok(UNITS['R1.badges'] == B.dbadge(*MOVES['points']) and UNITS['R5.badges'] == B.dbadge(*MOVES['fit']) == UNITS['R6.badges'] and UNITS['R7.badges'] == B.dbadge(*MOVES['slider']) + B.dbadge(*MOVES['points']),
   'Rule 1 points to Desmos 2 Move 1, Rules 5 and 6 to Desmos 1 Move 9, Rule 7 to Desmos 1 Move 5 and Desmos 2 Move 1')
ok(all(('R%d.badges' % i in UNITS) == (i in (1, 5, 6, 7)) for i in range(1, 8)), 'Rules 2, 3 and 4 have no Desmos badge')
ok(B.DESMOS_SHEETS[1] == ('SAT Desmos 1: Core Moves', B.DESMOS1_URL) and B.DESMOS_SHEETS[2] == ('SAT Desmos 2: Next Steps', B.DESMOS2_URL), 'the badges link to the two SAT Desmos sheets')
def names_in(fname):
    """The rule (or move) names printed on another sheet of the library, when that sheet is beside this one."""
    p = os.path.join(B.ROOT, 'test-prep', 'sat', fname)
    if not os.path.exists(p): return None
    out = {}
    for tag, name in re.findall(r'<span class="rtag">(.*?)</span>\s*<span class="rname">(.*?)</span>', open(p, encoding='utf-8').read(), re.S):
        out.setdefault(plain(tag).strip(), plain(name).strip())
    return out
POINTERS = [('SAT-Math-1-Linear-Equations.html', 'Rule 3', 'Slope is a rate of change'), ('SAT-Math-5-Ratios-Rates-Proportions.html', 'Rule 3', 'Direct variation'),
            ('SAT-Math-5-Ratios-Rates-Proportions.html', 'Rule 5', 'Inverse variation'), ('SAT-Math-6-Percentages.html', 'Rule 2', 'Percent change'),
            ('SAT-Math-7-Exponents-and-Exponential-Models.html', 'Rule 5', 'Growth and decay factors'), ('SAT-Math-7-Exponents-and-Exponential-Models.html', 'Rule 7', 'Half-life, doubling time and compound interest'),
            ('SAT-Math-7-Exponents-and-Exponential-Models.html', 'Rule 8', 'A constant to find, and average rate of change'),
            ('SAT-Desmos-1-Core-Moves.html', 'Move 5', MOVES['slider'][2]), ('SAT-Desmos-1-Core-Moves.html', 'Move 9', MOVES['fit'][2]), ('SAT-Desmos-2-Next-Steps.html', 'Move 1', MOVES['points'][2])]
for fname, tag, phrase in POINTERS:
    there = names_in(fname)
    if there is not None:
        ok(there.get(tag, '').startswith(phrase), 'the pointer to %s of %s still matches that sheet (it is named: %s)' % (tag, fname, there.get(tag)))
# A link to a SAT Math sheet is labelled with that sheet's topic (the part of its page title after "SAT Math: "), never with a number:
# the file names keep their old numbers, and the numbers a student sees are only in the library listing. A Desmos sheet keeps its full title.
TITLES = {B.LINEAR_URL: 'Linear Equations', B.RATIOS_URL: 'Ratios, Rates and Proportions', B.PERCENT_URL: 'Percentages',
          B.EXPO_URL: 'Exponents and Exponential Models', B.DESMOS1_URL: 'SAT Desmos 1: Core Moves', B.DESMOS2_URL: 'SAT Desmos 2: Next Steps',
          B.NEXT_URL: B.NEXT_TITLE}
def _page_title(url):
    p = os.path.join(B.ROOT, url[len(B.SITE):])
    if not os.path.exists(p): return None
    return re.search(r'<title>(.*?)</title>', open(p, encoding='utf-8').read()).group(1)
for url, label in TITLES.items():
    t = _page_title(url)
    if t is not None: ok(t == label or t == 'SAT Math: ' + label, 'the label "%s" is the title of the page it opens (%s)' % (label, t))
ok(not any(re.match(r'SAT Math \d', label) for label in TITLES.values()) and 'SAT Math' not in plain(B.RULES + B.TAB5_INTRO), 'no link or sentence names a SAT Math sheet by number')
ok(B.NEXT_URL == B.SITE + 'test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html' and B.NEXT_TITLE == 'Inequalities and Absolute Value', 'the next sheet in the work-through order is Inequalities and Absolute Value')
_links = re.findall(r'<a href="([^"#]+)" [^>]*>([^<]+)</a>', B.RULES + B.TAB5_INTRO)
ok(len(_links) == 11 and all(TITLES.get(url) == text for url, text in _links), 'each of the 11 links in the text carries the title of the sheet it opens')
for url in set(re.findall(r'href="([^"]+)"', B.RULES + B.TAB5_INTRO)):
    ok(url.split('#')[0] in (B.LINEAR_URL, B.RATIOS_URL, B.PERCENT_URL, B.EXPO_URL, B.DESMOS1_URL, B.DESMOS2_URL), 'link goes to a sheet of the library: ' + url)
for url in (B.LINEAR_URL, B.RATIOS_URL, B.PERCENT_URL, B.EXPO_URL, B.DESMOS1_URL, B.DESMOS2_URL, B.NEXT_URL):
    local = os.path.join(B.ROOT, url[len(B.SITE):])
    ok(url.startswith(B.SITE + 'test-prep/sat/SAT-') and (os.path.exists(local) or not os.path.exists(os.path.join(B.ROOT, 'test-prep', 'sat', 'SAT-Math-5-Ratios-Rates-Proportions.html'))), 'the linked sheet exists in the library: ' + url)

# =====================================================================================================
# THE BUILT PAGE: it carries this content, and the sentences that count rules, steps and questions agree with it
# =====================================================================================================
_tmp = tempfile.mkdtemp(prefix='verify_modeling_')
try:
    with contextlib.redirect_stdout(io.StringIO()):
        B.build(os.path.join(_tmp, 'page.html'))
    PAGE = B.series_links.strip(open(os.path.join(_tmp, 'page.html'), encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
finally:
    shutil.rmtree(_tmp, ignore_errors=True)
def page_has(text, what, times=1):
    ok(PAGE.count(text) == times, 'the built page: ' + what)
page_has('<title>SAT Math: Modeling and Scatterplots</title>', 'its title')
page_has('<h1>SAT Math: Modeling and Scatterplots</h1>', 'its heading')
page_has('>1. Modeling Rules</button>', 'the name of tab 1')
page_has(B.nw(B.RULES).rstrip('\n'), 'the rules tab is the text read here')
page_has('<p>' + B.nw(B.TAB2_INTRO) + '</p>', 'the tab 2 intro')
page_has(B.TAB3_TOOLBAR, 'the tab 3 toolbar')
page_has(B.nw(B.TAB4_INTRO), 'the tab 4 intro')
page_has(B.nw(B.TAB5_INTRO), 'the tab 5 intro')
page_has(B.nw(B.TAKEAWAY_PROMPT), 'the takeaway prompt')
page_has(B.FIGS_JS, 'the figures are the ones checked here')
for name, data in (('STEPS', S), ('FLUENCY', B.FLUENCY), ('GAUNTLET', G), ('CHALLENGE', Cq), ('EXIT', X)):
    mt = re.search(r'var ' + name + r' = (\[.*?\]);\n', PAGE, re.S)
    ok(mt and json.loads(mt.group(1).replace('<\\/', '</')) == B._clean(B.nw_all(data)), 'the built page carries the %s data checked here' % name)
page_has("(i === 4 ? 'That was the last starred step. The next two cover ideas that come up less often.' : '')", 'the hint after step 5 says that two steps follow')
ok(sum(1 for s in S if not s['ess']) == 2 and len(S) == 7, 'two unstarred steps follow the five starred ones')
page_has('Step 1 of 7', 'the step counter starts at 1 of 7')
page_has(B.STACK_CSS, 'the phone layout of the four-model table')
ok("content: 'Stays the same: '" in B.STACK_CSS and B.RULES.count('<table class="cases stack">') == 1 and '<th>What stays the same</th>' in B.RULES,
   'the four-model table: on a phone the last cell carries the heading of its column')
ok('sat-modeling-sheet:rule' in PAGE and 'sat-linear-sheet' not in PAGE, 'the built page saves answers under its own name')
ok('Linear Equations</title>' not in PAGE and 'SAT-Math-2-Quadratics.html' not in PAGE and chr(8212) not in PAGE, 'the built page has no leftover from the shell and no em dash')
page_has('Ready for the next topic?', 'one next-topic line')
page_has('<p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + B.NEXT_URL + '" ' + B.A_STYLE + '>' + B.NEXT_TITLE + ' &#8594;</a></p>\n        </div>', 'the exit card ends with the link to the next sheet')
ok(PAGE.count('class="dz-badge"') == 5 + 1 and B.DZ_BADGE_CSS in PAGE, 'the built page shows five Desmos badges and one in the legend, with their styles')
for url, label in ((B.LINEAR_URL, 'Linear Equations &#8594;'), (B.RATIOS_URL, 'Ratios, Rates and Proportions &#8594;'), (B.EXPO_URL, 'Exponents and Exponential Models &#8594;'), (B.DESMOS1_URL, 'SAT Desmos 1: Core Moves &#8594;')):
    page_has('<a href="' + url + '" ' + B.A_STYLE + '>' + label + '</a>', 'the exit tab links to ' + label[:-8])
n_graded = len(S) + N_TYPED_SKILL + len(G) + len(Cq) + sum(len(it.get('extras', [])) for it in Cq) + len(X)
ok(n_graded == 7 + 38 + 12 + 7 + 6 + 3 == 73, 'every graded item is recomputed above: 73 in all')

# =====================================================================================================
# Layer 3: fingerprints of every piece of text, every answer key and every figure
# =====================================================================================================
def fingerprint(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]
def _key(it): return json.dumps({k_: it[k_] for k_ in ('ess', 'type', 'diff', 'accept', 'correct', 'label', 'fig', 'desmos') if k_ in it}, sort_keys=True, ensure_ascii=False)
PRINTS = {uid: fingerprint(text) for uid, text in UNITS.items()}
for i, s in enumerate(S, 1): PRINTS['S%d.key' % i] = fingerprint(_key(s) + _key(s['micro']))
for sec in B.FLUENCY:
    for j, it in enumerate(sec['items'], 1): PRINTS['K%s%d.key' % (sec['sec'][0], j)] = fingerprint(_key(it))
for i, it in enumerate(G, 1): PRINTS['P%d.key' % i] = fingerprint(_key(it))
for i, it in enumerate(Cq, 1): PRINTS['H%d.key' % i] = fingerprint(_key(it) + ''.join(_key(e) for e in it.get('extras', [])))
for i, it in enumerate(X, 1): PRINTS['X%d.key' % i] = fingerprint(_key(it))
for name, f in FIGS.items(): PRINTS['fig.%s.draw' % name] = fingerprint(json.dumps(f, sort_keys=True, ensure_ascii=False))
PRINTS['data.mini'] = fingerprint(json.dumps([B.RC_POS, B.RC_NONE, B.RC_NEG]))
PRINTS['rules.html'] = fingerprint(B.RULES)                      # the rules tab as a whole, tags and attributes included

if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = {')
    items = sorted(PRINTS.items())
    for i in range(0, len(items), 4):
        print('    ' + ' '.join("'%s': '%s'," % kv for kv in items[i:i + 4]))
    print('}')
    sys.exit(0)

#@@FINGERPRINTS@@
FINGERPRINTS = {
    'H1.diff': '268a811143', 'H1.key': '8c6a8697c8', 'H1.label': '9bad8fe0c1', 'H1.sol': '87de2793c1',
    'H1.stem': 'b41092c7db', 'H1.trap': '5146458e36', 'H1.x1.exp': 'cc71f5362f', 'H1.x1.label': 'd5eb8726a3',
    'H1.x1.q': 'ee45c794e4', 'H1.x2.exp': '2468323512', 'H1.x2.label': 'd5eb8726a3', 'H1.x2.q': '3a81fd52e1',
    'H1.x3.exp': 'c6ccc66ad3', 'H1.x3.label': 'd5eb8726a3', 'H1.x3.q': 'd37f559b01', 'H1.xintro': 'd2b306e07a',
    'H2.diff': '30e61fe932', 'H2.key': 'd0ac238c1f', 'H2.label': 'a85c47633c', 'H2.sol': 'b7525b17a3',
    'H2.stem': '17ca733090', 'H2.trap': '5a574a8ad5', 'H2.x1.exp': '8f79fe42c4', 'H2.x1.label': 'd5eb8726a3',
    'H2.x1.q': '2b049c0b97', 'H2.x2.exp': '6a80cff54a', 'H2.x2.label': 'd5eb8726a3', 'H2.x2.q': '6692eccfd3',
    'H2.x3.exp': '8a9d437102', 'H2.x3.label': 'd5eb8726a3', 'H2.x3.q': 'e8982f39c0', 'H2.xintro': '3acb5b53a1',
    'H3.diff': '30e61fe932', 'H3.key': '3e3fb84432', 'H3.label': '1dabe2d02d', 'H3.sol': '2caeb95bf6',
    'H3.stem': '9af753c3e5', 'H3.trap': '8c17a05334', 'H4.diff': '20a89915f1', 'H4.key': 'f495d30899',
    'H4.label': '737a32d7a9', 'H4.sol': '887811cbca', 'H4.stem': 'b5c4e3e6c0', 'H4.trap': '038c44beb9',
    'H5.diff': '20a89915f1', 'H5.key': '6112c31ee0', 'H5.label': 'bb476f9d7d', 'H5.sol': '40e4c57d84',
    'H5.stem': 'bcc065ba0d', 'H5.trap': '3b1cd4d2b5', 'H6.diff': '20a89915f1', 'H6.key': '06c2607070',
    'H6.label': 'a85c47633c', 'H6.sol': 'c4372db09c', 'H6.stem': '9b427bc128', 'H6.trap': '0be32a4ab4',
    'H7.diff': '20a89915f1', 'H7.key': 'f0c661e7c2', 'H7.opt0': '1984a1ae9b', 'H7.opt1': 'ead1f7aeaa',
    'H7.opt2': '39cce12955', 'H7.opt3': '6b3ef24b7b', 'H7.sol': 'b9dbbe4814', 'H7.stem': 'fbfdeada9f',
    'H7.trap': 'b848a1b7b4', 'KA.sec': 'f269fdfbcb', 'KA1.exp': '142731aa3a', 'KA1.key': '241e9a1fca',
    'KA1.q': 'b5a609a124', 'KA2.exp': '77a20512b4', 'KA2.key': 'def2507227', 'KA2.q': 'a2a8eb9816',
    'KA3.exp': '202717d2d8', 'KA3.key': '1617c6ae9c', 'KA3.q': 'e3f8046be8', 'KA4.exp': '43dd0a303c',
    'KA4.key': '1fe592c6ad', 'KA4.q': '1e624ede2d', 'KA5.exp': 'ef2f507a44', 'KA5.key': 'ad42d0fe51',
    'KA5.q': '68ff65424c', 'KB.sec': '63cecc76c3', 'KB1.exp': '57e86f9158', 'KB1.key': '0581076173',
    'KB1.q': '40f65e441b', 'KB2.exp': '3d325aaaee', 'KB2.key': '47115ff5ba', 'KB2.q': '1a1351da0a',
    'KB3.exp': 'c8fa24a07f', 'KB3.key': 'a7fc9d1c7b', 'KB3.q': '9091c79351', 'KB4.exp': '383a7b01ea',
    'KB4.key': 'c7d1e91183', 'KB4.q': '3a6aee897d', 'KB5.exp': 'a35a507c27', 'KB5.key': '2118c6cf1f',
    'KB5.q': '55e99cbbd6', 'KC.sec': '9f713174fd', 'KC1.exp': '09b2818d2f', 'KC1.key': 'a97b6e2cec',
    'KC1.q': '2b1a3bc9c4', 'KC2.exp': '1513395f5b', 'KC2.key': 'def2507227', 'KC2.q': 'f4489356b8',
    'KC3.exp': 'e0d40d3c0d', 'KC3.key': '01ff48dee4', 'KC3.q': '4a50b22925', 'KC4.exp': '7ede64bdf5',
    'KC4.key': '877d408c23', 'KC4.q': '9f4fe4cfe2', 'KC5.exp': '88a49a6ccd', 'KC5.key': '3b164c24ee',
    'KC5.q': 'b8be4cf41b', 'KD.sec': '2fcbc4baad', 'KD1.exp': '304ece6246', 'KD1.key': 'a55f3d2207',
    'KD1.q': '34e6407ada', 'KD2.exp': '563f91d6c7', 'KD2.key': '3842eb5cb6', 'KD2.q': '7c4e804723',
    'KD3.exp': 'fdd96f24f0', 'KD3.key': '1bade2768c', 'KD3.q': 'f9ac3691bf', 'KD4.exp': '736a3301c4',
    'KD4.key': 'abbe70d114', 'KD4.q': '295719541c', 'KD5.exp': 'e604eb7e84', 'KD5.key': 'eb926f2295',
    'KD5.q': 'a9f000f3e9', 'KE.sec': 'e472a40d7a', 'KE1.exp': '42d436e21e', 'KE1.key': '902801c0e9',
    'KE1.q': 'fdc34ca34e', 'KE2.exp': '78113c6f78', 'KE2.key': 'ad42d0fe51', 'KE2.q': 'ae22189ddd',
    'KE3.exp': '37fb1476fd', 'KE3.key': '877d408c23', 'KE3.q': 'b431c29a08', 'KE4.exp': '47c3e363e0',
    'KE4.key': '34f717103f', 'KE4.q': '50be606fbc', 'KE5.exp': '06f925a532', 'KE5.key': '877d408c23',
    'KE5.q': '3c11b68db5', 'KE6.exp': '62d4ba9958', 'KE6.key': '7161be0099', 'KE6.q': '1bfdfda2d1',
    'KF.sec': 'e37542421f', 'KF1.exp': 'a1eec8bb1a', 'KF1.key': 'a6807974ba', 'KF1.q': 'f865a46509',
    'KF2.exp': '68c7fc5561', 'KF2.key': '872387d72d', 'KF2.q': '6757e30966', 'KF3.exp': '5d00056a2e',
    'KF3.key': '12126603dd', 'KF3.q': '382a4efb34', 'KF4.exp': '68e04f9f98', 'KF4.key': 'def2507227',
    'KF4.q': 'f3c6d42bdc', 'KG.sec': '1380948784', 'KG1.exp': 'cc3313d07b', 'KG1.key': '0581076173',
    'KG1.q': '71aa8fd7ac', 'KG2.exp': '37504e7e0c', 'KG2.key': '74308b159a', 'KG2.q': '689fa58479',
    'KG3.exp': '85c2b9fdf8', 'KG3.key': '75e1c05361', 'KG3.q': '0170b70428', 'KG4.exp': 'c62498298f',
    'KG4.key': '141cba69b6', 'KG4.q': '54a1c9baed', 'KG5.exp': 'e674086425', 'KG5.key': 'cf691217d3',
    'KG5.q': 'a364df5385', 'KH.sec': '670a6705b1', 'KH1.exp': '377328266b', 'KH1.key': 'efd0f1eebc',
    'KH1.q': 'e4edb379c8', 'KH2.exp': '2c218b6c7b', 'KH2.key': '9599c9bf66', 'KH2.q': '825ad829ad',
    'KH3.exp': '6b8b813f9b', 'KH3.key': 'a8a990e5e4', 'KH3.q': '60ada8e44b', 'M1': '8375c22b08',
    'M10': 'f8b61dbdde', 'M2': 'bc1bc4efc0', 'M3': 'a34156275c', 'M4': '8d122a69f2',
    'M5': '5321969699', 'M6': '4159a6dcdc', 'M7': '00210558a8', 'M8': '823d3f715b',
    'M9': '98a01bd76b', 'P1.key': '63f5dfdd76', 'P1.opt0': '4e3166c2a9', 'P1.opt1': 'fb822f0388',
    'P1.opt2': '64bda84c94', 'P1.opt3': '0b947fc098', 'P1.sol': '13b7beec40', 'P1.stem': 'a0be712cea',
    'P1.trap': 'bf14f43c43', 'P10.key': '8270ff5a90', 'P10.label': '105e66635c', 'P10.sol': '04aaea72c7',
    'P10.stem': '156b88b677', 'P10.trap': 'f07a13b882', 'P11.key': 'da95cd3eb0', 'P11.opt0': '43e977c0b2',
    'P11.opt1': '25e4e74019', 'P11.opt2': 'dedf65fb47', 'P11.opt3': 'c11a931895', 'P11.sol': 'f73905c21a',
    'P11.stem': '72a9578d4d', 'P11.trap': 'da10e7bf1b', 'P12.key': 'caf001f295', 'P12.label': 'fd6a9a2c6a',
    'P12.sol': 'd595dfefba', 'P12.stem': '69c7dd25c0', 'P12.trap': 'b9b5e19618', 'P2.key': 'aaa5851b22',
    'P2.label': '32a5a247b9', 'P2.sol': '79ea7d8a05', 'P2.stem': 'c7b0238207', 'P2.trap': 'f735e9312e',
    'P3.key': '7cc96c8871', 'P3.opt0': '79069377f9', 'P3.opt1': '601a7806cb', 'P3.opt2': '287cf19c4f',
    'P3.opt3': 'c687871357', 'P3.sol': '2595e440ca', 'P3.stem': '57e6e04fca', 'P3.trap': '08c587f679',
    'P4.key': 'dd19e9eeb7', 'P4.opt0': 'a2e161fba4', 'P4.opt1': 'f78b5de982', 'P4.opt2': '2b500435ee',
    'P4.opt3': '954ccdbcc1', 'P4.sol': '217e5f71ac', 'P4.stem': '9b10e553ec', 'P4.trap': '2102510e38',
    'P5.key': '14dce882be', 'P5.label': '2377461fb8', 'P5.sol': '6fc8f3dd82', 'P5.stem': 'c518040a08',
    'P5.trap': 'a437bf83f8', 'P6.key': 'ecb89a814e', 'P6.opt0': 'e91abf2210', 'P6.opt1': '9bb3ba025c',
    'P6.opt2': '8841562a8b', 'P6.opt3': '0dddd94ef8', 'P6.sol': '69a4fd1d87', 'P6.stem': '7ed7e9a776',
    'P6.trap': '702a47b3f8', 'P7.key': '0f9725fe58', 'P7.label': '39b5aed38b', 'P7.sol': '2de41bc280',
    'P7.stem': '309254c0c1', 'P7.trap': '4c0ab4253c', 'P8.key': 'c9dfa596e8', 'P8.opt0': 'a3a65ec059',
    'P8.opt1': '0b44f0d4de', 'P8.opt2': 'c39404dcf1', 'P8.opt3': '75a6896a76', 'P8.sol': 'caee542f2d',
    'P8.stem': '8e16f72181', 'P8.trap': '090fb5675b', 'P9.key': 'd8469c4f1b', 'P9.label': 'a85c47633c',
    'P9.sol': 'cd71a2877d', 'P9.stem': 'd92ef23f42', 'P9.trap': '9d735d4d2e', 'R1.A': 'da622f1a72',
    'R1.B': 'f0d9a9e9a7', 'R1.C': '3b28bd71b7', 'R1.D': '42f1818e5d', 'R1.E': '27171e87c1',
    'R1.badges': '1f26c98cfe', 'R1.lead': 'e60fce530f', 'R1.name': '14f065c23d', 'R1.note': 'f0f66f5b84',
    'R1.row1': '76e568d7c4', 'R1.row2': '6a71f29d6e', 'R1.row3': '2cb406d1e3', 'R1.row4': 'a8e272ae7f',
    'R1.row5': '910fc8a966', 'R1.row6': '4301fef3a7', 'R1.row7': 'c941260c40', 'R2.A': '4ac91c5db3',
    'R2.B': 'c5e7613a1a', 'R2.C': '628f628c13', 'R2.D': 'bb272c8b80', 'R2.E': '38d3963c44',
    'R2.cap1': '659b8f6d81', 'R2.cap2': '409e5524bc', 'R2.cap3': '2ee22d0a1f', 'R2.lead': 'd6a35db2fb',
    'R2.name': '6a15f8ff8d', 'R2.note': 'adf9ddbd01', 'R2.row1': '5ed8786bc3', 'R2.row2': 'd88e31a7e7',
    'R2.row3': '2273989cf0', 'R2.row4': '3c7c9430e7', 'R2.row5': 'a5a89146d1', 'R2.row6': 'c199f3af36',
    'R3.A': '7856f6d86e', 'R3.B': 'f88e37f24c', 'R3.C': '5775d4bf3f', 'R3.D': '61585ce421',
    'R3.lead': 'ffdfa02c8e', 'R3.name': '8e26eaf051', 'R3.note': '69a607c74a', 'R3.row1': '1389fac274',
    'R3.row2': '84d82680fb', 'R3.row3': '943eb1b1df', 'R3.row4': '606da21483', 'R3.row5': 'fa57905c56',
    'R3.row6': '449abfc256', 'R3.row7': '26d5fad9c8', 'R4.A': '8ee8153d3c', 'R4.B': 'f1bd662f38',
    'R4.C': '27deac828c', 'R4.D': '4880031f2f', 'R4.lead': 'cd8bdbd70d', 'R4.lead2': '6b497e236c',
    'R4.name': 'c9740df4e8', 'R4.note': '9670ff1955', 'R4.row1': 'e4bc8fb71a', 'R4.row2': 'a1587f43b4',
    'R4.row3': '7ae4485488', 'R4.row4': '600085fd4f', 'R4.row5': 'b8fe22db75', 'R4.row6': '898746b013',
    'R4.table': '48a5b0a9bb', 'R5.A': '4154093876', 'R5.B': 'ca7463bc14', 'R5.C': 'f28da3d467',
    'R5.D': '154214328d', 'R5.E': 'f5afbf8b0e', 'R5.badges': 'fbfb641b24', 'R5.lead': '1a17cd6e9f',
    'R5.name': '3d42ba0b79', 'R5.note': '5e8407cf70', 'R5.row1': 'c191389e40', 'R5.row2': '44215bb4ed',
    'R5.row3': '093c056785', 'R5.row4': 'b360b2c406', 'R5.row5': '62679954d9', 'R5.row6': 'ab95d4118f',
    'R5.row7': '13817d3cce', 'R5.row8': '19076cc892', 'R6.A': '8f39e856a8', 'R6.B': 'c9d77be33c',
    'R6.C': '23c25a1608', 'R6.badges': 'fbfb641b24', 'R6.cap1': '5cbf3e81b8', 'R6.cap2': '996fa5c0de',
    'R6.cap3': 'adef96a1e9', 'R6.lead': 'd8f26924ce', 'R6.name': 'b28264e06f', 'R6.note': '4d0e331e96',
    'R6.row1': 'aa4185f73a', 'R6.row2': '82f6d40e2e', 'R6.row3': 'd688e92ce5', 'R6.row4': '4a93ccd075',
    'R6.row5': 'dde16445a3', 'R6.row6': '4a2494461e', 'R7.A': '4a0811ad95', 'R7.B': '9c126b8372',
    'R7.C': '538b17fba5', 'R7.D': 'ff1574ee53', 'R7.badges': 'a46201b7d4', 'R7.lead': '090584be68',
    'R7.name': '9c48261cb2', 'R7.note': '573323c8e1', 'R7.row1': 'f52f7d7a8b', 'R7.row2': '59b5f68c0a',
    'R7.row3': '266df34e5b', 'R7.row4': '0b26134946', 'R7.row5': '07441cd320', 'R7.row6': 'b6da77d8a4',
    'S1.key': '09bcc50607', 'S1.micro.exp': '1660075157', 'S1.micro.q': 'a0b3037783', 'S1.name': '7cfbdad7ef',
    'S1.prob': '5595e0c4f5', 'S1.rule': '8d900eccb4', 'S1.say': 'ea1d79fc49', 'S1.sol': '431c69ba74',
    'S1.trap': 'aaeecd62e5', 'S2.key': '3078af5fe3', 'S2.micro.exp': 'e828030850', 'S2.micro.q': 'db61675c8a',
    'S2.name': '0fb035929c', 'S2.prob': 'e8bae863cb', 'S2.rule': '20dc28eba6', 'S2.say': '93cec02b10',
    'S2.sol': '401a3d19d5', 'S2.trap': '58c59d04ab', 'S3.key': '77824b5752', 'S3.micro.exp': 'e98b011cd9',
    'S3.micro.q': '18d69683d3', 'S3.name': '4421002cdd', 'S3.prob': '833481139b', 'S3.rule': '2a102e495a',
    'S3.say': '802c673829', 'S3.sol': '3382a1c6ad', 'S3.trap': 'a3f29797a3', 'S4.key': '7b8daa63cb',
    'S4.micro.exp': 'ff9553d4d5', 'S4.micro.q': '159f744f1b', 'S4.name': 'a5508950d2', 'S4.prob': '011089007e',
    'S4.rule': 'd63eb70bb3', 'S4.say': 'a7d531fcb6', 'S4.sol': 'd9ab1aa71b', 'S4.trap': '6db79b50df',
    'S5.key': '2d286d575f', 'S5.micro.exp': '5612b723ba', 'S5.micro.q': '771dde99a4', 'S5.name': '485b1ef4d1',
    'S5.prob': 'eea2819089', 'S5.rule': '115ac64214', 'S5.say': '93b6a4e551', 'S5.sol': '8588b3133e',
    'S5.trap': 'e09de5d997', 'S6.key': 'e2dad32e6d', 'S6.micro.exp': '44c8647cb0', 'S6.micro.q': 'f5fc399607',
    'S6.name': '1b21d8004e', 'S6.prob': 'b2d7cc7013', 'S6.rule': 'b1308b9e9e', 'S6.say': '1ea70ba0f2',
    'S6.sol': '82c1a70d16', 'S6.trap': 'd585853f1c', 'S7.key': '5246806d71', 'S7.micro.exp': '0906057dc6',
    'S7.micro.q': 'e68e8ba065', 'S7.name': '4092c8aedf', 'S7.prob': '687f42fa7b', 'S7.rule': '076c4bae3b',
    'S7.say': 'a307e57219', 'S7.sol': '9e1d0a4a97', 'S7.trap': 'aaa2785dbe', 'X1.exp': '7716dbc018',
    'X1.key': '4f79fee2a7', 'X1.opt0': '4b5aa09ed8', 'X1.opt1': '4c3891d608', 'X1.opt2': '1cdb91ffa5',
    'X1.opt3': 'a97f6a70c8', 'X1.q': 'ce104e17d8', 'X2.exp': '5cf60bf72a', 'X2.key': '4f79fee2a7',
    'X2.opt0': '41c544263a', 'X2.opt1': '601a7806cb', 'X2.opt2': '630dbb152f', 'X2.opt3': 'ed0d6c36fd',
    'X2.q': '6bfc36cb24', 'X3.exp': '0d5ee3dee2', 'X3.key': '5ccf2d0d41', 'X3.opt0': 'bf2c9074b3',
    'X3.opt1': 'f1965fae07', 'X3.opt2': 'b7616a230c', 'X3.opt3': 'f8366cd619', 'X3.q': 'c8f3965cf0',
    'data.mini': '6790d9af55', 'fig.c1.alt': 'a876d04d78', 'fig.c1.draw': 'ed02bf29db', 'fig.p4.alt': 'd96ac746d3',
    'fig.p4.draw': 'fdfbb9b80a', 'fig.p4a.alt': '573b404ed6', 'fig.p4a.draw': '0c24ffeeed', 'fig.p4b.alt': 'eca741085f',
    'fig.p4b.draw': 'a194d5555b', 'fig.p4c.alt': '785ab83632', 'fig.p4c.draw': 'c26f3a0a7b', 'fig.p4d.alt': '3a730fc077',
    'fig.p4d.draw': 'f09f8d480a', 'fig.p7.alt': 'd4b55b413e', 'fig.p7.draw': 'fdec6f8d2a', 'fig.r_direct.alt': '7136e98dcb',
    'fig.r_direct.draw': '5f9bbe3edf', 'fig.r_inverse.alt': '27eb231e3d', 'fig.r_inverse.draw': 'af6d23faa9', 'fig.r_notdirect.alt': 'e2f873a47e',
    'fig.r_notdirect.draw': 'ddcd386541', 'fig.r_scatter.alt': 'a43f52c03b', 'fig.r_scatter.draw': '3e51992af3', 'fig.r_square.alt': 'f5b72fd1d7',
    'fig.r_square.draw': 'bf0acbc3d3', 'fig.rc_neg.alt': 'be828af580', 'fig.rc_neg.draw': 'cabf5f439c', 'fig.rc_none.alt': '0ce74cdc36',
    'fig.rc_none.draw': '099fd5ecf9', 'fig.rc_pos.alt': 'ca5b3be25f', 'fig.rc_pos.draw': '68b907dc01', 'fig.s5.alt': '5cb817b922',
    'fig.s5.draw': '77b9988443', 'intro': '4dd92a626d', 'legend': 'e338968db4', 'page.tab2': 'e8abfd22f2',
    'page.tab4': '5f35a4cd67', 'page.tab5': 'ab9ea6bb63', 'page.takeaway': 'e0e093dfcb', 'page.toolbar': '08cb73e118',
    'rules.html': 'e7701b136b',
}
#@@END@@
if os.environ.get('VERIFY_NO_FINGERPRINTS') != '1':
    ok(sorted(FINGERPRINTS) == sorted(PRINTS), 'fingerprints: the table lists every piece of text on the page, and nothing else')
    for _uid, _fp in sorted(PRINTS.items()):
        ok(FINGERPRINTS.get(_uid) == _fp, 'the text of %s changed since it was last checked. Re-check its numbers, then update FINGERPRINTS (see the note at the top). It now reads: %s' % (_uid, UNITS.get(_uid, '(an answer key or a figure)')[:300]))

if AUDIT:
    for p_ in problems: print('PROBLEM:', p_)
    print('--- equations on the page that were not evaluated (a general statement, or a letter with no value here):')
    for uid, piece in UNTESTED: print('   %-14s $%s$' % (uid, piece))
    print(len(problems), 'problem(s);', EQ['tested'], 'equations evaluated,', len(UNTESTED), 'not evaluated')
    sys.exit(1 if problems else 0)
print('verify_modeling: %d checks passed (%d graded items, %d printed equations evaluated, %d pieces of text accounted for)' % (n_checks, n_graded, EQ['tested'], len(UNITS)))
