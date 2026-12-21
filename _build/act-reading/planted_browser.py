#!/usr/bin/env python3
"""Planted-error test for the browser checks of ACT Reading: One Passage, Three Strategies.

    python3 planted_browser.py <built sheet .html> [path to Chrome] [how many at once, default 4] [only names containing this]

Breaks one behaviour at a time in a copy of the built page (the first pick no longer locks, the clock keeps
running on another tab, unread paragraphs are not covered, the gold highlight lands on other sentences, saved
picks are lost on reload, and so on) and confirms that test_act_reading.py fails on each copy.
The page itself is never changed. Needs Python Playwright and Chrome, like test_act_reading.py.
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))

# name, text in the built page, what it becomes (or: name, a list of such pairs, None)
PLANTED = [
    ('the first pick does not lock',
     "if (!qs.cmp || qs.pick !== null) return;\n    qs.pick = i;", "if (!qs.cmp) return;\n    qs.pick = i;"),
    ('a fourth sentence can be marked',
     'var AR_MAX = 3;', 'var AR_MAX = 4;'),
    ('the clock keeps running while another tab is open',
     'var k = arActive; if (!k || document.hidden) return;', "var k = arActive || 'qf'; if (document.hidden) return;"),
    ('the clock does not stop at the finish',
     'if (!r.started || r.done) return;\n    r.t += 1;', 'if (!r.started) return;\n    r.t += 1;'),
    ('the clock starts before the Start button',
     'function arStart(k){ AR.runs[k].started = true; arNext(k); }',
     'function arStart(k){ AR.runs[k].started = true; arNext(k); }\nAR_KEYS.forEach(function(k){ AR.runs[k].started = true; });'),
    ('unread paragraphs are not covered',
     'var p = +el.dataset.p, covered = p > upto;', 'var p = +el.dataset.p, covered = false;'),
    ('the gold highlight lands on the supporting sentences, not the model proof',
     "var model = shown && q.model.indexOf(id) >= 0, near", "var model = shown && q.also.indexOf(id) >= 0, near"),
    ('a miss is told "Correct."',
     'var ok = qs.pick === q.ans;\n    h +=', 'var ok = true;\n    h +='),
    ('every answer is counted as correct',
     'if (qs.pick === q.ans) o.correct++;', 'o.correct++;'),
    ('proof is counted as found when the model was only shown',
     'if (arEv(q, qs).found) o.proof++;', 'o.proof++;'),
    ('saved picks are lost on reload',
     'cmp: !!x.cmp || pick !== null, skip: !!x.skip, pick: pick };', 'cmp: !!x.cmp || pick !== null, skip: !!x.skip, pick: null };'),
    ('saved marks are lost on reload',
     "b.q[q.n] = { ev: (x.ev || []).filter(function(id){ return typeof id === 'string'; }).slice(0, AR_MAX),", 'b.q[q.n] = { ev: [],'),
    ('starting one strategy again clears all three',
     'AR.runs[k] = arBlankRun();\n    arList(', 'AR = arBlank();\n    arList('),
    ('Next does not wait for the stems to be sorted',
     "if (st.t === 'sort') return AR_DATA.questions.every(function(q){ return r.sort[q.n] === q.needs; });", "if (st.t === 'sort') return true;"),
    ('Next does not wait for an answer',
     "if (st.t === 'q') return arQS(k, st.n).pick !== null;", "if (st.t === 'q') return true;"),
    ('Next does not wait for the labels',
     "if (st.t === 'map') return AR_DATA.labels.every(function(_, j){ return !!r.shown[j + 1]; });", "if (st.t === 'map') return true;"),
    ('any group is accepted when sorting',
     "var pick = r.sort[q.n], ok = pick === q.needs; if (ok) done++;", "var pick = r.sort[q.n], ok = !!pick; if (ok) done++;"),
    # the page guards this twice (the passage stops listening, and the handler checks again), so both guards go
    ('sentences can still be marked after comparing',
     [("var qs = arQS(k, st.n); if (qs.cmp) return;\n    var i = qs.ev.indexOf(id);", "var qs = arQS(k, st.n);\n    var i = qs.ev.indexOf(id);"),
      ("if (!pass || !pass.classList.contains('tap')) return;", "if (!pass) return;")], None),
    ('the passage ignores the keyboard',
     "pass.addEventListener('click', arPassEvent); pass.addEventListener('keydown', arPassEvent);", "pass.addEventListener('click', arPassEvent);"),
    ('the floating results button sits on the strategy tabs',
     'body.ar-walking .rkg-fab { display: none !important; }', ''),
    ('a choice is too wide for a phone',
     '.para.covered p { display: none; }', '.para.covered p { display: none; }\n.ch { min-width: 520px; }'),
    ('the passage is not a scrolling box on a phone question',
     '.walk.mode-q .walk-passage { position: sticky; top: 0; z-index: 20; max-height: 46vh;', '.walk.mode-q .walk-passage { position: sticky; top: 0; z-index: 20; max-height: none;'),
    ('the report leaves out the proof status',
     "L[qs.pick] + '. ' + arPlain(q.choices[qs.pick]) + proof : ''", "L[qs.pick] + '. ' + arPlain(q.choices[qs.pick]) : ''"),
    ('the report leaves out the rating',
     "(r.rate ? ' (rated ' + r.rate + ' of 5)' : '')", "''"),
    ('pressing a rating twice does not clear it',
     'r.rate = r.rate === i ? 0 : i;', 'r.rate = i;'),
    ('a label can be edited after comparing',
     'inp.readOnly = done;', 'inp.readOnly = false;'),
    ('every choice shows the same reason',
     "(key ? q.right : w[1]) + '</div>';", "q.right + '</div>';"),
    ('model labels are shown under the wrong paragraphs',
     "'<b>A model label:</b> ' + AR_DATA.labels[p - 1]", "'<b>A model label:</b> ' + AR_DATA.labels[p % 7]"),
    ('the dots let a student jump past unanswered questions',
     'function arJump(k, i){ if (i <= AR.runs[k].max) arMove(k, i); }', 'function arJump(k, i){ arMove(k, i); }'),
    ('the Compare table shows answered for correct',
     "(s.answered ? s.correct + ' of ' + s.answered : '&ndash;')", "(s.answered ? s.answered + ' of ' + s.answered : '&ndash;')"),
    ('damaged saved data is not cleaned',
     'b.max = Math.min(n - 1, Math.max(0, parseInt(a.max, 10) || 0)); b.step = Math.min(b.max, Math.max(0, parseInt(a.step, 10) || 0));', 'b.max = a.max || 0; b.step = a.step || 0;'),
    ('the plain-words line belongs to another question',
     "'<div class=\"own-line\"><strong>In plain words:</strong> ' + q.own +", "'<div class=\"own-line\"><strong>In plain words:</strong> ' + arQ(1).own +"),
    ('the model proof is not scrolled into view',
     'if (sr.top < pr.top || sr.bottom > pr.bottom) arScrollPass(pass, first);', ''),
    ('choices are shown before the proof is compared',
     "'<div class=\"ev-box off\"><div class=\"ev-h\"><span class=\"ev-n\">2</span>Choose the answer</div><p style=\"margin:0;\">The four choices appear after you compare your proof with the model.</p></div>';",
     "'<div class=\"ev-box off\"><div class=\"ev-h\"><span class=\"ev-n\">2</span>Choose the answer</div>' + q.choices.map(function(c){ return '<button type=\"button\" class=\"ch\">' + c + '</button>'; }).join('') + '</div>';"),
    ('the takeaway is not saved',
     'function arTakeInput(el){ AR.take = el.value.slice(0, 600); arSave(); }', 'function arTakeInput(el){ }'),
    ('the Game Plan button opens another strategy',
     "onclick=\"goTab('qf')\">Open Questions First", "onclick=\"goTab('pp')\">Open Questions First"),
]


def run_one(args):
    i, name, old, new, page, test, chrome, tmp = args
    bad = page
    for a, b in (old if isinstance(old, list) else [(old, new)]):
        if bad.count(a) != 1:
            return name, 'COULD NOT PLANT (found %d times)' % bad.count(a), ''
        bad = bad.replace(a, b)
    path = os.path.join(tmp, 'planted_%02d.html' % i)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(bad)
    try:
        r = subprocess.run([sys.executable, test, path, chrome], capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return name, 'caught', 'the test did not finish'
    lines = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith('FAIL') or 'Error' in x]
    return name, ('caught' if r.returncode != 0 else 'MISSED'), (lines[0][:150] if lines else '')


def main(path, chrome='/usr/bin/google-chrome', workers=4, only=''):
    page = open(path, encoding='utf-8').read()
    test = os.path.join(HERE, 'test_act_reading.py')
    tmp = tempfile.mkdtemp()
    jobs = [(i, name, old, new, page, test, chrome, tmp) for i, (name, old, new) in enumerate(PLANTED) if only in name]
    caught = 0
    with ThreadPoolExecutor(max_workers=int(workers)) as ex:
        for name, result, first in ex.map(run_one, jobs):
            if result == 'caught':
                caught += 1
                print('caught  %-70s %s' % (name, first))
            else:
                print('%s: %s' % (result, name))
    print('%d of %d planted browser errors caught' % (caught, len(jobs)))
    return 0 if caught == len(jobs) else 1


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:5]))
