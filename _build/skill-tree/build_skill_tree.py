#!/usr/bin/env python3
"""build_skill_tree.py: writes the SAT Skill Tree page.

    python3 build_skill_tree.py LIBRARY_ROOT [--platform DIR] [--out FILE] [--check]

LIBRARY_ROOT is the learning-curve-collective-resources folder (the sheets are read from it).
--platform is the diagnostic platform folder holding skill-map.json, mistakes.json and tags/ (default: the folder
above this one). --out defaults to LIBRARY_ROOT/test-prep/sat/SAT-Skill-Tree.html. --check builds and prints the
counts without writing.

How the page knows what a student did: it changes no sheet. Every tagged sheet already saves the student's answers in
the browser (localStorage) under its own key. The page reads those saved answers and joins each one to its tag
(skill, difficulty, mistake of each wrong choice). This script works out, for every sheet, where each tagged question
sits in that sheet's saved state:

  math kit   key  <sheet>:progress   mic[i] Quick Check i+1; fl / mc ['f<sec>_<item>'] Skill Practice; g.answers[i]
             SAT-Style Practice i+1; ch[i] Challenge i+1; cx['i_j'] its extra rep; mc['x<i>'] Exit Ticket i+1
  verbal kit key  lcc-rk:<sheet>:progress   s.ans[n] = choice number of Practice Section question n. Lesson
             questions, quick items and the Exit Ticket are not saved by the sheet, so the tree cannot see them.
  AF kit     key  lcc:algebra-foundations-N:v1   a[id] = {ok, ...} for each numbered question

The page keeps its own dated history under the key lcc-skill-tree:events:v1: each time it opens it compares the
sheets' saved answers with what it saw last time and records every new or changed answer as an event. Levels are
worked out from those events (the rule is levelOf and tallySkills in template.html, and the spec is
https://claude.ai/artifact/4AZR71GduBCtvq5S2u8wsX).

A sheet whose questions do not line up with its tag file stops the build with a message.
"""
import glob, json, os, re, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
LETTERS = 'ABCDEFGH'
DIFF = {'easy': 0, 'medium': 1, 'hard': 2}


def die(msg):
    sys.exit('build_skill_tree: ' + msg)


def js_array(page, name, path):
    m = re.search(r'^(?:var|const|let) %s = (.*);\s*$' % name, page, re.M)
    if not m:
        die('%s: no %s array' % (path, name))
    return json.loads(m.group(1))


def mistake_of(v):
    return v if isinstance(v, str) else v.get('mistake', 'unclassified')


def qrec(q, n_choices=None, correct=None):
    """One question as the page needs it: s skill, d difficulty, and for a choice question c the correct choice number
    and m {choice number: mistake id}; for a typed one w [[value, mistake id]]."""
    r = {'s': q['skill'], 'd': DIFF.get(q.get('difficulty'), 0)}
    if q.get('format') == 'choice':
        ans = str(q['answer'])
        keys = [ans] + list(q.get('choices', {}))
        num = all(k.isdigit() for k in keys)
        idx = (lambda k: int(k) - 1) if num else (lambda k: LETTERS.index(k))
        r['c'] = idx(ans)
        r['m'] = {str(idx(k)): mistake_of(v) for k, v in q.get('choices', {}).items()}
        gaps = {str(idx(k)): v['gap'] for k, v in q.get('choices', {}).items() if isinstance(v, dict) and v.get('gap')}
        if gaps:
            r['g'] = gaps
        if correct is not None and correct != r['c']:
            die('%s: the tag file says choice %s is correct, the page says %s' % (q['id'], r['c'], correct))
    elif q.get('wrong'):
        r['w'] = [[str(w['value']), w.get('mistake', 'unclassified')] + ([w['gap']] if w.get('gap') else []) for w in q['wrong']]
    return r


