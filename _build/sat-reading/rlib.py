"""Helpers for the SAT Reading series (SAT Reading 3 on).

Built on the comma-series kit in ../grammar-commas (lib.py, engine.js, extra.css, kit_ext.js), the same way the
Words in Context strategy sheet is. This file adds what a reading sheet needs:

- a short text with its own question (a stem per question, an optional line that names a literary source, poems),
- a reason for every answer choice, and a mistake tag on every wrong choice,
- a skill tag on every question and every Skill Practice item,
- the tap-the-sentence item,
- tables and graphs that a question reads data from (SAT Reading 6 on),
- two short texts read together, each under its own label (SAT Reading 8).

Tags. Every question carries the id of one skill from the sheet's SKILLS table. Every wrong choice carries one
mistake from MISTAKES below, which the whole series shares. The names are placeholders until the library has a
shared tagging guide: each is written once, here or in the sheet's SKILLS table, so a rename is one edit.

A question is written with its choices in the order a student sees them: (choice, tag, reason) or
(choice, tag, reason, cite). The tag OK marks the answer. `proof` and `cite` are exact words from the text
(checked by verify): the proof supports the answer, and a cite is the line a wrong choice's reason points to.
"""
import html, json, re
import lib
from lib import *          # noqa: F401,F403  (ty, plain, attr, attr_html, sec, card, p, txt, hbox, idea, tech, label, tells, walk, check, choose, tablink, SITE, ITEMS, SKILL)

OK = 'ok'
# key: (tag id, label a student sees, what it means). Shared by every sheet in the series.
MISTAKES = {
    'narrow': ('too-narrow', 'Too narrow', 'True, but it covers only one part of the text.'),
    'broad': ('too-broad', 'Too broad', 'It makes a bigger claim than the text does.'),
    'notin': ('not-in-text', 'Not in the text', 'It may sound reasonable, but the text does not say it.'),
    'opp': ('reversed', 'Opposite', 'It reverses what the text says.'),
    'strong': ('too-strong', 'Too strong', 'It pushes a claim further than the text does.'),
    'half': ('half-right', 'Half right', 'One part matches the text, and another part does not.'),
    'words': ('topic-word', 'Same words, different claim', 'It reuses words from the text but changes what they say.'),
    'noans': ('true-not-answer', 'Does not answer the question', 'The text says it, but it answers a different question.'),
    'outside': ('outside-knowledge', 'Outside knowledge', 'It may be true in the world, but it is not in this text.'),
}
NEEDS_CITE = {'narrow', 'opp', 'half', 'words', 'noans', 'part', 'task'}   # the reason has to point to words in the text
# Mistakes added after SAT Reading 3 was filed. A sheet that needs one names it with use_mistakes(), so the pages of
# earlier sheets, which print the whole list, do not change when the list grows.
MORE_MISTAKES = {
    'part': ('wrong-part', 'Different part of the text', 'It is true of another part of the text, not the part the question asks about.'),
    # added for SAT Reading 5 (evidence questions); these two were named in the library's mistake list from the start
    'off': ('text.off-claim', 'On the topic, off the claim', 'It is about the same topic, but it does not make the claim more likely or less likely.'),
    'task': ('text.half-the-task', 'Half of what the question asks', 'It fits one part of the claim and leaves out another part.'),
    # added for SAT Reading 6 (tables and graphs); both are named in the library's mistake list under the type "data"
    'row': ('data.other-row-or-column', 'Read a different row, column or line', 'The number is in the table or graph, but it belongs to a different row, column, bar or line.'),
    'scale': ('data.scale-missed', 'Missed the scale or the units', 'It reads the number without the scale or the units that the label gives.'),
    # added for SAT Reading 7 (inferences); both are named in the library's mistake list and point to a logic-of-claims skill
    'ifthen': ('text.reversed-if-then', 'If-then reversed', 'It turns an if-then statement around, or treats something that is needed as if it were enough.'),
    'cause': ('text.link-as-cause', 'Link read as a cause', 'It treats two things that go together as if one of them caused the other.'),
    # added for SAT Reading 8 (two texts); named in the library's mistake list, where it points to the skill cross-text-each-position
    'author': ('text.other-author', "The other author's view", 'It gives one author a view that belongs to the other author, or to people the author disagrees with.'),
}
# The library's mistake list (diagnostic-platform/mistakes.json, 2026-12-25) gave every mistake an id of the form
# type.name. SAT Reading 3 and 4 were filed with the ids above; the list keeps those as older ids. A sheet built after
# the list calls use_guide_ids(), and an earlier sheet starts calling it at its next rebuild.
GUIDE_IDS = {
    'too-narrow': 'text.too-narrow', 'too-broad': 'text.too-broad', 'not-in-text': 'text.not-in-text', 'reversed': 'text.reversed',
    'too-strong': 'text.too-strong', 'half-right': 'text.half-right', 'topic-word': 'text.same-words', 'true-not-answer': 'text.not-the-answer',
    'outside-knowledge': 'text.outside-knowledge', 'wrong-part': 'text.other-part',
}
RQ = []            # one record per reading question, for the checker
QUICK = []         # one record per quick item (tap the sentence, quick choice), for the checker
SKILLS = {}        # label -> skill id; filled by the content file with use_skills()
FIGS = []          # the tables and graphs printed above quick items, for the checker


