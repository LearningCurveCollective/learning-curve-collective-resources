#!/usr/bin/env python3
"""Browser test for SAT Reading 2: Three Strategies, Mixed Review.

    python3 tests/browser_test.py built.html [chrome path]

Works every question on each strategy tab (a clean pass on Text First, deliberate
slips on Question First and Check Each Choice), then checks Compare, the results
report and its download, restore after reload, the two-press clears, the Answers
tab, tab navigation, keyboard marking, the timer, and phone fit at 360 and 390 px.
Outside requests (fonts) are blocked, so the only console errors allowed are
blocked-resource messages.
"""
import json
import os
import re
import sys
from playwright.sync_api import sync_playwright

HTML = os.path.abspath(sys.argv[1])
CHROME = sys.argv[2] if len(sys.argv) > 2 else '/usr/bin/google-chrome'
URL = 'file://' + HTML
LET = 'ABCD'
KEY = '1B 2C 3A 4D 5A 6C 7C 8B 9D 10A 11D 12B'

passed, failed = 0, []

# Optional: a folder with @fontsource/inter and @fontsource/space-grotesk installed (npm), so the
# layout checks run with the sheet's real fonts instead of the browser's fallback fonts.
FONT_DIR = os.environ.get('LCC_FONT_DIR', '')
FONT_FILES = {}
if FONT_DIR:
    for fam, pkg, weights in (('Inter', 'inter', (400, 500, 600, 700)), ('Space Grotesk', 'space-grotesk', (500, 700))):
        for wt in weights:
            FONT_FILES['%s-%d.woff2' % (pkg, wt)] = (fam, wt, os.path.join(FONT_DIR, 'node_modules', '@fontsource', pkg, 'files', '%s-latin-%d-normal.woff2' % (pkg, wt)))
FONT_CSS = ''.join("@font-face{font-family:'%s';font-style:normal;font-weight:%d;src:url(https://fonts.local/%s) format('woff2');}" % (fam, wt, name)
                   for name, (fam, wt, _) in FONT_FILES.items())
fonts_served = [0]


def route_net(ctx):
    def handle(route):
        url = route.request.url
        if FONT_DIR and url.startswith('https://fonts.googleapis.com/'):
            return route.fulfill(status=200, content_type='text/css', body=FONT_CSS)
        if FONT_DIR and url.startswith('https://fonts.local/'):
            name = url.rsplit('/', 1)[1]
            if name in FONT_FILES and os.path.isfile(FONT_FILES[name][2]):
                fonts_served[0] += 1
                with open(FONT_FILES[name][2], 'rb') as f:
                    return route.fulfill(status=200, content_type='font/woff2', body=f.read(), headers={'Access-Control-Allow-Origin': '*'})
        return route.abort()
    ctx.route(re.compile(r'^https?://'), handle)


def ok(cond, name, detail=''):
    global passed
    if cond:
        passed += 1
    else:
        failed.append('%s %s' % (name, detail))
        print('  FAIL', name, detail)
    return bool(cond)


FIT_JS = r"""
() => {
  const W = window.innerWidth, out = [];
  if (document.documentElement.scrollWidth > W + 1) out.push('page scrolls sideways: ' + document.documentElement.scrollWidth + ' > ' + W);
  const pane = document.querySelector('.tab-content.active');
  const els = [document.querySelector('.header'), document.querySelector('.tab-buttons'), pane, document.querySelector('.footer')];
  els.forEach(root => { if (!root) return; root.querySelectorAll('*').forEach(el => {
    if (el.closest('.tbl-wrap') && !el.classList.contains('tbl-wrap')) return;      // tables scroll inside their own box
    const r = el.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
    if (r.right > W + 1 || r.left < -1) out.push('outside the screen: ' + el.tagName + '.' + el.className + ' right=' + Math.round(r.right));
    if (el.matches('button, .chip, .q-tag, .q-dom, .step-label, .ltr') && el.scrollWidth > el.clientWidth + 2) out.push('text wider than its box: ' + el.tagName + '.' + el.className + ' "' + el.textContent.slice(0, 30) + '"');
    const p = el.parentElement;
    if (p && !el.closest('.tbl-wrap') && getComputedStyle(el).position !== 'absolute') {
      const pr = p.getBoundingClientRect();
      if (pr.width > 0 && (r.right > pr.right + 2) && getComputedStyle(p).overflowX === 'visible' && getComputedStyle(el).display !== 'inline') out.push('outside its box: ' + el.tagName + '.' + el.className + ' in ' + p.tagName + '.' + p.className);
    }
  }); });
  return out.slice(0, 6);
}
"""


