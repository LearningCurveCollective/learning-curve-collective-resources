#!/usr/bin/env python3
"""Answer checker for Growth to Rotation 3.

Usage: python3 -B verify.py            check everything; exit code 1 if anything fails
       python3 -B verify.py --pin      after reviewing changed text by hand: record the fingerprints of every
                                       piece of text on the sheet, with a number or not (reviewed_text.txt)
       python3 -B verify.py --identities   after reading them: record the formulas with letters that hold as identities
       python3 -B verify.py --forms        after reading them: record the standard forms and how often each appears
       GR3_PINS=0 python3 -B verify.py check by computation only (what the planted-error tests use)
       GR3_DUMP=file                   also write every piece of text as "label<TAB>text" (the text that T() searches)

What it reads: the generated parts (start.html, tab1.html to tab5.html, summary.html, practice.html, fc_data.txt)
and content_data.py. Run assemble.py first.

What it checks, none of it with the helpers that printed the numbers (gr3.py and build_parts.py are not imported for values):
  1. Every formula on the sheet is read by a small LaTeX reader (section 2) that works with complex numbers: i,
     |z|, cos, sin and tan of an angle in radians (a degree sign is the factor pi/180), the turn number T(angle),
     e with a real or complex exponent, factorials, square roots. Each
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
KIT_COUNTS = {'keys': 14,
              'key rows': 63,
              'key notes': 3,
              'keys left as sentences': 0,
              'links': 83,
              'links to other sheets': 25,
              'citations left as text': 26,
              'statements stored': 9,
              'chains stacked': 1}
def check_kit(src, F):
    problems, counts = proofkit.verify_page(HERE, SHELL, sheet=3, parts=KIT_PARTS, texts=src, chain_parts=KIT_PARTS[1:6])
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
    s = re.sub(r'</?[a-zA-Z][^<>]*>', '', s)                 # tags only: "$a < b$ ... $c > d$" in the data file is text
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
    for m in TOKEN.finditer(DEGREE.sub(r' \\degree ', strip_wrappers(tex))):       # angles are in radians: a degree sign is the factor pi/180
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

IMPLICIT = {('ch', '('), ('ch', '['), ('ch', '{'), ('cmd', 'frac'), ('cmd', 'sqrt'), ('cmd', 'cos'), ('cmd', 'sin'), ('cmd', 'tan'), ('cmd', 'arctan'), ('cmd', 'pi'),
            ('ch', 'i'), ('ch', 'T'), ('cmd', 'bar'), ('cmd', 'overline'), ('cmd', 'theta'), ('cmd', 'varphi'), ('cmd', 'alpha'), ('cmd', 'rho'), ('cmd', 'ln'), ('cmd', 'log'), ('ch', 'e')}
VAR_LETTERS = set('abcdhkmnpqrstuvwxyzC')      # letters that stand for numbers on this sheet (i is the imaginary unit, C a constant)
GREEK = {'theta', 'varphi', 'alpha', 'rho'}    # angles in radians; rho is a length
FUNC_LETTERS = set('fg')                       # functions when "(" or a prime follows
TRIG_ARG = {('cmd', 'theta'), ('cmd', 'varphi'), ('cmd', 'alpha'), ('cmd', 'pi'), ('cmd', 'frac')}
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
def turn(t):
    """T(angle): the number of length 1 at that angle, in radians."""
    return mp.mpc(mp.cos(t), mp.sin(t))
def trial_value(name, trial):
    """A fixed value between 0.15 and 0.85 for a letter in trial number 0, 1 or 2."""
    hx = hashlib.sha1(('%s/%d' % (name, trial)).encode()).hexdigest()
    return mpf('0.15') + mpf(int(hx[:8], 16)) / mpf(16 ** 8) * mpf('0.7')
def signed_value(name, trial):
    """A fixed value of either sign, between 0.85 and 2.95 in size."""
    hx = hashlib.sha1(('%s|%d' % (name, trial)).encode()).hexdigest()
    return (-1 if int(hx[:2], 16) % 2 else 1) * (mpf('0.4') + 3 * trial_value(name, trial))
def letter_env(trial, toks=(), fixed=None):
    """The values of the letters in one trial. They keep the meanings the sheet gives them: z = a + bi has length r
    and angle theta (in radians), w = c + di has length s and angle varphi, n is a whole number, k = a + bi is a
    complex rate when the formula also has a or b, C is a complex constant, and in the proof of Theorem 4 the number
    1 + i theta/n has the length rho and the angle alpha."""
    names = set(t[1] for t in toks)
    with_z = bool(names & {'z', 'r'})
    cache = dict(fixed or {})
    def env(name):
        if name not in cache:
            if name == 'z': cache[name] = mp.mpc(env('a'), env('b'))
            elif name == 'w': cache[name] = mp.mpc(env('c'), env('d'))
            elif name == 'n': cache[name] = mpf((2, 3, 5)[trial])
            elif name == 'm': cache[name] = mpf((3, 4, 2)[trial])
            elif name == 'k': cache[name] = (mp.mpc(env('a'), env('b')) if names & {'a', 'b'} else mpf(trial + 2) if ('ch', '!') in toks else signed_value('k', trial))
            elif name == 'C': cache[name] = mp.mpc(signed_value('C', trial), signed_value('C2', trial))
            elif name == 'r': cache[name] = abs(env('z'))
            elif name == 's': cache[name] = abs(env('w'))
            elif name == 'theta': cache[name] = mp.arg(env('z')) if with_z else mpf('0.2') + trial_value('theta', trial)
            elif name == 'varphi': cache[name] = mp.arg(env('w')) if 'w' in names else mpf('0.2') + trial_value('varphi', trial)
            elif name == 'alpha': cache[name] = mp.atan(env('theta') / env('n')) if 'theta' in names or 'rho' in names else mpf('0.2') + trial_value('alpha', trial)
            elif name == 'rho': cache[name] = mp.sqrt(1 + (env('theta') / env('n')) ** 2)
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
        while self.peek() == ('cmd', 'degree'):
            self.take(); base = base * mp.pi / 180
        if self.peek() == ('ch', '^'):
            self.take(); ex = tidy(self.script())
            if not is_real(ex):                                # e (or another positive number) with a complex exponent
                if not is_real(base) or base <= 0: raise Uneval('a base that is not positive with a complex exponent')
                return mp.exp(ex * mp.log(base))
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
        if tok == ('ch', 'i'): return I
        if tok == ('cmd', 'pi'): return mp.pi
        if self.env and tok and tok[0] == 'cmd' and tok[1] in GREEK: self.used.add(tok[1]); return self.env(tok[1])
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
        if tok in (('cmd', 'cos'), ('cmd', 'sin'), ('cmd', 'tan')):    # of an angle in radians
            ex = None
            if self.peek() == ('ch', '^'): self.take(); ex = self.script()
            arg = self.trigarg()
            if not is_real(arg): raise Uneval('an angle that is not real')
            v = mp.cos(arg) if tok[1] == 'cos' else mp.sin(arg) if tok[1] == 'sin' else mp.tan(arg)
            return v if ex is None else v ** int(ex)
        if tok == ('cmd', 'arctan'):
            arg = self.power()
            if not is_real(arg): raise Uneval('arctan of a number that is not real')
            return mp.atan(arg)
        if tok == ('ch', 'T') and self.peek() in (('ch', '('), ('ch', "'")):       # the turn number T(angle) = cos + i sin, and its derivatives
            primes = 0
            while self.peek() == ('ch', "'"): self.take(); primes += 1
            if self.peek() != ('ch', '('): raise Uneval('a derivative without its angle')
            self.take(); self.nest += 1; v = self.expr(); self.expect(('ch', ')')); self.nest -= 1
            if not is_real(v): raise Uneval('an angle that is not real')
            return turn(v + primes * mp.pi / 2)                       # each derivative is a quarter turn: (cos t)' = -sin t, (sin t)' = cos t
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
    def trigarg(self):
        """The angle of cos, sin or tan: the factors written right after it, as in cos 2 theta or sin n alpha."""
        v = self.power()
        while True:
            tok = self.peek()
            if tok in TRIG_ARG or (tok and tok[0] == 'num') or (self.env and tok and tok[0] == 'ch' and tok[1] in VAR_LETTERS): v = v * self.power()
            else: return v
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
    if len(body) == 2 and body[0][0] == 'num' and body[1] == ('cmd', 'degree'):          # an angle printed in degrees
        s = body[0][1]; d = len(s.split('.')[1]) if '.' in s else 0
        v = (-mpf(s) if neg else mpf(s)) * mp.pi / 180
        return ('deg', v, d, ('-' if neg else '') + s)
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
    if rel == '~' and 'deg' in (a[0], b[0]):                                 # a number of degrees: a rounding in degrees
        lit, other = (b, a) if b[0] == 'deg' else (a, b)
        return is_real(other[1]) and rounds_to(other[1] * 180 / mp.pi, mpf(lit[3]), lit[2])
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
    """For a formula with letters: (number of "=", "<", ">" links that hold for every trial value of the letters,
    the "=" links that do not hold). A link that holds is an identity; one that does not is a definition, a condition
    or an assignment such as $x = 0$ (or a mistake). The trial values keep the letters in the ranges the sheet gives
    them (an angle between 0 and a quarter turn, x between 0 and 1, rho at least 1)."""
    if tex in _letter_cache: return _letter_cache[tex]
    good, bad = 0, []
    try: toks = tokenize(tex); stmts = split_statements(toks)
    except SyntaxError: toks, stmts = [], []
    for sides, rels in stmts:
        vals = [[side_sub(sd, k, toks) for k in range(3)] for sd in sides]
        idx = [i for i, v in enumerate(vals) if all(x is not None for x in v)]
        for a, b in zip(idx, idx[1:]):
            rel = combine(rels[a:b])
            if rel not in ('=', '<', '>', 'le', 'ge'): continue
            if not (vals[a][0][1] or vals[b][0][1]): continue            # no letters: the numeric check has it
            if rel != '=':                                               # an inequality that holds for every trial value of its letters
                if all(is_real(vals[a][k][0]) and is_real(vals[b][k][0]) and link_ok(('val', vals[a][k][0]), ('val', vals[b][k][0]), rel) for k in range(3)): good += 1
                continue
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
def arg_rad(v):
    """The angle of a number in radians, from 0 up to but not including 2 pi."""
    a = mp.arg(tidy(mp.mpmathify(v))) % (2 * mp.pi)
    return mpf(0) if min(abs(a), abs(a - 2 * mp.pi)) < mpf(10) ** -40 else a
def _c(v): return tidy(mp.mpmathify(v))
KEY_NAMES = {'i': I, 'pi': mp.pi, 'e': mp.e, 'sqrt': lambda v: mp.sqrt(_c(v)), 're': lambda v: mp.re(_c(v)), 'im': lambda v: mp.im(_c(v)),
             'mod': lambda v: abs(mp.mpmathify(v)), 'conj': lambda v: mp.conj(mp.mpmathify(v)), 'cos': lambda t: mp.cos(t), 'sin': lambda t: mp.sin(t), 'tan': lambda t: mp.tan(t),
             'atan': lambda t: mp.atan(t), 'exp': lambda v: mp.exp(mp.mpmathify(v)), 'ln': lambda v: mp.log(v), 'fact': lambda k: mp.factorial(k),
             'deg': lambda t: t * 180 / mp.pi, 'rad': lambda d: d * mp.pi / 180,
             'T': lambda t: turn(t), 'arg': arg_rad, 'same': lambda a, b: exact(a, b), 'first': first, 'max': max, 'min': min, 'abs': abs, 'all': all, 'any': any, 'range': range, 'sum': sum}
def m(expr):
    """Evaluate a Python expression with 60 digits; decimals are read exactly. i is the imaginary unit, re, im, mod, conj
    and arg (radians, 0 to 2 pi) take a complex number apart, cos, sin, tan and atan work in radians, exp takes a complex
    number, T(t) is the turn number cos t + i sin t, deg and rad convert an angle."""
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
 'start': [('2+3', None, '5'), ('30+60', None, '90'), ('re(T(rad(90)))', None, '0'), ('len([t for t in (-2, -1, 0, 0.5, 1, 2) if same(2**t, i)])', None, '0'), ('im(i*(3+2*i))', None, '3'),
           ('mod(2*T(rad(40))*3*T(rad(50)))', None, '6'), ('(1+1/2)**2', None, '2.25'), ('3', None, '3')],
 'tab1': [('60*pi/180', 3, '1.047'), ('deg(3*pi/4)', None, '135'), ('sin(0.2)', 4, '0.1987'), ('sin(0.2)/0.2', 3, '0.993'), ('sin(0.02)/0.02', 4, '0.9999'),
          ('pi*(1/(2*pi))', None, '0.5'), ('1/2*1*sin(1)', 3, '0.421'), ('1/2*1*tan(1)', 3, '0.779'), ('re(T(pi))', None, '-1'), ('im(T(pi/2))', None, '1'),
          ('150*pi/180', 3, '2.618'), ('cos(pi/3)', None, '0.5'), ('2*pi/4', 3, '1.571'), ('3*2', None, '6'), ('sin(0.05)/0.05', 4, '0.9996'), ('(1-cos(0.1))/sin(0.1)', 3, '0.050')],
 'tab2': [('(cos(0.1)-1)/0.1', 3, '-0.050'), ('sin(0.1)/0.1', 3, '0.998'), ('(cos(0.01)-1)/0.01', 3, '-0.005'), ('im(i*T(0))', None, '1'), ('re(i*T(pi/2))', None, '-1'),
          ('im(i*(-1))', None, '-1'), ('mod(i*T(0.7))', None, '1'), ('re(i*T(0))', None, '0'), ('re(i*T(pi/2))', None, '-1'), ('im(i*T(pi/3))', None, '0.5'),
          ('re(i*T(pi/6))', None, '-0.5'), ('cos(0)', None, '1'), ('-sin(pi/2)', None, '-1'), ('mod(5*i*T(0.7))', None, '5'), ('re(i*i)', None, '-1')],
 'tab3': [('re((1+i/2)**2)', None, '0.75'), ('im((1+i/2)**2)', None, '1'), ('mod(3/4+i)', None, '1.25'), ('mod((1+i/4)**4)', 3, '1.129'), ('sqrt(1+0.1**2)**10', 3, '1.051'),
          ('10*atan(0.1)', 3, '0.997'), ('re(2*T(pi))', None, '-2'), ('re(i*T(pi/2))', None, '-1'), ('im(1*T(pi/6))', None, '0.5'), ('mod(1+0.2*i)', 3, '1.020'),
          ('atan(0.2)', 3, '0.197'), ('re(T(pi))', None, '-1'), ('im(T(pi/2))', None, '1'), ('2*0.6*(-0.8)+2*0.8*0.6', None, '0')],
 'tab4': [('re(T(pi))', None, '-1'), ('im(T(pi/6))', None, '0.5'), ('re(T(pi/3))', None, '0.5'), ('im(T(pi/2))', None, '1'), ('pi/3+pi/6', 3, '1.571'),
          ('im((1/2+sqrt(3)/2*i)*(sqrt(3)/2+1/2*i))', None, '1'), ('mod(cos(2)+i*sin(2))', None, '1'), ('im(1+i-1/2-i/6)', 3, '0.833'), ('re(exp(i))', 3, '0.540'),
          ('re(exp(2*pi*i))', None, '1'), ('im(exp(i*pi/4)*exp(i*pi/4))', None, '1'), ('mod(5*exp(2*i))', None, '5'), ('arg(-3)', 3, '3.142'),
          ('re(4*exp(i*pi/2)*(1/2)*exp(i*pi/2))', None, '-2'), ('2*pi', 3, '6.283'), ('re(exp(i*pi/3)+exp(-i*pi/3))', None, '1'), ('im(exp(-i*pi/2))', None, '-1'), ('arg(-1)-arg(1)', 3, '3.142')],
 'tab5': [('2*(pi/6)', 3, '1.047'), ('im(exp(i*pi/6)**3)', None, '1'), ('re(exp(i*pi/6)**6)', None, '-1'), ('first(lambda n: same(exp(i*pi/6)**n, 1))', None, '12'),
          ('cos(pi/6)**2-sin(pi/6)**2', None, '0.5'), ('2*sin(pi/6)*cos(pi/6)', 3, '0.866'), ('mod(exp(1+10*i))', 3, '2.718'), ('arg(exp(0.2+2*i))', None, '2'),
          ('re(exp(i*pi/4)**4)', None, '-1'), ('im((cos(pi/12)+i*sin(pi/12))**6)', None, '1'), ('re((1+i)**4)', None, '-4'), ('mod((2*exp(0.3*i))**5)', None, '32'),
          ('mod(exp(1+2*i))', 3, '2.718'), ('re(exp(ln(3)+i*pi))', None, '-3'), ('mod(exp((-0.5+2*i)*2))', 3, '0.368'), ('arg(exp((-0.5+2*i)*2))', None, '4'),
          ('2*pi/2', 3, '3.142'), ('re((exp(i*pi/3)+exp(-i*pi/3))/2)', None, '0.5')],
}
# the feedback of these boxes shows a value worked from rounded inputs, one unit below the rounding of the true value
ASK_SHOWN_FROM_ROUNDED = {}

# One entry per drill item: (expression or True/False, decimal places asked for or None, the number the solution must show).
DRILL_KEY = [('45*pi/180', 3, '0.785'), ('4*1.5', None, '6'), (True, None, None), ('sin(0.01)/0.01', 4, '1.0000'), (False, None, None), ('re(i*T(pi))', None, '0'),
             ('im(i*T(2*pi/3))', None, '-0.5'), ('cos(pi/3)', None, '0.5'), (False, None, None), ('re(4*T(pi))', None, '-4'), ('mod(1+0.75*i)', None, '1.25'),
             ('re(T(2*pi))', None, '1'), ('re(exp(2*pi*i/3))', None, '-0.5'), ('re(exp(3*pi*i))', None, '-1'), (True, None, None), ('arg(2*i)', 3, '1.571'),
             ('re(3*exp(i*pi/4)*2*exp(3*pi*i/4))', None, '-6'), ('im((sqrt(3)+i)**3)', None, '8'), ('mod(exp(2+5*i))', 3, '7.389'), (True, None, None)]

# Quiz B: for each question, what each option must show, in the order of the data file (the correct one first): an
# expression whose value the option's formula must have, a tuple of expressions for the numbers the option prints in
# order, or None for an option that is not a computed number.
QUIZ_KEY = {
 'qb': [['150*pi/180', '2*pi/3', '5*pi/3', '6*pi/5'],
        ['0.03', '0.0005', '0.3', '0.9996'],
        ['i*T(pi)', 'i', '-1', '1'],
        ['-sin(pi/6)', 'sin(pi/6)', ['-cos(pi/6)', 3], ['cos(pi/6)', 3]],
        ['(1+i*(1/2))**2', '1+i+1/4', '1+i', '0.75+0.5*i'],
        ['3*T(pi/2)', '3*T(pi)', '3+i', 'i'],
        ['exp(i*pi/3)', 'exp(i*pi/6)', 'exp(-i*pi/3)', ['exp(pi/3)', 3]],
        ['exp(i*pi/2)*exp(i*pi)', 'i', '-1', 'exp(i*pi**2/2)'],
        ['(1+i)**6', '8*i', '-8', '0'],
        [['1*exp((0.2+pi*i)*1)', 3], ['exp(0.2)', 3], '-1', ['exp(0.2)*i', 3]]],
}
# Quiz A: an option that is a formula. 'equals': the right option equals this expression for every value of the letters
# and each wrong option does not. 'true': the right option is a true statement and each wrong one is false.
QUIZ_FN = {('qa', 1): ('holds', {'theta': ('0.2', '0.7', '1.3')}), ('qa', 7): ('true', None)}
# Numbers in a question box that are not in its key expression: each with the computation it must agree with
# (exactly, or as a rounding), or None for a plain label such as the place "x = 0".
ASK_EXTRA = {
 ('start', 4): {'1': '-re(i**2)'}, ('tab1', 2): {'0.0035': 'sin(rad(0.2))'}, ('tab1', 11): {'60': 'deg(pi/3)'}, ('tab1', 14): {'1': None},
 ('tab3', 2): {'2': None}, ('tab3', 3): {'2': None}, ('tab3', 5): {'1': None}, ('tab3', 6): {'0': None}, ('tab3', 7): {'0': None}, ('tab3', 8): {'0': None},
 ('tab4', 11): {'0': None}, ('tab4', 12): {'0': None, '2': None}, ('tab4', 17): {'2': 'mod(2*pi)/arg(-1)'}, ('tab5', 3): {'2': None},
 ('tab5', 14): {'0': None, '1': None}, ('tab5', 16): {'0': None, '1': None},
}
# A second way to the same answer that the box names: it must give the same shown value.
ASK_ALSO = {('tab1', 12): ['arg(i)'], ('tab4', 4): ['arg(exp(i*pi/3)*exp(i*pi/6))'], ('tab4', 17): ['pi']}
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
QUIZ_REF = {'qa': [1, 1, 1, 2, 3, 3, 4, 4, 5, 5], 'qb': [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]}
# The theorem that each drill solution or hint cites, typed from the subject of the prompt.
DRILL_THM = {2: [1], 3: [2], 9: [5], 11: [4], 17: [7]}
HINT_THM = {'rule': [5], 'limit': [4]}
# The theorems cited in the reasons of each Proof Builder proof, in order.
PROOF_THM = [[1, 1], [2], [3], []]
# A heading or list line "Theorem N: ..." names its theorem by one of these words.
THEOREM_WORDS = {1: ['the arc lies between the height and the tangent segment', '\\sin\\theta < \\theta < \\tan\\theta'], 2: ['for a small angle, the height equals the arc in the limit', '\\dfrac{\\sin\\theta}{\\theta} \\to 1'],
                 3: ['the velocity of a turning point is $i$ times its position', "T'(\\theta) = i \\cdot T(\\theta)"], 4: ['compounding at the rate $i$ leads to the unit circle', '\\left(1 + \\dfrac{i\\theta}{n}\\right)^{n}'],
                 5: ["the rule $f' = i f$"], 6: ["Euler's formula", 'e^{i\\theta} = \\cos\\theta + i\\sin\\theta'], 7: ["De Moivre's formula", '\\left(e^{i\\theta}\\right)^{n} = e^{in\\theta}'],
                 8: ['one rule for every complex rate', "the rule $f' = kf$"]}
OTHER_SHEET = re.compile(r"Sheet \d+(?:,|'s) Theorems? \d+(?:(?:,| and) \d+)*")
def cited(text):
    """The theorems of this sheet that a text cites. "Sheet 1, Theorem 7" names a theorem of another sheet."""
    return [int(x) for x in re.findall(r'Theorem (\d+)', OTHER_SHEET.sub(' ', text))]

THEOREM_HOME = {1: 'tab1', 2: 'tab1', 3: 'tab2', 4: 'tab3', 5: 'tab3', 6: 'tab4', 7: 'tab5', 8: 'tab5'}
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
    that value; ('approx', expr, d): the cell is one number printed with d decimal places (in either part, when it is
    a + bi) that is a correct rounding of the value; ('nums', [..]): the numbers the cell prints."""
    if w is None: return True
    if isinstance(w, str): return g == w
    kind = w[0]
    if kind == 'nums': return numbers_in(g) == list(w[1])
    true = m(w[1])
    if kind == 'approx':
        fs = formulas(g)
        sv = side_value(tokenize(fs[0])) if len(fs) == 1 else None
        if sv is None or sv[0] not in ('lit', 'clit'): return False
        dd = sv[2] if sv[0] == 'lit' else max(x for x in sv[2] if x is not None)
        return dd == w[2] and link_ok(('val', true), sv, '~')
    got = cell_values(g)
    if got is None: return False
    if kind == 'val': return len(got) == 1 and exact(got[0], true)
    return False

