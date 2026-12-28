#!/usr/bin/env python3
"""Browser test: every tagged SAT verbal sheet saves every answer, and answers saved before this was built still load.

    python3 test_save_all.py PAGES_DIR [--old OLD_DIR] [--tags TAGS_DIR] [--only TEXT] [--planted]

PAGES_DIR   the folder with the sheets (test-prep/sat).
--old       a folder with the same sheets as they were before they saved every answer (for example a checkout of the commit
            before). With it, each sheet is also driven in its old form with the same taps, and the test checks that nothing a
            student sees changed and that the old sheet's saved answers load in the new one, and the new one's in the old.
            Without it, the old saved form is made from the new one (as_old below) and only loaded into the new sheet.
--tags      the folder of tag files (default ../skill-tree/data/tags). The test checks that the Nth lesson question on the
            page is the tag file's lesson-NN, which is what the Skill Tree and the Study Hub rely on. Every sheet in
            PAGES_DIR that carries the saving code is tested; one with no tag file skips only the tag checks, and a
            tagged SAT Grammar or Reading sheet without the saving code fails the run.
--only      run only the sheets whose file name holds TEXT.
--planted   break the saving code in a copy of a sheet, one way at a time, and check that this test notices each time.

Needs playwright and Chrome (CHROME=/path/to/chrome, default /usr/bin/google-chrome). README, "What a sheet saves".
"""
import glob
import json
import os
import re
import shutil
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')

