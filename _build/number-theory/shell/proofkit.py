# -*- coding: utf-8 -*-
"""Proof kit: build-time helpers shared by the proof-series sheets (Number Theory, Growth to Rotation).

What the kit adds to a sheet (styles in proofkit.css, behaviour in proofkit.js):
  * stacked Keys:      <div class="givens keyv"><span class="gk">Key</span><dl class="kv"><dt>symbol</dt><dd>meaning</dd>...</dl></div>
  * citation links:    <a class="ref" href="#" data-ref="thm1">Theorem 1</a> with the target id="ref-thm1"
  * marks in chains:   \\mathbf{..} / \\boldsymbol{..} for the expression being replaced and what replaces it,
                       \\textcolor{#A85A14}{..} (and #1D5FA8 for a second pair) for matched terms
  * the marks switch:  <!--marks-toggle--> in a source becomes the "Color and bold" button. The reader can turn the
                       marks off: every marked formula is on the page twice, with and without its marks, and words that
                       only make sense with the marks on sit in <span class="mk-on">..</span>.


Layout the kit does while the page is assembled (class Page). The sources keep their plain form, so a sheet's
verify.py goes on reading the same text; only the page changes:
  * a Key written on one line ("$a$, $b$: any integers. $n$: a positive integer.") becomes a stacked Key;
  * a citation "Theorem 4", "Sheet 2, Theorem 3" or "(Theorem 6)" in a "Used from Sheet 1:" list becomes a citation
    link. A theorem of another sheet is read from proofkit_theorems.json (the statements of every sheet's theorems,
    written by "python3 proofkit.py --theorems") and copied into a hidden store at the end of the page;
  * a long inline chain of three or more equalities in a paragraph or list item becomes a stacked display, one
    step per line with the relation signs lined up. A chain whose widest line would be too wide for a phone
    (ROW_MAX) gets its left side on a line of its own. kit_options.json in a sheet's folder can name a formula
    to leave on its line ("chain_keep") or to stack although the rule would not ("chain_also").
On a narrow screen proofkit.js does two more things, because a formula cannot wrap: a stacked chain that is still
wider than its paragraph is drawn a little smaller (never below 80%), and a Key row whose name or meaning holds a
formula wider than its column gets the name on a line of its own and the meaning under it (class kv-w).

A sheet's assemble.py calls:   KIT = proofkit.Page(HERE, SHELL, sheet=4)
                               head = proofkit.head(head, SHELL)           (styles + the two MathJax packages)
                               text = KIT.part(name, text, keep_punct)     (for each static part, in page order)
                               html += KIT.store(keep_punct)               (after the last part)
                               script += proofkit.js(SHELL)                (after the sheet's own app.js)
  (a sheet whose sources carry the kit markup already can call proofkit.page_part(keep_punct(text)) instead)
A sheet's verify.py calls:     problems, counts = proofkit.verify_page(HERE, SHELL, sheet=4)
                               and, where it reads marked text itself, proofkit.unmark(text), proofkit.check_sources({...})
A sheet whose parts have other names passes them: Page(HERE, SHELL, sheet=1, parts=(...), chain_parts=(...)), and the
same two to verify_page. A series whose own shell folder does not hold the kit imports proofkit from the folder that
does (Growth to Rotation loads it from the Number Theory shell); head() and js() then read proofkit.css and proofkit.js
from beside proofkit.py.
"""
import json, os, re, sys

COLORS = ('#A85A14', '#1D5FA8')          # first matched pair or like terms; second matched pair
_WRAP = re.compile(r'\\(?:mathbf|boldsymbol)\s*\{|\\textcolor\s*\{\s*#[0-9A-Fa-f]{6}\s*\}\s*\{')
TOGGLE_MARK = '<!--marks-toggle-->'
TOGGLE_HTML = ('<div class="mk-bar"><button type="button" class="mk-toggle" aria-pressed="true" '
               'title="Turn the color and bold marks in the worked steps on or off">'
               '<span class="mk-sw" aria-hidden="true"></span><span class="mk-lab">Color and bold: on</span></button></div>')

def _rd(path):
    with open(path, encoding='utf-8') as f:
        return f.read()

def has_marks(tex):
    return bool(_WRAP.search(tex))

def _close(tex, i):
    """Index of the brace that closes the group whose inside starts at i."""
    depth = 1
    while i < len(tex):
        ch = tex[i]
        if ch == '\\': i += 2; continue
        if ch == '{': depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0: return i
        i += 1
    raise ValueError('unbalanced braces in a marked formula: ' + tex[:80])

def unmark(tex):
    """The same TeX (or a whole source text) without the bold and color marks."""
    out, pos = [], 0
    while True:
        m = _WRAP.search(tex, pos)
        if not m:
            out.append(tex[pos:]); break
        end = _close(tex, m.end())
        before = tex[pos:m.start()]
        inner = unmark(tex[m.end():end])
        out.append(before)
        # "\cdot\boldsymbol{x}" must not turn into "\cdotx"
        if re.search(r'\\[a-zA-Z]+$', before) and inner[:1].isalpha(): out.append(' ')
        out.append(inner)
        pos = end + 1
    return ''.join(out)

_MATH = re.compile(r'(\$\$.+?\$\$|(?<![$\\])\$(?!\$)[^$\n]+?\$(?!\$))', flags=re.S)
def double_marks(text):
    """Each formula that carries marks is written twice: with its marks (shown while the marks are on) and without."""
    def one(m):
        f = m.group(0)
        if not has_marks(f): return f
        d = ' mk-d' if f.startswith('$$') else ''
        return '<span class="mk-on%s">%s</span><span class="mk-off%s">%s</span>' % (d, f, d, unmark(f))
    return _MATH.sub(one, text)