def math_source(tag, page, path):
    byid = {q['id'].split(':', 1)[1]: q for q in tag['questions']}
    used, out = set(), {}

    def put(loc, tid, correct=None, accept=None):
        q = byid.get(tid)
        if q is None:
            die('%s: the page has a question %s that the tag file lacks' % (path, tid))
        used.add(tid)
        r = qrec(q, correct=correct)
        if accept is not None and 'c' not in r:
            r['a'] = [str(a) for a in accept]
        out[loc] = r

    for i, s in enumerate(js_array(page, 'STEPS', path)):
        mi = s['micro']
        put('mic:%d' % i, 'quick-%02d' % (i + 1), mi.get('correct') if mi.get('opts') is not None else None)
    n = 0
    for si, sec in enumerate(js_array(page, 'FLUENCY', path)):
        for ii, it in enumerate(sec['items']):
            n += 1
            put('f%d_%d' % (si, ii), 'skill-%02d' % n, it.get('correct') if it.get('opts') is not None else None)
    for i, p in enumerate(js_array(page, 'GAUNTLET', path)):
        mc = p.get('options') is not None
        put('g:%d' % i, 'practice-%02d' % (i + 1), p.get('correct') if mc else None, None if mc else p['accept'])
    for i, p in enumerate(js_array(page, 'CHALLENGE', path)):
        put('ch:%d' % i, 'challenge-%02d' % (i + 1), p.get('correct') if p.get('options') is not None else None)
        for j, x in enumerate(p.get('extras', [])):
            put('cx:%d_%d' % (i, j), 'challenge-%02d%s' % (i + 1, 'abc'[j]), x.get('correct') if x.get('opts') is not None else None)
    for i, it in enumerate(js_array(page, 'EXIT', path)):
        put('x%d' % i, 'exit-%02d' % (i + 1), it.get('correct') if it.get('opts') is not None else None)
    left = sorted(set(byid) - used)
    if left:
        die('%s: tagged questions the page lacks: %s' % (path, ', '.join(left[:8])))
    m = re.search(r"RK_RULE_KEY\s*=\s*'([^']+):rule'", page)
    if not m:
        die('%s: no storage key' % path)
    # most sheets save under <sheet>:progress; a sheet whose saved answers changed shape once uses another ending (progress2)
    k = re.search(r"RK_KEY\s*=\s*RK_RULE_KEY\.replace\(/:rule\$/,\s*'(:[A-Za-z0-9]+)'\)", page)
    return {'kit': 'math', 'key': m.group(1) + (k.group(1) if k else ':progress'), 'q': out, 'seen': len(out), 'tagged': len(byid)}


def verbal_source(tag, page, path):
    byid = {q['id'].split(':', 1)[1]: q for q in tag['questions']}
    m = re.search(r'\b(?:var|const|let) KEY\s*=\s*(\[.*?\]);', page, re.S)
    cfg = re.search(r'var RK_CFG = (\{.*?\});', page)
    if not m or not cfg:
        die('%s: no answer key or storage key' % path)
    out = {}
    for k in json.loads(m.group(1)):
        q = byid.get('practice-%02d' % k['n'])
        if q is None:
            die('%s: Practice Section question %s has no tag' % (path, k['n']))
        out[str(k['n'])] = qrec(q, correct=k['ans'])
    # Everything outside the Practice Section is saved in s.sk under the page's own id (see "What a sheet saves" in
    # _build/grammar-commas/README.md): lq<N> is tag lesson-NN, exit<N> is exit-NN, sp<N> is drill-NN, and a quick item
    # keeps its id (skA1, tiG1). The apostrophe tree's explorer items save no record, so they stay out.
    names = {'lesson': 'lq', 'exit': 'exit', 'drill': 'sp'}
    for tid, q in byid.items():
        m = re.match(r'(practice|explorer|lesson|exit|drill)-(\d+)$', tid)
        if m and m.group(1) in ('practice', 'explorer'):
            continue
        sid = names[m.group(1)] + str(int(m.group(2))) if m else tid
        if not m and not re.search(r'\b' + re.escape(tid) + r'\b', page):
            die('%s: tagged quick item %s is not on the page' % (path, tid))
        out[sid] = qrec(q)
    return {'kit': 'verbal', 'key': json.loads(cfg.group(1))['key'], 'q': out, 'seen': len(out), 'tagged': len(byid)}


def af_source(tag, page, path):
    m = re.search(r'"storage":\s*"([^"]+)"', page)
    if not m:
        die('%s: no storage key' % path)
    ids = set(re.findall(r'"id":\s*"([^"]+)"', page))
    out = {}
    for q in tag['questions']:
        tid = q['id'].split(':', 1)[1]
        if tid in ids:
            r = {'s': q['skill'], 'd': DIFF.get(q.get('difficulty'), 0)}
            out[tid] = r
    if len(out) < 0.8 * len(tag['questions']):
        die('%s: only %d of %d tagged questions found on the page' % (path, len(out), len(tag['questions'])))
    return {'kit': 'af', 'key': m.group(1) + ':v1', 'q': out, 'seen': len(out), 'tagged': len(tag['questions'])}


