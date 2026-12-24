#!/usr/bin/env python3
"""Answer-key check for the SAT Math sheet Studies and Margin of Error (build_studies.py, same folder).
Run: python3 verify_studies.py            (exit code 0 = every check passed)
     python3 verify_studies.py --free         prints the table of numbers that appear once in a unit
     python3 verify_studies.py --fingerprints prints the fingerprint table
     VERIFY_NO_FINGERPRINTS=1 switches the last layer off (used by the planted-error test).

Most of this sheet is reading, not algebra, so the check has these layers:
1. Answers. Each numeric answer is computed again from the numbers printed in its own question
   (the numbers are read from the built text, not typed here a second time).
2. Keys. For a word answer, the keyed choice must carry the phrase that makes it right, and no other
   choice may carry it. The phrases below are this checker's own answer key.
3. Arithmetic. Each formula with an equals sign in the sheet must be true.
4. Numbers. Inside one unit (an example, a step, a question with its solution), each number must be
   printed at least twice, or be listed in FREE below. A number changed in one place then stands out.
5. Structure. Counts, rule names, ranges that must match a margin of error, figure values, links,
   the numbers of the prep book that must not appear, and the built page carrying the same data.
6. Fingerprints of each text unit, each figure and each key."""
import hashlib, json, os, re, sys, tempfile
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_studies as B

fails = []; n_checks = 0


def ok(label, cond, extra=''):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(label); print('FAIL', label, extra)


