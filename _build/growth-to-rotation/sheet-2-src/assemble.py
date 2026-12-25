#!/usr/bin/env python3
"""Assemble Growth to Rotation 2: Imaginary Numbers and the Geometry of Multiplication from its parts.
Usage: python3 assemble.py [out.html]
Step 1 runs build_parts.py: it fills the templates (start, tab1 to tab5, summary, practice: NAME.tpl.html, and
fc_data.tpl.txt) with the summary figures and with the numbers computed by gr2.py, and writes NAME.html and fc_data.txt.
Edit the templates, never those generated files.
Parts (this folder): extra.css, the templates, content_data.py (quizzes, drill, proofs, checklist), app.js, gr2.py, build_parts.py.
Shared shell parts (../shell, ../build or ../_build, whichever holds head.html): head.html, engine.js, fc_markup_example.html, logo-base64.txt.
The proof kit (proofkit.py, proofkit.css, proofkit.js) is shared with the Number Theory series and is loaded from that
series' shell folder (see KIT_DIR below). While the page is assembled, the kit stacks each Key, turns each citation of a
theorem into a link that shows the statement, and stacks long chains of equalities. The sources keep their plain form;
the statements of Sheet 1's theorems, which this sheet cites, come from proofkit_theorems.json in this series' shell
folder (written by ../_build/g2r_theorems.py, or ../shell/g2r_theorems.py in the library);
kit_options.json, when present, names formulas the kit treats specially.
On the way into the page, a long inline chain of equalities is cut into formulas that sit side by side, so it can wrap
on a phone (see split_chain below). Set GR_SHOW_SPLITS=1 to list the formulas that were cut."""
import math
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = next(p for p in (os.path.join(HERE, '..', n) for n in ('shell', 'build', '_build')) if os.path.isfile(os.path.join(p, 'head.html')))
sys.path.insert(0, HERE)
# The proof kit lives in the shell folder of the Number Theory series: ../../number-theory/shell in the library,
# ../../number-theory/_build in the project files. PROOFKIT_DIR names the folder when the sources are built elsewhere.
KIT_DIR = os.environ.get('PROOFKIT_DIR') or next(p for p in [SHELL] + [os.path.join(HERE, '..', '..', 'number-theory', n) for n in ('shell', 'build', '_build')]
                                                 if os.path.isfile(os.path.join(p, 'proofkit.py')))
sys.path.insert(1, KIT_DIR)
import proofkit
import build_parts
build_parts.main(quiet=bool(os.environ.get('GR_QUIET')))
import content_data as C

TITLE = "Growth to Rotation 2: Imaginary Numbers and the Geometry of Multiplication"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Growth-to-Rotation-2-Imaginary-Numbers-and-the-Geometry-of-Multiplication.html')

def rd(path):
    with open(path, encoding='utf-8') as f:
        return f.read()

# Phones: MathJax does not break an inline formula across lines, so a long chain such as
# "$\tau(1400) = (3 + 1)(2 + 1)(1 + 1) = 24$" would stick out of a narrow box. A long inline formula is cut before each
# "=" or "\equiv" that is not inside brackets, into formulas that sit side by side: "$\tau(1400)$ $= (3 + 1)(2 + 1)(1 + 1)$
# $= 24$". The page can then wrap between the pieces. The sources keep the whole chain, which is what verify.py reads.
CHAIN_MIN = 22          # visible characters; shorter formulas fit a phone line and are left whole
def vis_len(tex):
    t = re.sub(r'\\pmod\s*\{?([^}]*)\}?', r'(mod\1)', tex)
    t = re.sub(r'\\(gcd|lcm|max|min)(?![a-zA-Z])', 'gcd', t)
    t = re.sub(r'\\(cdot|times|mid|nmid|le|ge|ne|equiv|ldots|dots|div|pm)(?![a-zA-Z])', 'x', t)
    t = re.sub(r'\\(cos|sin|tan|ln|log)(?![a-zA-Z])', 'cos', t)
    t = re.sub(r'\\(theta|varphi|pi|alpha|beta|circ|sqrt)(?![a-zA-Z])', 'x', t)
    t = re.sub(r'\\[a-zA-Z]+', '', t)
    t = re.sub(r'&[a-z]+;', 'x', t)
    return len(re.sub(r'[{}\s\\^_]', '', t))
