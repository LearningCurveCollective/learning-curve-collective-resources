"""Extra browser checks for SAT Grammar 10 (the tap items, the stacked-list figure, the gold describing pieces, small phones, links).
Usage: python3 test_modifiers.py <file.html> [repo root, to check that linked sheets exist] [--planted]
With --planted, the script also changes the page in several ways, one at a time, and confirms that each change makes these checks fail.
Run test_any.py as well: it covers the tabs, scoring, the results report, saving and reset."""
import sys, asyncio, os, re, subprocess, tempfile
from playwright.async_api import async_playwright
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
PATH = ARGS[0]; ROOT = ARGS[1] if len(ARGS) > 1 else None
FILE = 'file://' + os.path.abspath(PATH)
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
QUIET = '--quiet' in sys.argv
fails, n = [], [0]
def ok(cond, msg):
    n[0] += 1
    if not cond:
        fails.append(msg)
        if not QUIET: print('FAIL', msg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900})
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.route('**/*', lambda r: asyncio.ensure_future(r.continue_() if r.request.url.startswith('file:') else r.abort()))
        await pg.goto(FILE); await pg.wait_for_timeout(600)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok(tabs == ['gameplan', 'mod', 'par', 'cmp', 'skill', 'practice', 'score', 'tips', 'exit'], 'the nine tabs in order: ' + str(tabs))

        # ---- the tap items
        tq = await pg.evaluate("""() => Array.from(document.querySelectorAll('.modq')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4), ans: +b.dataset.extra, lab: b.dataset.lab,
            core: (function(){ var d = document.createElement('div'); d.innerHTML = b.dataset.core; return d.textContent; })(), n: b.querySelectorAll('.lift-seg').length,
            gold: b.querySelectorAll('.lift-line .mo').length, plain: b.querySelectorAll('.lift-line .st').length,
            notes: Array.from(b.querySelectorAll('.lift-seg')).map(s => { var d = document.createElement('div'); d.innerHTML = s.dataset.miss || ''; return d.innerHTML; })}))""")
        ok(len(tq) == 13, 'thirteen tap items: %d' % len(tq))
        ok([t['id'] for t in tq if t['tab'] == 'skill'] == ['skA%d' % i for i in range(1, 7)], 'Set A is six tap items')
        st = lambda i, js: pg.evaluate("i => { var b = document.getElementById(i); return (%s); }" % js, i)
        for S in tq:
            i = S['id']; await go(S['tab'])
            opener = i.startswith(('tiM', 'skA'))
            ok((S['gold'] == 1 and S['plain'] == 0) if opener else (S['gold'] == 0 and S['plain'] == 2), i + ' has its fixed text: one gold opening phrase, or a lead-in and "and"')
            ok(S['n'] >= 3, i + ' has at least three pieces to tap')
            ok(S['lab'] in (('The check', 'Rewritten') if opener else ('With the pattern fixed',)), i + ' label under the sentence: ' + S['lab'])
            ok(all(S['notes'][k] for k in range(S['n']) if k != S['ans']) and not S['notes'][S['ans']], i + ' every piece that is not the answer has its own note')
            wrong = [k for k in range(S['n']) if k != S['ans']]
            await pg.click('#%s .lift-seg >> nth=%d' % (i, wrong[0]))
            r = await st(i, "[b.querySelector('.sk-fb').innerHTML, b.querySelector('.lift-left').classList.contains('show'), b.dataset.done || '', b.querySelectorAll('.lift-seg.bad').length, b.querySelectorAll('.lift-seg.hit').length]")
            ok(r[0].startswith('<strong>Not quite.</strong> ' + S['notes'][wrong[0]]) and r[0].endswith('Tap a different piece.') and not r[1] and r[2] == '' and r[3] == 1 and r[4] == 0,
               i + ' a tap on another piece shows that piece\'s note and does not give the answer away: ' + re.sub(r'<[^>]+>', '', r[0])[:70])
            await pg.focus('#%s .lift-seg >> nth=%d' % (i, S['ans'])); await pg.keyboard.press('Enter')
            r = await st(i, "[b.dataset.done, b.dataset.first, b.dataset.tries, b.querySelector('.sk-fb').textContent, b.querySelector('.lift-left').textContent, b.querySelectorAll('.lift-seg')[+b.dataset.extra].classList.contains('hit'), b.querySelectorAll('.lift-seg.bad').length, b.classList.contains('done')]")
            ok(r[0] == '1' and r[1] == '0' and r[2] == '2' and r[3].startswith('Correct.') and r[4] == S['lab'] + S['core'] + ' \u2713' and r[5] and r[6] == 0 and r[7],
               i + ' the right piece by keyboard: ' + str(r[:3]) + r[4])
            await pg.click('#%s .lift-seg >> nth=%d' % (i, wrong[-1]))
            r = await st(i, "[b.dataset.tries, b.dataset.first, b.querySelector('.sk-fb').innerHTML, b.querySelector('.lift-left').classList.contains('show'), b.querySelectorAll('.lift-seg')[+b.dataset.extra].classList.contains('hit')]")
            ok(r[0] == '2' and r[1] == '0' and r[2] == '<strong>Not quite.</strong> ' + S['notes'][wrong[-1]] and r[3] and r[4], i + ' after the item is done, another piece shows its note and the score does not change')
        # the gold phrase and the lead-in are not buttons
        await go('mod'); await pg.click('#tiM1 .mo')
        await go('par'); await pg.click('#tiL1 .st >> nth=0')
        r = [await st('tiM1', "[b.dataset.done, b.dataset.tries, b.querySelectorAll('.mo[role=button], .mo[onclick]').length]"),
             await st('tiL1', "[b.dataset.done, b.dataset.tries, b.querySelectorAll('.st[role=button], .st[onclick]').length]")]
        ok(r == [['1', '2', 0], ['1', '2', 0]], 'a tap on the gold phrase or the lead-in changes nothing: ' + str(r))
        r = await pg.evaluate("() => [document.querySelectorAll('.mo[role=button], .mo[onclick], .mo[tabindex]').length, document.querySelectorAll('.modq .st[role=button], .modq .st[onclick], .modq .st[tabindex]').length]")
        ok(r == [0, 0], 'no gold phrase or fixed piece anywhere on the page is a button: ' + str(r))
        # the report names the item type and the key
        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        rep = await pg.evaluate("() => rkgData().sections[0].items.filter(i => /^A/.test(i.label)).map(i => [i.label, i.tag, i.yours, i.correct, i.ok])")
        ok(len(rep) == 6 and all(x[1] == 'Tap what it describes' and x[2].startswith('Needed more than one try') and x[4] is False for x in rep), 'report rows for Set A ' + str(rep[:1]))
        ok([x[3] for x in rep] == [S['core'].replace('\u2019', "'") for S in tq if S['id'].startswith('skA')], 'the report shows the check line or the rewritten sentence as the key')
        await pg.keyboard.press('Escape')
        await pg.evaluate("() => { var o = document.getElementById('rkgOverlay'); if (o) o.classList.remove('show'); var m = document.querySelector('.rkg-modal .rkg-x, .rkg-close'); if (m) m.click(); }")
        await pg.reload(); await pg.wait_for_timeout(800)
        r = await pg.evaluate("() => Array.from(document.querySelectorAll('.modq')).map(b => [b.dataset.done, b.dataset.first, b.classList.contains('done'), b.querySelector('.sk-fb').textContent.slice(0, 8), b.querySelectorAll('.lift-seg.hit').length])")
        ok(len(r) == 13 and all(x == ['1', '0', True, 'Correct.', 1] for x in r), 'tap items come back after a reload showing the answer: ' + str(r[:2]))
        sc = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(sc == ['0 of 24', '6 of 24'], 'Skill Practice counts Set A as finished, none on the first try: ' + str(sc))

        # ---- marks, figures and the choices shown one per line
        marks = await pg.evaluate("""() => [document.querySelectorAll('.tab-content .mo').length, document.querySelectorAll('.tab-content .dn').length, document.querySelectorAll('.mark-key').length,
            document.querySelectorAll('.chooseq .mo').length, document.querySelectorAll('#tab-gameplan .optl').length, document.querySelectorAll('#tab-gameplan .optl > span').length]""")
        ok(marks[0] >= 30 and marks[1] >= 12 and marks[2] == 1 and marks[3] == 10 and marks[4] == 4 and marks[5] == 16, 'gold and green marks, the key to the marks, ten gold pieces in quick-choice items, four boxes of four choices: ' + str(marks))
        stacks = await pg.evaluate("() => Array.from(document.querySelectorAll('#tab-par .stack')).map(s => [s.querySelector('.stack-lead').textContent, s.querySelectorAll('.stack-item').length, s.querySelectorAll('.stack-item.off').length, s.querySelectorAll('.stack-item.off .vm-bad').length])")
        ok(stacks == [['The crew', 3, 0, 0], ['The crew', 3, 1, 1]], 'two stacked lists, the second with one item marked: ' + str(stacks))
        await go('par')
        geo = await pg.evaluate("() => Array.from(document.querySelectorAll('#tab-par .stack')).map(s => { var l = s.querySelector('.stack-lead').getBoundingClientRect(), it = Array.from(s.querySelectorAll('.stack-item')).map(e => e.getBoundingClientRect()); return [it.every(r => r.left > l.left + 8), it.every((r, k) => k === 0 || r.top >= it[k - 1].bottom - 1), it.every(r => Math.abs(r.left - it[0].left) < 1)]; })")
        ok(geo == [[True, True, True], [True, True, True]], 'in each stacked list the items sit under the lead-in, one per line, lined up on the left: ' + str(geo))
        sets = await pg.evaluate("() => ['A','B','C','D'].map(L => document.querySelector('.set-count[data-set=' + L + ']').textContent)")
        ok(len(sets) == 4 and all(sets), 'each Skill Practice set shows a count: ' + str(sets))
        rules = await pg.evaluate("() => ['gameplan', 'tips'].map(t => [document.querySelectorAll('#tab-' + t + ' .ref-rule').length, document.querySelectorAll('#tab-' + t + ' .ref-rule.ess').length])")
        ok(rules == [[7, 3], [7, 3]], 'seven rules, three of them starred, on the Game Plan and Strategy Tips tabs: ' + str(rules))
        await go('exit')
        e4 = await pg.evaluate("() => { var q = document.getElementById('exit4'); q.querySelectorAll('.lq-c')[+q.dataset.ans].click(); return [document.querySelectorAll('.exitq').length, q.querySelector('.lq-fb').textContent.slice(0, 8), q.classList.contains('done') || q.dataset.done === '1' || q.querySelectorAll('.lq-c.correct, .lq-c.right, .lq-c.ok').length > 0]; }")
        ok(e4[0] == 4 and e4[1] == 'Correct.', 'four exit questions, and the fourth takes an answer: ' + str(e4))

        # ---- every tab, with all feedback showing, on phones
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        await pg.evaluate("""() => { document.querySelectorAll('.example-body, .solution-body').forEach(e => e.classList.add('open'));
            document.querySelectorAll('.chooseq').forEach(b => { if (b.dataset.done !== '1') b.querySelectorAll('.jump-opt')[(+b.dataset.ans + 1) % b.querySelectorAll('.jump-opt').length].click(); });
            document.querySelectorAll('.lq:not(.exitq)').forEach(q => q.querySelectorAll('.lq-c')[(+q.dataset.ans + 1) % 4].click());
            document.querySelectorAll('.exitq').forEach(q => q.querySelectorAll('.lq-c')[+q.dataset.ans].click()); }""")
        # score the practice section first: the My Answers rows appear only after Submit
        await pg.evaluate("() => { document.querySelectorAll('#tab-practice .q').forEach((q, i) => { var c = q.querySelectorAll('input[type=radio]'); if (c.length) c[i % 4].click(); }); submitAll(); }")
        await pg.wait_for_timeout(300)
        rows = await pg.evaluate("() => document.querySelectorAll('#tab-score .skill-row').length")
        ok(rows >= 6, 'My Answers shows its rows once the practice section is scored: %d' % rows)
        for w in (390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 800})
            for tname in tabs:
                await go(tname); await pg.wait_for_timeout(60)
                ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                ok(ov <= 0, 'no sideways scroll at %dpx on %s (%d)' % (w, tname, ov))
                out = await pg.evaluate("""() => { var a = document.querySelector('.tab-content.active'), bad = [], vw = document.documentElement.clientWidth;
                    a.querySelectorAll('.skill-row, .skill-row > *, .sk, .txt, .tell, .two-col, .lq, .highlight-box, .idea-box, .card, .technique-section, .ref-rule, .tip, .beast-tile, .mark-key, .stack, .stack-item, .optl > span, .lift-left, .sk-fb, .choice, .q').forEach(e => {
                        var r = e.getBoundingClientRect(); if (!r.width) return;
                        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === 'visible') bad.push(e.className + ' content wider than box: ' + e.textContent.trim().slice(0, 40));
                        if (r.right > vw + 0.5 || r.left < -0.5) { var sc = e.closest('[style*="overflow-x:auto"]'); if (!sc) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); } });
                    a.querySelectorAll('.mo, .dn, .st, .tword, .lift-seg, .jump-opt').forEach(e => { var r = e.getBoundingClientRect(); if (r.width && (r.right > vw + 0.5 || r.left < -0.5)) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); });
                    return bad.slice(0, 4); }""")
                ok(not out, 'everything inside its box at %dpx on %s: %s' % (w, tname, out))
        hdr = await pg.evaluate("() => { var h = document.querySelector('.header'), vw = document.documentElement.clientWidth; return Array.from(h.querySelectorAll('h1, .subtitle')).every(e => { var r = e.getBoundingClientRect(); return r.right <= vw + 0.5 && r.left >= -0.5; }); }")
        ok(hdr, 'the title and the line under it fit a 320px screen')

        # ---- links
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        links = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a[href^=\"http\"]')).map(a => a.href)")
        ok(len(links) >= 7, 'links to other sheets and Bluebook: %d' % len(links))
        for h in sorted(set(links)):
            if h.startswith(SITE):
                rel = h[len(SITE):]
                ok(re.fullmatch(r'test-prep/sat/SAT-Grammar-(\d+)-[A-Za-z0-9-]+\.html', rel) is not None, 'link has the expected shape: ' + rel)
                if ROOT: ok(os.path.exists(os.path.join(ROOT, rel)), 'linked sheet exists in the library: ' + rel)
            else:
                ok(h.startswith('https://satsuite.collegeboard.org/'), 'outside link goes to College Board: ' + h)
        tl = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a.tab-link[onclick*=switchTab]')).map(a => (a.getAttribute('onclick').match(/switchTab\\(\\\"([a-z]+)\\\"/) || [])[1])")
        ok(len(tl) >= 14 and all(x in tabs for x in tl) and set(tl) == {'mod', 'par', 'cmp'}, 'tab links point at the three teaching tabs: ' + str(sorted(set(tl))))
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    print('%s: %d checks, %d failed' % (os.path.basename(PATH), n[0], len(fails)))
    return 1 if fails else 0