def page_part(text):
    """A static part of the page (already through keep_punct): the marks switch and the doubled formulas."""
    for t in re.findall(r'<[^<>]*\\(?:mathbf|boldsymbol|textcolor)[^<>]*>', text):
        raise AssertionError('a mark inside an HTML tag: ' + t[:80])
    return double_marks(text).replace(TOGGLE_MARK, TOGGLE_HTML)

MJ_OLD = """window.MathJax = { tex: { inlineMath: [["$","$"]], displayMath: [["$$","$$"]] }, svg: { fontCache: 'global' } };"""
MJ_NEW = """window.MathJax = { loader: { load: ["[tex]/color", "[tex]/boldsymbol"] }, tex: { inlineMath: [["$","$"]], displayMath: [["$$","$$"]], packages: { "[+]": ["color", "boldsymbol"] } }, svg: { fontCache: 'global' } };"""
def kit_file(shell, name):
    """A kit file: the copy in the shell folder, or the one beside proofkit.py when the shell has none (a series whose
    own shell does not hold the kit loads it from the folder of the series that does)."""
    p = os.path.join(shell, name)
    return p if os.path.isfile(p) else os.path.join(os.path.dirname(os.path.abspath(__file__)), name)

def head(head_html, shell, marks=True):
    """Adds the kit's styles (after the sheet's own) and, for a sheet with marks, loads MathJax's color and boldsymbol
    packages with MathJax, so that no formula has to fetch a package later: a formula that waits for one can collide
    with the typeset calls the tabs make. A sheet without marks passes marks=False and keeps the plain settings."""
    assert head_html.count(MJ_OLD) == 1, 'the MathJax settings in head.html changed: update MJ_OLD in proofkit.py'
    assert head_html.count('</style>') == 1
    if marks: head_html = head_html.replace(MJ_OLD, MJ_NEW)
    return head_html.replace('</style>', _rd(kit_file(shell, 'proofkit.css')) + '</style>')

def js(shell):
    return _rd(kit_file(shell, 'proofkit.js'))

# ───────── checks for a sheet's verify.py ─────────
def keys(src):
    """Every stacked Key in a source: a list of (symbols, meanings)."""
    out = []
    for m in re.finditer(r'<div class="givens keyv"[^>]*>(.*?)</div>', src, flags=re.S):
        rows = re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', m.group(1), flags=re.S)
        out.append(([a for a, b in rows], [b for a, b in rows]))
    return out

def check_sources(parts, store_ok=None):
    """parts: {name: text} of the page's static sources (after build_parts). Returns a list of problems (empty = fine).
    Checks that hold on every sheet that uses the kit:
      1. every Key with a "symbols: meaning" part is stacked, and each stacked Key has at least one row, no empty symbol or meaning;
      2. every citation link has a target on the page (or in the ref-store), ids are unique, the link text is not empty;
      3. marks are well formed: balanced, only the two kit colors, nothing marked inside a marked piece of the same kind;
      4. a source that carries marks or words for marks has a marks switch before the first of them, and a switch is
         only placed where marks follow;
      5. words that name the marks ("bold", "in color") sit inside <span class="mk-on"> (or a <p> with that class),
         so they vanish with the marks."""
    bad = []
    alltext = '\n'.join(parts.values())
    ids = re.findall(r'\bid="(ref-[^"]+)"', alltext)
    for i in sorted(set(ids)):
        if ids.count(i) != 1: bad.append('the id %s is used %d times' % (i, ids.count(i)))
    for name, src in parts.items():
        # 1. Keys
        for m in re.finditer(r'<div class="givens(?![^"]*keyv)[^"]*"[^>]*>\s*<span class="gk">Key</span>(.*?)</div>', src, flags=re.S):
            if any(i[0] == 'row' for i in key_items(m.group(1))):           # a Key that is only sentences may stay on its lines
                bad.append('%s: a Key that is not stacked, near: %s' % (name, ' '.join(src[m.start():m.start() + 120].split())))
        for syms, means in keys(src):
            if not syms: bad.append('%s: a stacked Key with no rows' % name)
            for a, b in zip(syms, means):
                if not a.strip() or not b.strip(): bad.append('%s: a Key row with an empty side: %r / %r' % (name, a[:40], b[:40]))
        # 2. links
        for m in re.finditer(r'<a class="ref"([^>]*)>(.*?)</a>', src, flags=re.S):
            attrs, txt = m.group(1), m.group(2)
            r = re.search(r'data-ref="([^"]+)"', attrs)
            if not r: bad.append('%s: a citation link without data-ref: %s' % (name, m.group(0)[:80])); continue
            if ('id="ref-%s"' % r.group(1)) not in alltext: bad.append('%s: no target for the citation link %s' % (name, r.group(1)))
            if not re.sub(r'<[^>]+>', '', txt).strip(): bad.append('%s: an empty citation link (%s)' % (name, r.group(1)))
            if 'href="' not in attrs: bad.append('%s: a citation link without href (%s)' % (name, r.group(1)))
        # 3. marks
        for f in _MATH.findall(src):
            if not has_marks(f): continue
            try: plain = unmark(f)
            except ValueError as e: bad.append('%s: %s' % (name, e)); continue
            if '\\mathbf' in plain or '\\boldsymbol' in plain or '\\textcolor' in plain: bad.append('%s: a mark the kit cannot remove in %s' % (name, f[:70]))
            for c in re.findall(r'\\textcolor\s*\{\s*(#?[^}]*)\}', f):
                if c.strip() not in COLORS: bad.append('%s: a color that is not one of the kit colors (%s) in %s' % (name, c, f[:70]))
        for c in re.findall(r'\\textcolor\s*\{\s*([^#}][^}]*)\}', src):
            bad.append('%s: \\textcolor with a named color (%s): use one of %s' % (name, c, ', '.join(COLORS)))
        # 4. the switch
        first = _WRAP.search(src)
        togs = [m.start() for m in re.finditer(re.escape(TOGGLE_MARK), src)]
        if first and (not togs or togs[0] > first.start()): bad.append('%s: marks without a marks switch (%s) before the first of them' % (name, TOGGLE_MARK))
        if togs and not first and 'data-mk' not in src: bad.append('%s: a marks switch on a part that has no marks' % name)
        # 5. words about the marks
        vis = re.sub(r'<(span|p)\s+class="(?:[^"]* )?mk-on(?: [^"]*)?"[^>]*>.*?</\1>', ' ', src, flags=re.S)
        vis = re.sub(r'<(style|script)\b.*?</\1>', ' ', vis, flags=re.S)
        vis = re.sub(r'<[^>]+>', ' ', _MATH.sub(' M ', vis))
        for m in re.finditer(r'\b(?:in bold|bold (?:expression|number|term|letter)s?|in colou?r|of the same colou?r|the bold\b|[Bb]old marks|[Cc]olor marks|\bBold:|\bColor:)', vis):
            bad.append('%s: words about the marks outside <span class="mk-on">: ...%s...' % (name, ' '.join(vis[max(0, m.start() - 50):m.end() + 30].split())))
    return bad

