"""Browser checks for ACT Reading: One Passage, Three Strategies.

    python3 test_act_reading.py <built sheet .html> [path to Chrome]

Drives the whole sheet in a headless browser, the way a student would:
  tabs and Next buttons; the three strategy walks from the first step to the last (labelling the passage,
  sorting the stems, reading paragraph by paragraph, and for every question: tap the proof, compare with the
  model, choose, read why); every kind of proof feedback; the three-sentence limit; the covers on unread text;
  the clocks; ratings; Compare; the printed key; saving and restoring after a reload; the results for a tutor
  and the downloaded report; starting one strategy again and starting fresh; keyboard use; and the page width
  on a desktop and on two phone sizes.
One question in three is answered incorrectly on purpose, so both kinds of feedback are seen.
Needs Python Playwright and a Chrome or Chromium binary (the cloud container has both; the Mac shell does not).
"""
import sys, json, asyncio, os, re, tempfile
from playwright.async_api import async_playwright

PATH = sys.argv[1]
CHROME = sys.argv[2] if len(sys.argv) > 2 else '/usr/bin/google-chrome'
FILE = 'file://' + os.path.abspath(PATH)
KEY = 'lcc-rk:act-reading-one-passage-three-strategies:progress'
RUNS = ['pf', 'qf', 'pp']
NAMES = {'pf': 'Passage First', 'qf': 'Questions First', 'pp': 'Paragraph by Paragraph'}
L = 'ABCD'
fails, n = [], [0]


def ok(cond, msg):
    n[0] += 1
    if not cond:
        fails.append(msg)
        print('FAIL', msg)
    return cond


