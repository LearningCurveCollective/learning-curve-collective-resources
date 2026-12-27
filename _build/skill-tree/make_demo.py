#!/usr/bin/env python3
"""Write a private copy of the built Skill Tree page with a pack of check questions inside.

    python3 make_demo.py BUILT_PAGE PACK.json OUT.html [MISTAKES.json]

BUILT_PAGE is a built SAT-Skill-Tree.html. PACK.json is { v: 1, concepts: { conceptId: { questions: [...] } } }.
The copy holds unpublished questions, so OUT must not be inside the library folder (a public repository).
Named mistakes that the pack's choices use and the page does not hold (no sheet uses them yet) are added to the pack
from MISTAKES.json (default: data/mistakes.json or ../mistakes.json beside this script), so their labels show.
Sheet links in the copy only work when it sits beside the sheets, so treat it as a demo of the check itself.
"""
import json, os, sys

page, pack, out = sys.argv[1:4]
if 'learning-curve-collective-resources' in os.path.abspath(out):
    sys.exit('make_demo: OUT is inside the library folder; choose a private place')
html = open(page, encoding='utf-8').read()
if html.count('\nvar D = ') != 1 or 'window.LCC_SKILL_TREE_CHECKS = {' in html:
    sys.exit('make_demo: %s is not a plain built Skill Tree page' % page)
data = json.load(open(pack, encoding='utf-8'))
here = os.path.dirname(os.path.abspath(__file__))
mfile = sys.argv[4] if len(sys.argv) > 4 else next((f for f in (os.path.join(here, 'data', 'mistakes.json'), os.path.join(here, '..', 'mistakes.json')) if os.path.exists(f)), None)
added = 0
if mfile:
    line = next(l for l in html.split('\n') if l.startswith('var D = '))
    D = json.loads(line[len('var D = '):].rstrip().rstrip(';'))
    skill_ids = {k['id'] for k in D['skills']}
    named = {m['id']: m for m in json.load(open(mfile, encoding='utf-8'))['mistakes']}
    extra = dict(data.get('mistakes') or {})
    for c in data['concepts'].values():
        for q in c.get('questions', []):
            for ch in (q.get('choices') or []) + (q.get('wrong') or []):
                k = ch.get('mistake') if isinstance(ch, dict) else None
                if k in named and k not in D['mistakes'] and k not in extra:
                    extra[k] = {'l': named[k]['label'], 'c': named[k].get('check', '')}
                    if named[k].get('points_to') in skill_ids:
                        extra[k]['p'] = named[k]['points_to']
                    added += 1
    if extra:
        data['mistakes'] = extra
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
open(out, 'w', encoding='utf-8').write(html.replace('\nvar D = ', '\nwindow.LCC_SKILL_TREE_CHECKS = %s;\nvar D = ' % blob, 1))
n = sum(len(c.get('questions', [])) for c in json.load(open(pack, encoding='utf-8'))['concepts'].values())
print('wrote %s with %d check questions and %d mistake names from the list' % (out, n, added))