# ───────── layout done while the page is assembled: stacked Keys, citation links, stacked chains ─────────
THEOREMS_FILE = 'proofkit_theorems.json'
OPTIONS_FILE = 'kit_options.json'    # in a sheet's folder, when the sheet needs it
PARTS = ('body_top.html', 'tabs_a.html', 'tabs_b.html', 'practice.html')
CHAIN_PARTS = ('tabs_a.html', 'tabs_b.html')
CHAIN_MIN = 22          # visible characters: a chain of three equalities shorter than this stays on its line
LHS_MAX = 14            # a longer left side gets a line of its own and the steps hang under it
ROW_MAX = 250           # so does the left side of a chain whose widest line would be wider than this on a phone (CSS pixels, estimated)

def vis_len(tex):
    """Roughly how many characters a formula shows (the same count the sheets use to decide what can wrap)."""
    t = re.sub(r'\\pmod\s*\{?([^}]*)\}?', r'(mod\1)', tex)
    t = re.sub(r'\\(gcd|lcm|max|min)(?![a-zA-Z])', 'gcd', t)
    t = re.sub(r'\\(cdot|times|mid|nmid|le|ge|ne|equiv|ldots|dots|div|pm)(?![a-zA-Z])', 'x', t)
    t = re.sub(r'\\[a-zA-Z]+', '', t)
    t = re.sub(r'&[a-z]+;', 'x', t)
    return len(re.sub(r'[{}\s\\^_]', '', t))

def est_px(tex):
    """A rough width of a formula in CSS pixels at the size of the body text (the estimate the sheets' assemble.py uses
    to decide where a long inline formula may wrap)."""
    t = re.sub(r'\\pmod\s*\{?([^}]*)\}?', r' (mod \1)', tex)
    t = re.sub(r'\\(varphi|gcd|lcm|max|min|sum|prod)(?![a-zA-Z])', lambda m: {'varphi': 'f', 'sum': 'MM', 'prod': 'MM'}.get(m.group(1), 'gcd'), t)
    rel = len(re.findall(r'=|\\(?:equiv|le|ge|ne|approx|mid|nmid)(?![a-zA-Z])|&lt;|&gt;', t))
    binop = len(re.findall(r'(?<=\s)[+\-](?=\s)|\\(?:cdot|times|pm)(?![a-zA-Z])', t))
    t = re.sub(r'&[a-z]+;', '', re.sub(r'\\[a-zA-Z]+', '', t))
    return 9.7 * len(re.findall(r'[A-Za-z0-9]', t)) + 23.7 * binop + 26 * rel + 7.5 * len(re.findall(r'[()\[\]]', t)) + 5 * len(re.findall(r'[,.!]', t))

_ROW_REL = ('=', 'equiv', 'approx')
_OTHER_REL = ('le', 'ge', 'lt', 'gt', 'leq', 'geq', 'ne', 'neq', 'not', 'mid', 'nmid', 'in', 'notin', 'to', 'mapsto',
              'Rightarrow', 'Leftarrow', 'implies', 'iff', 'Leftrightarrow', 'subset', 'subseteq', 'sim', 'cong', 'propto')
def _relations(tex):
    """What stands outside every bracket of a formula: (relations, commas). relations is a list of (position, kind),
    kind '=' / 'equiv' / 'approx' for the relations that start a row of a stacked chain and 'other' for the rest.
    None when the brackets do not balance."""
    rel, commas, depth, i = [], 0, 0, 0
    while i < len(tex):
        ch = tex[i]
        if ch == '\\':
            m = re.match(r'\\([a-zA-Z]+|.)', tex[i:], flags=re.S)
            w = m.group(1)
            if depth == 0 and w in _ROW_REL: rel.append((i, w))
            elif depth == 0 and w in _OTHER_REL: rel.append((i, 'other'))
            i += len(m.group(0)); continue
        if ch in '({[': depth += 1
        elif ch in ')}]': depth -= 1
        elif depth == 0 and ch == '=': rel.append((i, '='))
        elif depth == 0 and ch in '<>': rel.append((i, 'other'))
        elif depth == 0 and ch == '&' and tex[i:i + 4] in ('&lt;', '&gt;'): rel.append((i, 'other'))
        elif depth == 0 and ch == ',': commas += 1
        if depth < 0: return None
        i += 1
    return (rel, commas) if depth == 0 else None