def use_skills(table):
    SKILLS.update(table)


def use_mistakes(*keys):
    for k in keys:
        MISTAKES[k] = MORE_MISTAKES[k]


def use_guide_ids():
    """Switch every mistake this sheet uses to its id in the library's mistake list. Call it after use_mistakes()."""
    for k, (i, lab, means) in list(MISTAKES.items()):
        MISTAKES[k] = (GUIDE_IDS.get(i, i), lab, means)


def reword(key, means):
    """Sharpen what a mistake means on one sheet. The id and the label stay as they are."""
    i, lab, _ = MISTAKES[key]
    MISTAKES[key] = (i, lab, means)


def mtag(key):
    return '<span class="mtag">%s</span>' % MISTAKES[key][1]


# ------------------------------------------------------------------ small layout helpers
def ext(url, label):
    return '<a href="%s" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">%s &#8594;</a>' % (url, label)


def small(s):
    return p(s, 'margin:0;font-size:14px;')


def steps3(items):
    colors = ['#5E6C39', '#DDA25E', '#8B5E3C']
    return '<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">' + ''.join(
        '<div class="beast-tile" style="border-color:%s;"><div class="beast-letter" style="background:%s;">%d</div>'
        '<div class="beast-name">%s</div><div class="beast-desc">%s</div></div>' % (colors[i], colors[i], i + 1, ty(h), ty(b))
        for i, (h, b) in enumerate(items)) + '</div>'


def table(heads, rows, minw=600, cls=''):
    th = 'text-align:left;'
    td = 'text-align:left;vertical-align:top;'
    head = ''.join('<th style="%s">%s</th>' % (th, h) for h in heads)
    body = ''.join('<tr>' + ''.join('<td style="%s">%s</td>' % (td + ('font-weight:600;color:var(--green-dark);' if i == 0 else ''), ty(c))
                                    for i, c in enumerate(r)) + '</tr>' for r in rows)
    return ('<div class="series-table-wrap" style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin-top:10px;">'
            '<table class="data-table series-table%s" style="min-width:%dpx;width:100%%;"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (' ' + cls if cls else '', minw, head, body)
            + p('On a phone, swipe the table sideways to see every column.', 'font-size:12.5px;color:var(--text-medium);margin:8px 0 0;'))


def notes(rows):
    """Short labeled notes under a text: [(label, note), ...]."""
    return '<div class="read-notes">%s</div>' % ''.join('<span class="rn-k">%s</span><span>%s</span>' % (k, ty(v)) for k, v in rows)


def sktext(t):
    """A short text printed once above several quick items."""
    return '<div class="sk-text">%s</div>' % text_html(t)


