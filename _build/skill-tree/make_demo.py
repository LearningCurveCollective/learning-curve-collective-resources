#!/usr/bin/env python3
"""Write a private copy of the built Skill Tree page with a pack of check questions inside.

    python3 make_demo.py BUILT_PAGE PACK.json OUT.html

BUILT_PAGE is a built SAT-Skill-Tree.html. PACK.json is { v: 1, concepts: { conceptId: { questions: [...] } } }.
The copy holds unpublished questions, so OUT must not be inside the library folder (a public repository).
Sheet links in the copy only work when it sits beside the sheets, so treat it as a demo of the check itself.
"""
import json, os, sys

page, pack, out = sys.argv[1:4]
if 'learning-curve-collective-resources' in os.path.abspath(out):
    sys.exit('make_demo: OUT is inside the library folder; choose a private place')
html = open(page, encoding='utf-8').read()
if html.count('\nvar D = ') != 1 or 'window.LCC_SKILL_TREE_CHECKS = {' in html:
    sys.exit('make_demo: %s is not a plain built Skill Tree page' % page)
blob = json.dumps(json.load(open(pack, encoding='utf-8')), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
open(out, 'w', encoding='utf-8').write(html.replace('\nvar D = ', '\nwindow.LCC_SKILL_TREE_CHECKS = %s;\nvar D = ' % blob, 1))
n = sum(len(c.get('questions', [])) for c in json.load(open(pack, encoding='utf-8'))['concepts'].values())
print('wrote %s with %d check questions' % (out, n))