def stack_chain(tex, tail='', force=False):
    """The chain "A = B = C \\pmod n" as an aligned display with one step per line, or None when the formula is not a
    chain to stack: fewer than three equalities (or three in a short formula), an inequality or a list in it, text in it.
    tail is the punctuation that follows the formula in the sentence; it moves to the end of the last line."""
    r = _relations(tex)
    if r is None or r[1] or re.search(r'\\(text|begin|quad|qquad|boxed|underbrace|overbrace|tag)(?![a-zA-Z])', tex): return None
    rel = r[0]
    if not rel or any(k == 'other' for _, k in rel): return None
    cuts = [p for p, _ in rel]
    lhs = tex[:cuts[0]].strip()
    if not lhs: return None
    if not (force or len(cuts) >= 4 or (len(cuts) >= 3 and vis_len(tex) >= CHAIN_MIN)): return None
    steps = [tex[a:b].strip() for a, b in zip(cuts, cuts[1:] + [len(tex)])]
    assert all(steps) and ''.join((lhs + ''.join(steps)).split()) == ''.join(tex.split()), tex
    steps[-1] += tail
    if vis_len(lhs) <= LHS_MAX and est_px(lhs) + max(est_px(s) for s in steps) <= ROW_MAX: rows = [lhs + ' &amp;' + steps[0]] + ['&amp;' + s for s in steps[1:]]
    else: rows = ['&amp; ' + lhs] + ['&amp;\\quad ' + s for s in steps]
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

# a walk through a source: tags, formulas and the text between them
_VOID = set('br hr img input meta link source wbr col area base embed track param'.split())
_TOKEN = re.compile(r'(<!--.*?-->|<svg\b.*?</svg>|<script\b.*?</script>|<style\b.*?</style>)'
                    r'|<(/?)([a-zA-Z][a-zA-Z0-9]*)((?:[^<>"\']|"[^"]*"|\'[^\']*\')*)>'
                    r'|(\$\$.+?\$\$|(?<![$\\])\$(?!\$)[^$\n]+?\$(?!\$))', flags=re.S)
def _tokens(text):
    """The source as a list of tokens: ['text', s], ['math', s], ['raw', s] (comments, figures, scripts, tags that
    hold nothing), ['open', s, tag, classes, id] and ['close', s, tag]."""
    out, pos = [], 0
    for m in _TOKEN.finditer(text):
        if m.start() > pos: out.append(['text', text[pos:m.start()]])
        if m.group(1) is not None: out.append(['raw', m.group(0)])
        elif m.group(5) is not None: out.append(['math', m.group(0)])
        else:
            name, attrs = m.group(3).lower(), m.group(4)
            if m.group(2): out.append(['close', m.group(0), name])
            elif name in _VOID or attrs.rstrip().endswith('/'): out.append(['raw', m.group(0)])
            else:
                c = re.search(r'\bclass="([^"]*)"', attrs); i = re.search(r'\bid="([^"]*)"', attrs)
                out.append(['open', m.group(0), name, set(c.group(1).split()) if c else set(), i.group(1) if i else ''])
        pos = m.end()
    if pos < len(text): out.append(['text', text[pos:]])
    return out

def _attr(s):
    """Text for an attribute value. A $ is written as &#36; so that nothing that looks for formulas reads the tag."""
    s = re.sub(r'<[^>]+>', '', s)
    return ' '.join(s.split()).replace('"', '&quot;').replace('$', '&#36;')

# ── stacked Keys ──
_KEY = re.compile(r'<div class="givens"([^>]*)>(\s*)<span class="gk">Key</span>(.*?)</div>', flags=re.S)
_MASK = re.compile(r'\$[^$\n]+?\$|<[^<>]+>')
_KEY_VERBS = set('is are was were has have had use uses means knows wants holds counts chosen'.split())
def _key_lead(lead):
    """Is the text before a colon the name of something (symbols, or a term such as "unit square" or "Case 1")? Formulas
    are written M here. A clause ("The method is public too: ...") is not a name: it has a verb, or it is long."""
    words = re.findall(r"[A-Za-z']+", lead)
    return bool(words) and '. ' not in lead and len(' '.join(lead.split())) <= 60 and len(words) <= 9 and not (set(w.lower() for w in words) & _KEY_VERBS)

def key_items(body):
    """A one-line Key read as a list: ('row', name, meaning) for "$a$, $b$: any integers.", for a term such as
    "unit square: a class ..." and for a definition such as "$g = \\gcd(a, n)$." (name $g$, meaning $= \\gcd(a, n)$);
    ('note', sentence) for any other sentence."""
    held = []
    def hold(m): held.append(m.group(0)); return '\x00%d\x01' % (len(held) - 1)
    def back(s): return re.sub(r'\x00(\d+)\x01', lambda m: held[int(m.group(1))], s)
    masked = _MASK.sub(hold, ' '.join(body.split()))
    items = []
    for sent in re.split(r'(?<=\.)\s+', masked):
        sent = sent.strip()
        if not sent: continue
        bare = sent[:-1] if sent.endswith('.') else sent
        m = re.match(r'([^:]+?):\s+(\S.*)$', bare, flags=re.S)
        if m and _key_lead(re.sub(r'\x00(\d+)\x01', lambda k: ' M ' if held[int(k.group(1))].startswith('$') else ' ', m.group(1))):
            items.append(('row', back(m.group(1).strip()), back(m.group(2).strip()))); continue
        m = re.match(r'\x00(\d+)\x01(.*)$', bare, flags=re.S)
        if m and held[int(m.group(1))].startswith('$') and (not m.group(2) or (m.group(2).startswith(', ') and not m.group(2).startswith(', \x00'))) and ': ' not in m.group(2):
            tex = held[int(m.group(1))][1:-1]
            r = _relations(tex)
            if r and r[0] and not r[1]:
                cut = r[0][0][0]; lhs = tex[:cut].strip()
                if lhs and vis_len(lhs) <= 12:
                    items.append(('row', '$' + lhs + '$', '$' + tex[cut:].strip() + '$' + back(m.group(2)))); continue
        items.append(('note', back(sent)))
    return items