# ------------------------------------------------------------------ tables and graphs (SAT Reading 6 on)
# A figure is a dict: type (table, bar, line, scatter), title, html, data (what the checker and the tag file read)
# and words (the title, the labels and the cells as plain text, which a reason may point to).
# Graphs are drawn as inline SVG in a 340-unit-wide box that scales with the page. The three series colors were run
# through the dataviz palette check on a white surface (lightness band, chroma floor, color-vision separation and
# contrast all pass); they are deeper versions of the library's green, gold and copper. A graph has a key when it
# has two or more series, no value labels on the marks (reading the value from the axis is the exercise), and an
# aria-label that states its values for a screen reader. In print, the second series of a bar graph is hatched.
FIG_COLORS = ['#3F7A3A', '#C0870F', '#A8452A']
FIG_CSS = """
/* tables and graphs inside a question */
.fig { margin: 0 0 12px; padding: 10px 12px 8px; background: #fff; border: 1px solid var(--cream-dark); border-radius: 10px; }
.fig-title { font-weight: 700; font-size: 14px; color: var(--text-dark); text-align: center; margin: 0 0 6px; line-height: 1.3; }
.fig-key { display: flex; flex-wrap: wrap; gap: 4px 14px; justify-content: center; font-size: 12.5px; color: var(--text-medium); margin: 0 0 4px; }
.fig-key span { display: inline-flex; align-items: center; gap: 5px; }
.fig-key i { width: 12px; height: 12px; border-radius: 2px; display: inline-block; }
.fig-key svg { width: 26px; height: 12px; margin: 0; display: inline-block; }
.fig > svg { display: block; width: 100%; max-width: 430px; height: auto; margin: 0 auto; }
.fig svg text { font-family: 'Inter', sans-serif; fill: #4A4A4A; font-size: 12px; font-variant-numeric: tabular-nums; }
.fig svg text.fg-ax { font-size: 12.5px; fill: #2D2D2D; font-weight: 600; }
.fig-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.fig-table { border-collapse: collapse; margin: 0 auto; font-size: 13.5px; font-variant-numeric: tabular-nums; line-height: 1.35; }
.fig-table th, .fig-table td { border: 1px solid #D4D4D4; padding: 5px 9px; text-align: center; }
.fig-table th { background: var(--cream); color: var(--text-dark); font-weight: 700; }
.fig-table tbody th { background: #fff; font-weight: 600; }
.fig-table td:first-child, .fig-table th:first-child { text-align: left; }
.fig-table .nw { white-space: nowrap; }
@media (max-width: 480px) { .fig-table { font-size: 13px; } .fig-table th, .fig-table td { padding: 4px 7px; } }
@media (max-width: 340px) { .fig { padding: 8px 6px 6px; } .fig-table { font-size: 12px; } .fig-table th, .fig-table td { padding: 3px 5px; } }
/* a wide table scrolls inside its own box and never widens the question */
.rq-body > * { min-width: 0; }
.fig-note { font-size: 12px; color: var(--text-medium); margin: 6px 0 0; text-align: center; }
.sk-fig { margin: 4px 0 12px; }
.sk-fig .fig, .card > .fig, .fig.fig-mid { max-width: 520px; margin-left: auto; margin-right: auto; }
@media print { .fig .fg-b1 { fill: url(#fgHatch); } }
"""
# put once near the top of the page: the hatch that the second series of a bar graph takes in print
# the labels above the two texts of a pair (SAT Reading 8); a sheet with pairs sets CSS = PAIR_CSS
PAIR_CSS = """
/* two texts read together */
.txt.pair .tx-lab { font-weight: 700; font-size: 12px; letter-spacing: 0.8px; text-transform: uppercase; color: var(--green-dark); margin: 0 0 2px; }
.txt.pair .tx-lab.tx-two { margin-top: 12px; padding-top: 10px; border-top: 1px dashed var(--cream-dark); }
.chooseq .jump-line .pv .tx-k { font-weight: 700; color: var(--green-dark); }
"""
FIG_DEFS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><pattern id="fgHatch" width="6" height="6" '
            'patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#F3DFAE"/>'
            '<rect width="2.5" height="6" fill="#8A5F06"/></pattern></defs></svg>')
_W = 340


def _n(v):
    """A number as the page prints it: 1,000 with a comma, 2.5 as typed. A string is printed as it is."""
    if isinstance(v, str):
        return v
    if isinstance(v, float) and v != int(v):
        return '%g' % v
    return format(int(v), ',')


def _fig(kind, title, body, data, words, key='', note=None):
    html_ = ('<div class="fig" data-fig="%s"><div class="fig-title">%s</div>%s%s%s</div>'
             % (kind, ty(title), key, body, '<p class="fig-note">%s</p>' % ty(note) if note else ''))
    return {'type': kind, 'title': plain(title), 'html': html_, 'data': data,
            'words': ' | '.join([plain(title)] + words + ([plain(note)] if note else []))}


def fig_table(title, heads, rows, note=None):
    """A data table. The first column names each row."""
    assert all(len(r) == len(heads) for r in rows), title
    head = ''.join('<th scope="col">%s</th>' % ty(h) for h in heads)
    body = ''.join('<tr>' + ''.join(('<th scope="row"%s>%%s</th>' % (' class="nw"' if len(plain(_n(c))) <= 12 else '') if i == 0 else '<td>%s</td>') % ty(_n(c)) for i, c in enumerate(r)) + '</tr>' for r in rows)
    html_ = '<div class="fig-scroll"><table class="fig-table"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, body)
    cells = [[plain(_n(c)) for c in r] for r in rows]
    return _fig('table', title, html_, {'heads': [plain(h) for h in heads], 'rows': cells}, [plain(h) for h in heads] + [c for r in cells for c in r], note=note)


