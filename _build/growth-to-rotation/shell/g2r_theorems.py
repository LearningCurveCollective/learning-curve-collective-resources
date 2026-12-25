#!/usr/bin/env python3
"""Write proofkit_theorems.json for the Growth to Rotation series: the statements of every sheet's theorems, which
the proof kit shows when a later sheet cites "Sheet 1, Theorem 7".
Usage: python3 g2r_theorems.py [--check]          (run in the shell folder: _build here, shell in the library)
It reads the built parts tab1.html to tab5.html of each ../sheet-N-src folder (run that sheet's assemble.py first)
and writes the file next to this script. With --check nothing is written: the exit code says whether the file on
disk still matches the sources. A sheet's verify.py makes the same comparison for the sheets it cites."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT_DIR = os.environ.get('PROOFKIT_DIR') or next(p for p in [HERE] + [os.path.join(ROOT, '..', 'number-theory', n) for n in ('shell', 'build', '_build')]
                                                 if os.path.isfile(os.path.join(p, 'proofkit.py')))
sys.path.insert(0, KIT_DIR)
import proofkit

PARTS = ('tab1.html', 'tab2.html', 'tab3.html', 'tab4.html', 'tab5.html')
FILE = os.path.join(HERE, proofkit.THEOREMS_FILE)

def sheet_theorems(folder, texts=None):
    """{'file': the page's file name, 'theorems': {'1': {'title': .., 'html': ..}, ..}} for one sheet-N-src folder.
    The same reading as proofkit.sheet_theorems, for this series' part names. texts: {part name: text} to read in
    place of the files."""
    out = {}
    for name in PARTS:
        src = texts[name] if texts and name in texts else proofkit._rd(os.path.join(folder, name))
        for m in re.finditer(r'<div class="formula-card thm(?: [^"]*)?"[^>]*>\s*<div class="fc-title">(Theorem (\d+)\b(?:(?!</div>).)*)</div>', src, flags=re.S):
            card = src[m.end():proofkit._div_end(src, m.start())]
            card = card[:card.rindex('</div>')]
            card = re.sub(r'<p class="fc-vars"[^>]*>.*?</p>', '', card, flags=re.S)
            card = re.sub(r'<a class="ref"[^>]*>(.*?)</a>', r'\1', card, flags=re.S)
            card = re.sub(r'\s+id="[^"]*"', '', card).replace(proofkit.TOGGLE_MARK, '')
            card = proofkit.stack_keys(proofkit.unmark(' '.join(card.split())))
            title = re.sub(r'^Theorem \d+:?\s*', '', proofkit._card_title(m.group(1)))
            assert m.group(2) not in out, 'two cards for Theorem %s in %s' % (m.group(2), folder)
            out[m.group(2)] = {'title': title, 'html': card.strip()}
    f = re.search(r"""OUT = .*?['"]([A-Za-z0-9][A-Za-z0-9._-]*\.html)['"]""", proofkit._rd(os.path.join(folder, 'assemble.py')))
    assert f, 'no page file name in ' + os.path.join(folder, 'assemble.py')
    return {'file': f.group(1), 'theorems': out}

def series_theorems(root=ROOT):
    out = {}
    for d in sorted(os.listdir(root)):
        m = re.match(r'sheet-(\d+)-src$', d)
        if m and all(os.path.isfile(os.path.join(root, d, n)) for n in PARTS):
            out[m.group(1)] = sheet_theorems(os.path.join(root, d))
    return out

def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + '\n'

if __name__ == '__main__':
    data = dump(series_theorems())
    if sys.argv[1:2] == ['--check']:
        same = os.path.isfile(FILE) and proofkit._rd(FILE) == data
        print('%s is %s' % (proofkit.THEOREMS_FILE, 'up to date' if same else 'OUT OF DATE: run g2r_theorems.py and rebuild the sheets that cite it'))
        sys.exit(0 if same else 1)
    with open(FILE, 'w', encoding='utf-8') as fh:
        fh.write(data)
    print('wrote %s: %s' % (proofkit.THEOREMS_FILE, ', '.join('Sheet %s: %d theorems' % (k, len(v['theorems'])) for k, v in sorted(json.loads(data).items(), key=lambda kv: int(kv[0])))))