TURN_WORD = {30: 'a twelfth', 45: 'an eighth', 60: 'a sixth', 90: 'a quarter', 180: 'a half', 270: 'three quarters', 360: 'a full turn'}
def turn_word(dg):
    """The name of the turn through dg degrees, from the fraction of a full turn that it is."""
    frac = mpf(dg) / 360
    names = {mpf(1) / 12: 'a twelfth', mpf(1) / 8: 'an eighth', mpf(1) / 6: 'a sixth', mpf(1) / 4: 'a quarter', mpf(1) / 2: 'a half', mpf(3) / 4: 'three quarters', mpf(1): 'a full turn'}
    return next((v for k, v in names.items() if exact(k, frac)), None)
# For each table with numbers: the rows it must have, one key per cell (see cell_ok).
TABLE_KEY = {
 ('tab1', 0): lambda: [[turn_word(dg), ('val', 'rad(%d)' % dg), ('val', 'rad(%d)' % dg), ('approx', 'rad(%d)' % dg, 3), ('val', 'T(rad(%d))' % dg)] for dg in (30, 45, 60, 90, 180, 270, 360)],
 ('tab1', 1): lambda: [[('val', t), ('approx', 'sin(%s)' % t, 4), ('approx', 'sin(%s)/%s' % (t, t), 4), ('approx', '(1-cos(%s))/%s' % (t, t), 4)] for t in ('1', '0.5', '0.2', '0.1', '0.02')],
 ('tab2', 0): lambda: [[('val', h), ('approx', '(cos(%s)-1)/%s' % (h, h), 3), ('approx', 'sin(%s)/%s' % (h, h), 3), ('approx', '(T(%s)-1)/%s' % (h, h), 3)] for h in ('1', '0.5', '0.1', '0.01')],
 ('tab3', 0): lambda: [[('val', str(n)), ('val', '(1+i/%d)**%d' % (n, n)) if n <= 2 else ('approx', '(1+i/%d)**%d' % (n, n), 3), ('approx', 'mod((1+i/%d)**%d)' % (n, n), 4), ('approx', '%d*atan(1/%d)' % (n, n), 4)]
                       for n in (1, 2, 4, 16, 64, 256, 1024)],
 ('tab4', 3): lambda: [[None] + [('val', 'exp(i*%s)' % t) for t in ('0', 'pi/2', 'pi', '3*pi/2', '2*pi')]],
 ('tab5', 0): lambda: [[('val', str(n)), ('val', '%d*pi/6' % n), ('val', 'exp(i*pi/6)**%d' % n) if n in (3, 6) else ('approx', 'exp(i*pi/6)**%d' % n, 3)] for n in range(1, 7)],
}
# The header of a table whose first row carries values: the cells after the first.
TABLE_HEAD = {('tab4', 3): ['0', 'pi/2', 'pi', '3*pi/2', '2*pi']}
def check_tables(src, F):
    ncell = 0
    for (part, k), rows_fn in TABLE_KEY.items():
        tabs = table_rows(src[part + '.html'])
        if k >= len(tabs): F('%s: table %d is missing' % (part, k)); continue
        got, want = tabs[k][1:], rows_fn()
        if (part, k) in TABLE_HEAD:
            head = [cell_values(c) for c in tabs[k][0][1:]]
            ncell += len(head)
            if len(head) != len(TABLE_HEAD[(part, k)]) or any(h is None or len(h) != 1 or not exact(h[0], m(e)) for h, e in zip(head, TABLE_HEAD[(part, k)])): F('%s table %d: the values in its first row changed' % (part, k))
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
SLIDERS = {'ar-t': ('0.05', '1.1', '0.05', '0.8'), 'vl-t': ('0', '6.2', '0.1', '0.8'), 'vl-h': ('0', '5', '1', '1'), 'em-n': ('0', '6', '1', '2'),
           'cp-t': ('0.1', '6.3', '0.1', '1'), 'cp-n': ('0', '10', '1', '2'), 'ef-t': ('0', '24', '1', '4'), 'se-t': ('0.1', '2', '0.1', '1'), 'se-n': ('1', '12', '1', '4'),
           'dm-r': ('0.9', '1.1', '0.05', '1'), 'dm-t': ('1', '12', '1', '2'), 'dm-n': ('1', '12', '1', '3'),
           'sp-a': ('-0.25', '0.25', '0.05', '0.1'), 'sp-b': ('-2', '2', '0.5', '1'), 'sp-t': ('0', '6.3', '0.1', '3.1')}
# A slider that picks from a list: the list in app.js (name, values), typed from the design.
SLIDER_LIST = {'vl-h': ('VL_H', ['1', '0.5', '0.25', '0.1', '0.05', '0.01']), 'em-n': ('EM_N', ['1', '2', '4', '8', '16', '32', '64']),
               'cp-n': ('CP_N', ['1', '2', '4', '8', '16', '32', '64', '128', '256', '512', '1024'])}
# A slider that counts steps of an angle: (number of steps in a half turn, the starting readout).
SLIDER_PI = {'ef-t': (12, '\u03c0/3'), 'dm-t': (12, '\u03c0/6')}
EM_LABEL = {0: 'k = 1', 1: 'k = i', 2: 'k = -1', 3: 'k = -i'}
def pi_text(j, d):
    """j pi / d in lowest terms, as the figures print it: 0, pi/6, 2pi/3, pi, 3pi/2."""
    from math import gcd
    g = gcd(j, d); j, d = j // g, d // g
    if j == 0: return '0'
    return ('' if j == 1 else str(j)) + '\u03c0' + ('' if d == 1 else '/%d' % d)
def check_controls(src, F):
    """Every button of a figure shows the value it sets, and every slider has the reviewed range and a readout that starts at its value."""
    n, seen = 0, set()
    js = rd('app.js')
    for part in ('start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']
        for mm in re.finditer(r'<button class="chip-btn[^"]*"([^>]*)onclick="(\w+)\((-?[\d.]*)\)"[^>]*>(.*?)</button>', t, flags=re.S):
            attrs, fn, arg, label = mm.group(1), mm.group(2), mm.group(3), html.unescape(mm.group(4)).replace('\u2212', '-')
            if fn in ('predictPick', 'drillReset', 'qpNew', 'qpCheck', 'vlLim', 'efMore'): continue
            n += 1; lab = '%s: the button "%s"' % (part, label)
            if arg == '': F(lab + ' sets no value'); continue
            k = int(mpf(arg))
            if fn == 'emK':
                if EM_LABEL.get(k) != label: F(lab + ' does not show the rate it sets (%s)' % EM_LABEL.get(k))
                elif not exact(m(label.split('=')[1]), I ** k): F(lab + ': its rate is not i to the power %d' % k)
                elif not re.search(r'id="em-k%d"' % k, attrs): F(lab + ': its id does not name the rate it sets')
            else: F(lab + ' is not in the checker')
        for mm in re.finditer(r'<input type="range" id="([\w-]+)"([^>]*)>', t):
            sid, attrs = mm.group(1), mm.group(2)
            n += 1; seen.add(sid)
            if sid not in SLIDERS: F('%s: the slider %s is not in the checker' % (part, sid)); continue
            got = tuple((re.search(r'\b%s="(-?[\d.]+)"' % a, attrs) or [None, None])[1] for a in ('min', 'max', 'step', 'value'))
            if got != SLIDERS[sid]: F('%s: slider %s has min, max, step, value %r, and the key says %r' % (part, sid, got, SLIDERS[sid])); continue
            lo, hi, st, val = (mpf(x) for x in got)
            if not lo <= val <= hi or abs((val - lo) / st - mp.nint((val - lo) / st)) > mpf(10) ** -30 or abs((hi - lo) / st - mp.nint((hi - lo) / st)) > mpf(10) ** -30: F('%s: slider %s starts off its steps or outside its range' % (part, sid))
            out = re.search(r'id="%s-out">([^<]*)<' % sid, t)
            want = got[3]
            if sid in SLIDER_LIST:
                name, vals = SLIDER_LIST[sid]
                arr = re.search(r'\b%s = \[([^\]]*)\]' % name, js)
                if not arr or [x.strip() for x in arr.group(1).split(',')] != vals: F('%s: the list %s in app.js is not the list of the key for slider %s' % (part, name, sid))
                if int(hi) != len(vals) - 1 or lo != 0: F('%s: slider %s does not run over its whole list' % (part, sid))
                want = vals[int(val)] if 0 <= int(val) < len(vals) else '?'
            if sid in SLIDER_PI:
                d, start = SLIDER_PI[sid]; want = pi_text(int(val), d)
                if want != start: F('%s: slider %s starts at %s, and the key says %s' % (part, sid, want, start))
                if not re.search(r"byId\('%s-out'\)\.textContent = piFrac\(j, %d\)" % (sid, d), js) or not re.search(r"j = parseInt\(byId\('%s'\)\.value, 10\)" % sid, js): F('%s: app.js does not read slider %s in steps of pi/%d' % (part, sid, d))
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
DRILL_EXTRA = {2: {'0': None}, 4: {'0': None}, 9: {'0': None}, 10: {'0.75': None}, 15: {'0': None, '2': None}, 17: {'6': 'pi/arg(sqrt(3)+i)'}}
# Drill: the computation behind each true-false item. It must come out True.
DRILL_TF = {2: 'sin(0.3) < 0.3', 4: 'not same(pi/180, 1) and abs(sin(rad(0.001))/0.001 - pi/180) < 0.000001',
            8: 'abs((cos(0.7+0.000001)-cos(0.7))/0.000001 + sin(0.7)) < 0.00001 and abs((cos(0.7+0.000001)-cos(0.7))/0.000001 - sin(0.7)) > 1',
            14: 'same(mod(exp(5*i)), 1)', 19: 'mod(exp((-0.1+i)*2)) < mod(exp((-0.1+i)*1)) < mod(exp((-0.1+i)*0))'}