def _frame(ylabel, ymin, ymax, step, xlabel, bottom):
    """The shared plot frame: gridlines, tick labels and axis titles. Returns (svg parts, left, top, plot width, plot height, total height)."""
    left, top, right = 52, 8, 14
    assert len(plain(ylabel)) <= 24, 'the label on the vertical axis is too long to fit beside the plot: %r' % ylabel
    ph = 150
    pw = _W - left - right
    H = top + ph + bottom
    out = []
    v = ymin
    while v <= ymax + 1e-9:
        y = top + ph * (1 - (v - ymin) / (ymax - ymin))
        out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1"/>' % (left, y, left + pw, y, '#8C8C8C' if abs(v - ymin) < 1e-9 else '#E2E2E2'))
        out.append('<text x="%d" y="%.1f" text-anchor="end">%s</text>' % (left - 8, y + 4, _n(round(v, 6))))
        v += step
    out.append('<text class="fg-ax" transform="translate(12 %.1f) rotate(-90)" text-anchor="middle">%s</text>' % (top + ph / 2, ty(ylabel)))
    if xlabel:
        out.append('<text class="fg-ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (left + pw / 2, H - 6, ty(xlabel)))
    return out, left, top, pw, ph, H


def _xlabels(labels, xs, y):
    out = []
    for lab, x in zip(labels, xs):
        for k, part in enumerate(str(lab).split('\n')):
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (x, y + 14 * k, ty(part)))
    return out


def _svg(parts, H, label):
    return '<svg viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (_W, H, attr(label), ''.join(parts))


def _key(names, marks):
    return '<div class="fig-key">%s</div>' % ''.join('<span>%s%s</span>' % (m, ty(n)) for n, m in zip(names, marks))


_MARK = [lambda x, y, c: '<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s" stroke="#fff" stroke-width="2"/>' % (x, y, c),
         lambda x, y, c: '<rect x="%.1f" y="%.1f" width="8.4" height="8.4" fill="%s" stroke="#fff" stroke-width="2"/>' % (x - 4.2, y - 4.2, c),
         lambda x, y, c: '<path d="M%.1f %.1f l5.4 9.4 h-10.8 z" fill="%s" stroke="#fff" stroke-width="2"/>' % (x, y - 6, c)]


def fig_bar(title, cats, series, ylabel, ymax, step, xlabel=None):
    """A bar graph. `series` is [(name, [one value per category])]; one series needs no key."""
    assert all(len(v) == len(cats) for _, v in series) and len(series) <= 3, title
    lines = max(len(str(c).split('\n')) for c in cats)
    parts, left, top, pw, ph, H = _frame(ylabel, 0, ymax, step, xlabel, 8 + 14 * lines + (20 if xlabel else 4))
    band = pw / len(cats)
    ns = len(series)
    bw = min(24.0, (band * 0.72 - 2 * (ns - 1)) / ns)
    base = top + ph
    centers = []
    for ci in range(len(cats)):
        cx = left + band * (ci + 0.5)
        centers.append(cx)
        x0 = cx - (bw * ns + 2 * (ns - 1)) / 2
        for si, (_, vals) in enumerate(series):
            h = ph * vals[ci] / ymax
            x = x0 + si * (bw + 2)
            if h <= 0:
                continue
            r = min(4.0, bw / 2, h)
            parts.append('<path class="fg-b%d" d="M%.1f %.1f v-%.1f a%.1f %.1f 0 0 1 %.1f -%.1f h%.1f a%.1f %.1f 0 0 1 %.1f %.1f v%.1f z" fill="%s"/>'
                         % (si, x, base, h - r, r, r, r, r, bw - 2 * r, r, r, r, r, h - r, FIG_COLORS[si]))
    parts += _xlabels(cats, centers, base + 16)
    key = _key([n for n, _ in series], ['<i style="background:%s"></i>' % FIG_COLORS[i] for i in range(ns)]) if ns > 1 else ''
    names = [plain(str(c).replace('\n', ' ')) for c in cats]
    said = '; '.join('%s: %s' % (names[ci], ', '.join(('%s %s' % (plain(n), _n(v[ci])) if ns > 1 else _n(v[ci])) for n, v in series)) for ci in range(len(cats)))
    data = {'cats': names, 'series': [[plain(n), list(v)] for n, v in series], 'ylabel': plain(ylabel), 'xlabel': plain(xlabel or ''), 'ymax': ymax, 'step': step}
    words = data['cats'] + [n for n, _ in data['series']] + [data['ylabel'], data['xlabel']]
    return _fig('bar', title, _svg(parts, H, 'Bar graph. %s. %s. %s' % (plain(title), plain(ylabel), said)), data, words, key=key)


