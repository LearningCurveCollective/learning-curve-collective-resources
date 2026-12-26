#!/usr/bin/env python3
"""Browser test for SAT Reading 8: Cross-Text Connections.

Usage:  python3 test_reading8.py <built html> reading8_items.json [repo root] [--planted]

Opens the built page in Chrome and uses it the way a student would: every tab, the lesson questions (a miss, the
reason, another try), the own-words box with and without a sentence, the two labeled texts of every question and the
underlined claim where a question asks about one, all 26 quick items (with the two pairs of texts printed above
Set C), the Practice Section with a known set of picks, the My Answers tab (score, rows by skill and by type of
text, the count of labels on the choices picked, the key), the reasons shown under each question, reset, saved work
after a reload, the Exit Ticket, the results for a tutor, and phone widths of 390, 360 and 320 before and after
scoring. Answers come from the checker's own key in verify_reading8.py, never from the page. With the repo root it
also checks that linked sheets exist.

With --planted it breaks a copy of the page in a temporary folder, one way at a time, and confirms that this test
fails each time. Needs Python Playwright and Chrome (path below).
"""
import json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_reading8 as V

CHROME = '/usr/bin/google-chrome'
TABS = ['gameplan', 'respond', 'agree', 'relate', 'skill', 'practice', 'score', 'tips', 'exit']
# what this test picks in the Practice Section: the key, except a chosen miss on four questions and one left blank
MISSES = {1: 0, 3: 1, 4: 1, 9: 0}       # question -> index picked (Q1 A and Q4 B opposite, Q3 B the other author's view, Q9 A too strong)
BLANK = 16
OTHER_LABEL = "The other author's view"
OUTSIDE = """() => { const w = window.innerWidth, bad = [];
  document.querySelectorAll('.tab-content.active *').forEach(el => {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    for (let a = el.parentElement; a; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
    if (r.right > w + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(r.right)); });
  return { wide: document.documentElement.scrollWidth > w + 1, bad: bad.slice(0, 4) }; }"""
