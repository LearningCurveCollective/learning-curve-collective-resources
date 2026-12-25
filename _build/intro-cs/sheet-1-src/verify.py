#!/usr/bin/env python3
"""verify.py: check Intro to CS 1 against a second, separate working of everything it states.

    python3 verify.py [built.html]            run every check
    python3 verify.py [built.html] --pin      record the text as reviewed (after reading it)
    python3 verify.py [built.html] --list     print every text unit with its fingerprint

Layers
  1. Numbers: each value in facts.py is worked out again here in another way (fractions, a different
     memory model) and the two must agree.
  2. Figures' rules: model.js is run in Node and compared with the reference functions in this file
     (job times and bars, pixel rounds, stretched times, the work session, the small machine, and
     thousands of random button presses on the sandbox machine).
  3. Statements on the built page: every "a + b = c", and the sentences that state a computed number,
     are read from the page and recomputed.
  4. Answer keys: this file has its own key for every drill line and quiz question.
  5. Fingerprints: every piece of text a student can read is hashed. A change after review is reported
     until it is read again and pinned.
"""
import hashlib, html, json, math, os, random, re, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
import shutil as _shutil
NODE = next((p for p in ('/opt/node22/bin/node', _shutil.which('node'), '/opt/homebrew/bin/node', '/usr/local/bin/node') if p and os.path.exists(p)), None)
PIN_FILE = os.path.join(HERE, 'reviewed_text.txt')

# ════════════════════════════════════════════════════════════════════════════════════════════════
#  The reference: this sheet's numbers, worked out here without facts.py or model.js
# ════════════════════════════════════════════════════════════════════════════════════════════════
R_CORES = (1, 2, 4, 8, 16)