def chain_cuts(tex):
    cuts, depth, i = [], 0, 0
    while i < len(tex):
        ch = tex[i]
        if ch == '\\':
            m = re.match(r'\\([a-zA-Z]+|.)', tex[i:], flags=re.S)
            if depth == 0 and m.group(1) in ('equiv', 'le', 'ge', 'ne', 'approx'): cuts.append(i)
            i += len(m.group(0)); continue
        if ch in '({[': depth += 1
        elif ch in ')}]': depth -= 1
        elif ch == '=' and depth == 0: cuts.append(i)
        i += 1
    return cuts if depth == 0 else []
# A piece can still be too wide for a phone when it is a long sum: "= 60 - 30 - 20 - 12 + 10 + 6 + 4 - 2". est_px is
# a rough width in CSS pixels at the size of the body text; a piece wider than PX_LIMIT is cut before a "+" or "-"
# that is not inside brackets, into pieces of about equal width. A piece that starts with an operator gets an empty
# group in front ("{} + 10 + 6"), so the operator keeps the spacing it has inside a sum, and is joined to the piece
# before it by <wbr> instead of a space, so the sum looks the same as an uncut one until the line breaks.
PX_LIMIT = 228          # the narrowest list item in a worked step is about 265 px wide on a 360 px phone
def est_px(tex):
    t = re.sub(r'\\pmod\s*\{?([^}]*)\}?', r' (mod \1)', tex)
    t = re.sub(r'\\(varphi|gcd|lcm|max|min|sum|prod)(?![a-zA-Z])', lambda m: {'varphi': 'f', 'sum': 'MM', 'prod': 'MM'}.get(m.group(1), 'gcd'), t)
    rel = len(re.findall(r'=|\\(?:equiv|le|ge|ne|approx|mid|nmid)(?![a-zA-Z])|&lt;|&gt;', t))
    binop = len(re.findall(r'(?<=\s)[+\-](?=\s)|\\(?:cdot|times|pm)(?![a-zA-Z])', t))
    t = re.sub(r'&[a-z]+;', '', re.sub(r'\\[a-zA-Z]+', '', t))
    return 9.7 * len(re.findall(r'[A-Za-z0-9]', t)) + 23.7 * binop + 26 * rel + 7.5 * len(re.findall(r'[()\[\]]', t)) + 5 * len(re.findall(r'[,.!]', t))
def sum_cuts(tex):
    cuts, depth, i = [], 0, 0
    while i < len(tex):
        ch = tex[i]
        if ch == '\\':
            m = re.match(r'\\([a-zA-Z]+|.)', tex[i:], flags=re.S)
            i += len(m.group(0)); continue
        if ch in '({[': depth += 1
        elif ch in ')}]': depth -= 1
        elif ch in '+-' and depth == 0 and tex[i - 1:i] == ' ' and tex[i + 1:i + 2] == ' ' and tex[:i].strip() not in ('', '=', '\\equiv', '\\le', '\\ge', '\\ne', '\\approx'): cuts.append(i)
        i += 1
    return cuts if depth == 0 else []
def split_sum(piece):
    w = est_px(piece)
    cuts = sum_cuts(piece) if w > PX_LIMIT else []
    if not cuts:
        return [piece]
    terms = [piece[a:b].strip() for a, b in zip([0] + cuts, cuts + [len(piece)])]
    target = w / math.ceil(w / PX_LIMIT)
    out, cur = [], ''
    for t in terms:
        cand = (cur + ' ' + t).strip()
        if cur and est_px(cand) > target + 8:
            out.append(cur); cur = t
        else:
            cur = cand
    out.append(cur)
    assert ''.join(''.join(out).split()) == ''.join(piece.split()), piece
    return [out[0]] + ['{} ' + q for q in out[1:]]
SPLIT_LOG = []
LIST_MIN, LIST_PIECE = 30, 26      # a plain list of numbers this long is cut after a comma, into pieces of at most LIST_PIECE characters
def split_list(tex):
    items = tex.split(', ')
    pieces, cur = [], []
    for it in items:
        if cur and len(', '.join(cur + [it])) > LIST_PIECE:
            pieces.append(', '.join(cur) + ','); cur = []
        cur.append(it)
    pieces.append(', '.join(cur))
    return pieces
