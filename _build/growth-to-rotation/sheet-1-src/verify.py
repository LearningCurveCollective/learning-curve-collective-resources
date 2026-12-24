#!/usr/bin/env python3
"""Answer checker for Growth to Rotation 1.

Usage: python3 -B verify.py            check everything; exit code 1 if anything fails
       python3 -B verify.py --pin      after reviewing changed text by hand: record the fingerprints of every
                                       piece of text on the sheet, with a number or not (reviewed_text.txt)
       python3 -B verify.py --identities   after reading them: record the formulas with letters that hold as identities
       python3 -B verify.py --forms        after reading them: record the standard forms and how often each appears
       GR1_PINS=0 python3 -B verify.py check by computation only (what the planted-error tests use)
       GR1_DUMP=file                   also write every piece of text as "label<TAB>text" (the text that T() searches)

What it reads: the generated parts (start.html, tab1.html to tab5.html, summary.html, practice.html, fc_data.txt)
and content_data.py. Run assemble.py first.

What it checks, none of it with the helpers that printed the numbers (gr1.py and build_parts.py are not imported for values):
  1. Every formula on the sheet is read by a small LaTeX reader (section 2). Each chain of "=", "\\approx", "<", ">"
     whose sides are plain numbers is recomputed with 60 digits: "=" must be exact, and "\\approx" a correct rounding.
  2. "..., about $x$" after a formula must be a correct rounding of that formula's value.
  3. Every question box: its stored answer is recomputed from an expression typed here from the question (ASK_KEY),
     its tolerance must match the number of decimal places asked for, and the answer shown must be the same number.
  4. Every drill item and every numeric quiz option, the same way (DRILL_KEY, QUIZ_KEY).
  5. Proof Builder: the accepted orders are exactly the orders that the dependency table allows.
  6. Structure: theorem numbers and where each is stated, a proof directly under each theorem and starting with
     "The plan", the order of the parts of each tab, links between tabs, counts stated in the text.
  7. Sentences tied to a computed condition (T, section 8).
  8. Fingerprints: any piece of text with a number in it must be unchanged since it was last reviewed (--pin).
  9. The proof kit: assemble.py hands every static part to the kit shared with the Number Theory series, which stacks
     each Key, turns each citation of a theorem into a link that shows the statement, and stacks long chains of
     equalities. The sources checked above keep their plain form. check_kit runs the same layout on them: every
     citation must find its theorem, and the counts of what was stacked and linked must be the reviewed ones.
"""
import hashlib, html, itertools, json, os, re, sys
from decimal import Decimal, ROUND_HALF_UP
import mpmath

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
mp = mpmath.mp.clone(); mp.dps = 60
mpf = mp.mpf
HTML_PARTS = ['start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5', 'summary', 'practice']
DOLLAR_SPAN = '<span class="tex2jax_ignore">&#36;</span>'
PIN_FILE = os.path.join(HERE, 'reviewed_text.txt')

# The proof kit lives in the shell folder of the Number Theory series (../../number-theory/shell in the library,
# ../../number-theory/_build in the project files). PROOFKIT_DIR names it when the sources are checked elsewhere.
SHELL = next(p for p in (os.path.join(HERE, '..', n) for n in ('shell', 'build', '_build')) if os.path.isfile(os.path.join(p, 'head.html')))
KIT_DIR = os.environ.get('PROOFKIT_DIR') or next(p for p in [SHELL] + [os.path.join(HERE, '..', '..', 'number-theory', n) for n in ('shell', 'build', '_build')]
                                                 if os.path.isfile(os.path.join(p, 'proofkit.py')))
sys.path.insert(1, KIT_DIR)
import proofkit
KIT_PARTS = tuple(n + '.html' for n in HTML_PARTS)
# What the layout does on this sheet, as last read through. When a number changes, read the new layout
# (python3 verify.py --kit), look at the page, and then update the number here.
KIT_COUNTS = {'keys': 15,
              'key rows': 52,
              'key notes': 4,
              'keys left as sentences': 0,
              'links': 49,
              'links to other sheets': 0,
              'citations left as text': 21,
              'statements stored': 0,
              'chains stacked': 2}
def check_kit(src, F):
    problems, counts = proofkit.verify_page(HERE, SHELL, sheet=1, parts=KIT_PARTS, texts=src, chain_parts=KIT_PARTS[1:6])
    for msg in problems[:6]: F('proof kit: ' + msg)
    for k in sorted(set(KIT_COUNTS) | set(counts)):
        if KIT_COUNTS.get(k) != counts.get(k): F('proof kit: %s is now %s, and %s was reviewed (verify.py --kit prints the layout)' % (k, counts.get(k), KIT_COUNTS.get(k)))
    return counts

