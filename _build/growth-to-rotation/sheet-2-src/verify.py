#!/usr/bin/env python3
"""Answer checker for Growth to Rotation 2.

Usage: python3 -B verify.py            check everything; exit code 1 if anything fails
       python3 -B verify.py --pin      after reviewing changed text by hand: record the fingerprints of every
                                       piece of text on the sheet, with a number or not (reviewed_text.txt)
       python3 -B verify.py --identities   after reading them: record the formulas with letters that hold as identities
       python3 -B verify.py --forms        after reading them: record the standard forms and how often each appears
       GR2_PINS=0 python3 -B verify.py check by computation only (what the planted-error tests use)
       GR2_DUMP=file                   also write every piece of text as "label<TAB>text" (the text that T() searches)

What it reads: the generated parts (start.html, tab1.html to tab5.html, summary.html, practice.html, fc_data.txt)
and content_data.py. Run assemble.py first.

What it checks, none of it with the helpers that printed the numbers (gr2.py and build_parts.py are not imported for values):
  1. Every formula on the sheet is read by a small LaTeX reader (section 2) that works with complex numbers: i,
     |z|, the conjugate, cos and sin of an angle in degrees, the turn number T(angle), square and cube roots. Each
     chain of "=", "\\approx", "<", ">" whose sides are numbers is recomputed with 60 digits: "=" must be exact,
     and "\\approx" a correct rounding (of both parts when the number is written a + bi).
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
import collections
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
KIT_COUNTS = {'keys': 13,
              'key rows': 51,
              'key notes': 5,
              'keys left as sentences': 0,
              'links': 47,
              'links to other sheets': 2,
              'citations left as text': 21,
              'statements stored': 2,
              'chains stacked': 3}
def check_kit(src, F):
    problems, counts = proofkit.verify_page(HERE, SHELL, sheet=2, parts=KIT_PARTS, texts=src, chain_parts=KIT_PARTS[1:6])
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

DEGREE = re.compile(r'\^\s*(?:\{\s*\\circ\s*\}|\\circ(?![a-zA-Z]))')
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
    for m in TOKEN.finditer(DEGREE.sub(' ', strip_wrappers(tex))):       # angles are in degrees: the degree sign is a unit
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

IMPLICIT = {('ch', '('), ('ch', '['), ('ch', '{'), ('cmd', 'frac'), ('cmd', 'sqrt'), ('cmd', 'cos'), ('cmd', 'sin'), ('cmd', 'pi'),
            ('ch', 'i'), ('ch', 'T'), ('cmd', 'bar'), ('cmd', 'overline'), ('cmd', 'theta'), ('cmd', 'varphi'), ('cmd', 'ln'), ('cmd', 'log'), ('ch', 'e')}
VAR_LETTERS = set('abcdhkmnpqrstuvwxyz')       # letters that stand for numbers on this sheet (i is the imaginary unit)
GREEK = {'theta', 'varphi'}                    # the angles of z and w, in degrees
FUNC_LETTERS = set('f')                        # functions when "(" or a prime follows
I = mp.mpc(0, 1)
def is_real(v):
    return not isinstance(v, mp.mpc) or v.imag == 0
def tidy(v):
    """A part of a complex value that is only rounding noise becomes 0, and a value without imaginary part becomes real."""
    if isinstance(v, mp.mpc):
        eps = mpf(10) ** -45 * max(1, abs(v))
        re_, im_ = (0 if abs(v.real) <= eps else v.real), (0 if abs(v.imag) <= eps else v.imag)
        return mpf(re_) if im_ == 0 else mp.mpc(re_, im_)
    return v
def turn(deg):
    """T(angle): the number of length 1 at that angle, in degrees."""
    return mp.mpc(mp.cos(deg * mp.pi / 180), mp.sin(deg * mp.pi / 180))
def trial_value(name, trial):
    """A fixed value between 0.15 and 0.85 for a letter in trial number 0, 1 or 2."""
    hx = hashlib.sha1(('%s/%d' % (name, trial)).encode()).hexdigest()
    return mpf('0.15') + mpf(int(hx[:8], 16)) / mpf(16 ** 8) * mpf('0.7')
def signed_value(name, trial):
    """A fixed value of either sign, between 0.85 and 2.95 in size."""
    hx = hashlib.sha1(('%s|%d' % (name, trial)).encode()).hexdigest()
    return (-1 if int(hx[:2], 16) % 2 else 1) * (mpf('0.4') + 3 * trial_value(name, trial))
def letter_env(trial, toks=()):
    """The values of the letters in one trial. They keep the meanings the sheet gives them: z = a + bi has length r
    and angle theta, w = c + di has length s and angle varphi. In a formula about whole numbers (it has n, q, m or k
    and no z, w or angle) r is the remainder of n on division by 4: n = 4q + r, and m leaves the same remainder as n."""
    names = set(t[1] for t in toks)
    whole = bool(names & set('nqmk')) and not (names & {'z', 'w', 'theta', 'varphi', 'T', 's'})
    cache = {}
    def env(name):
        if name not in cache:
            if name == 'z': cache[name] = mp.mpc(env('a'), env('b'))
            elif name == 'w': cache[name] = mp.mpc(env('c'), env('d'))
            elif name == 'q': cache[name] = mpf((1, 2, 5)[trial])
            elif name == 'n': cache[name] = 4 * env('q') + mpf((3, 1, 2)[trial]) if whole else mpf((2, 3, 5)[trial])
            elif name == 'm': cache[name] = env('n') + 4 * (trial + 1)
            elif name == 'k': cache[name] = mpf(trial + 2)
            elif name == 'r': cache[name] = mpf((3, 1, 2)[trial]) if whole else abs(env('z'))
            elif name == 's': cache[name] = abs(env('w'))
            elif name == 'theta': cache[name] = mp.arg(env('z')) * 180 / mp.pi % 360
            elif name == 'varphi': cache[name] = mp.arg(env('w')) * 180 / mp.pi % 360
            elif name == 'b' and 't' in names: cache[name] = mpf('0.5') + trial_value('b', trial)      # a growth factor (Sheet 1): positive
            elif name in ('z_1', 'z_2'): cache[name] = mp.mpc(env('a_' + name[-1]), env('b_' + name[-1]))      # two points of the plane (tab 3)
            elif name[0] in 'abcd': cache[name] = signed_value(name, trial)
            else: cache[name] = trial_value(name, trial)
        return cache[name]
    return env

class Reader:
    def __init__(self, toks, env=None, fns=None): self.t, self.i, self.env, self.used, self.fns, self.nest, self.bars = toks, 0, env, set(), fns or {}, 0, []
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
            elif tok == ('ch', '|') and not (self.bars and self.bars[-1] == self.nest): v = v * self.power()      # an opening bar: |z||w|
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
            if not is_real(base) or base != mp.floor(base) or base < 0 or base > 60: raise Uneval('factorial')
            base = mp.factorial(base)
        if self.peek() == ('ch', '^'):
            self.take(); ex = self.script()
            if not is_real(ex): raise Uneval('an exponent that is not real')
            ex = tidy(ex)
            if ex == mp.floor(ex):                             # a whole exponent: repeated multiplication, also for a + bi
                if base == 0 and ex <= 0: raise Uneval('zero to a power that is not positive')
                if abs(ex) > 4000: raise Uneval('exponent too large')
                base = base ** int(ex)
            else:
                if not is_real(base) or base <= 0: raise Uneval('a base that is not positive with a fractional exponent')
                base = mp.power(base, ex)
        return base
    def script(self):
        tok = self.take()
        if tok == ('ch', '{'):
            self.nest += 1; v = self.expr(); self.expect(('ch', '}')); self.nest -= 1; return v
        if tok and tok[0] == 'num':
            if len(tok[1]) != 1: raise SyntaxError('an exponent of more than one digit needs braces: ^%s' % tok[1])
            return mpf(tok[1])
        if tok == ('ch', 'e'): return mp.e
        if self.env and tok and tok[0] == 'ch' and tok[1] in VAR_LETTERS: self.used.add(tok[1]); return self.env(tok[1])
        raise Uneval('exponent')
    def group(self):
        self.expect(('ch', '{')); self.nest += 1; v = self.expr(); self.expect(('ch', '}')); self.nest -= 1; return v
    def atom(self):
        tok = self.take()
        if tok is None: raise Uneval('end')
        if tok[0] == 'num': return mpf(tok[1])
        if tok in (('ch', '('), ('ch', '['), ('ch', '{')):
            self.nest += 1; v = self.expr(); self.expect(('ch', {'(': ')', '[': ']', '{': '}'}[tok[1]])); self.nest -= 1; return v
        if tok == ('ch', '|'):                         # |z|, the length of z
            if self.bars and self.bars[-1] == self.nest: raise Uneval('a closing bar')
            self.bars.append(self.nest); v = self.expr(); self.expect(('ch', '|')); self.bars.pop(); return abs(v)
        if tok == ('ch', 'i'): return I
        if tok == ('cmd', 'pi'): return mp.pi
        if tok in (('cmd', 'bar'), ('cmd', 'overline')): return mp.conj(self.group())
        if tok in (('cmd', 'cos'), ('cmd', 'sin')):    # of an angle in degrees
            ex = None
            if self.peek() == ('ch', '^'): self.take(); ex = self.script()
            first = self.peek()
            arg = self.power()
            nxt = self.peek()
            if first and first[0] == 'num' and nxt and (nxt in (('cmd', 'theta'), ('cmd', 'varphi'), ('cmd', 'pi')) or (nxt[0] == 'ch' and nxt[1].isalpha() and nxt[1] != 'i')):
                raise SyntaxError('write the angle of %s in parentheses' % tok[1])
            if not is_real(arg): raise Uneval('an angle that is not real')
            v = mp.cos(arg * mp.pi / 180) if tok[1] == 'cos' else mp.sin(arg * mp.pi / 180)
            return v if ex is None else v ** int(ex)
        if tok == ('ch', 'T') and self.peek() == ('ch', '('):       # the turn number T(angle) = cos + i sin
            self.take(); self.nest += 1; v = self.expr(); self.expect(('ch', ')')); self.nest -= 1
            if not is_real(v): raise Uneval('an angle that is not real')
            return turn(v)
        if tok[0] == 'cmd' and tok[1] in GREEK:
            if not self.env: raise Uneval('an angle given by a letter')
            self.used.add(tok[1]); return self.env(tok[1])
        if tok == ('cmd', 'frac'):
            nxt = self.peek()
            if nxt and nxt[0] == 'num' and len(nxt[1]) == 2 and nxt[1].isdigit():      # \frac12
                self.take(); return mpf(nxt[1][0]) / mpf(nxt[1][1])
            a = self.group(); b = self.group(); return a / b
        if tok == ('cmd', 'binom'):
            a = self.group(); b = self.group(); return mp.binomial(a, b)
        if tok == ('cmd', 'sqrt'):
            if self.peek() == ('ch', '['):             # \sqrt[3]{x}: the real root of a real number, the principal root otherwise
                self.take(); self.nest += 1; k = self.expr(); self.expect(('ch', ']')); self.nest -= 1
                v = tidy(self.group())
                if not is_real(k) or k != mp.floor(k) or k < 2: raise Uneval('root index')
                if is_real(v) and v < 0 and int(k) % 2 == 1: return -mp.root(-v, int(k))
                return mp.root(v, int(k))
            return mp.sqrt(tidy(self.group()))
        if tok == ('ch', 'e'): return mp.e
        if tok == ('cmd', 'ln'): return mp.log(self.fnarg())
        if tok == ('cmd', 'log'):
            base = mpf(10)
            if self.peek() == ('ch', '_'):
                self.take(); base = self.script()
            return mp.log(self.fnarg()) / mp.log(base)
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
        if not is_real(v) or v <= 0: raise Uneval('log of a number that is not positive')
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
    cl = complex_literal(toks)
    if cl: return cl
    r = Reader(toks)
    try:
        v = r.expr()
        if r.peek() is not None: return None
        if not mp.isfinite(v): return None
        return ('val', tidy(v))
    except Uneval:
        return None
    except (ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None

def complex_literal(toks):
    """('clit', value, (decimals of the real part or None, decimals of the imaginary part), text) for a number written
    out as "3 + 2i", "-0.707 - 0.707i" or "2.5i" with decimals in it; None otherwise. Whole-number forms are plain values."""
    t = list(toks); k = 0; sg = 1
    if k < len(t) and t[k] == ('ch', '-'): sg = -1; k += 1
    if k >= len(t) or t[k][0] != 'num': return None
    first = t[k][1]; k += 1
    def dec(x): return len(x.split('.')[1]) if '.' in x else 0
    if t[k:] == [('ch', 'i')]:
        if '.' not in first: return None
        return ('clit', mp.mpc(0, sg * mpf(first)), (None, dec(first)), ('-' if sg < 0 else '') + first + 'i')
    if len(t) - k == 3 and t[k] in (('ch', '+'), ('ch', '-')) and t[k + 1][0] == 'num' and t[k + 2] == ('ch', 'i'):
        second = t[k + 1][1]
        if '.' not in first and '.' not in second: return None
        s2 = -1 if t[k] == ('ch', '-') else 1
        return ('clit', mp.mpc(sg * mpf(first), s2 * mpf(second)), (dec(first), dec(second)), '%s%s %s %si' % ('-' if sg < 0 else '', first, '-' if s2 < 0 else '+', second))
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
        if b[0] == 'trunc': return is_real(va) and truncs_to(va, vb, b[2])
        if a[0] == 'trunc': return is_real(vb) and truncs_to(vb, va, a[2])
        return exact(va, vb)
    if rel == '~' and 'clit' in (a[0], b[0]):                                # a + bi with decimals: each part is a rounding
        lit, other = (b, a) if b[0] == 'clit' else (a, b)
        if other[0] == 'clit': return abs(va - vb) <= mpf('0.002') * max(1, abs(va))
        dr, di = lit[2]
        return (rounds_to(mp.re(other[1]), mp.re(lit[1]), dr) if dr is not None else abs(mp.re(other[1])) < mpf(10) ** -30) and rounds_to(mp.im(other[1]), mp.im(lit[1]), di)
    if rel in ('<', '>', 'le', 'ge') and not (is_real(va) and is_real(vb)): return False      # complex numbers have no order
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

def show(v):
    v = tidy(v)
    if is_real(v): return mp.nstr(v, 12)
    return '%s %s %si' % (mp.nstr(v.real, 10), '-' if v.imag < 0 else '+', mp.nstr(abs(v.imag), 10))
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
                fails.append('false: %s %s %s' % (show(vals[a][1]), REL_SHOW[rel], show(vals[b][1])))
        if idx: last = vals[idx[-1]]; pure = len(idx) == len(vals)
    _formula_cache[tex] = (fails, links, last, pure)
    return _formula_cache[tex]

def side_sub(toks, trial, all_toks=None):
    """(value, letters used) of one side with the trial values for its letters, or None."""
    toks = list(toks)
    while toks and toks[-1] in (('ch', '.'), ('ch', ':')): toks.pop()
    if not toks: return None
    env = letter_env(trial, all_toks if all_toks is not None else toks)
    r = Reader(toks, env=env)
    try:
        v = r.expr()
        if r.peek() is not None or not mp.isfinite(v): return None
        return tidy(v), r.used
    except (Uneval, SyntaxError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None

_letter_cache = {}
def letter_links(tex):
    """For a formula with letters: (number of "=" links that hold for every trial value of the letters,
    the links that do not hold). A link that holds is an identity; one that does not is a definition, a condition
    or an assignment such as $x = 0$ (or a mistake)."""
    if tex in _letter_cache: return _letter_cache[tex]
    good, bad = 0, []
    try: toks = tokenize(tex); stmts = split_statements(toks)
    except SyntaxError: toks, stmts = [], []
    for sides, rels in stmts:
        vals = [[side_sub(sd, k, toks) for k in range(3)] for sd in sides]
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
INTENDED_FALSE = {'i^{6} = 1'}        # a true-false prompt of the drill whose answer is False (DRILL_TF recomputes it)

ABOUT = re.compile(r'\$([^$]+)\$(?:,| is|, which is|:|, or)? about \$([^$]+)\$')
def check_about(unit):
    """"$1.25^4 = 2.44140625$, about $2.4414$": the second number is a rounding of the first formula's value."""
    fails, n = [], 0
    for m in ABOUT.finditer(unit):
        first, pure = check_formula(m.group(1))[2:4]
        toks = tokenize(m.group(2))
        second = side_value(toks)
        if first is None or not pure or second is None or second[0] not in ('lit', 'pct'): continue
        if m.group(2).strip() == '0' or not is_real(first[1]): continue          # "a turn about $0$": the point 0, not a rounding
        if side_value(tokenize(m.group(1))) is not None and side_value(tokenize(m.group(1)))[0] != 'val': continue   # a bare number is not a computation
        n += 1
        v = first[1] * (100 if second[0] == 'pct' else 1)
        if not rounds_to(v, second[1], second[2]):
            fails.append('"about %s" is not a rounding of %s' % (second[3], mp.nstr(v, 12)))
    return fails, n

# ───────────────────────── 3. independent keys: every answer recomputed from its question ─────────────────────────
def first(test):
    """The smallest whole number n >= 1 that passes the test."""
    return next(mpf(n) for n in range(1, 2000) if test(mpf(n)))
def arg_deg(v):
    """The angle of a number in degrees, from 0 up to but not including 360."""
    a = mp.arg(tidy(mp.mpmathify(v))) * 180 / mp.pi % 360
    return mpf(0) if min(abs(a), abs(a - 360)) < mpf(10) ** -40 else a
KEY_NAMES = {'i': I, 'pi': mp.pi, 'sqrt': lambda v: mp.sqrt(tidy(mp.mpmathify(v))), 're': lambda v: mp.re(tidy(mp.mpmathify(v))), 'im': lambda v: mp.im(tidy(mp.mpmathify(v))),
             'mod': lambda v: abs(mp.mpmathify(v)), 'conj': lambda v: mp.conj(mp.mpmathify(v)), 'cosd': lambda d: mp.cos(d * mp.pi / 180), 'sind': lambda d: mp.sin(d * mp.pi / 180),
             'T': lambda d: turn(d), 'arg': arg_deg, 'same': lambda a, b: exact(a, b), 'first': first, 'max': max, 'min': min, 'abs': abs, 'all': all, 'any': any, 'range': range}
def m(expr):
    """Evaluate a Python expression with 60 digits; decimals are read exactly. i is the imaginary unit, re, im, mod, conj
    and arg (degrees, 0 to 360) take a complex number apart, cosd and sind take degrees, T(d) is the turn number."""
    code = re.sub(r'(?<![\w.])(\d+\.\d+|\d+)(?![\w.])', lambda k: "mpf('%s')" % k.group(1), expr)
    v = eval(code, dict(KEY_NAMES, mpf=mpf))
    return v if isinstance(v, bool) else tidy(mp.mpmathify(v))

