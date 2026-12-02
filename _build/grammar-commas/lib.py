"""Shared helpers for the SAT Grammar comma series (Commas 1 to 3).

Content files call these to build tab HTML. Every helper returns an HTML string.
Text passed in is plain: straight quotes are turned into typographic entities outside tags,
and ___ becomes the blank. The marker {--} becomes an em dash and is only for test material
(example sentences and answer choices that teach or test the dash), never for LCC copy.
"""
import html, json, re

SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
STEM = 'Which choice completes the text so that it conforms to the conventions of Standard English?'
BLANK = '<span class="blank"></span>'
SLOT = '<span class="slot" aria-label="possible comma">&#9634;</span>'
ITEMS = []          # every scored or checkable multiple-choice item, for the key check
SKILL = []          # Skill Practice items, for the results report
TINTS = ['background: rgba(33,68,43,0.06); border-left: 4px solid #21442B;',
         'background: rgba(221,162,94,0.06); border-left: 4px solid #DDA25E;',
         'background: rgba(66,38,13,0.06); border-left: 4px solid #8B5E3C;']


def ty(s):
    """Typographic quotes outside tags; ___ to blank; {--} to em dash."""
    out = []
    for part in re.split(r'(<[^>]+>)', s):
        if part.startswith('<'):
            out.append(part)
            continue
        part = re.sub(r'"([^"]*)"', r'&ldquo;\1&rdquo;', part)
        part = part.replace("'", '&rsquo;')
        out.append(part)
    s = ''.join(out)
    return s.replace('___', BLANK).replace('{--}', '&mdash;').replace('...', '&hellip;').replace('{?}', SLOT)


def plain(s):
    """Plain text for attributes and reports."""
    s = re.sub(r'<[^>]+>', '', s).replace('{--}', '—').replace('___', '_____').replace('{?}', '[ ]')
    return html.unescape(s)


def attr(s):
    return html.escape(plain(s), quote=True)


def attr_html(s):
    """For feedback text read from a data attribute and inserted as HTML."""
    return html.escape(ty(s), quote=True)


def tablink(tab, label):
    return ('<a href="#" class="tab-link" onclick="switchTab(&quot;%s&quot;, document.getElementById(&quot;btn-%s&quot;)); return false;">%s</a>'
            % (tab, tab, label))


def sec(n, title):
    return '<div class="section-header"><div class="section-number">%d</div><h2>%s</h2></div>' % (n, ty(title))


def card(body, green=False, style=''):
    st = 'border-left-color:var(--green-dark);' if green else ''
    st += style
    return '<div class="card"%s>%s</div>' % ((' style="%s"' % st) if st else '', body)


def p(s, style=''):
    return '<p%s>%s</p>' % ((' style="%s"' % style) if style else '', ty(s))


def txt(*lines):
    return '<div class="txt hl-zone">%s</div>' % ''.join('<p>%s</p>' % ty(l) for l in lines)


def hbox(body):
    return '<div class="highlight-box">%s</div>' % body


def idea(s):
    return '<div class="idea-box">%s</div>' % ty(s)


def tech(title, body, k=0):
    return '<div class="technique-section" style="%s"><h3>%s</h3>%s</div>' % (TINTS[k % 3], ty(title), body)


def label(kind):
    cls = {'Concept': 'step-concept', 'Worked Example': 'step-example', 'Try It': 'step-practice'}[kind]
    return '<div class="%s" style="margin-top:14px;"><span class="step-label">%s</span></div>' % (cls, kind)


def tells(items, cols=2):
    cls = 'tell-grid' + (' g3' if cols == 3 else '')
    return '<div class="%s">%s</div>' % (cls, ''.join(
        '<div class="tell"><div class="tell-h">%s</div><div class="tell-b">%s</div></div>' % (ty(h), ty(b)) for h, b in items))


