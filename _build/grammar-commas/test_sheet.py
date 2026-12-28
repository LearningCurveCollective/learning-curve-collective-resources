"""Browser checks for a comma-series sheet. Usage: python3 test_sheet.py <file.html> <items.json>"""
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
        prof = tempfile.mkdtemp()
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900}, accept_downloads=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(FILE); await pg.wait_for_timeout(700)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)

        # tabs and nav
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok(len(tabs) == 11, 'eleven tabs')
        for t in tabs:
            ok(await pg.evaluate("t => !!document.getElementById('tab-' + t)", t), 'pane ' + t)
            ok(await pg.evaluate("t => !!document.querySelector('#tab-' + t + ' .tab-nav')", t), 'tab nav ' + t)
        await pg.click('#tab-gameplan .tab-nav-next'); await pg.wait_for_timeout(100)
        ok(await pg.evaluate("() => document.getElementById('tab-lift').classList.contains('active')"), 'Next goes to Lift It Out')
        ok(await pg.evaluate("() => document.querySelectorAll('.tab-row-label').length") == 3, 'three row labels')

        # demo
        await go('gameplan')
        await pg.click('.demo-piece'); ok(await pg.evaluate("() => document.querySelector('.liftdemo .lift-left').classList.contains('show')"), 'demo shows what is left')
        await pg.click('.demo-piece'); ok(not await pg.evaluate("() => document.querySelector('.liftdemo .lift-left').classList.contains('show')"), 'demo puts it back')

        # lift: every lift item, wrong then right; remainder of the right pick must equal full minus commas
        lifts = await pg.evaluate("() => Array.from(document.querySelectorAll('.lift')).map(b => ({id: b.id, extra: +b.dataset.extra, n: b.querySelectorAll('.lift-seg').length, tab: b.closest('.tab-content').id.slice(4)}))")
        ok(len(lifts) == 13, 'thirteen lift items, got %d' % len(lifts))
        for L in lifts:
            await go(L['tab'])
            wrong = (L['extra'] + 1) % L['n']
            await pg.click('#%s .lift-seg >> nth=%d' % (L['id'], wrong))
            st = await pg.evaluate("id => { var b = document.getElementById(id); return [b.dataset.done || '', b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent]; }", L['id'])
            ok(st[0] == '' and st[1].startswith('Not quite.'), L['id'] + ' wrong pick feedback: ' + st[1][:60])
            await pg.click('#%s .lift-seg >> nth=%d' % (L['id'], L['extra']))
            st = await pg.evaluate("id => { var b = document.getElementById(id); return [b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent]; }", L['id'])
            ok(st[0] == '1' and st[1] == '0' and st[2].startswith('Correct.'), L['id'] + ' right pick after a miss')
            ok(st[3].rstrip().endswith('✓'), L['id'] + ' remainder marked complete: ' + st[3])

        # place: wrong check, then correct
        places = await pg.evaluate("() => Array.from(document.querySelectorAll('.place')).map(b => ({id: b.id, need: b.dataset.need.split(',').map(Number), tab: b.closest('.tab-content').id.slice(4), gaps: Array.from(b.querySelectorAll('.gap')).map(g => +g.dataset.k)}))")
        ok(len(places) == 10, 'ten place items, got %d' % len(places))
        for i, P in enumerate(places):
            await go(P['tab'])
            for k in P['need']: ok(k in P['gaps'], P['id'] + ' needed gap exists')
            bad = [k for k in P['gaps'] if k not in P['need']][0]
            await pg.click('#%s .gap[data-k="%d"]' % (P['id'], bad)); await pg.click('#%s .place-actions .btn-green' % P['id'])
            fb = await pg.evaluate("id => document.querySelector('#' + id + ' .sk-fb').textContent", P['id'])
            ok(fb.startswith('Not quite.') and 'not belong' in fb and 'needed' in fb, P['id'] + ' wrong check: ' + fb[:90])
            await pg.click('#%s .gap[data-k="%d"]' % (P['id'], bad))
            if i == 1:
                await pg.click('#%s .place-actions .btn-ghost' % P['id'])       # Show answer path
                st = await pg.evaluate("id => { var b = document.getElementById(id); return [b.dataset.done, b.dataset.first, b.dataset.shown, b.querySelector('.sk-fb').textContent]; }", P['id'])
                ok(st[0] == '1' and st[1] == '0' and st[2] == '1' and st[3].startswith('Answer shown.'), P['id'] + ' show answer')
            else:
                for k in P['need']: await pg.click('#%s .gap[data-k="%d"]' % (P['id'], k))
                await pg.click('#%s .place-actions .btn-green' % P['id'])
                st = await pg.evaluate("id => { var b = document.getElementById(id); return [b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent]; }", P['id'])
                ok(st[0] == '1' and st[1] == '0' and st[2].startswith('Correct.'), P['id'] + ' correct after a miss')

        # pair: answer each correctly
        pairs = await pg.evaluate("() => Array.from(document.querySelectorAll('.pairq')).map(b => ({id: b.id, pair: b.dataset.pair, tab: b.closest('.tab-content').id.slice(4)}))")
        ok(len(pairs) == 10, 'ten pair items, got %d' % len(pairs))
        for i, R in enumerate(pairs):
            await go(R['tab'])
            right = 0 if R['pair'] == '1' else 1
            pick = right if i % 3 else 1 - right          # every third one answered wrongly
            await pg.click('#%s .pair-btn >> nth=%d' % (R['id'], pick))
            st = await pg.evaluate("id => { var b = document.getElementById(id); return [b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent]; }", R['id'])
            ok(st[0] == ('1' if pick == right else '0') and st[1].startswith('Correct.' if pick == right else 'Not quite.'), R['id'] + ' pair feedback')
            ok(st[2].rstrip().endswith('✓' if R['pair'] == '1' else '✗'), R['id'] + ' remainder mark')

        # jump: all correct
        jumps = await pg.evaluate("() => Array.from(document.querySelectorAll('.jumpq')).map(b => ({id: b.id, ans: +b.dataset.ans}))")
        ok(len(jumps) == 6, 'six jump items')
        await go('skill')
        for J in jumps:
            await pg.click('#%s .jump-opt >> nth=%d' % (J['id'], J['ans']))
            fb = await pg.evaluate("id => document.querySelector('#' + id + ' .sk-fb').textContent", J['id'])
            ok(fb.startswith('Correct. Jump the gap:') and '{x}' not in fb, J['id'] + ' jump feedback: ' + fb[:80])
        tally = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(tally[1] == '24 of 24', 'skill done tally ' + str(tally))
        ok(tally[0] == '10 of 24', 'skill first-try tally (6 jump + 4 pair) ' + str(tally))

        # inline multiple choice: the keyed choice is marked right
        lqs = await pg.evaluate("() => Array.from(document.querySelectorAll('.lq:not(.exitq)')).map((q, i) => ({i: i, ans: +q.dataset.ans, tab: q.closest('.tab-content').id.slice(4)}))")
        ok(len(lqs) == 13, 'thirteen inline questions, got %d' % len(lqs))
        for q in lqs:
            await go(q['tab'])
            wrong = (q['ans'] + 1) % 4
            await pg.evaluate("([i, w]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[w].click()", [q['i'], wrong])
            fb = await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i'])
            ok(fb == 'Not quite: the answer is %s.' % 'ABCD'[q['ans']], 'inline wrong feedback ' + fb)
            await pg.evaluate("([i, a]) => document.querySelectorAll('.lq:not(.exitq)')[i].querySelectorAll('.lq-c')[a].click()", [q['i'], q['ans']])
            fb = await pg.evaluate("i => document.querySelectorAll('.lq:not(.exitq)')[i].querySelector('.lq-fb').textContent", q['i'])
            ok(fb == 'Correct.', 'inline right feedback')
        # toggles open
        await go('ends')
        await pg.click('#tab-ends .example-toggle'); ok(await pg.evaluate("() => document.querySelector('#tab-ends .example-body').classList.contains('open')"), 'walkthrough opens')

        # practice: answer per key except Q2 (wrong) and Q5 (blank); flag Q3; submit
        key = await pg.evaluate("() => KEY")
        prac = [x for x in ITEMS['items'] if x['where'].startswith('practice')]
        ok(len(key) == 20 and len(prac) == 20, 'twenty practice questions')
        for k, it in zip(key, prac): ok(k['ans'] == it['ans'], 'KEY matches content for Q%d' % k['n'])
        await go('practice')
        for k in key:
            if k['n'] == 5: continue
            pick = (k['ans'] + 1) % 4 if k['n'] == 2 else k['ans']
            await pg.click('#c%d_%d input' % (k['n'], pick))
        await pg.click('#q3 .q-head .flag')
        ok(await pg.evaluate("() => document.getElementById('progress').textContent") == '19 of 20 answered', 'progress count')
        await pg.click('.submit-row .btn-gold'); await pg.wait_for_timeout(300)
        sc = await pg.evaluate("() => [document.getElementById('sCorrect').textContent, document.getElementById('sBlank').textContent, document.getElementById('sFlag').textContent, document.getElementById('sTime').textContent, document.querySelectorAll('#keyBody tr').length, document.querySelectorAll('#skillRows .skill-row').length, document.getElementById('tab-score').classList.contains('active'), !!document.getElementById('rkgCard')]")
        ok(sc[0] == '18 / 20' and sc[1] == '1' and sc[2] == '1' and sc[3] == 'untimed' and sc[4] == 20 and sc[5] == 4 and sc[6] and sc[7], 'score panel ' + str(sc))
        ok(await pg.evaluate("() => document.getElementById('c2_' + KEY[1].ans).classList.contains('correct') && document.querySelectorAll('.q-why.show').length === 20"), 'key revealed on practice tab')

        # exit ticket + takeaway
        await go('exit')
        ex = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => +q.dataset.ans)")
        ok(len(ex) == 3, 'three exit questions')
        await pg.click('#exit1 .lq-c >> nth=%d' % ex[0]); await pg.click('#exit2 .lq-c >> nth=%d' % ((ex[1] + 1) % 4)); await pg.click('#exit3 .lq-c >> nth=%d' % ex[2])
        await pg.click('#exit2 .lq-c >> nth=%d' % ex[1])    # second click must not change a locked answer
        fb = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => [q.dataset.pick, q.querySelector('.lq-fb').textContent.slice(0, 10)])")
        ok(fb[0][1].startswith('Correct.') and fb[1][1].startswith('Not quite.') and fb[1][0] == str((ex[1] + 1) % 4), 'exit feedback and lock ' + str(fb))
        await pg.fill('#ruleBox', 'If a piece lifts out, I mark both ends with the same mark.')

        # results kit: panel, summary, report download
        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        stats = await pg.evaluate("() => document.getElementById('rkgStats').textContent")
        ok('10/24' in stats and '18/20' in stats and '2/3' in stats, 'kit stats ' + stats)
        await pg.fill('#rkgName', 'Test Student')
        data = await pg.evaluate("() => { var d = rkgData(); return { titles: d.sections.map(s => [s.title, s.correct, s.total, s.attempted, s.finished]), take: d.takeaway, sheet: d.sheet, sum: rkgSummary(d), first: d.sections[0].items[0], ex: d.sections[2].items[1] }; }")
        ok([t[0] for t in data['titles']] == ['Skill Practice', 'Practice section', 'Exit Ticket', 'Lesson questions'], 'report sections ' + str(data['titles']))
        ok(data['take'].startswith('If a piece lifts out') and data['sheet'] == 'SAT Grammar 3: Commas 1, Extra Information', 'takeaway and sheet title')
        ok(data['first']['label'] == 'A1' and data['first']['correct'].startswith('Venus, the second planet'), 'skill item in report ' + str(data['first']))
        ok(data['ex']['ok'] is False and data['ex']['yours'] and data['ex']['correct'], 'exit item in report')
        async with pg.expect_download() as dl:
            await pg.click('.rkg-actions .rkg-b-gold')
        d = await dl.value; rp = os.path.join(prof, 'report.html'); await d.save_as(rp)
        rep = open(rp, encoding='utf-8').read()
        ok('Test Student' in rep and 'Skill Practice' in rep and 'Exit Ticket' in rep and 'Key takeaway' in rep, 'downloaded report content (%s)' % d.suggested_filename)
        ok('—' not in data['sum'], 'no em dash in summary')
        await pg.click('.rkg-actions .rkg-b-ghost >> nth=2')
        await pg.wait_for_timeout(600)

        # reload: everything restored
        await pg.reload(); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent, document.getElementById('sCorrect').textContent, document.getElementById('ruleBox').value.length > 10, document.querySelectorAll('.exitq.locked').length, document.querySelectorAll('.lift.done').length, document.querySelectorAll('.place.done').length, !!document.getElementById('rkgBanner'), submitted]")
        ok(r == ['10 of 24', '24 of 24', '18 / 20', True, 3, 13, 10, True, True], 'restored after reload ' + str(r))
        # reset skill practice
        await go('skill'); await pg.click('#tab-skill .tab-link'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [document.getElementById('skDone').textContent, document.querySelectorAll('#tab-skill .sk.done').length, document.querySelectorAll('#tab-skill .gap.on').length, document.querySelectorAll('#tab-lift .lift.done').length]")
        ok(r == ['0 of 24', 0, 0, 6], 'skill reset leaves the other tabs alone ' + str(r))
        # reset practice
        await go('score'); await pg.click('#scoreBody .btn-ghost'); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => !submitted && document.querySelectorAll('.q input:checked').length === 0 && document.getElementById('tab-practice').classList.contains('active')"), 'practice reset')
        # tools
        await pg.click('.tool-btn[data-tool="cross"]'); await pg.click('#c1_2'); 
        ok(await pg.evaluate("() => document.getElementById('c1_2').classList.contains('struck') && !document.querySelector('#c1_2 input').checked"), 'cross-out tool strikes a choice')
        await pg.click('.tool-btn[data-tool="cross"]')
        # timer
        await pg.click('#timerBtn'); await pg.wait_for_timeout(1200); await pg.click('#timerBtn')
        ok(await pg.evaluate("() => elapsed >= 1 && document.getElementById('timerVal').textContent !== '15:00'"), 'timer runs')
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    print('%d checks, %d failed' % (n[0], len(fails)))
asyncio.run(main())