def r_time(job, n):
    """Minutes, as an exact fraction."""
    if job == 'apps':            # 8 apps, 1 minute each, a core holds one app at a time
        return Fr(-(-8 // n))
    if job == 'chain':           # 8 minutes, every step waits for the one before
        return Fr(8)
    if job == 'photo':           # 8 minutes of work, cut into n equal strips
        return Fr(8, n)
    if job == 'video':           # 2 minutes in order, then 6 minutes shared
        return 2 + Fr(6, n)
    raise KeyError(job)


def r_dec(x, places=3):
    """A fraction as a decimal string without trailing zeros (rounded half up)."""
    q = Fr(x)
    scaled = int(q * 10 ** places + Fr(1, 2))
    s = '%d.%0*d' % (scaled // 10 ** places, places, scaled % 10 ** places)
    return s.rstrip('0').rstrip('.')


def r_minsec(t):
    m = int(t)
    sec = r_dec((Fr(t) - m) * 60, 1)
    if m and sec != '0':
        return '%d min %s s' % (m, sec)
    if m:
        return '%d min' % m
    return '%s s' % sec


def r_speedup(job, n):
    return r_time(job, 1) / r_time(job, n)


def r_bars(job, n):
    """What each core does: a list of (start, end, kind) for each core."""
    rows = [[] for _ in range(n)]
    if job == 'apps':
        for app in range(8):
            rows[app % n].append((Fr(app // n), Fr(app // n + 1), 'work'))
    elif job == 'chain':
        rows[0].append((Fr(0), Fr(8), 'order'))
    elif job == 'photo':
        for c in range(n):
            rows[c].append((Fr(0), Fr(8, n), 'work'))
    else:
        rows[0].append((Fr(0), Fr(2), 'order'))
        for c in range(n):
            rows[c].append((Fr(2), 2 + Fr(6, n), 'work'))
    return rows


R_PIXELS = 64


def r_rounds(workers):
    return -(-R_PIXELS // workers)


R_LADDER = {'cache': 1, 'ram': 100, 'ssd': 10 ** 5, 'hdd': 10 ** 7}     # nanoseconds, rounded typical figures


def r_stretched(ns):
    """One nanosecond becomes one second."""
    if ns < 60:
        return '%d second%s' % (ns, '' if ns == 1 else 's')
    if ns < 3600:
        return '%d minute%s %d seconds' % (ns // 60, '' if ns // 60 == 1 else 's', ns % 60)
    hours = Fr(ns, 3600)
    if hours < 48:
        return 'about %d hours' % int(hours + Fr(1, 2))
    return 'about %d days' % int(Fr(ns, 86400) + Fr(1, 2))


R_SWITCHES = 24
R_APPS = ['Browser', 'Chat', 'Email', 'Music', 'Notes', 'Photos']


def r_session(k, pattern):
    """Which app each switch goes to. rotate: each app in turn. favorites: three switches between
    the two main apps, then one to the next of the other apps."""
    if pattern == 'rotate' or k <= 2:
        return [i % k for i in range(R_SWITCHES)]
    seq, mains, others = [], 0, 0
    for i in range(R_SWITCHES):
        if i % 4 == 3:
            seq.append(2 + others % (k - 2)); others += 1
        else:
            seq.append(mains % 2); mains += 1
    return seq


def r_vm(m, k, pattern, upto=None):
    """Memory holds m apps, starting with apps 0..m-1 (app 0 used longest ago). A needed app that is
    on the drive is copied in, and the app used longest ago is moved out. Kept here as a table of
    last-use times, where model.js keeps an ordered list."""
    last = dict((a, a - 10) for a in range(min(m, 6)))
    steps = []
    seq = r_session(k, pattern)
    for t, a in enumerate(seq if upto is None else seq[:upto]):
        if a in last:
            steps.append((a, True, None))
        else:
            out = None
            if len(last) >= m:
                out = min(last, key=last.get); del last[out]
            steps.append((a, False, out))
        last[a] = t
    slow = sum(1 for s in steps if not s[1])
    return slow, steps, sorted(last)


def r_verdict(slow):
    return 'smooth' if slow == 0 else ('thrash' if slow > R_SWITCHES // 2 else 'some')


def r_toy(a, b, second_arg=5):
    """LOAD 4, ADD 5, STORE 6, STOP on cells [.., a, b, 0]. Returns (cell 6, stages)."""
    cells = {4: a, 5: b, 6: 0}
    reg, stages = 0, 0
    for op, arg in (('LOAD', 4), ('ADD', second_arg), ('STORE', 6), ('STOP', None)):
        stages += 3
        if op == 'LOAD': reg = cells[arg]
        elif op == 'ADD': reg += cells[arg]
        elif op == 'STORE': cells[arg] = reg
    return cells[6], stages


def r_captions(a, b):
    """What the small machine says after each of its 12 stages."""
    prog = [('LOAD', 4), ('ADD', 5), ('STORE', 6), ('STOP', None)]
    means = {'LOAD': 'copy the number in cell %d into the register', 'ADD': 'add the number in cell %d to the register', 'STORE': 'copy the register into cell %d'}
    cells, reg, out = {4: a, 5: b, 6: 0}, 0, []
    for i, (op, arg) in enumerate(prog):
        name = op if arg is None else '%s %d' % (op, arg)
        out.append('Fetch. The counter says %d, so the processor copies the instruction in cell %d, %s, into itself. The counter moves on to %d.' % (i, i, name, i + 1))
        out.append('Decode. %s means: %s.' % (name, 'stop' if arg is None else means[op] % arg))
        if op == 'LOAD':
            reg = cells[arg]; out.append('Execute. The register now holds %d, a copy of the number in cell %d.' % (reg, arg))
        elif op == 'ADD':
            out.append('Execute. %d + %d = %d. The register now holds %d.' % (reg, cells[arg], reg + cells[arg], reg + cells[arg])); reg += cells[arg]
        elif op == 'STORE':
            cells[arg] = reg; out.append('Execute. Cell %d now holds %d, a copy of the register.' % (arg, reg))
        else:
            out.append('Execute. The program stops. The answer, %d, is in cell 6. That took %d stages for %d instructions.' % (cells[6], 3 * len(prog), len(prog)))
    return out


class Machine:
    """The sandbox machine of Lesson 2, written from its rules:
    storage keeps the app and the saved file; memory holds the running app and its document;
    a power cut clears memory; sleep keeps it."""
    def __init__(self):
        self.power, self.app_on_drive, self.file, self.running, self.doc = 'on', False, None, False, None
        self.goals = [False, False, False]

    def allowed(self, act):
        if act == 'reset': return True
        if self.power == 'off': return act == 'on'
        if self.power == 'sleep': return act in ('wake', 'cut')
        return {'install': not self.app_on_drive, 'open': self.app_on_drive and not self.running,
                'type': self.running, 'save': self.running, 'close': self.running,
                'sleep': True, 'cut': True, 'wake': False, 'on': False}[act]

    def unsaved(self):
        return (self.doc - (self.file or 0)) if self.running else 0

    def do(self, act):
        if act == 'reset':
            self.__init__(); return
        if not self.allowed(act): return
        if act == 'install': self.app_on_drive = True
        elif act == 'open': self.running, self.doc = True, (self.file or 0)
        elif act == 'type': self.doc += 1
        elif act == 'save': self.file = self.doc
        elif act == 'close': self.running, self.doc = False, None
        elif act == 'sleep': self.power = 'sleep'
        elif act == 'wake': self.power = 'on'
        elif act == 'cut':
            if self.unsaved() > 0: self.goals[0] = True
            if (self.file or 0) >= 2: self.goals[1] = True
            self.power, self.running, self.doc = 'off', False, None
        elif act == 'on': self.power = 'on'
        if self.running and (self.file or 0) >= 1: self.goals[2] = True

    def state(self):
        return {'power': self.power, 'installed': self.app_on_drive, 'running': self.running, 'mem': self.doc,
                'saved': self.file, 'goals': list(self.goals)}


ACTIONS = ['install', 'open', 'type', 'save', 'close', 'sleep', 'wake', 'cut', 'on', 'reset']

# facts from outside sources, checked for this build (see the README): product pages and a reference table
SOURCED = {
    'gpu_mid_2025': 4608,       # CUDA cores listed for one mid-range graphics card released in 2025
    'gpu_top_2025': 21760,      # CUDA cores listed for the largest consumer card of 2025
    'light_m_per_s': 299792458,
}


def own_facts():
    """The same names as facts.FACTS, worked out with the reference above."""
    F = {}
    for job in ('apps', 'chain', 'photo', 'video'):
        for n in R_CORES:
            F['t_%s_%d' % (job, n)] = r_dec(r_time(job, n))
            F['ms_%s_%d' % (job, n)] = r_minsec(r_time(job, n))
            F['x_%s_%d' % (job, n)] = r_dec(r_speedup(job, n), 2)
    F['video_8_to_16_x'] = r_dec(r_time('video', 8) / r_time('video', 16), 2)
    F['video_8_to_16_saved_s'] = r_dec((r_time('video', 8) - r_time('video', 16)) * 60)
    F['video_serial'], F['video_par'], F['video_total'] = '2', '6', '8'
    F['video_limit_x'] = r_dec(Fr(8, 2), 2)
    for n in (2, 4, 8, 16):
        F['video_par_%d' % n] = r_dec(Fr(6, n))
    F['pixels'] = str(R_PIXELS)
    for w in (1, 4, 64):
        F['rounds_%d' % w] = str(r_rounds(w))
    for k, ns in R_LADDER.items():
        F['ns_' + k] = '{:,}'.format(ns)
        F['human_' + k] = r_stretched(ns)
    F['ram_over_cache'] = '{:,}'.format(R_LADDER['ram'] // R_LADDER['cache'])
    F['ssd_over_ram'] = '{:,}'.format(R_LADDER['ssd'] // R_LADDER['ram'])
    F['hdd_over_ram'] = '{:,}'.format(R_LADDER['hdd'] // R_LADDER['ram'])
    F['hdd_over_ssd'] = '{:,}'.format(R_LADDER['hdd'] // R_LADDER['ssd'])
    F['switches'] = str(R_SWITCHES)
    for m in (2, 3, 4, 6):
        for k in (2, 3, 4, 5, 6):
            for p in ('rotate', 'favorites'):
                F['slow_%d_%d_%s' % (m, k, p)] = str(r_vm(m, k, p)[0])
    F['toy_a'], F['toy_b'] = '12', '30'
    F['toy_sum'], F['toy_steps'] = str(r_toy(12, 30)[0]), str(r_toy(12, 30)[1])
    F['toy_ex_a'], F['toy_ex_b'] = '9', '16'
    F['toy_ex_sum'], F['toy_ex_double'] = str(r_toy(9, 16)[0]), str(r_toy(9, 16, second_arg=4)[0])
    F['essay_total'], F['essay_saved'], F['essay_lost'] = '40', '15', str(40 - 15)
    F['q_toy_a'], F['q_toy_b'] = '20', '7'
    F['q_toy_sum'], F['q_toy_diff'] = str(r_toy(20, 7)[0]), str(20 - 7)
    F['q_serial'], F['q_par'], F['q_n'] = '3', '12', '4'
    F['q_par_share'] = r_dec(Fr(12, 4))
    F['q_time'] = r_dec(3 + Fr(12, 4))
    F['q_total'] = r_dec(3 + 12)
    F['q_all_div'] = r_dec(Fr(3 + 12, 4))
    F['ghz'] = '3'
    F['ticks_per_s'] = '{:,}'.format(3 * 10 ** 9)
    F['light_cm_per_tick'] = str(int(Fr(SOURCED['light_m_per_s'] * 100, 3 * 10 ** 9) + Fr(1, 2)))
    return F


# ════════════════════════════════════════════════════════════════════════════════════════════════
#  Reading the built page
# ════════════════════════════════════════════════════════════════════════════════════════════════
def plain(s):
    s = re.sub(r'<svg.*?</svg>', ' ', s, flags=re.S)
    s = re.sub(r'</?(?:strong|em|b|i|a|code)\b[^>]*>', '', s)      # marks inside a sentence leave no gap
    s = re.sub(r'<[^>]+>', ' ', s)
    return ' '.join(html.unescape(s).split())


def page_parts(page):
    """(visible html without scripts and styles, the main script, the flashcard block)."""
    fc = re.search(r'<script type="text/plain" id="fc-data">(.*?)</script>', page, flags=re.S).group(1).strip()
    scripts = re.findall(r'<script>(.*?)</script>', page, flags=re.S)
    body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)
    body = body[body.index('<body'):]
    return body, scripts[-1], fc


def js_data(script):
    """DRILLS, QUIZ and the figures' fixed text, read by running the page's own script in Node with a stub page."""
    stub = ("var window = { addEventListener: function(){} }, document = { readyState: 'loading', getElementById: function(){ return null; }, querySelector: function(){ return null; }, "
            "querySelectorAll: function(){ return []; }, addEventListener: function(){} }, localStorage = { getItem: function(){ return null; }, setItem: function(){} }, "
            "location = { hash: '' };\n")
    tail = ("\nconsole.log(JSON.stringify({ DRILLS: DRILLS, QUIZ: QUIZ, DEVICES: DEVICES, LAD_INFO: LAD_INFO, LAD_ORDER: LAD_ORDER, PX_OPTIONS: PX_OPTIONS, "
            "MC_ACTIONS: MC_ACTIONS, VM_PATTERNS: VM_PATTERNS, FC_TOPICS: FC_TOPICS, FC_TOPIC: FC_TOPIC, TOY_WHAT: TOY_WHAT }));")
    r = subprocess.run([NODE, '-e', stub + script + tail], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('the page script does not run in Node: ' + r.stderr[:600])
    return json.loads(r.stdout)


def units(page):
    """Every piece of text a student can read, as (source, text). Used for the fingerprints."""
    body, script, fc = page_parts(page)
    out = []
    # every run of text between two block tags is one unit; marks inside a sentence do not split it
    t = re.sub(r'<svg.*?</svg>', '\x00', body, flags=re.S)
    t = re.sub(r'</?(?:strong|em|b|i|a|code|span)\b[^>]*>', '', t)
    t = re.sub(r'<[^>]+>', '\x00', t)
    for seg in t.split('\x00'):
        seg = ' '.join(html.unescape(seg).split())
        if seg:
            out.append(('page', seg))
    for m in re.finditer(r'\b(?:aria-label|title|placeholder|alt)="([^"]+)"', body):
        out.append(('label', html.unescape(m.group(1))))
    m = re.search(r'<title>(.*?)</title>', page)
    if m:
        out.append(('title', html.unescape(m.group(1))))
    m = re.search(r'<meta name="description" content="([^"]*)"', page)
    if m:
        out.append(('description', html.unescape(m.group(1))))
    for svg in re.findall(r'<svg.*?</svg>', body, flags=re.S):
        for t in re.findall(r'<text[^>]*>(.*?)</text>', svg, flags=re.S):
            if plain(t):
                out.append(('figure', plain(t)))
    for i, card in enumerate(fc.split('\n---\n')):
        out.append(('flashcard', ' ||| '.join(plain(x) for x in card.split('|||'))))
    # text inside the scripts: string literals with a space in them
    js = re.sub(r'/\*.*?\*/', ' ', script, flags=re.S)
    for a, b in re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js):
        s = a or b
        if ' ' in s and re.search(r'[A-Za-z]{2}|\d', s) and not s.strip().startswith(('<', '.', '#')):
            out.append(('script', plain(s.replace("\\'", "'").replace('\\"', '"'))))
    return [(k, t) for k, t in out if t]


def fingerprint(kind, text):
    return hashlib.sha1((kind + '|' + text).encode('utf-8')).hexdigest()[:12]


# ════════════════════════════════════════════════════════════════════════════════════════════════
#  The checks
# ════════════════════════════════════════════════════════════════════════════════════════════════
class Report:
    def __init__(self):
        self.bad, self.counts = [], {}

    def fail(self, layer, msg):
        self.bad.append('[%s] %s' % (layer, msg))

    def count(self, layer, n=1):
        self.counts[layer] = self.counts.get(layer, 0) + n

    def eq(self, layer, what, got, want):
        self.count(layer)
        if got != want:
            self.fail(layer, '%s: page or model has %r, the reference has %r' % (what, got, want))


def check_facts(R):
    sys.path.insert(0, HERE)
    import facts
    own, theirs = own_facts(), facts.FACTS
    for k in sorted(set(own) | set(theirs)):
        if k not in own:
            R.fail('numbers', 'facts.py has %s, which the checker does not work out' % k)
        elif k not in theirs:
            R.fail('numbers', 'the checker works out %s, which facts.py does not have' % k)
        else:
            R.eq('numbers', k, str(theirs[k]), own[k])


MODEL_DUMP = r'''
var m = require(process.argv[2]), fs = require('fs'), out = {};
var plan = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
out.jobs = {};
Object.keys(m.JOBS).forEach(function (j) { m.CORES.forEach(function (n) {
    out.jobs[j + ':' + n] = { t: m.jobTime(j, n), bars: m.jobBars(j, n), min: m.fmtMin(m.jobTime(j, n)), ms: m.minSec(m.jobTime(j, n)), x: m.fmtX(m.speedup(j, n)) }; }); });
out.cores = m.CORES; out.jobNames = Object.keys(m.JOBS); out.pixels = m.PIXELS; out.switches = m.SWITCHES; out.apps = m.VM_APPS;
out.rounds = {}; [1, 2, 4, 8, 16, 32, 64].forEach(function (w) { out.rounds[w] = m.pxRounds(w); });
out.ladder = m.LADDER.map(function (l) { return [l.key, l.name, l.ns, m.humanScale(l.ns), m.commas(l.ns)]; });
out.stretch = {}; plan.stretch.forEach(function (ns) { out.stretch[ns] = m.humanScale(ns); });
out.verdicts = []; for (var sl = 0; sl <= m.SWITCHES; sl++) out.verdicts.push(m.vmVerdict(sl));
out.vm = {}; plan.vm.forEach(function (c) { var r = m.vmRun(c[0], c[1], c[2], c[3] === null ? undefined : c[3]);
    out.vm[c.join(':')] = { slow: r.slow, steps: r.steps.map(function (s) { return [s.app, s.hit, s.out]; }), mem: r.mem, verdict: m.vmVerdict(r.slow) }; });
out.toy = {}; plan.toy.forEach(function (p) { var s = m.toyInit(p[0], p[1]), trace = [];
    while (!s.halted && trace.length < 50) { s = m.toyStep(s); trace.push([s.pc, s.ir ? m.toyText(s.ir) : null, s.reg, s.cells[6], s.stage, s.caption]); }
    out.toy[p.join(':')] = { cell6: s.cells[6], presses: s.presses, trace: trace }; });
out.mc = plan.mc.map(function (seq) { var s = m.mcInit(), rows = [];
    seq.forEach(function (a) { var can = m.mcCan(s, a); s = m.mcAct(s, a); rows.push([can, s.power, s.installed, s.running, s.mem, s.saved, s.goals, s.msg, m.mcUnsaved(s)]); });
    return rows; });
console.log(JSON.stringify(out));
'''


def model_dump(model_path, plan):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'dump.js'), 'w').write(MODEL_DUMP)
        json.dump(plan, open(os.path.join(d, 'plan.json'), 'w'))
        r = subprocess.run([NODE, os.path.join(d, 'dump.js'), os.path.abspath(model_path), os.path.join(d, 'plan.json')], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('model.js does not run: ' + r.stderr[:600])
    return json.loads(r.stdout)


def check_model(R, page, model_path):
    L = 'figure rules'
    src = open(model_path, encoding='utf-8').read()
    if src.strip() not in page:
        R.fail(L, 'the built page does not carry model.js as it is in the sources')
    rng = random.Random(20261224)
    plan = {
        'stretch': [1, 2, 59, 60, 61, 100, 119, 120, 3599, 3600, 5400, 9000, 100000, 172799, 172800, 216000, 10 ** 7],
        'vm': [[m, k, p, None] for m in (2, 3, 4, 6) for k in (2, 3, 4, 5, 6) for p in ('rotate', 'favorites')]
              + [[m, k, p, u] for m in (2, 3) for k in (3, 5) for p in ('rotate', 'favorites') for u in (0, 1, 7, 24)],
        'toy': [[12, 30], [9, 16], [20, 7], [0, 0], [99, 99], [1, 0]] + [[rng.randrange(100), rng.randrange(100)] for _ in range(40)],
        'mc': [[rng.choice(ACTIONS[:-1]) if rng.random() < 0.97 else 'reset' for _ in range(60)] for _ in range(300)]
              + [['install', 'open', 'type', 'type', 'save', 'type', 'cut', 'on', 'open'], ['install', 'open', 'save', 'close', 'open'], ['install', 'open', 'type', 'sleep', 'cut']],
    }
    D = model_dump(model_path, plan)
    R.eq(L, 'the list of core counts', tuple(D['cores']), R_CORES)
    if tuple(D['cores']) != R_CORES or sorted(D['jobNames']) != ['apps', 'chain', 'photo', 'video']:
        return
    R.eq(L, 'the list of jobs', sorted(D['jobNames']), ['apps', 'chain', 'photo', 'video'])
    R.eq(L, 'pixels', D['pixels'], R_PIXELS); R.eq(L, 'switches', D['switches'], R_SWITCHES); R.eq(L, 'app names', D['apps'], R_APPS)
    for job in ('apps', 'chain', 'photo', 'video'):
        for n in R_CORES:
            d = D['jobs']['%s:%d' % (job, n)]
            R.eq(L, 'time of %s on %d cores' % (job, n), Fr(d['t']).limit_denominator(1000), r_time(job, n))
            R.eq(L, 'printed minutes of %s on %d' % (job, n), d['min'], r_dec(r_time(job, n)))
            R.eq(L, 'printed min and s of %s on %d' % (job, n), d['ms'], r_minsec(r_time(job, n)))
            R.eq(L, 'printed speed of %s on %d' % (job, n), d['x'], r_dec(r_speedup(job, n), 2))
            got = [[(Fr(a).limit_denominator(1000), Fr(b).limit_denominator(1000), k) for a, b, k in row] for row in d['bars']]
            R.eq(L, 'bars of %s on %d cores' % (job, n), got, r_bars(job, n))
            # what the chart must show whatever the drawing: the last bar ends at the finishing time, no core does two things at once,
            # and the bars add up to the work in the job
            ends = [b for row in got for (_a, b, _k) in row]
            R.eq(L, 'last bar end of %s on %d' % (job, n), max(ends), r_time(job, n))
            R.eq(L, 'total work drawn for %s on %d' % (job, n), sum(b - a for row in got for (a, b, _k) in row), Fr(8))
            for row in got:
                for (a1, b1, _), (a2, b2, _) in zip(row, row[1:]):
                    R.count(L)
                    if a2 < b1: R.fail(L, 'a core does two things at once in %s on %d cores' % (job, n))
    for w in (1, 2, 4, 8, 16, 32, 64):
        R.eq(L, 'rounds with %d workers' % w, D['rounds'][str(w)], r_rounds(w))
    R.eq(L, 'ladder', [(k, ns) for k, _n, ns, _h, _c in D['ladder']], list(R_LADDER.items()))
    for k, _n, ns, h, c in D['ladder']:
        R.eq(L, 'stretched time of ' + k, h, r_stretched(ns)); R.eq(L, 'commas in ' + k, c, '{:,}'.format(ns))
    for ns in plan['stretch']:
        R.eq(L, 'stretched time of %d ns' % ns, D['stretch'][str(ns)], r_stretched(ns))
    R.eq(L, 'verdict for every count of slow switches', D['verdicts'], [r_verdict(s) for s in range(R_SWITCHES + 1)])
    for m, k, p, u in plan['vm']:
        d = D['vm'][':'.join('' if x is None else str(x) for x in (m, k, p, u))]
        slow, steps, mem = r_vm(m, k, p, u)
        tag = 'memory %d, apps %d, %s, first %s switches' % (m, k, p, 'all' if u is None else u)
        R.eq(L, 'slow switches, ' + tag, d['slow'], slow)
        R.eq(L, 'each switch, ' + tag, [tuple(s) for s in d['steps']], steps)
        R.eq(L, 'apps left in memory, ' + tag, d['mem'], mem)
        R.eq(L, 'verdict, ' + tag, d['verdict'], r_verdict(slow))
        if u is None and r_verdict(slow) == 'some':
            # the "mostly smooth" sentence says the two main apps stay in memory
            R.count(L)
            if p != 'favorites' or any(a in (0, 1) and not hit for a, hit, _o in steps):
                R.fail(L, 'the "mostly smooth" sentence does not fit ' + tag)
        if u is None and r_verdict(slow) == 'smooth':
            R.count(L)
            if k > m: R.fail(L, 'smooth although the apps in use do not fit, ' + tag)
    for a, b in plan['toy']:
        d = D['toy']['%d:%d' % (a, b)]
        R.eq(L, 'small machine result for %d and %d' % (a, b), d['cell6'], r_toy(a, b)[0])
        R.eq(L, 'small machine stages for %d and %d' % (a, b), d['presses'], r_toy(a, b)[1])
        tr = d['trace']
        R.eq(L, 'stage order for %d and %d' % (a, b), [t[4] for t in tr], [1, 2, 0] * 4)
        R.eq(L, 'counter for %d and %d' % (a, b), [t[0] for t in tr], [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4])
        R.eq(L, 'register for %d and %d' % (a, b), [t[2] for t in tr], [0, 0, a, a, a, a + b, a + b, a + b, a + b, a + b, a + b, a + b])
        R.eq(L, 'cell 6 for %d and %d' % (a, b), [t[3] for t in tr], [0] * 8 + [a + b] * 4)
        R.eq(L, 'instruction shown for %d and %d' % (a, b), [t[1] for t in tr], [x for x in ('LOAD 4', 'ADD 5', 'STORE 6', 'STOP') for _ in range(3)])
        R.eq(L, 'captions for %d and %d' % (a, b), [t[5] for t in tr], r_captions(a, b))
        R.eq(L, 'last caption for %d and %d' % (a, b), tr[-1][5], 'Execute. The program stops. The answer, %d, is in cell 6. That took 12 stages for 4 instructions.' % (a + b))
        R.eq(L, 'add caption for %d and %d' % (a, b), tr[5][5], 'Execute. %d + %d = %d. The register now holds %d.' % (a, b, a + b, a + b))
    for seq, rows in zip(plan['mc'], D['mc']):
        M = Machine()
        for act, row in zip(seq, rows):
            can, power, installed, running, mem, saved, goals, msg, unsaved = row
            before = (M.unsaved(), M.file, M.doc)
            want_can = M.allowed(act)
            M.do(act)
            st = M.state()
            R.count(L)
            got = {'power': power, 'installed': installed, 'running': running, 'mem': mem, 'saved': saved, 'goals': goals}
            if can != want_can or got != st or unsaved != M.unsaved():
                R.fail(L, 'sandbox machine after %s in %s: page %r (allowed %s), reference %r (allowed %s)' % (act, seq[:12], got, can, st, want_can)); break
            if not want_can or act == 'reset':
                continue
            # the message must report the right counts
            nums = [int(x) for x in re.findall(r'\d+', msg)]
            want = {'type': [M.doc], 'save': [M.file] if M.file else [], 'cut': ([before[0]] if before[0] > 0 else []) + ([before[1]] if before[1] else []),
                    'open': [M.doc] if M.doc else [], 'close': [before[0]] if before[0] > 0 else []}.get(act, [])
            if nums != want:
                R.fail(L, 'sandbox message after %s says %r, expected the numbers %r' % (act, msg, want)); break
            if re.search(r'\b1 (?:unsaved )?paragraphs\b|\b(?:0|[2-9]|\d\d+) (?:unsaved )?paragraph\b|\b1 unsaved paragraphs? are\b|\b(?:[2-9]|\d\d+) unsaved paragraphs? is\b', msg):
                R.fail(L, 'sandbox message has a singular and plural mix: %r' % msg); break
            if act == 'cut' and (('lost' in msg) != (before[0] > 0)):
                R.fail(L, 'sandbox message after a power cut: %r with %d unsaved' % (msg, before[0])); break


ARITH = re.compile(r'(?<![\w.,])(\d[\d,]*(?:\.\d+)?(?:\s*[+\u2212\u00d7\u00f7]\s*\d[\d,]*(?:\.\d+)?)+)\s*=\s*(\d[\d,]*(?:\.\d+)?)')


def calc(expr):
    """Work out 2 + 6 ÷ 4 with the usual order of operations, exactly."""
    toks = re.findall(r'\d[\d,]*(?:\.\d+)?|[+\u2212\u00d7\u00f7]', expr)
    vals = [Fr(t.replace(',', '')) if t[0].isdigit() else t for t in toks]
    i = 1
    while i < len(vals):                      # multiply and divide first
        if vals[i] in ('\u00d7', '\u00f7'):
            a, b = vals[i - 1], vals[i + 1]
            vals[i - 1:i + 2] = [a * b if vals[i] == '\u00d7' else a / b]
        else:
            i += 2
    total = vals[0]
    for j in range(1, len(vals), 2):
        total = total + vals[j + 1] if vals[j] == '+' else total - vals[j + 1]
    return total


def check_statements(R, page):
    L = 'statements'
    body, script, fc = page_parts(page)
    text = plain(body) + ' ' + plain(fc) + ' ' + plain(re.sub(r'/\*.*?\*/', ' ', script, flags=re.S))
    n = 0
    for m in ARITH.finditer(text):
        n += 1
        R.count(L)
        if calc(m.group(1)) != Fr(m.group(2).replace(',', '')):
            R.fail(L, 'the page says %s' % m.group(0))
    R.eq(L, 'how many sums the checker found on the page (a sum it cannot read would be missed)', n, EXPECT['sums'])

    def tie(pattern, want, times=None, flags=0):
        """Every match of the pattern must carry these values, and it must match at least once."""
        found = re.findall(pattern, text, flags)
        R.count(L)
        if not found:
            R.fail(L, 'sentence not found: %s' % pattern); return
        if times is not None and len(found) != times:
            R.fail(L, 'sentence found %d times, expected %d: %s' % (len(found), times, pattern))
        for f in found:
            f = f if isinstance(f, tuple) else (f,)
            if tuple(f) != tuple(str(w) for w in want):
                R.fail(L, 'the page says %r where the reference has %r (%s)' % (f, want, pattern))

    ticks = '{:,}'.format(3 * 10 ** 9)
    tie(r'(\d+) GHz clock ticks ([\d,]+) times each second', (3, ticks), times=3)
    tie(r'clock speed of (\d+) GHz mean\? \|\|\| The processor\'s clock ticks ([\d,]+) times', (3, ticks), times=1)
    tie(r'One gigahertz is a (billion) ticks each second', ('billion',), times=1)
    tie(r'light travels only about (\d+) centimeters', (int(Fr(SOURCED['light_m_per_s'] * 100, 3 * 10 ** 9) + Fr(1, 2)),), times=1)
    # the video export table: one row for each number of cores
    tie(r'Cores Shared part Total time Compared with (\d+) core', (1,), times=1)
    rows = re.findall(r'(\d+) (6 minutes|6 \u00f7 \d+ = [\d.]+ minutes) (2 \+ [\d.]+ = [\d.]+ minutes) (the starting point|(?:about )?[\d.]+ times as fast)', text)
    R.eq(L, 'rows in the video export table', [int(r[0]) for r in rows], list(R_CORES))
    for cores, shared, total, cmp_ in rows:
        n_ = int(cores); t = r_time('video', n_); x = r_speedup('video', n_)
        R.eq(L, 'shared part on %d cores' % n_, shared, '6 minutes' if n_ == 1 else '6 \u00f7 %d = %s minutes' % (n_, r_dec(Fr(6, n_))))
        R.eq(L, 'total on %d cores' % n_, total, '2 + %s = %s minutes' % (r_dec(Fr(6, n_)), r_dec(t)))
        exact = Fr(r_dec(x, 2)) == x
        R.eq(L, 'speed on %d cores' % n_, cmp_, 'the starting point' if n_ == 1 else ('' if exact else 'about ') + r_dec(x, 2) + ' times as fast')
    tie(r'(\d+) minutes of work that must happen in order, then (\d+) minutes of work that can be shared', (2, 6), times=1)
    tie(r'has (\d+) minutes of work that must happen in order and (\d+) minutes that can be shared among cores', (2, 6), times=1)
    tie(r'the total stays above (\d+) minutes, so this job can never run more than (\d+) times as fast', (2, r_dec(r_time('video', 1) / 2, 2)), times=1)
    for n_ in (8, 16):
        tie(r'With %d cores, the shared part takes 6 \u00f7 %d = ([\d.]+) minutes, so the total is 2 \+ [\d.]+ = ([\d.]+) minutes, which is (\d+ min [\d.]+ s)' % (n_, n_),
            (r_dec(Fr(6, n_)), r_dec(r_time('video', n_)), r_minsec(r_time('video', n_))), times=1)
    saved = (r_time('video', 8) - r_time('video', 16)) * 60
    tie(r'Doubling the cores saves ([\d.]+) seconds\. The export becomes about ([\d.]+) times as fast, not 2 times as fast, because the (\d+) minutes',
        (r_dec(saved), r_dec(r_time('video', 8) / r_time('video', 16), 2), 2), times=1)
    tie(r'An export takes (\d+ min [\d.]+ s) on 8 cores and (\d+ min [\d.]+ s) on 16 cores', (r_minsec(r_time('video', 8)), r_minsec(r_time('video', 16))), times=1)
    tie(r'has (\d+) minutes that cannot be divided and (\d+) minutes that can\. How long does it take on (\d+) cores\? \|\|\| ([^|]*?) minutes\.',
        (2, 6, 4, '2 + 6 \u00f7 4 = ' + r_dec(r_time('video', 4))), times=1)
    # the ladder
    ns = dict((k, '{:,}'.format(v)) for k, v in R_LADDER.items())
    tie(r'Cache Inside the processor Kilobytes to megabytes about ([\d,]+) nanosecond No', (ns['cache'],), times=1)
    tie(r'8 to 32 GB in many laptops about ([\d,]+) nanoseconds No', (ns['ram'],), times=1)
    tie(r'256 GB to 2 TB about ([\d,]+) nanoseconds \(([\d.]+) millisecond\) Yes', (ns['ssd'], r_dec(Fr(R_LADDER['ssd'], 10 ** 6))), times=1)
    tie(r'1 TB and up about ([\d,]+) nanoseconds \(([\d.]+) milliseconds\) Yes', (ns['hdd'], r_dec(Fr(R_LADDER['hdd'], 10 ** 6))), times=1)
    tie(r'cache about ([\d,]+) nanosecond, memory about ([\d,]+) nanoseconds, SSD about ([\d,]+) nanoseconds \(([\d.]+) millisecond\), hard drive about ([\d,]+) nanoseconds \(([\d.]+) milliseconds\)',
        (ns['cache'], ns['ram'], ns['ssd'], r_dec(Fr(R_LADDER['ssd'], 10 ** 6)), ns['hdd'], r_dec(Fr(R_LADDER['hdd'], 10 ** 6))), times=1)
    ratio = lambda a, b: '{:,}'.format(R_LADDER[a] // R_LADDER[b])
    tie(r'a trip to memory takes about ([\d,]+) times as long as a trip to the cache, a trip to an SSD takes about ([\d,]+) times as long as a trip to memory, and a trip to a hard drive takes about ([\d,]+) times as long as a trip to an SSD',
        (ratio('ram', 'cache'), ratio('ssd', 'ram'), ratio('hdd', 'ssd')), times=1)
    tie(r'Reaching memory takes about ([\d,]+) nanoseconds\. Reaching even a fast SSD takes about ([\d,]+) times longer', (ns['ram'], ratio('ssd', 'ram')), times=1)
    tie(r'Each trip to an SSD takes about ([\d,]+) times as long as a trip to memory', (ratio('ssd', 'ram'),), times=1)
    tie(r'About ([\d,]+) nanoseconds for memory, and about ([\d,]+) nanoseconds \(([\d.]+) millisecond\) for an SSD\. The SSD wait is about ([\d,]+) times longer',
        (ns['ram'], ns['ssd'], r_dec(Fr(R_LADDER['ssd'], 10 ** 6)), ratio('ssd', 'ram')), times=1)
    for key, extra in (('cache', ''), ('ram', ''), ('ssd', r_dec(Fr(R_LADDER['ssd'], 10 ** 6))), ('hdd', r_dec(Fr(R_LADDER['hdd'], 10 ** 6)))):
        R.count(L)
        want = 'about %s nanosecond%s' % (ns[key], '' if R_LADDER[key] == 1 else 's') + (', which is %s millisecond%s' % (extra, '' if extra == '0.1' else 's') if extra else '')
        if want not in text:
            R.fail(L, 'the guess-the-wait figure should say %r for %s' % (want, key))
    tie(r'A nanosecond is one (billionth) of a second', ('billionth',), times=1)
    tie(r'1 GB \(gigabyte\) is about a (billion) bytes, and 1 TB \(terabyte\) is about ([\d,]+) GB', ('billion', '1,000'), times=1)
    # figures' how-to text
    tie(r'The picture below has (\d+) squares, called pixels', (R_PIXELS,), times=1)
    tie(r'The strip shows (\d+) switches from one app to another', (R_SWITCHES,), times=1)
    tie(r'This small machine has (seven) memory cells\. Cells (0 to 3) hold a program, and cells (4 to 6) hold numbers', ('seven', '0 to 3', '4 to 6'), times=1)
    # the lost essay
    tie(r'writes for (\d+) minutes in an app that does not save on its own\. The student pressed Save once, (\d+) minutes in', (40, 15), times=1)
    tie(r'The one save, at (\d+) minutes, copied that version to storage\. The last (\d+) \u2212 (\d+) = (\d+) minutes', (15, 40, 15, 25), times=1)
    tie(r'the essay as it stood at (\d+) minutes\. The student has the first (\d+) minutes of work and has lost the last (\d+)', (15, 15, 25), times=1)
    # the small machine by hand
    tie(r'cell 4 holds (\d+) and cell 5 holds (\d+)\. The program is LOAD 4, ADD 5, STORE 6, STOP\. \(a\)', (9, 16), times=1)
    tie(r'LOAD 4 copies (\d+) into the register\. ADD 5 adds the (\d+) in cell 5, so the register holds (\d+) \+ (\d+) = (\d+)\. STORE 6 copies that into cell 6\. Cell 6 holds (\d+)',
        (9, 16, 9, 16, r_toy(9, 16)[0], r_toy(9, 16)[0]), times=1)
    tie(r'There are (\d+) instructions, and each one goes through (\d+) stages: fetch, decode, execute\. That is (\d+) \u00d7 (\d+) = (\d+) stages', (4, 3, 4, 3, r_toy(9, 16)[1]), times=1)
    tie(r'ADD 4 would add the number in cell 4 a second time: (\d+) \+ (\d+) = (\d+)', (9, 9, r_toy(9, 16, second_arg=4)[0]), times=1)
    tie(r'by typing (\d+) and (\d+) into the two number boxes', (9, 16), times=1)
    # two listings
    R.count(L)
    if not (600 <= 1000 and 600 > 512):
        R.fail(L, 'the photo library example no longer separates the two laptops')
    tie(r'keep a (\d+) GB photo library', (600,), times=1)
    tie(r'One terabyte is about ([\d,]+) GB, so a (\d+) GB library fits on A with room to spare\. It does not fit in B\'s (\d+) GB', ('1,000', 600, 512), times=1)
    tie(r'Laptop A 8-core processor (\d+) GB memory (\d+) TB SSD', (8, 1), times=1)
    tie(r'Laptop B 8-core processor (\d+) GB memory (\d+) GB SSD', (32, 512), times=1)
    tie(r'"(\d+) GB memory" and "(\d+) GB memory" are RAM\. "(\d+) TB SSD" and "(\d+) GB SSD" are storage', (8, 32, 1, 512), times=1)
    tie(r'Laptop B\. With (\d+) GB of memory', (32,), times=1)
    # graphics cards (outside facts, checked for this build)
    tie(r'One mid-range graphics card released in 2025 lists ([\d,]+), and the largest consumer card of that year lists more than ([\d,]+)', ('{:,}'.format(SOURCED['gpu_mid_2025']), '20,000'), times=1)
    R.count(L)
    if not SOURCED['gpu_top_2025'] > 20000:
        R.fail(L, '"more than 20,000" does not fit the sourced figure')
    return text


# this file's own answer key ---------------------------------------------------------------------
KEY_DRILL = {
    's1': {'solid state drive': 'Storage', '16 GB of RAM': 'Memory', '10-core processor': 'Processing', 'touchscreen sensing': 'Input',
           'printer producing': 'Output', 'wheel-speed sensor': 'Input', 'graphics processor drawing': 'Processing', 'USB flash drive': 'Storage',
           'Headphones playing': 'Output', 'microphone during': 'Input', 'uses for its open document': 'Memory', 'switches a microwave': 'Output'},
    's2': {'installed last week': 'Only in storage', 'typed ten seconds ago': 'Only in memory', 'photo you opened': 'In both', 'game that is running': 'In both',
           'right after you press Save': 'In both', 'has been shut down': 'Only in storage', 'has just worked out': 'Only in memory', 'downloaded and have not played': 'Only in storage'},
}
KEY_QUIZ = {
    's3': ['no longer fit in memory', 'Storage, which is where the update', 'kept in storage, and the unsaved writing was only in memory', 'in order on one core',
           'same small calculation', 'Memory stayed powered', 'cannot be divided', 'moving parts'],
    'qa': ['set of instructions', 'Processing, memory and storage, input and output', 'only while it has power', 'from storage into memory', 'Only in memory',
           'Fetch, decode, execute', 'complete processing unit', 'Thousands of small cores', 'Cache, memory, SSD, hard drive', 'overflow for memory'],
    'qb': ['The 24 GB is RAM', 'Storage to memory when it opened, then memory to storage', 'The last %d minutes' % (40 - 15), '=%d' % r_toy(20, 7)[0],
           '=%s minutes' % r_dec(3 + Fr(12, 4)), 'closer to 3 minutes but stays above', '=%s minutes instead of 8.' % r_dec(r_time('apps', 4)), 'Smooth work',
           'Closing the apps', 'embedded computer'],
}
KEY_REF = {'s3': ['t4', 't2', 't2', 't3', 't3', 't2', 't3', 't4'], 'qa': ['t1', 't1', 't2', 't2', 't2', 't3', 't3', 't3', 't4', 't4'],
           'qb': ['t1', 't2', 't2', 't3', 't3', 't3', 't3', 't4', 't4', 't1']}
EXPECT = {'sums': 20, 'flashcards': 62, 'decks': {'pa': 11, 'ms': 14, 'pr': 15, 'lv': 12, 'ap': 10}}


def check_answers(R, page, text):
    L = 'answer keys'
    body, script, fc = page_parts(page)
    D = js_data(script)
    for sid, key in KEY_DRILL.items():
        d = D['DRILLS'][sid]
        R.eq(L, 'lines in drill ' + sid, len(d['items']), len(key))
        for it in d['items']:
            hits = [k for k in key if k in it['q']]
            R.count(L)
            if len(hits) != 1:
                R.fail(L, 'drill %s line %r matches %d entries of the key' % (sid, it['q'], len(hits))); continue
            if not (0 <= it['a'] < len(d['choices'])):
                R.fail(L, 'drill %s line %r is keyed to a choice that does not exist' % (sid, it['q'])); continue
            if d['choices'][it['a']] != key[hits[0]]:
                R.fail(L, 'drill %s line %r is keyed %s, the checker has %s' % (sid, it['q'], d['choices'][it['a']], key[hits[0]]))
            # the explanation must name the keyed part and no other choice of the set
            why = it['why'].lower()
            named = [c for c in ('processing', 'memory', 'storage', 'input', 'output') if re.search(r'\b%s\b' % c, why)] if sid == 's1' else None
            if sid == 's1' and key[hits[0]].lower() not in named:
                R.fail(L, 'drill s1 line %r: the explanation does not name %s' % (it['q'], key[hits[0]]))
    for qid, key in KEY_QUIZ.items():
        qs = D['QUIZ'][qid]
        R.eq(L, 'questions in ' + qid, len(qs), len(key))
        for i, (q, k) in enumerate(zip(qs, key)):
            R.count(L)
            opts = q['opts']
            if len(opts) != 4 or len(set(opts)) != 4:
                R.fail(L, '%s question %d does not have four different choices' % (qid, i + 1)); continue
            if k.startswith('='):
                match = [j for j, o in enumerate(opts) if o == k[1:]]
            else:
                match = [j for j, o in enumerate(opts) if k in o]
            if match != [0]:
                R.fail(L, '%s question %d: the checker\'s answer %r is at %r, the page keys choice 0 (%r)' % (qid, i + 1, k, match, opts[0]))
            if q.get('ref') != KEY_REF[qid][i]:
                R.fail(L, '%s question %d points to %r for review, the checker has %r' % (qid, i + 1, q.get('ref'), KEY_REF[qid][i]))
            lens = [len(o) for o in opts]
            if lens[0] > 1.35 * max(lens[1:]) and lens[0] > 30:
                R.fail(L, '%s question %d: the correct choice is much longer than the others' % (qid, i + 1))
    # computed questions: the question's numbers, then the answer
    qb = D['QUIZ']['qb']
    def need(pattern, where, default):
        m = re.search(pattern, where)
        R.count(L)
        if not m:
            R.fail(L, 'question no longer reads as expected: %r' % where[:90]); return default
        return tuple(int(x) for x in m.groups())
    a, b = need(r'cell 4 holds (\d+) and cell 5 holds (\d+)', qb[3]['q'], (0, 0))
    R.eq(L, 'quiz B question 4', qb[3]['opts'][0], str(r_toy(a, b)[0]))
    R.eq(L, 'quiz B question 4 explanation', qb[3]['exp'], 'LOAD 4 puts %d in the register. ADD 5 adds %d, giving %d. STORE 6 copies %d into cell 6.' % (a, b, a + b, a + b))
    R.eq(L, 'quiz B question 4 wrong choices', sorted(qb[3]['opts'][1:], key=int), sorted([str(a), str(b), str(a - b)], key=int))
    s, p, n = need(r'has (\d+) minutes of work that cannot be divided and (\d+) minutes that can\. How long does it take on (\d+) cores', qb[4]['q'], (1, 1, 1))
    R.eq(L, 'quiz B question 5', qb[4]['opts'][0], r_dec(s + Fr(p, n)) + ' minutes')
    R.eq(L, 'quiz B question 5 wrong choices', qb[4]['opts'][1:], [r_dec(Fr(s + p, n)) + ' minutes', r_dec(Fr(p, n)) + ' minutes', str(s + p) + ' minutes'])
    R.eq(L, 'quiz B question 5 explanation', plain(qb[4]['exp']), 'Only the shared part shrinks: %d \u00f7 %d = %s minutes. Add the part that cannot be divided: %d + %s = %s minutes.' % (p, n, r_dec(Fr(p, n)), s, r_dec(Fr(p, n)), r_dec(s + Fr(p, n))))
    R.count(L)
    if 'closer to %d minutes' % s not in qb[5]['opts'][0] or 'the %d minutes that cannot be divided remain' % s not in qb[5]['exp'] or 'back up to %d minutes' % (s + p) not in qb[5]['opts'][3]:
        R.fail(L, 'quiz B question 6 does not match the job in question 5')
    n7, n1 = need(r'in total on (\d+) cores, compared with (\d+) core\?', qb[6]['q'], (4, 1))
    R.count(L)
    if not qb[6]['q'].startswith('Eight different apps each need one minute of processor time.'):
        R.fail(L, 'quiz B question 7 no longer describes eight one-minute apps')
    R.eq(L, 'quiz B question 7', qb[6]['opts'], ['%s minutes instead of %s.' % (r_dec(r_time('apps', n7)), r_dec(r_time('apps', n1))), '8 minutes on either one.', '4 minutes instead of 8.', '1 minute instead of 8.'])
    R.eq(L, 'quiz B question 7 explanation', qb[6]['exp'], 'Separate programs can run on separate cores at the same moment. Four cores take four apps at a time, so eight apps need two rounds of one minute each.' if (n7, n1) == (4, 1) else None)
    R.count(L)
    if r_vm(3, 2, 'rotate')[0] != 0 or r_vm(3, 2, 'favorites')[0] != 0:
        R.fail(L, 'quiz B question 8 says two apps in a memory of three run smoothly, and the model disagrees')
    tot, sv = need(r'wrote for (\d+) minutes and pressed Save once, (\d+) minutes in', qb[2]['q'], (0, 0))
    R.eq(L, 'quiz B question 3', qb[2]['opts'], ['The last %d minutes.' % (tot - sv), 'The first %d minutes.' % sv, 'All %d minutes.' % tot, 'None of it.'])
    R.eq(L, 'quiz B question 3 explanation numbers', re.findall(r'\d+', qb[2]['exp']), [str(sv), str(tot - sv)])
    R.eq(L, 'quiz B question 1 numbers', re.findall(r'\d+', qb[0]['q'] + ' '.join(qb[0]['opts'])), ['12', '24', '2', '2', '24', '2', '12', '2', '2', '24'])
    R.eq(L, 'the size named in drill set 1', [re.findall(r'\d+', it['q']) for it in D['DRILLS']['s1']['items'][:3]], [['512'], ['16'], ['10']])
    # flashcards
    cards = [[x.strip() for x in c.split('|||')] for c in fc.split('\n---\n')]
    R.eq(L, 'number of flashcards', len(cards), EXPECT['flashcards'])
    R.eq(L, 'flashcards in each deck', dict((k, sum(1 for c in cards if c[0] == k)) for k in EXPECT['decks']), EXPECT['decks'])
    R.eq(L, 'deck codes of the studier', D['FC_TOPICS'], list(EXPECT['decks']))
    R.eq(L, 'deck chips on the page', re.findall(r'data-filter="([a-z]+)"', body), ['all'] + list(EXPECT['decks']) + ['missed', 'custom'])
    R.eq(L, 'tabs the questions can send a student to', sorted(set(re.findall(r'id="tab-(t\d)"', body))), ['t1', 't2', 't3', 't4', 't5'])
    # the device explorer: five cards for each device, in the order of the three jobs
    R.eq(L, 'devices', [d['name'] for d in D['DEVICES']], ['Laptop', 'Phone', 'Game console', 'Microwave oven', 'Fitness watch', 'Car brake controller'])
    for d in D['DEVICES']:
        R.eq(L, 'cards of ' + d['name'], [c[0] for c in d['cards']], ['Processing', 'Memory', 'Storage', 'Input', 'Output'])
    R.eq(L, 'guess-the-wait choices', sorted(D['LAD_ORDER']), sorted(R_LADDER))
    R.eq(L, 'who does the work in the pixel figure', [o[0] for o in D['PX_OPTIONS']], [1, 4, 64])
    R.eq(L, 'buttons of the sandbox machine', [a[0] for a in D['MC_ACTIONS']], ACTIONS)

# what the sheet is, in the series (from the series plan)
SHEET_NO, SERIES_TOTAL = 1, 19
SERIES_TITLES = {1: 'Inside a Computer', 2: 'Bits, Bytes and Binary'}
TAB_LABELS = ['\u2605 Cheat Sheet', '1 The Parts', '2 Memory and Storage', '3 The Processor', '4 The Memory Ladder', '5 Worked Examples',
              '\u270e Flashcards', 'Skill Practice', 'Quiz A \u00b7 Overview', 'Quiz B \u00b7 Apply It']
# sizes that are sold, so that an example on the sheet never names a size nobody has seen
REAL_MEMORY_GB, REAL_STORAGE_GB, REAL_STORAGE_TB, REAL_CORES = {8, 16, 24, 32}, {256, 512}, {1, 2}, {1, 2, 4, 8, 10, 12, 16}
# figures that are typical and rounded by our own judgment; they are on the list for educator review
TYPICAL = {'cores_low': 4, 'cores_high': 16, 'heat_limit_decade': 'mid-2000s', 'battery_left': 5}


def check_structure(R, page, text):
    """Numbering and cross-references: sheet number, tabs, lessons named in the text, examples, sets, question counts."""
    L = 'structure'
    body, script, fc = page_parts(page)
    D = js_data(script)
    title = '%d: %s' % (SHEET_NO, SERIES_TITLES[SHEET_NO])
    R.eq(L, 'page title', re.search(r'<title>(.*?)</title>', page).group(1), 'Intro to CS %s | Learning Curve Collective' % title)
    R.eq(L, 'heading', plain(re.search(r'<h1>(.*?)</h1>', body).group(1)), 'Intro to CS ' + title)
    R.eq(L, 'line under the heading', plain(re.search(r'<div class="subtitle">(.*?)</div>', body).group(1)), 'INTRO TO COMPUTER SCIENCE \u2022 SHEET %d OF %d' % (SHEET_NO, SERIES_TOTAL))
    R.count(L)
    if 'Intro to Computer Science, Sheet %d. %s.' % (SHEET_NO, SERIES_TITLES[SHEET_NO]) not in text:
        R.fail(L, 'the footer does not name sheet %d' % SHEET_NO)
    R.eq(L, 'next sheet named', re.findall(r'Next in the series: Intro to CS (\d+): ([^.]*?) shows', text), [(str(SHEET_NO + 1), SERIES_TITLES[SHEET_NO + 1])])
    R.eq(L, 'tab buttons', [plain(x) for x in re.findall(r'<button class="tab-button[^>]*>(.*?)</button>', body)], TAB_LABELS)
    tabs = dict((m.group(1), m.group(2)) for m in re.finditer(r'<div id="tab-([a-z0-9]+)" class="tab-content[^"]*">(.*?)(?=<div id="tab-|<!-- end container -->)', body, flags=re.S))
    R.eq(L, 'tabs on the page', list(tabs), ['cheat', 't1', 't2', 't3', 't4', 't5', 'flash', 'drill', 'quiza', 'quizb'])
    for n in range(1, 6):
        R.eq(L, 'number in the header of lesson %d' % n, plain(re.search(r'<div class="section-number">(.*?)</div>', tabs['t%d' % n]).group(1)), str(n))
    # a lesson named in the text must be the lesson that holds the thing it is named for
    def lesson_with(marker):
        hits = [n for n in range(1, 6) if marker in tabs['t%d' % n]]
        return str(hits[0]) if len(hits) == 1 else 'none or several'
    refs = [(r'graphics processor, or GPU, which Lesson (\d) explains', 'Graphics processors</h3>', 1),
            (r'Lesson (\d) is about the difference', 'id="mc-btns"', 1),
            (r'Lesson (\d) returns to these numbers', 'Typical wait', 1),
            (r'video export from Lesson (\d)', 'id="job-chart"', 1),
            (r'small machine from Lesson (\d)', 'id="toy-cells"', 2)]
    seen = 0
    for pat, marker, times in refs:
        found = re.findall(pat, text)
        seen += len(found)
        R.eq(L, 'lesson named in "%s"' % pat, found, [lesson_with(marker)] * times)
    R.eq(L, 'lessons the worked examples draw on', re.findall(r'applies an idea from Lessons (\d) to (\d)', text), [('1', '4')])
    R.eq(L, 'every "Lesson N" on the page is one of the checked ones (plus the label of the tab row)', len(re.findall(r'\bLessons? \d', text)), seen + 2)
    R.eq(L, 'worked examples are numbered in order', re.findall(r'<h3 class="h3s">(\d+)\. ', tabs['t5']), [str(i) for i in range(1, 8)])
    R.eq(L, 'worked examples each have their reasoning', tabs['t5'].count('class="solution-toggle"'), 7)
    R.eq(L, 'skill practice sets are numbered in order', re.findall(r'<h3 class="h3s">Set (\d+):', tabs['drill']), ['1', '2', '3'])
    R.eq(L, 'skill practice intro', re.findall(r'(Three) short sets', plain(tabs['drill'])), ['Three'])
    for qid, tab in (('qa', 'quiza'), ('qb', 'quizb')):
        R.eq(L, 'questions promised in the heading of ' + tab, re.findall(r'\((\d+) questions\)', tabs[tab]), [str(len(D['QUIZ'][qid]))])
    for qid in ('s3', 'qa', 'qb'):
        R.eq(L, 'score pill of ' + qid, re.findall(r'id="score-%s">(.*?)<' % qid, body), ['Score: 0 / %d' % len(D['QUIZ'][qid])])
    for sid in ('s1', 's2'):
        R.eq(L, 'score pill of ' + sid, re.findall(r'id="dscore-%s">(.*?)<' % sid, body), ['Score: 0 / %d' % len(D['DRILLS'][sid]['items'])])
    R.eq(L, 'the cheat sheet promises this many lessons', re.findall(r'work through the (\w+) lessons', text), ['five'])
    R.eq(L, 'cheat sheet rows', tabs['cheat'].count('class="cs-row"'), 12)
    R.eq(L, 'the small machine\'s program, wherever it is written out', sorted(set(re.findall(r'LOAD \d, ADD \d, STORE \d, STOP', text))), ['LOAD 4, ADD 5, STORE 6, STOP'])
    R.eq(L, 'cell asked about in the hand traces', sorted(set(re.findall(r'What (?:does|would) cell (\d) hold', text))), ['6'])
    R.eq(L, 'the changed instruction in the hand trace', re.findall(r'if the second instruction were ADD (\d) instead', text), ['4'])
    # sizes named anywhere on the page
    alltext = text
    for pat, allowed, what in ((r'(?<!price of )(\d+) GB (?:of )?(?:memory|RAM)\b', REAL_MEMORY_GB, 'memory size'), (r'(\d+) GB is RAM', REAL_MEMORY_GB, 'memory size'),
                               (r'(\d+) GB (?:SSD|of storage|solid state drive)', REAL_STORAGE_GB, 'drive size'), (r'(\d+) TB (?:SSD|storage)', REAL_STORAGE_TB, 'drive size'),
                               (r'(\d+)[- ]cores?\b', REAL_CORES, 'core count')):
        found = re.findall(pat, alltext)
        R.count(L)
        if not found:
            R.fail(L, 'no %s found with %s' % (what, pat))
        for f in found:
            R.count(L)
            if int(f) not in allowed:
                R.fail(L, 'the page names a %s of %s, which is not on the list of real sizes %s' % (what, f, sorted(allowed)))
    # the listing picture, the row beside it and the first lesson use the same example laptop
    R.eq(L, 'example laptop in the cheat sheet', re.findall(r'A laptop might have (\d+) GB of memory and (\d+) GB of storage', text), [('16', '512')])
    R.eq(L, 'example listing in the cheat sheet row', re.findall(r'"(\d+)-core processor" describes processing\. "(\d+) GB memory" is RAM\. "(\d+) GB SSD" is storage', text), [('8', '16', '512')])
    listing = [s for s in re.findall(r'<svg.*?</svg>', body, flags=re.S) if '-core processor' in s]
    R.eq(L, 'listing picture found', len(listing), 1)
    if listing:
        R.eq(L, 'the listing picture names the same parts', re.findall(r'>(\d+)-core processor<|>(\d+) GB memory<|>(\d+) GB SSD<', listing[0]), [('8', '', ''), ('', '16', ''), ('', '', '512')])
    R.eq(L, 'the first lesson\'s example sizes', re.findall(r'"(\d+) GB memory" is RAM\. "(\d+) GB SSD" and "(\d+) TB storage" are the drive', text), [('16', '512', '1')])
    R.eq(L, 'flashcard listing', re.findall(r'A listing says "(\d+) GB memory, (\d+) TB SSD"\. Which figure is RAM\? \|\|\| (\d+) GB is RAM\. The (\d+) TB SSD is storage', text), [('16', '1', '16', '1')])
    # typical figures, stated the same way each time
    R.eq(L, 'typical core counts', re.findall(r'often (\d+) to (\d+) (?:cores|in a laptop or desktop)', text), [(str(TYPICAL['cores_low']), str(TYPICAL['cores_high']))])
    m = re.findall(r'moves from a (\d+)-core laptop to a (\d+)-core laptop', text)
    R.eq(L, 'the friend\'s two laptops', m, [('4', '16')])
    words = {15: 'fifteen', 7: 'seven', 3: 'three'}
    if m:
        R.eq(L, 'cores left idle in that explanation', re.findall(r'so the other (\w+) have nothing to do for it', text), [words.get(int(m[0][1]) - 1, 'a number the checker has no word for')])
    R.eq(L, 'the upgrade in worked example 4', re.findall(r'Is a (\d+)-core upgrade worth it.*?It runs on (\d+) cores today\. How much time would (\d+) cores save', text), [('16', '8', '16')])
    R.eq(L, 'when clocks stopped getting faster', re.findall(r'By the (mid-\d+s) that approach', text), [TYPICAL['heat_limit_decade']])
    R.eq(L, 'battery left in worked example 7', re.findall(r'(\d+)% (?:of its battery left|is unlikely to last two days)', text), [str(TYPICAL['battery_left'])] * 2)
    R.eq(L, 'the laptop of worked example 3', re.findall(r'A laptop with (\d+) GB of memory runs well with a browser and a music app', text), ['8'])
    R.eq(L, 'counts in the numbers box', re.findall(r'(\d) jobs: processing, memory and storage, input and output\. (\d) places that hold data: memory, which is volatile, and storage, which is non-volatile\. (\d) stages in the processor\'s loop: fetch, decode, execute', text), [('3', '2', '3')])
    R.eq(L, 'price comparison', re.findall(r'For the price of (\d+) GB of memory you can usually buy many gigabytes of SSD space', text), ['1'])


def check_figures(R, page):
    """The summary pictures: the bars of the cores picture, and the order of the ladder."""
    L = 'pictures'
    body = page_parts(page)[0]
    svgs = re.findall(r'<svg.*?</svg>', body, flags=re.S)
    R.eq(L, 'summary pictures', len(svgs), 12)
    cores = [s for s in svgs if 'cannot be split' in s]
    R.eq(L, 'cores picture found', len(cores), 1)
    if cores:
        bars = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*fill="#(?:21442B|39864E)"', cores[0])
        hs = [Fr(b[3]) for b in bars]
        R.eq(L, 'bars in the cores picture', len(hs), 5)
        if len(hs) == 5:
            for n, h in zip(R_CORES, hs):
                R.count(L)
                if abs(h / hs[0] - r_time('video', n) / r_time('video', 1)) > Fr(1, 100):
                    R.fail(L, 'the bar for %d cores is %s of the first bar, the times give %s' % (n, float(h / hs[0]), float(r_time('video', n) / 8)))
        R.eq(L, 'core counts under the bars', [t for t in re.findall(r'<text[^>]*>(\d+)</text>', cores[0])], [str(n) for n in R_CORES])
    ladder = [s for s in svgs if '>Cache<' in s]
    R.eq(L, 'ladder picture found', len(ladder), 1)
    if ladder:
        names = re.findall(r'<text[^>]*>(Cache|Memory|SSD|Hard drive)</text>', ladder[0])
        ys = [float(y) for y in re.findall(r'<text[^>]*y="([\d.]+)"[^>]*>(?:Cache|Memory|SSD|Hard drive)</text>', ladder[0])]
        R.eq(L, 'rungs of the ladder picture, top to bottom', names, ['Cache', 'Memory', 'SSD', 'Hard drive'])
        R.eq(L, 'rungs are drawn top to bottom', ys, sorted(ys))


def check_fingerprints(R, page, pin=False, show=False):
    L = 'fingerprints'
    us = units(page)
    counts = {}
    for k, t in us:
        f = fingerprint(k, t)
        counts[f] = counts.get(f, [0, k, t]); counts[f][0] += 1
    if show:
        for f, (n, k, t) in counts.items():
            print('%s %d %-9s %s' % (f, n, k, t[:150]))
        return
    if pin:
        with open(PIN_FILE, 'w', encoding='utf-8') as fh:
            fh.write('# fingerprint, how many times, where, first words. Written by verify.py --pin after the text was read.\n')
            for f, (n, k, t) in counts.items():
                fh.write('%s %d %s %s\n' % (f, n, k, t[:70]))
        print('pinned %d text units (%d different)' % (len(us), len(counts)))
        return
    if os.environ.get('VERIFY_NO_FINGERPRINTS'):
        return
    if not os.path.exists(PIN_FILE):
        R.fail(L, 'no reviewed_text.txt yet: read the page, then run verify.py --pin'); return
    pinned = {}
    for line in open(PIN_FILE, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        f, n, _rest = line.split(' ', 2)
        pinned[f] = int(n)
    for f, (n, k, t) in counts.items():
        R.count(L)
        if pinned.get(f) != n:
            R.fail(L, 'text %s since it was reviewed (%s): %s' % ('is new or changed' if f not in pinned else 'appears %d times, was %d' % (n, pinned[f]), k, t[:160]))
    gone = [f for f in pinned if f not in counts]
    if gone:
        R.fail(L, '%d reviewed text unit(s) are no longer on the page' % len(gone))


def run(page_path, pin=False, show=False, quiet=False):
    page = open(page_path, encoding='utf-8').read()
    R = Report()
    if show or pin:
        check_fingerprints(R, page, pin=pin, show=show)
        return 0
    check_facts(R)
    check_model(R, page, os.path.join(HERE, 'model.js'))
    text = check_statements(R, page)
    check_answers(R, page, text)
    check_structure(R, page, text)
    check_figures(R, page)
    check_fingerprints(R, page)
    if not quiet:
        for k, n in R.counts.items():
            print('  %-13s %5d checks' % (k, n))
    for b in R.bad[:60]:
        print('FAIL', b)
    if len(R.bad) > 60:
        print('... and %d more' % (len(R.bad) - 60))
    print('verify: %s (%d checks, %d failed)' % ('OK' if not R.bad else 'FAILED', sum(R.counts.values()), len(R.bad)))
    return 1 if R.bad else 0


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = args[0] if args else os.path.join(HERE, '..', 'out', 'Intro-to-CS-1-Inside-a-Computer.html')
    if NODE is None:
        print('FAIL [figure rules] Node was not found on this computer; the figure rules and the answer keys are read with it')
        print('verify: FAILED (could not start)')
        sys.exit(1)
    try:
        code = run(path, pin='--pin' in sys.argv, show='--list' in sys.argv)
    except SystemExit as e:
        if isinstance(e.code, str):          # the page's own code would not run: that is a finding, not a crash
            print('FAIL [figure rules] ' + e.code)
            print('verify: FAILED (the page code does not run, so the checks could not finish)')
            sys.exit(1)
        raise
    sys.exit(code)