JS = r"""
(function(){
  var seed = 20261227;
  Math.random = function(){ seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  var L = function(root, sel){ return Array.prototype.slice.call(root.querySelectorAll(sel)); };
  var sleep = function(ms){ return new Promise(function(r){ setTimeout(r, ms); }); };
  var own = function(lq){ return L(lq, '.lq-c').filter(function(x){ return x.closest('.lq') === lq; }); };
  var kindOf = function(b){ return b.classList.contains('exitq') ? 'exit' : b.classList.contains('twin') ? 'tw' : !b.dataset.ans ? '' : b.classList.contains('predict') ? 'lqp' : b.classList.contains('fam-step') ? 'lqf' : 'lq'; };
  var T = window.__T = {};
  T.key = function(){ return typeof RK_CFG !== 'undefined' ? RK_CFG.key : null; };
  T.raw = function(){ return localStorage.getItem(T.key()); };
  T.boxes = function(){ return L(document, '.lq, .sk'); };
  T.print = function(){
    return T.boxes().map(function(b){
      return { kind: b.classList.contains('exitq') ? 'exit' : b.classList.contains('sk') ? 'sk' : 'lq', id: b.id || '', cls: b.className,
               html: b.innerHTML.replace(/ id="(?:lq|lqp|lqf|tw)\d+"/g, '').replace(/ data-(?:pick|tries|done|fp|first)="[^"]*"/g, ''),      /* a question inside another is compared on its own */
               vals: L(b, 'input, textarea').map(function(x){ return [x.value.trim(), x.readOnly, x.disabled]; }), data: Object.assign({}, b.dataset) };
    });
  };
  T.pprint = function(){
    var a = {}; for (var n = 1; n <= NQ; n++) { var s = document.querySelector('input[name=q' + n + ']:checked'); if (s) a[n] = +s.value; }
    var sb = document.getElementById('scoreBody');
    return { ans: a, submitted: typeof submitted !== 'undefined' ? !!submitted : null, score: sb ? sb.textContent.replace(/\s+/g, ' ').trim().slice(0, 400) : '',
             flags: L(document, '.flagged').map(function(x){ return x.id; }), rule: (document.getElementById('ruleBox') || {}).value || '' };
  };
  /* one lesson question. mode 1: the answer first. 2: a miss, then the answer. 3: a miss only. 0: left alone */
  function plain(b, mode, e){
    var ch = own(b), ans = e.ans, miss = (ans + 1) % ch.length, rlq = b.classList.contains('rlq');
    e.exp = null; if (mode === 0) return;
    if (mode === 1) { ch[ans].click(); e.exp = { d: '1', f: '1', t: '1', p: String(ans), fp: String(ans) }; }
    if (mode === 2) { ch[miss].click(); ch[ans].click(); e.exp = { d: '1', f: '0', t: '2', p: String(ans), fp: String(miss) }; if (rlq) e.exp.w = String(miss); }
    if (mode === 3) { ch[miss].click(); e.exp = { d: rlq ? '' : '1', f: '0', t: '1', p: String(miss), fp: String(miss) }; if (rlq) e.exp.w = String(miss); }
  }
  async function twin(b, N, e){
    var it = L(b, '.lq-c'), pr = b.dataset.twins.split(',').map(Number), other = it.map(function(x, i){ return i; }).filter(function(i){ return pr.indexOf(i) < 0; }), m = N % 4;
    e.exp = null;
    if (m === 0) { it[pr[0]].click(); e.partial = true; return; }
    if (N % 8 === 6) {      /* a miss, then the right pair before the page has cleared the miss: three pairs are judged */
      it[pr[0]].click(); it[other[0]].click(); it[pr[1]].click(); it[other[0]].click(); await sleep(850);
      e.exp = { d: '1', f: '0', t: '3', p: '' }; e.partial = true; return;      /* the page then clears a strike of the solved pair, so what shows is not compared */
    }
    if (m === 2 || m === 3) { it[pr[0]].click(); it[other[0]].click(); await sleep(850); }
    if (m === 1 || m === 2) { it[pr[0]].click(); it[pr[1]].click(); }
    e.exp = { d: m === 3 ? '' : '1', f: m === 1 ? '1' : '0', t: m === 2 ? '2' : '1', p: '' }; if (m === 3) e.partial = true;
  }
  T.lessons = async function(){
    var exp = [], n = {}, all = T.boxes(), sums = 0;
    var boxes = L(document, '.lq').filter(function(b){ var k = kindOf(b); return k && k !== 'exit'; });
    for (var bi = 0; bi < boxes.length; bi++) {
      var b = boxes[bi], k = kindOf(b); n[k] = (n[k] || 0) + 1;
      var e = { kind: k, n: n[k], idx: all.indexOf(b), ans: b.dataset.ans === undefined ? null : parseInt(b.dataset.ans), text: b.textContent.replace(/\s+/g, ' ').trim().slice(0, 3000),
                rlq: b.classList.contains('rlq'), sumq: b.classList.contains('sumq'), exp: null };
      exp.push(e);
      if (k === 'lqf' || k === 'lqp') continue;      /* done with the predict questions below */
      if (k === 'tw') { await twin(b, e.n, e); continue; }
      var mode = e.n % 4;
      if (e.sumq) {      /* in your own words first: 1 a sentence, 2 nothing typed, 3 a sentence, 0 left alone */
        sums++; if (sums % 4 === 0) continue;
        var w = sums % 4 === 2 ? '' : 'My own sentence ' + sums + ' <b>& from $5 to $9';
        b.querySelector('.sum-in').value = '  ' + w + ' '; b.querySelector('[onclick*="sumShow"]').click();
        plain(b, mode, e); if (!e.exp) e.exp = { d: '', f: '', t: '', p: '' }; e.exp.own = w; continue;
      }
      plain(b, mode, e);
    }
    var preds = boxes.filter(function(b){ return kindOf(b) === 'lqp'; });
    var find = function(el){ var i = all.indexOf(el); return exp.filter(function(x){ return x.idx === i; })[0]; };
    for (var pi = 0; pi < preds.length; pi++) {
      var p = preds[pi], M = pi + 1, fs = p.querySelector('.fam-step'), pe = find(p);
      if (M % 4 === 0) continue;
      if (fs) plain(fs, [3, 1, 2][M % 3], find(fs));
      var word = ['so', 'However', 'zzz <i> $5 or $9', 'in addition'][M % 4];
      p.querySelector('.pred-row input').value = ' ' + word + ' '; p.querySelector('.pred-row button').click();
      if (M % 4 === 3) { pe.exp = { d: '', f: '', t: '', p: '', own: word }; continue; }
      plain(p, M % 4 === 1 ? 1 : 2, pe); pe.exp.own = word;
    }
    return exp;
  };
  /* quick items of the kit sheets, tapped the same way whatever their kind */
  T.quick = async function(){
    var out = [], all = T.boxes();
    var boxes = L(document, '.sk[id]').filter(function(b){ return !b.classList.contains('exitq'); });
    for (var j = 0; j < boxes.length; j++) {
      var b = boxes[j], mode = j % 4, rec = { id: b.id, idx: all.indexOf(b), clicks: 0, first: null }; out.push(rec);
      if (mode === 3) continue;
      var els = L(b, '[onclick]').filter(function(x){ return !/skReset|placeShow|copyRule|toggle/.test(x.getAttribute('onclick')); });
      if (mode === 2) els.reverse(); if (mode === 0) els = els.slice(0, 1);
      for (var q = 0; q < els.length; q++) {
        if (b.dataset.done === '1') break;
        els[q].click(); rec.clicks++;
        if (rec.first === null && b.dataset.pick !== undefined) rec.first = b.dataset.pick;
      }
    }
    await sleep(900);
    return out;
  };
  /* carry on with every quick item that is not finished, as a student does who comes back to a sheet */
  T.finish = async function(){
    var out = [];
    L(document, '.sk[id]').filter(function(b){ return !b.classList.contains('exitq') && b.dataset.done !== '1'; }).forEach(function(b){
      var els = L(b, '[onclick]').filter(function(x){ return !/skReset|placeShow|copyRule|toggle/.test(x.getAttribute('onclick')); }), n = 0;
      var p = b.dataset.pick === undefined ? -1 : +b.dataset.pick; if (p >= 0 && p < els.length) els.push(els.splice(p, 1)[0]);      /* the pick made before goes last, so the next pick is a different one */
      for (var q = 0; q < els.length && b.dataset.done !== '1'; q++) { els[q].click(); n++; }
      out.push({ id: b.id, clicks: n, done: b.dataset.done === '1' });
    });
    await sleep(900);
    return out;
  };
  T.exit = function(){
    return L(document, '.exitq').map(function(b, i){
      var ch = L(b, '.lq-c'), ans = parseInt(b.dataset.ans), m = (i + 1) % 3, x = (ans + 1) % ch.length, rec = { id: b.id, ans: ans, exp: null };
      if (m === 1) { ch[ans].click(); rec.exp = { d: '1', f: '1', t: '1', p: String(ans), fp: String(ans) }; }
      if (m === 2) { ch[x].click(); rec.exp = { d: '1', f: '0', t: '1', p: String(x), fp: String(x) }; }
      return rec;
    });
  };
  T.practice = function(){
    var a = {};
    for (var n = 1; n <= NQ; n++) { if (n % 5 === 0) continue; var r = L(document, 'input[name=q' + n + ']'), x = r[n % r.length]; x.click(); a[n] = +x.value; }
    var fl = document.querySelector('#q2 [onclick*="toggleFlag"]'); if (fl) fl.click();
    var rb = document.getElementById('ruleBox'); if (rb) { rb.value = 'A comma needs a job.'; rb.dispatchEvent(new Event('input', { bubbles: true })); }
    return a;
  };
  /* the two sprints of SAT Grammar 2 */
  T.sprint = async function(){
    if (typeof SPA === 'undefined' || typeof spStart !== 'function' || !document.getElementById('spItema')) return null;
    var exp = {}, wait = async function(){ for (var i = 0; i < 80 && sp.done; i++) await sleep(50); };
    spStart('a');
    for (var j = 0; j < 4; j++) {
      var k = sp.order[sp.i], truth = SPA[k][1], say = j % 2 === 0 ? truth : !truth, p = say ? '0' : '1';
      spAnswerA(say); exp['sp' + (k + 1)] = { d: '1', f: say === truth ? '1' : '0', t: '1', p: p, sh: '', c: '', fp: p };
      await wait();
    }
    /* run it again: the first sentence answered gets the other answer; its first answer must stay */
    var id0 = Object.keys(exp)[0], k0 = +id0.slice(2) - 1; spStart('a'); var at = sp.order.indexOf(k0); sp.order[at] = sp.order[0]; sp.order[0] = k0; spRender();
    var say0 = exp[id0].fp !== '0'; spAnswerA(say0); exp[id0].t = '2'; exp[id0].p = say0 ? '0' : '1'; await wait();
    spStart('b');
    for (var j3 = 0; j3 < 2; j3++) {
      var kb = sp.order[sp.i], b = SPB[kb], good = j3 === 0;
      var post = function(side, want){ spPost(side); if (sp[side] !== want) spPost(side); };
      post('L', b[1]); post('R', good ? b[2] : !b[2]);
      L(document, '.sp-mark').forEach(function(btn){ if (b[3].indexOf(btn.dataset.mark) >= 0) spPick(btn); });
      spAnswerB(); exp['spb' + (kb + 1)] = { d: '1', f: good ? '1' : '0', t: '1', p: '', sh: '', c: '' };
      if (good) await wait(); else spNext();
    }
    spStart('a');
    return exp;
  };
  T.report = function(){
    var d = rkgData(), html = rkgReportHtml(d), sum = rkgSummary(d);
    /* what a browser would show: the report without the data kept in it for import, and without the spans a math renderer skips */
    var shown = html.replace(/<script type="application\/json"[\s\S]*?<\/script>/, ''), bare = shown.replace(/<span class="mathjax_ignore tex2jax_ignore">[^<]*<\/span>/g, '');
    return { error: d.error || '', html: html.length, sum: sum.length, hasLesson: html.indexOf('Lesson questions') >= 0, raw: html.indexOf('<img src=x') >= 0 || html.indexOf('<b>&') >= 0 || html.indexOf('<i>') >= 0,
             typedShown: (shown.match(/My own sentence|zzz|onerror/g) || []).length, typedBare: (bare.match(/My own sentence|zzz|onerror/g) || []).length,
             sections: d.sections.map(function(s){ return { key: s.key, title: s.title, total: s.total, attempted: s.attempted, correct: s.correct,
               items: s.items.map(function(i){ return { label: i.label, q: i.q || '', yours: i.yours || '', correct: i.correct || '', ok: !!i.ok, answered: !!i.answered, skill: i.skill || '', mistake: i.mistake || '', own: i.own === undefined ? null : i.own, note: i.note || '' }; }) }; }) };
  };
})();
"""