def fig_line(title, xs, series, ylabel, ymax, step, xlabel, ymin=0, shared_ok=False):
    """A line graph. `xs` are the labels along the bottom, evenly spaced; `series` is [(name, [one value per label])].

    Two lines that share a point hide one marker behind the other, so the build stops unless `shared_ok` says the
    text of the question tells the reader that the two are equal there."""
    assert all(len(v) == len(xs) for _, v in series) and len(series) <= 3, title
    for i, x in enumerate(xs):
        here = [v[i] for _, v in series]
        assert shared_ok or len(set(here)) == len(here), 'two lines share the point above %s, so one marker hides the other: %s' % (x, title)
    parts, left, top, pw, ph, H = _frame(ylabel, ymin, ymax, step, xlabel, 8 + 13 + 20)
    pos = [left + pw * (i + 0.5) / len(xs) for i in range(len(xs))]
    base = top + ph
    for x in pos:
        parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#8C8C8C" stroke-width="1"/>' % (x, base, x, base + 4))
    for si, (_, vals) in enumerate(series):
        pts = [(x, top + ph * (1 - (v - ymin) / (ymax - ymin))) for x, v in zip(pos, vals)]
        parts.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
                     % (' '.join('%.1f,%.1f' % p_ for p_ in pts), FIG_COLORS[si]))
        parts += [_MARK[si](x, y, FIG_COLORS[si]) for x, y in pts]
    parts += _xlabels(xs, pos, base + 17)
    ns = len(series)
    key = _key([n for n, _ in series], ['<svg viewBox="0 0 26 12" aria-hidden="true"><line x1="1" y1="6" x2="25" y2="6" stroke="%s" stroke-width="2"/>%s</svg>'
                                         % (FIG_COLORS[i], _MARK[i](13, 6, FIG_COLORS[i])) for i in range(ns)]) if ns > 1 else ''
    said = '; '.join('%s: %s' % (plain(n), ', '.join('%s %s' % (plain(str(x)), _n(v)) for x, v in zip(xs, vals))) for n, vals in series)
    data = {'xs': [plain(str(x)) for x in xs], 'series': [[plain(n), list(v)] for n, v in series], 'ylabel': plain(ylabel), 'xlabel': plain(xlabel), 'ymin': ymin, 'ymax': ymax, 'step': step}
    words = data['xs'] + [n for n, _ in data['series']] + [data['ylabel'], data['xlabel']]
    return _fig('line', title, _svg(parts, H, 'Line graph. %s. %s by %s. %s' % (plain(title), plain(ylabel), plain(xlabel), said)), data, words, key=key)


def fig_scatter(title, points, xlabel, ylabel, xmin, xmax, xstep, ymin, ymax, ystep):
    """A scatterplot: one dot for each (x, y) pair."""
    parts, left, top, pw, ph, H = _frame(ylabel, ymin, ymax, ystep, xlabel, 8 + 13 + 20)
    base = top + ph
    v = xmin
    while v <= xmax + 1e-9:
        x = left + pw * (v - xmin) / (xmax - xmin)
        if v > xmin:
            parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#E2E2E2" stroke-width="1"/>' % (x, top, x, base))
        parts.append('<text x="%.1f" y="%d" text-anchor="middle">%s</text>' % (x, base + 17, _n(round(v, 6))))
        v += xstep
    for px, py in points:
        parts.append(_MARK[0](left + pw * (px - xmin) / (xmax - xmin), top + ph * (1 - (py - ymin) / (ymax - ymin)), FIG_COLORS[0]))
    said = '; '.join('%s, %s' % (_n(a), _n(b)) for a, b in points)
    data = {'points': [list(pt) for pt in points], 'xlabel': plain(xlabel), 'ylabel': plain(ylabel), 'xmin': xmin, 'xmax': xmax, 'xstep': xstep, 'ymin': ymin, 'ymax': ymax, 'ystep': ystep}
    return _fig('scatter', title, _svg(parts, H, 'Scatterplot. %s. Each dot gives %s, then %s. %s' % (plain(title), plain(xlabel), plain(ylabel), said)), data, [data['xlabel'], data['ylabel']])


def figblock(fig):
    """A table or a graph printed once above several quick items."""
    FIGS.append({k: fig[k] for k in ('type', 'title', 'data', 'words')})
    return '<div class="sk-fig">%s</div>' % fig['html']


# ------------------------------------------------------------------ texts
def prose(body, intro=None, src=None, fig=None):
    """A prose text. `body` is one paragraph or a list of paragraphs. `src` names a row of the sheet's LIT table.
    `fig` is a table or a graph printed above the text (fig_table, fig_bar, fig_line, fig_scatter)."""
    t = {'kind': 'prose', 'paras': [body] if isinstance(body, str) else list(body), 'intro': intro, 'src': src}
    if fig:
        t['fig'] = fig
    return t