# the two texts of a question as the page shows them: [labels, paragraphs, underlined parts with the number of the text they are in, label heights]
PAIR = """sel => { var box = document.querySelector(sel + ' .txt.pair'); if (!box) return null;
  var kids = Array.from(box.children), labs = [], paras = [], under = [], heights = [], which = 0;
  kids.forEach(k => { if (k.classList.contains('tx-lab')) { labs.push(k.textContent); heights.push(k.getBoundingClientRect().height); which = labs.length; }
    else { paras.push(k.textContent); k.querySelectorAll('u').forEach(u => under.push([which, u.textContent])); } });
  return { labs: labs, paras: paras, under: under, heights: heights, boxes: document.querySelectorAll(sel + ' .txt.pair').length }; }"""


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

        def pair(sel, q, where):
            """The page shows the question's two texts in one box, labeled, with an underline only where the question asks about one."""
            got = pg.evaluate(PAIR, sel)
            ok(bool(got) and got['boxes'] == 1 and got['labs'] == ['Text 1', 'Text 2'] and len(got['paras']) == 2, '%s: one box with Text 1 and Text 2' % where)
            if not got or len(got['paras']) != 2:
                return
            ok([V.flat(x) for x in got['paras']] == [V.flat(x) for x in q['texts']], '%s: the two texts are the ones in the items file' % where)
            ok(all(h > 8 for h in got['heights']), '%s: both labels can be seen' % where)
            if q['where'] in V.UNDERLINED:
                ok(len(got['under']) == 1 and got['under'][0][0] == 1 and V.flat(got['under'][0][1]) == V.flat(q['under'][0]), '%s: the claim the question asks about is underlined in Text 1: %s' % (where, got['under']))
            else:
                ok(not got['under'], '%s: nothing underlined' % where)

        # ---- tabs
        ok(pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))") == TABS, 'the nine tabs in order')
        for t in TABS:
            pg.click('#btn-' + t)
            ok(pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active') && document.querySelectorAll('.tab-content.active').length === 1", t), 'tab opens: ' + t)
        ok(V.flat(pg.title()) == 'SAT Reading 8: Cross-Text Connections: Interactive Worksheet', 'page title: ' + pg.title())

        # ---- lesson questions: a miss shows the label and the reason and allows another try; the answer locks the question
        lesson = [q for q in items['rq'] if q['group'] == 'lesson']
        n_l = pg.evaluate("() => document.querySelectorAll('.rlq').length")
        ok(n_l == len(lesson), 'lesson questions on the page: %d' % n_l)
        boxes = 0
        for i, q in enumerate(lesson):
            ans = 'ABCD'.index(V.LESSON[q['where']])
            miss = (ans + 1) % 4
            tab = pg.evaluate("i => { var e = document.querySelectorAll('.rlq')[i]; e.id = 'lesson' + i; return e.closest('.tab-content').id.slice(4); }", i)
            ok(tab == V.TAUGHT_TAB[V.LESSON_SKILL[q['where']]], '%s: on the tab that teaches its skill: %s' % (q['where'], tab))
            go(tab)
            pair('#lesson%d' % i, q, q['where'])
            first = pg.evaluate("i => document.querySelectorAll('.rlq')[i].classList.contains('sumq')", i)
            if first:
                hidden = pg.evaluate("i => getComputedStyle(document.querySelectorAll('.rlq')[i].querySelector('.lq-choices')).display", i)
                ok(hidden == 'none', '%s: choices covered until the student asks' % q['where'])
                boxes += 1
                typed = boxes == 1
                if typed:
                    pg.evaluate("i => { var e = document.querySelectorAll('.rlq')[i].querySelector('.sum-in'); e.value = 'It says <b>x</b> & more'; }", i)
                pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-go').click()", i)
                note = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-note').innerHTML", i)
                ok(('Your sentence:' in note and '&lt;b&gt;' in note) if typed else 'No sentence typed' in note, '%s: own-words note: %s' % (q['where'], note[:60]))
                shown = pg.evaluate("i => { var q = document.querySelectorAll('.rlq')[i]; return getComputedStyle(q.querySelector('.lq-choices')).display !== 'none' && q.querySelector('.sum-in').readOnly; }", i)
                ok(shown, '%s: choices shown and the sentence kept' % q['where'])
            on_page = pg.evaluate("i => Array.from(document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')).map(e => e.textContent)", i)
            ok(len(on_page) == 4 and all(V.flat(V.shown(c)) in V.flat(t) for c, t in zip(q['choices'], on_page)), '%s: the four choices are the ones in the items file' % q['where'])
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][miss]][0]
            ok(fb.startswith('Not quite.') and lab.lower() in V.flat(fb).lower() and 'Try another choice.' in fb and V.flat(V.shown(q['reasons'][miss]))[:25] in V.flat(fb), '%s: a miss shows its label and reason: %s' % (q['where'], fb[:70]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, ans])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            ok(fb.startswith('Correct.') and V.flat(V.shown(q['reasons'][ans]))[:25] in V.flat(fb), '%s: the answer shows its reason: %s' % (q['where'], fb[:60]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            ok(pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i).startswith('Correct.'), '%s: locked once answered' % q['where'])
            ok(not pg.evaluate("i => !!document.querySelectorAll('.rlq')[i].querySelector('.rq-intro, .blank')", i), '%s: no source line and no blank' % q['where'])
        ok(boxes == 2, 'two lesson questions ask for the answer in the student\'s own words first: %d' % boxes)

        # ---- quick items
        quick = {q['where'].split()[-1]: q for q in items['quick']}
        go('gameplan')
        ok(pg.evaluate("() => { var b = document.querySelectorAll('#tab-gameplan .txt.pair'); return b.length === 1 && b[0].querySelectorAll('.tx-lab').length === 2; }"), 'Game Plan: the garden example is a pair of labeled texts')
        pg.evaluate("() => document.querySelectorAll('#tiG1 .jump-opt')[0].click()")
        fb = txt('#tiG1 .sk-fb')
        ok(fb.startswith('Not quite.') and OTHER_LABEL in V.flat(fb), 'Game Plan, first item: a miss shows its label: ' + fb[:60])
        ok(pg.evaluate("() => document.getElementById('tiG1').classList.contains('done')") and V.flat(V.shown(quick['tiG1']['why']))[:25] in V.flat(fb), 'Game Plan, first item: one pick finishes the item and shows the explanation')
        pg.evaluate("j => document.querySelectorAll('#tiG2 .jump-opt')[j].click()", V.QUICK['tiG2'][0])
        ok(txt('#tiG2 .sk-fb').startswith('Correct.'), 'Game Plan, second item: the answer is accepted')
        # ---- every question on the page is the one the items file has: its two texts, its underline, its question, its four choices
        go('practice')
        for i, sk in enumerate(V.PRACTICE_SKILL):
            nq = i + 1
            pair('#q%d' % nq, P[i], 'Q%d' % nq)
            on_page = pg.evaluate("n => Array.from(document.querySelectorAll('#q' + n + ' .choice .hl-zone')).map(e => e.textContent)", nq)
            ok([V.flat(c) for c in on_page] == [V.flat(V.shown(c)) for c in P[i]['choices']], 'Q%d: the four choices are the ones in the items file' % nq)
            stem = V.flat(pg.evaluate("n => document.querySelector('#q' + n + ' .rq-right .q-stem').textContent", nq))
            ok(stem == V.flat(V.shown(P[i]['stem'])), 'Q%d: the question is the one in the items file: %s' % (nq, stem[:60]))
            ok(('underlined' in stem) == ('practice Q%d' % nq in V.UNDERLINED), 'Q%d: the question says "underlined" when a claim is underlined' % nq)
            ok(not pg.evaluate("n => !!document.querySelector('#q' + n + ' .rq-intro, #q' + n + ' .blank')", nq), 'Q%d: no source line and no blank' % nq)
        go('skill')
        ok(txt('#skScore') == '0 of 24' and txt('#skDone') == '0 of 24', 'Skill Practice starts at 0 of 24')
        ok(pg.evaluate("() => Array.from(document.querySelectorAll('#tab-skill .sk-text .txt.pair')).filter(b => b.querySelectorAll('.tx-lab').length === 2 && b.getBoundingClientRect().height > 80).length") == 2,
           'Set C prints its two pairs of texts')
        ok(pg.evaluate("() => { var t = document.querySelectorAll('#tab-skill .sk-text'); return t.length === 2 && !!(t[0].compareDocumentPosition(document.getElementById('skC1')) & 4) && !!(t[1].compareDocumentPosition(document.getElementById('skC4')) & 4) && !!(document.getElementById('skC3').compareDocumentPosition(t[1]) & 4); }"),
           'Set C: each pair of texts sits above its three statements')
        first_try = 0
        for sid in sorted(k for k in V.QUICK if k.startswith('sk')):
            ans = V.QUICK[sid][0]
            q = quick[sid]
            slip = sid in ('skA2', 'skB3', 'skC2', 'skD1', 'skD5')         # this test misses these five on the first try
            opts = pg.evaluate("s => Array.from(document.querySelectorAll('#' + s + ' .jump-opt')).map(e => e.textContent)", sid)
            ok([V.flat(o) for o in opts] == [V.flat(V.shown(c)) for c in q['choices']], sid + ': the options are the ones in the items file')
            pick = (ans + 1) % len(q['choices']) if slip else ans
            pg.evaluate("([s, j]) => document.querySelectorAll('#' + s + ' .jump-opt')[j].click()", [sid, pick])
            fb = txt('#%s .sk-fb' % sid)
            ok(fb.startswith('Not quite.' if slip else 'Correct.') and V.flat(V.shown(q['why']))[:20] in V.flat(fb), sid + ': feedback: ' + fb[:50])
            first_try += 0 if slip else 1
        ok(txt('#skScore') == '%d of 24' % first_try and txt('#skDone') == '24 of 24', 'Skill Practice totals: %s, %s' % (txt('#skScore'), txt('#skDone')))
        ok(len(pg.evaluate("() => Array.from(document.querySelectorAll('.set-count')).map(e => e.textContent)")) == 4, 'four set counters')

        # ---- phone widths before scoring
        def phones(tag):
            for w in (390, 360, 320):
                pg.set_viewport_size({'width': w, 'height': 800})
                for t in TABS:
                    go(t)
                    r = pg.evaluate(OUTSIDE)
                    ok(not r['wide'] and not r['bad'], '%s, %dpx, %s: page wider than the screen or an element outside it: %s' % (tag, w, t, r['bad']))
                go('practice')
                ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.top >= a.bottom - 1; }"),
                   '%s, %dpx: the question sits under its texts' % (tag, w))
                ok(pg.evaluate("() => { var l = document.querySelectorAll('#q1 .txt.pair .tx-lab'), p = document.querySelectorAll('#q1 .txt.pair p:not(.tx-lab)'); return l.length === 2 && l[1].getBoundingClientRect().top >= p[0].getBoundingClientRect().bottom - 1; }"),
                   '%s, %dpx: Text 2 sits under Text 1' % (tag, w))
            pg.set_viewport_size({'width': 1200, 'height': 900})
        phones('before scoring')
        go('practice')
        ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.left >= a.right - 1; }"),
           'on a wide screen the question sits beside its texts')

        # ---- Practice Section
        ok(txt('#progress').startswith('0 of 16'), 'progress starts at 0 of 16')
        ok(txt('#timerVal') == '24:00' and pg.evaluate("() => TIME") == 1440, 'the timer shows and runs for 24 minutes: ' + txt('#timerVal'))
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
            ok(len(rows) == 5 and all(r.startswith(s) for r, s in zip(rows, items['skill_order'])), '%s: five rows by skill, in order: %s' % (tag, [r[:22] for r in rows]))
            ok(len(pg.evaluate("() => Array.from(document.querySelectorAll('#placeRows > *')).map(e => e.textContent)")) == 4, tag + ': four rows by type of text')
            miss = pg.evaluate("() => Array.from(document.querySelectorAll('#missRows .miss-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(miss) == 3 and miss[0].startswith('2') and 'Opposite' in miss[0] and 'Questions 1, 4' in miss[0] and 'gets the link backward' in miss[0], '%s: label count, most frequent first: %s' % (tag, miss[:1]))
            ok(any(OTHER_LABEL in m and 'Question 3' in m and 'belongs to the other author' in m for m in miss) and any('Too strong' in m and 'Question 9' in m for m in miss), '%s: the other two labels: %s' % (tag, miss[1:]))
            key = pg.evaluate("() => Array.from(document.querySelectorAll('#keyBody tr')).map(r => Array.from(r.children).map(c => c.textContent))")
            ok(len(key) == 16 and ''.join(r[3] for r in key) == V.PRACTICE, tag + ': key table matches the checker')
            ok(key[0][4].strip().startswith('A') and key[0][4].count('Opposite') == 1, '%s: the missed cell carries its label once: %r' % (tag, key[0][4]))
            ok(pg.evaluate("() => document.querySelectorAll('#keyBody .mtag').length") == 4, tag + ': four labels in the key table')
            ok(key[15][4].strip() == 'blank', tag + ': a blank is shown as blank')
            ok(pg.evaluate("() => document.querySelectorAll('.q-each.show').length") == 16 and pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == 16, tag + ': reasons shown under every question')
            for nq in (1, 2):
                ok(pg.evaluate("([n, j]) => document.getElementById('c' + n + '_' + j).classList.contains('correct')", [nq, 'ABCD'.index(V.PRACTICE[nq - 1])]), '%s: Q%d marks the answer' % (tag, nq))
            ok(pg.evaluate("() => document.getElementById('c1_0').classList.contains('wrong')"), tag + ': Q1 marks the pick that missed')
            go('practice')
            each = pg.evaluate("() => Array.from(document.querySelectorAll('#each1 .each-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(each) == 4 and 'Opposite' in each[0] and 'Answer' in each['ABCD'.index(V.PRACTICE[0])] and V.flat(V.shown(P[0]['reasons'][1]))[:30] in V.flat(each[1]), '%s: every choice of Q1 has its label and reason' % tag)
            ok(pg.evaluate("() => { var e = document.querySelector('#each1'); return e.getBoundingClientRect().height > 60; }"), tag + ': the reasons are visible')
        pg.evaluate("() => submitAll()")
        pg.wait_for_timeout(300)
        scored('after scoring')
        phones('after scoring')

        # ---- results for a tutor
        col = pg.evaluate("() => { var c = RK_ADAPTER.collect(), out = {}; c.sections.forEach(s => out[s.key] = s.items.map(i => ({n: i.n, label: i.label, skill: i.skill, mistake: i.mistake, yours: i.yours, note: i.note, ok: i.ok}))); return out; }")
        pr = col.get('practice', [])
        ok(len(pr) == 16 and [x['skill'] for x in pr] == V.PRACTICE_SKILL, 'results: each practice question carries its skill id')
        ok(pr[0].get('mistake') == 'text.reversed' and '[Opposite]' in pr[0]['yours'] and 'The choice picked' in pr[0]['note'], 'results: a missed question carries its mistake id, label and both reasons')
        ok(pr[1].get('mistake') is None and pr[15].get('mistake') is None, 'results: no mistake id on a correct or blank question')
        ok(pr[2].get('mistake') == V.OTHER and '[%s]' % OTHER_LABEL in pr[2]['yours'] and pr[8].get('mistake') == V.STRONGT and '[Too strong]' in pr[8]['yours'],
           'results: the ids are the ones in the library\'s mistake list: %r' % pr[2].get('yours', '')[:80])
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
            pair('#exit%d' % (i + 1), q, 'exit %d' % (i + 1))
            pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, pick])
            fb = txt('#exit%d .lq-fb' % (i + 1))
            if i == 0:
                lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][pick]][0]
                ok(fb.startswith('Not quite.') and lab.lower() in V.flat(fb).lower() and 'The answer is %s.' % V.EXIT[i] in fb and V.flat(V.shown(q['reasons'][ans]))[:25] in V.flat(fb), 'exit 1: a miss shows its label, then the answer: ' + fb[:80])
                pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, ans])
                ok(txt('#exit1 .lq-fb').startswith('Not quite.'), 'exit 1: the first pick stands')
            else:
                ok(fb.startswith('Correct.') or 'Correct' in fb[:12], 'exit %d: the answer is accepted: %s' % (i + 1, fb[:40]))
        pg.fill('#ruleBox', 'If a question has two texts, I say what each one claims and name the link before I read the choices.')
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
    ('the scoring key of question 2 changed', '{"n": 2, "ans": 1,', '{"n": 2, "ans": 2,'),
    ('the reasons never shown after scoring', 'if (!was && submitted) readAfterSubmit();', ''),
    ('the meaning of a label removed', '"The other author\'s view": "It gives one author a view that belongs to the other author, or to people the author disagrees with."', '"The other author\'s view": ""'),
    ('a lesson question checks the other choice', '<div class="lq rlq" data-ans="1" data-skill="cross-text-response">', '<div class="lq rlq" data-ans="2" data-skill="cross-text-response">'),
    ('the label taken off a choice of question 1', '<label class="choice" id="c1_0" data-m="text.reversed" data-lab="Opposite">', '<label class="choice" id="c1_0">'),
    ('an older mistake id on a choice of question 1', '<label class="choice" id="c1_0" data-m="text.reversed" data-lab="Opposite">', '<label class="choice" id="c1_0" data-m="reversed" data-lab="Opposite">'),
    ('the other-author label taken off a choice of question 3', '<label class="choice" id="c3_1" data-m="text.other-author" data-lab="The other author&#x27;s view">', '<label class="choice" id="c3_1" data-m="text.reversed" data-lab="Opposite">'),
    ('the own-words button does nothing', 'function sumShow(el){', 'function sumShow(el){ return;'),
    ('the exit ticket drops the label on a miss', "if (!lq.classList.contains('rexit') || lq.dataset.done !== '1') return;", 'return;'),
    ('the results lose the skill and mistake tags', 'RK_ADAPTER.__read = true;', 'RK_ADAPTER.__read = true; return;'),
    ('the results report loads the math renderer again', 'rkgReportHtml = function(d){', 'var rkgReportOff = function(d){'),
    ('the results report loses its mark for a math renderer to skip', """.replace('<body>', '<body class="mathjax_ignore tex2jax_ignore">');""", ';'),
    ('the texts and question stay side by side on a phone', '@media (max-width: 860px) { .rq-body { grid-template-columns: 1fr; }', '@media (max-width: 1px) { .rq-body { grid-template-columns: 1fr; }'),
    ('the skill id of question 3 changed', '<div class="q rq" id="q3" data-skill="cross-text-agree">', '<div class="q rq" id="q3" data-skill="cross-text-response">'),
    ('a word of a choice changed', '<span class="hl-zone">The Preseli Hills were a source of the bluestones.</span>', '<span class="hl-zone">The Welsh hills were a source of the bluestones.</span>'),
    ('the Text 2 label of question 1 removed', None, 'drop label'),
    ('the two texts of question 2 traded places', None, 'swap texts'),
    ('the labels of the two texts cannot be seen', None, 'hide labels'),
    ('the underline of question 6 removed', None, 'drop underline'),
    ('the underline of question 12 moved to Text 2', None, 'move underline'),
    ('an underline added to question 1', 'Many dog owners are sure', '<u>Many dog owners</u> are sure'),
    ('question 8 asks another question', None, 'other stem'),
    ('the label of a mistake says wrong', None, 'wrong label'),
    ('a lesson miss gives no second try', "' Try another choice.'", "''"),
    ('reset leaves the reasons showing', "skList(document, '.q-each').forEach(function(e){ e.classList.remove('show'); });", ''),
    ('a both-or-one item checks another option', 'id="skC4" data-ans="0"', 'id="skC4" data-ans="1"'),
    ('a whose-view item checks another option', 'id="skA3" data-ans="0"', 'id="skA3" data-ans="1"'),
    ('a pair of texts above Set C removed', None, 'drop set C pair'),
    ('the Where They Agree tab does not open', None, 'dead tab'),
    ('the timer runs for another length of time', ' TIME = 1440;', ' TIME = 1200;'),
]


