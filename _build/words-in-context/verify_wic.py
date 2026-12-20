"""Answer, clue and word-overlap checker for SAT Words in Context: Strategy.

    python3 verify_wic.py <wic_strategy_items.json> <built sheet .html> <folder with the three Words in Context sets>

It reads the item data that build_wic.py writes, the built sheet, and the three practice sets
(SAT-Words-in-Context-1/2/3), and checks:

  A  the built page agrees with the item data (answer positions, key table, counts in the copy)
  B  every SAT-style question is well formed (four different choices, one blank or one underlined word,
     the clue is in the text word for word, the plain word is not one of the choices)
  C  every explanation names the right answer in bold, quotes the clue and deals with the other choices
  D  no answer choice, list word or running text on this sheet uses one of the 120 study words
     from the practice sets (any form of the word), and no choice repeats inside the sheet
  E  no correct answer here is an answer choice in the practice sets; other overlaps are listed
  F  answer letters are balanced; the word list matches the answers; no em dash or exclamation point

Exit code 1 if any check fails. Lines marked REVIEW are for a person to read; they do not fail the run.
"""
import sys, os, re, json, html, collections

ITEMS, SHEET, SETS = sys.argv[1], sys.argv[2], sys.argv[3]
ALLOW = set(a.lower() for a in sys.argv[4:])          # words allowed to stay although they match a study word
fails, checks = [], 0