def rnd(v, d):
    """v rounded half up to d decimals, as text without separators."""
    v = tidy(v)
    if not is_real(v): raise ValueError('a rounding of a number that is not real')
    q = Decimal(1).scaleb(-d)
    out = format(Decimal(mp.nstr(v, 55, strip_zeros=False, min_fixed=-10**6, max_fixed=10**6)).quantize(q, rounding=ROUND_HALF_UP), 'f')
    return out[1:] if out.startswith('-') and not out.strip('-0.') else out            # "-0" is 0

# One entry per question box, in the order of the page: (expression typed from the question, decimal places asked for
# or None when the answer is exact, the number the feedback must show).
ASK_KEY = {
 'start': [('(-3)**2', None, '9'), ('min(x**2 for x in (-2, -0.5, 0, 0.5, 2))', None, '0'), ('len([x for x in (-3, -2, -1, 0, 1, 2, 3) if x**2 == -4])', None, '0'), ('2+3', None, '5'), ('mod((3+4*i)-(0+0*i))', None, '5'),
           ('23 % 4', None, '3'), ('cosd(60)', None, '0.5')],
 'tab1': [('re((2+i)**2)', None, '3'), ('re((2+i)**3)', None, '2'), ('3+8', None, '11'), ('re((2+i)+(2-i))', None, '4'), ('re((1+2*i)*(3+4*i))', None, '-5'),
          ('im((1+2*i)*(3+4*i))', None, '10'), ('im((4+3*i)+(1-5*i))', None, '-2'), ('re((2+3*i)*(2-3*i))', None, '13'), ('re((1+i)**2)', None, '0'),
          ('im((2+i)*(3-i))', None, '1'), ('im(1/(0+1*i))', None, '-1'), ('re((-i)**2)', None, '-1')],
 'tab2': [('im(i**3)', None, '-1'), ('re(i**4)', None, '1'), ('im(i**5)', None, '1'), ('first(lambda n: same(i**n, 1))', None, '4'), ('(23-3)/4', None, '5'),
          ('im(i**23)', None, '-1'), ('2026 % 4', None, '2'), ('re(i**40)', None, '1'), ('re(i**50)', None, '-1'), ('im(i**99)', None, '-1'), ('re((2*i)**4)', None, '16'),
          ('re(i**2+i**4+i**6)', None, '-1'), ('(-1)**57', None, '-1')],
 'tab3': [('re(-4+3*i)', None, '-4'), ('mod(-4+3*i)', None, '5'), ('mod(1+i)', 3, '1.414'), ('mod(i-0)', None, '1'), ('re((-3+i)+(3+2*i))', None, '0'),
          ('im((-3+i)+(3+2*i))', None, '3'), ('mod(3*i-(-3+i))', 3, '3.606'), ('mod(6+8*i)', None, '10'), ('mod(0-7*i)', None, '7'), ('im(conj(2-9*i))', None, '9'),
          ('mod((2+5*i)-(-1+i))', None, '5'), ('re((3+4*i)*conj(3+4*i))', None, '25'), ('re(0+4*(3+2*i))', None, '12')],
 'tab4': [('re(i*(3+i))', None, '-1'), ('mod((3+i)-0)**2', None, '10'), ('mod((-1+3*i)-0)**2', None, '10'), ('mod((3+i)-(-1+3*i))**2', None, '20'), ('re((-1)*(3+i))', None, '-3'),
          ('180/2', None, '90'), ('re(i*(2+5*i))', None, '-5'), ('re(i*(5-2*i))', None, '2'), ('im((-1)*(4-3*i))', None, '3'), ('re((-i)*(2+3*i))', None, '3'),
          ('arg(i**3)', None, '270'), ('im(T(90)*(-2+3*i))', None, '-2'), ('im((1+i)*(1+i))', None, '2')],
 'tab5': [('2*cosd(60)', None, '1'), ('2*sind(60)', 3, '1.732'), ('mod(0-3*i)', None, '3'), ('arg(-3*i)', None, '270'), ('arg(1+i)', None, '45'), ('re((3+i)*(1+i))', None, '2'),
          ('mod(2+4*i)**2', None, '20'), ('arg(2+4*i)', 1, '63.4'), ('mod(2*T(50)*5*T(70))', None, '10'), ('arg(2*T(50)*5*T(70))', None, '120'),
          ('mod((3+4*i)*(5+12*i))', None, '65'), ('im(T(120)*T(150))', None, '-1'), ('re((1+i)**8)', None, '16'), ('arg(6*T(90)/(2*T(30)))', None, '60'),
          ('(180+180) % 360', None, '0'), ('first(lambda n: same(T(n)**2, i))', None, '45')],
}
# the feedback of these boxes shows a value worked from rounded inputs, one unit below the rounding of the true value
ASK_SHOWN_FROM_ROUNDED = {}

# One entry per drill item: (expression or True/False, decimal places asked for or None, the number the solution must show).
DRILL_KEY = [('re((4-3*i)+(-1+5*i))', None, '3'), ('im((2+i)*(3+4*i))', None, '11'), ('re((1-2*i)**2)', None, '-3'), ('re((4+3*i)*(4-3*i))', None, '25'),
             ('re((4+2*i)/(1+i))', None, '3'), ('30 % 4', None, '2'), ('re(i**100)', None, '1'), (True, None, None), (False, None, None), ('mod(8-6*i)', None, '10'),
             ('mod(2+3*i)', 3, '3.606'), ('mod((-2+i)-(4+9*i))', None, '10'), (True, None, None), ('re(i*(4+7*i))', None, '-7'), ('im(T(-90)*(5+2*i))', None, '-5'),
             (False, None, None), ('4*cosd(120)', None, '-2'), ('arg(-5)', None, '180'), ('im((1+i)**10)', None, '32'), ('arg(1.5*T(80)*4*T(130))', None, '210')]

# Quiz B: for each question, what each option must show, in the order of the data file (the correct one first): an
# expression whose value the option's formula must have, a tuple of expressions for the numbers the option prints in
# order, or None for an option that is not a computed number.
QUIZ_KEY = {
 'qb': [['(2+3*i)*(1-i)', '(2+3*i**2)+(3-2)*i', '2*1+3*(-1)*i', 'conj((2+3*i)*(1-i))'],
        ['10/(3+i)', 'conj(10/(3+i))', '10*(3-i)', '10*(3-i)/(9-1)'],
        ['i**87', 'i**85', 'i**86', 'i**88'],
        ['mod(5-12*i)', '5-12', '5+12', 'sqrt(12**2-5**2)'],
        ['mod((2+i)-(-1+5*i))', 'mod((2+i)+(-1+5*i))', '3+4', 'mod(-1+5*i)-mod(2+i)'],
        ['T(90)*(2-5*i)', '(-i)*(2-5*i)', '(-1)*(2-5*i)', 'conj(2-5*i)'],
        [('3*2', '40+110'), ('3+2', '40+110'), ('3*2', '40*110'), ('3+2', '110-40')],
        ['(1+i)**6', 'conj((1+i)**6)', '-mod((1+i)**6)', '0'],
        ['T(100)*T(170)', 'conj(T(100)*T(170))', 'T(180)', 'T(100*170)'],
        ['8*T(200)/(2*T(50))', '(8-2)*T(200-50)', '(8/2)*T(200/50)', '(8/2)*T(200+50)']],
}
# Quiz A: an option that is a formula. 'equals': the right option equals this expression for every value of the letters
# and each wrong option does not. 'true': the right option is a true statement and each wrong one is false.
QUIZ_FN = {('qa', 1): ('equals', '(a + bi)(c + di)'), ('qa', 0): ('true', None), ('qa', 9): ('true', None)}
# Numbers in a question box that are not in its key expression: each with the computation it must agree with
# (exactly, or as a rounding), or None for a plain label such as the place "x = 0".
ASK_EXTRA = {
 ('start', 3): {'6': '2*3'}, ('tab1', 0): {'1': '-re(i**2)', '4': 'im((2+i)**2)'}, ('tab1', 5): {'6': '2*3'}, ('tab1', 7): {'6': '2*3'},
 ('tab2', 6): {'100': '4*25', '26': '2026 % 100'}, ('tab2', 8): {'48': '4*12'}, ('tab2', 9): {'96': '4*24'}, ('tab2', 12): {'2': None},
 ('tab3', 12): {'8': 'im(4*(3+2*i))'}, ('tab4', 5): {'0': None}, ('tab4', 11): {'0': None}, ('tab5', 1): {'1': '2*cosd(60)'},
 ('tab5', 3): {'0': None, '360': None}, ('tab5', 14): {'359': '360-1'}, ('tab5', 15): {'1': 'mod(T(45))', '0': None, '90': 'arg(i)'},
}
# A second way to the same answer that the box names: it must give the same shown value.
ASK_ALSO = {('start', 6): ['1/2'], ('tab2', 3): ['4 if not any(same(i**n, 1) for n in (1, 2, 3)) else 0']}
TOL_EXACT = '0.0005'      # the tolerance of a box whose answer is exact
QUESTIONS_FILE = os.path.join(HERE, 'checked_questions.txt')
def load_questions():
    """The numbers each question box prints, as last read through (verify.py --questions)."""
    out = {}
    if os.path.exists(QUESTIONS_FILE):
        for line in rd('checked_questions.txt').splitlines():
            if line.strip() and not line.startswith('#'):
                part, k, nums = (line.split('\t') + [''])[:3]; out[(part, int(k))] = nums
    return out
def found_questions(src):
    return {(part, k): ' '.join(x for x, _ in nums_pct(clean(q))) for part in ASK_KEY for k, (ans, tol, q, ok, no) in enumerate(ASK_RE.findall(src[part + '.html']))}

# Where each quiz question sends the reader, typed from the subject of the question.
QUIZ_REF = {'qa': [1, 1, 2, 3, 3, 3, 4, 5, 5, 5], 'qb': [1, 1, 2, 3, 3, 4, 5, 5, 5, 5]}
# The theorem that each drill solution or hint cites, typed from the subject of the prompt.
DRILL_THM = {12: [3], 15: [4]}
HINT_THM = {}
# The theorems cited in the reasons of each Proof Builder proof, in order.
PROOF_THM = [[], [], [1], [4]]
# A heading or list line "Theorem N: ..." names its theorem by one of these words.
THEOREM_WORDS = {1: ['arithmetic', 'sums, products and reciprocals', 'the product of', 'the reciprocal of'], 2: ['powers of $i$', 'i^n'], 3: ['shift', 'adding $w'],
                 4: ['quarter turn', 'multiplying by $i$'], 5: ['lengths multiply', '|zw|'], 6: ['stretch and a turn', 'the lengths multiply and the angles add', 'polar form'],
                 7: ['turn numbers', 'T(\\theta)']}
OTHER_SHEET = re.compile(r"Sheet \d+(?:,|'s) Theorems? \d+(?:(?:,| and) \d+)*")
def cited(text):
    """The theorems of this sheet that a text cites. "Sheet 1, Theorem 7" names a theorem of another sheet."""
    return [int(x) for x in re.findall(r'Theorem (\d+)', OTHER_SHEET.sub(' ', text))]

THEOREM_HOME = {1: 'tab1', 2: 'tab2', 3: 'tab3', 4: 'tab4', 5: 'tab5', 6: 'tab5', 7: 'tab5'}
TAB_NUM = {'tab1': 1, 'tab2': 2, 'tab3': 3, 'tab4': 4, 'tab5': 5}

NUMP = re.compile(r'(?<![\w.])(\d+(?:(?:\{,\}|,)\d{3})*(?:\.\d+)?)(\s*\\?%)?')
def strip_names(text):
    """Subscripts and numbered references are names, not quantities."""
    text = re.sub(r'_\{?\d+\}?', '', text)
    return re.sub(r'\b(Theorems?|[Tt]abs?|Sheets?|Facts?|Proofs?|[Ss]teps?) \d+((,| and| to) \d+)*', r'\1', text)
def nums_pct(text):
    return [(k.group(1).replace('{,}', '').replace(',', ''), bool(k.group(2))) for k in NUMP.finditer(strip_names(text))]
def expr_numbers(expr):
    return re.findall(r'(?<![\w.])(\d+\.\d+|\d+)(?![\w.])', expr)
def in_set(x, pct, allowed):
    if x in allowed: return True
    v = mpf(x)
    return any(exact(v, mpf(a)) or (pct and exact(v / 100, mpf(a))) for a in allowed)
BARE = re.compile(r'-?\d+(?:\{,\}\d{3})*(?:\.\d+)?(?:\\%|\^\\circ)?')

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
        if not is_real(v) or not rounds_to(v, mpf(x), dd): F('%s: %s is not %s (%s)' % (lab, x, cond, show(v)))

ASK_RE = re.compile(r'<div class="ask" data-ans="([^"]*)" data-tol="([^"]*)">\s*<span class="ask-q">(.*?)</span>\s*<input.*?<span class="ask-ok">(.*?)</span><span class="ask-no">(.*?)</span></div>', re.S)
def numbers_in(text):
    """The numbers printed in a piece of text, separators removed."""
    return [x.replace('{,}', '').replace(',', '') for x in re.findall(r'(?<![\w.])\d+(?:(?:\{,\}|,)\d{3})*(?:\.\d+)?', text)]
def signed_numbers(text):
    """The numbers of a text with their signs: a minus is a sign when it opens a formula or follows "(", "=", "," or a relation."""
    out = []
    for k in re.finditer(r'(-\s*)?(?<![\w.])(\d+(?:\.\d+)?)', text.replace('\u2212', '-')):
        neg = False
        if k.group(1):
            before = text[:k.start()].rstrip()
            neg = not before or before[-1] in '$(=,{[&' or before.endswith(('\\approx', '\\cdot', '\\times', ' is', ' equals', ' gives', ' to'))
        out.append(('-' if neg else '') + k.group(2))
    return out
def shows(text, want):
    """Does the text print the number want (with its minus sign, when it has one)?"""
    return want in (signed_numbers(text) if want.startswith('-') else numbers_in(text))
PLACES = {'one': 1, 'two': 2, 'three': 3, 'four': 4}
SAID = re.compile(r'(one|two|three|four) decimal places?')

def check_asks(src, F):
    n = 0
    reviewed, now = load_questions(), found_questions(src)
    for key in sorted(set(reviewed) | set(now)):
        if reviewed.get(key) != now.get(key): F('%s question box %d prints the numbers "%s", and "%s" was read through (verify.py --questions after reading it)' % (key[0], key[1], now.get(key), reviewed.get(key)))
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
            if not is_real(true): F(lab + ': the key expression is not a real number'); continue
            if abs(ans_v - true) > mpf(10) ** -9 * max(1, abs(true)): F('%s: stored answer %s, recomputed %s' % (lab, ans, mp.nstr(true, 12)))
            want_tol = mpf('1.5') * mpf(10) ** -d if d is not None else None
            if d is not None and abs(tol_v - want_tol) > mpf(10) ** -12: F('%s: tolerance %s does not fit %d decimal places (want %s)' % (lab, tol, d, mp.nstr(want_tol, 6)))
            if d is None and tol != TOL_EXACT: F('%s: tolerance %s, and an exact answer takes %s' % (lab, tol, TOL_EXACT))
            said = SAID.search(q)
            if d is not None and (not said or PLACES[said.group(1)] != d): F('%s: the question does not ask for %d decimal place(s), as the key does' % (lab, d))
            if d is None and said: F('%s: the question asks for decimal places, and the key says the answer is exact' % lab)
            # the number the feedback shows
            if d is not None:
                want = rnd(true, d)
                if (part, i) in ASK_SHOWN_FROM_ROUNDED:
                    e2, d2 = ASK_SHOWN_FROM_ROUNDED[(part, i)]; want = rnd(m(e2), d2)
                    if abs(mpf(want) - true) > tol_v: F('%s: the value shown (%s) would not be accepted' % (lab, want))
            else:
                want = rnd(true, len(shown.split('.')[1]) if '.' in shown else 0)
                if not exact(mpf(want), true): F('%s: the key says exact, but %s is not a terminating decimal of that length' % (lab, expr))
            if want != shown: F('%s: the key expects the feedback to show %s, recomputed %s' % (lab, shown, want))
            if not shows(clean(ok), want): F('%s: the feedback does not show %s' % (lab, want))
            if not ok.strip() or not no.strip(): F(lab + ': empty feedback')
            # the numbers in the question are the numbers of the key
            qn = nums_pct(clean(q))
            extra = ASK_EXTRA.get((part, i), {}); check_extras(lab, extra, F)
            also = ASK_ALSO.get((part, i), [])
            for e2 in also:
                v = m(e2)
                if d is None:
                    if not exact(v, true): F('%s: %s is not the answer %s' % (lab, e2, shown))
                elif rnd(v, d) != want and rnd(v, d) != rnd(true, d): F('%s: %s gives %s, not %s' % (lab, e2, rnd(v, d), want))
            base_set = set(expr_numbers(expr)) | set(extra) | {shown.lstrip('-'), want.lstrip('-')} | set(sum((expr_numbers(e2) for e2 in also), []))
            loose_q, _ = loose_numbers(clean(q), base_set)           # a worked line inside the question is recomputed where it stands
            for x, pct in loose_q:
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
def cell_values(cell):
    """The values of the first sides of the statements in a cell's first formula: "$3 + 4i$" gives one value, "$(3, 4)$" two."""
    fs = formulas(cell)
    if not fs: return None
    tex = fs[0].strip()
    if tex.startswith('(') and tex.endswith(')') and ',' in tex: tex = tex[1:-1]          # a point (x, y)
    out = []
    for sides, rels in split_statements(tokenize(tex)):
        sv = side_value(sides[0])
        if sv is None: return None
        out.append(sv[1])
    return out
def cell_ok(g, w):
    """Does the cell g agree with its key w? Keys: None (not checked); a text; ('val', expr): the cell's formula has
    that value; ('pt', expr): the cell is the point of that number; ('valr', expr, d): the value, then its rounding to
    d places; ('near', expr, tol): the value within tol; ('nums', [..]): the numbers the cell prints."""
    if w is None: return True
    if isinstance(w, str): return g == w
    kind = w[0]
    if kind == 'nums': return numbers_in(g) == list(w[1])
    got = cell_values(g)
    if got is None: return False
    true = m(w[1])
    if kind == 'pt': return len(got) == 2 and exact(got[0], mp.re(true)) and exact(got[1], mp.im(true))
    if kind == 'val': return len(got) == 1 and exact(got[0], true)
    if kind == 'valr': return len(got) == 1 and exact(got[0], true) and numbers_in(g)[-1:] == [rnd(true, w[2])]
    if kind == 'near': return len(got) == 1 and abs(got[0] - true) <= mpf(w[2])
    return False

