#!/usr/bin/env python3
"""Planted-error tests for verify_apostrophes.py.

    python3 planted_apostrophes.py apostrophes_items.json ../../test-prep/sat/SAT-Grammar-6-Apostrophes.html
    python3 planted_apostrophes.py --sources ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html \
        ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py

Each test plants one error in a copy of the items or of the page (a changed key, a changed answer choice,
a missing clue, a changed tree path, a changed word on the page) and runs the checker. The checker has to
report every one. The untouched copies have to pass. With --sources the errors go into copies of the
builder's own files, the sheet is rebuilt in a temporary folder, and the checker runs on the rebuilt sheet.
"""
import copy
import json
import re
import sys

import verify_apostrophes as V


def flip(word):
    """A different form of the same word: move or drop the apostrophe."""
    if word.endswith("'s"):
        return word[:-2] + "s'"
    if word.endswith("'"):
        return word[:-1]
    if "'" in word:
        return word.replace("'", '')
    return word + "'"


def item_plants(data):
    """(name, changed data) for every planted error in the items file."""
    for n, it in enumerate(data['items']):
        w, spec = it['where'], V.SPEC[it['where']]

        def mut(label, **kw):
            d = copy.deepcopy(data)
            d['items'][n].update(kw)
            return ('%s: %s' % (w, label), d)

        if isinstance(spec, V.Item):
            for k in range(len(it['choices'])):
                if k != it['ans']:
                    yield mut('key moved to %s' % 'ABCD'[k], ans=k)
            ch = list(it['choices'])
            last = ch[it['ans']].rstrip('.').split(' ')[-1]
            ch[it['ans']] = ch[it['ans']].replace(last, flip(last))
            if ch[it['ans']] not in it['choices']:
                yield mut('keyed choice changed to %r' % ch[it['ans']], choices=ch)
            for s in spec.slots:
                if s.clue:
                    yield mut('clue %r removed' % s.clue, text=it['text'].replace(s.clue, 'XX'))
        elif isinstance(spec, V.T):
            for k in range(4):
                if k != it['ans']:
                    yield mut('path moved to %d' % k, ans=k)
            yield mut('word changed', word=flip(it['word']))
            if w.startswith('tree'):
                yield mut('owner changed', owner=it['owner'] + 's')
                yield mut('phrase names another owner', text=it['text'].rsplit(' ', 1)[0] + ' owls')
                yield mut('frame names another thing', frame='the ___ gate')
            else:
                yield mut('explorer word changed', text=it['text'] + 's')
        elif isinstance(spec, V.Spot):
            for k in range(len(it['choices'])):
                if k != it['ans']:
                    yield mut('key moved to word %d' % k, ans=k)
            yield mut('fix changed', fix=it['fix'] + "'")
            good = [k for k in range(len(it['choices'])) if k != it['ans']][0]
            ch2 = list(it['choices'])
            ch2[good] = flip(ch2[good])
            yield mut('a second incorrect word planted', choices=ch2)
        elif isinstance(spec, (V.Owns, V.Which)):
            for k in range(len(it['choices'])):
                if k != it['ans']:
                    yield mut('key moved to %d' % k, ans=k)
    for n, s in enumerate(data['skill']):
        d = copy.deepcopy(data)
        d['skill'][n]['correct'] = 'XX ' + flip(s['correct'].split(' ')[0]) + ' XX'
        yield ('skill %s: report answer changed' % s['id'], d)
    d = copy.deepcopy(data)
    del d['items'][5]
    yield ('an item removed', d)
    d = copy.deepcopy(data)
    d['items'].append(copy.deepcopy(d['items'][5]))
    yield ('an item doubled', d)


