"""Phone widths, before and after scoring, for a sheet on the SAT Grammar 2 shell.

Usage: python3 test_phone.py <file.html> [more.html ...] [--planted]

Opens every tab at 480, 390, 360 and 320px, first on the fresh page and then again once the practice section is scored,
and fails if the page scrolls sideways or a My Answers row leaves the screen. The By skill and By pattern rows appear
only after Submit, so a check made before scoring never sees them.

This is the browser check for SAT Grammar 2 and ACT Grammar 2, which are edited by hand and have no other test. The
sheets built with the kit get the same My Answers check from test_any.py and test_review.py.

With --planted, the script undoes each phone fix in a copy of the page (written to a temporary folder, outside the
library) and confirms that the check then fails. A plant whose text is not on the page is skipped and counted.
Needs Python Playwright and Chrome; the Chrome path is set in `run`."""
import sys, os, asyncio, tempfile
from playwright.async_api import async_playwright

WIDTHS = (480, 390, 360, 320)
PLANTS = [    # (what the plant undoes, text on the page, what replaces it)
    ('the My Answers phone rule', '@media (max-width: 480px) { .skill-row {', '@media (max-width: 1px) { .skill-row {'),
    ('the rule that stacks the four fences on Game Plan', '@media (max-width: 600px) { .fence-grid {', '@media (max-width: 1px) { .fence-grid {'),
    ('the three FANBOYS boxes stacking on a phone', '<div class="tell-grid g3"><div class="tell"><div class="tell-h">The comma + FANBOYS test',
     '<div class="tell-grid" style="grid-template-columns:1fr 1fr 1fr;"><div class="tell"><div class="tell-h">The comma + FANBOYS test'),
]


async def run(path, quiet=False):
    fails, n = [], [0]

    def ok(cond, msg):
        n[0] += 1
        if not cond:
            fails.append(msg)
            if not quiet:
                print('FAIL', msg)

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.route('**/*', lambda r: asyncio.ensure_future(r.continue_() if r.request.url.startswith('file:') else r.abort()))
        await pg.goto('file://' + os.path.abspath(path)); await pg.wait_for_timeout(500)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok('practice' in tabs and 'score' in tabs, 'the page has a Practice Section and a My Answers tab: ' + str(tabs))

        async def every_tab(when):
            for w in WIDTHS:
                await pg.set_viewport_size({'width': w, 'height': 800})
                for t in tabs:
                    await go(t); await pg.wait_for_timeout(60)
                    ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    ok(ov <= 0, 'no sideways scroll at %dpx on %s, %s (%dpx over)' % (w, t, when, ov))
            await pg.set_viewport_size({'width': 1200, 'height': 900})

        await every_tab('before scoring')
        nq = await pg.evaluate("""() => { switchTab('practice', document.getElementById('btn-practice')); var k = 0;
            document.querySelectorAll('#tab-practice .q').forEach((q, i) => { var c = q.querySelectorAll('input[type=radio]'); if (c.length) { c[i % c.length].click(); k++; } });
            submitAll(); return k; }""")
        await pg.wait_for_timeout(300)
        rows = await pg.evaluate("() => document.querySelectorAll('#tab-score .skill-row').length")
        ok(nq > 0 and rows > 0, 'scoring the practice section fills My Answers: %d questions answered, %d rows' % (nq, rows))
        await go('score')
        wide = await pg.evaluate("() => { var r = document.querySelector('#tab-score .skill-row'); return r ? getComputedStyle(r).gridTemplateColumns : ''; }")
        ok(wide.startswith('220px'), 'on a wide screen the row label keeps its 220px column: ' + wide)
        await every_tab('after scoring')
        for w in WIDTHS:
            await pg.set_viewport_size({'width': w, 'height': 800}); await go('score'); await pg.wait_for_timeout(60)
            r = await pg.evaluate("""() => { var vw = document.documentElement.clientWidth, a = Array.from(document.querySelectorAll('#tab-score .skill-row, #tab-score .skill-row > *'));
                return [a.length, a.filter(e => { var q = e.getBoundingClientRect(); return q.width && (q.right > vw + 0.5 || q.left < -0.5); }).length]; }""")
            ok(r[0] > 0 and r[1] == 0, 'My Answers rows sit inside a %dpx screen after scoring (%d of %d pieces off the screen)' % (w, r[1], r[0]))
        ok(not errs, 'no script errors: ' + str(errs[:2]))
        await b.close()
    return n[0], fails


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    code = 0
    for path in args:
        n, fails = asyncio.run(run(path))
        print('%s: %d checks, %d failed' % (os.path.basename(path), n, len(fails)))
        code = code or (1 if fails else 0)
        if '--planted' in sys.argv and not fails:
            src = open(path, encoding='utf-8').read()
            tmpdir = tempfile.mkdtemp()                    # outside the library folder, which publishes every file in it
            caught = tried = 0
            for name, old, new in PLANTS:
                if old not in src:
                    print('  planted: %s: not on this page, skipped' % name)
                    continue
                tried += 1
                tmp = os.path.join(tmpdir, os.path.basename(path))
                open(tmp, 'w', encoding='utf-8').write(src.replace(old, new))
                _, f = asyncio.run(run(tmp, quiet=True))
                caught += 1 if f else 0
                print('  planted: %s undone: %s' % (name, 'caught (%d checks fail)' % len(f) if f else 'NOT CAUGHT'))
            print('  %d of %d planted errors caught' % (caught, tried))
            code = code or (0 if caught == tried and tried else 1)
    sys.exit(code)


main()
