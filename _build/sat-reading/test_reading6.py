#!/usr/bin/env python3
"""Browser test for SAT Reading 6: Quantitative Evidence.

Usage:  python3 test_reading6.py <built html> reading6_items.json [repo root] [--planted]

Opens the built page in Chrome and uses it the way a student would: every tab, the lesson questions (a miss, the
reason, another try), the own-words box, all 24 quick items, the Practice Section with a known set of picks, the
My Answers tab (score, rows by skill and by type of table or graph, the count of labels on the choices picked, the
key), the reasons shown under each question, reset, saved work after a reload, the Exit Ticket, the results for a
tutor, and phone widths of 390, 360 and 320 before and after scoring. Answers come from the checker's own key in
verify_reading6.py, never from the page. With the repo root it also checks that linked sheets exist.

The tables and graphs get their own checks at every width: each question shows the one the checker expects, no
label is cut off at the edge of its graph, no two labels sit on top of each other, a graph with two lines or two
sets of bars has a key, and no table needs sideways scrolling.

With --planted it breaks a copy of the page in a temporary folder, one way at a time, and confirms that this test
fails each time. Needs Python Playwright and Chrome (path below).
"""
import json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_reading6 as V

CHROME = '/usr/bin/google-chrome'
P1_WORDS = 'Each fall, students at Oak Hill School'
TABS = ['gameplan', 'tables', 'graphs', 'claim', 'skill', 'practice', 'score', 'tips', 'exit']
# what this test picks in the Practice Section: the key, except a chosen miss on four questions and one left blank
MISSES = {1: 0, 3: 0, 5: 1, 9: 2}         # question -> index picked (Q1 A a different row, Q3 A and Q5 B half of what the question asks, Q9 C opposite)
ROW = 'Read a different row, column or line'
TASK = 'Half of what the question asks'
BLANK = 16
OUTSIDE = """() => { const w = window.innerWidth, bad = [];
  document.querySelectorAll('.tab-content.active *').forEach(el => {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    for (let a = el.parentElement; a; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
    if (r.right > w + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(r.right)); });
  return { wide: document.documentElement.scrollWidth > w + 1, bad: bad.slice(0, 4) }; }"""
# the tables and graphs of the open tab: labels inside the graph, no labels on top of each other, a key where two
# things are drawn, no table wider than its box, every graph inside the screen
FIGCHECK = """() => { const out = [], w = window.innerWidth;
  document.querySelectorAll('.tab-content.active .fig').forEach((f, k) => {
    const name = (f.querySelector('.fig-title') || {}).textContent || ('figure ' + k), fr = f.getBoundingClientRect();
    if (!fr.width || !fr.height) return;
    if (fr.right > w + 1 || fr.left < -1) out.push(name + ': wider than the screen');
    const sc = f.querySelector('.fig-scroll');
    if (sc && sc.scrollWidth > sc.clientWidth + 1) out.push(name + ': the table needs sideways scrolling (' + sc.scrollWidth + ' in ' + sc.clientWidth + ')');
    const svg = f.querySelector(':scope > svg');
    if (!svg) { if (!sc) out.push(name + ': neither a table nor a graph'); return; }
    const sr = svg.getBoundingClientRect();
    if (sr.height < 90 || sr.width < 200) out.push(name + ': the graph is too small to read (' + Math.round(sr.width) + ' by ' + Math.round(sr.height) + ')');
    const ts = Array.from(svg.querySelectorAll('text')).map(t => ({ s: t.textContent, r: t.getBoundingClientRect() }));
    ts.forEach(t => { if (t.r.left < sr.left - 1 || t.r.right > sr.right + 1 || t.r.top < sr.top - 1 || t.r.bottom > sr.bottom + 1) out.push(name + ': the label "' + t.s + '" is cut off'); });
    for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) { const a = ts[i].r, b = ts[j].r;
      // the box of a line of text is taller than its letters, so two lines of one label may share a quarter of their height
      if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.25 * Math.min(a.height, b.height)) out.push(name + ': the labels "' + ts[i].s + '" and "' + ts[j].s + '" overlap'); }
    const cols = new Set();
    svg.querySelectorAll('path[class^="fg-b"]').forEach(e => cols.add(e.getAttribute('fill')));
    svg.querySelectorAll('polyline').forEach(e => cols.add(e.getAttribute('stroke')));
    const series = cols.size;
    const key = f.querySelectorAll('.fig-key span').length;
    if (series > 1 && key !== series) out.push(name + ': ' + series + ' things drawn and ' + key + ' in the key');
    if (series <= 1 && key) out.push(name + ': a key for one thing drawn'); });
  return out.slice(0, 6); }"""


