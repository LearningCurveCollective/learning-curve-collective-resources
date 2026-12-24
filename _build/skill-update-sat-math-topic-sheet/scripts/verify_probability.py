#!/usr/bin/env python3
"""Answer-key and arithmetic check for the SAT Math sheet Probability and Two-Way Tables.

It reads the BUILT page (build_probability.py writes it to a temporary file first), never the builder's
constants, so what is checked is what a student sees.

Layers
1. Tables: every two-way table on the page is parsed, and each Total row and Total column has to add up.
2. Answers: every answer is recomputed here from the numbers printed in its own question (the parsed table
   and the numbers in the stem), then compared with the accepted answers or with the keyed choice. The
   other three choices have to differ from it. Typed probabilities list the fraction in lowest terms first.
3. Arithmetic: every formula with an equals sign and every "A, which is B" / "A is B" / "A of B is C" /
   "that is B" sentence is evaluated exactly (fractions, decimals, percents, multiples of pi). Formulas with
   a letter are tested with the values in CTX.
4. Loose numbers: every other number in a solution, explanation or common mistake has to be printed in its
   question, or be the result of a checked line in the same unit. Exceptions are listed in ALLOW with a reason.
5. Rules tab: sentences generated here from the parsed tables have to appear word for word (FACTS).
6. Figures: the labels and the drawn sizes are compared with the numbers in the text beside each figure.
7. Structure: step names match rule names, stars match, choices are distinct, and a fingerprint of every text
   unit and answer key is compared with FINGERPRINTS (--fingerprints prints the table; VERIFY_NO_FINGERPRINTS=1
   skips the comparison, which the planted-error test uses).
"""
import hashlib, html as htmllib, json, os, re, sys, tempfile
from fractions import Fraction as F
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_probability as B

fails, n_checks = [], 0


def ok(label, cond, extra=''):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(label + (' :: ' + str(extra) if extra != '' else ''))


