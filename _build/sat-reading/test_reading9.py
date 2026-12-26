#!/usr/bin/env python3
"""Browser test for SAT Reading 9: Reading Skills, Mixed Review.

Usage:  python3 test_reading9.py <built html> reading9_items.json [repo root] [--planted]

Opens the built page in Chrome and uses it the way a student would: every tab, the lesson questions (a miss, the
reason, another try), the own-words box with and without a sentence, the text of every question as the page shows
it (one text or two labeled texts, the line that names a book, the underline, the blank, the table or graph), all
28 quick items (with the two texts printed above Set B and the table above its item in Set D), the Practice Section
with a known set of picks, the My Answers tab (score, six rows by kind of question, rows by type of text, the
count of labels on the choices picked, the key), the reasons shown under each question, reset, saved work after a
reload, the Exit Ticket, the results for a tutor, and phone widths of 390, 360 and 320 before and after scoring.
Answers come from the checker's own key in verify_reading9.py, never from the page. With the repo root it also
checks that linked sheets exist.

With --planted it breaks a copy of the page in a temporary folder, one way at a time, and confirms that this test
fails each time. Needs Python Playwright and Chrome (path below).
"""
import json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_reading9 as V

CHROME = '/usr/bin/google-chrome'
TABS = ['gameplan', 'name', 'same', 'methods', 'skill', 'practice', 'score', 'tips', 'exit']
TAB_OF = {'Name': 'name', 'Same text': 'same', 'Methods': 'methods'}
# what this test picks in the Practice Section: the key, except a chosen miss on four questions and one left blank
MISSES = {1: 0, 4: 3, 7: 1, 13: 1}      # question -> index picked (Q1 A too narrow, Q4 D a misread row, Q7 B and Q13 B opposite)
BLANK = 22
N = len(V.PRACTICE)
SCORE = N - len(MISSES) - 1
ROW_LABEL = 'Read a different row, column or line'
OUTSIDE = """() => { const w = window.innerWidth, bad = [];
  document.querySelectorAll('.tab-content.active *').forEach(el => {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    for (let a = el.parentElement; a; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
    if (r.right > w + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(r.right)); });
  return { wide: document.documentElement.scrollWidth > w + 1, bad: bad.slice(0, 4) }; }"""