class Caught(Exception):
    """Raised at the first failed check when the test is run against a page broken on purpose."""


def run(path, items, root=None, quiet=False, stop=False):
    fails, n = [], [0]

    def ok(cond, msg):
        n[0] += 1
        if not cond:
            fails.append(msg)
            if not quiet:
                print('FAIL', msg)
            if stop:
                raise Caught(msg)
    P = [q for q in items['rq'] if q['group'] == 'practice']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width': 1200, 'height': 900})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto('file://' + os.path.abspath(path))
        pg.wait_for_timeout(600)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        txt = lambda sel: pg.evaluate("s => { var e = document.querySelector(s); return e ? e.textContent : ''; }", sel)

        # ---- tabs
        ok(pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))") == TABS, 'the nine tabs in order')
        for t in TABS:
            pg.click('#btn-' + t)
            ok(pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active') && document.querySelectorAll('.tab-content.active').length === 1", t), 'tab opens: ' + t)
        ok(V.flat(pg.title()) == 'SAT Reading 6: Quantitative Evidence: Interactive Worksheet', 'page title')

        # ---- tables and graphs: the ones the checker expects, in page order, and each one readable on a wide screen
        titles = pg.evaluate("() => Array.from(document.querySelectorAll('.fig .fig-title')).map(e => e.textContent)")
        ok([V.flat(t) for t in titles] == [V.flat(V.FIGS[k]['title']) for k in V.PAGE_FIGS], 'the %d tables and graphs in the order the checker has them' % len(V.PAGE_FIGS))

        def figures(tag):
            for t in TABS:
                go(t)
                bad = pg.evaluate(FIGCHECK)
                ok(not bad, '%s, %s: tables and graphs: %s' % (tag, t, bad))
        figures('wide screen')

        # ---- lesson questions: a miss shows the label and the reason and allows another try; the answer locks the question
        lesson = [q for q in items['rq'] if q['group'] == 'lesson']
        n_l = pg.evaluate("() => document.querySelectorAll('.rlq').length")
        ok(n_l == len(lesson), 'lesson questions on the page: %d' % n_l)
        for i, q in enumerate(lesson):
            ans = 'ABCD'.index(V.LESSON[q['where']])
            miss = (ans + 1) % 4
            tab = pg.evaluate("i => document.querySelectorAll('.rlq')[i].closest('.tab-content').id.slice(4)", i)
            go(tab)
            first = pg.evaluate("i => document.querySelectorAll('.rlq')[i].classList.contains('sumq')", i)
            if first:
                hidden = pg.evaluate("i => getComputedStyle(document.querySelectorAll('.rlq')[i].querySelector('.lq-choices')).display", i)
                ok(hidden == 'none', '%s: choices covered until the student asks' % q['where'])
                if i % 2:
                    pg.evaluate("i => { var e = document.querySelectorAll('.rlq')[i].querySelector('.sum-in'); e.value = 'It says <b>x</b> & more'; }", i)
                pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-go').click()", i)
                note = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-note').innerHTML", i)
                ok(('Your sentence:' in note and '&lt;b&gt;' in note) if i % 2 else 'No sentence typed' in note, '%s: own-words note: %s' % (q['where'], note[:60]))
                shown = pg.evaluate("i => { var q = document.querySelectorAll('.rlq')[i]; return getComputedStyle(q.querySelector('.lq-choices')).display !== 'none' && q.querySelector('.sum-in').readOnly; }", i)
                ok(shown, '%s: choices shown and the sentence kept' % q['where'])
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][miss]][0]
            ok(fb.startswith('Not quite.') and lab.lower() in fb.lower() and 'Try another choice.' in fb and V.flat(q['reasons'][miss])[:25] in V.flat(fb), '%s: a miss shows its label and reason: %s' % (q['where'], fb[:70]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, ans])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            ok(fb.startswith('Correct.') and V.flat(q['reasons'][ans])[:25] in V.flat(fb), '%s: the answer shows its reason: %s' % (q['where'], fb[:60]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            ok(pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i).startswith('Correct.'), '%s: locked once answered' % q['where'])

        # ---- quick items
        quick = {q['where'].split()[-1]: q for q in items['quick']}
        go('gameplan')
        above = pg.evaluate("() => { var c = document.getElementById('tiG1'), p = c.previousElementSibling, f = p && p.matches('.sk-fig') ? p.querySelector('.fig') : null; return f ? {title: f.querySelector('.fig-title').textContent, gap: c.getBoundingClientRect().top - f.getBoundingClientRect().bottom} : null; }")
        ok(above and V.flat(above['title']) == V.flat(V.FIGS['soil']['title']) and 0 <= above['gap'] < 40, 'Game Plan example: its table is printed just above it: %s' % above)
        pg.evaluate("() => document.querySelectorAll('#tiG1 .jump-opt')[2].click()")
        fb = txt('#tiG1 .sk-fb')
        ok(fb.startswith('Not quite.') and ROW in fb, 'Game Plan example: a miss shows its label: ' + fb[:60])
        # ---- nothing is underlined; every choice on the page is the one the checker has; each question shows its table or graph
        go('practice')
        for i, sk in enumerate(V.PRACTICE_SKILL):
            nq = i + 1
            ok(pg.evaluate("n => document.querySelectorAll('#q' + n + ' u').length", nq) == 0, 'Q%d: nothing underlined' % nq)
            on_page = pg.evaluate("n => Array.from(document.querySelectorAll('#q' + n + ' .choice .hl-zone')).map(e => e.textContent)", nq)
            ok([V.flat(c) for c in on_page] == [V.flat(V.shown(c)) for c in P[i]['choices']], 'Q%d: the four choices are the ones in the items file' % nq)
            fig = V.FIGS[V.Q['practice Q%d' % nq][0]]
            got = pg.evaluate("n => { var f = document.querySelectorAll('#q' + n + ' .rq-left .fig'); if (f.length !== 1) return {n: f.length}; var r = f[0].getBoundingClientRect(), t = f[0].querySelector('.fig-title').getBoundingClientRect(), p = document.querySelector('#q' + n + ' .rq-left .rq-text, #q' + n + ' .rq-left p'); return {n: 1, h: r.height, title: f[0].querySelector('.fig-title').textContent, kind: f[0].dataset.fig, top: r.top, ptop: p ? p.getBoundingClientRect().top : null}; }", nq)
            ok(got['n'] == 1 and got['h'] > 90 and V.flat(got['title']) == V.flat(fig['title']) and got['kind'] == fig['type'], 'Q%d: one table or graph, the one the checker expects: %s' % (nq, got))
            ok(got.get('ptop') is None or got['top'] < got['ptop'], 'Q%d: the table or graph comes before the text' % nq)
            stem = pg.evaluate("n => document.querySelector('#q' + n + ' .rq-right .q-stem').textContent", nq)
            ok(('table' in stem) == (fig['type'] == 'table') and ('graph' in stem) == (fig['type'] != 'table'), 'Q%d: the question names a %s: %s' % (nq, 'table' if fig['type'] == 'table' else 'graph', stem[:70]))
        go('skill')
        ok(txt('#skScore') == '0 of 24' and txt('#skDone') == '0 of 24', 'Skill Practice starts at 0 of 24')
        first_try = 0
        for sid in sorted(k for k in V.QUICK if k.startswith('sk')):
            ans = V.QUICK[sid][0]
            q = quick[sid]
            slip = sid in ('skA2', 'skB3', 'skC2', 'skD1', 'skD5')         # this test misses these five on the first try
            if q['item'] == 'tap':
                if slip:
                    w = (ans + 1) % len(q['choices'])
                    pg.evaluate("([s, j]) => document.querySelectorAll('#' + s + ' .tap-seg')[j].click()", [sid, w])
                    fb = txt('#%s .sk-fb' % sid)
                    ok(fb.startswith('Not quite.') and 'Tap a different part.' in fb and V.flat(q['notes'][str(w)])[:20] in V.flat(fb), sid + ': a miss explains and allows another try: ' + fb[-40:])
                pg.evaluate("([s, j]) => document.querySelectorAll('#' + s + ' .tap-seg')[j].click()", [sid, ans])
                fb = txt('#%s .sk-fb' % sid)
                ok(fb.startswith('Correct.') and pg.evaluate("s => document.getElementById(s).classList.contains('done')", sid), sid + ': tapping the answer finishes the item')
            else:
                pick = (ans + 1) % len(q['choices']) if slip else ans
                pg.evaluate("([s, j]) => document.querySelectorAll('#' + s + ' .jump-opt')[j].click()", [sid, pick])
                fb = txt('#%s .sk-fb' % sid)
                ok(fb.startswith('Not quite.' if slip else 'Correct.') and V.flat(q['why'])[:20] in V.flat(fb), sid + ': feedback: ' + fb[:50])
            first_try += 0 if slip else 1
        ok(txt('#skScore') == '%d of 24' % first_try and txt('#skDone') == '24 of 24', 'Skill Practice totals: %s, %s' % (txt('#skScore'), txt('#skDone')))
        ok(len(pg.evaluate("() => Array.from(document.querySelectorAll('.set-count')).map(e => e.textContent)")) == 4, 'four set counters')
        ok(pg.evaluate("() => Array.from(document.querySelectorAll('#tab-skill .sk-item, #tab-skill .jump-item, #tab-skill [id^=sk]')).filter(e => /^sk[A-D][1-6]$/.test(e.id)).every(e => { var f = null; for (var p = e.previousElementSibling; p && !f; p = p.previousElementSibling) f = p.matches('.fig, .sk-fig') ? p : p.querySelector('.fig'); for (var a = e.parentElement; a && !f; a = a.parentElement) for (var p = a.previousElementSibling; p && !f; p = p.previousElementSibling) f = p.matches('.fig, .sk-fig') ? p : p.querySelector('.fig'); return !!f; })"), 'every Skill Practice item has a table or graph above it')

        # ---- phone widths before scoring
        def phones(tag):
            for w in (390, 360, 320):
                pg.set_viewport_size({'width': w, 'height': 800})
                for t in TABS:
                    go(t)
                    r = pg.evaluate(OUTSIDE)
                    ok(not r['wide'] and not r['bad'], '%s, %dpx, %s: page wider than the screen or an element outside it: %s' % (tag, w, t, r['bad']))
                    bad = pg.evaluate(FIGCHECK)
                    ok(not bad, '%s, %dpx, %s: tables and graphs: %s' % (tag, w, t, bad))
                go('practice')
                ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.top >= a.bottom - 1; }"),
                   '%s, %dpx: the question sits under its table and text' % (tag, w))
            pg.set_viewport_size({'width': 1200, 'height': 900})
        phones('before scoring')
        go('practice')
        ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.left >= a.right - 1; }"),
           'on a wide screen the question sits beside its table and text')

        # ---- Practice Section
        ok(txt('#progress').startswith('0 of 16'), 'progress starts at 0 of 16')
        ok(pg.evaluate("() => document.querySelectorAll('.q-each.show, .q-why.show').length") == 0, 'no reasons shown before scoring')
        picks = {}
        for i, L in enumerate(V.PRACTICE):
            nq = i + 1
            if nq == BLANK:
                continue
            picks[nq] = MISSES.get(nq, 'ABCD'.index(L))
            pg.evaluate("([n, j]) => document.querySelector('#c' + n + '_' + j + ' input').click()", [nq, picks[nq]])
        ok(txt('#progress').startswith('15 of 16'), 'progress after 15 answers: ' + txt('#progress'))
        pg.evaluate("() => toggleFlag(5)")

        def scored(tag):
            ok(pg.evaluate("() => document.getElementById('tab-score').classList.contains('active')"), tag + ': scoring opens My Answers')
            ok(txt('#sCorrect') == '11 / 16' and txt('#sBlank') == '1' and txt('#sFlag') == '1', '%s: score %s, blank %s, flagged %s' % (tag, txt('#sCorrect'), txt('#sBlank'), txt('#sFlag')))
            rows = pg.evaluate("() => Array.from(document.querySelectorAll('#skillRows > *')).map(e => e.textContent)")
            ok(len(rows) == 7 and [r for r in rows if r.startswith(items['skill_order'][0])] != [], '%s: seven rows by skill: %d' % (tag, len(rows)))
            kinds = pg.evaluate("() => Array.from(document.querySelectorAll('#placeRows > *')).map(e => e.textContent)")
            ok(len(kinds) == 4 and all(any(k.startswith(x) for k in kinds) for x in ('Table', 'Bar graph', 'Line graph', 'Scatterplot')), '%s: four rows by type of table or graph: %s' % (tag, [k[:14] for k in kinds]))
            miss = pg.evaluate("() => Array.from(document.querySelectorAll('#missRows .miss-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(miss) == 3 and miss[0].startswith('2') and TASK in miss[0] and 'Questions 3, 5' in miss[0] and 'leave out another part' in miss[0], '%s: label count, most frequent first: %s' % (tag, miss[:1]))
            ok(any(ROW in m and 'Question 1' in m and 'belongs to a different row' in m for m in miss) and any('Opposite' in m and 'Question 9' in m for m in miss), '%s: the other two labels: %s' % (tag, miss[1:]))
            key = pg.evaluate("() => Array.from(document.querySelectorAll('#keyBody tr')).map(r => Array.from(r.children).map(c => c.textContent))")
            ok(len(key) == 16 and ''.join(r[3] for r in key) == V.PRACTICE, tag + ': key table matches the checker')
            ok(key[0][4].strip().startswith('A') and key[0][4].count(ROW) == 1, '%s: the missed cell carries its label once: %r' % (tag, key[0][4]))
            ok(pg.evaluate("() => document.querySelectorAll('#keyBody .mtag').length") == 4, tag + ': four labels in the key table')
            ok(key[15][4].strip() == 'blank', tag + ': a blank is shown as blank')
            ok(pg.evaluate("() => document.querySelectorAll('.q-each.show').length") == 16 and pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == 16, tag + ': reasons shown under every question')
            for nq in (1, 2):
                ok(pg.evaluate("([n, j]) => document.getElementById('c' + n + '_' + j).classList.contains('correct')", [nq, 'ABCD'.index(V.PRACTICE[nq - 1])]), '%s: Q%d marks the answer' % (tag, nq))
            ok(pg.evaluate("() => document.getElementById('c1_0').classList.contains('wrong')"), tag + ': Q1 marks the pick that missed')
            go('practice')
            each = pg.evaluate("() => Array.from(document.querySelectorAll('#each1 .each-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(each) == 4 and ROW in each[0] and 'Answer' in each['ABCD'.index(V.PRACTICE[0])] and V.flat(P[0]['reasons'][3])[:30] in V.flat(each[3]), '%s: every choice of Q1 has its label and reason' % tag)
            ok(pg.evaluate("() => { var e = document.querySelector('#each1'); return e.getBoundingClientRect().height > 60; }"), tag + ': the reasons are visible')
        pg.evaluate("() => submitAll()")
        pg.wait_for_timeout(300)
        scored('after scoring')
        phones('after scoring')

        # ---- results for a tutor
        col = pg.evaluate("() => { var c = RK_ADAPTER.collect(), out = {}; c.sections.forEach(s => out[s.key] = s.items.map(i => ({n: i.n, label: i.label, skill: i.skill, mistake: i.mistake, yours: i.yours, note: i.note, ok: i.ok}))); return out; }")
        pr = col.get('practice', [])
        ok(len(pr) == 16 and [x['skill'] for x in pr] == V.PRACTICE_SKILL, 'results: each practice question carries its skill id')
        ok(pr[0].get('mistake') == 'data.other-row-or-column' and '[%s]' % ROW in pr[0]['yours'] and 'The choice picked' in pr[0]['note'], 'results: a missed question carries its mistake id, label and both reasons')
        ok(pr[1].get('mistake') is None and pr[15].get('mistake') is None, 'results: no mistake id on a correct or blank question')
        ok(pr[2].get('mistake') == 'text.half-the-task' and '[%s]' % TASK in pr[2]['yours'] and pr[4].get('mistake') == 'text.half-the-task' and pr[8].get('mistake') == 'text.reversed', 'results: the ids are the ones in the library\'s mistake list: %r' % pr[2].get('yours', '')[:80])
        ok(not any('wrong' in (x.get('yours') or '').lower() for x in pr), 'results: no label a student sees says "wrong"')
        sk_col = col.get('skill', [])
        ok(all(not x.get('mistake') or x['mistake'] in V.MISTAKE_IDS for x in sk_col + pr), 'results: every mistake id is in the list')
        ok([x['skill'] for x in col.get('skill', [])] == [V.QUICK[k][1] for k in sorted(V.QUICK) if k.startswith('sk')], 'results: each Skill Practice item carries its skill id')

        # ---- the results report prints dollar amounts as written: no math renderer in it (report_plain_read.js)
        rep, money = pg.evaluate("""() => { var d = rkgData(), money = [];
            d.sections.forEach(function(s){ s.items.forEach(function(i){
                [i.q, i.yours, i.correct].forEach(function(t){ if (t && t.indexOf('$') >= 0 && money.indexOf(t) < 0) money.push(t); });
                if (i.q && i.q.indexOf('$') >= 0) { i.ok = false; i.answered = true; }      // so that the report prints this text too
            }); });
            return [rkgReportHtml(d), money]; }""")
        esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        ok('window.MathJax' not in rep and not re.search(r'<script[^>]*\ssrc=', rep), 'results report: no math renderer is loaded, so two dollar amounts in one line are not read as a formula')
        ok('<body class="mathjax_ignore tex2jax_ignore">' in rep, 'results report: its body is marked for a math renderer to skip')
        ok(any(t.count('$') >= 2 for t in money) and all(esc(t) in rep for t in money), 'results report: every line with a dollar amount is in it as written (%d lines, %d with two amounts)' % (len(money), sum(t.count('$') >= 2 for t in money)))
        data = re.search(r'<script type="application/json" id="lcc-results">(.*?)</script>', rep, re.S)
        ok(bool(data) and len(json.loads(data.group(1))['sections']) == 3, 'results report: the data for import is still in it')


        # ---- saved work survives a reload, and the labels are not doubled
        pg.reload()
        pg.wait_for_timeout(900)
        go('score')
        scored('after a reload')
        go('skill')
        ok(txt('#skDone') == '24 of 24', 'Skill Practice restored after a reload')

        # ---- reset
        pg.evaluate("() => resetAll()")
        pg.wait_for_timeout(200)
        ok(pg.evaluate("() => document.querySelectorAll('.q-each.show, .q-why.show, .choice.correct, .choice.wrong').length") == 0, 'reset hides the reasons and marks')
        ok(pg.evaluate("() => document.getElementById('missRows').innerHTML") == '' and pg.evaluate("() => getComputedStyle(document.getElementById('scoreBody')).display") == 'none', 'reset clears My Answers')
        ok(pg.evaluate("() => document.querySelectorAll('.q input:checked').length") == 0, 'reset clears the picks')
        # a section with no labeled picks: all correct
        for i, L in enumerate(V.PRACTICE):
            pg.evaluate("([n, j]) => document.querySelector('#c' + n + '_' + j + ' input').click()", [i + 1, 'ABCD'.index(L)])
        pg.evaluate("() => submitAll()")
        pg.wait_for_timeout(200)
        ok(txt('#sCorrect') == '16 / 16' and 'nothing to count' in txt('#missRows'), 'a perfect section: %s, %s' % (txt('#sCorrect'), txt('#missRows')[:40]))
        pg.evaluate("() => resetAll()")

        # ---- Exit Ticket: first pick counts; a miss shows the label, its reason, then the answer
        go('exit')
        ex = [q for q in items['rq'] if q['group'] == 'exit']
        for i, q in enumerate(ex):
            ans = 'ABCD'.index(V.EXIT[i])
            pick = (ans + 1) % 4 if i == 0 else ans
            pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, pick])
            fb = txt('#exit%d .lq-fb' % (i + 1))
            if i == 0:
                lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][pick]][0]
                ok(fb.startswith('Not quite.') and lab.lower() in fb.lower() and 'The answer is %s.' % V.EXIT[i] in fb and V.flat(q['reasons'][ans])[:25] in V.flat(fb), 'exit 1: a miss shows its label, then the answer: ' + fb[:80])
                pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, ans])
                ok(txt('#exit1 .lq-fb').startswith('Not quite.'), 'exit 1: the first pick stands')
            else:
                ok(fb.startswith('Correct.') or 'Correct' in fb[:12], 'exit %d: the answer is accepted: %s' % (i + 1, fb[:40]))
        pg.fill('#ruleBox', 'If a choice has a number, I find that number in the table or graph before I ask whether it fits the claim.')
        ex_col = pg.evaluate("() => { var c = RK_ADAPTER.collect(), s = c.sections.filter(s => s.key === 'exit')[0]; return s ? s.items.map(i => ({skill: i.skill, mistake: i.mistake, ok: i.ok})) : []; }")
        ok([x['skill'] for x in ex_col] == V.EXIT_SKILL and ex_col[0].get('mistake') in V.MISTAKE_IDS and not ex_col[0]['ok'], 'results: exit questions carry skill ids, and the miss its mistake id')

        # ---- no script errors; linked sheets exist
        ok(not errs, 'script errors: %s' % errs[:3])
        if root:
            for l in sorted(V.LINKS):
                if 'learning-curve-collective-resources/' in l and l.endswith('.html'):
                    rel = l.split('learning-curve-collective-resources/')[1]
                    ok(os.path.exists(os.path.join(root, rel)), 'linked sheet is in the library: ' + rel)
            ok(os.path.exists(os.path.join(root, 'index.html')), 'the library home page exists for the back link')
        b.close()
    return n[0], fails