# ───────────────────────── 1. sources and units ─────────────────────────
def rd(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()

def load_sources():
    """The texts that are checked, by name. content.json is content_data.py after its numbers were filled in."""
    src = {n + '.html': rd(n + '.html') for n in HTML_PARTS}
    src['fc_data.txt'] = rd('fc_data.txt')
    import content_data as C
    src['content.json'] = json.dumps({'QUIZ': C.QUIZ, 'DRILL': C.DRILL, 'DRILL_HINT': C.DRILL_HINT, 'PROOFS': C.PROOFS,
                                      'PROOF_DEPS': C.PROOF_DEPS, 'CHECKLIST': C.CHECKLIST, 'FC_TOPICS': C.FC_TOPICS, 'FC_TOPIC': C.FC_TOPIC},
                                     ensure_ascii=False, indent=1)
    return src

INLINE_TAGS = r'strong|b|em|i|sup|sub|a|span|tspan|u|code|small|label'
_unit_cache = {}
def html_units(name, text):
    """The pieces of visible text of an HTML part: one per block (paragraph, cell, list item, figure label, ...)."""
    key = (name, text)
    if key not in _unit_cache:
        t = re.sub(r'<!--.*?-->', ' ', text, flags=re.S)
        t = t.replace(DOLLAR_SPAN, '\u00a4')
        t = re.sub(r'<span class="(?:ask-q|ask-ok|ask-no|v|qp-q)"', '\x00<span', t)
        t = re.sub(r'<br\s*/?>', ' ', t)
        t = re.sub(r'</?(?:%s)\b[^>]*>' % INLINE_TAGS, '', t)
        t = re.sub(r'<[^>]+>', '\x00', t)
        units = [html.unescape(' '.join(u.split())) for u in t.split('\x00')]
        _unit_cache[key] = [('%s#%d' % (name, i), u) for i, u in enumerate(u for u in units if u)]
        if len(_unit_cache) > 400: _unit_cache.pop(next(iter(_unit_cache)))
    return _unit_cache[key]

def clean(s):
    """Text from the data file or a flashcard, as a unit: tags out, entities read."""
    s = s.replace(DOLLAR_SPAN, '\u00a4')
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(' '.join(s.split()))

def content_units(data):
    out = []
    def walk(path, obj):
        if isinstance(obj, str): out.append((path, clean(obj)))
        elif isinstance(obj, list): [walk('%s[%d]' % (path, i), x) for i, x in enumerate(obj)]
        elif isinstance(obj, dict): [walk('%s.%s' % (path, k), v) for k, v in obj.items()]
    for k in ('QUIZ', 'DRILL', 'DRILL_HINT', 'PROOFS', 'CHECKLIST', 'FC_TOPIC'):
        walk('content:' + k, data[k])
    return out

def fc_cards(text):
    cards = []
    for i, raw in enumerate(text.strip().split('\n---\n')):
        parts = [p.strip() for p in raw.split('|||')]
        cards.append((i, parts))
    return cards

def all_units(src, data):
    units = []
    for n in HTML_PARTS:
        units += html_units(n + '.html', src[n + '.html'])
    units += content_units(data)
    for i, parts in fc_cards(src['fc_data.txt']):
        for j, p in enumerate(parts[1:3]):
            units.append(('fc#%d.%s' % (i, 'front' if j == 0 else 'back'), clean(p)))
    return units

# ───────────────────────── 2. a reader for the numeric LaTeX on this sheet ─────────────────────────
class Uneval(Exception):
    """This side of a formula is not a plain number (it has a letter, dots, a limit ...)."""

TOKEN = re.compile(r'(\d+(?:\{,\}\d{3})+(?:\.\d+)?|\d+\.\d+|\d+|\.\d+)|\\([a-zA-Z]+)|\\(.)|(\S)', re.S)
DROP_CMD = {'left', 'right', 'big', 'Big', 'bigl', 'bigr', 'Bigl', 'Bigr', 'displaystyle', 'textstyle', 'limits', 'nolimits'}
RENAME = {'dfrac': 'frac', 'tfrac': 'frac', 'dbinom': 'binom', 'tbinom': 'binom', 'leq': 'le', 'geq': 'ge', 'neq': 'ne', 'lt': '<', 'gt': '>'}
REL_CMD = {'approx': '~', 'le': 'le', 'ge': 'ge', 'ne': 'ne', 'to': 'to', 'equiv': 'eqv', 'sim': 'sim', 'rightarrow': 'to', 'Rightarrow': 'to', 'mapsto': 'to'}
SEP_CMD = {'quad', 'qquad'}

def strip_wrappers(tex):
    """\\boxed{X} becomes X, and an aligned block loses its frame, so that relations inside are at the top level."""
    tex = re.sub(r'\\(begin|end)\{[a-z*]+\}', ' ', tex)
    while True:
        m = re.search(r'\\boxed\s*\{', tex)
        if not m: return tex
        depth, i = 1, m.end()
        while depth:
            if tex[i] == '{': depth += 1
            elif tex[i] == '}': depth -= 1
            i += 1
        tex = tex[:m.start()] + tex[m.end():i - 1] + tex[i:]

def tokenize(tex):
    out = []
    for m in TOKEN.finditer(strip_wrappers(tex)):
        if m.group(1): out.append(('num', m.group(1).replace('{,}', '')))
        elif m.group(2):
            c = RENAME.get(m.group(2), m.group(2))
            if c in DROP_CMD: continue
            out.append(('ch', c) if c in '<>' else ('cmd', c))
        elif m.group(3):
            if m.group(3) in ',;:! ': continue            # spacing: \, \; \: \! and "\ "
            out.append(('sym', m.group(3)))                # \% \{ \} \\ ...
        else: out.append(('ch', m.group(4)))
    return out

def split_statements(toks):
    """A formula as a list of statements; a statement is a list of sides with the relations between them."""
    stmts, sides, rels, cur, depth, i = [], [], [], [], 0, 0
    def close_stmt():
        nonlocal sides, rels, cur
        sides.append(cur)
        if any(sides): stmts.append((sides, rels))
        sides, rels, cur = [], [], []
    while i < len(toks):
        t = toks[i]
        if t == ('cmd', 'text') or t == ('cmd', 'textbf') or t == ('cmd', 'mathrm'):
            # a text group ends the statement; skip the group
            j = i + 1
            if j < len(toks) and toks[j] == ('ch', '{'):
                d = 1; j += 1
                while j < len(toks) and d:
                    if toks[j] == ('ch', '{'): d += 1
                    elif toks[j] == ('ch', '}'): d -= 1
                    j += 1
            if depth == 0: close_stmt()
            i = j; continue
        if t[0] == 'ch' and t[1] in '{([': depth += 1
        elif t[0] == 'ch' and t[1] in '})]': depth -= 1
        if depth == 0:
            if (t[0] == 'cmd' and t[1] in SEP_CMD) or t in (('ch', ','), ('ch', ';'), ('sym', '\\'), ('ch', '&')):
                if t == ('ch', '&'): i += 1; continue
                if t == ('sym', '\\'):
                    # a new line of an aligned block that starts with a relation, "+", a dot or dots carries the statement on
                    j = i + 1
                    while j < len(toks) and (toks[j] == ('ch', '&') or (toks[j][0] == 'cmd' and toks[j][1] in SEP_CMD)): j += 1
                    if j < len(toks) and (toks[j] in (('ch', '='), ('ch', '<'), ('ch', '>'), ('ch', '+'), ('cmd', 'cdot'), ('cmd', 'cdots'), ('cmd', 'times')) or (toks[j][0] == 'cmd' and toks[j][1] in REL_CMD)):
                        i = j; continue
                close_stmt(); i += 1; continue
            rel = None
            if t == ('ch', '='): rel = '='
            elif t == ('ch', '<'): rel = '<'
            elif t == ('ch', '>'): rel = '>'
            elif t[0] == 'cmd' and t[1] in REL_CMD: rel = REL_CMD[t[1]]
            if rel:
                sides.append(cur); rels.append(rel); cur = []; i += 1; continue
        cur.append(t); i += 1
    close_stmt()
    return stmts

IMPLICIT = {('ch', '('), ('ch', '['), ('ch', '{'), ('cmd', 'frac'), ('cmd', 'sqrt'), ('cmd', 'ln'), ('cmd', 'log'), ('ch', 'e'), ('ch', 'L'), ('cmd', 'binom')}
VAR_LETTERS = set('abcdhkmnrstuvxyACNPT')      # letters that stand for numbers on this sheet
FUNC_LETTERS = set('fgNAyF')                   # functions when "(" or a prime follows
def trial_value(name, trial):
    """A fixed value between 0.15 and 0.85 for a letter in trial number 0, 1 or 2."""
    hx = hashlib.sha1(('%s/%d' % (name, trial)).encode()).hexdigest()
    return mpf('0.15') + mpf(int(hx[:8], 16)) / mpf(16 ** 8) * mpf('0.7')
def letter_env(trial):
    cache = {}
    def env(name):
        if name not in cache:
            if name == 'b': cache[name] = 1 + env('r')          # the growth factor is 1 + r
            elif name == 'h': cache[name] = 1 / env('n')        # a step of 1/n
            elif name == 'm': cache[name] = env('n') / env('r') # the substitution in Theorem 3
            elif name == 'k': cache[name] = mp.log(env('b'))    # the continuous rate that goes with the factor b
            else: cache[name] = trial_value(name, trial)
        return cache[name]
    return env

class Reader:
    def __init__(self, toks, env=None, fns=None): self.t, self.i, self.env, self.used, self.fns = toks, 0, env, set(), fns or {}
    def var(self, letter):
        """The value of a letter, with its subscript if it has one."""
        name = letter
        if self.peek() == ('ch', '_'):
            self.take(); tok = self.take()
            if tok == ('ch', '{'):
                sub = ''
                while self.peek() not in (None, ('ch', '}')): sub += self.take()[1]
                self.expect(('ch', '}'))
            elif tok: sub = tok[1]
            else: raise Uneval('subscript')
            name += '_' + sub
        self.used.add(name)
        return self.env(name)
    def peek(self): return self.t[self.i] if self.i < len(self.t) else None
    def take(self):
        tok = self.peek(); self.i += 1; return tok
    def expect(self, tok):
        if self.take() != tok: raise Uneval('expected %r' % (tok,))
    def expr(self):
        v = self.term()
        while True:
            tok = self.peek()
            if tok == ('ch', '+'): self.take(); v = v + self.term()
            elif tok == ('ch', '-'): self.take(); v = v - self.term()
            else: return v
    def term(self):
        v = self.unary()
        while True:
            tok = self.peek()
            if tok in (('cmd', 'cdot'), ('cmd', 'times'), ('ch', '*')): self.take(); v = v * self.unary()
            elif tok in (('cmd', 'div'), ('ch', '/')): self.take(); v = v / self.unary()
            elif tok in IMPLICIT or (self.env and tok and tok[0] == 'ch' and tok[1] in VAR_LETTERS): v = v * self.power()
            else: return v
    def unary(self):
        tok = self.peek()
        if tok == ('ch', '-'): self.take(); return -self.unary()
        if tok == ('ch', '+'): self.take(); return self.unary()
        return self.power()
    def power(self):
        base = self.atom()
        if self.peek() == ('ch', "'"): raise Uneval('a derivative')
        while self.peek() == ('ch', '!'):
            self.take()
            if base != mp.floor(base) or base < 0 or base > 60: raise Uneval('factorial')
            base = mp.factorial(base)
        if self.peek() == ('ch', '^'):
            self.take(); ex = self.script()
            if base < 0 and ex != mp.floor(ex): raise Uneval('a negative base with a fractional exponent')
            if base == 0 and ex <= 0: raise Uneval('zero to a power that is not positive')
            base = mp.power(base, ex)
        return base
    def script(self):
        tok = self.take()
        if tok == ('ch', '{'):
            v = self.expr(); self.expect(('ch', '}')); return v
        if tok and tok[0] == 'num':
            if len(tok[1]) != 1: raise SyntaxError('an exponent of more than one digit needs braces: ^%s' % tok[1])
            return mpf(tok[1])
        if tok == ('ch', 'e'): return mp.e
        if self.env and tok and tok[0] == 'ch' and tok[1] in VAR_LETTERS: self.used.add(tok[1]); return self.env(tok[1])
        raise Uneval('exponent')
    def group(self):
        self.expect(('ch', '{')); v = self.expr(); self.expect(('ch', '}')); return v
    def atom(self):
        tok = self.take()
        if tok is None: raise Uneval('end')
        if tok[0] == 'num': return mpf(tok[1])
        if tok == ('ch', '('): v = self.expr(); self.expect(('ch', ')')); return v
        if tok == ('ch', '['): v = self.expr(); self.expect(('ch', ']')); return v
        if tok == ('ch', '{'): v = self.expr(); self.expect(('ch', '}')); return v
        if tok == ('cmd', 'frac'):
            nxt = self.peek()
            if nxt and nxt[0] == 'num' and len(nxt[1]) == 2 and nxt[1].isdigit():      # \frac12
                self.take(); return mpf(nxt[1][0]) / mpf(nxt[1][1])
            a = self.group(); b = self.group(); return a / b
        if tok == ('cmd', 'binom'):
            a = self.group(); b = self.group(); return mp.binomial(a, b)
        if tok == ('cmd', 'sqrt'): return mp.sqrt(self.group())
        if tok == ('ch', 'e'): return mp.e
        if tok == ('cmd', 'ln'): return mp.log(self.fnarg())
        if tok == ('cmd', 'log'):
            base = mpf(10)
            if self.peek() == ('ch', '_'):
                self.take(); base = self.script()
            return mp.log(self.fnarg()) / mp.log(base)
        if tok == ('ch', 'L'):                         # L(a), the slope constant: ln a by Theorem 6
            if self.peek() == ('sym', '!'): self.take()
            self.expect(('ch', '(')); v = self.expr(); self.expect(('ch', ')')); return mp.log(v)
        if self.env and tok[0] == 'ch' and (tok[1] in VAR_LETTERS or tok[1] in FUNC_LETTERS):
            nxt = self.peek()
            if tok[1] in self.fns and nxt == ('ch', '('):
                self.take(); v = self.expr(); self.expect(('ch', ')')); self.used.add(tok[1] + '()'); return self.fns[tok[1]](v)
            if tok[1] in FUNC_LETTERS and nxt in (('ch', '('), ('ch', "'")): raise Uneval('a function')
            if tok[1] == 'd' and nxt and nxt[0] == 'ch' and nxt[1] in 'xt': raise Uneval('a differential')
            if tok[1] not in VAR_LETTERS: raise Uneval('a function name')
            return self.var(tok[1])
        raise Uneval('token %r' % (tok,))
    def fnarg(self):
        v = self.power()
        if v <= 0: raise Uneval('log of a number that is not positive')
        return v

def side_value(toks):
    """('lit', value, decimals, text) for a plain number, ('trunc', ...) for digits followed by dots,
    ('pct', ...) for a number with a percent sign, ('val', value) for a numeric expression, None otherwise."""
    toks = list(toks)
    while toks and toks[-1] in (('ch', '.'), ('ch', ':')): toks.pop()
    if not toks: return None
    neg = toks[0] == ('ch', '-')
    body = toks[1:] if neg else toks
    if len(body) >= 1 and body[0][0] == 'num' and (len(body) == 1 or (len(body) == 2 and body[1] in (('cmd', 'ldots'), ('cmd', 'dots'), ('cmd', 'cdots'), ('sym', '%')))):
        s = body[0][1]; d = len(s.split('.')[1]) if '.' in s else 0
        v = -mpf(s) if neg else mpf(s)
        kind = 'lit' if len(body) == 1 else 'pct' if body[1] == ('sym', '%') else 'trunc'
        return (kind, v, d, ('-' if neg else '') + s)
    r = Reader(toks)
    try:
        v = r.expr()
        if r.peek() is not None: return None
        if not mp.isfinite(v) or mp.im(v) != 0: return None
        return ('val', v)
    except Uneval:
        return None
    except (ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None

def exact(a, b):
    return abs(a - b) <= mpf(10) ** -40 * max(1, abs(a), abs(b))
def rounds_to(v, lit, d):
    """lit, a number with d decimals, is a correct rounding of v."""
    return abs(v - lit) <= mpf(5) * mpf(10) ** (-d - 1) * (1 + mpf(10) ** -30)
def truncs_to(v, lit, d):
    return lit <= abs(v) + mpf(10) ** -40 and abs(v) < lit + mpf(10) ** -d if v >= 0 else False

def combine(rels):
    s = set(rels)
    if s <= {'='}: return '='
    if s <= {'=', '~'}: return '~'
    if s <= {'=', '<', 'le'}: return '<' if '<' in s else 'le'
    if s <= {'=', '>', 'ge'}: return '>' if '>' in s else 'ge'
    if s == {'ne'} and len(rels) == 1: return 'ne'
    return None

def link_ok(a, b, rel):
    """Is "a rel b" true? a and b are side values."""
    va, vb = a[1], b[1]
    if rel == '=':
        if b[0] == 'trunc': return truncs_to(va, vb, b[2])
        if a[0] == 'trunc': return truncs_to(vb, va, a[2])
        return exact(va, vb)
    if rel == '~':
        if b[0] in ('lit', 'trunc') and a[0] in ('lit', 'trunc'):          # two decimals: the shorter rounds the longer
            return rounds_to(va, vb, b[2]) if b[2] <= a[2] else rounds_to(vb, va, a[2])
        if b[0] == 'lit': return rounds_to(va, vb, b[2])
        if a[0] == 'lit': return rounds_to(vb, va, a[2])
        return abs(va - vb) <= mpf('0.002') * max(1, abs(va), abs(vb))     # two expressions, one built from rounded numbers
    if rel == '<': return va < vb
    if rel == '>': return va > vb
    if rel == 'le': return va <= vb
    if rel == 'ge': return va >= vb
    if rel == 'ne': return not exact(va, vb)
    return True

REL_SHOW = {'=': '=', '~': 'approx', '<': '<', '>': '>', 'le': '<=', 'ge': '>=', 'ne': '!='}
_formula_cache = {}
def check_formula(tex):
    """(failures, number of checked links, last numeric value or None) for one formula."""
    if tex in _formula_cache: return _formula_cache[tex]
    fails, links, last, pure = [], 0, None, False
    try:
        stmts = split_statements(tokenize(tex))
    except SyntaxError as e:
        stmts, fails = [], [str(e)]
    for sides, rels in stmts:
        try:
            vals = [side_value(s) for s in sides]
        except SyntaxError as e:
            fails.append(str(e)); continue
        idx = [i for i, v in enumerate(vals) if v is not None and v[0] != 'pct']
        for a, b in zip(idx, idx[1:]):
            rel = combine(rels[a:b])
            if rel is None: continue
            links += 1
            if not link_ok(vals[a], vals[b], rel):
                fails.append('false: %s %s %s' % (mp.nstr(vals[a][1], 12), REL_SHOW[rel], mp.nstr(vals[b][1], 12)))
        if idx: last = vals[idx[-1]]; pure = len(idx) == len(vals)
    _formula_cache[tex] = (fails, links, last, pure)
    return _formula_cache[tex]

def side_sub(toks, trial):
    """(value, letters used) of one side with the trial values for its letters, or None."""
    toks = list(toks)
    while toks and toks[-1] in (('ch', '.'), ('ch', ':')): toks.pop()
    if not toks: return None
    env = letter_env(trial)
    r = Reader(toks, env=env, fns={'N': lambda x: env('N_0') * mp.power(env('b'), x)})      # N(t) = N_0 b^t
    try:
        v = r.expr()
        if r.peek() is not None or not mp.isfinite(v) or mp.im(v) != 0: return None
        return v, r.used
    except (Uneval, SyntaxError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None

_letter_cache = {}
def letter_links(tex):
    """For a formula with letters: (number of "=" links that hold for every trial value of the letters,
    the links that do not hold). A link that holds is an identity; one that does not is a definition, a condition
    or an assignment such as $x = 0$ (or a mistake)."""
    if tex in _letter_cache: return _letter_cache[tex]
    good, bad = 0, []
    try: stmts = split_statements(tokenize(tex))
    except SyntaxError: stmts = []
    for sides, rels in stmts:
        vals = [[side_sub(sd, k) for k in range(3)] for sd in sides]
        idx = [i for i, v in enumerate(vals) if all(x is not None for x in v)]
        for a, b in zip(idx, idx[1:]):
            if combine(rels[a:b]) != '=': continue
            if not (vals[a][0][1] or vals[b][0][1]): continue            # no letters: the numeric check has it
            if all(abs(vals[a][k][0] - vals[b][k][0]) <= mpf(10) ** -30 * max(1, abs(vals[a][k][0])) for k in range(3)): good += 1
            else: bad.append((a, b))
    _letter_cache[tex] = (good, bad)
    return _letter_cache[tex]

IDENT_FILE = os.path.join(HERE, 'checked_identities.txt')
def load_identities():
    out = {}
    if os.path.exists(IDENT_FILE):
        for line in rd('checked_identities.txt').splitlines():
            if line.strip() and not line.startswith('#'):
                n, cnt, tex = line.split('\t', 2); out[(tex, int(n))] = int(cnt)
    return out
def found_identities(units):
    found = {}
    for lab, u in units:
        for tex in formulas(u):
            n = letter_links(tex)[0]
            if n: found[(tex, n)] = found.get((tex, n), 0) + 1
    return found

FORMULA = re.compile(r'\$\$(.+?)\$\$|\$([^$]+?)\$', re.S)
CUT_JOIN = re.compile(r'(?<!\$)\$\s+\$(?=\s*(?:=|<|>|\\approx(?![a-zA-Z])|\\le(?![a-zA-Z])|\\ge(?![a-zA-Z])))')
def formulas(unit):
    """The formulas of a piece of text. A formula cut in two for narrow screens, "$A$ $= B$", is read as one: "$A = B$"."""
    return [m.group(1) or m.group(2) for m in FORMULA.finditer(CUT_JOIN.sub(' ', unit))]

# statements that are false on purpose (a wrong answer being discussed): exact formula text
INTENDED_FALSE = set()

ABOUT = re.compile(r'\$([^$]+)\$(?:,| is|, which is|:|, or)? about \$([^$]+)\$')
def check_about(unit):
    """"$1.25^4 = 2.44140625$, about $2.4414$": the second number is a rounding of the first formula's value."""
    fails, n = [], 0
    for m in ABOUT.finditer(unit):
        first, pure = check_formula(m.group(1))[2:4]
        toks = tokenize(m.group(2))
        second = side_value(toks)
        if first is None or not pure or second is None or second[0] not in ('lit', 'pct'): continue
        if side_value(tokenize(m.group(1))) is not None and side_value(tokenize(m.group(1)))[0] != 'val': continue   # a bare number is not a computation
        n += 1
        v = first[1] * (100 if second[0] == 'pct' else 1)
        if not rounds_to(v, second[1], second[2]):
            fails.append('"about %s" is not a rounding of %s' % (second[3], mp.nstr(v, 12)))
    return fails, n

# ───────────────────────── 3. independent keys: every answer recomputed from its question ─────────────────────────
def m(expr):
    """Evaluate a Python expression with 60 digits; decimals are read exactly."""
    code = re.sub(r'(?<![\w.])(\d+\.\d+|\d+)(?![\w.])', lambda k: "mpf('%s')" % k.group(1), expr)
    return eval(code, {'mpf': mpf, 'e': mp.e, 'ln': mp.log, 'exp': mp.exp, 'sqrt': mp.sqrt, 'log10': mp.log10, 'max': max, 'min': min})

def rnd(v, d):
    """v rounded half up to d decimals, as text without separators."""
    q = Decimal(1).scaleb(-d)
    return format(Decimal(mp.nstr(v, 55, strip_zeros=False, min_fixed=-10**6, max_fixed=10**6)).quantize(q, rounding=ROUND_HALF_UP), 'f')

# One entry per question box, in the order of the page: (expression typed from the question, decimal places asked for
# or None when the answer is exact, the number the feedback must show).
ASK_KEY = {
 'start': [('30*1000', None, '30000'), ('2**(30-1)/100', None, '5368709.12'), ('ln(2**3*2**4)/ln(2)', None, '7'), ('ln(1000)/ln(10)', None, '3'), ('2*3', None, '6')],
 'tab1': [('100*(1+0.2)**1', None, '120'), ('100*(1+0.2)**2', None, '144'), ('100*(1+0.2)**3', None, '172.8'), ('144/120', None, '1.2'),
          ('(100*1.2**5)/(100*1.2**3)', None, '1.44'), ('(100*1.2**9)/(100*1.2**7)', None, '1.44'), ('1+8/100', None, '1.08'),
          ('300*1.5**4', None, '1518.75'), ('3**(15/5)', None, '27'), ('ln(2)/ln(1.5)', 2, '1.71'), ('30-1', None, '29')],
 'tab2': [('(1+1/2)**2', None, '2.25'), ('(1+1/4)**4', 4, '2.4414'), ('(1+1/12)**12', 4, '2.6130'), ('(1+1/365)**365', 4, '2.7146'),
          ('(1+1/3)**3', 4, '2.3704'), ('exp(50/100)', 4, '1.6487'), ('e**0.5', 4, '1.6487'), ('exp(200/100)', 4, '7.3891'),
          ('(1+1/10)**10', 4, '2.5937'), ('1000*exp(0.06*5)', 2, '1349.86'), ('max((1+0.12/12)**12, 1+12.5/100)', 4, '1.1268')],
 'tab3': [('(2**0.1-1)/0.1', 4, '0.7177'), ('(2**0.001-1)/0.001', 4, '0.6934'), ('(3**0.001-1)/0.001', 4, '1.0992'),
          ('(2**3.001-2**3)/0.001/2**3', 4, '0.6934'), ('e', 'base', '2.718'), ('ln(6)', 3, '1.792'), ('ln(8)', 3, '2.079'),
          ('2**3*ln(2)', 2, '5.54'), ('1.5*4', None, '6'), ('3**2*ln(3)', 2, '9.89')],
 'tab4': [('(1+1)**(1/1)', None, '2'), ('(1+1/2)**2', None, '2.25'), ('(1+1/4)**4', 4, '2.4414'), ('5', None, '5'), ('2-1', None, '1'),
          ('ln(2)', 4, '0.6931'), ('ln(3)', 4, '1.0986'), ('4*exp(0)', None, '4'), ('2**4*ln(2)', 2, '11.09'), ('3*exp(3*0)', None, '3')],
 'tab5': [('(1+0.25)**1', None, '1.25'), ('(1+0.25)**2', None, '1.5625'), ('(1+0.25)**4', 4, '2.4414'), ('1*exp(0)', None, '1'), ('0', None, '0'),
          ('2*exp(3*1)', 2, '40.17'), ('5*exp(1*2)', 2, '36.95'), ('ln(2)/0.05', 2, '13.86'), ('(1+0.5)**2', None, '2.25')],
}
# the feedback of these boxes shows a value worked from rounded inputs, one unit below the rounding of the true value
ASK_SHOWN_FROM_ROUNDED = {('tab3', 7): ('8*0.6931', 2)}

# One entry per drill item: (expression or True/False, decimal places asked for or None, the number the solution must show).
DRILL_KEY = [('1+35/100', None, '1.35'), ('500*1.08**2', None, '583.2'), ('1.5**(6-4)', None, '2.25'), ('100*(1-10/100)**3', None, '72.9'),
             ('ln(2)/ln(1+10/100)', 2, '7.27'), (True, None, None), ('(1+1/5)**5', 4, '2.4883'), ('800*(1+0.06/12)**(12*2)', 2, '901.73'),
             ('500*exp(0.04*10)', 2, '745.91'), ('exp(3)', 2, '20.09'), (False, None, None), ('ln(2)/5', 4, '0.1386'),
             ('2**5*ln(2)', 2, '22.18'), ('3*exp(0)', None, '3'), ('7*2*exp(0)', None, '14'), ('exp(2)', 2, '7.39'), (False, None, None),
             (True, None, None), ('4*exp(0.5*2)', 2, '10.87'), ('50*exp(-0.2*5)', 2, '18.39')]

# Quiz B: for each question, the number each option must show, in the order of the data file (the correct one first):
# (expression, decimals) or None for an option that is not a computed number.
QUIZ_KEY = {
 'qb': [[('2000*1.08**3', 0), ('2000+3*(0.08*2000)', 0), ('2000*1.08*3', 0), ('2000*1.8**3', 0)],
        [('ln(2)/ln(1.05)', 1), ('100/5', 0), ('10', 0), ('ln(2)/0.05', 1)],
        [('1000*(1+0.06/12)**12', 2), ('1000*(1+0.06)', 2), ('1000*exp(0.06)', 2), ('1000*(1+0.06)**12', 2)],
        [('exp(2)', 3), ('2*e', 3), ('e', 3), None],
        [('2**3*ln(2)', 3), ('3*2**2', 0), ('2**3', 0), ('ln(2)', 3)],
        [None, None, None, None],
        [('5-1', 0), ('0', 0), None, ('0-1', 0)],
        [('3*exp(2*1)', 2), ('3*e', 2), ('2*exp(3)', 2), ('3+2*3', 0)],
        [('1/(2**(18/6))', 'frac'), ('1/(2*3)', 'frac'), ('1/2**2', 'frac'), ('12', 0)],
        [('ln(1.5)', 4), ('1.5-1', 1), ('exp(1.5)', 4), ('1/1.5', 4)]],
}
# The numbers printed in each question, in the order of the page (subscripts such as N_0 are names and are left out).
ASK_Q = {
 'start': ['', '30 2 1', '2 3 2 4 2', '10 1000', '2 3'],
 'tab1': ['1', '2', '3', '', '5 3 2 3 5', '9 7 2 7 9', '8', '300 1.5 4', '5 15', '1.5', ''],
 'tab2': ['2', '4', '12', '365', '3', '50', '0.5 2.71828', '200', '1 1 10 10', '1000 6 5', '12 12.5'],
 'tab3': ['2 0.1', '2 0.001', '3 0.001', '2 3 0.001 2 3.001 2 3 0.001 2 3', '', '6 1 0.0001 6', '8 8 2 3', '2 0 0.6931 3', '0 1.5 4', '3 1.0986 3 2'],
 'tab4': ['1', '1 2', '1 4', '5', '2', '2', '3', '4 0', '2 4', '3 0'],
 'tab5': ['1 0.25', '2 0.5', '4 1', '0', '', '3 0 2 1', '0 5 2', '0.05', '0 1 0.5 1'],
}
# Numbers in a question box that are not in its key expression: each with the computation it must agree with
# (exactly, or as a rounding), or None for a plain label such as the place "x = 0".
ASK_EXTRA = {
 ('start', 2): {'8': '2**3', '16': '2**4', '128': '2**7'},
 ('tab1', 2): {'2': '3-1'}, ('tab1', 4): {'2': '5-3'}, ('tab1', 5): {'2': '9-7'}, ('tab1', 8): {'3': '15/5'},
 ('tab1', 10): {'25': '30-5', '5': '30-25', '32': '2**5', '3.1': '100/32'},
 ('tab2', 0): {'1.5': '1+1/2'}, ('tab2', 1): {'1.25': '1+1/4'},
 ('tab2', 4): {'27': '3**3', '64': '4**3', '0.3333': '1/3', '0.0370': '1/27'},
 ('tab2', 6): {'2.71828': 'e'}, ('tab2', 8): {'1.1': '1+1/10'}, ('tab2', 9): {'0.3': '0.06*5'},
 ('tab2', 10): {'1.01': '1+0.12/12', '1.125': '1+12.5/100', '1': None},
 ('tab3', 3): {'1': None, '0': None},
 ('tab3', 4): {'0': None, '1': None, '0.001': None, '2.718': None, '2.719': None, '0.9999': '(2.718**0.000001-1)/0.000001', '1.0003': '(2.719**0.000001-1)/0.000001'},
 ('tab3', 5): {'1': None, '2': None, '3': '6/2', '0.6931': 'ln(2)', '1.0986': 'ln(3)', '1.7917': '0.6931+1.0986'},
 ('tab3', 6): {'0.0001': None, '1': None, '0': None, '2.0797': '(8**0.0001-1)/0.0001', '0.6931': 'ln(2)', '2.0793': '3*0.6931'},
 ('tab3', 7): {'0': None, '0.6931': 'ln(2)', '8': '2**3', '5.5448': '8*0.6931'},
 ('tab3', 8): {'0': None}, ('tab3', 9): {'1.0986': 'ln(3)', '9': '3**2', '9.8874': '9*1.0986'},
 ('tab4', 4): {'1': '2-1', '0': None}, ('tab4', 5): {'0.6': None, '0.7': None}, ('tab4', 6): {'1': None},
 ('tab4', 7): {'1': 'exp(0)'}, ('tab4', 8): {'16': '2**4'},
 ('tab5', 1): {'0.5': '2*0.25', '1.25': '1+0.25'}, ('tab5', 2): {'1.25': '1+0.25', '2.44140625': '1.25**4'},
 ('tab5', 4): {'1': None, '0': None}, ('tab5', 5): {'0': None}, ('tab5', 6): {'0': None},
 ('tab5', 8): {'0': None, '1.5': '1+0.5'},
}
# A second way to the same answer that the box names: it must give the same shown value.
ASK_ALSO = {
 ('start', 1): ['536870912/100'], ('tab1', 3): ['120/100', '172.8/144'], ('tab1', 4): ['1.2**2'], ('tab1', 5): ['1.2**2'],
 ('tab1', 7): ['300*5.0625'], ('tab1', 8): ['3**3'], ('tab2', 1): ['1.25**4'], ('tab2', 4): ['64/27', '1+1+1/3+1/27'],
 ('tab2', 8): ['1.1**10'], ('tab2', 9): ['1000*exp(0.3)'], ('tab2', 10): ['1.01**12'],
 ('tab3', 5): ['(6**0.0001-1)/0.0001'], ('tab3', 6): ['3*ln(2)'], ('tab4', 8): ['16*ln(2)'], ('tab5', 2): ['1.25**4'], ('tab5', 8): ['1.5**2'],
}
TOL_EXACT = '0.0005'      # the tolerance of a box whose answer is exact

# Where each quiz question sends the reader, typed from the subject of the question.
QUIZ_REF = {'qa': [1, 1, 2, 2, 2, 3, 3, 4, 4, 5], 'qb': [1, 1, 2, 2, 4, 4, 4, 5, 1, 5]}
# The theorem that each drill solution or hint cites, typed from the subject of the prompt.
DRILL_THM = {2: [1], 5: [1], 9: [3], 10: [2], 17: [5], 18: [7], 19: [7]}
HINT_THM = {'lim': [3], 'ode': [7]}
# The theorems cited in the reasons of each Proof Builder proof, in order.
PROOF_THM = [[], [], [4, 5, 4], [6]]
# A heading or list line "Theorem N: ..." names its theorem by one of these words.
THEOREM_WORDS = {1: ['equal'], 2: ['sequence'], 3: ['rate', 'e^{r}'], 4: ['derivative of', 'slope is the height'], 5: ['L(e)', 'base e', 'base $e$'],
                 6: ['L(a)', 'natural logarithm'], 7: ['one rule', "f' = kf", 'starting value']}
def cited(text):
    return [int(x) for x in re.findall(r'Theorem (\d+)', text)]

THEOREM_HOME = {1: 'tab1', 2: 'tab2', 3: 'tab2', 4: 'tab3', 5: 'tab4', 6: 'tab4', 7: 'tab5'}
TAB_NUM = {'tab1': 1, 'tab2': 2, 'tab3': 3, 'tab4': 4, 'tab5': 5}

NUMP = re.compile(r'(?<![\w.])(\d+(?:(?:\{,\}|,)\d{3})*(?:\.\d+)?)(\s*\\?%)?')
def strip_names(text):
    """Subscripts and numbered references are names, not quantities."""
    text = re.sub(r'_\{?\d+\}?', '', text)
    return re.sub(r'\b(Theorems?|[Tt]abs?|Sheets?|Facts?) \d+((,| and| to) \d+)*', r'\1', text)
def nums_pct(text):
    return [(k.group(1).replace('{,}', '').replace(',', ''), bool(k.group(2))) for k in NUMP.finditer(strip_names(text))]
def expr_numbers(expr):
    return re.findall(r'(?<![\w.])(\d+\.\d+|\d+)(?![\w.])', expr)
def in_set(x, pct, allowed):
    if x in allowed: return True
    v = mpf(x)
    return any(exact(v, mpf(a)) or (pct and exact(v / 100, mpf(a))) for a in allowed)
BARE = re.compile(r'-?\d+(?:\{,\}\d{3})*(?:\.\d+)?(?:\\%)?')

def loose_numbers(text, allowed):
    """The numbers of a text that stand alone (a formula that is one number, or a number in the prose), and the
    allowed set widened by the numbers inside its worked formulas."""
    allowed = set(allowed); loose = []
    for tex in formulas(text):
        if not BARE.fullmatch(tex.strip()) and (check_formula(tex)[1] or letter_links(tex)[0]):
            allowed |= set(x for x, _ in nums_pct(tex))          # a worked line: its numbers are recomputed where it stands
        else: loose += nums_pct(tex)
    loose += nums_pct(FORMULA.sub(' ', text))
    return loose, allowed
def check_extras(lab, extra, F):
    for x, cond in extra.items():
        if cond is None: continue
        v = m(cond); dd = len(x.split('.')[1]) if '.' in x else 0
        if not rounds_to(v, mpf(x), dd): F('%s: %s is not %s (%s)' % (lab, x, cond, mp.nstr(v, 10)))

ASK_RE = re.compile(r'<div class="ask" data-ans="([^"]*)" data-tol="([^"]*)">\s*<span class="ask-q">(.*?)</span>\s*<input.*?<span class="ask-ok">(.*?)</span><span class="ask-no">(.*?)</span></div>', re.S)
def numbers_in(text):
    """The numbers printed in a piece of text, separators removed."""
    return [x.replace('{,}', '').replace(',', '') for x in re.findall(r'(?<![\w.])\d+(?:(?:\{,\}|,)\d{3})*(?:\.\d+)?', text)]

def check_asks(src, F):
    n = 0
    for part in ('start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        asks = ASK_RE.findall(src[part + '.html'])
        key = ASK_KEY[part]
        if src[part + '.html'].count('<div class="ask"') != len(asks) or len(asks) != len(key):
            F('%s: %d question boxes on the page, %d read, %d in ASK_KEY' % (part, src[part + '.html'].count('<div class="ask"'), len(asks), len(key))); continue
        for i, ((ans, tol, q, ok, no), (expr, d, shown)) in enumerate(zip(asks, key)):
            n += 1; lab = '%s question box %d' % (part, i)
            try: ans_v, tol_v = mpf(ans), mpf(tol)
            except Exception: F(lab + ': data-ans or data-tol is not a number'); continue
            true = m(expr)
            if d == 'base':                                   # tab 3: the base found with the slider, three decimals
                if not (abs(ans_v - true) < mpf('0.0001') and abs(mpf('2.718') - ans_v) <= tol_v and abs(mpf('2.719') - ans_v) <= tol_v and abs(mpf('2.717') - ans_v) > tol_v and abs(mpf('2.720') - ans_v) > tol_v):
                    F(lab + ': the stored base or its tolerance does not accept 2.718 and 2.719 only')
            else:
                if abs(ans_v - true) > mpf(10) ** -9 * max(1, abs(true)): F('%s: stored answer %s, recomputed %s' % (lab, ans, mp.nstr(true, 12)))
                want_tol = mpf('1.5') * mpf(10) ** -d if d is not None else None
                if d is not None and abs(tol_v - want_tol) > mpf(10) ** -12: F('%s: tolerance %s does not fit %d decimal places (want %s)' % (lab, tol, d, mp.nstr(want_tol, 6)))
                if d is None and tol != TOL_EXACT: F('%s: tolerance %s, and an exact answer takes %s' % (lab, tol, TOL_EXACT))
                if d is not None:
                    said = re.search(r'(two|three|four) decimal places|nearest cent', q)
                    words = {'two': 2, 'three': 3, 'four': 4}
                    if said and (2 if said.group(0) == 'nearest cent' else words[said.group(1)]) != d: F('%s: the question asks for another number of decimal places than the key (%d)' % (lab, d))
            # the number the feedback shows
            want = shown
            if d not in (None, 'base'):
                want = rnd(true, d)
                if (part, i) in ASK_SHOWN_FROM_ROUNDED:
                    e2, d2 = ASK_SHOWN_FROM_ROUNDED[(part, i)]; want = rnd(m(e2), d2)
                    if abs(mpf(want) - true) > tol_v: F('%s: the value shown (%s) would not be accepted' % (lab, want))
            elif d is None:
                want = rnd(true, len(shown.split('.')[1]) if '.' in shown else 0)
                if not exact(mpf(want), true): F('%s: the key says exact, but %s is not a terminating decimal of that length' % (lab, expr))
            if want != shown: F('%s: the key expects the feedback to show %s, recomputed %s' % (lab, shown, want))
            if want not in numbers_in(ok): F('%s: the feedback does not show %s' % (lab, want))
            if not ok.strip() or not no.strip(): F(lab + ': empty feedback')
            # the numbers in the question are the numbers of the key
            qn = nums_pct(clean(q))
            if ' '.join(x for x, _ in qn) != ASK_Q[part][i]: F('%s: the question prints the numbers "%s", the key has "%s"' % (lab, ' '.join(x for x, _ in qn), ASK_Q[part][i]))
            extra = ASK_EXTRA.get((part, i), {})
            for x, cond in extra.items():
                if cond is None: continue
                v = m(cond); dd = len(x.split('.')[1]) if '.' in x else 0
                if not rounds_to(v, mpf(x), dd): F('%s: %s is not %s (%s)' % (lab, x, cond, mp.nstr(v, 10)))
            also = ASK_ALSO.get((part, i), [])
            for e2 in also:
                v = m(e2)
                if d in (None, 'base'):
                    if not exact(v, true): F('%s: %s is not the answer %s' % (lab, e2, shown))
                elif rnd(v, d) != want and rnd(v, d) != rnd(true, d): F('%s: %s gives %s, not %s' % (lab, e2, rnd(v, d), want))
            base_set = set(expr_numbers(expr)) | set(extra) | {shown, want} | set(sum((expr_numbers(e2) for e2 in also), []))
            for x, pct in qn:
                if not in_set(x, pct, base_set): F('%s: the question has the number %s, which is not in the key expression %s' % (lab, x, expr))
            allowed = base_set | set(x for x, _ in qn)
            loose, allowed = loose_numbers(clean(ok), allowed)
            loose2, allowed = loose_numbers(clean(no), allowed)
            for x, pct in loose + loose2:
                if not in_set(x, pct, allowed): F('%s: the feedback has the number %s, which does not come from the question or the worked answer' % (lab, x))
    return n

def xs(v):
    """An exact decimal as text."""
    t = rnd(v, 12)
    return t.rstrip('0').rstrip('.') if '.' in t else t
def table_rows(text):
    out = []
    for mm in re.finditer(r'<table[^>]*>(.*?)</table>', text, flags=re.S):
        out.append([[clean(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', mm.group(1), flags=re.S)])
    return out

PERIODS = [('once a year', '1'), ('twice a year', '2'), ('each quarter', '4'), ('each month', '12'), ('each week', '52'), ('each day', '365'),
           ('each hour', '365*24'), ('each minute', '365*24*60'), ('each second', '365*24*60*60')]
LN_BASES = [('1/2', ['1', '2'], ['1', '2', '1', '2']), ('1', ['1'], ['0']), ('2', ['2'], ['2', '2']), ('e', [], []), ('3', ['3'], ['3', '3']), ('10', ['10'], ['10', '10'])]
def curve_words(a):
    L = mp.log(a)
    if L < 0: return 'falls: the slope is negative'
    if L == 0: return 'stays at height $1$'
    return 'rises, slope ' + ('equal to height' if exact(L, 1) else 'below height' if L < 1 else 'above height')
# For each table with numbers: the rows it must have. A cell is the list of numbers it prints, or a text, or None (not checked).
TABLE_KEY = {
 ('start', 0): lambda: [[[str(dy)], [rnd(m('2**(%d-1)/100' % dy), 2)], [rnd(m('(2**%d-1)/100' % dy), 2)], [str(1000 * dy)]] for dy in (1, 10, 20, 21, 22, 30)],
 ('tab1', 0): lambda: [[[str(t)], [xs(m('100*1.2**%d' % t))], [xs(m('0.2*100*1.2**%d' % t))], ['0.2']] for t in range(4)],
 ('tab2', 0): lambda: [[lab, [xs(m(n))], [rnd(m('(1+1/(%s))**(%s)' % (n, n)), 6)]] for lab, n in PERIODS],
 ('tab3', 0): lambda: [[[h], [rnd(m('(2**%s-1)/%s' % (h, h)), 4)], [rnd(m('(3**%s-1)/%s' % (h, h)), 4)]] for h in ('0.1', '0.01', '0.001', '0.0001')],
 ('tab4', 0): lambda: [[[h], [xs(m('1/%s' % h))], [rnd(m('(1+%s)**(1/%s)' % (h, h)), 4)]] for h in ('1', '0.5', '0.25', '0.1', '0.01', '0.001', '0.0001')],
 ('tab4', 1): lambda: [[bn, [rnd(abs(m('ln(%s)' % a)), 0 if a in ('1', 'e') else 4)], dn, curve_words(m(a))] for a, bn, dn in LN_BASES],
 ('tab5', 0): lambda: [[[str(n)], [xs(m('1/%d' % n))], [rnd(m('(1+1/%d)**%d' % (n, n)), 4)]] for n in (1, 2, 4, 16, 64, 256)],
}
def check_tables(src, F):
    ncell = 0
    for (part, k), rows_fn in TABLE_KEY.items():
        tabs = table_rows(src[part + '.html'])
        if k >= len(tabs): F('%s: table %d is missing' % (part, k)); continue
        got, want = tabs[k][1:], rows_fn()
        if len(got) != len(want): F('%s table %d: %d rows, the key has %d' % (part, k, len(got), len(want))); continue
        for i, (grow, wrow) in enumerate(zip(got, want)):
            if len(grow) != len(wrow): F('%s table %d row %d: number of cells' % (part, k, i + 1)); continue
            for j, (g, w) in enumerate(zip(grow, wrow)):
                if w is None: continue
                ncell += 1
                if isinstance(w, str):
                    if g != w: F('%s table %d row %d: the cell reads "%s", the key says "%s"' % (part, k, i + 1, g, w))
                elif numbers_in(g) != w: F('%s table %d row %d cell %d: prints %s, recomputed %s' % (part, k, i + 1, j + 1, ' '.join(numbers_in(g)) or 'no number', ' '.join(w)))
    # signs in the table of slopes
    t41 = table_rows(src['tab4.html'])
    if len(t41) > 1 and len(t41[1]) > 1 and not t41[1][1][1].startswith('$-'): F('tab4 table 1: the slope for base 1/2 must be negative')
    return ncell

# How each slider's number is shown: (format, the slider counts in steps of 1/scale)
SLIDERS = {'ga-t': ('%d', 1), 'dt-t0': ('t = %.1f', 10), 'cr-r': ('%d%%', 1), 'sh-x': ('%.1f', 10), 'fb-a': ('%.3f', 1000), 'tg-x': ('%.1f', 10), 'kf-k': ('%.1f', 10)}
def check_controls(src, F):
    """Every button of a figure shows the value it sets, and every slider readout starts at the slider's value."""
    n = 0
    for part in ('start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']
        for mm in re.finditer(r'<button class="chip-btn[^"]*"([^>]*)onclick="(\w+)\((-?[\d.]*)\)"[^>]*>([^<]*)</button>', t):
            attrs, fn, arg, label = mm.group(1), mm.group(2), mm.group(3), html.unescape(mm.group(4)).replace('\u2212', '-')
            if fn in ('predictPick', 'efExact', 'drillReset', 'qpNew', 'qpCheck'): continue
            n += 1; lab = '%s: the button "%s"' % (part, label)
            if arg == '': F(lab + ' sets no value'); continue
            v = mpf(arg)
            da = re.search(r'data-\w+="(-?[\d.]+)"', attrs)
            if da and not exact(mpf(da.group(1)), v): F(lab + ' has two different values in its tag')
            nums = re.findall(r'-?\d+(?:,\d{3})*(?:\.\d+)?', label)
            first = mpf(nums[0].replace(',', '')) if nums else None
            if fn == 'gaRate': ok = first is not None and exact(first, 100 * v) and '%' in label
            elif fn == 'crSet': ok = first is not None and exact(first, v) and '%' in label
            elif fn == 'dtBase': ok = first is not None and exact(first, 100 * (v - 1)) and '%' in label
            elif fn == 'dtFac': ok = label == {2: 'doubling', 3: 'tripling'}.get(int(v))
            elif fn == 'sbSet': ok = label == ('1' if v == 1 else '1/%d' % int(v))
            elif fn == 'fbStep': ok = label == ('+0.001' if v == 1 else '-0.001' if v == -1 else None)
            else: ok = first is not None and exact(first, v)
            if not ok: F(lab + ' does not show the value it sets (%s)' % arg)
            if fn == 'cpSet':
                words = {'12': 'monthly', '52': 'weekly', '365': 'daily', '8760': 'hourly', '525600': 'each minute'}
                per = {'12': '12', '52': '52', '365': '365', '8760': '365*24', '525600': '365*24*60'}
                if arg in words and (words[arg] not in label or not exact(m(per[arg]), v)): F(lab + ' has the wrong period name')
        for mm in re.finditer(r'<input type="range" id="([\w-]+)"[^>]*\bmin="(-?\d+)" max="(-?\d+)" step="1" value="(-?\d+)"', t):
            sid, lo, hi, val = mm.group(1), int(mm.group(2)), int(mm.group(3)), int(mm.group(4))
            n += 1
            if sid not in SLIDERS: F('%s: the slider %s is not in the checker' % (part, sid)); continue
            fmt, scale = SLIDERS[sid]
            out = re.search(r'id="%s-out">([^<]*)<' % sid, t)
            want = fmt % (val / scale if scale != 1 else val)
            if not out or html.unescape(out.group(1)) != want: F('%s: the readout of slider %s starts as "%s", and the slider starts at %s' % (part, sid, out.group(1) if out else '', want))
            if not lo <= val <= hi: F('%s: slider %s starts outside its range' % (part, sid))
    return n

def check_drill(data, F):
    D = data['DRILL']
    if len(D) != len(DRILL_KEY): F('drill: %d items, %d in DRILL_KEY' % (len(D), len(DRILL_KEY))); return 0
    for i, (d, (expr, dec, shown)) in enumerate(zip(D, DRILL_KEY)):
        lab = 'drill item %d' % (i + 1)
        if d['kind'] not in data['DRILL_HINT'] and d['type'] != 'tf': F(lab + ': no hint for kind ' + d['kind'])
        if cited(d['q'] + ' ' + d['sol']) != DRILL_THM.get(i, []): F('%s: cites the theorems %r, the key says %r' % (lab, cited(d['q'] + ' ' + d['sol']), DRILL_THM.get(i, [])))
        extra = DRILL_EXTRA.get(i, {}); check_extras(lab, extra, F)
        base_set = set(extra) | (set() if isinstance(expr, bool) else set(expr_numbers(expr)) | {shown})
        qn = nums_pct(clean(d['q']))
        for x, pct in qn:
            if not in_set(x, pct, base_set): F('%s: the prompt has the number %s, which is not in the key' % (lab, x))
        loose, allowed = loose_numbers(clean(d['sol']), base_set | set(x for x, _ in qn))
        for x, pct in loose:
            if not in_set(x, pct, allowed): F('%s: the solution has the number %s, which does not come from the prompt or the key' % (lab, x))
        if isinstance(expr, bool):
            if d['type'] != 'tf' or d['ans'] is not expr: F('%s: true-false answer %r, key %r' % (lab, d.get('ans'), expr))
            if bool(m(DRILL_TF[i])) is not True: F('%s: the computation behind the true-false key does not hold' % lab)
            continue
        if d['type'] != 'num': F(lab + ': type'); continue
        true = m(expr); ans_v, tol_v = mpf(repr(d['ans'])), mpf(repr(d['tol']))
        if abs(ans_v - true) > mpf(10) ** -9 * max(1, abs(true)): F('%s: stored answer %r, recomputed %s' % (lab, d['ans'], mp.nstr(true, 12)))
        if dec is not None:
            if abs(tol_v - mpf('1.5') * mpf(10) ** -dec) > mpf(10) ** -12: F('%s: tolerance %r does not fit %d decimal places' % (lab, d['tol'], dec))
            said = re.search(r'(two|three|four) decimal places|nearest cent', d['q'])
            words = {'two': 2, 'three': 3, 'four': 4}
            if not said or (2 if said.group(0) == 'nearest cent' else words[said.group(1)]) != dec: F('%s: the prompt does not ask for %d decimal places' % (lab, dec))
            want = rnd(true, dec)
        else:
            if repr(d['tol']) != TOL_EXACT: F('%s: tolerance %r, and an exact answer takes %s' % (lab, d['tol'], TOL_EXACT))
            want = rnd(true, len(shown.split('.')[1]) if '.' in shown else 0)
            if not exact(mpf(want), true): F('%s: the key says exact, but the value is not' % lab)
        if want != shown: F('%s: the key expects the solution to show %s, recomputed %s' % (lab, shown, want))
        if want not in numbers_in(clean(d['sol'])): F('%s: the solution does not show %s' % (lab, want))
    for kind, text in data['DRILL_HINT'].items():
        if cited(text) != HINT_THM.get(kind, []): F('drill hint %s: cites the theorems %r, the key says %r' % (kind, cited(text), HINT_THM.get(kind, [])))
    return len(D)

# Drill: numbers of a prompt or solution that are not in the key expression, with what they must agree with.
DRILL_EXTRA = {
 1: {'1.1664': '1.08**2'}, 2: {'2': '6-4'}, 3: {'0.9': '1-10/100', '0.729': '0.9**3', '70': '100-3*10'}, 4: {'1.1': '1+10/100'},
 5: {'300': None, '600': '2*300', '1200': '2*600'}, 6: {'100': '100*1', '1.2': '1+1/5', '2.48832': '1.2**5'},
 7: {'6': '100*0.06', '24': '12*2', '1.005': '1+0.06/12'}, 8: {'0.4': '0.04*10'}, 9: {'1': None}, 10: {'1': None, '3': None, '2.718': 'e'},
 12: {'32': '2**5'}, 14: {'14': '7*2'}, 15: {'0': None, '2': 'ln(exp(2))'}, 16: {'2': None, '1': None}, 17: {'10': None},
 18: {'1': '0.5*2', '0': None}, 19: {'1': '0.2*5', '0': None},
}
DRILL_TF = {5: 'ln(600/300) == ln(1200/600)', 10: 'not (e > 3)', 16: 'abs((2**1.001 - 2**1)/0.001 - 1*2**(1-1)) > 0.3', 17: 'True'}
# Quiz B: the numbers of each question and explanation that are not in the options' key expressions.
QUIZ_EXTRA = {
 0: {'8': '100*0.08', '1.259712': '1.08**3', '160': '0.08*2000', '80': '100*(1.8-1)', '1.08': '1+8/100'},
 1: {'5': '100*(1.05-1)', '1.63': '1.05**10', '0.0488': 'ln(1.05)', '14.2': 'ln(2)/ln(1.05)', '13.9': 'ln(2)/0.05'},
 2: {'6': '100*0.06', '0.005': '0.06/12', '1.005': '1+0.06/12', '1061.68': '1000*1.005**12', '1060.00': '1000*1.06', '1061.84': '1000*exp(0.06)', '2012.20': '1000*1.06**12'},
 3: {'1': None, '1000': None, '7.374': '(1+2/1000)**1000'},
 4: {'12': '3*2**2', '8': '2**3', '0': None, '5.545': '8*ln(2)', '0.693': 'ln(2)'},
 5: {'5': None, '3': None, '15': '5*3', '1': None},
 6: {'4': '5-1'}, 7: {'0': None, '6': '2*3', '9': '3+6', '22.17': '3*exp(2)', '8.15': '3*e', '40.17': '2*exp(3)'},
 8: {'1': None, '8': '2**(18/6)', '4': '2**(12/6)', '2': None, '3': '18/6', '6': None},
 9: {'0.5': '1.5-1', '1.6487': 'exp(0.5)', '0.4055': 'ln(1.5)', '4.4817': 'exp(1.5)', '0.6667': '1/1.5'},
}

def linear_extensions(n, deps):
    out = []
    for perm in itertools.permutations(range(n)):
        pos = {v: i for i, v in enumerate(perm)}
        if all(pos[a] < pos[b] for a, b in deps): out.append(list(perm))
    return out

def check_quiz(data, F):
    n = 0
    for qid in ('qa', 'qb'):
        qs = data['QUIZ'][qid]
        if len(qs) != 10: F('%s has %d questions' % (qid, len(qs)))
        for i, q in enumerate(qs):
            n += 1; lab = '%s question %d' % (qid, i + 1)
            if len(q['opts']) != 4 or len(set(clean(o) for o in q['opts'])) != 4: F(lab + ': needs four different options')
            if not re.fullmatch(r'tab [1-5]', q['ref']): F(lab + ': ref ' + q['ref'])
            elif q['ref'] != 'tab %d' % QUIZ_REF[qid][i]: F('%s: sends the reader to %s, the key says tab %d' % (lab, q['ref'], QUIZ_REF[qid][i]))
            cites = cited(q['q'] + ' ' + q['exp'])
            if cites and cites[0] in THEOREM_HOME and THEOREM_HOME[cites[0]] != q['ref'].replace(' ', ''): F('%s: cites Theorem %d first, which is in %s, and sends the reader to %s' % (lab, cites[0], THEOREM_HOME[cites[0]], q['ref']))
            if re.search(r'\b(first|second|third|fourth|last) option\b|\boption [A-D]\b|\b[Oo]ptions? \(?[A-Da-d1-4]\)?\b(?! pays| adds| multiplies)', clean(q['exp'])): F(lab + ': the explanation names an option by its position, and options are shuffled')
            if '?' not in q['q']: F(lab + ': the question has no question mark')
            if len(clean(q['exp'])) < 120: F(lab + ': explanation too short')
        key = QUIZ_KEY.get(qid)
        if not key: continue
        if len(key) != len(qs): F('%s: QUIZ_KEY has %d entries' % (qid, len(key))); continue
        for i, (q, row) in enumerate(zip(qs, key)):
            vals = []
            for j, (opt, k) in enumerate(zip(q['opts'], row)):
                if k is None: vals.append(None); continue
                expr, dec = k; true = m(expr); nums = numbers_in(clean(opt))
                if dec == 'frac':
                    mm = re.search(r'\\dfrac\{(\d+)\}\{(\d+)\}', opt)
                    if not mm or not exact(mpf(mm.group(1)) / mpf(mm.group(2)), true): F('%s question %d option %d: the fraction is not %s' % (qid, i + 1, j + 1, mp.nstr(true, 8)))
                else:
                    want = rnd(abs(true), dec)
                    if not nums or nums[-1] != want: F('%s question %d option %d: shows %s, recomputed %s' % (qid, i + 1, j + 1, nums[-1] if nums else 'no number', want))
                    if true < 0 and '-' not in opt: F('%s question %d option %d: sign' % (qid, i + 1, j + 1))
                vals.append(true)
            nv = [v for v in vals if v is not None]
            if any(exact(a, b) for a, b in itertools.combinations(nv, 2)): F('%s question %d: two options have the same value' % (qid, i + 1))
            lab = '%s question %d' % (qid, i + 1)
            extra = QUIZ_EXTRA.get(i, {}); check_extras(lab, extra, F)
            right = set(expr_numbers(row[0][0])) if row[0] else set()
            qn = nums_pct(clean(q['q']))
            for x, pct in qn:
                if not in_set(x, pct, right | set(extra)): F('%s: the question has the number %s, which is not in the key of the right answer' % (lab, x))
            every = right | set(extra) | set(x for x, _ in qn)
            for k in row:
                if k: every |= set(expr_numbers(k[0]))
            for o in q['opts']: every |= set(x for x, _ in nums_pct(clean(o)))
            loose, allowed = loose_numbers(clean(q['exp']), every)
            for x, pct in loose:
                if not in_set(x, pct, allowed): F('%s: the explanation has the number %s, which does not come from the question or its options' % (lab, x))
    return n

def mm_theorem(claim):
    mm = re.search(r'\(Theorem (\d)', claim)
    return bool(mm) and int(mm.group(1)) in THEOREM_HOME
def check_proofs(data, F):
    P, deps = data['PROOFS'], data['PROOF_DEPS']
    if len(P) != len(deps): F('proof builder: %d proofs, %d dependency tables' % (len(P), len(deps))); return 0
    for i, (p, dp) in enumerate(zip(P, deps)):
        lab = 'proof builder %d' % (i + 1)
        nsteps = len(p['steps'])
        if any(not (0 <= k < nsteps) for x in dp for k in x) or any(sorted(a) != list(range(nsteps)) for a in p.get('alt', [])):
            F('%s: a step number in the dependency table or in an accepted order does not exist' % lab); continue
        if not mm_theorem(p['claim']): F(lab + ': the claim names no theorem of this sheet'); continue
        ext = linear_extensions(nsteps, [tuple(x) for x in dp])
        acc = [list(range(nsteps))] + [list(a) for a in p.get('alt', [])]
        if sorted(ext) != sorted(acc): F('%s: accepted orders %r, the dependency table allows %r' % (lab, acc, ext))
        if any(len(s) != 2 or not s[0].strip() or not s[1].strip() for s in p['steps']): F(lab + ': a line without text or reason')
        if not re.fullmatch(r't[1-5]', p['ref']): F(lab + ': ref')
        mm = re.search(r'\(Theorem (\d)', p['claim'])
        if not mm or THEOREM_HOME[int(mm.group(1))] != 'tab' + p['ref'][1:]: F(lab + ': the claim names a theorem that is not in the tab it links to')
        if not p['title'].startswith('Proof %d:' % (i + 1)): F(lab + ': title number')
        got = cited(' '.join(st[0] + ' ' + st[1] for st in p['steps']))
        if got != PROOF_THM[i]: F('%s: its lines cite the theorems %r, the key says %r' % (lab, got, PROOF_THM[i]))
    return len(P)

# ───────────────────────── 4. structure ─────────────────────────
def div_end(t, start):
    """The position just after the </div> that closes the <div ...> starting at start."""
    depth = 0
    for mm in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if mm.group(0) != '</div>' else -1
        if depth == 0: return start + mm.end()
    return len(t)

def check_structure(src, data, F):
    seen = []
    for part in ('tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']; k = TAB_NUM[part]
        if 'id="tab-t%d"' % k not in t: F(part + ': pane id')
        # the parts of the tab in order
        stages = [(mm.start(), mm.group(1)) for mm in re.finditer(r'<div class="(?:card )?(q-banner|ifig|turn|derive|result|practice|think|next)"', t)]
        seq = [s for _, s in stages]
        ok = seq[:2] == ['q-banner', 'ifig'] and seq[-3:] == ['practice', 'think', 'next'] and 'result' in seq
        group = []
        for s in seq[1:-3]:
            if s == 'result':
                if group[:1] != ['ifig'] or 'turn' not in group: ok = False      # explore and try before the result is stated
                group = []
            else: group.append(s)
        if group[:1] not in ([], ['ifig']) or not ok or len(set(seq[-3:]) | {'q-banner'}) != 4 or seq.count('practice') != 1: F('%s: the parts of the tab are missing or out of order: %s' % (part, ' '.join(seq)))
        first_fig = stages[1][0] if len(stages) > 1 else 0
        if t.find('<span class="gk">Key</span>') < 0 or t.find('<span class="gk">Key</span>') > first_fig: F(part + ': no symbol key before the first figure')
        # theorems: numbered in order, each with its proof directly below
        for mm in re.finditer(r'<div class="formula-card thm">\s*<div class="fc-title">Theorem (\d+):(.*?)</div>', t, flags=re.S):
            N = int(mm.group(1)); seen.append(N)
            if THEOREM_HOME.get(N) != part: F('Theorem %d is stated in %s' % (N, part))
            inside = [s for p, s in stages if p < mm.start()]
            if not inside or inside[-1] != 'result': F('Theorem %d is not stated in a result card' % N)
            rest = t[div_end(t, mm.start()):]
            b = rest.find('<button class="example-toggle"')
            if b < 0 or rest[:b].strip():
                F('Theorem %d: something stands between the theorem and its proof' % N); continue
            btn = rest[b:rest.find('</button>', b)]
            if not re.search(r'Show (the proof of|why) Theorem %d\b' % N, btn): F('Theorem %d: the button under it does not open its proof' % N)
            seg = rest[b:]
            ends = [x for x in (seg.find('<!--'), seg.find('<div class="formula-card thm">')) if x > 0]
            body = seg[:min(ends)] if ends else seg
            if not re.search(r'<div class="proof-head">(Proof of|Why) Theorem %d\b' % N, body): F('Theorem %d: the proof heading names another theorem' % N)
            steps = [int(x) for x in re.findall(r'<div class="step-num">(\d+)</div>', body)]
            if steps != list(range(len(steps))) or len(steps) < 3: F('Theorem %d: proof steps are numbered %r' % (N, steps))
            if not re.search(r'<div class="step-num">0</div><div class="step-body"><p><strong>The plan\.</strong>', body): F('Theorem %d: the proof does not open with "The plan"' % N)
            if 'status-pill' in mm.group(2) and 'below' not in mm.group(2): F('Theorem %d: status pill' % N)
            closes = re.findall(r'<p class="qed">This proves Theorem (\d+)\.', body)          # a proof's closing line names its own theorem
            if closes not in ([], [str(N)]) or (N != 3 and not closes): F('Theorem %d: the closing line of its proof reads %r' % (N, closes))
        if re.fullmatch(r'tab[1-5]', part) and not re.search(r'<div class="section-number">%s</div>' % part[3], t): F('%s: the number in its heading is not %s' % (part, part[3]))
        # a worked example states what is given and what is wanted
        for mm in re.finditer(r'<p class="we-head">', t):
            nxt = t[mm.end():mm.end() + 900]
            if not re.search(r'<span class="gk">Given</span>.*?<span class="gk"[^>]*>Wanted</span>', nxt, flags=re.S): F(part + ': a worked example without Given and Wanted')
        # no reference to a theorem that comes later
        for mm in re.finditer(r'Theorem (\d+)', re.sub(r'<[^>]+>', ' ', t)):
            N = int(mm.group(1))
            if N not in THEOREM_HOME: F('%s names Theorem %d' % (part, N))
            elif TAB_NUM[THEOREM_HOME[N]] > k: F('%s refers to Theorem %d, which comes later' % (part, N))
    if seen != [1, 2, 3, 4, 5, 6, 7]: F('theorems are stated in the order %r' % seen)
    whole = ''.join(src[n + '.html'] for n in HTML_PARTS)
    panes = set(re.findall(r'id="tab-([a-z0-9]+)"', whole)) | {'flash'}
    for target in set(re.findall(r"(?:goTab|switchTab)\('([a-z0-9]+)'", whole)):
        if target not in panes: F('a link opens the tab %r, which does not exist' % target)
    for target in set(re.findall(r'href="(\.\./[^"]+)"', whole)):
        if target not in LIBRARY_LINKS: F('link to %s is not in the list of library pages checked at filing' % target)
    text = re.sub(r'<[^>]+>', ' ', whole) + ' ' + json.dumps(data, ensure_ascii=False)
    for mm in re.finditer(r'\b[Tt]abs? (\d+)', text):
        if not 1 <= int(mm.group(1)) <= 5: F('the text names tab %s' % mm.group(1))
    for mm in re.finditer(r'\bSheets? (\d+)', text):
        if not 1 <= int(mm.group(1)) <= 5: F('the text names Sheet %s' % mm.group(1))
    for mm in re.finditer(r'Theorem (\d+)', text):
        if int(mm.group(1)) not in THEOREM_HOME: F('the text names Theorem %s' % mm.group(1))
    for c in data['CHECKLIST']:
        if not re.fullmatch(r't[1-5]', c[0]): F('checklist: ref ' + c[0])
        for N in cited(c[1]):
            if THEOREM_HOME.get(N) != 'tab' + c[0][1:]: F('checklist: a line about Theorem %d links to %s' % (N, c[0]))
    if [c[0] for c in data['CHECKLIST']] != ['t1', 't1', 't2', 't2', 't2', 't3', 't3', 't4', 't4', 't5', 't5', 't5']: F('checklist: the tabs of the lines changed')
    for part in ('tab1', 'tab2', 'tab3', 'tab4'):
        t = src[part + '.html']; seg = re.sub(r'<[^>]+>', ' ', t[t.index('class="card next"'):])
        nxt = re.findall(r'\bTab (\d)', seg)
        if nxt != [str(TAB_NUM[part] + 1)]: F('%s: the Next question card must hand over to tab %d' % (part, TAB_NUM[part] + 1))
    seg5 = re.sub(r'<[^>]+>', ' ', src['tab5.html'][src['tab5.html'].index('class="card next"'):])
    if re.findall(r'Sheet (\d)', seg5) != ['2', '3']: F('tab5: the Next question card must name Sheet 2 and then Sheet 3')
    if [c[0] for c in data['CHECKLIST']] != sorted(c[0] for c in data['CHECKLIST']): F('checklist: lines are not in the order of the tabs')
    # the summary does not say more than the tabs proved, and Euler's formula is not stated anywhere
    if re.search(r'e\^\{\s*i|\\cos|\\sin|i\\(theta|pi)', whole + json.dumps(data) + src['fc_data.txt']): F("something that looks like Euler's formula (e^{i...}, cos, sin) is on the sheet")

LIBRARY_LINKS = {'../index.html', '../precalc/exponential-logarithmic-worksheet.html',
                 '../calculus/derivative-definition-continuity-differentiability-study-sheet.html',
                 '../calculus/differentiation-rules-study-sheet.html', '../calculus/ivt-mvt-rolles-theorem-study-sheet.html'}

def check_flashcards(src, data, F):
    cards = fc_cards(src['fc_data.txt'])
    fronts = set()
    for i, parts in cards:
        if len(parts) != 3: F('flashcard %d: %d fields' % (i + 1, len(parts))); continue
        if parts[0] not in data['FC_TOPICS']: F('flashcard %d: topic %r' % (i + 1, parts[0]))
        if not parts[2].startswith('<strong>') or '</strong>' not in parts[2]: F('flashcard %d: the answer does not start with its bold line' % (i + 1))
        if parts[1] in fronts: F('flashcard %d: the same front twice' % (i + 1))
        fronts.add(parts[1])
        if '\u00a4' in clean(parts[1] + parts[2]) or '&#36;' in parts[1] + parts[2]: F('flashcard %d: a dollar sign (the Anki export would not carry it well)' % (i + 1))
    for t in data['FC_TOPICS']:
        if sum(1 for _, p in cards if p[0] == t) < 5: F('flashcards: fewer than 5 cards for topic ' + t)
    return len(cards)

# ───────────────────────── 5. sentences tied to a computed condition ─────────────────────────
def run_ties(corpus, src, data, F, units=()):
    def T(text, cond, times=1):
        n = corpus.count(text)
        if n != times: F('sentence found %d times, expected %d: %s' % (n, times, text[:90]))
        elif not cond: F('sentence is false: ' + text[:90])
    def U(part, text, cond, times=1):
        n = sum(1 for lab, u in units if lab.startswith(part) and u == text)
        if n != times: F('label "%s" found %d times in %s, expected %d' % (text, n, part, times))
        elif not cond: F('label is false: ' + text)
    def R(expr, lit):
        return rounds_to(m(expr), mpf(lit), len(lit.split('.')[1]) if '.' in lit else 0)
    def E(a, b):
        return exact(m(a), m(b))
    def SQ(h):
        """The whole number n with 1/(n+1) < h <= 1/n, as step 2 of the proof of Theorem 5 chooses it."""
        n = int(mp.floor(1 / mpf(h)))
        return (n,)
    def prod(xs):
        out = mpf(1)
        for x in xs: out *= x
        return out
    exec(TIES, {'T': T, 'U': U, 'm': m, 'V': m, 'R': R, 'E': E, 'SQ': SQ, 'prod': prod, 'Cb': lambda n, k: mp.binomial(n, k), 'Fc': lambda k: mp.factorial(k),
                'HS': ('0.5', '0.4', '0.3', '0.21', '0.125', '0.1', '0.0303', '0.001', '0.000017'),
                'mp': mp, 'mpf': mpf, 'rnd': rnd, 'data': data, 'src': src, 'corpus': corpus, 'exact': exact,
                'ASK_KEY': ASK_KEY, 'DRILL_KEY': DRILL_KEY, 'len': len, 'sum': sum, 'min': min, 'max': max, 'range': range, 'all': all, 'any': any, 'abs': abs, 'int': int, 'str': str, 'list': list})

TIES = r'''
# ---- counts stated in the text ----
T('SHEET 1 OF 5', True)
T('Twenty prompts:', len(data['DRILL']) == 20)
T('Correct: 0 / 20', len(data['DRILL']) == 20)
T('All 20', len(data['DRILL']) == 20)
T('Four proofs from this sheet', len(data['PROOFS']) == 4)
T('Quiz A · Overview (10 questions)', len(data['QUIZ']['qa']) == 10)
T('Quiz B · Apply It (10 questions)', len(data['QUIZ']['qb']) == 10)
T('Score: 0 / 10', True, 2)
T('0 of 12 mastered', len(data['CHECKLIST']) == 12)

# ---- Start ----
T(r'Option A pays ¤1000 a day for $30$ days.', ASK_KEY['start'][0][0] == '30*1000')
T(r'Option B pays $1$ cent on day $1$, $2$ cents on day $2$, $4$ cents on day $3$, and keeps doubling each day through day $30$.', all(V('2**(%d-1)' % dy) == c for dy, c in ((1, 1), (2, 2), (3, 4))))
T(r'Which option pays more in total over the $30$ days?', V('(2**30-1)/100') > 100 * V('30*1000'))
T(r"Its total first passes Option A's on day $22$.", V('(2**22-1)/100') > 22 * 1000 and V('(2**21-1)/100') < 21 * 1000)
T(r'The payment on day $30$ alone is more than $5$ million dollars', 5 * 10**6 < V('2**(30-1)/100') < 6 * 10**6)
T(r'$20\%$ is $r = 0.2$', E('20/100', '0.2'), 3)
T(r'For $20\%$ growth, $b = 1.2$.', E('1+20/100', '1.2'))

# ---- Tab 1 ----
T(r'A culture starts with $100$ bacteria.', ASK_KEY['tab1'][0][0] == '100*(1+0.2)**1')
T(r'Take $20\%$. Rule A adds $20$ each hour. Rule B adds $20\%$ of whatever is there. After $10$ hours, how do the two amounts compare?', E('20/100*100', '20'))
T('Rule B is more than double Rule A', V('100*1.2**10') > 2 * V('100+20*10'))
T('Rule B is ahead, by less than 50', V('100*1.2**10') - V('100+20*10') > 50)                     # a choice that is not right
T(r'Start with $N_0 = 100$ and add $20\%$ of the current amount each hour.', ASK_KEY['tab1'][2][0] == '100*(1+0.2)**3')
T(r'Adding $20\%$ is multiplying by $1.2$.', E('1+20/100', '1.2'), 2)
T(r'So each hour multiplies the amount by the same factor $b = 1.2$', E('1+0.2', '1.2'))
T(r'During each hour the amount rises by $0.2$ times its value at the start of that hour', E('1.2-1', '0.2'))
T(r'With $20\%$ growth per hour, the amount goes from $100$ to $200$ in about $3.8$ hours. How long does it take to go from $200$ to $400$?', R('ln(200/100)/ln(1+20/100)', '3.8') and E('400/200', '200/100'))
T('About 3.8 hours again', R('ln(400/200)/ln(1.2)', '3.8'))
T('About 7.6 hours: there is twice as much to add', E('2*3.8', '7.6') and E('(400-200)/(200-100)', '2'))
T('About 1.9 hours: the growth has sped up', E('3.8/2', '1.9'))
T(r'Test that with $N(t) = 100 \cdot 1.2^t$.', ASK_KEY['tab1'][4][0] == '(100*1.2**5)/(100*1.2**3)')
T(r'For $b = 1.2$ this is $\dfrac{\log 2}{\log 1.2} \approx 3.80$ hours. By Theorem 1 the same $3.80$ hours doubles the amount from any starting moment: from $100$ to $200$, and from $200$ to $400$.', R('ln(2)/ln(1.2)', '3.80') and E('200/100', '2') and E('400/200', '2'))
T(r'The same reasoning gives a fixed tripling time, $\dfrac{\log 3}{\log b}$.', abs(V('1.2**(ln(3)/ln(1.2))') - 3) < 1e-20)
T(r'$b^d = 2$', abs(V('1.2**(ln(2)/ln(1.2))') - 2) < 1e-20, 3)
T(r'A town of $8000$ people grows by $5\%$ each year. Find the population after $10$ years.', R('8000*(1+5/100)**10', '13031'))
T(r'Given $N_0 = 8000$, $r = 0.05$ per year, $t = 10$ years. Wanted $N(10)$.', E('5/100', '0.05'))
T(r'$b = 1 + r = 1.05$', E('1+0.05', '1.05'))
T(r'so $N(10) = 8000 \cdot 1.05^{10}$', E('1+0.05', '1.05'))
T(r'$1.05^{10} \approx 1.6289$, so $N(10) \approx 13{,}031$ people', R('8000*1.05**10', '13031'))
T(r'A sample loses $12\%$ of its mass each day. What fraction of the mass is left after $7$ days?', R('100*(1-12/100)**7', '40.9'))
T(r'Given $r = -0.12$ per day, $t = 7$ days. Wanted $\dfrac{N(7)}{N_0}$.', E('12/100', '0.12'))
T(r'Each day multiplies the mass by $0.88$.', E('1-0.12', '0.88'))
T(r'$\dfrac{N(7)}{N_0} = b^7 = 0.88^{7}$', E('1-0.12', '0.88'))
T(r'$0.88^{7} \approx 0.4087$, so about $40.9\%$ of the mass is left.', R('100*0.88**7', '40.9'))
T(r'It covers the whole pond on day $30$.', ASK_KEY['tab1'][10][0] == '30-1')
T(r'On day $25$ it covers only $\dfrac{1}{2^5} = \dfrac{1}{32}$ of the pond, about $3.1\%$.', E('30-25', '5') and R('100/2**5', '3.1'))
T(r'Is $20\%$ growth per hour for $2$ hours the same as $40\%$ growth over the two hours?', E('2*20', '40') and not E('1.2**2', '1.4'))
T(r"which is growth of $44\%$. The second hour's $20\%$ is taken on $120$, so it adds $24$ where the first hour added $20$.", E('100*(1.2**2-1)', '44') and E('0.2*120', '24') and E('0.2*100', '20'))
T(r'Suppose the same $20\%$ per hour is paid as $10\%$ each half hour, or $5\%$ each quarter hour.', E('20/2', '10') and E('20/4', '5'))
T(r'$N(t + d) - N(t) = (b^d - 1)\,N(t)$', all(abs((V('3*1.3**(%s+%s)' % (t, d)) - V('3*1.3**%s' % t)) - (V('1.3**%s' % d) - 1) * V('3*1.3**%s' % t)) < 1e-30 for t, d in (('0.4', '1.7'), ('2', '0.5'))), 3)
T(r'\boxed{N(t + d) = b^{d} \cdot N(t)}', all(abs(V('3*1.3**(%s+%s)' % (t, d)) - V('1.3**%s' % d) * V('3*1.3**%s' % t)) < 1e-30 for t, d in (('0.4', '1.7'), ('2', '0.5'))))

# ---- Tab 2 ----
T(r'The full $100\%$ is added at the end: ¤1 becomes ¤2.', E('1*(1+100/100)', '2'))
T(r'Half the rate, $50\%$, is added after six months, and $50\%$ again at the end. The second payment is $50\%$ of ¤1.50, so ¤1 becomes ¤1.50 and then ¤2.25.', E('100/2', '50') and E('1*1.5', '1.50') and E('1.5*1.5', '2.25'))
T(r'As the number of periods grows from $1$ to $2$ to $12$ to $365$ and beyond', V('(1+1/1)**1') < V('(1+1/2)**2') < V('(1+1/12)**12') < V('(1+1/365)**365') < V('e'))
T('It stays at 2 dollars: the yearly rate has not changed', V('(1+1/2)**2') > 2)                        # a choice that is not right
T('It rises but levels off below some ceiling', V('(1+1/10**9)**10**9') < V('e') < 3)
T('8760 (hourly)', E('365*24', '8760'))
T('52 (weekly)', True); T('12 (monthly)', True); T('365 (daily)', True)
T(r'Going from one period to two adds $25$ cents.', E('100*((1+1/2)**2-(1+1/1)**1)', '25'))
T(r'Going from compounding each minute to compounding each second adds less than a thousandth of a cent.', 0 < 100 * (V('(1+1/31536000)**31536000') - V('(1+1/525600)**525600')) < 0.001)
T(r'The balances never reach $2.72$.', V('e') < V('2.72'))
T(r'The ceiling is a specific number, about $2.71828$.', R('e', '2.71828'))
T(r'The third piece is $\dfrac{1}{4}$, then $\dfrac{1}{3}$, then $\dfrac{3}{8}$: it grows with $n$ but stays below $\dfrac{1}{2}$. The fourth piece stays below $\dfrac{1}{4}$, the fifth below $\dfrac{1}{8}$.',
  [Cb(n, 2) / mpf(n)**2 for n in (2, 3, 4)] == [mpf(1) / 4, mpf(1) / 3, mpf(3) / 8] and all(Cb(n, 2) / mpf(n)**2 < mpf(1) / 2 and Cb(n, 3) / mpf(n)**3 < mpf(1) / 4 and Cb(n, 4) / mpf(n)**4 < mpf(1) / 8 for n in range(1, 400)))
T(r'So each total is less than $1 + 1 + \dfrac{1}{2} + \dfrac{1}{4} + \dfrac{1}{8} + \cdots$, and that sum never passes $3$.', all(V('(1+1/%d)**%d' % (n, n)) < 3 for n in (1, 2, 3, 10, 1000, 10**6)) and abs(sum(mpf(1) / 2**j for j in range(200)) - 2) < 1e-30)
T(r'\boxed{\begin{gathered} a_1 < a_2 < a_3 < \cdots \\ \text{and} \quad a_n < 3 \ \text{ for every } n \end{gathered}}', all(V('(1+1/%d)**%d' % (n, n)) < V('(1+1/%d)**%d' % (n + 1, n + 1)) < 3 for n in range(1, 300)))
T(r'$k!$ (k factorial): the product $1 \cdot 2 \cdot 3 \cdots k$, with $0! = 1$.', Fc(0) == 1 and Fc(5) == 1 * 2 * 3 * 4 * 5)
T(r'$\dbinom{n}{k}$: the binomial coefficient $\dfrac{n(n-1)\cdots(n-k+1)}{k!}$, the number in front of $x^k$ when $(1 + x)^n$ is multiplied out.', all(Cb(n, k) == prod([n - j for j in range(k)]) / Fc(k) for n in range(1, 9) for k in range(0, n + 1)))
T(r'a_n = \left(1 + \frac{1}{n}\right)^{n} = \sum_{k=0}^{n} \binom{n}{k} \frac{1}{n^{k}}.', all(abs((1 + mpf(1) / n)**n - sum(Cb(n, k) / mpf(n)**k for k in range(n + 1))) < 1e-40 for n in range(1, 12)))
T(r'\begin{aligned} &\binom{n}{k} \frac{1}{n^{k}} \\ &= \frac{1}{k!} \cdot \frac{n}{n} \cdot \frac{n-1}{n} \cdots \frac{n-k+1}{n} \\ &= \frac{1}{k!}\left(1 - \frac{1}{n}\right) \cdots \left(1 - \frac{k-1}{n}\right). \end{aligned}',
  all(abs(Cb(n, k) / mpf(n)**k - prod([1 - mpf(j) / n for j in range(1, k)]) / Fc(k)) < 1e-40 for n in range(1, 10) for k in range(0, n + 1)))
T(r'The factors after $\dfrac{1}{k!}$ are $1 - \dfrac{j}{n}$ for $j = 1, 2, \ldots, k - 1$.', all(abs(prod([mpf(n - j) / n for j in range(k)]) - prod([1 - mpf(j) / n for j in range(1, k)])) < 1e-40 for n in range(1, 10) for k in range(0, n + 1)))
T(r'By step 4 the pieces for $k = 1, 2, 3, \ldots, n$ are at most $1$, $\dfrac{1}{2}$, $\dfrac{1}{4}$, $\ldots$, $\dfrac{1}{2^{n-1}}$, the terms of a geometric sum:', all(Cb(n, k) / mpf(n)**k <= mpf(1) / 2**(k - 1) for n in range(1, 30) for k in range(1, n + 1)) and [mpf(1) / 2**(k - 1) for k in (1, 2, 3)] == [1, mpf(1) / 2, mpf(1) / 4])
T(r'Here $N_0$ is the starting amount and $b = 1 + r$ is the growth factor for a rate $r$.', True)
T(r'Any base of logarithm gives the same $d$.', abs(mp.log(2) / mp.log(mpf('1.2')) - mp.log10(2) / mp.log10(mpf('1.2'))) < 1e-40 and abs(mp.log(2) / mp.log(mpf('1.2')) - mp.log(2, 7) / mp.log(mpf('1.2'), 7)) < 1e-40)
T(r'For $k = 0$ and $k = 1$ the piece is $1$.', all(Cb(n, 0) / mpf(n)**0 == 1 and Cb(n, 1) / mpf(n) == 1 for n in range(1, 10)))
T(r'Each factor $1 - \dfrac{j}{n}$ becomes $1 - \dfrac{j}{n+1}$, which is larger. So every piece with $k \ge 2$ gets larger, the pieces with $k = 0$ and $k = 1$ stay equal to $1$, and one new positive piece is added at the end.',
  all(1 - mpf(j) / n < 1 - mpf(j) / (n + 1) for n in range(2, 12) for j in range(1, n)) and all(Cb(n, k) / mpf(n)**k < Cb(n + 1, k) / mpf(n + 1)**k for n in range(2, 12) for k in range(2, n + 1)))
T(r'For $k \ge 1$, $k! = 1 \cdot 2 \cdot 3 \cdots k$ is a product of $1$ and $k - 1$ factors that are each at least $2$, so $k! \ge 2^{k-1}$ and $\dfrac{1}{k!} \le \dfrac{1}{2^{k-1}}$.', all(Fc(k) >= 2**(k - 1) for k in range(1, 40)))
T(r'\begin{aligned} a_n &\le 1 + \left(1 + \frac{1}{2} + \cdots + \frac{1}{2^{n-1}}\right) \\ &= 1 + \left(2 - \frac{1}{2^{n-1}}\right) < 3. \end{aligned}',
  all(sum(mpf(1) / 2**j for j in range(n)) == 2 - mpf(1) / 2**(n - 1) and (1 + mpf(1) / n)**n <= 1 + sum(mpf(1) / 2**j for j in range(n)) < 3 for n in range(1, 40)))
T(r'By Theorem 2, $e$ lies between $a_1 = 2$ and $3$.', 2 < V('e') < 3 and E('(1+1/1)**1', '2'))
T('Jacob Bernoulli met this limit in 1683 while studying compound interest. Leonhard Euler later gave it the letter $e$.', True)        # checked against the MacTutor history of e
T(r'Let $m = \dfrac{n}{r}$. Then $\dfrac{r}{n} = \dfrac{1}{m}$ and $n = mr$.', all(abs(r / n - 1 / (n / r)) < 1e-40 and abs(n - (n / r) * r) < 1e-40 for n, r in ((mpf(7), mpf('0.3')), (mpf(40), mpf(2)))))
T(r'\boxed{\lim_{n \to \infty} \left(1 + \frac{r}{n}\right)^{n} = e^{r}}', all(abs(V('(1+%s/10**12)**10**12' % r) - V('exp(%s)' % r)) < 1e-9 for r in ('0.5', '1', '2', '0.06')))
T(r'\boxed{A = P\,e^{rt}}', abs(V('2000*(1+0.05/10**12)**(10**12*3)') - V('2000*exp(0.05*3)')) < 1e-6)
T(r'For $P = 1$, $r = 1$ and $t = 1$ it gives $A = e$.', E('1*exp(1*1)', 'e'))
T(r'An account starts with ¤2000 at a yearly rate of $5\%$. Find the balance after $3$ years with quarterly compounding and with continuous compounding.', R('2000*(1+0.05/4)**(4*3)', '2321.51') and R('2000*exp(0.05*3)', '2323.67'))
T(r'Given $P = 2000$, $r = 0.05$, $t = 3$. Quarterly means $n = 4$.', E('5/100', '0.05') and E('12/3', '4'))
T(r'2000 \cdot 1.0125^{12} \approx 2321.51', E('1+0.05/4', '1.0125') and E('4*3', '12'))
T(r'2000\,e^{0.15} \approx 2323.67', E('0.05*3', '0.15'))
T(r'Continuous compounding pays about $2.16$ dollars more over the three years.', R('2000*exp(0.15)-2000*1.0125**12', '2.16') and E('2323.67-2321.51', '2.16'))
T(r'Can the balance after one year be more than ¤3? What about ¤2.75?', V('e') < V('2.75'))
T(r'the balance after one year is below $e \approx 2.71828$, so it is below ¤2.72', V('e') < V('2.72'))
T(r'Bank X: $1.01^{12} \approx 1.1268$. Bank Y: $1.125$. Bank X pays more, by a small margin.', V('1.01**12') > V('1.125') and V('1.01**12') - V('1.125') < 0.01)

# ---- Tab 3 ----
T(r'On the curve $y = 2^x$, the point at $x = 3$ is twice as high as the point at $x = 2$.', E('2**3', '2*2**2'))
T('The slope at 3 is twice the slope at 2', E('2**3*ln(2)', '2*(2**2*ln(2))'))
T('The slope at 3 is four times the slope at 2', not E('2**3*ln(2)', '4*(2**2*ln(2))'))                # a choice that is not right
T(r'Base $0.5$ gives a falling curve, so its slopes are negative.', V('ln(0.5)') < 0)
T(r'The slope of $2^x$ at $x = 0$ is about $0.6931$, and the slope of $3^x$ at $x = 0$ is about $1.0986$.', R('ln(2)', '0.6931') and R('ln(3)', '1.0986'))
T(r'It equals $2^3 \cdot \dfrac{2^{0.001} - 1}{0.001}$, and the second factor is about $0.6934$, the same number as at $x = 0$.', E('(2**3.001-2**3)/0.001', '2**3*(2**0.001-1)/0.001') and R('(2**0.001-1)/0.001', '0.6934'))
T(r'\boxed{\frac{d}{dx}\,a^{x} = L(a) \cdot a^{x}}', all(abs((V('%s**(%s+10**-25)' % (a, x)) - V('%s**%s' % (a, x))) * 10**25 - V('ln(%s)*%s**%s' % (a, a, x))) < 1e-20 for a, x in (('2', '3'), ('0.5', '1.2'), ('3', '-1'))))
T(r'$L(a) = \lim\limits_{h \to 0} \dfrac{a^{h} - 1}{h}$', all(abs((V('%s**(10**-25)' % a) - 1) * 10**25 - V('ln(%s)' % a)) < 1e-20 for a in ('2', '3', '0.5', '10')), 2)
T(r"for $N(t) = N_0\,b^t$, the derivative is $N'(t) = L(b) \cdot N(t)$", abs((V('5*1.2**(2+10**-25)') - V('5*1.2**2')) * 10**25 - V('ln(1.2)*5*1.2**2')) < 1e-20)
T(r'The power rule $\dfrac{d}{dx}\,x^n = n\,x^{n-1}$ is for a variable base and a constant exponent.', abs((V('(1.3+10**-25)**2.5') - V('1.3**2.5')) * 10**25 - V('2.5*1.3**1.5')) < 1e-20)
T(r'the derivative is not $x \cdot 2^{x-1}$. A quick check: at $x = 0$ that expression equals $0$, but the curve $y = 2^x$ is rising there, with slope about $0.6931$.', E('0*2**(0-1)', '0') and R('ln(2)', '0.6931'))
T(r'$L(2) \approx 0.6931$ is below $1$, and $L(3) \approx 1.0986$ is above $1$. So somewhere between $2$ and $3$ there should be a base with $L(a) = 1$.', V('ln(2)') < 1 < V('ln(3)') and 2 < V('e') < 3)
T(r'lines up with the dashed line $y = 1 + x$, which has slope $1$', True)
T(r'The base lies between $2.718$ and $2.719$: the slope at $0$ is about $0.9999$ for $a = 2.718$ and about $1.0003$ for $a = 2.719$.', R('ln(2.718)', '0.9999') and R('ln(2.719)', '1.0003') and V('2.718') < V('e') < V('2.719'))
T(r'move the base by $0.001$ at a time until the slope at $0$ changes from below $1$ to above $1$', V('ln(2.718)') < 1 < V('ln(2.718+0.001)'))
T(r'With $h = 0.0001$ the quotient is about $2.0797$, slightly above $L(8)$', R('(8**0.0001-1)/0.0001', '2.0797') and V('(8**0.0001-1)/0.0001') > V('ln(8)'))
T(r'The numbers suggest two rules: $L(2 \cdot 3) = L(2) + L(3)$ and $L(2^3) = 3 \cdot L(2)$.', E('ln(2*3)', 'ln(2)+ln(3)') and E('ln(2**3)', '3*ln(2)'))
T(r'Find the tangent line to $y = 2^x$ at $x = 1$. Use $L(2) \approx 0.6931$.', R('ln(2)', '0.6931'))
T(r"Given $f(x) = 2^x$, the point $x = 1$, and $L(2) \approx 0.6931$. Wanted the line through $(1, f(1))$ with slope $f'(1)$.", True)
T(r'Line. $y = 2 + 1.3862\,(x - 1)$.', E('2**1', '2') and E('0.6931*2', '1.3862'))
T(r'Check in the figure at the top of this tab: base $2$, point at $x = 1$.', True)
T(r'The slope at $x = 0$ is about $-0.6931$, the negative of $L(2)$.', R('-ln(0.5)', '0.6931') and E('ln(0.5)', '-ln(2)'))
T(r'$\tfrac{1}{2} = 2^{-1}$, and the rule $L(a^c) = c \cdot L(a)$ with $c = -1$ gives $L\!\left(\tfrac{1}{2}\right) = -L(2)$.', E('1/2', '2**-1') and E('ln(1/2)', '-1*ln(2)'))
T(r'For base $1$ the function is $1^x = 1$, a horizontal line, so $L(1) = 0$. A logarithm also sends $1$ to $0$', E('ln(1)', '0'))
T('Have you seen 2.718 before?', R('e', '2.718'))
T(r'The hunt for a base with slope $1$ at $x = 0$ ended between $2.718$ and $2.719$. The compounding limit in tab 2 was $e = 2.71828\ldots$', V('2.718') < V('e') < V('2.719') and str(V('e'))[:7] == '2.71828')

# ---- Tab 4 ----
T(r'Tab 3 found a base near $2.718$ whose slope equals its height.', R('e', '2.718'))
T(r'about $2.71828$ (tab 2)', R('e', '2.71828'))
T(r'$a^{h} = 1 + h$', True, 1)
T(r'You have computed $2$, $2.25$ and $2.4414$ before on this sheet. Where?', E('(1+1/1)**1', '2') and E('(1+1/2)**2', '2.25') and R('(1+1/4)**4', '2.4414'))
T(r'\boxed{\begin{gathered} \lim_{h \to 0} \frac{e^{h} - 1}{h} = 1, \\ \text{so} \quad \frac{d}{dx}\,e^{x} = e^{x} \end{gathered}}', abs((V('exp(10**-25)') - 1) * 10**25 - 1) < 1e-20 and abs((V('exp(1.7+10**-25)') - V('exp(1.7)')) * 10**25 - V('exp(1.7)')) < 1e-20)
T(r'Fact A: $\left(1 + \dfrac{1}{n}\right)^{n} < e < \left(1 + \dfrac{1}{n}\right)^{n+1}$ for every positive whole number $n$.', all((1 + mpf(1) / n)**n < mp.e < (1 + mpf(1) / n)**(n + 1) for n in list(range(1, 300)) + [10**4, 10**7]))
T(r'\begin{gathered} 1 + \frac{1}{n} < e^{1/n} \\ \text{and} \quad e^{1/(n+1)} < 1 + \frac{1}{n}. \end{gathered}', all(1 + mpf(1) / n < mp.exp(mpf(1) / n) and mp.exp(mpf(1) / (n + 1)) < 1 + mpf(1) / n for n in list(range(1, 300)) + [10**4, 10**7]))
T(r'Let $0 < h \le \dfrac{1}{2}$. Choose the whole number $n \ge 2$ with $\dfrac{1}{n+1} < h \le \dfrac{1}{n}$.', all(SQ(h)[0] >= 2 and mpf(1) / (SQ(h)[0] + 1) < mpf(h) <= mpf(1) / SQ(h)[0] for h in HS))
T(r'\begin{gathered} 1 + \frac{1}{n+1} < e^{h} < 1 + \frac{1}{n-1}, \\ \text{so} \quad \frac{1}{n+1} < e^{h} - 1 < \frac{1}{n-1}. \end{gathered}', all(1 + mpf(1) / (SQ(h)[0] + 1) < mp.exp(mpf(h)) < 1 + mpf(1) / (SQ(h)[0] - 1) for h in HS))
T(r'\frac{n}{n+1} < \frac{e^{h} - 1}{h} < \frac{n+1}{n-1}.', all(mpf(SQ(h)[0]) / (SQ(h)[0] + 1) < (mp.exp(mpf(h)) - 1) / mpf(h) < mpf(SQ(h)[0] + 1) / (SQ(h)[0] - 1) for h in HS))
T(r'both $\dfrac{n}{n+1}$ and $\dfrac{n+1}{n-1}$ approach $1$', abs(mpf(10**9) / (10**9 + 1) - 1) < 1e-8 and abs(mpf(10**9 + 1) / (10**9 - 1) - 1) < 1e-8)
T(r'falls toward $e$ from above: $4$, $3.375$, $3.1605$, and so on down to $2.7196$ at $n = 1000$', E('(1+1/1)**2', '4') and E('(1+1/2)**3', '3.375') and R('(1+1/3)**4', '3.1605') and R('(1+1/1000)**1001', '2.7196') and V('(1+1/1000)**1001') > V('e'))
T(r'In general, the tangent at $x$ reaches the axis exactly $1$ unit to the left of $x$.', all(abs(V('exp(%s)' % x) + V('exp(%s)' % x) * ((V(x) - 1) - V(x))) < 1e-40 for x in ('2', '0.3', '5')))
T(r'The tangent is $y = e^2 + e^2 (x - 2)$, which is $0$ when $x - 2 = -1$.', E('exp(2)+exp(2)*(1-2)', '0'))
T(r'The answer is between $0.6$ and $0.7$.', V('0.6') < V('ln(2)') < V('0.7'))
T(r'The answer is a little above $1$.', 1 < V('ln(3)') < V('1.2'))
T(r'we have $a = e^{\ln a}$ and so $a^{h} = e^{h \ln a}$', E('exp(ln(7))', '7'))
T(r'\boxed{\begin{aligned} L(a) &= \ln a \\ \frac{d}{dx}\,a^{x} &= a^{x} \ln a \\ \frac{d}{dx}\,e^{kx} &= k\,e^{kx} \end{aligned}}', all(abs((V('exp(%s*(%s+10**-25))' % (k, x)) - V('exp(%s*%s)' % (k, x))) * 10**25 - V('%s*exp(%s*%s)' % (k, k, x))) < 1e-18 for k, x in (('3', '0.4'), ('-2', '1'), ('0.5', '2'))))
T(r'For $k = 0$ the function $e^{0 \cdot x} = 1$ is constant, and its derivative is $0 = 0 \cdot e^{0 \cdot x}$', E('exp(0*3)', '1'))
T(r'Find the slope at $x = 0$ of $f(x) = 5e^{x}$, of $g(x) = 10^{x}$ and of $p(x) = e^{-2x}$.', True)
T(r"Given $f(x) = 5e^x$, $g(x) = 10^x$, $p(x) = e^{-2x}$. Wanted $f'(0)$, $g'(0)$ and $p'(0)$.", True)
T(r"$f'(x) = 5e^{x}$, so $f'(0) = 5 \cdot 1 = 5$", E('5*exp(0)', '5'))
T(r"By Theorem 6, $g'(x) = 10^{x} \ln 10$, so $g'(0) = \ln 10 \approx 2.3026$.", E('10**0*ln(10)', 'ln(10)'))
T(r"By Theorem 6 with $k = -2$, $p'(x) = -2e^{-2x}$, so $p'(0) = -2$.", E('-2*exp(-2*0)', '-2'))
T(r'All three functions have height $1$ or $5$ at $x = 0$, and each slope is the height times a constant: $1$, $\ln 10$ and $-2$.', E('5*exp(0)', '5') and E('10**0', '1') and E('exp(-2*0)', '1'))

# ---- Tab 5 ----
T(r'With steps of length $\dfrac{1}{4}$, what height does the path reach at $x = 1$?', R('(1+1/4)**4', '2.44'))
T('Exactly 2: the slope starts at 1, so the height rises by 1', E('1+1*1', '2') and not E('(1+1/4)**4', '2'))        # a choice that is not right
T('About 2.44', R('(1+1/4)**4', '2.44'))
T('About 2.72', R('e', '2.72') and not R('(1+1/4)**4', '2.72'))                                                   # a choice that is not right
T(r'Choose $4$ steps below and read the height at $x = 1$.', E('4*(1/4)', '1'))
T(r'Use $h = 0.25$. In one step the height rises by slope $\times$ step $=$ height $\times\ 0.25$. So each step multiplies the height by $1.25$.', E('1+0.25', '1.25'))
T(r'You have met $1.25^4$ twice already on this sheet. Where?', E('1+1/4', '1.25') and ASK_KEY['tab2'][1][0] == '(1+1/4)**4' and ASK_KEY['tab4'][2][0] == '(1+1/4)**4')
T(r'As the steps shrink, the height at $x = 1$ approaches $e \approx 2.7183$.', R('e', '2.7183'))
T(r'The path arrives at height $\left(1 + \dfrac{x}{n}\right)^{n}$, and by Theorem 3 this approaches $e^{x}$.', abs(V('(1+1.7/10**12)**10**12') - V('exp(1.7)')) < 1e-9)
T(r'$g(0) = f(0)\,e^{0} = 1 \cdot 1 = 1$', E('exp(0)', '1'))
T(r'The derivative of $e^{-x}$ is $-e^{-x}$ (Theorem 6 with $k = -1$).', abs((V('exp(-(0.7+10**-25))') - V('exp(-0.7)')) * 10**25 + V('exp(-0.7)')) < 1e-20)
T(r"\boxed{\begin{gathered} f'(x) = k\,f(x) \ \text{ for all } x \\ \text{and} \quad f(0) = C \\ \text{exactly when} \quad f(x) = C\,e^{kx} \end{gathered}}", all(abs((V('%s*exp(%s*(%s+10**-25))' % (c, k, x)) - V('%s*exp(%s*%s)' % (c, k, x))) * 10**25 - V('%s*%s*exp(%s*%s)' % (k, c, k, x))) < 1e-18 for c, k, x in (('2', '3', '0.4'), ('8', '-0.5', '2'))))
T(r"With $k = 1$ and $C = 1$: the only function with $f' = f$ and $f(0) = 1$ is $f(x) = e^{x}$.", E('1*exp(1*0)', '1'))
T(r"By Theorem 6, $f'(x) = C \cdot k\,e^{kx} = k\,f(x)$. Also $f(0) = C\,e^{0} = C$.", E('4*exp(0)', '4'))
T(r"\begin{aligned} g'(x) &= f'(x)\,e^{-kx} \\ &\quad + f(x) \cdot \left(-k\,e^{-kx}\right). \end{aligned}", True)
T(r"\begin{aligned} g'(x) &= k\,f(x)\,e^{-kx} - k\,f(x)\,e^{-kx} \\ &= 0. \end{aligned}", True)
T(r'For growth of $20\%$ per hour, $b = 1.2$ and $k = \ln 1.2 \approx 0.1823$. At each instant the culture grows at a rate of about $18.23\%$ of its size per hour, and over a full hour that compounds to exactly $20\%$.', E('1+20/100', '1.2') and R('100*ln(1.2)', '18.23') and abs(V('100*(exp(ln(1.2))-1)') - 20) < 1e-30)
T(r'with $b = e^{k}$ and $k = \ln b$', abs(V('exp(ln(1.2))') - V('1.2')) < 1e-40, 2)
T(r'The doubling time is $\dfrac{\ln 2}{k}$.', abs(V('exp(0.3*(ln(2)/0.3))') - 2) < 1e-40)
T(r'A culture of $500$ bacteria grows at a rate equal to $0.3$ times its size per hour. Find $N(t)$, the size after $4$ hours, and the doubling time.', R('500*exp(0.3*4)', '1660') and R('ln(2)/0.3', '2.31'))
T(r"Given $N'(t) = 0.3\,N(t)$ and $N(0) = 500$. Wanted $N(t)$, $N(4)$, and the time $T$ with $N(T) = 1000$.", E('2*500', '1000'))
T(r'By Theorem 7 with $k = 0.3$ and $C = 500$: $N(t) = 500\,e^{0.3t}$.', E('500*exp(0.3*0)', '500'))
T(r'$N(4) = 500\,e^{1.2} \approx 1660$ bacteria', E('0.3*4', '1.2'))
T(r'$500\,e^{0.3T} = 1000$ means $e^{0.3T} = 2$, so $0.3T = \ln 2$ and $T = \dfrac{\ln 2}{0.3} \approx 2.31$ hours.', E('1000/500', '2') and abs(V('500*exp(0.3*(ln(2)/0.3))') - 1000) < 1e-30)
T(r'In one hour the culture is multiplied by $e^{0.3} \approx 1.3499$. A continuous rate of $0.3$ per hour is growth of about $35.0\%$ per hour, not $30\%$.', R('100*(exp(0.3)-1)', '35.0') and E('100*0.3', '30'))
T(r"Solve $y' = -0.5\,y$ with $y(0) = 8$. Find $y(2)$ and the time it takes $y$ to fall to half its value.", R('8*exp(-0.5*2)', '2.9430') and R('ln(2)/0.5', '1.3863'))
T(r"Given $y'(x) = -0.5\,y(x)$ and $y(0) = 8$. Wanted $y(x)$, $y(2)$, and the halving time $T$.", True)
T(r'By Theorem 7 with $k = -0.5$ and $C = 8$: $y(x) = 8\,e^{-0.5x}$.', E('8*exp(-0.5*0)', '8'))
T(r'$y(2) = 8\,e^{-1} \approx 2.9430$', E('-0.5*2', '-1'))
T(r'$e^{-0.5T} = \dfrac{1}{2}$ means $-0.5T = \ln \dfrac{1}{2} = -\ln 2$, so $T = \dfrac{\ln 2}{0.5} \approx 1.3863$.', abs(V('exp(-0.5*(ln(2)/0.5))') - V('1/2')) < 1e-40)
T(r'The halving time $\dfrac{\ln 2}{|k|}$ plays the role that the doubling time plays for growth', abs(V('exp(-0.5*(ln(2)/0.5))') - V('1/2')) < 1e-40)
T(r'By Theorem 7 with $k = 1$ and $C = 0$, the only solution is $f(x) = 0 \cdot e^{x} = 0$ for every $x$.', E('0*exp(3)', '0'))
T(r'Sheet 2 studies a number whose square is $-1$', True)

# ---- Summary, flashcards and practice data ----
# labels of the summary figures
U('summary', '100', True, 2); U('summary', '120', E('100*1.2', '120')); U('summary', '144', E('100*1.2**2', '144')); U('summary', '172.8', E('100*1.2**3', '172.8'))
U('summary', 't = 0', True); U('summary', 't = 1', True); U('summary', 't = 2', True); U('summary', 't = 3', True)
U('summary', '×1.2', E('120/100', '1.2') and E('144/120', '1.2') and E('172.8/144', '1.2'), 3); U('summary', 'each hour multiplies by 1.2', E('1+20/100', '1.2'))
U('summary', '200', E('2*100', '200')); U('summary', '400', E('2*200', '400')); U('summary', '3.8 hours', R('ln(2)/ln(1.2)', '3.8'), 2)
U('summary', 'e ≈ 2.718', R('e', '2.718')); U('summary', '2.25', E('(1+1/2)**2', '2.25')); U('summary', '2.7146', R('(1+1/365)**365', '2.7146'))
U('summary', '12', True); U('summary', '52', True); U('summary', '365', True)
U('summary', '1.65', R('exp(0.5)', '1.65')); U('summary', '2.72', R('exp(1)', '2.72')); U('summary', '7.39', R('exp(2)', '7.39'))
U('summary', 'r = 0.5', True); U('summary', 'r = 1', True); U('summary', 'r = 2', True)
U('summary', 'height 2', E('2**1', '2')); U('summary', 'slope 1.39', R('2**1*ln(2)', '1.39')); U('summary', 'height 4', E('2**2', '4')); U('summary', 'slope 2.77', R('2**2*ln(2)', '2.77'))
U('summary', 'slope = 0.6931 × height', R('ln(2)', '0.6931'))
U('summary', '2x: 0.6931', R('ln(2)', '0.6931')); U('summary', 'ex: 1', E('ln(e)', '1')); U('summary', '3x: 1.0986', R('ln(3)', '1.0986'))
U('summary', 'e ≈ 2.7183', R('e', '2.7183')); U('summary', '2.4414', R('(1+1/4)**4', '2.4414'))
U('summary', 'run 1', True); U('summary', 'x − 1', True); U('summary', '(0, 1)', E('2**0', '1')); U('summary', 'start: (0, 1)', E('exp(0)', '1'))
T(r'Example: the slope of $2^x$ at $x = 3$ is $8 \ln 2 \approx 5.55$.', E('2**3', '8'))
T(r'The tangent at $x$ meets the $x$-axis at $x - 1$.', E('exp(2)+exp(2)*((2-1)-2)', '0'))
T(r'solving $\dfrac{a^h - 1}{h} = 1$ gives $a = (1 + h)^{1/h}$', all(abs((V('(1+%s)**(1/%s)' % (h, h)) ** V(h) - 1) / V(h) - 1) < 1e-40 for h in ('0.5', '0.01')))
T(r'Example: $1000\,e^{0.3} \approx 1349.86$.', True)
T(r'The derivative of $2^x$ is not $x \cdot 2^{x-1}$.', abs((V('2**(1+10**-25)') - 2) * 10**25 - 1) > 0.3)
T(r'Example: $100$, $120$, $144$, $172.8$ with $b = 1.2$.', all(E('100*1.2**%d' % t, x) for t, x in enumerate(('100', '120', '144', '172.8'))))
T(r'Example: $b = 1.2$ gives $d \approx 3.80$ hours.', R('ln(2)/ln(1.2)', '3.80'))
T(r'Going from $100$ to $200$ takes as long as going from $200$ to $400$.', E('200/100', '400/200'))
T(r'The values $2$, $2.25$, $2.4414$, $2.6130$, $2.7146$ rise and stay below $3$.', all(R('(1+1/%d)**%d' % (n, n), lit) for n, lit in ((1, '2'), (2, '2.25'), (4, '2.4414'), (12, '2.6130'), (365, '2.7146'))))
T(r'$2$, $2.25$, $2.4414$, $2.6130$, $2.7146$. They rise, by less each time.', all(R('(1+1/%d)**%d' % (n, n), lit) for n, lit in ((1, '2'), (2, '2.25'), (4, '2.4414'), (12, '2.6130'), (365, '2.7146'))) and V('(1+1/2)**2-(1+1/1)**1') > V('(1+1/4)**4-(1+1/2)**2') > V('(1+1/12)**12-(1+1/4)**4') > V('(1+1/365)**365-(1+1/12)**12'))
T(r'The values of $\left(1 + \frac{1}{n}\right)^{n}$ for $n = 1, 2, 4, 12, 365$', True)
T(r'Example: $b = 1.2$ gives $k \approx 0.1823$.', R('ln(1.2)', '0.1823'))
T(r'A growth of $20\%$ per hour is a continuous rate of about $18.23\%$ per hour.', R('100*ln(1+20/100)', '18.23'))
T(r'$e$ is a number, about $2.71828$. It is not a variable.', R('e', '2.71828'))
T(r'Two steps of $20\%$ make $44\%$, not $40\%$.', E('100*(1.2**2-1)', '44') and E('2*20', '40'))
T(r'For $b = 1.2$, $k \approx 0.1823$, not $0.2$.', R('ln(1.2)', '0.1823') and E('1.2-1', '0.2'))
T(r'You can enter a decimal such as 2.25 or a fraction such as 9/4.', E('9/4', '2.25'))
T(r'Growth of $20\%$ per hour means $b = 1.2$.', E('1+20/100', '1.2'))
T(r'A rise of $8\%$ gives $b = 1.08$. A fall of $12\%$ gives $b = 0.88$.', E('1+8/100', '1.08') and E('1-12/100', '0.88'))
T(r'From $100$ at $20\%$: $120$, $140$, $160$ against $120$, $144$, $172.8$.', all(E('100+20*%d' % (t + 1), x) for t, x in enumerate(('120', '140', '160'))) and all(E('100*1.2**%d' % (t + 1), x) for t, x in enumerate(('120', '144', '172.8'))))
T(r'For $b = 1.2$: about $3.80$ hours.', R('ln(2)/ln(1.2)', '3.80'))
T(r'Two increases of $20\%$ in a row: the total increase', True)
T(r'$44\%$, because $1.2^2 = 1.44$.', E('100*(1.2**2-1)', '44'))
T(r'With $b = 0.88$, $40.9\%$ is left after $7$ steps.', R('100*0.88**7', '40.9'))
T(r'For $r = 0.5$ the ceiling is about $1.6487$.', R('exp(0.5)', '1.6487'))
T(r'Example: $1000$ dollars at $6\%$ for $5$ years gives $1000\,e^{0.3} \approx 1349.86$ dollars.', E('6/100*5', '0.3'))
T(r'For $b = 1.2$: $k \approx 0.1823$.', R('ln(1.2)', '0.1823'))
T(r'For $k = 0.05$ per year: about $13.86$ years.', R('ln(2)/0.05', '13.86'))
T(r'With $b = 1.2$ and $d = 1$ the multiple is $0.2$: from $100$ the change is $20$, and from $144$ it is $28.8$.', E('1.2**1-1', '0.2') and E('0.2*100', '20') and E('0.2*144', '28.8'))
T(r'The decimal $2.718$ is an approximation: $e = 2.718281828\ldots$, and the digits do not end.', R('e', '2.718'))
T(r'The sum $1 + \frac{1}{2} + \frac{1}{4} + \frac{1}{8} + \cdots$ equals $2$.', abs(sum(mpf(1) / 2**j for j in range(200)) - 2) < 1e-40)
T(r'As the sum $1 + \frac{1}{2} + \frac{1}{4} + \frac{1}{8} + \cdots$', abs(sum(mpf(1) / 2**j for j in range(200)) - 2) < 1e-40 and V('e') > 2)      # a choice that is not right
T(r'As the decimal $2.718$', not E('e', '2.718'))                                                              # a choice that is not right
T(r'It rises as $n$ grows and stays below $3$', all(V('(1+1/%d)**%d' % (n, n)) < V('(1+1/%d)**%d' % (n + 1, n + 1)) < 3 for n in range(1, 60)))
T(r'It falls as $n$ grows and stays above $2$', V('(1+1/2)**2') > V('(1+1/1)**1'))                              # a choice that is not right
T(r'so $a_n < 3$. The first terms are $2$, $2.25$ and about $2.3704$, so the sequence does not fall.', E('(1+1/1)**1', '2') and E('(1+1/2)**2', '2.25') and R('(1+1/3)**3', '2.3704'))
T(r'The formula with $365$ is daily compounding: close to the continuous value, and below it.', 0 < V('exp(0.05*3)') - V('(1+0.05/365)**(365*3)') < 0.001)
T(r'The height reaches $e$ at $x = \frac{1}{\ln a}$, a different number: for $a = 2$ it is about $1.4427$, while $L(2) \approx 0.6931$.', R('1/ln(2)', '1.4427') and abs(V('2**(1/ln(2))') - V('e')) < 1e-40)
T(r'The height at $x = 1$ is $a$. The slope at $x = 1$ is $L(a) \cdot a$, by Theorem 4.', True)
T(r'Check with $a = 2$: $L(2) \approx 0.6931$, and $\ln 2 \approx 0.6931$. The other options give $\log_{10} 2 \approx 0.3010$, $2 \ln 2 \approx 1.3863$ and $\frac{1}{2} = 0.5$.', R('ln(2)/ln(10)', '0.3010') and R('2*ln(2)', '1.3863'))
T(r'Each day multiplies the amount by $0.9$. Multiply three of those factors, then write the result as a percent.', E('1-10/100', '0.9') and DRILL_KEY[3][0] == '100*(1-10/100)**3')
T(r'The time it takes to rise from $300$ to $600$ equals the time it takes to rise from $600$ to $1200$.', E('600/300', '1200/600'))
T(r'Once $n$ is large enough, $\left(1 + \dfrac{1}{n}\right)^{n}$ is larger than $3$.', V('e') < 3)                    # a false statement of the drill
T(r'The derivative of $2^{x}$ is $x \cdot 2^{x - 1}$.', abs((V('2**(1+10**-25)') - 2) * 10**25 - 1) > 0.3)           # a false statement of the drill
T(r'At the point of the curve $y = e^{x}$ where the height is $10$, the slope is $10$.', abs((V('exp(ln(10)+10**-25)') - 10) * 10**25 - 10) < 1e-18)

# ── claims found by reading the numbers the fifth sweep missed ──
T(r'$n = 2$: $\left(1 + \dfrac{1}{2}\right)^{2} = 1 + 1 + \dfrac{1}{4}$', E('(1+1/2)**2', '1+1+1/4'))
T(r'$n = 3$: $\left(1 + \dfrac{1}{3}\right)^{3} = 1 + 1 + \dfrac{1}{3} + \dfrac{1}{27}$', E('(1+1/3)**3', '1+1+1/3+1/27'))
T(r'$n = 4$: $\left(1 + \dfrac{1}{4}\right)^{4}$ $= 1 + 1 + \dfrac{3}{8} + \dfrac{1}{16} + \dfrac{1}{256}$', E('(1+1/4)**4', '1+1+3/8+1/16+1/256'))
T(r'Every line starts with $1 + 1$.', all(Cb(n, 0) + Cb(n, 1) / mpf(n) == 2 for n in (2, 3, 4)))
T(r'Given $P = 2000$, $r = 0.05$, $t = 3$. Quarterly means $n = 4$. Wanted $A$ for $n = 4$, and $A$ for continuous compounding.', E('1+0.05/4', '1.0125') and E('4*3', '12') and corpus.count(r'= 2000 \cdot 1.0125^{12}') == 1)
T(r'Use $A = P\,e^{rt}$ with $rt = 0.06 \cdot 5$.', R('1000*exp(0.06*5)', '1349.86') and corpus.count(r'1000 is invested at $6\%$ per year, compounded continuously. Enter the balance after $5$ years, to the nearest cent.') == 1)
U('tab3', r'Base $2$: $\dfrac{2^h - 1}{h}$', R('(2**0.1-1)/0.1', '0.7177'))
U('tab3', r'Base $3$: $\dfrac{3^h - 1}{h}$', R('(3**0.1-1)/0.1', '1.1612'))
T(r'Height. $f(1) = 2^1 = 2$.', corpus.count(r'Worked example: a tangent line to $y = 2^x$') == 1)
T(r'Slope $=$ height $\cdot\ L(2) \approx 8 \cdot 0.6931 = 5.5448$, about $5.54$.', E('8*0.6931', '5.5448') and E('2**3', '8') and R('ln(2)', '0.6931'))
T(r'The height at $x = 2$ is $3^2 = 9$. Multiply it by $L(3)$.', E('3**2', '9'))
T(r'Put $h = 1$ into $(1 + h)^{1/h}$.', E('(1+1)**(1/1)', '2'))
T(r'For $h = \dfrac{1}{2}$ the exponent $\dfrac{1}{h}$ is $2$.', E('1/(1/2)', '2'))
T(r'For $h = \dfrac{1}{4}$ the exponent $\dfrac{1}{h}$ is $4$.', E('1/(1/4)', '4'))
T(r'At $x = 1$. The tangent is $y = e^2 + e^2 (x - 2)$, which is $0$ when $x - 2 = -1$.', abs(m('exp(2)+exp(2)*(1-2)')) < 1e-40)
T(r'After $4$ hours. $N(4) = 500\,e^{1.2} \approx 1660$ bacteria.', R('500*exp(0.3*4)', '1660') and E('0.3*4', '1.2'))
T(r'At $x = 2$. $y(2) = 8\,e^{-1} \approx 2.9430$.', R('8*exp(-0.5*2)', '2.9430'))
T(r'Differentiating a polynomial of degree $n \ge 1$ lowers the degree to $n - 1$, so the derivative cannot equal the polynomial. A nonzero constant has derivative $0$, which is not the constant.', True)

# ── claims found by the planted inequality, sign and letter changes ──
AN = lambda n: (1 + mpf(1) / n) ** n
T(r'Therefore $a_n < a_{n+1}$.', all(AN(n) < AN(n + 1) for n in range(1, 400)))
T(r'Each piece of the expansion grows with $n$, so $a_n < a_{n+1}$. And the pieces are bounded by $1 + 1 + \frac{1}{2} + \frac{1}{4} + \cdots$, so $a_n < 3$.', all(AN(n) < AN(n + 1) < 3 for n in range(1, 400)) and 1 + sum(mpf(1) / 2**j for j in range(200)) <= 3)
U('tab2', r'Theorem 3: the ceiling for a yearly rate r shown below for r > 0', True)
U('tab2', r'Why Theorem 3 holds, for r > 0', True)
T(r'Compute $1 + 1 \div 12$ first, then raise the result to the power $12$.', R('(1+1/12)**12', '2.6130'))
T(r'Compute $1 + 1 \div 365$ first, then raise the result to the power $365$.', R('(1+1/365)**365', '2.7146'))
T(r'Write each piece as a decimal and add: $1 + 1 + 0.3333 + 0.0370$.', abs(m('1+1+0.3333+0.0370') - m('64/27')) < mpf('0.0001') and R('1/3', '0.3333') and R('1/27', '0.0370'))
T(r'Bank X multiplies by $1 + \dfrac{0.12}{12}$ each month for $12$ months. Compare that product with $1.125$.', m('(1+0.12/12)**12') > m('1.125') and E('1+0.125', '1.125'))
T(r'For $a = 2$, $x = 3$ and $h = 0.001$, the quotient $\dfrac{2^{3.001} - 2^{3}}{0.001}$ equals $2^3$ times what number? Give four decimal places.', R('(2**3.001-2**3)/0.001/2**3', '0.6934') and E('3+0.001', '3.001'))
T(r'By the exponent rule $a^{x + h} = a^{x} \cdot a^{h}$, the top is $a^{x} \cdot a^{h} - a^{x}$.', all(abs(mpf(a)**(x + h) - mpf(a)**x - (mpf(a)**x * mpf(a)**h - mpf(a)**x)) < 1e-40 for a, x, h in ((2, 3, mpf('0.5')), (mpf('0.7'), -1, 2))))
T(r'The top equals $a^x \cdot a^h - a^x$.', True)
T(r'Slide the base until the tangent at $x = 0$ lines up with the dashed line $y = 1 + x$, which has slope $1$.', True)
U('tab3', r'$y = a^x$tangent at $x = 0$the line $y = 1 + x$ (dashed)', True)
T(r'That line starts at $(0, 1)$, so the curve must pass through $(h,\ 1 + h)$.', True)
T(r'is multiplied by $1 + h$ in that period, and by $(1 + h)^{1/h}$ over a whole year. In this tab, a curve whose slope over a step of length $h$ is $1$ rises from $1$ to $1 + h$ over that step.', all(abs(((1 + mpf(h))**(1 / mpf(h)))**mpf(h) - (1 + mpf(h))) < 1e-40 for h in HS))
T(r'The plan. Squeeze $e^h - 1$ between two simple fractions when $h$ is small and positive. Divide by $h$, and show that both bounds approach $1$. Then handle negative $h$.', all(mpf(1) / (SQ(h)[0] + 1) < mp.exp(mpf(h)) - 1 < mpf(1) / (SQ(h)[0] - 1) for h in HS))
T(r'Let $0 < h \le \dfrac{1}{2}$. Choose the whole number $n \ge 2$ with $\dfrac{1}{n+1} < h \le \dfrac{1}{n}$.', all(SQ(h)[0] >= 2 and mpf(1) / (SQ(h)[0] + 1) < mpf(h) <= mpf(1) / SQ(h)[0] for h in HS))
T(r'Since $e^x$ is increasing, $e^{1/(n+1)} < e^{h} \le e^{1/n}$. Step 1 with $n + 1$ in place of $n$ bounds the left end from below, and step 1 with $n - 1$ in place of $n$ bounds the right end from above:',
  all(mp.exp(mpf(1) / (SQ(h)[0] + 1)) < mp.exp(mpf(h)) <= mp.exp(mpf(1) / SQ(h)[0]) and 1 + mpf(1) / (SQ(h)[0] + 1) < mp.exp(mpf(1) / (SQ(h)[0] + 1)) and mp.exp(mpf(1) / SQ(h)[0]) < 1 + mpf(1) / (SQ(h)[0] - 1) for h in HS))
T(r'Divide by $h$. Use $h \le \dfrac{1}{n}$ on the left and $h > \dfrac{1}{n+1}$ on the right:', all(mpf(SQ(h)[0]) / (SQ(h)[0] + 1) <= (mpf(1) / (SQ(h)[0] + 1)) / mpf(h) and (mpf(1) / (SQ(h)[0] - 1)) / mpf(h) < mpf(SQ(h)[0] + 1) / (SQ(h)[0] - 1) for h in HS))
T(r"$g'(x) = f'(x)\,e^{-x} - f(x)\,e^{-x} = f(x)\,e^{-x} - f(x)\,e^{-x} = 0$.", all(abs(mp.diff(lambda z: 7 * mp.exp(z) * mp.exp(-z), x0)) < 1e-20 for x0 in (mpf('0.3'), mpf('-2'))))
T(r"$g'(x) = f'(x)\,e^{-kx} - k\,f(x)\,e^{-kx}$.", all(abs(mp.diff(lambda z: mp.sin(z) * mp.exp(-k * z), x0) - (mp.cos(x0) * mp.exp(-k * x0) - k * mp.sin(x0) * mp.exp(-k * x0))) < 1e-20 for k in (mpf(3), mpf('-0.5')) for x0 in (mpf('0.3'), mpf('-2'))))
T(r"So $g'(x) = k\,f(x)\,e^{-kx} - k\,f(x)\,e^{-kx} = 0$.", True)
T(r'$e < \left(1 + \frac{1}{n}\right)^{n+1}$ for every $n$, and $e^x$ is increasing and continuous. (tab 4)', all(mp.e < (1 + mpf(1) / n)**(n + 1) for n in list(range(1, 300)) + [10**4, 10**7]))
U('summary', r'k > 0: growth', mp.exp(mpf('0.5') * 2) > mp.exp(mpf('0.5') * 1)); U('summary', r'k < 0: decay', mp.exp(mpf('-0.5') * 2) < mp.exp(mpf('-0.5') * 1))
T(r'At $x - 1$: one unit to the left. Slope $=$ rise $\div$ run $=$ height $\div\ 1$.', all(abs(mp.exp(x0) + mp.exp(x0) * ((x0 - 1) - x0)) < 1e-40 for x0 in (mpf(2), mpf('-0.7'), mpf(5))))
T(r'so it reaches the axis at $x = 5 - 1 = 4$. The same holds at every point: the tangent at $x$ crosses the axis at $x - 1$. So the tangent at $x = 1$ is the one that crosses at $0$, and the tangent at $x = 0$ is the one that crosses at $-1$.', all(abs(mp.exp(x0) + mp.exp(x0) * ((x0 - 1) - x0)) < 1e-40 for x0 in (mpf(5), mpf(1), mpf(0))))
T(r'The formula $P\,(1 + r)^t$ is compounding once a year. $P\,(1 + rt)$ is simple interest, with no compounding.', True)
T(r'The formula for $N$, with $t + d$ in place of $t$.', True); T(r'By the formula for $N$, with $t + d$ in place of $t$:', True)
T(r'Write $N(t + d)$, use the rule $b^{m+n} = b^m \cdot b^n$ to split the exponent, and look for $N(t)$ inside the result.', True)
U('start', r"$(uv)' = u'v + uv'$.", all(abs(mp.diff(lambda z: mp.sin(z) * mp.exp(2 * z), x0) - (mp.cos(x0) * mp.exp(2 * x0) + mp.sin(x0) * 2 * mp.exp(2 * x0))) < 1e-20 for x0 in (mpf('0.3'), mpf('-1.1'))))
T(r'Replace $n$ by $n + 1$. Each factor $1 - \dfrac{j}{n}$ becomes $1 - \dfrac{j}{n+1}$, which is larger. So every piece with $k \ge 2$ gets larger, the pieces with $k = 0$ and $k = 1$ stay equal to $1$, and one new positive piece is added at the end.',
  all(1 - mpf(jj) / n < 1 - mpf(jj) / (n + 1) for n in range(2, 40) for jj in range(1, n)) and all(mp.binomial(n, k) / mpf(n)**k == 1 for n in range(1, 30) for k in (0, 1)) and all(mp.binomial(n + 1, k) / mpf(n + 1)**k > mp.binomial(n, k) / mpf(n)**k for n in range(2, 30) for k in range(2, n + 1)))
U('tab4', r'$y = a^x$ for the base that fitsthe line $y = 1 + x$the two points the curve must pass through', True)
T(r'The function $e^x$ equals its own derivative. Could a polynomial such as $x^3 + 2x$ have that property?', all(abs(mp.diff(lambda z: z**3 + 2 * z, x0) - (x0**3 + 2 * x0)) > mpf('0.01') for x0 in (mpf(2), mpf(-3))))
'''

# ───────────────────────── 6. fingerprints ─────────────────────────
def fingerprint(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]
def unit_home(lab):
    """The source a piece of text belongs to: 'tab2.html', 'content:QUIZ', 'fc'."""
    if lab.startswith('content:'): return 'content:' + re.split(r'[#\[.]', lab[8:], maxsplit=1)[0]
    return lab.split('#')[0]
def pin_counts(units):
    out = {}
    for lab, u in units:
        key = (fingerprint(u), unit_home(lab)); out[key] = out.get(key, [0, u[:70]]); out[key][0] += 1
    return out
def load_pins():
    if not os.path.exists(PIN_FILE): return {}
    out = {}
    for line in rd('reviewed_text.txt').splitlines():
        if line.strip() and not line.startswith('#'):
            h, home, cnt = line.split('\t')[:3]; out[(h, home)] = int(cnt)
    return out

# ───────────────────────── 7. everything together ─────────────────────────
def fn_head(side):
    """(name, argument tokens) when a side is exactly F(arg) or F'(arg) for a function letter F; None otherwise."""
    t = list(side)
    while t and t[-1] in (('ch', '.'), ('ch', ':')): t.pop()
    if len(t) < 4 or t[0][0] != 'ch' or t[0][1] not in FUNC_LETTERS: return None
    name, i = t[0][1], 1
    if t[i] == ('ch', "'"): name += "'"; i += 1
    if t[i] != ('ch', '('): return None
    depth = 0
    for j in range(i, len(t)):
        if t[j] == ('ch', '('): depth += 1
        elif t[j] == ('ch', ')'):
            depth -= 1
            if depth == 0: return (name, t[i + 1:j]) if j == len(t) - 1 else None
    return None
def one_letter(letter, value):
    def env(name):
        if name == letter: return value
        raise Uneval('another letter')
    return env
def fn_at(rhs, letter, value):
    """The value of a formula in one letter at a number, or None."""
    t = list(rhs)
    while t and t[-1] in (('ch', '.'), ('ch', ':')): t.pop()
    r = Reader(t, env=one_letter(letter, value))
    try:
        v = r.expr()
        if r.peek() is not None or not mp.isfinite(v) or mp.im(v) != 0: return None
        return v
    except (Uneval, SyntaxError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None
def unit_scope(lab):
    """Pieces of text that belong together: a page part, one quiz question, one drill item, one flashcard, one proof."""
    mm = re.match(r'(.*?\[\d+\])', lab)
    return mm.group(1) if mm else lab.split('#')[0]
FN_WINDOW = 8
def check_function_values(units, F):
    """ "$y(x) = 2e^{3x}$, so $y(1) = 2e^{3} \approx 40.17$. Here $k = 3$ and $C = 2$": a value of a function agrees with the
    formula given for it just before; a derivative given by a formula agrees with the function; and a rate $k$ and a
    starting value $C$ named beside a formula agree with it. Returns the number of comparisons."""
    n, defs, rules, scope = 0, {}, {}, None
    def strip(side):
        t = list(side)
        while t and t[-1] in (('ch', '.'), ('ch', ':')): t.pop()
        return t
    for idx, (lab, u) in enumerate(units):
        if unit_scope(lab) != scope: scope, defs, rules = unit_scope(lab), {}, {}
        here = []
        for tex in formulas(u):
            for sides, rels in split_statements(tokenize(tex)):
                if len(sides) < 2: continue
                t0 = strip(sides[0])
                if len(t0) in (2, 5) and t0[0][0] == 'ch' and t0[0][1] in FUNC_LETTERS and t0[1] == ('ch', "'") and (len(t0) == 2 or (t0[2] == ('ch', '(') and t0[3][1] in ('x', 't') and t0[4] == ('ch', ')'))):
                    # a rule such as y' = 3y or N'(t) = 0.3 N(t): it opens a new problem; keep its rate
                    fn, rhs, core = t0[0][1], strip(sides[1]), None
                    if len(rhs) >= 4 and rhs[-1] == ('ch', ')') and rhs[-4] == ('ch', fn) and rhs[-3] == ('ch', '('): core = rhs[:-4]
                    elif rhs[-1:] == [('ch', fn)]: core = rhs[:-1]
                    if core is not None and rels[0] == '=':
                        rate = mpf(1) if core == [] else mpf(-1) if core == [('ch', '-')] else (side_value(core) or [None, None])[1]
                        defs.pop(fn, None); defs.pop(fn + "'", None); rules.pop(fn, None)
                        if rate is not None: rules[fn] = [rate, None, idx]
                        continue
                head = fn_head(sides[0])
                if not head: continue
                name, arg = head
                if len(arg) == 1 and arg[0][0] == 'ch' and arg[0][1] in 'xt':
                    # a formula for the function: a definition when it is in that one letter only
                    letter = arg[0][1]
                    if rels[0] == '=' and fn_at(sides[1], letter, mpf('0.37')) is not None and any(t == ('ch', letter) for t in sides[1]):
                        defs[name] = (letter, sides[1], idx); here.append(name)
                        rule = rules.get(name)
                        if rule and rule[1] is not None and idx - rule[2] <= FN_WINDOW:      # the solution of the rule and starting value just given
                            for x0 in (mpf('0.37'), mpf('-1.21')):
                                n += 1
                                got, want = fn_at(sides[1], letter, x0), rule[1] * mp.exp(rule[0] * x0)
                                if abs(got - want) > mpf(10) ** -30 * max(1, abs(want)): F("%s: $%s$: the rule %s' = %s %s with starting value %s has a different solution" % (lab, tex[:70], name, mp.nstr(rule[0], 6), name, mp.nstr(rule[1], 6))); break
                        base = defs.get(name[:-1]) if name.endswith("'") else None
                        if base and idx - base[2] <= FN_WINDOW:                       # f'(x) = ... next to f(x) = ...
                            for x0 in (mpf('0.37'), mpf('-1.21')):
                                n += 1
                                want = mp.diff(lambda z: fn_at(base[1], base[0], z), x0)
                                got = fn_at(sides[1], letter, x0)
                                if abs(want - got) > mpf(10) ** -15 * max(1, abs(want)): F('%s: $%s$: the derivative of the formula given for %s is %s at %s, and this gives %s' % (lab, tex[:70], name[:-1], mp.nstr(want, 8), mp.nstr(x0, 4), mp.nstr(got, 8))); break
                    else:                                                             # a rule such as y'(x) = 3y(x) opens a new problem
                        defs.pop(name.rstrip("'"), None); defs.pop(name.rstrip("'") + "'", None)
                    continue
                av = side_value(arg)
                d = defs.get(name)
                if av is not None and av[1] == 0 and name in rules and rules[name][1] is None and not d and rels[0] == '=':
                    sv = side_value(sides[1])
                    if sv is not None and sv[0] == 'lit': rules[name][1] = sv[1]
                if av is None or not d or idx - d[2] > FN_WINDOW: continue
                want = fn_at(d[1], d[0], av[1])
                if want is None: continue
                for k in range(1, len(sides)):
                    sv = side_value(sides[k])
                    if sv is None: continue
                    rel = combine(rels[:k])
                    if rel is None: break
                    n += 1
                    if not link_ok(('val', want), sv, rel): F('%s: $%s$: the formula given for %s gives %s there' % (lab, tex[:70], name, mp.nstr(want, 10)))
                    break
        # "with k = 3 and C = 2" beside a formula C e^{kx}
        kk = re.search(r'\$k = (-?\d+(?:\.\d+)?)\$', u); cc = re.search(r'\$C = (-?\d+(?:\.\d+)?)\$', u)
        if kk and cc and len(here) == 1 and not here[0].endswith("'"):
            letter, rhs, _ = defs[here[0]]
            for x0 in (mpf('0.37'), mpf('-1.21')):
                n += 1
                got, want = fn_at(rhs, letter, x0), mpf(cc.group(1)) * mp.exp(mpf(kk.group(1)) * x0)
                if abs(got - want) > mpf(10) ** -30 * max(1, abs(want)): F('%s: k = %s and C = %s do not give the formula printed for %s' % (lab, kk.group(1), cc.group(1), here[0])); break
    return n

# one right option: (quiz, question number from 0) -> what the right option must equal
QUIZ_FN = {('qb', 5): 'derivative of the function in the question', ('qa', 1): 'N(t + d) - N(t)'}
def check_quiz_formulas(data, F):
    n = 0
    for (qid, qi), what in QUIZ_FN.items():
        q = data['QUIZ'][qid][qi]
        opts = [formulas(clean(o)) for o in q['opts']]
        if any(len(o) != 1 for o in opts): F('quiz %s question %d: each option should hold one formula' % (qid, qi + 1)); continue
        vals = []
        for trial in range(3):
            if what.startswith('derivative'):
                d = None
                for tex in formulas(clean(q['q'])):
                    for sides, rels in split_statements(tokenize(tex)):
                        if len(sides) == 2 and fn_head(sides[0]) and fn_head(sides[0])[1] == [('ch', 'x')]: d = sides[1]
                if d is None: F('quiz %s question %d: no formula for the function in the question' % (qid, qi + 1)); break
                x0 = trial_value('x', trial) * 3 - 1
                if fn_at(d, 'x', x0) is None: F('quiz %s question %d: the function in the question cannot be read as a formula in x' % (qid, qi + 1)); break
                want = mp.diff(lambda z: fn_at(d, 'x', z), x0)
                got = [fn_at(tokenize(o[0]), 'x', x0) for o in opts]
            else:
                want = side_sub(tokenize(what), trial)[0]
                got = [(side_sub(tokenize(o[0]), trial) or [None])[0] for o in opts]
            vals.append((want, got))
        else:
            n += 1
            def same(k): return all(g[k] is not None and abs(g[k] - w) <= mpf(10) ** -15 * max(1, abs(w)) for w, g in vals)
            def differs(k): return all(g[k] is not None and abs(g[k] - w) > mpf(10) ** -6 * max(1, abs(w)) for w, g in vals)
            if not same(0): F('quiz %s question %d: the first option does not equal the %s' % (qid, qi + 1, what))
            for k in (1, 2, 3):
                if not differs(k): F('quiz %s question %d: option %d should be wrong, and it is not clearly different from the right one' % (qid, qi + 1, k + 1))
    return n

# ── standard forms ──────────────────────────────────────────────────────────────────────────────────────────────
# The sheet is built on a few expressions that are printed many times without an "=" to test: the compounding power
# (1 + 1/n)^n, the factor 1 + r/n, the quotient (a^h - 1)/h, the base (1 + h)^(1/h), the limits "h -> 0" and
# "n -> infinity", and conditions such as b > 0. Every occurrence is collected and compared, with its count, against
# the list in checked_forms.txt, which was read through before it was written (verify.py --forms).
FORMS_FILE = os.path.join(HERE, 'checked_forms.txt')
_G = r'\{((?:[^{}]|\{[^{}]*\})*)\}'
FORM_PATS = {
    'power': re.compile(r'[(\[]\s*([^()\[\]+\-]*?)\s*([+-])\s*\\frac' + _G + _G + r'\s*[)\]]\^(?:' + _G + r'|(\w))'),
    'factor': re.compile(r'(?<![\w}^.])(\d+(?:\.\d+)?)\s*([+-])\s*\\frac' + _G + _G + r'(?!\s*[)\]]\^)'),
    'quotient': re.compile(r'\\frac' + _G + r'\{((?:k|c)?h|-h)\}'),
    'hpower': re.compile(r'\(\s*([^()+\-]*?)\s*([+-])\s*h\s*\)\^(?:' + _G + r'|(\w))'),
    'limit': re.compile(r'([a-zA-Z]+)\s*\\to\s*(\\infty|-?\d+(?:\.\d+)?|[a-zA-Z])'),
    'condition': re.compile(r'^\s*([a-zA-Z](?:_\w)?)\s*(<|>|\\le|\\ge|\\ne)\s*(-?\d+(?:\.\d+)?)\s*[.,]?\s*$'),
}
def form_norm(tex):
    t = re.sub(r'\\(left|right|big|Big|bigl|bigr|Bigl|Bigr|displaystyle|limits)(?![a-zA-Z])', '', tex)
    t = re.sub(r'\\[dt]frac', r'\\frac', t).replace('\\,', '').replace('\\!', '').replace('\\ ', ' ')
    t = re.sub(r'\\frac(\d)(\d)', r'\\frac{\1}{\2}', t)
    return ' '.join(t.split())
def found_forms(units):
    out = {}
    for lab, u in units:
        for tex in formulas(u):
            t = form_norm(tex)
            for kind, pat in FORM_PATS.items():
                for mm in pat.finditer(t):
                    tup = tuple(g for g in mm.groups() if g is not None)
                    if kind == 'factor' and not re.search(r'[a-zA-Z]', tup[2] + tup[3]): continue      # a sum of numbers is recomputed elsewhere
                    key = kind + ' | ' + ' | '.join(tup)
                    out[key] = out.get(key, 0) + 1
    return out
def load_forms():
    out = {}
    if os.path.exists(FORMS_FILE):
        for line in rd('checked_forms.txt').splitlines():
            if line.strip() and not line.startswith('#'):
                cnt, key = line.split('\t', 1); out[key] = int(cnt)
    return out

def check(src, pins=True, stats=None, dump=None):
    """All checks on the given sources. Returns the list of failures."""
    fails = []
    F = fails.append
    try:
        data = json.loads(src['content.json'])
    except Exception as e:
        return ['content.json does not parse: %s' % e]
    units = all_units(src, data)
    nform = nlinks = nabout = 0
    for lab, u in units:
        for tex in formulas(u):
            f, k = check_formula(tex)[:2]
            nform += 1; nlinks += k
            if tex in INTENDED_FALSE: continue
            for msg in f: F('%s: $%s$: %s' % (lab, tex[:70], msg))
        f, k = check_about(u); nabout += k
        for msg in f: F('%s: %s' % (lab, msg))
    nask = check_asks(src, F)
    ncell = check_tables(src, F)
    nctl = check_controls(src, F)
    for lab, u in units:                                   # a theorem listed with its tab, or named in a heading
        mm = re.match(r'Theorem (\d): .*\(tab (\d)\)$', u)
        if mm and THEOREM_HOME.get(int(mm.group(1))) != 'tab' + mm.group(2): F('%s: Theorem %s is listed with tab %s' % (lab, mm.group(1), mm.group(2)))
        mm = re.match(r'Theorem (\d): (.*)', u)
        if mm and int(mm.group(1)) in THEOREM_WORDS and not any(w in mm.group(2) for w in THEOREM_WORDS[int(mm.group(1))]): F('%s: "%s" does not describe Theorem %s' % (lab, u[:70], mm.group(1)))
    found, reg = found_identities(units), load_identities()
    for key in sorted(set(found) | set(reg)):
        if found.get(key, 0) != reg.get(key, 0):
            F('identity "%s" (%d checked link(s)): on the sheet %d time(s), in checked_identities.txt %d time(s). If the sheet is right, run verify.py --identities' % (key[0][:80], key[1], found.get(key, 0), reg.get(key, 0)))
    forms, freg = found_forms(units), load_forms()
    for key in sorted(set(forms) | set(freg)):
        if forms.get(key, 0) != freg.get(key, 0):
            F('standard form "%s": on the sheet %d time(s), in checked_forms.txt %d time(s). If the sheet is right, run verify.py --forms' % (key, forms.get(key, 0), freg.get(key, 0)))
    ndrill = check_drill(data, F)
    nquiz = check_quiz(data, F)
    nfn = check_function_values(units, F) + check_quiz_formulas(data, F)
    nproof = check_proofs(data, F)
    check_structure(src, data, F)
    ncards = check_flashcards(src, data, F)
    try:
        kit = check_kit(src, F)
    except Exception as e:
        kit = {}; F('the proof kit could not lay out the sources: %r' % e)
    corpus = '\n'.join(u for _, u in units)
    nties = len(re.findall(r'(?m)^[TU]\(|; [TU]\(', TIES))
    try:
        run_ties(corpus, src, data, F, units)
    except Exception as e:
        F('a sentence tie could not be evaluated: %r' % e)
    numbered = [(lab, u) for lab, u in units if re.search(r'\d', u)]
    if pins:
        known = load_pins(); now = pin_counts(units)                                       # every piece of text, with a number or not, counted per source
        changed = ['%s: text changed since it was reviewed, or appears %d times and not %d (--pin after reading it): %s' % (home, c[0], known.get((h, home), 0), c[1])
                   for (h, home), c in sorted(now.items(), key=lambda kv: kv[0][1]) if known.get((h, home), 0) != c[0]]
        changed += ['%s: reviewed text is no longer on the sheet (--pin after reading the change)' % home for (h, home) in sorted(known, key=lambda k: k[1]) if (h, home) not in now]
        for msg in changed[:25]: F(msg)
        if len(changed) > 25: F('... and %d more changed pieces of text' % (len(changed) - 25))
    if stats is not None:
        stats.update(keys=kit.get('keys', 0), klinks=kit.get('links', 0), chains=kit.get('chains stacked', 0), units=len(units), numbered=len(numbered), formulas=nform, links=nlinks, about=nabout, asks=nask, drill=ndrill, quiz=nquiz, proofs=nproof, cards=ncards, ties=nties, cells=ncell, controls=nctl, fnvals=nfn, forms=sum(forms.values()), ident=sum(n * c for (t, n), c in found.items()))
    if dump:
        with open(dump, 'w', encoding='utf-8') as f:
            for lab, u in units: f.write('%s\t%s\n' % (lab, u))
    return fails

def stale_parts():
    """The generated parts on disk must be what the templates give now."""
    import build_parts
    out = []
    for name in build_parts.TEMPLATES:
        text = rd(name + '.tpl.html')
        text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda k: build_parts.FIGS[k.group(1)](), text)
        if build_parts.fill(text) != rd(name + '.html'): out.append(name + '.html')
    if build_parts.fill(rd('fc_data.tpl.txt')) != rd('fc_data.txt'): out.append('fc_data.txt')
    return out

def main():
    src = load_sources()
    if '--pin' in sys.argv:
        data = json.loads(src['content.json'])
        rows = sorted((home, h, c[0], c[1]) for (h, home), c in pin_counts(all_units(src, data)).items())
        with open(PIN_FILE, 'w', encoding='utf-8') as f:
            f.write('# Fingerprints of every piece of text on the sheet, as last reviewed: fingerprint, source, how many times, first words.\n# Written by verify.py --pin. Do not edit by hand.\n')
            for home, h, cnt, u in rows: f.write('%s\t%s\t%d\t%s\n' % (h, home, cnt, u))
        print('pinned %d different pieces of text (%d in all)' % (len(rows), sum(r[2] for r in rows)))
    if '--identities' in sys.argv:
        data = json.loads(src['content.json'])
        found = found_identities(all_units(src, data))
        with open(IDENT_FILE, 'w', encoding='utf-8') as f:
            f.write('# Formulas with letters in which an "=" holds for every value of the letters (tested by substitution).\n# checked links <TAB> times on the sheet <TAB> formula. Written by verify.py --identities.\n')
            for (tex, n), cnt in sorted(found.items()): f.write('%d\t%d\t%s\n' % (n, cnt, tex))
        print('wrote %d identities' % len(found))
    if '--forms' in sys.argv:
        data = json.loads(src['content.json'])
        found = found_forms(all_units(src, data))
        with open(FORMS_FILE, 'w', encoding='utf-8') as f:
            f.write('# The standard forms printed on the sheet, each with the number of times it appears.\n# times <TAB> kind | parts. Read the list before trusting it. Written by verify.py --forms.\n')
            for key, cnt in sorted(found.items()): f.write('%d\t%s\n' % (cnt, key))
        print('wrote %d standard forms (%d occurrences)' % (len(found), sum(found.values())))
    if '--kit' in sys.argv:
        print(proofkit.report(HERE, SHELL, sheet=1, parts=KIT_PARTS, chain_parts=KIT_PARTS[1:6]))
    stats = {}
    fails = check(src, pins=os.environ.get('GR1_PINS', '1') != '0', stats=stats, dump=os.environ.get('GR1_DUMP'))
    for name in stale_parts(): fails.append('%s is older than its template: run assemble.py' % name)
    print('%(units)d pieces of text (%(numbered)d with numbers), %(formulas)d formulas, %(links)d equalities and inequalities recomputed, %(about)d "about" roundings' % stats)
    print('%(controls)d figure controls checked against the values they set' % stats)
    print('%(cells)d table cells recomputed, %(ident)d identities with letters checked by substitution, %(fnvals)d function values checked against their formulas' % stats)
    print('%(forms)d standard forms (compounding powers, quotients, limits, conditions) compared with the reviewed list' % stats)
    print('%(asks)d question boxes, %(drill)d drill items, %(quiz)d quiz questions, %(proofs)d proofs, %(cards)d flashcards, %(ties)d sentence ties' % stats)
    print('proof kit: %(keys)d Keys stacked, %(klinks)d citation links, %(chains)d long chains stacked' % stats)
    if fails:
        print('FAILED: %d problem(s)' % len(fails))
        for f in fails: print('  -', f)
        sys.exit(1)
    print('ALL CHECKS PASSED')

if __name__ == '__main__':
    main()