# Quiz B: the numbers of each question and explanation that are not in the options' key expressions.
QUIZ_EXTRA = {0: {'120': 'deg(2*pi/3)', '300': 'deg(5*pi/3)', '216': 'deg(6*pi/5)'}, 2: {'0': None}, 4: {'0': None}, 5: {'0': None}, 9: {'0': None}}
# A quiz question whose explanation cites a theorem of an earlier tab first, with the reason.
QUIZ_CITE_OK = {('qa', 6)}          # the definition of tab 4 rests on Theorem 5 of tab 3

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
            if cites and cites[0] in THEOREM_HOME and THEOREM_HOME[cites[0]] != q['ref'].replace(' ', '') and (qid, i) not in QUIZ_CITE_OK: F('%s: cites Theorem %d first, which is in %s, and sends the reader to %s' % (lab, cites[0], THEOREM_HOME[cites[0]], q['ref']))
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
                if isinstance(k, list):                      # "About $-0.866$": the printed number is a rounding of the expression
                    true = m(k[0]); fs = formulas(clean(opt)); sv = side_value(tokenize(fs[0])) if len(fs) == 1 else None
                    dd = None if sv is None else sv[2] if sv[0] == 'lit' else max(x for x in sv[2] if x is not None) if sv[0] == 'clit' else None
                    if not clean(opt).startswith('About ') or sv is None or dd != k[1] or not link_ok(('val', true), sv, '~'):
                        F('%s question %d option %d: should read "About" and a rounding of %s to %d places' % (qid, i + 1, j + 1, show(true), k[1]))
                    vals.append(true); continue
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
            def knums(k): return set() if k is None else set(sum((expr_numbers(e) for e in (k if isinstance(k, tuple) else (k[0],) if isinstance(k, list) else (k,))), []))
            right = knums(row[0])
            qn = nums_pct(clean(q['q']))
            for x, pct in qn:
                if not in_set(x, pct, right | set(extra)): F('%s: the question has the number %s, which is not in the key of the right answer' % (lab, x))
            have = collections.Counter(sum((expr_numbers(e) for e in (row[0] if isinstance(row[0], tuple) else (row[0][0],) if isinstance(row[0], list) else (row[0],))), [])) if row[0] is not None else collections.Counter()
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
        group, first_result = [], True
        for s in seq[1:-3]:
            if s == 'result':
                if group[:1] != ['ifig'] or (first_result and 'turn' not in group): ok = False      # explore and try before the result is stated
                group, first_result = [], False
            else: group.append(s)
        if group[:1] not in ([], ['ifig']) or not ok or len(set(seq[-3:]) | {'q-banner'}) != 4 or seq.count('practice') != 1: F('%s: the parts of the tab are missing or out of order: %s' % (part, ' '.join(seq)))
        first_fig = stages[1][0] if len(stages) > 1 else 0
        if t.find('<span class="gk">Key</span>') < 0 or t.find('<span class="gk">Key</span>') > first_fig: F(part + ': no symbol key before the first figure')
        # theorems: numbered in order, each with its proof directly below
        for mm in re.finditer(r'<div class="formula-card thm(?: [^"]*)?"[^>]*>\s*<div class="fc-title">Theorem (\d+):(.*?)</div>', t, flags=re.S):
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
            ends = [x for x in (seg.find('<!--'), seg.find('<div class="formula-card thm')) if x > 0]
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
    if seen != [1, 2, 3, 4, 5, 6, 7, 8]: F('theorems are stated in the order %r' % seen)
    whole = ''.join(src[n + '.html'] for n in HTML_PARTS)
    panes = set(re.findall(r'id="tab-([a-z0-9]+)"', whole)) | {'flash'}
    for target in set(re.findall(r"(?:goTab|switchTab)\('([a-z0-9]+)'", whole)):
        if target not in panes: F('a link opens the tab %r, which does not exist' % target)
    for target in set(re.findall(r'href="(\.\./[^"]+)"', whole)):
        if target not in LIBRARY_LINKS: F('link to %s is not in the list of library pages checked at filing' % target)
    text = re.sub(r'<[^>]+>', ' ', whole) + ' ' + json.dumps(data, ensure_ascii=False) + ' ' + re.sub(r'<[^>]+>', ' ', src['fc_data.txt'])
    for mm in re.finditer(r'\b[Tt]abs? (\d+)', text):
        if not 1 <= int(mm.group(1)) <= 5: F('the text names tab %s' % mm.group(1))
    for mm in re.finditer(r'\bSheets? (\d+)', text):
        if not 1 <= int(mm.group(1)) <= 5: F('the text names Sheet %s' % mm.group(1))
    for N in cited(text):
        if N not in THEOREM_HOME: F('the text names Theorem %d' % N)
    for mm in OTHER_SHEET.finditer(text):                 # a theorem of another sheet: only Sheet 1 has been published
        if not re.match(r"Sheet [12](,|'s) Theorems? [1-7]\b", mm.group(0)): F('the text cites "%s", and only Sheets 1 and 2 come before this sheet' % mm.group(0))
    for c in data['CHECKLIST']:
        if not re.fullmatch(r't[1-5]', c[0]): F('checklist: ref ' + c[0])
        for N in cited(c[1]):
            if THEOREM_HOME.get(N) != 'tab' + c[0][1:]: F('checklist: a line about Theorem %d links to %s' % (N, c[0]))
    if [c[0] for c in data['CHECKLIST']] != ['t1', 't1', 't1', 't2', 't2', 't3', 't3', 't3', 't4', 't4', 't5', 't5']: F('checklist: the tabs of the lines changed')
    for part in ('tab1', 'tab2', 'tab3', 'tab4', 'tab5'):
        t = src[part + '.html']; raw = t[t.index('class="card next"'):]; seg = re.sub(r'<[^>]+>', ' ', raw)
        want = 't%d' % (TAB_NUM[part] + 1) if part != 'tab5' else 'sum'
        if re.findall(r"goTab\('(\w+)'", raw) != [want]: F('%s: the Next question card must open %s' % (part, want))
        if part != 'tab5' and str(TAB_NUM[part] + 1) not in re.findall(r'\b[Tt]ab (\d)', seg): F('%s: the Next question card must name tab %d' % (part, TAB_NUM[part] + 1))
    seg5 = re.sub(r'<[^>]+>', ' ', src['tab5.html'][src['tab5.html'].index('class="card next"'):])
    if re.findall(r'Sheet (\d)', seg5) != ['4', '5']: F('tab5: the Next question card must name Sheets 4 and 5, in this order')
    if [c[0] for c in data['CHECKLIST']] != sorted(c[0] for c in data['CHECKLIST']): F('checklist: lines are not in the order of the tabs')
    # Euler's formula is the discovery of this sheet: it is not stated before the reader has looked for it in tab 4
    euler = re.compile(r'e\^\{\s*i\s*\\theta\s*\}\s*=\s*\\cos|\\cos\s*\\theta\s*\+\s*i\s*\\sin\s*\\theta\s*=\s*e\^')
    for part in ('start', 'tab1', 'tab2', 'tab3'):
        if euler.search(src[part + '.html']): F("%s states Euler's formula, and the reader finds it in tab 4" % part)
    t4 = src['tab4.html']; first_e = euler.search(t4)
    if not first_e or first_e.start() < t4.find('class="card turn"'): F("tab4: Euler's formula must first appear in the Your turn card, after the reader has looked for it")

LIBRARY_LINKS = {'../index.html', '../calculus/derivative-definition-continuity-differentiability-study-sheet.html', '../calculus/differentiation-rules-study-sheet.html',
                 '../calculus/ivt-mvt-rolles-theorem-study-sheet.html', '../calculus/maclaurin-series-worksheet.html', '../test-prep/act/ACT-Math-Trigonometry.html'}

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
    def sheet(k, n):
        t = stored_theorems().get(str(k), {}).get('theorems', {}).get(str(n))
        return plain(t['title'] + ' ' + t['html']) if t else ''
    by_label = dict(units)
    def unit(label): return by_label.get(label, '')
    def Z(what, cond):
        if not cond: F('structure: ' + what)
    def other_tab(k, t):
        for name in ('tab%d.html' % t, 'tab%d.tpl.html' % t):
            try:
                with open(os.path.join(HERE, '..', 'sheet-%d-src' % k, name), encoding='utf-8') as fh: return fh.read()
            except OSError: pass
        return None
    def sheet_tab(k, n):
        """The tab of Sheet k that holds its Theorem n. None when that sheet's sources are not beside this folder."""
        for t in range(1, 6):
            text = other_tab(k, t)
            if text and re.search(r'<div class="fc-title">Theorem %d\b' % n, text): return t
        return None
    def sheet_has(k, t, phrase):
        """Does tab t of Sheet k have the phrase? None when that sheet's sources are not beside this folder."""
        text = other_tab(k, t)
        return None if text is None else phrase in text
    js = rd('app.js')
    exec(TIES, {'T': T, 'U': U, 'm': m, 'V': m, 'R': R, 'E': E, 'C': C, 'Csub': Csub, 'tabs_with': tabs_with, 'home': home, 'thm': thm, 'thm_tab': thm_tab, 'pstep': pstep, 'proof': proof, 'sheet': sheet, 'unit': unit, 'near': near, 'Z': Z, 'sheet_tab': sheet_tab, 'sheet_has': sheet_has, 'units': units, 'Csub_': Csub,
                'SLIDERS': SLIDERS, 'SLIDER_LIST': SLIDER_LIST, 'I': I, 'turn': turn, 'tidy': tidy, 'is_real': is_real, 'js': js, 're': re,
                'mp': mp, 'mpf': mpf, 'rnd': rnd, 'data': data, 'src': src, 'corpus': corpus, 'exact': exact,
                'ASK_KEY': ASK_KEY, 'DRILL_KEY': DRILL_KEY, 'len': len, 'sum': sum, 'min': min, 'max': max, 'range': range, 'all': all, 'any': any, 'abs': abs, 'int': int, 'str': str, 'list': list})

