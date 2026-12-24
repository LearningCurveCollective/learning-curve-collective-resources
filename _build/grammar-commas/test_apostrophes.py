"""Browser checks for the parts of SAT Grammar 6: Apostrophes that test_any.py does not reach.
Usage: python3 test_apostrophes.py <SAT-Grammar-6-Apostrophes.html> <apostrophes_items.json>

  1. The tree explorer: every owner word lights the right path and writes the right form.
  2. Walk-the-tree items: each of the three incorrect walks gives its own feedback, the correct walk writes the word,
     a walk left half done is not saved, and a finished walk comes back after a reload.
  3. Find-the-extra-apostrophe items: a correct gold word gives its own note, the incorrect one gives the corrected sentence.
  4. Reset clears the tree items.
  5. Phone widths 390, 360 and 320: no tab scrolls sideways, and every tree box, button and table cell holds its text.
"""
import sys, json, asyncio, os
from playwright.async_api import async_playwright
PATH, ITEMS = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
FILE = 'file://' + os.path.abspath(PATH)
BY = {it['where']: it for it in ITEMS['items']}
fails, n = [], [0]
def ok(cond, msg):
    n[0] += 1
    if not cond: fails.append(msg); print('FAIL', msg)
def curly(s): return s.replace("'", '\u2019')

