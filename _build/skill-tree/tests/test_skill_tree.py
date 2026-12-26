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
        g.close()
        t = page_for(TREE)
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
    check('back to own answers', t.evaluate('state.attempts.length') == total_math + 6 + 2 and t.inner_text('#banner') == '', t.evaluate('state.attempts.length'))

    # 8. a sheet cleared by "Start fresh" leaves the tree
    t.evaluate("localStorage.removeItem('sat-polynomials-sheet:progress')")
    t.evaluate("window.dispatchEvent(new Event('focus'))")
    check('clearing a sheet removes its answers here', t.evaluate('state.attempts.length') == 8)
    t.close()

    # 9. hub hooks: another store, and the embedded view
    h = ctx.new_page()
    h.add_init_script("window.LCC_SKILL_TREE_STORE = { read: function(k) { return k === 'lcc-rk:sat-grammar-1-transitions:progress' ? JSON.stringify({v: 1, t: 1, s: {ans: {1: 0, 2: 1, 3: 2, 4: 3}}}) : null; } };")
    h.goto(BASE + TREE + '?embed=1', wait_until='domcontentloaded')
    check('hub store: answers come from the store the hub gives', h.evaluate('state.attempts.length') == 4)
    check('embedded view hides the page header', not h.is_visible('.header'))
    h.close()

    # 10. phone fit at 320 px, each tab, example data, a skill open
    ph = browser.new_context(viewport={'width': 320, 'height': 640})
    ph.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE) or r.request.url.startswith('data:') else r.abort())
    p = ph.new_page()
    p.on('pageerror', lambda e: errors.append('phone: %s' % e))
    p.goto(BASE + TREE, wait_until='domcontentloaded')
    p.click('#exBtn')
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
    ph.close()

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
