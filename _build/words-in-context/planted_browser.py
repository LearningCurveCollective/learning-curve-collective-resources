"""Planted-error run for the browser tests of Words in Context: Strategy.

    python3 planted_browser.py <built sheet .html> <wic_strategy_items.json> [path to Chrome]

Each case breaks one behavior in a copy of the sheet and expects test_wic.py to fail on the matching check.
"""
import sys, os, re, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
SHEET, ITEMS = sys.argv[1], sys.argv[2]
EXTRA = sys.argv[3:4]
HERE = os.path.dirname(os.path.abspath(__file__))
H0 = open(SHEET, encoding='utf-8').read()


def sub(old, new):
    assert H0.count(old) >= 1, 'planted-error setup: text not found: ' + old[:60]
    return H0.replace(old, new)


def at_end(script):
    """Add a script just before the closing body tag (the last one: the report template inside the page has its own)."""
    i = H0.rindex('</body>')
    return H0[:i] + '<script>' + script + '</script>' + H0[i:]


CASES = [
    ('the choices never appear after a word is typed', 'reveal',
     lambda: sub("box.dataset.rev = '1'; predPaint(box); skSave();", "predPaint(box); skSave();")),
    ('a typed word is shown without escaping', 'reveal',
     lambda: sub("'Your word: <strong>' + skEsc(w) + '</strong>", "'Your word: <strong>' + w + '</strong>")),
    ('typed words are not restored after a reload', 'typed words come back after reload',
     lambda: sub("Object.keys(s.pred || {}).forEach", "Object.keys({}).forEach")),
    ('the tutor report drops the typed word', 'report shows the typed word',
     lambda: sub("' (own word: ' + w + ')'", "''")),
    ('the reset leaves typed words in place', 'skill reset clears the four sets',
     lambda: sub("delete box.dataset.rev; box.querySelector('.pred-in').value = '';", "delete box.dataset.rev;")),
    ('tap-the-clue feedback loses the plain word', ' clue ',
     lambda: sub("' A plain word for the blank: <em>' + box.dataset.mine + '</em>.'", "''")),
    ('a tap-the-clue item accepts a second answer after it is found', 'stays locked once found',
     lambda: sub("var box = el.closest('.cluq'); if (box.dataset.done === '1') return;", "var box = el.closest('.cluq');")),
    ('answer position of a quick item changed on the page', 'quick items on the page match the item data',
     lambda: re.sub(r'(id="tiS1" data-ans=")(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 3), H0)),
    ('the timer starts by itself', 'timer does not start by itself',
     lambda: at_end("window.addEventListener('load', function(){ document.querySelector('.timer-bar .btn-green').click(); });")),
    ('a passage box is wider than a phone screen', 'at 390px',
     lambda: sub('.nw { white-space: nowrap; }', '.nw { white-space: nowrap; } .txt { min-width: 520px; }')),
    ('a practice answer key entry changed', 'KEY matches the item data',
     lambda: re.sub(r'(\{"n": 7, "ans": )(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 4), H0, count=1)),
    ('the My Answers phone rule is missing', 'My Answers fits a 320px phone',
     lambda: sub('@media (max-width: 480px) { .skill-row {', '@media (max-width: 1px) { .skill-row {')),
    ('a script error on the page', 'no page errors',
     lambda: at_end("window.addEventListener('load', function(){ notDefinedAnywhere(); });")),
]


def run(case):
    name, expect, make = case
    h = make()
    assert h != H0, 'planted-error setup changed nothing: ' + name
    tmp = tempfile.mkdtemp()
    hp = os.path.join(tmp, os.path.basename(SHEET))
    open(hp, 'w', encoding='utf-8').write(h)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'test_wic.py'), hp, ITEMS] + EXTRA, capture_output=True, text=True, timeout=400)
    out = r.stdout + r.stderr
    shutil.rmtree(tmp)
    hit = r.returncode != 0 and any(l.startswith('FAIL') and expect in l for l in out.splitlines())
    return name, expect, hit, [l for l in out.splitlines() if l.startswith('FAIL')][:3] or out.splitlines()[-3:]


with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(run, CASES))
caught = 0
for name, expect, hit, lines in results:
    caught += hit
    print('%s  %s' % ('caught' if hit else 'MISSED', name))
    if not hit:
        print('        expected a failure that mentions: %s\n        got: %s' % (expect, lines))
print('%d planted errors, %d caught' % (len(CASES), caught))
sys.exit(0 if caught == len(CASES) else 1)
