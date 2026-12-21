#!/usr/bin/env python3
"""Answer and consistency checker for ACT Reading: One Passage, Three Strategies.

Usage:
    python3 verify_act_reading.py <built sheet .html>

It reads the BUILT page, not the content file, so it checks what a student will see. Standard library only.

A reading question cannot be solved by a program, so this checker holds its own short statement of each
answer (KEY, written by hand and confirmed by a blind solve) and of what each model proof sentence says
(PROOF). If the content file's key, the order of the choices, or the sentence numbering changes without
these tables changing too, the check fails. That is on purpose: a change to an answer has to be made twice.

What it checks, in groups:
  passage    the three strategy tabs carry the same passage; paragraph and sentence counts; length; sourced facts
  questions  nine questions, four choices, one key; the key agrees with KEY; letter spread; ACT category mix
  proof      model proof sentences exist, say what PROOF expects, sit where the stem points
  choices    every other choice has one of the six labels and an explanation; quoted words are in the passage
  strategies each strategy visits all nine questions once; the order matches what the page says about it;
             in Paragraph by Paragraph no question is asked before its proof has been uncovered
  key tab    the printed answer key agrees with the data the page scores from
  test facts the ACT numbers on the Game Plan agree with ACT_FACTS below (checked on act.org, December 2026)
  wording    no em dash, no retired wording, trademark line, links
"""
import html as htmllib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import os

L = 'ABCD'
RUNS = ['pf', 'qf', 'pp']
RUN_NAMES = {'pf': 'Passage First', 'qf': 'Questions First', 'pp': 'Paragraph by Paragraph'}

# ---------------------------------------------------------------- the checker's own answer key
# n: (letter, words the correct choice must contain)
KEY = {
    1: ('C', 'gave archaeologists the calendar they had lacked'),
    2: ('B', "reached back further than Arizona's weather records"),
    3: ('D', 'unanchored'),
    4: ('A', 'cannot be trusted to give exact years'),
    5: ('A', 'steady water every year'),
    6: ('C', 'lived in during the missing years'),
    7: ('B', 'outer rings matched the dated chronology, and its inner rings matched the floating one'),
    8: ('D', "weighing what Douglass's work achieved"),
    9: ('C', 'confirmed what years of earlier work had already built'),
}
# n: {sentence id: words that sentence must contain}. These are the model proof sentences.
PROOF = {
    1: {'1.4': 'had not set out to study the past', '7.5': 'a question he had never meant to ask'},
    2: {'2.4': 'went back only a few decades', '2.5': 'a record that nature had kept'},
    3: {'4.4': 'could not name the calendar year of either'},
    4: {'3.1': 'not the same as dating them', '3.2': 'a single miscount'},
    5: {'2.6': 'only as much as the rain allows', '3.4': 'same pattern of wide and narrow rings'},
    6: {'5.4': 'lived in during the missing years', '5.5': 'Show Low'},
    7: {'5.9': 'matched his dated chronology', '5.10': 'matched the last decades of the floating chronology'},
    8: {'7.2': 'has fared better', '7.5': 'better understood as'},
    9: {'6.4': 'suspected the match more than a year earlier', '7.4': "one evening's triumph", '7.5': 'twenty-five years of patient measurement'},
}
# ACT skill category, question type and how much of the passage the stem needs
SHAPE = {
    1: ('KID', 'whole', None), 2: ('KID', 'scan', None), 3: ('CS', 'place', 4), 4: ('CS', 'place', 3), 5: ('KID', 'scan', None),
    6: ('KID', 'scan', None), 7: ('IKI', 'scan', None), 8: ('CS', 'place', 7), 9: ('IKI', 'whole', None),
}
PARA_WORDS = {3: 'third paragraph', 4: 'fourth paragraph', 7: 'last paragraph'}
SENTS_PER_PARA = [4, 7, 7, 6, 10, 8, 5]

# ---------------------------------------------------------------- facts in the passage (sentence id, words, where it was checked)
FACTS = [
    ('1.3', 'about two thousand years', 'Nash, SAPIENS'),
    ('2.1', 'in 1894', 'Douglass 1929; LTRR history'),
    ('2.2', 'about eleven years', 'Douglass 1929'),
    ('2.7', 'In 1904', 'LTRR history'),
    ('2.7', "Flagstaff's lumberyards", 'LTRR history'),
    ('4.1', 'Clark Wissler of the American Museum of Natural History', 'LTRR history'),
    ('4.2', '585 years', 'Douglass 1929'),
    ('4.5', 'A.D. 1260', 'Douglass 1929'),
    ('5.1', 'three "beam expeditions,"', 'Douglass 1929'),
    ('5.1', 'summer of 1929', 'Douglass 1929'),
    ('5.3', 'red ware', 'Douglass 1929'),
    ('5.3', 'orange ware', 'Douglass 1929'),
    ('5.5', 'Show Low, Arizona', 'Douglass 1929'),
    ('5.6', 'June 22, 1929', 'Douglass 1929'),
    ('5.7', 'HH-39', 'Douglass 1929'),
    ('5.8', 'gasoline torch in the village hotel', 'Douglass 1929'),
    ('5.9', 'to 1237', 'Douglass 1929'),
    ('6.2', 'twenty-six years', 'Douglass 1929'),
    ('6.6', 'about forty ruins', 'Douglass 1929'),
    ('6.7', 'A.D. 919', 'Douglass 1929'),
    ('6.8', 'less than a thousand years old', 'Douglass 1929; Nash'),
    ('7.3', 'In 1937', 'LTRR history'),
    ('7.5', 'twenty-five years', '1929 minus 1904'),
]