def build(lib, platform):
    smap = json.load(open(os.path.join(platform, 'skill-map.json'), encoding='utf-8'))
    mk = json.load(open(os.path.join(platform, 'mistakes.json'), encoding='utf-8'))
    skill_ids = {s['id'] for s in smap['microskills']}
    out_dir = 'test-prep/sat'

    def href(folder, fname):
        return fname if folder == out_dir else os.path.relpath(os.path.join(folder, fname), out_dir).replace(os.sep, '/')

    sheets = {}
    for code, sh in smap['sheets'].items():
        folder = 'algebra-foundations' if sh['kind'].startswith('af') else out_dir
        ok = bool(sh.get('file')) and os.path.exists(os.path.join(lib, folder, sh['file']))
        sheets[code] = {'t': sh['title'], 'h': href(folder, sh['file']) if ok else None}
    code_of = {s['h']: c for c, s in sheets.items() if s['h']}

    sources, problems = [], []
    for tf in sorted(glob.glob(os.path.join(platform, 'tags', '*.json'))):
        tag = json.load(open(tf, encoding='utf-8'))
        path = os.path.join(lib, tag['file'])
        if not os.path.exists(path):
            problems.append('%s: sheet not in the library, left out' % tag['file'])
            continue
        page = open(path, encoding='utf-8').read()
        if 'function rkSnapshot' in page:
            src = math_source(tag, page, tag['file'])
        elif 'RK_ADAPTER' in page:
            src = verbal_source(tag, page, tag['file'])
        elif '"storage"' in page:
            src = af_source(tag, page, tag['file'])
        else:
            die('%s: a kind of sheet this script does not know' % tag['file'])
        bad = sorted({r['s'] for r in src['q'].values()} - skill_ids)
        if bad:
            die('%s: skills not in the map: %s' % (tag['file'], ', '.join(bad[:6])))
        folder, fname = os.path.split(tag['file'])
        src.update({'src': tag['source'], 't': tag['title'], 'h': href(folder, fname)})
        src['code'] = code_of.get(src['h'])
        sources.append(src)

    older = mk.get('older_ids', {})
    used = set()
    for s in sources:
        for r in s['q'].values():
            for k, v in list(r.get('m', {}).items()):
                r['m'][k] = older.get(v, v)
            for w in r.get('w', []):
                w[1] = older.get(w[1], w[1])
            used |= set(r.get('m', {}).values()) | {w[1] for w in r.get('w', [])}
    mistakes = {}
    for t in mk['types']:
        mistakes[t['id']] = {'l': t['label'], 'c': t.get('check', '')}
    for m in mk['mistakes']:
        if m['id'] in used:
            mistakes[m['id']] = {'l': m['label'], 'c': m.get('check', '')}
            if m.get('points_to') in skill_ids:
                mistakes[m['id']]['p'] = m['points_to']
    for s in sources:
        for r in s['q'].values():
            for k, g in list(r.get('g', {}).items()):
                if g not in skill_ids:
                    del r['g'][k]
            for w in r.get('w', []):
                if len(w) > 2 and w[2] not in skill_ids:
                    del w[2]
    u = mk['unclassified']
    mistakes['unclassified'] = {'l': u['label'], 'c': u.get('check', '')}
    unknown = sorted(x for x in used if x not in mistakes and x.split('.')[0] not in mistakes)
    if unknown:
        problems.append('mistake ids not in the list (shown by their type): ' + ', '.join(unknown[:10]))

    skills = []
    for s in smap['microskills']:
        skills.append({'id': s['id'], 'n': s['name'], 'c': s['concept'], 'need': s.get('needs', []), 'tier': {'Common': 'C', 'Regular': 'M', 'Rare': 'R'}.get(s.get('tier'), 'M'),
                       't': [[t['sheet'], t.get('rule', '')] for t in s.get('taught', [])], 'lv': s.get('tree_level', 0)})
    data = {
        'built': datetime.date.today().isoformat(), 'map': smap.get('version', ''),
        'domains': {k: {'l': v['label'], 'sec': v['section']} for k, v in smap['domains'].items()},
        'cb': {k: {'l': v.get('full') or v['label'], 's': v['label'], 'd': v['domain']} for k, v in smap['skills'].items()},
        'concepts': {k: {'l': v['label'], 'k': v['skill']} for k, v in smap['concepts'].items()},
        'skills': skills, 'sheets': sheets, 'mistakes': mistakes,
        'sources': [{k: s[k] for k in ('src', 'kit', 'key', 't', 'h', 'code', 'q')} for s in sources],
    }
    # Groups: one more layer of branches on long branches of the tree (groups.json beside this script). Display only.
    gpath = os.path.join(HERE, 'groups.json')
    if os.path.exists(gpath):
        groups, placed = {}, set()
        for k, glist in json.load(open(gpath, encoding='utf-8'))['groups'].items():
            if k not in smap['skills']:
                die('groups.json: no College Board skill %s in the map' % k)
            groups[k] = []
            for g in glist:
                for c in g['concepts']:
                    if c not in smap['concepts'] or smap['concepts'][c]['skill'] != k:
                        die('groups.json: topic %s is not on the branch %s' % (c, k))
                    if c in placed:
                        die('groups.json: topic %s is in two groups' % c)
                    placed.add(c)
                groups[k].append({'l': g['label'], 'c': g['concepts']})
        data['groups'] = groups
    # The free SAT/PSAT Diagnostic: only the skill and difficulty of each question go into the page. Its choice tags would
    # give away the answer key the diagnostic hides, so they stay out (the page uses the right or wrong marks in the student's
    # own saved result). Tags live in PLATFORM/diagnostic-tags/, outside tags/.
    dpath = os.path.join(platform, 'diagnostic-tags', 'sat-psat-diagnostic.json')
    if os.path.exists(dpath):
        dt = json.load(open(dpath, encoding='utf-8'))
        dpage = os.path.join(lib, dt['file'])
        if not os.path.exists(dpage):
            problems.append('%s: diagnostic page not in the library, left out' % dt['file'])
        else:
            m = re.search(r'const TESTID="([^"]+)"', open(dpage, encoding='utf-8').read())
            if not m or m.group(1) not in dt['title']:
                die('%s: the page\'s TESTID does not match the tag file (%s)' % (dt['file'], dt['title']))
            known = {x['id'] for x in skills}
            dq = {}
            for q in dt['questions']:
                loc = q['id'].split(':', 1)[1]                      # rw-01 .. rw-29, math-01 .. math-21
                if q['skill'] not in known:
                    die('%s: skill %s is not in the skill map' % (q['id'], q['skill']))
                dq[loc] = {'s': q['skill'], 'd': {'easy': 0, 'medium': 1, 'hard': 2}.get(q.get('difficulty'), 1)}
            data['diag'] = {'src': dt['source'], 'key': 'lcc-last-submission-' + m.group(1), 't': 'SAT/PSAT Diagnostic',
                            'h': os.path.relpath(dpage, os.path.join(lib, 'test-prep', 'sat')).replace(os.sep, '/'), 'q': dq}
    stats = {'sheets': len(sources), 'tagged': sum(s['tagged'] for s in sources), 'seen': sum(s['seen'] for s in sources),
             'skills': len(skills), 'skills_seen': len({r['s'] for s in sources for r in s['q'].values()}),
             'per_sheet': [(s['src'], s['kit'], s['seen'], s['tagged']) for s in sources], 'problems': problems}
    return data, stats


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    lib = args[0]
    opt = lambda name, default: argv[argv.index(name) + 1] if name in argv else default
    platform = opt('--platform', os.path.dirname(HERE))
    out = opt('--out', os.path.join(lib, 'test-prep', 'sat', 'SAT-Skill-Tree.html'))
    data, stats = build(lib, platform)
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    logo = open(os.path.join(HERE, 'logo.txt'), encoding='utf-8').read().strip()
    blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    if tpl.count('/*DATA*/null') != 1 or tpl.count('LOGO_SRC') != 1:
        die('template.html needs one /*DATA*/null and one LOGO_SRC')
    page = tpl.replace('/*DATA*/null', blob).replace('LOGO_SRC', logo)
    checks = opt('--checks', '')
    if checks:
        # a private copy with unpublished check questions inside: never written into the library
        if '--out' not in argv or os.path.abspath(out).startswith(os.path.abspath(lib) + os.sep):
            die('--checks writes a private copy: give --out a path outside the library')
        pack = json.load(open(checks, encoding='utf-8'))
        page = page.replace('var D = ', 'window.LCC_SKILL_TREE_CHECKS = %s;\nvar D = ' % json.dumps(pack, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'), 1)
    print('%d sheets, %d tagged questions, %d the tree can see, %d of %d skills have a question the tree can see'
          % (stats['sheets'], stats['tagged'], stats['seen'], stats['skills_seen'], stats['skills']))
    for p in stats['problems']:
        print('note:', p)
    if '--verbose' in argv:
        for row in stats['per_sheet']:
            print('  %-62s %-6s %3d of %3d' % row)
    if '--check' not in argv:
        open(out, 'w', encoding='utf-8').write(page)
        print('wrote %s (%d KB)' % (out, len(page.encode()) // 1024))


if __name__ == '__main__':
    main(sys.argv[1:])