SIGN_WORD = lambda x: 'zero' if m(x) == 0 else 'positive' if m('(%s)**2' % x) > 0 else 'negative'
UNITS4 = ('1', 'i', '-1', '-i')
# For each table with numbers: the rows it must have, one key per cell (see cell_ok).
TABLE_KEY = {
 ('start', 0): lambda: [[('val', x), ('val', '(%s)**2' % x), SIGN_WORD(x)] for x in ('-2', '-0.5', '0', '0.5', '2')],
 ('tab2', 0): lambda: [[('val', str(n)), ('val', 'i**%d' % n), ('val', 'i**%d' % n) if n else 'by definition'] for n in range(9)],
 ('tab3', 0): lambda: [[('val', z), ('pt', z), ('valr', 'mod(%s)' % z, 3) if z == '1+i' else ('val', 'mod(%s)' % z)] for z in ('1', 'i', '-1', '-i', '3+4*i', '1+i')],
 ('tab4', 0): lambda: [[('val', u), ('val', '(%s)*(3+i)' % u), ('val', 'arg(%s)' % u)] for u in UNITS4],
 ('tab4', 1): lambda: [[('val', str(n)), ('val', '%d %% 4' % n), ('val', 'i**%d' % n), ('nums', [str(90 * n), xs(m('(90*%d) %% 360' % n))])] for n in (5, 10, 23)],
 ('tab5', 0): lambda: [[('val', z), ('val', 'mod(%s)' % z), ('val', 'arg(%s)' % z), ('val', z)] for z in ('1', 'i', '-1', '-i', '2*i')]
                      + [[('val', '1+i'), ('valr', 'mod(1+i)', 3), ('val', 'arg(1+i)'), ('val', '1+i')],
                         [('val', '3+i'), ('valr', 'mod(3+i)', 3), ('nums', [rnd(m('arg(3+i)'), 1)]), ('near', '3+i', '0.005')]],
 ('tab5', 1): lambda: [[('val', str(dg)), ('val', '%d*pi/180' % dg), ('nums', [rnd(m('%d*pi/180' % dg), 3)]), ('val', 'T(%d)' % dg)] for dg in (90, 180, 270, 360)],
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
                try: ok = cell_ok(g, w)
                except (SyntaxError, TypeError, ValueError, ZeroDivisionError): ok = False
                if not ok: F('%s table %d row %d cell %d: reads "%s", the key says %r' % (part, k, i + 1, j + 1, g[:60], w if isinstance(w, str) else w[1:]))
    return ncell

# Every slider of a figure: (lowest value, highest value, step, starting value), typed from the design of the figure.
SLIDERS = {'pw-n': ('0', '40', '1', '0'), 'pt-a': ('-5', '5', '1', '3'), 'pt-b': ('-5', '5', '1', '2'), 'sf-c': ('-2', '4', '1', '3'), 'sf-d': ('-2', '4', '1', '2'),
           'po-r': ('0.5', '3', '0.5', '2'), 'po-t': ('0', '345', '15', '60'), 'mu-c': ('-1', '1', '0.5', '1'), 'mu-d': ('-1', '1', '0.5', '0'),
           'st-c': ('-1', '1.5', '0.5', '1.5'), 'st-d': ('-1', '1.5', '0.5', '1')}
SLIDER_UNIT = {'po-t': '\u00b0'}
CUBICS = [(6, 9, 3), (9, 28, 4), (15, 4, 4)]            # x^3 = px + q and its real solution, for the three buttons of tab 1
QT_LABEL = {0: 'Start again', 1: 'Multiply by $i$', 2: 'Multiply by $-1$', 3: 'Multiply by $-i$'}
PW_LABEL = {-1: 'Back one step', 0: 'Start again', 1: 'Multiply by i'}
def check_controls(src, F):
    """Every button of a figure shows the value it sets, and every slider has the reviewed range and a readout that starts at its value."""
    n, seen = 0, set()
    for part in ('start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']
        for mm in re.finditer(r'<button class="chip-btn[^"]*"([^>]*)onclick="(\w+)\((-?[\d.]*)\)"[^>]*>(.*?)</button>', t, flags=re.S):
            attrs, fn, arg, label = mm.group(1), mm.group(2), mm.group(3), html.unescape(mm.group(4)).replace('\u2212', '-')
            if fn in ('predictPick', 'ptConj', 'drillReset', 'qpNew', 'qpCheck'): continue
            n += 1; lab = '%s: the button "%s"' % (part, label)
            if arg == '': F(lab + ' sets no value'); continue
            k = int(mpf(arg))
            da = re.search(r'data-\w+="(-?[\d.]+)"', attrs)
            if da and not exact(mpf(da.group(1)), mpf(arg)): F(lab + ' has two different values in its tag')
            if fn == 'cbSet':
                if not 0 <= k < len(CUBICS): F(lab + ' names a cubic that is not in the key'); continue
                p_, q_, x_ = CUBICS[k]
                if label != 'x\u00b3 = %dx + %d' % (p_, q_): F(lab + ' does not show the equation it sets (x^3 = %dx + %d)' % (p_, q_))
                if x_ ** 3 != p_ * x_ + q_: F(lab + ': the key solution does not solve the equation')
            elif fn == 'qtMul':
                if QT_LABEL.get(k) != label: F(lab + ' does not show what it does (%s)' % QT_LABEL.get(k))
                elif k and not exact(side_value(tokenize(formulas(label)[0]))[1], I ** k): F(lab + ': its factor is not i to the power %d' % k)
            elif fn == 'pwStep':
                if PW_LABEL.get(k) != label: F(lab + ' does not show what it does (%s)' % PW_LABEL.get(k))
            else: F(lab + ' is not in the checker')
        for mm in re.finditer(r'<input type="range" id="([\w-]+)"([^>]*)>', t):
            sid, attrs = mm.group(1), mm.group(2)
            n += 1; seen.add(sid)
            if sid not in SLIDERS: F('%s: the slider %s is not in the checker' % (part, sid)); continue
            got = tuple((re.search(r'\b%s="(-?[\d.]+)"' % a, attrs) or [None, None])[1] for a in ('min', 'max', 'step', 'value'))
            if got != SLIDERS[sid]: F('%s: slider %s has min, max, step, value %r, and the key says %r' % (part, sid, got, SLIDERS[sid])); continue
            lo, hi, st, val = (mpf(x) for x in got)
            if not lo <= val <= hi or (val - lo) / st != mp.floor((val - lo) / st) or (hi - lo) / st != mp.floor((hi - lo) / st): F('%s: slider %s starts off its steps or outside its range' % (part, sid))
            out = re.search(r'id="%s-out">([^<]*)<' % sid, t)
            want = got[3] + SLIDER_UNIT.get(sid, '')
            if not out or html.unescape(out.group(1)) != want: F('%s: the readout of slider %s starts as "%s", and the slider starts at %s' % (part, sid, out.group(1) if out else '', want))
    for sid in sorted(set(SLIDERS) - seen): F('the slider %s is in the checker and not on the page' % sid)
    return n

def check_drill(data, F):
    D = data['DRILL']
    if len(D) != len(DRILL_KEY): F('drill: %d items, %d in DRILL_KEY' % (len(D), len(DRILL_KEY))); return 0
    for i, (d, (expr, dec, shown)) in enumerate(zip(D, DRILL_KEY)):
        lab = 'drill item %d' % (i + 1)
        if d['type'] != 'tf' and d.get('kind') not in data['DRILL_HINT']: F(lab + ': no hint for kind %s' % d.get('kind'))
        if cited(d['q'] + ' ' + d['sol']) != DRILL_THM.get(i, []): F('%s: cites the theorems %r, the key says %r' % (lab, cited(d['q'] + ' ' + d['sol']), DRILL_THM.get(i, [])))
        extra = DRILL_EXTRA.get(i, {}); check_extras(lab, extra, F)
        base_set = set(extra) | (set(expr_numbers(DRILL_TF.get(i, ''))) if isinstance(expr, bool) else set(expr_numbers(expr)) | {shown.lstrip('-')})
        qn = nums_pct(clean(d['q']))
        for x, pct in qn:
            if not in_set(x, pct, base_set): F('%s: the prompt has the number %s, which is not in the key' % (lab, x))
        have = collections.Counter(expr_numbers(DRILL_TF.get(i, '')) if isinstance(expr, bool) else expr_numbers(expr) + [shown.lstrip('-')])
        for x, cnt in collections.Counter(x for x, _ in qn).items():           # "(4 + 3i)(4 - 3i)" has its numbers as often as the key does
            if x not in extra and cnt > have[x]: F('%s: the prompt has the number %s %d time(s), and the key has it %d time(s)' % (lab, x, cnt, have[x]))
        loose, allowed = loose_numbers(clean(d['sol']), base_set | set(x for x, _ in qn))
        for x, pct in loose:
            if not in_set(x, pct, allowed): F('%s: the solution has the number %s, which does not come from the prompt or the key' % (lab, x))
        if isinstance(expr, bool):
            if d['type'] != 'tf' or d['ans'] is not expr: F('%s: true-false answer %r, key %r' % (lab, d.get('ans'), expr))
            if i not in DRILL_TF or m(DRILL_TF[i]) is not True: F('%s: the computation behind the true-false key does not hold' % lab)
            continue
        if d['type'] != 'num': F(lab + ': type'); continue
        true = m(expr); ans_v, tol_v = mpf(repr(d['ans'])), mpf(repr(d['tol']))
        if not is_real(true): F(lab + ': the key expression is not a real number'); continue
        if abs(ans_v - true) > mpf(10) ** -9 * max(1, abs(true)): F('%s: stored answer %r, recomputed %s' % (lab, d['ans'], mp.nstr(true, 12)))
        said = SAID.search(d['q'])
        if dec is not None:
            if abs(tol_v - mpf('1.5') * mpf(10) ** -dec) > mpf(10) ** -12: F('%s: tolerance %r does not fit %d decimal places' % (lab, d['tol'], dec))
            if not said or PLACES[said.group(1)] != dec: F('%s: the prompt does not ask for %d decimal places' % (lab, dec))
            want = rnd(true, dec)
        else:
            if repr(d['tol']) != TOL_EXACT: F('%s: tolerance %r, and an exact answer takes %s' % (lab, d['tol'], TOL_EXACT))
            if said: F('%s: the prompt asks for decimal places, and the key says the answer is exact' % lab)
            want = rnd(true, len(shown.split('.')[1]) if '.' in shown else 0)
            if not exact(mpf(want), true): F('%s: the key says exact, but the value is not' % lab)
        if want != shown: F('%s: the key expects the solution to show %s, recomputed %s' % (lab, shown, want))
        if not shows(clean(d['sol']), want): F('%s: the solution does not show %s' % (lab, want))
    for kind, text in data['DRILL_HINT'].items():
        if cited(text) != HINT_THM.get(kind, []): F('drill hint %s: cites the theorems %r, the key says %r' % (kind, cited(text), HINT_THM.get(kind, [])))
    return len(D)

# Drill: numbers of a prompt or solution that are not in the key expression, with what they must agree with.
DRILL_EXTRA = {5: {'0': None, '1': None, '3': None}, 14: {'0': None}, 17: {'0': None, '360': None}, 18: {'90': '(10*45) % 360'}}
# Drill: the computation behind each true-false item. It must come out True.
DRILL_TF = {7: 'same(i**17, i**41) and 17 % 4 == 41 % 4', 8: 'not same(i**6, 1) and same(i**6, -1)', 12: 're(2-3*i) == 2 and im(2-3*i) == -3',
            15: 'all(same(mod(i*z - 0), mod(z - 0)) for z in (3+4*i, -2+i, 5, -1.5*i))'}
# Quiz B: the numbers of each question and explanation that are not in the options' key expressions.
QUIZ_EXTRA = {2: {'2': '86 % 4', '0': '88 % 4'}, 3: {'144': '12**2', '25': '5**2'}, 4: {'6': 'im((2+i)+(-1+5*i))', '0': None}, 5: {'0': None}, 8: {'90': 'arg(i)'}}

def linear_extensions(n, deps):
    out = []
    for perm in itertools.permutations(range(n)):
        pos = {v: i for i, v in enumerate(perm)}
        if all(pos[a] < pos[b] for a, b in deps): out.append(list(perm))
    return out

def option_value(opt):
    """The value of an option that is one formula, or None."""
    fs = formulas(clean(opt))
    if len(fs) != 1: return None
    try: sv = side_value(tokenize(fs[0]))
    except SyntaxError: return None
    return None if sv is None else sv[1]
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
            if re.search(r'\b(first|second|third|fourth|last) option\b|\boption [A-D]\b|\b[Oo]ptions? \(?[A-Da-d1-4]\)?\b', clean(q['exp'])): F(lab + ': the explanation names an option by its position, and options are shuffled')
            if '?' not in q['q'] and not re.match(r'(Compute|Write) ', clean(q['q'])): F(lab + ': the question has no question mark')
            if len(clean(q['exp'])) < 120: F(lab + ': explanation too short')
            wrong = [clean(o).strip() for o in q['opts'][1:]]                 # in the data file the correct option comes first
            for named in re.finditer(r'The options? ((?:\$[^$]+\$(?:, | and )?)+)', clean(q['exp'])):
                for tex in re.findall(r'\$[^$]+\$', named.group(1)):
                    if tex not in wrong: F('%s: the explanation speaks of the option %s, which is not one of the wrong options' % (lab, tex))
        key = QUIZ_KEY.get(qid)
        if not key: continue
        if len(key) != len(qs): F('%s: QUIZ_KEY has %d entries' % (qid, len(key))); continue
        for i, (q, row) in enumerate(zip(qs, key)):
            vals = []
            for j, (opt, k) in enumerate(zip(q['opts'], row)):
                if k is None: vals.append(None); continue
                if isinstance(k, tuple):
                    want = tuple(xs(m(e)) for e in k)
                    if tuple(numbers_in(clean(opt))) != want: F('%s question %d option %d: prints %s, recomputed %s' % (qid, i + 1, j + 1, ' '.join(numbers_in(clean(opt))), ' '.join(want)))
                    vals.append(want); continue
                true = m(k); got = option_value(opt)
                if got is None or not exact(got, true): F('%s question %d option %d: shows %s, recomputed %s' % (qid, i + 1, j + 1, 'no number' if got is None else show(got), show(true)))
                vals.append(true)
            nv = [v for v in vals if v is not None]
            if any((a == b) if isinstance(a, tuple) or isinstance(b, tuple) else exact(a, b) for a, b in itertools.combinations(nv, 2)): F('%s question %d: two options have the same value' % (qid, i + 1))
            lab = '%s question %d' % (qid, i + 1)
            extra = QUIZ_EXTRA.get(i, {}); check_extras(lab, extra, F)
            def knums(k): return set() if k is None else set(sum((expr_numbers(e) for e in (k if isinstance(k, tuple) else (k,))), []))
            right = knums(row[0])
            qn = nums_pct(clean(q['q']))
            for x, pct in qn:
                if not in_set(x, pct, right | set(extra)): F('%s: the question has the number %s, which is not in the key of the right answer' % (lab, x))
            have = collections.Counter(sum((expr_numbers(e) for e in (row[0] if isinstance(row[0], tuple) else (row[0],))), [])) if row[0] is not None else collections.Counter()
            for x, cnt in collections.Counter(x for x, _ in qn).items():
                if x not in extra and cnt > have[x]: F('%s: the question has the number %s %d time(s), and the key of the right answer has it %d time(s)' % (lab, x, cnt, have[x]))
            every = right | set(extra) | set(x for x, _ in qn)
            for k in row: every |= knums(k)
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
        for mm in re.finditer(r'<div class="formula-card thm"[^>]*>\s*<div class="fc-title">Theorem (\d+):(.*?)</div>', t, flags=re.S):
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
            ends = [x for x in (seg.find('<!--'), seg.find('<div class="formula-card thm"')) if x > 0]
            body = seg[:min(ends)] if ends else seg
            if not re.search(r'<div class="proof-head">(Proof of|Why) Theorem %d\b' % N, body): F('Theorem %d: the proof heading names another theorem' % N)
            steps = [int(x) for x in re.findall(r'<div class="step-num">(\d+)</div>', body)]
            if steps != list(range(len(steps))) or len(steps) < 3: F('Theorem %d: proof steps are numbered %r' % (N, steps))
            if not re.search(r'<div class="step-num">0</div><div class="step-body"><p><strong>The plan\.</strong>', body): F('Theorem %d: the proof does not open with "The plan"' % N)
            if 'status-pill' in mm.group(2) and 'below' not in mm.group(2): F('Theorem %d: status pill' % N)
            closes = re.findall(r'<p class="qed">This proves Theorem (\d+)\.', body)          # a proof's closing line names its own theorem
            if closes != [str(N)]: F('Theorem %d: the closing line of its proof reads %r' % (N, closes))
        if re.fullmatch(r'tab[1-5]', part) and not re.search(r'<div class="section-number">%s</div>' % part[3], t): F('%s: the number in its heading is not %s' % (part, part[3]))
        # a worked example states what is given and what is wanted
        for mm in re.finditer(r'<p class="we-head">', t):
            nxt = t[mm.end():mm.end() + 900]
            if not re.search(r'<span class="gk">Given</span>.*?<span class="gk"[^>]*>Wanted</span>', nxt, flags=re.S): F(part + ': a worked example without Given and Wanted')
        # no reference to a theorem that comes later
        for N in cited(re.sub(r'<[^>]+>', ' ', t)):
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
    for N in cited(text):
        if N not in THEOREM_HOME: F('the text names Theorem %d' % N)
    for mm in OTHER_SHEET.finditer(text):                 # a theorem of another sheet: only Sheet 1 has been published
        if not re.match(r"Sheet 1(,|'s) Theorems? [1-7]\b", mm.group(0)): F('the text cites "%s", and only Sheet 1 comes before this sheet' % mm.group(0))
    for c in data['CHECKLIST']:
        if not re.fullmatch(r't[1-5]', c[0]): F('checklist: ref ' + c[0])
        for N in cited(c[1]):
            if THEOREM_HOME.get(N) != 'tab' + c[0][1:]: F('checklist: a line about Theorem %d links to %s' % (N, c[0]))
    if [c[0] for c in data['CHECKLIST']] != ['t1', 't1', 't2', 't3', 't3', 't3', 't4', 't4', 't5', 't5', 't5', 't5']: F('checklist: the tabs of the lines changed')
    for part in ('tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']; raw = t[t.index('class="card next"'):]; seg = re.sub(r'<[^>]+>', ' ', raw)
        want = 't%d' % (TAB_NUM[part] + 1) if part != 'tab5' else 'sum'
        if re.findall(r"goTab\('(\w+)'", raw) != [want]: F('%s: the Next question card must open %s' % (part, want))
        if part != 'tab5' and str(TAB_NUM[part] + 1) not in re.findall(r'\b[Tt]ab (\d)', seg): F('%s: the Next question card must name tab %d' % (part, TAB_NUM[part] + 1))
    seg5 = re.sub(r'<[^>]+>', ' ', src['tab5.html'][src['tab5.html'].index('class="card next"'):])
    if re.findall(r'Sheet (\d)', seg5) != ['1', '1', '1', '3']: F('tab5: the Next question card must compare with Sheet 1 and then name Sheet 3')
    if [c[0] for c in data['CHECKLIST']] != sorted(c[0] for c in data['CHECKLIST']): F('checklist: lines are not in the order of the tabs')
    # Euler's formula is the discovery of Sheet 3: it is not stated anywhere on this sheet
    if re.search(r'e\^\{?\s*(?:-\s*)?(?:\d*\s*i|\\theta|\\varphi|\\pi|\d*\\pi)|\\exp\b|e\^\{[^{}]*i[^{}a-zA-Z]*\}', whole + json.dumps(data) + src['fc_data.txt']): F("something that looks like Euler's formula (e to a power with i or an angle) is on the sheet")

LIBRARY_LINKS = {'../index.html', '../algebra/factoring-worksheet.html', '../number-theory/Number-Theory-1-Modular-Arithmetic.html',
                 '../test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', '../test-prep/act/ACT-Math-Coordinate-Geometry-and-Conics.html',
                 '../test-prep/act/ACT-Math-Trigonometry.html'}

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
    def C(tex):
        """The value of a formula side written as on the sheet, such as "(3 + 2i)(1 + 4i)"."""
        return side_value(tokenize(tex))[1]
    def Csub(tex, **vals):
        """The value of a formula of the sheet with numbers put in for its letters."""
        r = Reader(tokenize(tex), env=lambda name: mp.mpmathify(vals[name]))
        v = r.expr()
        if r.peek() is not None: raise ValueError('could not read all of ' + tex)
        return tidy(v)
    def tabs_with(phrase):
        """The tabs 1 to 5 whose text has the phrase."""
        return [k for k in range(1, 6) if any(lab.startswith('tab%d.html' % k) and phrase in u for lab, u in units)]
    def home(phrase):
        t = tabs_with(phrase)
        return t[0] if t else None
    def plain(h):
        return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', h)).split())
    cards, proofs = {}, {}
    for k in range(1, 6):
        s = src.get('tab%d.html' % k, '')
        for c in re.finditer(r'<div class="formula-card thm(?: [^"]*)?"[^>]*>\s*<div class="fc-title">Theorem (\d+)\b', s):
            cards[int(c.group(1))] = (k, plain(s[c.start():proofkit._div_end(s, c.start())]))
        for c in re.finditer(r'<div class="proof-head">Proof of Theorem (\d+)</div>', s):
            body = s[c.end():proofkit._div_end(s, s.rfind('<div class="proof">', 0, c.start()))]
            proofs[int(c.group(1))] = dict((st.group(1).strip(), plain(body[st.end():proofkit._div_end(body, st.start())]))
                                           for st in re.finditer(r'<div class="derivation-step"><div class="step-num">([^<]*)</div><div class="step-body">', body))
    def thm(n): return cards.get(n, (None, ''))[1]
    def thm_tab(n): return cards.get(n, (None, ''))[0]
    def pstep(n, k): return proofs.get(n, {}).get(str(k), '')
    def proof(n): return ' '.join(proofs.get(n, {}).values())
    def sheet1(n):
        t = stored_theorems().get('1', {}).get('theorems', {}).get(str(n))
        return plain(t['title'] + ' ' + t['html']) if t else ''
    by_label = dict(units)
    def unit(label): return by_label.get(label, '')
    def FIG(name):
        """A point that a figure is built on, such as MARK = [3, 1] in app.js, as a complex number."""
        c = re.search(r'\b%s = \[(-?[\d.]+), (-?[\d.]+)\]' % name, rd('app.js'))
        return mpf(c.group(1)) + I * mpf(c.group(2))
    exec(TIES, {'T': T, 'U': U, 'm': m, 'V': m, 'R': R, 'E': E, 'C': C, 'Csub': Csub, 'tabs_with': tabs_with, 'home': home, 'FIG': FIG, 'thm': thm, 'thm_tab': thm_tab, 'pstep': pstep, 'proof': proof, 'sheet1': sheet1, 'unit': unit, 'near': near, 'PERIOD_I': PERIOD_I, 'cubic_D': cubic_D, 'SLIDERS': SLIDERS, 'CUBICS': CUBICS, 'I': I, 'turn': turn, 'tidy': tidy, 'is_real': is_real,
                'mp': mp, 'mpf': mpf, 'rnd': rnd, 'data': data, 'src': src, 'corpus': corpus, 'exact': exact,
                'ASK_KEY': ASK_KEY, 'DRILL_KEY': DRILL_KEY, 'len': len, 'sum': sum, 'min': min, 'max': max, 'range': range, 'all': all, 'any': any, 'abs': abs, 'int': int, 'str': str, 'list': list})

TIES = r'''
# ---- counts stated in the text ----
T('SHEET 2 OF 5', True)
T('Twenty prompts:', len(data['DRILL']) == 20)
T('Correct: 0 / 20', len(data['DRILL']) == 20)
T('Four proofs from this sheet', len(data['PROOFS']) == 4)
T('Quiz A · Overview (10 questions)', len(data['QUIZ']['qa']) == 10)
T('Quiz B · Apply It (10 questions)', len(data['QUIZ']['qb']) == 10)
T('Score: 0 / 10', True, 2)
T('0 of 12 mastered', len(data['CHECKLIST']) == 12)

# ---- sentences that the sweeps showed no other check reads. Each one is tied to a computation. ----
# E(a, b): two key expressions have the same value. R(expr, '1.732'): the printed number is a rounding of expr.
# Csub(formula, a=.., b=..): the value of a formula of the sheet with numbers put in for its letters.
# home(phrase): the first of tabs 1 to 5 whose text has the phrase. tabs_with(phrase): all of them.
# -- quiz explanations --
T(r'The number with square $1$ other than $1$ is $-1$, a real number', E('(-1)**2', '1') and not E('-1', '1'))
T(r'so $i^4$ is $1$ and not $-1$', E('i**4', '1'))
T(r'because every four factors of $i$ multiply to $1$', E('i*i*i*i', '1'))
T(r'all at distance $1$ from $0$', all(E('mod(i**%d)' % k, '1') for k in range(4)))
T(r'Example: $1 + 2i$ and $4 + 6i$ are $|-3 - 4i| = 5$ apart', E('(1+2*i)-(4+6*i)', '-3-4*i'))
T(r'for this example it is $\sqrt{5} - \sqrt{52}$', E('mod(1+2*i)**2', '5') and E('mod(4+6*i)**2', '52'))
T(r'For example $1$ goes to $i$', E('i*1', 'i'))
T(r'The clockwise quarter turn is multiplying by $-i$, and the half turn is multiplying by $-1$', E('-i', 'T(-90)') and E('-1', 'T(180)'))
T(r'Check with $i \cdot i = -1$: the lengths are $1 \cdot 1 = 1$ and the angles are $90^\circ + 90^\circ = 180^\circ$', E('mod(i)', '1') and E('arg(i)', '90') and E('arg(-1)', '180'))
T(r'The option $-1 + i$ replaces $i^2$ by $+1$', E('2 - 2*i + 3*i - 3*1', '-1+i'))
T(r'The option $2 - 3i$ multiplies the real parts and the imaginary parts separately', E('2*1 + 3*(-1)*i', '2-3*i'))
T(r'Multiply the top and the bottom by the conjugate $3 - i$', E('conj(3+i)', '3-i'))
T(r'The option $30 - 10i$ forgets to divide by $10$', E('10*(3-i)', '30-10*i') and E('(3+i)*(3-i)', '10'))
T(r'The option $\dfrac{15 - 5i}{4}$ uses $9 - 1 = 8$ for the bottom', E('10*(3-i)/8', '(15-5*i)/4'))
T(r'The other three values belong to the remainders $1$, $2$ and $0$', E('87 % 4', '3'))
T(r'The options $-7$ and $17$ add or subtract the two parts without squaring', E('5-12', '-7') and E('5+12', '17'))
T(r'The option $\sqrt{119}$ subtracts the squares, $144 - 25$. The square of $-12$ is $+144$', E('144-25', '119') and E('(-12)**2', '144') and E('5**2', '25'))
T(r'The option $\sqrt{37}$ is the modulus of the sum $1 + 6i$', E('(2+i)+(-1+5*i)', '1+6*i') and E('mod(1+6*i)**2', '37'))
T(r'The option $7$ adds $3$ and $4$ without squaring', E('3+4', '7'))
T(r'The option $\sqrt{26} - \sqrt{5}$ subtracts the two distances from $0$', E('mod(-1+5*i)**2', '26') and E('mod(2+i)**2', '5'))
T(r'The option $-5 - 2i$ is the clockwise quarter turn, $(-i)(2 - 5i)$', E('(-i)*(2-5*i)', '-5-2*i'))
T(r'The option $-2 + 5i$ is the half turn, $(-1)(2 - 5i)$', E('(-1)*(2-5*i)', '-2+5*i'))
T(r'The option $2 + 5i$ is the conjugate', E('conj(2-5*i)', '2+5*i'))
T(r'Adding the lengths gives $5$, and multiplying the angles gives $4400^\circ$', E('3+2', '5') and E('40*110', '4400'))
T(r'which is the direction of $-i$. The result is $-8i$', E('(1+i)**6', '-8*i') and E('arg(-i)', '270'))
# -- drill and its hints --
T(r'A number times its conjugate is $a^2 + b^2$: $4^2 + 3^2 = 25$', E('(4+3*i)*(4-3*i)', '4**2+3**2'))
T(r'Multiply the top and the bottom by $1 - i$', E('conj(1+i)', '1-i'))
T(r'An even exponent gives $1$ or $-1$', all(E('i**%d' % (2 * k), '(-1)**%d' % k) for k in range(1, 9)))
T(r'The difference is $-6 - 8i$', E('(-2+i)-(4+9*i)', '-6-8*i'))
T(r'Each factor multiplies the length by $\sqrt{2}$ and adds $45^\circ$ to the angle', E('mod(1+i)**2', '2') and E('arg(1+i)', '45'))
T(r'The product of $a + bi$ and $a - bi$ is $a^2 + b^2$', near(Csub(r'(a + bi)(a - bi)', a=3, b=7), Csub(r'a^2 + b^2', a=3, b=7)))
T(r'The modulus of $a + bi$ is $\sqrt{a^2 + b^2}$', near(abs(Csub(r'a + bi', a=3, b=-4)), Csub(r'\sqrt{a^2 + b^2}', a=3, b=-4)))
# -- proof builder --
T(r'Every power of $1$ is $1$', E('1**9', '1'))
T(r'The factor $(i^4)^q$ is $1$', all(E('(i**4)**%d' % q, '1') for q in range(6)))
T(r'This one takes the direction of $1$ to that of $i$, and the direction of $i$ to that of $-1$', E('i*1', 'i') and E('i*i', '-1'))
T(r'then $b$ units in the direction of $-1$', E('i*i', '-1'), 2)
T(r'The terms $-2abcd$ and $+2abcd$ cancel', E('(2*5-3*7)**2', '2**2*5**2 - 2*2*3*5*7 + 3**2*7**2') and E('(2*7+3*5)**2', '2**2*7**2 + 2*2*3*5*7 + 3**2*5**2'))
T(r'$i$ is $1$ after a quarter turn', E('T(90)*1', 'i'))
# -- flashcards --
T(r'The imaginary part of $3 - 2i$', E('im(3-2*i)', '-2'))
T(r'$-2$. The imaginary part is the real number that multiplies $i$. It is not $-2i$.', E('im(3-2*i)', '-2'))
T(r'$0$. Four powers in a row are $1$, $i$, $-1$, $-i$ in some order, and $1 + i - 1 - i = 0$', all(E('+'.join('i**%d' % (s + k) for k in range(4)), '0') for s in range(8)))
T(r'Example: the distance between $1 + 2i$ and $4 + 6i$ is $|-3 - 4i| = 5$', E('(1+2*i)-(4+6*i)', '-3-4*i'))
T(r'$-1 + 3i$. The point $(3, 1)$ goes to $(-1, 3)$', E('i*(3+i)', '-1+3*i'))
T(r'For $z = 3 + i$: $20 = 10 + 10$', E('mod(i*(3+i)-(3+i))**2', '20') and E('mod(3+i)**2', '10') and E('mod(i*(3+i))**2', '10'))
T(r'For $z = 3 + 2i$: $1 + 5i$ and $-2 + 3i$', E('(3+2*i)+i*(3+2*i)', '1+5*i') and E('i*(3+2*i)', '-2+3*i'))
T(r'The length and the angle of $1 + i$', E('mod(1+i)**2', '2') and E('arg(1+i)', '45'))
T(r'Length $\sqrt{2}$ and angle $45^\circ$. So $1 + i = \sqrt{2}\,T(45^\circ)$', E('mod(1+i)**2', '2') and E('arg(1+i)', '45'))
T(r'$(1 + i)^4$ by lengths and angles', E('(1+i)**4', '-4'))
T(r'$-4$. The length is $(\sqrt{2})^4 = 4$ and the angle is $4 \cdot 45^\circ = 180^\circ$', E('mod((1+i)**4)', '4') and E('arg((1+i)**4)', '180'))
# -- start tab and the entry line of the drill --
T(r'The equation $x^2 = 1$ has two real solutions, $1$ and $-1$', E('1**2', '1') and E('(-1)**2', '1'))
T(r'There are $0$ of them. A square of a real number is never below $0$, so it cannot equal $-4$', m('-4 < 0'))
T(r'The four products are $x^2$, $3x$, $2x$ and $6$, and $3x + 2x = 5x$', E('(7+2)*(7+3)', '7**2 + 3*7 + 2*7 + 6'))
T(r'Use the Pythagorean theorem with legs $3$ and $4$', E('sqrt(3**2+4**2)', '5'))
T(r'Find the largest multiple of $4$ that is at most $23$, and subtract it from $23$', E('23 - 4*5', '3') and m('4*6 > 23'))
T(r'If you entered a fraction, $1/2$ is the same number', E('1/2', 'cosd(60)'))
T(r'You can enter a negative number such as -3, a decimal such as 2.25 or a fraction such as 9/4', E('9/4', '2.25'))
U('practice', 'All 20', len(data['DRILL']) == 20)
# -- where a term is introduced, and where a tool is used --
T(r'It is called the imaginary unit. Introduced in tab 1.', home('Let $i$ be a number with $i^2 = -1$') == 1, 2)
T(r'which is $a - bi$. Defined in tab 1.', home('conjugate') == 1, 2)
T(r'Also called the length of $z$. Defined in tab 3.', home('called the modulus') == 3, 2)
T(r'The complex number of length $1$ at angle $\theta$. Defined in tab 5.', home('This sheet gives it a short name') == 5, 2)
T(r'In tab 2, $n$ is an exponent and $q$ a quotient.', home('a quotient, a whole number') == 2, 2)
T(r'In tab 2: a remainder, one of $0$, $1$, $2$, $3$. In tab 5: the length $|z|$ of a complex number.', home('remainder') == 2 and home('In tab 2 the letter $r$ stood for a remainder') == 5, 2)
U('start', 'tabs 3, 4 and 5', tabs_with('distance') == [3, 4, 5])
U('start', 'tab 2', home('remainder') == 2)
U('start', 'tabs 4 and 5', tabs_with('stretch') == [4, 5])
T(r'The Pythagorean theorem and its converse. (tabs 3 and 4)', tabs_with('Pythagorean theorem') == [3, 4])
T(r'multiplies all lengths by one factor and keeps angles. (tabs 4 and 5)', tabs_with('stretch') == [4, 5])
T(r'The pairs $(a, b)$ with the two operations of tab 1', home('These pairs are built from real numbers only') == 1)
T(r'The cubic formula of 1545 is quoted, not derived. (tab 1)', home('In 1545 a formula was published') == 1)
T(r'In tab 1 you found $\dfrac{1}{i} = -i$, and $-i = i^3$', 1 in tabs_with(r'\dfrac{1}{i}'))
T(r'Set $w = i$ and $w = -1$, the two numbers of tab 4', home('Multiplying by $-1$ and by $i$') == 4)
# -- the figures of the summary --
U('summary', '3 + 2i', R('mod(3+2*i)', '3.606'))
U('summary', '3 − 2i', E('conj(3+2*i)', '3-2*i'))
U('summary', 'a = 3', E('re(3+2*i)', '3'))
U('summary', 'b = 2', E('im(3+2*i)', '2'))
U('summary', '|z| = 3.606', R('mod(3+2*i)', '3.606'))
U('summary', 'w = 3 + i: 3 right, 1 up', E('re(3+i)', '3') and E('im(3+i)', '1'))
U('summary', 'z = 3 + i', E('i*(3+i)', '-1+3*i'))
U('summary', 'iz = −1 + 3i', E('i*(3+i)', '-1+3*i'))
U('summary', 'z: length 2, 25°', E('2*1.5', '3') and E('25+50', '75'))
U('summary', 'w: length 1.5, 50°', E('2*1.5', '3') and E('25+50', '75'))
U('summary', 'zw: length 3, 75°', E('2*1.5', '3') and E('25+50', '75'))
U('summary', '2 × 1.5 = 3 and 25° + 50° = 75°', E('2*T(25)*1.5*T(50)', '3*T(75)'))
U('summary', 'T(60°)', E('T(60)*T(60)', 'T(120)'))
U('summary', 'T(120°)', E('T(60)*T(60)', 'T(120)'))
U('summary', 'T(60°) × T(60°)', E('T(60)*T(60)', 'T(120)'))
U('summary', '= T(120°)', E('T(60)*T(60)', 'T(120)'))
U('summary', 'in depends on the remainder of n ÷ 4', PERIOD_I == 4)
U('summary', 'bd i2 = −bd', E('i**2', '-1'))
T(r'Multiplying by $-1$ is a half turn, and by $-i$ a quarter turn clockwise', E('-1', 'T(180)') and E('-i', 'T(-90)'))
T(r'so it equals $-4$', E('(1+i)**4', '-4'))
T(r'$(a + bi)^2$ is not $a^2 + b^2$. The product $(a + bi)(a - bi)$ is $a^2 + b^2$', near(Csub(r'(a + bi)(a - bi)', a=3, b=7), Csub(r'a^2 + b^2', a=3, b=7)) and not near(Csub(r'(a + bi)^2', a=3, b=7), Csub(r'a^2 + b^2', a=3, b=7)))
# -- tab 1 --
T(r'x &= \sqrt[3]{\frac{q}{2} + \sqrt{D}} + \sqrt[3]{\frac{q}{2} - \sqrt{D}}, \\ D &= \left(\frac{q}{2}\right)^{2} - \left(\frac{p}{3}\right)^{3}.',
  all(near(Csub(r'\sqrt[3]{\frac{q}{2} + \sqrt{D}} + \sqrt[3]{\frac{q}{2} - \sqrt{D}}'.replace('D', 'u'), q=q, u=Csub(r'\left(\frac{q}{2}\right)^{2} - \left(\frac{p}{3}\right)^{3}', p=p, q=q)), s) for p, q, s in CUBICS if cubic_D(p, q) >= 0)
  and sum(1 for p, q, s in CUBICS if cubic_D(p, q) >= 0) == 2)
T(r'In 1545 a formula was published for equations of the form $x^3 = px + q$', all(near(Csub(r'x^3', x=s), Csub(r'px + q', p=p, q=q, x=s)) for p, q, s in CUBICS))
T(r'The figure draws the curve $y = x^3 - px - q$, which crosses the horizontal axis at each real solution', all(near(Csub(r'x^3 - px - q', p=p, q=q, x=s), 0) for p, q, s in CUBICS))
T(r'Then $(11i)^2 = 121\,i^2 = -121$, so $11i$ can stand in for the square root of $-121$', E('(11*i)**2', '-121') and near(cubic_D(15, 4), -121))
T(r'$4 + 4i + i^2 = 4 + 4i - 1 = 3 + 4i$, so $p = 3$', E('re((2+i)**2)', '3'))
T(r'Work out $(1 + 2i)(3 + 4i)$. The four products are $1 \cdot 3$, $1 \cdot 4i$, $2i \cdot 3$ and $2i \cdot 4i$', E('1*3 + 1*4*i + 2*i*3 + 2*i*4*i', '(1+2*i)*(3+4*i)'))
T(r'$8i^2$ is $8 \cdot (-1)$. Add that to $3$', E('2*i*4*i', '8*(-1)') and E('re((1+2*i)*(3+4*i))', '3 + 8*(-1)'))
T(r'Add the coefficients of $i$ in $4i$ and $6i$', E('1*4*i + 2*i*3', '4*i + 6*i'))
T(r'The pair $(0, 1)$ has the square $(0 \cdot 0 - 1 \cdot 1,\ 0 \cdot 1 + 1 \cdot 0) = (-1, 0)$', E('(0+1*i)**2', '(0*0 - 1*1) + (0*1 + 1*0)*i') and E('(0+1*i)**2', '-1 + 0*i'))
T(r'Write $(3 - 2i)(1 + 4i)$ in the form $a + bi$', E('(3-2*i)*(1+4*i)', '11+10*i'))
T(r'Given $z = 3 - 2i$ and $w = 1 + 4i$', E('(3-2*i)*(1+4*i)', '11+10*i'))
T(r'Write $\dfrac{5 + 5i}{2 + i}$ in the form $a + bi$', E('(5+5*i)/(2+i)', '3+i'))
T(r'Given the top $5 + 5i$ and the bottom $2 + i$', E('(5+5*i)/(2+i)', '3+i'))
T(r'Divide each part by $5$. $\dfrac{15 + 5i}{5} = 3 + i$', E('(2+i)*(2-i)', '5') and E('(5+5*i)*(2-i)', '15+5*i'))
T(r'Add the coefficients of $i$: $3$ and $-5$', E('im(4+3*i)', '3') and E('im(1-5*i)', '-5'))
T(r'A number times its conjugate is $a^2 + b^2$: here $2^2 + 3^2 = 13$', E('(2+3*i)*(2-3*i)', '2**2+3**2'))
T(r'Expand to $1 + 2i + i^2$ and replace $i^2$ by $-1$', E('(1+i)**2', '1 + 2*i + i**2'))
T(r'The terms with $i$ are $-2i$ and $3i$', E('im((2+i)*(3-i))', '-2+3'))
T(r'Use $\dfrac{a - bi}{a^2 + b^2}$ with $a = 0$ and $b = 1$', E('0 + 1*i', 'i') and near(Csub(r'\dfrac{a - bi}{a^2 + b^2}', a=0, b=1), m('1/i')))
T(r'With a real number such as $2$ the powers $2$, $4$, $8$, $16$ grow without end', all(E('2**%d' % k, v) for k, v in ((1, '2'), (2, '4'), (3, '8'), (4, '16'))))
T(r'Its real part is $\dfrac{a}{a^2 + b^2}$ and its imaginary part is $\dfrac{-b}{a^2 + b^2}$', near(Csub(r'\dfrac{a}{a^2 + b^2}', a=3, b=7) + I * Csub(r'\dfrac{-b}{a^2 + b^2}', a=3, b=7), m('1/(3+7*i)')))
T(r'By step 3 of the proof the new bottom is the real number $c^2 + d^2$', near(Csub(r'c^2 + d^2', c=3, d=7), m('(3+7*i)*(3-7*i)')))
# -- tab 2 --
T(r'the slider jumps to any exponent up to $40$', SLIDERS['pw-n'][1] == '40')
T(r'Then find what $n = 37$, $n = 38$, $n = 39$ and $n = 40$ give, and compare with $n = 1$, $2$, $3$ and $4$', all(E('i**%d' % (36 + k), 'i**%d' % k) for k in (1, 2, 3, 4)) and SLIDERS['pw-n'][1] == '40')
T(r'$i^3 = i^2 \cdot i = (-1) \cdot i = -i$, so $k = -1$', E('im(i**3)', '-1'))
T(r'and none of them is $1$', all(not E('i**%d' % k, '1') for k in (1, 2, 3)))
T(r'The reason is the line for $n = 4$: four factors $i$ multiply to $1$, and multiplying by $1$ changes nothing', E('i**4', '1') and E('1*(3+7*i)', '3+7*i'))
T(r'Subtract $3$ from $23$ and divide by $4$', E('(23-3)/4', '5'))
T(r'$i^{23} = 1^5 \cdot i^3 = -i$, so $k = -1$', E('23', '4*5+3') and E('im(i**23)', '-1'))
T(r'$$\boxed{i^{n} = i^{r} \quad \text{where } n = 4q + r}$$', all(E('i**(4*%d+%d)' % (q, r), 'i**%d' % r) for q in range(5) for r in range(4)))
T(r'Show that four factors $i$ multiply to $1$', E('i*i*i*i', '1'))
T(r'Four factors give $1$', E('i*i*i*i', '1'))
T(r'By step 1 each block equals $1$', E('i**4', '1'))
T(r'as long as the remainder is taken between $0$ and $3$', PERIOD_I - 1 == 3)
T(r'Given the exponent $n = 75$. Wanted $i^{75}$', E('75', '4*18+3'))
T(r'because $100$ is a multiple of $4$. Here $75 = 72 + 3$ and $72 = 4 \cdot 18$', PERIOD_I == 4 and m('100 % 4 == 0'))
T(r'Given four exponents in a row, starting at $12$', E('i**12+i**13+i**14+i**15', '0'))
T(r'Their sum is $0$ wherever the run starts', all(E('+'.join('i**%d' % (s + k) for k in range(4)), '0') for s in range(8)))
T(r'$96$ is a multiple of $4$, so the remainder is $3$', E('99 - 96', '3'))
T(r'The three powers are $-1$, $1$ and $-1$, and $-1 + 1 - 1 = -1$', E('i**2', '-1') and E('i**4', '1') and E('i**6', '-1'))
T(r'Even powers of $i$ are real: they alternate between $-1$ and $1$', all(E('i**%d' % (2 * k), '(-1)**%d' % k) for k in range(1, 9)))
T(r'An even number of factors $-1$ multiplies to $1$. Is $57$ even or odd?', E('(-1)**2', '1') and E('57 % 2', '1'))
T(r'The number $1$ has a cycle of length one, $-1$ has a cycle of length two, and $i$ has a cycle of length four', E('1**1', '1') and E('(-1)**2', '1') and not E('(-1)**1', '1') and PERIOD_I == 4)
T(r'Two of them, $1$ and $-1$, sit on the number line', E('im(i**0)', '0') and E('im(i**2)', '0') and not E('im(i)', '0') and not E('im(i**3)', '0'))
# -- tab 3 --
T(r'Set $a = 0$ and $b = 1$ in the figure and check it', E('0 + 1*i', 'i'))
T(r'Find three different numbers at distance $5$ from $0$', sum(1 for a in range(-5, 6) for b in range(-5, 6) if a * a + b * b == 25) >= 3)
T(r'The real part $-4$ is the horizontal coordinate, so the point is $(-4, 3)$', E('re(-4+3*i)', '-4') and E('im(-4+3*i)', '3'))
T(r'Square $-4$ and $3$, add, and take the square root', E('sqrt((-4)**2 + 3**2)', '5'))
T(r'Here $a = 1$ and $b = 1$', E('mod(1+1*i)**2', '2'))
T(r'Write $i$ as $0 + 1i$ first', E('0 + 1*i', 'i'))
T(r'Each is at distance $1$ from $0$: one to the right, one above, one to the left and one below', all(E('mod(i**%d)' % k, '1') for k in range(4)))
T(r'Set $c = 2$ and $d = 1$ and compare the two triangles', 'Add $w = 2 + i$ to every point of the triangle' in corpus and E('2 + 1*i', '2+i'))
T(r'Add $w = 3 + 2i$ to the number $z = -3 + i$, one part at a time', E('(-3+i)+(3+2*i)', '3*i'))
T(r'$1 + 2 = 3$. The point moved $2$ units up, and the sum is $3i$', E('(-3+i)+(3+2*i)', '3*i') and E('im(3+2*i)', '2'))
T(r'Add the imaginary parts $1$ and $2$', E('im(-3+i)', '1') and E('im(3+2*i)', '2'))
T(r'The move is $3$ right and $2$ up, so the distance is', E('re(3+2*i)', '3') and E('im(3+2*i)', '2'))
T(r'The move is $3$ units right and $2$ units up. Use the Pythagorean theorem', E('re(3+2*i)', '3') and E('im(3+2*i)', '2'))
T(r'the real part rose by $c = 3$ and the imaginary part by $d = 2$', E('re(3+2*i)', '3') and E('im(3+2*i)', '2'))
T(r'For $z = 5 - 12i$, find the point, the modulus and the conjugate', E('mod(5-12*i)', '13'))
T(r'Given $z = 5 - 12i$, so $a = 5$ and $b = -12$', E('re(5-12*i)', '5') and E('im(5-12*i)', '-12'))
T(r'Point. $(5, -12)$: five units to the right of $0$ and twelve units below the real axis', E('re(5-12*i)', '5') and E('im(5-12*i)', '-12'))
T(r'How far apart are $z_1 = 1 + 2i$ and $z_2 = 4 + 6i$?', E('mod((1+2*i)-(4+6*i))', '5'))
T(r'Given $z_1 = 1 + 2i$ and $z_2 = 4 + 6i$. Wanted the distance $|z_1 - z_2|$', E('mod((1+2*i)-(4+6*i))', '5'))
T(r'$z_2 - z_1 = 3 + 4i$ has the same modulus', E('(4+6*i)-(1+2*i)', '3+4*i') and E('mod(3+4*i)', 'mod(-3-4*i)'))
T(r'The difference is $3 + 4i$, and $|3 + 4i| = 5$', E('(2+5*i)-(-1+i)', '3+4*i'))
T(r'Each shift adds $3$ to the real part', E('re(3+2*i)', '3'))
T(r'and that leaves the point $0$ where it is, since $i \cdot 0 = 0$', E('i*0', '0'))
T(r'Multiplying every point by $2$ moves each point twice as far from $0$', E('mod(2*(3+7*i))', '2*mod(3+7*i)'))
# -- tab 4 --
T(r'Multiply it by $i$ by hand, and then measure the triangle with corners $0$, $3 + i$ and $i(3 + i)$', E('i*(3+i)', '-1+3*i'))
T(r'Add the squares of the two parts, $3$ and $1$', E('mod(3+i)**2', '3**2+1**2'))
T(r'Add the squares of $-1$ and $3$', E('mod(i*(3+i))**2', '(-1)**2+3**2'))
T(r'The difference is $-4 + 2i$, and $(-4)^2 + 2^2 = 20$', E('i*(3+i)-(3+i)', '-4+2*i'))
T(r'The three squared side lengths of the triangle are $10$, $10$ and $20$, and $10 + 10 = 20$', E('mod(3+i)**2', '10') and E('mod(i*(3+i))**2', '10') and E('mod(i*(3+i)-(3+i))**2', '20'))
T(r'Since $i \cdot i = -1$, multiplying a point by $i$ and then by $i$ again is the same as multiplying it by $-1$', E('i*(i*(3+7*i))', '(-1)*(3+7*i)'))
T(r'Multiplying by $i^n$ is $n$ quarter turns, a turn through $90n$ degrees', all(E('i**%d' % n, 'T(90*%d)' % n) for n in range(9)))
T(r'Turns that differ by a full $360^\circ$ end in the same place', E('T(50+360)', 'T(50)'))
T(r'Turn the point $4 + i$ about $0$ through $90^\circ$ counterclockwise, and then through $90^\circ$ clockwise', E('i*(4+i)', '-1+4*i') and E('(-i)*(4+i)', '1-4*i'))
T(r'Given $z = 4 + i$. Wanted the two turned points', E('i*(4+i)', '-1+4*i') and E('(-i)*(4+i)', '1-4*i'))
T(r'The two answers are opposite points, $-1 + 4i$ and $1 - 4i$. They should be, since they are a half turn apart', E('-(-1+4*i)', '1-4*i') and E('i*(4+i)', '-1+4*i') and E('(-i)*(4+i)', '1-4*i'))
T(r'at $z = 3 + 2i$. Find the other two corners', E('i*(3+2*i)', '-2+3*i'))
T(r'Given the corners $0$ and $z = 3 + 2i$ of a square', E('i*(3+2*i)', '-2+3*i'))
T(r'In order, the corners are $0$, $3 + 2i$, $1 + 5i$ and $-2 + 3i$', E('(3+2*i)+i*(3+2*i)', '1+5*i') and E('i*(3+2*i)', '-2+3*i'))
T(r'halfway in direction between $1$ and $i$', E('arg(1+i)', '(arg(1)+arg(i))/2'))
T(r'The length was multiplied by $\sqrt{2}$, since $\sqrt{2} \cdot \sqrt{2} = 2$. The angle grew by $45^\circ$, from $45^\circ$ to $90^\circ$', E('mod(1+i)**2', '2') and E('arg(1+i)', '45') and E('arg((1+i)**2)', '90') and E('mod((1+i)**2)', '2'))
T(r'the line from $0$ to it makes an angle of $45^\circ$ with the positive real axis', E('arg(1+i)', '45'))
T(r'has length $2$ and sits at $90^\circ$', E('arg(2*i)', '90'))
# -- tab 5 --
T(r'Which number is at distance $2$ from $0$, at the angle $90^\circ$?', E('2*T(90)', '2*i'))
T(r'Set $r = 2$ and $\theta = 90^\circ$ and read the point', E('2*T(90)', '2*i'))
T(r'$2\sin 60^\circ = \sqrt{3} \approx 1.732$. The number is about $1 + 1.732i$', R('re(2*T(60))', '1') and R('im(2*T(60))', '1.732'))
T(r'Set $c = 1$ and $d = 1$ and compare the two shapes', 'Multiply every point of the shape by $w = 1 + i$' in corpus and E('1 + 1*i', '1+i'))
T(r'Find a number $w$ that shrinks the shape and turns it through $135^\circ$', m('mod(-0.5+0.5*i) < 1') and E('arg(-0.5+0.5*i)', '135'))
T(r'Test it on the marked corner $z = 3 + i$ with $w = 1 + i$', E('(3+i)*(1+i)', '2+4*i'))
T(r'Here $|z|^2 = 3^2 + 1^2 = 10$ and $|w|^2 = 1^2 + 1^2 = 2$', E('mod(3+i)**2', '10') and E('mod(1+i)**2', '2'))
T(r'Expand. The two middle terms, $-2abcd$ and $+2abcd$, cancel', E('(2*5-3*7)**2', '2**2*5**2 - 2*2*3*5*7 + 3**2*7**2') and E('(2*7+3*5)**2', '2**2*7**2 + 2*2*3*5*7 + 3**2*5**2'))
T(r'and the turn number of the angle $0^\circ$ is $1$', E('T(0)', '1'))
T(r'A turn number is a complex number of length $1$', all(E('mod(T(%d))' % d, '1') for d in (0, 37, 90, 200, 315)))
T(r'A turn number has length $1$', all(E('mod(T(%d))' % d, '1') for d in (0, 37, 90, 200, 315)))
T(r'Use Theorem 6 with $r = 1$ and $s = 1$', E('mod(T(37))*mod(T(200))', '1'))
T(r'Given $z$ has length $2$ and angle $30^\circ$. $w$ has length $3$ and angle $60^\circ$', E('2*T(30)*3*T(60)', '6*i'))
T(r'Here $z = \sqrt{3} + i$ and $w = \dfrac{3}{2} + \dfrac{3\sqrt{3}}{2}\,i$', E('2*T(30)', 'sqrt(3)+i') and E('3*T(60)', '3/2 + 3*sqrt(3)/2*i'))
T(r'The real part of the product is $\sqrt{3} \cdot \dfrac{3}{2} - 1 \cdot \dfrac{3\sqrt{3}}{2} = 0$. The imaginary part is $\sqrt{3} \cdot \dfrac{3\sqrt{3}}{2} + 1 \cdot \dfrac{3}{2} = 6$', E('2*T(30)*3*T(60)', '6*i'))
T(r'Compute $(1 + i)^4$.', E('(1+i)**4', '-4'))
T(r'Given $z = 1 + i$, with length $\sqrt{2}$ and angle $45^\circ$. Wanted $z^4$', E('(1+i)**4', '-4'))
T(r'Four factors of length $\sqrt{2}$ give the length $(\sqrt{2})^4 = 4$', E('mod(1+i)**4', '4'))
T(r'Find the two lengths, $5$ and $13$, and use Theorem 5', E('mod(3+4*i)', '5') and E('mod(5+12*i)', '13'))
T(r'Take $(-2)(-3)$. The lengths multiply: $2 \cdot 3 = 6$', E('mod(-2)', '2') and E('mod(-3)', '3') and E('(-2)*(-3)', '6'))
T(r'So the product has length $6$ and points along the positive real axis: it is $6$', E('(-2)*(-3)', '6') and E('arg(-2)+arg(-3)', '360'))
T(r'The number $T(225^\circ)$ is a second one, since $225^\circ + 225^\circ = 450^\circ$ is the same direction as $90^\circ$', E('T(225)**2', 'i') and E('450 % 360', '90'))
T(r'They are points that travel around a circle of radius $1$', all(E('mod(T(%d))' % d, '1') for d in (0, 37, 90, 200, 315)))
# -- references to theorems, proof steps and tabs: the place that is named must hold what the sentence says it holds --
# thm(n): the text of Theorem n's card. thm_tab(n): its tab. pstep(n, k): step k of the proof of Theorem n.
# proof(n): the whole proof. sheet1(n): Theorem n of Sheet 1 as the hover link shows it. unit(label): one piece of text.
T(r'Turning and stretching about $0$ are what multiplying does (Theorems 4 and 6)', 'quarter turn' in thm(4) and 'stretches the plane' in thm(6))
T(r'That is Theorem 6: $r\,T(\theta) \cdot s\,T(\varphi) = rs\,T(\theta + \varphi)$', r'r\,T(\theta) \cdot s\,T(\varphi) = rs\,T(\theta + \varphi)' in thm(6))
T(r'By Theorem 6 the lengths multiply, $3 \cdot 2 = 6$, and the angles add', 'the lengths multiply and the angles add' in thm(6))
T(r'$|zw| = |z|\,|w|$. (Theorem 5.)', r'|zw| = |z|\,|w|' in thm(5))
T(r'Then $zw$ has length $rs$ and angle $\theta + \varphi$. (Theorem 6.)', r'has the length $rs$ and the angle $\theta + \varphi$' in thm(6))
T(r'Prove Theorem 5, and use it to find the length of a product without multiplying', 'the length of the product is the product of the lengths' in thm(5))
T(r'State Theorem 6, explain its proof with the arrows $z$ and $iz$', 'the lengths multiply and the angles add' in thm(6) and 'the arrow from $0$ to $iz$' in proof(6))
U('fc#37.front', 'Theorem 5', r'|zw| = |z|\,|w|' in thm(5) and r'$|zw| = |z|\,|w|$' in unit('fc#37.back'))
T(r'Theorem 7: the product of two turn numbers', 'The product of two turn numbers' in thm(7), 2)
T(r'Tabs 1 to 5 each follow the same path', [k for k in range(1, 9) if 'tab%d.html' % k in src] == [1, 2, 3, 4, 5])
T(r'Read this after tabs 1 to 5.', [k for k in range(1, 9) if 'tab%d.html' % k in src] == [1, 2, 3, 4, 5])
T(r'The check is routine and is left out. (tab 1)', home('These pairs are built from real numbers only') == 1)
T(r'Tab 3 draws these pairs as the points of a plane', home('Draw the number line of the real numbers horizontally') == 3)
T(r'Why the pattern has length four is a question about geometry, and tab 4 answers it', home('The cycle of four, explained') == 4)
T(r'Tabs 3 and 4 explain why they are drawn in these four positions', home('The four powers of $i$ have a place now') == 3 and home('The cycle of four, explained') == 4)
T(r'By step 3, $i^m$ and $i^n$ are each one of the four values, picked by the remainder. By step 4, different remainders pick different values', pstep(2, 3).startswith('Split the factors') and pstep(2, 4).startswith('The four values'))
T(r'The other two do not: tab 1 showed that $i$ is neither positive nor negative', home('Is $i$ positive or negative?') == 1)
T(r'That is the ring of tab 2.', home('are placed around a ring') == 2)
T(r'By Theorem 1, $z + w = (a + c) + (b + d)i$. So the point $(a, b)$ goes to', r'z + w &= (a + c) + (b + d)i' in thm(1))
T(r'Step 3 of the proof of Theorem 1 showed $(a + bi)(a - bi) = a^2 + b^2$', '(a + bi)(a - bi)' in pstep(1, 3) and 'a^2 + b^2' in pstep(1, 3))
T(r'Tab 3 showed that adding a number shifts the plane', thm_tab(3) == 3 and 'adding is a shift' in thm(3))
T(r'That is the statement of Theorem 2.', 'depends only on the remainder of $n$ on division by $4$' in thm(2))
T(r'Shift $z$ by $iz$ (Theorem 3)', 'adding is a shift' in thm(3))
T(r'Tab 4 answered for $-1$ and for $i$: a half turn and a quarter turn', home('Multiplying by $-1$.') == 4 and thm_tab(4) == 4)
T(r'The pale shape is the shape of tab 4, with its marked corner at $3 + i$', home('One of its corners, $3 + i$, is marked') == 4)
T(r'The guess from tab 4: multiplying by $w$ multiplies every length by the length of $w$', home(r'The length was multiplied by $\sqrt{2}$') == 4)
T(r'Take square roots. Steps 1 to 3 give $|zw|^2 = (|z|\,|w|)^2$', pstep(5, 1).startswith('The square of the left side') and pstep(5, 3).startswith('Factor') and pstep(5, 4).startswith('Take square roots'))
T(r'Steps 2 and 3 prove an identity about real numbers:', pstep(5, 2).startswith('Expand') and pstep(5, 3).startswith('Factor'))
T(r'By Theorem 4 that point is $iz$', 'the product $iz$ is the point $z$ after a quarter turn' in thm(4))
T(r'The motion $M$ carries this path along, as in the proof of Theorem 4. By step 1, a unit step toward $1$ becomes the arrow from $0$ to $z$', 'walk $a$ units in the direction of $1$' in proof(4) and 'sends $i$ to the point $z$ after a quarter turn' in pstep(6, 1))
T(r'By Theorem 6 its length times $s$ must be $r$', 'the lengths multiply and the angles add' in thm(6))
T(r'Use Theorem 6 with both lengths equal to $1$', r'rs\,T(\theta + \varphi)' in thm(6))
T(r'with the product rule of Theorem 1', r'zw &= (ac - bd) + (ad + bc)i' in thm(1))
T(r'Theorems 6 and 7 hold in degrees and in radians', [n for n in range(1, 8) if 'angle' in thm(n)] == [6, 7])
T(r'By Theorem 5 the length is $|3 + 4i| \cdot |5 + 12i| = 5 \cdot 13 = 65$', r'|zw| = |z|\,|w|' in thm(5))
T(r'Tab 1 shows the problem that reopened it', home('In 1545 a formula was published') == 1)
T(r'Tab 3 finds the place where they do fit', home('Draw the number line of the real numbers horizontally') == 3)
T(r'So the reciprocal in Theorem 1 can be written', r'\frac{1}{z} &= \frac{a - bi}{a^2 + b^2}' in thm(1))
T(r'Tab 2 found that multiplying by $i$ four times brings every number back to where it started', thm_tab(2) == 2 and 'repeat with period four' in thm(2))
T(r'Theorem 2 found that the powers of $i$ repeat with period four, by algebra. Theorem 4 gives the reason in a picture', 'repeat with period four' in thm(2) and 'quarter turn' in thm(4))
T(r'meet at a right angle, by Theorem 4', 'quarter turn' in thm(4) and r'|iz| = |z|' in thm(4))
T(r'The square of the left side. By Theorem 1, $zw = (ac - bd) + (ad + bc)i$', r'zw &= (ac - bd) + (ad + bc)i' in thm(1))
T(r'By Sheet 1, Theorem 1, a step of $d$ in the exponent multiplies an exponential amount by the fixed factor $b^d$', r'N(t + d) = b^{d} \cdot N(t)' in sheet1(1))
# -- formulas with letters that stand in a sentence without an "=": each is worked out with numbers put in for its letters --
T(r'Multiply the four pairs of terms: $ac + ad\,i + bc\,i + bd\,i^2$', near(Csub(r'ac + ad\,i + bc\,i + bd\,i^2', a=2, b=3, c=5, d=7), m('(2+3*i)*(5+7*i)')))
T(r'the modulus of the difference is $\sqrt{(a_1 - a_2)^2 + (b_1 - b_2)^2}$, which is the distance formula', near(Csub(r'\sqrt{(a_1 - a_2)^2 + (b_1 - b_2)^2}', a_1=1, a_2=4, b_1=2, b_2=6), m('mod((1+2*i)-(4+6*i))')))
T(r'The difference of the two distances from $0$ is $|z_1| - |z_2|$, a different number', near(Csub(r'|z_1| - |z_2|', z_1=m('1+2*i'), z_2=m('4+6*i')), m('sqrt(5)-sqrt(52)')))
T(r'So $zw$ has length $rs$ and angle $\theta + \varphi$', E('mod(2*T(40)*3*T(110))', '2*3') and E('arg(2*T(40)*3*T(110))', '40+110'), 2)
T(r'and its polar form is $rs\,T(\theta + \varphi)$', E('2*T(40)*3*T(110)', '2*3*T(40+110)'))
T(r'The product $zw$ has the length $rs$ and the angle $\theta + \varphi$: the lengths multiply and the angles add', E('mod(2*T(40)*3*T(110))', '2*3') and E('arg(2*T(40)*3*T(110))', '40+110'))
T(r'Multiply the top and the bottom of $\dfrac{1}{a + bi}$ by the conjugate $a - bi$', near(mp.conj(Csub('a + bi', a=3, b=7)), Csub('a - bi', a=3, b=7)))
T(r'$z + iz$ and $iz$. For $z = 3 + 2i$: $1 + 5i$ and $-2 + 3i$', near(Csub('z + iz', z=m('3+2*i')), m('1+5*i')) and near(Csub('iz', z=m('3+2*i')), m('-2+3*i')))
T(r'The distance from $(0, 0)$ to $(a, b)$ is $\sqrt{a^2 + b^2}$, by the Pythagorean theorem. A triangle whose sides satisfy $p^2 + q^2 = h^2$ has a right angle opposite the side $h$', near(Csub(r'\sqrt{a^2 + b^2}', a=3, b=4), 5) and near(Csub('p^2 + q^2', p=3, q=4), Csub('h^2', h=5)))
T(r'The distance from $0$ to the point $(a, b)$ is $\sqrt{a^2 + b^2}$, by the Pythagorean theorem', near(Csub(r'\sqrt{a^2 + b^2}', a=3, b=4), 5))
T(r'The distance from $0$ to $z$ in the plane, $\sqrt{a^2 + b^2}$', near(Csub(r'\sqrt{a^2 + b^2}', a=3, b=-4), abs(Csub('a + bi', a=3, b=-4))), 2)
T(r'A triangle whose side lengths satisfy $x^2 + y^2 = h^2$ has a right angle opposite the side $h$', near(Csub('x^2 + y^2', x=3, y=4), Csub('h^2', h=5)))
T(r'A real number $a$ is the complex number $a + 0i$', near(Csub('a + 0i', a=3.5), 3.5))
T(r'Let $z \ne 0$, so that $a^2 + b^2 > 0$', all(Csub('a^2 + b^2', a=x, b=y) > 0 for x, y in ((1, 0), (0, -2), (-3, 4))))
T(r'Find the sum $i^{12} + i^{13} + i^{14} + i^{15}$.', E('i**12+i**13+i**14+i**15', '0'))
T(r'So the point $(a, b)$ goes to the point $(a + c,\ b + d)$', near(Csub('a + c', a=2, c=5) + I * Csub('b + d', b=3, d=7), m('(2+3*i)+(5+7*i)')))
T(r'By step 2 the distance from $z$ to $z + w$ is $|(z + w) - z| = |w|$', near(abs(Csub('z + w', z=m('3+7*i'), w=m('2-5*i')) - m('3+7*i')), abs(m('2-5*i'))))
T(r'Four shifts by $3 + 2i$ add up to $12 + 8i$', E('4*(3+2*i)', '12+8*i'))
T(r'Start at $0$ and add $w = 3 + 2i$ four times', E('4*(3+2*i)', '12+8*i'))
T(r'Distribute: $i \cdot 3 + i \cdot i$, and use $i^2 = -1$', E('i*3 + i*i', 'i*(3+i)'))
T(r'The point $1 + i$ has length $\sqrt{2} \approx 1.414$, and the line from $0$ to it makes an angle of $45^\circ$', E('arg(1+i)', '45') and R('mod(1+i)', '1.414'))
T(r'So multiplying by $1 + i$ seems to do two things at once', E('(1+i)*(1+i)', '2*i'))
T(r'It ends at $cz + d(iz)$', near(Csub('cz + d(iz)', c=2, d=3, z=m('2+i')), m('(2+3*i)*(2+i)')), 2)
T(r'By Theorem 7 the same product is $\cos(\theta + \varphi) + i\sin(\theta + \varphi)$', near(Csub(r'\cos(\theta + \varphi) + i\sin(\theta + \varphi)', theta=40, varphi=110), m('T(40)*T(110)')))
T(r'which is the result for real numbers, $(3 + 1)(3 - 1)$, and not for $i$', E('(3+1)*(3-1)', '9-1') and not E('(3+i)*(3-i)', '9-1'))
# -- the numbers that the figures are built on (app.js) --
T(r'One of its corners, $3 + i$, is marked', near(FIG('MARK'), m('3+i')))
T(r'The marked corner starts at $3 + i$', near(FIG('MARK'), m('3+i')))
U('tab4', 'Multiply $3 + i$ by', near(FIG('MARK'), m('3+i')))
T(r'The number $z = 2 + i$ is fixed', near(FIG('ST_Z'), m('2+i')))
'''

# ───────────────────────── 5b. facts stated in words ─────────────────────────
# Many numbers on this sheet are stated in a sentence and not in an equation: "$2i$ has length $2$", "the conjugate of
# $2 + 11i$ is $2 - 11i$", "$-7i$ is the point $(0, -7)$", "$96$ is a multiple of $4$". Each pattern below reads such a
# sentence and recomputes it. A sentence with a letter left in it is not read here (the identities do that).
def tex_sides(tex):
    try: stmts = split_statements(tokenize(tex))
    except SyntaxError: return None
    return stmts[0][0] if len(stmts) == 1 else None
def tex_value(tex, which=-1):
    """The value of a formula that is a number or a chain of numbers: its last side (which=0: its first). None with a letter."""
    sides = tex_sides(tex)
    if not sides: return None
    try: sv = side_value(sides[which])
    except SyntaxError: return None
    return None if sv is None or sv[0] == 'pct' else sv[1]
def tex_lit(tex):
    """(value, decimals) when the formula is one printed number, with or without a degree sign."""
    sides = tex_sides(tex)
    if not sides or len(sides) != 1: return None
    try: sv = side_value(sides[0])
    except SyntaxError: return None
    return (sv[1], sv[2]) if sv is not None and sv[0] == 'lit' else None
def pair_values(inner):
    """The two coordinates of a point "(x, y)", each a value or None."""
    parts = inner.replace('\\ ', ' ').split(',')
    return [tex_value(p) for p in parts] if len(parts) == 2 else None
def near(a, b):
    return abs(mp.mpmathify(a) - mp.mpmathify(b)) <= mpf(10) ** -25 * max(1, abs(b))
def same_angle(a, b):
    d = (mp.mpmathify(a) - mp.mpmathify(b)) % 360
    return min(d, 360 - d) < mpf(10) ** -20
def angle_fits(x, tex, about=False):
    """Is the printed angle the angle of x? A decimal is read as a rounding."""
    lit = tex_lit(tex)
    if lit and (lit[1] > 0 or about): return rounds_to(arg_deg(x), lit[0] % 360, lit[1])
    v = tex_value(tex, 0)
    return None if v is None or not is_real(v) else same_angle(arg_deg(x), v)
def length_fits(x, tex):
    lit = tex_lit(tex)
    if lit and lit[1] > 0: return rounds_to(abs(x), lit[0], lit[1])
    v = tex_value(tex, 0)
    return None if v is None else near(abs(x), v)

PERIOD_I = next(k for k in range(1, 50) if exact(I ** k, 1))            # 4: the number of values the powers of i take
PART_PHRASE = re.compile(r'(?:[Tt]he|[Ii]ts) (real|imaginary) part is \$([^$]+)\$')
LIST4 = re.compile(r'\$([^$]+)\$, \$([^$]+)\$, \$([^$]+)\$(?:,? (?:and|or) |, )\$([^$]+)\$')
LISTS = re.compile(r'((?:\$[^$]+\$, )*\$[^$]+\$ and \$[^$]+\$) (?:are|is) (?:the points? )?((?:\$[^$]+\$, )*\$[^$]+\$ and \$[^$]+\$)')
CUBIC = re.compile(r'x\^\{?(\d+)\}? = (\d+)x ([+-]) (\d+)')
def cubic_D(p, q):
    return (mpf(q) / 2) ** 2 - (mpf(p) / 3) ** 3

def check_facts(units, src, F):
    n = 0
    cyc = [I ** k for k in range(PERIOD_I)]
    for lab, u in units:
        if WRONG_OPTION.match(lab): continue
        def bad(what, lab=lab): F('%s: %s' % (lab, what))
        j = CUT_JOIN.sub(' ', u)
        # "replace $i^2$ by $-1$"
        for mm in re.finditer(r'(?<!such as )\b(?:[Rr]eplace|[Rr]eplacing) \$([^$]+)\$ by \$([^$]+)\$', j):
            a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
            if a is None or b is None: continue
            n += 1
            if not near(a, b): bad('"%s": the two are not equal' % mm.group(0))
        # "the conjugate of $2 + 11i$ is $2 - 11i$"
        for mm in re.finditer(r'conjugate of \$([^$]+)\$ is \$([^$]+)\$', j):
            a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
            if a is None or b is None: continue
            n += 1
            if not near(mp.conj(a), b): bad('"%s": that is not the conjugate' % mm.group(0))
        # "$2 + i$ is a cube root of $2 + 11i$"
        for mm in re.finditer(r'\$([^$]+)\$ is a cube root of \$([^$]+)\$', j):
            a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
            if a is None or b is None: continue
            n += 1
            if not near(a ** 3, b): bad('"%s": the cube is %s' % (mm.group(0), show(a ** 3)))
        # "$2i$ has length $2$ and angle $90^\circ$", "$z = 1 + i$, with length $\sqrt{2}$ and angle $45^\circ$"
        for mm in re.finditer(r'\$([^$]+)\$,? (?:has|with) length \$([^$]+)\$(?: and angle \$([^$]+)\$)?', j):
            x = tex_value(mm.group(1))
            if x is None: continue
            ok = length_fits(x, mm.group(2))
            if ok is not None:
                n += 1
                if not ok: bad('"%s": the length is %s' % (mm.group(0)[:70], mp.nstr(abs(x), 8)))
            if mm.group(3) and abs(x) > 0:
                ok = angle_fits(x, mm.group(3))
                if ok is not None:
                    n += 1
                    if not ok: bad('"%s": the angle is %s degrees' % (mm.group(0)[:70], mp.nstr(arg_deg(x), 8)))
        # "$2i$ has $r = 2$ and $\theta = 90^\circ$"
        for mm in re.finditer(r'\$([^$]+)\$ has \$r = ([^$]+)\$ and \$\\theta = ([^$]+)\$', j):
            x = tex_value(mm.group(1))
            if x is None: continue
            n += 2
            if not length_fits(x, mm.group(2)) or not angle_fits(x, mm.group(3)): bad('"%s": the length is %s and the angle %s degrees' % (mm.group(0), mp.nstr(abs(x), 8), mp.nstr(arg_deg(x), 8)))
        # "the angle of $w = 1 + i$ is $45^\circ$", "$i$ has the angle $90^\circ$"
        for mm in re.finditer(r'angle of \$([^$]+)\$ is (about )?\$([^$]+)\$|\$([^$]+)\$ has the angle \$([^$]+)\$', j):
            x = tex_value(mm.group(1) or mm.group(4))
            if x is None or abs(x) == 0: continue
            ok = angle_fits(x, mm.group(3) or mm.group(5), about=bool(mm.group(2)))
            if ok is None: continue
            n += 1
            if not ok: bad('"%s": the angle is %s degrees' % (mm.group(0), mp.nstr(arg_deg(x), 8)))
        # "$-7i$ is the point $(0, -7)$", "$\bar{z} = 5 + 12i$, the point $(5, 12)$", "The number $1 + i$. It sits at the point $(1, 1)$"
        for mm in re.finditer(r'\$([^$]+)\$(?: is|,|\. It sits at) the point \$\(([^$]+)\)\$', j):
            x, pr = tex_value(mm.group(1)), pair_values(mm.group(2))
            if x is None or not pr: continue
            for got, want, name in ((mp.re(x), pr[0], 'first'), (mp.im(x), pr[1], 'second')):
                if want is None: continue
                n += 1
                if not near(got, want): bad('"%s": the %s coordinate is %s' % (mm.group(0), name, show(got)))
        # "The real part is $3$" right after the number it speaks of; "the imaginary part of $3 + 2i$ is the real number $2$"
        objects = [mm.span(2) for mm in PART_PHRASE.finditer(j)]
        for mm in PART_PHRASE.finditer(j):
            want = tex_value(mm.group(2))
            if want is None: continue
            subj = None
            for f in FORMULA.finditer(j[:mm.start()]):
                if (f.start() + 1, f.end() - 1) in objects or re.search(r'part (?:of [^$.]*)?is $', j[:f.start()]): continue      # itself a part, not the number spoken of
                subj = f
            if subj is None: continue
            gap = PART_PHRASE.sub(' ', j[subj.end():mm.start()])
            if not re.fullmatch(r'[.,:]?\s*(?:so |and )?\s*(?:and )?\s*', gap): continue
            x = tex_value(subj.group(1) or subj.group(2))
            if x is None: continue
            n += 1
            got = mp.re(x) if mm.group(1) == 'real' else mp.im(x)
            if not near(got, want): bad('"%s" after $%s$: that part is %s' % (mm.group(0), (subj.group(1) or subj.group(2))[:50], show(got)))
        for mm in re.finditer(r'(real|imaginary) part of \$([^$]+)\$ is (?:the real number )?\$([^$]+)\$', j):
            x, want = tex_value(mm.group(2)), tex_value(mm.group(3))
            if x is None or want is None: continue
            n += 1
            got = mp.re(x) if mm.group(1) == 'real' else mp.im(x)
            if not near(got, want): bad('"%s": that part is %s' % (mm.group(0), show(got)))
        # division with a remainder: "$75 = 4 \cdot 18 + 3$, so the remainder is $r = 3$"
        for tex in formulas(u):
            mm = re.fullmatch(r'\s*(-?\d+) = (\d+) \\cdot \(?(-?\d+)\)? \+ (\d+)\s*', tex)
            if mm and int(mm.group(2)) == PERIOD_I:
                n += 1
                if not 0 <= int(mm.group(4)) < PERIOD_I: bad('$%s$: %s is not a remainder on division by %d' % (tex, mm.group(4), PERIOD_I))
        for mm in re.finditer(r'\$-?\d+ = \d+ \\cdot \(?-?\d+\)? \+ (\d+)\$(?:, so the remainder is| has the remainder|, so) \$(?:r = )?(\d+)\$', j):
            n += 1
            if mm.group(1) != mm.group(2): bad('"%s": the remainder in the division is %s' % (mm.group(0), mm.group(1)))
        for mm in re.finditer(r'\$(\d+)\$ is a multiple of \$(\d+)\$', j):
            n += 1
            if int(mm.group(1)) % int(mm.group(2)): bad('"%s": it is not' % mm.group(0))
        # the divisor that goes with the powers of i is the number of values they take
        for mm in re.finditer(r"(?:on division by|is divided by|[Dd]ivide the exponent by|Divide by|modulo|division of \$n\$ by|Remainder of \$n\$ by|remainders by) \$(\d+)\$", j):
            n += 1
            allowed = {PERIOD_I} | ({2} if '(-1)^' in u else set()) | ({360} if mm.group(0).startswith('remainders by') else set())
            if int(mm.group(1)) not in allowed: bad('"%s": the powers of i repeat after %d steps' % (mm.group(0), PERIOD_I))
        # the cubic equations of tab 1
        for mm in CUBIC.finditer(u):
            n += 1
            if mm.group(1) != '3' or mm.group(3) != '+' or (int(mm.group(2)), int(mm.group(4))) not in [(p, q) for p, q, _ in CUBICS]: bad('the equation $%s$ is not one of the equations of tab 1' % mm.group(0))
        for mm in re.finditer(r'\$(?:x = )?(-?\d+)\$ is a (?:real )?solution of \$x\^3 = (\d+)x \+ (\d+)\$', j):
            s, p, q = (int(mm.group(k)) for k in (1, 2, 3)); n += 1
            if s ** 3 != p * s + q: bad('"%s": it is not a solution' % mm.group(0))
        for mm in re.finditer(r'\$x\^3 = (\d+)x \+ (\d+)\$[^.$]*? asks for the square root of \$(-?\d+)\$(?:, although \$x = (-?\d+)\$ is a real solution)?', j):
            p, q = int(mm.group(1)), int(mm.group(2)); n += 1
            if not near(cubic_D(p, q), int(mm.group(3))): bad('"%s": the number under the square root is %s' % (mm.group(0)[:80], mp.nstr(cubic_D(p, q), 10)))
            if mm.group(4):
                n += 1; s = int(mm.group(4))
                if s ** 3 != p * s + q: bad('"%s": $x = %d$ is not a solution' % (mm.group(0)[:60], s))
        for mm in re.finditer(r'\$x\^3 = (\d+)x \+ (\d+)\$ asks for a cube root of \$([^$]+)\$ and a cube root of \$([^$]+)\$', j):
            p, q = int(mm.group(1)), int(mm.group(2)); n += 1
            root = mp.sqrt(mp.mpc(cubic_D(p, q)))
            a, b = tex_value(mm.group(3)), tex_value(mm.group(4))
            if a is None or b is None or not near(a, mpf(q) / 2 + root) or not near(b, mpf(q) / 2 - root): bad('"%s": the formula asks for cube roots of %s and %s' % (mm.group(0)[:60], show(mpf(q) / 2 + root), show(mpf(q) / 2 - root)))
        # turns, stretches and distances are measured from the point 0
        for mm in re.finditer(r'\b(about|from|toward|at) \$(-?\d+)\$', j):
            before = j[max(0, mm.start() - 40):mm.start()]
            word, num = mm.group(1), int(mm.group(2))
            if word == 'about' and (before.rstrip().endswith('$') or re.search(r'\b(?:is|are)\s*$', before)): continue      # a rounding: "$\sqrt{2}$, about $1$"
            if word == 'from' and re.search(r'[Ss]ubtract', before): continue
            if word == 'at' and not re.search(r'(?:angle|corner)\s*$', before): continue
            want = 1 if word == 'toward' and re.search(r'steps?\s*$', before) else 0
            n += 1
            if num != want: bad('"%s%s": turns, stretches and distances on this sheet are taken from $0$%s' % (before[-25:], mm.group(0), ' (a unit step is toward $1$ or $i$)' if want else ''))
        # "a number whose square is $-1$"
        for mm in re.finditer(r'(?:whose square is|has the square|have the square) \$([^$]+)\$', j):
            v = tex_value(mm.group(1))
            if v is None: continue
            n += 1
            if not near(v, I ** 2): bad('"%s": the square of $i$ is $-1$' % mm.group(0))
        # the four values in order, and the four remainders
        for mm in LIST4.finditer(j):
            vals = [tex_value(g) for g in mm.groups()]
            if any(v is None for v in vals): continue
            for name, want in (('the powers of $i$ in order', cyc), ('the remainders', [mpf(k) for k in range(PERIOD_I)])):
                hits = sum(1 for v, w in zip(vals, want) if near(v, w))
                if hits >= 3:
                    n += 1
                    if hits != 4: bad('"%s": close to %s, with one of them changed' % (mm.group(0), name))
        # "the powers $i^1$, $i^2$ and $i^3$ are $i$, $-1$ and $-i$"; "the numbers ... are the points ..."
        for mm in LISTS.finditer(j):
            a, b = re.findall(r'\$([^$]+)\$', mm.group(1)), re.findall(r'\$([^$]+)\$', mm.group(2))
            if len(a) != len(b): continue
            for x, y in zip(a, b):
                vx = tex_value(x)
                if vx is None: break
                if y.strip().startswith('(') and y.strip().endswith(')') and ',' in y:
                    pr = pair_values(y.strip()[1:-1])
                    if not pr or pr[0] is None or pr[1] is None: break
                    n += 1
                    if not near(vx, mp.mpc(pr[0], pr[1])): bad('"%s": $%s$ is not the point $%s$' % (mm.group(0)[:60], x, y))
                else:
                    vy = tex_value(y)
                    if vy is None: break
                    n += 1
                    if not near(vx, vy): bad('"%s": $%s$ is not $%s$' % (mm.group(0)[:60], x, y))
    # a flashcard whose front is one formula: the back opens with its value
    by_lab = dict(units)
    for lab, u in units:
        fm = re.fullmatch(r'\$([^$]+)\$', u) if lab.startswith('fc#') and lab.endswith('.front') else None
        bm = re.match(r'\$([^$]+)\$', by_lab.get(lab[:-5] + 'back', '')) if fm else None
        if not bm: continue
        a, b = tex_value(fm.group(1)), tex_value(bm.group(1))
        if a is None or b is None: continue
        n += 1
        if not near(a, b): F('%s: the front $%s$ is %s, and the back opens with $%s$' % (lab, fm.group(1), show(a), bm.group(1)))
    # worked examples are numbered 1, 2, ... in each tab; a step of a proof cites only steps that come before it
    for part in HTML_PARTS:
        text = src[part + '.html']
        nums = [int(x) for x in re.findall(r'Worked example (\d+):', text)]
        n += len(nums)
        if nums != list(range(1, len(nums) + 1)): F('%s: the worked examples are numbered %r' % (part, nums))
        for mm in re.finditer(r'<div class="derivation-step"><div class="step-num">(\d+)</div><div class="step-body">(.*?)</div></div>', text, flags=re.S):
            k = int(mm.group(1))
            body = OTHER_SHEET.sub(' ', re.sub(r'Step \d+ of the proof of Theorem \d+', ' ', clean(mm.group(2))))
            for c in re.finditer(r'\b[Ss]teps? (\d+)((?:(?:,| and| to) \d+)*)', body):
                cited_steps = [int(c.group(1))] + [int(x) for x in re.findall(r'\d+', c.group(2))]
                n += 1
                if any(s >= k for s in cited_steps) or cited_steps != sorted(set(cited_steps)): F('%s: step %d cites step(s) %r, which do not all come before it' % (part, k, cited_steps))
    return n

# ───────────────────────── 5c. a second reading of each question ─────────────────────────
# The keys (ASK_KEY, DRILL_KEY, QUIZ_KEY) were typed from the questions. Here the question itself is read: a prompt of a
# common form ("Enter the real part of $(3 + i)(1 + i)$", "Enter the distance between $..$ and $..$", "The point $..$ is
# turned through $90^\circ$ clockwise ...") is worked out from its own words and formulas, and the result must be the
# key's. A changed sign or a swapped word in a prompt shows up here. A prompt of another form is left to its key.
FM = r'\$([^$]+)\$'
def point_value(tex):
    """A point written as a complex number, or as "(3, 4)"."""
    t = tex.strip()
    if re.fullmatch(r'\([^()]*,[^()]*\)', t):
        pv = pair_values(t[1:-1])
        return None if pv is None or None in pv else pv[0] + I * pv[1]
    return tex_value(t)
def polar_pair(q):
    r"""z and w from "$z$ has length $2$ and angle $50^\circ$. $w$ has length $5$ and angle $70^\circ$." """
    out = {}
    for mm in re.finditer(r'\$([zw])\$ has length ' + FM + ' and angle ' + FM, q):
        r, a = tex_value(mm.group(2)), tex_value(mm.group(3))
        if r is None or a is None: return None
        out[mm.group(1)] = r * turn(a)
    return out if set(out) == {'z', 'w'} else None
def top_level_sum(tex):
    """Is the formula a sum or a difference at its top level (outside every bracket)?"""
    depth = 0; t = tex.strip()
    for k, ch in enumerate(t):
        if ch in '({[': depth += 1
        elif ch in ')}]': depth -= 1
        elif ch in '+-' and depth == 0 and k > 0 and t[:k].strip() and t[:k].rstrip()[-1] not in '=(,': return True
    return False
def read_prompt(q):
    """The answer a prompt asks for, worked out from the prompt alone: a number, True or False, or None when the prompt
    is not of a form read here."""
    part = lambda y, w: mp.re(y) if w == 'real' else mp.im(y)
    mm = re.search(r'the (real|imaginary) part of the conjugate of ' + FM, q)
    if mm:
        x = tex_value(mm.group(2)); return None if x is None else part(mp.conj(x), mm.group(1))
    mm = re.search(r'[Tt]he point ' + FM + r' is turned through \$90\^\\circ\$ (counterclockwise|clockwise) about \$0\$\.(?: Enter the (real|imaginary) part of the new point| Where does it land\?)', q)
    if mm:
        x = tex_value(mm.group(1))
        if x is None: return None
        y = x * (I if mm.group(2) == 'counterclockwise' else -I)
        return part(y, mm.group(3)) if mm.group(3) else y
    mm = re.search(r'Multiplying by ' + FM + r' turns the plane (counterclockwise|clockwise) through how many degrees', q)
    if mm:
        x = tex_value(mm.group(1))
        return None if x is None or abs(x) == 0 else arg_deg(x) if mm.group(2) == 'counterclockwise' else (360 - arg_deg(x)) % 360
    pp = polar_pair(q); mm = re.search(r'Enter the (length|angle) of \$(zw|z/w)\$', q)
    if pp and mm:
        y = pp['z'] * pp['w'] if mm.group(2) == 'zw' else pp['z'] / pp['w']
        return abs(y) if mm.group(1) == 'length' else arg_deg(y)
    mm = re.search(r'A number has length ' + FM + ' and angle ' + FM + r'\. Enter its (real|imaginary) part', q)
    if mm:
        r, a = tex_value(mm.group(1)), tex_value(mm.group(2))
        return None if r is None or a is None else part(r * turn(a), mm.group(3))
    mm = re.search(r'Enter its (real|imaginary) part, ' + FM, q)
    if mm: return tex_value(mm.group(2))
    mm = re.search(r'the (real|imaginary) part of ' + FM, q)
    if mm:
        x = tex_value(mm.group(2)); return None if x is None else part(x, mm.group(1))
    mm = re.search(r'The number ' + FM + r' is the point \$\(x, [^$]*\)\$\. Enter \$x\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else mp.re(x)
    mm = re.search(r'the (square of the )?distance (?:between ' + FM + ' and ' + FM + '|from ' + FM + ' to ' + FM + ')', q) or re.search(r'How far apart are the points( )?' + FM + ' and ' + FM, q)
    if mm:
        g = [x for x in mm.groups()[1:] if x]
        x, y = point_value(g[0]), point_value(g[1])
        if x is None or y is None: return None
        return abs(x - y) ** 2 if (mm.group(1) or '').strip() else abs(x - y)
    mm = re.search(r'the angle of (?:the number )?' + FM + ' in degrees', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or abs(x) == 0 else arg_deg(x)
    mm = re.search(r'the length of ' + FM, q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else abs(x)
    mm = re.search(r'the remainder when ' + FM + ' is divided by ' + FM, q)
    if mm:
        a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
        return None if a is None or b is None or not is_real(a) or not is_real(b) or b == 0 else mp.re(a) % mp.re(b)
    mm = re.search(FM + r'( for a real number \$k\$| is (?:again )?(?:a number )?of the form \$ki\$|, a number of the form \$ki\$)?\. Enter \$k\$', q)
    if mm and (mm.group(2) or re.search(r'=\s*ki$', mm.group(1))):
        x = tex_value(re.sub(r'\s*=\s*ki$', '', mm.group(1)), 0)
        return None if x is None or abs(mp.re(x)) > mpf(10) ** -30 else mp.im(x)
    mm = re.search(r'\$(\d+) = (\d+)q \+ (\d+)\$\. Enter the number of blocks \$q\$', q)
    if mm: return (mpf(mm.group(1)) - mpf(mm.group(3))) / mpf(mm.group(2))
    mm = re.search(r'\$i\^\{(\d+)\} = i\^\{r\}\$ with \$r\$ one of', q)
    if mm: return mpf(int(mm.group(1)) % PERIOD_I)
    mm = re.search(r'For \$z = ([^$]+)\$, enter the product \$z\\,\\bar\{z\}\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else x * mp.conj(x)
    mm = re.search(r'Enter \$\|zw\|\^2\$ for the product \$zw = ([^$]+)\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else abs(x) ** 2
    mm = re.search(r'Start at \$0\$ and add \$w = ([^$]+)\$ (two|three|four|five) times\. Enter the (real|imaginary) part of the result', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else part({'two': 2, 'three': 3, 'four': 4, 'five': 5}[mm.group(2)] * x, mm.group(3))
    mm = re.search(FM + r'\. After replacing \$i\^2\$ by \$-1\$ this is a number of the form \$p \+ (\d+)i\$\. Enter \$p\$', q)
    if mm:
        x = tex_value(mm.group(1), 0)
        return None if x is None else mp.re(x) if near(mp.im(x), mpf(mm.group(2))) else 'the prompt says the number has the form $p + %si$' % mm.group(2)
    mm = re.search(FM + r'\. Enter the part without \$i\$', q)
    if mm:
        x = tex_value(mm.group(1), 0); return None if x is None else mp.re(x)
    if re.search(r'What are the length and the angle of \$zw\$', q) and pp: return (abs(pp['z'] * pp['w']), arg_deg(pp['z'] * pp['w']))
    mm = re.search(r'\$([^$=]*x[^$=]*) = ([^$=]*k[^$=]*)\$\. Enter \$k\$', q)
    if mm:                                       # "(x + 2)(x + 3) = x^2 + kx + 6": the one k that makes the two sides equal for every x
        def side(tex, x, k):
            r = Reader(tokenize(tex), env=lambda name: {'x': mpf(x), 'k': mpf(k)}[name]); v = r.expr()
            if r.peek() is not None: raise SyntaxError(tex)
            return v
        try:
            ks = []
            for x in (2, 3, 7):
                f0, f1 = side(mm.group(1), x, 0) - side(mm.group(2), x, 0), side(mm.group(1), x, 1) - side(mm.group(2), x, 1)
                ks.append(None if f1 == f0 else -f0 / (f1 - f0))
        except Exception: return None
        return ks[0] if None not in ks and all(near(k, ks[0]) for k in ks) else 'no single number $k$ makes the two sides of the prompt equal'
    mm = re.match(r'True or false: ' + FM + r'\.$', q)
    if mm: return statement_true(mm.group(1))
    mm = re.match(r'True or false: adding ' + FM + ' to every point moves each point ' + FM + ' units? to the (right|left) and ' + FM + r' units? (up|down)\.$', q)
    if mm:
        w, a, b = tex_value(mm.group(1)), tex_value(mm.group(2)), tex_value(mm.group(4))
        if None in (w, a, b): return None
        return bool(near(mp.re(w), a if mm.group(3) == 'right' else -a) and near(mp.im(w), b if mm.group(5) == 'up' else -b))
    mm = re.search(r'(?:Enter(?: the (product|sum|modulus))?|Compute|Write|What is) ' + FM + r'(?:\.|\?| to (?:one|two|three) decimal places?\.|,| in the form \$a \+ bi\$\.| in polar form\.)', q)
    if mm:
        if mm.group(1) in ('product', 'sum') and top_level_sum(mm.group(2)) != (mm.group(1) == 'sum'): return 'the prompt calls $%s$ a %s' % (mm.group(2), mm.group(1))
        return tex_value(mm.group(2))
    return None
# The questions that are not of a form read here. Every other question must stay readable.
PROMPTS_UNREAD = {'start question box 1', 'start question box 2', 'tab1 question box 4', 'tab1 question box 5', 'tab2 question box 3', 'tab3 question box 5',
                  'tab4 question box 5', 'tab5 question box 9', 'tab5 question box 14', 'tab5 question box 15', 'drill item 16'}
def prompt_whole(q):
    """The complex number whose real or imaginary part a prompt asks for, or None."""
    mm = re.search(r'[Tt]he point ' + FM + r' is turned through \$90\^\\circ\$ (counterclockwise|clockwise) about \$0\$\. Enter the (?:real|imaginary) part of the new point', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else x * (I if mm.group(2) == 'counterclockwise' else -I)
    mm = re.search(r'the (?:real|imaginary) part of ' + FM, q)
    return tex_value(mm.group(1)) if mm else None
def check_prompts(src, data, F):
    """Each prompt that can be read is worked out from its own words; the result must be the key's."""
    n = 0
    def compare(lab, q, true):
        got = read_prompt(CUT_JOIN.sub(' ', clean(q)))
        if got is None:
            if lab not in PROMPTS_UNREAD: F('%s: the question can no longer be worked out from its own words (its form changed)' % lab)
            return 0
        if isinstance(got, str): F('%s: %s' % (lab, got)); return 1
        if isinstance(got, tuple) or isinstance(true, tuple):
            if not (isinstance(got, tuple) and isinstance(true, tuple) and len(got) == len(true) and all(near(a, b) for a, b in zip(got, true))): F('%s: worked out from the prompt, the answer does not agree with the key' % lab)
        elif isinstance(got, bool) or isinstance(true, bool):
            if got is not true: F('%s: read from the prompt, the statement is %r, and the key says %r' % (lab, got, true))
        elif not near(got, true): F('%s: worked out from the prompt, the answer is %s, and the key has %s' % (lab, show(got), show(true)))
        return 1
    def whole(lab, q, expr):
        """A key of the form re(...) or im(...): the number inside must be the number of the prompt, both parts of it."""
        inner = re.fullmatch(r'(?:re|im)\((.*)\)', expr) if isinstance(expr, str) else None
        w = prompt_whole(CUT_JOIN.sub(' ', clean(q))) if inner else None
        if w is not None and not near(w, m(inner.group(1))): F('%s: the number in the prompt is %s, and the key works with %s' % (lab, show(w), show(m(inner.group(1)))))
    for part in ('start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        asks = ASK_RE.findall(src[part + '.html'])
        if len(asks) != len(ASK_KEY[part]): continue
        for i, ((ans, tol, q, ok, no), (expr, d, shown)) in enumerate(zip(asks, ASK_KEY[part])):
            n += compare('%s question box %d' % (part, i), q, m(expr))
            whole('%s question box %d' % (part, i), q, expr)
    if len(data['DRILL']) == len(DRILL_KEY):
        for i, (d, (expr, dec, shown)) in enumerate(zip(data['DRILL'], DRILL_KEY)):
            n += compare('drill item %d' % (i + 1), d['q'], expr if isinstance(expr, bool) else m(expr))
            whole('drill item %d' % (i + 1), d['q'], expr)
    qs, key = data['QUIZ']['qb'], QUIZ_KEY['qb']
    if len(qs) == len(key):
        for i, (q, row) in enumerate(zip(qs, key)):
            n += compare('qb question %d' % (i + 1), q['q'], m(row[0]) if isinstance(row[0], str) else tuple(m(e) for e in row[0]))
    return n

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

# ── letters with a value ────────────────────────────────────────────────────────────────────────────────────────
# A worked example gives its letters values, "$z = 3 + 2i$", and then computes with them: "$iz = i(3 + 2i) = -2 + 3i$",
# "$|z|^2 = 3^2 + 1^2 = 10$", "$zw = 6\,T(90^\circ) = 6i$". Each such line is recomputed with the values given just before.
ASSIGNABLE = set('abcdknqrswz') | {'theta', 'varphi'}        # not x: it is the unknown of the equations in tab 1
RESETS = {'z': 'ab' + 'r', 'w': 'cd' + 's', 'a': 'z', 'b': 'z', 'c': 'w', 'd': 'w'}
RESETS_GREEK = {'z': ('theta',), 'w': ('varphi',)}
AS_WINDOW = 10
AS_SKIP = {'4w = 0'}                    # a question ("can four shifts by w return to the start?"), not a statement
def lone_letter(side):
    t = list(side)
    while t and t[-1] in (('ch', '.'), ('ch', ':')): t.pop()
    if len(t) == 1 and ((t[0][0] == 'ch' and t[0][1] in ASSIGNABLE) or (t[0][0] == 'cmd' and t[0][1] in ASSIGNABLE)): return t[0][1]
    if len(t) == 3 and t[0][0] == 'ch' and t[0][1] in ASSIGNABLE and t[1] == ('ch', '_') and t[2][0] == 'num': return t[0][1] + '_' + t[2][1]
    return None
def check_assigned(units, F):
    n, vals, scope = 0, {}, None
    for idx, (lab, u) in enumerate(units):
        if unit_scope(lab) != scope: scope, vals = unit_scope(lab), {}
        if WRONG_OPTION.match(lab): continue
        for tex in formulas(u):
            if tex in INTENDED_FALSE or tex in AS_SKIP: continue
            try: stmts = split_statements(tokenize(tex))
            except SyntaxError: continue
            for sides, rels in stmts:
                name = lone_letter(sides[0])
                if name and len(sides) >= 2 and rels[0] == '=':
                    sv = side_value(sides[1])
                    if sv is not None:                          # "z = 3 + 2i": the letter has this value from here on
                        vals[name] = (sv[1], idx)
                        for other in tuple(RESETS.get(name[0], '')) + RESETS_GREEK.get(name, ()): vals.pop(other, None)
                        continue
                live = {k: v for k, (v, j) in vals.items() if idx - j <= AS_WINDOW}
                if not live: continue
                def env(nm):
                    if nm in live: return live[nm]
                    raise Uneval('a letter without a value')
                got = []
                for sd in sides:
                    t = list(sd)
                    while t and t[-1] in (('ch', '.'), ('ch', ':')): t.pop()
                    r = Reader(t, env=env)
                    try:
                        v = r.expr()
                        got.append((tidy(v), bool(r.used)) if r.peek() is None and mp.isfinite(v) else None)
                    except (Uneval, SyntaxError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError): got.append(None)
                ix = [k for k, v in enumerate(got) if v is not None]
                for a, b in zip(ix, ix[1:]):
                    if not (got[a][1] or got[b][1]): continue                    # no letters: recomputed as numbers already
                    rel = combine(rels[a:b])
                    if rel is None or rel == 'ne': continue                      # "z \\ne 0" is a condition, not a computation
                    A = ('val', got[a][0]) if got[a][1] else side_value(sides[a])
                    B = ('val', got[b][0]) if got[b][1] else side_value(sides[b])
                    n += 1
                    if not link_ok(A, B, rel):
                        F('%s: $%s$: with %s this reads %s %s %s' % (lab, tex[:70], ', '.join('%s = %s' % (k, show(v)) for k, v in sorted(live.items())), show(A[1]), REL_SHOW[rel], show(B[1])))
    return n

def statement_true(tex):
    """True when every "=" of a formula holds (numbers recomputed, letters by substitution), False when one does not,
    None when nothing in it could be tested."""
    f, links = check_formula(tex)[:2]
    good, bad = letter_links(tex)
    if f or bad: return False
    return True if links or good else None
def check_quiz_formulas(data, F):
    n = 0
    for (qid, qi), (kind, what) in QUIZ_FN.items():
        q = data['QUIZ'][qid][qi]; lab = 'quiz %s question %d' % (qid, qi + 1)
        opts = [formulas(clean(o)) for o in q['opts']]
        n += 1
        if kind == 'equals':
            if any(len(o) != 1 for o in opts): F(lab + ': each option should hold one formula'); continue
            toks = tokenize(what)
            want = [side_sub(toks, k) for k in range(3)]
            got = [[side_sub(tokenize(o[0]), k, toks) for k in range(3)] for o in opts]
            if any(w is None for w in want) or any(g is None for row in got for g in row): F(lab + ': a formula could not be read'); continue
            if not all(abs(got[0][k][0] - want[k][0]) <= mpf(10) ** -30 * max(1, abs(want[k][0])) for k in range(3)): F('%s: the first option does not equal %s' % (lab, what))
            for j in (1, 2, 3):
                if not all(abs(got[j][k][0] - want[k][0]) > mpf(10) ** -6 * max(1, abs(want[k][0])) for k in range(3)): F('%s: option %d should be wrong, and it is not clearly different from the right one' % (lab, j + 1))
        else:
            verdicts = [[statement_true(tex) for tex in o] for o in opts]
            if not verdicts[0] or not all(v is True for v in verdicts[0]): F(lab + ': the first option is not a true statement')
            for j in (1, 2, 3):
                if not any(v is False for v in verdicts[j]): F('%s: option %d should be false, and nothing in it fails' % (lab, j + 1))
    return n
WRONG_OPTION = re.compile(r'content:QUIZ\.q[ab]\[\d+\]\.opts\[[123]\]$')

# ── standard forms ──────────────────────────────────────────────────────────────────────────────────────────────
# The sheet is built on a few expressions that are printed many times without an "=" to test: turn numbers T(angle),
# powers of i, cos and sin of an angle, angles in degrees, lengths |z|, numbers written with letters such as a + bi
# or -b + ai, and conditions such as r > 0. Every occurrence is collected and compared, with its count, against
# the list in checked_forms.txt, which was read through before it was written (verify.py --forms).
FORMS_FILE = os.path.join(HERE, 'checked_forms.txt')
_G = r'\{((?:[^{}]|\{[^{}]*\})*)\}'
FORM_PATS = {
    'turn': re.compile(r'(?<![a-zA-Z\\])T\(([^()]*)\)'),
    'power of i': re.compile(r'(?<![a-zA-Z\\])i\^(?:' + _G + r'|(\w))'),
    'trig': re.compile(r'\\(cos|sin)\s*(\([^()]*\)|\\theta|\\varphi|-?\d+(?:\.\d+)?\^\\circ)'),
    'angle': re.compile(r'(?<![\w.])(-?\s*\d+(?:\.\d+)?)\^\\circ'),
    'length': re.compile(r'\|([^|]{1,40})\|'),
    'pair': re.compile(r'(?<![\w.^{\\])((?:-\s*)?(?:[a-dxy]|\([^()]*\)))\s*([+-])\s*([a-dxy]|\([^()]*\))\s*i(?![a-zA-Z])'),
    'condition': re.compile(r'^\s*([a-zA-Z](?:_\w)?|\\theta|\\varphi|\|[a-z]\|)\s*(<|>|\\le|\\ge|\\ne)\s*(-?\d+(?:\.\d+)?(?:\^\\circ)?)\s*[.,]?\s*$'),
}
def form_norm(tex):
    t = re.sub(r'\\(left|right|big|Big|bigl|bigr|Bigl|Bigr|displaystyle|limits)(?![a-zA-Z])', '', tex)
    t = re.sub(r'\\[dt]frac', r'\\frac', t).replace('\\,', '').replace('\\!', '').replace('\\ ', ' ')
    t = re.sub(r'\\frac(\d)(\d)', r'\\frac{\1}{\2}', t)
    t = re.sub(r'\^\s*\{\s*\\circ\s*\}', r'^\\circ', t)
    t = re.sub(r'\\neq(?![a-zA-Z])', r'\\ne', t)
    return ' '.join(t.split())
def found_forms(units):
    out = {}
    for lab, u in units:
        for tex in formulas(u):
            t = form_norm(tex)
            for kind, pat in FORM_PATS.items():
                for mm in pat.finditer(t):
                    tup = tuple(''.join(g.split()) if kind == 'angle' else g.strip() for g in mm.groups() if g is not None)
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
            if tex in INTENDED_FALSE or WRONG_OPTION.match(lab): continue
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
    nassign = check_assigned(units, F)
    nfact = check_facts(units, src, F)
    nprompt = check_prompts(src, data, F)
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
        stats.update(facts=nfact, prompts=nprompt, keys=kit.get('keys', 0), klinks=kit.get('links', 0), chains=kit.get('chains stacked', 0), units=len(units), numbered=len(numbered), formulas=nform, links=nlinks, about=nabout, asks=nask, drill=ndrill, quiz=nquiz, proofs=nproof, cards=ncards, ties=nties, cells=ncell, controls=nctl, fnvals=nfn, assigned=nassign, forms=sum(forms.values()), ident=sum(n * c for (t, n), c in found.items()))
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

_STORED = []
def stored_theorems():
    """The theorem statements of the other sheets of the series, as the proof kit shows them (read once)."""
    if not _STORED:
        try:
            with open(os.path.join(SHELL, proofkit.THEOREMS_FILE), encoding='utf-8') as fh: _STORED.append(json.load(fh))
        except Exception: _STORED.append({})
    return _STORED[0]

def stale_theorems():
    """The statements of Sheet 1's theorems that the proof kit shows on this sheet (SHELL/proofkit_theorems.json)
    must be what Sheet 1's parts give now."""
    try:
        sys.path.insert(1, SHELL)
        import g2r_theorems
        with open(os.path.join(SHELL, proofkit.THEOREMS_FILE), encoding='utf-8') as fh: stored = json.load(fh)
        other = os.path.join(HERE, '..', 'sheet-1-src')
        if stored.get('1') != g2r_theorems.sheet_theorems(other): return ['%s does not match the theorems of Sheet 1 as built now: run g2r_theorems.py in the shell folder, then assemble.py' % proofkit.THEOREMS_FILE]
    except Exception as e:
        return ['the stored statements of Sheet 1 could not be compared with its sources: %r' % e]
    return []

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
    if '--questions' in sys.argv:
        found = found_questions(src)
        with open(QUESTIONS_FILE, 'w', encoding='utf-8') as f:
            f.write('# The numbers each question box prints, in the order of the question, as last read through.\n# part <TAB> box <TAB> numbers. Written by verify.py --questions.\n')
            for (part, k), nums in sorted(found.items()): f.write('%s\t%d\t%s\n' % (part, k, nums))
        print('wrote the numbers of %d question boxes' % len(found))
    if '--kit' in sys.argv:
        print(proofkit.report(HERE, SHELL, sheet=2, parts=KIT_PARTS, chain_parts=KIT_PARTS[1:6]))
    stats = {}
    fails = check(src, pins=os.environ.get('GR2_PINS', '1') != '0', stats=stats, dump=os.environ.get('GR2_DUMP'))
    for name in stale_parts(): fails.append('%s is older than its template: run assemble.py' % name)
    fails += stale_theorems()
    print('%(units)d pieces of text (%(numbered)d with numbers), %(formulas)d formulas, %(links)d equalities and inequalities recomputed, %(about)d "about" roundings' % stats)
    print('%(controls)d figure controls checked against the values they set' % stats)
    print('%(cells)d table cells recomputed, %(ident)d identities with letters checked by substitution, %(fnvals)d function values checked against their formulas' % stats)
    print('%(assigned)d lines of worked examples recomputed with the values given to their letters' % stats)
    print('%(facts)d facts stated in words recomputed (lengths, angles, points, parts, conjugates, remainders, the cubic equations)' % stats)
    print('%(prompts)d questions worked out a second time from their own words and compared with the keys' % stats)
    print('%(forms)d standard forms (turn numbers, powers of i, angles, lengths, letter forms, conditions) compared with the reviewed list' % stats)
    print('%(asks)d question boxes, %(drill)d drill items, %(quiz)d quiz questions, %(proofs)d proofs, %(cards)d flashcards, %(ties)d sentence ties' % stats)
    print('proof kit: %(keys)d Keys stacked, %(klinks)d citation links, %(chains)d long chains stacked' % stats)
    if fails:
        print('FAILED: %d problem(s)' % len(fails))
        for f in fails: print('  -', f)
        sys.exit(1)
    print('ALL CHECKS PASSED')

if __name__ == '__main__':
    main()