def pair(one, two, intro=None):
    """Two short texts on one subject, printed under the labels Text 1 and Text 2 (Cross-Text Connections).
    Each is one paragraph. The plain text of the pair is the two paragraphs in order, without the labels."""
    return {'kind': 'pair', 'paras': [one, two], 'intro': intro, 'src': None}


def poem(stanzas, intro, src):
    """A poem or part of one. `stanzas` is a list of stanzas, each a list of lines."""
    return {'kind': 'poem', 'stanzas': [list(s) for s in stanzas], 'intro': intro, 'src': src}


def text_plain(t):
    if t['kind'] == 'poem':
        return plain(' '.join(' '.join(st) for st in t['stanzas']))
    return plain(' '.join(t['paras']))


def underlined(t):
    """The underlined words of a text, in order: what a function question points to."""
    raw = ' '.join(' '.join(st) for st in t['stanzas']) if t['kind'] == 'poem' else ' '.join(t['paras'])
    return [plain(x) for x in re.findall(r'<u>(.*?)</u>', raw, flags=re.S)]


def text_html(t):
    intro = '<p class="rq-intro">%s</p>' % ty(t['intro']) if t.get('intro') else ''
    if t['kind'] == 'poem':
        body = ''.join('<p class="pl%s">%s</p>' % (' pbreak' if i else '', '<br>'.join(ty(l) for l in st)) for i, st in enumerate(t['stanzas']))
        return '<div class="txt hl-zone poem">%s%s</div>' % (intro, body)
    if t['kind'] == 'pair':
        body = ''.join('<p class="tx-lab%s">Text %d</p><p>%s</p>' % (' tx-two' if i else '', i + 1, ty(par)) for i, par in enumerate(t['paras']))
        return '<div class="txt hl-zone pair">%s%s</div>' % (intro, body)
    body = ''.join('<p%s>%s</p>' % (' class="pbreak"' if i else '', ty(par)) for i, par in enumerate(t['paras']))
    return (t['fig']['html'] if t.get('fig') else '') + '<div class="txt hl-zone">%s%s</div>' % (intro, body)


# ------------------------------------------------------------------ questions
def rq(text, stem, choices, skill, kind, proof, diff=None):
    """One reading question. `skill` is a label from SKILLS; `kind` is the type of text (for the By text type rows).
    `diff` is the writer's call on difficulty (easy, medium or hard), kept for the sheet's tag file."""
    rows = []
    for c in choices:
        c = tuple(c) + (None,) * (4 - len(c))
        rows.append({'c': c[0], 'tag': c[1], 'why': c[2], 'cite': [c[3]] if isinstance(c[3], str) else list(c[3] or [])})
    keys = [i for i, r in enumerate(rows) if r['tag'] == OK]
    assert len(rows) == 4 and len(keys) == 1, 'four choices and one answer: %r' % stem
    for r in rows:
        assert r['tag'] == OK or r['tag'] in MISTAKES, 'unknown mistake tag %r' % r['tag']
    assert skill in SKILLS, 'unknown skill %r' % skill
    assert diff in (None, 'easy', 'medium', 'hard'), diff
    return {'text': text, 'stem': stem, 'rows': rows, 'ans': keys[0], 'skill': skill, 'kind': kind,
            'proof': [proof] if isinstance(proof, str) else list(proof), 'diff': diff}


def _record(where, q, group):
    t = q['text']
    lib.ITEMS.append({'where': where, 'text': text_plain(t), 'choices': [plain(r['c']) for r in q['rows']], 'ans': q['ans'],
                      'tag': q['skill'] + ' / ' + q['kind']})
    RQ.append({'where': where, 'group': group, 'text': text_plain(t), 'textkind': t['kind'], 'intro': plain(t['intro']) if t.get('intro') else '',
               'src': t.get('src') or '', 'lines': [plain(l) for st in t['stanzas'] for l in st] if t['kind'] == 'poem' else [],
               'stem': plain(q['stem']), 'choices': [plain(r['c']) for r in q['rows']], 'ans': q['ans'],
               'tags': [r['tag'] for r in q['rows']], 'tag_ids': [OK if r['tag'] == OK else MISTAKES[r['tag']][0] for r in q['rows']],
               'reasons': [plain(r['why']) for r in q['rows']], 'cites': [[plain(x) for x in r['cite']] for r in q['rows']],
               'proof': [plain(x) for x in q['proof']], 'skill': q['skill'], 'skill_id': SKILLS[q['skill']], 'kind': q['kind'],
               'under': underlined(t)})
    if q.get('diff'):
        RQ[-1]['difficulty'] = q['diff']
    if t['kind'] == 'pair':
        RQ[-1]['texts'] = [plain(x) for x in t['paras']]
    if t.get('fig'):
        RQ[-1]['fig'] = {k: t['fig'][k] for k in ('type', 'title', 'data', 'words')}


