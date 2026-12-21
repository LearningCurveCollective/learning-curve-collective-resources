"""Small helpers for the ACT Reading passage sheet: typographic text, plain text, and page parts.

Text in content_act_reading.py is written with straight quotes. ty() turns them into typographic
entities outside tags, so the copy never has to hold a curly quote or an entity for one.
"""
import html, json, re


def ty(s):
    """Typographic quotes and apostrophes outside tags."""
    out = []
    for part in re.split(r'(<[^>]+>)', s):
        if part.startswith('<'):
            out.append(part)
            continue
        part = re.sub(r'"([^"]*)"', r'&ldquo;\1&rdquo;', part)
        part = part.replace("'", '&rsquo;')
        out.append(part)
    return ''.join(out)


def plain(s):
    """Plain text, for checks and reports."""
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def sec(n, title):
    return '<div class="section-header"><div class="section-number">%d</div><h2>%s</h2></div>' % (n, ty(title))


def card(body, green=False, style=''):
    st = ('border-left-color:var(--green-dark);' if green else '') + style
    return '<div class="card"%s>%s</div>' % ((' style="%s"' % st) if st else '', body)


def p(s, style=''):
    return '<p%s>%s</p>' % ((' style="%s"' % style) if style else '', ty(s))


def tablink(tab, label):
    return '<a href="#" class="tab-link" onclick="goTab(&quot;%s&quot;); return false;">%s</a>' % (tab, label)


def sid(par, sent):
    return '%d.%d' % (par, sent)


def passage_html(C, run, with_map=False):
    """The passage for one strategy tab. Every sentence is a span the student can tap."""
    out = ['<div class="passage-kind">%s</div><div class="passage-title">%s</div>' % (ty(C.PASSAGE_KIND), ty(C.PASSAGE_TITLE)),
           '<div class="pass-key"><span class="k-model">Model proof</span><span class="k-you">Marked by you</span></div>']
    for i, para in enumerate(C.PARAS, 1):
        sents = ' '.join('<span class="sent" data-s="%s">%s</span>' % (sid(i, j), ty(s)) for j, s in enumerate(para, 1))
        mp = ''
        if with_map:
            mp = ('<div class="para-map"><label for="lab-%s-%d">Your label for paragraph %d</label><div class="map-row">'
                  '<input type="text" class="map-in" id="lab-%s-%d" maxlength="80" placeholder="three to eight words" autocomplete="off" '
                  'oninput="arLabel(\'%s\', %d, this)" onkeydown="arLabelKey(event, \'%s\', %d)">'
                  '<button type="button" class="btn btn-green map-go" onclick="arShowLabel(\'%s\', %d)">Compare with a model label</button></div>'
                  '<div class="map-model"></div></div>' % (run, i, i, run, i, run, i, run, i, run, i))
        out.append('<div class="para" data-p="%d"><div class="para-tag"><span class="pmark">Paragraph %d</span><span class="para-label"></span></div>'
                   '<div class="para-cover">%s</div><p>%s</p>%s</div>' % (i, i, ty(C.COVER[run]), sents, mp))
    return ''.join(out)


def walk_html(C, run):
    name = C.RUNS[run]['name']
    n = C.RUN_ORDER.index(run) + 1
    return ('<div class="walk" id="walk-%s" data-run="%s"><div class="walk-bar"><div class="walk-title">Strategy %d: %s</div>'
            '<div class="walk-prog"><span class="walk-step" id="stepno-%s"></span><div class="walk-dots" id="dots-%s"></div></div>'
            '<div class="walk-clock" title="Time on this strategy"><small>Time</small><span id="clock-%s">0:00</span></div>'
            '<button type="button" class="walk-reset" onclick="arReset(\'%s\')">Start this strategy again</button></div>'
            '<div class="walk-grid"><div class="walk-top" id="top-%s"></div>'
            '<div class="walk-passage" id="pass-%s" data-run="%s" aria-label="The passage">%s</div>'
            '<div class="walk-main" id="main-%s" aria-live="polite"></div></div></div>'
            % (run, run, n, name, run, run, run, run, run, run, run, passage_html(C, run, with_map=(run == 'pf')), run))


def data(C):
    """Everything the page script needs, as one JSON-ready dict. HTML strings are already typographic."""
    qs = []
    for q in C.QUESTIONS:
        ans = q['choices'].index(q['key'])
        wrong = {}
        for i, c in enumerate(q['choices']):
            if i != ans:
                tag, text = q['wrong'][c]
                wrong[str(i)] = [tag, ty(text)]
        qs.append({'n': q['n'], 'cat': q['cat'], 'type': ty(q['type']), 'needs': q['needs'], 'scan': q['scan'], 'stem': ty(q['stem']),
                   'choices': [ty(c) for c in q['choices']], 'ans': ans, 'model': q['model'], 'also': q['also'], 'where': ty(q['where']),
                   'own': ty(q['own']), 'right': ty(q['right']), 'wrong': wrong, 'sort_note': ty(q['sort_note']),
                   'how': {k: ty(v) for k, v in q['how'].items()}})
    runs = {}
    for k in C.RUN_ORDER:
        steps = []
        for st in C.RUNS[k]['steps']:
            s = dict(st)
            for f in ('title', 'html'):
                if f in s:
                    s[f] = ty(s[f])
            if 'upto' not in s and k in C.COVERED_AT_START and s['t'] in C.COVERED_AT_START[k]:
                s['upto'] = 0
            steps.append(s)
        runs[k] = {'name': C.RUNS[k]['name'], 'short': ty(C.RUNS[k]['short']), 'steps': steps, 'orderLine': ty(C.order_line(k))}
    return {'order': C.RUN_ORDER, 'cats': C.CATS, 'labels': [ty(x) for x in C.LABELS],
            'bins': [[k, ty(a), ty(b)] for k, a, b in C.BINS], 'fails': {k: [ty(a), ty(b)] for k, (a, b) in C.FAILS.items()},
            'sents': {sid(i, j): plain(ty(s)) for i, para in enumerate(C.PARAS, 1) for j, s in enumerate(para, 1)},
            'questions': qs, 'runs': runs}


def data_script(d):
    return '<script type="application/json" id="ar-data">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