TIES = r'''
# ---- counts stated in the text ----
T('SHEET 3 OF 5', True)
T('Twenty prompts:', len(data['DRILL']) == 20)
T('Correct: 0 / 20', len(data['DRILL']) == 20)
T('Four proofs from this sheet', len(data['PROOFS']) == 4)
T('Quiz A · Overview (10 questions)', len(data['QUIZ']['qa']) == 10)
T('Quiz B · Apply It (10 questions)', len(data['QUIZ']['qb']) == 10)
T('Score: 0 / 10', True, 2)
T('0 of 12 mastered', len(data['CHECKLIST']) == 12)

# ---- sentences that the number sweep showed no other check reads. Each one is tied to a computation. ----
# E(a, b): two key expressions have the same value. R(expr, '1.732'): the printed number is a rounding of expr.
# Csub(formula, theta=.., n=..): the value of a formula of the sheet with numbers put in for its letters.
# home(phrase): the first of tabs 1 to 5 whose text has the phrase. tabs_with(phrase): all of them.
# thm(n), pstep(n, k): the text of Theorem n and of step k of its proof. sheet_tab(k, n): the tab of Sheet k with its Theorem n.
# -- the frame of the page --
chips = dict((int(a), b) for a, b in re.findall(r'<span class="rm-chip[^"]*"><b>(\d)</b>([^<]*)</span>', src['start.html']))
Z('the five study tabs carry the numbers 1 to 5 on their buttons', re.findall(r"switchTab\('t(\d)', this\)\">(\d) ", src['start.html']) == [(str(k), str(k)) for k in range(1, 6)])
Z('the road map lists Sheets 1 to 5 in order and marks Sheet 3', sorted(chips) == [1, 2, 3, 4, 5] and len(re.findall(r'rm-chip here"><b>3</b>', src['start.html'])) == 1)
Z('the two roads are Sheet 1 and Sheet 2', re.findall(r'Road (\d) &middot; Sheet (\d)', src['start.html']) == [('1', '1'), ('2', '2')])
FIVE = all('tab%d.html' % k in src for k in range(1, 6)) and 'tab6.html' not in src
T(r'Tabs 1 to 5 each follow the same path.', FIVE)
T(r'Read this after tabs 1 to 5.', FIVE)
T(r'restates what the sheet takes from Sheets 1 and 2.', set(re.findall(r'Growth to Rotation (\d)</a>', src['start.html'])) == set(['1', '2']))
T(r'Sheets 1 and 2 both ended on this question.', 'Growth' in chips.get(1, '') and 'Imaginary' in chips.get(2, ''))
T(r'Sheet 1 covered growth and ended with a function fixed by a rule for its rate of change. Sheet 2 covered rotation and ended with the turn numbers.', 'Growth' in chips.get(1, '') and 'Imaginary' in chips.get(2, '') and sheet_tab(1, 7) in (5, None) and sheet_tab(2, 7) in (5, None))
T(r'Sheet 1 followed growth and Sheet 2 followed rotation.', 'Growth' in chips.get(1, '') and 'Imaginary' in chips.get(2, ''))
LATER = 'Mental Math' in chips.get(4, '') and 'Hyperbolic' in chips.get(5, '')
T(r'Sheet 4 turns the result into mental math. Sheet 5 takes the imaginary numbers back out and finds the hyperbolic functions.', LATER)
T(r'Sheet 4 puts the formula to work.', LATER, 2)
T(r'Sheet 5 then asks what remains of the formulas for the cosine and the sine', LATER)
T(r'Sheet 4 uses the formula for mental math with complex numbers and for roots. Sheet 5 takes the imaginary numbers back out and finds the hyperbolic functions.', LATER)
T(r'Sheet 5 studies them. They are called the hyperbolic cosine and the hyperbolic sine.', LATER and near(Csub(r'\dfrac{e^{x} + e^{-x}}{2}', x='0.7'), mp.cosh(mpf('0.7'))) and near(Csub(r'\dfrac{e^{x} - e^{-x}}{2}', x='0.7'), mp.sinh(mpf('0.7'))))
T(r'$\dfrac{e^{x} + e^{-x}}{2}$ and $\dfrac{e^{x} - e^{-x}}{2}$, define two new functions', near(Csub(r'\dfrac{e^{x} + e^{-x}}{2}', x='0.7'), mp.cosh(mpf('0.7'))) and near(Csub(r'\dfrac{e^{x} - e^{-x}}{2}', x='0.7'), mp.sinh(mpf('0.7'))))
T(r"From Growth to Rotation 3, Discovering Euler's Formula.", 'Discovering Euler' in chips.get(3, ''))
U('practice', 'All 20', len(data['DRILL']) == 20)
T(r'not known yet: tab 2 finds it', thm_tab(3) == 2)
T(r'The comparison is the tool that tab 2 needs.', thm_tab(3) == 2 and 'Theorem 2' in proof(3))
T(r'Tab 2 states this precisely and finds the velocity at every other angle.', thm_tab(3) == 2)
T(r"The result is known as Euler's formula, and tab 4 is built so that you can find it yourself.", thm_tab(6) == 4)
# -- the table of tools: where each tool is used and where it comes from --
U('start', 'Growth to Rotation 2, tab 5', sheet_tab(2, 7) in (5, None) and sheet_tab(2, 6) in (5, None), 2)
U('start', 'Growth to Rotation 2, tab 4', sheet_tab(2, 4) in (4, None))
U('start', 'Growth to Rotation 1, tab 2', sheet_tab(1, 3) in (2, None))
U('start', 'Growth to Rotation 1, tab 5', sheet_tab(1, 7) in (5, None))
U('start', 'tabs 2 and 3', tabs_with('Sheet 2, Theorem 4') == [2] and 3 in tabs_with('right angle'))
U('start', 'tabs 3, 4 and 5', sorted(set(tabs_with('Sheet 2, Theorem 6')) | set(tabs_with('angles add'))) == [3, 4, 5] and tabs_with('Sheet 1, Theorem 7') == [3, 4, 5], 2)
U('start', 'tabs 3 and 4', tabs_with('compound') == [3, 4])
U('start', 'tabs 2 to 5', tabs_with("f'") == [2, 3, 4, 5])
T(r'The angle sum formula for the cosine (Sheet 2, tab 5)', sheet_has(2, 5, 'angle sum') in (True, None))
# -- the symbol key, on the Start tab and in the summary --
T(r'A small change of the angle (tab 2), or the length of a short step (tab 3).', tabs_with('$h$') == [2, 3], 2)
T(r'A whole number: a number of steps (tabs 3 and 4) or an exponent (tab 5).', tabs_with('$n$') == [3, 4, 5] and tabs_with('n$ grows') == [3, 4] and thm_tab(7) == 5, 2)
T(r'from a circle of radius $1$. Defined in tab 1.', home('radian') == 1, 2)
T(r'The derivative is the velocity of the moving point $f(\theta)$. Defined in tab 2.', home("f'") == 2, 2)
U('start', 'Defined in tab 4.', home(r'e^{i\theta}') == 4)
T(r'By Theorem 6 it equals $\cos\theta + i\sin\theta$. Defined in tab 4.', home(r'e^{i\theta}') == 4 and thm_tab(6) == 4)
T(r'The length $|z|$ of a complex number $z$ (tabs 4 and 5).', tabs_with('$r$') == [4, 5], 2)
T(r'In tab 5: the real numbers in the rate $k = a + bi$, and the time $t$.', tabs_with('$a$') == [5] and tabs_with('$t$') == [5], 2)
T(r'about $2.718$', R('e', '2.718'), 4)
# -- the two lists of the summary --
MARK = {1: r'\sin\theta < \theta < \tan\theta', 2: r'\dfrac{\sin\theta}{\theta}', 3: r"T'(\theta) = i \cdot T(\theta)", 4: r'\left(1 + \dfrac{i\theta}{n}\right)^{n}', 5: r"f' = i f",
        6: r'e^{i\theta} = \cos\theta + i\sin\theta', 7: r'\left(e^{i\theta}\right)^{n} = e^{in\theta}', 8: r"f' = kf"}
def card(k): return thm(k).replace(r'\dfrac', r'\frac').replace('&', '')            # a theorem card, with its display read as one line
def in_card(k, tex): return tex.replace(r'\dfrac', r'\frac') in card(k)
rows = [u for lab, u in units if lab.startswith('summary') and re.match(r'Theorem \d[:,]', u)]
Z('the summary lists Theorems 1 to 8 in order', [u[8] for u in rows] == list('12345678'))
for u in rows:
    k = int(u[8]); tab = re.search(r'\(tab (\d)\)$', u)
    Z('the summary gives the tab of Theorem %d' % k, tab is not None and int(tab.group(1)) == thm_tab(k))
    Z('the summary states Theorem %d as its card does' % k, MARK[k] in u and in_card(k, MARK[k]))
T(r'takes the same fraction of the area as its arc takes of the circle. (tab 1)', tabs_with('sector') == [1])
T(r'hold for functions whose values are complex numbers. (tabs 2, 3 and 5)', sorted(set(tabs_with('constant factor')) | set(tabs_with('the product rule')) | set(tabs_with('the chain rule'))) == [2, 3, 5])
T(r'This follows from the Mean Value Theorem. (tabs 3 and 5)', tabs_with('Mean Value') == [3] and 'Each of them is constant' in pstep(5, 4) and 'step 4 of the proof of Theorem 5' in proof(8))
T(r'$e^{x}$ approaches $1$ as $x$ approaches $0$. (tab 3)', tabs_with(r'1 + x \le e^{x}') == [3])
T(r'when $x$ changes by a small enough amount. (tab 3)', tabs_with('change by as little') == [3])
T(r'(tab 4, extra depth)', tabs_with('infinite sum') == [4])
T(r'The dates 1714 and 1748 in the history of the formula are quoted. (tab 4)', tabs_with('in 1714') == [4] and tabs_with('in 1748') == [4])
T(r'Leonhard Euler published the formula in 1748. Roger Cotes had stated an equivalent relation in 1714.', 'The dates 1714 and 1748 in the history of the formula are quoted' in corpus)
# -- theorems and proof steps named in a sentence --
T(r'This is Theorem 2 read as a statement about motion.', in_card(2, r'\dfrac{\sin\theta}{\theta}') and thm_tab(2) == 1)
T(r'Find the limit of that factor with Theorem 2.', 'By Theorem 2' in pstep(3, 2))
T(r'Uses Sheet 2, Theorem 6, and Theorems 1 and 2 of this sheet.', all(x in proof(4) for x in ('Sheet 2, Theorem 6', 'By Theorem 1', 'By Theorem 2')))
T(r'By Theorems 1 and 2.', 'By Theorem 1' in pstep(4, 4) and 'By Theorem 2' in pstep(4, 4))
T(r'Theorem 4 gives it.', in_card(4, MARK[4]))
T(r'By Theorem 4 the limit is', in_card(4, MARK[4] + r' = \cos\theta + i\sin\theta'), 4)
T(r'Theorem 4 then gives the limit.', 'By Theorem 4' in pstep(6, 3))
T(r'Theorem 4 follows the rule in steps and takes a limit.', 'steps' in thm(4) and thm_tab(4) == 3)
T(r'By step 3 of the proof of Theorem 2, $\dfrac{\sin\theta}{\theta} > 1 - \dfrac{\theta^2}{2}$.', r'1 - \frac{\theta^2}{2} < \frac{\sin\theta}{\theta}' in pstep(2, 3))
T(r'Dividing the line of step 2 by $\theta > 0$ gives', pstep(2, 2).startswith('A bound for the cosine') and r'\frac{\theta^2}{2}' in pstep(2, 2))
T(r'By step 2 of the proof of Theorem 2, $0 < 1 - \cos\alpha < \dfrac{\alpha^2}{2}$', pstep(2, 2).startswith('A bound for the cosine') and r'\frac{\theta^2}{2}' in pstep(2, 2))
T(r'The limit. By step 2,', pstep(4, 2).startswith('The product.'))
T(r'Steps 2 to 5 then give the length $\rho^n$', pstep(4, 2).startswith('The product.') and pstep(4, 3).startswith('The length approaches') and pstep(4, 4).startswith('The angle approaches') and pstep(4, 5).startswith('The limit.'))
T(r'Step 6 treats', pstep(4, 6).startswith('The other inputs.') and pstep(4, 7) == '')
T(r'As in step 4 of the proof of Theorem 5,', pstep(5, 4).startswith('A zero derivative means no change.'))
# -- radians and degrees --
DEGLIM = m('abs(sin(rad(0.000001))/0.000001 - pi/180) < 0.000000000001')
T(r'A degree is a convention: a full turn is cut into $360$ parts.', E('deg(2*pi)', '360'))
T(r'Multiply a number of degrees by $\dfrac{\pi}{180}$ to get radians, and a number of radians by $\dfrac{180}{\pi}$ to get degrees.', E('60*pi/180', 'rad(60)') and E('1*180/pi', 'deg(1)'))
T(r'Multiply the number of degrees by $\dfrac{\pi}{180}$.', E('60*pi/180', 'rad(60)'))
T(r'Multiply by $\dfrac{\pi}{180}$. Example: $60^\circ = \dfrac{\pi}{3} \approx 1.047$. To go back, multiply by $\dfrac{180}{\pi}$.', E('60*pi/180', 'pi/3') and R('pi/3', '1.047') and E('(pi/3)*180/pi', '60'))
T(r'The number $\dfrac{\pi}{180}$ is the limit when the angle is measured in degrees.', DEGLIM and data['QUIZ']['qa'][2]['opts'][2] == r'$\dfrac{\pi}{180}$')
T(r'In degrees the limit is $\dfrac{\pi}{180}$, and every derivative on the sheet would carry that factor.', DEGLIM)
T(r'In degrees the first limit would be $\dfrac{\pi}{180}$, which is why this sheet uses radians.', DEGLIM)
T(r'The sine of $1^\circ$ is about $0.01745$, so the sine of a small angle divided by its number of degrees is near $0.01745$, which is $\dfrac{\pi}{180}$, and not near $1$.', R('sin(rad(1))', '0.01745') and R('pi/180', '0.01745'))
T(r'the point needs $360$ units of angle to cover the length $2\pi$ of the circle', E('deg(2*pi)', '360'))
T(r'The velocity is then $\dfrac{\pi}{180} \cdot i$ times the position', E('2*pi/360', 'pi/180'))
T(r'$2\pi$, $\pi$ and $\dfrac{\pi}{2}$. The unit circle has the length $2\pi$, and a full turn walks all of it.', E('2*pi', 'rad(360)') and E('pi', 'rad(180)') and E('pi/2', 'rad(90)') and unit('fc#1.front') == 'A full turn, a half turn and a quarter turn in radians')
T(r'Example: radius $3$ and angle $2$ give an arc of length $6$.', E('3*2', '6'))
T(r'On the unit circle the arc has the length $2$. Stretching the circle by the factor $3$ multiplies every length by $3$: $3 \cdot 2 = 6$.', E('1*2', '2') and E('3*2', '6'))
# -- Theorem 1 and Theorem 2 --
QUARTER = r'between $0$ and $\dfrac{\pi}{2}$'
T(QUARTER, E('pi/2', 'rad(90)') and corpus.count('between $0$ and $') == corpus.count(QUARTER))
T('for 0 < θ < π/2', r'0 < \theta < \dfrac{\pi}{2}' in thm(1))
U('summary', 'sin θ < θ < tan θ', in_card(1, r'\sin\theta < \theta < \tan\theta'))
A1, A2, A3 = r'\dfrac{1}{2}\sin\theta', r'\dfrac{\theta}{2}', r'\dfrac{1}{2}\tan\theta'
T(r'Its area is $\dfrac{1}{2}\sin\theta$.', near(Csub(A1, theta='0.8'), m('1/2*1*sin(0.8)')))
T(r'The area is $\dfrac{1}{2}\tan\theta$.', near(Csub(A3, theta='0.8'), m('1/2*1*tan(0.8)')))
T(r'the arc of the sector is the fraction $\dfrac{\theta}{2\pi}$ of the whole circle', near(Csub(r'\dfrac{\theta}{2\pi}', theta='0.8'), m('0.8/(2*pi)')))
T(r'Multiplying the three numbers by $2$ gives $\sin\theta < \theta < \tan\theta$.', near(2 * Csub(A1, theta='0.8'), m('sin(0.8)')) and near(2 * Csub(A2, theta='0.8'), m('0.8')) and near(2 * Csub(A3, theta='0.8'), m('tan(0.8)')))
T(r'Their areas are $\dfrac{1}{2}\sin\theta$, $\dfrac{\theta}{2}$ and $\dfrac{1}{2}\tan\theta$, in increasing order.', all(Csub(A1, theta=t) < Csub(A2, theta=t) < Csub(A3, theta=t) for t in ('0.1', '0.8', '1.5')) and near(Csub(A2, theta='0.8'), m('pi*0.8/(2*pi)')))
T(r'The sector of that angle has the area $\dfrac{\theta}{2}$, half of the radian measure.', near(Csub(A2, theta='0.8'), m('pi*0.8/(2*pi)')))
T(r'The fraction of a full turn is $\dfrac{\theta}{2\pi}$.', near(Csub(r'\dfrac{\theta}{2\pi}', theta=m('2*pi')), 1))
HALF = near(m('cos(1.1)'), m('1 - 2*sin(1.1/2)**2')) and m('sin(1.1/2) < 1.1/2')
T(r'with both angles equal to $\dfrac{\theta}{2}$', HALF)
T(r'By Theorem 1 for the angle $\dfrac{\theta}{2}$, $\sin\dfrac{\theta}{2} < \dfrac{\theta}{2}$.', HALF)
T(r'and Theorem 1 for the angle $\dfrac{\theta}{2}$.', HALF)
T(r'As $\theta$ approaches $0$, so does $\dfrac{\theta}{2}$.', r'< \frac{\theta}{2}' in pstep(2, 4))
T(r'Given the angle $\dfrac{5\pi}{6}$ in radians.', E('deg(5*pi/6)', '150') and R('re(T(5*pi/6))', '-0.866') and E('im(T(5*pi/6))', '0.5'))
T(r'Given the angle $\theta = 0.05$ in radians. Wanted two numbers that $\sin 0.05$ lies between.', m('0.0499375 < sin(0.05) < 0.05'))
T(r'By Theorem 1, $\sin 0.05 < 0.05$.', r'Estimate $\sin 0.05$' in corpus and m('sin(0.05) < 0.05'))
T(r'$0.0499375 < \sin 0.05 < 0.05$. The two ends differ by less than $0.0001$.', E('0.05*(1 - 0.05**2/2)', '0.0499375') and m('0 < 0.05 - 0.0499375 < 0.0001'))
T(r'Example: $T(0.1) \approx 0.995 + 0.100i$, and $1 + 0.1i$ is next to it.', R('re(T(0.1))', '0.995') and R('im(T(0.1))', '0.100') and m('mod(T(0.1) - (1 + 0.1*i)) < 0.01'))
T(r'$0.03\left(1 - \dfrac{0.03^2}{2}\right) < \sin 0.03 < 0.03$. The number $0.3$ is ten times the angle.', r'\sin 0.03' in data['QUIZ']['qb'][1]['q'] and m('0.03*(1 - 0.03**2/2) < sin(0.03) < 0.03') and E('0.3', '10*0.03') and r'1 - \frac{\theta^2}{2} < \frac{\sin\theta}{\theta}' in pstep(2, 3))
# -- the velocity of a turn --
VEL = R('re(i*T(pi/3))', '-0.866') and R('im(i*T(pi/3))', '0.500')
T(r'Find the velocity of the point $T(\theta)$ at $\theta = \dfrac{\pi}{3}$.', VEL)
T(r"Given the angle $\theta = \dfrac{\pi}{3}$. Wanted $T'\left(\dfrac{\pi}{3}\right)$ in the form $a + bi$, to three decimal places.", VEL)
T(r'$0.866^2 + 0.500^2 \approx 0.75 + 0.25 = 1$', R('im(T(pi/3))', '0.866') and R('re(T(pi/3))', '0.500') and R('0.866**2', '0.75') and R('0.500**2', '0.25'))
T(r'A point moves as $f(\theta) = 3\,T(\theta)$. Find its velocity and its speed at $\theta = \pi$.', E('i*3*T(pi)', '-3*i') and E('mod(i*3*T(pi))', '3'))
T(r'Given the position $f(\theta) = 3\,T(\theta)$, on the circle of radius $3$ about $0$.', E('mod(3*T(1.3))', '3'))
T(r'On a circle of radius $3$ the point covers three units of arc for each radian, so its speed is $3$.', E('mod(i*3*T(1.3))', '3'))
T(r"$T'(0)$, $T'\left(\dfrac{\pi}{2}\right)$ and $T'(\pi)$", E('i*T(0)', 'i') and E('i*T(pi/2)', '-1') and E('i*T(pi)', '-i') and unit('fc#17.back').startswith('$i$, $-1$ and $-i$.'))
T(r'Each is $i$ times the position: $i \cdot 1$, $i \cdot i$ and $i \cdot (-1)$.', E('T(0)', '1') and E('T(pi/2)', 'i') and E('T(pi)', '-1'))
# -- sideways growth --
T(r'compare the length of the end point for $n = 4$ and for $n = 64$', '4' in SLIDER_LIST['em-n'][1] and '64' in SLIDER_LIST['em-n'][1] and m('mod((1+i/4)**4) > mod((1+i/64)**64) > 1'))
T(r'With two steps, each step multiplies the value by $1 + \dfrac{i}{2}$, and the path ends at $\left(1 + \dfrac{i}{2}\right)^{2}$.', E('(1+i/2)**2', '0.75+i'))
T(r'Use $(1 + w)^2 = 1 + 2w + w^2$ with $w = \dfrac{i}{2}$, and $i^2 = -1$.', E('1 + 2*(i/2) + (i/2)**2', '0.75+i'))
T(r'The length of $a + bi$ is $\sqrt{a^2 + b^2}$.', near(abs(Csub(r'a + bi', a=3, b=-4)), Csub(r'\sqrt{a^2 + b^2}', a=3, b=-4)), 2)
T(r'Its length is $1.25$: two steps of length $\dfrac{1}{2}$ end outside the unit circle.', E('mod((1+i/2)**2)', '1.25') and E('1/2 + 1/2', '1'))
T(r'by hand for $n = 2$', r'the path ends at $\left(1 + \dfrac{i}{2}\right)^{2}$' in corpus)
T(r'Set $\theta$ near $3.1$, close to $\pi$.', m('abs(3.1 - pi) < 0.05') and mpf(SLIDERS['cp-t'][0]) <= mpf('3.1') <= mpf(SLIDERS['cp-t'][1]))
T(r'Find how many steps bring the end point within $0.01$ of $T(\theta)$ for $\theta = 3.1$.', any(m('mod((1 + 3.1*i/%s)**%s - T(3.1)) < 0.01' % (k, k)) for k in SLIDER_LIST['cp-n'][1]) and not m('mod((1 + 3.1*i/64)**64 - T(3.1)) < 0.01'))
T(r'Take $\theta = 1$ and $n = 10$. Each of the ten factors is $1 + 0.1i$.', E('1 + i*1/10', '1 + 0.1*i'))
T(r'$10 \cdot 0.09967 \approx 0.997$. The angle falls a little short of the input $1$.', R('atan(0.1)', '0.09967') and R('10*atan(0.1)', '0.997') and m('10*atan(0.1) < 1'))
T(r'With $n = 100$ the same two calculations give the length $1.0001^{50} \approx 1.0050$ and the angle $100 \cdot \arctan 0.01 \approx 1.0000$.', E('mod(1 + i/100)**2', '1.0001') and R('mod(1 + i/100)**100', '1.0050') and R('100*atan(0.01)', '1.0000'))
LEN1, LENN = r'\sqrt{1 + \dfrac{\theta^2}{n^2}}', r'\left(1 + \dfrac{\theta^2}{n^2}\right)^{n/2}'
T('length $' + LEN1 + '$', near(Csub(LEN1, theta=2, n=10), m('mod(1 + 2*i/10)')), 1)
T('The length is $' + LEN1 + '$', near(Csub(LEN1, theta=2, n=10), m('mod(1 + 2*i/10)')), 1)
T('the length $' + LENN + '$', near(Csub(LENN, theta=2, n=10), m('mod((1 + 2*i/10)**10)')), 3)
EXPO = near(Csub(r'\dfrac{\theta^2}{n^2}', theta=3, n=7) * 7 / 2, Csub(r'\dfrac{\theta^2}{2n}', theta=3, n=7))
T(r'use $1 + x \le e^{x}$ with $x = \dfrac{\theta^2}{n^2}$', EXPO)
T(r'the exponent $\dfrac{\theta^2}{2n}$ approaches $0$', EXPO)
T(r'to the input $\dfrac{\pi}{2}$ in two steps', E('(pi/2)/2', 'pi/4'))
T(r'Given the input $\theta = \dfrac{\pi}{2}$ and $n = 2$ steps.', E('(pi/2)/2', 'pi/4') and R('re((1 + i*pi/4)**2)', '0.383') and R('im((1 + i*pi/4)**2)', '1.571'))
T(r'Wanted the end point of the two steps, and $f\left(\dfrac{\pi}{2}\right)$.', E('T(pi/2)', 'i'))
T(r'each step multiplies the value by $1 + \dfrac{\pi}{4}\,i$', E('(pi/2)/2', 'pi/4') and R('pi/4', '0.785'))
T(r'The two steps end at the length $1.617$, far outside the circle.', R('mod((1 + i*pi/4)**2)', '1.617'))
T(r"A function has $f' = i f$ and $f(0) = 3i$. Find $f\left(\dfrac{\pi}{2}\right)$.", E('3*i*T(pi/2)', '-3'))
T(r"Given the rule $f' = i f$ and the starting value $C = 3i$. Wanted the value of $f$ at the input $\dfrac{\pi}{2}$.", E('3*i*T(pi/2)', '-3'))
T(r'The point starts at $3i$, on the circle of radius $3$, and a quarter turn takes it to $-3$.', E('mod(3*i)', '3') and E('i*3*i', '-3'))
T(r'The squared length of $f$ is $u^2 + v^2$.', near(abs(Csub(r'u + vi', u=3, v=-4)) ** 2, Csub(r'u^2 + v^2', u=3, v=-4)))
T(r'Example with $\theta = 1$: four steps end at $0.629 + 0.938i$', R('re((1+i/4)**4)', '0.629') and R('im((1+i/4)**4)', '0.938'))
path4 = re.search(r'<polyline points="108,124 ([^"]*)" fill="none" stroke="#21442B"', src['summary.html'])
U('summary', 'n = 4', path4 is not None and len(path4.group(1).split()) == 4 and path4.group(1).split()[-1] == '%s,%s' % (rnd(30 + 78 * m('re((1+i/4)**4)'), 1), rnd(124 - 78 * m('im((1+i/4)**4)'), 1)))
T(r"Example: $f' = i f$ and $f(0) = 2$ give $f(\pi) = 2\,T(\pi) = -2$.", E('2*T(pi)', '-2'))
# -- the roads meet --
T(r'The slider sets the input $\theta$ in steps of $\dfrac{\pi}{12}$.', 'j * Math.PI / 12' in js and SLIDERS['ef-t'][:3] == ('0', '24', '1'))
T(r'with $n = 1000$. The readout gives both as numbers.', 'var ef = { n: 1000 }' in js)
U('tab4', 'Use 100,000 steps', 'ef.n === 1000 ? 100000 : 1000' in js and "'Use 100,000 steps'" in js)
T(r'As $\theta$ runs from $0$ to $2\pi$, how do the two answers compare?', E('%s*pi/12' % SLIDERS['ef-t'][1], '2*pi') and SLIDERS['ef-t'][0] == '0')
T(r'Read the two answers at $\theta = \dfrac{\pi}{2}$, $\pi$ and $2\pi$.', E('6*pi/12', 'pi/2') and E('12*pi/12', 'pi') and E('24*pi/12', '2*pi') and int(SLIDERS['ef-t'][1]) >= 24)
T(r'The product is $i$, the point at the angle $\dfrac{\pi}{2}$.', E('arg(i)', 'pi/2'))
T(r'Given the exponent $i\theta$ with $\theta = \dfrac{2\pi}{3}$.', E('deg(2*pi/3)', '120') and E('(2*pi/3)/(2*pi)', '1/3') and E('re(exp(i*2*pi/3))', '-0.5') and R('im(exp(i*2*pi/3))', '0.866'))
T(r'$r = \sqrt{(-1)^2 + 1^2}$', E('mod(-1+i)**2', '(-1)**2 + 1**2'))
T(r'Multiply $2e^{i\pi/6}$ by $3e^{i\pi/3}$.', E('2*exp(i*pi/6)*3*exp(i*pi/3)', '6*i'))
T(r'needs four multiplications and the value of $\sqrt{3}$', E('2*exp(i*pi/6)', 'sqrt(3) + i') and E('3*exp(i*pi/3)', '(3 + 3*sqrt(3)*i)/2'))
T(r'$e^{i\pi}$ is $-1$, not $-\pi$ and not about $23.14$, which is $e^{\pi}$.', E('exp(i*pi)', '-1') and R('exp(pi)', '23.14'))
T(r'Angles that differ by $2\pi$ name the same point', near(m('exp(i*(0.7 + 2*pi))'), m('exp(i*0.7)')))
# -- powers and spirals --
T(r'Let $z = e^{i\pi/6}$. Which power of $z$ is the first to equal $-1$?', m('first(lambda n: same(exp(i*pi/6)**n, -1))') == 6)
U('tab5', '$z^3$', E('exp(i*pi/6)**3', 'i'))
U('tab5', '$z^6$', E('exp(i*pi/6)**6', '-1'))
U('tab5', '$z^{12}$', E('exp(i*pi/6)**12', '1'))
T(r'Leave $r = 1$ and $\theta = \dfrac{\pi}{6}$, and raise $n$ one notch at a time.', SLIDERS['dm-r'][3] == '1' and E('%s*pi/12' % SLIDERS['dm-t'][3], 'pi/6') and 'k * j * Math.PI / 12' in js)
T(r'Set $r = 1.1$ and then $r = 0.9$: what path do the powers follow?', SLIDERS['dm-r'][0] == '0.9' and SLIDERS['dm-r'][1] == '1.1')
T(r'Then set $\theta = \dfrac{\pi}{2}$ and compare with the cycle of four from Sheet 2.', E('exp(i*pi/2)', 'i') and E('i**4', '1') and int(SLIDERS['dm-t'][1]) >= 6)
T(r'Multiplying by $e^{i\pi/6}$ adds $\dfrac{\pi}{6}$ to the angle and keeps the length.', E('arg(exp(i*pi/6))', 'pi/6') and E('mod(exp(i*pi/6))', '1'))
T(r'Three angles of $\dfrac{\pi}{6}$ add to $\dfrac{\pi}{2}$', E('3*pi/6', 'pi/2'))
T(r'Six angles of $\dfrac{\pi}{6}$ add to $\pi$', E('6*pi/6', 'pi'))
zc = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="34" fill="none"', src['summary.html'])
z3 = re.search(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>z<tspan[^>]*>3</tspan>', src['summary.html'])
z6 = re.search(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>z<tspan[^>]*>6</tspan>', src['summary.html'])
U('summary', 'z3', zc is not None and z3 is not None and E('exp(i*pi/6)**3', 'i') and z3.group(1) == zc.group(1) and mpf(z3.group(2)) < mpf(zc.group(2)) - 34)
U('summary', 'z6', zc is not None and z6 is not None and E('exp(i*pi/6)**6', '-1') and mpf(z6.group(1)) < mpf(zc.group(1)) - 34 and abs(mpf(z6.group(2)) - mpf(zc.group(2))) < 6)
DOUBLE = r'Take $n = 2$ in Theorem 7 and multiply out the left side:' in corpus and 'These are the double-angle formulas.' in corpus and near(m('T(0.7)**2'), m('cos(1.4) + i*sin(1.4)'))
T(r'Check the case $n = 2$ with numbers.', near(m('T(pi/6)**2'), m('T(2*pi/6)')))
U('tab5', r'$2 \cdot \dfrac{1}{2} \cdot \dfrac{\sqrt{3}}{2}$.', E('2*sin(pi/6)*cos(pi/6)', 'sin(pi/3)') and E('sin(pi/6)', '1/2') and E('cos(pi/6)', 'sqrt(3)/2'))
T(r'The square of the point at the angle $\dfrac{\pi}{6}$ is the point at the angle $\dfrac{\pi}{3}$.', E('T(pi/6)**2', 'T(pi/3)'))
T(r'Take $n = 2$ in Theorem 7 and multiply out the left side:', DOUBLE)
T(r'With $n = 3$ the same step gives', near(m('T(0.7)**3'), m('cos(3*0.7) + i*sin(3*0.7)')) and near(m('cos(3*0.7)'), m('cos(0.7)**3 - 3*cos(0.7)*sin(0.7)**2')))
T(r'The case $n = 2$ gives the double-angle formulas.', DOUBLE)
T(r'The double-angle formulas from Theorem 7 with $n = 2$', DOUBLE)
T(r'They are the real part and the imaginary part of $(\cos\theta + i\sin\theta)^2$.', near(m('re(T(0.7)**2)'), m('cos(1.4)')) and near(m('im(T(0.7)**2)'), m('sin(1.4)')))
T(r'Take $a = 0.1$ and $b = 1$. What path does the point follow as $t$ grows?', SLIDERS['sp-a'][3] == '0.1' and SLIDERS['sp-b'][3] == '1')
T(r'Then compare $a = 0.1$ with $a = -0.1$, and $b = 1$ with $b = -1$.', mpf(SLIDERS['sp-a'][0]) <= mpf('-0.1') and mpf(SLIDERS['sp-a'][1]) >= mpf('0.1') and mpf(SLIDERS['sp-b'][0]) <= -1 and mpf(SLIDERS['sp-b'][1]) >= 1)
POW8 = E('(1+i)**8', '16')
T(r'Find $(1 + i)^8$.', POW8)
T(r'Given the number $1 + i$ and the exponent $8$.', POW8)
T(r'use it to find a power such as $(1 + i)^8$', r'Find $(1 + i)^8$.' in corpus)
T(r'Given the exponent $1 + \dfrac{\pi}{2}\,i$.', E('exp(1 + i*pi/2)', 'e*i'))
T(r'The imaginary part of the exponent is $\dfrac{\pi}{2}$, a quarter turn.', E('im(1 + i*pi/2)', 'pi/2'))
SPIRAL = R('mod(2*exp((-0.2+3*i)*5))', '0.736') and E('3*5', '15')
T(r"A point moves by the rule $f' = (-0.2 + 3i)\,f$ and starts at $f(0) = 2$. Find its distance from $0$ at the time $t = 5$", SPIRAL)
T(r'Given $k = -0.2 + 3i$ and $C = 2$. Wanted the length of $f(5)$ and the angle that the point has turned through.', SPIRAL)
T(r'The point has made two full turns and is in its third, and it has moved in from the distance $2$ to about $0.736$.', m('2 < 15/(2*pi) < 3') and R('2*exp(-0.2*5)', '0.736') and E('mod(2*exp((-0.2+3*i)*0))', '2'))
# -- quizzes, drill, flashcards, quick practice --
T(r'The answer $0$ comes from $1^6 + i^6 = 1 - 1$', r'(1 + i)^6' in data['QUIZ']['qb'][8]['q'] and E('1**6 + i**6', '0'))
T(r'$\sqrt{3} + i$ has the length $2$ and the angle $\dfrac{\pi}{6}$. By Theorem 7 the cube has the length $2^3 = 8$ and the angle $\dfrac{\pi}{2}$, so it is $8i$.', E('(sqrt(3)+i)**3', '8*i') and E('3*pi/6', 'pi/2') and r'^{3}' in data['DRILL'][17]['q'])
T(r'The number $\dfrac{\sqrt{3}}{2} + \dfrac{1}{2}\,i$ swaps the cosine and the sine: it is $e^{i\pi/6}$. The number $\dfrac{1}{2} - \dfrac{\sqrt{3}}{2}\,i$ is $e^{-i\pi/3}$.', E('sqrt(3)/2 + i/2', 'exp(i*pi/6)') and E('1/2 - sqrt(3)/2*i', 'exp(-i*pi/3)'))
QP = set(rnd(mp.cos(k * mp.pi / d), 3) for d in (2, 3) for k in range(12)) == set(['0.000', '0.500', '-0.500', '1.000', '-1.000']) and re.findall(r"f: '([^']*)'", js) == ['π/2', 'π', '3π/2', 'π/3', '2π/3', '4π/3', '5π/3'] and 'randInt(1, 6)' in js
T(r'whose angle is a multiple of $\dfrac{\pi}{2}$ or of $\dfrac{\pi}{3}$. Enter its real part, $r\cos\theta$. The cosine of such an angle is $0$, $\dfrac{1}{2}$, $-\dfrac{1}{2}$, $1$ or $-1$. A fraction such as 3/2 is accepted.', QP and E('3*cos(pi/3)', '3/2'))
T(r'a negative number such as -3, a decimal such as 2.25 or a fraction such as 9/4', E('2.25', '9/4'))
# -- steps, tabs and small examples named in a sentence --
T(r'By step 1 each region lies inside the next and leaves a part of it uncovered.', pstep(1, 1).startswith('The three regions.'))
T(r'With step 1:', pstep(2, 1).startswith('Divide Theorem 1 by the arc.') and r'\dfrac{\sin\theta}{\theta} < 1' in pstep(2, 1))
T(r'Divide Theorem 1 by the arc.', in_card(1, r'\sin\theta < \theta < \tan\theta'))
T(r'by Theorem 1 and the proof of Theorem 2', in_card(1, r'\sin\theta < \theta < \tan\theta') and r'1 - \frac{\theta^2}{2} < \frac{\sin\theta}{\theta}' in proof(2))
T(r'The right sides approach $1$ and $0$ by steps 3 and 4.', pstep(2, 3).startswith('The first limit.') and pstep(2, 4).startswith('The second limit.'))
T(r'The signs match the location found in step 1:', r'Locate the point. $\dfrac{5\pi}{6} \cdot \dfrac{180}{\pi} = 150$' in corpus and m('re(T(5*pi/6)) < 0 < im(T(5*pi/6))'))
T(r'From tab 1 on they are in radians.', home('radian') == 1 and r'^\circ' not in ' '.join(u for lab, u in units if lab.startswith(('tab3', 'tab5'))), 2)
T(r'set to radians from tab 1 on', home('radian') == 1)
T(r'Tab 1 prepares it by choosing the unit for the angle', home('radian') == 1 and thm_tab(2) == 1)
T(r'Take $\theta = 1$ and find the three areas.', R('1/2*sin(1)', '0.421') and R('1/2*tan(1)', '0.779') and E('pi*1/(2*pi)', '0.5'))
T(r'The powers of $i$ repeat in the cycle $1$, $i$, $-1$, $-i$ (Sheet 2, Theorem 2)', all(E('i**%d' % k, v) for k, v in ((0, '1'), (1, 'i'), (2, '-1'), (3, '-i'), (4, '1'))) and sheet_tab(2, 2) in (2, None))
T(r'$i$, $-1$, $-i$ and $1$. A quarter turn, a half turn, three quarter turns and a full turn from $1$.', unit('fc#33.front') == r'$e^{i\pi/2}$, $e^{i\pi}$, $e^{3\pi i/2}$ and $e^{2\pi i}$' and E('exp(i*pi/2)', 'i') and E('exp(i*pi)', '-1') and E('exp(3*pi*i/2)', '-i') and E('exp(2*pi*i)', '1'))
T(r'follows the rule in $n$ equal steps up to the input $1$, so each step multiplies the value by $1 + \dfrac{k}{n}$', near(Csub(r'1 + \dfrac{k}{n}', k=3, n=8), m('1 + 3*(1/8)')))
T(r'the length of the end point approaches $1$ and its angle approaches $1$, the input. The end point approaches the point of the unit circle at the angle $1$:', R('mod((1 + i/100)**100)', '1.0050') and R('100*atan(0.01)', '1.0000'))
T(r'so $z^3 = e^{i\pi/2} = i$ and $k = 1$.', E('exp(i*pi/6)**3', 'i') and E('1*i', 'i'))
T(r'so $z^6 = e^{i\pi} = -1$.', E('exp(i*pi/6)**6', '-1'))
T(r'The figure marks $z$, $z^2$, $z^3$ and so on up to $z^n$', SLIDERS['dm-n'][0] == '1' and int(SLIDERS['dm-n'][1]) >= 3)
T(r'The formula then holds for $1$, so for $2$, so for $3$, and so on through every whole number.', E('1+1', '2') and E('2+1', '3'))
T(r'with $m = 1, 2, 3, \ldots$ in turn', near(m('(i*0.7)**3/fact(3)'), m('(i*0.7)**2/fact(2)') * m('i*0.7/3')) and near(m('(i*0.7)**2/fact(2)'), m('i*0.7') * m('i*0.7/2')))
U('practice', 'Correct: 0 of 0', 'qp = { r: 0, j: -1, right: 0, total: 0' in js)
# -- small standard forms in which a lone 0 or 1 could change unnoticed --
Z('every difference quotient on the sheet subtracts 1 on top', all(a == '1' for a in re.findall(r'(?:\\cos\s?\\?\w+|T\(\\?\w+\)|a\^\{?h\}?) - (\d+)\}\{', corpus)) and all(a == '1' for a in re.findall(r'(\d+) - \\cos', corpus)))
# -- signs and letters in the standard forms of the sheet --
MINUS = re.compile(r'\\cos[^$+]*? - i\\?,?\s?\\sin')
Z('cos - i sin stands only where the angle is -theta', all(('(-\\theta)' in u or 'e^{-i' in u or '.opts[' in lab) for lab, u in units if MINUS.search(u)))
Z('T(-theta) and e^(-i theta) are written with cos - i sin', all(MINUS.search(u) for lab, u in units if re.search(r'T\(-\\theta\) = \\cos|e\^\{-i\\theta\} &?= \\cos', u)) and sum(1 for lab, u in units if MINUS.search(u)) == 6)
Z('every compounding factor is 1 plus a fraction', all(a == '+' for a in re.findall(r'1 ([+-]) \\d?frac\{(?:i\\theta|i|k|kx|1|k\\theta|\\theta|i\\pi|2\\pi i|\\pi)\}\{(?:n|2|4|2n)\}', corpus)) and all(a == '+' for a in re.findall(r'\$1 ([+-]) kh', corpus)))
Z('every difference quotient subtracts', all(a == '-' for a in re.findall(r'(?:\\cos\s?\\?\w+|T\(\\?\w+\)|a\^\{?h\}?) ([+-]) 1\}\{', corpus)) and all(x == ('+', '-') for x in re.findall(r'T\(\\theta ([+-]) h\) ([+-]) T\(\\theta\)', corpus))
  and all(x == ('+', '-') for x in re.findall(r'f\(x ([+-]) h\) ([+-]) f\(x\)', corpus)) and all(a == '-' for a in re.findall(r'1 ([+-]) \\cos', corpus)))
Z('the induction goes from n to n + 1', all(x == '+' for pair in re.findall(r'P\(n ([+-]) 1\)|\$n ([+-]) 1\$', corpus) for x in pair if x))
Z('a complex function is written u + iv, a length as the root of a sum of squares', all(a == '+' for a in re.findall(r"u'?(?:\(\\theta\))? ([+-]) i\\?,?\s?v", corpus)) and all(a == '+' for a in re.findall(r'\\sqrt\{[au]\^2 ([+-]) [bv]\^2\}', corpus)))
Z('the sum for e^x has plus signs only', all(x == ('+', '+', '+', '+') for x in re.findall(r'1 ([+-]) x ([+-]) \\d?frac\{x\^2\}\{2!\} ([+-]) \\d?frac\{x\^3\}\{3!\} ([+-]) \\cdots', corpus)))
PHI = re.compile(r'\\theta [+-] \\varphi|\$\\theta\$, \$\\varphi\$|\$\\theta\$ and \$\\varphi\$|e\^\{i\\theta\} \\cdot (?:s\\,)?e\^\{i\\varphi\}')
Z('the letter phi stands only beside theta, as a second angle', all(PHI.search(u) for lab, u in units if '\\varphi' in u))
T(r'$b^{t + d} = b^{t} \cdot b^{d}$', near(Csub(r'b^{t + d}', b=2, t=3, d=5), Csub(r'b^{t} \cdot b^{d}', b=2, t=3, d=5)))
T(r"The product rule: $(fg)' = f'g + fg'$.", E('5*2**4', '(2*2)*2**3 + 2**2*(3*2**2)'))
T(r'At the time $t = 2$ the exponent is $0.2 + 2i$.', E('(%s + %s*i)*2' % (SLIDERS['sp-a'][3], SLIDERS['sp-b'][3]), '0.2+2*i'))
T(r'which rules out $\sin\theta + i\cos\theta$, whose value there is $i$', E('sin(0) + i*cos(0)', 'i') and r'$e^{i\theta} = \sin\theta + i\cos\theta$' in data['QUIZ']['qa'][7]['opts'])
T(r'The number $\cos\theta - i\sin\theta$ is $e^{-i\theta}$', near(m('cos(0.7) - i*sin(0.7)'), m('exp(-i*0.7)')) and r'$e^{i\theta} = \cos\theta - i\sin\theta$' in data['QUIZ']['qa'][7]['opts'])
T(r'The sum $\cos\theta + \sin\theta$ is a real number', r'As the sum $\cos\theta + \sin\theta$' in data['QUIZ']['qa'][6]['opts'])
T(r'Replacing $i^2$ by $+1$ gives $1.25 + i$. The point $1 + i$ is the end of a single step of length $1$. The answer $0.75 + 0.5i$ leaves out the factor $2$ of the middle term.',
  E('1 + i + 1/4', '1.25+i') and E('1 + i*1', '1+i') and E('1 + i/2 + (i/2)**2', '0.75+0.5*i') and data['QUIZ']['qb'][4]['opts'] == ['$0.75 + i$', '$1.25 + i$', '$1 + i$', '$0.75 + 0.5i$'])
T(r'The number $1 + i\theta$ is the product for $n = 1$.', near(Csub(r'\left(1 + \dfrac{i\theta}{n}\right)^{n}', theta='0.7', n=1), m('1 + i*0.7')) and '$1 + i\\theta$' in data['QUIZ']['qa'][5]['opts'])
T(r'is the limit of $\left(1 + \dfrac{\theta}{n}\right)^{n}$, without the $i$', m('abs((1 + 0.7/1000000)**1000000 - exp(0.7)) < 0.00001'))
T(r'$rs\,e^{i(\theta + \varphi)}$. Example:', E('2*exp(i*0.3)*3*exp(i*0.5)', '2*3*exp(i*(0.3+0.5))'))
SMALL = m('mod(T(0.01) - (1 + 0.01*i)) < 0.0001')
T(r'For a small angle, $T(\theta)$ is close to $1 + i\theta$', SMALL, 2)
T(r'Close to $1 + i\theta$. Example: $T(0.1) \approx 0.995 + 0.100i$.', SMALL and R('re(T(0.1))', '0.995') and R('im(T(0.1))', '0.100'))
KEEP = E('i*3*T(0.7)*T(-0.7) + 3*T(0.7)*(-i*T(-0.7))', '0')
T(r"By the product rule, $g'(\theta) = f'(\theta)\,T(-\theta) + f(\theta) \cdot \bigl(-i\,T(-\theta)\bigr)$.", KEEP)
T(r"Since $f' = i f$, this is $i\,f(\theta)\,T(-\theta) - i\,f(\theta)\,T(-\theta) = 0$.", KEEP)
POLAR = near(Csub(r'e^{a}(\cos b + i\sin b)', a='0.3', b='1.1'), m('exp(0.3 + 1.1*i)'))
T(r'$e^{a}(\cos b + i\sin b)$: the number of length $e^{a}$ at the angle $b$.', POLAR)
T(r'$e^{a + bi} = e^{a}(\cos b + i\sin b)$. The length is $e^{a}$ and the angle is $b$.', POLAR)
T(r'The second factor is $\cos(bt) + i\sin(bt)$.', near(Csub(r'\cos(bt) + i\sin(bt)', b='1.1', t='0.6'), m('exp(i*1.1*0.6)')))
Z('each infinite sum starts with the term 1', all((a or b) == '1' for a, b in re.findall(r'(\d+) [+-] (?:x|i\\theta) [+-] \\d?frac\{[^{}]*\}\{2!\}|(\d+) - \\d?frac\{[^{}]*\}\{2!\}', corpus)))
Z('every sum "number + fraction" on the sheet starts with 1, as in the factor 1 + i theta / n', all(a == '1' for a in re.findall(r'(\d+(?:\.\d+)?) \+ \\d?frac\{', corpus)))
Z('every starting value is given at the input 0', all(a == '0' for a in re.findall(r"f\((\d+)\) = (?:C|i|\d+i?)\$", corpus)) and len(re.findall(r"f\(0\) = (?:C|i|\d+i?)\$", corpus)) >= 30)
Z('the induction speaks of P(1), P(n) and P(n + 1) only', set(re.findall(r'P\((?:n \+ )?(\d+)\)', corpus)) == set(['1']))
'''

