"""Browser checks for SAT Grammar 11 (mixed review of Grammar 8 to 10): test_review.py set for 5 exit questions,
with the small-phone checks (390, 360, 320) and the link checks from test_verbs.py, and checks of this sheet's own parts.
Usage: python3 test_review2.py <file.html> <items.json> [repo root, to check that linked sheets exist]
       add --planted to plant errors in a copy of the page (kept in a temp folder outside the library) and confirm each is reported."""
import sys, json, asyncio, os, re, tempfile
from playwright.async_api import async_playwright
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
PATH, ITEMS = ARGS[0], json.load(open(ARGS[1], encoding='utf-8'))
ROOT = ARGS[2] if len(ARGS) > 2 else None
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
TABS = ['gameplan', 'types', 'map', 'skill', 'practice', 'score', 'tips', 'exit']
SKILLS = ['Verbs: agreement', 'Verbs: time and form', 'Pronouns and nouns', 'Modifiers', 'Parallel structure', 'Comparisons']
TYPES = ['Verb', 'Pronoun', 'Modifier', 'Parallel structure', 'Comparison']
LINKS = ['test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html', 'test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html',
         'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html', 'test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html']
fails, n, QUIET = [], [0], [False]
def ok(cond, msg):
    n[0] += 1
    if not cond:
        fails.append(msg)
        if not QUIET[0]: print('FAIL', msg)