def stack_keys(text, log=None):
    """Every Key that is written on one line becomes a stacked Key: one symbol (or group of symbols) per row. A sentence
    that is not "symbols: meaning" stays a sentence: before the rows, between them, or after them, where it stood.
    A Key that is only sentences is left as it is. log, when given, collects (rows, notes) per Key and None for a Key left alone."""
    def one(m):
        body = m.group(3)
        items = key_items(body) if not re.search(r'<(div|p|dl|ul|ol|table)\b', body) else []
        rows = [i for i in items if i[0] == 'row']
        if not rows:
            if log is not None: log.append(None)
            return m.group(0)
        first = next(k for k, i in enumerate(items) if i[0] == 'row'); last = max(k for k, i in enumerate(items) if i[0] == 'row')
        lead = ' '.join(i[1] for i in items[:first]); tail = ' '.join(i[1] for i in items[last + 1:])
        dl = []
        for i in items[first:last + 1]:
            dl.append('<dt>%s</dt><dd>%s</dd>' % (i[1], i[2]) if i[0] == 'row' else '<dd class="kv-n">%s</dd>' % i[1])
        if log is not None: log.append((len(rows), len(items) - len(rows)))
        return ('<div class="givens keyv"%s>%s<span class="gk">Key</span>' % (m.group(1), m.group(2))
                + ('<p class="kv-note kv-first">%s</p>' % lead if lead else '')
                + '<dl class="kv">' + ''.join(dl) + '</dl>'
                + ('<p class="kv-note">%s</p>' % tail if tail else '') + '</div>')
    return _KEY.sub(one, text)

# ── theorem cards ──
_CARD = re.compile(r'(<div class="formula-card thm(?: [^"]*)?")((?:(?!\bid=)[^>])*)(>\s*<div class="fc-title">)(Theorem (\d+)\b(?:(?!</div>).)*)(</div>)', flags=re.S)
def _card_title(inner):
    """"Theorem 2: the division algorithm" from the inside of a card's title (the status pill is not part of it)."""
    return ' '.join(re.sub(r'<span class="status-pill[^>]*>.*?</span>', '', inner, flags=re.S).split())
def card_ids(text):
    """Each theorem card gets the id that citation links point to. A title with a formula in it is also stored as
    text, so that the pop-up can show it."""
    def one(m):
        title = _card_title(m.group(4))
        extra = ' data-ref-title="%s"' % _attr(title) if ('$' in title or '<' in title) else ''
        return '%s id="ref-thm%s"%s%s%s%s%s' % (m.group(1), m.group(5), extra, m.group(2), m.group(3), m.group(4), m.group(6))
    return _CARD.sub(one, text)

def _div_end(text, start):
    """The index just after the </div> that closes the <div ...> starting at start."""
    depth = 0
    for m in re.compile(r'<div\b|</div>').finditer(text, start):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0: return m.end()
    raise ValueError('a <div> that is not closed: ' + text[start:start + 80])

def sheet_theorems(folder):
    """The theorems of one sheet, read from its sources: {'file': the page's file name, 'theorems': {'1': {'title': ..,
    'html': ..}, ..}}. html is the card without its title and without its side notes (p.fc-vars), with a stacked Key
    and no marks: what the pop-up of another sheet shows."""
    out = {}
    for name in CHAIN_PARTS:
        src = _rd(os.path.join(folder, name))
        for m in re.finditer(r'<div class="formula-card thm(?: [^"]*)?"[^>]*>\s*<div class="fc-title">(Theorem (\d+)\b(?:(?!</div>).)*)</div>', src, flags=re.S):
            card = src[m.end():_div_end(src, m.start())]
            card = card[:card.rindex('</div>')]
            card = re.sub(r'<p class="fc-vars"[^>]*>.*?</p>', '', card, flags=re.S)
            card = re.sub(r'<a class="ref"[^>]*>(.*?)</a>', r'\1', card, flags=re.S)
            card = re.sub(r'\s+id="[^"]*"', '', card).replace(TOGGLE_MARK, '')
            card = stack_keys(unmark(' '.join(card.split())))
            title = _card_title(m.group(1))
            title = re.sub(r'^Theorem \d+:?\s*', '', title)
            assert m.group(2) not in out, 'two cards for Theorem %s in %s' % (m.group(2), folder)
            out[m.group(2)] = {'title': title, 'html': card.strip()}
    f = re.search(r"""OUT = .*?['"]([A-Za-z0-9][A-Za-z0-9._-]*\.html)['"]""", _rd(os.path.join(folder, 'assemble.py')))
    assert f, 'no page file name in ' + os.path.join(folder, 'assemble.py')
    return {'file': f.group(1), 'theorems': out}

def series_theorems(root):
    """sheet_theorems for every sheet-N-src folder under root: {'1': {...}, '2': {...}, ...}."""
    out = {}
    for d in sorted(os.listdir(root)):
        m = re.match(r'sheet-(\d+)-src$', d)
        if m and os.path.isfile(os.path.join(root, d, 'tabs_a.html')): out[m.group(1)] = sheet_theorems(os.path.join(root, d))
    return out

def _dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + '\n'