def ok(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print('FAIL  ' + msg)
    return cond


def plain(s):
    s = re.sub(r'<span class="blank"></span>', '_____', s)
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return (s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
             .replace('\u2026', '...').replace('\xa0', ' '))


def norm(s):
    return ' '.join(plain(s).split())


def words(s):
    return re.findall(r"[A-Za-z][A-Za-z'-]*", s)


SUFFIXES = ['ibility', 'ability', 'fully', 'ful', 'ious', 'ily', 'ary', 'ty', 'ization', 'isation', 'ations', 'ation', 'ments', 'ment', 'ness', 'ingly', 'edly', 'ities', 'ity', 'ions', 'ion',
            'ances', 'ance', 'ences', 'ence', 'ively', 'ive', 'ably', 'ibly', 'able', 'ible', 'ally', 'ously', 'ous',
            'ates', 'ated', 'ating', 'ate', 'ency', 'ancy', 'ents', 'ants', 'ent', 'ant', 'isms', 'ism', 'ists', 'ist', 'izes', 'ized',
            'izing', 'ize', 'ics', 'ic', 'ing', 'ies', 'ied', 'ers', 'ors', 'er', 'or', 'ed', 'es', 'ly', 'al', 's', 'y', 'e']
# relatives of study words that do not share a spelling stem with them
IRREGULAR = {'concession': 'Concede', 'concessions': 'Concede', 'presumption': 'Presume', 'presumptions': 'Presume', 'presumably': 'Presume',
             'comply': 'Compliance', 'complied': 'Compliance', 'complies': 'Compliance', 'compliant': 'Compliance',
             'renunciation': 'Renounce', 'provocation': 'Provoke', 'provocative': 'Provoke', 'pretension': 'Pretentious', 'pretense': 'Pretentious',
             'prevalent': 'Prevail', 'prevalence': 'Prevail', 'criterion': 'Criteria', 'dogma': 'Dogmatic', 'homogeneous': 'Homogenous',
             'homogeneity': 'Homogenous', 'heterogeneity': 'Heterogeneous', 'epitome': 'Epitomize', 'mimicry': 'Mimic', 'mimicked': 'Mimic',
             'mimicking': 'Mimic', 'deviant': 'Deviate', 'dispersal': 'Disperse', 'dispersion': 'Disperse', 'elusion': 'Elude',
             'indulgence': 'Indulge', 'indulgent': 'Indulge', 'inevitability': 'Inevitable', 'derivative': 'Derive', 'exploitative': 'Exploit',
             'prudential': 'Prudent', 'reciprocal': 'Reciprocate', 'reciprocity': 'Reciprocate', 'adherent': 'Adhere', 'adhesion': 'Adhere',
             'preclusion': 'Preclude', 'entrenchment': 'Entrench', 'manifestation': 'Manifest', 'nuances': 'Nuance', 'nuanced': 'Nuance',
             'latency': 'Latent', 'impediment': 'Impede', 'impediments': 'Impede', 'anomalous': 'Anomaly'}
# everyday words that only look like a form of a study word (content/contentious, fabric/fabricate)
NOT_FORMS = {'content', 'contents', 'contented', 'fabric', 'fabrics', 'hind', 'dorm', 'dorms', 'ration', 'rations'}


def cands(w):
    """The word and what is left after taking one or two common endings off it (never below four letters)."""
    w = w.lower().strip("'-")
    out, layer = {w}, {w}
    for _ in range(2):
        nxt = set()
        for x in layer:
            for suf in SUFFIXES:
                if x.endswith(suf) and len(x) - len(suf) >= 4:
                    y = x[:-len(suf)]
                    nxt.add(y)
                    if len(y) > 4 and y[-1] == y[-2]:
                        nxt.add(y[:-1])
        out |= nxt
        layer = nxt
    return out


def root(w):
    """A rough word-family key: lower case, common endings removed (never below four letters)."""
    w = w.lower().strip("'-")
    for _ in range(3):
        for suf in SUFFIXES:
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                w = w[:-len(suf)]
                break
        else:
            break
    if len(w) > 4 and w[-1] == w[-2] and w[-1] not in 'lsfe':      # stopped -> stop
        w = w[:-1]
    return w


# ---------------------------------------------------------------- the practice sets
study, set_opts, set_q = [], [], 0
set_files = sorted(f for f in os.listdir(SETS) if re.match(r'SAT-Words-in-Context-\d.*\.html$', f))
ok(len(set_files) == 3, 'expected the three Words in Context sets in %s, found %s' % (SETS, set_files))
for f in set_files:
    src = open(os.path.join(SETS, f), encoding='utf-8').read()
    W = json.loads(re.search(r'const WORDS=(\[.*?\]);', src, re.S).group(1))
    Q = json.loads(re.search(r'const QD=(\[.*?\]);', src, re.S).group(1))
    study += [w['word'] for w in W]
    set_q += len(Q)
    for q in Q:
        set_opts += [norm(o) for o in q['options']]
ok(len(study) == 120 and len(set(study)) == 120, 'expected 120 different study words, found %d' % len(set(study)))
study_roots = {}
for w in study:
    for c in cands(w):
        study_roots.setdefault(c, w)
short_opts = set(o.lower() for o in set_opts if len(o.split()) <= 2)
opt_roots = {}
for o in short_opts:
    if ' ' not in o:
        opt_roots.setdefault(root(o), o)


def study_hit(w):
    """The study word that `w` is a form of, or None."""
    lw = w.lower()
    if lw in ALLOW or lw in NOT_FORMS:
        return None
    for c in cands(lw):
        if c in study_roots:
            return study_roots[c]
    return IRREGULAR.get(lw)


# ---------------------------------------------------------------- this sheet
D = json.load(open(ITEMS, encoding='utf-8'))
META, QUICK, GLOSS, SKILL = D['meta'], D['quick'], D['gloss'], D['skill']
H = open(SHEET, encoding='utf-8').read()
body = H[H.index('<div class="container">'):H.index('<div class="footer">')]
visible = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', H, flags=re.S)
vis_text = norm(visible)

print('practice sets: %d study words, %d questions, %d answer choices (%d of one or two words)'
      % (len(study), set_q, len(set_opts), len(short_opts)))
print('this sheet: %d SAT-style questions, %d quick items, %d list words' % (len(META), len(QUICK), len(GLOSS)))

# ---- A. page agrees with the data
KEY = json.loads(re.search(r'(?:var|const|let) KEY\s*=\s*(\[.*?\]);', H, re.S).group(1))
prac = [m for m in META if m['group'] == 'practice']
ok(len(KEY) == len(prac) == 20, 'practice section: 20 questions expected, key has %d and data has %d' % (len(KEY), len(prac)))
for k, m in zip(KEY, prac):
    ok(k['ans'] == m['ans'] and m['where'] == 'practice Q%d' % k['n'], 'key for question %d does not match the data' % k['n'])
    blk = re.search(r'<div class="q" id="q%d">(.*?)<div class="q-why"' % k['n'], body, re.S)
    if ok(blk is not None, 'question %d is not on the page' % k['n']):
        shown = [norm(c) for c in re.findall(r'<span class="hl-zone">(.*?)</span><button', blk.group(1), re.S)]
        ok(shown == m['choices'], 'question %d: choices on the page differ from the data: %s' % (k['n'], shown))
        ok(norm(re.search(r'<div class="txt hl-zone">(.*?)</div>', blk.group(1), re.S).group(1)) == norm(m['text']),
           'question %d: text on the page differs from the data' % k['n'])
SKILL_ORDER = json.loads(re.search(r'SKILL_ORDER\s*=\s*(\[.*?\]);', H, re.S).group(1))
ok(set(k['skill'] for k in KEY) <= set(SKILL_ORDER), 'a practice question has a skill that is not in SKILL_ORDER')
TIME = int(re.search(r'\bTIME\s*=\s*(\d+)', H).group(1))
ok(TIME == 1200 and '20 minutes for these 20' in vis_text, 'timer: 1200 seconds and the copy should both say 20 minutes')

# inline lesson questions, in page order
lesson = [m for m in META if m['group'] == 'lesson' and not m['where'].startswith('predict ')]
lq = [(m.start(), int(m.group(1)), m.group(2)) for m in
      re.finditer(r'<div class="lq" data-ans="(\d)">(.*?)<div class="lq-fb"></div></div>', body, re.S)]
ok(len(lq) == len(lesson), 'lesson questions: %d on the page, %d in the data' % (len(lq), len(lesson)))
EXPL, NOTES = {}, {}
for (pos, ans, inner), m in zip(lq, lesson):
    shown = [norm(re.sub(r'<span class="ltr">.*?</span>', '', c)) for c in re.findall(r'<li class="lq-c[^>]*>(.*?)</li>', inner, re.S)]
    ok(ans == m['ans'] and shown == m['choices'], '%s: the page and the data differ (answer %s, choices %s)' % (m['where'], ans, shown))
    nxt = re.compile(r'<div class="(?:example|solution)-body"><div class="highlight-box">(.*?)</div></div>', re.S).search(body, pos)
    nextq = body.find('<div class="lq"', pos + 10)
    if ok(nxt is not None and (nextq < 0 or nxt.start() < nextq), '%s: no worked answer follows the question' % m['where']):
        EXPL[m['where']] = nxt.group(1)
for m in META:
    if m['where'].startswith('predict '):
        sid = m['where'].split()[1]
        t = re.search(r'<div class="sk jumpq chooseq predq" id="%s" data-ans="(\d)" data-why="(.*?)">(.*?)<div class="sk-fb">' % sid, body, re.S)
        if ok(t is not None, '%s is not on the page' % sid):
            shown = [norm(b) for b in re.findall(r'<button type="button" class="btn jump-opt"[^>]*>(.*?)</button>', t.group(3), re.S)]
            ok(int(t.group(1)) == m['ans'] and shown == m['choices'], '%s: the page and the data differ' % sid)
            EXPL[m['where']] = html.unescape(t.group(2))
            NOTES[m['where']] = [norm(html.unescape(n)) for n in re.findall(r'class="btn jump-opt" data-note="(.*?)"', t.group(3), re.S)]
    elif m['group'] == 'exit':
        n = int(m['where'].split('E')[1])
        t = re.search(r'<div class="lq exitq" id="exit%d" data-ans="(\d)" data-why="(.*?)">(.*?)<div class="lq-fb">' % n, body, re.S)
        if ok(t is not None, 'exit question %d is not on the page' % n):
            shown = [norm(re.sub(r'<span class="ltr">.*?</span>', '', c)) for c in re.findall(r'<li class="lq-c[^>]*>(.*?)</li>', t.group(3), re.S)]
            ok(int(t.group(1)) == m['ans'] and shown == m['choices'], 'exit question %d: the page and the data differ' % n)
            EXPL[m['where']] = html.unescape(t.group(2))
    elif m['group'] == 'practice':
        n = int(m['where'].split('Q')[1])
        t = re.search(r'<div class="q-why" id="why%d">(.*?)</div></div>' % n, body, re.S)
        if ok(t is not None, 'question %d has no explanation' % n):
            EXPL[m['where']] = re.sub(r'<span class="skill-tag".*?</span>', '', t.group(1), flags=re.S)
for q in QUICK:
    kind, sid = q['where'].split()
    t = re.search(r'<div class="sk [^"]*" id="%s" data-ans="(\d)"' % sid, body)
    ok(t is not None and int(t.group(1)) == q['ans'], '%s: answer position on the page differs from the data' % sid)
ok(len(SKILL) == 24 and collections.Counter(s['id'][2] for s in SKILL) == {'A': 6, 'B': 6, 'C': 6, 'D': 6},
   'Skill Practice should have four sets of six scored items')
ok(len(set(re.findall(r'<div class="sk [^"]*" id="([^"]+)"', body))) == len(QUICK) + sum(1 for m in META if m['where'].startswith('predict ')),
   'the count of quick items on the page differs from the data')
ok(set_q == 120 and '120 more questions' in vis_text, 'the copy says the sets hold 120 questions; they hold %d' % set_q)
ok(('These %d words' % len(GLOSS)) in vis_text, 'the word list count in the copy does not match the list (%d words)' % len(GLOSS))
ok(body.count('<div') == body.count('</div>'), 'unbalanced div tags: %d open, %d close' % (body.count('<div'), body.count('</div>')))
tab_links = set(re.findall(r"switchTab\((?:'|&quot;|\")([a-z0-9]+)(?:'|&quot;|\")", H))
ok(len(tab_links) == 11, 'expected links to all 11 tabs, found %d' % len(tab_links))
for tid in tab_links:
    ok('id="tab-%s"' % tid in H, 'a link points to the tab "%s", which does not exist' % tid)
SITE_SAT = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/'
sheet_links = sorted(set(re.findall(r'href="(?:%s)?((?!https?:|#|mailto:)[^"/]+\.html)"' % re.escape(SITE_SAT), body)))
ok(len(sheet_links) >= 4, 'expected links to the three sets and SAT Grammar 1, found %s' % sheet_links)
for href in sheet_links:
    ok(os.path.exists(os.path.join(SETS, href)), 'link to a sheet that is not in the folder: ' + href)

# ---- B. each question is well formed
for m in META:
    w, ch, key, text = m['where'], m['choices'], m['key'], m['text']
    ok(len(ch) == 4 and len(set(c.lower() for c in ch)) == 4 and all(c.strip() for c in ch), '%s: four different choices needed: %s' % (w, ch))
    ok(ch[m['ans']] == key, '%s: the answer position does not hold the key' % w)
    if m['kind'] == 'blank':
        ok(text.count('_____') == 1 and not m['word'], '%s: a blank question needs exactly one blank' % w)
        ok(all(len(c.split()) <= 3 for c in ch), '%s: a choice is longer than three words' % w)
    else:
        ok('_____' not in text and len(re.findall(r'\b%s\b' % re.escape(m['word']), text)) == 1, '%s: the tested word should be in the text exactly once and there should be no blank' % w)
        blk = EXPL.get(w, '')
        ok(m['word'].lower() not in [c.lower() for c in ch], '%s: the tested word is one of the choices' % w)
    ok(m['clue'] and norm(m['clue']) in norm(text), '%s: the clue is not in the text word for word: "%s"' % (w, m['clue']))
    ok('_____' not in m['clue'], '%s: the clue should not include the blank' % w)
    ok(m['mine'] and m['mine'].lower() not in [c.lower() for c in ch], '%s: the plain word "%s" is one of the choices' % (w, m['mine']))
    ok(not any(root(x) == root(key) for x in words(m['mine'])), '%s: the plain word "%s" is a form of the answer' % (w, m['mine']))
    ok(not any(root(x) == root(key) and len(x) > 3 for x in words(text)), '%s: a form of the answer "%s" is already in the text' % (w, key))
for q in QUICK:
    ok(len(set(c.lower() for c in q['choices'])) == len(q['choices']), '%s: repeated option' % q['where'])
    if q['where'].startswith('clue '):
        ok(sum(c.count('_____') for c in q['choices']) == 1, '%s: one blank expected' % q['where'])
        ok('_____' not in q['choices'][q['ans']], '%s: the clue part holds the blank' % q['where'])

# ---- C. explanations
for m in META:
    w, key = m['where'], m['key']
    E = EXPL.get(w)
    if not ok(E is not None, '%s: explanation not found' % w):
        continue
    bold = [norm(b).strip('.,:;').lower() for b in re.findall(r'<strong>(.*?)</strong>', E, re.S)]
    labels = {'clue', 'your word', 'the check', 'check'}
    named = [b for b in bold if b not in labels and not re.match(r'^\d\.', b)]
    ok(key.lower() in named, '%s: the explanation does not put the answer "%s" in bold (bold: %s)' % (w, key, named))
    others = [c for c in m['choices'] if c != key]
    ok(not any(c.lower() in named for c in others), '%s: the explanation puts another choice in bold: %s' % (w, named))
    Et = norm(E).lower()
    if w in NOTES:          # type-your-word items carry one note for each of the other choices
        notes = NOTES[w]
        ok(len(notes) == 4 and all(len(n) > 15 for i, n in enumerate(notes) if i != m['ans']) and not notes[m['ans']],
           '%s: each of the other three choices needs its own note' % w)
    else:
        missing = [c for c in others if c.lower() not in Et]
        ok(not missing, '%s: the explanation does not mention %s' % (w, missing))
    clue = norm(m['clue']).lower().rstrip('.')
    quoted = [norm(q).lower().strip('.,:; ') for q in re.findall(r'<em>(.*?)</em>', E, re.S)]
    ok(clue in Et or any(len(q.split()) >= 3 and q in clue for q in quoted),
       '%s: the explanation does not quote the clue "%s"' % (w, m['clue']))
    ok(m['mine'].lower() in Et, '%s: the explanation does not give the plain word "%s"' % (w, m['mine']))
for q in QUICK:
    sid = q['where'].split()[1]
    t = re.search(r'id="%s" data-ans="\d" data-why="(.*?)"' % sid, body, re.S)
    ok(t is not None and len(norm(html.unescape(t.group(1)))) > 20, '%s: no feedback text' % sid)

# ---- D. the 120 study words stay out; nothing repeats
choice_words = collections.defaultdict(list)          # word -> where it is a choice
for m in META:
    for c in m['choices']:
        choice_words[c.lower()].append((m['where'], c == m['key']))
generic = {'same', 'so', 'switch', 'positive', 'negative'}
for q in QUICK:
    if q['where'].startswith('choose '):
        for c in q['choices']:
            if c.lower() not in generic and not re.match(r'^[a-d] and [a-d]$', c.lower()):
                choice_words[c.lower()].append((q['where'], c == q.get('key')))
tested = set(choice_words) | set(g[0].lower() for g in GLOSS) | set(m['word'].lower() for m in META if m['word'])
for c in sorted(tested):
    hits = sorted(set(filter(None, (study_hit(x) for x in words(c)))))
    ok(not hits, 'the choice or list word "%s" uses the study word %s' % (c, hits))
copy_hits = collections.defaultdict(set)
for x in set(words(vis_text)):
    s = study_hit(x)
    if s:
        copy_hits[s].add(x)
ok(not copy_hits, 'study words in the text of the sheet: ' + '; '.join('%s (%s)' % (k, ', '.join(sorted(v))) for k, v in sorted(copy_hits.items())))
near = collections.defaultdict(set)
for x in set(words(vis_text)):
    rx = root(x)
    for r, s in study_roots.items():
        if len(r) >= 5 and len(rx) >= 5 and rx != r and (rx.startswith(r) or r.startswith(rx)) and not study_hit(x):
            near[s].add(x)
if near:
    print('REVIEW  words that begin like a study word (read each; most are different words): '
          + '; '.join('%s ~ %s' % (', '.join(sorted(v)), k) for k, v in sorted(near.items())))
sat_level = collections.defaultdict(list)
for c, uses in choice_words.items():
    if len(uses) > 1:
        sat_level[c] = uses
rep_key = {c: u for c, u in sat_level.items() if any(k for _, k in u)}
ok(not rep_key, 'an answer is used in more than one item: ' + '; '.join('%s (%s)' % (c, ', '.join(w for w, _ in u)) for c, u in sorted(rep_key.items())))
rep_other = {c: u for c, u in sat_level.items() if c not in rep_key}
ok(not rep_other, 'a choice is used in more than one item: ' + '; '.join('%s (%s)' % (c, ', '.join(w for w, _ in u)) for c, u in sorted(rep_other.items())))
fam = collections.defaultdict(set)
for c in choice_words:
    if ' ' not in c:
        fam[root(c)].add(c)
fam = {r: v for r, v in fam.items() if len(v) > 1}
if fam:
    print('REVIEW  choices from one word family: ' + '; '.join(', '.join(sorted(v)) for v in fam.values()))
keys_in_text = collections.defaultdict(set)
all_text_words = collections.defaultdict(set)
for m in META:
    for x in words(m['text']):
        all_text_words[root(x)].add(m['where'])
for m in META:
    if m['kind'] == 'blank' and ' ' not in m['key']:
        others = all_text_words.get(root(m['key']), set()) - {m['where']}
        if others:
            keys_in_text[m['key']] |= others
if keys_in_text:
    print('REVIEW  an answer word also appears in the text of another question: '
          + '; '.join('%s (%s)' % (k, ', '.join(sorted(v))) for k, v in sorted(keys_in_text.items())))

# ---- E. overlap with the answer choices of the practice sets
key_overlap, other_overlap = [], []
for c, uses in sorted(choice_words.items()):
    hit = c in short_opts or (' ' not in c and root(c) in opt_roots)
    if hit:
        (key_overlap if any(k for _, k in uses) else other_overlap).append('%s (%s)' % (c, uses[0][0]))
for g, _ in GLOSS:
    if g.lower() in short_opts or root(g) in opt_roots:
        key_overlap.append('%s (word list)' % g)
ok(not key_overlap, 'a correct answer or list word here is an answer choice in the practice sets: ' + '; '.join(sorted(set(key_overlap))))
ok(not other_overlap, 'a choice here is an answer choice in the practice sets: ' + '; '.join(other_overlap))

# ---- F. balance, word list, wording
letters = collections.Counter('ABCD'[m['ans']] for m in prac)
ok(all(letters[L] == 5 for L in 'ABCD'), 'practice answers should be five of each letter: %s' % dict(letters))
seq = ''.join('ABCD'[m['ans']] for m in prac)
ok(not re.search(r'(.)\1\1', seq), 'three practice answers in a row share a letter: ' + seq)
rest = [m for m in META if m['group'] != 'practice']
other_letters = collections.Counter('ABCD'[m['ans']] for m in rest)
ok(all(other_letters[L] >= len(rest) // 6 for L in 'ABCD') and max(other_letters.values()) <= len(rest) * 0.4,
   'answers outside the practice section lean on one letter: %s' % dict(other_letters))
ex = [m for m in META if m['group'] == 'exit']
ok(len(ex) == 3 and len(set(m['ans'] for m in ex)) == 3, 'exit ticket: three questions with three different answer letters')
gl = [g[0].lower() for g in GLOSS]
ok(len(gl) == len(set(gl)) and gl == sorted(gl), 'the word list should be in alphabetical order with no repeats')
blank_keys = set(m['key'].lower() for m in META if m['kind'] == 'blank')
quick_keys = set(q['key'].lower() for q in QUICK if q.get('key'))
gl_roots = set(root(g) for g in gl)
answer_roots = set(root(k) for k in blank_keys | quick_keys if ' ' not in k)
ok(all(root(k) in gl_roots for k in blank_keys), 'answers missing from the word list: %s' % sorted(k for k in blank_keys if root(k) not in gl_roots))
ok(gl_roots <= answer_roots, 'list words that are not an answer on the sheet: %s' % sorted(g for g in gl if root(g) not in answer_roots))
for g, meaning in GLOSS:
    ok(meaning and not any(root(x) == root(g) for x in words(meaning)), 'the meaning of "%s" uses the word itself' % g)
    ok(g.lower() in vis_text.lower(), 'the list word "%s" is not on the page' % g)
ok('\u2014' not in vis_text, 'em dash in the text of the sheet')
bang = re.findall(r'[^.?!]{0,40}![\s"\']', vis_text)
ok(not bang, 'exclamation point in the text of the sheet: %s' % bang[:3])
ok('real SAT' not in vis_text and 'official SAT question' not in vis_text, 'the copy should say SAT-style, not real SAT questions')

print('%d checks, %d failed' % (checks, len(fails)))
sys.exit(1 if fails else 0)