# ---------------------------------------------------------------- ACT facts shown on the Game Plan (act.org, checked December 2026)
ACT_FACTS = {'questions': 36, 'minutes': 40, 'scored': 27, 'sets': 4, 'per_set': 9,
             'KID': (44, 52), 'CS': (26, 33), 'IKI': (19, 26)}
CAT_NAMES = {'KID': 'Key Ideas and Details', 'CS': 'Craft and Structure', 'IKI': 'Integration of Knowledge and Ideas'}
FAIL_KEYS = ['opposite', 'absent', 'offtask', 'mixed', 'part', 'meaning']
BIN_KEYS = ['place', 'scan', 'whole']
EM_DASH = chr(8212)
RETIRED = [r'\btraps?\b', r'\bgauntlet\b', r'\bwrong (?:answer|choice|pick)s?\b', r'\bWrong[.!]', r'\bamazing\b', r'\bnailed\b', r'\btricks?\b', r'\bhacks?\b', r'real ACT questions']


def text(h):
    """Visible text of a piece of HTML, with plain quotes and single spaces."""
    t = re.sub(r'<[^>]+>', '', h)
    t = htmllib.unescape(t)
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2013', '-'), ('\u00a0', ' ')):
        t = t.replace(a, b)
    return ' '.join(t.split())


def pane(page, tid):
    m = re.search(r'<div id="tab-%s" class="tab-content[^"]*">(.*?)</div>\n(?=<div id="tab-|</div>\n<div class="footer">)' % tid, page, flags=re.S)
    return m.group(1) if m else ''


def nums(s):
    return [int(x) for x in re.findall(r'\d+', s)]


def verify(page, run_node=True):
    """Return (number of checks run, list of failure messages). Never raises: data too damaged to check is itself a failure."""
    try:
        return _verify(page, run_node)
    except Exception as e:                                   # noqa: a checker that stops must not look like a pass
        return 1, ['the checker could not finish, because the page data is not in the shape it expects: %s: %s' % (type(e).__name__, e)]