# ---------------------------------------------------------------- read the built page
tmp = os.path.join(tempfile.mkdtemp(), 'sheet.html')
_stdout = sys.stdout
sys.stdout = open(os.devnull, 'w')
B.build(tmp)
sys.stdout = _stdout
PAGE = B.series_links.strip(open(tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)


def js_array(name):
    m = re.search(r'var ' + name + r' = (\[.*?\]);\n', PAGE, flags=re.S)
    return flat(json.loads(m.group(1).replace('<\\/', '</')))


def flat(o):
    """The builder glues a formula to the punctuation after it with a no-wrap span. Take the spans out for reading."""
    if isinstance(o, str):
        return re.sub(r'<span class="nw">(.*?)</span>', r'\1', o)
    if isinstance(o, list):
        return [flat(v) for v in o]
    if isinstance(o, dict):
        return {k: flat(v) for k, v in o.items()}
    return o


STEPS, FLUENCY, GAUNTLET, CHALLENGE, EXIT = (js_array(n) for n in ('STEPS', 'FLUENCY', 'GAUNTLET', 'CHALLENGE', 'EXIT'))
FIGS = json.loads(re.search(r'var FIGS = (\{.*?\});\n', PAGE, flags=re.S).group(1).replace('<\\/', '</'))
a = PAGE.index('<div class="ref-page">')
RULES_HTML = PAGE[a:PAGE.index('<!-- ============ TAB 2')]
RULE_BLOCKS = re.findall(r'<div class="ref-rule(?: ess)?">.*?(?=<div class="ref-rule(?: ess)?">|<hr class="ref-divider">)', RULES_HTML, flags=re.S)
MISTAKES = re.findall(r'<div class="ref-case">.*?</div></div>', RULES_HTML, flags=re.S)


# ---------------------------------------------------------------- tables
class Table:
    def __init__(self, src):
        rows = re.findall(r'<tr>(.*?)</tr>', src, flags=re.S)
        cells = [[re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in rows]
        self.cols = cells[0][1:]
        self.names = [r[0] for r in cells[1:]]
        self.raw = [r[1:] for r in cells[1:]]
        self.kind = 'pct' if any('%' in v for r in self.raw for v in r) else ('dec' if any('.' in v for r in self.raw for v in r) else 'count')
        self.has_total = self.cols[-1] == 'Total' and self.names[-1] == 'Total'
        self.hot = re.findall(r"<td class='hot'>(.*?)</td>", src)
        self.grp = re.findall(r"<td class='grp'>(.*?)</td>", src)

    def val(self, s):
        s = s.replace(',', '').replace('%', '')
        return F(s) if re.fullmatch(r'-?\d+(\.\d+)?', s) else None

    def c(self, row, col):
        return self.val(self.raw[self.names.index(row)][self.cols.index(col)])

    def r(self, row):                       # a row total, added here
        i = self.names.index(row)
        return sum(self.val(v) for v in self.raw[i][:len(self.cols) - (1 if self.has_total else 0)])

    def k(self, col):                       # a column total, added here
        j = self.cols.index(col)
        return sum(self.val(r[j]) for r in self.raw[:len(self.names) - (1 if self.has_total else 0)])

    @property
    def g(self):
        return sum(self.r(n) for n in self.names if n != 'Total' or not self.has_total)

    def numbers(self):
        out = set()
        for r in self.raw:
            for v in r:
                if self.val(v) is not None:
                    out.add(self.val(v))
        return out

    def check(self, label):
        if not self.has_total:
            return
        body = self.raw[:-1]
        for i, r in enumerate(body):
            ok(label + ': row ' + self.names[i] + ' adds to its total', sum(self.val(v) for v in r[:-1]) == self.val(r[-1]), r)
        for j, col in enumerate(self.cols):
            ok(label + ': column ' + col + ' adds to its total', sum(self.val(r[j]) for r in body) == self.val(self.raw[-1][j]), col)
        if self.kind == 'dec':
            ok(label + ': relative frequencies add to 1', self.val(self.raw[-1][-1]) == 1)
        if self.kind == 'pct':
            ok(label + ': percents add to 100', self.val(self.raw[-1][-1]) == 100)


TABLE_RE = re.compile(r"<table class='vtab tw'>.*?</table>", re.S)


def tables_in(s):
    return [Table(t) for t in TABLE_RE.findall(s)]


# ---------------------------------------------------------------- reading math
MATH_RE = re.compile(r'\$\$(.*?)\$\$|\$((?:\\.|[^$\\])+?)\$', re.S)
PI = sp.pi


def strip_tags(s):
    s = TABLE_RE.sub(' ', s)
    s = re.sub(r'<span class="nw">(.*?)</span>', r'\1', s)
    s = re.sub(r'</?(strong|em)>', '', s)
    return re.sub(r'[ \t]+', ' ', htmllib.unescape(re.sub(r'<[^>]+>', ' ', s)))


def to_expr(tex, ctx=None):
    """A LaTeX expression made of numbers (and the letters in ctx) as an exact sympy number, or None."""
    t = tex.strip().rstrip('.,;:')
    t = t.replace('\\left', '').replace('\\right', '').replace('\\,', '').replace('\\!', '')
    if '\\text' in t or 'P(' in t:
        return None
    for _ in range(6):
        t2 = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
        if t2 == t:
            break
        t = t2
    t = t.replace('\\cdot', '*').replace('\\times', '*').replace('\\div', '/').replace('\\%', '/100').replace('\\pi', 'PI')
    t = t.replace(' ', '')
    for name, v in (ctx or {}).items():
        t = re.sub(r'(?<![A-Za-z])' + name + r'(?![A-Za-z])', '(%s)' % v, t)
    t = re.sub(r'(\d|\))(?=\(|PI)', r'\1*', t)
    if re.search(r'[A-Za-z\\{}]', t.replace('PI', '')) or not re.search(r'\d', t):
        return None
    t = re.sub(r'\d+\.\d+|\d+', lambda m: 'R("%s")' % m.group(0), t)
    try:
        return sp.nsimplify(eval(t, {'__builtins__': {}}, {'R': sp.Rational, 'PI': PI}))
    except Exception:
        return None


def atoms(tex):
    """The plain numbers written in a formula."""
    return [F(x) for x in re.findall(r'\d+\.\d+|\d+', tex.replace('\\dfrac', '').replace('\\frac', ''))]


def close(x, y, about):
    if not about:
        return sp.simplify(x - y) == 0
    s = str(sp.N(y, 12))
    places = len(s.split('.')[1].rstrip('0')) if '.' in s else 0
    return abs(float(x) - float(y)) <= 0.5 * 10 ** (-places) + 1e-12


def closure(base, steps=True, one_fewer=False):
    """The numbers one step away from the printed ones: a sum, a difference or a product of two of them, or a square.
    A question with a table gets no such step (steps=False): its totals are printed, so every number in its solution
    is in the table or on a checked line. one_fewer adds the count after a first pick, for the units in ONE_FEWER."""
    base = [sp.nsimplify(b) for b in base]
    out = set(base)
    if not steps:
        return out
    for x in base:
        out.add(x * x)
        for y in base:
            out.update([x + y, x * y])
            if x - y > 0:
                out.add(x - y)
    if one_fewer:
        out |= set(v - 1 for v in list(out) if v.is_Integer and v > 1)
    return out


def check_unit(label, text, known, ctx=None, allow=(), carry=None, steps=True):
    """Layers 3 and 4 for one unit of text. known: the numbers printed in the question."""
    plain = strip_tags(text)
    segs = [(m.start(), m.end(), (m.group(1) or m.group(2))) for m in MATH_RE.finditer(plain)]
    derived, covered, last_val = set(), set(), None

    def sides(tex):
        return [s for s in re.split(r'(?<![<>\\])=', tex)]

    def value(tex):
        vals = [to_expr(s, ctx) for s in sides(tex)]
        vals = [v for v in vals if v is not None]
        return vals[-1] if vals else None

    # sentence patterns between neighbouring formulas
    for i, (s0, e0, tex) in enumerate(segs):
        parts = sides(tex)
        if len(parts) > 1:
            vals = [to_expr(p, ctx) for p in parts]
            nums = [v for v in vals if v is not None]
            if len(nums) >= 2:
                ok(label + ': ' + tex, all(sp.simplify(nums[0] - v) == 0 for v in nums[1:]), [str(v) for v in nums])
                covered.add(i)
            for v in nums:
                derived.add(v)
        if i + 1 < len(segs):
            between = plain[e0:segs[i + 1][0]]
            nxt = segs[i + 1][2]
            m = re.fullmatch(r',? which is (also |about )?', between) or re.fullmatch(r' is (about |also )?', between)
            if m and between.startswith(' is') and re.search(r'[Hh]alf of $', plain[:s0]):
                m = None
            if m and value(tex) is not None and to_expr(nxt, ctx) is not None:
                # "A of B is C" is handled below; skip the plain "B is C" reading of it
                before = plain[segs[i - 1][1]:s0] if i > 0 else ''
                if not (between.startswith(' is') and before == ' of '):
                    ok(label + ': ' + tex + between + nxt, close(value(tex), to_expr(nxt, ctx), 'about' in between), '')
                    covered.update([i, i + 1])
                    derived.add(to_expr(nxt, ctx))
            if i + 2 < len(segs) and between == ' of ' and re.fullmatch(r' is ', plain[segs[i + 1][1]:segs[i + 2][0]]):
                x, y, z = to_expr(tex, ctx), to_expr(nxt, ctx), to_expr(segs[i + 2][2], ctx)
                if None not in (x, y, z):
                    ok(label + ': ' + tex + ' of ' + nxt + ' is ' + segs[i + 2][2], sp.simplify(x * y - z) == 0)
                    covered.update([i, i + 1, i + 2])
                    derived.add(z)
        m = re.search(r'(As a decimal|In lowest terms),? that is (about )?$', plain[:s0])
        if m and i > 0:
            prev = value(segs[i - 1][2])
            cur = to_expr(tex, ctx)
            if prev is not None and cur is not None:
                ok(label + ': that is ' + tex, close(prev, cur, bool(m.group(2))))
                covered.add(i)
                derived.add(cur)
        m = re.search(r'[Hh]alf of $', plain[:s0])
        if m and i + 1 < len(segs) and plain[e0:segs[i + 1][0]] == ' is ':
            ok(label + ': half of ' + tex, to_expr(tex, ctx) / 2 == to_expr(segs[i + 1][2], ctx))
            covered.update([i, i + 1])
            derived.add(to_expr(segs[i + 1][2], ctx))
    # loose numbers
    if carry is not None:
        derived |= carry
    pool = closure(list(known) + [F(str(x)) for x in allow], steps, label.split(' ')[0] in ONE_FEWER) | derived | {sp.Integer(0), sp.Integer(1)}
    for i, (s0, e0, tex) in enumerate(segs):
        first = sides(tex)[0] if i in covered else tex
        if i in covered and len(sides(tex)) == 1 and not any(i - 1 in covered for _ in [0]):
            pass
        todo = [first] if i in covered else sides(tex)
        if i in covered and len(sides(tex)) == 1:
            # the right-hand formula of a checked sentence: its value was just tied to the left-hand one
            v = to_expr(tex, ctx)
            if v is not None and v in derived:
                continue
        for part in todo:
            for fm in re.finditer(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', part):
                v = to_expr(fm.group(0), ctx)
                if v is not None and v in pool:
                    part = part.replace(fm.group(0), ' ')
            for x in atoms(part):
                xs = sp.nsimplify(x)
                ok(label + ': the number ' + str(x) + ' in ' + tex + ' is printed in the question or follows from a checked line',
                   xs in pool or xs * 100 in pool or xs / 100 in pool, '')
    return derived


def stem_numbers(text):
    out = []
    for m in MATH_RE.finditer(strip_tags(text)):
        tex = m.group(1) or m.group(2)
        v = to_expr(tex)
        if v is not None and '=' not in tex:
            out.append(F(str(v)) if v.is_Rational else v)
        else:
            out += atoms(tex)
    return out


def known_of(text, extra_tables=()):
    k = set(stem_numbers(text))
    for m in MATH_RE.finditer(strip_tags(text)):
        k.update(atoms(m.group(1) or m.group(2)))
    for t in list(tables_in(text)) + list(extra_tables):
        k |= t.numbers()
    return k


def pval(s):
    """A typed answer or a choice as an exact number."""
    s = s.strip().strip('$')
    v = to_expr(s)
    return v


def check_typed(label, accept, want, frac_first=True):
    want = sp.nsimplify(want)
    ok(label + ': accepted answer ' + accept[0] + ' is the computed answer', sp.simplify(pval(accept[0]) - want) == 0, str(want))
    if want.is_Rational and want.q != 1 and frac_first:
        ok(label + ': the first accepted form is the fraction in lowest terms', accept[0] == '%d/%d' % (want.p, want.q), accept[0])
    for alt in accept[1:]:
        v = pval(alt)
        ok(label + ': accepted form ' + alt, v is not None and abs(float(v) - float(want)) < 0.00051 and (float(v) == float(want) or len(alt.split('.')[1]) >= 3), '')
    ok(label + ': no accepted form is listed twice', len(set(accept)) == len(accept))


def check_mc(label, opts, correct, want):
    vals = [pval(o) for o in opts]
    want = sp.nsimplify(want)
    ok(label + ': the keyed choice is the computed answer', vals[correct] is not None and sp.simplify(vals[correct] - want) == 0, (opts[correct], str(want)))
    for i, v in enumerate(vals):
        if i != correct:
            ok(label + ': choice ' + 'ABCD'[i] + ' differs from the answer', v is None or sp.simplify(v - want) != 0)
    ok(label + ': four different choices', len(set(opts)) == 4)


# ---------------------------------------------------------------- layer 1: every table
for i, t in enumerate(tables_in(PAGE.replace('<\\/', '</'))):
    t.check('table %d (%s / %s)' % (i + 1, t.names[0], t.cols[0]))

# ---------------------------------------------------------------- layer 2: answers, recomputed from each question
CTX = {'G7': {'k': 45}, 'C1': {'a': 40, 'b': 44}}
ONE_FEWER = ('S6', 'FE4', 'G9', 'C4')        # two picks without replacement
# numbers that a text may use without printing them in its question, each with the reason
ALLOW = {
    'S5': [20], 'S6': ['4/25'], 'S6m': [2], 'FA3': [16, 24, 32, 40, 48, 6], 'FD3': [24], 'FE1': [10], 'G5': [86], 'C3': ['0.28'],
    'G7': [45, 75], 'G10': [8], 'G11': [24, 9], 'C2': [30], 'C5': [20, 8, 12],
}
# S5, G11, C5: the convenient total chosen in the solution, and the group sizes that follow from it. S6: the product
# with replacement named in the common mistake. S6m: the 1/2 of a fair coin. FA3: the list of multiples. FD3: the count
# from the item before it. G7: the solved value of k (checked against the solved equation). FE1: a sample group of 10. G10: the column name "More than 8". C2: the overlap, found from an
# equation with a word in it. Each of these is tied to its question by a line under "exceptions" below.


def nums(text):
    return stem_numbers(text)


def A_steps():
    out = {}
    N = nums(STEPS[0]['prob']); out['S1'] = 1 - F(N[2], N[0])                       # 45, 18, 15, 12: not a play
    assert N[1] + N[2] + N[3] == N[0]
    t = tables_in(STEPS[1]['prob'])[0]; out['S2'] = F(t.k('Vaccine'), t.g)
    t = tables_in(STEPS[2]['prob'])[0]; out['S3'] = F(t.c('Teens', 'E-book'), t.r('Teens'))
    assert t.g == nums(STEPS[2]['prob'])[0]
    N = nums(STEPS[3]['prob']); out['S4'] = F(N[1] + N[2] - N[3], N[0])            # 90, 48, 37, 16
    N = nums(STEPS[4]['prob']); adults, kids_buy, all_buy = N[0], (1 - N[0]) * N[1], N[2]   # 2/3, 3/4, 1/2
    out['S5'] = (all_buy - kids_buy) / adults
    N = nums(STEPS[5]['prob']); assert N[1] + N[2] == N[0]; out['S6'] = F(N[1], N[0]) * F(N[1] - 1, N[0] - 1)   # 15, 6, 9
    N = nums(STEPS[6]['prob']); out['S7'] = 1 - F(N[1] ** 2, N[0] ** 2)             # radii 10 and 4
    N = nums(STEPS[0]['micro']['q']); out['S1m'] = 1 - F(N[1], N[0])
    N = nums(STEPS[1]['micro']['q']); out['S2m'] = N[0] + N[1]
    N = nums(STEPS[2]['micro']['q']); out['S3m'] = F(N[1], N[0])
    N = nums(STEPS[3]['micro']['q']); out['S4m'] = N[0] + N[1] - N[2]
    N = nums(STEPS[4]['micro']['q']); out['S5m'] = N[0] * N[1] * N[2]
    N = nums(STEPS[5]['micro']['q']); out['S6m'] = F(1, 2) ** N[0]
    N = nums(STEPS[6]['micro']['q']); out['S7m'] = F(N[0] ** 2, N[1] ** 2)
    return out


def A_fluency():
    out = {}
    q = lambda s, i: FLUENCY[s]['items'][i]['q']
    N = nums(q(0, 0)); out['FA1'] = F(N[1], sum(N[:3]))
    N = nums(q(0, 1)); out['FA2'] = 1 - N[0]
    N = nums(q(0, 2)); out['FA3'] = F(len([k for k in range(int(N[0]), int(N[1]) + 1) if k % N[2] == 0]), N[1] - N[0] + 1)
    out['FA4'] = [v for v in (pval(o) for o in FLUENCY[0]['items'][3]['opts']) if v < 0 or v > 1][0]
    t = tables_in(FLUENCY[1]['pre'])[0]
    out['FB1'] = t.r('Sunday'); out['FB2'] = t.c('Saturday', 'Adult'); out['FB3'] = F(t.k('Child'), t.g)
    out['FB4'] = F(t.c('Sunday', 'Adult'), t.g); out['FB5'] = F(t.r('Saturday'), t.g)
    t = tables_in(FLUENCY[2]['pre'])[0]
    out['FC1'] = F(t.c('Coffee', 'Large'), t.r('Coffee')); out['FC2'] = F(t.c('Coffee', 'Large'), t.k('Large'))
    out['FC3'] = F(t.c('Tea', 'Small'), t.r('Tea')); out['FC4'] = F(t.c('Tea', 'Small'), t.k('Small')); out['FC5'] = t.r('Tea')
    N = nums(q(2, 5)); out['FC6'] = N[0] / N[1]
    N = nums(q(3, 0)); out['FD1'] = N[0] + N[1] - N[2]
    N = nums(q(3, 1)); out['FD2'] = N[1] + N[2] - N[3]; both = out['FD2']
    N2 = nums(q(3, 2)); assert N2[0] == N[0]; out['FD3'] = F(N[0] - both, N[0])
    N = nums(q(3, 3)); out['FD4'] = N[0] + N[1]
    N = nums(q(3, 4)); out['FD5'] = N[1] + N[2] - N[0]
    N = nums(q(4, 0)); out['FE1'] = N[0] * N[1]
    N = nums(q(4, 1)); assert N[1] + N[2] == N[0]; out['FE2'] = N[1] - (N[3] - N[4])       # 50, 30, 20, 24, 9
    N = nums(q(4, 2)); odd = len([k for k in range(int(N[1]), int(N[2]) + 1) if k % 2]); out['FE3'] = F(odd, N[0]) ** 2
    N = nums(q(4, 3)); tot = N[0] + N[1]; out['FE4'] = F(N[1], tot) * F(N[1] - 1, tot - 1)
    N = nums(q(4, 4)); out['FE5'] = F(N[2] ** 2, N[0] * N[1])
    N = nums(q(4, 5)); out['FE6'] = F(N[0] ** 2, N[1] ** 2)
    return out


def A_gauntlet():
    out = {}
    T = lambda i: tables_in(GAUNTLET[i]['stem'])[0]
    S = lambda i: nums(GAUNTLET[i]['stem'])
    t = T(0); out['G1'] = F(t.c('Succulents', 'Small pot'), t.g)
    N = S(1); out['G2'] = 1 - F(N[1], N[0])
    t = T(2); out['G3'] = F(t.c('Support', 'Remote'), t.r('Support'))
    t = T(3); out['G4'] = F(t.c('Cats', 'Adopted'), t.k('Adopted'))
    t = T(4); out['G5'] = F(t.r('Grade 9') + t.k('Debate') - t.c('Grade 9', 'Debate'), t.g)
    t = T(5); out['G6'] = F(t.c('Under 30', 'Yes'), t.k('Yes'))
    t = T(6); p = [x for x in S(6) if getattr(x, 'denominator', 1) != 1][0]
    k = sp.Symbol('k'); out['G7'] = sp.solve(sp.Eq(sp.Rational(int(t.c('Model X', 'Black'))) / (int(t.c('Model X', 'Black')) + k), sp.Rational(p.numerator, p.denominator)), k)[0]
    N = S(7); out['G8'] = N[0] * N[1]
    N = S(8); good = N[0] - N[1]; out['G9'] = F(good, N[0]) * F(good - 1, N[0] - 1)
    t = T(9); assert S(9)[0] == 6
    out['G10'] = F(t.c('Grade 11', '6 to 8') + t.c('Grade 11', 'More than 8'), t.k('6 to 8') + t.k('More than 8'))
    N = S(10); local, other_train, all_train = N[0], (1 - N[0]) * N[1], N[2]; out['G11'] = (all_train - other_train) / local
    N = S(11); out['G12'] = 1 - F(N[2] ** 2, N[0] * N[1])
    return out


def A_challenge():
    out = {}
    S = lambda i: nums(CHALLENGE[i]['stem'])
    t = tables_in(CHALLENGE[0]['stem'])[0]; N = S(0)                                  # 180 members, 0.45
    total = [x for x in N if x > 100][0]; p = [x for x in N if 0 < x < 1][0]
    yoga = t.c('Morning', 'Yoga') / p; b = yoga - t.c('Morning', 'Yoga'); a_ = total - t.c('Morning', 'Yoga') - b - t.c('Evening', 'Cycling')
    ok('C1: a and b in CTX are the values that follow from the question', (a_, b) == (CTX['C1']['a'], CTX['C1']['b']), (a_, b))
    out['C1'] = F(a_, a_ + t.c('Morning', 'Yoga'))
    N = S(1); both = N[1] + N[2] - (N[0] - N[3]); out['C2'] = F(both, N[1])            # 140, 85, 70, 15
    t = tables_in(CHALLENGE[2]['stem'])[0]; N = S(2)
    out['C3'] = (t.c('Urban', 'Owns a bike') - t.c('Rural', 'Owns a bike')) * N[0]
    N = S(3); good = N[0] - N[1]; out['C4'] = 1 - F(good, N[0]) * F(good - 1, N[0] - 1)
    N = S(4)                                                                          # 2, 3, 7/10, 1/4
    g11, g12 = F(N[0], N[0] + N[1]), F(N[1], N[0] + N[1]); sop = N[2]; g11_sop = g11 * (1 - N[3]); out['C5'] = (sop - g11_sop) / sop
    N = S(5); out['C6'] = F(N[1] ** 2 - N[0] ** 2, N[2] ** 2)
    return out


def A_exit():
    t = tables_in(EXIT[0]['q'])[0]; N = nums(EXIT[1]['q'])
    return {'E1': F(t.c('Guests', 'Morning'), t.r('Guests')), 'E2': N[0] + N[1] - N[2]}


WANT = {}
for fn in (A_steps, A_fluency, A_gauntlet, A_challenge, A_exit):
    WANT.update(fn())
ok('G7: k in CTX is the solved value', WANT['G7'] == CTX['G7']['k'], WANT['G7'])

units = []          # (label, question text, [answer texts], extra tables)
CHOICES = {}        # the values of a question's choices, which its explanation may name
for i, s in enumerate(STEPS):
    L = 'S%d' % (i + 1)
    units.append((L, s['prob'], [s['sol'], s['trap']], ()))
    units.append((L + 'm', s['micro']['q'], [s['micro']['exp']], ()))
    check_typed(L + 'm', s['micro']['accept'], WANT[L + 'm'])
    # a step's worked problem has no typed answer: its solution has to end with the computed value
    last = [to_expr(m.group(1) or m.group(2)) for m in MATH_RE.finditer(strip_tags(s['sol'].split('<strong>Check')[0]))]
    last = [v for v in last if v is not None]
    ok(L + ': the worked solution ends with the computed answer', sp.simplify(last[-1] - sp.nsimplify(WANT[L])) == 0, (str(last[-1]), str(WANT[L])))
for si, sec in enumerate(FLUENCY):
    pre_t = tables_in(sec.get('pre', ''))
    for ii, it in enumerate(sec['items']):
        L = 'F%s%d' % ('ABCDE'[si], ii + 1)
        units.append((L, it['q'], [it['exp']], pre_t))
        if it.get('mc'):
            CHOICES[L] = set(F(str(v)) for v in (pval(o) for o in it['opts']) if v is not None)
            check_mc(L, it['opts'], it['correct'], WANT[L])
        else:
            check_typed(L, it['accept'], WANT[L])
for name, arr, P in (('G', GAUNTLET, 'G'), ('C', CHALLENGE, 'C')):
    for i, p in enumerate(arr):
        L = '%s%d' % (P, i + 1)
        units.append((L, p['stem'], [p['sol'], p['trap']], ()))
        if p['type'] == 'mc':
            check_mc(L, p['options'], p['correct'], WANT[L])
        else:
            check_typed(L, p['accept'], WANT[L])
for i, e in enumerate(EXIT):
    L = 'E%d' % (i + 1)
    units.append((L, e['q'], [e['exp']], ()))
    if L in WANT:
        check_mc(L, e['opts'], e['correct'], WANT[L])
ok('E3: the keyed choice names the total of the group after "of the"', EXIT[2]['opts'][EXIT[2]['correct']] == 'the total for the students who ride the bus' and 'Of the students who ride the bus' in EXIT[2]['q'])

# the two solutions that use "one fewer" after a first pick print the second fraction: tie it to the question
N = nums(STEPS[5]['prob']); ok('S6: second fraction', r'\dfrac{%d}{%d}' % (N[1] - 1, N[0] - 1) in STEPS[5]['sol'])
N = nums(GAUNTLET[8]['stem']); ok('G9: both fractions', r'\dfrac{%d}{%d} \cdot \dfrac{%d}{%d}' % (N[0] - N[1], N[0], N[0] - N[1] - 1, N[0] - 1) in GAUNTLET[8]['sol'])
N = nums(CHALLENGE[3]['stem']); ok('C4: both fractions', r'\dfrac{%d}{%d} \cdot \dfrac{%d}{%d}' % (N[0] - N[1], N[0], N[0] - N[1] - 1, N[0] - 1) in CHALLENGE[3]['sol'])
ok('C4: the common mistake names the two dead batteries', r'\dfrac{%d}{%d} \cdot \dfrac{%d}{%d}' % (N[1], N[0], N[1] - 1, N[0] - 1) in CHALLENGE[3]['trap'])
t = tables_in(GAUNTLET[4]['stem'])[0]; ok('G5: the uncorrected sum in the common mistake', r'\dfrac{%d}{%d}' % (t.r('Grade 9') + t.k('Debate'), t.g) in GAUNTLET[4]['trap'])
for L, arr, i, tot in (('S5', STEPS, 4, 20), ('G11', GAUNTLET, 10, 24), ('C5', CHALLENGE, 4, 20)):
    txt = arr[i]['sol']
    ok(L + ': the convenient total is the one the checked lines use', ('Use $%d$' % tot) in txt)
ok('FE1: the sample group', 'With $10$ people: $5$ adults, and $2$ of them wear glasses' in FLUENCY[4]['items'][0]['exp'])
# every choice of a multiple-choice question, in order: the answer and the three mistakes it is built from
def lit(a, b):
    return r'$\dfrac{%d}{%d}$' % (a, b)


t = tables_in(GAUNTLET[0]['stem'])[0]; c = t.c('Succulents', 'Small pot')
ok('G1: the four choices', GAUNTLET[0]['options'] == [lit(c, t.r('Succulents')), lit(c, t.k('Small pot')), lit(c, t.g), lit(t.r('Succulents'), t.g)], GAUNTLET[0]['options'])
ok('G1: the common mistake names the two totals', ('divides by the $%d$ succulents and choice B divides by the $%d$ small pots' % (t.r('Succulents'), t.k('Small pot'))) in GAUNTLET[0]['trap'] and ('all $%d$ plants' % t.g) in GAUNTLET[0]['trap'])
t = tables_in(GAUNTLET[2]['stem'])[0]; c = t.c('Support', 'Remote')
ok('G3: the four choices', [pval(o) for o in GAUNTLET[2]['options']] == [sp.Rational(int(v.numerator), int(v.denominator)) for v in (F(c, t.g), F(t.r('Support'), t.g), F(c, t.r('Support')), F(c, t.k('Remote')))])
ok('G3: the common mistake names the fractions', (r'Choice A is $\dfrac{%d}{%d}$' % (c, t.g)) in GAUNTLET[2]['trap'] and (r'Choice D is $\dfrac{%d}{%d}$' % (c, t.k('Remote'))) in GAUNTLET[2]['trap'] and ('make $%d$ the denominator' % t.r('Support')) in GAUNTLET[2]['trap'])
t = tables_in(GAUNTLET[3]['stem'])[0]; c = t.c('Cats', 'Adopted')
ok('G4: the four choices', GAUNTLET[3]['options'] == [lit(c, t.r('Cats')), lit(c, t.k('Adopted')), lit(c, t.g), lit(t.r('Cats'), t.g)], GAUNTLET[3]['options'])
ok('G4: the solution and the common mistake name the cell and the totals', ('and $%d$ of them are cats. The probability is %s' % (c, lit(c, t.k('Adopted')))) in GAUNTLET[3]['sol']
   and ('Choice A, %s, is the probability' % lit(c, t.r('Cats'))) in GAUNTLET[3]['trap'] and ('from the $%d$ cats. Here the group is the $%d$ adopted animals' % (t.r('Cats'), t.k('Adopted'))) in GAUNTLET[3]['trap'])
t = tables_in(GAUNTLET[5]['stem'])[0]; c = t.c('Under 30', 'Yes')
ok('G6: the four choices', [pval(o) for o in GAUNTLET[5]['options']] == [sp.Rational(int(c), 100), sp.Rational(int(t.k('Yes')), 100), sp.Rational(int(c), int(t.k('Yes'))), sp.Rational(int(c), int(t.r('Under 30')))])
ok('G6: the common mistake names the fractions', (r'Choice D is $\dfrac{%d}{%d}$' % (c, t.r('Under 30'))) in GAUNTLET[5]['trap'] and (r'$%d\%%$ is ' % c) in GAUNTLET[5]['trap'])
N = nums(GAUNTLET[7]['stem']); p, q = sp.nsimplify(N[0]), sp.nsimplify(N[1])
ok('G8: the four choices', [pval(o) for o in GAUNTLET[7]['options']] == [p - q, p * q, (p + q) / 2, p + q - p * q], GAUNTLET[7]['options'])
t = tables_in(GAUNTLET[9]['stem'])[0]; part = t.c('Grade 11', '6 to 8') + t.c('Grade 11', 'More than 8')
ok('G10: the four choices', [pval(o) for o in GAUNTLET[9]['options'][:3]] == [sp.Rational(int(t.c('Grade 11', '6 to 8')), int(t.k('6 to 8'))), sp.Rational(int(part), int(t.k('6 to 8') + t.k('More than 8'))), sp.Rational(int(part), int(t.r('Grade 11')))]
   and GAUNTLET[9]['options'][3] == lit(part, t.g), GAUNTLET[9]['options'])
ok('G10: the common mistake names the fractions', (r'$\dfrac{%d}{%d}$' % (t.c('Grade 11', '6 to 8'), t.k('6 to 8'))) in GAUNTLET[9]['trap'] and (r'Choice C is $\dfrac{%d}{%d}$' % (part, t.r('Grade 11'))) in GAUNTLET[9]['trap'])
N = nums(GAUNTLET[11]['stem'])
ok('G12: the four choices', [pval(o) for o in GAUNTLET[11]['options']] == [sp.Rational(int(N[2] ** 2), int(N[0] * N[1])), sp.Rational(int(N[2]), int(N[0])), 1 - sp.Rational(int(N[2] ** 2), int(N[0] * N[1])), sp.Rational(int(N[2]), int(N[1]))])
t = tables_in(EXIT[0]['q'])[0]; c = t.c('Guests', 'Morning')
ok('E1: the four choices', [pval(o) for o in EXIT[0]['opts']] == [sp.Rational(int(c), int(t.g)), sp.Rational(int(c), int(t.r('Guests'))), sp.Rational(int(c), int(t.k('Morning'))), sp.Rational(int(t.r('Guests')), int(t.g))])
N = nums(EXIT[1]['q']); a_, b_, ab = (sp.nsimplify(x) for x in N[:3])
ok('E2: the four choices', [pval(o) for o in EXIT[1]['opts']] == [a_ + b_, a_ + b_ + ab, a_ + b_ - ab, a_ * b_], EXIT[1]['opts'])
t = tables_in(FLUENCY[2]['pre'])[0]
ok('FC5: the four choices', FLUENCY[2]['items'][4]['opts'] == ['$%d$' % v for v in (t.c('Tea', 'Large'), t.r('Tea'), t.k('Large'), t.g)] and (r'$\dfrac{%d}{%d}$' % (t.c('Tea', 'Large'), t.r('Tea'))) in FLUENCY[2]['items'][4]['exp'])
ok('FA4: three choices are possible probabilities and one is not', sorted(bool(0 <= float(pval(o)) <= 1) for o in FLUENCY[0]['items'][3]['opts']) == [False, True, True, True])

PLAIN = ' '.join(strip_tags(PAGE).split())
# sentences that restate a question's numbers, written again from the numbers read out of the question
def has(label, text, piece):
    ok(label + ': says "' + strip_tags(piece)[:60] + '"', piece in text, strip_tags(text)[:120])


def fr(a_, b_):
    return r'\dfrac{%d}{%d}' % (a_, b_)


def twopick(label, sol, n, good, what):
    has(label, sol, r'$%d$ %s' % (n, what[0]) if what[0] else '$%d$' % n)
    has(label, sol, what[1] % good)
    has(label, sol, '$' + fr(good, n) + '$.')
    has(label, sol, 'so $%d$ of the remaining $%d$' % (good - 1, n - 1))
    has(label, sol, ': $' + fr(good - 1, n - 1) + '$.')


t = tables_in(STEPS[1]['prob'])[0]
has('S2', STEPS[1]['trap'], 'such as $' + fr(t.c('Dogs', 'Vaccine'), t.g) + '$')
has('S2', STEPS[1]['sol'], 'a two-way table of $%d$ visits' % t.g)
N = nums(STEPS[5]['prob'])
twopick('S6', STEPS[5]['sol'], int(max(N[:2])), int(min(N[:2])), ('', '$%d$ star cards among'))
has('S6', STEPS[5]['sol'], '$%d$ star cards among $%d$' % (min(N[:2]), max(N[:2])))
has('S6', STEPS[5]['trap'], 'Using $' + fr(int(min(N[:2])), int(max(N[:2]))) + '$ for both cards')
ad = {'adults': int(F(3, 4) * 20)}; ok('S5: the question gives the adults fraction', r'\dfrac{3}{4}' in STEPS[4]['prob'])
has('S5', STEPS[4]['sol'], 'The group is the $%d$ adults, so the answer is' % ad['adults'])
has('S5', STEPS[4]['trap'], 'makes $%d$ the denominator' % ad['adults'])
t = tables_in(GAUNTLET[4]['stem'])[0]
has('G5', GAUNTLET[4]['sol'], 'a two-way table of $%d$ students' % t.g)
ok('G5: the row and column names', t.names[:2] == ['Grade 9', 'Grade 10'] and t.cols[:2] == ['Chess', 'Debate'], (t.names, t.cols))
has('G5', GAUNTLET[4]['sol'], 'The Grade 9 row has $%d$ students and the Debate column has $%d$' % (t.r('Grade 9'), t.k('Debate')))
has('G5', GAUNTLET[4]['sol'], 'The $%d$ students in grade 9 and in Debate' % t.c('Grade 9', 'Debate'))
has('G5', GAUNTLET[4]['stem'], 'the student is in grade 9 or is in Debate')
has('G5', GAUNTLET[4]['trap'], 'Entering $' + fr(t.r('Grade 9') + t.k('Debate'), t.g) + '$')
t = tables_in(GAUNTLET[5]['stem'])[0]
has('G6', GAUNTLET[5]['stem'], 'what fraction were under 30?')
has('G6', GAUNTLET[5]['sol'], r'and $%d\%%$ are under 30 and answered Yes' % t.c('Under 30', 'Yes'))
has('G6', GAUNTLET[5]['trap'], 'the fraction of the respondents under 30 who answered Yes')
ok('G6: the row names', t.names[:2] == ['Under 30', '30 and over'], t.names)
t = tables_in(GAUNTLET[6]['stem'])[0]
has('G7', GAUNTLET[6]['sol'], r'$P(\text{Model X}) = ' + fr(2, 5) + '$ in that group')
has('G7', GAUNTLET[6]['stem'], 'is $' + fr(2, 5) + '$. What is the value of $k$?')
has('G7', GAUNTLET[6]['sol'], 'has $%d + k$ phones, and $%d$ of them are Model X: $\\dfrac{%d}{%d + k} = ' % ((t.c('Model X', 'Black'),) * 4) + fr(2, 5) + '$')
has('G7', GAUNTLET[6]['trap'], 'Setting $\\dfrac{%d}{k}$ equal to $' % t.c('Model X', 'Black') + fr(2, 5) + '$')
has('G7', GAUNTLET[6]['trap'], 'The $%d$ Model X phones' % t.c('Model X', 'Black'))
ok('G7: the printed cells', (t.c('Model X', 'Silver'), t.c('Model Y', 'Silver')) == (18, 27))
N = nums(GAUNTLET[7]['stem'])
has('G8', GAUNTLET[7]['sol'], 'probabilities $%s$ and $%s$' % (float(N[0]), float(N[1])))
has('G8', GAUNTLET[7]['trap'], 'Choice D is $%s + %s - %s$' % (float(N[0]), float(N[1]), float(N[0] * N[1])))
N = nums(GAUNTLET[8]['stem']); n_, bad = int(N[0]), int(N[1])
twopick('G9', GAUNTLET[8]['sol'], n_, n_ - bad, ('oranges', '$%d$ of them not bruised'))
has('G9', GAUNTLET[8]['trap'], 'Using the $%d$ bruised oranges' % bad)
has('G9', GAUNTLET[8]['trap'], 'come from the $%d$ good oranges' % (n_ - bad))
t = tables_in(GAUNTLET[9]['stem'])[0]
ok('G10: the column and row names', t.cols[:3] == ['Less than 6', '6 to 8', 'More than 8'] and t.names[:2] == ['Grade 11', 'Grade 12'], (t.cols, t.names))
has('G10', GAUNTLET[9]['stem'], 'Of the students who sleep at least $6$ hours, what fraction are in grade 11?')
has('G10', GAUNTLET[9]['sol'], 'sleep at least $6$ hours. That is two columns: “6 to 8” and “More than 8.”')
has('G10', GAUNTLET[9]['sol'], 'Grade 11 students in those two columns')
has('G10', GAUNTLET[9]['trap'], 'Choice A uses only the “6 to 8” column: $' + fr(t.c('Grade 11', '6 to 8'), t.k('6 to 8')) + '$. “At least $6$” includes more than $8$.')
has('G10', GAUNTLET[9]['trap'], 'which chooses from the grade 11 students.')
has('G11', GAUNTLET[10]['sol'], 'The group is the $%d$ local residents: $' % int(F(5, 8) * 24) + fr(3, int(F(5, 8) * 24)) + '$')
N = [int(x) for x in nums(GAUNTLET[11]['stem'])]
has('G12', GAUNTLET[11]['sol'], 'a $%d$ by $%d$ rectangle and a square with side $%d$ inside it' % tuple(N[:3]))
has('G12', GAUNTLET[11]['trap'], 'Choice B compares lengths: $' + fr(N[2], N[0]) + '$.')
has('G12', GAUNTLET[11]['trap'], 'Choice A is $' + fr(N[2] ** 2, N[0] * N[1]) + '$')
N = nums(CHALLENGE[0]['stem'])
has('C1', CHALLENGE[0]['sol'], r'$%d$ members, $P(\text{morning given Yoga}) = 0.45$, and two unknown cells' % N[0])
has('C1', CHALLENGE[0]['sol'], r'$\dfrac{36}{\text{Yoga total}} = 0.45$, so the Yoga total is $36 \div 0.45 = 80$')
has('C1', CHALLENGE[0]['stem'], 'the probability that the member takes the morning class is $0.45$')
has('C1', CHALLENGE[0]['trap'], 'Treating $0.45$ as a fraction of all $%d$ members' % N[0])
N = nums(CHALLENGE[2]['stem'])
has('C3', CHALLENGE[2]['sol'], 'relative frequencies for $%d$ people' % N[0])
has('C3', CHALLENGE[2]['trap'], 'so multiply by $%d$.' % N[0])
N = [int(x) for x in nums(CHALLENGE[3]['stem'])]
has('C4', CHALLENGE[3]['sol'], '$%d$ batteries, $%d$ of them good' % (N[0], N[0] - N[1]))
has('C4', CHALLENGE[3]['sol'], 'Subtract from $1$.')
has('C4', CHALLENGE[3]['trap'], '$' + fr(N[1], N[0]) + r' \cdot ' + fr(N[1] - 1, N[0] - 1) + '$')
has('C5', CHALLENGE[4]['stem'], 'each is in grade 11 or grade 12. The ratio of grade 11 members to grade 12 members is $2$ to $3$. $' + fr(7, 10) + '$ of the members are sopranos, and $' + fr(1, 4) + '$ of the grade 11 members are altos. What fraction of the sopranos are in grade 12?')
has('C5', CHALLENGE[4]['sol'], 'a ratio of $2$ to $3$ for the grades')
has('C5', CHALLENGE[4]['sol'], 'The ratio $2$ to $3$ gives $8$ in grade 11 and $12$ in grade 12.')
has('C5', CHALLENGE[4]['sol'], 'So $8 - 2 = 6$ grade 11 members are sopranos.')
has('C5', CHALLENGE[4]['sol'], 'The group is the $14$ sopranos: $' + fr(8, 14) + '$')
has('C5', CHALLENGE[4]['sol'], '<strong>Grade 11.</strong> Altos:')
has('C5', CHALLENGE[4]['sol'], '<strong>Grade 12 sopranos.</strong> $14 - 6 = 8$')
has('C5', CHALLENGE[4]['trap'], 'the fraction of the grade 12 members who are sopranos')
ok('C5: the numbers behind those sentences', F(2, 5) * 20 == 8 and F(3, 5) * 20 == 12 and F(7, 10) * 20 == 14 and F(1, 4) * 8 == 2 and F(14 - 6, 14) == F(4, 7))
N = [int(x) for x in nums(CHALLENGE[5]['stem'])]
has('C6', CHALLENGE[5]['sol'], 'circles with radii $%d$, $%d$ and $%d$. The shaded ring lies between the first two.' % tuple(N[:3]))
has('C6', CHALLENGE[5]['trap'], 'the ring is $%d$ inches wide and the radius of the board is $%d$ inches, which suggests $' % (N[1] - N[0], N[2]) + fr(N[1] - N[0], N[2]) + '$')
it = FLUENCY[0]['items'][3]
ok('FA4: the choices', it['opts'] == ['$0$', '$0.02$', r'$\dfrac{7}{8}$', '$1.2$'] and it['exp'] == 'A probability is between $0$ and $1$, and $1.2$ is greater than $1$.', it)
t = tables_in(FLUENCY[2]['pre'])[0]
ok('FC: an explanation names the large drinks total', any(('The group is the $%d$ large drinks: $' % t.k('Large')) in i['exp'] for i in FLUENCY[2]['items']))
m_ = STEPS[2]['micro']
ok('S3 quick check: the two groups', 'Of the $50$ seniors in a club, $20$ walk to school. Of the $80$ juniors, $28$ walk.' in m_['q'] and 'The group is the $50$ seniors, and $20$ of them walk' in m_['exp'], m_)
ok('FE: the spinner', any('A spinner has $5$ equal sections numbered $1$ to $5$.' in i['q'] and 'Three of the five numbers are odd' in i['exp'] for s_ in FLUENCY for i in s_['items']))
ok('FE: the two circles', any(('radius $2$ lies inside a circle with radius $5$' in i['q']) and (r'The areas are $4\pi$ and $25\pi$. The $\pi$ cancels: $\dfrac{4}{25}$.' in i['exp']) for s_ in FLUENCY for i in s_['items']))
ok('Rule 1: the complement formula, in the rule and in Step 1', PAGE.count(r'P(\text{not } A) = 1 - P(A)') + PAGE.count(r'P(\\text{not } A) = 1 - P(A)') == 2)
has('Rule 1', PLAIN, 'or subtract from $1$.')
has('links', PLAIN, 'For percents, including tables that report percents, see Percentages')
ok('links: no SAT Math sheet is named by number', not re.search(r'SAT Math \d', PAGE))
t = tables_in(EXIT[0]['q'])[0]
ok('E1: the table', [t.c('Members', 'Morning'), t.c('Members', 'Afternoon'), t.c('Guests', 'Morning'), t.c('Guests', 'Afternoon')] == [44, 66, 30, 22])
ok('E2: the choices', EXIT[1]['opts'] == ['$0.75$', '$0.9$', '$0.6$', '$0.14$'], EXIT[1]['opts'])

# exceptions: the ALLOW numbers, tied to their questions
t = tables_in(GAUNTLET[6]['stem'])[0]
ok('G7: the total named in the common mistake', ('which gives $%d$' % (t.c('Model X', 'Black') + CTX['G7']['k'])) in GAUNTLET[6]['trap'] and ('$k = %d - %d$' % (t.c('Model X', 'Black') + CTX['G7']['k'], t.c('Model X', 'Black'))) in GAUNTLET[6]['trap'])
t = tables_in(CHALLENGE[2]['stem'])[0]; d_ = t.c('Urban', 'Owns a bike') - t.c('Rural', 'Owns a bike')
ok('C3: the difference of the two cells', ('the difference of the two cells is $%.2f$' % d_) in CHALLENGE[2]['sol'] and ('Entering $%.2f$' % d_) in CHALLENGE[2]['trap'])
N = nums(FLUENCY[0]['items'][2]['q'])
ok('FA3: the explanation lists the multiples', 'The multiples are $' + '$, $'.join(str(k) for k in range(int(N[2]), int(N[1]) - 7, int(N[2]))) + '$ and $48$. That is $6$ outcomes' in FLUENCY[0]['items'][2]['exp']
   and len(range(int(N[2]), int(N[1]) + 1, int(N[2]))) == 6 and max(range(int(N[2]), int(N[1]) + 1, int(N[2]))) == 48, N)
ok('FD3: uses the count from the item before it', '$30 - %d = %d$' % (WANT['FD2'], 30 - WANT['FD2']) in FLUENCY[3]['items'][2]['exp'])
N = nums(CHALLENGE[1]['stem']); both = N[1] + N[2] - (N[0] - N[3])
ok('C2: the overlap', ('so $%d$ students study both' % both) in CHALLENGE[1]['sol'] and ('$%d - %d = %d$ students' % (N[0], N[3], N[0] - N[3])) in CHALLENGE[1]['sol']
   and ('$%d + %d - \\text{both} = %d$' % (N[1], N[2], N[0] - N[3])) in CHALLENGE[1]['sol'] and ('Dividing $%d$ by $%d$' % (both, N[0])) in CHALLENGE[1]['trap'], both)
N = nums(STEPS[4]['prob'])
ok('S5: the group sizes', ('Then there are $%d$ adults and $%d$ children' % (N[0] * 20, 20 - N[0] * 20)) in STEPS[4]['sol'])
N = nums(GAUNTLET[10]['stem'])
ok('G11: the group sizes', ('Then $%d$ are local and $%d$ are not' % (N[0] * 24, 24 - N[0] * 24)) in GAUNTLET[10]['sol'])
N = nums(CHALLENGE[4]['stem'])
ok('C5: the group sizes', ('gives $%d$ in grade 11 and $%d$ in grade 12' % (F(N[0], N[0] + N[1]) * 20, F(N[1], N[0] + N[1]) * 20)) in CHALLENGE[4]['sol'])
ok('G10: the column name in the common mistake', 'includes more than $8$' in GAUNTLET[9]['trap'] and 'More than 8' in tables_in(GAUNTLET[9]['stem'])[0].cols)
ok('S6m: three flips', nums(STEPS[5]['micro']['q'])[0] == 3 and STEPS[5]['micro']['exp'].count('\\dfrac{1}{2}') == 3)
ok('S6: the with-replacement product in the common mistake', sp.Rational(6, 15) ** 2 == sp.Rational(4, 25) and r'\dfrac{4}{25}' in STEPS[5]['trap'])

# ---------------------------------------------------------------- layers 3 and 4: arithmetic and loose numbers
for L, qtext, answers, extra in units:
    known = known_of(qtext, extra)
    if L in WANT and not isinstance(WANT[L], list):
        pass
    # choices and accepted answers are printed with the question
    has_table = bool(tables_in(qtext)) or bool(extra)
    check_unit(L + ' question', qtext, known, CTX.get(L))
    carry = set()
    for tx in answers:
        carry |= check_unit(L, tx, known | CHOICES.get(L, set()), CTX.get(L), allow=ALLOW.get(L, []), carry=carry, steps=not has_table)

# ---------------------------------------------------------------- layer 5: the rules tab
RT = tables_in(RULES_HTML)
elect = RT[0]
ok('rules: the elective table is printed four times, the same each time', all(RT[i].raw == elect.raw for i in (1, 2, 4)) and len(RT) == 6, len(RT))
plant, lang = RT[3], RT[5]
ok('rule 3: the first highlighted table marks the Juniors row and the Juniors-Music cell', RT[1].hot == ['63'] and RT[1].grp == ['42', '35', '140'], (RT[1].hot, RT[1].grp))
ok('rule 3: the second highlighted table marks the Music column', RT[2].hot == ['63'] and RT[2].grp == ['57', '120'], (RT[2].hot, RT[2].grp))
ok('rule 4: the table marks the Juniors row and the Music column', RT[4].hot == ['63'] and sorted(RT[4].grp) == sorted(['42', '35', '140', '57', '120']))
e = elect
J, S_, G = e.r('Juniors'), e.r('Seniors'), e.g
jm, sm, mu, art, th = e.c('Juniors', 'Music'), e.c('Seniors', 'Music'), e.k('Music'), e.k('Art'), e.k('Theater')
either = J + mu - jm


def dec(fr):
    return ('%.4f' % float(fr)).rstrip('0').rstrip('.')


def low(n, d):
    f = F(int(n), int(d)); return r'\dfrac{%d}{%d}' % (f.numerator, f.denominator)


FACTS = [
    r'each of the $%d$ juniors and seniors' % G,
    r'$%d$ students are juniors and take Music' % jm,
    r'$%d$ students are juniors, whatever' % J,
    r'$%d$ students take Music, whatever' % mu,
    r'$%d$ students in all' % G,
    r'The whole is $%d$ when' % G,
    r'One of the $%d$ students is selected at random. $P(\text{junior}) = \dfrac{%d}{%d}$, which is $%s$' % (G, J, G, dec(F(J, G))),
    r'$P(\text{senior and Music}) = \dfrac{%d}{%d}$' % (sm, G),
    r'$%d - %d = %d$. You can also add the other two column totals: $%d + %d = %d$' % (G, art, G - art, mu, th, mu + th),
    r'showed $%d$, a blank and $%d$ with a total of $%d$, the blank would be $%d - %d - %d = %d$' % (e.c('Juniors', 'Art'), e.c('Juniors', 'Theater'), J, J, e.c('Juniors', 'Art'), e.c('Juniors', 'Theater'), jm),
    r'Given a junior: use the Juniors row. $\dfrac{%d}{%d}$' % (jm, J),
    r'Given Music: use the Music column. $\dfrac{%d}{%d}$' % (jm, mu),
    r'A junior is selected at random. $P(\text{Music}) = \dfrac{%d}{%d}$, which is $%s$. The group is the $%d$ juniors' % (jm, J, dec(F(jm, J)), J),
    r'$P(\text{junior}) = \dfrac{%d}{%d}$, which is $%s$. The group is the $%d$ Music students' % (jm, mu, dec(F(jm, mu)), mu),
    r'what fraction take Theater? $\dfrac{%d}{%d}$, which is $%s$' % (e.c('Seniors', 'Theater'), S_, low(e.c('Seniors', 'Theater'), S_)),
    r'given that it grew in sun, is $\dfrac{%.2f}{%.2f}$, which is $%s$' % (plant.c('Sun', 'Flowered'), plant.r('Sun'), dec(plant.c('Sun', 'Flowered') / plant.r('Sun'))),
    r'given that it flowered, is $\dfrac{%.2f}{%.2f}$, which is $%s$' % (plant.c('Sun', 'Flowered'), plant.k('Flowered'), dec(plant.c('Sun', 'Flowered') / plant.k('Flowered'))),
    r'A fraction such as $\dfrac{%d}{%d}$ can be typed' % (jm, J),
    r'The Juniors row has $%d$ students and the Music column has $%d$. The cell with $%d$ is in both, so the count is $%d + %d - %d = %d$. $P(\text{junior or Music}) = \dfrac{%d}{%d}$, which is $%s$' % (J, mu, jm, J, mu, jm, either, either, G, dec(F(either, G))),
    r'$%d$ juniors who do not take Music, $%d$ juniors who take Music, and $%d$ Music students who are not juniors. $%d + %d + %d = %d$' % (J - jm, jm, mu - jm, J - jm, jm, mu - jm, either),
    r'$%d - %d = %d$. In the table they are the seniors in Art and Theater: $%d + %d = %d$' % (G, either, G - either, e.c('Seniors', 'Art'), e.c('Seniors', 'Theater'), G - either),
    r'chooses from the $%d$ juniors, not from all $%d$ students. $P(\text{Music})$ for a junior is $\dfrac{%d}{%d}$, not $\dfrac{%d}{%d}$' % (J, G, jm, J, jm, G),
    r'what fraction take Music?” is $\dfrac{%d}{%d}$. “Of the Music students, what fraction are juniors?” is $\dfrac{%d}{%d}$' % (jm, J, jm, mu),
    r'$%d + %d = %d$ is more than the $%d$ students in the school, so something was counted twice. Subtract the $%d$ students who are in both: $%d$' % (J, mu, J + mu, G, jm, either),
    r'the cell over the grand total, $\dfrac{%d}{%d}$. Multiplying $\dfrac{%d}{%d}$ by $\dfrac{%d}{%d}$' % (sm, G, S_, G, mu, G),
]
ok('mistake 4: grade and elective are not independent in the table', F(S_, G) * F(mu, G) != F(sm, G))
L_ = lang
tot = L_.g
FACTS += [
    r'Use a total of $%d$. Spanish: $%d$. French: $%d$. Sophomores: $%d$. Juniors: $%d$. Juniors in French: $%d \div 3 = %d$' % (tot, L_.k('Spanish'), L_.k('French'), L_.r('Sophomores'), L_.r('Juniors'), L_.k('French'), L_.c('Juniors', 'French')),
    r'$%d - %d = %d$, then $%d - %d = %d$, then $%d - %d = %d$. The answer is $\dfrac{%d}{%d}$, which is $%s$' % (
        L_.k('French'), L_.c('Juniors', 'French'), L_.c('Sophomores', 'French'), L_.r('Sophomores'), L_.c('Sophomores', 'French'), L_.c('Sophomores', 'Spanish'),
        L_.k('Spanish'), L_.c('Sophomores', 'Spanish'), L_.c('Juniors', 'Spanish'), L_.c('Sophomores', 'Spanish'), L_.r('Sophomores'), low(L_.c('Sophomores', 'Spanish'), L_.r('Sophomores'))),
    r'A total of $%d$ would double each cell, and $\dfrac{%d}{%d}$ is also $%s$' % (2 * tot, 2 * L_.c('Sophomores', 'Spanish'), 2 * L_.r('Sophomores'), low(L_.c('Sophomores', 'Spanish'), L_.r('Sophomores'))),
]
# Rule 5, Example A states the fractions that the table has to satisfy
r5 = RULE_BLOCKS[4]
ok('rule 5: 5/8 take Spanish', r'$\dfrac{5}{8}$ of the students take Spanish' in r5 and F(L_.k('Spanish'), tot) == F(5, 8))
ok('rule 5: 7/10 are sophomores', r'$\dfrac{7}{10}$ of the students are sophomores' in r5 and F(L_.r('Sophomores'), tot) == F(7, 10))
ok('rule 5: 1/3 of the French students are juniors', r'$\dfrac{1}{3}$ of the French students are juniors' in r5 and F(L_.c('Juniors', 'French'), L_.k('French')) == F(1, 3))
ok('rule 5: denominators 8 and 10 suggest 40', r'denominators $8$ and $10$ suggest $40$' in r5 and tot == 40 and tot % 8 == 0 and tot % 10 == 0)
# Rule 1: the playlist and the integers
FACTS += [
    r'A playlist has $32$ songs: $12$ pop, $14$ rock and $6$ jazz. One song plays at random. $P(\text{rock}) = \dfrac{14}{32}$, which is $\dfrac{7}{16}$',
    r'$P(\text{not jazz}) = 1 - \dfrac{6}{32}$, which is $\dfrac{26}{32}$. In lowest terms that is $\dfrac{13}{16}$. You get the same result by counting: $12 + 14 = 26$ songs are not jazz',
    r'One integer from $1$ to $30$ is chosen at random. The multiples of $4$ are $%s$ and $28$. That is $%d$ outcomes, so the probability is $\dfrac{%d}{30}$' % ('$, $'.join(str(k) for k in range(4, 28, 4)), len(range(4, 31, 4)), len(range(4, 31, 4))),
    r'such as $\dfrac{14}{32}$, so that you can see',
    r'$\dfrac{7}{8} = 0.875$, which is $87.5\%$',
    # Rule 6: the tiles
    r'A bag holds $4$ green tiles and $8$ purple tiles',
    r'The probability of heads and a number greater than $4$ is $\dfrac{1}{2} \cdot \dfrac{2}{6}$, which is $\dfrac{1}{6}$',
    r'$P(\text{both green}) = \dfrac{4}{12} \cdot \dfrac{4}{12}$, which is $\dfrac{1}{9}$',
    r'$P(\text{both green}) = \dfrac{4}{12} \cdot \dfrac{3}{11}$, which is $\dfrac{1}{11}$. After one green tile is drawn, $3$ of the remaining $11$ tiles are green',
    r'Green then purple is $\dfrac{4}{12} \cdot \dfrac{8}{11}$, which is $\dfrac{8}{33}$. Purple then green is $\dfrac{8}{12} \cdot \dfrac{4}{11}$, which is also $\dfrac{8}{33}$. The sum is $\dfrac{16}{33}$',
    r'For two green tiles from $4$ green and $8$ purple, the second fraction is $\dfrac{3}{11}$, not $\dfrac{4}{12}$',
    # Rule 7
    r'A rectangle is $12$ by $8$, and a square with side $4$ lies inside it. The areas are $96$ and $16$.',
    r'with probability $\dfrac{16}{96}$, which is $\dfrac{1}{6}$',
    r'A circle with radius $3$ lies inside a circle with radius $6$. The areas are $9\pi$ and $36\pi$',
    r'is $\dfrac{9\pi}{36\pi}$, which is $\dfrac{1}{4}$',
    r'A circle with radius $3$ inside a circle with radius $6$ covers $\dfrac{9}{36}$ of the area, which is $\dfrac{1}{4}$. The ratio of the radii, $\dfrac{1}{2}$, is not the probability',
    r'if $P(A) = 0.4$, $P(B) = 0.5$ and $P(A \text{ and } B) = 0.2$, then $P(A \text{ or } B) = 0.4 + 0.5 - 0.2$, which is $0.7$',
]
ok('rule 1: the playlist adds up and the fractions follow', 12 + 14 + 6 == 32 and F(14, 32) == F(7, 16) and 1 - F(6, 32) == F(13, 16))
ok('rule 6: the tile arithmetic', F(4, 12) * F(3, 11) == F(1, 11) and F(4, 12) * F(8, 11) * 2 == F(16, 33) and F(4, 12) ** 2 == F(1, 9) and 4 + 8 == 12)
ok('rule 7: the areas', 12 * 8 == 96 and 4 * 4 == 16 and F(16, 96) == F(1, 6) and F(3 ** 2, 6 ** 2) == F(1, 4) and F(3, 6) == F(1, 2))
RULES_FLAT = re.sub(r'<span class="nw">(.*?)</span>', r'\1', RULES_HTML)
for f in FACTS:
    ok('rules tab says: ' + f[:70], f in RULES_FLAT)
# arithmetic inside every rule and common mistake (their loose numbers are covered by FACTS above)
rule_known = elect.numbers() | plant.numbers() | lang.numbers()
for i, blk in enumerate(RULE_BLOCKS):
    check_unit('R%d' % (i + 1), re.sub(r'<p class="tw-cap">', ' ', blk), set(), None, allow=[]) if False else None
for i, blk in enumerate(RULE_BLOCKS + MISTAKES):
    plain = strip_tags(blk)
    lab = ('R%d' % (i + 1)) if i < len(RULE_BLOCKS) else ('M%d' % (i + 1 - len(RULE_BLOCKS)))
    for m in MATH_RE.finditer(plain):
        tex = m.group(1) or m.group(2)
        parts = re.split(r'(?<![<>\\])=', tex)
        vals = [v for v in (to_expr(p) for p in parts) if v is not None]
        if len(vals) >= 2:
            ok(lab + ': ' + tex, all(sp.simplify(vals[0] - v) == 0 for v in vals[1:]))
    for m in re.finditer(r'\$([^$]+)\$,? which is (also |about )?\$([^$]+)\$', plain):
        x = [v for v in (to_expr(p) for p in re.split(r'(?<![<>\\])=', m.group(1))) if v is not None]
        y = to_expr(m.group(3))
        if x and y is not None:
            ok(lab + ': ' + m.group(0)[:60], close(x[-1], y, m.group(2) == 'about '))
GENERAL = [
    r'a probability is between $0$ and $1$. A value of $0$ means the event cannot happen, and $1$ means it is certain',
    r'$P(\text{not } A) = 1 - P(A)$',
    r'so the corner is $1.00$',
    r'then $P(A \text{ and } B) = 0$ and the two probabilities add',
    r'Neither is the complement: $1 - P(A \text{ or } B)$',
    r'“$\dfrac{1}{3}$ of the French students” means $\dfrac{1}{3}$ of the French total, not of the whole group',
    r'One of the $%d$ students is selected at random. The Juniors row has' % G,
    r'circle: $\pi r^2$',
    r'use the complement: $1 - P(\text{inside})$',
    r'$P(A \text{ or } B)$ $= P(A) + P(B)$ $- P(A \text{ and } B)$',
    r'$P(A \text{ and } B) = P(A) \cdot P(B)$ when one event does not affect the other',
    r'SAT-Math-5-Ratios-Rates-Proportions.html" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">Ratios, Rates and Proportions</a>',
]
for g in GENERAL:
    ok('rules tab says: ' + g[:70], g in RULES_FLAT)
tags = [re.sub(r'<[^>]+>', '', t).replace('&#9733;', '').strip() for t in re.findall(r'<span class="rtag">(.*?)</span><span class="rname">', RULES_HTML)]
ok('rule and common mistake numbers run 1 to 7', tags == ['Rule %d' % i for i in range(1, 8)] + ['Common mistake %d' % i for i in range(1, 8)], tags)
ok('exit card links name the sheets they open', 'SAT-Math-5-Ratios-Rates-Proportions.html" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">Ratios, Rates and Proportions &#8594;' in PAGE
   and 'SAT-Math-6-Percentages.html" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">Percentages &#8594;' in PAGE
   and PAGE.count('Ready for the next topic?') == 1
   and 'Ready for the next topic? Continue the series with <a href="' + B.NEXT_URL + '" ' + B.A_STYLE + '>' + B.NEXT_TITLE + ' &#8594;</a></p>\n        </div>' in PAGE
   and (B.NEXT_URL, B.NEXT_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html', 'Radical and Rational Equations')
   and 'SAT-Desmos-1-Core-Moves.html" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">SAT Desmos 1: Core Moves &#8594;' in PAGE)
for i, s_ in enumerate(STEPS):
    labs = [int(x) for x in re.findall(r'<strong>Step (\d+):', s_['sol'])]
    ok('step %d: the solution steps are numbered in order' % (i + 1), labs == list(range(1, len(labs) + 1)) and len(labs) >= 2, labs)
    ok('step %d: a Given line opens the solution' % (i + 1), s_['sol'].startswith('<strong>Given:</strong>'))
ok('seven rules and seven common mistakes', len(RULE_BLOCKS) == 7 and len(MISTAKES) == 7, (len(RULE_BLOCKS), len(MISTAKES)))

# ---------------------------------------------------------------- layer 6: figures


def fig_texts(name):
    return re.findall(r'<text[^>]*>(.*?)</text>', FIGS[name]['svg'])


def circles(name):
    return [(float(a), float(b), float(c)) for a, b, c in re.findall(r'<circle class="(?:reg|hot|ln)" cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', FIGS[name]['svg'])]


ok('five figures', sorted(FIGS) == ['c6', 'r_rect', 'r_rings', 'r_venn', 's7'], sorted(FIGS))
ok('venn: the four counts follow from the table', fig_texts('r_venn') == ['Juniors', 'Music', str(J - jm), str(jm), str(mu - jm), 'neither: %d' % (G - either)], fig_texts('r_venn'))
ok('r_rect: labels 12, 8, 4', fig_texts('r_rect') == ['12', '8', '4'])
rects = [tuple(float(v) for v in r) for r in re.findall(r'<rect class="(?:reg|hot)" x="[\d.]+" y="[\d.]+" width="([\d.]+)" height="([\d.]+)"', FIGS['r_rect']['svg'])]
ok('r_rect: drawn to scale', len(rects) == 2 and rects[0][0] / rects[0][1] == 12 / 8 and rects[1][0] == rects[1][1] and rects[0][0] / rects[1][0] == 12 / 4, rects)


def rings_ok(name, radii, shaded):
    cs = circles(name)
    rs = sorted(set(c[2] for c in cs))
    ok(name + ': radius labels', sorted(fig_texts(name), key=int) == [str(r) for r in radii], fig_texts(name))
    ok(name + ': circles drawn to scale', len(rs) == len(radii) and all(abs(rs[i] / rs[-1] - radii[i] / radii[-1]) < 1e-9 for i in range(len(radii))), rs)
    ok(name + ': one center', len(set((c[0], c[1]) for c in cs)) == 1)
    svg = FIGS[name]['svg']
    if shaded == 0:
        m = re.search(r'<circle class="hot" cx="[\d.]+" cy="[\d.]+" r="([\d.]+)"', svg)
        ok(name + ': the inner circle is the shaded one', m and float(m.group(1)) == rs[0])
    else:
        m = re.search(r'<path class="hot" fill-rule="evenodd" d="M[\d.]+,[\d.]+ a([\d.]+),.*? M[\d.]+,[\d.]+ a([\d.]+),', svg)
        ok(name + ': the shaded ring lies between the right two circles', m and float(m.group(1)) == rs[shaded] and float(m.group(2)) == rs[shaded - 1], m and m.groups())


rings_ok('r_rings', [3, 6], 0)
N = nums(STEPS[6]['prob']); rings_ok('s7', sorted(int(x) for x in N[:2]), 1)
ok('s7: the step shows its figure and says the center circle is unshaded', STEPS[6].get('fig') == 's7' and 'unshaded circle at its center' in STEPS[6]['prob'] and 'shaded ring' in STEPS[6]['prob'])
N = nums(CHALLENGE[5]['stem']); rings_ok('c6', [int(x) for x in N[:3]], 1)
ok('c6: the question shows its figure', CHALLENGE[5].get('fig') == 'c6')
for name in FIGS:
    alt = re.search(r'aria-label="(.*?)"', FIGS[name]['svg']).group(1)
    labels = [x for t in fig_texts(name) for x in re.findall(r'\d+', t)]
    ok(name + ': the alt text names every number in the figure', all(re.search(r'\b' + x + r'\b', alt) for x in labels), alt)
ok('figure slots on the rules tab', re.findall(r'data-fig="(\w+)"', RULES_HTML) == ['r_venn', 'r_rect', 'r_rings'])

# ---------------------------------------------------------------- layer 7: structure
names = [re.sub(r'<[^>]+>', '', re.search(r'<span class="rname">(.*?)</span>', b).group(1)) for b in RULE_BLOCKS]
stars = ['class="ref-rule ess"' in b for b in RULE_BLOCKS]
for i, s in enumerate(STEPS):
    ok('step %d is named for rule %d' % (i + 1, i + 1), htmllib.unescape(s['name']) == 'Rule %d: %s' % (i + 1, htmllib.unescape(names[i])), s['name'])
    ok('step %d star matches rule %d' % (i + 1, i + 1), s['ess'] == stars[i])
ok('rules 1 to 4 are starred, 5 to 7 are not', stars == [True] * 4 + [False] * 3, stars)
ok('last starred step index', B.LAST_STARRED_STEP_INDEX == max(i for i, s in enumerate(STEPS) if s['ess']))
ok('counts', (len(STEPS), sum(len(s['items']) for s in FLUENCY), len(GAUNTLET), len(CHALLENGE), len(EXIT)) == (7, 26, 12, 6, 3))
ok('practice: twelve questions, seven with a table', sum(1 for p in GAUNTLET if tables_in(p['stem'])) == 7 and 'Twelve SAT-style questions' in PAGE and 'Seven of them are built on a two-way table' in PAGE)
ok('challenge intro says six', 'These six questions' in PAGE and len(CHALLENGE) == 6)
ok('skill practice: sections A to D use starred rules', 'Sections A to D use the starred rules, and section E covers the unstarred ones' in PAGE and [s['sec'][0] for s in FLUENCY] == list('ABCDE'))
for i, p in enumerate(GAUNTLET + CHALLENGE):
    ok('question %d: a Given line opens the solution' % (i + 1), p['sol'].startswith('<strong>Given:</strong>'))
    for d in p.get('desmos', []):
        v = to_expr(d.replace('*', '\\cdot '))
        L = ('G%d' % (i + 1)) if i < len(GAUNTLET) else ('C%d' % (i + 1 - len(GAUNTLET)))
        ok(L + ': the Desmos line ' + d + ' gives the answer', v is not None and sp.simplify(v - sp.nsimplify(WANT[L])) == 0, str(v))
badges = re.findall(r'<div class="ref-rule-line">.*?</div>', RULES_HTML, flags=re.S)
ok('Desmos badges on rules 3 and 6 only, pointing at Desmos 1 Move 1',
   ['dz-badge' in b for b in badges[:7]] == [False, False, True, False, False, True, False] and RULES_HTML.count('SAT-Desmos-1-Core-Moves.html#move-1') == 2)
ok('no em dash', chr(8212) not in PAGE)
ok('difficulty order', [p['diff'] for p in GAUNTLET] == ['Easy'] * 3 + ['Medium'] * 6 + ['Medium-hard'] * 3)

# fingerprints
def fp(o):
    return hashlib.sha1(json.dumps(o, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:10]


PRINTS = {'rules': fp(RULES_HTML), 'steps': fp(STEPS), 'fluency': fp(FLUENCY), 'gauntlet': fp(GAUNTLET), 'challenge': fp(CHALLENGE), 'exit': fp(EXIT), 'figs': fp(FIGS),
          'keys': fp([[p.get('correct'), p.get('accept')] for p in GAUNTLET + CHALLENGE] + [e['correct'] for e in EXIT])}
FINGERPRINTS = {"rules": "fe80dd5ad6", "steps": "24fd4166da", "fluency": "fe2e1b2a34", "gauntlet": "b45932d0f3", "challenge": "09bea6eb21", "exit": "f812c57fa6", "figs": "e45196b9d7", "keys": "9759676df1"}
if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = ' + json.dumps(PRINTS))
elif not os.environ.get('VERIFY_NO_FINGERPRINTS'):
    for k, v in PRINTS.items():
        ok('fingerprint of ' + k + ' (run with --fingerprints after a deliberate change, then recheck by hand)', FINGERPRINTS.get(k) == v, v)

for f in fails:
    print('FAIL', f)
print('%d checks, %d failed' % (n_checks, len(fails)))
sys.exit(1 if fails else 0)