async def run(PATH):
    FILE = 'file://' + os.path.abspath(PATH)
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
        ok(tabs == TABS, 'the eight tabs in order: ' + str(tabs))
        for t in tabs:
            ok(await pg.evaluate("t => !!document.querySelector('#tab-' + t + ' .tab-nav')", t), 'tab nav ' + t)
        await pg.click('#tab-%s .tab-nav-next' % tabs[0]); await pg.wait_for_timeout(100)
        ok(await pg.evaluate("t => document.getElementById('tab-' + t).classList.contains('active')", tabs[1]), 'Next goes to the second tab')
        ok(await pg.evaluate("() => document.querySelectorAll('.tab-row-label').length") == 3, 'three row labels')
        ok(await pg.evaluate("() => typeof SKILL_ORDER !== 'undefined' && JSON.stringify(SKILL_ORDER)") == json.dumps(SKILLS, separators=(',', ':')), 'six skill rows in order')
        ty = await pg.evaluate("() => Array.from(document.querySelectorAll('.chooseq')).filter(b => b.querySelectorAll('.jump-opt').length === 5).map(b => Array.from(b.querySelectorAll('.jump-opt')).map(o => o.textContent.trim()))")
        ok(len(ty) == 9 and all(t == TYPES for t in ty), 'nine name-the-type items, each with the five types: %d' % len(ty))
        await go(tabs[0])
        for i in range(await pg.evaluate("() => document.querySelectorAll('.demo-piece').length")):
            await pg.click('.demo-piece >> nth=%d' % i)
            ok(await pg.evaluate("i => document.querySelectorAll('.liftdemo')[i].querySelector('.lift-left').classList.contains('show')", i), 'demo %d lifts' % i)

        sk = await pg.evaluate("""() => Array.from(document.querySelectorAll('.sk')).map(b => ({id: b.id, tab: b.closest('.tab-content').id.slice(4),
            type: b.classList.contains('lift') ? 'lift' : b.classList.contains('place') ? 'place' : b.classList.contains('pairq') ? 'pair' : b.classList.contains('chooseq') ? 'choose' : b.classList.contains('spotq') ? 'spot' : 'jump',
            extra: +b.dataset.extra, n: b.querySelectorAll('.lift-seg, .jump-opt, .spot-c').length, need: b.dataset.need ? b.dataset.need.split(',').map(Number) : [],
            gaps: Array.from(b.querySelectorAll('.gap')).map(g => +g.dataset.k), pair: b.dataset.pair, ans: +b.dataset.ans, scored: b.closest('#tab-skill') !== null}))""")
        ok(len({s['id'] for s in sk}) == len(sk) and all(s['id'] for s in sk), 'skill item ids unique')
        want = {x['where'][7:]: x for x in ITEMS['items'] if x['where'].startswith('choose ')}
        ok(sorted(want) == sorted(s['id'] for s in sk), 'the quick-choice items on the page are the ones in the items file')
        for S in sk:
            w = want.get(S['id'])
            ok(w is not None and S['ans'] == w['ans'] and S['n'] == len(w['choices']), S['id'] + ': the page marks the same choice right as the items file')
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
        inline = [x for x in ITEMS['items'] if not x['where'].startswith(('practice', 'exit', 'choose', 'jump', 'spot'))]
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
        ok(NQ == 22 and [k['n'] for k in key] == list(range(1, 23)), 'twenty-two practice questions, numbered in order')
        ok(all(k['skill'] in SKILLS for k in key), 'every practice question sits under one of the six skills')
        ptxt = await pg.evaluate("() => document.getElementById('tab-practice').textContent")
        ok('25 minutes' in ptxt or '25:00' in ptxt, 'the practice section names its 25 minutes')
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

        await go('exit')
        ex = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => +q.dataset.ans)")
        ok(len(ex) == 5, 'five exit questions')
        ok(ex == [x['ans'] for x in ITEMS['items'] if x['where'].startswith('exit')], 'exit questions mark the same choices right as the items file: ' + str(ex))
        await pg.click('#exit1 .lq-c >> nth=%d' % ex[0]); await pg.click('#exit2 .lq-c >> nth=%d' % ((ex[1] + 1) % 4)); await pg.click('#exit3 .lq-c >> nth=%d' % ex[2]); await pg.click('#exit4 .lq-c >> nth=%d' % ex[3]); await pg.click('#exit5 .lq-c >> nth=%d' % ex[4])
        await pg.click('#exit2 .lq-c >> nth=%d' % ex[1])
        fb = await pg.evaluate("() => Array.from(document.querySelectorAll('.exitq')).map(q => [q.dataset.pick, q.querySelector('.lq-fb').textContent.slice(0, 10)])")
        ok(fb[0][1].startswith('Correct.') and fb[1][1].startswith('Not quite.') and fb[1][0] == str((ex[1] + 1) % 4), 'exit feedback and lock ' + str(fb))
        await pg.fill('#ruleBox', 'If the choices are forms of one verb, I check the subject first.')

        await pg.click('#rkgFab'); await pg.wait_for_timeout(200)
        stats = await pg.evaluate("() => document.getElementById('rkgStats').textContent")
        ok('%d/%d' % (first, nsk) in stats and '%d/%d' % (NQ - 2, NQ) in stats and '4/5' in stats, 'kit stats ' + stats)
        await pg.fill('#rkgName', 'Test Student')
        data = await pg.evaluate("() => { var d = rkgData(); return { titles: d.sections.map(s => s.title), take: d.takeaway, sheet: d.sheet, sum: rkgSummary(d), items: d.sections[0].items.map(i => [i.label, i.tag, i.yours, i.correct, i.ok]), err: d.error || '' }; }")
        ok(data['titles'] == ['Skill Practice', 'Practice section', 'Exit Ticket', 'Lesson questions'] and not data['err'], 'report sections ' + str(data['titles']) + data['err'])
        ok(data['take'].startswith('If the choices') and data['sheet'] == title, 'takeaway and sheet title: ' + data['sheet'])
        ok(len(data['items']) == nsk and all(i[1] and i[2] and i[3] for i in data['items']), 'every skill item reports a type, an answer and a key')
        async with pg.expect_download() as dl:
            await pg.click('.rkg-actions .rkg-b-gold')
        d = await dl.value; rp = os.path.join(tmp, 'report.html'); await d.save_as(rp)
        rep = open(rp, encoding='utf-8').read()
        ok('Test Student' in rep and 'Skill Practice' in rep and 'Exit Ticket' in rep and 'Key takeaway' in rep, 'downloaded report (%s)' % d.suggested_filename)
        await pg.click('.rkg-actions .rkg-b-ghost >> nth=2'); await pg.wait_for_timeout(600)

        await pg.reload(); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => [document.getElementById('skScore').textContent, document.getElementById('skDone').textContent, document.getElementById('sCorrect').textContent, document.getElementById('ruleBox').value.length > 10, document.querySelectorAll('.exitq.locked').length, document.querySelectorAll('.sk.done').length, !!document.getElementById('rkgBanner'), submitted]")
        ok(r == ['%d of %d' % (first, nsk), '%d of %d' % (nsk, nsk), '%d / %d' % (NQ - 2, NQ), True, 5, len(sk), True, True], 'restored after reload ' + str(r))
        await go('skill'); await pg.click('#tab-skill .tab-link'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [document.getElementById('skDone').textContent, document.querySelectorAll('#tab-skill .sk.done').length, document.querySelectorAll('#tab-skill .gap.on').length, document.querySelectorAll('.sk.done').length]")
        ok(r == ['0 of %d' % nsk, 0, 0, len(sk) - nsk], 'skill reset leaves the other tabs alone ' + str(r))
        await go('score'); await pg.click('#scoreBody .btn-ghost'); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => !submitted && document.querySelectorAll('.q input:checked').length === 0"), 'practice reset')
        await pg.click('.tool-btn[data-tool="cross"]'); await pg.click('#c1_2')
        ok(await pg.evaluate("() => document.getElementById('c1_2').classList.contains('struck') && !document.querySelector('#c1_2 input').checked"), 'cross-out tool')
        await pg.click('.tool-btn[data-tool="cross"]')
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        for t in tabs:
            await go(t); await pg.wait_for_timeout(60)
            ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            ok(ov <= 0, 'no sideways scroll at 1200px on %s (%d)' % (t, ov))
        # ---- small phones: open everything, answer every item (so every feedback line shows), then measure
        await pg.evaluate("""() => { document.querySelectorAll('.example-body, .solution-body').forEach(e => e.classList.add('open'));
            document.querySelectorAll('.chooseq').forEach(b => { if (b.dataset.done !== '1') b.querySelectorAll('.jump-opt')[(+b.dataset.ans + 1) % b.querySelectorAll('.jump-opt').length].click(); });
            document.querySelectorAll('.exitq').forEach(q => { if (!q.classList.contains('locked')) q.querySelectorAll('.lq-c')[+q.dataset.ans].click(); }); }""")
        await go('practice')
        for k in key: await pg.click('#c%d_%d input' % (k['n'], k['ans']))
        await pg.click('.submit-row .btn-gold'); await pg.wait_for_timeout(300)
        for w in (390, 360, 320):
            await pg.set_viewport_size({'width': w, 'height': 800})
            for tname in tabs:
                await go(tname); await pg.wait_for_timeout(60)
                ov = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                ok(ov <= 0, 'no sideways scroll at %dpx on %s (%d)' % (w, tname, ov))
                out = await pg.evaluate("""() => { var a = document.querySelector('.tab-content.active'), bad = [], vw = document.documentElement.clientWidth;
                    a.querySelectorAll('.sk, .txt, .tell, .lq, .highlight-box, .idea-box, .card, .technique-section, .ref-rule, .tip, .beast-tile, .forms-table, .sk-fb, .q, .q-why, .choice, .skill-row, td, th').forEach(e => {
                        var r = e.getBoundingClientRect(); if (!r.width) return;
                        var sc = e.closest('[style*="overflow-x:auto"], .table-scroll');
                        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === 'visible' && !sc) bad.push(e.className + ' content wider than box: ' + e.textContent.trim().slice(0, 40));
                        if ((r.right > vw + 0.5 || r.left < -0.5) && !sc) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); });
                    a.querySelectorAll('.jump-opt, .lq-c, .tab-link').forEach(e => { var r = e.getBoundingClientRect(); if (r.width && (r.right > vw + 0.5 || r.left < -0.5)) bad.push(e.className + ' outside the screen: ' + e.textContent.trim().slice(0, 40)); });
                    return bad.slice(0, 4); }""")
                ok(not out, 'everything inside its box at %dpx on %s: %s' % (w, tname, out))

        # ---- links
        await pg.set_viewport_size({'width': 1200, 'height': 900})
        links = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a[href^=\"http\"]')).map(a => a.href)")
        rels = sorted({h[len(SITE):] for h in links if h.startswith(SITE)})
        ok(rels == LINKS, 'the links to other sheets are the four expected ones: ' + str(rels))
        for h in sorted(set(links)):
            if h.startswith(SITE):
                rel = h[len(SITE):]
                ok(re.fullmatch(r'test-prep/sat/SAT-Grammar-(?:[1-9]|10)-[A-Za-z0-9-]+\.html', rel) is not None, 'link has the expected shape: ' + rel)
                if ROOT: ok(os.path.exists(os.path.join(ROOT, rel)), 'linked sheet exists in the library: ' + rel)
            else:
                ok(h.startswith('https://satsuite.collegeboard.org/') or h.startswith('https://bluebook.collegeboard.org/'), 'outside link goes to College Board: ' + h)
        tl = await pg.evaluate("() => Array.from(document.querySelectorAll('.tab-content a.tab-link[onclick*=switchTab]')).map(a => (a.getAttribute('onclick').match(/switchTab\\(\\\"([a-z]+)\\\"/) || a.getAttribute('onclick').match(/switchTab\\('([a-z]+)'/) || [])[1])")
        ok(all(x in tabs for x in tl), 'tab links point at tabs that exist: ' + str(sorted(set(str(x) for x in tl))))
        ok(not errs, 'no page errors: ' + str(errs[:3]))
        await b.close()
    return n[0], list(fails)


def plants(src):
    """Copies of the page, each with one error planted. Returns (name, html)."""
    out = []
    def sub(name, a, b, count=1):
        assert a in src, 'plant target missing: ' + name
        out.append((name, src.replace(a, b, count)))
    m = re.search(r'var KEY = (\[.*?\]);', src, flags=re.S); key = json.loads(m.group(1))
    bad = json.loads(m.group(1)); bad[6]['ans'] = (bad[6]['ans'] + 1) % 4
    out.append(('the page scores another letter at Q7', src[:m.start(1)] + json.dumps(bad) + src[m.end(1):]))
    bad = json.loads(m.group(1)); bad[3]['skill'] = 'Verbs'
    out.append(('a question sits under a skill that has no row', src[:m.start(1)] + json.dumps(bad) + src[m.end(1):]))
    mm = re.search(r'(class="lq exitq" id="exit5" data-ans=")(\d)', src)
    out.append(('exit question 5 marks another choice right', src[:mm.start(2)] + str((int(mm.group(2)) + 1) % 4) + src[mm.end(2):]))
    mm = re.search(r'(class="sk jumpq chooseq" id="skB4" data-ans=")(\d)', src)
    out.append(('a quick-choice item marks another choice right', src[:mm.start(2)] + str((int(mm.group(2)) + 1) % 3) + src[mm.end(2):]))
    mm = re.search(r'(<div class="lq" data-ans=")(\d)', src)
    out.append(('an inline question marks another choice right', src[:mm.start(2)] + str((int(mm.group(2)) + 1) % 4) + src[mm.end(2):]))
    sub('a link to a sheet that does not exist', 'SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html', 'SAT-Grammar-9-Pronouns.html', -1)
    sub('a script error on load', 'var KEY = ', 'undefinedCall(); var KEY = ')
    sub('a long unbroken word that pushes a phone sideways', 'Each question tests one skill.', 'Each question tests one skill. ' + 'W' * 70)
    sub('an exit question removed', 'id="exit5"', 'id="exit5x"')
    sub('a tab renamed so its button opens nothing', 'id="tab-map"', 'id="tab-mapp"')
    sub('the phone rule for the By skill rows left out', '@media (max-width: 480px) { .skill-row', '@media (max-width: 1px) { .skill-row')
    return out


async def planted():
    src = open(PATH, encoding='utf-8').read()
    tmp = tempfile.mkdtemp(prefix='review2_planted_')          # outside the library folder
    caught, todo = 0, plants(src)
    QUIET[0] = True
    for i, (name, page) in enumerate(todo):
        fp = os.path.join(tmp, 'plant%d.html' % i)
        open(fp, 'w', encoding='utf-8').write(page)
        del fails[:]; n[0] = 0
        try:
            _, f = await run(fp)
        except Exception as e:                                  # a page too broken to drive counts as reported
            f = ['the test stopped: ' + str(e)[:80]]
        if f: caught += 1
        else: print('NOT CAUGHT', name)
    QUIET[0] = False
    print('planted page errors: %d of %d caught' % (caught, len(todo)))
    return caught == len(todo)


async def main():
    total, f = await run(PATH)
    print('%s: %d checks, %d failed' % (os.path.basename(PATH), total, len(f)))
    good = not f
    if '--planted' in sys.argv:
        good = await planted() and good
    sys.exit(0 if good else 1)
asyncio.run(main())