def split_chain(m):
    tex = m.group(1)
    if re.fullmatch(r'\d+(?:, \d+){5,}', tex) and len(tex) >= LIST_MIN:
        pieces = split_list(tex)
        assert ' '.join(pieces) == tex, tex
        SPLIT_LOG.append(tex)
        return ' '.join('$' + p + '$' for p in pieces)
    if (vis_len(tex) < CHAIN_MIN and est_px(tex) <= PX_LIMIT) or re.search(r'\\(text|begin|quad|qquad|boxed|left|right|underbrace|overbrace)(?![a-zA-Z])', tex):
        return m.group(0)
    cuts = [c for c in chain_cuts(tex) if tex[:c].strip()]
    pieces = [tex[a:b].strip() for a, b in zip([0] + cuts, cuts + [len(tex)])]
    assert all(pieces) and ''.join(''.join(pieces).split()) == ''.join(tex.split()), tex
    pieces = [q for piece in pieces for q in split_sum(piece)]
    if len(pieces) == 1:
        return m.group(0)
    SPLIT_LOG.append(tex)
    # a piece cut from a sum follows the piece before it with no word space (the empty group already gives the operator
    # its space); <wbr> lets the line break there
    return ''.join(('<wbr>' if p.startswith('{} ') else ' ' if i else '') + '$' + p + '$' for i, p in enumerate(pieces))
INLINE_RE = re.compile(r'(?<![$\\])\$(?!\$)([^$\n]+?)\$(?!\$)')

