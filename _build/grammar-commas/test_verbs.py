"""Extra browser checks for SAT Grammar 8 (the tap-the-subject item, the timeline figure, small phones, links).
Usage: python3 test_verbs.py <file.html> [repo root, to check that linked sheets exist]
Run test_any.py as well: it covers the tabs, scoring, the results report, saving and reset."""
import sys, asyncio, os, re
from playwright.async_api import async_playwright
PATH = sys.argv[1]; ROOT = sys.argv[2] if len(sys.argv) > 2 else None
FILE = 'file://' + os.path.abspath(PATH)
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
fails, n = [], [0]
def ok(cond, msg):
    n[0] += 1
    if not cond: fails.append(msg); print('FAIL', msg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900})
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(FILE); await pg.wait_for_timeout(600)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")

        # ---- tap the subject
        sj = await pg.evaluate("""() => Array.from(document.querySelectorAll('.subjq')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4), ans: +b.dataset.extra,
            core: b.dataset.core, n: b.querySelectorAll('.lift-seg').length, verbs: b.querySelectorAll('.lift-line .vb').length,
            notes: Array.from(b.querySelectorAll('.lift-seg')).map(s => s.dataset.miss || '')}))""")
        ok(len(sj) == 10, 'ten tap-the-subject items: %d' % len(sj))
        st = lambda i, js: pg.evaluate("i => { var b = document.getElementById(i); return (%s); }" % js, i)
        for S in sj:
            i = S['id']; await go(S['tab'])
            ok(S['verbs'] == 1 and S['n'] >= 3, i + ' has one boxed verb and at least three pieces')
            ok(all(S['notes'][k] for k in range(S['n']) if k != S['ans']) and not S['notes'][S['ans']], i + ' every piece that is not the subject has its own note')
            wrong = [k for k in range(S['n']) if k != S['ans']]
            await pg.click('#%s .lift-seg >> nth=%d' % (i, wrong[0]))
            r = await st(i, "[b.querySelector('.sk-fb').innerHTML, b.querySelector('.lift-left').classList.contains('show'), b.dataset.done || '', b.querySelectorAll('.lift-seg.bad').length, b.querySelectorAll('.lift-seg.subj').length]")
            ok(r[0].startswith('<strong>Not quite.</strong> ' + S['notes'][wrong[0]]) and r[0].endswith('Tap a different piece.') and not r[1] and r[2] == '' and r[3] == 1 and r[4] == 0,
               i + ' a tap on another piece shows that piece\'s note and does not give the answer away: ' + re.sub(r'<[^>]+>', '', r[0])[:70])
            await pg.focus('#%s .lift-seg >> nth=%d' % (i, S['ans'])); await pg.keyboard.press('Enter')
            r = await st(i, "[b.dataset.done, b.dataset.first, b.dataset.tries, b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent, b.querySelectorAll('.lift-seg')[+b.dataset.extra].classList.contains('subj'), b.querySelectorAll('.lift-seg.bad').length, b.querySelector('.lift-left').classList.contains('show')]")
            ok(r[0] == '1' and r[1] == '0' and r[2] == '2' and r[3].startswith('Correct.') and r[4] == 'Subject + verb' + S['core'] + ' ✓' and r[5] and r[6] == 0 and r[7], i + ' the right piece by keyboard: ' + str(r[:3]) + r[4])
            if len(wrong) > 1:
                await pg.click('#%s .lift-seg >> nth=%d' % (i, wrong[-1]))
                r = await st(i, "[b.dataset.tries, b.dataset.first, b.querySelector('.sk-fb').innerHTML, b.querySelector('.lift-left').classList.contains('show'), b.querySelectorAll('.lift-seg')[+b.dataset.extra].classList.contains('subj')]")
                ok(r[0] == '2' and r[1] == '0' and r[2] == '<strong>Not quite.</strong> ' + S['notes'][wrong[-1]] and r[3] and r[4], i + ' after the item is done, another piece shows its note and the score does not change')
        # the report names the item type and the key
        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        rep = await pg.evaluate("() => rkgData().sections[0].items.filter(i => /^A/.test(i.label)).map(i => [i.label, i.tag, i.yours, i.correct, i.ok])")
        ok(len(rep) == 6 and all(x[1] == 'Tap the subject' and x[2].startswith('Needed more than one try') and x[4] is False for x in rep), 'report rows for Set A ' + str(rep[:1]))
        ok([x[3] for x in rep] == [S['core'] for S in sj if S['id'].startswith('skA')], 'report shows the subject and verb as the key')
        await pg.keyboard.press('Escape')
        await pg.evaluate("() => { var o = document.getElementById('rkgOverlay'); if (o) o.classList.remove('show'); var m = document.querySelector('.rkg-modal .rkg-x, .rkg-close'); if (m) m.click(); }")
        await pg.reload(); await pg.wait_for_timeout(800)
        r = await pg.evaluate("() => Array.from(document.querySelectorAll('.subjq')).map(b => [b.dataset.done, b.dataset.first, b.classList.contains('done'), b.querySelector('.sk-fb').textContent.slice(0, 8), b.querySelectorAll('.lift-seg.subj').length])")
        ok(all(x == ['1', '0', True, 'Correct.', 1] for x in r), 'tap-the-subject items come back after a reload showing the answer: ' + str(r[:2]))

        # ---- timeline figure
        await go('when')
        for w in (1200, 390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 900}); await pg.wait_for_timeout(80)
            t = await pg.evaluate("""() => Array.from(document.querySelectorAll('.tl-row')).map(r => { var tr = r.querySelector('.tl-track').getBoundingClientRect(); var box = e => { var q = e.getBoundingClientRect(); return [q.left, q.right, q.top, q.bottom]; };
                var now = r.querySelector('.tl-now'); var nb = now.getBoundingClientRect(); var lab = window.getComputedStyle(now, '::after');
                return { track: [tr.left, tr.right], lab: box(r.querySelector('.tl-lab')), now: nb.left, nowLab: [nb.left - 14, nb.left + 14],
                    caps: Array.from(r.querySelectorAll('.tl-cap')).map(box), marks: Array.from(r.querySelectorAll('.tl-dot, .tl-bar')).map(box) }; })""")
            ok(len(t) == 7, 'timeline has seven rows')
            for k, row in enumerate(t):
                ok(all(m[0] >= row['track'][0] - 8 and m[1] <= row['track'][1] + 8 for m in row['marks']) and len(row['marks']) >= 1, 'timeline row %d marks sit on the track at %dpx' % (k + 1, w))
                for c in row['caps']:
                    ok(c[0] >= row['track'][0] - 1 and c[1] <= row['track'][1] + 1, 'timeline row %d caption inside the track at %dpx (%.0f to %.0f in %.0f to %.0f)' % (k + 1, w, c[0], c[1], row['track'][0], row['track'][1]))
                    ok(c[1] < row['nowLab'][0] - 2 or c[0] > row['nowLab'][1] + 2, 'timeline row %d caption clear of the now label at %dpx' % (k + 1, w))
                if w > 600:
                    ok(row['lab'][1] <= row['track'][0], 'timeline row %d label beside the track' % (k + 1))
                else:
                    ok(row['lab'][3] <= row['marks'][0][2] + 4, 'timeline row %d label above the track on a phone' % (k + 1))

        # ---- every tab, with all feedback showing, on phones
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        await pg.evaluate("""() => { document.querySelectorAll('.example-body, .solution-body').forEach(e => e.classList.add('open'));
            document.querySelectorAll('.chooseq').forEach(b => { if (b.dataset.done !== '1') b.querySelectorAll('.jump-opt')[(+b.dataset.ans + 1) % b.querySelectorAll('.jump-opt').length].click(); });
            document.querySelectorAll('.lq:not(.exitq)').forEach(q => q.querySelectorAll('.lq-c')[(+q.dataset.ans + 1) % 4].click());
            document.querySelectorAll('.exitq').forEach(q => q.querySelectorAll('.lq-c')[+q.dataset.ans].click());
            document.querySelectorAll('.demo-piece').forEach(d => d.click()); }""")
        for w in (390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 800})
            for tname in tabs:
                await go(tname); await pg.wait_for_timeout(60)
                ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                ok(ov <= 0, 'no sideways scroll at %dpx on %s (%d)' % (w, tname, ov))
                out = await pg.evaluate("""() => { var a = document.querySelector('.tab-content.active'), bad = [], vw = document.documentElement.clientWidth;
                    a.querySelectorAll('.sk, .txt, .tell, .tl, .lq, .highlight-box, .idea-box, .card, .technique-section, .ref-rule, .tip, .beast-tile, .mark-key, .forms-table, .lift-left, .sk-fb').forEach(e => {
                        var r = e.getBoundingClientRect(); if (!r.width) return;
                        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === 'visible') bad.push(e.className + ' content wider than box: ' + e.textContent.trim().slice(0, 40));
                        if (r.right > vw + 0.5 || r.left < -0.5) { var sc = e.closest('[style*="overflow-x:auto"]'); if (!sc) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); } });
                    a.querySelectorAll('.vb, .sj, .tword, .lift-seg, .jump-opt').forEach(e => { var r = e.getBoundingClientRect(); if (r.width && (r.right > vw + 0.5 || r.left < -0.5)) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); });
                    return bad.slice(0, 4); }""")
                ok(not out, 'everything inside its box at %dpx on %s: %s' % (w, tname, out))

        # ---- links
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        links = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a[href^=\"http\"]')).map(a => a.href)")
        ok(len(links) >= 7, 'links to other sheets and Bluebook: %d' % len(links))
        for h in sorted(set(links)):
            if h.startswith(SITE):
                rel = h[len(SITE):]
                ok(re.fullmatch(r'test-prep/sat/SAT-Grammar-[1-79]-[A-Za-z0-9-]+\.html', rel) is not None, 'link has the expected shape: ' + rel)
                if ROOT: ok(os.path.exists(os.path.join(ROOT, rel)), 'linked sheet exists in the library: ' + rel)
            else:
                ok(h.startswith('https://satsuite.collegeboard.org/'), 'outside link goes to College Board: ' + h)
        tl = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a.tab-link[onclick*=switchTab]')).map(a => (a.getAttribute('onclick').match(/switchTab\\(\\\"([a-z]+)\\\"/) || [])[1])")
        ok(len(tl) >= 7 and all(x in tabs for x in tl), 'tab links point at tabs that exist: ' + str(sorted(set(tl))))
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    print('%s: %d checks, %d failed' % (os.path.basename(PATH), n[0], len(fails)))
    sys.exit(1 if fails else 0)
asyncio.run(main())