# ---------------------------------------------------------------------------------------------------------------- helpers
class Tally:
    def __init__(self):
        self.ok = self.bad = 0
        self.fails = []
        self.quiet = False

    def check(self, name, cond, detail=''):
        if cond:
            self.ok += 1
        else:
            self.bad += 1
            self.fails.append(name)
            if not self.quiet:
                print('    FAIL  %s%s' % (name, ('  [%s]' % str(detail)[:300]) if detail != '' else ''))
        return bool(cond)


def tag_table(tags_dir):
    out = {}
    for path in sorted(glob.glob(os.path.join(tags_dir, '*.json'))):
        d = json.load(open(path, encoding='utf-8'))
        if isinstance(d, dict) and d.get('file') and d.get('questions'):
            out[os.path.basename(d['file'])] = d
    return out


def norm(t):
    return re.sub(r'[^a-z0-9]', '', re.sub(r'&[a-z]+;', '', t.lower()))


def as_old(state):
    """What a sheet saved before it saved every answer: the same entry without the lesson questions, the sprints,
    the first picks and the Exit Ticket's first-try mark. (With --old the test checks this against the old sheet itself.)"""
    s = json.loads(json.dumps(state))
    body = s['s']
    body.pop('sv', None)
    if 'sk' in body:
        sk = {}
        for k, o in body['sk'].items():
            if re.match(r'^(lq|lqp|lqf|tw|sp|spb)\d+$', k):
                continue
            o = dict(o)
            for f in ('fp', 'w', 'own'):
                o.pop(f, None)
            if k.startswith('exit'):
                o['f'], o['t'] = '', ''
            sk[k] = o
        body['sk'] = sk
        if not sk and 'rule' not in body:
            del body['sk']
    return s


def core(o, exit_=False):
    keys = ('d', 'p', 'sh', 'c') if exit_ else ('d', 'f', 't', 'p', 'sh', 'c', 'on')
    return {k: o.get(k) for k in keys if k in o}


def body_core(s):
    b = s['s']
    return {k: b.get(k) for k in ('ans', 'flags', 'struck', 'submitted', 'sk', 'rule', 'sv')}


def same_boxes(t, name, a, b, pick, fields=('cls', 'html', 'vals')):
    """Compare two fingerprints box by box for the boxes that pick() keeps."""
    if not t.check(name + ': same number of boxes', len(a) == len(b), '%d against %d' % (len(a), len(b))):
        return
    bad = []
    for i, (x, y) in enumerate(zip(a, b)):
        if not pick(i, x):
            continue
        for f in fields:
            if x[f] != y[f]:
                bad.append((i, x['id'], f, str(x[f])[:140], str(y[f])[:140]))
                break
    t.check(name, not bad, '%d differ; first: %s' % (len(bad), bad[0] if bad else ''))