def planted_page(page, how):
    def at(n):
        return page.index('<div class="q rq" id="q%d"' % n)
    if how == 'drop label':
        a = page.index('<p class="tx-lab tx-two">Text 2</p>', at(1))
        return page[:a] + page[a + len('<p class="tx-lab tx-two">Text 2</p>'):]
    if how == 'swap texts':
        a = page.index('<p class="tx-lab">Text 1</p>', at(2)) + len('<p class="tx-lab">Text 1</p>')
        mid = page.index('<p class="tx-lab tx-two">Text 2</p>', a)
        end = page.index('</div>', mid)
        one, two = page[a:mid], page[mid + len('<p class="tx-lab tx-two">Text 2</p>'):end]
        return page[:a] + two + '<p class="tx-lab tx-two">Text 2</p>' + one + page[end:]
    if how == 'hide labels':
        return page.replace('</style>', '.txt.pair .tx-lab { display: none; }</style>', 1)
    if how == 'drop underline':
        a = page.index('<u>', at(6))
        return page[:a] + page[a:].replace('<u>', '', 1).replace('</u>', '', 1)
    if how == 'move underline':
        a = page.index('<u>', at(12))
        cut = page[:a] + page[a:].replace('<u>', '', 1).replace('</u>', '', 1)
        t2 = cut.index('<p class="tx-lab tx-two">Text 2</p><p>', cut.index('<div class="q rq" id="q12"')) + len('<p class="tx-lab tx-two">Text 2</p><p>')
        return cut[:t2] + '<u>' + cut[t2:t2 + 30] + '</u>' + cut[t2 + 30:]
    if how == 'other stem':
        a = page.index('Which choice best describes the relationship between the two texts?', at(8))
        return page[:a] + 'Based on the texts, both authors would most likely agree with which statement?' + page[a + len('Which choice best describes the relationship between the two texts?'):]
    if how == 'wrong label':
        return page.replace('data-lab="The other author&#x27;s view"', 'data-lab="Wrong author"').replace('"The other author\'s view":', '"Wrong author":')
    if how == 'drop set C pair':
        a = page.index('<div class="sk-text"><div class="txt hl-zone pair">')
        end = page.index('</div></div>', a) + len('</div></div>')
        return page[:a] + page[end:]
    if how == 'dead tab':
        m = re.search(r'<div[^>]*id="tab-agree"', page)
        return page[:m.start()] + m.group(0).replace('id="tab-agree"', 'id="tab-agre"') + page[m.end():]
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