class Sheet:
    def __init__(self, page, check_fit=False, label=''):
        self.p = page
        self.check_fit = check_fit
        self.label = label
        self.fit_checks = 0
        self.D = None

    def load(self):
        self.p.goto(URL)
        self.p.wait_for_selector('#run-A .dots', state='attached')
        if FONT_DIR:
            self.p.evaluate('() => document.fonts.ready')
            got = self.p.evaluate("() => document.fonts.check('600 16px Inter') && document.fonts.check('700 16px \"Space Grotesk\"')")
            ok(got, 'fonts: Inter and Space Grotesk loaded for the layout checks')
        self.D = self.p.evaluate('() => window.SHEET_DATA')
        self.Q = self.D['questions']

    def tab(self, name):
        self.p.click('.tab-button[data-tab="%s"]' % name)
        self.p.wait_for_selector('#tab-%s.active' % name)

    def fit(self, where):
        if not self.check_fit:
            return
        self.fit_checks += 1
        bad = self.p.evaluate(FIT_JS)
        ok(not bad, 'fit %s %s' % (self.label, where), '; '.join(bad))

    def count(self, sel):
        return self.p.locator(sel).count()

    def text(self, sel):
        return self.p.locator(sel).first.inner_text()

    def step(self, r):
        return self.p.get_attribute('#run-%s .q-cols' % r, 'data-step')

    def cur(self, r):
        return int(self.p.get_attribute('#run-%s .q-cols' % r, 'data-q'))

    def tap(self, r, idxs):
        for i in idxs:
            self.p.click('#run-%s [data-chunk="%d"]' % (r, i))

    def zone(self, q):
        return q['text'] if q['tap'] == 'text' else q['prompt']

    def outside(self, q):
        z = self.zone(q)
        return [i for i, t in enumerate(z) if t != '@BLANK' and i not in q['proof'] and i not in q['ok']]

    def plain(self, s):
        return re.sub(r'<[^>]+>', '', s)

    # ---- mark the proof; kind is 'match', 'wide', 'part' or 'miss'
    def mark(self, r, q, kind, tag):
        box = '#run-%s' % r
        ok(self.count(box + ' [data-act="check"][disabled]') == 1, tag + ' check button off until something is marked')
        if kind == 'match':
            taps = q['proof']
        elif kind == 'wide':
            taps = q['need'] + self.outside(q)[:1]
        elif kind == 'part':
            taps = q['need'][:1] if len(q['need']) > 1 else self.outside(q)[:1]
        else:
            taps = self.outside(q)[:1]
        expect = 'match' if kind == 'match' else ('wide' if kind == 'wide' else ('part' if (kind == 'part' and len(q['need']) > 1) else 'miss'))
        self.tap(r, taps)
        ok(self.count(box + ' .chunk.tapped') == len(taps), tag + ' marked parts show as tapped')
        # tap one again to clear it, then tap it back
        self.tap(r, taps[:1]); ok(self.count(box + ' .chunk.tapped') == len(taps) - 1, tag + ' second tap clears a mark')
        self.tap(r, taps[:1])
        self.fit('%s Q%d marking' % (r, q['n']))
        self.p.click(box + ' [data-act="check"]')
        fb = self.text(box + ' [data-part="prooffb"]')
        want = {'match': 'Correct. You marked the proof.', 'wide': 'you marked more than you need', 'part': 'You marked part of the proof', 'miss': 'Compare it with what you marked'}[expect]
        ok(want in fb, tag + ' proof feedback (%s)' % expect, fb)
        ok(('Not quite.' in fb) == (expect != 'match'), tag + ' proof feedback word')
        ok(self.count(box + ' .chunk.proof') == len(q['proof']), tag + ' model proof shown in gold')
        ok(self.count(box + ' .chunk.mine') == len(taps), tag + ' own marks still shown')
        ok(self.count(box + ' [data-chunk]') == 0, tag + ' marking is locked after the check')
        ok(self.count(box + ' .legend') == 1, tag + ' legend shown')
        return expect

    def pick(self, r, q, slip, tag):
        box = '#run-%s' % r
        ans = q['answer']
        ok(self.count(box + ' .opt:not([disabled])') == 4, tag + ' four choices open')
        if slip:
            w = (ans + 1) % 4
            self.p.click(box + ' [data-opt="%d"]' % w)
            ok(self.count(box + ' .opt.wrong') == 1 and 'Not quite.' in self.text(box + ' .why.bad'), tag + ' first pick marked Not quite')
            ok(self.plain(q['why'][w])[:40] in self.text(box + ' .why.bad'), tag + ' reason shown for the choice picked')
            ok(self.count(box + ' [data-act="next"]') + self.count(box + ' [data-act="compare"]') == 0, tag + ' no Next until the answer is found')
        self.p.click(box + ' [data-opt="%d"]' % ans)
        ok(self.count(box + ' .opt.right') == 1 and self.text(box + ' .opt.right .ltr') == LET[ans], tag + ' keyed choice marked correct')
        ok('Correct.' in self.text(box + ' .why.good'), tag + ' Correct shown')
        ok(self.count(box + ' .why') == 4, tag + ' a reason under each choice')
        ok(self.count(box + ' .opt:not([disabled])') == 0, tag + ' choices locked when finished')
        self.after(r, q, tag)

    def after(self, r, q, tag):
        box = '#run-%s' % r
        short = {'A': 'Text first', 'B': 'Question first', 'C': 'Check each choice'}[r]
        fit = self.text(box + ' [data-part="fit"]')
        ok(('How %s fit this question.' % short) in fit and self.D['routeNotes'][q['kind']][r][:40] in fit, tag + ' route note')
        ok(self.plain(q['method'])[:30] in self.text(box + ' .method'), tag + ' method line')
        links = self.p.locator(box + ' .method a.inlink')
        if q['sheet']:
            ok(links.count() == 1 and links.first.get_attribute('href') == self.D['sheets'][q['sheet']][1], tag + ' link to the teaching sheet')
        else:
            ok(links.count() == 0, tag + ' no teaching-sheet link')
        zone = self.zone(q)
        has_blank = any(t == '@BLANK' or '______' in t for t in q['text'])
        if has_blank and not (r == 'B' and q['kind'] == 'notes'):
            ok(self.count(box + ' .textcard .filled') == 1 and self.text(box + ' .textcard .filled') == self.plain(q['options'][q['answer']]), tag + ' blank filled with the answer')
            ok(self.count(box + ' .textcard .blank') == 0, tag + ' no empty blank left')
        ok(self.count(box + ' .dot.cur.done') == 1, tag + ' dot marked finished')
        self.fit('%s Q%d finished' % (r, q['n']))

    def go_next(self, r, q, tag):
        box = '#run-%s' % r
        if q['n'] < 12:
            self.p.click(box + ' [data-act="next"]')
            ok(self.cur(r) == q['n'] + 1 and self.step(r) == '0', tag + ' Next opens the next question')
        else:
            ok(self.count(box + ' [data-act="compare"]') == 1 and self.count(box + ' [data-act="next"]') == 0, tag + ' last question offers Compare')

    # ---- the three strategies
    def run_a(self, slips=()):
        r, box = 'A', '#run-A'
        self.tab('a')
        for q in self.Q:
            n, tag = q['n'], 'A Q%d' % q['n']
            slip = n in slips
            ok(self.cur(r) == n and self.step(r) == '0', tag + ' opens at step 1')
            ok(self.count(box + ' .qbox') == 0 and self.count(box + ' .opt') == 0, tag + ' question hidden while reading')
            ok(self.count(box + ' .textcard .cover') == 0 and self.count(box + ' [data-chunk]') == 0, tag + ' text shown, not yet tappable')
            ok(self.text(box + ' .q-dom') == 'SAT-style question', tag + ' type label hidden at first')
            if q['kind'] == 'notes':
                ok(self.count(box + ' ul.pnotes li') == 5 and 'student has taken the following notes' in self.text(box + ' .intro'), tag + ' notes shown as bullets')
            self.fit('A Q%d step 1' % n)
            if n == 1:
                self.p.fill(box + ' input[data-field="sum"]', 'slow bacterium <b>x</b> & "small" effect')
            self.p.click(box + ' [data-act="showq"]')
            ok(self.step(r) == '1' and self.plain(q['prompt'][-1])[:40] in self.text(box + ' .qbox'), tag + ' question shown')
            ok(self.plain(q['gist'])[:30] in self.text(box + ' [data-part="gist"]'), tag + ' model summary shown')
            ok(self.text(box + ' .q-tag').lower() == q['label'].lower() and self.text(box + ' .q-dom') == q['domain'], tag + ' type label shown')
            if n == 1:
                g = self.p.inner_html(box + ' [data-part="gist"]')
                ok('&lt;b&gt;x&lt;/b&gt;' in g and '<b>x</b>' not in g, tag + ' typed summary is escaped')
            ok(self.count(box + ' .opt.preview[disabled]') == (4 if q['choicesWithStem'] else 0), tag + ' choices previewed only on punctuation questions')
            self.mark(r, q, 'miss' if slip else 'match', tag)
            self.pick(r, q, slip, tag)
            self.go_next(r, q, tag)

    def run_b(self, slips=()):
        r, box = 'B', '#run-B'
        self.tab('b')
        kinds = ['wide', 'part', 'miss']
        for q in self.Q:
            n, tag = q['n'], 'B Q%d' % q['n']
            slip = n in slips
            notes = q['kind'] == 'notes'
            ok(self.cur(r) == n and self.step(r) == '0', tag + ' opens at step 1')
            ok(self.count(box + ' .textcard .cover') == 1 and self.count(box + ' .ptext') + self.count(box + ' .pnotes') == 0, tag + ' text covered')
            ok(self.count(box + ' .cover [data-act="notes"]') == (1 if notes else 0), tag + ' Show the notes only on the notes question')
            ok(self.plain(q['prompt'][-1])[:40] in self.text(box + ' .qbox'), tag + ' question shown first')
            ok(self.count(box + ' .chip') == 6 and self.count(box + ' b.key') == 0, tag + ' six types offered')
            ok(self.count(box + ' .opt.preview[disabled]') == (4 if q['choicesWithStem'] else 0), tag + ' choices previewed only on punctuation questions')
            ok(self.text(box + ' .q-dom') == 'SAT-style question', tag + ' type label hidden until named')
            self.fit('B Q%d step 1' % n)
            if slip:
                wrong = [t[0] for t in self.D['qtypes'] if t[0] != q['qtype']][n % 5]
                self.p.click(box + ' [data-type="%s"]' % wrong)
                ok('Not quite.' in self.text(box + ' [data-part="typefb"]') and self.count(box + ' .chip.wrong[disabled]') == 1, tag + ' other type marked Not quite')
                ok(self.count(box + ' [data-act="showtext"]') == 0, tag + ' text stays covered until the type is named')
            self.p.click(box + ' [data-type="%s"]' % q['qtype'])
            ok('Correct.' in self.text(box + ' [data-part="typefb"]') and self.count(box + ' .chip.right') == 1, tag + ' type named')
            ok(self.count(box + ' b.key') == 1 and self.text(box + ' b.key') == self.plain(q['stemKey']), tag + ' key words of the question marked')
            ok(self.count(box + ' .chip:not([disabled])') == 0, tag + ' type chips locked')
            ok('Your job:' in self.text(box + ' [data-part="typestep"]'), tag + ' job shown')
            ok(self.text(box + ' [data-act="showtext"]') == ('Mark the goal' if notes else 'Show the text'), tag + ' button label')
            self.fit('B Q%d type named' % n)
            self.p.click(box + ' [data-act="showtext"]')
            ok(self.step(r) == '1', tag + ' step 2 opens')
            if notes:
                ok(self.count(box + ' .textcard .cover') == 1, tag + ' notes stay covered')
                ok(self.count(box + ' .qbox [data-chunk]') == len(q['prompt']), tag + ' question parts can be marked')
            else:
                ok(self.count(box + ' .textcard .cover') == 0 and self.count(box + ' .textcard [data-chunk]') == len([t for t in q['text'] if t != '@BLANK']), tag + ' text uncovered and tappable')
            got = self.mark(r, q, kinds[n % 3] if slip else 'match', tag)
            self.pick(r, q, slip, tag)
            if notes:
                self.p.click(box + ' [data-act="notes"]')
                ok(self.count(box + ' ul.pnotes li') == 5 and self.count(box + ' .cover') == 0, tag + ' Show the notes uncovers them')
                self.fit('B Q12 notes open')
            self.go_next(r, q, tag)

    def run_c(self, slips=()):
        r, box = 'C', '#run-C'
        self.tab('c')
        for q in self.Q:
            n, tag = q['n'], 'C Q%d' % q['n']
            slip = n in slips
            ans = q['answer']
            ok(self.cur(r) == n and self.step(r) == '0', tag + ' opens at step 1')
            ok(self.count(box + ' .textcard .cover') == 0 and self.count(box + ' .qbox') == 1 and self.count(box + ' .opt:not([disabled])') == 4, tag + ' text, question and choices shown')
            cross = self.D['cross'].get(q['kind'], self.D['cross']['default'])
            ok(cross[0][:40] in self.text(box + ' [data-part="crossstep"]'), tag + ' cross-out prompt for this kind')
            ok(self.count(box + ' [data-chunk]') == 0, tag + ' proof not markable yet')
            self.fit('C Q%d step 1' % n)
            wrongs = [i for i in range(4) if i != ans]
            if slip:
                self.p.click(box + ' [data-opt="%d"]' % wrongs[0])
                self.p.click(box + ' [data-opt="%d"]' % ans)
                fb = self.text(box + ' [data-part="crossfb"]')
                ok('Not quite.' in fb and cross[1].replace('{L}', LET[ans])[:40] in fb and '{L}' not in fb, tag + ' answer cannot be crossed out', fb)
                ok(self.count(box + ' .opt.crossed') == 1 and self.count(box + ' .opt.right') == 0, tag + ' answer stays open')
                self.fit('C Q%d stays message' % n)
                rest = wrongs[1:]
            else:
                rest = wrongs
            for k, i in enumerate(rest):
                self.p.click(box + ' [data-opt="%d"]' % i)
            ok(self.count(box + ' [data-part="crossfb"]') == 0, tag + ' stays message cleared')
            ok(self.count(box + ' .opt.crossed[disabled]') == 3 and self.count(box + ' .why.bad') == 3, tag + ' three crossed out with reasons')
            ok(self.count(box + ' .opt.right') == 1 and self.text(box + ' .opt.right .ltr') == LET[ans] and 'One choice is left.' in self.text(box + ' .why.good'), tag + ' keyed choice is the one left')
            marks = self.p.locator(box + ' mark.knock').all_inner_texts()
            ok(marks == [k for i, k in enumerate(q['knock']) if k and i != ans], tag + ' flaw words marked', str(marks))
            ok(self.step(r) == '1', tag + ' step 2 opens')
            self.mark(r, q, 'match', tag)
            self.after(r, q, tag)
            self.go_next(r, q, tag)

    def stats(self, r):
        return self.p.evaluate("""(r) => { const S = JSON.parse(localStorage.getItem(window.SHEET_DATA.storageKey)); const run = S.runs[r];
            return {cur: run.cur, done: Object.values(run.q).filter(x => x.done).length, n: Object.keys(run.q).length}; }""", r)