class Session:
    def __init__(self, browser, path, key=None, state=None):
        self.ctx = browser.new_context()
        self.ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append('pageerror: ' + str(e)))
        self.page.on('console', lambda m: self.errors.append('console: ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text and 'net::ERR' not in m.text else None)
        self.page.on('dialog', lambda d: (self.errors.append('alert: ' + d.message) if d.type == 'alert' else None, d.accept()))      # the sheets ask to confirm; none shows an alert
        self.page.add_init_script(JS)
        if state is not None:      # the entry is in the browser before the sheet opens (the sheet saves as it closes, so it cannot be put in afterwards)
            self.page.add_init_script("if (!sessionStorage.getItem('__seeded')) { sessionStorage.setItem('__seeded', '1'); localStorage.setItem(%s, %s); }" % (json.dumps(key), json.dumps(state)))
        self.page.goto('file://' + os.path.abspath(path))
        self.page.wait_for_timeout(300)

    def ev(self, js):
        return self.page.evaluate(js)

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def reload(self):
        self.page.reload()
        self.page.wait_for_timeout(300)

    def saved(self):
        raw = self.ev('__T.raw()')
        return (raw, json.loads(raw)) if raw else (None, None)

    def close(self):
        self.ctx.close()


def drive(browser, path):
    """Work through one sheet from an empty browser and return everything seen on the way."""
    S = Session(browser, path)
    r = {'key': S.ev('__T.key()'), 'nq': S.ev('NQ')}
    r['lessons'] = S.ev('__T.lessons()')
    S.wait(500)
    r['raw1'], r['s1'] = S.saved()
    r['quick'] = S.ev('__T.quick()')
    r['exit'] = S.ev('__T.exit()')
    r['prac'] = S.ev('__T.practice()')
    r['sprint'] = S.ev('__T.sprint()')
    S.wait(500)
    r['raw2'], r['s2'] = S.saved()
    r['live'], r['plive'] = S.ev('__T.print()'), S.ev('__T.pprint()')
    S.reload()
    r['after'], r['pafter'] = S.ev('__T.print()'), S.ev('__T.pprint()')
    S.ev('rkgSaveNow()')
    r['raw3'], r['s3'] = S.saved()
    r['report'] = S.ev('__T.report()')
    S.ev('submitAll()')
    S.wait(500)
    r['raw4'], r['s4'] = S.saved()
    S.reload()
    r['aftersub'], r['psub'] = S.ev('__T.print()'), S.ev('__T.pprint()')
    r['errors'] = S.errors
    S.close()
    return r


def load_with(browser, path, key, state, finish=False):
    """Open a sheet in a browser that already holds a saved entry; return what shows and what is saved again.
    With finish, every quick item that is not finished is first worked to its end, as a returning student does."""
    S = Session(browser, path, key, state)
    r = {'after': S.ev('__T.print()'), 'pafter': S.ev('__T.pprint()')}
    if finish:
        r['finish'] = S.ev('__T.finish()')
    S.ev('rkgSaveNow()')
    r['raw'], r['s'] = S.saved()
    r['report'] = S.ev('__T.report()')
    r['errors'] = S.errors
    S.close()
    return r


# ------------------------------------------------------------------------------------------------------------- one sheet
def lesson_id(e):
    return '%s%d' % (e['kind'], e['n'])


def test_sheet(browser, t, name, new_path, old_path, tags):
    kit = 'lcc-save-all:begin' not in open(new_path, encoding='utf-8').read()      # a kit sheet, or one of the two hand-built ones
    N = drive(browser, new_path)
    lessons, by_idx = N['lessons'], {e['idx']: e for e in N['lessons']}
    lesson_ids = {lesson_id(e) for e in lessons}
    t.check('no page errors while working through the sheet', not N['errors'], N['errors'][:2])

    # ids on the page, against the tag file
    t.check('each lesson question has its id, in page order', all(N['live'][e['idx']]['id'] == lesson_id(e) for e in lessons),
            [(lesson_id(e), N['live'][e['idx']]['id']) for e in lessons if N['live'][e['idx']]['id'] != lesson_id(e)][:3])
    tag = tags.get(name)
    if tag is not None:      # a sheet with no tag file (SAT Words in Context: Strategy) is tested for everything but its tags
        qs = {q['id'].split(':', 1)[1]: q for q in tag['questions']}
        tl = sorted(k for k in qs if k.startswith('lesson-'))
        plain = [e for e in lessons if e['kind'] == 'lq']
        t.check('the tag file has one lesson tag for each lesson question', len(tl) == len(plain), '%d tags, %d questions' % (len(tl), len(plain)))
        bad = []
        for e in plain:
            q = qs.get('lesson-%02d' % e['n'])
            if not q:
                bad.append((e['n'], 'no tag')); continue
            if q.get('answer') and len(str(q['answer'])) == 1 and 'ABCDEF'.find(str(q['answer'])) != e['ans']:
                bad.append((e['n'], 'answer', q['answer'], e['ans']))
            pv = re.split(r'_{3,}| Choices:', re.sub(r'^[A-Za-z ]+ text: ', '', q.get('preview', '')))[0]      # the opening words of the question
            pv = norm(pv)[:24]
            if len(pv) >= 8 and pv not in norm(e['text']):
                bad.append((e['n'], 'text', q.get('preview', '')[:40], e['text'][:60]))
        t.check('lesson question N on the page is lesson-NN in the tag file (answer and words)', not bad, bad[:3])
        t.check('the tag file has one practice tag for each practice question', len([k for k in qs if k.startswith('practice-')]) == N['nq'])
        ex = len([k for k in qs if k.startswith('exit-')])
        t.check('the tag file has one exit tag for each Exit Ticket question', ex == len(N['exit']), '%d tags, %d questions' % (ex, len(N['exit'])))
        other = [k for k in qs if not re.match(r'^(lesson|practice|exit|explorer|drill)-\d+$', k)]
        qids = {q['id'] for q in N['quick']}
        t.check('every quick item in the tag file is a quick item on the page', all(k in qids for k in other), [k for k in other if k not in qids][:4])
        if N['sprint']:
            dr = [k for k in qs if k.startswith('drill-')]
            t.check('the tag file has one drill tag for each sprint sentence', len(dr) == S_count(new_path), len(dr))

    # what is saved
    for label, s in (('after the lesson questions alone', N['s1']), ('after the whole sheet', N['s2']), ('after closing and opening the sheet', N['s3'])):
        if not t.check('an entry is saved ' + label, bool(s) and s.get('v') == 1 and isinstance(s.get('s'), dict), str(s)[:80]):
            continue
        sk = s['s'].get('sk', {})
        t.check('the entry is marked sv 2 ' + label, s['s'].get('sv') == 2)
        bad = []
        for e in lessons:
            got = sk.get(lesson_id(e))
            if e['exp'] is None:
                if got is not None:
                    bad.append((lesson_id(e), 'saved though not answered', got))
            elif got is None or any(got.get(k, '') != v for k, v in e['exp'].items()) or ('fp' not in e['exp'] and 'fp' in got):
                bad.append((lesson_id(e), e['exp'], got))
        t.check('each lesson answer is saved with its first pick, tries and last pick ' + label, not bad, bad[:2])
    s2 = N['s2']['s'] if N['s2'] else {}
    sk2 = s2.get('sk', {})
    t.check('the Practice Section answers are saved as before', {int(k): v for k, v in s2.get('ans', {}).items()} == {int(k): v for k, v in N['prac'].items()})
    bad = [(x['id'], x['exp'], sk2.get(x['id'])) for x in N['exit'] if (x['exp'] is None) != (sk2.get(x['id']) is None) or (x['exp'] and any(sk2[x['id']].get(k) != v for k, v in x['exp'].items()))]
    t.check('each Exit Ticket answer is saved with a first-try mark and its pick', not bad, bad[:2])
    bad = [(q['id'], q['first'], sk2.get(q['id'])) for q in N['quick'] if q['first'] is not None and (sk2.get(q['id']) or {}).get('fp') != q['first']]
    t.check('each quick item keeps its first pick', not bad, bad[:2])
    bad = [q['id'] for q in N['quick'] if q['clicks'] == 0 and q['id'] in sk2]
    t.check('a quick item that was not touched is not saved', not bad, bad[:4])
    typed_ids = {lesson_id(e) for e in lessons if e['sumq'] or e['kind'] == 'lqp'}
    bad = [k for k, o in sk2.items() if isinstance(o, dict) and (('own' in o and k not in typed_ids) or ('w' in o and k not in lesson_ids))]
    t.check('typed words and missed choices are saved only on the questions that have them', not bad, bad[:4])
    if kit:
        t.check('some quick items were answered (the test taps them)', len([q for q in N['quick'] if q['first'] is not None]) >= 3, len(N['quick']))
    if N['sprint']:
        bad = [(k, v, sk2.get(k)) for k, v in N['sprint'].items() if sk2.get(k) != v]
        t.check('each sprint answer is saved, and a second run keeps the first answer', not bad, bad[:2])
    t.check('nothing else is saved under an unknown id', all(k in lesson_ids or k in {q['id'] for q in N['quick']} or k in {x['id'] for x in N['exit']} or k in (N['sprint'] or {}) for k in sk2),
            [k for k in sk2 if k not in lesson_ids][:5])
    if N['s2'] and N['s3']:
        t.check('saving again after closing and opening gives the same entry', body_core(N['s2']) == body_core(N['s3']),
                [k for k in body_core(N['s2']) if body_core(N['s2'])[k] != body_core(N['s3'])[k]])

    # what shows after closing and opening
    def lesson_box(i, x):
        e = by_idx.get(i)
        return e is not None and not e.get('partial')
    same_boxes(t, 'lesson questions show the same after closing and opening the sheet', N['live'], N['after'], lesson_box, ('cls', 'html', 'vals', 'data'))
    same_boxes(t, 'lesson questions show the same after the practice is scored and the sheet is opened again', N['live'], N['aftersub'], lesson_box)
    t.check('the practice answers, flag and takeaway come back', N['plive'] == N['pafter'], (N['plive'], N['pafter']))
    t.check('a scored practice comes back scored', N['psub']['submitted'] is True and N['psub']['ans'] == N['plive']['ans'] and bool(N['psub']['score']), N['psub'])
    t.check('the scored entry says submitted', bool(N['s4']) and N['s4']['s'].get('submitted') is True)

    # the results for a tutor
    rep = N['report']
    t.check('the results build without an error', not rep['error'] and rep['html'] > 1000 and rep['sum'] > 20, rep['error'])
    t.check('words a student typed are not read as markup in the results', not rep['raw'])
    typed_miss = [e for e in lessons if e['exp'] and e['exp'].get('own') and e['exp'].get('f') == '0']
    t.check('words a student typed are in the results only where a math renderer skips them', rep['typedBare'] == 0 and (rep['typedShown'] >= len(typed_miss)), (rep['typedBare'], rep['typedShown'], len(typed_miss)))
    secs = {s['key']: s for s in rep['sections']}
    counted = [e for e in lessons if e['kind'] != 'tw']
    tried = [e for e in counted if e['exp'] and e['exp'].get('t')]
    if counted:
        ls = secs.get('lesson')
        keys = [x['key'] for x in rep['sections']]
        t.check('the sections that were in the results before keep their places', keys[:3] == ['skill', 'practice', 'exit'] if kit else keys[:1] == ['practice'], keys)
        if t.check('the results list the lesson questions after them', ls is not None and keys.index('lesson') == (3 if kit else 1) and rep['hasLesson'], keys):
            want = (len(counted), len(tried), len([e for e in tried if e['exp']['f'] == '1']))
            t.check('the results count the lesson questions, the ones tried and the ones right on the first try', (ls['total'], ls['attempted'], ls['correct']) == want, ((ls['total'], ls['attempted'], ls['correct']), want))
            t.check('each lesson question tried shows the choice picked first', all(bool(i['yours']) == i['answered'] for i in ls['items']) and all(i['correct'] for i in ls['items']))
            t.check('a first try that was right shows the answer as the pick', all(i['yours'] == i['correct'] for i in ls['items'] if i['ok']) and all(i['yours'] != i['correct'] for i in ls['items'] if i['answered'] and not i['ok']))
            if any(e['rlq'] for e in lessons):
                t.check('reading lesson questions carry their skill', all(i['skill'] for i in ls['items']))
                t.check('a reading lesson miss names how the choice missed', any(i['mistake'] for i in ls['items'] if i['answered'] and not i['ok']))
                owns = [e for e in lessons if e['exp'] and e['exp'].get('own')]
                t.check('a sentence typed first is in the results', len([i for i in ls['items'] if i['own']]) == len(owns), (len([i for i in ls['items'] if i['own']]), len(owns)))
    tw = [e for e in lessons if e['kind'] == 'tw']
    if tw:
        s = secs.get('twins')
        t.check('the results count the twins drills', s is not None and (s['total'], s['attempted'], s['correct']) == (len(tw), len([e for e in tw if e['exp']]), len([e for e in tw if e['exp'] and e['exp']['f'] == '1'])), s and (s['total'], s['attempted'], s['correct']))
    if N['sprint']:
        s = secs.get('sprint')
        a = [k for k in N['sprint'] if not k.startswith('spb')]
        t.check('the results count the sprint sentences', s is not None and s['attempted'] == len(a) and s['correct'] == len([k for k in a if N['sprint'][k]['f'] == '1']), s and (s['total'], s['attempted'], s['correct']))
        s = secs.get('sprintb')
        t.check('the results count the marks sprint', s is not None and s['attempted'] == len(N['sprint']) - len(a))
    for key in ('practice', 'skill', 'exit'):
        if key in secs or (kit and key != 'practice'):
            t.check('the %s section is still in the results' % key, key in secs, list(secs))

    # answers saved before this was built
    old_state = as_old(N['s2'])
    if old_path:
        O = drive(browser, old_path)
        t.check('old sheet: no page errors', not O['errors'], O['errors'][:2])
        t.check('old and new sheet: the same lesson questions', [(e['kind'], e['n'], e['ans']) for e in O['lessons']] == [(e['kind'], e['n'], e['ans']) for e in lessons])
        same_boxes(t, 'while working, every question shows the same as on the old sheet', O['live'], N['live'], lambda i, x: True)
        same_boxes(t, 'after closing and opening, quick items and the Exit Ticket show the same as on the old sheet', O['after'], N['after'], lambda i, x: x['kind'] != 'lq')
        t.check('the practice comes back the same as on the old sheet', O['pafter'] == N['pafter'] and O['psub'] == N['psub'], (O['psub'], N['psub']))
        osk = (O['s2'] or {}).get('s', {}).get('sk', {})
        bad = [(k, o, sk2.get(k)) for k, o in osk.items() if k not in sk2 or core(o, k.startswith('exit')) != core(sk2[k], k.startswith('exit'))]
        t.check('every entry the old sheet saves is saved the same by the new sheet', not bad, bad[:2])
        t.check('the new sheet adds only lesson questions and sprints', all(k in osk or k in lesson_ids or k in (N['sprint'] or {}) for k in sk2), [k for k in sk2 if k not in osk and k not in lesson_ids][:4])
        t.check('the old form made by this test is what the old sheet saves', O['s2'] is not None and body_core(as_old(N['s2'])) == body_core(O['s2']),
                [k for k in body_core(O['s2']) if body_core(as_old(N['s2']))[k] != body_core(O['s2'])[k]] if O['s2'] else 'nothing saved')
        if O['s2']:
            old_state = O['s2']
        # the new entry in the old sheet (a student whose browser still has the old page)
        B = load_with(browser, old_path, N['key'], N['raw2'])
        t.check('new entry in the old sheet: no page errors', not B['errors'], B['errors'][:2])
        same_boxes(t, 'new entry in the old sheet: quick items and the Exit Ticket come back', O['after'], B['after'], lambda i, x: x['kind'] != 'lq')
        t.check('new entry in the old sheet: the practice comes back', B['pafter'] == O['pafter'])
        C = load_with(browser, new_path, N['key'], O['raw4'])
        t.check('old scored entry in the new sheet: comes back scored, with the same score line', C['pafter'] == O['psub'] and not C['errors'], (C['pafter'], C['errors'][:1]))
    A = load_with(browser, new_path, N['key'], json.dumps(old_state))
    t.check('old entry in the new sheet: no page errors', not A['errors'], A['errors'][:2])
    same_boxes(t, 'old entry in the new sheet: quick items and the Exit Ticket show as they did', N['after'], A['after'], lambda i, x: x['kind'] != 'lq', ('cls', 'html', 'vals'))
    t.check('old entry in the new sheet: the practice comes back', A['pafter'] == N['pafter'], (A['pafter'], N['pafter']))
    t.check('old entry in the new sheet: no lesson question shows an answer', all(not a['data'].get('pick') and not a['data'].get('tries') for i, a in enumerate(A['after']) if i in by_idx))
    if t.check('old entry in the new sheet: saved again', bool(A['s'])):
        ask, osk = A['s']['s'].get('sk', {}), old_state['s'].get('sk', {})
        t.check('old entry in the new sheet: the practice answers are kept', A['s']['s'].get('ans') == old_state['s'].get('ans') and A['s']['s'].get('flags') == old_state['s'].get('flags') and A['s']['s'].get('rule') == old_state['s'].get('rule'))
        bad = [(k, o, ask.get(k)) for k, o in osk.items() if k not in ask or core(o, k.startswith('exit')) != core(ask[k], k.startswith('exit'))]
        t.check('old entry in the new sheet: every quick item and Exit Ticket answer is kept', not bad and set(ask) == set(osk), bad[:2] or sorted(set(ask) ^ set(osk))[:4])
        ans = {x['id']: x['ans'] for x in N['exit']}
        bad = [(k, o) for k, o in ask.items() if k in ans and o.get('d') == '1' and not (o.get('f') == ('1' if o.get('p') == str(ans[k]) else '0') and o.get('fp') == o.get('p') and o.get('t') == '1')]
        t.check('old entry in the new sheet: Exit Ticket answers gain the first-try mark', not bad, bad[:2])
        bad = [(k, o) for k, o in ask.items() if k not in ans and o.get('f') == '1' and o.get('t') == '1' and o.get('p', '') != '' and o.get('fp') != o.get('p')]
        t.check('old entry in the new sheet: an item right on its first try gets that pick as its first pick', not bad, bad[:2])
        # the same answers as the new sheet would have saved for those items
        bad = [(k, ask[k], sk2[k]) for k in ask if k in sk2 and 'fp' in ask[k] and ask[k].get('fp') != sk2[k].get('fp')]
        t.check('old entry in the new sheet: a first pick filled in is the true first pick', not bad, bad[:2])

    # a student comes back to an old entry and carries on: a first pick saved later must be the true first pick, or none
    multi = [q['id'] for q in N['quick'] if q['id'] in sk2 and sk2[q['id']].get('t', '') not in ('', '1') and sk2[q['id']].get('fp', '') != '' and sk2[q['id']].get('p', '') != '']
    back = json.loads(json.dumps(old_state))
    one = many = None
    if len(multi) >= 1:      # one try made on the old sheet, not finished: the pick saved is the first pick
        one = multi[0]; back['s']['sk'][one] = {'d': '', 'f': '', 't': '1', 'p': sk2[one]['fp'], 'sh': '', 'c': ''}
    if len(multi) >= 2:      # two tries made on the old sheet, not finished: the first pick is not known
        many = multi[1]; back['s']['sk'][many] = {'d': '', 'f': '', 't': '2', 'p': sk2[many]['fp'], 'sh': '', 'c': ''}
    R = load_with(browser, new_path, N['key'], json.dumps(back), finish=True)
    rsk = (R['s'] or {}).get('s', {}).get('sk', {})
    t.check('old entry, then carrying on: no page errors', not R['errors'] and bool(R['s']), R['errors'][:2])
    osk0 = old_state['s'].get('sk', {})
    bad = [(k, rsk[k], sk2[k]) for k in rsk if k in sk2 and k not in (one, many) and osk0.get(k, {}).get('t') and 'fp' in rsk[k] and rsk[k]['fp'] != sk2[k].get('fp')]
    t.check('old entry, then carrying on: no later pick is saved as a first pick', not bad, bad[:2])
    if one:
        t.check('old entry with one try, then carrying on: the first pick is the old pick', rsk.get(one, {}).get('fp') == sk2[one]['fp'], (one, rsk.get(one)))
    if many:
        t.check('old entry with two tries, then carrying on: no first pick is made up', 'fp' not in rsk.get(many, {'fp': 0}) and int(rsk[many].get('t') or 0) >= 2, (many, rsk.get(many)))

    # an entry with odd things in it must not stop the sheet
    junk = json.loads(json.dumps(N['s2']))
    junk['s']['sk'].update({'lq999': {'d': '1', 'p': '2'}, 'nosuch': 5, 'lq1': None, 'lq2': 'x', 'lq3': {'d': '1', 'p': '77', 'fp': '-4', 't': 'many'}, 'tw1': {'d': '1'}, 'sp9999': {'d': '1'}, 'lqp1': {'own': '<img src=x onerror=alert(1)>'}})
    evil = '<img src=x onerror=alert(1)>'
    for e in lessons:      # typed words that look like markup, on every question that takes typed words
        if e['sumq']:
            junk['s']['sk'][lesson_id(e)] = {'d': '', 'f': '', 't': '', 'p': '', 'sh': '', 'c': '', 'own': evil}
        if e['kind'] == 'lqp' and e['n'] == 2:
            junk['s']['sk']['lqf2'] = {'d': '1', 'f': '1', 't': '1', 'p': '0', 'sh': '', 'c': '', 'fp': '0'}
            junk['s']['sk']['lqp2'] = {'d': '1', 'f': '0', 't': '1', 'p': '0', 'sh': '', 'c': '', 'fp': '0', 'own': evil}
    broken = {'lq1', 'lq2', 'lq3', 'tw1', 'lqp1', 'lqf2', 'lqp2'} | {lesson_id(e) for e in lessons if e['sumq']}      # the records this test has spoiled
    for q in [q for q in N['quick'] if q['id'] in sk2][:2] + [x for x in N['exit'] if x['id'] in sk2][:1]:      # a pick that is no choice, on a quick item and an Exit Ticket question
        junk['s']['sk'][q['id']] = {'d': '1', 'f': '0', 't': '1', 'p': '77', 'sh': '', 'c': '', 'on': 'x'}
        broken.add(q['id'])
    J = load_with(browser, new_path, N['key'], json.dumps(junk))
    t.check('an entry with unknown ids and broken values does not stop the sheet', not J['errors'] and J['pafter']['ans'] == N['pafter']['ans'] and not J['report']['error'], (J['errors'][:2], J['report']['error']))
    jsk = (J['s'] or {}).get('s', {}).get('sk', {})
    bad = [(k, o, jsk.get(k)) for k, o in sk2.items() if k not in broken and jsk.get(k) != o]
    t.check('a broken record does not take the records after it, or the takeaway, with it', not bad and bool(J['s']) and J['s']['s'].get('rule') == s2.get('rule'), bad[:2])
    t.check('a record with a pick that is no choice is left out', all(k not in jsk or jsk[k].get('p') != '77' for k in broken), [k for k in broken if k in jsk and jsk[k].get('p') == '77'][:3])
    t.check('typed words that look like markup stay words, on the sheet and in the results', not J['report']['raw'] and not any('onerror' in re.sub(r'&lt;img[^<]*', '', a['html']) for a in J['after']),
            [a['id'] for a in J['after'] if 'onerror' in re.sub(r'&lt;img[^<]*', '', a['html'])][:3])
    return N


def S_count(path):
    m = re.search(r'var SPA = (\[\[.*?\]\]), SPB = ', open(path, encoding='utf-8').read(), re.S)
    return len(json.loads(m.group(1))) if m else -1


# ------------------------------------------------------------------------------------------------------- planted errors
# The results kit itself saves 350 ms after any tap on a choice or a button, so taking the save call out of a pick is not
# a planted error: the answer is still saved. The sprint's S and F keys are the one place where only the call in page_save.js saves.
PLANTED = [
    # (name, the sheets it applies to: 'kit', 'lift', 'read', 'tree', 'page', text to find, text to put)
    ('the first pick is overwritten by the last pick', 'kit', "if (lq.dataset.fp === undefined) { lq.dataset.fp = lq.dataset.pick;", "if (true) { lq.dataset.fp = lq.dataset.pick;"),
    ('lesson ids start at 2', 'kit', "n++; if (!b.id) b.id = 'lq' + n;", "n++; if (!b.id) b.id = 'lq' + (n + 1);"),
    ('the entry is not marked sv 2', 'kit', "s.sv = 2;", "s.sv = 1;"),
    ('lesson questions are left out of the saved entry', 'kit', "skList(document, '.sk[id], .lq[id]')", "skList(document, '.sk[id]')"),
    ('a lesson answer is not drawn again on opening', 'kit', "else if (box.classList.contains('lq')) lqPaint(box);", ""),
    ('the first pick is not put back on opening', 'kit', "if (has(o.fp) && choice(o.fp)) b.dataset.fp = o.fp;", "if (false) b.dataset.fp = o.fp;"),
    ('lesson questions are left out of the results', 'kit', ".concat([exit]).concat(litems.length ? [lesson] : []);", ".concat([exit]);"),
    ('lesson questions go first in the results and move the other sections', 'kit', "c.sections = [skill].concat(c.sections || []).concat([exit]).concat(litems.length ? [lesson] : []);", "c.sections = (litems.length ? [lesson] : []).concat([skill]).concat(c.sections || []).concat([exit]);"),
    ('the Exit Ticket saves no first-try mark', 'kit', "lq.dataset.tries = '1'; lq.dataset.first = (+lq.dataset.pick === +lq.dataset.ans) ? '1' : '0'; exitPaint(lq);", "exitPaint(lq);"),
    ('an old Exit Ticket answer is not given its first-try mark on opening', 'kit', "if (b.classList.contains('exitq') && o.d === '1' && o.p !== '' && o.f === '') {", "if (false) {"),
    ('an old item tried more than once takes a later pick as its first pick', 'lift', "else if (+o.t > 1) b.dataset.fp = '';", ""),
    ('an old item tried once loses its first pick when the student carries on', 'lift', "else if (has(o.p) && (+o.t === 1 || (o.d === '1'", "else if (has(o.p) && (false || (o.d === '1'"),
    ('one record that cannot be read stops the records after it', 'kit', "} catch (e) { try { skClear(b); } catch (e2) {} }", "} finally {}"),
    ('a lesson record with a pick that is no choice is drawn anyway', 'kit', "if (has(o.p) && !choice(o.p)) return;", ""),
    ('an old one-try answer is not given its first pick on opening', 'kit', "else if (has(o.p) && (+o.t === 1 || (o.d === '1' && (b.classList.contains('exitq') || b.classList.contains('jumpq') || b.classList.contains('pairq') || o.f === '1')))) b.dataset.fp = o.p;", ""),
    ('reading: a miss is forgotten', 'read', "lq.dataset.miss = (lq.dataset.miss || '') + i;", "lq.dataset.miss = '';"),
    ('reading: the sentence typed first is not kept', 'read', "lq.dataset.typed = lq.querySelector('.sum-in').value.trim(); sumPaint(lq); skSave();", "lq.dataset.typed = ''; sumPaint(lq); skSave();"),
    ('reading: the sentence typed first is not put back on opening', 'read', "if (o.own !== undefined && b.classList.contains('sumq')) b.dataset.typed = o.own;", ""),
    ('a tree item saves its owner phrase as typed words', 'tree', "typed = b.classList.contains('sumq') ? b.dataset.typed : undefined;", "typed = b.dataset.own;"),
    ('reading: the first pick follows the last pick', 'read', "if (lq.dataset.fp === undefined) { lq.dataset.fp = i;", "if (true) { lq.dataset.fp = i;"),
    ('hand-built: the first pick follows the last pick', 'page', "if (lq.dataset.fp === undefined) { lq.dataset.fp = i;", "if (true) { lq.dataset.fp = i;"),
    ('hand-built: answers are not put back on opening', 'page', "if (b.classList.contains('predict')) later.push(id); else safe(b, o);", "if (b.classList.contains('predict')) later.push(id);"),
    ('hand-built: putting answers back counts as new tries', 'page', "if (quiet || !lq || !lq.id || !lq.dataset.ans) return;", "if (!lq || !lq.id || !lq.dataset.ans) return;"),
    ('hand-built: the practice answers are dropped from the entry', 'page', "var s = snap0(); s.sv = 2; s.sk = {};", "var s = snap0(); s.sv = 2; s.sk = {}; s.ans = {};"),
    ('hand-built: the old restore is skipped', 'page', "rest0(s);\n      var sk = (s && s.sk) || {}, later = [];", "var sk = (s && s.sk) || {}, later = [];"),
    ('hand-built: ids share one count', 'page', "n[k] = (n[k] || 0) + 1; if (!b.id) b.id = k + n[k];", "n.x = (n.x || 0) + 1; if (!b.id) b.id = k + n.x;"),
    ('hand-built: a second sprint run replaces the first answer', 'page', "if (o.fp === undefined) o.fp = o.p; }", "o.fp = o.p; }"),
    ('hand-built: a sprint answer from the keyboard is not saved', 'page', "      save(); return r;\n    };\n  }\n  wrapSprint(", "      return r;\n    };\n  }\n  wrapSprint("),
    ('hand-built: typed words go into the results as markup', 'page', "<span class=\"mathjax_ignore tex2jax_ignore\">' + esc(b.dataset.pred) + '</span>'", "<span class=\"mathjax_ignore tex2jax_ignore\">' + b.dataset.pred + '</span>'"),
    ('hand-built: typed words can be read as math in the results', 'page', "<span class=\"mathjax_ignore tex2jax_ignore\">' + esc(b.dataset.pred) + '</span>'", "<span>' + esc(b.dataset.pred) + '</span>'"),
    ('hand-built: a fast twins solve is not saved', 'page', "if (quiet || was || !d.id || list(d, '.tstruck').length < 2) return;", "if (quiet || was || !d.id || list(d, '.tstruck').length !== 2 || d.dataset.tries) return;"),
    ('reading: typed words go into the results as markup', 'read', "<span class=\"mathjax_ignore tex2jax_ignore\">' + skEsc(lq.dataset.typed) + '</span> '", "<span class=\"mathjax_ignore tex2jax_ignore\">' + lq.dataset.typed + '</span> '"),
    ('reading: typed words can be read as math in the results', 'read', "<span class=\"mathjax_ignore tex2jax_ignore\">' + skEsc(lq.dataset.typed) + '</span> '", "<span>' + skEsc(lq.dataset.typed) + '</span> '"),
    # Not planted: taking the one-record guard (safe) off page_save.js. The checks on what a record may hold stop every
    # broken record this test can make before it can stop the others, so the page behaves the same with or without it.
    ('hand-built: the sprint is not saved', 'page', "if (mode === 'a') { o.p = a ? '0' : '1';", "if (mode === 'a') { delete REC[id]; o.p = a ? '0' : '1';"),
]


def planted(browser, pages, old, tags, only):
    kinds = {'kit': 'SAT-Grammar-4-', 'lift': 'SAT-Grammar-3-', 'read': 'SAT-Reading-3-', 'tree': 'SAT-Grammar-6-', 'page': None}
    tmp = tempfile.mkdtemp(prefix='planted-save-')
    caught = missed = 0
    for name, kind, find, put in PLANTED:
        targets = ['SAT-Grammar-1-', 'SAT-Grammar-2-'] if kind == 'page' else [kinds[kind]]
        if kind == 'page' and ('typed words' in name or 'twins' in name):
            targets = ['SAT-Grammar-1-']
        if kind == 'page' and ('sprint' in name):
            targets = ['SAT-Grammar-2-']
        hit = False
        for pre in targets:
            src = glob.glob(os.path.join(pages, pre + '*.html'))[0]
            base = os.path.basename(src)
            if only and only not in base:
                continue
            text = open(src, encoding='utf-8').read()
            if find not in text:
                print('  NOT APPLIED  %s (%s): the text to change is not on the page' % (name, base)); missed += 1; hit = True
                continue
            dst = os.path.join(tmp, base)
            open(dst, 'w', encoding='utf-8').write(text.replace(find, put))
            t = Tally(); t.quiet = True
            try:
                test_sheet(browser, t, base, dst, os.path.join(old, base) if old else None, tags)
            except Exception as e:      # a broken page may stop the driver, which counts as noticed
                t.check('the driver ran', False, e)
            hit = True
            if t.bad:
                caught += 1
                print('  caught  %-62s %-16s %d checks failed, e.g. %s' % (name, base[:15], t.bad, t.fails[0][:70]))
            else:
                missed += 1
                print('  MISSED  %s (%s)' % (name, base))
        if not hit:
            print('  skipped %s' % name)
    shutil.rmtree(tmp, ignore_errors=True)
    print('planted errors: %d caught, %d missed' % (caught, missed))
    return missed


def main(argv):
    opts = {'--old': None, '--tags': os.path.join(HERE, '..', 'skill-tree', 'data', 'tags'), '--only': None}
    flags, args, i = set(), [], 0
    while i < len(argv):
        if argv[i] in opts:
            opts[argv[i]] = argv[i + 1]; i += 2
        elif argv[i].startswith('--'):
            flags.add(argv[i]); i += 1
        else:
            args.append(argv[i]); i += 1
    if len(args) != 1:
        sys.exit(__doc__)
    pages, tags = args[0], tag_table(opts['--tags'])
    # every sheet in the folder that carries the saving code: the kit's (lqIds) or the hand-built sheets' (lcc-save-all)
    names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(pages, '*.html'))
                   if re.search(r'function lqIds\(|lcc-save-all:begin', open(f, encoding='utf-8').read()))
    missing = sorted(n for n in tags if re.match(r'^SAT-(Grammar|Reading)-', n) and n not in names)
    if missing:
        print('TAGGED SHEETS THAT DO NOT SAVE EVERY ANSWER: ' + ', '.join(missing))
    if opts['--only']:
        names = [n for n in names if opts['--only'] in n]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        if '--planted' in flags:
            missed = planted(browser, pages, opts['--old'], tags, opts['--only'])
            browser.close()
            return 1 if missed else 0
        total = Tally()
        for name in names:
            t = Tally()
            print(name)
            try:
                N = test_sheet(browser, t, name, os.path.join(pages, name), os.path.join(opts['--old'], name) if opts['--old'] else None, tags)
                extra = '%d lesson questions, %d quick items, %d exit, %d practice' % (len(N['lessons']), len(N['quick']), len(N['exit']), N['nq'])
            except Exception as e:
                t.check('the test ran to the end', False, repr(e)); extra = ''
            print('  %d of %d checks passed  (%s)' % (t.ok, t.ok + t.bad, extra))
            total.ok += t.ok; total.bad += t.bad
        browser.close()
    print('%d sheets, %d of %d checks passed' % (len(names), total.ok, total.ok + total.bad))
    return 1 if total.bad or not names or missing else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
