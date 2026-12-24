#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Area and Volume (needs sympy).
Run: python3 verify_area_volume.py   -> prints the number of checks; exits non-zero on any failure.

Four layers, so that a number cannot change in build_area_volume.py without this script noticing:

1. ANSWERS. Every answer is recomputed here from the question, typed again as numbers, and compared with
   what the builder stores: the accepted typed forms, the index of the correct choice and the choice
   strings. Each multiple-choice item is checked to have one correct choice and three that are not.
2. ARITHMETIC. Every equality printed in a rule, a solution, an explanation or a common mistake is read
   from the page text, turned into sympy and tested. An equality with letters is tested with the values
   its question leads to (the CTX table). A formula that stays general (stated for any solid, or the
   equation of a graph) has to be on the KNOWN list, word for word, beside the piece of text it is in.
   If you add or change one, read it, then print a new list with `python3 verify_area_volume.py --known`
   and paste it over KNOWN. This layer also checks the order of the step labels, every point that is
   printed (POINTS) and the sentences that state the givens (SAYS).
3. NUMBERS. Every number printed in a piece of text has to belong to its question: a given, or a value
   this script computes from the givens. Each given has to appear in the question.
4. FINGERPRINTS. A short fingerprint of every piece of text and every figure, taken when it was last read
   and checked. If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_area_volume.py --fingerprints` and paste it over FINGERPRINTS below.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 to 3.)
   VERIFY_LIST=1 lists every failure instead of stopping at the first one."""
import hashlib, os, re, sys
from fractions import Fraction as F
from sympy import symbols, Rational as R, sqrt, pi, simplify, nsimplify, solve, Symbol, Integer, cbrt
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_area_volume as B

n_checks = 0
FAILS = []
def ok(cond, what):
    global n_checks
    n_checks += 1
    if os.environ.get('VERIFY_LIST') and not cond:        # list every failure and keep going (for the person editing the sheet)
        FAILS.append(what); print('FAILED: ' + what); return
    assert bool(cond), 'FAILED: ' + what

def same(e1, e2):
    return simplify(e1 - e2) == 0

def val(s):
    """A typed answer as an exact fraction: '4/3', '-.5', '13.5'."""
    s = s.strip(); neg = s.startswith('-'); s = s.lstrip('-')
    v = F(s.split('/')[0]) / F(s.split('/')[1]) if '/' in s else F('0' + s if s.startswith('.') else s)
    return -v if neg else v

def typed(item, true, what):
    """The accept list is exactly: the true value first, then its exact decimal form if it has one."""
    true = F(str(true)) if not isinstance(true, F) else true
    acc = item['accept']
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    ok(all(val(s) == true for s in acc) and len(set(acc)) == len(acc) and len(acc) <= 2, what + ': accepted forms ' + ', '.join(acc))

# ---------------------------------------------------------------- reading TeX
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
LETTERS = 'x y k r h s b a d V B H R w n'.split()
SYM = {c: Symbol(c, positive=True) for c in LETTERS}
SYM['x'] = Symbol('x', real=True); SYM['y'] = Symbol('y', real=True); SYM['ell'] = Symbol('ell', positive=True)
class Unreadable(Exception): pass

def tex(s):
    """A piece of TeX arithmetic as a sympy value. Raises Unreadable for anything it does not know."""
    t = s.strip().strip('$').replace('{,}', '').replace('\\left', '').replace('\\right', '').replace('\\%', '/100')
    for _ in range(6):
        t2 = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
        t2 = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', t2)
        t2 = re.sub(r'\^\{([^{}]*)\}', r'^(\1)', t2)
        if t2 == t: break
        t = t2
    t = re.sub(r'\\div\s*([^\s+\-=]+)', r'/(\1)', t)                 # 128\pi \div 16\pi divides by all of 16 pi
    t = t.replace('\\cdot', '*').replace('\\times', '*').replace('\\div', '/').replace('\\pi', ' pi ').replace('\\ell', ' ell ').replace('\\,', ' ')
    if '\\' in t or '{' in t or '}' in t or not t.strip(): raise Unreadable(s)
    t = re.sub(r'\bpi\b', 'π', t); t = re.sub(r'\bell\b', 'λ', t); t = t.replace('sqrt', '√')
    t = re.sub(r'(?<=[A-Za-zπλ])(?=[A-Za-zπλ√])', ' ', t)             # wh is w times h
    t = t.replace('π', 'pi').replace('λ', 'ell').replace('√', 'sqrt')
    try:
        return parse_expr(t, local_dict=dict(SYM, pi=pi, sqrt=sqrt), transformations=TR)
    except Exception:
        raise Unreadable(s)

MATH_RE = re.compile(r'\$((?:\\.|[^$\\])+?)\$')
def chains(text):
    """Each inline formula with an equals sign, as a list of its sides (TeX strings)."""
    return [m.group(1).split('=') for m in MATH_RE.finditer(text) if '=' in m.group(1)]

# ---------------------------------------------------------------- the page text, cut into units
UNITS = {}
def unit(uid, text):
    assert uid not in UNITS, uid
    UNITS[uid] = text

_rules = B.RULES
unit('intro', re.search(r'<p class="ref-intro">(.*?)</p>', _rules, re.S).group(1))
_starts = [mt.start() for mt in re.finditer(r'<div class="ref-rule(?: ess)?">', _rules)] + [_rules.index('<hr class="ref-divider">')]
_cards = [_rules[_starts[i]:_starts[i + 1]] for i in range(len(_starts) - 1)]
ok(len(_cards) == 7, 'rules tab: seven rule cards')
ok([('ess' in c[:30]) for c in _cards] == [True] * 5 + [False] * 2, 'rules tab: Rules 1 to 5 are starred, 6 and 7 are not')
for i, card in enumerate(_cards, 1):
    tag = re.search(r'<span class="rtag">(.*?)</span><span class="rname">(.*?)</span>', card)
    ok(tag.group(1).endswith('Rule %d' % i), 'rule card %d is numbered %d' % (i, i))
    unit('R%d.name' % i, tag.group(2))
    unit('R%d.lead' % i, re.search(r'<p class="ref-lead">(.*?)</p>', card, re.S).group(1))
    for j, row in enumerate(re.findall(r'<div class="frow"><div class="flabel">(.*?)</div><div class="fmath">(.*?)</div></div>', card, re.S), 1):
        unit('R%d.row%d' % (i, j), row[0] + ' | ' + row[1])
    for j, tb in enumerate(re.findall(r'<table class="cases">(.*?)</table>', card, re.S), 1):
        unit('R%d.table%d' % (i, j), tb)
    for letter, text in re.findall(r'<div class="ref-ex"><span class="exlab">Example (\w)</span>(.*?)</div>\n', card, re.S):
        unit('R%d.%s' % (i, letter), text)
    unit('R%d.note' % i, re.search(r'<div class="ref-note">(.*?)</div>\n</div>\s*$', card, re.S).group(1))
_cases = re.findall(r'<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _rules, re.S)
ok([int(c_[0]) for c_ in _cases] == list(range(1, 9)), 'rules tab: common mistakes 1 to 8')
for num, name, text in _cases:
    unit('M%s' % num, name + ' | ' + text)

S, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT
for i, s in enumerate(S, 1):
    for key in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        unit('S%d.%s' % (i, key), s[key])
    unit('S%d.micro.q' % i, s['micro']['q']); unit('S%d.micro.exp' % i, s['micro']['exp'])
SEC = {}
for sec in B.FLUENCY:
    L = sec['sec'][0]
    SEC[L] = sec['items']
    unit('K%s.sec' % L, sec['sec'])
    for j, it in enumerate(sec['items'], 1):
        unit('K%s%d.q' % (L, j), it['q']); unit('K%s%d.exp' % (L, j), it['exp'])
def _question(uid, it):
    unit(uid + '.stem', it['stem']); unit(uid + '.sol', it['sol']); unit(uid + '.trap', it['trap'])
    if 'label' in it: unit(uid + '.label', it['label'])
    for o, opt in enumerate(it.get('options', [])):
        unit('%s.opt%d' % (uid, o), opt)
for i, it in enumerate(G, 1):
    _question('P%d' % i, it)
for i, it in enumerate(Cq, 1):
    _question('H%d' % i, it)
    if 'extras' in it:
        unit('H%d.xintro' % i, it['extrasIntro'])
        for j, e in enumerate(it['extras'], 1):
            unit('H%d.x%d.q' % (i, j), e['q']); unit('H%d.x%d.exp' % (i, j), e['exp'])
for i, it in enumerate(X, 1):
    unit('E%d.q' % i, it['q']); unit('E%d.exp' % i, it['exp'])
    for o, opt in enumerate(it['opts']):
        unit('E%d.opt%d' % (i, o), opt)
for name in ('TAB2_INTRO', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    unit('page.' + name, getattr(B, name))

ok(len(S) == 7 and [s['ess'] for s in S] == [True] * 5 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 4, 'steps: seven, the first five starred')
ok([s['name'].split(': ', 1)[1] for s in S] == [UNITS['R%d.name' % i] for i in range(1, 8)], 'each step is named after its rule')
ok([len(SEC[L]) for L in 'ABCDEFG'] == [6, 5, 6, 5, 6, 4, 3], 'skill practice: 35 items in sections A to G')
ok(len(G) == 12 and len(Cq) == 6 and len(X) == 3, 'twelve practice questions, six challenge questions, three exit questions')
ok([q['type'] for q in G] == ['mc', 'ne'] * 6, 'practice: the two formats alternate')

# ---------------------------------------------------------------- layer 3 helpers: the numbers a piece of text prints
def tokens(text):
    t = re.sub(r'<a [^>]*>.*?</a>', ' ', text)
    t = re.sub(r'<strong>Step \d+: ', ' ', t)                        # the labels Step 1, Step 2 of a worked solution
    t = re.sub(r'<[^>]+>|&nbsp;|&#\d+;', ' ', t).replace('{,}', '')
    return [F(m) for m in re.findall(r'\d+\.\d+|\d+', t)]

def fr(v):
    if isinstance(v, F): return v
    if isinstance(v, int): return F(v)
    if isinstance(v, float): return F(str(v))
    v = nsimplify(v)
    assert v.is_Rational, v
    return F(int(v.p), int(v.q))

AUDITED = set()
def numbers(prefix, given, derived=(), free=()):
    """Every number printed in the units that start with `prefix` is a given or a derived value; every given is printed in the question."""
    uids = [u for u in UNITS if u == prefix or u.startswith(prefix + '.')]
    assert uids, prefix
    allowed = set(fr(v) for v in list(given) + list(derived) + list(free))
    for u in uids:
        assert u not in AUDITED, u
        AUDITED.add(u)
        for t in tokens(UNITS[u]):
            ok(t in allowed, '%s prints %s, which is not a given or a computed value of its question' % (u, t))
    qtext = ' '.join(UNITS[u] for u in uids if u.endswith(('.q', '.stem', '.prob')) or u == prefix)
    qtok = set(tokens(qtext))
    for g in given:
        ok(fr(g) in qtok, '%s: the question states %s' % (prefix, g))

# ---------------------------------------------------------------- layer 2: arithmetic
TESTED = set()    # formulas that layer 2 tested with numbers or as identities
CTX = {}          # unit prefix -> list of {letter: value} cases; an equality with letters must hold in at least one case
GENERAL_COUNT = [0]
def arithmetic():
    for uid, text in UNITS.items():
        cases = None
        for pre, cs in CTX.items():
            if uid == pre or uid.startswith(pre + '.'): cases = cs
        for sides in chains(text):
            try:
                vals_ = [tex(s_) for s_ in sides]
            except Unreadable:
                GENERAL_COUNT[0] += 1; continue
            if all(not v.free_symbols for v in vals_):
                for a_, b_ in zip(vals_, vals_[1:]):
                    ok(same(a_, b_), '%s: %s' % (uid, ' = '.join(sides)))
                TESTED.add((uid, '='.join(sides).strip())); continue
            if all(same(a_, b_) for a_, b_ in zip(vals_, vals_[1:])):
                ok(True, '%s: %s is an identity' % (uid, ' = '.join(sides))); TESTED.add((uid, '='.join(sides).strip())); continue
            if cases is None:
                GENERAL_COUNT[0] += 1; continue
            good = False
            for c_ in cases:
                sub = {SYM[k_]: v_ for k_, v_ in c_.items()}
                vs = [v.subs(sub) for v in vals_]
                if any(v.free_symbols for v in vs): continue
                if all(same(a_, b_) for a_, b_ in zip(vs, vs[1:])): good = True
            if any(not any(v.subs({SYM[k_]: v_ for k_, v_ in c_.items()}).free_symbols for v in vals_) for c_ in cases):
                ok(good, '%s: %s holds for the values of its question' % (uid, ' = '.join(sides))); TESTED.add((uid, '='.join(sides).strip()))
            else:
                GENERAL_COUNT[0] += 1

# =====================================================================================================
# RULES TAB
# =====================================================================================================
half = R(1, 2); third = R(1, 3)
def tri(b_, h_): return half * b_ * h_
def prism(B_, h_): return B_ * h_
def pointed(B_, h_): return third * B_ * h_

numbers('intro', [], free=[1, 2, 3, 4, 5, 6, 7])                       # the rule numbers
numbers('R1.name', []); numbers('R1.lead', [])
for j in range(1, 8): numbers('R1.row%d' % j, [], free={1: [0], 2: [0], 3: [2], 7: [1, 2]}.get(j, []))     # -b/(2a); one half b h
# Example A: y = -x^2 + 25
a_ = 25; root = sqrt(a_)
numbers('R1.A', [25], [root, 0, 2 * root, tri(2 * root, a_)], free=[2, 1])
ok(root == 5 and tri(2 * root, a_) == 125, 'Rule 1 A: base 10, height 25, area 125')
# Example B: y = -x^2 + 8x + 3
b_, c_ = 8, 3
xq = [v for v in solve(-SYM['x']**2 + b_ * SYM['x'] + c_ - c_, SYM['x']) if v != 0][0]
numbers('R1.B', [8, 3], [0, R(b_, 2), xq, xq * c_], free=[2])
ok(xq == 8 and xq * c_ == 24, 'Rule 1 B: Q is (8, 3) and the area is 24')
CTX['R1.B'] = [{'x': 4}]
# Example C: y = 2x and y = x^2 - 4x
m_, p_ = 2, 4
xs = solve(SYM['x']**2 - p_ * SYM['x'] - m_ * SYM['x'], SYM['x']); xp = max(xs)
numbers('R1.C', [2, 4], [0, m_ + p_, xp, m_ * xp, tri(xp, m_ * xp)], free=[1])
ok(sorted(xs) == [0, 6] and tri(xp, m_ * xp) == 36, 'Rule 1 C: P is (6, 12) and the area is 36')
CTX['R1.C'] = [{'x': 0}, {'x': 6}]
numbers('R1.note', [])

numbers('R2.name', []); numbers('R2.lead', []); numbers('R2.row1', []); numbers('R2.table1', [], free=[1, 2, 3])
numbers('R2.A', [9, 4, 5], [9 * 4, prism(9 * 4, 5)]); ok(prism(9 * 4, 5) == 180, 'Rule 2 A')
numbers('R2.B', [3, 7], [3**2, 9 * 7], free=[2]); ok(same(prism(pi * 3**2, 7), 63 * pi), 'Rule 2 B')
numbers('R2.C', [6, 5, 11], [tri(6, 5), prism(tri(6, 5), 11)], free=[1, 2]); ok(prism(tri(6, 5), 11) == 165, 'Rule 2 C')
numbers('R2.D', [28, 2], [28 * 2]); ok(28 * 2 == 56, 'Rule 2 D')
numbers('R2.note', [])

numbers('R3.name', []); numbers('R3.lead', [])
for j in range(1, 6): numbers('R3.row%d' % j, [], free={1: [1, 3], 2: [1, 3, 2], 3: [1, 3], 4: [], 5: [2]}[j])
numbers('R3.A', [6, 5], [6**2, pointed(36, 5)], free=[1, 3]); ok(pointed(36, 5) == 60, 'Rule 3 A')
numbers('R3.B', [9, 4], [9**2, pointed(81, 4)], free=[1, 3]); ok(pointed(81, 4) == 108, 'Rule 3 B')
h_ = sqrt(17**2 - 8**2)
numbers('R3.C', [8, 17], [17**2 - 8**2, h_, 8**2, pointed(64, h_)], free=[1, 3, 2]); ok(h_ == 15 and pointed(64, h_) == 320, 'Rule 3 C')
CTX['R3.C'] = [{'h': 15}]
numbers('R3.note', [], free=[4, 3])
ok(r'V = \dfrac{4}{3}\pi r^3' in UNITS['R3.note'], 'Rule 3 note: the sphere formula')
ok(r'V = \dfrac{1}{3}Bh' in UNITS['R3.row1'] and r'V = \dfrac{1}{3}\pi r^2 h' in UNITS['R3.row2'] and r'V = \dfrac{1}{3}\ell wh' in UNITS['R3.row3'], 'Rule 3: the three formulas')
ok('$V = Bh$' in UNITS['R2.row1'], 'Rule 2: V = Bh')
for cells in ([r'$\ell w$', r'$\ell wh$'], [r'$s^2$', r'$s^3$'], [r'$\pi r^2$', r'$\pi r^2 h$'], [r'$\tfrac{1}{2}ba$', r'$\tfrac{1}{2}ba \cdot h$'], [r'$B$', r'$Bh$']):
    ok('<td>' + cells[0] + '</td><td>' + cells[1] + '</td>' in UNITS['R2.table1'], 'Rule 2 table: ' + cells[1])
    ok(same(tex(cells[1]), tex(cells[0]) * (SYM['s'] if cells[0] == '$s^2$' else SYM['h'])), 'Rule 2 table: %s is %s times the height' % (cells[1], cells[0]))   # the height of a cube is s

numbers('R4.name', []); numbers('R4.lead', [])
for j in range(1, 6): numbers('R4.row%d' % j, [], free={1: [], 2: [2], 3: [2, 3], 4: [], 5: []}[j])
ok(same(tex(r'\pi r^2(2r)'), tex(r'2\pi r^3')), 'Rule 4: pi r^2 (2r) is 2 pi r^3')
numbers('R4.A', [147, 7], [7**2, R(147, 49)]); ok(R(147, 49) == 3, 'Rule 4 A')
CTX['R4.A'] = [{'h': 3}]
r2 = R(50, 1) / (third * 6)
numbers('R4.B', [50, 6], [third * 6, r2, sqrt(r2)], free=[1, 3, 2]); ok(sqrt(r2) == 5, 'Rule 4 B')
CTX['R4.B'] = [{'r': 5}]
numbers('R4.C', [], free=[1, 3, 2])
numbers('R4.D', [4, 5, 2, 7], [4 * 5 * 2, 7 * 40]); ok(7 * 40 == 280, 'Rule 4 D')
numbers('R4.note', [])

numbers('R5.name', [], free=[2, 3]); numbers('R5.lead', [], free=[2, 3])
ok(all('<td>$%d$</td><td>$%d$</td>' % (2**e, 3**e) in UNITS['R5.table1'] for e in (1, 2, 3)) and '<th>If $k = 2$</th><th>If $k = 3$</th>' in UNITS['R5.table1'], 'Rule 5 table: k = 2 gives 2, 4, 8 and k = 3 gives 3, 9, 27')
numbers('R5.table1', [], free=[2, 3, 2**2, 2**3, 3**2, 3**3])
for j in range(1, 5): numbers('R5.row%d' % j, [], free=[2] if j in (1, 2) else [])
numbers('R5.A', [3, 14], [14 * 3**3]); ok(14 * 27 == 378, 'Rule 5 A')
numbers('R5.B', [16, 3], [3**2 * half, 16 * R(9, 2)], free=[1, 2, 9]); ok(16 * R(9, 2) == 72, 'Rule 5 B')
numbers('R5.C', [28, 48, 1.5], [28 * R(3, 2), 48 * R(9, 4)], free=[2]); ok(28 * R(3, 2) == 42 and 48 * R(9, 4) == 108, 'Rule 5 C')
numbers('R5.D', [64], [cbrt(64), cbrt(64)**2], free=[3, 2]); ok(cbrt(64) == 4, 'Rule 5 D')
numbers('R5.note', [], free=[2, 3])

numbers('R6.name', []); numbers('R6.lead', [])
for j in range(1, 5): numbers('R6.row%d' % j, [], free=[2, 6])
def box_sa(l, w, h): return 2 * (l * w + l * h + w * h)
numbers('R6.A', [2, 3, 6], [2 * 3, 2 * 6, 3 * 6, box_sa(2, 3, 6)]); ok(box_sa(2, 3, 6) == 72, 'Rule 6 A')
s_ = sqrt(R(294, 6))
numbers('R6.B', [294], [6, R(294, 6), s_, s_**3], free=[2, 3]); ok(s_ == 7 and s_**3 == 343, 'Rule 6 B')
CTX['R6.B'] = [{'s': 7}]
numbers('R6.C', [4, 9], [4**2, 2 * 16, 2 * 4 * 9, 2 * 16 + 2 * 4 * 9], free=[2]); ok(2 * 16 + 72 == 104, 'Rule 6 C')
vol = sqrt(6 * 10 * 15)
numbers('R6.D', [6, 10, 15], [6 * 10 * 15, vol], free=[2]); ok(vol == 30, 'Rule 6 D')
CTX['R6.D'] = [{'ell': 2, 'w': 3, 'h': 5}]
numbers('R6.note', [])

numbers('R7.name', []); numbers('R7.lead', [])
for j in range(1, 4): numbers('R7.row%d' % j, [], free=[2, 3])
def diag(l, w, h): return sqrt(l**2 + w**2 + h**2)
numbers('R7.A', [2, 6, 9], [4, 36, 81, 121, diag(2, 6, 9)]); ok(diag(2, 6, 9) == 11, 'Rule 7 A')
numbers('R7.B', [4], [16, 48, 3]); ok(same(diag(4, 4, 4), 4 * sqrt(3)), 'Rule 7 B')
numbers('R7.C', [6, 5], [2 * 6, 12**2 + 5**2, sqrt(169)], free=[2]); ok(sqrt((2 * 6)**2 + 5**2) == 13, 'Rule 7 C')
numbers('R7.note', [])

numbers('M1', [6, 10], [sqrt(10**2 - 6**2)], free=[2]); ok(sqrt(100 - 36) == 8, 'mistake 1')
numbers('M2', [3, 4], [3**2, pointed(9, 4), prism(9, 4)], free=[1]); ok(pointed(9, 4) == 12 and prism(9, 4) == 36, 'mistake 2')
numbers('M3', [10], [5, 5**2, 10**2]); ok('$25\\pi$, not $100\\pi$' in UNITS['M3'], 'mistake 3')
numbers('M4', [-2 * -1, 0, 7, 3, 4], [7 + 2])
numbers('M5', [11], [2, 22, 3, 11 * 2**3]); ok(11 * 8 == 88, 'mistake 5')
numbers('M6', [], free=[2**2, 2**3, 2]); ok('by $4$, not by $8$' in UNITS['M6'] and 'by $2$.' in UNITS['M6'], 'mistake 6')
numbers('M7', [2], [6, 2**2, 6 * 4, 2**3]); ok(6 * 4 == 24, 'mistake 7')
numbers('M8', [49], [2, sqrt(49)]); ok(sqrt(49) == 7, 'mistake 8')
CTX['M8'] = [{'r': 7}]

# =====================================================================================================
# STEPS
# =====================================================================================================
for i in range(1, 8):
    numbers('S%d.name' % i, [], free=[i, 2, 3] if i == 5 else [i])
    numbers('S%d.say' % i, [], free=[3] if i == 5 else [])
numbers('S1.rule', []); numbers('S2.rule', []); numbers('S3.rule', [], free=[1, 3, 2]); numbers('S4.rule', [])
numbers('S5.rule', [], free=[2, 3]); numbers('S6.rule', [], free=[2, 6]); numbers('S7.rule', [], free=[2, 3])

# Step 1: y = -x^2 + k, triangle area 216
k = SYM['k']
ks = solve(k * sqrt(k) - 216, k)
ok(ks == [36], 'step 1: k = 36')
for u in ('S1.prob', 'S1.sol', 'S1.trap'):
    numbers(u, [216] if u == 'S1.prob' else [], [216, 36, sqrt(36), -sqrt(36) * -1, 2 * sqrt(36), 0], free=[2, 1])
ok(tri(2 * sqrt(36), 36) == 216 and '<strong>Answer:</strong> $k = 36$.' in S[0]['sol'], 'step 1: the check and the answer line')
CTX['S1.sol'] = [{'k': 36}]
x = SYM['x']
xq = [v for v in solve(-x**2 + 10 * x + 4 - 4, x) if v != 0][0]
typed(S[0]['micro'], xq * 4, 'step 1 quick check')
numbers('S1.micro', [10, 4], [0, xq, xq * 4], free=[2]); CTX['S1.micro'] = [{'x': 0}, {'x': 10}]

# Step 2: triangular prism 8, 3, 10
lid = tri(8, 3)
for u in ('S2.prob', 'S2.sol', 'S2.trap'):
    numbers(u, [8, 3, 10] if u == 'S2.prob' else [], [8, 3, 10, lid, prism(lid, 10), 8 * 3 * 10], free=[1, 2])
ok(lid == 12 and prism(lid, 10) == 120 and '<strong>Answer:</strong> $120$ cubic feet.' in S[1]['sol'] and 2 * 120 == 240, 'step 2: 120 cubic feet')
typed(S[1]['micro'], 2**2 * 11, 'step 2 quick check'); numbers('S2.micro', [2, 11], [4, 44])

# Step 3: cone r 6, slant 10
h_ = sqrt(10**2 - 6**2); v3 = pointed(6**2, h_)
for u in ('S3.prob', 'S3.sol', 'S3.trap'):
    numbers(u, [6, 10] if u == 'S3.prob' else [], [6, 10, 100 - 36, h_, 36, v3, 36 * h_, pointed(36, 10)], free=[1, 3, 2])
ok(h_ == 8 and v3 == 96 and r'<strong>Answer:</strong> $96\pi$.' in S[2]['sol'], 'step 3: 96 pi')
ok(r'gives $120\pi$' in S[2]['trap'] and pointed(36, 10) == 120 and r'gives $288\pi$' in S[2]['trap'] and 36 * 8 == 288, 'step 3: the two mistakes named')
CTX['S3.sol'] = [{'h': 8, 'r': 6}]
typed(S[2]['micro'], pointed(5**2, 12), 'step 3 quick check'); numbers('S3.micro', [5, 12], [25, 100], free=[1, 3])

# Step 4: cylinder V = 250 pi, h = 2r
r = SYM['r']
rs = solve(2 * r**3 - 250, r)
ok(rs == [5], 'step 4: r = 5')
for u in ('S4.prob', 'S4.sol', 'S4.trap'):
    numbers(u, [250] if u == 'S4.prob' else [], [250, 2, 3, 125, 5, 10])
ok('<strong>Answer:</strong> $10$ centimeters.' in S[3]['sol'] and 'Its height is twice its radius' in S[3]['prob'] and same(pi * 5**2 * 10, 250 * pi), 'step 4: height 10')
ok(S[3]['trap'].startswith('Answering $5$.'), 'step 4: the radius is the named mistake')
CTX['S4.sol'] = [{'r': 5, 'h': 10, 'V': 250 * pi}]
typed(S[3]['micro'], R(252, 7 * 4), 'step 4 quick check'); numbers('S4.micro', [252, 7, 4], [28, 9])

# Step 5: cylinder A 22 pi; radius times 3, height times 1/2
mult = 3**2 * half
for u in ('S5.prob', 'S5.sol', 'S5.trap'):
    numbers(u, [22, 3] if u == 'S5.prob' else [], [22, 3, 1, 2, 9, 22 * mult, 22 * 3 * half, 11], free=[])
ok(22 * mult == 99 and r'<strong>Answer:</strong> $99\pi$.' in S[4]['sol'] and 'half its height' in S[4]['prob'], 'step 5: 99 pi')
ok(r'gives $33\pi$' in S[4]['trap'] and 22 * 3 * half == 33, 'step 5: the mistake gives 33 pi')
ok('$r = 1$ and $h = 22$' in S[4]['sol'] and '$r = 3$ and $h = 11$' in S[4]['sol'] and 1 * 22 == 22 and 9 * 11 == 99, 'step 5: the check with numbers')
typed(S[4]['micro'], 5**2, 'step 5 quick check'); numbers('S5.micro', [5], [25], free=[2]); CTX['S5.micro'] = [{'k': 5}]

# Step 6: faces 12, 15, 20
prod = 12 * 15 * 20; v6 = sqrt(prod)
l_, w_, hh = symbols('l_ w_ hh', positive=True)
edges = solve([l_ * w_ - 12, l_ * hh - 15, w_ * hh - 20], [l_, w_, hh], dict=True)[0]
for u in ('S6.prob', 'S6.sol', 'S6.trap'):
    numbers(u, [12, 15, 20] if u == 'S6.prob' else [], [12, 15, 20, prod, v6, 2] + sorted(edges.values()))
CTX['S6.sol'] = [{'ell': 3, 'w': 4, 'h': 5}]
ok(prod == 3600 and v6 == 60 and sorted(edges.values()) == [3, 4, 5] and '<strong>Answer:</strong> the volume is $60$.' in S[5]['sol'], 'step 6: volume 60')
s_ = sqrt(R(600, 6))
typed(S[5]['micro'], s_**3, 'step 6 quick check'); numbers('S6.micro', [600], [6, 2, 100, 10, 3, 1000]); CTX['S6.micro'] = [{'s': 10}]

# Step 7: cube volume 729
s_ = cbrt(729); d7 = diag(s_, s_, s_)
for u in ('S7.prob', 'S7.sol', 'S7.trap'):
    numbers(u, [729] if u == 'S7.prob' else [], [729, 3, s_, 81, 243, 2, round(float(d7), 1), round(float(s_ * sqrt(2)), 1)])
ok(s_ == 9 and same(d7, 9 * sqrt(3)) and round(float(d7), 1) == 15.6 and round(float(9 * sqrt(2)), 1) == 12.7, 'step 7: 9 root 3, about 15.6; 9 root 2 is about 12.7')
ok(r'<strong>Answer:</strong> $9\sqrt{3}$, which is about $15.6$.' in S[6]['sol'], 'step 7: the answer line')
CTX['S7.sol'] = [{'s': 9, 'd': 9 * sqrt(3)}]
typed(S[6]['micro'], diag(3, 4, 12), 'step 7 quick check'); numbers('S7.micro', [3, 4, 12], [9, 16, 144, 169, 13])

# =====================================================================================================
# SKILL PRACTICE
# =====================================================================================================
for L in 'ABCDEFG': numbers('K%s.sec' % L, [])
def K(code): return SEC[code[0]][int(code[1:]) - 1]
def kq(code, true, given, derived=(), free=()):
    typed(K(code), true, 'skill practice ' + code)
    ok(not K(code).get('mc'), 'skill practice %s is a typed item' % code)
    numbers('K' + code, given, list(derived) + [true], free)

kq('A1', 7 - (-2), [2, 0, 7])
kq('A2', tri(6 - (-4), 7), [4, 0, 6, 2, 7], [10], free=[1])
xi = solve(x**2 - 10 * x + 16, x)
kq('A3', max(xi) - min(xi), [2, 10, 16], [min(xi), max(xi)])
ok(sorted(xi) == [2, 8], 'A3: intercepts 2 and 8')
xi = solve(-x**2 + 4, x)
kq('A4', tri(max(xi) - min(xi), 4), [2, 4], [max(xi), 0], free=[1])
xp = [v for v in solve(x**2 - 3 * x, x) if v != 0][0]
kq('A5', tri(xp, 3 * xp), [3, 2], [xp, 3 * xp, 0], free=[1])
ok(K('A5')['accept'] == ['27/2', '13.5'], 'A5: both forms are accepted')
CTX['KA5'] = [{'x': 3}]
xq = [v for v in solve(-x**2 + 14 * x, x) if v != 0][0]
kq('A6', xq * 2, [2, 14], [0, xq]); CTX['KA6'] = [{'x': 0}, {'x': 14}]

kq('B1', 2 * 7 * 9, [2, 7, 9], [14])
kq('B2', prism(17, 6), [17, 6])
kq('B3', 5**2 * 3, [5, 3], [25])
kq('B4', prism(tri(4, 9), 5), [4, 9, 5], [tri(4, 9)], free=[1, 2])
kq('B5', 12**3, [12], [12**2])

kq('C1', pointed(30, 7), [30, 7], free=[1, 3])
kq('C2', pointed(3**2, 10), [3, 10], [9], free=[1])
kq('C3', pointed(4**2, 9), [4, 9], [16], free=[1, 3])
hc = sqrt(15**2 - 9**2)
kq('C4', pointed(9**2, hc), [9, 15], [15**2 - 9**2, hc, 81], free=[2, 1, 3]); ok(hc == 12, 'C4: height 12'); CTX['KC4'] = [{'h': 12}]
kq('C5', R(51, 3), [51], [3])
kq('C6', R(4, 3) * 3**3, [3], [4, 27])

kq('D1', R(128, 4**2), [128, 4], [16])
kq('D2', R(210, 5 * 6), [210, 5, 6], [30])
rc = sqrt(R(12) / (third * 4))
kq('D3', rc, [12, 4], [rc**2], free=[1, 3, 2]); CTX['KD3'] = [{'r': 3}]
kq('D4', cbrt(512), [512], free=[3]); ok(8 * 8 * 8 == 512, 'D4: 8 cubed'); CTX['KD4'] = [{'s': 8}]
kq('D5', R(27, 10) * 30, [30, 2.7])

kq('E1', 6**3, [6], free=[3]); CTX['KE1'] = [{'k': 6}]
kq('E2', 5**2, [5], free=[2])
kq('E3', 7, [7], free=[1, 3, 2])
kq('E4', 2**2 * 3, [], [2, 3])
ok('radius of a cylinder is doubled, and its height is tripled' in K('E4')['q'], 'E4: doubled and tripled')
kq('E5', cbrt(27)**2, [1, 27], [cbrt(27)])
kq('E6', 22 * 4, [22, 4])

kq('F1', 6 * 5**2, [5], [25, 6])
kq('F2', box_sa(1, 4, 5), [1, 4, 5], [2, 1 * 4, 1 * 5, 4 * 5])
kq('F3', 2 * 2**2 + 2 * 2 * 5, [2, 5], [8, 20])
s_ = sqrt(R(24, 6))
kq('F4', s_**3, [24], [6, 2, 4, s_, 3]); CTX['KF4'] = [{'s': 2}]

kq('G1', diag(1, 2, 2), [1, 2], [4, 9])
kq('G2', diag(4, 4, 7), [4, 7], [16, 49, 81])
kq('G3', sqrt((2 * 4)**2 + 6**2), [4, 6], [8, 2, 100])

# =====================================================================================================
# PRACTICE, CHALLENGE, EXIT
# =====================================================================================================
def choices(item, key='options'):
    out = []
    for s_ in item[key]:
        m = re.fullmatch(r'\$(.*)\$', s_)
        assert m, s_
        out.append(tex(m.group(1)))
    return out

def mcq(item, true, strings, what, key='options'):
    ok(item[key] == strings, what + ': choice strings match the builder')
    vals_ = choices(item, key)
    hits = [i for i, v in enumerate(vals_) if same(v, true)]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])
    ok(len(set(str(simplify(v)) for v in vals_)) == 4, what + ': four different choices')

def named(item, which, value, what, key='options'):
    """A choice that the explanation names as a particular mistake has that value."""
    ok(same(choices(item, key)['ABCD'.index(which)], value), what + ': choice ' + which + ' is ' + str(value))

# P1: box 11, 4, 3
mcq(G[0], 11 * 4 * 3, ['$18$', '$44$', '$132$', '$178$'], 'P1')
named(G[0], 'B', 11 * 4, 'P1'); named(G[0], 'A', 11 + 4 + 3, 'P1'); named(G[0], 'D', box_sa(11, 4, 3), 'P1')
numbers('P1', [11, 4, 3], [44, 132, 18, 178, 4 * 3, 11 * 3, 2])
ok('$2(44 + 33 + 12)$' in G[0]['trap'] and 2 * (44 + 33 + 12) == 178, 'P1: the surface area in the note')
# P2: cylinder r 5, h 6
typed(G[1], 5**2 * 6, 'P2'); numbers('P2', [5, 6], [25, 150, 2, 2 * 5 * 6]); CTX['P2'] = [{'r': 5, 'h': 6, 'k': 150}]
ok(r'gives $60\pi$' in G[1]['trap'], 'P2: the mistake gives 60 pi')
# P3: cone r 4, h 6
mcq(G[2], pointed(pi * 4**2, 6), [r'$24\pi$', r'$32\pi$', r'$48\pi$', r'$96\pi$'], 'P3')
named(G[2], 'D', pi * 16 * 6, 'P3'); named(G[2], 'A', pi * 4 * 6, 'P3')
numbers('P3', [4, 6], [16, 32, 96, 24, 48], free=[1, 3, 2]); CTX['P3'] = [{'r': 4, 'h': 6}]
# P4: y = x^2 - 6x + 5
f4 = x**2 - 6 * x + 5
xi = sorted(solve(f4, x)); xv = R(sum(xi), 2); yv = f4.subs(x, xv)
typed(G[3], tri(xi[1] - xi[0], -yv), 'P4')
ok(xi == [1, 5] and xv == 3 and yv == -4, 'P4: A (1, 0), B (5, 0), V (3, -4)')
numbers('P4', [2, 6, 5], [1, 0, xi[1] - xi[0], xv, -yv, 9, 18, 8], free=[])
ok('$(1, 0)$, $(5, 0)$ and $(3, -4)$' in G[3]['sol'] and 'area of $-8$' in G[3]['trap'], 'P4: the three points and the named mistake')
ok(G[3]['desmos'] == ['y=x^2-6x+5'], 'P4: the Desmos line')
CTX['P4'] = [{'x': 3, 'y': -4}]
# P5: cylinder V = 245 pi, h = 5
r2 = R(245, 5)
mcq(G[4], sqrt(r2), ['$7$', '$14$', '$24.5$', '$49$'], 'P5')
named(G[4], 'D', r2, 'P5'); named(G[4], 'B', 2 * sqrt(r2), 'P5'); named(G[4], 'C', r2 / 2, 'P5')
numbers('P5', [245, 5], [49, 7, 14, 24.5, 2])
CTX['P5'] = [{'r': 7, 'h': 5, 'V': 245 * pi}]
# P6: right triangle ends 6 and 8, V = 264
lid = tri(6, 8)
typed(G[5], R(264) / lid, 'P6'); numbers('P6', [6, 8, 264], [lid, 11, 48, R(264, 48)], free=[1, 2])
ok(lid == 24 and '$5.5$' in G[5]['trap'], 'P6: lid 24; the mistake gives 5.5')
CTX['P6'] = [{'h': 11, 'V': 264}]
# P7: radius times 4, height times 1/2
mcq(G[6], 4**2 * half, ['$2$', '$8$', '$16$', '$32$'], 'P7')
named(G[6], 'A', 4 * half, 'P7'); named(G[6], 'C', 4**2, 'P7'); named(G[6], 'D', 4**3 * half, 'P7')
numbers('P7', [4, 1, 2], [8, 16, 32])
ok('$r = 1$ and $h = 2$' in G[6]['sol'] and '$r = 4$ and $h = 1$' in G[6]['sol'] and 1 * 2 == 2 and 16 * 1 == 16, 'P7: the check with numbers')
# P8: y = x^2 and y = -x^2 + 18
xi = sorted(solve(x**2 - (-x**2 + 18), x)); yk = xi[1]**2
typed(G[7], (xi[1] - xi[0]) * yk, 'P8')
ok(xi == [-3, 3] and yk == 9, 'P8: crossings at (-3, 9) and (3, 9)')
numbers('P8', [2, 18], [3, 9, 6, 54, tri(6, 9)])
ok('gives $27$' in G[7]['trap'] and 3 * 9 == 27 and G[7]['desmos'] == ['y=x^2', 'y=-x^2+18'], 'P8: the named mistake; the Desmos lines')
CTX['P8'] = [{'x': 3, 'y': 9}, {'x': -3, 'y': 9}]
# P9: faces 12, 21, 28
prod = 12 * 21 * 28
edges = solve([l_ * w_ - 12, l_ * hh - 21, w_ * hh - 28], [l_, w_, hh], dict=True)[0]
mcq(G[8], sqrt(prod), ['$61$', '$84$', '$168$', '$7{,}056$'], 'P9')
named(G[8], 'D', prod, 'P9'); named(G[8], 'A', 12 + 21 + 28, 'P9')
numbers('P9', [12, 21, 28], [61, 84, 168, prod, 2] + sorted(edges.values()))
ok(sorted(edges.values()) == [3, 4, 7], 'P9: edges 3, 4 and 7'); CTX['P9'] = [{'ell': 3, 'w': 4, 'h': 7}]
# P10: cone diameter 14, slant 25
hc = sqrt(25**2 - 7**2)
typed(G[9], pointed(7**2, hc), 'P10')
numbers('P10', [14, 25], [7, 2, 576, hc, 49, 392, 1, 3, hc / 3])
ok(hc == 24 and 49 * 8 == 392, 'P10: height 24')
CTX['P10'] = [{'h': 24, 'r': 7, 'k': 392}]
# P11: cylinder h = 2r, surface area
sa = 2 * pi * r**2 + 2 * pi * r * (2 * r)
mcq(G[10], sa, [r'$4\pi r^2$', r'$6\pi r^2$', r'$2\pi r^3$', r'$6\pi r^3$'], 'P11')
named(G[10], 'A', 2 * pi * r * 2 * r, 'P11'); named(G[10], 'C', pi * r**2 * 2 * r, 'P11')
numbers('P11', [], [2, 4, 6, 3, 8, 16, 24])
# the check uses r = 2: at r = 1 the choices 6 pi r^2 and 6 pi r^3 give the same value, so 1 would not tell them apart
ok('with $r = 2$ and $h = 4$' in G[10]['sol'] and 2 * 2**2 == 8 and 2 * 2 * 4 == 16 and 8 + 16 == 24 and 6 * 2**2 == 24 and 6 * 2**3 != 24 and 4 * 2**2 != 24 and 2 * 2**3 != 24,
   'P11: the check with numbers, where only the correct choice gives 24 pi')
ok('its height is twice its radius' in G[10]['stem'], 'P11: h = 2r')
# P12: y = x(x - 6)/4 and y = x/2
xp = [v for v in solve(R(1, 4) * x * (x - 6) - half * x, x) if v != 0][0]; yp = half * xp
typed(G[11], tri(xp, yp), 'P12')
ok(xp == 8 and yp == 4, 'P12: P is (8, 4)')
numbers('P12', [1, 4, 6, 2], [xp, 0, tri(xp, yp), xp * yp])
ok('Answering $32$' in G[11]['trap'] and G[11]['desmos'] == ['y=x(x-6)/4', 'y=x/2'], 'P12: the named mistake; the Desmos lines')
CTX['P12'] = [{'x': 8, 'y': 4}]
ok([q['correct'] for q in G if q['type'] == 'mc'] == [2, 1, 0, 1, 1, 1], 'practice: the answer positions')

# H1: equal volumes, cylinder 3 times as tall
Rr = SYM['R']
sol_ = solve(third * pi * Rr**2 * SYM['h'] - pi * r**2 * 3 * SYM['h'], Rr)
ok(sol_ == [3 * r], 'H1: R = 3r')
ok(Cq[0]['options'] == [r'$1$ to $3$', r'$\sqrt{3}$ to $1$', r'$3$ to $1$', r'$9$ to $1$'] and Cq[0]['correct'] == 2, 'H1: the choices; 3 to 1 is marked')
numbers('H1.stem', [3]); numbers('H1.sol', [], [3, 1, 2, 9]); numbers('H1.trap', [], [2, 9, 3])
for o in range(4): numbers('H1.opt%d' % o, [], [1, 3, 9])
numbers('H1.xintro', [])
ok(same(third * pi * 9 * 1, 3 * pi) and same(pi * 1 * 3, 3 * pi), 'H1: the check with numbers')
e1, e2, e3 = Cq[0]['extras']
typed(e1, 3 * 5, 'H1 extra 1'); numbers('H1.x1', [5], [15, 1, 3, 2]); CTX['H1.x1'] = [{'H': 15}]
typed(e2, 84 - R(84, 3), 'H1 extra 2'); numbers('H1.x2', [84], [28, 56])
vc = pointed(6**2, 4)
typed(e3, vc / 2**2, 'H1 extra 3'); numbers('H1.x3', [2, 6, 4], [1, 3, 36, vc, 12]); ok(vc == 48, 'H1 extra 3: the cone holds 48 pi'); CTX['H1.x3'] = [{'h': 12}]
# H2: y = -x^2 + bx + 6, rectangle 54
typed(Cq[1], R(54, 6), 'H2')
numbers('H2', [2, 6, 54], [0, 9, 81])
ok(-81 + 81 + 6 == 6 and r'$x = \dfrac{b}{2}$' in Cq[1]['trap'], 'H2: the check; the vertex in the note')
CTX['H2'] = [{'b': 9, 'x': 0, 'y': 6}, {'b': 9, 'x': 9, 'y': 6}, {'b': 9, 'x': R(9, 2)}]
SYM['b'] = Symbol('b', positive=True)
# H3: radius up 50 percent, height down 50 percent
m3 = R(3, 2)**2 * half
ok(m3 == R(9, 8) and (m3 - 1) * 100 == R(25, 2), 'H3: the multiplier is 1.125, an increase of 12.5 percent')
ok(Cq[2]['options'] == [r'It decreases by $25\%$.', r'It stays the same.', r'It increases by $12.5\%$.', r'It increases by $25\%$.'] and Cq[2]['correct'] == 2, 'H3: the choices; 12.5 percent is marked')
numbers('H3', [50], [1.5, 0.5, 2, 2.25, 1.125, 12.5, 25, 3, 1, 8, 9])
ok(1 - R(3, 2) * half == R(1, 4), 'H3: choice A is 1.5 times 0.5')
ok('$r = 2$ and $h = 2$' in Cq[2]['sol'] and '$r = 3$ and $h = 1$' in Cq[2]['sol'] and 4 * 2 == 8 and 9 * 1 == 9, 'H3: the check with numbers')
# H4: tank 14 by 5, rise 1.5
typed(Cq[3], 14 * 5 * R(3, 2), 'H4'); numbers('H4', [14, 5, 1.5], [70, 105, 35])
# H5: square base, height twice the side, diagonal 7 root 6
xb = SYM['x']
ok(same(diag(xb, xb, 2 * xb)**2, 6 * xb**2), 'H5: d squared is 6 x squared')
typed(Cq[4], 7 * 7 * 14, 'H5')
numbers('H5', [7, 6], [2, 14, 49, 686, 343, 196, 294])
ok(49 + 49 + 196 == 294 and 294 == 49 * 6 and 7**3 == 343, 'H5: the check')
CTX['H5'] = [{'x': 7, 'd': 7 * sqrt(6)}]
# H6: cone height 9, volume 81 pi, cut 6 below the tip
kk = R(6, 9); small = 81 * kk**3
mcq(Cq[5], (81 - small) * pi, [r'$27\pi$', r'$45\pi$', r'$54\pi$', r'$57\pi$'], 'H6')
named(Cq[5], 'A', 81 * pi * third, 'H6'); named(Cq[5], 'B', (81 - 81 * kk**2) * pi, 'H6')
numbers('H6', [9, 81, 6], [2, 3, 8, 27, small, 81 - small, 19, 45, 54, 1, 4])
ok(small == 24 and 1 - kk**3 == R(19, 27) and kk**2 == R(4, 9), 'H6: 8/27 of the volume is the small cone')
CTX['H6'] = [{'k': R(2, 3)}]
ok([q['ess'] for q in Cq] == [True, True, True, True, False, True], 'challenge: the fifth question is the extra one')
ok([q['ess'] for q in G] == [True] * 8 + [False, True, False, True], 'practice: questions 9 and 11 use unstarred rules')

mcq(X[0], 26 * 5, ['$31$', '$65$', '$130$', '$260$'], 'E1', key='opts'); numbers('E1', [26, 5], [31, 65, 130, 260])
mcq(X[1], pointed(6**2, 13), ['$78$', '$156$', '$234$', '$468$'], 'E2', key='opts'); named(X[1], 'D', 36 * 13, 'E2', key='opts')
numbers('E2', [6, 13], [36, 78, 156, 234, 468, 1, 3])
mcq(X[2], 35 * 2**2 * pi, [r'$70\pi$', r'$105\pi$', r'$140\pi$', r'$280\pi$'], 'E3', key='opts'); named(X[2], 'D', 35 * 2**3 * pi, 'E3', key='opts')
numbers('E3', [35], [2, 4, 70, 105, 140, 280])

numbers('page.TAB2_INTRO', []); numbers('page.TAB3_TOOLBAR', [], free=[27, 2, 13.5]); numbers('page.TAB4_INTRO', [], free=[1, 39]); numbers('page.TAB5_INTRO', []); numbers('page.TAKEAWAY_PROMPT', [])
ok('Twelve SAT-style questions' in B.TAB4_INTRO and 'Three include a graph' in B.TAB4_INTRO and sum(1 for q in G if q.get('fig')) == 3, 'tab 4 intro: twelve questions, three with a graph')
ok('These six questions' in B.TAB5_INTRO and sum(1 for q in Cq if not q['ess']) == 1, 'tab 5 intro: six questions, one extra')
ok(set(UNITS) == AUDITED, 'every piece of text was audited: ' + ', '.join(sorted(set(UNITS) - AUDITED)[:8]))

arithmetic()

# ---------------------------------------------------------------- layer 2b: step labels, points, exact phrases, general formulas
for i, s in enumerate(S, 1):
    labs = [int(v) for v in re.findall(r'<strong>Step (\d+): ', s['sol'])]
    ok(labs == list(range(1, len(labs) + 1)) and len(labs) >= 2, 'step %d: the solution steps are numbered in order' % i)
for q in list(G) + list(Cq):
    ok('<strong>Step ' not in q['sol'], 'practice and challenge solutions use named steps, not numbered ones')
for phrase in ('Rule 1 covers areas', 'Rules 2 and 3 give one volume rule', 'Rule 4 works backward', 'Rule 5 shows what happens', 'Rules 6 and 7, on surface area and diagonals'):
    ok(UNITS['intro'].count(phrase) == 1, 'intro: ' + phrase)

PAIR_RE = re.compile(r'\((-?\d+), (-?\d+)\)')
POINTS = {
    'R1.A': [(-5, 0), (5, 0), (0, 25)], 'R1.B': [(0, 3), (8, 3), (8, 0)], 'R1.C': [(6, 12), (6, 0)], 'M4': [(-2, 0), (7, 0), (3, -4)],
    'S1.micro.exp': [(0, 4), (10, 4)], 'KA1.q': [(-2, 0), (7, 0)], 'KA2.q': [(-4, 0), (6, 0), (2, 7)], 'KA4.exp': [(0, 4)],
    'KA5.exp': [(3, 9), (3, 0)], 'KA6.exp': [(0, 2), (14, 2)], 'P4.sol': [(1, 0), (5, 0), (3, -4), (1, 0), (5, 0), (3, -4)],
    'P12.sol': [(8, 4), (8, 0)], 'H2.sol': [(0, 6), (9, 6)],
}
for uid, text in UNITS.items():
    got = [(int(a_), int(b_)) for a_, b_ in PAIR_RE.findall(text)]
    ok(got == POINTS.get(uid, []), '%s: the points it prints, in order' % uid)
# each listed point is on its graph (or is a foot on the x-axis under a point that is)
def on(fn, pts_): return all(fn(a_) == b_ or b_ == 0 for a_, b_ in pts_)
ok(on(lambda t: 25 - t * t, POINTS['R1.A']) and on(lambda t: -t * t + 8 * t + 3, POINTS['R1.B']) and on(lambda t: 2 * t, POINTS['R1.C']) and on(lambda t: t * t - 4 * t, POINTS['R1.C']), 'Rule 1: the points are on their graphs')
ok(on(lambda t: -t * t + 10 * t + 4, POINTS['S1.micro.exp']) and on(lambda t: 4 - t * t, POINTS['KA4.exp']) and on(lambda t: t * t, POINTS['KA5.exp']) and on(lambda t: 3 * t, POINTS['KA5.exp']) and on(lambda t: -t * t + 14 * t + 2, POINTS['KA6.exp']), 'steps and skill practice: the points are on their graphs')
ok(on(lambda t: t * t - 6 * t + 5, POINTS['P4.sol']) and on(lambda t: R(1, 4) * t * (t - 6), POINTS['P12.sol']) and on(lambda t: half * t, POINTS['P12.sol']) and on(lambda t: -t * t + 9 * t + 6, POINTS['H2.sol']), 'practice and challenge: the points are on their graphs')

SAYS = {
    'R1.A': ['a base of $5 - (-5) = 10$ and a height of $25$'], 'R1.B': ['$y = -x^2 + 8x + 3$', 'the axis of this one is $x = 4$', 'is $8$ wide and $3$ tall'],
    'R1.C': ['The line $y = 2x$ and the parabola $y = x^2 - 4x$', 'legs of $6$ and $12$'],
    'R2.A': ['A box is $9$ long, $4$ wide and $5$ tall'], 'R2.B': ['a radius of $3$ and a height of $7$'], 'R2.C': ['legs of $6$ and $5$, and the ends are $11$ apart'],
    'R3.A': ['a radius of $6$ and a height of $5$'], 'R3.B': ['sides of $9$ and a height of $4$'], 'R3.C': ['a radius of $8$ and a slant height of $17$'],
    'R4.A': ['a volume of $147\\pi$ and a radius of $7$'], 'R4.B': ['a volume of $50\\pi$ and a height of $6$'], 'R4.C': ['The cone is $3$ times as tall.'],
    'R4.D': ['$4$ cm by $5$ cm by $2$ cm', 'a density of $7$ grams'],
    'R5.lead': ['each area by $k^2$, and the volume by $k^3$'], 'R5.note': ['use $k$, $k^2$ or $k^3$'], 'S5.rule': ['lengths $k$, areas $k^2$, volumes $k^3$'],
    'R5.table1': ['<td class="fname">lengths, perimeter</td><td>$k$</td>', '<td class="fname">areas, surface area</td><td>$k^2$</td>', '<td class="fname">volume</td><td>$k^3$</td>'],
    'R6.A': ['A box is $2$ by $3$ by $6$', 'areas of $6$, $12$ and $18$'], 'R6.C': ['a radius of $4$ and a height of $9$'],
    'R7.A': ['A box is $2$ by $6$ by $9$'], 'R7.B': ['edges of $4$', 'which is $4\\sqrt{3}$'], 'R7.C': ['a radius of $6$ and a height of $5$'],
    'M1': ['a radius of $6$ and a slant height of $10$ has a height of $8$', 'Use $8$ in the volume formula, not $10$'],
    'M2': ['a radius of $3$ and a height of $4$'], 'M4': ['are $7 - (-2) = 9$ apart', 'is $4$ below the $x$-axis', 'a height of $4$, not $-4$'],
    'S5.sol': ['the radius is multiplied by $3$ and the height by $\\dfrac{1}{2}$'], 'S5.trap': ['Multiplying by $3 \\cdot \\dfrac{1}{2}$', 'multiplies the volume by $9$'],
    'S6.sol': ['edges of $3$, $4$ and $5$ give faces of $12$, $15$ and $20$'], 'S7.sol': ['the diagonal of one face, $9\\sqrt{2}$'], 'S7.trap': ['Stopping at $9\\sqrt{2}$'],
    'KA4.exp': ['so the base is $4$', 'so the height is $4$'], 'KC2.exp': ['an area of $9\\pi$'], 'KG1.q': ['A box is $1$ by $2$ by $2$'], 'KG1.exp': ['which is $3$'],
    'P1.sol': ['a box that is $11$ by $4$ by $3$'], 'P4.sol': ['The base is $5 - 1 = 4$', 'at $x = 3$', 'and the height is $4$'], 'P4.trap': ['Using $-4$ as the height', 'is $4$ units below'],
    'P7.sol': ['the radius is multiplied by $4$ and the height by $\\dfrac{1}{2}$', 'multiplied by $4^2 \\cdot \\dfrac{1}{2}$, which is $8$'], 'P7.trap': ['multiplies $4$ by $\\dfrac{1}{2}$ without squaring'],
    'P9.sol': ['edges of $3$, $4$ and $7$ give faces of $12$, $21$ and $28$'], 'P10.sol': ['one third of $24$ is $8$'], 'P12.sol': ['$x$ is not $0$'],
    'H1.sol': ['so the ratio is $3$ to $1$', 'with $r = 1$, $h = 1$ and $R = 3$'], 'H1.x1.exp': ['$3$ times as tall'],
    'H3.sol': ['has a volume of $8\\pi$', 'its volume is $9\\pi$', 'multiplied by $1.5^2 \\cdot 0.5$'], 'H5.sol': ['The inside diagonal is $7\\sqrt{6}$', 'so the diagonal is $7\\sqrt{6}$'],
    'H6.sol': ['$k = \\dfrac{6}{9}$, which is $\\dfrac{2}{3}$'], 'H6.trap': ['it removes $\\dfrac{4}{9}$ of the volume'],
}
for uid, phrases in SAYS.items():
    for ph in phrases:
        ok(UNITS[uid].count(ph) == 1, '%s says: %s' % (uid, ph))
ok(same(sqrt(48), 4 * sqrt(3)) and same(sqrt(9 * 9 * 2), 9 * sqrt(2)) and R(24, 3) == 8 and R(6, 9) == R(2, 3) and same(sqrt(1 + 4 + 4), 3), 'the values those phrases state')

# Every formula with a letter in it that layer 2 could not test with numbers is listed here, word for word, after being read.
def letter_formulas():
    out = []
    for uid, text in UNITS.items():
        for m in MATH_RE.finditer(text):
            f_ = m.group(1).strip()
            if not re.search(r'\d', f_) or not re.search(r'[A-Za-z]|\\ell', re.sub(r'\\(?!ell)[A-Za-z]+', '', f_)): continue
            if (uid, f_) in TESTED: continue
            out.append((uid, f_))
    return out
KNOWN = set()
# KNOWN-BEGIN
KNOWN = {
    ('E3.exp', 'V = \\pi r^2 h'),
    ('H1.sol', '3h'),
    ('H1.sol', 'R = 3'),
    ('H1.sol', 'R = 3r'),
    ('H1.sol', 'R^2 = 9r^2'),
    ('H1.sol', '\\dfrac{1}{3}\\pi R^2 h'),
    ('H1.sol', '\\dfrac{1}{3}\\pi R^2 h = 3\\pi r^2 h'),
    ('H1.sol', '\\pi r^2(3h)'),
    ('H1.sol', 'h = 1'),
    ('H1.sol', 'r = 1'),
    ('H1.trap', 'R^2 = 9r^2'),
    ('H1.x1.exp', '\\dfrac{1}{3}\\pi r^2 H = \\pi r^2(5)'),
    ('H2.sol', '(b, 6)'),
    ('H3.sol', 'V = \\pi r^2 h'),
    ('H3.sol', 'h = 1'),
    ('H3.sol', 'h = 2'),
    ('H3.sol', 'r = 2'),
    ('H3.sol', 'r = 3'),
    ('H5.sol', '2x'),
    ('H5.sol', '6x^2'),
    ('H6.sol', 'k^3'),
    ('H6.trap', 'k^2'),
    ('KA3.q', 'y = x^2 - 10x + 16'),
    ('KA4.q', 'y = -x^2 + 4'),
    ('KA5.q', 'y = 3x'),
    ('KA5.q', 'y = x^2'),
    ('KA6.q', 'y = -x^2 + 14x + 2'),
    ('KE2.exp', 'V = \\pi r^2 h'),
    ('KE3.exp', 'V = \\dfrac{1}{3}\\pi r^2 h'),
    ('KE5.q', '1 : n'),
    ('M5', 'k^3'),
    ('P11.opt0', '4\\pi r^2'),
    ('P11.opt1', '6\\pi r^2'),
    ('P11.opt2', '2\\pi r^3'),
    ('P11.opt3', '6\\pi r^3'),
    ('P11.sol', '2\\pi r^2'),
    ('P11.sol', '2\\pi rh = 2\\pi r(2r)'),
    ('P11.sol', '4\\pi r^2'),
    ('P11.sol', 'h = 2r'),
    ('P11.sol', 'h = 4'),
    ('P11.sol', 'r = 2'),
    ('P2.trap', '2\\pi r'),
    ('P2.trap', '\\pi r^2'),
    ('P5.trap', 'r^2'),
    ('P7.sol', 'V = \\pi r^2 h'),
    ('P7.sol', 'h = 1'),
    ('P7.sol', 'h = 2'),
    ('P7.sol', 'r = 1'),
    ('P7.sol', 'r = 4'),
    ('R1.A', 'y = -x^2 + 25'),
    ('R1.B', 'P(0, 3)'),
    ('R1.B', 'R(8, 0)'),
    ('R1.B', 'y = -x^2 + 8x + 3'),
    ('R1.C', 'P(6, 12)'),
    ('R1.C', 'Q(6, 0)'),
    ('R1.C', 'y = 2x'),
    ('R1.C', 'y = x^2 - 4x'),
    ('R1.row1', 'y = 0'),
    ('R1.row2', 'x = 0'),
    ('R1.row3', 'x = -\\dfrac{b}{2a}'),
    ('R1.row7', '\\tfrac{1}{2}bh'),
    ('R2.table1', '\\pi r^2'),
    ('R2.table1', '\\pi r^2 h'),
    ('R2.table1', '\\tfrac{1}{2}ba'),
    ('R2.table1', '\\tfrac{1}{2}ba \\cdot h'),
    ('R2.table1', 's^2'),
    ('R2.table1', 's^3'),
    ('R3.note', 'V = \\dfrac{4}{3}\\pi r^3'),
    ('R3.row1', 'V = \\dfrac{1}{3}Bh'),
    ('R3.row2', 'V = \\dfrac{1}{3}\\pi r^2 h'),
    ('R3.row3', 'V = \\dfrac{1}{3}\\ell wh'),
    ('R3.row5', 'r^2 + h^2 = s^2'),
    ('R4.C', 'H = 3h'),
    ('R4.C', '\\dfrac{1}{3}\\pi r^2 H = \\pi r^2 h'),
    ('R4.row2', 'r^2'),
    ('R4.row3', 'h = 2r'),
    ('R5.lead', 'k^2'),
    ('R5.lead', 'k^3'),
    ('R5.name', 'k^2'),
    ('R5.name', 'k^3'),
    ('R5.note', 'k^2'),
    ('R5.note', 'k^3'),
    ('R5.row1', 'V = \\pi r^2 h'),
    ('R5.row2', 'k^2'),
    ('R5.table1', 'k = 2'),
    ('R5.table1', 'k = 3'),
    ('R5.table1', 'k^2'),
    ('R5.table1', 'k^3'),
    ('R6.row1', '2(\\ell w + \\ell h + wh)'),
    ('R6.row2', '6s^2'),
    ('R6.row3', '2\\pi r'),
    ('R6.row3', '2\\pi r^2 + 2\\pi rh'),
    ('R7.row1', 'd = \\sqrt{\\ell^2 + w^2 + h^2}'),
    ('R7.row2', 'd = s\\sqrt{3}'),
    ('R7.row3', '\\sqrt{(2r)^2 + h^2}'),
    ('S1.micro.q', 'y = -x^2 + 10x + 4'),
    ('S1.prob', 'y = -x^2 + k'),
    ('S1.sol', '(0, k)'),
    ('S1.sol', '2\\sqrt{k}'),
    ('S1.sol', 'x^2 = k'),
    ('S1.sol', 'y = -x^2 + k'),
    ('S1.sol', 'y = 0'),
    ('S1.trap', '2\\sqrt{k}'),
    ('S3.rule', 'V = \\dfrac{1}{3}Bh'),
    ('S3.rule', 'r^2 + h^2 = s^2'),
    ('S4.sol', '2\\pi r^3'),
    ('S5.name', 'k^2'),
    ('S5.name', 'k^3'),
    ('S5.rule', 'k^2'),
    ('S5.rule', 'k^3'),
    ('S5.say', 'k^3'),
    ('S5.sol', 'V = \\pi r^2 h'),
    ('S5.sol', 'h = 11'),
    ('S5.sol', 'h = 22'),
    ('S5.sol', 'r = 1'),
    ('S5.sol', 'r = 3'),
    ('S6.rule', '2(\\ell w + \\ell h + wh)'),
    ('S6.rule', '6s^2'),
    ('S7.rule', 'd = \\sqrt{\\ell^2 + w^2 + h^2}'),
    ('S7.rule', 'd = s\\sqrt{3}'),
}
# KNOWN-END
if '--known' in sys.argv:
    print('KNOWN = {')
    for f_ in sorted(set(letter_formulas())): print('    %r,' % (f_,))
    print('}')
    sys.exit(0)
for f_ in letter_formulas():
    ok(f_ in KNOWN, 'a formula with a letter that was not tested and is not on the list of formulas that were read: %s, %s' % f_)

# =====================================================================================================
# FIGURES
# =====================================================================================================
def graph(name):
    m = re.search(r'^    %s: \{(.*?)\n(?=    \w+: \{|\Z)' % name, B.GRAPHS_JS + '\n', re.S | re.M)
    assert m, name
    return m.group(1)
def pts_of(body):
    seg = re.search(r'points: \[(.*?)\] \}', body, re.S).group(1)
    return {(m.group(3) or ''): (F(m.group(1)), F(m.group(2))) for m in re.finditer(r"\{ x: (-?[\d.]+), y: (-?[\d.]+)(?:, label: '([^']*)')?", seg)}
def figure(name, curves, points, poly, what):
    body = graph(name)
    for c_ in curves:
        ok('return ' + c_ + ';' in body, what + ': the curve ' + c_)
    ok(body.count('f: function') == len(curves), what + ': %d curve(s)' % len(curves))
    got = pts_of(body)
    ok(got == {k_: (F(a_), F(b_)) for k_, (a_, b_) in points.items()}, what + ': the labeled points')
    pm = re.search(r'poly: (\[\[.*?\]\])', body).group(1)
    ok(eval(pm) == [list(p_) for p_ in poly], what + ': the shaded region')
    seg_re = r'\{ x1: (-?[\d.]+), y1: (-?[\d.]+), x2: (-?[\d.]+), y2: (-?[\d.]+) \}'
    seg_txt = re.search(r'segs: \[(.*?)\],\n', body, re.S).group(1)
    ok(re.sub(seg_re, '', seg_txt).replace(',', '').strip() == '', what + ': each dashed side is written as x1, y1, x2, y2')
    for m in re.finditer(seg_re, body):
        ok([float(m.group(1)), float(m.group(2))] in [list(map(float, p_)) for p_ in poly] and [float(m.group(3)), float(m.group(4))] in [list(map(float, p_)) for p_ in poly], what + ': a dashed side joins two corners')
    for (a_, b_) in points.values():
        ok(any(abs(eval(c_.replace('x', '(%s)' % float(a_))) - float(b_)) < 1e-9 for c_ in curves) or float(b_) == 0, what + ': the point (%s, %s) is on a graph or on the x-axis' % (a_, b_))

figure('r1a', ['25 - x * x'], {'(−5, 0)': (-5, 0), '(5, 0)': (5, 0), '(0, 25)': (0, 25)}, [(-5, 0), (5, 0), (0, 25)], 'figure r1a')
figure('r1b', ['-x * x + 8 * x + 3'], {'P': (0, 3), 'Q': (8, 3), 'R': (8, 0)}, [(0, 0), (0, 3), (8, 3), (8, 0)], 'figure r1b')
figure('s1', ['9 - x * x'], {'P': (-3, 0), 'R': (3, 0), 'Q': (0, 9)}, [(-3, 0), (3, 0), (0, 9)], 'figure s1')
figure('p4', ['x * x - 6 * x + 5'], {'A': (1, 0), 'B': (5, 0), 'V': (3, -4)}, [(1, 0), (5, 0), (3, -4)], 'figure p4')
figure('p8', ['x * x', '18 - x * x'], {'K': (-3, 9), 'L': (3, 9), 'J': (-3, 0), 'M': (3, 0)}, [(-3, 0), (-3, 9), (3, 9), (3, 0)], 'figure p8')
figure('p12', ['0.25 * x * (x - 6)'], {'P': (8, 4), 'Q': (8, 0)}, [(0, 0), (8, 4), (8, 0)], 'figure p12')
ok('lines: [{ m: 0.5, b: 0 }]' in graph('p12'), 'figure p12: the line y = x/2')
ok("label: 'y = x²'" in graph('p8') and "label: 'y = −x² + 18'" in graph('p8'), 'figure p8: the two graph labels')
figure('c2', ['-x * x + 9 * x + 6'], {'P': (0, 6), 'Q': (9, 6), 'R': (9, 0)}, [(0, 0), (0, 6), (9, 6), (9, 0)], 'figure c2')
for name, nums_ in (('r1a', [25, 5, 0]), ('r1b', [8, 3, 0]), ('s1', []), ('p4', [6, 5]), ('p8', []), ('p12', []), ('c2', [])):
    alt = re.search(r"alt: '([^']*)'", graph(name)).group(1)
    ok(set(tokens(alt)) == set(F(v) for v in nums_), 'figure %s: the numbers in its description' % name)

def labels(name): return re.findall(r'<text[^>]*>([^<]*)</text>', B.SOLIDS[name]['svg'])
ok(sorted(B.SOLIDS) == ['c6', 'r2a', 'r2b', 'r2c', 'r3a', 'r3b', 'r7', 's2', 's3'] and B.N_FIGS == 16, 'nine solids and seven graphs')
ok(labels('r2a') == ['h', 'lid area B'] and labels('r2b') == ['h', 'lid area B'] and labels('r2c') == ['h', 'lid area B'], 'figures r2a to r2c: h and the lid')
ok(labels('r3a') == ['h', 'r', 's'] and labels('r3b') == ['h'] and labels('r7') == ['ℓ', 'w', 'h', 'd'], 'figures r3a, r3b and r7: the letters')
ok(labels('s2') == ['8', '3', '10'] and set(tokens(B.SOLIDS['s2']['alt'])) == {8, 3, 10}, 'figure s2: 8, 3 and 10')
ok(labels('s3') == ['h', '6', '10'] and set(tokens(B.SOLIDS['s3']['alt'])) == {6, 10}, 'figure s3: 6 and 10')
ok(labels('c6') == ['6', '3'] and set(tokens(B.SOLIDS['c6']['alt'])) == {9, 6, 3} and 6 + 3 == 9, 'figure c6: 6 and 3')
# the cut in figure c6 is drawn two thirds of the way down, and the triangle of figure s2 is drawn 8 to 3
ok('cx="90" cy="124" rx="42"' in B.SOLIDS['c6']['svg'] or 'M48,124 A42,10.7' in B.SOLIDS['c6']['svg'], 'figure c6: the cut ellipse')
ok(R(124 - 44, 164 - 44) == R(6, 9) and R(42, 63) == R(6, 9), 'figure c6: the cut is drawn to scale')
ok(R(110 - 20, 118 - 84) == R(90, 34) and abs(90 / 34 - 8 / 3) < 0.03, 'figure s2: the triangle is drawn close to 8 by 3')
FIG_USE = [s.get('fig') for s in S] + [q.get('fig') for q in G] + [q.get('fig') for q in Cq]
ok([f for f in FIG_USE if f] == ['s1', 's2', 's3', 'p4', 'p8', 'p12', 'c2', 'c6'], 'the figures used by steps and questions')
ok(re.findall(r'data-fig="(\w+)"', B.RULES) == ['r1a', 'r1b', 'r2a', 'r2b', 'r2c', 'r3a', 'r3b', 'r7'], 'the figures on the rules tab')
for q in list(S) + list(G) + list(Cq):
    if q.get('fig'): ok('shown above' in q.get('prob', q.get('stem', '')), 'a question with a figure says "shown above"')

# Desmos badges and links
ok(B.RULES.count('class="dz-badge" href=') == 2 and 'SAT-Desmos-1-Core-Moves.html#move-2' in B.RULES and 'SAT-Desmos-1-Core-Moves.html#move-3' in B.RULES, 'Rule 1 carries two Desmos badges')
ok(B.RULES.count('SAT-Math-4C-Similar-Figures.html') == 1 and B.RULES.count('SAT-Math-4-Triangles.html') == 1, 'links to Similar Figures and Triangles')
ok(B.A_STYLE + '>Similar Figures</a>' in B.RULES and B.A_STYLE + '>Triangles</a>' in B.RULES and not re.search(r'SAT Math \d', B.RULES), 'the links name the sheets by topic, never by number')
ok((B.NEXT_URL, B.NEXT_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-15-Probability-and-Two-Way-Tables.html', 'Probability and Two-Way Tables'), 'the next sheet in the work-through order')

# =====================================================================================================
# layer 4: fingerprints
# =====================================================================================================
def fingerprint(text): return hashlib.sha1(text.encode('utf-8')).hexdigest()[:8]
PRINTS = dict((u, fingerprint(t)) for u, t in UNITS.items())
for q, uid in [(s, 'S%d' % i) for i, s in enumerate(S, 1)]:
    PRINTS[uid + '.micro.accept'] = fingerprint(repr(q['micro']['accept']))
for L in 'ABCDEFG':
    for j, it in enumerate(SEC[L], 1): PRINTS['K%s%d.accept' % (L, j)] = fingerprint(repr(it['accept']))
for name in ('r1a', 'r1b', 's1', 'p4', 'p8', 'p12', 'c2'): PRINTS['fig.' + name] = fingerprint(graph(name))
for name, v in B.SOLIDS.items(): PRINTS['fig.' + name] = fingerprint(repr(sorted(v.items())))
PRINTS['badge'] = fingerprint(B.DZ_BADGE_CSS + B.DZ_LEGEND + repr(B.DESMOS_SHEETS))

FINGERPRINTS = {}
# FINGERPRINTS-BEGIN
FINGERPRINTS = {
    'intro': '765b895f',
    'R1.name': 'bb18e964',
    'R1.lead': 'b258fe91',
    'R1.row1': '0c2fb69c',
    'R1.row2': '534a7680',
    'R1.row3': 'be2b9f9e',
    'R1.row4': 'cbc0d4ac',
    'R1.row5': '1968d96e',
    'R1.row6': '18d0ce05',
    'R1.row7': 'eec24c6b',
    'R1.A': '4a9812de',
    'R1.B': 'ad69cbf0',
    'R1.C': '28abb575',
    'R1.note': '4f25f9ba',
    'R2.name': '04e45580',
    'R2.lead': 'c485ee82',
    'R2.row1': '11aaaa21',
    'R2.table1': '5848d8c5',
    'R2.A': 'c1d8aa75',
    'R2.B': 'b0e201bb',
    'R2.C': 'add285a6',
    'R2.D': '810df63f',
    'R2.note': '55684586',
    'R3.name': 'e4ea3daf',
    'R3.lead': '9546e0c0',
    'R3.row1': '5c02fc26',
    'R3.row2': '14e3814c',
    'R3.row3': 'c0a587ec',
    'R3.row4': 'd00e353d',
    'R3.row5': '4263bac6',
    'R3.A': '87f84a51',
    'R3.B': '29c00b84',
    'R3.C': '6a9dd744',
    'R3.note': '39c17045',
    'R4.name': '6afe72a8',
    'R4.lead': 'a4dc7a63',
    'R4.row1': 'df7e41a1',
    'R4.row2': 'b700bcf6',
    'R4.row3': '29b40a14',
    'R4.row4': '966e42a7',
    'R4.row5': 'ef00859a',
    'R4.A': '9ac86a12',
    'R4.B': '64aa5522',
    'R4.C': 'e543d845',
    'R4.D': '31ed1e9f',
    'R4.note': 'b8a8af6a',
    'R5.name': '40477f92',
    'R5.lead': 'd32dd038',
    'R5.row1': '373e6fbb',
    'R5.row2': '2da3a194',
    'R5.row3': '954900bd',
    'R5.row4': '1d628720',
    'R5.table1': '710298e9',
    'R5.A': 'cd03d807',
    'R5.B': '92c28bb2',
    'R5.C': '7c46f3d8',
    'R5.D': 'b71b8510',
    'R5.note': '471ce64f',
    'R6.name': '35ae70ec',
    'R6.lead': '9a739234',
    'R6.row1': 'fd9d350b',
    'R6.row2': 'fe622ba3',
    'R6.row3': 'ccca86c3',
    'R6.row4': '409ad3d2',
    'R6.A': '14fd720d',
    'R6.B': '6921ef14',
    'R6.C': '76ec3b17',
    'R6.D': '45000ac3',
    'R6.note': 'da3caad5',
    'R7.name': 'a5c1c54e',
    'R7.lead': 'd156584c',
    'R7.row1': '6ec91616',
    'R7.row2': '4af2d2db',
    'R7.row3': '617d763b',
    'R7.A': '68c28cef',
    'R7.B': 'e35b59bf',
    'R7.C': '870f6278',
    'R7.note': '1ad95d47',
    'M1': '8fbf7136',
    'M2': 'c8e0ff98',
    'M3': '4dc1adb3',
    'M4': '1690219b',
    'M5': '463b685e',
    'M6': 'e993b18e',
    'M7': '119cb62a',
    'M8': '9b0e6867',
    'S1.name': 'fabd9a71',
    'S1.rule': '966e51af',
    'S1.say': '8cc74710',
    'S1.prob': '476aacff',
    'S1.sol': 'b9dc66d4',
    'S1.trap': '3883e3c2',
    'S1.micro.q': '6f68c54f',
    'S1.micro.exp': '0b779742',
    'S2.name': '72d657e2',
    'S2.rule': 'dcc63268',
    'S2.say': 'a04d9c5f',
    'S2.prob': '9b8b6080',
    'S2.sol': 'c25e5bc2',
    'S2.trap': '4328a038',
    'S2.micro.q': 'ad53476f',
    'S2.micro.exp': '95852dc2',
    'S3.name': '2a477029',
    'S3.rule': 'a17a9b99',
    'S3.say': '37126afe',
    'S3.prob': 'a1833723',
    'S3.sol': 'e8a079b9',
    'S3.trap': 'd0f53c30',
    'S3.micro.q': '9196d2c5',
    'S3.micro.exp': '40b4e7d1',
    'S4.name': '47cbe5ea',
    'S4.rule': 'a9200f8f',
    'S4.say': '5e460c96',
    'S4.prob': '0d724009',
    'S4.sol': '869ac5a5',
    'S4.trap': 'dc4165a3',
    'S4.micro.q': '799c1657',
    'S4.micro.exp': '065bd7a8',
    'S5.name': '7d7c061d',
    'S5.rule': '22583a04',
    'S5.say': '1665230b',
    'S5.prob': '2517be4f',
    'S5.sol': '0bf33d4e',
    'S5.trap': '89fc1056',
    'S5.micro.q': '5f4c12be',
    'S5.micro.exp': '81969db1',
    'S6.name': '9280f20f',
    'S6.rule': '7b0f9b15',
    'S6.say': '57a604db',
    'S6.prob': 'e3ccc9f0',
    'S6.sol': 'bd27bd04',
    'S6.trap': '5f521b51',
    'S6.micro.q': '34a013cd',
    'S6.micro.exp': '0da59e29',
    'S7.name': 'f061de24',
    'S7.rule': 'ca698722',
    'S7.say': '9595da5f',
    'S7.prob': '4fabc114',
    'S7.sol': 'a3110bd2',
    'S7.trap': '1a15b869',
    'S7.micro.q': '95e9f580',
    'S7.micro.exp': '07a8b5ca',
    'KA.sec': '29512806',
    'KA1.q': '60b3f587',
    'KA1.exp': '62c22cf5',
    'KA2.q': '1b307e24',
    'KA2.exp': '77c87466',
    'KA3.q': '4ea19d49',
    'KA3.exp': '0c98c69c',
    'KA4.q': '0165f9dc',
    'KA4.exp': 'a90ffe72',
    'KA5.q': '137d7439',
    'KA5.exp': 'f65f272e',
    'KA6.q': '25f889b8',
    'KA6.exp': '9466867b',
    'KB.sec': 'e80e4e02',
    'KB1.q': '9896a589',
    'KB1.exp': 'a69368ed',
    'KB2.q': '506d7c00',
    'KB2.exp': '38478037',
    'KB3.q': '89549ecf',
    'KB3.exp': 'd1fd08bb',
    'KB4.q': '4584d968',
    'KB4.exp': '6f2c59a3',
    'KB5.q': '43d0c390',
    'KB5.exp': 'c7700bb1',
    'KC.sec': '1cd802b0',
    'KC1.q': 'f3b851fc',
    'KC1.exp': '92e28465',
    'KC2.q': '9f74b7ea',
    'KC2.exp': 'fb36e392',
    'KC3.q': 'f45c4498',
    'KC3.exp': '6fe55009',
    'KC4.q': '3790b000',
    'KC4.exp': 'fb550720',
    'KC5.q': 'ab1a428b',
    'KC5.exp': '147682fb',
    'KC6.q': 'aae18afd',
    'KC6.exp': '9f2129c2',
    'KD.sec': '00e9a629',
    'KD1.q': '3be0f432',
    'KD1.exp': '943575c6',
    'KD2.q': '14e9bf89',
    'KD2.exp': '30b5c30a',
    'KD3.q': 'c17a0948',
    'KD3.exp': 'c2ae4571',
    'KD4.q': 'cc530db9',
    'KD4.exp': 'e0f3aa91',
    'KD5.q': '51f91358',
    'KD5.exp': '376a4bee',
    'KE.sec': 'd50ca9d4',
    'KE1.q': 'e0c785a9',
    'KE1.exp': '2c5a2221',
    'KE2.q': 'bfe7f6bf',
    'KE2.exp': '882d2ec3',
    'KE3.q': '3d1683ef',
    'KE3.exp': '65805f57',
    'KE4.q': '984f498c',
    'KE4.exp': '838ec11c',
    'KE5.q': '8d7b10eb',
    'KE5.exp': '4ee2479b',
    'KE6.q': '79aaf6a7',
    'KE6.exp': '4ed41664',
    'KF.sec': '712d4de8',
    'KF1.q': '4c6006d3',
    'KF1.exp': '0e5d4826',
    'KF2.q': '154b2680',
    'KF2.exp': '1a850155',
    'KF3.q': '91e39695',
    'KF3.exp': '71256d8b',
    'KF4.q': '60253c8e',
    'KF4.exp': '1840ce8c',
    'KG.sec': '530f7eb9',
    'KG1.q': 'f323dd6a',
    'KG1.exp': 'c9b06c7b',
    'KG2.q': 'de587e5b',
    'KG2.exp': 'e0b8bf06',
    'KG3.q': '5a459b72',
    'KG3.exp': '1366207b',
    'P1.stem': 'f4e6db18',
    'P1.sol': 'f2743552',
    'P1.trap': 'cb5388f6',
    'P1.opt0': '5e7a1b60',
    'P1.opt1': '5b45828f',
    'P1.opt2': '17531b75',
    'P1.opt3': 'b4bc6999',
    'P2.stem': 'c6633d17',
    'P2.sol': 'd15db491',
    'P2.trap': '30c2d2c6',
    'P2.label': '105e6663',
    'P3.stem': 'd3cd964d',
    'P3.sol': '1f40a8f6',
    'P3.trap': 'a66792d1',
    'P3.opt0': 'ca72da50',
    'P3.opt1': 'e3035399',
    'P3.opt2': 'ee4d0c6d',
    'P3.opt3': 'ffd03904',
    'P4.stem': '24749036',
    'P4.sol': 'cdb857a6',
    'P4.trap': '98287cdb',
    'P4.label': '118adaff',
    'P5.stem': 'a4692367',
    'P5.sol': 'a699e302',
    'P5.trap': 'f1677138',
    'P5.opt0': 'e0a0db32',
    'P5.opt1': '820a20de',
    'P5.opt2': '9bbab575',
    'P5.opt3': '34c8e6bf',
    'P6.stem': '60993e2a',
    'P6.sol': '273972fc',
    'P6.trap': '7c129cdf',
    'P6.label': 'f6eba792',
    'P7.stem': '63d241aa',
    'P7.sol': 'cced5350',
    'P7.trap': 'f0a4da55',
    'P7.opt0': '41c54426',
    'P7.opt1': '8455f3b5',
    'P7.opt2': '9a5b4928',
    'P7.opt3': '4f4b8590',
    'P8.stem': 'f3d8618a',
    'P8.sol': '65431185',
    'P8.trap': '0fff654a',
    'P8.label': '118adaff',
    'P9.stem': '92c7e8a3',
    'P9.sol': 'bc0fee3d',
    'P9.trap': 'dab34430',
    'P9.opt0': '866b4493',
    'P9.opt1': '4131457f',
    'P9.opt2': 'c7116bbc',
    'P9.opt3': 'e8d68289',
    'P10.stem': '78b25cac',
    'P10.sol': 'd73c336d',
    'P10.trap': 'a6becaa3',
    'P10.label': '105e6663',
    'P11.stem': 'f140f8f5',
    'P11.sol': 'c0b64450',
    'P11.trap': 'e27854bf',
    'P11.opt0': '284e849d',
    'P11.opt1': 'b4852496',
    'P11.opt2': '6561788d',
    'P11.opt3': '5c2eed30',
    'P12.stem': 'e75b8199',
    'P12.sol': 'e23768ff',
    'P12.trap': 'df583d62',
    'P12.label': '118adaff',
    'H1.stem': '1e8deee0',
    'H1.sol': '3c5ddad5',
    'H1.trap': '753cea1f',
    'H1.opt0': 'a5a4fa21',
    'H1.opt1': 'e1810758',
    'H1.opt2': '96973d45',
    'H1.opt3': '5e1498b7',
    'H1.xintro': 'ea252d0b',
    'H1.x1.q': 'fcf9b526',
    'H1.x1.exp': 'a438242c',
    'H1.x2.q': 'c0e1186d',
    'H1.x2.exp': '311fd084',
    'H1.x3.q': '9c707298',
    'H1.x3.exp': '443824d9',
    'H2.stem': '0cc2a497',
    'H2.sol': '0fb6aa7c',
    'H2.trap': '02b283a0',
    'H2.label': '29c42fa4',
    'H3.stem': '78e90db8',
    'H3.sol': '8888a0d8',
    'H3.trap': 'ebeef796',
    'H3.opt0': '9356f1ab',
    'H3.opt1': '7dedff0c',
    'H3.opt2': '35d258c4',
    'H3.opt3': '38b72f3a',
    'H4.stem': 'ead41b8a',
    'H4.sol': '9c81e9c8',
    'H4.trap': '6809daa8',
    'H4.label': '7ca7d611',
    'H5.stem': '516b614b',
    'H5.sol': 'aeade7f8',
    'H5.trap': '4cf5ad7c',
    'H5.label': '7ca7d611',
    'H6.stem': 'd56816d8',
    'H6.sol': 'ba468964',
    'H6.trap': '230fd85d',
    'H6.opt0': 'a16ef89b',
    'H6.opt1': '21cdf4b0',
    'H6.opt2': 'b66faa07',
    'H6.opt3': '8471470e',
    'E1.q': '861586dc',
    'E1.exp': '3d2445b9',
    'E1.opt0': '296fac33',
    'E1.opt1': '339baf6d',
    'E1.opt2': '7ed053c2',
    'E1.opt3': 'a27f8e69',
    'E2.q': 'f6942172',
    'E2.exp': '52499ff4',
    'E2.opt0': '76d15d80',
    'E2.opt1': '2ab2b7be',
    'E2.opt2': '815c3c71',
    'E2.opt3': 'fdbba941',
    'E3.q': 'aea553c1',
    'E3.exp': '2f9f2d0e',
    'E3.opt0': 'e21a3de4',
    'E3.opt1': 'd7cefd36',
    'E3.opt2': '67390af1',
    'E3.opt3': 'e6f347fb',
    'page.TAB2_INTRO': '25d64c2d',
    'page.TAB3_TOOLBAR': '05dcd74e',
    'page.TAB4_INTRO': 'a081af60',
    'page.TAB5_INTRO': '411ae2fe',
    'page.TAKEAWAY_PROMPT': 'd557e953',
    'S1.micro.accept': '3a931e0c',
    'S2.micro.accept': '35d687c8',
    'S3.micro.accept': '586e39b6',
    'S4.micro.accept': '2ddddd9e',
    'S5.micro.accept': '5f96153d',
    'S6.micro.accept': 'bdfee50b',
    'S7.micro.accept': '6e05063c',
    'KA1.accept': '2ddddd9e',
    'KA2.accept': 'e1eb5abd',
    'KA3.accept': 'aadb6c5e',
    'KA4.accept': 'f26e62a2',
    'KA5.accept': '15e763ee',
    'KA6.accept': '0683e9cd',
    'KB1.accept': 'c77e43a6',
    'KB2.accept': 'dd6ef57d',
    'KB3.accept': 'be27ef2e',
    'KB4.accept': '36379433',
    'KB5.accept': 'aa2d7f7f',
    'KC1.accept': 'b4925afd',
    'KC2.accept': '71ea0049',
    'KC3.accept': '270d082b',
    'KC4.accept': '0af3a133',
    'KC5.accept': '375070f0',
    'KC6.accept': 'a001078d',
    'KD1.accept': 'f26e62a2',
    'KD2.accept': 'f8f9e26d',
    'KD3.accept': '9fc81b44',
    'KD4.accept': 'f26e62a2',
    'KD5.accept': '75610a8f',
    'KE1.accept': 'e1bdfd17',
    'KE2.accept': '5f96153d',
    'KE3.accept': 'f8f9e26d',
    'KE4.accept': '7968cb93',
    'KE5.accept': '2ddddd9e',
    'KE6.accept': '72178166',
    'KF1.accept': 'e9e10eeb',
    'KF2.accept': 'e0dfd2d4',
    'KF3.accept': '0683e9cd',
    'KF4.accept': 'f26e62a2',
    'KG1.accept': '9fc81b44',
    'KG2.accept': '2ddddd9e',
    'KG3.accept': 'a64c9c5c',
    'fig.r1a': '153c92bd',
    'fig.r1b': 'f4fa2e88',
    'fig.s1': 'a74ec7a2',
    'fig.p4': '11830fb8',
    'fig.p8': '7b6466cf',
    'fig.p12': '9fc4ecaa',
    'fig.c2': '6e3d2acf',
    'fig.r2a': '656d5ad5',
    'fig.r2b': '7a05c1c0',
    'fig.r2c': 'b5e922fc',
    'fig.r3a': '239c07ce',
    'fig.r3b': '6c3e3be4',
    'fig.r7': '3add8dfe',
    'fig.s2': 'ca3a8268',
    'fig.s3': '8f7c9538',
    'fig.c6': '7f01d762',
    'badge': '69e6177a',
}
# FINGERPRINTS-END

if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = {')
    for u in PRINTS: print('    %r: %r,' % (u, PRINTS[u]))
    print('}')
    sys.exit(0)
if not os.environ.get('VERIFY_NO_FINGERPRINTS'):
    ok(set(FINGERPRINTS) == set(PRINTS), 'fingerprints: the table lists every piece of text')
    for u in PRINTS:
        ok(FINGERPRINTS.get(u) == PRINTS[u], 'fingerprint of %s changed: re-check its numbers, then update the table' % u)

if FAILS: sys.exit('%d check(s) failed' % len(FAILS))
print('all', n_checks, 'checks passed;', len(KNOWN), 'general formulas are on the list of formulas that were read')