def full_flow(browser):
    ctx = browser.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
    route_net(ctx)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
    page.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    s = Sheet(page, check_fit=True, label='1280')
    s.load()

    # ---- Game Plan
    ok(page.locator('.tab-row').count() == 3 and page.locator('.tab-button').count() == 6, 'plan: three rows, six tabs')
    ok([t.strip() for t in page.locator('.tab-row-label').all_inner_texts()] == ['START HERE', 'STRATEGIES', 'REVIEW'] or
       [t.strip().lower() for t in page.locator('.tab-row-label').all_inner_texts()] == ['start here', 'strategies', 'review'], 'plan: row labels')
    ok(page.locator('#tab-plan.active').count() == 1 and page.locator('#tab-plan .section-header').count() == 5, 'plan: five sections')
    ok(page.locator('#demo [data-demo-act="check"][disabled]').count() == 1, 'demo: check off at first')
    page.click('#demo [data-demo="0"]'); page.click('#demo [data-demo-act="check"]')
    ok('Not quite.' in page.inner_text('#demo .fb') and page.locator('#demo .chunk.proof').count() == 1, 'demo: other sentence gives Not quite and shows the proof')
    page.click('#demo [data-demo-act="again"]')
    page.click('#demo [data-demo="2"]'); page.click('#demo [data-demo-act="check"]')
    ok('Correct.' in page.inner_text('#demo .fb'), 'demo: proof sentence gives Correct')
    page.click('#demo [data-demo-act="again"]')
    s.fit('plan')
    for i, t in enumerate(['a', 'b', 'c']):
        page.locator('#tab-plan .strat-tile button').nth(i).click()
        ok(page.locator('#tab-%s.active' % t).count() == 1 and page.locator('.tab-button.active').get_attribute('data-tab') == t, 'plan: tile %d opens its tab' % (i + 1))
        s.tab('plan')
    links = page.locator('#tab-plan a.inlink').evaluate_all('els => els.map(e => e.getAttribute("href"))')
    ok(len(links) == 7 and set(links) == {v[1] for v in s.D['sheets'].values()}, 'plan: links to the seven teaching sheets', str(links))

    # ---- the three runs
    slips_b = {1, 3, 5, 7, 9, 11}
    slips_c = {2, 4, 6, 8, 10, 12}
    s.run_a()
    ok('You finished all 12 with Text First' in page.inner_text('#run-A [data-part="runsum"]') and
       'Correct on the first try: 12 of 12. Proof found: 12 of 12.' in page.inner_text('#run-A [data-part="runsum"]'), 'A: finish summary')
    ok(page.locator('#run-A .dot.done').count() == 12 and page.locator('#run-A .dot.slip').count() == 0, 'A: twelve clean dots')
    page.click('#run-A [data-act="compare"]')
    ok(page.locator('#tab-compare.active').count() == 1 and page.locator('.tab-button.active').get_attribute('data-tab') == 'compare', 'A: Open Compare goes to Compare')
    s.run_b(slips_b)
    ok('Correct on the first try: 6 of 12. Proof found: 6 of 12.' in page.inner_text('#run-B [data-part="runsum"]'), 'B: finish summary', page.inner_text('#run-B [data-part="runsum"]'))
    ok(page.locator('#run-B .dot.slip').count() == 6, 'B: six dots show a slip')
    s.run_c(slips_c)
    ok('Correct on the first try: 6 of 12. Proof found: 12 of 12.' in page.inner_text('#run-C [data-part="runsum"]'), 'C: finish summary', page.inner_text('#run-C [data-part="runsum"]'))

    # ---- dots: reopen a finished question
    s.tab('a'); page.click('#run-A [data-go="6"]')
    ok(s.cur('A') == 7 and page.locator('#run-A .opt.right').count() == 1 and page.locator('#run-A .filled').count() == 1, 'dots: a finished question reopens with its answer shown')
    ok(page.inner_text('#run-A .filled') == 'underwater. In', 'dots: Q7 blank reads underwater. In')

    # ---- Compare
    s.tab('compare')
    rows = page.locator('#cmp-runs tbody tr').evaluate_all('rs => rs.map(r => Array.from(r.cells).map(c => c.innerText.trim()))')
    ok([r[:4] for r in rows] == [['Text First', '12 of 12', '12 of 12', '12 of 12'], ['Question First', '12 of 12', '6 of 12', '6 of 12'], ['Check Each Choice', '12 of 12', '6 of 12', '12 of 12']], 'compare: run totals', str(rows))
    byq = page.locator('#cmp-q tbody tr').evaluate_all('rs => rs.map(r => Array.from(r.cells).map(c => c.innerText.trim()))')
    ok(len(byq) == 12, 'compare: twelve question rows')
    good = True
    for q, row in zip(s.Q, byq):
        n = q['n']
        good &= row[0] == '%d. %s' % (n, q['label'])
        good &= row[1].startswith('\u2713') and row[2].startswith('\u2717' if n in slips_b else '\u2713') and row[3].startswith('\u2717' if n in slips_c else '\u2713')
    ok(good, 'compare: first-try marks match what was done', str(byq))
    ok(page.locator('#tab-compare .section-header').count() == 6, 'compare: six sections')
    page.click('[data-feel-run="A"] [data-feel="comfortable"]'); page.click('[data-feel-run="B"] [data-feel="hard"]')
    ok(page.get_attribute('[data-feel-run="A"] [data-feel="comfortable"]', 'aria-pressed') == 'true' and page.locator('#cmp-feel .chip.right').count() == 2, 'compare: ratings stick')
    page.click('[data-feel-run="B"] [data-feel="hard"]'); ok(page.locator('#cmp-feel .chip.right').count() == 1, 'compare: a rating can be cleared')
    page.click('[data-feel-run="B"] [data-feel="hard"]')
    page.fill('#f-take', 'If it is punctuation, then I read the question first.')
    page.fill('#f-name', 'Test Student')
    s.fit('compare')
    rep = page.evaluate('() => window.__sheetReport()')
    need = ['SAT Reading 2: Three Strategies, Mixed Review', 'Student: Test Student', 'If it is punctuation, then I read the question first.',
            'Text First: 12 of 12 finished; correct on the first try 12; proof found 12;', 'felt: Comfortable',
            'Question First: 12 of 12 finished; correct on the first try 6; proof found 6;', 'felt: Hard to use; type named on the first try 6',
            'Check Each Choice: 12 of 12 finished; correct on the first try 6; proof found 12;', 'felt: not rated',
            '1. Words in Context (answer B)', '12. Student Notes (answer B)', 'Text First: chose B; proof found',
            'summary: "slow bacterium <b>x</b> & "small" effect"', 'Question First: chose C, then B; proof', 'type named after 2 tries',
            'Check Each Choice: crossed out A, C, D; tried to cross out the answer 0 time(s); proof found',
            'crossed out A, B, D; tried to cross out the answer 1 time(s)', 'learningcurvecollective.com']
    for line in need:
        ok(line in rep, 'report: has "%s"' % line[:50])
    key_in_report = ' '.join('%s%s' % (m[0], m[1]) for m in re.findall(r'^\s+(\d+)\. .*\(answer ([A-D])\)$', rep, flags=re.M))
    ok(key_in_report == KEY, 'report: answer letters', key_in_report)
    ok(chr(8212) not in rep and 'undefined' not in rep and 'NaN' not in rep, 'report: clean text')
    with page.expect_download() as dl:
        page.click('#dl-report')
    d = dl.value
    ok(d.suggested_filename == 'SAT-Reading-2-results.txt', 'download: file name', d.suggested_filename)
    with open(d.path(), encoding='utf-8') as f:
        ok(f.read() == rep, 'download: file holds the report')

    # ---- reload: everything restored
    before = page.evaluate('() => localStorage.getItem(window.SHEET_DATA.storageKey)')
    page.reload(); page.wait_for_selector('#run-A .dots', state='attached')
    after = page.evaluate('() => localStorage.getItem(window.SHEET_DATA.storageKey)')
    ok(json.loads(before)['runs'] == json.loads(after)['runs'], 'reload: saved work unchanged')
    for r, t in (('A', 'a'), ('B', 'b'), ('C', 'c')):
        s.tab(t)
        ok(page.locator('#run-%s [data-part="restored"]' % r).count() == 1 and page.locator('#run-%s .dot.done' % r).count() == 12, 'reload: tab %s restored with a note' % r)
    s.fit('restored note')
    page.click('#run-C [data-act="keep"]'); ok(page.locator('#run-C [data-part="restored"]').count() == 0, 'reload: Keep going hides the note')
    s.tab('compare')
    ok(page.input_value('#f-name') == 'Test Student' and page.input_value('#f-take').startswith('If it is punctuation'), 'reload: name and takeaway restored')
    ok(page.locator('#cmp-feel .chip.right').count() == 2, 'reload: ratings restored')
    rows2 = page.locator('#cmp-runs tbody tr').evaluate_all('rs => rs.map(r => Array.from(r.cells).map(c => c.innerText.trim()))')
    ok(rows2 == rows, 'reload: Compare totals unchanged')

    # ---- Answers and Evidence
    s.tab('answers')
    ok(page.locator('#answers-live .ans-card').count() == 0 and page.locator('#show-answers').count() == 1, 'answers: hidden at first')
    s.fit('answers gate')
    page.click('#show-answers')
    ok(page.locator('.ans-card').count() == 12, 'answers: twelve cards')
    letters = page.locator('.ans-card .ans-opt.key .ltr').all_inner_texts()
    ok(' '.join('%d%s' % (i + 1, L.strip('. ')) for i, L in enumerate(letters)) == KEY, 'answers: keyed letters', str(letters))
    for q in s.Q:
        card = '.ans-card[data-ans="%d"]' % q['n']
        ok(page.locator(card + ' .chunk.proof').count() == len(q['proof']), 'answers Q%d: proof in gold' % q['n'])
        ok(page.locator(card + ' .ans-opt').count() == 4 and page.locator(card + ' .why-in').count() == 4, 'answers Q%d: reason for each choice' % q['n'])
        ok(page.locator(card + ' .blank').count() == 0, 'answers Q%d: blank filled' % q['n'])
        ok(page.locator(card + ' [data-chunk]').count() == 0, 'answers Q%d: nothing tappable' % q['n'])
    s.fit('answers open')

    # ---- Next / Back
    s.tab('plan')
    order = ['plan', 'a', 'b', 'c', 'compare', 'answers']
    for i in range(5):
        ok(page.locator('#tab-%s .tab-nav' % order[i]).count() == 1, 'nav: bar on %s' % order[i])
        page.click('#tab-%s .tab-nav-next' % order[i])
        ok(page.locator('#tab-%s.active' % order[i + 1]).count() == 1 and page.evaluate('() => window.scrollY') == 0, 'nav: Next from %s' % order[i])
    ok('Back to Game Plan' in page.inner_text('#tab-answers .tab-nav-next'), 'nav: last tab says Done, back to Game Plan')
    page.click('#tab-answers .tab-nav-prev'); ok(page.locator('#tab-compare.active').count() == 1, 'nav: Back from answers')
    s.tab('answers'); page.click('#tab-answers .tab-nav-next'); ok(page.locator('#tab-plan.active').count() == 1, 'nav: Done returns to Game Plan')

    # ---- start one tab over (two presses), then clear everything (two presses)
    s.tab('b')
    page.click('#run-B [data-act="restart"]')
    ok('Press again to clear this tab' in page.inner_text('#run-B [data-act="restart"]') and page.locator('#run-B .dot.done').count() == 12, 'restart: first press only arms')
    page.click('#run-B [data-go="2"]')
    ok('Start this tab over' in page.inner_text('#run-B [data-act="restart"]'), 'restart: another action disarms')
    page.click('#run-B [data-act="restart"]'); page.click('#run-B [data-act="restart"]')
    ok(page.locator('#run-B .dot.done').count() == 0 and s.cur('B') == 1 and s.step('B') == '0', 'restart: second press clears the tab')
    ok(page.locator('#run-B [data-part="restored"]').count() == 0, 'restart: restored note gone')
    s.tab('a'); ok(page.locator('#run-A .dot.done').count() == 12, 'restart: other tabs untouched')
    s.tab('compare')
    rows3 = page.locator('#cmp-runs tbody tr').evaluate_all('rs => rs.map(r => Array.from(r.cells).map(c => c.innerText.trim()))')
    ok(rows3[1][:4] == ['Question First', '0 of 12', '', ''] and rows3[0][:2] == ['Text First', '12 of 12'], 'restart: Compare shows the cleared run', str(rows3))
    page.click('#clear-all')
    ok('Press again' in page.inner_text('#clear-all') and page.locator('#cmp-feel .chip.right').count() == 2, 'clear: first press only arms')
    page.click('#tab-compare h2 >> nth=0')
    ok('Press again' not in page.inner_text('#clear-all'), 'clear: a click elsewhere disarms')
    page.click('#clear-all'); page.click('#clear-all')
    st = page.evaluate('() => JSON.parse(localStorage.getItem(window.SHEET_DATA.storageKey))')
    ok(st['name'] == '' and st['takeaway'] == '' and all(st['runs'][r]['q'] in ({}, {'1': st['runs'][r]['q'].get('1')}) for r in 'ABC') and st['feel'] == {'A': '', 'B': '', 'C': ''}, 'clear: saved work reset', json.dumps(st)[:200])
    ok(page.input_value('#f-name') == '' and page.input_value('#f-take') == '' and page.locator('#cmp-feel .chip.right').count() == 0, 'clear: fields emptied')
    s.tab('a'); ok(page.locator('#run-A .dot.done').count() == 0 and s.step('A') == '0', 'clear: strategy tabs reset')

    # ---- keyboard marking and the timer
    page.click('#run-A [data-act="showq"]')
    page.focus('#run-A [data-chunk="2"]'); page.keyboard.press('Enter')
    ok(page.get_attribute('#run-A [data-chunk="2"]', 'aria-pressed') == 'true', 'keyboard: Enter marks a part')
    ok(page.evaluate('() => document.activeElement && document.activeElement.getAttribute("data-chunk")') == '2', 'keyboard: focus stays on the part')
    page.keyboard.press(' ')
    ok(page.get_attribute('#run-A [data-chunk="2"]', 'aria-pressed') == 'false', 'keyboard: Space clears it')
    t0 = page.inner_text('#time-A'); page.wait_for_timeout(2300); t1 = page.inner_text('#time-A')
    sec = lambda t: int(t.split(':')[0]) * 60 + int(t.split(':')[1])
    ok(2 <= sec(t1) - sec(t0) <= 3, 'timer: counts while a question is open', '%s -> %s' % (t0, t1))
    s.tab('plan'); page.wait_for_timeout(1300); s.tab('a')
    ok(sec(page.inner_text('#time-A')) - sec(t1) <= 1, 'timer: stops on other tabs')

    # ---- a click on plain text cancels an armed restart too
    page.click('#run-A [data-act="restart"]'); page.click('#run-A .run-line')
    ok('Start this tab over' in page.inner_text('#run-A [data-act="restart"]'), 'restart: a click on plain text disarms')
    page.click('#run-A [data-act="restart"]'); page.click('#run-A [data-chunk="0"]'); page.click('#run-A [data-act="restart"]')
    ok('Press again' in page.inner_text('#run-A [data-act="restart"]') and page.locator('#run-A .chunk.tapped').count() == 1, 'restart: presses separated by other work do not clear')
    page.click('#run-A .run-line')

    ok(not errors, 'no script errors', '; '.join(errors[:3]))
    fit_checks = s.fit_checks
    page.close()

    # ---- damaged or older saved data (set before the page's own script runs)
    KEYNAME = s.D['storageKey']

    def with_saved(raw):
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
        pg.add_init_script('if (!window.__seeded) { window.__seeded = true; localStorage.setItem(%s, %s); }' % (json.dumps(KEYNAME), json.dumps(raw)))
        pg.goto(URL); pg.wait_for_selector('#run-A .dots', state='attached')
        return pg

    pg = with_saved('{not json')
    ok(pg.locator('#run-A .dot').count() == 12 and pg.locator('#run-A .dot.done').count() == 0 and pg.locator('#run-A [data-part="restored"]').count() == 0, 'storage: damaged data starts fresh')
    pg.close()
    pg = with_saved(json.dumps({'v': 1, 'runs': {'A': {'cur': 99, 'q': {'3': {'step': 2, 'done': True, 'picks': [0]}}}, 'B': {'cur': 0, 'q': {}}, 'C': {'cur': 0, 'q': {}}}}))
    pg.click('.tab-button[data-tab="a"]')
    ok(pg.get_attribute('#run-A .q-cols', 'data-q') == '1' and pg.locator('#run-A .dot.done').count() == 1 and pg.locator('#run-A [data-part="restored"]').count() == 1, 'storage: older data is filled in and restored')
    pg.click('#run-A [data-go="2"]'); ok(pg.locator('#run-A .opt.right').count() == 1 and pg.locator('#run-A [data-part="prooffb"]').count() == 1, 'storage: restored question renders')
    pg.click('.tab-button[data-tab="compare"]'); ok(pg.locator('#cmp-feel .chip').count() == 9, 'storage: ratings render without saved ratings')
    ok('Text First: 1 of 12 finished' in pg.evaluate('() => window.__sheetReport()'), 'storage: report works on older data')
    pg.close()
    pg = with_saved(json.dumps({'v': 2, 'other': True}))
    ok(pg.locator('#run-A .dot.done').count() == 0 and pg.locator('#run-A [data-part="restored"]').count() == 0, 'storage: data from another version is ignored')
    pg.close()
    ok(not errors, 'no script errors with older data', '; '.join(errors[:3]))
    ctx.close()
    return fit_checks