# the text of a question as the page shows it
TEXT = """sel => { var box = document.querySelector(sel + ' .txt'); if (!box) return null;
  var kids = Array.from(box.children), labs = [], paras = [], under = [], heights = [], which = 0, intro = '';
  kids.forEach(k => { if (k.classList.contains('tx-lab')) { labs.push(k.textContent); heights.push(k.getBoundingClientRect().height); which = labs.length; }
    else if (k.classList.contains('rq-intro')) { intro = k.textContent; }
    else { paras.push(k.innerHTML.replace(/<br>/g, ' ').replace(/<[^>]+>/g, '')); k.querySelectorAll('u').forEach(u => under.push([which, u.textContent])); } });
  var fig = document.querySelector(sel + ' .fig'), cells = [], drawn = 0, figh = 0;
  if (fig) { figh = fig.getBoundingClientRect().height; fig.querySelectorAll('tbody tr').forEach(r => cells.push(Array.from(r.children).map(c => c.textContent)));
    drawn = fig.querySelectorAll('svg path[class^="fg-b"], svg polyline').length; }
  var ta = document.createElement('textarea');
  return { labs: labs, paras: paras.map(p => { ta.innerHTML = p; return ta.value; }), under: under, heights: heights, intro: intro, boxes: document.querySelectorAll(sel + ' .txt').length,
           pair: box.classList.contains('pair'), poem: box.classList.contains('poem'), blanks: box.querySelectorAll('.blank').length,
           fig: !!fig, figh: figh, cells: cells, drawn: drawn, title: fig ? fig.querySelector('.fig-title').textContent : '' }; }"""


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

        def text(sel, q, where):
            """The page shows the question's text as the items file has it: one text or two, the book line, the underline, the blank, the display."""
            got = pg.evaluate(TEXT, sel)
            ok(bool(got) and got['boxes'] == 1, '%s: one text box' % where)
            if not got:
                return
            if q['textkind'] == 'pair':
                ok(got['pair'] and got['labs'] == ['Text 1', 'Text 2'] and len(got['paras']) == 2, '%s: one box with Text 1 and Text 2' % where)
                ok([V.flat(x) for x in got['paras']] == [V.flat(x) for x in q['texts']], '%s: the two texts are the ones in the items file' % where)
                ok(all(h > 8 for h in got['heights']), '%s: both labels can be seen' % where)
            else:
                ok(not got['pair'] and not got['labs'] and got['poem'] == (q['textkind'] == 'poem'), '%s: one text, with no Text 1 and Text 2 labels' % where)
                ok(V.flat(' '.join(got['paras'])) == V.flat(re.sub(r'_{3,}', '', q['text'])), '%s: the text is the one in the items file' % where)
            ok(V.flat(got['intro']) == V.flat(q['intro'] or ''), '%s: the line that names the book: %r' % (where, got['intro'][:50]))
            if q['where'] in V.UNDERLINED:
                ok(len(got['under']) == 1 and got['under'][0][0] <= 1 and V.flat(got['under'][0][1]) == V.flat(q['under'][0]), '%s: the part the question asks about is underlined: %s' % (where, got['under']))
            else:
                ok(not got['under'], '%s: nothing underlined' % where)
            ok((got['blanks'] > 0) == q['text'].rstrip().endswith(V.BLANK), '%s: a blank at the end when the question asks which choice completes the text' % where)
            ok(got['fig'] == bool(q.get('fig')), '%s: a table or a graph when, and only when, the question uses one' % where)
            if q.get('fig') and got['fig']:
                mine = V.FIGS[V.Q[q['where']][0]]
                ok(V.flat(got['title']) == V.flat(mine['title']) and got['figh'] > 80, '%s: the display has its title and can be seen' % where)
                if mine['type'] == 'table':
                    ok(got['cells'] == [[V.printed(c) for c in r] for r in mine['rows']], '%s: the cells of the table are the checker\'s: %s' % (where, got['cells'][:1]))
                else:
                    ok(got['drawn'] == (len(mine['cats']) if mine['type'] == 'bar' else len(mine['series'])), '%s: the graph draws every bar or line' % where)

        # ---- tabs
        ok(pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))") == TABS, 'the nine tabs in order')
        for t in TABS:
            pg.click('#btn-' + t)
            ok(pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active') && document.querySelectorAll('.tab-content.active').length === 1", t), 'tab opens: ' + t)
        ok(V.flat(pg.title()) == 'SAT Reading 9: Reading Skills, Mixed Review: Interactive Worksheet', 'page title: ' + pg.title())

        # ---- lesson questions: a miss shows the label and the reason and allows another try; the answer locks the question
        lesson = [q for q in items['rq'] if q['group'] == 'lesson']
        n_l = pg.evaluate("() => document.querySelectorAll('.rlq').length")
        ok(n_l == len(lesson), 'lesson questions on the page: %d' % n_l)
        boxes = 0
        for i, q in enumerate(lesson):
            ans = 'ABCD'.index(V.LESSON[q['where']])
            miss = (ans + 1) % 4
            tab = pg.evaluate("i => { var e = document.querySelectorAll('.rlq')[i]; e.id = 'lesson' + i; return e.closest('.tab-content').id.slice(4); }", i)
            ok(tab == TAB_OF[q['where'].split(',')[0]], '%s: on its tab: %s' % (q['where'], tab))
            go(tab)
            text('#lesson%d' % i, q, q['where'])
            first = pg.evaluate("i => document.querySelectorAll('.rlq')[i].classList.contains('sumq')", i)
            if first:
                hidden = pg.evaluate("i => getComputedStyle(document.querySelectorAll('.rlq')[i].querySelector('.lq-choices')).display", i)
                ok(hidden == 'none', '%s: choices covered until the student asks' % q['where'])
                boxes += 1
                typed = boxes == 1
                if typed:
                    pg.evaluate("i => { var e = document.querySelectorAll('.rlq')[i].querySelector('.sum-in'); e.value = 'It asks <b>why</b> & more'; }", i)
                pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-go').click()", i)
                note = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.sum-note').innerHTML", i)
                ok(('Your sentence:' in note and '&lt;b&gt;' in note) if typed else 'No sentence typed' in note, '%s: own-words note: %s' % (q['where'], note[:60]))
                shown = pg.evaluate("i => { var q = document.querySelectorAll('.rlq')[i]; return getComputedStyle(q.querySelector('.lq-choices')).display !== 'none' && q.querySelector('.sum-in').readOnly; }", i)
                ok(shown, '%s: choices shown and the sentence kept' % q['where'])
            on_page = pg.evaluate("i => Array.from(document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')).map(e => e.textContent)", i)
            ok(len(on_page) == 4 and all(V.flat(V.shown(c)) in V.flat(t) for c, t in zip(q['choices'], on_page)), '%s: the four choices are the ones in the items file' % q['where'])
            stem = V.flat(pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-stem').textContent", i))
            ok(stem == V.bare(q['stem']), '%s: the question is the one in the items file: %s' % (q['where'], stem[:50]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][miss]][0]
            ok(fb.startswith('Not quite.') and lab.lower() in V.flat(fb).lower() and 'Try another choice.' in fb and V.flat(V.shown(q['reasons'][miss]))[:25] in V.flat(fb), '%s: a miss shows its label and reason: %s' % (q['where'], fb[:70]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, ans])
            fb = pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i)
            ok(fb.startswith('Correct.') and V.flat(V.shown(q['reasons'][ans]))[:25] in V.flat(fb), '%s: the answer shows its reason: %s' % (q['where'], fb[:60]))
            pg.evaluate("([i, j]) => document.querySelectorAll('.rlq')[i].querySelectorAll('.lq-c')[j].click()", [i, miss])
            ok(pg.evaluate("i => document.querySelectorAll('.rlq')[i].querySelector('.lq-fb').textContent", i).startswith('Correct.'), '%s: locked once answered' % q['where'])
        ok(boxes == 3, 'three lesson questions ask the student to name the question, or finish the text, in their own words first: %d' % boxes)

        # ---- quick items
        quick = {q['where'].split()[-1]: q for q in items['quick']}
        go('gameplan')
        ok(pg.evaluate("() => { var f = document.querySelector('#tab-gameplan .fig'); return !!f && f.getBoundingClientRect().height > 80 && f.querySelectorAll('tbody tr').length === 3; }"), 'Game Plan: the garden example shows its table')
        miss = (V.QUICK['tiG1'][0] + 1) % 4
        pg.evaluate("j => document.querySelectorAll('#tiG1 .jump-opt')[j].click()", miss)
        fb = txt('#tiG1 .sk-fb')
        ok(fb.startswith('Not quite.') and V.flat(V.shown(quick['tiG1']['notes'][str(miss)]))[:25] in V.flat(fb), 'Game Plan, first item: a miss shows its note: ' + fb[:60])
        ok(pg.evaluate("() => document.getElementById('tiG1').classList.contains('done')") and V.flat(V.shown(quick['tiG1']['why']))[:25] in V.flat(fb), 'Game Plan, first item: one pick finishes the item and shows the explanation')
        pg.evaluate("j => document.querySelectorAll('#tiG2 .jump-opt')[j].click()", V.QUICK['tiG2'][0])
        ok(txt('#tiG2 .sk-fb').startswith('Correct.'), 'Game Plan, second item: the answer is accepted')
        # ---- every question on the page is the one the items file has: its text, its underline, its display, its question, its four choices
        go('practice')
        for i, sk in enumerate(V.PRACTICE_SKILL):
            nq = i + 1
            text('#q%d' % nq, P[i], 'Q%d' % nq)
            on_page = pg.evaluate("n => Array.from(document.querySelectorAll('#q' + n + ' .choice .hl-zone')).map(e => e.textContent)", nq)
            ok([V.flat(c) for c in on_page] == [V.flat(V.shown(c)) for c in P[i]['choices']], 'Q%d: the four choices are the ones in the items file' % nq)
            stem = V.flat(pg.evaluate("n => document.querySelector('#q' + n + ' .rq-right .q-stem').textContent", nq))
            ok(stem == V.bare(P[i]['stem']), 'Q%d: the question is the one in the items file: %s' % (nq, stem[:60]))
            ok(('underlined' in stem) == ('practice Q%d' % nq in V.UNDERLINED), 'Q%d: the question says "underlined" when part of the text is underlined' % nq)
            ok(pg.evaluate("n => document.getElementById('q' + n).dataset.skill", nq) == sk, 'Q%d: carries the skill id of the checker' % nq)
        go('skill')
        total = sum(1 for k in V.QUICK if k.startswith('sk'))
        ok(txt('#skScore') == '0 of %d' % total and txt('#skDone') == '0 of %d' % total, 'Skill Practice starts at 0 of %d' % total)
        ok(pg.evaluate("() => { var t = document.querySelectorAll('#tab-skill .sk-text'); return t.length === 2 && Array.from(t).every(x => x.getBoundingClientRect().height > 50) && !!(t[0].compareDocumentPosition(document.getElementById('skB1')) & 4) && !!(document.getElementById('skB3').compareDocumentPosition(t[1]) & 4) && !!(t[1].compareDocumentPosition(document.getElementById('skB4')) & 4); }"),
           'Set B prints each of its two texts above the three items that ask about it')
        ok(pg.evaluate("() => { var f = document.querySelector('#tab-skill .fig'); return !!f && f.getBoundingClientRect().height > 60 && !!(f.compareDocumentPosition(document.getElementById('skD4')) & 4) && !!(document.getElementById('skD3').compareDocumentPosition(f) & 4); }"),
           'Set D prints its table above the item that reads it')
        ok(pg.evaluate("() => document.querySelectorAll('#skD2 u').length") == 1, 'Set D: the sentence the second item asks about is underlined')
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
        ok(txt('#skScore') == '%d of %d' % (first_try, total) and txt('#skDone') == '%d of %d' % (total, total), 'Skill Practice totals: %s, %s' % (txt('#skScore'), txt('#skDone')))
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
                   '%s, %dpx: the question sits under its text' % (tag, w))
                ok(pg.evaluate("() => { var l = document.querySelectorAll('#q7 .txt.pair .tx-lab'), p = document.querySelectorAll('#q7 .txt.pair p:not(.tx-lab)'); return l.length === 2 && l[1].getBoundingClientRect().top >= p[0].getBoundingClientRect().bottom - 1; }"),
                   '%s, %dpx: Text 2 sits under Text 1' % (tag, w))
                ok(pg.evaluate("() => ['q4', 'q9', 'q14', 'q19'].every(id => { var f = document.querySelector('#' + id + ' .fig'), t = document.querySelector('#' + id + ' .txt'); var r = f.getBoundingClientRect(); return r.height > 80 && r.left >= -1 && r.right <= window.innerWidth + 1 && t.getBoundingClientRect().top >= r.bottom - 1; })"),
                   '%s, %dpx: each table and graph fits the screen and sits above its text' % (tag, w))
            pg.set_viewport_size({'width': 1200, 'height': 900})
        phones('before scoring')
        go('practice')
        ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.left >= a.right - 1; }"),
           'on a wide screen the question sits beside its text')

        # ---- Practice Section
        ok(txt('#progress').startswith('0 of %d' % N), 'progress starts at 0 of %d' % N)
        ok(txt('#timerVal') == '28:00' and pg.evaluate("() => TIME") == 1680, 'the timer shows and runs for 28 minutes: ' + txt('#timerVal'))
        ok(pg.evaluate("() => document.querySelectorAll('.q-each.show, .q-why.show').length") == 0, 'no reasons shown before scoring')
        picks = {}
        for i, L in enumerate(V.PRACTICE):
            nq = i + 1
            if nq == BLANK:
                continue
            picks[nq] = MISSES.get(nq, 'ABCD'.index(L))
            pg.evaluate("([n, j]) => document.querySelector('#c' + n + '_' + j + ' input').click()", [nq, picks[nq]])
        ok(txt('#progress').startswith('%d of %d' % (N - 1, N)), 'progress after %d answers: %s' % (N - 1, txt('#progress')))
        pg.evaluate("() => toggleFlag(5)")

        def scored(tag):
            ok(pg.evaluate("() => document.getElementById('tab-score').classList.contains('active')"), tag + ': scoring opens My Answers')
            ok(txt('#sCorrect') == '%d / %d' % (SCORE, N) and txt('#sBlank') == '1' and txt('#sFlag') == '1', '%s: score %s, blank %s, flagged %s' % (tag, txt('#sCorrect'), txt('#sBlank'), txt('#sFlag')))
            rows = pg.evaluate("() => Array.from(document.querySelectorAll('#skillRows > *')).map(e => e.textContent)")
            ok(len(rows) == 6 and all(r.startswith(a) for r, (a, _) in zip(rows, V.AREAS)), '%s: six rows by kind of question, in order: %s' % (tag, [r[:22] for r in rows]))
            want = {a: (sum(1 for i, s in enumerate(V.PRACTICE_SKILL) if V.AREA_OF[s] == a and i + 1 not in MISSES and i + 1 != BLANK), k) for a, k in V.PRACTICE_AREAS.items()}
            ok(all(re.search(r'(?<!\d)%d\s*(/|of)\s*%d(?!\d)' % want[a], r) for r, (a, _) in zip(rows, V.AREAS)), '%s: each row counts its own questions: %s' % (tag, [r[-12:] for r in rows]))
            ok(len(pg.evaluate("() => Array.from(document.querySelectorAll('#placeRows > *')).map(e => e.textContent)")) == 7, tag + ': seven rows by type of text')
            miss = pg.evaluate("() => Array.from(document.querySelectorAll('#missRows .miss-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(miss) == 3 and miss[0].startswith('2') and 'Opposite' in miss[0] and 'Questions 7, 13' in miss[0] and 'reverses what the text says' in miss[0], '%s: label count, most frequent first: %s' % (tag, miss[:1]))
            ok(any('Too narrow' in m and 'Question 1' in m for m in miss) and any(ROW_LABEL in m and 'Question 4' in m and 'belongs to a different row' in m for m in miss), '%s: the other two labels: %s' % (tag, miss[1:]))
            key = pg.evaluate("() => Array.from(document.querySelectorAll('#keyBody tr')).map(r => Array.from(r.children).map(c => c.textContent))")
            ok(len(key) == N and ''.join(r[3] for r in key) == V.PRACTICE, tag + ': key table matches the checker')
            ok([r[1] for r in key] == [V.AREA_OF[s] for s in V.PRACTICE_SKILL], '%s: the key table names the kind of each question: %s' % (tag, [r[1] for r in key][:3]))
            ok(key[0][4].strip().startswith('A') and key[0][4].count('Too narrow') == 1, '%s: the missed cell carries its label once: %r' % (tag, key[0][4]))
            ok(pg.evaluate("() => document.querySelectorAll('#keyBody .mtag').length") == 4, tag + ': four labels in the key table')
            ok(key[N - 1][4].strip() == 'blank', tag + ': a blank is shown as blank')
            ok(pg.evaluate("() => document.querySelectorAll('.q-each.show').length") == N and pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == N, tag + ': reasons shown under every question')
            for nq in (2, 3):
                ok(pg.evaluate("([n, j]) => document.getElementById('c' + n + '_' + j).classList.contains('correct')", [nq, 'ABCD'.index(V.PRACTICE[nq - 1])]), '%s: Q%d marks the answer' % (tag, nq))
            ok(pg.evaluate("() => document.getElementById('c1_0').classList.contains('wrong')"), tag + ': Q1 marks the pick that missed')
            go('practice')
            each = pg.evaluate("() => Array.from(document.querySelectorAll('#each1 .each-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(each) == 4 and 'Too narrow' in each[0] and 'Answer' in each['ABCD'.index(V.PRACTICE[0])] and V.flat(V.shown(P[0]['reasons'][2]))[:30] in V.flat(each[2]), '%s: every choice of Q1 has its label and reason' % tag)
            ok(pg.evaluate("() => { var e = document.querySelector('#each1'); return e.getBoundingClientRect().height > 60; }"), tag + ': the reasons are visible')
        pg.evaluate("() => submitAll()")
        pg.wait_for_timeout(300)
        scored('after scoring')
        phones('after scoring')

        # ---- results for a tutor
        col = pg.evaluate("() => { var c = RK_ADAPTER.collect(), out = {}; c.sections.forEach(s => out[s.key] = s.items.map(i => ({n: i.n, label: i.label, skill: i.skill, mistake: i.mistake, yours: i.yours, note: i.note, ok: i.ok}))); return out; }")
        pr = col.get('practice', [])
        ok(len(pr) == N and [x['skill'] for x in pr] == V.PRACTICE_SKILL, 'results: each practice question carries its own skill id, not the row of My Answers')
        ok(pr[0].get('mistake') == V.NARROW and '[Too narrow]' in pr[0]['yours'] and 'The choice picked' in pr[0]['note'], 'results: a missed question carries its mistake id, label and both reasons')
        ok(pr[1].get('mistake') is None and pr[N - 1].get('mistake') is None, 'results: no mistake id on a correct or blank question')
        ok(pr[3].get('mistake') == V.ROW and '[%s]' % ROW_LABEL in pr[3]['yours'] and pr[6].get('mistake') == V.OPP and '[Opposite]' in pr[6]['yours'],
           'results: the ids are the ones in the library\'s mistake list: %r' % pr[3].get('yours', '')[:80])
        ok(not any('wrong' in (x.get('yours') or '').lower() for x in pr), 'results: no label a student sees says "wrong"')
        sk_col = col.get('skill', [])
        ok(all(not x.get('mistake') or x['mistake'] in V.MISTAKE_IDS for x in sk_col + pr), 'results: every mistake id is in the list')
        ok([x['skill'] for x in sk_col] == [V.QUICK[k][1] for k in sorted(V.QUICK) if k.startswith('sk')], 'results: each Skill Practice item carries its skill id')
        rep = pg.evaluate("() => rkgReportHtml(rkgData())")
        data = re.search(r'<script type="application/json" id="lcc-results">(.*?)</script>', rep, re.S)
        ok(bool(data) and len(json.loads(data.group(1))['sections']) == 3, 'results report: the data for import is in it')
        ok('$' not in re.sub(r'<script.*?</script>|<style.*?</style>', '', rep, flags=re.S), 'results report: no dollar sign in what it prints, so nothing is read as a formula')

        # ---- saved work survives a reload, and the labels are not doubled
        pg.reload()
        pg.wait_for_timeout(900)
        go('score')
        scored('after a reload')
        go('skill')
        ok(txt('#skDone') == '%d of %d' % (total, total), 'Skill Practice restored after a reload')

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
        ok(txt('#sCorrect') == '%d / %d' % (N, N) and 'nothing to count' in txt('#missRows'), 'a perfect section: %s, %s' % (txt('#sCorrect'), txt('#missRows')[:40]))
        pg.evaluate("() => resetAll()")

        # ---- Exit Ticket: first pick counts; a miss shows the label, its reason, then the answer
        go('exit')
        ex = [q for q in items['rq'] if q['group'] == 'exit']
        ok(pg.evaluate("() => document.querySelectorAll('.rexit').length") == len(V.EXIT), 'six exit questions')
        for i, q in enumerate(ex):
            ans = 'ABCD'.index(V.EXIT[i])
            pick = (ans + 1) % 4 if i == 0 else ans
            text('#exit%d' % (i + 1), q, 'exit %d' % (i + 1))
            pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, pick])
            fb = txt('#exit%d .lq-fb' % (i + 1))
            if i == 0:
                lab = [v['label'] for v in items['mistakes'].values() if v['id'] == q['tag_ids'][pick]][0]
                ok(fb.startswith('Not quite.') and lab.lower() in V.flat(fb).lower() and 'The answer is %s.' % V.EXIT[i] in fb and V.flat(V.shown(q['reasons'][ans]))[:25] in V.flat(fb), 'exit 1: a miss shows its label, then the answer: ' + fb[:80])
                pg.evaluate("([i, j]) => document.querySelectorAll('#exit' + (i + 1) + ' .lq-c')[j].click()", [i, ans])
                ok(txt('#exit1 .lq-fb').startswith('Not quite.'), 'exit 1: the first pick stands')
            else:
                ok(fb.startswith('Correct.') or 'Correct' in fb[:12], 'exit %d: the answer is accepted: %s' % (i + 1, fb[:40]))
        pg.fill('#ruleBox', 'If I have not named the kind of question, then I reread the question before I read the choices.')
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
    ('the scoring key of question 2 changed', '{"n": 2, "ans": 3,', '{"n": 2, "ans": 2,'),
    ('question 3 counted under another row of My Answers', '{"n": 3, "ans": 0, "skill": "Textual evidence"', '{"n": 3, "ans": 0, "skill": "Inferences"'),
    ('the reasons never shown after scoring', 'if (!was && submitted) readAfterSubmit();', ''),
    ('the meaning of a label removed', '"Opposite": "It reverses what the text says."', '"Opposite": ""'),
    ('a lesson question checks the other choice', '<div class="lq rlq" data-ans="0" data-skill="structure-sequence-of-moves">', '<div class="lq rlq" data-ans="1" data-skill="structure-sequence-of-moves">'),
    ('the label taken off a choice of question 1', '<label class="choice" id="c1_0" data-m="text.too-narrow" data-lab="Too narrow">', '<label class="choice" id="c1_0">'),
    ('an older mistake id on a choice of question 1', '<label class="choice" id="c1_0" data-m="text.too-narrow" data-lab="Too narrow">', '<label class="choice" id="c1_0" data-m="narrow" data-lab="Too narrow">'),
    ('the misread-row label taken off a choice of question 4', '<label class="choice" id="c4_3" data-m="data.other-row-or-column" data-lab="Read a different row, column or line">', '<label class="choice" id="c4_3" data-m="text.off-claim" data-lab="On the topic, off the claim">'),
    ('the own-words button does nothing', 'function sumShow(el){', 'function sumShow(el){ return;'),
    ('the exit ticket drops the label on a miss', "if (!lq.classList.contains('rexit') || lq.dataset.done !== '1') return;", 'return;'),
    ('the results lose the skill and mistake tags', 'RK_ADAPTER.__read = true;', 'RK_ADAPTER.__read = true; return;'),
    ('the text and question stay side by side on a phone', '@media (max-width: 860px) { .rq-body { grid-template-columns: 1fr; }', '@media (max-width: 1px) { .rq-body { grid-template-columns: 1fr; }'),
    ('the skill id of question 3 changed', '<div class="q rq" id="q3" data-skill="evidence-support-claim">', '<div class="q rq" id="q3" data-skill="evidence-weaken-claim">'),
    ('a word of a choice changed', None, 'choice word'),
    ('a number of a data choice changed', 'the share who drive fell from 68 percent to 55 percent.', 'the share who drive fell from 68 percent to 58 percent.'),
    ('a cell of the table of question 4 changed', None, 'cell'),
    ('the table of question 19 removed', None, 'drop fig'),
    ('the graph of question 9 loses a bar', None, 'drop bar'),
    ('the Text 2 label of question 7 removed', None, 'drop label'),
    ('the two texts of question 22 traded places', None, 'swap texts'),
    ('the labels of the two texts cannot be seen', None, 'hide labels'),
    ('the underline of question 6 removed', None, 'drop underline'),
    ('the underline of question 22 moved to Text 2', None, 'move underline'),
    ('an underline added to question 1', None, 'add underline'),
    ('the blank of question 5 removed', None, 'drop blank'),
    ('the line that names the book of question 11 removed', None, 'drop intro'),
    ('question 16 asks another question', None, 'other stem'),
    ('the label of a mistake says wrong', None, 'wrong label'),
    ('a lesson miss gives no second try', "' Try another choice.'", "''"),
    ('reset leaves the reasons showing', "skList(document, '.q-each').forEach(function(e){ e.classList.remove('show'); });", ''),
    ('a name-the-miss item checks another option', 'id="skC4" data-ans="2"', 'id="skC4" data-ans="1"'),
    ('a name-the-type item checks another option', 'id="skA3" data-ans="2"', 'id="skA3" data-ans="1"'),
    ('a text above Set B removed', None, 'drop set B text'),
    ('the table of Set D removed', None, 'drop set D table'),
    ('the Same Text tab does not open', None, 'dead tab'),
    ('the timer runs for another length of time', ' TIME = 1680;', ' TIME = 1200;'),
    ('a table runs off a phone screen', '</style>', '.fig-scroll { overflow: visible !important; } .fig-table { min-width: 520px; }</style>'),
]