def lq(text, choices, ans, where, tag=''):
    """Inline multiple-choice question with instant feedback (pickChoice)."""
    ITEMS.append({'where': where, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': tag})
    lis = ''.join('<li class="lq-c hl-zone" onclick="pickChoice(this)"><span class="ltr">%s.</span> %s</li>' % ('ABCD'[i], ty(c))
                  for i, c in enumerate(choices))
    return ('<div class="lq" data-ans="%d">%s<p class="lq-stem">%s</p><ol class="lq-choices">%s</ol><div class="lq-fb"></div></div>'
            % (ans, txt(text), STEM, lis))


def walk(body, label_text='Walk through it'):
    return ('<button class="example-toggle" onclick="toggleExample(this)"><span class="arrow">&#9654;</span> %s</button>'
            '<div class="example-body"><div class="highlight-box">%s</div></div>' % (label_text, body))


def check(body, label_text='Check your answer'):
    return ('<button class="solution-toggle" onclick="toggleSolution(this)"><span class="arrow">&#9654;</span> %s</button>'
            '<div class="solution-body"><div class="highlight-box">%s</div></div>' % (label_text, body))


# ------------------------------------------------------------------ new interactions
def _sk(sid, kind, scored, q, correct):
    if scored:
        SKILL.append({'id': sid, 'kind': kind, 'q': plain(q), 'correct': plain(correct)})


def lift(sid, segs, extra, full, kind, why, miss=None, scored=False):
    """Tap the piece that lifts out. The sentence is printed without its commas, in segments."""
    miss = miss or {}
    _sk(sid, 'Lift it out', scored, ' '.join(segs) + '.', full)
    spans = ' '.join('<span role="button" tabindex="0" class="lift-seg" data-t="%s"%s onclick="liftTap(this)" onkeydown="skKey(event, this)">%s</span>'
                     % (attr(ty(s)), (' data-miss="%s"' % attr_html(miss[i])) if i in miss else '', ty(s)) for i, s in enumerate(segs))
    return ('<div class="sk lift" id="%s" data-extra="%d" data-full="%s" data-kind="%s" data-why="%s">'
            '<div class="lift-line">%s<span class="lift-end">.</span></div>'
            '<div class="lift-left"></div><div class="sk-fb"></div></div>'
            % (sid, extra, attr_html(full), attr(kind), attr_html(why), spans))


def place(sid, answer, why, scored=False):
    """Tap the gaps to place commas. In `answer`, {,} is a comma the student places; a plain comma is given."""
    words = answer.split(' ')
    need, out = [], []
    clean_words = []
    for k, w in enumerate(words):
        req = w.endswith('{,}')
        w2 = w[:-3] if req else w
        clean_words.append(w2)
        if req:
            need.append(k)
        gap = ''
        if k < len(words) - 1 and not re.search(r'[,;:]$', w2):
            gap = ('<button type="button" class="gap" data-k="%d" aria-label="comma after %s" onclick="gapTap(this)"></button>'
                   % (k, attr(w2.rstrip(',.'))))
        out.append('<span class="pw">%s%s</span>' % (ty(w2), gap))
    full = answer.replace('{,}', ',')
    bare = ' '.join(clean_words)
    _sk(sid, 'Place the commas', scored, bare, full)
    return ('<div class="sk place" id="%s" data-need="%s" data-full="%s" data-why="%s">'
            '<div class="place-line">%s</div>'
            '<div class="place-actions"><button type="button" class="btn btn-green" onclick="placeCheck(this)">Check</button> '
            '<button type="button" class="btn btn-ghost" onclick="placeShow(this)">Show answer</button> '
            '<span class="place-count"></span></div><div class="sk-fb"></div></div>'
            % (sid, ','.join(map(str, need)), attr_html(full), attr_html(why), ' '.join(out)))


def pair(sid, before, mid, after, is_pair, why, scored=False):
    """Is the highlighted piece between the two commas a pair that lifts out?
    before / mid / after are written without the two commas being tested."""
    left = before + ' ' + after
    full = '%s, %s, %s' % (before, mid, after)
    _sk(sid, 'Pair or not a pair?', scored, full, 'A pair: it lifts out' if is_pair else 'Not a pair: two separate jobs')
    return ('<div class="sk pairq" id="%s" data-pair="%d" data-left="%s" data-why="%s">'
            '<div class="pair-line">%s<span class="pair-mid"><b class="pc">,</b> %s<b class="pc">,</b></span> %s</div>'
            '<div class="pair-actions"><button type="button" class="btn pair-btn" onclick="pairPick(this, 1)">A pair: it lifts out</button> '
            '<button type="button" class="btn pair-btn" onclick="pairPick(this, 0)">Not a pair: two separate jobs</button></div>'
            '<div class="lift-left"></div><div class="sk-fb"></div></div>'
            % (sid, 1 if is_pair else 0, attr_html(left), attr_html(why), ty(before), ty(mid), ty(after)))


def jump(sid, stem, options, ans, tpl, notes=None, scored=False):
    """Choose what follows the closing comma. `tpl` is the sentence with the piece lifted out and {x} for the choice."""
    notes = notes or {}
    _sk(sid, 'Jump the gap', scored, stem, options[ans])
    ITEMS.append({'where': 'jump ' + sid, 'text': plain(stem), 'choices': [plain(o) for o in options], 'ans': ans, 'tag': 'Jump the gap'})
    btns = ' '.join('<button type="button" class="btn jump-opt" data-note="%s" onclick="jumpPick(this)">%s</button>'
                    % (attr_html(notes.get(i, '')), ty(o)) for i, o in enumerate(options))
    return ('<div class="sk jumpq" id="%s" data-ans="%d" data-tpl="%s">'
            '<div class="jump-line">%s</div><div class="jump-actions">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(tpl), ty(stem), btns))


def choose(sid, line, options, ans, why, kind, notes=None, scored=False, qtext=None):
    """Quick choice with a fixed explanation. Same buttons and saved state as the jump item (class jumpq),
    painted by the override in engine_choose.js. `qtext` is the plain wording for the report when `line` relies on markup."""
    notes = notes or {}
    q = line if qtext is None else qtext
    _sk(sid, kind, scored, q, options[ans])
    ITEMS.append({'where': 'choose ' + sid, 'text': plain(q), 'choices': [plain(o) for o in options], 'ans': ans, 'tag': kind})
    btns = ' '.join('<button type="button" class="btn jump-opt" data-note="%s" onclick="jumpPick(this)">%s</button>'
                    % (attr_html(notes.get(i, '')), ty(o)) for i, o in enumerate(options))
    return ('<div class="sk jumpq chooseq" id="%s" data-ans="%d" data-why="%s">'
            '<div class="jump-line">%s</div><div class="jump-actions">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(why), ty(line), btns))


def spot(sid, sentence, ans, why, jobs, scored=False):
    """Find the comma that has no job. Every comma in `sentence` becomes a button. `ans` is the index (from 0) of the comma
    with no job; `jobs` names the job of each comma in order, with None at `ans` (shown when a comma that belongs is tapped).
    Painted by engine_spot.js."""
    parts = sentence.split(',')
    assert len(parts) - 1 == len(jobs) and jobs[ans] is None and all(j for i, j in enumerate(jobs) if i != ans), sid
    full = ''.join(part + (',' if i != ans and i < len(parts) - 1 else '') for i, part in enumerate(parts))
    _sk(sid, 'Find the extra comma', scored, sentence, full)
    out, labels = [], []
    for i, part in enumerate(parts[:-1]):
        head, sep, last = part.rpartition(' ')
        labels.append('the comma after "%s"' % last)
        out.append('%s<span class="pw">%s<button type="button" class="spot-c" data-note="%s" aria-label="comma after %s" onclick="spotTap(this)">,</button></span>'
                   % (ty(head + sep), ty(last), attr_html(jobs[i] or ''), attr(last)))
    out.append(ty(parts[-1]))
    ITEMS.append({'where': 'spot ' + sid, 'text': sentence, 'choices': labels, 'ans': ans, 'tag': 'Find the extra comma'})
    return ('<div class="sk spotq" id="%s" data-ans="%d" data-full="%s" data-why="%s"><div class="spot-line">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(full), attr_html(why), ''.join(out)))


# ------------------------------------------------------------------ practice section
def practice_q(n, text, choices, ans, skill, feature, why):
    ITEMS.append({'where': 'practice Q%d' % n, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': skill + ' / ' + feature})
    labs = ''.join(
        '<label class="choice" id="c%d_%d"><input type="radio" name="q%d" value="%d" onchange="onAnswer()"><span class="ltr">%s.</span>'
        '<span class="hl-zone">%s</span><button class="flag" style="margin-left:auto;" title="Cross out" onclick="strike(event,%d,%d)">&times;</button></label>'
        % (n, i, n, i, 'ABCD'[i], ty(c), n, i) for i, c in enumerate(choices))
    return ('<div class="q" id="q%d"><div class="q-head"><div class="q-num">%d</div><div class="q-stem" style="flex:1;"></div>'
            '<button class="flag" onclick="toggleFlag(%d)">Flag</button></div>%s'
            '<p class="q-stem hl-zone" style="margin:8px 0 4px;">%s</p>%s'
            '<div class="q-why" id="why%d"><span class="skill-tag">%s</span>'
            '<span class="skill-tag" style="background:rgba(221,162,94,0.18);color:#8B5E3C;">%s</span>%s</div></div>'
            % (n, n, n, txt(text), STEM, labs, n, skill, feature, ty(why)))


def exit_q(n, text, choices, ans, why):
    ITEMS.append({'where': 'exit E%d' % n, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': 'Exit Ticket'})
    lis = ''.join('<li class="lq-c hl-zone" onclick="exitPick(this)"><span class="ltr">%s.</span> %s</li>' % ('ABCD'[i], ty(c))
                  for i, c in enumerate(choices))
    return ('<div class="card exit-card"><div class="lq exitq" id="exit%d" data-ans="%d" data-why="%s">'
            '<p style="margin:0 0 4px;"><strong>Question %d</strong></p>%s<p class="lq-stem">%s</p>'
            '<ol class="lq-choices">%s</ol><div class="lq-fb"></div></div></div>'
            % (n, ans, attr_html(why), n, txt(text), STEM, lis))


def dump_items(path):
    json.dump({'items': ITEMS, 'skill': SKILL}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