def fmt(s):
    s = int(round(s))
    return '%d:%02d' % (s // 60, s % 60)


# how the proof is marked for each question, so every kind of feedback is seen in each run
MODES = ['all', 'part', 'near', 'miss', 'skip', 'extra', 'all', 'near_and_hit', 'four']


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        tmp = tempfile.mkdtemp()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
        pg = await ctx.new_page()
        pg.set_default_timeout(8000)
        errs, dialogs = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)

        async def on_dialog(d):
            dialogs.append(d.message)
            await d.accept()
        pg.on('dialog', lambda d: asyncio.ensure_future(on_dialog(d)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(FILE)
        await pg.wait_for_timeout(700)
        ok(await pg.evaluate("k => localStorage.getItem(k)", KEY) is None, 'nothing is saved when the sheet is first opened')
        D = await pg.evaluate('() => AR_DATA')
        Q = D['questions']
        sent_ids = sorted(D['sents'], key=lambda x: [int(y) for y in x.split('.')])
        ev = lambda js, arg=None: pg.evaluate(js, arg)
        state = lambda: pg.evaluate('() => JSON.parse(JSON.stringify(AR))')
        go = lambda t: pg.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
        txt = lambda sel: pg.evaluate("s => { var e = document.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }", sel)
        count = lambda sel: pg.evaluate("s => document.querySelectorAll(s).length", sel)
        dec = lambda h: pg.evaluate("h => { var d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\\s+/g, ' ').trim(); }", h)
        vis = lambda sel: pg.evaluate("s => { var e = document.querySelector(s); if (!e) return false; var r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; }", sel)

        # ------------------------------------------------------------ the page and its tabs
        ok((await pg.title()) == 'ACT Reading: One Passage, Three Strategies: Interactive Worksheet', 'page title: ' + await pg.title())
        tabs = await ev("() => Array.from(document.querySelectorAll('.tab-button')).map(b => b.id.slice(4))")
        ok(tabs == ['gameplan'] + RUNS + ['compare'], 'tab order: ' + str(tabs))
        ok(await count('.tab-row-label') == 3, 'three tab row labels')
        ok(await ev("() => document.querySelector('.tab-content.active').id") == 'tab-gameplan', 'the sheet opens on the Game Plan')
        for i, t in enumerate(tabs):
            await go(t)
            ok(await count('.tab-content.active') == 1 and await count('.tab-button.active') == 1, 'one pane and one button active on ' + t)
            ok(await count('#tab-%s .tab-nav' % t) == 1, 'Next bar at the bottom of ' + t)
            await pg.click('#tab-%s .tab-nav-next' % t)
            await pg.wait_for_timeout(40)
            ok(await ev("t => document.getElementById('tab-' + t).classList.contains('active')", tabs[(i + 1) % len(tabs)]), 'Next from ' + t)
            if i > 0:
                await go(t)
                await pg.click('#tab-%s .tab-nav-prev' % t)
                ok(await ev("t => document.getElementById('tab-' + t).classList.contains('active')", tabs[i - 1]), 'Back from ' + t)
        await go('gameplan')
        lib = await ev("() => Array.from(document.querySelectorAll('a')).filter(a => a.textContent.indexOf('Back to the library') >= 0).map(a => a.getAttribute('href'))")
        ok(lib == ['../../index.html', '../../index.html'], 'library links in the header and footer: ' + str(lib))
        ok(await count('#tab-gameplan .gp-fact') == 4 and await count('#tab-gameplan .fail') == 6 and await count('#tab-gameplan .strat') == 3, 'Game Plan: four fact tiles, six labels, three strategies')
        ok(await count('#tab-gameplan .section-number') == 5, 'Game Plan: five numbered sections')
        for i, k in enumerate(RUNS):
            await go('gameplan')
            await pg.click('#tab-gameplan .strat >> nth=%d >> button' % i)
            ok(await ev("t => document.getElementById('tab-' + t).classList.contains('active') && document.getElementById('btn-' + t).classList.contains('active')", k), 'Game Plan button opens ' + NAMES[k])
        # the floating results button would cover the passage, so it shows only off the strategy tabs
        for t in tabs:
            await go(t)
            ok(await vis('#rkgFab') == (t not in RUNS), 'floating results button %s on %s' % ('hidden' if t in RUNS else 'shown', t))

        # ------------------------------------------------------------ helpers for a walk
        async def step_of(k):
            s = await state()
            return s['runs'][k]['step'], D['runs'][k]['steps'][s['runs'][k]['step']]

        async def next_step(k):
            await pg.click('#main-%s .step-next' % k)
            await pg.wait_for_timeout(30)

        async def covered(k):
            return await ev("k => Array.from(document.querySelectorAll('#pass-' + k + ' .para.covered')).map(e => +e.dataset.p)", k)

        async def focus(k):
            return await ev("k => Array.from(document.querySelectorAll('#pass-' + k + ' .para.focus')).map(e => +e.dataset.p)", k)

        async def classes(k, sid):
            return await ev("a => document.querySelector('#pass-' + a[0] + ' .sent[data-s=\"' + a[1] + '\"]').className", [k, sid])

        async def tap(k, sid):
            await pg.click('#pass-%s .sent[data-s="%s"]' % (k, sid))

        expect = {k: {'correct': 0, 'proof': 0, 'picks': {}} for k in RUNS}

        async def do_question(k, st, idx, upto):
            """One question step: mark the proof in one of several ways, compare, choose, read why."""
            qn = st['n']
            q = Q[qn - 1]
            tag = '%s Q%d' % (k, qn)
            order = [s['n'] for s in D['runs'][k]['steps'] if s['t'] == 'q']
            ok(await txt('#top-%s .q-badge' % k) == 'Question %d' % qn, tag + ': the question number is shown')
            ok(D['cats'][q['cat']] in (await txt('#top-%s .q-kicker' % k)) and (await dec(q['type'])) in (await txt('#top-%s .q-kicker' % k)), tag + ': category and type are shown')
            ok((await txt('#top-%s .q-ord' % k)) == '%d of 9 in this order' % (order.index(qn) + 1), tag + ': place in this order')
            ok(len(await txt('#top-%s .how-box' % k)) > 40, tag + ': a note for this strategy')
            ok(await ev("k => document.getElementById('walk-' + k).classList.contains('mode-q') && document.getElementById('pass-' + k).classList.contains('tap')", k), tag + ': the passage can be tapped')
            ok(await count('#main-%s .ch' % k) == 0, tag + ': choices are hidden until the proof is compared')
            ok(await ev("k => document.querySelector('#main-' + k + ' .ev-go').disabled && document.querySelector('#main-' + k + ' .step-next').disabled", k), tag + ': Compare and Next wait')
            ok(await covered(k) == list(range(upto + 1, 8)), tag + ': covered paragraphs %s' % (await covered(k)))
            ok(all(int(s.split('.')[0]) <= upto for s in q['model']), tag + ': the model proof is in text already uncovered')
            if st.get('focus'):
                ok(await focus(k) == st['focus'], tag + ': outlined paragraph %s' % (await focus(k)))
            visible = [s for s in sent_ids if int(s.split('.')[0]) <= upto]
            other = [s for s in visible if s not in q['model'] and s not in q['also']]
            also = [s for s in q['also'] if s in visible]
            mode = MODES[(idx + RUNS.index(k)) % len(MODES)]
            if mode == 'part' and len(q['model']) < 2:
                mode = 'all'
            if mode in ('near', 'near_and_hit') and not also:
                mode = 'miss'
            marks = {'all': q['model'], 'part': q['model'][:1], 'near': also[:1], 'miss': other[:1], 'skip': [],
                     'extra': q['model'][:2] + other[-1:], 'near_and_hit': q['model'][:1] + also[:1], 'four': q['model'][:1] + other[:2]}[mode]
            for s in marks:
                await tap(k, s)
            if marks:
                got = (await state())['runs'][k]['q'][str(qn)]['ev']
                ok(got == marks, tag + ': marked sentences are recorded: ' + str(got))
                ok(all(['picked' in await classes(k, s) for s in marks]), tag + ': marked sentences are highlighted')
                ok((await txt('#evc-' + k)) == 'Marked: %d %s' % (len(marks), 'sentence' if len(marks) == 1 else 'sentences'), tag + ': the count of marked sentences')
                ok(await ev("a => document.querySelector('#pass-' + a[0] + ' .sent[data-s=\"' + a[1] + '\"]').getAttribute('aria-pressed')", [k, marks[0]]) == 'true', tag + ': a marked sentence is announced as pressed')
            if mode == 'four':                       # a fourth sentence is refused; unmarking makes room
                await tap(k, other[2])
                got = (await state())['runs'][k]['q'][str(qn)]['ev']
                ok(len(got) == 3 and other[2] not in got, tag + ': a fourth sentence is not marked')
                ok(await vis('#evf-' + k) and 'up to three' in (await txt('#evf-' + k)), tag + ': the limit is explained')
                await tap(k, other[1])
                got = (await state())['runs'][k]['q'][str(qn)]['ev']
                ok(got == [q['model'][0], other[0]] and 'picked' not in await classes(k, other[1]), tag + ': tapping a marked sentence unmarks it')
                marks = got
            if mode == 'skip':
                ok(await ev("k => document.querySelector('#main-' + k + ' .ev-go').disabled", k), tag + ': Compare stays off with nothing marked')
                await pg.click('#main-%s .ev-skip' % k)
            else:
                await pg.click('#main-%s .ev-go' % k)
            await pg.wait_for_timeout(30)
            qs = (await state())['runs'][k]['q'][str(qn)]
            ok(qs['cmp'] is True and qs['skip'] == (mode == 'skip'), tag + ': compared (%s)' % mode)
            hit = [s for s in marks if s in q['model']]
            near = [s for s in marks if s in q['also']]
            miss = [s for s in marks if s not in q['model'] and s not in q['also']]
            fb = await txt('#main-%s .fb' % k)
            want = ('Here is the model proof, in gold' if mode == 'skip' else 'Your proof matches the model.' if len(hit) == len(q['model'])
                    else 'You found part of the model proof: %d of %d' % (len(hit), len(q['model'])) if hit else 'Close.' if near else 'Not quite. The model proof is somewhere else')
            ok(fb.startswith(want), tag + ': proof feedback for "%s" is "%s": %s' % (mode, want, fb[:70]))
            if miss and mode != 'miss':
                ok('not needed for this question' in fb, tag + ': extra sentences are named')
            if near and hit:
                ok('the answer too' in fb, tag + ': supporting sentences are credited')
            got_model = await ev("k => Array.from(document.querySelectorAll('#pass-' + k + ' .sent.model')).map(e => e.dataset.s)", k)
            ok(got_model == sorted(q['model'], key=lambda x: [int(y) for y in x.split('.')]), tag + ': the model proof is shown in the passage: ' + str(got_model))
            for s in near:
                ok('near' in await classes(k, s), tag + ': a supporting sentence is marked as close')
            for s in miss:
                ok('miss' in await classes(k, s), tag + ': an unneeded sentence is marked in gray')
            ok(await ev("k => { var p = document.getElementById('pass-' + k); return p.classList.contains('shown') && !p.classList.contains('tap'); }", k), tag + ': the passage stops taking taps')
            first_model_seen = await ev("k => { var p = document.getElementById('pass-' + k), s = p.querySelector('.sent.model'); if (p.scrollHeight <= p.clientHeight + 2) return true; var a = p.getBoundingClientRect(), b = s.getBoundingClientRect(); return b.top >= a.top - 2 && b.top <= a.bottom; }", k)
            ok(first_model_seen, tag + ': the model proof is in view in the passage box')
            await tap(k, visible[0])
            ok((await state())['runs'][k]['q'][str(qn)]['ev'] == marks, tag + ': a tap after comparing changes nothing')
            # choose
            ok(await count('#main-%s .ch' % k) == 4 and await count('#main-%s .ch:disabled' % k) == 0, tag + ': four choices to pick from')
            ok(await ev("k => document.querySelector('#main-' + k + ' .step-next').disabled", k), tag + ': Next waits for an answer')
            shown = await ev("k => Array.from(document.querySelectorAll('#main-' + k + ' .ch .ch-t')).map(e => e.textContent.replace(/\\s+/g, ' ').trim())", k)
            ok(shown == [await dec(c) for c in q['choices']], tag + ': the choices are in the keyed order')
            wrong_turn = (idx + RUNS.index(k)) % 3 == 1
            pick = (q['ans'] + 1 + idx) % 4 if wrong_turn else q['ans']
            if pick == q['ans'] and wrong_turn:
                pick = (pick + 1) % 4
            await pg.click('#main-%s .ch >> nth=%d' % (k, pick))
            await pg.wait_for_timeout(30)
            expect[k]['picks'][qn] = pick
            expect[k]['correct'] += pick == q['ans']
            expect[k]['proof'] += bool(hit)
            ok((await state())['runs'][k]['q'][str(qn)]['pick'] == pick, tag + ': the pick is recorded')
            ok(await count('#main-%s .ch:disabled' % k) == 4, tag + ': the first pick locks')
            await ev("a => arPick(a[0], a[1])", [k, (pick + 1) % 4])
            ok((await state())['runs'][k]['q'][str(qn)]['pick'] == pick, tag + ': a second pick is ignored')
            marks_shown = await ev("k => Array.from(document.querySelectorAll('#main-' + k + ' .ch')).map(e => (e.classList.contains('right') ? 'r' : '') + (e.classList.contains('wrong') ? 'w' : ''))", k)
            want_marks = ['r' if i == q['ans'] else 'w' if i == pick else '' for i in range(4)]
            ok(marks_shown == want_marks, tag + ': the key and the pick are marked: ' + str(marks_shown))
            afb = await txt('#main-%s .ans-fb' % k)
            if pick == q['ans']:
                ok(afb == 'Correct. The answer is %s.' % L[q['ans']], tag + ': feedback: ' + afb)
            else:
                ok(afb == 'Not quite. The answer is %s. Read why %s does not work, then why %s does.' % (L[q['ans']], L[pick], L[q['ans']]), tag + ': feedback: ' + afb)
            ok((await txt('#main-%s .own-line' % k)).startswith('In plain words:'), tag + ': the answer in plain words')
            rows = await ev("k => Array.from(document.querySelectorAll('#main-' + k + ' .why-row')).map(e => [e.querySelector('.ltr').textContent, e.querySelector('.why-tag').textContent, e.classList.contains('is-key'), e.classList.contains('is-pick'), e.textContent.length])", k)
            want_rows = [[L[i] + '.', 'Supported by the passage' if i == q['ans'] else D['fails'][q['wrong'][str(i)][0]][0], i == q['ans'], i == pick] for i in range(4)]
            ok([r[:4] for r in rows] == want_rows, tag + ': a reason for each choice, with its label: ' + str([r[:2] for r in rows]))
            ok(all(r[4] > 60 for r in rows), tag + ': each reason has text')
            row_text = await ev("k => Array.from(document.querySelectorAll('#main-' + k + ' .why-row')).map(e => e.textContent.replace(/\\s+/g, ' ').trim())", k)
            want_text = [await dec(q['right'] if i == q['ans'] else q['wrong'][str(i)][1]) for i in range(4)]
            ok(all(t.endswith(w) for t, w in zip(row_text, want_text)), tag + ': each choice is shown with its own reason')
            ok((await dec(q['own'])) in (await txt('#main-%s .own-line' % k)), tag + ': the plain-words answer is this question\'s')
            ok(not await ev("k => document.querySelector('#main-' + k + ' .step-next').disabled", k), tag + ': Next is ready')

        async def walk(k):
            steps = D['runs'][k]['steps']
            await go(k)
            s = await state()
            ok(s['runs'][k]['step'] == 0 and not s['runs'][k]['started'], k + ': starts at the first step, clock not started')
            ok((await txt('#stepno-' + k)) == 'Step 1 of %d' % len(steps), k + ': step counter')
            ok(await count('#dots-%s .walk-dot' % k) == len(steps) and await count('#dots-%s .walk-dot:disabled' % k) == len(steps) - 1, k + ': one dot for each step, later ones off')
            ok((await txt('#clock-' + k)) == '0:00', k + ': clock at zero')
            ok(not await ev("k => document.getElementById('pass-' + k).classList.contains('tap')", k), k + ': the passage is not tappable on the first step')
            ok(await covered(k) == ([] if k == 'pf' else list(range(1, 8))), k + ': cover at the start: ' + str(await covered(k)))
            if k != 'pf':
                ok(await vis('#pass-%s .para[data-p="1"] .para-cover' % k) and not await vis('#pass-%s .sent[data-s="1.1"]' % k), k + ': covered text is hidden behind a note')
            qi = 0
            for i, st in enumerate(steps):
                cur, cst = await step_of(k)
                if not ok(cur == i, '%s: on step %d (%s), expected %d' % (k, cur, cst['t'], i)):
                    return
                ok((await txt('#stepno-' + k)) == 'Step %d of %d' % (i + 1, len(steps)), '%s step %d: counter' % (k, i + 1))
                ok(await ev("a => document.querySelectorAll('#dots-' + a[0] + ' .walk-dot.now').length === 1 && Array.from(document.querySelectorAll('#dots-' + a[0] + ' .walk-dot')).indexOf(document.querySelector('#dots-' + a[0] + ' .walk-dot.now')) === a[1]", [k, i]), '%s step %d: the dot for this step is lit' % (k, i + 1))
                upto = 7 if st.get('upto') is None else st['upto']
                t = st['t']
                if t == 'intro':
                    ok(st['title'] in (await txt('#top-%s h3' % k)), k + ': introduction title')
                    await pg.click('#main-%s .step-next' % k)          # "Start the clock and begin"
                    await pg.wait_for_timeout(30)
                    ok((await state())['runs'][k]['started'], k + ': the clock is started by the button')
                    continue
                if t == 'map':
                    ok(await ev("k => document.getElementById('pass-' + k).classList.contains('mapping')", k), k + ': label boxes are open')
                    ok(await ev("k => document.querySelector('#main-' + k + ' .step-next').disabled", k), k + ': Next waits for the labels')
                    for pnum in range(1, 8):
                        mine = '' if pnum % 3 == 0 else 'my label %d' % pnum
                        if mine:
                            await pg.fill('#lab-%s-%d' % (k, pnum), mine)
                        if pnum == 2:
                            await pg.press('#lab-%s-%d' % (k, pnum), 'Enter')
                        else:
                            await pg.click('#pass-%s .para[data-p="%d"] .map-go' % (k, pnum))
                        ok(D['labels'][pnum - 1] in (await ev("a => document.querySelector('#pass-' + a[0] + ' .para[data-p=\"' + a[1] + '\"] .map-model').innerHTML", [k, pnum])), '%s: model label for paragraph %d appears' % (k, pnum))
                        ok(await ev("a => document.getElementById('lab-' + a[0] + '-' + a[1]).readOnly", [k, pnum]), '%s: label %d locks after comparing' % (k, pnum))
                        ok((await txt('#main-%s .ev-count' % k)) == 'Labels compared: %d of 7' % pnum, '%s: label count %d' % (k, pnum))
                        ok(await ev("k => document.querySelector('#main-' + k + ' .step-next').disabled", k) == (pnum < 7), '%s: Next after %d labels' % (k, pnum))
                    s = await state()
                    ok(s['runs'][k]['labels'].get('1') == 'my label 1' and s['runs'][k]['labels'].get('3', '') == '', k + ': typed labels are kept, empty ones allowed')
                    await next_step(k)
                    lab = await txt('#pass-%s .para[data-p="1"] .para-label' % k)
                    ok(lab.startswith('my label 1') and D['labels'][0] in lab, k + ': labels stay beside the paragraphs: ' + lab[:60])
                    lab3 = await txt('#pass-%s .para[data-p="3"] .para-label' % k)
                    ok(lab3 == D['labels'][2], k + ': an empty label shows the model label')
                    continue
                if t == 'sort':
                    ok(await count('#main-%s .sort-item' % k) == 9, k + ': nine stems to sort')
                    ok(await covered(k) == list(range(1, 8)), k + ': the passage stays covered while sorting')
                    ok(await ev("k => document.querySelector('#main-' + k + ' .step-next').disabled", k), k + ': Next waits for the sort')
                    bins = [x[0] for x in D['bins']]
                    for j, q in enumerate(Q):
                        sel = '#sort-%s-%d' % (k, q['n'])
                        if j % 3 == 0:                 # a miss first
                            wrong_bin = [x for x in bins if x != q['needs']][j % 2]
                            await pg.click('%s .sort-opt >> nth=%d' % (sel, bins.index(wrong_bin)))
                            ok((await txt(sel + ' .sort-fb')).startswith('Not quite.') and (await txt(sel + ' .sort-fb')).endswith('Try another group.'), '%s: sort miss on stem %d' % (k, q['n']))
                            ok(await count(sel + ' .sort-opt.wrong') == 1 and await count(sel + '.done') == 0, '%s: stem %d is not sorted yet' % (k, q['n']))
                        await pg.click('%s .sort-opt >> nth=%d' % (sel, bins.index(q['needs'])))
                        fbt = await txt(sel + ' .sort-fb')
                        ok(fbt.startswith('Correct. ' + {'place': 'Names the place.', 'scan': 'Gives you something to scan for.', 'whole': 'Needs the whole passage.'}[q['needs']]), '%s: sort feedback for stem %d: %s' % (k, q['n'], fbt[:50]))
                        ok(await count(sel + ' .sort-opt:disabled') == 3 and await count(sel + ' .sort-opt.right') == 1, '%s: stem %d locks when sorted' % (k, q['n']))
                        ok((await txt('#main-%s > .ev-count' % k)) == 'Sorted: %d of 9' % (j + 1), '%s: sorted count %d' % (k, j + 1))
                    s = await state()
                    ok(all(s['runs'][k]['sort'][str(q['n'])] == q['needs'] for q in Q), k + ': the sort is recorded')
                    ok(s['runs'][k]['tries']['1'] == 2 and s['runs'][k]['tries']['2'] == 1, k + ': tries are counted')
                    line = await txt('#main-%s .order-line' % k)
                    ok(line is not None and [int(x) for x in re.findall(r'\d+', line)] == [x['n'] for x in steps if x['t'] == 'q'], k + ': the order of work is shown: ' + str(line))
                    await next_step(k)
                    ok(await covered(k) == [], k + ': the passage is uncovered after the sort')
                    continue
                if t == 'stems':
                    ok(await count('#main-%s .stem-list li' % k) == 9, k + ': nine stems are listed')
                    ok(await count('#main-%s .ch' % k) == 0, k + ': no choices on the stem list')
                    ok(await covered(k) == list(range(1, 8)), k + ': the passage is covered while the stems are read')
                    await next_step(k)
                    continue
                if t == 'read':
                    ok(await covered(k) == list(range(st['para'] + 1, 8)), '%s: reading paragraph %d, covered %s' % (k, st['para'], await covered(k)))
                    ok(await focus(k) == [st['para']], '%s: paragraph %d is outlined' % (k, st['para']))
                    ok(await vis('#pass-%s .sent[data-s="%d.1"]' % (k, st['para'])), '%s: paragraph %d can be read' % (k, st['para']))
                    ok(not await ev("k => document.getElementById('pass-' + k).classList.contains('tap')", k), '%s: no tapping on a reading step' % k)
                    await next_step(k)
                    continue
                if t == 'note':
                    ok(st['title'] in (await txt('#top-%s h3' % k)), '%s: note title "%s"' % (k, st['title']))
                    if st.get('focus'):
                        ok(await focus(k) == st['focus'], '%s: note outlines %s' % (k, st['focus']))
                    await next_step(k)
                    continue
                if t == 'q':
                    await do_question(k, st, qi, upto)
                    qi += 1
                    if qi == 2:                         # Back, the dots, and coming forward again keep the work
                        await pg.click('#main-%s .step-back' % k)
                        ok((await step_of(k))[0] == i - 1, k + ': Back goes one step back')
                        await ev("a => arJump(a[0], a[1])", [k, i + 1])
                        ok((await step_of(k))[0] == i - 1, k + ': a dot for a step not reached yet does nothing')
                        await pg.click('#dots-%s .walk-dot >> nth=%d' % (k, i))
                        ok((await step_of(k))[0] == i and await count('#main-%s .why-row' % k) == 4, k + ': a dot returns to an answered question with its reasons')
                    await next_step(k)
                    continue
                if t == 'done':
                    s = await state()
                    r = s['runs'][k]
                    ok(r['done'] is True, k + ': finished')
                    tiles = await ev("k => Array.from(document.querySelectorAll('#top-' + k + ' .readout-value')).map(e => e.textContent)", k)
                    ok(tiles == [fmt(r['t']), '%d of 9' % expect[k]['correct'], '%d of 9' % expect[k]['proof']], '%s: finish tiles %s (expected %d correct, %d proof)' % (k, tiles, expect[k]['correct'], expect[k]['proof']))
                    ok(all(r['q'][str(qn)]['pick'] == pk for qn, pk in expect[k]['picks'].items()) and len(r['q']) == 9, k + ': all nine picks are recorded')
                    t0 = r['t']
                    await pg.wait_for_timeout(1300)
                    ok((await state())['runs'][k]['t'] == t0, k + ': the clock stops at the finish')
                    await pg.click('#main-%s .rate-btn >> nth=3' % k)
                    ok((await state())['runs'][k]['rate'] == 4 and await count('#main-%s .rate-btn.on' % k) == 1, k + ': a rating is recorded')
                    await pg.click('#main-%s .rate-btn >> nth=3' % k)
                    ok((await state())['runs'][k]['rate'] == 0, k + ': pressing the same rating again clears it')
                    await pg.click('#main-%s .rate-btn >> nth=%d' % (k, RUNS.index(k) + 2))
                    ok((await state())['runs'][k]['rate'] == RUNS.index(k) + 3, k + ': rating set')
                    ok(await count('#main-%s .step-next' % k) == 0, k + ': no Next on the last step')

        # ------------------------------------------------------------ Passage First, with the clock checked on the way
        await go('pf')
        ok(not await ev("() => document.getElementById('pass-pf').classList.contains('tap')") and (await state())['runs']['pf']['q'] == {}, 'pf: nothing recorded yet')
        await pg.click('#pass-pf .sent[data-s="1.1"]')
        ok((await state())['runs']['pf']['q'] == {}, 'pf: a tap on the passage before a question does nothing')
        await walk('pf')
        s = await state()
        ok(s['runs']['pf']['t'] >= 1, 'pf: the clock ran during the walk (%s s)' % s['runs']['pf']['t'])
        ok(await ev("() => /Try Questions First/.test(document.querySelector('#main-pf').textContent)"), 'pf: the finish step offers the next strategy')
        await pg.click('#main-pf .step-nav .btn-green')
        ok(await ev("() => document.getElementById('tab-qf').classList.contains('active')"), 'pf: "Try Questions First" opens that tab')

        # the clock runs only for the open tab's strategy, and only once started
        await pg.wait_for_timeout(1300)
        ok((await state())['runs']['qf']['t'] == 0, 'qf: the clock does not run before Start')
        await pg.click('#main-qf .step-next')
        await pg.wait_for_timeout(2300)
        t_qf = (await state())['runs']['qf']['t']
        ok(2 <= t_qf <= 3, 'qf: the clock counts seconds while its tab is open (%s)' % t_qf)
        ok((await txt('#clock-qf')) == fmt(t_qf), 'qf: the clock shows the time')
        await go('gameplan')
        await pg.wait_for_timeout(1300)
        ok((await state())['runs']['qf']['t'] == (await state())['runs']['qf']['t'] and (await state())['runs']['qf']['t'] - t_qf <= 1, 'qf: the clock pauses while another tab is open')
        t_pause = (await state())['runs']['qf']['t']
        await pg.wait_for_timeout(1200)
        ok((await state())['runs']['qf']['t'] == t_pause, 'qf: still paused')
        # put qf back at its first step so the walk can start cleanly (this also tests "Start this strategy again")
        await go('qf')
        dialogs.clear()
        await pg.click('#walk-qf .walk-reset')
        await pg.wait_for_timeout(60)
        ok(len(dialogs) == 1 and 'Questions First' in dialogs[0], 'qf: starting again asks first: ' + str(dialogs))
        s = await state()
        ok(s['runs']['qf'] == {'started': False, 'done': False, 't': 0, 'step': 0, 'max': 0, 'labels': {}, 'shown': {}, 'sort': {}, 'tries': {}, 'q': {}, 'rate': 0}, 'qf: starting again clears that strategy')
        ok(s['runs']['pf']['done'] and len(s['runs']['pf']['q']) == 9, 'qf: starting again leaves Passage First alone')

        # ------------------------------------------------------------ Questions First and Paragraph by Paragraph
        await walk('qf')
        ok(await ev("() => /Try Paragraph by Paragraph/.test(document.querySelector('#main-qf').textContent)"), 'qf: the finish step offers the strategy not done yet')
        await walk('pp')
        ok(await ev("() => /You have tried all three/.test(document.querySelector('#main-pp').textContent)"), 'pp: the finish step says all three are done')
        await pg.click('#main-pp .step-nav .btn-green')
        ok(await ev("() => document.getElementById('tab-compare').classList.contains('active')"), 'pp: "Open Compare" opens Compare')

        # ------------------------------------------------------------ Compare
        s = await state()
        rows = await ev("() => Array.from(document.querySelectorAll('#cmpBody tr')).map(tr => [tr.id, tr.querySelector('td b').textContent, tr.querySelector('td span').textContent, tr.querySelector('.cmp-time').textContent, tr.querySelector('.cmp-correct').textContent, tr.querySelector('.cmp-proof').textContent, (tr.querySelector('.rate-btn.on') || {}).textContent])")
        for k, row in zip(RUNS, rows):
            want = ['cmp-' + k, NAMES[k], 'Finished', fmt(s['runs'][k]['t']), '%d of 9' % expect[k]['correct'], '%d of 9' % expect[k]['proof'], str(RUNS.index(k) + 3)]
            ok(row == want, 'Compare row for %s: %s, expected %s' % (k, row, want))
        ok((await txt('#cmpNote')) == 'All three strategies are finished.', 'Compare: note')
        ok(len(set(expect[k]['correct'] for k in RUNS)) > 1 or len(set(expect[k]['proof'] for k in RUNS)) > 1, 'the three runs were answered differently, so the rows are told apart')
        await pg.click('#cmp-pf .rate-btn >> nth=0')
        ok((await state())['runs']['pf']['rate'] == 1 and (await txt('#cmp-pf .rate-btn.on')) == '1', 'Compare: a rating can be changed here')
        await pg.click('input[name="arNext"][value="qf"]')
        ok((await state())['next'] == 'qf', 'Compare: the order to try next is recorded')
        await pg.fill('#arTake', 'If a stem names a paragraph, then I will reread that paragraph first.')
        ok((await state())['take'].startswith('If a stem names'), 'Compare: the takeaway is recorded')
        ok(not await vis('#tab-compare .key-q'), 'Compare: the answer key starts closed')
        await pg.click('#tab-compare .example-toggle')
        ok(await vis('#tab-compare .key-q') and await count('#tab-compare .key-q') == 9, 'Compare: the answer key opens with nine entries')
        letters = await ev("() => Array.from(document.querySelectorAll('#tab-compare .key-letter')).map(e => e.textContent).join('')")
        ok(letters == ''.join(L[q['ans']] for q in Q), 'Compare: printed key letters ' + letters)
        ok(await count('#cmpShare #rkgCard') == 1, 'Compare: the "send to your tutor" card is on the page')
        hrefs = await ev("() => Array.from(document.querySelectorAll('#tab-compare .next-links a')).map(a => a.getAttribute('href'))")
        ok(len(hrefs) == 2 and hrefs[0].startswith('https://www.act.org/') and hrefs[1].endswith('/test-prep/sat/SAT-Words-in-Context-Strategy.html'), 'Compare: links ' + str(hrefs))

        # ------------------------------------------------------------ results for a tutor
        await pg.click('#cmpShare #rkgCard button')
        ok(await ev("() => document.getElementById('rkgOverlay').classList.contains('open')"), 'results: the panel opens from the card')
        stats = await ev("() => Array.from(document.querySelectorAll('#rkgStats .rkg-stat')).map(e => e.textContent)")
        ok(len(stats) == 3 and all(('%d/9' % expect[k]['correct']) in st and NAMES[k] in st for k, st in zip(RUNS, stats)), 'results: one score for each strategy: ' + str(stats))
        await pg.fill('#rkgName', 'Test Student')
        async with pg.expect_download() as dl:
            await pg.evaluate('() => rkgDownload()')
        d = await dl.value
        out = os.path.join(tmp, 'report.html')
        await d.save_as(out)
        rep = open(out, encoding='utf-8').read()
        ok(d.suggested_filename.startswith('ACT-Reading-One-Passage-Three-Strategies-results-Test-Student-'), 'results: file name ' + d.suggested_filename)
        ok('ACT Reading: One Passage, Three Strategies' in rep and 'Test Student' in rep, 'report: sheet title and name')
        for k in RUNS:
            ok(NAMES[k] in rep, 'report: section for ' + NAMES[k])
        ok('rated 1 of 5' in rep and 'rated 4 of 5' in rep and 'rated 5 of 5' in rep, 'report: ratings')
        misses = sum(9 - expect[k]['correct'] for k in RUNS)      # each answer is in a table row and in the embedded data; a miss is also in the review list
        ok(rep.count('(proof: ') == 54 + misses, 'report: proof status on all 27 answers (%d, expected %d)' % (rep.count('(proof: '), 54 + misses))
        ok(rep.count('<div class="rev">') == misses and misses >= 6, 'report: the review list holds the %d misses' % misses)
        for word in ('proof: found', 'proof: partly found', 'proof: close', 'proof: not found', 'proof: asked to see the model'):
            ok(word in rep, 'report: "%s" appears' % word)
        ok('If a stem names a paragraph' in rep and 'Will try next: Questions First' in rep, 'report: takeaway and next order')
        ok('does not work:' in rep, 'report: a missed question explains the pick')
        ok('\u2014' not in rep, 'report: no em dash')
        col = await ev("() => arCollect()")
        ok([x['correct'] for x in col['sections']] == [expect[k]['correct'] for k in RUNS] and all(x['finished'] and x['attempted'] == 9 and x['total'] == 9 for x in col['sections']), 'report data: scores')
        ok(all(len(x['items']) == 9 and all(it['answered'] and it['correct'][0] == L[Q[it['n'] - 1]['ans']] for it in x['items']) for x in col['sections']), 'report data: every item answered, keyed by letter')
        ok(all(it['ok'] == (expect[k]['picks'][it['n']] == Q[it['n'] - 1]['ans']) for k, x in zip(RUNS, col['sections']) for it in x['items']), 'report data: right and not right agree with the picks')
        await pg.evaluate('() => rkgClose()')
        ok(not await ev("() => document.getElementById('rkgOverlay').classList.contains('open')"), 'results: the panel closes')
        await go('gameplan')
        await pg.click('#rkgFab')
        ok(await ev("() => document.getElementById('rkgOverlay').classList.contains('open')"), 'results: the floating button opens the panel')
        await pg.evaluate('() => rkgClose()')

        # ------------------------------------------------------------ saving and restoring
        await pg.wait_for_timeout(600)
        before = await state()
        saved = await ev("k => JSON.parse(localStorage.getItem(k))", KEY)
        ok(saved is not None and saved['s']['runs']['pp']['done'] is True and saved['name'] == 'Test Student', 'saving: the work is in this browser')
        await pg.reload()
        await pg.wait_for_timeout(700)
        after = await state()
        ok(after == before, 'restoring: everything comes back after a reload')
        ok(await count('#rkgBanner') == 1 and 'Welcome back' in (await txt('#rkgBanner')), 'restoring: the welcome-back note shows')
        await go('compare')
        ok(await ev("() => document.querySelector('input[name=\"arNext\"][value=\"qf\"]').checked && document.getElementById('arTake').value.indexOf('If a stem names') === 0"), 'restoring: the choice and the takeaway are back')
        ok((await txt('#cmp-qf td span')) == 'Finished' and (await txt('#cmp-pf .rate-btn.on')) == '1', 'restoring: the Compare table is back')
        await go('pf')
        ok((await txt('#stepno-pf')) == 'Step 12 of 12' and (await txt('#clock-pf')) == fmt(before['runs']['pf']['t']), 'restoring: Passage First is at its finish step with its time')
        await pg.click('#dots-pf .walk-dot >> nth=2')
        ok(await count('#main-pf .why-row') == 4 and await count('#main-pf .ch:disabled') == 4, 'restoring: an answered question shows its reasons again')
        ok(await ev("() => Array.from(document.querySelectorAll('#pass-pf .sent.model')).map(e => e.dataset.s).join()") == ','.join(Q[0]['model']), 'restoring: the model proof is highlighted again')
        ok((await txt('#pass-pf .para[data-p="1"] .para-label')).startswith('my label 1'), 'restoring: the labels are back')
        await pg.click('#dots-pf .walk-dot >> nth=1')
        ok(await ev("() => document.getElementById('lab-pf-1').value === 'my label 1' && document.getElementById('lab-pf-1').readOnly"), 'restoring: the label boxes are filled and locked')
        ok(not errs, 'no script errors so far: ' + str(errs[:3]))

        # ------------------------------------------------------------ start one strategy again; work in the middle of a question is kept
        dialogs.clear()
        await pg.click('#walk-pf .walk-reset')
        await pg.wait_for_timeout(60)
        s = await state()
        ok(len(dialogs) == 1 and s['runs']['pf']['step'] == 0 and not s['runs']['pf']['done'] and s['runs']['qf']['done'] and s['runs']['pp']['done'], 'starting Passage First again clears only that strategy')
        ok(await ev("() => Array.from(document.querySelectorAll('#pass-pf .map-in')).every(i => i.value === '')"), 'starting again empties the label boxes')
        ok(await count('#pass-pf .sent.model') == 0 and await count('#pass-pf .sent.picked') == 0, 'starting again clears the highlights')
        await go('compare')
        ok((await txt('#cmp-pf td span')) == 'Not started' and (await txt('#cmp-pf .cmp-time')) == '\u2013' and (await txt('#cmpNote')).startswith('You have finished 2 of 3'), 'Compare after starting one again: ' + str(await txt('#cmpNote')))
        await go('pf')
        await pg.click('#main-pf .step-next')
        for pnum in range(1, 8):
            await pg.click('#pass-pf .para[data-p="%d"] .map-go' % pnum)
        await next_step('pf')
        # keyboard: Enter and Space mark and unmark a sentence
        ok(await ev("() => document.querySelector('#pass-pf .sent[data-s=\"1.4\"]').getAttribute('tabindex')") == '0', 'keyboard: sentences can take focus on a question step')
        await pg.focus('#pass-pf .sent[data-s="1.4"]')
        await pg.keyboard.press('Enter')
        ok((await state())['runs']['pf']['q']['1']['ev'] == ['1.4'], 'keyboard: Enter marks a sentence')
        await pg.focus('#pass-pf .sent[data-s="7.5"]')
        await pg.keyboard.press(' ')
        ok((await state())['runs']['pf']['q']['1']['ev'] == ['1.4', '7.5'], 'keyboard: Space marks a sentence')
        await pg.focus('#pass-pf .sent[data-s="7.5"]')
        await pg.keyboard.press('Enter')
        ok((await state())['runs']['pf']['q']['1']['ev'] == ['1.4'], 'keyboard: Enter on a marked sentence unmarks it')
        await pg.wait_for_timeout(600)
        await pg.reload()
        await pg.wait_for_timeout(700)
        s = await state()
        ok(s['runs']['pf']['step'] == 2 and s['runs']['pf']['q']['1'] == {'ev': ['1.4'], 'cmp': False, 'skip': False, 'pick': None}, 'restoring in the middle of a question keeps the marked sentence: ' + str(s['runs']['pf']['q'].get('1')))
        await go('pf')
        ok('picked' in await classes('pf', '1.4') and await ev("() => !document.querySelector('#main-pf .ev-go').disabled"), 'restoring in the middle of a question: the mark shows and Compare is ready')
        ok(await ev("() => document.querySelector('#pass-pf .sent[data-s=\"2.1\"]').getAttribute('tabindex')") == '0', 'restoring in the middle of a question: the passage can be tapped')
        await go('compare')
        ok((await txt('#cmp-pf td span')) == 'In progress: step 3 of 12', 'Compare shows a strategy in progress: ' + str(await txt('#cmp-pf td span')))

        # damaged or foreign saved data must not break the page
        await ev("k => { rkg.loading = true; localStorage.setItem(k, JSON.stringify({v: 1, t: Date.now(), name: '', s: {runs: {pf: {step: 99, max: 99, t: -5, rate: 9, q: {1: {pick: 7, ev: [1, 'x', '1.4', '2.2', '3.3', '4.4']}}, sort: {1: 'nowhere'}}, zz: {}}, next: 'bogus', take: 5}})); }", KEY)
        await pg.reload()
        await pg.wait_for_timeout(700)
        s = await state()
        r = s['runs']['pf']
        ok(r['step'] == 11 and r['max'] == 11 and r['t'] == 0 and r['rate'] == 5 and r['q']['1']['pick'] == 3 and len(r['q']['1']['ev']) <= 3 and s['next'] == '' and s['take'] == '' and sorted(s['runs']) == sorted(RUNS), 'damaged saved data is cleaned on the way in: ' + json.dumps(r)[:160])
        await go('pf')
        ok(await count('#top-pf .readout-value') == 3, 'damaged saved data: the page still draws')
        await ev("k => { rkg.loading = true; localStorage.setItem(k, '{not json'); }", KEY)
        await pg.reload()
        await pg.wait_for_timeout(600)
        ok((await state())['runs']['pf']['step'] == 0 and await count('.tab-button') == 5, 'unreadable saved data is ignored')

        # start fresh (the kit's button on the welcome-back note)
        await go('pf')
        await pg.click('#main-pf .step-next')
        await pg.wait_for_timeout(600)
        await pg.reload()
        await pg.wait_for_timeout(600)
        ok((await state())['runs']['pf']['started'] and await count('#rkgBanner') == 1, 'start fresh: there is saved work and a welcome-back note')
        dialogs.clear()
        await pg.click('#rkgBanner button >> nth=1')
        await pg.wait_for_timeout(900)
        s = await state()
        ok(len(dialogs) == 1 and not s['runs']['pf']['started'] and await ev("k => localStorage.getItem(k)", KEY) is None and await count('#rkgBanner') == 0, 'start fresh clears everything after asking')
        ok(not errs, 'no script errors: ' + str(errs[:3]))
        await ctx.close()

        # ------------------------------------------------------------ layout: desktop and two phone widths
        async def fits(pg2, where):
            bad = await pg2.evaluate("""() => {
                var w = window.innerWidth, out = [];
                if (document.documentElement.scrollWidth > w + 1) out.push('page is ' + document.documentElement.scrollWidth + ' wide');
                var pane = document.querySelector('.tab-content.active');
                Array.from(pane.querySelectorAll('*')).forEach(function(e) {
                    var r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
                    for (var a = e.parentElement; a && a !== document.body; a = a.parentElement) { var ox = getComputedStyle(a).overflowX; if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') return; }
                    if (r.right > w + 1 || r.left < -1) out.push(e.tagName + '.' + (e.className || '').toString().slice(0, 30) + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
                });
                return out.slice(0, 4);
            }""")
            ok(not bad, 'fits the screen at %s: %s' % (where, bad))

        for width, height in ((1280, 900), (390, 780), (360, 740)):
            ctx2 = await b.new_context(viewport={'width': width, 'height': height})
            pg2 = await ctx2.new_page()
            pg2.set_default_timeout(8000)
            errs2 = []
            pg2.on('pageerror', lambda e: errs2.append(str(e)))
            pg2.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
            await pg2.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
            await pg2.goto(FILE)
            await pg2.wait_for_timeout(600)
            W = '%d px' % width
            g2 = lambda t: pg2.evaluate("t => switchTab(t, document.getElementById('btn-' + t))", t)
            await fits(pg2, W + ', Game Plan')
            await g2('compare')
            await pg2.click('#tab-compare .example-toggle')
            await fits(pg2, W + ', Compare with the key open')
            await g2('pf')
            await fits(pg2, W + ', strategy introduction')
            await pg2.click('#main-pf .step-next')
            await fits(pg2, W + ', labelling')
            for pnum in range(1, 8):
                await pg2.fill('#lab-pf-%d' % pnum, 'a label that is quite long, about eighty characters, to test the wrapping here')
                await pg2.click('#pass-pf .para[data-p="%d"] .map-go' % pnum)
            await fits(pg2, W + ', labels compared')
            await pg2.click('#main-pf .step-next')
            await fits(pg2, W + ', a question before the proof')
            side = await pg2.evaluate("() => { var p = document.getElementById('pass-pf').getBoundingClientRect(), m = document.getElementById('main-pf').getBoundingClientRect(); return [p.right <= m.left + 2, p.bottom <= m.top + 2, getComputedStyle(document.getElementById('pass-pf')).position, document.getElementById('pass-pf').scrollHeight > document.getElementById('pass-pf').clientHeight + 2, Math.round(p.height), window.innerHeight]; }")
            if width >= 1000:
                ok(side[0] and side[2] == 'sticky', W + ': the passage sits beside the question and stays in view: ' + str(side))
            else:
                ok(side[1] and side[2] == 'sticky' and side[3] and side[4] <= 0.5 * side[5], W + ': on a question the passage is a scrolling box above it, at most half the screen: ' + str(side))
            await pg2.click('#pass-pf .sent[data-s="1.2"]')
            await pg2.click('#main-pf .ev-go')
            await pg2.wait_for_timeout(60)
            seen = await pg2.evaluate("() => { var p = document.getElementById('pass-pf'), s = p.querySelector('.sent.model'); var a = p.getBoundingClientRect(), b = s.getBoundingClientRect(); return p.scrollHeight <= p.clientHeight + 2 || (b.top >= a.top - 2 && b.top <= a.bottom); }")
            ok(seen, W + ': the model proof is scrolled into view')
            await fits(pg2, W + ', proof compared')
            await pg2.click('#main-pf .ch >> nth=1')
            await fits(pg2, W + ', a question answered')
            await pg2.evaluate("() => { for (var n = 2; n <= 9; n++) { arMove('pf', AR.runs.pf.step + 1); arCompare('pf', true); arPick('pf', AR_DATA.questions[n - 1].ans); } arMove('pf', AR.runs.pf.step + 1); }")
            await fits(pg2, W + ', finish step')
            await g2('qf')
            await pg2.click('#main-qf .step-next')
            await pg2.click('#sort-qf-1 .sort-opt >> nth=0')
            await fits(pg2, W + ', sorting the stems')
            await g2('pp')
            await pg2.click('#main-pp .step-next')
            await fits(pg2, W + ', the stem list')
            await pg2.click('#main-pp .step-next')
            await fits(pg2, W + ', reading one paragraph')
            await g2('compare')
            await fits(pg2, W + ', Compare with runs in it')
            await g2('gameplan')
            await pg2.click('#rkgFab')
            ov = await pg2.evaluate("() => { var m = document.querySelector('#rkgOverlay > *').getBoundingClientRect(); return m.left >= -1 && m.right <= window.innerWidth + 1; }")
            ok(ov, W + ': the results panel fits')
            ok(not errs2, W + ': no script errors: ' + str(errs2[:3]))
            await ctx2.close()
        await b.close()
    print('%d browser checks, %d failed' % (n[0], len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