# ---------------------------------------------------------------- reading the text
def plain(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    for a, b in (('&#39;', "'"), ('&nbsp;', ' '), ('&middot;', '·'), ('&#8594;', ''), ('{,}', ','), ('\\%', '%'), ('\\times', '×'), ('\\div', '÷')):
        s = s.replace(a, b)
    return re.sub(r'&#\d+;', ' ', s)


NUM = re.compile(r'(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.,])\d+(?:\.\d+)?')


def nums(s):
    """The numbers printed in a text, in order, as exact fractions."""
    return [F(m.group(0).replace(',', '')) for m in NUM.finditer(plain(s).replace('$', ' '))]


def val(s):
    v = nums(s)
    assert len(v) == 1, 'one number expected in %r' % s
    return v[0]


def side(expr):
    """The value of one side of a formula, or None when the side is a letter or is empty."""
    e = expr.replace('{,}', '').replace('\\%', '').replace('\\times', '*').replace('\\div', '/').replace('\\left', '').replace('\\right', '').strip()
    while '\\dfrac' in e:
        e2 = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', e)
        if e2 == e: return 'unreadable'
        e = e2
    if e == '' or re.fullmatch(r'[a-zA-Z]', e): return None
    if not re.fullmatch(r'[0-9.+\-*/() ]+', e): return 'unreadable'
    return eval(re.sub(r'\d+(?:\.\d+)?', lambda m: 'F("%s")' % m.group(0), e), {'F': F})


def formulas(s):
    """(text, values of the sides) for each formula with an equals sign."""
    out = []
    for m in B.MATH_RE.finditer(s):
        seg = m.group(0).strip('$')
        if '=' not in seg: continue
        out.append((seg, [side(p) for p in seg.split('=')]))
    return out


# ---------------------------------------------------------------- the units of the sheet
UNITS = {}          # id -> text


def unit(uid, *texts):
    assert uid not in UNITS, uid
    UNITS[uid] = ' | '.join(t for t in texts if t)


rule_blocks = re.split(r'(?=<div class="ref-rule(?: ess)?">)|(?=<hr class="ref-divider">)', B.RULES)
unit('intro', rule_blocks[0])
RULE_NAMES = []
for k, blk in enumerate(rule_blocks[1:-1], 1):
    RULE_NAMES.append(re.search(r'<span class="rname">(.*?)</span>', blk).group(1))
    rest = blk
    for m in re.finditer(r'<div class="ref-ex"><span class="exlab">Example (\w)</span>(.*?)</div>\n', blk, flags=re.S):
        unit('rule %d example %s' % (k, m.group(1)), m.group(2)); rest = rest.replace(m.group(0), '')
    unit('rule %d text' % k, rest)
for m in re.finditer(r'<div class="ref-case">.*?Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', rule_blocks[-1], flags=re.S):
    unit('mistake ' + m.group(1), m.group(2), m.group(3))
for i, s in enumerate(B.STEPS, 1):
    unit('step %d' % i, s['rule'], s['say'], s['prob'], s['sol'], s['trap'])
    unit('step %d quick check' % i, s['micro']['q'], ' ; '.join(s['micro'].get('opts', [])), s['micro']['exp'])
FL = {}
for sec in B.FLUENCY:
    for j, it in enumerate(sec['items'], 1):
        FL[sec['sec'][0] + str(j)] = it
        unit('skill ' + sec['sec'][0] + str(j), it['q'], ' ; '.join(it.get('opts', [])), it['exp'])
for name, arr in (('practice', B.GAUNTLET), ('challenge', B.CHALLENGE)):
    for i, q in enumerate(arr, 1):
        figtext = ' '.join(re.findall(r'>([^<>]+)</text>', B.SVG_FIGS[q['fig']]['svg'])) if q.get('fig') else ''
        unit('%s %d' % (name, i), q['stem'], figtext, ' ; '.join(q.get('options', [])), q.get('label', ''), q['sol'], q['trap'])
for i, q in enumerate(B.EXIT, 1):
    unit('exit %d' % i, q['q'], ' ; '.join(q['opts']), q['exp'])
for name, text in (('tab 2 intro', B.TAB2_INTRO), ('tab 3 toolbar', B.TAB3_TOOLBAR), ('tab 4 intro', B.TAB4_INTRO), ('tab 5 intro', B.TAB5_INTRO), ('takeaway prompt', B.TAKEAWAY_PROMPT)):
    unit(name, text)

# ---------------------------------------------------------------- layer 1: answers computed again from the question
G, C, X, S = B.GAUNTLET, B.CHALLENGE, B.EXIT, B.STEPS
pct = lambda p: p / 100


def typed(label, item, text, f, n_expected):
    v = nums(text)
    ok(label + ': the question prints %d numbers' % n_expected, len(v) == n_expected, [str(x) for x in v])
    if len(v) != n_expected: return
    want = f(*v)
    got = [F(a) for a in item['accept']]
    ok(label + ': accepted answer %s is the computed value %s' % (item['accept'][0], want), all(g == want for g in got), got)
    ok(label + ': the first accepted form is a plain decimal or whole number', re.fullmatch(r'-?\d+(\.\d+)?', item['accept'][0]) is not None)


typed('step 3 quick check', S[2]['micro'], S[2]['micro']['q'], lambda n, N, k: k / n * N, 3)
typed('step 4 quick check', S[3]['micro'], S[3]['micro']['q'], lambda a, b: (b - a) / 2, 2)
typed('step 6 quick check', S[5]['micro'], S[5]['micro']['q'], lambda N, n: N / n, 2)
typed('skill C1', FL['C1'], FL['C1']['q'], lambda p, N: pct(p) * N, 2)
typed('skill C2', FL['C2'], FL['C2']['q'], lambda n, k, N: k / n * N, 3)
typed('skill C3', FL['C3'], FL['C3']['q'], lambda n, k, N: k / n * N, 3)
typed('skill C4', FL['C4'], FL['C4']['q'], lambda n, p, N: pct(p) * N, 3)
typed('skill C5', FL['C5'], FL['C5']['q'], lambda n, k: k / n * 100, 2)
typed('skill D1', FL['D1'], FL['D1']['q'], lambda e, m: e - m, 2)
typed('skill D2', FL['D2'], FL['D2']['q'], lambda e, m: e + m, 2)
typed('skill D3', FL['D3'], FL['D3']['q'], lambda e, m: e - m, 2)
typed('skill D4', FL['D4'], FL['D4']['q'], lambda a, b: (b - a) / 2, 2)
typed('skill D5', FL['D5'], FL['D5']['q'], lambda a, b: (a + b) / 2, 2)
typed('skill F1', FL['F1'], FL['F1']['q'], lambda N, n: N / n, 2)
typed('practice 3', G[2], G[2]['stem'], lambda e, m: e + m, 2)
typed('practice 10', G[9], G[9]['stem'], lambda N, n: N / n, 2)
typed('challenge 2', C[1], C[1]['stem'], lambda n, k, est: est / (k / n), 3)
typed('challenge 4', C[3], C[3]['stem'], lambda N, p, m: pct(p + m) * N, 3)
# practice 6: the range is read from the figure
p6 = B.SVG_FIGS['p6']
bar6 = [F(x) for x in re.findall(r'<text class="sm"[^>]*>([\d.]+)</text>', p6['svg'])]
ok('practice 6: the figure labels two ends of a range', len(bar6) == 2 and bar6[0] < bar6[1], bar6)
ok('practice 6: accepted answer is half the width of the range in the figure', all(F(a) == (bar6[1] - bar6[0]) / 2 for a in G[5]['accept']), G[5]['accept'])
ok('practice 6: the question itself prints no number, so the figure is needed', nums(G[5]['stem']) == [])
ok('practice 6: the solution uses the range in the figure', nums(G[5]['sol'])[:2] == bar6, nums(G[5]['sol'])[:2])


def keyed_number(label, q, opts, f, n_expected, text):
    v = nums(text)
    ok(label + ': the question prints %d numbers' % n_expected, len(v) == n_expected, [str(x) for x in v])
    if len(v) != n_expected: return
    want = f(*v); vals = [val(o) for o in opts]
    ok(label + ': the keyed choice %s is the computed value %s' % (opts[q['correct']], want), vals[q['correct']] == want, vals)
    ok(label + ': the choices are four different numbers in increasing order', len(set(vals)) == 4 and vals == sorted(vals), vals)


keyed_number('practice 1', G[0], G[0]['options'], lambda N, n, k: k / n * N, 3, G[0]['stem'])
keyed_number('exit 1', X[0], X[0]['opts'], lambda N, n, k: k / n * N, 3, X[0]['q'])
v = nums(G[0]['stem']); o = [val(x) for x in G[0]['options']]
ok('practice 1: choice A is the count in the sample and choice D is the estimate for the rest', o[0] == v[2] and o[3] == v[0] - v[2] / v[1] * v[0], o)
# practice 11: one choice inside the range of counts
N11, e11, m11 = nums(G[10]['stem'])
lo11, hi11 = pct(e11 - m11) * N11, pct(e11 + m11) * N11
inside = [lo11 <= val(x) <= hi11 for x in G[10]['options']]
ok('practice 11: the keyed choice is the only count inside the plausible range %s to %s' % (lo11, hi11), inside.count(True) == 1 and inside[G[10]['correct']], inside)
ok('practice 11: the solution prints both ends of the range of counts', lo11 in nums(G[10]['sol']) and hi11 in nums(G[10]['sol']))
ok('practice 11: the estimate itself is not a choice', pct(e11) * N11 not in [val(x) for x in G[10]['options']])


def range_check(label, est, m, texts):
    """Each 'between a and b' or 'from a to b' in the texts must be estimate - margin and estimate + margin."""
    found = 0
    for t in texts:
        for a, b in re.findall(r'(?:between|from) (\d[\d.,]*)%? (?:and|to) (\d[\d.,]*)', plain(t).replace('$', ''), flags=re.I):
            found += 1
            ok(label + ': the range %s to %s is the estimate %s minus and plus the margin %s' % (a, b, est, m), F(a) == est - m and F(b) == est + m)
    ok(label + ': a range is printed', found > 0)


n4, e4, m4 = nums(G[3]['stem']); range_check('practice 4', e4, m4, G[3]['options'] + [G[3]['sol']])
ok('practice 4: three choices print the range', sum('between' in x for x in G[3]['options']) == 3)
n3c, e3c, m3c = nums(C[2]['stem']); range_check('challenge 3', e3c, m3c, C[2]['options'] + [C[2]['sol']])
ok('challenge 3: the estimate is above one half and the low end of the range is below it', e3c > 50 > e3c - m3c)
e2x, m2x = nums(X[1]['q']); range_check('exit 2', e2x, m2x, X[1]['opts'] + [X[1]['exp']])
e_s4, m_s4 = nums(S[3]['prob']); range_check('step 4', e_s4, m_s4, [S[3]['sol']])
ok('step 4: the whole range is below one half, as the solution says', e_s4 + m_s4 < 50)
range_check('rule 4 example A', *nums(UNITS['rule 4 example A'])[:2], texts=[UNITS['rule 4 example A']])
range_check('rule 4 example B', *nums(UNITS['rule 4 example B'])[:2], texts=[UNITS['rule 4 example B']])
range_check('skill D7', *nums(FL['D7']['q']), texts=FL['D7']['opts'])
m2 = nums(UNITS['mistake 2']); ok('mistake 2: the range is the mean minus and plus the margin', m2[2:] == [m2[0] - m2[1], m2[0] + m2[1]] * 2, m2)
m6 = nums(UNITS['mistake 6']); ok('mistake 6: width, half the width and the middle of the range', m6[2:] == [m6[1], m6[0], m6[1] - m6[0], m6[1] - m6[0], 2, (m6[1] - m6[0]) / 2, (m6[0] + m6[1]) / 2], m6)
r4c = nums(UNITS['rule 4 example C']); ok('rule 4 example C: the middle and half the width', r4c[5] == (r4c[0] + r4c[1]) / 2 and r4c[9] == (r4c[1] - r4c[0]) / 2 and r4c[2:4] == r4c[:2] and r4c[6:8] == r4c[1::-1], r4c)
r3a = nums(UNITS['rule 3 example A']); ok('rule 3 example A: count in the sample over the sample size, times the population', r3a[5] == r3a[2] / r3a[1] and r3a[8] == r3a[2] / r3a[1] * r3a[0] == r3a[9], r3a)
r3b = nums(UNITS['rule 3 example B']); ok('rule 3 example B: the percent of the population', r3b[5] == pct(r3b[1]) * r3b[2], r3b)
r6a = nums(UNITS['rule 6 example A']); ok('rule 6 example A: the interval is the population size over the sample size', r6a[4] == r6a[0] / r6a[1] == r6a[5] == r6a[6], r6a)
s6 = nums(S[5]['prob']); ok('step 6: the interval', nums(S[5]['sol'])[5] == s6[0] / s6[1], nums(S[5]['sol']))
s3 = nums(S[2]['prob']); ok('step 3: the estimate', s3[2] / s3[1] * s3[0] in nums(S[2]['sol']) and ('about $%s$ jars' % int(s3[2] / s3[1] * s3[0])) in S[2]['sol'])
fig4 = B.SVG_FIGS['r4']
ok('rule 4 figure: its labels are the numbers of example A', [F(x) for x in re.findall(r'>(\d+)%</text>', fig4['svg'])] == [e - 0 for e in (nums(UNITS['rule 4 example A'])[4], nums(UNITS['rule 4 example A'])[0], nums(UNITS['rule 4 example A'])[7])], fig4['svg'][:200])
ok('rule 4 figure: the notes above the line show the margin of example A', re.findall(r'>([−+]) (\d+)%</text>', fig4['svg']) == [('−', str(nums(UNITS['rule 4 example A'])[1])), ('+', str(nums(UNITS['rule 4 example A'])[1]))])

# ---------------------------------------------------------------- layer 2: this checker's key for the word answers
KEY = {   # unit -> a phrase that only the keyed choice carries
    'step 1 quick check': 'statistic', 'step 2 quick check': 'all 11th graders at the school', 'step 5 quick check': 'no',
    'skill A1': 'sample', 'skill A2': 'parameter', 'skill A3': 'statistic', 'skill A4': 'in the field', 'skill A5': 'census',
    'skill B1': 'convenience', 'skill B2': 'of the company', 'skill B3': 'chose themselves', 'skill B4': 'of that club', 'skill B5': 'chosen at random',
    'skill D6': '900', 'skill D7': 'population mean is plausibly',
    'skill E1': 'observational', 'skill E2': 'experiment', 'skill E3': 'random assignment', 'skill E4': 'random sample', 'skill E5': 'association',
    'skill F2': 'stratified', 'skill F3': 'cluster', 'skill F4': 'systematic',
    'practice 2': 'who live in that dormitory', 'practice 4': 'It is plausible that the mean shell length of all', 'practice 5': 'association between gardening each week and less stress for adults in the city',
    'practice 7': 'chosen at random from the membership list', 'practice 8': 'for students at this middle school', 'practice 9': 'chosen at random',
    'challenge 1': 'runners like the volunteers', 'challenge 3': 'It is plausible that fewer than half of all the voters in the district',
    'challenge 5': 'Researcher 2 is smaller than the margin of error for Researcher 1',
    'exit 2': 'It is plausible that between', 'exit 3': 'assigned at random',
}
MC = {}
for i, s in enumerate(S, 1):
    if s['micro'].get('mc'): MC['step %d quick check' % i] = (s['micro']['opts'], s['micro']['correct'])
for k, it in FL.items():
    if it.get('mc'): MC['skill ' + k] = (it['opts'], it['correct'])
for i, q in enumerate(G, 1):
    if q['type'] == 'mc': MC['practice %d' % i] = (q['options'], q['correct'])
for i, q in enumerate(C, 1):
    if q['type'] == 'mc': MC['challenge %d' % i] = (q['options'], q['correct'])
for i, q in enumerate(X, 1): MC['exit %d' % i] = (q['opts'], q['correct'])
NUMERIC_MC = {'practice 1', 'practice 11', 'exit 1'}      # checked by computation in layer 1
ok('each word-answer question has a key phrase here', set(MC) - NUMERIC_MC == set(KEY), sorted(set(MC) - NUMERIC_MC ^ set(KEY)))
for uid, (opts, correct) in MC.items():
    ok(uid + ': the key points at one of its choices', isinstance(correct, int) and 0 <= correct < len(opts), correct)
    ok(uid + ': the choices are all different', len(set(opts)) == len(opts))
    if uid in KEY and isinstance(correct, int) and 0 <= correct < len(opts):
        has = [KEY[uid] in plain(o).replace('$', '') or (KEY[uid] == 'no' and o == 'no') for o in opts]
        if KEY[uid] in ('sample', 'experiment', 'statistic', 'parameter', 'no', 'census', 'cluster', 'stratified', 'systematic'):
            has = [plain(o).split()[0] == KEY[uid] or o == KEY[uid] for o in opts]
        if uid == 'practice 9': has = [h and val(o) > nums(G[8]['stem'])[0] for h, o in zip(has, opts)]     # random and larger than the first sample
        ok(uid + ': only the keyed choice carries "%s"' % KEY[uid], has.count(True) == 1 and has[correct], has)
for uid, n in (('practice', G), ('challenge', C)):
    for i, q in enumerate(n, 1):
        if q['type'] == 'mc':
            ok('%s %d has four choices' % (uid, i), len(q['options']) == 4)
            for letter in re.findall(r'[Cc]hoices? ([A-D])(?: and ([A-D]))?', q['sol'] + ' ' + q['trap']):
                for L in letter:
                    if L and 'ABCD'.index(L) == q['correct']:
                        ok('%s %d: the keyed choice %s is named in the solution and not as a mistake' % (uid, i, L), ('hoice ' + L) in q['sol'] and ('hoice ' + L) not in q['trap'] and ('and ' + L + ' ') not in q['trap'])
                    elif L:
                        ok('%s %d: choice %s, named as a mistake, is not the keyed choice' % (uid, i, L), True)
        else:
            ok('%s %d has a label for the answer box' % (uid, i), bool(q.get('label')))
ok('practice 9: the larger random sample is the keyed choice', val(G[8]['options'][G[8]['correct']]) == max(val(o) for o in G[8]['options']))
ok('practice 9: the solution names the two sample sizes', nums(G[8]['sol'])[-2:] == [nums(G[8]['stem'])[0], val(G[8]['options'][G[8]['correct']])], nums(G[8]['sol']))
c5 = nums(C[4]['stem']); ok('challenge 5: Researcher 2 has the larger sample', c5[0] == 1 and c5[2] == 2 and c5[3] > c5[1], c5)
d6 = nums(FL['D6']['q']); ok('skill D6: the keyed choice names the larger sample', val(FL['D6']['opts'][FL['D6']['correct']]) == max(d6))
p2 = nums(G[1]['stem']); ok('practice 2: the last choice repeats the sample size', val(G[1]['options'][3]) == p2[0])
p8 = nums(G[7]['stem']); ok('practice 8: 100 of the 480 students, and the last choice repeats the 100', p8[1] < p8[0] and p8[2] == p8[1] and val(G[7]['options'][3]) == p8[1], p8)
c1 = nums(C[0]['stem']); ok('challenge 1: the solution repeats the number of volunteers', nums(C[0]['sol'])[0] == c1[0])
s5 = nums(S[4]['prob']); ok('step 5: two equal groups make up the volunteers', s5[1] == s5[2] and s5[1] + s5[2] == s5[0], s5)
r5b = nums(UNITS['rule 5 example B']); ok('rule 5 example B: two equal groups make up the volunteers', r5b[1] + r5b[2] == r5b[0] and r5b[1] == r5b[2], r5b)
s2 = nums(S[1]['prob']); ok('step 2: the plans are numbered 1, 2, 3 and the answer is the random plan', s2[1:2] + s2[2:3] + s2[4:5] == [1, 2, 3] and 'Answer:</strong> Plan 2.' in S[1]['sol'] and 'Plan 2:</strong> ask $70$ students chosen at random' in S[1]['prob'], s2)
ok('step 2: the solution takes the plans in the order 1, 3, 2', re.findall(r'<strong>Plan (\d)\.</strong>', S[1]['sol']) == ['1', '3', '2'])
such = [F(x) for x in re.findall(r'such as \$(\d+)\\%\$', C[2]['sol'])]
ok('challenge 3: the value named as an example is in the range and below one half', len(such) == 1 and e3c - m3c <= such[0] < 50, such)
ok('challenge 5: the first and the last choice are mirror images', C[4]['options'][3] == C[4]['options'][0].replace('Researcher 2', 'Researcher X').replace('Researcher 1', 'Researcher 2').replace('Researcher X', 'Researcher 1') and C[4]['options'][0].count('Researcher 2') == 1)
s1m = nums(S[0]['micro']['q']); ok('step 1 quick check: the sample is smaller than the population', s1m[0] < s1m[1])

# ---------------------------------------------------------------- layer 3: each formula with an equals sign is true
n_formulas = 0
for uid, text in UNITS.items():
    for seg, sides in formulas(text):
        if 'unreadable' in sides: ok('%s: formula %s can be read' % (uid, seg), False); continue
        vals = [x for x in sides if x is not None]
        if len(vals) < 2:
            ok('%s: formula %s has no numbers on one side only when it names a letter' % (uid, seg), re.fullmatch(r'[a-z] =', seg.strip()) is not None, seg); continue
        n_formulas += 1
        ok('%s: %s' % (uid, seg), all(x == vals[0] for x in vals), [str(x) for x in vals])
ok('the sheet has formulas to check (%d)' % n_formulas, n_formulas >= 40, n_formulas)

# ---------------------------------------------------------------- layer 4: a number printed once in a unit must be listed here
FREE = {
    'intro': ['1', '2', '3', '4', '5', '6'],
    'rule 1 text': ['1'],
    'rule 2 example A': ['150'],
    'rule 2 example C': ['5000'],
    'rule 2 text': ['2'],
    'rule 3 example B': ['7/20', '35', '1960'],
    'rule 3 text': ['3'],
    'rule 4 example B': ['5', '70'],
    'rule 4 example C': ['23/10', '16'],
    'rule 4 text': ['4'],
    'rule 5 example A': ['400'],
    'rule 5 example B': ['200'],
    'rule 5 text': ['5'],
    'rule 6 text': ['6'],
    'mistake 2': ['2', '30'],
    'mistake 5': ['300', '8000'],
    'mistake 6': ['2', '4', '48'],
    'step 1 quick check': ['12000'],
    'step 3': ['1', '2'],
    'step 3 quick check': ['200'],
    'step 4': ['1', '50'],
    'step 4 quick check': ['2', '14/5'],
    'step 6': ['1', '2'],
    'step 6 quick check': ['26'],
    'skill B3': ['2000'],
    'skill B5': ['100'],
    'skill C1': ['3/10', '30', '210'],
    'skill C2': ['500'],
    'skill C3': ['128'],
    'skill C4': ['23/50', '46', '4140'],
    'skill C5': ['7/25', '28'],
    'skill D1': ['49'],
    'skill D2': ['35'],
    'skill D3': ['177/10'],
    'skill D4': ['2', '4'],
    'skill D5': ['2', '43/5'],
    'skill E1': ['500'],
    'skill F1': ['35'],
    'skill F2': ['20'],
    'skill F3': ['50'],
    'skill F4': ['15'],
    'practice 1': ['340'],
    'practice 2': ['34/5'],
    'practice 3': ['166', '178'],
    'practice 4': ['55'],
    'practice 6': ['2', '35', '45'],
    'practice 9': ['100'],
    'practice 11': ['37/100', '9/20', '37', '45', '1120', '1472', '1600'],
    'challenge 3': ['1100'],
    'challenge 4': ['3/20', '7/40', '35/2', '1020', '1190'],
    'exit 1': ['375', '2520'],
    'tab 4 intro': ['1'],
}
ORD = re.compile(r'\b(\d+)th\b')


def singles(text):
    v = [str(x) for x in nums(ORD.sub(r'\1 ', text))]
    return sorted((x for x in set(v) if v.count(x) == 1), key=lambda x: float(F(x)))


if '--free' in sys.argv:
    for uid, text in UNITS.items():
        if singles(text): print('    %r: %r,' % (uid, singles(text)))
    sys.exit(0)
for uid, text in UNITS.items():
    ok('%s: numbers printed once are the listed ones' % uid, singles(text) == FREE.get(uid, []), (singles(text), FREE.get(uid, [])))

# ---------------------------------------------------------------- layer 5: structure
ok('six rules, the first five starred', len(RULE_NAMES) == 6 and B.RULES.count('<div class="ref-rule ess">') == 5 and rule_blocks[6].startswith('<div class="ref-rule">'))
ok('rule tags run Rule 1 to Rule 6', re.findall(r'</span>Rule (\d)</span>|<span class="rtag">Rule (\d)</span>', B.RULES) == [(str(i), '') for i in range(1, 6)] + [('', '6')], re.findall(r'Rule (\d)</span>', B.RULES))
ok('six common mistakes, numbered in order', re.findall(r'Common mistake (\d+)</span>', B.RULES) == [str(i) for i in range(1, 7)])
ok('one step for each rule, with the same name and star', [s['name'] for s in S] == ['Rule %d: %s' % (i, n) for i, n in enumerate(RULE_NAMES, 1)] and [s['ess'] for s in S] == [True] * 5 + [False])
ok('LAST_STARRED_STEP_INDEX is the last starred step', B.LAST_STARRED_STEP_INDEX == max(i for i, s in enumerate(S) if s['ess']) and not S[B.LAST_STARRED_STEP_INDEX + 1]['ess'])
ok('skill practice sections are lettered A to F', [s['sec'][:2] for s in B.FLUENCY] == [c + '.' for c in 'ABCDEF'])
ok('counts: 31 skill practice, 11 practice, 5 challenge, 3 exit', (len(FL), len(G), len(C), len(X)) == (31, 11, 5, 3), (len(FL), len(G), len(C), len(X)))
ok('the intro cards state the counts', 'Eleven SAT-style questions' in B.TAB4_INTRO and 'These five questions' in B.TAB5_INTRO and 'One includes a number line' in B.TAB4_INTRO and sum(1 for q in G if q.get('fig')) == 1)
ok('tab 3 toolbar names the sections of the starred rules', 'Sections A to E use the starred rules, and section F covers the unstarred one' in B.TAB3_TOOLBAR)
ok('the intro names what each rule covers', 'Rules 1 and 2 cover populations, samples and bias. Rules 3 and 4 cover estimates and margin of error. Rule 5 covers observational studies and experiments, and Rule 6 lists the names of the sampling methods' in B.RULES)
ok('difficulty labels are the standard ones and do not go down', all(q['diff'] in ('Easy', 'Medium', 'Medium-hard', 'Hard') for q in G + C) and [('Easy', 'Medium', 'Medium-hard', 'Hard').index(q['diff']) for q in G] == sorted(('Easy', 'Medium', 'Medium-hard', 'Hard').index(q['diff']) for q in G))
ok('only practice 10 uses the unstarred rule', [q['ess'] for q in G] == [True] * 9 + [False, True] and all(q['ess'] for q in C) and 'systematic' in G[9]['stem'])
ok('figures: the rule 4 figure is placed in rule 4, and practice 6 carries the other', re.findall(r'data-fig="(\w+)"', B.RULES) == ['r4'] and 'data-fig="r4"' in rule_blocks[4] and G[5].get('fig') == 'p6' and set(B.SVG_FIGS) == {'r4', 'p6'})
ticks6 = [F(x) for x in re.findall(r'<text x="[\d.]+" y="\d+" text-anchor="middle">(\d+)</text>', p6['svg'])]
ok('practice 6 figure: the scale covers the range', ticks6 == sorted(ticks6) and ticks6[0] < bar6[0] and bar6[1] < ticks6[-1] and (ticks6[0] + ticks6[-1]) / 2 == (bar6[0] + bar6[1]) / 2 == ticks6[1], ticks6)
for name, f in B.SVG_FIGS.items():
    xs = [float(x) for x in re.findall(r'(?:x1|x2|cx|x)="([\d.]+)"', f['svg'])]
    ok('figure %s stays inside its frame and has a description' % name, 0 < min(xs) and max(xs) < f['w'] and len(f['alt']) > 40, (min(xs), max(xs)))


def xpos(svg, cls):
    return [float(x) for x in re.findall(r'<circle class="%s" cx="([\d.]+)"' % cls, svg)]


def scale(f):
    """The pixel position of a value on a number line, from two labeled ticks."""
    t = [(float(x), float(v.rstrip('%'))) for x, v in re.findall(r'<text x="([\d.]+)" y="\d+" text-anchor="middle">([\d.]+%?)</text>', f['svg'])]
    (x0, v0), (x1, v1) = t[0], t[-1]
    return lambda v: x0 + (v - v0) / (v1 - v0) * (x1 - x0)


X6 = scale(p6); d6x = xpos(p6['svg'], 'pt')
ok('practice 6 figure: the two dots sit at the labeled ends of the range', len(d6x) == 2 and all(abs(d - X6(float(b))) < 0.6 for d, b in zip(d6x, bar6)), d6x)
ok('practice 6 figure: one tick for each whole number', len(re.findall(r'<line class="ax"', p6['svg'])) == 1 + int(ticks6[-1] - ticks6[0]) + 1)
X4 = scale(fig4); d4x = xpos(fig4['svg'], 'pt')
ok('rule 4 figure: dots at the low end, the estimate and the high end', len(d4x) == 3 and all(abs(d - X4(float(v))) < 0.6 for d, v in zip(sorted(d4x), [float(x) for x in re.findall(r'>(\d+)%</text>', fig4['svg'])])), d4x)
for name, f in B.SVG_FIGS.items():
    Xf = scale(f)
    labeled = [(float(x), float(v.rstrip('%'))) for x, v in re.findall(r'<text x="([\d.]+)" y="\d+" text-anchor="middle">([\d.]+%?)</text>', f['svg'])]
    ok('figure %s: each labeled tick sits at its value on the scale' % name, all(abs(x - Xf(v)) < 0.6 for x, v in labeled), labeled)
    tx = sorted(float(x) for x in re.findall(r'<line class="ax" x1="([\d.]+)" y1="\d+" x2="\1"', f['svg']))
    step = (labeled[-1][1] - labeled[0][1]) / (len(tx) - 1)
    ok('figure %s: the ticks are evenly spaced from the first label to the last' % name, all(abs(x - Xf(labeled[0][1] + i * step)) < 0.6 for i, x in enumerate(tx)), tx)
    notes = [float(x) for x in re.findall(r'<text class="sm" x="([\d.]+)" y="\d+" text-anchor="middle">[^e<][^<]*</text>', f['svg'])]
    dots = sorted(xpos(f['svg'], 'pt'))
    want = [(dots[0] + dots[1]) / 2, (dots[1] + dots[2]) / 2] if len(dots) == 3 else [dots[0], dots[1]]
    ok('figure %s: each note above the line is centered on what it labels' % name, len(notes) == 2 and all(abs(a - b) < 0.6 for a, b in zip(notes, want)), (notes, want))
for name, f in B.SVG_FIGS.items():
    bx = [float(x) for x in re.findall(r'<line class="dom" x1="([\d.]+)" y1="\d+" x2="([\d.]+)"', f['svg'])[0]]
    dots = sorted(xpos(f['svg'], 'pt'))
    ok('figure %s: the thick bar runs between the outer dots' % name, abs(bx[0] - dots[0]) < 0.6 and abs(bx[1] - dots[-1]) < 0.6, bx)
ok('alt text of the rule 4 figure carries its numbers', [int(x) for x in re.findall(r'\d+', fig4['alt'])] == [62, 4, 58, 66] and nums(UNITS['rule 4 example A'])[:2] == [62, 4])
ok('alt text of the practice 6 figure carries its numbers', [F(x) for x in re.findall(r'\d+(?:\.\d+)?', p6['alt'])] == [ticks6[0], ticks6[-1], bar6[0], bar6[1], bar6[0], bar6[1]])
all_text = ' '.join(UNITS.values())
ok('no em dash, no exclamation point', chr(8212) not in all_text and '!' not in plain(all_text))
BOOK = ['98', '8.5', '89.5', '106.5', '0.84', '0.95', '0.055', '0.895', '0.78', '1.645', '1.96', '2.575']
found = [b for b in BOOK if F(b) in nums(all_text)]
ok('none of the prep book numbers appear', not found and not re.search(r'sample of \$40\$|every \$5\$th', all_text), found)
ok('the z-value formula is left out', 'sqrt' not in all_text and 'z^' not in all_text and 'confidence' not in all_text.lower())
for q in G + C:
    if q['type'] == 'ne': ok('typed answer forms agree: ' + q['accept'][0], len({F(a) for a in q['accept']}) == 1)
for uid, text in UNITS.items():
    ok(uid + ': dollar signs pair up', text.count('$') % 2 == 0)
links = set(re.findall(r'href="([^"]+)"', B.RULES)) | {B.STAT1_URL, B.RATIO_URL, B.PCT_URL, B.DESMOS1_URL}
for url in sorted(links):
    ok('link stays in the library: ' + url.rsplit('/', 1)[-1], url.startswith(B.SITE))
    path = os.path.join(B.ROOT, url[len(B.SITE):])
    if os.path.exists(os.path.join(B.ROOT, 'test-prep', 'sat', 'SAT-Math-2-Quadratics.html')) and url != B.STAT1_URL:      # the real library, not a test copy
        ok('linked sheet exists: ' + url.rsplit('/', 1)[-1], os.path.exists(path))
    elif url == B.STAT1_URL and not os.path.exists(path):
        print('note: %s is not in the library yet (Statistics 1 is being built in parallel)' % url.rsplit('/', 1)[-1])
# the built page carries the same data
tmp = os.path.join(tempfile.mkdtemp(), 'sheet.html')
_stdout = sys.stdout; sys.stdout = open(os.devnull, 'w')
try: B.build(tmp)
finally: sys.stdout = _stdout
page = B.series_links.strip(open(tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
for name, data in (('STEPS', S), ('FLUENCY', B.FLUENCY), ('GAUNTLET', G), ('CHALLENGE', C), ('EXIT', X)):
    m = re.search(r'var ' + name + r' = (\[.*?\]);\n', page, flags=re.S)
    ok('the page carries the %s data' % name, m is not None and json.loads(m.group(1).replace('<\\/', '</')) == B._clean(B.nw_all(data)))
ok('the page carries the rules tab', B.nw(B.RULES).strip() in page)
ok('the page title and heading', '<title>SAT Math: Studies and Margin of Error</title>' in page and '<h1>SAT Math: Studies and Margin of Error</h1>' in page)
ok('the page counts its steps', 'Step 1 of %d' % len(S) in page and "(i === %d ? 'That was the last starred step." % B.LAST_STARRED_STEP_INDEX in page)
ok('links name sheets by topic, never by number', not re.search(r'SAT Math \d', page) and B.STAT1_NAME == 'Center, Spread and Data Displays')
ok('the last sheet of the series has no next-topic line', 'Ready for the next topic?' not in page)
ok('nothing of the linear sheet is left', 'Linear' not in re.sub(r'SAT-Math-1-Linear-Equations', '', page) and 'sat-linear' not in page and 'slope' not in page.lower(), re.findall(r'.{30}(?:Linear|slope).{30}', page)[:3])
ok('both figures are in the page data', all(json.dumps(f, ensure_ascii=False) in page for f in B.SVG_FIGS.values()))

# ---------------------------------------------------------------- layer 6: fingerprints
def fp(x):
    return hashlib.sha1(json.dumps(x, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:10]


PRINTS = dict(UNITS)
PRINTS['keys'] = {uid: c for uid, (o, c) in MC.items()}
PRINTS['accepts'] = [s['micro'].get('accept') for s in S] + [it.get('accept') for it in FL.values()] + [q.get('accept') for q in G + C]
PRINTS['figures'] = B.SVG_FIGS
PRINTS['chips'] = [(q['type'], q['diff'], q['ess'], q.get('fig'), q.get('label')) for q in G + C]
PRINTS['links'] = [B.STAT1_URL, B.STAT1_NAME, B.RATIO_URL, B.PCT_URL, B.DESMOS1_URL, B.OUT[len(B.ROOT):]]
EXPECTED = {
    'intro': '9fabe734c6',
    'rule 1 example A': 'eb0e3df8a7',
    'rule 1 example B': '41febd98fe',
    'rule 1 text': '461c8d9a10',
    'rule 2 example A': 'e923e52de5',
    'rule 2 example B': '044f023fed',
    'rule 2 example C': 'b8fba4df0a',
    'rule 2 text': 'b4bb5f9f76',
    'rule 3 example A': '4a079c386d',
    'rule 3 example B': 'c9d7a7bc4a',
    'rule 3 text': 'f83579c539',
    'rule 4 example A': 'ae6b6ae6c7',
    'rule 4 example B': '82b267e48f',
    'rule 4 example C': 'd5b222231f',
    'rule 4 text': 'a83cc56b3e',
    'rule 5 example A': 'f5b0ef3bb5',
    'rule 5 example B': 'ea5222f92e',
    'rule 5 text': 'ef533f8d05',
    'rule 6 example A': 'f36762a404',
    'rule 6 text': '7007dfdd8f',
    'mistake 1': '508c120a10',
    'mistake 2': '791666e6f8',
    'mistake 3': '337f4f80f1',
    'mistake 4': '72c8cfa21a',
    'mistake 5': '8ffdd91e9e',
    'mistake 6': 'db45fd3641',
    'step 1': '92b6714ce0',
    'step 1 quick check': '042717d4de',
    'step 2': '19de26e6a4',
    'step 2 quick check': 'cc2d8da367',
    'step 3': '09e7e307f9',
    'step 3 quick check': '8370f67e90',
    'step 4': 'f3940fe2ec',
    'step 4 quick check': '7d4f0e4ab8',
    'step 5': 'cff382467f',
    'step 5 quick check': '86e674c00c',
    'step 6': '6672b35e53',
    'step 6 quick check': '40e2ad1adb',
    'skill A1': '620ef3396b',
    'skill A2': '5bb3b39b95',
    'skill A3': '789b729a3b',
    'skill A4': '1c811a1e32',
    'skill A5': '0d1f94bfb7',
    'skill B1': 'd6062120f1',
    'skill B2': '4e3d42b433',
    'skill B3': '87b11e03ba',
    'skill B4': '8324c42a4f',
    'skill B5': 'ee929d0453',
    'skill C1': '426a297d21',
    'skill C2': 'cef0e7314d',
    'skill C3': 'bee0ee4dee',
    'skill C4': 'cfcb53b776',
    'skill C5': '11ffff3a8d',
    'skill D1': '7261a06391',
    'skill D2': '6aacb67df9',
    'skill D3': '36aeec3502',
    'skill D4': 'a05bed86e8',
    'skill D5': '3d31910495',
    'skill D6': 'b113a986e2',
    'skill D7': '48a1d971cc',
    'skill E1': 'baba7e63f0',
    'skill E2': '5e4d12d84c',
    'skill E3': 'd8b4f70d8f',
    'skill E4': 'e17a2911f6',
    'skill E5': '75864ae4a1',
    'skill F1': '9759d39900',
    'skill F2': '030886266b',
    'skill F3': 'dfbc86de99',
    'skill F4': '1214327910',
    'practice 1': '229632b358',
    'practice 2': '08f7ee34fe',
    'practice 3': 'd5685f69ad',
    'practice 4': 'a5e98749c4',
    'practice 5': '1464bb072a',
    'practice 6': 'ac81fc2a56',
    'practice 7': 'c632ea11f0',
    'practice 8': 'bdca83dae8',
    'practice 9': 'ec6016f9cf',
    'practice 10': '0616ff9920',
    'practice 11': '3b53e4cef9',
    'challenge 1': '3dc1fdfe8c',
    'challenge 2': '4cf69963d5',
    'challenge 3': 'bda57dcb72',
    'challenge 4': '8a6e6f3462',
    'challenge 5': 'e862bcc9c2',
    'exit 1': 'abae4366a8',
    'exit 2': 'd23ae4697e',
    'exit 3': 'b3e3e58285',
    'tab 2 intro': '9d5c60aded',
    'tab 3 toolbar': 'b3d4dd4e6e',
    'tab 4 intro': 'bdc32c1dba',
    'tab 5 intro': '0e2883ea70',
    'takeaway prompt': '7c3141a361',
    'keys': '31e187f0f2',
    'accepts': '540a1683dd',
    'figures': '1eda9bf538',
    'chips': 'cf34ba57e4',
    'links': '3f590726dc',
}
if '--fingerprints' in sys.argv:
    for k, v in PRINTS.items(): print('    %r: %r,' % (k, fp(v)))
    sys.exit(0)
if not os.environ.get('VERIFY_NO_FINGERPRINTS'):
    ok('fingerprint table lists each unit', set(EXPECTED) == set(PRINTS), sorted(set(EXPECTED) ^ set(PRINTS))[:6])
    for k, v in PRINTS.items():
        if k in EXPECTED: ok('fingerprint: ' + k, fp(v) == EXPECTED[k], 'changed since the last review; read it again, then update the table with --fingerprints')

print('%d checks, %d failed' % (n_checks, len(fails)))
sys.exit(1 if fails else 0)