# ───────────────────────── 5b. facts stated in words ─────────────────────────
# Many numbers on this sheet are stated in a sentence and not in an equation: "$\dfrac{\pi}{3}$ radians is $60^\circ$",
# "$\sqrt{3} + i$ has the length $2$ and the angle $\dfrac{\pi}{6}$", "the imaginary part of $T(\pi/6)$ is ...",
# "$2\pi$ is a full turn". Each pattern below reads such a sentence and recomputes it. A sentence with a letter left in
# it is not read here (the identities do that). Angles are in radians; a degree sign is the factor pi/180.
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
    """(value, decimals) when the formula is one printed number."""
    sides = tex_sides(tex)
    if not sides or len(sides) != 1: return None
    try: sv = side_value(sides[0])
    except SyntaxError: return None
    return (sv[1], sv[2]) if sv is not None and sv[0] == 'lit' else None
def near(a, b):
    return abs(mp.mpmathify(a) - mp.mpmathify(b)) <= mpf(10) ** -25 * max(1, abs(b))
def same_angle(a, b):
    d = (mp.mpmathify(a) - mp.mpmathify(b)) % (2 * mp.pi)
    return min(d, 2 * mp.pi - d) < mpf(10) ** -20
def angle_fits(x, tex, about=False):
    """Is the printed angle the angle of x? A decimal is read as a rounding."""
    lit = tex_lit(tex)
    if lit and (lit[1] > 0 or about): return rounds_to(arg_rad(x), lit[0] % (2 * mp.pi), lit[1])
    v = tex_value(tex, 0)
    return None if v is None or not is_real(v) else same_angle(arg_rad(x), v)
