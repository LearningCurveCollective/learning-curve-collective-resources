#!/usr/bin/env python3
"""Assemble Number Theory 5: Modular Inverses and Prime Moduli from its parts.
Usage: python3 assemble.py [out.html]
Step 1 runs build_parts.py: it fills the three templates (body_top.tpl.html, tabs_a.tpl.html, tabs_b.tpl.html) with the
cheat-sheet figures and with the inverses, solution lists, Euclid lines and tables computed by nt5.py, and writes
body_top.html, tabs_a.html and tabs_b.html. Edit the templates, never those three files.
Parts (this folder): extra.css, the three templates, fc_data.txt, practice.html,
content_data.py (quizzes, drill, proofs, checklist), app.js, nt5.py, build_parts.py.
Shared shell parts (../shell, ../build or ../_build, whichever holds head.html): head.html, engine.js, fc_markup_example.html, logo-base64.txt,
and the proof kit (proofkit.py, proofkit.css, proofkit.js, proofkit_theorems.json). While the page is assembled, the kit
stacks each Key, turns each citation of a theorem into a link that shows the statement, and stacks long chains of
equalities. The sources keep their plain form; kit_options.json, when present, names formulas the kit treats specially.
On the way into the page, a long inline chain of equalities is cut into formulas that sit side by side, so it can wrap
on a phone (see split_chain below). Set NT_SHOW_SPLITS=1 to list the formulas that were cut."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = next(p for p in (os.path.join(HERE, '..', n) for n in ('shell', 'build', '_build')) if os.path.isfile(os.path.join(p, 'head.html')))
sys.path.insert(0, HERE)
sys.path.insert(1, SHELL)
import content_data as C
import proofkit
import build_parts
build_parts.main()

TITLE = 'Number Theory 5: Modular Inverses and Prime Moduli'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Number-Theory-5-Modular-Inverses-and-Prime-Moduli.html')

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
    t = re.sub(r'\\[a-zA-Z]+', '', t)
    t = re.sub(r'&[a-z]+;', 'x', t)
    return len(re.sub(r'[{}\s\\^_]', '', t))
def chain_cuts(tex):
    cuts, depth, i = [], 0, 0
    while i < len(tex):
        ch = tex[i]
        if ch == '\\':
            m = re.match(r'\\([a-zA-Z]+|.)', tex[i:], flags=re.S)
            if depth == 0 and m.group(1) == 'equiv': cuts.append(i)
            i += len(m.group(0)); continue
        if ch in '({[': depth += 1
        elif ch in ')}]': depth -= 1
        elif ch == '=' and depth == 0: cuts.append(i)
        i += 1
    return cuts if depth == 0 else []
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
    if vis_len(tex) < CHAIN_MIN or re.search(r'\\(text|begin|quad|qquad|boxed|left|right|underbrace|overbrace)(?![a-zA-Z])', tex):
        return m.group(0)
    cuts = [c for c in chain_cuts(tex) if tex[:c].strip()]
    if not cuts:
        return m.group(0)
    pieces = [tex[a:b].strip() for a, b in zip([0] + cuts, cuts + [len(tex)])]
    assert all(pieces) and ''.join(''.join(pieces).split()) == ''.join(tex.split()), tex
    SPLIT_LOG.append(tex)
    return ' '.join('$' + p + '$' for p in pieces)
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

# The proof kit lays out the static parts on their way into the page: stacked Keys, citation links, stacked chains.
KIT = proofkit.Page(HERE, SHELL, sheet=5)
def static_part(name):
    text = stack_tables(rd(os.path.join(HERE, name)))
    bad = re.findall(r'<[^<>]*\$[^<>]*>', text)
    assert not bad, ('a $ inside an HTML tag in ' + name, bad[:3])
    return KIT.part(name, text, keep_punct)

head = rd(os.path.join(SHELL, 'head.html')).replace('{{TITLE}}', TITLE)
assert head.count('</style>') == 1
head = head.replace('</style>', rd(os.path.join(HERE, 'extra.css')) + '</style>')
# The proof kit adds its styles after this sheet's own.
head = proofkit.head(head, SHELL, marks=False)

logo = rd(os.path.join(SHELL, 'logo-base64.txt')).strip()
body_top = static_part('body_top.html').replace('{{LOGO}}', logo)

# flashcard tab: the shared Flashcard Studier markup with this sheet's deck chips
flash = rd(os.path.join(SHELL, 'fc_markup_example.html'))
chips = ''.join(
    '                    <button class="fc-chip" data-filter="%s" onclick="fcSetFilter(\'%s\',this)">%s <span class="fc-n" id="fcn-%s"></span></button>\n'
    % (k, k, C.FC_TOPIC[k], k) for k in C.FC_TOPICS)
flash, n = re.subn(r'(?:[ \t]*<button class="fc-chip" data-filter="(?:sh|bx|qn|tr|ex)".*?</button>\n)+', lambda m: chips, flash, flags=re.S)
assert n == 1, n
old_deck = '<em>Chemistry :: Sheet 2 Periodic Trends and Electrons</em>'
assert flash.count(old_deck) == 1
flash = flash.replace(old_deck, '<em>Number Theory :: Sheet 5 Modular Inverses and Prime Moduli</em>')
fc = rd(os.path.join(HERE, 'fc_data.txt')).strip()
# A long chain on a card is cut into pieces too, so it can wrap on the card; the Anki export then carries the pieces
# side by side. No no-wrap spans are added to the card text.
fc_page = INLINE_RE.sub(split_chain, fc)
flash = ('\n    <!-- ═══════════════ FLASHCARDS ═══════════════ -->\n    ' + flash.strip() + '\n\n'
         + '<script type="text/plain" id="fc-data">\n' + fc_page + '\n</script>\n\n    </div>\n')

# The page needs these drill fields; the rest (the numbers verify.py recomputes each answer from) stay in content_data.py.
DRILL_JS = ('tag', 'type', 'kind', 'q', 'sol', 'ans', 'labels')
assert all(d['type'] in ('num', 'pair', 'tf') for d in C.DRILL)
def js(name, obj):
    return 'var %s = %s;\n' % (name, json.dumps(obj, ensure_ascii=False, indent=1))

data_js = ('\n/* ───────── QUIZ DATA (opts[0] is correct; shuffled on render) ───────── */\n' + js('QUIZ', keep_punct_deep(C.QUIZ))
           + '\n/* ───────── drill, proof builder and checklist data ───────── */\n'
           + js('DRILL', keep_punct_deep([{k: v for k, v in d.items() if k in DRILL_JS} for d in C.DRILL])) + js('DRILL_HINT', keep_punct_deep(C.DRILL_HINT)) + js('PROOFS', keep_punct_deep(C.PROOFS)) + js('CHECKLIST', keep_punct_deep(C.CHECKLIST))
           + '\n' + js('FC_TOPICS', C.FC_TOPICS).replace('\n', ' ').rstrip() + '   // must match the fc-data codes and the deck chips\n'
           + js('FC_TOPIC', C.FC_TOPIC)
           + "var FC_CKEY = 'lcc-nt5-inverses-flashcards-custom';\n"
           + "var FC_KEY = 'lcc-nt5-inverses-flashcards-missed';\n"
           + "var FC_ANKI_DECK = 'Number Theory::Sheet 5 Modular Inverses and Prime Moduli';\n"
           + "var FC_TAGS = 'Number_Theory Modular_Inverses_Prime_Moduli';\n"
           + "var FC_DL = 'nt5_modular_inverses_prime_moduli';\n\n")
assert '</script' not in data_js.lower()

script = '<script>\n' + data_js + rd(os.path.join(SHELL, 'engine.js')) + rd(os.path.join(HERE, 'app.js')) + proofkit.js(SHELL) + '</script>\n'

html = (head.rstrip() + '\n' + body_top + static_part('tabs_a.html') + static_part('tabs_b.html')
        + flash + static_part('practice.html') + KIT.store(keep_punct) + '\n' + script + '</body>\n</html>\n')

# ── lint ──
problems = []
if '{{' in html or '[[' in re.sub(r'<script.*?</script>', '', html, flags=re.S).replace('[[0]', ''):
    pass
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
if os.environ.get('NT_SHOW_SPLITS'):
    for s in SPLIT_LOG: print('   split:', s)
print('%d long inline formulas cut into pieces that can wrap' % len(SPLIT_LOG))
print('wrote %s (%.1f KB), %d flashcards, %d + %d quiz questions, %d drill items, %d proofs'
      % (OUT, len(html.encode('utf-8')) / 1024, len(cards), len(C.QUIZ['qa']), len(C.QUIZ['qb']), len(C.DRILL), len(C.PROOFS)))
print(KIT.summary())
if problems:
    print('LINT PROBLEMS:'); [print('  -', p) for p in problems]; sys.exit(1)
print('lint ok')