def _verify(page, run_node=True):
    fails = []
    count = [0]

    def check(name, ok, detail=''):
        count[0] += 1
        if not ok:
            fails.append(name + (': ' + str(detail) if detail != '' else ''))
        return ok

    m = re.search(r'<script type="application/json" id="ar-data">(.*?)</script>', page, flags=re.S)
    if not check('the page carries its data block', bool(m)):
        return count[0], fails
    try:
        D = json.loads(m.group(1).replace('<\\/', '</'))
    except ValueError as e:
        check('the data block parses', False, e)
        return count[0], fails
    check('the data block parses', True)
    check('three strategies, in the order of the tabs', D.get('order') == RUNS, D.get('order'))
    for part in ('cats', 'labels', 'bins', 'fails', 'sents', 'questions', 'runs'):
        if not check('data has ' + part, part in D):
            return count[0], fails
    sents = {k: text(v) for k, v in D['sents'].items()}
    passage_text = ' '.join(sents[k] for k in sorted(sents, key=lambda x: [int(y) for y in x.split('.')]))
    low_passage = passage_text.lower()
    paras = {}
    for k in sents:
        paras.setdefault(int(k.split('.')[0]), []).append(k)
    para_text = {p: ' '.join(sents['%d.%d' % (p, j)] for j in range(1, len(ids) + 1) if '%d.%d' % (p, j) in sents) for p, ids in paras.items()}

    # ------------------------------------------------------------ passage
    check('seven paragraphs', sorted(paras) == list(range(1, 8)), sorted(paras))
    got = [len(paras.get(p, [])) for p in range(1, 8)]
    check('sentences per paragraph are as the checker expects (if a sentence was added or cut, recheck every proof id, then update SENTS_PER_PARA)',
          got == SENTS_PER_PARA, got)
    for p in range(1, 8):
        check('paragraph %d sentences are numbered 1 to n' % p, sorted(paras.get(p, []), key=lambda x: int(x.split('.')[1])) == ['%d.%d' % (p, j) for j in range(1, got[p - 1] + 1)])
    words = len(passage_text.split())
    check('passage length is in the range of a long ACT passage (750 to 950 words)', 750 <= words <= 950, words)
    for k in RUNS:
        body = pane(page, k)
        check('%s tab exists' % k, bool(body))
        spans = re.findall(r'<span class="sent" data-s="([\d.]+)">(.*?)</span>', body, flags=re.S)
        check('%s tab: every sentence is a tap target, once, in order' % k, [a for a, _ in spans] == sorted(sents, key=lambda x: [int(y) for y in x.split('.')]), len(spans))
        check('%s tab: passage text is the same as the data' % k, all(text(b) == sents.get(a) for a, b in spans))
        check('%s tab: seven paragraph blocks' % k, re.findall(r'<div class="para" data-p="(\d+)">', body) == [str(i) for i in range(1, 8)])
        check('%s tab: passage box is tied to its strategy' % k, 'id="pass-%s"' % k in body and re.search(r'id="pass-%s"[^>]*data-run="%s"|data-run="%s"[^>]*id="pass-%s"' % (k, k, k, k), body) is not None)
        check('%s tab: label boxes only on Passage First' % k, (body.count('class="map-in"') == 7) == (k == 'pf') and (k == 'pf' or 'class="map-in"' not in body), body.count('class="map-in"'))
    for sid, need, src in FACTS:
        check('fact in sentence %s: "%s" (%s)' % (sid, need, src), need in sents.get(sid, ''), sents.get(sid, 'no such sentence')[:80])
    check('1929 minus 1904 is the twenty-five years in the last sentence', 1929 - 1904 == 25 and 'In 1904' in sents.get('2.7', '') and '1929' in sents.get('5.6', ''))
    check('HH-39 reaches past the old limit: 1237 is before 1260', 1237 < 1260 and '1260' in sents.get('5.9', '') and '1237' in sents.get('5.9', ''))
    check('the passage is marked as written for this sheet', all('written by Learning Curve Collective for this sheet' in text(pane(page, k)) for k in RUNS))

    # ------------------------------------------------------------ questions
    Q = D['questions']
    check('nine questions, the number in one ACT practice set', [q.get('n') for q in Q] == list(range(1, 10)), [q.get('n') for q in Q])
    key_string = ''
    all_choices = []
    used_fails = set()
    longest = shortest = 0
    for q in Q:
        n = q['n']
        tag = 'Q%d' % n
        ch = [text(c) for c in q['choices']]
        check(tag + ' has four choices', len(ch) == 4, len(ch))
        check(tag + ' choices differ', len(set(c.lower() for c in ch)) == len(ch))
        check(tag + ' key is one of the choices', isinstance(q.get('ans'), int) and 0 <= q['ans'] < len(ch), q.get('ans'))
        if not (isinstance(q.get('ans'), int) and 0 <= q['ans'] < len(ch)):
            key_string += '?'
            continue
        key_string += L[q['ans']]
        want_letter, want_words = KEY[n]
        check(tag + ' key letter agrees with the checker (%s)' % want_letter, L[q['ans']] == want_letter, L[q['ans']])
        check(tag + ' keyed choice says what the checker expects', want_words in ch[q['ans']], ch[q['ans']])
        check(tag + ' no other choice says it', sum(1 for c in ch if want_words in c) == 1)
        check(tag + ' choices end with a period', all(c.endswith('.') for c in ch), ch)
        check(tag + ' stem leads into the choices or asks a question', text(q['stem']).endswith((':', '?')), text(q['stem'])[-20:])
        all_choices += [c.lower() for c in ch]
        lens = [len(c) for c in ch]
        if lens[q['ans']] == max(lens) and lens.count(max(lens)) == 1:
            longest += 1
        if lens[q['ans']] == min(lens) and lens.count(min(lens)) == 1:
            shortest += 1
        # category, type, needs
        cat, needs, para = SHAPE[n]
        check(tag + ' category is ' + cat, q.get('cat') == cat, q.get('cat'))
        check(tag + ' stem needs: ' + needs, q.get('needs') == needs, q.get('needs'))
        stem = text(q['stem'])
        if needs == 'place':
            check(tag + ' stem names its paragraph', PARA_WORDS[para] in stem, stem)
            check(tag + ' model proof is in that paragraph', all(s.split('.')[0] == str(para) for s in q['model']), q['model'])
        else:
            check(tag + ' stem names no paragraph', not re.search(r'\bparagraph\b', stem), stem)
        if needs == 'scan':
            w = q.get('scan', '')
            check(tag + ' scan word is in the stem', bool(w) and w.lower() in stem.lower(), w)
            where = [p for p in para_text if w and w.lower() in para_text[p].lower()]
            check(tag + ' scan word is in the passage', bool(where), w)
            check(tag + ' scanning leads to a paragraph that holds model proof', any(int(s.split('.')[0]) in where for s in q['model']), (where, q['model']))
        if needs == 'whole':
            check(tag + ' model proof draws on more than one paragraph', len(set(s.split('.')[0] for s in q['model'])) >= 2, q['model'])
        check(tag + ' sort note opens with its group name', text(q.get('sort_note', '')).startswith({'place': 'Names the place.', 'scan': 'Gives you something to scan for.', 'whole': 'Needs the whole passage.'}[needs]))
        # proof
        model, also = q.get('model', []), q.get('also', [])
        check(tag + ' has one to three model proof sentences', 1 <= len(model) <= 3 and len(set(model)) == len(model), model)
        check(tag + ' model proof ids are the ones the checker expects', sorted(model) == sorted(PROOF[n]), model)
        for s in model:
            check(tag + ' proof sentence %s exists' % s, s in sents)
            if s in PROOF[n]:
                check(tag + ' proof sentence %s says what the checker expects' % s, PROOF[n][s] in sents.get(s, ''), sents.get(s, '')[:90])
        check(tag + ' supporting sentences exist', all(s in sents for s in also), also)
        check(tag + ' supporting sentences are not also model sentences', not set(model) & set(also))
        check(tag + ' "where" names each proof paragraph', all(('paragraph ' + s.split('.')[0]) in text(q.get('where', '')) or ('paragraphs ' in text(q.get('where', ''))) for s in model), q.get('where'))
        # explanations
        wrong = q.get('wrong', {})
        check(tag + ' every other choice has an explanation', sorted(wrong) == sorted(str(i) for i in range(len(ch)) if i != q['ans']), sorted(wrong))
        for i, w in wrong.items():
            check(tag + ' choice %s has a known label' % L[int(i)], isinstance(w, list) and len(w) == 2 and w[0] in D['fails'], w[0] if w else w)
            check(tag + ' choice %s has an explanation' % L[int(i)], isinstance(w, list) and len(w) == 2 and len(text(w[1])) >= 30)
            if isinstance(w, list) and w:
                used_fails.add(w[0])
        tags = [w[0] for w in wrong.values() if isinstance(w, list) and w]
        if n == 3:
            check('Q3 (a word question) labels each other choice "Another meaning"', tags == ['meaning'] * 3, tags)
        else:
            check(tag + ' does not use the word-question label', 'meaning' not in tags, tags)
        if needs != 'whole':
            check(tag + ' does not use the whole-passage label', 'part' not in tags, tags)
        check(tag + ' has the answer in plain words', len(text(q.get('own', ''))) >= 15)
        check(tag + ' has a reason for the key', len(text(q.get('right', ''))) >= 60)
        for k in RUNS:
            check(tag + ' has a note for ' + k, len(text(q.get('how', {}).get(k, ''))) >= 30)
        # quoted words must be the passage's own words
        for field, h in [('right', q.get('right', ''))] + [('choice ' + L[int(i)], w[1]) for i, w in wrong.items() if isinstance(w, list) and len(w) == 2]:
            for quote in re.findall(r'<em>(.*?)</em>', h, flags=re.S):
                t = text(quote).strip(' .,')
                if len(t.split()) >= 3:
                    check('%s %s: quoted words are in the passage ("%s")' % (tag, field, t[:50]), t.lower() in low_passage)
            check('%s %s: explanation does not name a letter' % (tag, field), not re.search(r'\b(choice|answer|option)s? [A-D]\b', text(h)))
            for year in re.findall(r'\b\d{3,4}\b', text(h)):
                check('%s %s: number %s is in the passage' % (tag, field, year), year in passage_text)
        for year in re.findall(r'\b\d{3,4}\b', stem + ' ' + ' '.join(ch)):
            check('%s: number %s in the question is in the passage' % (tag, year), year in passage_text)
    check('the key agrees with the checker as a whole', key_string == ''.join(KEY[n][0] for n in range(1, 10)), key_string)
    for letter in L:
        check('letter %s is the answer two or three times' % letter, 2 <= key_string.count(letter) <= 3, key_string.count(letter))
    check('no letter is the answer three times in a row', not re.search(r'(.)\1\1', key_string), key_string)
    check('no choice is used in two questions', len(set(all_choices)) == len(all_choices))
    check('the key is the longest choice in one to three questions', 1 <= longest <= 3, longest)
    check('the key is the shortest choice in at most three questions', shortest <= 3, shortest)
    cats = [q.get('cat') for q in Q]
    for c, (lo, hi) in (('KID', ACT_FACTS['KID']), ('CS', ACT_FACTS['CS']), ('IKI', ACT_FACTS['IKI'])):
        share = round(100.0 * cats.count(c) / max(1, len(cats)))
        check('%s share of the nine questions (%d percent) is inside the ACT range %d to %d' % (c, share, lo, hi), lo <= share <= hi)
    check('categories shown are the three ACT names', D['cats'] == CAT_NAMES, D['cats'])
    # word in context
    q3 = Q[2]
    check('Q3 word is in paragraph 4', 'floating' in para_text.get(4, ''))
    check('Q3: no choice is a word from the passage', not any(re.search(r'\b%s\b' % re.escape(text(c).strip('.').lower()), low_passage) for c in q3['choices']))
    check('Q4 quoted words are in paragraph 3', 'no ring at all' in para_text.get(3, '') and 'no ring at all' in text(Q[3]['stem']))
    # the six labels
    check('six labels for a choice that does not work', sorted(D['fails']) == sorted(FAIL_KEYS), sorted(D['fails']))
    check('each of the six labels is used by some choice', used_fails == set(FAIL_KEYS), sorted(set(FAIL_KEYS) - used_fails))
    gp = pane(page, 'gameplan')
    grid = re.findall(r'<div class="fail"><b>(.*?)</b>(.*?)</div>', gp, flags=re.S)
    check('Game Plan lists the same six labels the explanations use', [text(a) for a, _ in grid] == [text(D['fails'][k][0]) for k in FAIL_KEYS], [text(a) for a, _ in grid])
    check('three groups for sorting stems', [b[0] for b in D['bins']] == BIN_KEYS)
    check('seven model labels for the passage map', len(D['labels']) == 7 and all(len(text(x)) >= 12 for x in D['labels']))
    for x in D['labels']:
        for year in re.findall(r'\b\d{3,4}\b', text(x)):
            check('label number %s is in the passage' % year, year in passage_text)

    # ------------------------------------------------------------ strategies
    def qsteps(k):
        return [s['n'] for s in D['runs'][k]['steps'] if s.get('t') == 'q']

    def model_paras(n):
        return sorted(set(int(s.split('.')[0]) for s in Q[n - 1]['model']))

    for k in RUNS:
        run = D['runs'].get(k, {})
        steps = run.get('steps', [])
        check('%s is named %s' % (k, RUN_NAMES[k]), run.get('name') == RUN_NAMES[k], run.get('name'))
        check('%s starts with an introduction and ends with a finish step' % k, bool(steps) and steps[0].get('t') == 'intro' and steps[-1].get('t') == 'done' and [s.get('t') for s in steps].count('done') == 1)
        check('%s asks each of the nine questions once' % k, sorted(qsteps(k)) == list(range(1, 10)), qsteps(k))
        check('%s steps are of known kinds' % k, all(s.get('t') in ('intro', 'map', 'sort', 'stems', 'read', 'note', 'q', 'done') for s in steps))
        for s in steps:
            if s.get('t') in ('intro', 'map', 'sort', 'stems', 'read', 'note'):
                check('%s step "%s" has a title and text' % (k, text(s.get('title', '?'))), len(text(s.get('title', ''))) >= 5 and len(text(s.get('html', ''))) >= 40)
            for year in re.findall(r'\b\d{3,4}\b', text(s.get('html', ''))):
                check('%s step number %s is in the passage' % (k, year), year in passage_text)
    pf, qf, pp = (D['runs'][k]['steps'] for k in RUNS)
    # Passage First
    check('Passage First: label the passage, then the questions in printed order', [s['t'] for s in pf] == ['intro', 'map'] + ['q'] * 9 + ['done'] and qsteps('pf') == list(range(1, 10)), qsteps('pf'))
    check('Passage First: the passage is never covered', all(s.get('upto') is None for s in pf))
    # Questions First
    kinds = [s['t'] for s in qf]
    check('Questions First: the stems are sorted before any question', kinds[:2] == ['intro', 'sort'] and kinds.index('q') > kinds.index('sort'))
    check('Questions First: the passage is covered until the stems are sorted', all(s.get('upto') == 0 for s in qf[:2]) and all(s.get('upto') is None for s in qf[2:]))
    order = qsteps('qf')
    needs_seq = [Q[n - 1]['needs'] for n in order]
    check('Questions First: place stems, then scan stems, then whole-passage stems', needs_seq == sorted(needs_seq, key=BIN_KEYS.index), needs_seq)
    place = [n for n in order if Q[n - 1]['needs'] == 'place']
    check('Questions First: place stems go down the passage once', [SHAPE[n][2] for n in place] == sorted(SHAPE[n][2] for n in place), place)
    scan = [n for n in order if Q[n - 1]['needs'] == 'scan']
    check('Questions First: scan stems are taken in the order their proof appears', [model_paras(n)[-1] for n in scan] == sorted(model_paras(n)[-1] for n in scan), scan)
    groups, cur = [], None
    for s in qf:
        if s['t'] == 'note':
            cur = {'note': s, 'qs': []}
            groups.append(cur)
        elif s['t'] == 'q' and cur is not None:
            cur['qs'].append(s)
    check('Questions First: three groups, each opened by a note', len(groups) == 3, len(groups))
    if len(groups) == 3:
        for g, need in zip(groups, BIN_KEYS):
            ns = [s['n'] for s in g['qs']]
            check('Questions First: the "%s" group holds only such stems' % need, all(Q[n - 1]['needs'] == need for n in ns) and ns, ns)
        first = lambda g: text(g['note']['html']).split('.')[0]
        for gi in (0, 1):
            mg = re.match(r'Questions ([\d, and]+?) (?:each )?name', text(groups[gi]['note']['html']))
            check('Questions First: group %d note lists its questions in order' % (gi + 1), bool(mg) and nums(mg.group(1)) == [s['n'] for s in groups[gi]['qs']], first(groups[gi]))
        check('Questions First: group 1 outlines the paragraph each stem names', all(s.get('focus') == [SHAPE[s['n']][2]] for s in groups[0]['qs']), [s.get('focus') for s in groups[0]['qs']])
        t3 = text(groups[2]['note']['html'])
        read = sorted(set(p for g in groups[:2] for s in g['qs'] for p in model_paras(s['n'])))
        left = [p for p in range(1, 8) if p not in read]
        m3 = re.search(r'read paragraphs ([\d, and]+) closely', t3)
        check('Questions First: group 3 note names the paragraphs already read', bool(m3) and nums(m3.group(1)) == read, (t3[:80], read))
        m4 = re.search(r'paragraphs are left: ([\d, and]+)\.', t3)
        check('Questions First: group 3 note names the paragraphs left to skim', bool(m4) and nums(m4.group(1)) == left and groups[2]['note'].get('focus') == left, (left, groups[2]['note'].get('focus')))
        m5 = re.search(r'answer questions ([\d, and]+) with', t3)
        check('Questions First: group 3 note lists its questions', bool(m5) and nums(m5.group(1)) == [s['n'] for s in groups[2]['qs']])
    line = text(D['runs']['qf'].get('orderLine', ''))
    check('Questions First: the order of work shown after sorting is the order of the steps', nums(line) == order, line)
    # Paragraph by Paragraph
    kinds = [s['t'] for s in pp]
    check('Paragraph by Paragraph: glance at the stems, then read', kinds[:3] == ['intro', 'stems', 'read'])
    check('Paragraph by Paragraph: the passage starts covered', pp[0].get('upto') == 0 and pp[1].get('upto') == 0)
    reads = [s for s in pp if s['t'] == 'read']
    check('Paragraph by Paragraph: reads paragraphs 1 to 7 in order', [s.get('para') for s in reads] == list(range(1, 8)) and all(s.get('upto') == s.get('para') for s in reads))
    last_upto, seen_read = 0, 0
    ok_mono = True
    for i, s in enumerate(pp[1:-1], 1):
        u = s.get('upto')
        if u is None or u < last_upto:
            ok_mono = False
        last_upto = u if u is not None else last_upto
        if s['t'] == 'read':
            seen_read = s['para']
        if s['t'] == 'q':
            n = s['n']
            check('Paragraph by Paragraph: Q%d is asked only after its proof is uncovered' % n, u is not None and u >= max(model_paras(n)), (u, model_paras(n)))
            check('Paragraph by Paragraph: Q%d shows as much as has been read' % n, u == seen_read, (u, seen_read))
            if Q[n - 1]['needs'] == 'whole':
                check('Paragraph by Paragraph: whole-passage Q%d waits for the last paragraph' % n, u == 7, u)
            else:
                check('Paragraph by Paragraph: Q%d is asked right after the paragraph that completes its proof' % n, u == max(model_paras(n)), (u, model_paras(n)))
                check('Paragraph by Paragraph: Q%d outlines that paragraph' % n, s.get('focus') == [max(model_paras(n))], s.get('focus'))
    check('Paragraph by Paragraph: text is uncovered in order and never covered again', ok_mono)
    for i, s in enumerate(pp):
        if s['t'] != 'read':
            continue
        after = []
        for t in pp[i + 1:]:
            if t['t'] != 'q':
                break
            after.append(t['n'])
        t = text(s['html'])
        m6 = re.search(r'Can you answer anything yet\? (Yes|No)', t)
        check('Paragraph by Paragraph: paragraph %d says whether a question can be answered' % s['para'], bool(m6))
        if m6:
            check('Paragraph by Paragraph: paragraph %d says "%s" and that is right' % (s['para'], m6.group(1)), (m6.group(1) == 'Yes') == bool(after), after)
            if after:
                told = [int(x) for x in re.findall(r'question (\d+)', t.split('Can you answer anything yet?')[1])]
                check('Paragraph by Paragraph: paragraph %d names the questions that follow it' % s['para'], told == after, (told, after))
    tail = [s['n'] for s in pp if s['t'] == 'q'][-2:]
    check('Paragraph by Paragraph: the whole-passage questions come last', all(Q[n - 1]['needs'] == 'whole' for n in tail), tail)

    # ------------------------------------------------------------ Game Plan: ACT facts
    g = text(gp)
    A = ACT_FACTS
    check('ACT arithmetic: sets times questions', A['sets'] * A['per_set'] == A['questions'] and A['minutes'] / A['sets'] == 10 and 1.0 < A['minutes'] / A['questions'] < 1.25)
    check('Game Plan: %d questions in %d minutes' % (A['questions'], A['minutes']), 'gives you %d questions in %d minutes' % (A['questions'], A['minutes']) in g)
    check('Game Plan: %d of the %d scored' % (A['scored'], A['questions']), 'lists %d of the %d as scored' % (A['scored'], A['questions']) in g)
    check('Game Plan: four sets of %d' % A['per_set'], 'four sets of %d questions' % A['per_set'] in g and 'three long passages and one pair of shorter passages' in g)
    check('Game Plan: about 10 minutes for a passage', 'about 10 minutes for one passage and its %d questions' % A['per_set'] in g and 'a little over a minute for each question' in g)
    tiles = re.findall(r'<div class="gp-fact"><b>(\d+)</b>', gp)
    check('Game Plan: fact tiles', tiles == [str(A['questions']), str(A['minutes']), str(A['per_set']), '4'], tiles)
    for c in ('KID', 'CS', 'IKI'):
        check('Game Plan: %s share' % CAT_NAMES[c], '<td><strong>%s</strong></td><td>%d to %d percent</td>' % (CAT_NAMES[c], A[c][0], A[c][1]) in gp)
    check('Game Plan: says when the facts were checked', "checked against ACT's website in December 2026" in g)
    check('Game Plan: the passage is called ACT-style, not official', 'ACT-style' in g and 'not taken from an official ACT' in g)
    check('Game Plan: ACT tips are reported as ACT gives them', 'read the entire passage carefully before you begin answering' in g and 'refer back to it as you answer' in g)
    check('Game Plan: one button for each strategy', all("goTab('%s')" % k in gp for k in RUNS))
    for k in RUNS:
        check('Game Plan: names %s' % RUN_NAMES[k], RUN_NAMES[k] in g)

    # ------------------------------------------------------------ Compare tab and printed key
    cmp_html = pane(page, 'compare')
    check('Compare tab exists', bool(cmp_html))
    check('Compare: table body, note, takeaway box, share card host', all(x in cmp_html for x in ('id="cmpBody"', 'id="cmpNote"', 'id="arTake"', 'id="cmpShare"')))
    radios = re.findall(r'<input type="radio" name="arNext" value="(\w+)"', cmp_html)
    check('Compare: one choice for each strategy and "not sure yet"', radios == RUNS + ['unsure'], radios)
    check('Compare: warns that later runs are quicker', 'already read' in text(cmp_html) and 'longer than test pace' in text(cmp_html))
    blocks = re.findall(r'<div class="key-q" id="key-(\d+)">(.*?)</div>(?=<div class="key-q"|</div>)', cmp_html, flags=re.S)
    check('printed key has nine entries', [int(a) for a, _ in blocks] == list(range(1, 10)), [a for a, _ in blocks])
    for a, b in blocks:
        n = int(a)
        q = Q[n - 1]
        if not isinstance(q.get('ans'), int) or not 0 <= q['ans'] < len(q['choices']):
            continue
        m = re.search(r'<span class="key-letter">([A-D])</span>', b)
        check('printed key Q%d: letter agrees with the data' % n, bool(m) and m.group(1) == L[q['ans']], m.group(1) if m else None)
        m = re.search(r'<span class="key-text">(.*?)</span>', b, flags=re.S)
        check('printed key Q%d: answer text agrees with the data' % n, bool(m) and text(m.group(1)) == text(q['choices'][q['ans']]))
        quotes = [text(re.sub(r'<span class="pmark">.*?</span>', '', x, flags=re.S)) for x in re.findall(r'<blockquote>(.*?)</blockquote>', b, flags=re.S)]
        check('printed key Q%d: model proof is the same sentences' % n, quotes == [sents.get(s) for s in q['model']])
        marks = re.findall(r'<blockquote><span class="pmark">Paragraph (\d+)</span>', b)
        check('printed key Q%d: proof paragraphs are named' % n, marks == [s.split('.')[0] for s in q['model']], marks)
        items = re.findall(r'<li><strong>([A-D])\.</strong> <em>(.*?)\.</em>', b, flags=re.S)
        want = [(L[int(i)], text(D['fails'][w[0]][0])) for i, w in sorted(q['wrong'].items(), key=lambda kv: int(kv[0])) if isinstance(w, list) and w and w[0] in D['fails']]
        check('printed key Q%d: the other three choices and their labels' % n, [(x, text(y)) for x, y in items] == want, items)
        check('printed key Q%d: the stem is printed' % n, text(q['stem']) in text(b))

    # ------------------------------------------------------------ page furniture, wording
    buttons = re.findall(r'<button class="tab-button[^"]*" id="btn-(\w+)" data-group="\w+" onclick="switchTab\(\'(\w+)\', this\)">(.*?)</button>', page)
    check('five tabs in reading order', [a for a, _, _ in buttons] == ['gameplan'] + RUNS + ['compare'] and all(a == b for a, b, _ in buttons), buttons)
    check('each tab button has its pane', all('<div id="tab-%s" class="tab-content' % a in page for a, _, _ in buttons))
    check('three labeled tab rows', len(re.findall(r'<span class="tab-row-label">', page)) == 3)
    for target in set(re.findall(r"goTab\((?:'|&quot;)(\w+)(?:'|&quot;)\)", page)):
        check('link to tab "%s" has a pane' % target, '<div id="tab-%s" class="tab-content' % target in page)
    title = 'ACT Reading: One Passage, Three Strategies'
    check('page title', '<title>%s: Interactive Worksheet</title>' % title in page)
    check('heading', '<h1>%s</h1>' % title in page)
    foot = page[page.find('<div class="footer">'):]
    foot = foot[:foot.find('<script')]
    check('footer names the sheet', title in foot)
    check('ACT trademark line', 'ACT&reg; is a registered trademark of ACT Education Corp., which is not affiliated with and does not endorse this material.' in foot)
    check('footer says the passage and questions are original', 'The passage and questions are original to Learning Curve Collective.' in foot)
    check('no SAT trademark line left from the shell', 'College Board' not in foot and 'SAT' not in foot)
    check('library links in the header and the footer', page.count('Back to the library') >= 2)
    check('link to ACT test prep', 'href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html"' in cmp_html)
    check('link to the Words in Context strategy sheet', 'test-prep/sat/SAT-Words-in-Context-Strategy.html"' in cmp_html)
    check('saving note', 'saved in this browser, but they are not sent to your tutor automatically' in text(cmp_html))
    check('results kit is attached with this sheet\'s own storage key', 'lcc-rk:act-reading-one-passage-three-strategies:progress' in page and 'var RK_ADAPTER' in page)
    check('the page ends properly', page.rstrip().endswith('</html>'))
    body = re.sub(r'<style.*?</style>', ' ', page, flags=re.S)
    scripts = re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*application/json)[^>]*>(.*?)</script>', body, flags=re.S)
    visible = text(re.sub(r'<script.*?</script>', ' ', body, flags=re.S)) + ' ' + json.dumps(D, ensure_ascii=False)
    check('no em dash in the page text or the data', EM_DASH not in visible)
    strings = []
    for js in scripts:
        js2 = re.sub(r'/\*.*?\*/', ' ', js, flags=re.S)
        strings += [a or b for a, b in re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js2)]
    engine_strings = ' \n '.join(s for s in strings if ' ' in s)
    engine = next((js for js in scripts if 'function arCollect' in js), '')
    check('the sheet script is on the page', bool(engine))
    check('no em dash in the sheet script', EM_DASH not in engine)
    sheet_text = text(' '.join(pane(page, t) for t in ['gameplan'] + RUNS + ['compare'])) + ' ' + text(json.dumps(D, ensure_ascii=False)) + ' ' + text(' '.join(re.findall(r"'((?:[^'\\\n]|\\.)*)'", engine)))
    for pat in RETIRED:
        m = re.search(pat, sheet_text, flags=re.I)
        check('retired wording is not used: ' + pat, not m, sheet_text[max(0, m.start() - 40):m.end() + 40] if m else '')
    check('no exclamation points in the sheet copy', not re.search(r'![\s"\']', sheet_text + ' '))
    check('feedback uses "Correct." and "Not quite."', "<strong>Correct.</strong>" in engine and "<strong>Not quite.</strong>" in engine)
    # the script must at least parse
    if run_node and shutil.which('node'):
        okjs = True
        for js in scripts:
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(js)
            r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True)
            os.unlink(f.name)
            if r.returncode != 0:
                okjs = False
                fails.append('a script on the page does not parse: ' + r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'script does not parse')
        check('every script on the page parses (node --check)', okjs)
    return count[0], fails


def main(path):
    page = open(path, encoding='utf-8').read()
    n, fails = verify(page)
    for f in fails:
        print('FAIL', f)
    note = '' if shutil.which('node') else ' (node is not installed here, so the script parse check was skipped)'
    print('%d checks, %d failed%s' % (n, len(fails), note))
    return 1 if fails else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