PLANTS = [
    ('the scoring key of question 2 changed', '{"n": 2, "ans": 0,', '{"n": 2, "ans": 1,'),
    ('the reasons never shown after scoring', 'if (!was && submitted) readAfterSubmit();', ''),
    ('the meaning of a label removed', '"Half of what the question asks": "Its data are accurate, but they cover one part of the claim and leave out another part."', '"Half of what the question asks": ""'),
    ('a lesson question checks the other choice', '<div class="lq rlq" data-ans="1" data-skill="quant-table-read-value">', '<div class="lq rlq" data-ans="2" data-skill="quant-table-read-value">'),
    ('the label taken off a choice of question 1', '<label class="choice" id="c1_0" data-m="data.other-row-or-column" data-lab="Read a different row, column or line">', '<label class="choice" id="c1_0">'),
    ('an older mistake id on a choice of question 1', '<label class="choice" id="c1_0" data-m="data.other-row-or-column" data-lab="Read a different row, column or line">', '<label class="choice" id="c1_0" data-m="row" data-lab="Read a different row, column or line">'),
    ('the own-words button does nothing', 'function sumShow(el){', 'function sumShow(el){ return;'),
    ('the exit ticket drops the label on a miss', "if (!lq.classList.contains('rexit') || lq.dataset.done !== '1') return;", 'return;'),
    ('the results lose the skill and mistake tags', 'RK_ADAPTER.__read = true;', 'RK_ADAPTER.__read = true; return;'),
    ('the results report loads the math renderer again', 'rkgReportHtml = function(d){', 'var rkgReportOff = function(d){'),
    ('the results report loses its mark for a math renderer to skip', """.replace('<body>', '<body class="mathjax_ignore tex2jax_ignore">');""", ';'),
    ('the table and question stay side by side on a phone', '@media (max-width: 860px) { .rq-body { grid-template-columns: 1fr; }', '@media (max-width: 1px) { .rq-body { grid-template-columns: 1fr; }'),
    ('the skill id of question 3 changed', '<div class="q rq" id="q3" data-skill="quant-table-complete-claim">', '<div class="q rq" id="q3" data-skill="quant-table-compare">'),
    ('an underline added to question 1', P1_WORDS, '<u>' + P1_WORDS + '</u>'),
    ('the label of a mistake says wrong', '"Half of what the question asks"', '"Wrong half of the question"'),
    ('a lesson miss gives no second try', "' Try another choice.'", "''"),
    ('reset leaves the reasons showing', "skList(document, '.q-each').forEach(function(e){ e.classList.remove('show'); });", ''),
    ('a table too wide for a phone', '.fig-table { border-collapse: collapse;', '.fig-table { min-width: 460px; border-collapse: collapse;'),
    ('the graphs do not shrink on a phone', '.fig > svg { display: block; width: 100%; max-width: 430px;', '.fig > svg { display: block; width: 430px; max-width: 430px;'),
    ('the graph of question 2 swapped for the graph of question 5', None, 'swap-figs'),
    ('the graph taken out of question 4', None, 'drop-fig'),
    ('the key taken off a graph with two lines', None, 'drop-key'),
    ('an axis label too long for its graph', None, 'long-label'),
    ('two labels printed on top of each other', None, 'stack-labels'),
    ('the table of the Game Plan example moved under it', None, 'move-fig'),
]