# A formula and the punctuation after it stay on one line (style guide): wrap "$...$." in a no-wrap span.
# Display math, the flashcard data (it is exported to Anki) and scripts are left alone.
PUNCT_RE = re.compile(r'([(\u201c"]?)(\$(?!\$)[^$\n]+?\$)([.,;:?!)\u201d"]+)')
def keep_punct(text):
    parts = re.split(r'(\$\$.+?\$\$)', text, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = INLINE_RE.sub(split_chain, parts[i])
        parts[i] = PUNCT_RE.sub(lambda m: '<span class="nw">' + m.group(0) + '</span>', parts[i])
    return ''.join(parts)
def keep_punct_deep(obj):
    if isinstance(obj, str):
        return keep_punct(obj)
    if isinstance(obj, list):
        return [keep_punct_deep(x) for x in obj]
    if isinstance(obj, dict):
        return {k: keep_punct_deep(v) for k, v in obj.items()}
    return obj
# Phones: a comparison table becomes a stack of rows, and each cell carries its column heading.
# This copies each heading into its cells as a small label that only shows at phone width.
def stack_tables(text):
    def one(m):
        table = m.group(0)
        rows = re.findall(r'<tr[^>]*>.*?</tr>', table, flags=re.S)
        heads = re.findall(r'<th[^>]*>(.*?)</th>', rows[0], flags=re.S)
        assert heads, 'table.cmp without a heading row'
        out = table.replace(rows[0], rows[0].replace('<tr', '<tr class="hrow"', 1), 1)
        for row in rows[1:]:
            cells = re.findall(r'<td([^>]*)>(.*?)</td>', row, flags=re.S)
            assert len(cells) == len(heads), ('table.cmp row with a different number of cells', row[:80])
            new_row, k = row, 0
            def cell(mc):
                nonlocal k
                h = heads[k].strip(); k += 1
                body = mc.group(2)
                if not body.strip():
                    return '<td%s class="empty">%s</td>' % (mc.group(1), body)
                if not h:
                    return '<td%s>%s</td>' % (mc.group(1), body)
                return '<td%s><span class="th-m">%s</span>%s</td>' % (mc.group(1), h, body)
            new_row = re.sub(r'<td([^>]*)>(.*?)</td>', cell, row, flags=re.S)
            out = out.replace(row, new_row, 1)
        return out
    return re.sub(r'<table class="cmp[^"]*">.*?</table>', one, text, flags=re.S)

KIT_PARTS = ('start.html', 'tab1.html', 'tab2.html', 'tab3.html', 'tab4.html', 'tab5.html', 'summary.html', 'practice.html')
KIT = proofkit.Page(HERE, SHELL, sheet=2, parts=KIT_PARTS, chain_parts=KIT_PARTS[1:6])      # long chains are stacked in the five teaching tabs

def static_part(name):
    text = stack_tables(rd(os.path.join(HERE, name)))
    bad = re.findall(r'<[^<>]*\$[^<>]*>', text)
    assert not bad, ('a $ inside an HTML tag in ' + name, bad[:3])
    return KIT.part(name, text, keep_punct)

head = rd(os.path.join(SHELL, 'head.html')).replace('{{TITLE}}', TITLE)
assert head.count('</style>') == 1
head = head.replace('</style>', rd(os.path.join(HERE, 'extra.css')) + '</style>')
head = proofkit.head(head, SHELL, marks=False)

logo = rd(os.path.join(SHELL, 'logo-base64.txt')).strip()
body_top = static_part('start.html').replace('{{LOGO}}', logo)

# flashcard tab: the shared Flashcard Studier markup with this sheet's deck chips
flash = rd(os.path.join(SHELL, 'fc_markup_example.html'))
chips = ''.join(
    '                    <button class="fc-chip" data-filter="%s" onclick="fcSetFilter(\'%s\',this)">%s <span class="fc-n" id="fcn-%s"></span></button>\n'
    % (k, k, C.FC_TOPIC[k], k) for k in C.FC_TOPICS)
flash, n = re.subn(r'(?:[ \t]*<button class="fc-chip" data-filter="(?:sh|bx|qn|tr|ex)".*?</button>\n)+', lambda m: chips, flash, flags=re.S)
assert n == 1, n
old_deck = '<em>Chemistry :: Sheet 2 Periodic Trends and Electrons</em>'
assert flash.count(old_deck) == 1
flash = flash.replace(old_deck, "<em>From Growth to Rotation :: Sheet 2 Imaginary Numbers and Rotation</em>")
fc = rd(os.path.join(HERE, 'fc_data.txt')).strip()
# A long chain on a card is cut into pieces too, so it can wrap on the card; the Anki export then carries the pieces
# side by side. No no-wrap spans are added to the card text.
PX_LIMIT = 185       # a card face is about 250 px wide on a 360 px phone, and its type is larger
fc_page = INLINE_RE.sub(split_chain, fc)
PX_LIMIT = 228
flash = ('\n    <!-- ═══════════════ FLASHCARDS ═══════════════ -->\n    ' + flash.strip() + '\n\n'
         + '<script type="text/plain" id="fc-data">\n' + fc_page + '\n</script>\n\n    </div>\n')

# The page needs these drill fields; the rest (the numbers verify.py recomputes each answer from) stay in content_data.py.
DRILL_JS = ('tag', 'type', 'kind', 'q', 'sol', 'ans', 'tol')
assert all(d['type'] in ('num', 'tf') for d in C.DRILL)
def narrow(obj, limit):
    """keep_punct_deep with a smaller width limit: a Proof Builder line is about 199 px wide on a 360 px phone."""
    global PX_LIMIT
    PX_LIMIT, keep = limit, PX_LIMIT
    try:
        return keep_punct_deep(obj)
    finally:
        PX_LIMIT = keep
def js(name, obj):
    return 'var %s = %s;\n' % (name, json.dumps(obj, ensure_ascii=False, indent=1))

data_js = ('\n/* ───────── QUIZ DATA (opts[0] is correct; shuffled on render) ───────── */\n' + js('QUIZ', keep_punct_deep(C.QUIZ))
           + '\n/* ───────── drill, proof builder and checklist data ───────── */\n'
           + js('DRILL', keep_punct_deep([{k: v for k, v in d.items() if k in DRILL_JS} for d in C.DRILL])) + js('DRILL_HINT', keep_punct_deep(C.DRILL_HINT)) + js('PROOFS', narrow(C.PROOFS, 165)) + js('CHECKLIST', keep_punct_deep(C.CHECKLIST))
           + '\n' + js('FC_TOPICS', C.FC_TOPICS).replace('\n', ' ').rstrip() + '   // must match the fc-data codes and the deck chips\n'
           + js('FC_TOPIC', C.FC_TOPIC)
           + "var FC_CKEY = 'lcc-gr2-rotation-flashcards-custom';\n"
           + "var FC_KEY = 'lcc-gr2-rotation-flashcards-missed';\n"
           + 'var FC_ANKI_DECK = "From Growth to Rotation::Sheet 2 Imaginary Numbers and Rotation";\n'
           + "var FC_TAGS = 'Growth_to_Rotation Imaginary_Numbers';\n"
           + "var FC_DL = 'gr2_imaginary_numbers';\n\n")
assert '</script' not in data_js.lower()

script = '<script>\n' + data_js + rd(os.path.join(SHELL, 'engine.js')) + rd(os.path.join(HERE, 'app.js')) + proofkit.js(SHELL) + '</script>\n'

html = (head.rstrip() + '\n' + body_top + ''.join(static_part(n + '.html') for n in ('tab1', 'tab2', 'tab3', 'tab4', 'tab5', 'summary'))
        + flash + static_part('practice.html') + KIT.store(keep_punct) + '\n' + script + '</body>\n</html>\n')

# ── lint ──
problems = []
if re.search(r'\[\[(?:D|T|X|XT|A|C|FIG|\$)[:\]]', html): problems.append('leftover [[placeholder]]')
for m in re.finditer(r'<div class="ask"([^>]*)>', html):
    a = dict(re.findall(r'(data-[a-z]+)="([^"]*)"', m.group(1)))
    try:
        assert float(a['data-tol']) > 0; float(a['data-ans'])
    except Exception:
        problems.append('question box without a numeric data-ans and data-tol: ' + m.group(0)[:80])
for m in re.finditer(r'<div class="predict" id="([^"]+)">(.*?)</div>\s*<p class="pr-fb">', html, flags=re.S):
    if m.group(2).count('predictPick(this)') != 3: problems.append('prediction %s does not have three options' % m.group(1))
for ln in re.sub(r'<script.*?</script>', '', html[html.index('<body'):], flags=re.S).split('\n'):
    if re.sub(r'\$\$.*?\$\$', '', ln).count('$') % 2: problems.append('odd number of $ on a line (a stray dollar sign?): ' + ln.strip()[:90])
if '{{' in html: problems.append('leftover {{placeholder}}')
if '—' in html: problems.append('em dash found: %d' % html.count('—'))
body = html[html.index('<body'):]
body_nos = re.sub(r'<script.*?</script>', '', body, flags=re.S)
for tag in ('div', 'table', 'ol', 'ul', 'p', 'span', 'svg', 'button'):
    o = len(re.findall(r'<%s[\s>]' % tag, body_nos)); c = len(re.findall(r'</%s>' % tag, body_nos))
    if o != c: problems.append('%s imbalance: %d open, %d close' % (tag, o, c))
tabs = re.findall(r"switchTab\('([^']+)'", body_nos)
for t in tabs:
    if 'id="tab-%s"' % t not in body_nos: problems.append('missing tab pane ' + t)
cards = [r for r in fc.split('\n---\n')]
for i, r in enumerate(cards):
    p = r.split('|||')
    if len(p) != 3: problems.append('flashcard %d has %d fields' % (i + 1, len(p)))
    elif p[0].strip() not in C.FC_TOPICS: problems.append('flashcard %d topic %r' % (i + 1, p[0].strip()))
    if '\n' in r.strip(): problems.append('flashcard %d has a line break' % (i + 1))
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        if len(q['opts']) != 4: problems.append('%s q%d has %d options' % (qid, i + 1, len(q['opts'])))
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(html)
if os.environ.get('GR_SHOW_SPLITS'):
    for s in SPLIT_LOG: print('   split:', s)
print('%d long inline formulas cut into pieces that can wrap' % len(SPLIT_LOG))
print('wrote %s (%.1f KB), %d flashcards, %d + %d quiz questions, %d drill items, %d proofs'
      % (OUT, len(html.encode('utf-8')) / 1024, len(cards), len(C.QUIZ['qa']), len(C.QUIZ['qb']), len(C.DRILL), len(C.PROOFS)))
if problems:
    print('LINT PROBLEMS:'); [print('  -', p) for p in problems]; sys.exit(1)
print(KIT.summary())
print('lint ok')
