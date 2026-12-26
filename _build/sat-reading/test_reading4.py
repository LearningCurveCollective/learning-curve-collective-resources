#!/usr/bin/env python3
"""Browser test for SAT Reading 4: Text Structure and Purpose.

Usage:  python3 test_reading4.py <built html> reading4_items.json [repo root] [--planted]

Opens the built page in Chrome and uses it the way a student would: every tab, the lesson questions (a miss, the
reason, another try), the own-words box, the underlined parts, all 24 quick items, the Practice Section with a known set of picks, the
My Answers tab (score, rows by skill and by type of text, the count of labels on the choices picked, the key), the
reasons shown under each question, reset, saved work after a reload, the Exit Ticket, the results for a tutor, and
phone widths of 390, 360 and 320 before and after scoring. Answers come from the checker's own key in
verify_reading4.py, never from the page. With the repo root it also checks that linked sheets exist.

With --planted it breaks a copy of the page in a temporary folder, one way at a time, and confirms that this test
fails each time. Needs Python Playwright and Chrome (path below).
"""
import json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_reading4 as V

CHROME = '/usr/bin/google-chrome'
TABS = ['gameplan', 'purpose', 'function', 'structure', 'skill', 'practice', 'score', 'tips', 'exit']
# what this test picks in the Practice Section: the key, except a chosen miss on four questions and one left blank
MISSES = {1: 0, 2: 1, 5: 3, 13: 1}        # question -> index picked (Q1 A too narrow, Q2 B different part, Q5 D different part, Q13 B opposite)
BLANK = 16
OUTSIDE = """() => { const w = window.innerWidth, bad = [];
  document.querySelectorAll('.tab-content.active *').forEach(el => {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    for (let a = el.parentElement; a; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
    if (r.right > w + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(r.right)); });
  return { wide: document.documentElement.scrollWidth > w + 1, bad: bad.slice(0, 4) }; }"""


