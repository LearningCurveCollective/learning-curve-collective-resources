"""Browser checks for any sheet built with this kit. Usage: python3 test_any.py <file.html> <items.json>
Counts come from the page and the items file, so the same script covers Commas 1, 2 and 3 and Grammar 6: Apostrophes."""
import sys, json, asyncio, os, tempfile
from playwright.async_api import async_playwright
PATH, ITEMS = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
FILE = 'file://' + os.path.abspath(PATH)
fails, n = [], [0]
def ok(cond, msg):
    n[0] += 1
    if not cond: fails.append(msg); print('FAIL', msg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        tmp = tempfile.mkdtemp()
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900}, accept_downloads=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(FILE); await pg.wait_for_timeout(700)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        st = lambda i, js: pg.evaluate("i => { var b = document.getElementById(i); return (%s); }" % js, i)
        title = (await pg.title()).replace(': Interactive Worksheet', '')

        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok(len(tabs) >= 9, 'tabs: %d' % len(tabs))
        for t in tabs:
            ok(await pg.evaluate("t => !!document.querySelector('#tab-' + t + ' .tab-nav')", t), 'tab nav ' + t)
        await pg.click('#tab-%s .tab-nav-next' % tabs[0]); await pg.wait_for_timeout(100)
        ok(await pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active')", tabs[1]), 'Next goes to the second tab')
        ok(await pg.evaluate("() => document.querySelectorAll('.tab-row-label').length") == 3, 'three row labels')
        await go(tabs[0])
        for i in range(await pg.evaluate("() => document.querySelectorAll('.demo-piece').length")):
            await pg.click('.demo-piece >> nth=%d' % i)
            ok(await pg.evaluate("i => document.querySelectorAll('.liftdemo')[i].querySelector('.lift-left').classList.contains('show')", i), 'demo %d lifts' % i)

        sk = await pg.evaluate("""() => Array.from(document.querySelectorAll('.sk')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4),
            type: b.classList.contains('lift') ? 'lift' : b.classList.contains('place') ? 'place' : b.classList.contains('pairq') ? 'pair' : b.classList.contains('chooseq') ? 'choose' : b.classList.contains('spotq') ? 'spot' : b.classList.contains('treeq') ? 'tree' : 'jump',
            extra: +b.dataset.extra, n: b.querySelectorAll('.lift-seg, .jump-opt, .spot-c').length, need: b.dataset.need ? b.dataset.need.split(',').map(Number) : [],
            gaps: Array.from(b.querySelectorAll('.gap')).map(g => +g.dataset.k), pair: b.dataset.pair, ans: +b.dataset.ans, scored: b.closest('#tab-skill') !== null}))""")
        ok(len({s['id'] for s in sk}) == len(sk) and all(s['id'] for s in sk), 'skill item ids unique')
        first = 0
        for k, S in enumerate(sk):
            await go(S['tab']); i = S['id']; miss = (k % 3 == 0)      # every third item is answered wrongly first
            if S['type'] == 'lift':
                if miss:
                    await pg.click('#%s .lift-seg >> nth=%d' % (i, (S['extra'] + 1) % S['n']))
                    ok((await st(i, "b.querySelector('.sk-fb').textContent")).startswith('Not quite.'), i + ' wrong lift')
                await pg.click('#%s .lift-seg >> nth=%d' % (i, S['extra']))
                r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent]")
                ok(r[0] == '1' and r[1] == ('0' if miss else '1') and r[2].startswith('Correct.') and r[3].rstrip().endswith('✓'), i + ' lift ' + str(r[:2]))
            elif S['type'] == 'place':
                for g in S['need']: ok(g in S['gaps'], i + ' needed gap exists')
                if miss:
                    bad = [g for g in S['gaps'] if g not in S['need']][0]
                    await pg.click('#%s .gap[data-k="%d"]' % (i, bad)); await pg.click('#%s .place-actions .btn-green' % i)
                    fb = await st(i, "b.querySelector('.sk-fb').textContent")
                    ok(fb.startswith('Not quite.') and 'not belong' in fb, i + ' wrong place: ' + fb[:70])
                    await pg.click('#%s .gap[data-k="%d"]' % (i, bad))
                for g in S['need']: await pg.click('#%s .gap[data-k="%d"]' % (i, g))
                await pg.click('#%s .place-actions .btn-green' % i)
                r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent]")
                ok(r[0] == '1' and r[1] == ('0' if miss else '1') and r[2].startswith('Correct.'), i + ' place ' + str(r[:2]) + ' need=' + str(S['need']))
            elif S['type'] == 'pair':
                right = 0 if S['pair'] == '1' else 1; pick = 1 - right if miss else right
                await pg.click('#%s .pair-btn >> nth=%d' % (i, pick))
                r = await st(i, "[b.dataset.first, b.querySelector('.sk-fb').textContent]")
                ok(r[0] == ('0' if miss else '1') and r[1].startswith('Not quite.' if miss else 'Correct.'), i + ' pair')
            elif S['type'] == 'spot':
                if miss:
                    await pg.click('#%s .spot-c >> nth=%d' % (i, (S['ans'] + 1) % S['n']))
                    ok((await st(i, "b.querySelector('.sk-fb').textContent")).startswith('Not quite.'), i + ' wrong spot')
                await pg.click('#%s .spot-c >> nth=%d' % (i, S['ans']))
                r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent]")
                ok(r[0] == '1' and r[1] == ('0' if miss else '1') and r[2].startswith('Correct.'), i + ' spot ' + str(r[:2]))
            elif S['type'] == 'tree':                               # Grammar 6: two questions, then the tree writes the word
                a1, a2 = S['ans'] >> 1, S['ans'] & 1
                opt = lambda q, v: '#%s .tree-opt[data-s="%d"][data-v="%d"]' % (i, q, v)
                ok(await st(i, "b.querySelector('.tree-opt[data-s=\"2\"]').disabled"), i + ' question 2 waits for question 1')
                if miss:
                    await pg.click(opt(1, 1 - a1)); await pg.click(opt(2, a2))
                    ok((await st(i, "b.querySelector('.sk-fb').textContent")).startswith('Not quite.'), i + ' wrong walk')
                await pg.click(opt(1, a1)); await pg.click(opt(2, a2))
                r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelector('.tree-slot').textContent]")
                ok(r[0] == '1' and r[1] == ('0' if miss else '1') and r[2].startswith('Correct.') and len(r[3]) > 2, i + ' tree ' + str(r[:2]))
            else:
                pick = (S['ans'] + 1) % S['n'] if miss else S['ans']
                await pg.click('#%s .jump-opt >> nth=%d' % (i, pick))
                r = await st(i, "[b.dataset.first, b.querySelector('.sk-fb').textContent]")
                ok(r[0] == ('0' if miss else '1') and r[1].startswith('Not quite.' if miss else 'Correct.') and '{x}' not in r[1] and 'undefined' not in r[1], i + ' ' + S['type'] + ': ' + r[1][:60])
            if S['scored'] and not miss: first += 1
        nsk = len([s for s in sk if s['scored']])
        await go('skill')
        tally = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(tally == ['%d of %d' % (first, nsk), '%d of %d' % (nsk, nsk)], 'skill tally ' + str(tally) + ' expected first %d of %d' % (first, nsk))
        sets = await pg.evaluate("() => Array.from(document.querySelectorAll('.set-count')).map(s => s.textContent)")
        ok(len(sets) >= 3 and all('correct on the first try' in s for s in sets), 'set counters ' + str(sets))

        lqs = await pg.evaluate("() => Array.from(document.querySelectorAll('.lq:not(.exitq)')).map((q, i) => ({i: i, ans: +q.dataset.ans, tab: q.closest('.tab-content').id.slice(4)}))")
        inline = [x for x in ITEMS['items'] if not x['where'].startswith(('practice', 'exit', 'choose', 'jump', 'spot', 'tree', 'explorer'))]
        ok(len(lqs) == len(inline) and [q['ans'] for q in lqs] == [x['ans'] for x in inline], 'inline questions match content: %d' % len(lqs))
        for q in lqs:
            await go(q['tab'])
            await pg.evaluate("([i, w]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[w].click()", [q['i'], (q['ans'] + 1) % 4])
            fb = await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i'])
            ok(fb == 'Not quite: the answer is %s.' % 'ABCD'[q['ans']], 'inline wrong feedback ' + fb)
            await pg.evaluate("([i, a]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[a].click()", [q['i'], q['ans']])
            ok(await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i']) == 'Correct.', 'inline right feedback')
        ok(await pg.evaluate("() => { var t = document.querySelector('.example-toggle'); t.click(); return t.nextElementSibling.classList.contains('open'); }"), 'walkthrough opens')

        key = await pg.evaluate("() => KEY"); NQ = len(key)
        prac = [x for x in ITEMS['items'] if x['where'].startswith('practice')]
        ok(NQ == len(prac) and all(k['ans'] == it['ans'] for k, it in zip(key, prac)), 'KEY matches content (%d questions)' % NQ)
        await go('practice')
        for k in key:
            if k['n'] == 5: continue
            await pg.click('#c%d_%d input' % (k['n'], (k['ans'] + 1) % 4 if k['n'] == 2 else k['ans']))
        await pg.click('#q3 .q-head .flag')
        ok(await pg.evaluate("() => document.getElementById('progress').textContent") == '%d of %d answered' % (NQ - 1, NQ), 'progress count')
        await pg.click('.submit-row .btn-gold'); await pg.wait_for_timeout(300)
        sc = await pg.evaluate("() => [document.getElementById('sCorrect').textContent, document.getElementById('sBlank').textContent, document.getElementById('sFlag').textContent, document.getElementById('sTime').textContent, document.querySelectorAll('#keyBody tr').length, document.querySelectorAll('#skillRows .skill-row').length, document.getElementById('tab-score').classList.contains('active'), !!document.getElementById('rkgCard'), SKILL_ORDER.length]")
        ok(sc[0] == '%d / %d' % (NQ - 2, NQ) and sc[1] == '1' and sc[2] == '1' and sc[3] == 'untimed' and sc[4] == NQ and sc[5] == sc[8] and sc[6] and sc[7], 'score panel ' + str(sc))
        ok(await pg.evaluate("() => document.querySelectorAll('.q-why.show').length") == NQ, 'explanations revealed')
        # My Answers on a phone: the By skill and By pattern rows appear only once the practice section is scored
        for w in (390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 800}); await go('score'); await pg.wait_for_timeout(80)
            r = await pg.evaluate("""() => { var vw = document.documentElement.clientWidth, rows = Array.from(document.querySelectorAll('#tab-score .skill-row, #tab-score .skill-row > *'));
                return [document.documentElement.scrollWidth - vw, rows.length, rows.filter(e => { var q = e.getBoundingClientRect(); return q.width && (q.right > vw + 0.5 || q.left < -0.5); }).length]; }""")
            ok(r[0] <= 0 and r[1] > 0 and r[2] == 0, 'My Answers fits a %dpx phone after scoring (sideways scroll %d, pieces off the screen %d of %d)' % (w, r[0], r[2], r[1]))
        await pg.set_viewport_size({'width': 1200, 'height': 900})

        await go('exit')
        ex = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => +q.dataset.ans)")
        nex = len([x for x in ITEMS['items'] if x['where'].startswith('exit')])
        ok(len(ex) == nex and nex >= 3, 'the exit questions on the page match the content (three or more): %d' % len(ex))
        await pg.click('#exit1 .lq-c >> nth=%d' % ex[0]); await pg.click('#exit2 .lq-c >> nth=%d' % ((ex[1] + 1) % 4)); await pg.click('#exit3 .lq-c >> nth=%d' % ex[2])
        await pg.click('#exit2 .lq-c >> nth=%d' % ex[1])
        fb = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => [q.dataset.pick, q.querySelector('.lq-fb').textContent.slice(0, 10)])")
        ok(fb[0][1].startswith('Correct.') and fb[1][1].startswith('Not quite.') and fb[1][0] == str((ex[1] + 1) % 4), 'exit feedback and lock ' + str(fb))
        await pg.fill('#ruleBox', 'If I can still tell which one, I use two commas.')

        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        stats = await pg.evaluate("() => document.getElementById('rkgStats').textContent")
        ok('%d/%d' % (first, nsk) in stats and '%d/%d' % (NQ - 2, NQ) in stats and '2/3' in stats, 'kit stats ' + stats)
        await pg.fill('#rkgName', 'Test Student')
        data = await pg.evaluate("() => { var d = rkgData(); return { titles: d.sections.map(s => s.title), take: d.takeaway, sheet: d.sheet, sum: rkgSummary(d), items: d.sections[0].items.map(i => [i.label, i.tag, i.yours, i.correct, i.ok]), err: d.error || '' }; }")
        ok(data['titles'] == ['Skill Practice', 'Practice section', 'Exit Ticket', 'Lesson questions'] and not data['err'], 'report sections ' + str(data['titles']) + data['err'])
        ok(data['take'].startswith('If I can') and data['sheet'] == title, 'takeaway and sheet title: ' + data['sheet'])
        ok(len(data['items']) == nsk and all(i[1] and i[2] and i[3] for i in data['items']), 'every skill item reports a type, an answer and a key')
        async with pg.expect_download() as dl:
            await pg.click('.rkg-actions .rkg-b-gold')
        d = await dl.value; rp = os.path.join(tmp, 'report.html'); await d.save_as(rp)
        rep = open(rp, encoding='utf-8').read()
        ok('Test Student' in rep and 'Skill Practice' in rep and 'Exit Ticket' in rep and 'Key takeaway' in rep, 'downloaded report (%s)' % d.suggested_filename)
        await pg.click('.rkg-actions .rkg-b-ghost >> nth=2'); await pg.wait_for_timeout(600)

        await pg.reload(); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent, document.getElementById('sCorrect').textContent, document.getElementById('ruleBox').value.length > 10, document.querySelectorAll('.exitq.locked').length, document.querySelectorAll('.sk.done').length, !!document.getElementById('rkgBanner'), submitted]")
        ok(r == ['%d of %d' % (first, nsk), '%d of %d' % (nsk, nsk), '%d / %d' % (NQ - 2, NQ), True, 3, len(sk), True, True], 'restored after reload ' + str(r))
        await go('skill'); await pg.click('#tab-skill .tab-link'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [document.getElementById('skDone').textContent, document.querySelectorAll('#tab-skill .sk.done').length, document.querySelectorAll('#tab-skill .gap.on').length, document.querySelectorAll('.sk.done').length]")
        ok(r == ['0 of %d' % nsk, 0, 0, len(sk) - nsk], 'skill reset leaves the other tabs alone ' + str(r))
        await go('score'); await pg.click('#scoreBody .btn-ghost'); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => !submitted && document.querySelectorAll('.q input:checked').length === 0"), 'practice reset')
        await pg.click('.tool-btn[data-tool="cross"]'); await pg.click('#c1_2')
        ok(await pg.evaluate("() => document.getElementById('c1_2').classList.contains('struck') && !document.querySelector('#c1_2 input').checked"), 'cross-out tool')
        await pg.click('.tool-btn[data-tool="cross"]')
        for w in (1200, 390):
            await pg.set_viewport_size({'width': w, 'height': 900})
            for t in tabs:
                await go(t); await pg.wait_for_timeout(60)
                ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                ok(ov <= 0, 'no horizontal overflow at %dpx on %s (%d)' % (w, t, ov))
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    print('%s: %d checks, %d failed' % (os.path.basename(PATH), n[0], len(fails)))
asyncio.run(main())