def page_plants(data, src):
    """(name, changed page) for every planted error on the page."""
    m = re.search(r'var KEY = (\[.*?\]);', src)
    key = json.loads(m.group(1))
    for q in range(len(key)):
        k2 = copy.deepcopy(key)
        k2[q]['ans'] = (k2[q]['ans'] + 1) % 4
        yield ('page key Q%d moved' % (q + 1), src[:m.start(1)] + json.dumps(k2) + src[m.end(1):])
    for mm in re.finditer(r'<div class="lq[^"]*"[^>]*data-ans="(\d)"', src):
        yield ('worked question key changed at %d' % mm.start(), src[:mm.start(1)] + str((int(mm.group(1)) + 1) % 4) + src[mm.end(1):])
    for mm in re.finditer(r'<div class="sk[^"]*"[^>]*?id="(sk[A-D]\d|ti[A-Z]\d)"[^>]*?data-ans="(\d)"|<div[^>]*?id="(sk[A-D]\d|ti[A-Z]\d)"[^>]*?data-ans="(\d)"', src):
        g = 2 if mm.group(2) is not None else 4
        yield ('item %s key changed' % (mm.group(1) or mm.group(3)), src[:mm.start(g)] + str((int(mm.group(g)) + 1) % 3) + src[mm.end(g):])
    for mm in re.finditer(r'data-word="([^"]+)"', src):
        yield ('tree word changed at %d' % mm.start(), src[:mm.start(1)] + 'owls&rsquo;' + src[mm.end(1):])
    for mm in re.finditer(r'data-leaf="(\d)"', src):
        yield ('explorer path changed at %d' % mm.start(), src[:mm.start(1)] + str((int(mm.group(1)) + 1) % 4) + src[mm.end(1):])
    for mm in re.finditer(r'data-form="([^"]+)"', src):
        yield ('explorer form changed at %d' % mm.start(), src[:mm.start(1)] + 'owls&rsquo;' + src[mm.end(1):])
    # the last bold word of each walkthrough
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(src, 'html.parser')
    for q in soup.find_all('div', class_='lq'):
        if 'exitq' in q.get('class', []):
            continue
        nxt = q.find_next_sibling('div')
        last = nxt.find_all('strong')[-1]
        raw = str(last)
        k = src.rfind(raw, 0, src.find(str(q.find_next('div', class_='lq')) if q.find_next('div', class_='lq') else '</body>'))
        if k < 0:
            k = src.find(raw)
        yield ('walkthrough ending changed at %d' % k, src[:k] + '<strong>owls</strong>' + src[k + len(raw):])
    for word, to in [('bird&rsquo;s', 'birds&rsquo;'), ('children&rsquo;s', 'childrens&rsquo;s'), ('the hawk&rsquo;s', 'the hawk&rsquo;s&rsquo;'), ('its banks', 'it&rsquo;z banks')]:
        k = src.find(word, src.find('<body'))
        yield ('word on the page changed: %s to %s' % (word, to), src[:k] + to + src[k + len(word):])
    k = src.find('<p', src.find('id="tab-tree"') if 'id="tab-tree"' in src else src.find('<body'))
    k = src.find('>', k) + 1
    yield ('unreviewed apostrophe word added', src[:k] + 'The walrus&rsquo;s tusks. ' + src[k:])
    yield ('em dash added', src[:k] + 'One owner \u2014 one mark. ' + src[k:])
    # a practice choice changed on the page only
    mm = re.search(r'(<label class="choice"[^>]*>.*?<span class="hl-zone">)([^<]+)(</span>)', src, flags=re.S)
    yield ('practice choice text changed on the page', src[:mm.start(2)] + 'owls' + src[mm.end(2):])
    for mm in list(re.finditer(r'<button[^>]*class="spot-c wsp"[^>]*data-note="([^"]+)"', src))[:6]:
        yield ('note removed from a correct gold word at %d' % mm.start(), src[:mm.start(1)] + src[mm.end(1):])
    for mm in list(re.finditer(r'data-full="([^"]+)"', src))[:40:5]:
        yield ('written-out sentence changed at %d' % mm.start(), src[:mm.start(1)] + 'The owls&rsquo; nest.' + src[mm.end(1):])


