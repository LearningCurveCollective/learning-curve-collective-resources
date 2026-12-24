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

A sheet's assemble.py calls:   head = proofkit.head(head, SHELL)           (styles + the two MathJax packages)
                               text = proofkit.page_part(text)             (after keep_punct, for each static part)
                               script += proofkit.js(SHELL)                (after the sheet's own app.js)
A sheet's verify.py calls:     proofkit.unmark(text), proofkit.check_sources({...})
"""
import os, re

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
def head(head_html, shell):
    """Adds the kit's styles (after the sheet's own) and loads MathJax's color and boldsymbol packages with MathJax,
    so that no formula has to fetch a package later: a formula that waits for one can collide with the typeset calls
    the tabs make."""
    assert head_html.count(MJ_OLD) == 1, 'the MathJax settings in head.html changed: update MJ_OLD in proofkit.py'
    assert head_html.count('</style>') == 1
    return head_html.replace(MJ_OLD, MJ_NEW).replace('</style>', _rd(os.path.join(shell, 'proofkit.css')) + '</style>')

def js(shell):
    return _rd(os.path.join(shell, 'proofkit.js'))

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
      1. every Key is stacked (no one-line Key is left) and each has at least one row, no empty symbol or meaning;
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
        for m in re.finditer(r'<div class="givens(?![^"]*keyv)[^"]*"[^>]*>\s*<span class="gk">Key\b', src):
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