# ── citations ──
_CITE = re.compile(
    r'(?P<used>Used from Sheet (?P<um>\d+):)'
    r'|(?P<x1>Sheet (?P<x1m>\d+), Theorem (?P<x1n>\d+))'
    r"|(?P<x2>Sheet (?P<x2m>\d+)(?:'|&rsquo;|&#8217;|\u2019)s Theorem (?P<x2n>\d+))"
    r'|(?P<x3>Sheet (?P<x3m>\d+),? \((?=Theorems? \d))'
    r'|(?P<x4>Sheet (?P<x4m>\d+), (?=Theorems \d))'
    r'|(?P<pl>Theorems (?P<pln>\d+(?:, \d+)*,? (?:and|or) \d+))'
    r'|(?P<th>Theorem (?P<thn>\d+))')
_NO_LINK_TAGS = set('a button h1 h2 h3 h4 h5 label option summary th select textarea'.split())
_NO_LINK_CLS = set('fc-title proof-head step-label status-pill rl th-m ref-store tab-button'.split())
_NO_CHAIN_TAGS = _NO_LINK_TAGS | set(['td', 'strong'])
_NO_CHAIN_CLS = _NO_LINK_CLS | set('givens readout kv'.split())

class Page(object):
    """The layout of one sheet's static parts. Make one per build, pass every part through part() in page order,
    then add store() after the last part.
      here, shell   the sheet's source folder and the shell folder
      sheet         the sheet's number in its series (None for a sheet that stands alone)
      parts         the sheet's static parts (the files that may hold theorem cards)
      texts         {part name: text} for parts that are held in memory and not read from the folder (a checker that
                    tests changed copies of the sources passes them here)
      chain_parts   the parts in which long chains are stacked
      chain_also    formulas (TeX, as in the source) to stack although the rule would leave them on their line
      chain_keep    formulas to leave on their line although the rule would stack them
    The two lists are usually kept in the sheet's kit_options.json, which the build and verify.py both read."""
    def __init__(self, here, shell, sheet=None, parts=PARTS, chain_parts=CHAIN_PARTS, chain_also=(), chain_keep=(), texts=None):
        self.here, self.shell, self.sheet, self.parts, self.texts = here, shell, sheet, tuple(parts), dict(texts or {})
        opt = os.path.join(here, OPTIONS_FILE)                 # {"chain_also": [...], "chain_keep": [...]}, read by the build and by verify.py
        if os.path.isfile(opt):
            o = json.loads(_rd(opt))
            assert set(o) <= set(['chain_also', 'chain_keep']), 'unknown option in ' + opt
            chain_also = tuple(chain_also) + tuple(o.get('chain_also', ())); chain_keep = tuple(chain_keep) + tuple(o.get('chain_keep', ()))
        self.chain_parts, self.chain_also, self.chain_keep = tuple(chain_parts), tuple(chain_also), tuple(chain_keep)
        self._cards = None; self._theorems = None
        self.keys = []          # per Key: (part, rows, notes), or (part, None, None) for a Key left as sentences
        self.links = []         # (part, 'thm4' or 's2t3', the link text, the words around it)
        self.plain = []         # citations left as text: (part, why, the words around it)
        self.chains = []        # (part, the formula)
        self.cross = {}         # 's2t3' -> (2, 3): statements to copy into the store
        self.ids = set()        # ids the parts carry
        self.problems = []
        self.seen_also, self.seen_keep = set(), set()

    # this sheet's theorems, and the other sheets'
    def cards(self):
        if self._cards is None:
            self._cards = set()
            for name in self.parts:
                p = os.path.join(self.here, name)
                if name in self.texts or os.path.isfile(p):
                    self._cards.update(int(n) for n in re.findall(r'<div class="formula-card thm(?: [^"]*)?"[^>]*>\s*<div class="fc-title">Theorem (\d+)\b',
                                                                  self.texts[name] if name in self.texts else _rd(p)))
        return self._cards
    def theorems(self):
        if self._theorems is None:
            p = os.path.join(self.shell, THEOREMS_FILE)
            self._theorems = json.loads(_rd(p)) if os.path.isfile(p) else {}
        return self._theorems

    def _resolve(self, sheet, n, where):
        """('thm4', None) for this sheet's Theorem 4, ('s2t3', 2) for Sheet 2's Theorem 3, None when there is no such theorem."""
        if sheet is None or sheet == self.sheet:
            if n in self.cards(): return ('thm%d' % n, None)
            self.problems.append('%s: "Theorem %d" is cited, and this sheet has no Theorem %d: %s' % (where[0], n, n, where[1])); return None
        t = self.theorems().get(str(sheet), {}).get('theorems', {})
        if str(n) not in t:
            self.problems.append('%s: Sheet %d, Theorem %d is cited, and %s has no such theorem: %s' % (where[0], sheet, n, THEOREMS_FILE, where[1])); return None
        key = 's%dt%d' % (sheet, n)
        self.cross[key] = (sheet, n)
        return (key, sheet)
    def _a(self, key, sheet, text, small=False):
        cls = 'ref ref-n' if small else 'ref'
        if sheet is None: return '<a class="%s" href="#" data-ref="%s">%s</a>' % (cls, key, text)
        return '<a class="%s" href="%s" target="_blank" rel="noopener" data-ref="%s">%s</a>' % (cls, self.theorems()[str(sheet)]['file'], key, text)

    def _cite(self, part, chunk, stack, used):
        """Links for the citations in one piece of text. used is [sheet, depth] while the text belongs to a
        "Used from Sheet 2:" list; returns the new text and the new used."""
        zone = None
        for name, cls, _id in stack:
            if name in _NO_LINK_TAGS: zone = name
            elif cls & _NO_LINK_CLS: zone = sorted(cls & _NO_LINK_CLS)[0]
            if zone: break
        card = None
        for name, cls, _id in stack:
            m = re.match(r'ref-thm(\d+)$', _id)
            if m: card = int(m.group(1))
        state = {'used': used, 'pend': None}
        def words(m): return ' '.join(re.sub(r'[\x00-\x1f]', ' ', chunk[max(0, m.start() - 60):m.end() + 40]).split())
        def link(m, sheet, n, text, small=False):
            where = (part, words(m))
            if sheet is None and state['used']: sheet = state['used'][0]
            if (sheet is None or sheet == self.sheet) and card == n:
                self.plain.append((part, 'the theorem\'s own card', where[1])); return text
            if zone:
                self.plain.append((part, zone, where[1])); return text
            r = self._resolve(sheet, n, where)
            if not r: return text
            self.links.append((part, r[0], re.sub(r'<[^>]+>', '', text), where[1]))
            return self._a(r[0], r[1], text, small)
        def one(m):
            pend, state['pend'] = state['pend'], None
            if m.group('used'):
                depth = max([k + 1 for k, el in enumerate(stack) if el[0] in ('p', 'li', 'td', 'div')] or [0])
                state['used'] = [int(m.group('um')), depth]; return m.group(0)
            if m.group('x1'): return link(m, int(m.group('x1m')), int(m.group('x1n')), m.group(0))
            if m.group('x2'): return link(m, int(m.group('x2m')), int(m.group('x2n')), m.group(0))
            if m.group('x3') or m.group('x4'):
                state['pend'] = (m.end(), int(m.group('x3m') or m.group('x4m'))); return m.group(0)
            sheet = pend[1] if pend and pend[0] == m.start() else None
            if m.group('pl'):
                return 'Theorems ' + re.sub(r'\d+', lambda d: link(m, sheet, int(d.group(0)), d.group(0), small=True), m.group('pln'))
            return link(m, sheet, int(m.group('thn')), m.group(0))
        return _CITE.sub(one, chunk), state['used']

    def _chain(self, part, toks, k, stack):
        """The formula toks[k], stacked when it is a long chain in running text; takes the punctuation after it along."""
        f = toks[k][1]
        if f.startswith('$$'): return f
        tex = f[1:-1]
        if tex in self.chain_keep: self.seen_keep.add(tex); return f
        force = tex in self.chain_also
        if force: self.seen_also.add(tex)
        names = [el[0] for el in stack]
        if not ('p' in names or 'li' in names): return f
        for name, cls, _id in stack:
            if name in _NO_CHAIN_TAGS or cls & _NO_CHAIN_CLS: return f
        before = toks[k - 1][1] if k and toks[k - 1][0] == 'text' else ''
        after = toks[k + 1][1] if k + 1 < len(toks) and toks[k + 1][0] == 'text' else ''
        if before.rstrip(' ').endswith(('(', '\u201c', '"')) or after.startswith((')', '\u201d', '"')): return f
        tail = re.match(r'[.,;:]?', after).group(0)
        new = stack_chain(tex, tail, force)
        if new is None: return f
        if tail: toks[k + 1][1] = after[len(tail):]
        self.chains.append((part, tex))
        return '<span class="vc">' + new + '</span>'

    def layout(self, part, text):
        """One static part with stacked Keys, citation links and stacked chains (before keep_punct)."""
        log = []
        text = stack_keys(card_ids(text), log)
        self.keys += [(part,) + (k if k else (None, None)) for k in log]
        toks, out, stack, used = _tokens(text), [], [], None
        do_chain = part in self.chain_parts
        for k, t in enumerate(toks):
            if t[0] == 'open':
                stack.append(t[2:])
                if t[4]: self.ids.add(t[4])
                out.append(t[1])
            elif t[0] == 'close':
                for j in range(len(stack) - 1, -1, -1):
                    if stack[j][0] == t[2]:
                        del stack[j:]; break
                if used and len(stack) < used[1]: used = None
                out.append(t[1])
            elif t[0] == 'math': out.append(self._chain(part, toks, k, stack) if do_chain else t[1])
            elif t[0] == 'text':
                new, used = self._cite(part, t[1], stack, used)
                out.append(new)
            else: out.append(t[1])
        return ''.join(out)

    def part(self, name, text, keep_punct):
        """A static part ready for the page: the layout, then the sheet's keep_punct, then the marks and their switch."""
        return page_part(keep_punct(self.layout(name, text)))

    def store(self, keep_punct=lambda t: t):
        """The statements of the other sheets' theorems that this page cites, hidden at the end of the page: the
        pop-up of a citation link reads its text from here."""
        rows = []
        for key in sorted(self.cross, key=lambda k: self.cross[k]):
            if 'ref-' + key in self.ids: continue          # the sheet wrote this entry itself
            sheet, n = self.cross[key]
            th = self.theorems()[str(sheet)]['theorems'][str(n)]
            title = 'Sheet %d, Theorem %d' % (sheet, n) + (': ' + th['title'] if th['title'] else '')
            rows.append('<div id="ref-%s" data-ref-title="%s" data-ref-sheet="%d">%s</div>' % (key, _attr(title), sheet, keep_punct(th['html'])))
        for tex in self.chain_also:
            if tex not in self.seen_also: self.problems.append('chain_also names a formula that is not on the sheet: ' + tex)
        for tex in self.chain_keep:
            if tex not in self.seen_keep: self.problems.append('chain_keep names a formula that is not on the sheet: ' + tex)
        if self.problems: raise AssertionError('proof kit:\n  ' + '\n  '.join(self.problems))
        return ('\n    <div class="ref-store" hidden>\n        ' + '\n        '.join(rows) + '\n    </div>\n') if rows else ''

    def counts(self):
        stacked = [k for k in self.keys if k[1] is not None]
        return {'keys': len(stacked), 'key rows': sum(k[1] for k in stacked), 'key notes': sum(k[2] for k in stacked),
                'keys left as sentences': len(self.keys) - len(stacked),
                'links': len([l for l in self.links if l[1].startswith('thm')]), 'links to other sheets': len([l for l in self.links if not l[1].startswith('thm')]),
                'citations left as text': len(self.plain), 'statements stored': len([k for k in self.cross if 'ref-' + k not in self.ids]),
                'chains stacked': len(self.chains)}
    def summary(self):
        c = self.counts()
        return ('proof kit: %d Keys stacked (%d left as sentences), %d citation links (%d to other sheets), %d long chains stacked'
                % (c['keys'], c['keys left as sentences'], c['links'] + c['links to other sheets'], c['links to other sheets'], c['chains stacked']))