SOURCE_PLANTS = [
    # (file, text in the source, what to plant)
    ('content_apostrophes.py', """'farmers', "farmers's"], 2, PP""", """'farmers', "farmers's"], 0, PP"""),
    ('content_apostrophes.py', """['hummingbirds', "hummingbird's", "hummingbirds'",""", """['hummingbirds', "hummingbirds'", "hummingbird's","""),
    ('content_apostrophes.py', "q('The two ___ notes agree", "q('The ___ notes agree"),
    ('content_apostrophes.py', """["it's", "its'", 'their', 'its'], 3, PR""", """["it's", "its'", 'their', 'its'], 0, PR"""),
    ('content_apostrophes.py', """'the hawks', 'hawks', 3, "hawks'",""", """'the hawks', 'hawks', 1, "hawks'","""),
    ('content_apostrophes.py', """'the children', 'children', 2, "children's",""", """'the children', 'children', 2, "childrens'","""),
    ('content_apostrophes.py', """original course.", 1, 'maps',""", """original course.", 0, 'maps',"""),
    ('content_apostrophes.py', """from the {orchard's} edge.", 0, 'its',""", """from the {orchard's} edge.", 0, "its'","""),
    ('content_apostrophes.py', """{They're} repairing the {bridge's} railings""", """{They're} repairing the {bridges} railings"""),
    ('content_apostrophes.py', """['its', "it's", "its'"], 0,\n""", """['its', "it's", "its'"], 1,\n"""),
    ('content_apostrophes.py', """["team's", 'teams', "teams'", "teams's"], 2,""", """["team's", 'teams', "teams'", "teams's"], 0,"""),
    ('content_apostrophes.py', """takes the apostrophe alone: <strong>ferries'</strong>.""", """takes the apostrophe alone: <strong>ferry's</strong>."""),
    ('content_apostrophes.py', """chip('directors')), WO, 2,""", """chip('directors')), WO, 0,"""),
    ('content_apostrophes.py', """('classes', 3, "classes'")""", """('classes', 1, "classes's")"""),
    ('lib_apos.py', """leaf(3, 'Yes', "add ' alone", "birds'")""", """leaf(3, 'Yes', "add 's", "birds's")"""),
    ('lib_apos.py', """leaf(1, 'Yes', "add 's", "class's")""", """leaf(1, 'Yes', "add ' alone", "class'")"""),
    ('lib_apos.py', """% (sid, leaf, attr_html(word),""", """% (sid, 3 - leaf, attr_html(word),"""),
]


def source_plants(shell, kit):
    """Plant each error in a copy of the builder's sources, rebuild, and run the checker on the rebuilt sheet."""
    import os
    import shutil
    import subprocess
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    shell, kit = os.path.abspath(shell), os.path.abspath(kit)
    missed, n = [], 0
    for fname, old, new in [(None, None, None)] + SOURCE_PLANTS:
        tmp = tempfile.mkdtemp(prefix='apos_plant_')
        try:
            for f in os.listdir(here):
                if f.endswith(('.py', '.js', '.css', '.txt')):
                    shutil.copy(os.path.join(here, f), tmp)
            if fname:
                path = os.path.join(tmp, fname)
                s = open(path, encoding='utf-8').read()
                if s.count(old) != 1:
                    missed.append('%s: %r is in the source %d times, so nothing was planted' % (fname, old[:50], s.count(old)))
                    n += 1
                    continue
                open(path, 'w', encoding='utf-8').write(s.replace(old, new))
            r = subprocess.run([sys.executable, 'build_sheet.py', 'content_apostrophes', shell, kit, tmp], cwd=tmp, capture_output=True, text=True)
            caught = r.returncode != 0                      # the builder's own asserts count as caught
            if not caught:
                r = subprocess.run([sys.executable, 'verify_apostrophes.py', 'apostrophes_items.json', 'SAT-Grammar-6-Apostrophes.html'], cwd=tmp, capture_output=True, text=True)
                caught = r.returncode != 0
            if fname is None:
                if caught:
                    print('The untouched sources do not pass:', (r.stdout + r.stderr)[-600:])
                    return 1
                continue
            n += 1
            if not caught:
                missed.append('%s: %r' % (fname, new[:60]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    for name in missed:
        print('MISSED', name)
    print('%d errors planted in the sources and rebuilt: %d caught, %d missed' % (n, n - len(missed), len(missed)))
    return 1 if missed else 0


def main(argv):
    if argv[1] == '--sources':
        return source_plants(argv[2], argv[3])
    data = json.load(open(argv[1], encoding='utf-8'))
    src = open(argv[2], encoding='utf-8').read()
    clean = V.check_items(data) + V.check_page(data, src)
    if clean:
        print('The untouched sheet does not pass:', clean[:5])
        return 1
    missed, n = [], 0
    for name, d in item_plants(data):
        n += 1
        if not V.check_items(d):
            missed.append(name)
    n_items = n
    for name, s2 in page_plants(data, src):
        n += 1
        if s2 == src:
            missed.append(name + ' (the plant changed nothing)')
        elif not V.check_page(data, s2):
            missed.append(name)
    for name in missed:
        print('MISSED', name)
    print('%d planted errors (%d in the items, %d on the page): %d caught, %d missed' % (n, n_items, n - n_items, n - len(missed), len(missed)))
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
