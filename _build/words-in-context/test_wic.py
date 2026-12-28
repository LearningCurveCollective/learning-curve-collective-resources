"""Browser checks for SAT Words in Context: Strategy.

    python3 test_wic.py <built sheet .html> <wic_strategy_items.json> [path to Chrome]

Drives every interactive part in a headless browser: tabs and Next buttons, each tap-the-clue item,
each type-your-word item (typed word and the no-word path), each quick choice, each inline question,
the Practice Section (answers, flag, cross-out, timer, submit, score, explanations), the Exit Ticket,
the results for a tutor (stats, report rows, download), saving and restoring after a reload, both resets,
and the page width on a desktop and on two phone sizes. Every third item is answered incorrectly first.
"""
import sys, json, asyncio, os, tempfile
from playwright.async_api import async_playwright
PATH, ITEMS = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
CHROME = sys.argv[3] if len(sys.argv) > 3 else '/usr/bin/google-chrome'
FILE = 'file://' + os.path.abspath(PATH)
fails, n = [], [0]


def ok(cond, msg):
    n[0] += 1
    if not cond:
        fails.append(msg)
        print('FAIL', msg)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        tmp = tempfile.mkdtemp()
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900}, accept_downloads=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(FILE); await pg.wait_for_timeout(700)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        st = lambda i, js: pg.evaluate("i => { var b = document.getElementById(i); return (%s); }" % js, i)
        title = (await pg.title()).replace(': Interactive Worksheet', '')
        ok(title == 'SAT Words in Context: Strategy', 'page title: ' + title)

        # ---- tabs
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok(tabs == ['gameplan', 'clue', 'own', 'match', 'unknown', 'meaning', 'skill', 'practice', 'score', 'tips', 'exit'], 'tab order: ' + str(tabs))
        ok(await pg.evaluate("() => document.querySelectorAll('.tab-row-label').length") == 3, 'three row labels')
        for i, t in enumerate(tabs):
            ok(await pg.evaluate("t => !!document.querySelector('#tab-' + t + ' .tab-nav')", t), 'tab nav ' + t)
            await go(t)
            ok(await pg.evaluate("() => document.querySelectorAll('.tab-content.active').length") == 1, 'one pane shown on ' + t)
            await pg.click('#tab-%s .tab-nav-next' % t); await pg.wait_for_timeout(40)
            ok(await pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active')", tabs[(i + 1) % len(tabs)]), 'Next from %s' % t)
        await go('gameplan')
        links = await pg.evaluate("""() => Array.from(document.querySelectorAll('#tab-gameplan .tab-link')).map(a => (a.getAttribute('onclick') || '').match(/switchTab\\(.([a-z]+)/)[1])""")
        ok(len(links) == 6, 'six rule links on the Game Plan: ' + str(links))
        for k, t in enumerate(links):
            await go('gameplan'); await pg.click('#tab-gameplan .tab-link >> nth=%d' % k); await pg.wait_for_timeout(40)
            ok(await pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active')", t), 'rule link opens ' + t)
        lib = await pg.evaluate("() => Array.from(document.querySelectorAll('a')).filter(a => a.textContent.indexOf('Back to the library') >= 0).map(a => a.getAttribute('href'))")
        ok(lib == ['../../index.html', '../../index.html'], 'library links in the header and footer: ' + str(lib))

        # ---- quick items: tap the clue, type your word, quick choice
        sk = await pg.evaluate("""() => Array.from(document.querySelectorAll('.sk')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4),
            type: b.classList.contains('cluq') ? 'clue' : b.classList.contains('predq') ? 'pred' : 'choose',
            n: b.querySelectorAll('.clue-seg, .jump-opt').length, ans: +b.dataset.ans, scored: b.closest('#tab-skill') !== null}))""")
        ok(len({s['id'] for s in sk}) == len(sk) and all(s['id'] for s in sk), 'quick item ids are unique')
        data_ans = {q['where'].split()[1]: q['ans'] for q in ITEMS['quick']}
        data_ans.update({m['where'].split()[1]: m['ans'] for m in ITEMS['meta'] if m['where'].startswith('predict ')})
        ok({s['id']: s['ans'] for s in sk} == data_ans, 'quick items on the page match the item data (%d items)' % len(sk))
        counts = {t: len([s for s in sk if s['type'] == t]) for t in ('clue', 'pred', 'choose')}
        ok(counts['clue'] >= 9 and counts['pred'] >= 9 and counts['choose'] >= 20, 'item counts ' + str(counts))
        first, typed, npred = 0, {}, 0
        for k, S in enumerate(sk):
            await go(S['tab']); i = S['id']; miss = (k % 3 == 0)
            if S['type'] == 'clue':
                if miss:
                    bad = (S['ans'] + 1) % S['n']
                    await pg.click('#%s .clue-seg >> nth=%d' % (i, bad))
                    r = await st(i, "[b.querySelector('.sk-fb').textContent, b.querySelectorAll('.clue-seg')[%d].dataset.miss, b.dataset.done || '', b.querySelectorAll('.clue-seg.bad').length]" % bad)
                    miss_text = await pg.evaluate("h => { var d = document.createElement('div'); d.innerHTML = h; return d.textContent; }", r[1])
                    ok(len(miss_text) > 20 and r[0].startswith('Not quite. ' + miss_text) and r[0].endswith('Tap a different part.') and r[2] == '' and r[3] == 1, i + ' wrong tap: ' + r[0][:80])
                    await pg.focus('#%s .clue-seg >> nth=%d' % (i, S['ans'])); await pg.keyboard.press('Enter')      # the keyboard works too
                else:
                    await pg.click('#%s .clue-seg >> nth=%d' % (i, S['ans']))
                r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelectorAll('.clue-seg.found').length, b.querySelectorAll('.clue-seg.bad').length]")
                ok(r[0] == '1' and r[1] == ('0' if miss else '1') and r[2].startswith('Correct.') and 'A plain word for the blank:' in r[2] and r[3] == 1 and r[4] == 0, i + ' clue ' + str(r[:2]))
                await pg.click('#%s .clue-seg >> nth=%d' % (i, (S['ans'] + 1) % S['n']))
                ok(await st(i, "b.querySelectorAll('.clue-seg.bad').length") == 0, i + ' stays locked once found')
            elif S['type'] == 'pred':
                npred += 1
                r = await st(i, "[getComputedStyle(b.querySelector('.jump-actions')).display, b.querySelector('.pred-go').disabled]")
                ok(r == ['none', True], i + ' choices hidden and button off before a word is typed ' + str(r))
                if npred % 3 == 0:                                   # the no-word path
                    await pg.click('#%s .pred-skip' % i); word = ''
                elif npred % 3 == 1:                                 # type, then the button
                    word = 'my word %d' % npred
                    await pg.fill('#%s .pred-in' % i, word)
                    ok(not await st(i, "b.querySelector('.pred-go').disabled"), i + ' button turns on after typing')
                    await pg.click('#%s .pred-go' % i)
                else:                                                # type, then Enter
                    word = '<b>tag %d</b>' % npred
                    await pg.fill('#%s .pred-in' % i, word); await pg.press('#%s .pred-in' % i, 'Enter')
                typed[i] = word
                r = await st(i, "[getComputedStyle(b.querySelector('.jump-actions')).display, b.querySelector('.pred-note').textContent, b.querySelector('.pred-in').readOnly, b.querySelectorAll('.pred-note b').length]")
                ok(r[0] != 'none' and r[2] and r[3] == 0 and (('Your word: ' + word + '.') in r[1] if word else r[1].startswith('No word typed')), i + ' reveal: ' + str(r))
                # a quick choice takes the first pick: a miss shows the note for that choice, marks the answer and locks
                if miss:
                    bad = (S['ans'] + 1) % S['n']
                    await pg.click('#%s .jump-opt >> nth=%d' % (i, bad))
                    r = await st(i, "[b.querySelector('.sk-fb').textContent, b.querySelectorAll('.jump-opt')[%d].dataset.note, b.dataset.done, b.dataset.first, b.querySelectorAll('.jump-opt')[%d].classList.contains('right')]" % (bad, S['ans']))
                    plain_note = await pg.evaluate("h => { var d = document.createElement('div'); d.innerHTML = h; return d.textContent; }", r[1])
                    ok(r[0].startswith('Not quite.') and len(plain_note) > 15 and plain_note in r[0] and r[2] == '1' and r[3] == '0' and r[4] and 'undefined' not in r[0], i + ' miss shows the note for that choice: ' + r[0][:90])
                else:
                    await pg.click('#%s .jump-opt >> nth=%d' % (i, S['ans']))
                    r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent]")
                    ok(r[0] == '1' and r[1] == '1' and r[2].startswith('Correct.') and 'undefined' not in r[2], i + ' pred ' + str(r[:2]) + r[2][:50])
            else:
                pick = (S['ans'] + 1) % S['n'] if miss else S['ans']
                await pg.click('#%s .jump-opt >> nth=%d' % (i, pick))
                r = await st(i, "[b.dataset.first, b.querySelector('.sk-fb').textContent, b.dataset.done]")
                ok(r[0] == ('0' if miss else '1') and r[1].startswith('Not quite.' if miss else 'Correct.') and r[2] == '1' and 'undefined' not in r[1] and len(r[1]) > 30, i + ' choose: ' + r[1][:60])
            if S['scored'] and not miss:
                first += 1
        nsk = len([s for s in sk if s['scored']])
        ok(nsk == 24 == len(ITEMS['skill']), 'Skill Practice has 24 scored items')
        await go('skill')
        tally = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(tally == ['%d of %d' % (first, nsk), '%d of %d' % (nsk, nsk)], 'skill tally ' + str(tally) + ' expected first %d of %d' % (first, nsk))
        sets = await pg.evaluate("() => Array.from(document.querySelectorAll('.set-count')).map(s => s.textContent)")
        ok(len(sets) == 4 and all(s.endswith('of 6 correct on the first try') for s in sets), 'set counters ' + str(sets))

        # ---- inline questions in the lessons
        lqs = await pg.evaluate("() => Array.from(document.querySelectorAll('.lq:not(.exitq)')).map((q, i) => ({i: i, ans: +q.dataset.ans, tab: q.closest('.tab-content').id.slice(4)}))")
        inline = [m for m in ITEMS['meta'] if m['group'] == 'lesson' and not m['where'].startswith('predict ')]
        ok(len(lqs) == len(inline) and [q['ans'] for q in lqs] == [x['ans'] for x in inline], 'inline questions match the item data: %d' % len(lqs))
        for q in lqs:
            await go(q['tab'])
            await pg.evaluate("([i, w]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[w].click()", [q['i'], (q['ans'] + 1) % 4])
            fb = await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i'])
            ok(fb == 'Not quite: the answer is %s.' % 'ABCD'[q['ans']], 'inline feedback on a miss: ' + fb)
            await pg.evaluate("([i, a]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[a].click()", [q['i'], q['ans']])
            ok(await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i']) == 'Correct.', 'inline feedback on the answer')
        toggles = await pg.evaluate("""() => { var out = []; document.querySelectorAll('.example-toggle, .solution-toggle').forEach(function(t){ t.click(); out.push(t.nextElementSibling.classList.contains('open') && t.nextElementSibling.textContent.length > 40); }); return out; }""")
        ok(len(toggles) == len(lqs) and all(toggles), 'every walkthrough and answer opens (%d)' % len(toggles))

        # ---- Practice Section
        key = await pg.evaluate("() => KEY"); NQ = len(key)
        prac = [m for m in ITEMS['meta'] if m['group'] == 'practice']
        ok(NQ == 20 == len(prac) and all(k['ans'] == m['ans'] for k, m in zip(key, prac)), 'KEY matches the item data (%d questions)' % NQ)
        await go('practice')
        ok(await pg.evaluate("() => document.getElementById('timerVal').textContent") == '20:00', 'timer shows 20:00 and has not started')
        await pg.wait_for_timeout(1200)
        ok(await pg.evaluate("() => document.getElementById('timerVal').textContent") == '20:00', 'timer does not start by itself')
        ok(await pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == 0, 'explanations hidden before submitting')
        for k in key:
            if k['n'] == 5:
                continue
            await pg.click('#c%d_%d input' % (k['n'], (k['ans'] + 1) % 4 if k['n'] == 2 else k['ans']))
        await pg.click('#q3 .q-head .flag')
        ok(await pg.evaluate("() => document.getElementById('progress').textContent") == '%d of %d answered' % (NQ - 1, NQ), 'progress count')
        await pg.click('.submit-row .btn-gold'); await pg.wait_for_timeout(300)
        sc = await pg.evaluate("() => [document.getElementById('sCorrect').textContent, document.getElementById('sBlank').textContent, document.getElementById('sFlag').textContent, document.getElementById('sTime').textContent, document.querySelectorAll('#keyBody tr').length, document.querySelectorAll('#skillRows .skill-row').length, document.getElementById('tab-score').classList.contains('active'), !!document.getElementById('rkgCard'), SKILL_ORDER.length]")
        ok(sc[0] == '%d / %d' % (NQ - 2, NQ) and sc[1] == '1' and sc[2] == '1' and sc[3] == 'untimed' and sc[4] == NQ and sc[5] == sc[8] == 4 and sc[6] and sc[7], 'score panel ' + str(sc))
        ok(await pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == NQ, 'explanations shown after submitting')
        # My Answers on a phone: the By skill and By pattern rows appear only once the practice section is scored
        for w in (390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 800}); await go('score'); await pg.wait_for_timeout(80)
            r = await pg.evaluate("""() => { var vw = document.documentElement.clientWidth, rows = Array.from(document.querySelectorAll('#tab-score .skill-row, #tab-score .skill-row > *'));
                return [document.documentElement.scrollWidth - vw, rows.length, rows.filter(e => { var q = e.getBoundingClientRect(); return q.width && (q.right > vw + 0.5 || q.left < -0.5); }).length]; }""")
            ok(r[0] <= 0 and r[1] > 0 and r[2] == 0, 'My Answers fits a %dpx phone after scoring (sideways scroll %d, pieces off the screen %d of %d)' % (w, r[0], r[2], r[1]))
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        rows = await pg.evaluate("() => Array.from(document.querySelectorAll('#keyBody tr')).map(r => Array.from(r.children).map(c => c.textContent))")
        ok(all(r[3] == 'ABCD'[k['ans']] and r[1] == k['skill'] and r[2] == k['place'] for r, k in zip(rows, key)), 'answer key rows match KEY')
        ok(rows[1][4] == 'ABCD'[(key[1]['ans'] + 1) % 4] and rows[4][4] == 'blank' and rows[0][4] == 'ABCD'[key[0]['ans']] and all(len(r[5]) > 60 for r in rows), 'key rows show the student answer and an explanation')

        # ---- Exit Ticket and takeaway
        await go('exit')
        ex = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => +q.dataset.ans)")
        ok(len(ex) == 3, 'three exit questions')
        await pg.click('#exit1 .lq-c >> nth=%d' % ex[0]); await pg.click('#exit2 .lq-c >> nth=%d' % ((ex[1] + 1) % 4)); await pg.click('#exit3 .lq-c >> nth=%d' % ex[2])
        await pg.click('#exit2 .lq-c >> nth=%d' % ex[1])
        fb = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => [q.dataset.pick, q.querySelector('.lq-fb').textContent])")
        ok(fb[0][1].startswith('Correct.') and fb[1][1].startswith('Not quite.') and fb[1][0] == str((ex[1] + 1) % 4) and 'Clue:' in fb[2][1], 'exit feedback and lock ' + str([f[1][:30] for f in fb]))
        await pg.fill('#ruleBox', 'If I see a blank, I say my own word before I read the choices.')

        # ---- results for a tutor
        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        stats = await pg.evaluate("() => document.getElementById('rkgStats').textContent")
        ok('%d/%d' % (first, nsk) in stats and '%d/%d' % (NQ - 2, NQ) in stats and '2/3' in stats, 'kit stats ' + stats)
        await pg.fill('#rkgName', 'Test Student')
        data = await pg.evaluate("() => { var d = rkgData(); return { titles: d.sections.map(s => s.title), take: d.takeaway, sheet: d.sheet, items: d.sections[0].items.map(i => [i.label, i.tag, i.yours, i.correct, i.ok]), prac: d.sections[1].items.length, err: d.error || '' }; }")
        ok(data['titles'] == ['Skill Practice', 'Practice section', 'Exit Ticket', 'Lesson questions'] and not data['err'], 'report sections ' + str(data['titles']) + data['err'])
        ok(data['take'].startswith('If I see a blank') and data['sheet'] == title, 'takeaway and sheet title: ' + data['sheet'])
        ok(len(data['items']) == nsk and all(i[1] and i[2] and i[3] for i in data['items']) and data['prac'] == NQ, 'every skill item reports a type, an answer and a key')
        own = {('sk' + i[0]): i[2] for i in data['items']}
        for sid, word in typed.items():
            if sid in own:
                ok((('(own word: ' + word + ')') in own[sid]) if word else ('(no word typed first)' in own[sid]), sid + ' report shows the typed word: ' + own[sid])
        ok(len([s for s in typed if s in own]) == 6, 'six type-your-word items are in the report')
        async with pg.expect_download() as dl:
            await pg.click('.rkg-actions .rkg-b-gold')
        d = await dl.value; rp = os.path.join(tmp, 'report.html'); await d.save_as(rp)
        rep = open(rp, encoding='utf-8').read()
        ok('Test Student' in rep and 'Skill Practice' in rep and 'Exit Ticket' in rep and 'own word: my word' in rep and '<b>tag' not in rep, 'downloaded report (%s)' % d.suggested_filename)
        await pg.click('.rkg-actions .rkg-b-ghost >> nth=2'); await pg.wait_for_timeout(600)

        # ---- saved work comes back after a reload
        await pg.reload(); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent, document.getElementById('sCorrect').textContent, document.getElementById('ruleBox').value.length > 10, document.querySelectorAll('.exitq.locked').length, document.querySelectorAll('.sk.done').length, !!document.getElementById('rkgBanner'), submitted]")
        ok(r == ['%d of %d' % (first, nsk), '%d of %d' % (nsk, nsk), '%d / %d' % (NQ - 2, NQ), True, 3, len(sk), True, True], 'restored after reload ' + str(r))
        back = await pg.evaluate("() => { var o = {}; document.querySelectorAll('.predq').forEach(function(b){ o[b.id] = [b.querySelector('.pred-in').value, b.dataset.rev, b.classList.contains('revealed')]; }); return o; }")
        ok(all(back[s] == [w, '1', True] for s, w in typed.items()), 'typed words come back after reload')
        note = await pg.evaluate("() => (document.querySelector('.rk-restored, #rkgRestored, .restore-note') || {textContent: ''}).textContent")
        ok('restored' in (note or '').lower() or await pg.evaluate("() => document.body.textContent.indexOf('restored') >= 0"), 'the page says saved answers were restored')

        # ---- resets
        await go('skill'); await pg.click('#tab-skill .tab-link'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [document.getElementById('skDone').textContent, document.querySelectorAll('#tab-skill .sk.done').length, document.querySelectorAll('#tab-skill .predq.revealed').length, Array.from(document.querySelectorAll('#tab-skill .pred-in')).filter(i => i.value).length, document.querySelectorAll('.sk.done').length, document.querySelectorAll('#tab-skill .clue-seg.found').length]")
        ok(r == ['0 of %d' % nsk, 0, 0, 0, len(sk) - nsk, 0], 'skill reset clears the four sets and leaves the lesson items alone ' + str(r))
        ok(await pg.evaluate("() => { var b = document.querySelector('#tab-skill .predq'); return getComputedStyle(b.querySelector('.jump-actions')).display === 'none' && !b.querySelector('.pred-in').readOnly; }"), 'after the reset the choices are hidden again and the box can be typed in')
        await go('score'); await pg.click('#scoreBody .btn-ghost'); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => !submitted && document.querySelectorAll('.q input:checked').length === 0 && document.querySelectorAll('.q-why.show').length === 0"), 'practice reset')
        await go('practice')
        await pg.click('.tool-btn[data-tool="cross"]'); await pg.click('#c1_2')
        ok(await pg.evaluate("() => document.getElementById('c1_2').classList.contains('struck') && !document.querySelector('#c1_2 input').checked"), 'cross-out tool')
        await pg.click('.tool-btn[data-tool="cross"]')
        await pg.click('.timer-bar .btn-green'); await pg.wait_for_timeout(2300)
        tv = await pg.evaluate("() => document.getElementById('timerVal').textContent")
        ok(tv in ('19:58', '19:57'), 'timer counts down after Start timer: ' + tv)

        # ---- nothing wider than the screen; nothing outside its box
        for w in (1200, 390, 360):
            await pg.set_viewport_size({'width': w, 'height': 900})
            for t in tabs:
                await go(t); await pg.wait_for_timeout(60)
                ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                ok(ov <= 0, 'no sideways scroll at %dpx on %s (%d)' % (w, t, ov))
                out = await pg.evaluate("""t => { var bad = [], pane = document.getElementById('tab-' + t), W = document.documentElement.clientWidth;
                    pane.querySelectorAll('.txt, .clue-line, .pred-row, .jump-actions, .card, .technique-section, .beast-tile, .wic-steps > *, .lq-choices li, .choice, .gloss > *, .opt-row, .tell-grid > *').forEach(function(e){
                        var r = e.getBoundingClientRect(); if (!r.width) return;
                        var sx = e.closest('[style*="overflow-x"], .mean-wrap');
                        if (!sx && (r.right > W + 1 || r.left < -1 || e.scrollWidth > e.clientWidth + 2)) bad.push(e.className + ':' + Math.round(r.right) + '/' + e.scrollWidth + '>' + e.clientWidth);
                    }); return bad.slice(0, 4); }""", t)
                ok(not out, 'everything inside its box at %dpx on %s: %s' % (w, t, out))
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    print('%s: %d checks, %d failed' % (os.path.basename(PATH), n[0], len(fails)))
    sys.exit(1 if fails else 0)

asyncio.run(main())