def verify_page(here, shell, sheet=None, parts=PARTS, texts=None, **options):
    """For a sheet's verify.py: runs the layout on the sources and checks the result. Returns (problems, counts);
    the sheet pins the counts, so that a change in what gets stacked or linked is seen and reread.
    Checked here: every citation finds its theorem; every link has a target; a Key that is left on one line has no
    "symbols: meaning" part; the marks rules of check_sources; the kit's files hold the code the page needs;
    and proofkit_theorems.json still says what the sheets' sources say (for the sheets that are next to this one)."""
    kit = Page(here, shell, sheet=sheet, parts=parts, texts=texts, **options)
    done, problems = {}, []
    for name in parts:
        done[name] = kit.layout(name, texts[name] if texts and name in texts else _rd(os.path.join(here, name)))
    try: store = kit.store()
    except AssertionError as e:
        store = ''; problems += str(e).split('\n  ')[1:]
    if store: done['the store'] = store
    problems += check_sources(done)
    for name, text in done.items():
        if re.search(r'<a class="ref[^>]*>\s*<a class="ref', text) or re.search(r'<a class="ref[^>]*>(?:(?!</a>).)*<a ', text, flags=re.S): problems.append('%s: a citation link inside a link' % name)
    css, js_ = _rd(kit_file(shell, 'proofkit.css')), _rd(kit_file(shell, 'proofkit.js'))
    for need in ('.kv {', '.kv dd.kv-n', '.kv dt.kv-w, .kv dd.kv-w', 'a.ref {', '.ref-pop {', '.mk-off {', 'html.mk-hide .mk-on', '.vc {'):
        if need not in css: problems.append('proofkit.css has no rule "%s"' % need)
    for need in ('function refShow', 'function refGo', 'function mkSet', "'lcc-proof-marks'", 'function vcFit', 'VC_MIN = 0.8', 'function kvFit', "classList.add('kv-w')"):
        if need not in js_: problems.append('proofkit.js has no %s' % need)
    root = os.path.dirname(os.path.abspath(here))
    snap = kit.theorems()
    for num, now in sorted(series_theorems(root).items(), key=lambda kv: int(kv[0])) if (sheet is not None and kit.cross) or (sheet is not None and str(sheet) in snap) else []:
        if snap.get(num) != now: problems.append('%s is out of date for Sheet %s: run "python3 proofkit.py --theorems" in the shell folder and rebuild the sheets that cite it' % (THEOREMS_FILE, num))
    return problems, kit.counts()