def run(path, items, root=None, quiet=False):
    fails, n = [], [0]

    def ok(cond, msg):
        n[0] += 1
        if not cond:
            fails.append(msg)
            if not quiet:
                print('FAIL', msg)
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
        ok(V.flat(pg.title()) == 'SAT Reading 4: Text Structure and Purpose: Interactive Worksheet', 'page title')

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
        pg.evaluate("() => document.querySelectorAll('#tiG1 .jump-opt')[1].click()")
        fb = txt('#tiG1 .sk-fb')
        ok(fb.startswith('Not quite.') and 'Not in the text' in fb, 'Game Plan example: a miss shows its label: ' + fb[:50])
        go('function')
        pg.evaluate("() => document.querySelectorAll('#tiF1 .jump-opt')[1].click()")
        fb = txt('#tiF1 .sk-fb')
        ok(fb.startswith('Not quite.') and 'Same words, different claim' in fb, 'Function example: a miss shows its label: ' + fb[:50])
        # ---- underlined parts: one on each function question, drawn as an underline, none elsewhere
        for i, sk in enumerate(V.PRACTICE_SKILL):
            want = 1 if sk in V.FUNCTION_SKILLS else 0
            got = pg.evaluate("n => document.querySelectorAll('#q' + n + ' u').length", i + 1)
            ok(got == want, 'Q%d: %d underlined part(s), expected %d' % (i + 1, got, want))
        go('practice')
        deco = pg.evaluate("() => { var u = document.querySelector('#q2 .rq-left u'); return u ? getComputedStyle(u).textDecorationLine : ''; }")
        ok('underline' in deco, 'the underlined sentence of Q2 is drawn with an underline: %r' % deco)
        ok(V.flat(pg.evaluate("() => { var u = document.querySelector('#q2 .rq-left u'); return u ? u.textContent : ''; }")) == V.flat(P[1]['under'][0]), 'Q2 underlines the words the checker has')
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
                    ok(fb.startswith('Not quite.') and 'Tap a different sentence.' in fb, sid + ': a miss explains and allows another try')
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
            pg.set_viewport_size({'width': 1200, 'height': 900})
        phones('before scoring')
        go('practice')
        ok(pg.evaluate("() => { var a = document.querySelector('#q1 .rq-left').getBoundingClientRect(), b = document.querySelector('#q1 .rq-right').getBoundingClientRect(); return b.left >= a.right - 1; }"),
           'on a wide screen the question sits beside its text')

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
            ok(len(rows) == 10 and [r for r in rows if r.startswith(items['skill_order'][0])] != [], '%s: ten rows by skill: %d' % (tag, len(rows)))
            ok(len(pg.evaluate("() => Array.from(document.querySelectorAll('#placeRows > *')).map(e => e.textContent)")) == 6, tag + ': six rows by type of text')
            miss = pg.evaluate("() => Array.from(document.querySelectorAll('#missRows .miss-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(miss) == 3 and miss[0].startswith('2') and 'Different part of the text' in miss[0] and 'Questions 2, 5' in miss[0] and 'another part of the text' in miss[0], '%s: label count, most frequent first: %s' % (tag, miss[:1]))
            ok(any('Too narrow' in m and 'Question 1' in m for m in miss) and any('Opposite' in m and 'Question 13' in m for m in miss), '%s: the other two labels: %s' % (tag, miss[1:]))
            key = pg.evaluate("() => Array.from(document.querySelectorAll('#keyBody tr')).map(r => Array.from(r.children).map(c => c.textContent))")
            ok(len(key) == 16 and ''.join(r[3] for r in key) == V.PRACTICE, tag + ': key table matches the checker')
            ok(key[0][4].replace(' ', '') == 'ATOONARROW'.replace(' ', '') or key[0][4].strip().startswith('A') and 'Too narrow' in key[0][4], '%s: the missed cell carries its label once: %r' % (tag, key[0][4]))
            ok(pg.evaluate("() => document.querySelectorAll('#keyBody .mtag').length") == 4, tag + ': four labels in the key table')
            ok(key[15][4].strip() == 'blank', tag + ': a blank is shown as blank')
            ok(pg.evaluate("() => document.querySelectorAll('.q-each.show').length") == 16 and pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == 16, tag + ': reasons shown under every question')
            for nq in (1, 3):
                ok(pg.evaluate("([n, j]) => document.getElementById('c' + n + '_' + j).classList.contains('correct')", [nq, 'ABCD'.index(V.PRACTICE[nq - 1])]), '%s: Q%d marks the answer' % (tag, nq))
            ok(pg.evaluate("() => document.getElementById('c1_0').classList.contains('wrong')"), tag + ': Q1 marks the pick that missed')
            go('practice')
            each = pg.evaluate("() => Array.from(document.querySelectorAll('#each1 .each-row')).map(e => e.textContent.replace(/\\s+/g, ' '))")
            ok(len(each) == 4 and 'Too narrow' in each[0] and 'Answer' in each['ABCD'.index(V.PRACTICE[0])] and V.flat(P[0]['reasons'][3])[:30] in V.flat(each[3]), '%s: every choice of Q1 has its label and reason' % tag)
            ok(pg.evaluate("() => { var e = document.querySelector('#each1'); return e.getBoundingClientRect().height > 60; }"), tag + ': the reasons are visible')
        pg.evaluate("() => submitAll()")
        pg.wait_for_timeout(300)
        scored('after scoring')
        phones('after scoring')

        # ---- results for a tutor
        col = pg.evaluate("() => { var c = RK_ADAPTER.collect(), out = {}; c.sections.forEach(s => out[s.key] = s.items.map(i => ({n: i.n, label: i.label, skill: i.skill, mistake: i.mistake, yours: i.yours, note: i.note, ok: i.ok}))); return out; }")
        pr = col.get('practice', [])
        ok(len(pr) == 16 and [x['skill'] for x in pr] == V.PRACTICE_SKILL, 'results: each practice question carries its skill id')
        ok(pr[0].get('mistake') == 'text.too-narrow' and '[Too narrow]' in pr[0]['yours'] and 'The choice picked' in pr[0]['note'], 'results: a missed question carries its mistake id, label and both reasons')
        ok(pr[2].get('mistake') is None and pr[15].get('mistake') is None, 'results: no mistake id on a correct or blank question')
        ok(pr[1].get('mistake') == 'text.other-part' and '[Different part of the text]' in pr[1]['yours'], 'results: the label a student sees does not say "wrong": %r' % pr[1].get('yours', '')[:80])
        ok([x['skill'] for x in col.get('skill', [])] == [V.QUICK[k][1] for k in sorted(V.QUICK) if k.startswith('sk')], 'results: each Skill Practice item carries its skill id')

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
        pg.fill('#ruleBox', 'If a question asks what a text does, I start with a verb.')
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
    ('the scoring key of question 2 changed', '{"n": 2, "ans": 3,', '{"n": 2, "ans": 1,'),
    ('the reasons never shown after scoring', 'if (!was && submitted) readAfterSubmit();', ''),
    ('the meaning of a label removed', '"Different part of the text": "It is true of another part of the text, not the part the question asks about."', '"Different part of the text": ""'),
    ('a lesson question checks the other choice', '<div class="lq rlq" data-ans="2" data-skill="purpose-whole-text">', '<div class="lq rlq" data-ans="3" data-skill="purpose-whole-text">'),
    ('the label taken off a choice of question 1', '<label class="choice" id="c1_0" data-m="text.too-narrow" data-lab="Too narrow">', '<label class="choice" id="c1_0">'),
    ('the own-words button does nothing', 'function sumShow(el){', 'function sumShow(el){ return;'),
    ('tapping a sentence does nothing', 'function tapSeg(el){', 'function tapSeg(el){ return;'),
    ('the exit ticket drops the label on a miss', "if (!lq.classList.contains('rexit') || lq.dataset.done !== '1') return;", 'return;'),
    ('the results lose the skill and mistake tags', 'RK_ADAPTER.__read = true;', 'RK_ADAPTER.__read = true; return;'),
    ('the text and question stay side by side on a phone', '@media (max-width: 860px) { .rq-body { grid-template-columns: 1fr; }', '@media (max-width: 1px) { .rq-body { grid-template-columns: 1fr; }'),
    ('the skill id of question 3 changed', '<div class="q rq" id="q3" data-skill="purpose-literary">', '<div class="q rq" id="q3" data-skill="purpose-whole-text">'),
    ('the underline is not drawn', '.txt u { text-decoration-color: var(--gold);', '.txt u { text-decoration: none; text-decoration-color: var(--gold);'),
    ('the underline of question 2 is on other words', '<u>He expected that people would send many more letters if postage were cheap.</u> In 1840,', 'He expected that people would send many more letters if postage were cheap. <u>In 1840,</u>'),
    ('the label of a mistake says wrong', '"Different part of the text"', '"Wrong part of the text"'),
    ('a lesson miss gives no second try', "' Try another choice.'", "''"),
    ('reset leaves the reasons showing', "skList(document, '.q-each').forEach(function(e){ e.classList.remove('show'); });", ''),
    ('a long table leaves the screen on a phone', 'class="series-table-wrap" style="overflow-x:auto;', 'class="series-table-wrap" style="'),
]


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    path, items = args[0], json.load(open(args[1], encoding='utf-8'))
    root = args[2] if len(args) > 2 else None
    if '--planted' in argv:
        page = open(path, encoding='utf-8').read()
        tmp = tempfile.mkdtemp()
        caught = 0
        for name, a, b in PLANTS:
            if a not in page:
                print('could not plant:', name)
                continue
            p = os.path.join(tmp, os.path.basename(path))
            open(p, 'w', encoding='utf-8').write(page.replace(a, b))
            _, fails = run(p, items, None, quiet=True)
            caught += 1 if fails else 0
            print('%s: %s' % ('caught' if fails else 'MISSED', name) + ('  (%s)' % fails[0][:70] if fails else ''))
        print('planted page errors: %d of %d caught' % (caught, len(PLANTS)))
        return 0 if caught == len(PLANTS) else 1
    n, fails = run(path, items, root)
    print('%s: %d checks, %d failed' % (os.path.basename(path), n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