def planted_page(page, how):
    def at(n):
        return page.index('<div class="q rq" id="q%d"' % n)
    if how == 'choice word':
        a = page.index('<span class="hl-zone">', page.index('id="c2_1"', at(2)))
        m = re.match(r'<span class="hl-zone">(\w+ \w+) ', page[a:])
        return page[:a] + '<span class="hl-zone">' + m.group(1) + ' never ' + page[a + len(m.group(0)):]
    if how == 'cell':
        a = page.index('<td>68</td>', at(4))
        return page[:a] + '<td>86</td>' + page[a + len('<td>68</td>'):]
    if how == 'drop fig':
        a = page.index('<div class="fig" data-fig="table">', at(19))
        end = page.index('<div class="txt hl-zone">', a)
        return page[:a] + page[end:]
    if how == 'drop bar':
        a = page.index('<path class="fg-b0"', at(9))
        end = page.index('/>', a) + 2
        return page[:a] + page[end:]
    if how == 'drop label':
        a = page.index('<p class="tx-lab tx-two">Text 2</p>', at(7))
        return page[:a] + page[a + len('<p class="tx-lab tx-two">Text 2</p>'):]
    if how == 'swap texts':
        a = page.index('<p class="tx-lab">Text 1</p>', at(22)) + len('<p class="tx-lab">Text 1</p>')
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
        a = page.index('<u>', at(22))
        cut = page[:a] + page[a:].replace('<u>', '', 1).replace('</u>', '', 1)
        t2 = cut.index('<p class="tx-lab tx-two">Text 2</p><p>', cut.index('<div class="q rq" id="q22"')) + len('<p class="tx-lab tx-two">Text 2</p><p>')
        return cut[:t2] + '<u>' + cut[t2:t2 + 30] + '</u>' + cut[t2 + 30:]
    if how == 'add underline':
        a = page.index('<div class="txt hl-zone"><p>', at(1)) + len('<div class="txt hl-zone"><p>')
        return page[:a] + '<u>' + page[a:a + 24] + '</u>' + page[a + 24:]
    if how == 'drop blank':
        a = page.index('<span class="blank"></span><span class="blank"></span>', at(5))
        return page[:a] + page[a + len('<span class="blank"></span><span class="blank"></span>'):]
    if how == 'drop intro':
        a = page.index('<p class="rq-intro">', at(11))
        end = page.index('</p>', a) + 4
        return page[:a] + page[end:]
    if how == 'other stem':
        old = 'Which choice best describes the overall structure of the text?'
        a = page.index(old, at(16))
        return page[:a] + 'Which choice best states the main purpose of the text?' + page[a + len(old):]
    if how == 'wrong label':
        return page.replace('data-lab="Too narrow"', 'data-lab="Wrong part"').replace('"Too narrow":', '"Wrong part":')
    if how == 'drop set B text':
        a = page.index('<div class="sk-text">')
        end = page.index('</div></div>', a) + len('</div></div>')
        return page[:a] + page[end:]
    if how == 'drop set D table':
        a = page.index('<div class="fig" data-fig="table">', page.index('id="skD3"'))
        end = page.index('</table></div></div>', a) + len('</table></div></div>')
        if end > page.index('id="skD4"', a):
            raise ValueError(how)
        return page[:a] + page[end:]
    if how == 'dead tab':
        m = re.search(r'<div[^>]*id="tab-same"', page)
        return page[:m.start()] + m.group(0).replace('id="tab-same"', 'id="tab-sam"') + page[m.end():]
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