def length_fits(x, tex):
    lit = tex_lit(tex)
    if lit and lit[1] > 0: return rounds_to(abs(x), lit[0], lit[1])
    v = tex_value(tex, 0)
    return None if v is None else near(abs(x), v)

PART_PHRASE = re.compile(r'(?:[Tt]he|[Ii]ts) (real|imaginary) part is \$([^$]+)\$')
LISTS = re.compile(r'((?:\$[^$]+\$, )*\$[^$]+\$ and \$[^$]+\$) (?:are|is) (?:the points? )?((?:\$[^$]+\$, )*\$[^$]+\$ and \$[^$]+\$)')
TURN_SIZE = {'quarter turn': mp.pi / 2, 'half turn': mp.pi, 'full turn': 2 * mp.pi}
def check_facts(units, src, F):
    n = 0
    for lab, u in units:
        if WRONG_OPTION.match(lab): continue
        def bad(what, lab=lab): F('%s: %s' % (lab, what))
        j = CUT_JOIN.sub(' ', u)
        # "$\dfrac{\pi}{3}$ radians is $60^\circ$"
        for mm in re.finditer(r'\$([^$]+)\$ radians (?:is|are) \$([^$]+\^\\circ)\$', j):
            a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
            if a is None or b is None: continue
            n += 1
            if not near(a, b): bad('"%s": the two angles are not the same' % mm.group(0))
        # "$\pi$ radians is a half turn", "$2\pi$ is a full turn", "$3\pi$ is a full turn and a half turn", "a full turn, $2\pi$, at"
        for mm in re.finditer(r'\$([^$]+)\$ (?:radians )?is a (quarter turn|half turn|full turn)(?: and a (quarter turn|half turn|full turn))?(?! away)|(?:[Aa]|one) (quarter turn|half turn|full turn), \$([^$]+)\$', j):
            v = tex_value(mm.group(1) or mm.group(5)); name = mm.group(2) or mm.group(4)
            if v is None: continue
            size = TURN_SIZE[name] + (TURN_SIZE[mm.group(3)] if mm.group(3) else 0)
            n += 1
            if not (near(v, size) or near(v, turn(size))): bad('"%s": that turn is %s radians, the number %s' % (mm.group(0), mp.nstr(size, 8), show(turn(size))))
        # "a full turn is $2\pi$ radians", "$\dfrac{\pi}{2}$, a quarter turn"
        for mm in re.finditer(r'[Aa] (quarter turn|half turn|full turn) is \$([^$]+)\$|\$([^$]+)\$, a (quarter turn|half turn|full turn)\b', j):
            v = tex_value(mm.group(2) or mm.group(3), 0); name = mm.group(1) or mm.group(4)
            if v is None: continue
            n += 1
            if not (near(v, TURN_SIZE[name]) or near(v, turn(TURN_SIZE[name]))): bad('"%s": that turn is %s radians, the number %s' % (mm.group(0), mp.nstr(TURN_SIZE[name], 8), show(turn(TURN_SIZE[name]))))
        # "The unit circle has the length $2\pi$", "the length $2\pi$ of the circle"
        for mm in re.finditer(r'(?<!of )[Tt]he (?:unit|whole) circle has the length \$([^$]+)\$|the length \$([^$]+)\$ of the circle', j):
            v = tex_value(mm.group(1) or mm.group(2), 0)
            if v is None: continue
            n += 1
            if not near(v, 2 * mp.pi): bad('"%s": the unit circle has the length 2 pi' % mm.group(0))
        # "The number $\dfrac{1}{2} - \dfrac{\sqrt{3}}{2}\,i$ is $e^{-i\pi/3}$"
        for mm in re.finditer(r'The number \$([^$]+)\$ (?:swaps the cosine and the sine: it )?is \$([^$]+)\$', j):
            a, b = tex_value(mm.group(1), 0), tex_value(mm.group(2), 0)
            if a is None or b is None: continue
            n += 1
            if not near(a, b): bad('"%s": the two numbers are not the same' % mm.group(0)[:80])
        # "$\dfrac{2\pi}{3}$ is $120^\circ$"
        for mm in re.finditer(r'\$([^$]+)\$ is \$(\d+\^\\circ)\$', j):
            a, b = tex_value(mm.group(1)), tex_value(mm.group(2))
            if a is None or b is None: continue
            n += 1
            if not near(a, b): bad('"%s": the two angles are not the same' % mm.group(0))
        # "$\sqrt{3} + i$ has the length $2$ and the angle $\dfrac{\pi}{6}$"
        for mm in re.finditer(r'\$([^$]+)\$,? (?:has|with) (?:the )?length \$([^$]+)\$(?: and (?:the )?angle \$([^$]+)\$)?', j):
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
                    if not ok: bad('"%s": the angle is %s radians' % (mm.group(0)[:70], mp.nstr(arg_rad(x), 8)))
        # "the angle of $1 + i$ is $\dfrac{\pi}{4}$", "The point $8i$ is at the angle $\dfrac{\pi}{2}$", "$-8$ is at the angle $\pi$"
        for mm in re.finditer(r'angle of \$([^$]+)\$ is (about )?\$([^$]+)\$|\$([^$]+)\$ (?:has|is at) the angle \$([^$]+)\$', j):
            x = tex_value(mm.group(1) or mm.group(4))
            if x is None or abs(x) == 0: continue
            ok = angle_fits(x, mm.group(3) or mm.group(5), about=bool(mm.group(2)))
            if ok is None: continue
            n += 1
            if not ok: bad('"%s": the angle is %s radians' % (mm.group(0), mp.nstr(arg_rad(x), 8)))
        # "The real part is $3$" right after the number it speaks of; "the imaginary part of $T(\pi/6)$ is $\sin\dfrac{\pi}{6} = 0.5$"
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
        # "the powers ... are $i$, $-1$ and $-i$"; "$a$, $b$ and $c$ are $x$, $y$ and $z$"
        for mm in LISTS.finditer(j):
            a, b = re.findall(r'\$([^$]+)\$', mm.group(1)), re.findall(r'\$([^$]+)\$', mm.group(2))
            if len(a) != len(b): continue
            for x, y in zip(a, b):
                vx, vy = tex_value(x), tex_value(y)
                if vx is None or vy is None: break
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
        steps = [(int(mm.group(1)), OTHER_SHEET.sub(' ', re.sub(r'[Ss]teps? \d+ of the proof of Theorem \d+', ' ', clean(mm.group(2)))))
                 for mm in re.finditer(r'<div class="derivation-step"><div class="step-num">(\d+)</div><div class="step-body">(.*?)</div></div>', text, flags=re.S)]
        for pos, (k, body) in enumerate(steps):
            last = k
            for k2, _ in steps[pos + 1:]:
                if k2 <= last: break
                last = k2
            for c in re.finditer(r'\b[Ss]teps? (\d+)((?:(?:,| and| to) \d+)*)', body):
                cited_steps = [int(c.group(1))] + [int(x) for x in re.findall(r'\d+', c.group(2))]
                n += 1
                if k == 0:                                   # the plan names steps that follow it
                    if any(not 1 <= st_ <= last for st_ in cited_steps) or cited_steps != sorted(set(cited_steps)): F('%s: the plan of a proof names step(s) %r, and the proof has the steps 1 to %d' % (part, cited_steps, last))
                elif any(st_ >= k for st_ in cited_steps) or cited_steps != sorted(set(cited_steps)): F('%s: step %d cites step(s) %r, which do not all come before it' % (part, k, cited_steps))
    return n

# ───────────────────────── 5c. a second reading of each question ─────────────────────────
# The keys (ASK_KEY, DRILL_KEY, QUIZ_KEY) were typed from the questions. Here the question itself is read: a prompt of a
# common form ("Enter the real part of $e^{2\pi i/3}$", "A function has $f' = i f$ and $f(0) = 2$. Enter $f(\pi)$",
# "Enter the slope of the curve $y = \sin x$ at ...") is worked out from its own words and formulas, and the result
# must be the key's. A changed sign or a swapped word in a prompt shows up here. A prompt of another form is left to its key.
FM = r'\$([^$]+)\$'
COUNT_WORD = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'ten': 10}
def polar_pair(q):
    r"""z and w from "$z$ has length $2$ and angle $40^\circ$. $w$ has length $3$ and angle $50^\circ$." """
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
        elif ch in '+-' and depth == 0 and k > 0 and t[:k].strip() and t[:k].rstrip()[-1] not in '=(,^{': return True
    return False
def slope_at(fn, x):
    """The derivative of a function at x, from a difference quotient with a step of 10^-20 (the error is far below the comparison)."""
    h = mpf(10) ** -20
    return (fn(x + h) - fn(x - h)) / (2 * h)
def snap(v):
    """A value from a difference quotient, cleared of its error of about 10^-40."""
    v = mp.mpmathify(v)
    r_ = lambda x: mp.nint(x * mpf(10) ** 30) / mpf(10) ** 30
    return tidy(mp.mpc(r_(mp.re(v)), r_(mp.im(v))))
def sub_value(tex, **vals):
    """The value of a formula with numbers put in for its letters, or None."""
    try:
        r = Reader(tokenize(tex), env=lambda name: mp.mpmathify(vals[name]))
        v = r.expr()
        return tidy(v) if r.peek() is None else None
    except (Uneval, SyntaxError, KeyError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError): return None