def _li(q, i, r, onclick):
    lab = '' if r['tag'] == OK else ' data-m="%s" data-lab="%s"' % (MISTAKES[r['tag']][0], attr(MISTAKES[r['tag']][1]))
    return ('<li class="lq-c hl-zone"%s data-note="%s" onclick="%s(this)"><span class="ltr">%s.</span> %s</li>'
            % (lab, attr_html(r['why']), onclick, 'ABCD'[i], ty(r['c'])))


def rlesson(q, where, first=False, ask='This text says that &hellip;'):
    """A question inside a lesson: feedback on every pick, with the reason for that choice, and another try after a miss.
    With first=True the choices stay covered until the student has said the answer in their own words; `ask` is the
    hint printed in that box."""
    _record(where, q, 'lesson')
    lis = ''.join(_li(q, i, r, 'readPick') for i, r in enumerate(q['rows']))
    own = ''
    if first:
        n = sum(1 for x in RQ if x['group'] == 'lesson')
        own = ('<div class="sum-row"><label class="sum-lab" for="sum%d">In your own words first</label>'
               '<input type="text" class="sum-in" id="sum%d" autocomplete="off" maxlength="160" placeholder="%s" onkeydown="sumKey(event, this)">'
               '<button type="button" class="btn btn-green sum-go" onclick="sumShow(this)">Show the choices</button></div><div class="sum-note"></div>' % (n, n, ask))
    return ('<div class="lq rlq%s" data-ans="%d" data-skill="%s">%s<p class="lq-stem">%s</p>%s<ol class="lq-choices">%s</ol><div class="lq-fb"></div></div>'
            % (' sumq' if first else '', q['ans'], SKILLS[q['skill']], text_html(q['text']), ty(q['stem']), own, lis))


def rpractice(n, q):
    """A Practice Section question. The reason for each choice is printed under it and shown once the section is scored."""
    _record('practice Q%d' % n, q, 'practice')
    labs, each = '', ''
    for i, r in enumerate(q['rows']):
        wrong = r['tag'] != OK
        m = ' data-m="%s" data-lab="%s"' % (MISTAKES[r['tag']][0], attr(MISTAKES[r['tag']][1])) if wrong else ''
        labs += ('<label class="choice" id="c%d_%d"%s><input type="radio" name="q%d" value="%d" onchange="onAnswer()"><span class="ltr">%s.</span>'
                 '<span class="hl-zone">%s</span><button class="flag" style="margin-left:auto;" title="Cross out" onclick="strike(event,%d,%d)">&times;</button></label>'
                 % (n, i, m, n, i, 'ABCD'[i], ty(r['c']), n, i))
        each += ('<div class="each-row%s" data-i="%d"><span class="each-l">%s.</span><span class="each-b">%s <span class="each-why">%s</span></span></div>'
                 % ('' if wrong else ' each-ok', i, 'ABCD'[i], mtag(r['tag']) if wrong else '<span class="mtag mtag-ok">Answer</span>', ty(r['why'])))
    return ('<div class="q rq" id="q%d" data-skill="%s"><div class="q-head"><div class="q-num">%d</div><div class="q-stem" style="flex:1;"></div>'
            '<button class="flag" onclick="toggleFlag(%d)">Flag</button></div>'
            '<div class="rq-body"><div class="rq-left">%s</div><div class="rq-right"><p class="q-stem hl-zone" style="margin:0 0 4px;">%s</p>%s</div></div>'
            '<div class="q-why" id="why%d"><span class="skill-tag">%s</span>'
            '<span class="skill-tag" style="background:rgba(221,162,94,0.18);color:#8B5E3C;">%s</span>%s</div>'
            '<div class="q-each" id="each%d"><div class="each-h">Every choice</div>%s</div></div>'
            % (n, SKILLS[q['skill']], n, n, text_html(q['text']), ty(q['stem']), labs, n, q['skill'], q['kind'], ty(q['rows'][q['ans']]['why']), n, each))