def phone_flow(browser, w, h):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    route_net(ctx)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    s = Sheet(page, check_fit=True, label=str(w))
    s.load()
    s.fit('plan')
    page.tap('#demo [data-demo="2"]'); page.tap('#demo [data-demo-act="check"]'); s.fit('plan demo checked')
    s.run_a(slips={2, 5, 8, 11})
    s.run_b(slips={1, 4, 7, 10, 12})
    s.run_c(slips={3, 6, 9, 12})
    for t in ('a', 'b', 'c'):
        s.tab(t); s.fit('%s finished summary' % t)
        page.click('#run-%s [data-act="restart"]' % t.upper()); s.fit('%s restart armed' % t)
    s.tab('compare')
    page.fill('#f-take', 'If it is punctuation, then I read the question first, look at what changes in the choices, and judge each side of the blank.')
    page.fill('#f-name', 'A Student With A Fairly Long Name For Testing')
    page.click('[data-feel-run="A"] [data-feel="fine"]')
    s.fit('compare'); page.click('#clear-all'); s.fit('compare clear armed')
    # tables scroll inside their own box, and say so
    wraps = page.evaluate("""() => Array.from(document.querySelectorAll('#tab-compare .tbl-wrap')).map(w => ({over: w.scrollWidth > w.clientWidth + 1, ox: getComputedStyle(w).overflowX,
        note: !!(w.nextElementSibling && w.parentElement.querySelector('.swipe-note') && getComputedStyle(w.parentElement.querySelector('.swipe-note')).display !== 'none')}))""")
    ok(all(x['ox'] in ('auto', 'scroll') for x in wraps), 'phone %d: tables scroll inside their box' % w, str(wraps))
    ok(all(x['note'] for x in wraps if x['over']), 'phone %d: a wide table has a swipe note' % w, str(wraps))
    s.tab('answers'); s.fit('answers gate'); page.click('#show-answers'); s.fit('answers open')
    # sticky text card must not cover the steps on a phone
    s.tab('a')
    pos = page.evaluate("() => getComputedStyle(document.querySelector('#run-A .textcard')).position")
    ok(pos != 'sticky' or page.evaluate("() => document.querySelector('#run-A .textcard').getBoundingClientRect().height < window.innerHeight * 0.6"), 'phone %d: text card does not take over the screen' % w, pos)
    bar = page.evaluate("() => { const b = document.querySelector('.tab-buttons'); return {h: b.getBoundingClientRect().height, pos: getComputedStyle(b).position, vh: window.innerHeight}; }")
    ok(bar['pos'] != 'sticky' or bar['h'] < bar['vh'] * 0.4, 'phone %d: tab bar leaves room to read' % w, str(bar))
    # tap targets
    small = page.evaluate("""() => Array.from(document.querySelectorAll('.tab-content.active button, .tab-buttons button')).filter(b => { const r = b.getBoundingClientRect(); return r.width > 0 && (r.height < 30 || r.width < 30); }).map(b => b.className + ':' + b.textContent.slice(0, 20) + ' ' + Math.round(b.getBoundingClientRect().width) + 'x' + Math.round(b.getBoundingClientRect().height))""")
    ok(not small, 'phone %d: buttons are large enough to tap' % w, str(small[:5]))
    ok(not errors, 'phone %d: no script errors' % w, '; '.join(errors[:3]))
    n = s.fit_checks
    ctx.close()
    return n


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        n1 = full_flow(browser)
        print('desktop flow done: %d checks so far, %d failed (%d layout checks)' % (passed + len(failed), len(failed), n1))
        for w, h in ((390, 844), (360, 740)):
            n = phone_flow(browser, w, h)
            print('phone %dx%d done: %d checks so far, %d failed (%d layout checks)' % (w, h, passed + len(failed), len(failed), n))
        browser.close()
    print('fonts: ' + ('real Inter and Space Grotesk, %d font files served' % fonts_served[0] if FONT_DIR else 'fallback fonts (set LCC_FONT_DIR to test with the real ones)'))
    print('\nbrowser test: %d passed, %d failed' % (passed, len(failed)))
    for f in failed[:40]:
        print('  FAIL', f)
    return 0 if not failed else 1


if __name__ == '__main__':
    sys.exit(main())