FIT = """() => {
  var out = [], tab = document.querySelector('.tab-content.active'), vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw + 1) out.push('page scrolls sideways: ' + document.documentElement.scrollWidth + ' > ' + vw);
  function scrolls(el){ for (var p = el.parentElement; p && p !== tab; p = p.parentElement) { var o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll') return true; } return false; }
  tab.querySelectorAll('.pt-node, .pt-chip, .tree-opt, .spot-c, .jump-opt, .btn, td, th, .tree-frame, .tree-slot, .pt-out, .lq li, label.choice').forEach(function(el){
    if (!el.offsetParent) return;
    var r = el.getBoundingClientRect(), name = el.className + ' "' + el.textContent.trim().slice(0, 30) + '"';
    if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX === 'visible') out.push('text wider than its box: ' + name);
    if (!scrolls(el) && (r.right > vw + 1 || r.left < -1)) out.push('off the screen: ' + name);
    if (getComputedStyle(el).display === 'inline') return;      // an inline box does not report the size of what it holds
    Array.prototype.forEach.call(el.children, function(c){
      if (!c.offsetParent && getComputedStyle(c).position !== 'fixed') return;
      var q = c.getBoundingClientRect();
      if (q.width && (q.right > r.right + 1.5 || q.left < r.left - 1.5 || q.bottom > r.bottom + 1.5 || q.top < r.top - 1.5)) out.push('child outside its box: ' + name + ' > ' + c.className);
    });
  });
  return out;
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(FILE); await pg.wait_for_timeout(700)
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        st = lambda i, js: pg.evaluate("i => { var b = document.getElementById(i); return (%s); }" % js, i)

        # 1. the explorer
        await go('tree')
        chips = await pg.evaluate("() => Array.from(document.querySelectorAll('.pt-chip')).map(c => c.dataset.w)")
        ok(len(chips) == 12 and len(set(chips)) == 12, 'twelve explorer words')
        ok(await pg.evaluate("() => document.querySelectorAll('.pt-node.on').length") == 0, 'no path lit before a tap')
        for k, w in enumerate(chips):
            it = BY['explorer ' + w]
            await pg.click('.pt-chip >> nth=%d' % k)
            on = await pg.evaluate("() => Array.from(document.querySelectorAll('.pt-node.on')).map(n => n.dataset.n).sort()")
            ok(on == sorted(['root', 'b%d' % (it['ans'] >> 1), 'l%d' % it['ans']]), 'explorer %s lights %s' % (w, on))
            out = await pg.evaluate("() => document.querySelector('.pt-out').textContent")
            want = '%s: %s, and the word %s in s. Add %s: %s.' % (w, 'one owner' if it['ans'] < 2 else 'more than one owner', 'ends' if it['ans'] & 1 else 'does not end',
                                                                    'the apostrophe alone' if it['ans'] == 3 else '\u2019s', curly(it['word']))
            ok(out == want, 'explorer %s says %r' % (w, out))
            ok(await pg.evaluate("() => document.querySelectorAll('.pt-chip.on').length") == 1, 'one chip pressed for ' + w)

        # 2. walk the tree
        trees = await pg.evaluate("() => Array.from(document.querySelectorAll('.treeq')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4), ans: +b.dataset.ans}))")
        ok(len(trees) == 10, 'ten walk-the-tree items')
        for T in trees:
            i, a1, a2 = T['id'], T['ans'] >> 1, T['ans'] & 1
            it = BY['tree ' + i]
            await go(T['tab'])
            ok(await st(i, "b.querySelectorAll('.tree-opt[data-s=\"2\"]:disabled').length") == 2, i + ' question 2 waits for question 1')
            # incorrect at question 1, either answer at question 2
            for v2 in (0, 1):
                await pg.click('#%s .tree-opt[data-s="1"][data-v="%d"]' % (i, 1 - a1)); await pg.click('#%s .tree-opt[data-s="2"][data-v="%d"]' % (i, v2))
                fb = await st(i, "b.querySelector('.sk-fb').textContent")
                ok(fb.startswith('Not quite. Go back to question 1') and it['text'].split(' of ')[-1] in fb, i + ' incorrect question 1: ' + fb[:60])
                ok(await st(i, "b.dataset.done") != '1' and await st(i, "b.querySelector('.tree-slot').textContent") == '', i + ' not finished after an incorrect walk')
            # question 1 chosen and left: nothing new is saved, and question 2 opens
            await pg.click('#%s .tree-opt[data-s="1"][data-v="%d"]' % (i, a1))
            ok(await st(i, "b.querySelectorAll('.tree-opt[data-s=\"2\"]:disabled').length") == 0 and await st(i, "b.querySelector('.sk-fb').textContent") == '', i + ' question 2 opens')
            await pg.click('#%s .tree-opt[data-s="2"][data-v="%d"]' % (i, 1 - a2))
            fb = await st(i, "b.querySelector('.sk-fb').textContent")
            ok(fb.startswith('Not quite. Question 1 is right.') and fb.rstrip('.').endswith(it['owner']), i + ' incorrect question 2: ' + fb[:80])
            await pg.click('#%s .tree-opt[data-s="2"][data-v="%d"]' % (i, a2))
            r = await st(i, "[b.dataset.done, b.dataset.first, b.dataset.tries, b.querySelector('.sk-fb').textContent, b.querySelector('.tree-slot').textContent, b.querySelectorAll('.tree-opt.right').length, b.querySelectorAll('.tree-opt:disabled').length]")
            ok(r[0] == '1' and r[1] == '0' and r[2] == '4', i + ' done after four walks, not first try: ' + str(r[:3]))
            ok(r[3].startswith('Correct.') and r[3].endswith('Written out: ' + curly(it['frame'].replace('___', it['word']))), i + ' feedback: ' + r[3][-60:])
            ok(r[4] == curly(it['word']) and r[5] == 2 and r[6] == 4, i + ' writes %r' % r[4])
        tally = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(tally == ['0 of 24', '6 of 24'], 'tally after the six scored tree items: ' + str(tally))

        # 3. find the extra apostrophe
        spots = await pg.evaluate("() => Array.from(document.querySelectorAll('.wordq')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4), ans: +b.dataset.ans}))")
        ok(len(spots) == 7, 'seven find-the-extra-apostrophe items')
        for S in spots:
            i, it = S['id'], BY['spot ' + S['id']]
            await go(S['tab'])
            notes = []
            for k in range(3):
                if k == S['ans']: continue
                await pg.click('#%s .spot-c >> nth=%d' % (i, k))
                fb = await st(i, "b.querySelector('.sk-fb').textContent")
                ok(fb.startswith('Not quite.') and fb.endswith('Tap a different word.') and 'That apostrophe has a job' not in fb, i + ' word %d: %s' % (k, fb[:60]))
                notes.append(fb)
            ok(len(set(notes)) == 2, i + ' each correct word has its own note')
            await pg.click('#%s .spot-c >> nth=%d' % (i, S['ans']))
            r = await st(i, "[b.dataset.done, b.dataset.first, b.querySelector('.sk-fb').textContent, b.querySelectorAll('.spot-c:disabled').length]")
            ok(r[0] == '1' and r[1] == '0' and r[2].startswith('Correct.') and 'Corrected: ' in r[2] and r[3] == 3, i + ' done: ' + str(r[:2]))
            fixed = r[2].split('Corrected: ')[1]
            ok(curly(it['fix']) in fixed and curly(it['choices'][S['ans']]) + ' ' not in fixed + ' ', i + ' corrected sentence: ' + fixed)

        # a walk left half done is not saved; finished items come back after a reload
        await pg.evaluate("() => skReset()"); await pg.wait_for_timeout(100)
        ok(await pg.evaluate("() => document.querySelectorAll('#tab-skill .sk.done').length") == 0, 'reset clears the skill tab')
        ok(await pg.evaluate("() => Array.from(document.querySelectorAll('#tab-skill .treeq')).every(b => b.querySelector('.tree-slot').textContent === '' && b.querySelectorAll('.tree-opt[data-s=\"2\"]:disabled').length === 2 && b.querySelector('.sk-fb').textContent === '')"), 'reset clears the tree items')
        await go('skill')
        a = BY['tree skA1']['ans']
        await pg.click('#skA1 .tree-opt[data-s="1"][data-v="%d"]' % (a >> 1)); await pg.click('#skA1 .tree-opt[data-s="2"][data-v="%d"]' % (a & 1))
        a2 = BY['tree skA2']['ans']
        await pg.click('#skA2 .tree-opt[data-s="1"][data-v="%d"]' % (a2 >> 1))                          # left half done
        a3 = BY['tree skA3']['ans']
        await pg.click('#skA3 .tree-opt[data-s="1"][data-v="%d"]' % (a3 >> 1)); await pg.click('#skA3 .tree-opt[data-s="2"][data-v="%d"]' % (1 - (a3 & 1)))   # incorrect at question 2
        await pg.click('#skB1 .spot-c >> nth=%d' % BY['spot skB1']['ans'])
        await pg.reload(); await pg.wait_for_timeout(700)
        await go('skill')
        r = await st('skA1', "[b.dataset.done, b.dataset.first, b.querySelector('.tree-slot').textContent, b.querySelector('.sk-fb').textContent.slice(0, 8)]")
        ok(r == ['1', '1', curly(BY['tree skA1']['word']), 'Correct.'], 'skA1 comes back finished: ' + str(r))
        r = await st('skA2', "[b.dataset.done || '', b.querySelectorAll('.tree-opt.on').length, b.querySelectorAll('.tree-opt[data-s=\"2\"]:disabled').length, b.querySelector('.sk-fb').textContent]")
        ok(r == ['', 0, 2, ''], 'skA2 (left half done) comes back untouched: ' + str(r))
        r = await st('skA3', "[b.dataset.done || '', b.querySelector('.sk-fb').textContent.slice(0, 31), b.querySelectorAll('.tree-opt[data-s=\"2\"]:disabled').length]")
        ok(r == ['', 'Not quite. Question 1 is right.', 0], 'skA3 comes back with its feedback: ' + str(r))
        r = await st('skB1', "[b.dataset.done, b.querySelector('.sk-fb').textContent.slice(0, 8)]")
        ok(r == ['1', 'Correct.'], 'skB1 comes back finished: ' + str(r))
        tally = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent]")
        ok(tally == ['2 of 24', '2 of 24'], 'tally after the reload: ' + str(tally))
        await pg.click('#skA3 .tree-opt[data-s="2"][data-v="%d"]' % (a3 & 1))
        r = await st('skA3', "[b.dataset.done, b.dataset.first, b.dataset.tries]")
        ok(r == ['1', '0', '2'], 'skA3 finishes on the second walk: ' + str(r))
        await pg.evaluate("() => skReset()")

        # 5. phone widths
        tabs = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        for wdt in (390, 360, 320):
            await pg.set_viewport_size({'width': wdt, 'height': 760}); await pg.wait_for_timeout(150)
            for t in tabs:
                await go(t)
                await pg.evaluate("() => document.querySelectorAll('.tab-content.active details').forEach(d => d.open = true)")
                if t == 'tree':
                    await pg.click('.pt-chip >> nth=5')
                bad = await pg.evaluate(FIT)
                ok(not bad, '%dpx %s: %s' % (wdt, t, '; '.join(bad[:4])))
            # a finished tree item and a finished word item at this width
            await go('skill')
            for sid in ('skA3', 'skA5'):
                a = BY['tree ' + sid]['ans']
                await pg.click('#%s .tree-opt[data-s="1"][data-v="%d"]' % (sid, a >> 1)); await pg.click('#%s .tree-opt[data-s="2"][data-v="%d"]' % (sid, a & 1))
            await pg.click('#skB4 .spot-c >> nth=%d' % BY['spot skB4']['ans'])
            bad = await pg.evaluate(FIT)
            ok(not bad, '%dpx skill tab with finished items: %s' % (wdt, '; '.join(bad[:4])))
            await pg.evaluate("() => skReset()")
        ok(not errs, 'page errors: ' + '; '.join(errs[:3]))
        await b.close()
    print('%d checks, %d failed' % (n[0], len(fails)))
    sys.exit(1 if fails else 0)

asyncio.run(main())