def rexit(n, q):
    """An Exit Ticket question: the first pick counts, then the reason for that choice and for the answer appear."""
    _record('exit E%d' % n, q, 'exit')
    lis = ''.join(_li(q, i, r, 'exitPick') for i, r in enumerate(q['rows']))
    return ('<div class="card exit-card"><div class="lq exitq rexit" id="exit%d" data-ans="%d" data-skill="%s" data-why="%s">'
            '<p style="margin:0 0 4px;"><strong>Question %d</strong></p>%s<p class="lq-stem">%s</p>'
            '<ol class="lq-choices">%s</ol><div class="lq-fb"></div></div></div>'
            % (n, q['ans'], SKILLS[q['skill']], attr_html(q['rows'][q['ans']]['why']), n, text_html(q['text']), ty(q['stem']), lis))


# ------------------------------------------------------------------ quick items
def _skilled(block, skill):
    return block.replace('<div class="sk ', '<div data-skill="%s" class="sk ' % SKILLS[skill], 1)


def tapline(sid, segs, ans, why, miss, kind, skill, mis, lead=None, scored=False, unit=None):
    """Tap the sentence that does a job (carries the main point, or answers a question). `segs` are the sentences in
    order, `miss` maps the index of every other sentence to the note shown when it is tapped, and `mis` is the mistake
    tag those other sentences carry. `lead` is a line printed above the text, such as the question to answer. `unit` names
    what is tapped when it is not a sentence ("part"), for the line shown after a miss ("Tap a different part.")."""
    assert 0 <= ans < len(segs) and set(miss) == set(range(len(segs))) - {ans}, sid
    assert mis in MISTAKES, sid
    full = ' '.join(segs)
    if scored:
        lib.SKILL.append({'id': sid, 'kind': kind, 'q': plain((lead + ' ' if lead else '') + full), 'correct': plain(segs[ans])})
    QUICK.append({'where': 'tap ' + sid, 'item': 'tap', 'lead': plain(lead or ''), 'text': plain(full), 'choices': [plain(s) for s in segs], 'ans': ans,
                  'why': plain(why), 'notes': {str(i): plain(v) for i, v in miss.items()}, 'tag_ids': [OK if i == ans else MISTAKES[mis][0] for i in range(len(segs))],
                  'skill': skill, 'skill_id': SKILLS[skill], 'kind': kind, 'scored': scored})
    spans = ' '.join('<span role="button" tabindex="0" class="tap-seg"%s data-miss="%s" onclick="tapSeg(this)" onkeydown="skKey(event, this)">%s</span>'
                     % ('' if i == ans else ' data-m="%s"' % MISTAKES[mis][0], attr_html(miss.get(i, '')), ty(s)) for i, s in enumerate(segs))
    head = '<div class="tap-lead">%s</div>' % ty(lead) if lead else ''
    return ('<div data-skill="%s" class="sk tapq" id="%s" data-ans="%d"%s data-why="%s">%s<div class="tap-line">%s</div><div class="sk-fb"></div></div>'
            % (SKILLS[skill], sid, ans, ' data-unit="%s"' % unit if unit else '', attr_html(why), head, spans))


def pick(sid, line, options, key, why, kind, skill, notes=None, scored=False, qtext=None):
    """Quick choice written with the correct option, not its position. `notes` maps a wrong option to (mistake tag, note),
    or to a note alone when the options are labels and not answer choices."""
    assert options.count(key) == 1, '%s: key %r must appear once' % (sid, key)
    ans = options.index(key)
    notes = notes or {}
    assert not set(notes) - set(options), '%s: notes for options that are not there' % sid
    shown, tag_ids = {}, []
    for i, o in enumerate(options):
        v = notes.get(o)
        if i == ans:
            tag_ids.append(OK)
        elif isinstance(v, tuple):
            tag_ids.append(MISTAKES[v[0]][0])
            shown[i] = mtag(v[0]) + ' ' + v[1]
        else:
            tag_ids.append('')
            if v:
                shown[i] = v
    QUICK.append({'where': 'choose ' + sid, 'item': 'choose', 'lead': '', 'text': plain(qtext or line), 'choices': [plain(o) for o in options], 'ans': ans,
                  'why': plain(why), 'notes': {str(i): plain(v) for i, v in shown.items()}, 'tag_ids': tag_ids,
                  'skill': skill, 'skill_id': SKILLS[skill], 'kind': kind, 'scored': scored})
    return _skilled(choose(sid, line, options, ans, why, kind, notes=shown, scored=scored, qtext=qtext), skill)


def dump_all(path, extra=None):
    out = {'items': lib.ITEMS, 'skill': lib.SKILL, 'rq': RQ, 'quick': QUICK,
           'skills': SKILLS, 'mistakes': {k: {'id': v[0], 'label': v[1], 'means': v[2]} for k, v in MISTAKES.items()}}
    if FIGS:
        out['figs'] = FIGS
    out.update(extra or {})
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