def read_prompt(q):
    """The answer a prompt asks for, worked out from the prompt alone: a number, True or False, or None when the prompt
    is not of a form read here."""
    part = lambda y, w: mp.re(y) if w == 'real' else mp.im(y)
    q = re.sub(r'\\(?:left|right)(?![a-zA-Z])', '', q)
    # the velocity of the turning point: T'(angle), from the difference quotient of T
    mm = re.search(r"(?:the (real|imaginary) part of |What is )\$T'\(([^$]*)\)\$", q)
    if mm:
        x = tex_value(mm.group(2))
        if x is None or not is_real(x): return None
        v = snap(slope_at(turn, x))
        return part(v, mm.group(1)) if mm.group(1) else v
    # a rule and a starting value: f' = k f, f(0) = C gives f(t) = C e^{kt}
    mm = re.search(r"A function has \$f' = ([^$]*?)(?:\\,)?\s*f\$ and \$f\(0\) = ([^$]+)\$\. (?:Enter|What is) (the (?:real|imaginary) part of |the length of |the angle of |the smallest time \$t > 0\$ with )?\$f\(([^$]*)\)( = 1)?\$", q)
    if mm:
        k, C0 = tex_value(mm.group(1)), tex_value(mm.group(2))
        if k is None or C0 is None: return None
        if mm.group(3) and mm.group(3).startswith('the smallest time'):
            if not (mm.group(5) and near(C0, 1) and abs(mp.re(k)) < mpf(10) ** -30 and mp.im(k) != 0): return None
            return 2 * mp.pi / abs(mp.im(k))
        t = tex_value(mm.group(4))
        if t is None: return None
        v = tidy(C0 * mp.exp(k * t)); how = (mm.group(3) or '').strip()
        return v if not how else abs(v) if 'length' in how else arg_rad(v) if 'angle' in how else part(v, 'real' if 'real' in how else 'imaginary')
    mm = re.search(r"Follow the rule \$f' = i f\$ from \$f\(0\) = ([^$]+)\$ to the input " + FM + r' in (two|three|four) steps\. Where does the path end\?', q)
    if mm:
        C0, x = tex_value(mm.group(1)), tex_value(mm.group(2)); n_ = COUNT_WORD[mm.group(3)]
        return None if C0 is None or x is None else C0 * (1 + I * x / n_) ** n_
    # compounding with an imaginary rate: (1 + x/n)^n approaches e^x
    mm = re.search(r'As \$n\$ grows, \$\(1 \+ \\dfrac\{([^{}]*)\}\{(\d*)n\}\)\^\{n\}\$ approaches a (real number\. Enter it|number of the form \$ki\$\. Enter \$k\$)', q)
    if mm:
        x = tex_value(mm.group(1))
        if x is None: return None
        v = tidy(mp.exp(x / (int(mm.group(2)) if mm.group(2) else 1)))
        if mm.group(3).startswith('real'): return v if is_real(v) else 'the limit is %s, which is not a real number' % show(v)
        return mp.im(v) if abs(mp.re(v)) < mpf(10) ** -30 else 'the limit is %s, which is not of the form $ki$' % show(v)
    mm = re.search(r'with the step length ' + FM + ' multiplies the value by ' + FM + r'\. Enter the factor by which the step (?:stretches|multiplies) the length', q)
    if mm:
        h, f = tex_value(mm.group(1)), tex_value(mm.group(2))
        if h is None or f is None: return None
        return abs(f) if near(f, 1 + I * h) else 'a step of the length %s multiplies the value by %s' % (show(h), show(1 + I * h))
    mm = re.search(r'the slope of the curve \$y = \\(sin|cos) x\$ at \$x = ([^$]+)\$', q)
    if mm:
        x = tex_value(mm.group(2))
        return None if x is None or not is_real(x) else snap(slope_at(mp.sin if mm.group(1) == 'sin' else mp.cos, x))
    mm = re.search(r'Write ' + FM + r' as \$r\\,e\^\{i\\theta\}\$ with \$r > 0\$ and \$0 \\le \\theta < 2\\pi\$\. Enter \$\\theta\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or abs(x) == 0 else arg_rad(x)
    mm = re.search(r'On a circle of radius ' + FM + ', an angle of ' + FM + r' radians at the center cuts off an arc\. Enter the length of the arc', q)
    if mm:
        r, a = tex_value(mm.group(1)), tex_value(mm.group(2)); return None if r is None or a is None else r * a
    mm = re.search(r'triangle has the base ' + FM + ' and the height ' + FM + r'\. Enter its area', q)
    if mm:
        b, h = tex_value(mm.group(1)), tex_value(mm.group(2)); return None if b is None or h is None else b * h / 2
    mm = re.search(r'has the area ' + FM + r'\. The sector with the angle \$\\theta\$ is the fraction ' + FM + r' of the disk\. Enter the area of the sector for \$\\theta = ([^$]+)\$', q)
    if mm:
        A, t = tex_value(mm.group(1)), tex_value(mm.group(3))
        fr = None if t is None else sub_value(mm.group(2), theta=t)
        return None if A is None or fr is None else A * fr
    mm = re.search(r'the radian measure of ' + FM, q)
    if mm: return tex_value(mm.group(1))
    mm = re.search(r'Enter the angle ' + FM + ' in degrees', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else x * 180 / mp.pi
    mm = re.search(r'\$([^$=]+) = e\^\{k\}\$\. Enter \$k\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or not is_real(x) or x <= 0 else mp.log(x)
    mm = re.search(r'\$([^$=]+) = T\(k\^\\circ\)\$\. Enter \$k\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or not near(abs(x), 1) else arg_rad(x) * 180 / mp.pi
    mm = re.search(r'\$(?:[^$=]+ = )?([^$=]+) = e\^\{i\\theta\}\$\. Enter \$\\theta\$', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or not near(abs(x), 1) else arg_rad(x)
    mm = re.search(r'The derivative of \$e\^\{(\d+)x\}\$ is \$k\\,e\^\{(\d+)x\}\$\. Enter \$k\$', q)
    if mm: return snap(slope_at(lambda x: mp.exp(int(mm.group(1)) * x), mpf('0.3')) / mp.exp(int(mm.group(2)) * mpf('0.3')))
    mm = re.search(r'At \$\\theta = ([^$]+)\$ the position is ' + FM + r'\. (?:Enter the velocity ' + FM + r' there|The velocity ' + FM + r' is a number of the form \$ki\$\. Enter \$k\$)', q)
    if mm:
        t, pos, vel = tex_value(mm.group(1)), tex_value(mm.group(2)), tex_value(mm.group(3) or mm.group(4))
        if None in (t, pos, vel): return None
        if not near(pos, turn(t)): return 'at that angle the position is %s' % show(turn(t))
        if not near(vel, snap(slope_at(turn, t))): return 'the velocity there is %s' % show(snap(slope_at(turn, t)))
        return vel if mm.group(3) else mp.im(vel)
    mm = re.search(r'(?:Enter the value of that function at|Enter the (real|imaginary) part of (?:this limit|its value) (?:for|at)) \$\\theta = ([^$]+)\$', q)
    if mm:                                        # the function with f' = i f and f(0) = 1, and the limit of the compounding: both are T
        t = tex_value(mm.group(2))
        return None if t is None else part(turn(t), mm.group(1)) if mm.group(1) else tidy(turn(t))
    mm = re.search(r'The first four terms are ' + FM + ', ' + FM + ', ' + FM + ' and ' + FM + r'\. Enter the (real|imaginary) part of their sum', q)
    t0 = re.search(r'Take \$\\theta = ([^$]+)\$', q)
    if mm and t0:
        terms, t = [tex_value(mm.group(k)) for k in (1, 2, 3, 4)], tex_value(t0.group(1))
        if t is None or any(x is None for x in terms): return None
        if not all(near(x, (I * t) ** k / mp.factorial(k)) for k, x in enumerate(terms)): return 'the terms of the sum for that input are 1, i theta, (i theta)^2/2 and (i theta)^3/6'
        return part(sum(terms), mm.group(5))
    mm = re.search(r'has the real part ' + FM + r'\. Enter its value for \$\\theta = ([^$]+)\$', q) or re.search(r'The imaginary part is ' + FM + r'\. Enter its value for \$\\theta = ([^$]+)\$', q)
    if mm:
        t = tex_value(mm.group(2)); v = None if t is None else sub_value(mm.group(1), theta=t)
        if v is None: return None
        sq = turn(t) ** 2
        return v if near(v, mp.re(sq)) or near(v, mp.im(sq)) else 'for that angle the square of the turn number is %s' % show(sq)
    mm = re.search(r'\$u = ([^$]+)\$ and \$v = ([^$]+)\$\. Enter the value of \$2u\\,u\' \+ 2v\\,v\'\$ there', q)
    if mm:                                        # f' = i f in parts: u' = -v and v' = u
        u_, v_ = tex_value(mm.group(1)), tex_value(mm.group(2))
        return None if u_ is None or v_ is None else 2 * u_ * (-v_) + 2 * v_ * u_
    mm = re.search(r'One factor has the angle ' + FM + r' radians.*Enter the angle of the product of the (two|four|ten) factors', q)
    if mm:
        a = tex_value(mm.group(1), 0); return None if a is None else COUNT_WORD[mm.group(2)] * a
    mm = re.search(r'Enter the length of the product of the (two|four|ten) factors, ' + FM, q); one = re.search(r'One factor has the length ' + FM, q)
    if mm and one:
        f, v = tex_value(one.group(1), 0), tex_value(mm.group(2))
        if f is None or v is None: return None
        return v if near(v, f ** COUNT_WORD[mm.group(1)]) else 'the product of the %s factors has the length %s' % (mm.group(1), show(f ** COUNT_WORD[mm.group(1)]))
    mm = re.search(r'Enter the angle through which that step turns the value, ' + FM, q)
    if mm: return tex_value(mm.group(1))
    mm = re.search(r'True or false: the derivative of \$\\(cos|sin)\\theta\$ is \$(-?)\\(cos|sin)\\theta\$\.$', q)
    if mm:
        fn = {'cos': mp.cos, 'sin': mp.sin}
        return all(near(snap(slope_at(fn[mm.group(1)], t)), snap((-1 if mm.group(2) else 1) * fn[mm.group(3)](t))) for t in (mpf('0.7'), mpf('2.3')))
    mm = re.search(r"moves as \$f\(\\theta\) = ([^$]+)\$\. Enter its speed, the length of \$f'\(\\theta\)\$", q)
    if mm:
        sp = [None if sub_value(mm.group(1), theta=t) is None else abs(snap(slope_at(lambda x: sub_value(mm.group(1), theta=x), t))) for t in (mpf('0.7'), mpf('2.3'))]
        return None if None in sp else sp[0] if near(sp[0], sp[1]) else 'the speed of that motion is not the same at every angle'
    mm = re.search(r'the path ends at ' + FM + r'\. Enter the length of this end point', q)
    if mm:
        x = tex_value(mm.group(1), 0); return None if x is None else abs(x)
    mm = re.search(r'True or false: the point \$e\^\{\(([^()]*)\)t\}\$ comes closer to \$0\$ as \$t\$ grows\.$', q)
    if mm:
        k = tex_value(mm.group(1)); return None if k is None else bool(mp.re(k) < 0)
    mm = re.match(r'True or false: ' + FM + r'(?:, with the angle in radians)?\.$', q)
    if mm: return statement_true(mm.group(1))
    pp = polar_pair(q); mm = re.search(r'Enter the (length|angle) of \$(zw|z/w)\$', q)
    if pp and mm:
        y = pp['z'] * pp['w'] if mm.group(2) == 'zw' else pp['z'] / pp['w']
        return abs(y) if mm.group(1) == 'length' else arg_rad(y)
    mm = re.search(r'Multiply ' + FM + r'\. The product has the form \$ki\$\. Enter \$k\$', q) or re.search(FM + r' (?:has the form|is a number of the form) \$ki\$\. Enter \$k\$', q)
    if mm:
        x = tex_value(mm.group(1), 0)
        return None if x is None else mp.im(x) if abs(mp.re(x)) < mpf(10) ** -30 else 'the number in the prompt is %s, which is not of the form $ki$' % show(x)
    mm = re.search(r'Multiply out ' + FM + r'\. Enter its (real|imaginary) part', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None else part(x, mm.group(2))
    mm = re.search(r'Enter (?:its|the) (real|imaginary) part, ' + FM, q)
    if mm: return tex_value(mm.group(2))
    mm = re.search(r'the (real|imaginary) part of ' + FM, q)
    if mm:
        x = tex_value(mm.group(2)); return None if x is None else part(x, mm.group(1))
    mm = re.search(r'the angle of ' + FM + ' in radians', q)
    if mm:
        x = tex_value(mm.group(1)); return None if x is None or abs(x) == 0 else arg_rad(x)
    mm = re.search(r'the length of (?:the end point |the candidate value |the velocity )?' + FM, q)
    if mm:
        x = tex_value(mm.group(1))
        if x is None:                                 # a number on the circle at every angle: the length must not depend on the angle
            ls = [sub_value(mm.group(1), theta=t) for t in (mpf('0.7'), mpf('2.3'))]
            return None if None in ls else abs(ls[0]) if near(abs(ls[0]), abs(ls[1])) else None
        return abs(x)
    mm = re.search(r'(?:Enter|Compute|What is|Which number is)(?: the (product|sum))? ' + FM + r'(?:\.|\?| to (?:one|two|three|four) decimal places?\.|,| as a decimal\.| in radians)', q)
    if mm:
        if mm.group(1) and top_level_sum(mm.group(2)) != (mm.group(1) == 'sum'): return 'the prompt calls $%s$ a %s' % (mm.group(2), mm.group(1))
        return tex_value(mm.group(2))
    return None
# The questions that are not of a form read here. Every other question must stay readable.
PROMPTS_UNREAD = {'start question box 3', 'tab1 question box 12', 'tab2 question box 3', 'tab2 question box 14', 'tab4 question box 14', 'tab4 question box 17',
                  'tab5 question box 1', 'tab5 question box 2', 'tab5 question box 3', 'tab5 question box 15', 'drill item 5', 'qb question 2'}
def prompt_whole(q):
    """The complex number whose real or imaginary part a prompt asks for, or None."""
    q = re.sub(r'\\(?:left|right)(?![a-zA-Z])', '', q)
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
            n += compare('qb question %d' % (i + 1), q['q'], m(row[0]) if isinstance(row[0], str) else m(row[0][0]) if isinstance(row[0], list) else tuple(m(e) for e in row[0]))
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
        if r.peek() is not None or not mp.isfinite(v): return None
        return tidy(v)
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
                if len(arg) == 1 and ((arg[0][0] == 'ch' and arg[0][1] in 'xt') or arg[0] == ('cmd', 'theta')):
                    # a formula for the function: a definition when it is in that one letter only
                    letter = arg[0][1]
                    if rels[0] == '=' and fn_at(sides[1], letter, mpf('0.37')) is not None and any(t[1] == letter and t[0] in ('ch', 'cmd') for t in sides[1]):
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
ASSIGNABLE = set('abcdhknrstuvwxz') | {'theta', 'varphi'}
RESETS = {'z': 'ab' + 'r', 'w': 'cd' + 's', 'a': 'z', 'b': 'z', 'c': 'w', 'd': 'w'}
RESETS_GREEK = {'z': ('theta',), 'w': ('varphi',)}
AS_WINDOW = 10
AS_SKIP = set()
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
                    if rel != '=' and rel != '~' and ((lone_letter(sides[a]) and not got[b][1]) or (lone_letter(sides[b]) and not got[a][1])): continue      # "\\theta < 0", "r > 0": the case being looked at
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
        elif kind == 'holds':
            def holds(tex, vals):
                """Does every relation of the formula hold with these values of its letters?"""
                env = lambda name: mpf(vals[name])
                for sides, rels in split_statements(tokenize(tex)):
                    vs = []
                    for sd in sides:
                        r = Reader(list(sd), env=env); v = r.expr()
                        if r.peek() is not None: raise SyntaxError(tex)
                        vs.append(('val', tidy(v)))
                    if not all(link_ok(a_, b_, rel) for a_, b_, rel in zip(vs, vs[1:], rels)): return False
                return True
            names = sorted(what); trials = [dict(zip(names, combo)) for combo in zip(*(what[nm] for nm in names))]
            try: table = [[all(holds(tex, tr) for tex in o) for tr in trials] for o in opts]
            except Exception: F(lab + ': an option could not be read'); continue
            if any(len(o) != 1 for o in opts): F(lab + ': each option should hold one formula')
            if not all(table[0]): F(lab + ': the first option does not hold for every value tried')
            for j in (1, 2, 3):
                if any(table[j]): F('%s: option %d should be false, and it holds for a value tried' % (lab, j + 1))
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
    'trig': re.compile(r'\\(cos|sin|tan|arctan)\s*(\([^()]*\)|\\theta|\\varphi|\\alpha|\\pi|\\frac\{[^{}]*\}\{[^{}]*\}|-?\d+(?:\.\d+)?(?:\^\\circ)?\s*(?:\\pi|\\theta)?|[a-z]\b)'),
    'power of e': re.compile(r'(?<![a-zA-Z\\])e\^(?:' + _G + r'|(\w))'),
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

# ── limits ──────────────────────────────────────────────────────────────────────────────────
# "$\dfrac{\sin\theta}{\theta}$ approaches $1$", "$A \to L$ as $\theta \to 0$", "\lim_{n \to \infty} A = L": the letter that
# moves is given a value close to its limit (n = 10^9, an angle or a step of 10^-10), the other letters keep their
# trial values, and the two sides must then agree to five decimals.
NEAR = {'n': mpf(10) ** 9, 'h': mpf(10) ** -10, 'alpha': mpf(10) ** -10, 'theta': mpf(10) ** -10, 'x': mpf(10) ** -10}
LIMIT_TOL = mpf(10) ** -5
SENTENCE = re.compile(r'(?<=[.:?])\s+(?=[A-Z$(])')
AS_CLAUSE = re.compile(r'as \$(\\theta|\\alpha|[hxn])\$ (?:approaches \$0\$|grows|shrinks)|as \$(\\theta|\\alpha|[hx]) \\to 0\$')
def moving_letter(toks, sentence):
    mm = AS_CLAUSE.search(sentence)
    if mm: return (mm.group(1) or mm.group(2)).lstrip('\\')
    names = set(t[1] for t in toks if t[0] in ('ch', 'cmd'))
    for nm in ('n', 'h', 'alpha', 'theta', 'x'):
        if nm in names: return nm
    return None
def trim(toks):
    t = list(toks)
    while t and t[-1] in (('ch', '.'), ('ch', ':'), ('ch', ',')): t.pop()
    return t
def near_value(toks, all_toks, name, trial):
    """The value of a side when the moving letter is close to its limit, or None when the side cannot be read."""
    r = Reader(trim(toks), env=letter_env(trial, all_toks, fixed={name: NEAR[name]}))
    try:
        v = r.expr()
        return tidy(v) if r.peek() is None and mp.isfinite(v) else None
    except (Uneval, SyntaxError, ZeroDivisionError, IndexError, TypeError, ValueError, OverflowError):
        return None
def limit_holds(A, L, sentence, part=None):
    """True or False when "A approaches L" could be tested, None when it could not."""
    A, L = trim(A), trim(L) if L is not None else None
    if len(A) <= 1: return None                                    # "theta approaches 0" is the condition, not a claim
    name = moving_letter(A, sentence)
    if name is None: return None
    both = A + (L or [])
    verdict = None
    for trial in range(3):
        a = near_value(A, both, name, trial)
        if a is None: return None
        if part == 'real': ok = abs(mp.im(a)) <= LIMIT_TOL * max(1, abs(a))
        elif part == 'imaginary': ok = abs(mp.re(a)) <= LIMIT_TOL * max(1, abs(a))
        else:
            b = near_value(L, both, name, trial)
            if b is None: return None
            ok = abs(a - b) <= LIMIT_TOL * max(1, abs(b))
        if not ok: return False
        verdict = True
    return verdict
LIM_HEAD = re.compile(r'\\lim_\{\s*(\\theta|\\alpha|[hnx])\s*\\to\s*(?:0|\\infty)\s*\}')
WORD_LIMIT = re.compile(r'\$([^$]+)\$,?(?: which)? approach(?:es|ed)? \$([^$]+)\$')
WORD_REAL = re.compile(r'\$([^$]+)\$ approach(?:es)? a real number')
WORD_IMAG = re.compile(r'\$([^$]+)\$ approach(?:es)? a number of the form \$ki\$')
WORD_ABOUT = re.compile(r'\$([^$]+)\$ approaches as \$n\$ grows, about \$(\d+\.\d+)\$')
GOES_TO = re.compile(r'(?:^|[\s${,])(\\theta|\\alpha|[hxn]) \\to ([0-9]+|\\infty)|\\lim_\{\s*(\\theta|\\alpha|[hnx])\s*\\to\s*([^}]*)\}'
                     r'|(?:[Aa]s|when|Slide|Move) \$(\\theta|\\alpha|[hx])\$ (?:approaches|toward) \$([^$]+)\$')
def check_limits(units, F):
    n = 0
    for lab, u in units:
        if WRONG_OPTION.match(lab): continue
        for mm in GOES_TO.finditer(u):                            # on this sheet theta, alpha, h and x go to 0, and n goes to infinity
            name = mm.group(1) or mm.group(3) or mm.group(5); to = (mm.group(2) or mm.group(4) or mm.group(6)).strip()
            n += 1
            if to != ('\\infty' if name == 'n' else '0'): F('%s: "%s": on this sheet %s goes to %s' % (lab, mm.group(0).strip()[:60], name, 'infinity' if name == 'n' else '0'))
        for s in SENTENCE.split(u):
            if 'approach' not in s and '\\to' not in s and '\\lim' not in s: continue
            def judge(A, L, what, part=None):
                nonlocal n
                try: ta = tokenize(A); tl = tokenize(L) if L is not None else None
                except SyntaxError: return
                if tl is not None:
                    st = split_statements(tl)
                    if not st: return
                    tl = st[0][0][0]                              # "-|\theta| = \theta": the limit is the first side
                v = limit_holds(ta, tl, s, part)
                if v is None: return
                n += 1
                if not v: F('%s: %s: the limit is a different number' % (lab, what[:90]))
            for mm in WORD_LIMIT.finditer(s): judge(mm.group(1), mm.group(2), '$%s$ approaches $%s$' % mm.groups())
            for mm in WORD_REAL.finditer(s): judge(mm.group(1), None, '$%s$ approaches a real number' % mm.group(1), 'real')
            for mm in WORD_IMAG.finditer(s): judge(mm.group(1), None, '$%s$ approaches a number of the form ki' % mm.group(1), 'imaginary')
            for mm in WORD_ABOUT.finditer(s):
                try: ta = trim(tokenize(mm.group(1)))
                except SyntaxError: continue
                a = near_value(ta, ta, 'n', 0)
                if a is None or not is_real(a): continue
                n += 1
                if not rounds_to(a, mpf(mm.group(2)), len(mm.group(2).split('.')[1])): F('%s: $%s$ approaches %s, and the sheet says about %s' % (lab, mm.group(1)[:60], mp.nstr(a, 8), mm.group(2)))
            for tex in formulas(s):
                head = LIM_HEAD.search(tex)
                try: toks = tokenize(LIM_HEAD.sub(' ', tex)); stmts = split_statements(toks)
                except SyntaxError: continue
                if head:                                          # \lim_{v \to c} A = L: every "=" of the line holds near the limit
                    name = head.group(1).lstrip('\\')
                    for sides, rels in stmts:
                        for trial in range(3):
                            vals = [near_value(sd, toks, name, trial) for sd in sides]
                            for k in range(len(rels)):
                                if rels[k] != '=' or vals[k] is None or vals[k + 1] is None: continue
                                if trial == 0: n += 1
                                if abs(vals[k] - vals[k + 1]) > LIMIT_TOL * max(1, abs(vals[k + 1])):
                                    F('%s: $%s$: the limit is a different number' % (lab, tex[:80])); break
                    continue
                for sides, rels in stmts:                          # A \to L
                    for k, rel in enumerate(rels):
                        if rel != 'to': continue
                        v = limit_holds(sides[k], sides[k + 1], s)
                        if v is None: continue
                        n += 1
                        if not v: F('%s: $%s$: the limit is a different number' % (lab, tex[:80]))
    return n

# ── the terms of the three infinite sums ──────────────────────────────────────────────────────
# In x^k / k! the exponent and the factorial carry the same number.
SERIES_TERM = re.compile(r'\\d?frac\{((?:[^{}]|\{[^{}]*\})*)\}\{(\d+)!\}')
def check_series_terms(units, F):
    n = 0
    for lab, u in units:
        for tex in formulas(u):
            for mm in SERIES_TERM.finditer(tex):
                ex = re.search(r'\^\{?(\d+)\}?\s*$', mm.group(1))
                n += 1
                if (ex.group(1) if ex else '1') != mm.group(2): F('%s: a term of a sum has the power %s over %s!' % (lab, ex.group(1) if ex else '1', mm.group(2)))
            for mm in re.finditer(r'\^\{?(\d+)\}?\s*/\s*(\d+)!', tex):
                n += 1
                if mm.group(1) != mm.group(2): F('%s: a term of a sum has the power %s over %s!' % (lab, mm.group(1), mm.group(2)))
    return n

# ── citations ───────────────────────────────────────────────────────────────────────────────
# "By Theorem 3, the velocity ...": the sentence that cites a theorem must speak about what the theorem states. Each
# theorem has a list of marks (words or pieces of formulas); one of them must stand in the sentence, or in the short
# piece of text around it. A "Uses" line of a proof may only list what the proof then cites.
THEOREM_MARKS = {
    1: r"(\\sin|\\tan)[^$]*<|<[^$]*(\\sin|\\tan)|\barc\b|tangent segment|three regions|three areas|sector",
    2: r"limit|approach|\\to |small angle|leaves \$1\$|close to|\\sin\\[a-z]+\}\{\\[a-z]+\}|1 - \\cos",
    3: r"T'|velocity|derivative|[Dd]ifferentiate|difference quotient|i \\cdot T|motion|d\\theta|follows the rule|\)'",
    4: r"limit|approach|[Cc]ompound|smaller steps|in steps|description B|\\to\b",
    5: r"f' = i f|one (such )?function|only function|no (other )?function|names the function|f = T|f\(\\theta\) = |only one|starting value|constant|description A|k = i\b",
    6: r"e\^\{i\\theta\} = \\cos|e\^\{i\\theta\}\$ is the point|Euler|equals \$\\cos\\theta \+ i\\sin\\theta\$",
    7: r"power|De Moivre|n = 2|cube|angle becomes|length becomes|\\right\)\^\{n\}",
    8: r"f\(t\)|every complex|complex rate|f' = kf",
}
OTHER_MARKS = {
    (1, 3): r"\\right\)\^\{n\}|compound", (1, 4): r"a\^x|a\^\{x\}|L\(a\)", (1, 5): r"e\^\{t\}|e\^\{x\}|itself",
    (1, 6): r"derivative of \$e\^\{(kx|at)\}\$", (1, 7): r"real rate|real \$k\$|same plan|f' = kf|real number \$k\$",
    (2, 2): r"cycle|powers of \$i\$", (2, 3): r"shift|distance", (2, 4): r"quarter turn", (2, 5): r"length of a product|\\left\|",
    (2, 6): r"[Ll]engths multiply|multiplies the length", (2, 7): r"T\([^()]*\) \\cdot T\(|turn numbers multiply|laws of|T\(\\theta \+ h\)|e\^\{i\\theta\} \\cdot e\^\{i\\varphi\}|e\^\{i(\\pi/\d|\\theta)\} \\cdot e\^\{i|\\dfrac\{1\}\{e\^\{i\\theta\}\} = e\^\{-i\\theta\}",
}
SHEET_MARKS = {1: r"(?i)growth|grow|compound|e\^\{|exponential|a\^x|\$e\$|rate|rule|\$k\$|description|decay|base|b = 0",
               2: r"(?i)\$i\$|turn|rotation|degrees|cycle of four|T\(|polar|complex number|angle sum|i\^2|notation|law|\$T\$",
               4: r"mental math|puts the formula to work", 5: r"hyperbolic"}
STRUCTURAL = re.compile(r"^(▶ )?Show the proof of Theorem \d+$|^Proof of Theorem \d+$|^This proves Theorem \d+\. ■$|^Theorem \d+: .* proved below$|^Theorem \d+(, [^:]+)?:$")
def check_citations(units, F):
    n = 0
    labs = [lab for lab, _ in units]; text_of = dict(units)
    def around(idx, sentence):
        lab, u = units[idx]
        mm = re.match(r'fc#(\d+)\.(front|back)$', lab)
        if mm: return text_of.get('fc#%s.front' % mm.group(1), '') + ' ' + text_of.get('fc#%s.back' % mm.group(1), '')
        mm = re.match(r'(content:PROOFS\[\d+\]\.steps\[\d+\])\[\d\]$', lab)
        if mm: return text_of.get(mm.group(1) + '[0]', '') + ' ' + text_of.get(mm.group(1) + '[1]', '')
        mm = re.match(r'(content:PROOFS\[\d+\])\.claim$', lab)
        if mm: return text_of.get(mm.group(1) + '.title', '') + ' ' + u
        ctx = sentence if len(sentence) >= 60 else u
        if len(ctx) < 60: ctx = ' '.join(units[j][1] for j in range(max(0, idx - 3), min(len(units), idx + 4)) if units[j][0].split('#')[0] == lab.split('#')[0])
        return ctx
    for idx, (lab, u) in enumerate(units):
        if WRONG_OPTION.match(lab): continue
        if re.search(r'\bSheets? 3\b', u): F('%s: the text names Sheet 3, which is this sheet' % lab)
        if 'Theorem' not in u and 'Sheet' not in u: continue
        if u.startswith('Uses '):                                  # the list at the head of a proof
            first = SENTENCE.split(u)[0]; rest = ''
            for j in range(idx + 1, len(units)):
                if units[j][1].startswith('This proves Theorem'): break
                rest += ' ' + units[j][1]
            for mm in OTHER_SHEET.finditer(first):
                n += 1
                if mm.group(0) not in rest: F('%s: the proof lists "%s" and does not cite it' % (lab, mm.group(0)))
            for N in cited(first):
                n += 1
                if N not in cited(rest): F('%s: the proof lists Theorem %d and does not cite it' % (lab, N))
            continue
        for s in SENTENCE.split(u):
            if STRUCTURAL.match(s.strip()) or STRUCTURAL.match(u.strip()): continue
            ctx = None
            for mm in OTHER_SHEET.finditer(s):
                sh = int(re.search(r'Sheet (\d+)', mm.group(0)).group(1))
                for N in re.findall(r'\d+', mm.group(0).split('Theorem')[1]):
                    mark = OTHER_MARKS.get((sh, int(N)))
                    if mark is None: continue
                    ctx = ctx or around(idx, s); n += 1
                    if not re.search(mark, ctx): F('%s: "%s" is cited, and the sentence is not about what that theorem states' % (lab, mm.group(0)))
            for N in cited(s):
                if N not in THEOREM_MARKS: continue
                ctx = ctx or around(idx, s); n += 1
                if not re.search(THEOREM_MARKS[N], ctx): F('%s: Theorem %d is cited, and the sentence is not about what it states: %s' % (lab, N, s[:70]))
            plain = OTHER_SHEET.sub(lambda k: ' ' * len(k.group(0)), s)
            for mm in re.finditer(r"\bSheet (\d)\b", plain):
                sh = int(mm.group(1))
                if sh not in SHEET_MARKS: continue
                before = plain[:mm.start()]; after = plain[mm.end():]
                k = before.rfind('Sheet '); before = before[k + 7:] if k >= 0 else before          # stop at the next sheet named
                k = after.find('Sheet '); after = after[:k] if k >= 0 else after
                win = before + ' ' + after
                if len(win.strip()) < 60: win = around(idx, s)
                n += 1
                if not re.search(SHEET_MARKS[sh], win): F('%s: Sheet %d is named, and the words around it are not about that sheet: %s' % (lab, sh, win.strip()[:70]))
    return n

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
    nlimit = check_limits(units, F)
    nterm = check_series_terms(units, F)
    ncite = check_citations(units, F)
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
        stats.update(limits=nlimit, terms=nterm, cites=ncite, facts=nfact, prompts=nprompt, keys=kit.get('keys', 0), klinks=kit.get('links', 0), chains=kit.get('chains stacked', 0), units=len(units), numbered=len(numbered), formulas=nform, links=nlinks, about=nabout, asks=nask, drill=ndrill, quiz=nquiz, proofs=nproof, cards=ncards, ties=nties, cells=ncell, controls=nctl, fnvals=nfn, assigned=nassign, forms=sum(forms.values()), ident=sum(n * c for (t, n), c in found.items()))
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
    """The statements of the theorems of Sheets 1 and 2 that the proof kit shows on this sheet (SHELL/proofkit_theorems.json)
    must be what those sheets' parts give now."""
    out = []
    try:
        sys.path.insert(1, SHELL)
        import g2r_theorems
        with open(os.path.join(SHELL, proofkit.THEOREMS_FILE), encoding='utf-8') as fh: stored = json.load(fh)
        for k in ('1', '2'):
            other = os.path.join(HERE, '..', 'sheet-%s-src' % k)
            if stored.get(k) != g2r_theorems.sheet_theorems(other): out.append('%s does not match the theorems of Sheet %s as built now: run g2r_theorems.py in the shell folder, then assemble.py' % (proofkit.THEOREMS_FILE, k))
    except Exception as e:
        return ['the stored statements of Sheets 1 and 2 could not be compared with their sources: %r' % e]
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
    if '--questions' in sys.argv:
        found = found_questions(src)
        with open(QUESTIONS_FILE, 'w', encoding='utf-8') as f:
            f.write('# The numbers each question box prints, in the order of the question, as last read through.\n# part <TAB> box <TAB> numbers. Written by verify.py --questions.\n')
            for (part, k), nums in sorted(found.items()): f.write('%s\t%d\t%s\n' % (part, k, nums))
        print('wrote the numbers of %d question boxes' % len(found))
    if '--kit' in sys.argv:
        print(proofkit.report(HERE, SHELL, sheet=3, parts=KIT_PARTS, chain_parts=KIT_PARTS[1:6]))
    stats = {}
    fails = check(src, pins=os.environ.get('GR3_PINS', '1') != '0', stats=stats, dump=os.environ.get('GR3_DUMP'))
    for name in stale_parts(): fails.append('%s is older than its template: run assemble.py' % name)
    fails += stale_theorems()
    print('%(units)d pieces of text (%(numbered)d with numbers), %(formulas)d formulas, %(links)d equalities and inequalities recomputed, %(about)d "about" roundings' % stats)
    print('%(controls)d figure controls checked against the values they set' % stats)
    print('%(cells)d table cells recomputed, %(ident)d identities with letters checked by substitution, %(fnvals)d function values checked against their formulas' % stats)
    print('%(assigned)d lines of worked examples recomputed with the values given to their letters' % stats)
    print('%(facts)d facts stated in words recomputed (radians and degrees, turns, lengths, angles, real and imaginary parts)' % stats)
    print('%(prompts)d questions worked out a second time from their own words and compared with the keys' % stats)
    print('%(limits)d limits recomputed with the moving letter close to its limit, %(terms)d terms of the infinite sums, %(cites)d citations of theorems and sheets compared with what they state' % stats)
    print('%(forms)d standard forms (turn numbers, powers of e and of i, cos and sin, angles, lengths, letter forms, conditions) compared with the reviewed list' % stats)
    print('%(asks)d question boxes, %(drill)d drill items, %(quiz)d quiz questions, %(proofs)d proofs, %(cards)d flashcards, %(ties)d sentence ties' % stats)
    print('proof kit: %(keys)d Keys stacked, %(klinks)d citation links, %(chains)d long chains stacked' % stats)
    if fails:
        print('FAILED: %d problem(s)' % len(fails))
        for f in fails: print('  -', f)
        sys.exit(1)
    print('ALL CHECKS PASSED')

if __name__ == '__main__':
    main()
