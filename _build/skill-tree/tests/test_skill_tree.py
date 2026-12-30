#!/usr/bin/env python3
"""test_skill_tree.py LIBRARY_ROOT [PLATFORM_DIR]: browser test of the Skill Tree page.

Serves the library folder, answers questions on real sheets the way a student does (the sheets save their own
state), then opens the Skill Tree and checks that it shows those answers under the right skills. Also checks the
empty page, the example student, every tab, the hub hooks, links, and the fit on a 320 px phone.
Needs: pip install playwright, and Chrome (PW_CHROME=/path/to/chrome, default /usr/bin/google-chrome).
"""
import functools, http.server, json, os, re, sys, threading
from playwright.sync_api import sync_playwright

LIB = os.path.abspath(sys.argv[1])
PLAT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TREE = 'test-prep/sat/SAT-Skill-Tree.html'
results = []


def check(name, ok, detail=''):
    results.append(ok)
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)))


def tags(name):
    d = json.load(open(os.path.join(PLAT, 'tags', name + '.json'), encoding='utf-8'))
    return {q['id'].split(':', 1)[1]: q for q in d['questions']}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=LIB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % srv.server_address[1]

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('PW_CHROME', '/usr/bin/google-chrome'))
    ctx = browser.new_context(viewport={'width': 1100, 'height': 900})
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE) or r.request.url.startswith('data:') else r.abort())
    errors = []

    def page_for(path):
        p = ctx.new_page()
        p.on('pageerror', lambda e: errors.append('%s: %s' % (path, e)))
        p.goto(BASE + path, wait_until='domcontentloaded')
        return p

    def skill_state(p, sid):
        return p.evaluate("id => ({lv: state.lv[id], n: (state.by[id]||[]).length, ok: (state.by[id]||[]).filter(a=>a.ok).length, mk: (state.by[id]||[]).map(a=>a.mk).filter(Boolean)})", sid)

    # 1. empty
    t = page_for(TREE)
    check('empty page: no saved answers message', 'No saved answers were found' in t.inner_text('#summary'))
    check('empty page: nothing practiced', t.evaluate('state.attempts.length') == 0)
    t.close()

    # 2. a math sheet, driven through the page's own checks
    poly = tags('sat-math-polynomials-and-factoring')
    m = page_for('test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html')
    info = m.evaluate("""() => {
        var out = {};
        // Skill Practice 1 (typed): right answer.  Skill Practice 2: a wrong answer.
        var a = FLUENCY[0].items[0], b = FLUENCY[0].items[1];
        document.getElementById('in-f0_0').value = a.accept[0]; checkExp('f0_0', 0, 0);
        if (b.opts) checkMC('f0_1', (b.correct + 1) % b.opts.length, b.correct);
        else { document.getElementById('in-f0_1').value = '987654'; checkExp('f0_1', 0, 1); }
        // Quick Check of step 1
        var mi = STEPS[0].micro;
        if (mi.opts) microMC(0, mi.correct); else { document.getElementById('in-micro0').value = mi.accept[0]; microExp(0); }
        // SAT-Style Practice 1 right, 2 wrong
        [0, 1].forEach(function(i) {
            var p = GAUNTLET[i];
            gState.answers[i] = p.type === 'mc' ? (i === 0 ? p.correct : (p.correct + 1) % p.options.length) : (i === 0 ? p.accept[0] : '987654');
        });
        out.g1wrong = gState.answers[1];
        // Challenge 1: pick the right choice and check it
        var c = CHALLENGE[0];
        if (c.type !== 'ne') { chPick(0, c.correct); chCheck(0); out.ch = true; }
        // Exit Ticket 1 wrong
        var x = EXIT[0];
        out.xwrong = (x.correct + 1) % x.opts.length; checkMC('x0', out.xwrong, x.correct);
        rkSaveNow();
        return out;
    }""")
    m.close()
    t = page_for(TREE)
    exp = {}

    def want(tid, ok, mk=None):
        e = exp.setdefault(poly[tid]['skill'], {'n': 0, 'ok': 0, 'mk': []})
        e['n'] += 1
        e['ok'] += ok
        if mk:
            e['mk'].append(mk)

    def mk_of(tid, idx):
        v = poly[tid]['choices']['ABCDE'[idx]]
        return v if isinstance(v, str) else v['mistake']

    want('skill-01', 1); want('skill-02', 0); want('quick-01', 1); want('practice-01', 1)
    want('practice-02', 0, mk_of('practice-02', info['g1wrong']) if poly['practice-02']['format'] == 'choice' else None)
    if info.get('ch'):
        want('challenge-01', 1)
    want('exit-01', 0, mk_of('exit-01', info['xwrong']))
    for sid, e in exp.items():
        got = skill_state(t, sid)
        check('math sheet: %s shows %d of %d' % (sid, e['ok'], e['n']), got['n'] == e['n'] and got['ok'] == e['ok'], got)
        check('math sheet: %s mistakes %s' % (sid, e['mk']), sorted(x for x in got['mk'] if x != 'unclassified') == sorted(x for x in e['mk'] if x != 'unclassified'), got)
    total_math = sum(e['n'] for e in exp.values())
    check('math sheet: %d answers read in all' % total_math, t.evaluate('state.attempts.length') == total_math)
    t.close()

    # 3. a grammar sheet and a reading sheet, by clicking the choices
    for path, tagname in (('test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html', 'sat-grammar-verbs-agreement-and-tense'),
                          ('test-prep/sat/SAT-Reading-5-Textual-Evidence.html', 'sat-reading-textual-evidence')):
        tg = tags(tagname)
        g = page_for(path)
        key = g.evaluate('KEY.slice(0, 3).map(k => k.ans)')
        picks = [key[0], (key[1] + 1) % 4, key[2]]
        for n, v in enumerate(picks, 1):
            g.evaluate("([n, v]) => { var r = document.querySelector('input[name=q' + n + '][value=\"' + v + '\"]'); r.checked = true; r.dispatchEvent(new Event('change', {bubbles: true})); if (typeof onAnswer === 'function') onAnswer(); rkgSaveNow(); }", [n, v])
        saved = g.evaluate('JSON.parse(localStorage.getItem(RK_CFG.key)).s.ans')
        check('%s: the sheet saved three picks' % tagname, saved == {'1': picks[0], '2': picks[1], '3': picks[2]}, saved)
        # outside the Practice Section: lesson question 1 right, lesson question 2 missed, the first Exit Ticket question right
        lq = g.evaluate("""() => { var L = (r, s) => Array.prototype.slice.call(r.querySelectorAll(s));
            var own = b => L(b, '.lq-c').filter(x => x.closest('.lq') === b), out = {};
            ['lq1', 'lq2', 'exit1'].forEach(function(id, i) { var b = document.getElementById(id), ans = parseInt(b.dataset.ans), ch = own(b), pick = i === 1 ? (ans + 1) % ch.length : ans; ch[pick].click(); out[id] = [ans, pick]; });
            return out; }""")
        g.wait_for_timeout(900)
        g.evaluate('rkgSaveNow()')
        sk = g.evaluate('JSON.parse(localStorage.getItem(RK_CFG.key)).s.sk')
        check('%s: the sheet saved the lesson and Exit Ticket answers with the first try' % tagname, [sk.get(k, {}).get('f') for k in ('lq1', 'lq2', 'exit1')] == ['1', '0', '1'] and sk['lq2'].get('fp') == str(lq['lq2'][1]), {k: sk.get(k) for k in ('lq1', 'lq2', 'exit1')})
        g.close()
        t = page_for(TREE)
        src = tg['practice-01']['id'].split(':')[0] if 'id' in tg['practice-01'] else tagname
        got = t.evaluate("src => { var o = {}; state.attempts.forEach(a => { if (a.src.src === src && !/^\\d+$/.test(String(a.loc))) o[a.loc] = [a.ok, a.mk, a.s]; }); return o; }", src)
        miss = tg['lesson-02'].get('choices') or {}
        mkey = ('ABCDEFGH'[lq['lq2'][1]] if not all(k.isdigit() for k in miss) else str(lq['lq2'][1] + 1))
        mwant = miss.get(mkey); mwant = mwant if isinstance(mwant, str) or mwant is None else mwant.get('mistake')
        check('%s: the tree reads lesson question 1 as right, 2 as a miss with its mistake, and the Exit Ticket' % tagname,
              set(got) == {'lq1', 'lq2', 'exit1'} and got['lq1'][0] is True and got['lq2'][0] is False and got['exit1'][0] is True and got['lq2'][1] == (mwant or '') and
              [got['lq1'][2], got['lq2'][2], got['exit1'][2]] == [tg['lesson-01']['skill'], tg['lesson-02']['skill'], tg['exit-01']['skill']], (got, mwant))
        e2 = {}
        for n, v in enumerate(picks, 1):
            q = tg['practice-%02d' % n]
            e = e2.setdefault(q['skill'], [0, 0]); e[0] += 1; e[1] += (v == key[n - 1])
        for sid, (n, ok) in e2.items():
            got = skill_state(t, sid)
            check('%s: %s shows %d of %d' % (tagname, sid, ok, n), got['n'] >= n and got['ok'] >= ok and (got['n'] - got['ok']) >= (n - ok), got)
        t.close()

    # 4. Algebra Foundations: the shape of record the sheet writes
    af = tags('algebra-foundations-signed-numbers-and-order-of-operations')
    t = page_for(TREE)
    t.evaluate("localStorage.setItem('lcc:algebra-foundations-1:v1', JSON.stringify({a: {'pre-1': {ok: true, k: null, s: 'line'}, 'pre-2': {ok: false, k: 'unclassified', s: 'abs'}}, more: {}, exit: null}))")
    t.reload(wait_until='domcontentloaded')
    for tid, ok in (('pre-1', 1), ('pre-2', 0)):
        got = skill_state(t, af[tid]['skill'])
        check('Algebra Foundations: %s read (%s)' % (tid, 'right' if ok else 'wrong'), got['n'] == 1 and got['ok'] == ok, got)

    # 5. levels: the rule on made-up lists
    lv = t.evaluate("""() => { var m = (ok, d) => ({ok: ok, d: d}); HASMED.__x = true;
        return [levelOf([], '__x'), levelOf([m(0,0), m(0,0), m(1,0)], '__x'), levelOf([m(1,0), m(1,0)], '__x'), levelOf([m(1,0), m(1,0), m(1,0)], '__x'),
                levelOf([m(1,0), m(1,1), m(1,0)], '__x'), levelOf([m(1,0), m(1,0), m(1,0)], '__none'), levelOf([m(1,1), m(1,1), m(1,0), m(0,0), m(0,0)], '__x')]; }""")
    check('level rule', lv == [0, 1, 2, 2, 3, 3, 2], lv)

    # 6. tabs, a skill's details, jumps, search, with the saved answers above
    sid = next(iter(exp))
    t.goto(BASE + TREE + '#' + sid, wait_until='domcontentloaded')
    check('link to one skill opens it', t.locator('#sk-' + sid + ' .detail').count() == 1)
    det = t.inner_text('#sk-' + sid + ' .detail')
    check('skill details name the sheet', 'polynomials and factoring' in det.lower() and 'where to learn and practice it' in det.lower(), det[:200])
    for tab in ('map', 'next', 'mistakes', 'how', 'tree'):
        t.click('.tab[data-tab=%s]' % tab)
        check('tab %s draws' % tab, len(t.inner_text('#view')) > 80)
    t.click('.tab[data-tab=next]')
    j = t.locator('#view .jump').first
    name = j.inner_text()
    j.click()
    check('a skill named under What to work on next opens in the tree', t.locator('.skill.open').count() == 1 and name in t.inner_text('.skill.open'))
    t.fill('#search', 'slope')
    check('search finds skills', t.locator('#view .skill').count() >= 3 and t.evaluate("document.activeElement.id") == 'search')
    t.fill('#search', '')
    for sec in ('rw', 'foundations', 'math'):
        t.click('.pill[data-sec=%s]' % sec)
        check('section %s lists topics' % sec, t.locator('.concept').count() >= 5)

    # 6b. the drawn tree
    t.click('.tab[data-tab=map]')
    n0 = t.locator('.tnode').count()
    check('drawn tree starts with the sections and their topics', 10 <= n0 <= 16 and t.locator('.treewrap path').count() == n0 - 1, n0)
    dom = t.evaluate("TREE.kids[0].kids[0].key")
    t.click('.tnode[data-node="%s"]' % dom)
    n1 = t.locator('.tnode').count()
    check('selecting a topic grows its branches', n1 > n0, (n0, n1))
    cb = t.evaluate("TREE.kids[0].kids[0].kids[0].key")
    t.click('.tnode[data-node="%s"]' % cb)
    n2 = t.locator('.tnode').count()
    check('selecting a group grows its leaves', n2 > n1, (n1, n2))
    leaf = t.evaluate("TREE.kids[0].kids[0].kids[0].kids[0]")
    t.focus('.tnode[data-node="%s"]' % leaf['key']); t.keyboard.press('Enter')
    check('a leaf opens its skills in the skill list', t.locator('#con-%s.open' % leaf['concept']).count() == 1 and t.locator('.tab.on').get_attribute('data-tab') == 'tree')
    t.click('.tab[data-tab=map]'); t.click('.tnode[data-node="%s"]' % dom)
    check('selecting an open branch closes it', t.locator('.tnode').count() == n0)
    tot = t.evaluate("[TREE.ids.length, TREE.kids.map(k => k.ids.length).reduce((a, b) => a + b, 0), new Set(TREE.ids).size]")
    check('every skill sits on one branch of the tree', tot[0] == tot[1] == tot[2] == t.evaluate('D.skills.length'), tot)
    t.click('.tab[data-tab=tree]')

    # 7. the example student
    t.click('#exBtn')
    n_ex = t.evaluate('state.attempts.length')
    check('example student fills the tree and is labelled', n_ex > 300 and 'Example student' in t.inner_text('#banner'), n_ex)
    lvls = t.evaluate('[1,2,3].map(l => D.skills.filter(s => state.lv[s.id] === l).length)')
    check('example shows all three levels and never Mastered', all(x > 5 for x in lvls) and t.evaluate('D.skills.filter(s => state.lv[s.id] > 3).length') == 0, lvls)
    for tab in ('next', 'mistakes'):
        t.click('.tab[data-tab=%s]' % tab)
        check('example: tab %s has rows' % tab, t.locator('#view .row').count() >= 5)
    t.click('#exBtn')
    check('back to own answers', t.evaluate('state.attempts.length') == total_math + 12 + 2 and t.inner_text('#banner') == '', t.evaluate('state.attempts.length'))

    # 8. the dated history: a sheet cleared by "Start fresh" keeps its answers here
    n_all = total_math + 14          # 3 practice, 2 lesson and 1 Exit Ticket answer on each of two verbal sheets, 2 on Algebra Foundations
    log = t.evaluate("JSON.parse(localStorage.getItem(LOGKEY))")
    check('history: one dated event for each saved answer', log['v'] == 1 and len(log['ev']) == n_all and all(e['k'] == 'p' and e['t'] > 1e12 for e in log['ev']), len(log['ev']))
    t.evaluate("localStorage.removeItem('sat-polynomials-sheet:progress')")
    t.evaluate("window.dispatchEvent(new Event('focus'))")
    check('history: clearing a sheet keeps its answers here', t.evaluate('state.attempts.length') == n_all and t.evaluate('state.events') == n_all, t.evaluate('state.attempts.length'))
    t.reload(wait_until='domcontentloaded')
    check('history: opening the page again adds nothing', t.evaluate('state.events') == n_all)

    # 8b. a wrong answer corrected later on the sheet: two events, the right one counts half
    gq = tags('sat-grammar-verbs-agreement-and-tense')['practice-02']
    before = t.evaluate("id => state.by[id].filter(a => String(a.loc) === '2' && a.src.src.indexOf('verbs') > -1)[0]", gq['skill'])
    t.evaluate("""() => { var k = 'lcc-rk:' + Object.keys(localStorage).filter(k => k.indexOf('verbs') > -1)[0].split(':')[1] + ':progress';
        var o = JSON.parse(localStorage.getItem(k)); o.s.ans['2'] = %d; localStorage.setItem(k, JSON.stringify(o)); window.dispatchEvent(new Event('focus')); }""" % 'ABCD'.index(gq['answer']))
    after = t.evaluate("id => state.by[id].filter(a => String(a.loc) === '2' && a.src.src.indexOf('verbs') > -1)[0]", gq['skill'])
    check('history: a corrected answer is a second event and counts half', (not before['ok']) and after['ok'] and after['corrected'] and after['tries'] == 2 and t.evaluate('state.events') == n_all + 1 and abs(after['w'] - 0.5) < 0.01, after)
    t.evaluate("goSkill('%s')" % gq['skill'])
    check('history: the skill says a correct answer fixes an earlier miss', 'fixes an earlier miss' in t.inner_text('#sk-' + gq['skill'] + ' .detail') and 'Last practiced' in t.inner_text('#sk-' + gq['skill'] + ' .detail'))

    # 8c. the rule on made-up histories: recency, check weight, Mastered, due for review, a miss that points back
    r = t.evaluate("""() => { var now = Date.now(), q = Object.keys(QIDX), sk = QIDX[q[0]].q.s;
        var same = q.filter(k => QIDX[k].q.s === sk), e = (i, days, ok, k) => ({ t: now - days * DAY, q: same[i], ok: ok, mk: '', gp: '', k: k || 'p' });
        var w = evs => tallySkills(evs, now)[sk].map(a => Math.round(a.w * 1000) / 1000);
        var gapQ = null; D.sources.forEach(src => Object.keys(src.q).forEach(loc => { var x = src.q[loc]; if (!gapQ && x.g) { var i = Object.keys(x.g)[0]; if (x.g[i] !== x.s) gapQ = { q: src.src + '|' + loc, to: x.g[i], s: x.s }; } }));
        return { n: same.length, today: w([e(0, 0, 1)]), d45: w([e(0, 45, 1)]), d400: w([e(0, 400, 1)]), check: w([e(0, 0, 1, 'c')]), latest: tallySkills([e(0, 3, 1), e(0, 1, 0)], now)[sk].map(a => [a.ok, a.w, a.tries]),
            mast: [levelOf([{ok:1,d:1,k:'p'},{ok:1,d:0,k:'p'},{ok:1,d:0,k:'p'},{ok:1,d:2,k:'m',w:2},{ok:1,d:1,k:'m',w:2},{ok:1,d:1,k:'m',w:2}], '__x'),
                   levelOf([{ok:1,d:1,k:'p'},{ok:1,d:0,k:'p'},{ok:1,d:0,k:'p'},{ok:1,d:1,k:'m',w:2},{ok:1,d:1,k:'m',w:2},{ok:1,d:1,k:'m',w:2}], '__x'),
                   levelOf([{ok:1,d:1,k:'c',w:2},{ok:1,d:2,k:'c',w:2},{ok:1,d:2,k:'c',w:2}], '__x'),
                   levelOf([{ok:1,d:1,w:0.25},{ok:1,d:0,w:0.25},{ok:1,d:0,w:0.25},{ok:0,d:0,w:1}], '__x'), levelOf([{ok:1,d:1,w:1},{ok:1,d:0,w:1},{ok:1,d:0,w:1},{ok:0,d:0,w:0.25}], '__x')],
            gapQ: gapQ, mp: Object.keys(D.mistakes).filter(k => D.mistakes[k].p).length }; }""")
    check('rule: an answer today counts 1, after 45 days a half, after 400 days a quarter', r['today'] == [1] and r['d45'] == [0.5] and r['d400'] == [0.25], r)
    check('rule: a check answer counts double', r['check'] == [2], r['check'])
    check('rule: the latest answer to a question is the one that counts', r['latest'] == [[False, 1, 2]] or (len(r['latest']) == 1 and r['latest'][0][0] is False and abs(r['latest'][0][1] - 0.985) < 0.02), r['latest'])
    check('rule: Mastered needs three mastery answers with a hard one right', r['mast'][:3] == [4, 3, 3], r['mast'])
    check('rule: old right answers weigh less than a new miss', r['mast'][3:] == [1, 3], r['mast'])
    check('builder: mistakes carry the earlier skill they point to (%d)' % r['mp'], r['mp'] > 20 and r['gapQ'] is not None, r['gapQ'])

    # a made-up store: three right answers 40 days ago on one skill (due for review), one miss whose choice points to an earlier skill
    h = ctx.new_page()
    h.on('pageerror', lambda e: errors.append('store: %s' % e))
    h.add_init_script("""window.__mem = {}; window.LCC_SKILL_TREE_STORE = { read: function(k) { return window.__mem[k] || null; }, write: function(k, v) { if (v == null) delete window.__mem[k]; else window.__mem[k] = v; return true; } };""")
    h.goto(BASE + TREE, wait_until='domcontentloaded')
    made = h.evaluate("""() => { var now = Date.now(), best = null, per = {};
        Object.keys(QIDX).forEach(k => { var s = QIDX[k].q.s; (per[s] = per[s] || []).push(k); });
        Object.keys(per).forEach(s => { if (!best && per[s].length >= 3 && (!HASMED[s] || per[s].some(k => QIDX[k].q.d > 0))) best = s; });
        var qs = per[best].slice().sort((a, b) => QIDX[b].q.d - QIDX[a].q.d).slice(0, 3);
        var ev = qs.map((q, i) => ({ t: now - 40 * DAY - i, q: q, ok: 1, mk: '', gp: '', k: 'p' }));
        var gq = null; Object.keys(QIDX).forEach(k => { var x = QIDX[k].q; if (!gq && x.g) { var i = Object.keys(x.g)[0]; if (x.g[i] !== x.s && x.g[i] !== best && SK[x.g[i]]) gq = { q: k, to: x.g[i], from: x.s, mk: x.m[i] }; } });
        ev.push({ t: now - DAY, q: gq.q, ok: 0, mk: gq.mk, gp: gq.to, k: 'p' });
        ev.push({ t: now, q: 'no-such-sheet|practice-01', ok: 1, mk: '', gp: '', k: 'p' });
        return { due: best, gq: gq, text: JSON.stringify({ kit: 'lcc-skill-tree', version: 2, events: ev }) }; }""")
    h.evaluate("t => loadText(t)", made['text'])
    check('load a progress file: four answers added, one left out', 'Added 4 answers' in h.inner_text('#note') and '1 entry was left out' in h.inner_text('#note') and h.evaluate('state.events') == 4, h.inner_text('#note'))
    check('due for review: Proficient with no answer in 30 days', h.evaluate("id => [state.lv[id], !!state.due[id]]", made['due']) == [3, True] and h.evaluate('Object.keys(state.due).length') == 1)
    check('a miss points to the earlier skill', h.evaluate("id => state.flag[id]", made['gq']['to']) == [made['gq']['from']], h.evaluate('state.flag'))
    h.click('.tab[data-tab=next]')
    nx = h.inner_text('#view').lower()
    check('What to work on next lists both', 'review to keep' in nx and 'earlier skills a miss points to' in nx and 'last practiced' in nx)
    h.evaluate("goSkill('%s')" % made['gq']['to'])
    check('the earlier skill shows the mark and why', h.locator('#sk-%s .chip.flag' % made['gq']['to']).count() >= 1 and 'A miss points here' in h.inner_text('#sk-%s .detail' % made['gq']['to']))
    h.evaluate("goSkill('%s')" % made['due'])
    check('the due skill shows the mark', h.locator('#sk-%s .chip.due' % made['due']).count() >= 1 and 'more than 30 days' in h.inner_text('#sk-%s .detail' % made['due']))
    h.evaluate("t => loadText(t)", made['text'])
    check('loading the same file twice adds nothing', 'already here' in h.inner_text('#note') and h.evaluate('state.events') == 4, h.inner_text('#note'))
    h.evaluate("loadText('{\"hello\": 1}')")
    check('a file of another kind is refused with a plain message', 'not a Skill Tree progress file' in h.inner_text('#note') and h.evaluate('state.events') == 4)
    with h.expect_download() as dl:
        h.click('#dlBtn')
    saved = json.load(open(dl.value.path(), encoding='utf-8'))
    check('save my progress: the file holds the history', saved['kit'] == 'lcc-skill-tree' and saved['version'] == 2 and len(saved['events']) == 4 and len(saved['skills']) >= 2, list(saved))
    h.set_input_files('#upFile', dl.value.path())
    h.wait_for_function("state.note.indexOf('already here') > -1")
    check('load a progress file through the button', True)
    h.click('#clBtn')
    check('clear my history asks a second time', 'Select again' in h.inner_text('#clBtn') and h.evaluate('state.events') == 4)
    h.click('#clBtn')
    check('clear my history empties the tree', h.evaluate('state.events') == 0 and h.evaluate("window.__mem[LOGKEY] === undefined") and 'History cleared' in h.inner_text('#note'))
    # the saved file brings it back on a fresh store (another device)
    h.set_input_files('#upFile', dl.value.path())
    h.wait_for_function("state.events === 4")
    check('the saved file restores the history on an empty store', h.evaluate("id => state.lv[id]", made['due']) == 3)
    # a mastery check event from a hub lifts the skill to Mastered
    h.evaluate("""id => { var now = Date.now(), qs = Object.keys(QIDX).filter(k => QIDX[k].q.s === id).sort((a, b) => QIDX[b].q.d - QIDX[a].q.d).slice(0, 3);
        var log = JSON.parse(window.__mem[LOGKEY]); qs.forEach((q, i) => log.ev.push({ t: now - i, q: q, ok: 1, mk: '', gp: '', k: 'm' })); window.__mem[LOGKEY] = JSON.stringify(log); window.dispatchEvent(new Event('focus')); }""", made['due'])
    hard = h.evaluate("id => Object.keys(QIDX).some(k => QIDX[k].q.s === id && QIDX[k].q.d > 1)", made['due'])
    check('hub events: mastery answers in the same history set the level (%s)' % ('Mastered' if hard else 'stays Proficient without a hard one'), h.evaluate("id => state.lv[id]", made['due']) == (4 if hard else 3) and not h.evaluate("id => !!state.due[id]", made['due']))
    h.close()
    t.close()

    # 8d. skill checks: questions come from a private pack, never from the page
    smap = json.load(open(os.path.join(PLAT, 'skill-map.json'), encoding='utf-8'))
    cid = next(k for k, v in smap['concepts'].items() if 3 <= len(v['microskills']) <= 6)
    msk = smap['concepts'][cid]['microskills']
    pq = []
    for n in range(14):
        pq.append({'id': 'tq%02d' % n, 'skill': msk[n % len(msk)], 'difficulty': ['easy', 'medium', 'hard'][n % 3], 'set': 'diagnostic', 'text': 'A short text for question %d, from <em>The Title</em>.\nSecond paragraph <b>not bold</b>. <u>This sentence is underlined and it is long enough that it has to wrap across more than one line on a small phone screen.</u>' % n,
                   'stem': 'Which choice completes the text?', 'answer': 'B', 'why': 'B fits the text.',
                   'choices': [{'key': 'A', 'text': 'first', 'mistake': 'unclassified', 'note': 'A does not fit.'}, {'key': 'B', 'text': 'second'}, {'key': 'C', 'text': 'third', 'mistake': 'unclassified'}, {'key': 'D', 'text': 'a long fourth choice that keeps going so that it has to wrap on a small phone screen', 'mistake': 'unclassified'}]})
    for n in range(6):
        pq.append(dict(pq[n], id='tm%02d' % n, set='mastery', difficulty='hard'))
    pq.append(dict(pq[0], id='bad1', skill='no-such-skill'))
    pack = {'v': 1, 'concepts': {cid: {'questions': pq}, 'no-such-concept': {'questions': pq}},
            'mistakes': {'form.pack-only': {'l': 'A name from the pack', 'c': 'Check it.', 'p': msk[0]}, 'misread': {'l': 'CHANGED'}, 'form.bad': {'c': 'no label'}}}
    k = ctx.new_page()
    k.on('pageerror', lambda e: errors.append('check: %s' % e))
    k.add_init_script("window.__mem = {}; window.LCC_SKILL_TREE_STORE = { read: function(k) { return window.__mem[k] || null; }, write: function(k, v) { if (v == null) delete window.__mem[k]; else window.__mem[k] = v; return true; } }; window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(pack))
    k.goto(BASE + TREE, wait_until='domcontentloaded')
    check('checks: a mistake named only in the pack shows its name and its skill, and the page keeps its own names',
          k.evaluate("[mistakeInfo('form.pack-only').l, mistakeInfo('form.pack-only').p, mistakeInfo('misread').l !== 'CHANGED', mistakeInfo('form.bad') === D.mistakes.form]") == ['A name from the pack', msk[0], True, True])
    check('checks: a paragraph that is only "Text 1" or "Text 2" shows as a bold label',
          k.evaluate("paras('Text 1\\n\\nFirst text here.\\n\\nText 2\\n\\nText 2 is longer, says the second.')") ==
          '<p class="textlabel"><strong>Text 1</strong></p><p>First text here.</p><p class="textlabel"><strong>Text 2</strong></p><p>Text 2 is longer, says the second.</p>')
    check('checks: the pack is read, questions outside the map are skipped', k.evaluate('[HASCHECKS, Object.keys(CHECKS).length, CHECKS[%s].length]' % json.dumps(cid)) == [True, 1, 20])
    k.evaluate("id => { state.tab = 'tree'; state.sec = D.skills.filter(s => s.c === id)[0].sec; state.open[id] = true; render(); }", cid)
    check('checks: an open topic offers a check', k.locator('[data-check]').count() == 1 and 'Check these skills' in k.inner_text('[data-check]'))
    k.click('[data-check]')
    nq = k.evaluate('state.check.qs.length')
    check('checks: draws 8 to 12 unseen questions, each skill at least once', 8 <= nq <= 12 and k.evaluate('new Set(state.check.qs.map(q => q.s)).size') == len(msk) and k.evaluate("state.check.kind") == 'c', nq)
    check('checks: the question shows as plain text and the tabs are hidden', '<b>not bold</b>' in k.inner_text('.cq-text') and not k.is_visible('.tabs') and k.locator('.cq-text b').count() == 0)
    um = k.evaluate("[document.querySelectorAll('.cq-text u').length, document.querySelectorAll('.cq-text em').length, document.querySelector('.cq-text u').textContent.indexOf('This sentence is underlined'), getComputedStyle(document.querySelector('.cq-text u')).textDecorationLine]")
    check('checks: an underlined sentence and a title show as marks, a lone tag stays as typed', um == [1, 1, 0, 'underline'] and k.evaluate("mtext('An open <u> alone, and </em> first <em>')") == 'An open &lt;u&gt; alone, and &lt;/em&gt; first &lt;em&gt;', um)
    vs = k.evaluate("""() => { var d = document.createElement('div'); d.className = 'cq-text'; d.style.width = '150px';
        d.innerHTML = paras('Intro line that is prose.\\n\\nFirst line of the poem here\\nA second line that will wrap at this width\\n\\nNext stanza line one\\nNext stanza line two\\n\\n\u2022 note one\\n\u2022 note two\\n\\nSolve:\\n$$x = 1$$');
        document.querySelector('.cq').appendChild(d);
        var v = d.querySelectorAll('p.verse'), sp = v[0].querySelectorAll('span'), r = [d.querySelectorAll('p').length, v.length, sp.length, sp[1].getClientRects().length ? getComputedStyle(sp[1]).textIndent : '', sp[1].offsetHeight > sp[0].offsetHeight, d.scrollWidth <= d.clientWidth];
        d.remove(); return r; }""")
    check('checks: a poem keeps its lines and stanzas, notes and equations stay one paragraph a line', vs[:3] == [7, 2, 2] and vs[3].startswith('-') and vs[4] and vs[5], vs)
    check('checks: Next waits for an answer', k.locator('[data-cnav=next]').is_disabled())
    for i in range(nq):
        k.click('[data-pick=%s]' % ('A' if i == 0 else 'B'))
        check_no = 'Correct' not in k.inner_text('#view') and 'Not quite' not in k.inner_text('#view')
        if i == 0:
            check('checks: no feedback while the check is running', check_no)
        k.click('[data-cnav=%s]' % ('finish' if i == nq - 1 else 'next'))
    res = k.inner_text('#view')
    check('checks: results show the score and a review', 'You answered %d of %d correctly' % (nq - 1, nq) in res and 'Not quite' in res and 'B fits the text.' in res and 'A does not fit.' in res, res[:200])
    lg = k.evaluate('JSON.parse(window.__mem[LOGKEY])')
    check('checks: one check event for each answer, and the questions are marked seen', len(lg['ev']) == nq and all(e['k'] == 'c' and e['q'].startswith('diagnostic|') and e['s'] in msk for e in lg['ev']) and len(lg['seen']) == nq, lg['ev'][:1])
    check('checks: answers count double', k.evaluate("id => state.by[id].every(a => Math.abs(a.w - 2) < 0.01)", msk[1]))
    k.click('[data-cnav=close]')
    check('checks: back in the skill list with the topic open', k.locator('#con-%s.open' % cid).count() == 1 and k.is_visible('.tabs'))
    left = 14 - nq
    check('checks: seen questions are not offered again', (k.locator('[data-check]').count() == 0 and 'You have seen' in k.inner_text('.checkrow')) if left < 4 else k.evaluate('checkPool(%s).list.length' % json.dumps(cid)) == left)
    k.evaluate("""ids => { var log = JSON.parse(window.__mem[LOGKEY]), now = Date.now(); Object.keys(QIDX).filter(q => q.indexOf('diagnostic|tq') === 0).forEach((q, i) => { log.ev.push({ t: now + 100 + i, q: q, ok: 1, mk: '', gp: '', k: 'c', s: QIDX[q].q.s, d: QIDX[q].q.d }); });
        window.__mem[LOGKEY] = JSON.stringify(log); refresh(); render(); }""", msk)
    check('checks: once every skill is Proficient the mastery check is offered', 'Take the mastery check' in k.inner_text('[data-check]') and all(v == 3 for v in k.evaluate('ids => ids.map(i => state.lv[i])', msk)), k.evaluate('ids => ids.map(i => state.lv[i])', msk))
    k.click('[data-check]')
    nm = k.evaluate('state.check.qs.length')
    for i in range(nm):
        k.click('[data-pick=B]'); k.click('[data-cnav=%s]' % ('finish' if i == nm - 1 else 'next'))
    lvm = k.evaluate('ids => ids.map(i => state.lv[i])', msk)
    check('checks: a mastery check writes mastery events (levels now %s)' % lvm, k.evaluate("JSON.parse(window.__mem[LOGKEY]).ev.filter(e => e.k === 'm').length") == nm and 'Mastery check' in k.inner_text('#view'))
    k.click('[data-cnav=close]')
    k.click('[data-check]') if k.locator('[data-check]').count() else None
    if k.evaluate('!!state.check'):
        k.click('[data-cnav=leave]')
        asked = 'Select again' in k.inner_text('[data-cnav=leave]')
        k.click('[data-cnav=leave]')
        check('checks: leaving asks twice and saves nothing', asked and k.evaluate('!state.check'))
    # the drawn tree offers the same check on a topic leaf
    k.evaluate("ids => { var log = JSON.parse(window.__mem[LOGKEY]); log.seen = {}; window.__mem[LOGKEY] = JSON.stringify(log); state.tab = 'map'; (function all(n) { state.grow[n.key] = true; n.kids.forEach(all); })(TREE); refresh(); render(); }")
    check('tree view: a topic with a check ready shows a Check button', k.locator('.tcheck').count() == 1 and k.locator('.tcheck').get_attribute('data-check') == cid)
    clip = k.evaluate("Array.from(document.querySelectorAll('.tlabel')).filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent).slice(0, 5)")
    check('tree view: no label is cut off beside the Check button', not clip, clip)
    k.focus('.tcheck'); k.keyboard.press('Enter')
    check('tree view: the button starts the check', k.evaluate('!!state.check && state.check.cid') == cid)
    k.click('[data-cnav=leave]'); k.click('[data-cnav=leave]')
    check('tree view: leaving returns to the tree', k.locator('.tab.on').get_attribute('data-tab') == 'map' and k.locator('.tcheck').count() == 1)
    k.click('.tcheck')
    for i in range(k.evaluate('state.check.qs.length')):
        k.click('[data-pick=B]'); k.click('.btn[data-cnav=next], .btn[data-cnav=finish]')
    k.click('[data-cnav=close]')
    check('tree view: finishing a check comes back to the tree', k.locator('.tab.on').get_attribute('data-tab') == 'map' and k.is_visible('.treewrap'))
    nq += 0
    k.click('#clBtn'); k.click('#clBtn')
    check('checks: clearing the history keeps the seen marks', k.evaluate('state.events') == 0 and len(k.evaluate('JSON.parse(window.__mem[LOGKEY]).seen')) >= 4)
    k.close()
    # the same history on a page without the pack: check answers still count, no button
    n2 = ctx.new_page()
    n2.add_init_script("window.__mem = {}; window.__mem['lcc-skill-tree:events:v1'] = %s; window.LCC_SKILL_TREE_STORE = { read: function(k) { return window.__mem[k] || null; }, write: function(k, v) { window.__mem[k] = v; return true; } };" % json.dumps(json.dumps({'v': 1, 'last': {}, 'ev': lg['ev']})))
    n2.goto(BASE + TREE, wait_until='domcontentloaded')
    n2.evaluate("id => { state.tab = 'tree'; state.sec = D.skills.filter(s => s.c === id)[0].sec; state.open[id] = true; state.openSkill = %s; render(); }" % json.dumps(msk[1]), cid)
    check('checks: without the pack there is no button, and earlier check answers still count', n2.locator('[data-check]').count() == 0 and n2.evaluate('state.events') == nq and 'skill checks' in n2.inner_text('#sk-%s .detail' % msk[1]), n2.evaluate('state.events'))
    n2.close()

    # 8e. math in check questions (MathJax from the same address the math sheets use; served here from a local copy when there is one)
    MJ = os.environ.get('MATHJAX_FILE', '/tmp/mj/package/es5/tex-svg.js')
    mq = [dict(q, id='mx%02d' % n, text='A store sells pens for \\$3 each. Solve the system:\n$$2x + 3y = 12$$\n$$x - y = \\dfrac{1}{2}$$', stem='What is the value of $x$?',
               choices=[{'key': 'A', 'text': '$\\dfrac{27}{10}$', 'mistake': 'unclassified', 'note': 'Check the sign of $y$.'}, {'key': 'B', 'text': '$x = \\sqrt{9} \\cdot 2 \\le 7$ and a long line of words that has to wrap on a small phone'}, {'key': 'C', 'text': '$-3$', 'mistake': 'unclassified'}, {'key': 'D', 'text': '\\$12', 'mistake': 'unclassified'}],
               why='Add the equations: $5x = \\dfrac{27}{2}$.') for n, q in enumerate(pq[:8])]
    SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 200" onload="window.__bad = 1"><defs><marker id="ar" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6z"/></marker></defs><script>window.__bad = 2</script><line x1="20" y1="180" x2="280" y2="180" stroke="#333" marker-end="url(#ar)" onclick="window.__bad = 3"/><line id="ln" x1="40" y1="170" x2="260" y2="30" stroke="#2D6A4F" stroke-width="3"/><text x="150" y="195" font-size="12">x</text></svg>'
    mq = [dict(q, figure=SVG, figure_alt='A line rising from left to right') for q in mq]
    mq[0] = {'id': 'mxtyped', 'skill': mq[0]['skill'], 'difficulty': 'medium', 'set': 'diagnostic', 'text': 'Solve $2x = 3$.', 'stem': 'What is the value of $x$?', 'accept': ['3/2', '1.5'],
             'wrong': [{'value': '2/3', 'mistake': 'unclassified', 'note': 'That is the reciprocal: divide 3 by 2.'}], 'why': 'Divide both sides by 2.', 'figure': SVG}
    mq[1] = dict(mq[1], choices=[{'key': 'A', 'text': '$y = 2x + 1$\n$y = -x + 4$', 'mistake': 'unclassified'}] + mq[1]['choices'][1:])
    mpack = {'v': 1, 'concepts': {cid: {'questions': mq}}}
    asked = []
    def mroute(r):
        u = r.request.url
        if u.startswith(BASE) or u.startswith('data:'):
            return r.continue_()
        asked.append(u)
        if 'mathjax' in u and os.path.exists(MJ) and not os.environ.get('NO_MJ'):
            return r.fulfill(path=MJ, content_type='application/javascript')
        return r.abort()
    for width in (1100, 320):
        mc = browser.new_context(viewport={'width': width, 'height': 800}); mc.route('**/*', mroute)
        mp = mc.new_page(); mp.on('pageerror', lambda e: errors.append('math: %s' % e))
        mp.add_init_script("window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(mpack))
        mp.goto(BASE + TREE, wait_until='domcontentloaded')
        mp.evaluate("id => startCheck(id)", cid)
        mp.evaluate("state.check.qs.sort((a, b) => (b.id === 'mxtyped') - (a.id === 'mxtyped') || (b.id === 'mx01') - (a.id === 'mx01')); state.check.qs.push(state.check.qs.shift()); render();")
        fig = mp.evaluate("[document.querySelectorAll('.cq-fig svg').length, document.querySelectorAll('.cq-fig script, .cq-fig [onclick], .cq-fig [onload]').length, window.__bad || 0, document.querySelector('.cq-fig line').getAttribute('marker-end'), document.querySelector('.cq-fig svg').getBoundingClientRect().right <= document.documentElement.clientWidth, document.querySelectorAll('.cq-choice br').length]")
        check('figure %d px: the picture shows, fits, keeps its arrowhead and carries no script' % width, fig == [1, 0, 0, 'url(#ar)', True, 1], fig)
        if os.path.exists(MJ):
            mp.wait_for_function("document.querySelectorAll('#view mjx-container').length >= 4", timeout=20000)
            txt = mp.inner_text('#view')
            check('math %d px: formulas are typeset and a money amount stays a dollar sign' % width, '$3 each' in txt and '$12' in txt and '\\dfrac' not in txt and '$$' not in txt, txt[:160])
            ov = mp.evaluate("() => { var w = document.documentElement.clientWidth, bad = []; document.querySelectorAll('#view *').forEach(function(e) { var r = e.getBoundingClientRect(); if (r.width && r.right > w + 0.5 && !e.closest('mjx-container')) bad.push(e.className + ':' + Math.round(r.right)); }); return [document.documentElement.scrollWidth - w, bad.slice(0, 5)]; }")
            check('math %d px: a question with math fits' % width, ov[0] <= 0 and not ov[1], ov)
            mp.click('[data-pick=A]')
            mp.wait_for_function("document.querySelectorAll('.cq-choice mjx-container').length >= 3")
            mp.screenshot(path='/tmp/skill-tree-math-%d.png' % width, full_page=True)
            nqm = mp.evaluate('state.check.qs.length')
            for i in range(nqm - 1):
                mp.click('[data-pick=A]'); mp.click('.btn[data-cnav=next], .btn[data-cnav=finish]')
            check('typed %d px: a typed question shows a box and waits for an answer' % width, mp.locator('#cq-in').count() == 1 and mp.locator('.btn[data-cnav=finish]').is_disabled() and not mp.is_visible('.cq-choices'))
            mp.fill('#cq-in', '2/3' if width == 320 else '1.50'); mp.keyboard.press('Enter')
            mp.wait_for_function("state.check.done && document.querySelectorAll('.cq.done mjx-container').length >= 8")
            rv = mp.inner_text('#view'); last = mp.evaluate("JSON.parse(localStorage.getItem(LOGKEY)).ev.filter(e => e.q === 'diagnostic|mxtyped')[0]")
            check('typed %d px: the answer is marked and reviewed' % width, (last['ok'] == 0 and 'An accepted answer is' in rv and 'That is the reciprocal' in rv) if width == 320 else (last['ok'] == 1 and 'You entered 1.50.' in rv), last)
            nw = mp.evaluate("Array.from(document.querySelectorAll('.cq.done .nw')).filter(e => e.querySelector('mjx-container') && /[.]$/.test(e.textContent.trim())).length")
            lone = mp.evaluate("(function() { var bad = 0; document.querySelectorAll('.cq.done .nw').forEach(function(e) { if (e.getClientRects().length > 1) bad++; }); return bad; })()")
            check('math %d px: a formula stays on one line with the period after it' % width, nw >= nqm - 1 and lone == 0 and '$3 each' in rv, (nw, lone))
            check('figure %d px: the review shows each picture again' % width, mp.locator('.cq.done .cq-fig svg').count() == nqm)
            check('math %d px: the review typesets the explanation and the note' % width, '\\dfrac' not in mp.inner_text('#view'))
        mc.close()
    check('math: MathJax is asked for only when a pack holds math', any('mathjax' in u for u in asked) and not any('mathjax' in u for u in errors))
    fc = browser.new_context(viewport={'width': 800, 'height': 800}); got = []
    fc.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE) else (got.append(r.request.url), r.abort()))
    fp = fc.new_page(); fp.add_init_script("window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(mpack)); fp.goto(BASE + TREE, wait_until='domcontentloaded')
    fp.wait_for_function('MATH.failed'); fp.evaluate("id => startCheck(id)", cid)
    check('math: without MathJax the question still shows, money as a plain dollar sign', fp.evaluate("mtext('pens for \\\\$3 each, $x$.')") == 'pens for $3 each, $x$.' and len(fp.inner_text('#view')) > 80)
    f2 = fc.new_page(); f2.add_init_script("window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(pack)); n_before = len(got); f2.goto(BASE + TREE, wait_until='domcontentloaded'); f2.wait_for_timeout(300)
    check('math: a pack without math, and the public page, load no MathJax', not any('mathjax' in u for u in got[n_before:]) and f2.evaluate('MATH.want') is False)
    fc.close()

    # 8f. the free SAT/PSAT Diagnostic: a made-up saved result gives a first read
    dtags = json.load(open(os.path.join(PLAT, 'diagnostic-tags', 'sat-psat-diagnostic.json'), encoding='utf-8'))
    pagetxt = open(os.path.join(LIB, 'test-prep/sat', TREE.split('/')[-1]) if False else os.path.join(LIB, TREE), encoding='utf-8').read()
    dblob = json.loads(re.search(r'^var D = (.*);$', pagetxt, re.M).group(1))['diag']
    check('diagnostic: the page holds each question\'s skill and no answer key or choice tags', len(dblob['q']) == 50 and all(set(v) == {'s', 'd'} for v in dblob['q'].values()) and not any(q['id'] in pagetxt for q in dtags['questions']) and 'word.fits-topic-not-clue' not in json.dumps(dblob), list(dblob['q'].items())[:1])
    made_ans = []
    for i, q in enumerate(dtags['questions']):
        sec, num = q['id'].split(':')[1].split('-')
        given = '' if i in (3, 30) else ('A' if q.get('format', 'choice') == 'choice' else '12')
        made_ans.append({'q': ('RW ' if sec == 'rw' else 'Math ') + str(int(num)), 'skill': 'topic', 'given': given, 'correct': '1' if i % 3 else '0', 'sec': 40})
    sub = {'test': 'made-up', 'student': 'Test Student', 'email': 'student@example.com', 'submitted': '2026-12-20T18:00:00.000Z', 'answers': made_ans}
    dg = ctx.new_page(); dg.on('pageerror', lambda e: errors.append('diag: %s' % e))
    dg.goto(BASE + TREE, wait_until='domcontentloaded')
    dg.evaluate("s => { localStorage.clear(); localStorage.setItem(DIAG.key, s); }", json.dumps(sub))
    dg.reload(wait_until='domcontentloaded')
    ev = dg.evaluate("JSON.parse(localStorage.getItem(LOGKEY)).ev")
    check('diagnostic: 48 answered questions become first-read events dated when the test was taken, blanks are left out', len(ev) == 48 and all(e['k'] == 'd' and e['mk'] == '' and e['t'] == 1797789600000 for e in ev), (len(ev), ev[:1]))
    cnt = {}
    for q in dtags['questions']:
        cnt[q['skill']] = cnt.get(q['skill'], 0) + 1
    uniq = [(i, q) for i, q in enumerate(dtags['questions']) if cnt[q['skill']] == 1 and i not in (3, 30)]
    q0 = next(q for i, q in uniq if i % 3 == 0); q1 = next(q for i, q in uniq if i % 3)
    lv01 = dg.evaluate("ids => ids.map(i => [state.lv[i], !!state.first[i]])", [q0['skill'], q1['skill']])
    check('diagnostic: a miss shows Needs practice, a right answer Developing, both marked First read', lv01 == [[1, True], [2, True]] and dg.evaluate('Math.max.apply(null, Object.values(state.lv))') == 2, lv01)
    check('diagnostic: the summary and the skill explain the first read', 'first read from the SAT/PSAT Diagnostic' in dg.inner_text('#summary') and dg.evaluate("id => { goSkill(id); return document.querySelector('#sk-' + id + ' .detail').textContent; }", q1['skill']).count('SAT/PSAT Diagnostic') >= 2 and dg.locator('#sk-%s .chip.first' % q1['skill']).count() >= 1)
    check('diagnostic: the summary names the diagnostic and does not call it a sheet', 'correct, on the diagnostic' in dg.inner_text('#summary'), dg.inner_text('#summary')[-200:])
    check('diagnostic: no name or email is copied into the history', 'Test Student' not in dg.evaluate('localStorage.getItem(LOGKEY)') and 'example.com' not in dg.evaluate('localStorage.getItem(LOGKEY)'))
    # practice on a sheet afterwards takes the First read mark off
    dg.evaluate("""id => { var q = Object.keys(QIDX).filter(k => QIDX[k].q.s === id && QIDX[k].src.kit)[0]; if (!q) return; var log = JSON.parse(localStorage.getItem(LOGKEY)); log.ev.push({ t: Date.now(), q: q, ok: 1, mk: '', gp: '', k: 'p' }); localStorage.setItem(LOGKEY, JSON.stringify(log)); window.dispatchEvent(new Event('focus')); }""", q1['skill'])
    check('diagnostic: practice on a sheet removes the First read mark', dg.evaluate("id => !state.first[id] || !Object.keys(QIDX).some(k => QIDX[k].q.s === id && QIDX[k].src.kit)", q1['skill']))
    dg.set_viewport_size({'width': 320, 'height': 640}); dg.evaluate("render()")
    od = dg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check('diagnostic: the skill list with First read marks fits a 320 px phone', od <= 0, od)
    dg.evaluate("localStorage.clear()"); dg.close()

    # 9. hub hooks: another store, and the embedded view
    h = ctx.new_page()
    h.add_init_script("window.LCC_SKILL_TREE_STORE = { read: function(k) { return k === 'lcc-rk:sat-grammar-1-transitions:progress' ? JSON.stringify({v: 1, t: 1, s: {ans: {1: 0, 2: 1, 3: 2, 4: 3}}}) : null; } };")
    h.goto(BASE + TREE + '?embed=1', wait_until='domcontentloaded')
    check('hub store: answers come from the store the hub gives, and a store that cannot be written still works', h.evaluate('state.attempts.length') == 4 and h.evaluate('state.events') == 4)
    check('embedded view hides the page header', not h.is_visible('.header'))
    h.close()

    # 10. phone fit at 320 px, each tab, example data, a skill open
    ph = browser.new_context(viewport={'width': 320, 'height': 640})
    ph.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE) or r.request.url.startswith('data:') else r.abort())
    p = ph.new_page()
    p.on('pageerror', lambda e: errors.append('phone: %s' % e))
    p.goto(BASE + TREE, wait_until='domcontentloaded')
    p.evaluate("state.note = 'This removes the dated history kept by this page. Answers still saved on your sheets are read again as new.'; render();")
    o0 = p.evaluate("[document.documentElement.scrollWidth - document.documentElement.clientWidth]")
    check('phone 320 px: the buttons and the note at the top fit', o0[0] <= 0, o0)
    p.click('#exBtn')
    check('example: some skills are due for review and some are pointed to by a miss', p.evaluate('Object.keys(state.due).length') >= 3 and p.evaluate('Object.keys(state.flag).length') >= 3, p.evaluate('[Object.keys(state.due).length, Object.keys(state.flag).length]'))
    worst = p.evaluate("""() => { var long = D.skills.slice().sort((a, b) => b.n.length - a.n.length)[0]; goSkill(long.id); return long.id; }""")
    over = lambda: p.evaluate("""() => { var w = document.documentElement.clientWidth, bad = [];
        document.querySelectorAll('body *').forEach(function(e) { var r = e.getBoundingClientRect(); if (r.width && (r.right > w + 0.5 || r.left < -0.5)) bad.push(e.className + ':' + Math.round(r.right)); });
        return [document.documentElement.scrollWidth - w, bad.slice(0, 5)]; }""")
    p.click('.tab[data-tab=map]')
    p.evaluate("(function all(n) { state.grow[n.key] = true; n.kids.forEach(all); })(TREE); render();")
    o = over()
    check('phone 320 px: the drawn tree with every branch open (%d nodes)' % p.locator('.tnode').count(), o[0] <= 0 and not o[1], o)
    clip = p.evaluate("Array.from(document.querySelectorAll('.tlabel')).filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent).slice(0, 5)")
    check('phone 320 px: no tree label is cut off', not clip, clip)
    p.screenshot(path='/tmp/skill-tree-map-phone.png', full_page=False)
    for tab in ('tree', 'next', 'mistakes', 'how'):
        p.click('.tab[data-tab=%s]' % tab)
        o = over()
        check('phone 320 px: tab %s stays inside the screen' % tab, o[0] <= 0 and not o[1], o)
    for sec in ('rw', 'foundations'):
        p.click('.tab[data-tab=tree]'); p.click('.pill[data-sec=%s]' % sec)
        p.evaluate("document.querySelectorAll('.concept > button').forEach((b, i) => { if (i < 4) state.open[b.getAttribute('data-concept')] = true; }); render();")
        o = over()
        check('phone 320 px: section %s with topics open' % sec, o[0] <= 0 and not o[1], o)
    p.screenshot(path='/tmp/skill-tree-phone.png', full_page=False)
    p2 = ph.new_page()
    p2.on('pageerror', lambda e: errors.append('phone check: %s' % e))
    p2.add_init_script("window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(pack))
    p2.goto(BASE + TREE, wait_until='domcontentloaded')
    p2.evaluate("id => { state.tab = 'tree'; state.sec = D.skills.filter(s => s.c === id)[0].sec; state.open[id] = true; render(); }", cid)
    over2 = lambda: p2.evaluate("() => { var w = document.documentElement.clientWidth, bad = []; document.querySelectorAll('body *').forEach(function(e) { var r = e.getBoundingClientRect(); if (r.width && (r.right > w + 0.5 || r.left < -0.5)) bad.push(e.className + ':' + Math.round(r.right)); }); return [document.documentElement.scrollWidth - w, bad.slice(0, 5)]; }")
    o = over2(); check('phone 320 px: the check offer fits', o[0] <= 0 and not o[1], o)
    p2.evaluate("state.tab = 'map'; (function all(n) { state.grow[n.key] = true; n.kids.forEach(all); })(TREE); render();")
    o = over2(); clip = p2.evaluate("Array.from(document.querySelectorAll('.tlabel')).filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent).slice(0, 5)")
    check('phone 320 px: the tree with a Check button fits', o[0] <= 0 and not o[1] and not clip and p2.locator('.tcheck').count() == 1, (o, clip))
    p2.locator('.tcheck').scroll_into_view_if_needed(); p2.screenshot(path='/tmp/skill-tree-tcheck-phone.png')
    p2.evaluate("state.tab = 'tree'; render();")
    p2.click('[data-check]'); p2.click('[data-pick=D]')
    o = over2(); check('phone 320 px: a check question fits', o[0] <= 0 and not o[1], o)
    p2.screenshot(path='/tmp/skill-tree-check-phone.png', full_page=True)
    for i in range(p2.evaluate('state.check.qs.length')):
        p2.click('[data-pick=D]'); p2.click('.btn[data-cnav=next], .btn[data-cnav=finish]')
    o = over2(); check('phone 320 px: the check results fit', o[0] <= 0 and not o[1] and p2.evaluate('state.check.done'), o)
    ph.close()

    # 10b. Study Hub mode: wording for an account, and a tutor's view that saves nothing
    STOREJS = "window.__mem = {}; window.LCC_SKILL_TREE_STORE = { read: function(k) { return window.__mem[k] || null; }, write: function(k, v) { if (v == null) delete window.__mem[k]; else window.__mem[k] = v; return true; } }; window.LCC_SKILL_TREE_CHECKS = %s;" % json.dumps(pack)
    hb = ctx.new_page(); hb.on('pageerror', lambda e: errors.append('hub: %s' % e))
    hb.add_init_script(STOREJS + "window.LCC_SKILL_TREE_HUB = { v: 1, name: 'Cici', readOnly: false };")
    hb.goto(BASE + TREE + '?embed=1', wait_until='domcontentloaded')
    lead = hb.inner_text('#summary')
    check('hub: an empty tree points to skill checks and the account, not to sheets in this browser', 'Study Hub account' in lead and 'Check these skills' in lead and 'in this browser' not in lead and hb.locator('#upBtn').count() == 1, lead[:200])
    hb.evaluate("state.tab = 'how'; render();"); how = hb.inner_text('#view')
    check('hub: How this works says where the history is saved and who can see it', 'Nothing is sent anywhere' not in how and 'saved to your Study Hub account' in how and 'your tutor can see it' in how and 'follows your login' in how and 'same browser on the same device' not in how, how[:200])
    hb.evaluate("id => { state.tab = 'tree'; state.sec = D.skills.filter(s => s.c === id)[0].sec; state.open[id] = true; state.openSkill = %s; render(); }" % json.dumps(msk[0]), cid)
    det = hb.inner_text('#view')
    check('hub: a skill\'s next step is a skill check', 'Take a skill check on this topic and a level will appear here.' in det, det[:300])
    hb.click('[data-check]')
    for i in range(hb.evaluate('state.check.qs.length')):
        hb.click('[data-pick=B]'); hb.click('.btn[data-cnav=next], .btn[data-cnav=finish]')
    saved = hb.evaluate('window.__mem[LOGKEY]')
    check('hub: a finished check is written to the hub store and the summary speaks of the account', bool(saved) and 'The tree has been updated' in hb.inner_text('#view') and hb.evaluate("typeof recheck") == 'function')
    hb.click('[data-cnav=close]')
    check('hub: a filled tree keeps the account wording', 'in your Study Hub account' in hb.inner_text('#summary') and 'your SAT sheets saved in this browser' not in hb.inner_text('#summary'))
    ro = ctx.new_page(); ro.on('pageerror', lambda e: errors.append('tutor: %s' % e))
    ro.add_init_script(STOREJS + "window.__mem['lcc-skill-tree:events:v1'] = %s; window.LCC_SKILL_TREE_HUB = { v: 1, name: 'Cici', readOnly: true };" % json.dumps(saved))
    ro.goto(BASE + TREE + '?embed=1', wait_until='domcontentloaded')
    before = ro.evaluate("[window.__mem[LOGKEY], JSON.stringify(D.skills.map(s => lv(s.id)))]")
    check('tutor view: names the student, offers no file load and no clear', 'Cici: skills at a glance' in ro.inner_text('#summary') and 'Nothing you do in this view is saved' in ro.inner_text('#summary') and ro.locator('#upBtn').count() == 0 and ro.locator('#clBtn').count() == 0 and ro.locator('#dlBtn').count() == 1)
    ro.evaluate("id => { state.tab = 'tree'; state.sec = D.skills.filter(s => s.c === id)[0].sec; state.open[id] = true; render(); }", cid)
    ro.click('[data-check]')
    for i in range(ro.evaluate('state.check.qs.length')):
        ro.click('[data-pick=A]'); ro.click('.btn[data-cnav=next], .btn[data-cnav=finish]')
    after = ro.evaluate("[window.__mem[LOGKEY], JSON.stringify(D.skills.map(s => lv(s.id)))]")
    check('tutor view: a check is not saved and the tree stays as it was', 'These answers were not saved' in ro.inner_text('#view') and before == after and before[0] == saved)
    hb.close(); ro.close()
    # 10d. long branches have one more layer of groups
    gp = page_for(TREE)
    gk = gp.evaluate("""() => { state.tab = 'map'; (function all(n) { state.grow[n.key] = true; n.kids.forEach(all); })(TREE); render();
        var find = function(key) { var f = null; (function w(n) { if (n.key === key) f = n; else n.kids.forEach(w); })(TREE); return f; };
        var fs = find('cb:rw:form-structure-sense'), bd = find('cb:rw:boundaries'), nf = find('cb:math:nonlin-functions');
        var lab = function(n) { return n.kids.map(function(k) { return k.label + (k.concept ? '' : ':' + k.kids.length); }); };
        var leaves = 0; (function w(n) { if (n.concept) leaves++; n.kids.forEach(w); })(TREE);
        return [lab(fs), lab(bd), lab(nf), leaves, Object.keys(D.concepts).filter(function(c) { return D.skills.some(function(s) { return s.c === c; }); }).length, TREE.ids.length, D.skills.length, fs.ids.length, fs.kids.reduce(function(a, k) { return a + k.ids.length; }, 0)]; }""")
    check('groups: Form, Structure, and Sense has four groups after its first topic', gk[0] == ['Name the question type (every grammar question)', 'Verbs:3', 'Pronouns and Possessives:4', 'Sentence Structure:3', 'Word Forms and Choice:2'], gk[0])
    check('groups: Boundaries and Nonlinear Functions are split too', gk[1] == ['Sentence or fragment (the test behind every boundary question)', 'Between Sentences:5', 'Inside a Sentence:6'] and gk[2] == ['Quadratics:3', 'Exponentials:3', 'Other Functions:5'], gk[1:3])
    check('groups: every topic and skill is still on the tree once', gk[3] == gk[4] and gk[5] == gk[6] and gk[7] == gk[8], gk[3:])
    clipg = gp.evaluate("Array.from(document.querySelectorAll('.tlabel')).filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent).slice(0, 5)")
    check('groups: no label is cut off with every branch open', not clipg, clipg)
    gp.evaluate("state.tab = 'tree'; state.sec = 'rw'; render();")
    gt = gp.evaluate("Array.from(document.querySelectorAll('.grp-title')).map(e => e.textContent)")
    check('groups: the skill list shows the group names', gt == ['Between Sentences', 'Inside a Sentence', 'Verbs', 'Pronouns and Possessives', 'Sentence Structure', 'Word Forms and Choice'], gt)
    gp.evaluate("pickNode('con:rw:verb-tense')")
    check('groups: a grouped topic still opens in the skill list', gp.evaluate("state.tab === 'tree' && !!state.open['verb-tense'] && !!document.getElementById('con-verb-tense')"))
    gp.close()
    # 10c. one section at a time, for a hub with a Math / Reading and Writing switch
    sp = ctx.new_page(); sp.on('pageerror', lambda e: errors.append('split: %s' % e))
    sp.add_init_script(STOREJS + "window.LCC_SKILL_TREE_HUB = { v: 1, name: 'Cici', readOnly: false, section: 'rw' };")
    sp.goto(BASE + TREE + '?embed=1', wait_until='domcontentloaded')
    secs = "Array.from(document.querySelectorAll('.tnode')).map(e => e.getAttribute('data-node')).filter(k => k.indexOf('sec:') === 0)"
    nsk = sp.evaluate("[D.skills.filter(s => s.sec === 'rw').length, D.skills.filter(s => s.sec !== 'rw').length]")
    rootlab = lambda: sp.evaluate("document.querySelector('.tnode[data-node=root]').getAttribute('aria-label')")
    check('split: Reading and Writing shows only its branch on the tree, and the root counts only its skills', sp.evaluate(secs) == ['sec:rw'] and ('of %d skills' % nsk[0]) in rootlab(), (sp.evaluate(secs), rootlab()))
    sp.evaluate("state.tab = 'tree'; render();")
    check('split: the skill list shows Reading and Writing with no section buttons', sp.locator('[data-sec]').count() == 0 and sp.evaluate("state.sec") == 'rw' and sp.locator('.cb-title, .con').count() > 0)
    sp.fill('#search', 'slope'); sp.wait_for_timeout(200)
    check('split: search stays inside the section', sp.evaluate("Array.from(document.querySelectorAll('[data-skill]')).every(e => SK[e.getAttribute('data-skill')].sec === 'rw')"))
    sp.evaluate("setSection('math'); state.tab = 'map'; render();")
    check('split: Math shows Math and Foundations only', sp.evaluate(secs) == ['sec:math', 'sec:foundations'] and ('of %d skills' % nsk[1]) in rootlab(), (sp.evaluate(secs), rootlab()))
    sp.evaluate("state.tab = 'tree'; state.search = ''; render();")
    check('split: the Math skill list offers Math and Foundations', sp.evaluate("Array.from(document.querySelectorAll('[data-sec]')).map(e => e.getAttribute('data-sec'))") == ['math', 'foundations'] and sp.evaluate("state.sec") == 'math')
    check('split: the summary counts only the section', ('of %d' % nsk[1]) in sp.inner_text('#summary'), sp.inner_text('#summary')[:300])
    sp.evaluate("setHubSection(null); state.tab = 'map'; render();")
    check('split: with no section set, every branch shows again', sp.evaluate(secs) == ['sec:math', 'sec:rw', 'sec:foundations'] and ('of %d skills' % sum(nsk)) in rootlab())
    check('hub: an empty tree does not speak of sheets in its last tile', '0 sheets' not in sp.inner_text('#summary'))
    sp.close()

    # 11. every link the page can show points at a file in the library
    t = page_for(TREE)
    hrefs = t.evaluate("Object.values(D.sheets).map(s => s.h).filter(Boolean).concat(D.sources.map(s => s.h)).concat(['../../index.html'])")
    missing = sorted({x for x in hrefs if not os.path.exists(os.path.normpath(os.path.join(LIB, 'test-prep/sat', x)))})
    check('%d sheet links all exist' % len(set(hrefs)), not missing, missing)
    t.click('#exBtn')
    t.evaluate("['dom:math:' + D.cb[D.concepts[D.skills[0].c].k].d, TREE.kids[0].kids[0].kids[0].key].forEach(k => state.grow[k] = true); render();")
    t.screenshot(path='/tmp/skill-tree-map.png', full_page=True)
    clip = t.evaluate("Array.from(document.querySelectorAll('.tlabel')).filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent).slice(0, 5)")
    check('desktop: no tree label is cut off', not clip, clip)
    t.evaluate("goSkill('%s')" % worst)
    t.screenshot(path='/tmp/skill-tree-desktop.png', full_page=False)
    t.click('.tab[data-tab=next]'); t.screenshot(path='/tmp/skill-tree-next.png', full_page=False)
    t.close()
    check('no script errors on any page', not errors, errors[:5])
    browser.close()

print('%d of %d checks passed' % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