def planted_page(page, how):
    """The special ways of breaking the page that are not one string swapped for another."""
    def block(n):
        a = page.index('id="q%d"' % n)
        a = page.index('<div class="fig"', a)
        b = page.index('</svg>', a) + len('</svg>')
        b = page.index('</div>', b) + len('</div>') if page[b:b + 6] == '</div>' else b
        return a, b
    if how == 'swap-figs':
        a2, b2 = block(2)
        a5, b5 = block(5)
        return page[:a2] + page[a5:b5] + page[b2:a5] + page[a2:b2] + page[b5:]
    if how == 'drop-fig':
        a, b = block(4)
        return page[:a] + page[b:]
    if how == 'drop-key':
        a = page.index('<div class="fig-key">')
        b = page.index('</div>', a) + len('</div>')
        return page[:a] + page[b:]
    if how == 'long-label':
        a = page.index('id="q2"')
        m = re.compile(r'(<text[^>]*text-anchor="end"[^>]*>)0(</text>)').search(page, a)
        return page[:m.start()] + m.group(1) + '0 minutes on the clock' + m.group(2) + page[m.end():]
    if how == 'stack-labels':
        a = page.index('id="q2"')
        m = re.compile(r'<text x="(\d+)" y="140\.6" text-anchor="end">10</text>').search(page, a)
        return page[:m.start()] + '<text x="%s" y="160.0" text-anchor="end">10</text>' % m.group(1) + page[m.end():]
    if how == 'move-fig':
        a = page.index('<div class="sk-fig">')
        depth, i = 0, a
        while True:
            j = page.find('<div', i + 1)
            k = page.find('</div>', i + 1)
            if j != -1 and j < k:
                depth += 1
                i = j
            else:
                if depth == 0:
                    b = k + len('</div>')
                    break
                depth -= 1
                i = k
        c = page.index('id="tiG1"', b)
        c = page.rfind('<div', 0, c)
        depth, i = 0, c
        while True:
            j = page.find('<div', i + 1)
            k = page.find('</div>', i + 1)
            if j != -1 and j < k:
                depth += 1
                i = j
            else:
                if depth == 0:
                    d = k + len('</div>')
                    break
                depth -= 1
                i = k
        return page[:a] + page[b:d] + page[a:b] + page[d:]
    raise ValueError(how)


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    path, items = args[0], json.load(open(args[1], encoding='utf-8'))
    root = args[2] if len(args) > 2 else None
    if '--planted' in argv:
        page = open(path, encoding='utf-8').read()
        tmp = tempfile.mkdtemp()
        caught = 0
        for name, a, b in PLANTS:
            try:
                broken = planted_page(page, b) if a is None else (page.replace(a, b) if a in page else None)
            except (ValueError, AttributeError):
                broken = None
            if broken is None or broken == page:
                print('could not plant:', name)
                continue
            p = os.path.join(tmp, os.path.basename(path))
            open(p, 'w', encoding='utf-8').write(broken)
            try:
                _, fails = run(p, items, None, quiet=True, stop=True)
            except Caught as e:
                fails = [str(e)]
            except Exception as e:                      # the page is so broken that the test cannot go on: that is a failed test too
                fails = ['the test stopped: ' + str(e).splitlines()[0]]
            caught += 1 if fails else 0
            print('%s: %s' % ('caught' if fails else 'MISSED', name) + ('  (%s)' % fails[0][:90] if fails else ''), flush=True)
        print('planted page errors: %d of %d caught' % (caught, len(PLANTS)))
        return 0 if caught == len(PLANTS) else 1
    n, fails = run(path, items, root)
    print('%s: %d checks, %d failed' % (os.path.basename(path), n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