def planted():
    """Change the page in one way at a time and confirm that these checks fail each time."""
    src = open(PATH, encoding='utf-8').read()
    tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(PATH))          # outside the library folder, which publishes every file in it
    plants = [
        ('the tap painter left out', "if (!box.classList.contains('modq')) return _liftPaintMod(box);", 'return _liftPaintMod(box);'),
        ('a tap key moved', 'id="skA2" data-extra="2"', 'id="skA2" data-extra="0"'),
        ('a note missing from a tap piece', ' data-miss="A phone does not run for a bus. Ask who was running."', ''),
        ('a label under a tap sentence changed', 'data-lab="With the pattern fixed" data-ask="Read how each item begins.">', 'data-lab="The check" data-ask="Read how each item begins.">'),
        ('the gold phrase turned into a button', '<span class="mo">Running to catch the bus,</span>', '<span class="mo" role="button" onclick="liftTap(this)">Running to catch the bus,</span>'),
        ('the phone rule for the My Answers rows removed', '@media (max-width: 480px) { .skill-row {', '@media (max-width: 1px) { .skill-row {'),
        ('the mark on the stacked list removed', '<div class="stack-item off">', '<div class="stack-item">'),
        ('a wide piece that cannot wrap', '<span class="mo">which chewed through two pairs of shoes</span>', '<span class="mo" style="white-space:nowrap;display:inline-block;">which chewed through two pairs of shoes and then slept all afternoon</span>'),
        ('a link to a sheet that does not exist', 'SAT-Grammar-3-Commas-1-Extra-Information.html', 'SAT-Grammar-3-Commas-One.html'),
        ('a rule link to a tab that does not exist', 'switchTab(&quot;cmp&quot;, document.getElementById(&quot;btn-cmp&quot;))', 'switchTab(&quot;cmpx&quot;, document.getElementById(&quot;btn-cmpx&quot;))'),
    ]
    caught = 0
    for label, old, new in plants:
        assert old in src, label
        open(tmp, 'w', encoding='utf-8').write(src.replace(old, new, 1))
        cmd = [sys.executable, os.path.abspath(__file__), tmp] + ([ROOT] if ROOT else []) + ['--quiet']
        r = subprocess.run(cmd, capture_output=True, text=True)
        hit = r.returncode != 0
        caught += hit
        print(('caught     ' if hit else 'NOT CAUGHT ') + label)
    print('planted page errors: %d planted, %d caught' % (len(plants), caught))
    return 0 if caught == len(plants) else 1


code = asyncio.run(main())
if '--planted' in sys.argv and not code:
    code = planted()
sys.exit(code)