def report(here, shell, sheet=None, parts=PARTS, **options):
    """Everything the layout does on a sheet, as text to read through before the counts are pinned."""
    kit = Page(here, shell, sheet=sheet, parts=parts, **options)
    out = []
    for name in parts:
        src = _rd(os.path.join(here, name))
        for m in _KEY.finditer(src):
            items = key_items(m.group(3)) if not re.search(r'<(div|p|dl|ul|ol|table)\b', m.group(3)) else []
            out.append('KEY %s%s' % (name, '' if any(i[0] == 'row' for i in items) else '   (left as sentences)'))
            for i in items: out.append('    %-34s | %s' % (i[1][:60], i[2]) if i[0] == 'row' else '    ~ ' + i[1])
        kit.layout(name, src)
    for l in kit.links: out.append('LINK %-12s %-8s [%s]  ...%s...' % (l[0], l[1], l[2], l[3]))
    for p in kit.plain: out.append('TEXT %-12s (%s)  ...%s...' % (p[0], p[1], p[2]))
    for c in kit.chains: out.append('CHAIN %-11s %s' % c)
    for p in kit.problems: out.append('PROBLEM ' + p)
    out.append(kit.summary())
    return '\n'.join(out)

if __name__ == '__main__':
    shell = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1:2] == ['--theorems']:
        root = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(shell)
        data = series_theorems(root)
        with open(os.path.join(shell, THEOREMS_FILE), 'w', encoding='utf-8') as f: f.write(_dump(data))
        print('wrote %s: %s' % (THEOREMS_FILE, ', '.join('Sheet %s: %d theorems' % (k, len(v['theorems'])) for k, v in sorted(data.items(), key=lambda kv: int(kv[0])))))
    elif sys.argv[1:2] == ['--report'] and len(sys.argv) > 2:
        here = os.path.abspath(sys.argv[2]); m = re.search(r'sheet-(\d+)-src', here)
        print(report(here, shell, sheet=int(m.group(1)) if m else None))
    else:
        print('usage: python3 proofkit.py --theorems [series folder]     write %s from the sheets\' sources\n'
              '       python3 proofkit.py --report <sheet-N-src>         list what the layout does on one sheet' % THEOREMS_FILE)
