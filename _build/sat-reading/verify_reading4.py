#!/usr/bin/env python3
"""Answer and tag checker for SAT Reading 4: Text Structure and Purpose.

Usage:  python3 verify_reading4.py <built html> reading4_items.json [--planted]

The checker has its own answer key and its own skill tag for every question, typed here by hand and never read
from the content file. It checks the items file the build writes (every question with its choices, key, tags,
reasons, and the words in the text that each reason points to) and then the built page (what a student's browser
will actually score against). With --planted it damages copies of the items and of the page in many small ways and
confirms that each one is reported. It needs only the Python standard library.

Rules this sheet adds to the ones in verify_reading3.py: the question matches the skill (purpose, function or
structure), a function question has exactly one underlined part and no other question has any, purpose choices
begin "To" and function choices begin "It", and a choice tagged as describing a different part of the text points
to words outside the underlined part.
"""
import copy, html as H, json, re, sys

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'BDACADBCBACDABDC'
EXIT = 'CADB'
LESSON = {'Purpose, worked example': 'C', 'Purpose, Try It 1': 'A', 'Purpose, Try It 2': 'D',
          'Function, worked example': 'B', 'Function, Try It 1': 'D', 'Function, Try It 2': 'A',
          'Structure, worked example': 'A', 'Structure, Try It 1': 'C', 'Structure, Try It 2': 'B'}
PURP, VERB, PLIT = 'purpose-whole-text', 'purpose-verb-of-each-choice', 'purpose-literary'
FSEN, FLINK, FPHR, FDET = 'function-of-sentence', 'function-link-to-neighbors', 'function-of-phrase', 'function-of-detail'
MOVES, SHIFT, SPOEM = 'structure-sequence-of-moves', 'structure-find-the-shift', 'structure-poem'
SKILL_IDS = {PURP, VERB, PLIT, FSEN, FLINK, FPHR, FDET, MOVES, SHIFT, SPOEM}     # the 10 ids under "text-structure" in the skills map
PURPOSE_SKILLS, FUNCTION_SKILLS, STRUCTURE_SKILLS = {PURP, VERB, PLIT}, {FSEN, FLINK, FPHR, FDET}, {MOVES, SHIFT, SPOEM}
PRACTICE_SKILL = [PURP, FSEN, PLIT, MOVES, FLINK, VERB, SPOEM, FDET, PURP, FLINK, SHIFT, FPHR, VERB, FSEN, MOVES, PLIT]
EXIT_SKILL = [PURP, FSEN, MOVES, SPOEM]
LESSON_SKILL = {'Purpose, worked example': PURP, 'Purpose, Try It 1': VERB, 'Purpose, Try It 2': PLIT,
                'Function, worked example': FSEN, 'Function, Try It 1': FLINK, 'Function, Try It 2': FPHR,
                'Structure, worked example': MOVES, 'Structure, Try It 1': SHIFT, 'Structure, Try It 2': SPOEM}
# quick items: id -> (index of the answer, skill)
QUICK = {'tiG1': (0, PURP), 'tiF1': (0, FDET),
         'skA1': (0, VERB), 'skA2': (2, VERB), 'skA3': (1, VERB), 'skA4': (3, VERB), 'skA5': (1, VERB), 'skA6': (0, VERB),
         'skB1': (0, FLINK), 'skB2': (2, FLINK), 'skB3': (1, FLINK), 'skB4': (3, FLINK), 'skB5': (1, FLINK), 'skB6': (0, FLINK),
         'skC1': (1, SHIFT), 'skC2': (2, SHIFT), 'skC3': (3, SHIFT), 'skC4': (1, SHIFT), 'skC5': (2, SHIFT), 'skC6': (2, SHIFT),
         'skD1': (0, SPOEM), 'skD2': (1, FPHR), 'skD3': (2, FDET), 'skD4': (0, FDET), 'skD5': (1, PLIT), 'skD6': (2, FPHR)}
# quick items whose options are the same fixed list every time; the answer-length rule does not apply to them
FIXED = {'Name the verb', 'Sentence job'}
# the question each family of skills is asked with
STEM_PURPOSE = 'Which choice best states the main purpose of the text?'
STEM_SENTENCE = 'Which choice best describes the function of the underlined sentence in the text as a whole?'
STEM_PORTION = 'Which choice best describes the function of the underlined portion in the text as a whole?'
STEM_STRUCTURE = 'Which choice best describes the overall structure of the text?'
STEMS = {PURP: {STEM_PURPOSE}, VERB: {STEM_PURPOSE}, PLIT: {STEM_PURPOSE},
         FSEN: {STEM_SENTENCE}, FLINK: {STEM_SENTENCE}, FPHR: {STEM_PORTION}, FDET: {STEM_SENTENCE, STEM_PORTION},
         MOVES: {STEM_STRUCTURE}, SHIFT: {STEM_STRUCTURE}, SPOEM: {STEM_STRUCTURE}}
MISTAKE_IDS = {'text.too-narrow', 'text.too-broad', 'text.not-in-text', 'text.reversed', 'text.too-strong', 'text.half-right', 'text.same-words', 'text.not-the-answer', 'text.outside-knowledge', 'text.other-part'}
NEEDS_CITE = {'text.too-narrow', 'text.reversed', 'text.half-right', 'text.same-words', 'text.not-the-answer', 'text.other-part'}
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|proved|proves|prove|must|entirely|completely|impossible|certain)\b', re.I)
LITERARY = {'Fiction', 'Poetry'}
KINDS = {'Science', 'History', 'Social science', 'Arts'} | LITERARY
# subjects of earlier sheets in the library (SAT Reading 1 to 3, the grammar sheets, the diagnostic); a text here should not reuse one
USED_BEFORE = ['plastic-eating', 'sea otter', 'cholera', 'bumblebee', "L'Anse aux Meadows", 'Sylvia Earle', 'quipu', 'Rachel Carson', 'Diego Rivera',
               'Eiffel', 'Voyager', 'Maya Lin', 'Mary Anning', 'Harriet Quimby', 'Ramanujan', 'Goodall', 'Dead Sea Scrolls', 'Nightingale', 'Mendeleev',
               'Tutankhamun', 'Golden Gate', 'saffron', 'Mount Erebus',
               # SAT Reading 3
               'slime mold', 'G\u00f6bekli', 'Lehmann', 'flytrap', 'Rosetta', 'leafcutter', 'Greenland shark', 'Pony Express', 'Asawa', 'Mozart', 'Hokusai',
               'Iyengar', 'H\u014dk\u016ble', 'Roman harbor', 'Hardin', 'Nicaragua', 'gecko', 'Mercator', 'saguaro', 'octopus', 'yogurt', 'hummingbird',
               'Brookfield', 'sourdough', 'flamingo', 'marathon',
               # found in other sheets when this one was drafted
               'tardigrade', 'Tharp', 'Braille', 'waggle', 'goldfish', 'sandwich', 'axolotl', 'cuttlefish', 'lyrebird', 'monarch', 'Erie Canal', 'Antikythera',
               'Lamarr', 'Bessie Coleman', 'kintsugi', 'tree ring', 'Douglass', 'continental drift', 'echolocat', 'time zone']
LINKS = {'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
STOP = set('the a an and or but of to in on at for with by from as is are was were be been it its this that these those he she his her they them their not no'.split())


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


# ------------------------------------------------------------------ the items file
def check_question(q, key, skill, out):
    w = q['where']

    def bad(msg):
        out.append('%s: %s' % (w, msg))
    ch = q['choices']
    if len(ch) != 4 or len(set(ch)) != 4:
        bad('needs four different choices')
        return
    if q['tags'].count('ok') != 1:
        bad('needs exactly one choice marked as the answer')
    elif q['tags'].index('ok') != q['ans']:
        bad('the marked answer and the stored answer differ')
    if 'ABCD'[q['ans']] != key:
        bad('answer is %s, this checker says %s' % ('ABCD'[q['ans']], key))
    if q['skill_id'] != skill:
        bad('skill is %s, this checker says %s' % (q['skill_id'], skill))
    if q['skill_id'] not in SKILL_IDS:
        bad('skill %s is not in the skills map' % q['skill_id'])
    if q['kind'] not in KINDS:
        bad('unknown type of text %r' % q['kind'])
    n = len(q['text'].split())
    if not 25 <= n <= 150:
        bad('text has %d words; the SAT range is 25 to 150' % n)
    if not q['stem'].endswith('?'):
        bad('the question should end with a question mark')
    if q['stem'] not in STEMS.get(q['skill_id'], set()):
        bad('the question does not match the skill %s' % q['skill_id'])
    under = q.get('under') or []
    func = q['skill_id'] in FUNCTION_SKILLS
    if func != (len(under) == 1) or (not func and under):
        bad('a function question needs exactly one underlined part; other questions need none (found %d)' % len(under))
    if ('underlined' in q['stem']) != bool(under):
        bad('the question says "underlined" and the text %s an underlined part' % ('has' if under else 'does not have'))
    for u in under:
        if flat(u) not in flat(q['text']):
            bad('the underlined words are not in the text: %r' % u)
        if q['stem'] == STEM_SENTENCE and not (u[:1].isupper() or u[:1] in '"\u201c') or q['stem'] == STEM_SENTENCE and not u.rstrip('"\u201d').endswith(('.', '?', '!')):
            bad('the question says "underlined sentence" but the underlined part is not a whole sentence')
    first = 'To ' if q['skill_id'] in PURPOSE_SKILLS else 'It ' if (func or q['skill_id'] in (MOVES, SHIFT) and q['kind'] != 'Poetry') else ''
    if first and not all(c.startswith(first) for c in q['choices']):
        bad('every choice of a %s question should begin "%s"' % ('purpose' if first == 'To ' else 'function or structure', first.strip()))
    if q['skill_id'] == SPOEM and q['kind'] != 'Poetry' or q['skill_id'] == PLIT and q['kind'] not in LITERARY or q['skill_id'] in (PURP, VERB) and q['kind'] in LITERARY:
        bad('the skill %s does not go with a %s text' % (q['skill_id'], q['kind']))
    lit = q['kind'] in LITERARY
    if lit != bool(q['src']) or lit != bool(q['intro']):
        bad('a literary text needs a source and a line that names it; other texts need neither')
    if q['intro'] and not q['intro'].startswith('The following text is '):
        bad('the source line should begin "The following text is"')
    if (q['textkind'] == 'poem') != (q['kind'] == 'Poetry'):
        bad('poem layout and the Poetry label should go together')
    text = flat(q['text'])
    for pr in q['proof'] or ['']:
        if not pr or flat(pr) not in text:
            bad('proof is not in the text: %r' % pr)
    tags = []
    for i, (c, tid, why, cites) in enumerate(zip(ch, q['tag_ids'], q['reasons'], q['cites'])):
        L = 'ABCD'[i]
        if len(why.split()) < 6 or not why.rstrip().endswith(('.', '?', '!')):
            bad('choice %s needs a reason that is a full sentence' % L)
        for ci in cites:
            if flat(ci) not in text:
                bad('choice %s points to words that are not in the text: %r' % (L, ci))
        if tid == 'ok':
            continue
        tags.append(tid)
        if tid not in MISTAKE_IDS:
            bad('choice %s has an unknown mistake tag %r' % (L, tid))
        if tid in NEEDS_CITE and not cites:
            bad('choice %s (%s) has to point to words in the text' % (L, tid))
        if tid == 'text.other-part':
            if not under:
                bad('choice %s is tagged as describing a different part, but nothing is underlined' % L)
            for ci in cites:
                if any(flat(ci) in flat(u) or flat(u) in flat(ci) for u in under):
                    bad('choice %s is tagged as describing a different part but points to the underlined words' % L)
        if tid == 'text.too-strong' and not STRONG.search(c):
            bad('choice %s is tagged too strong but has no strong word' % L)
        if tid == 'text.same-words':
            shared = {x.lower() for x in words(c)} & {x.lower() for x in words(text)} - STOP
            if not shared:
                bad('choice %s is tagged as reusing words from the text but shares none' % L)
        if tid == 'text.not-in-text':
            cw = [x.lower() for x in words(c)]
            tw = ' '.join(x.lower() for x in words(text))
            if any(' '.join(cw[j:j + 5]) in tw for j in range(max(0, len(cw) - 4))):
                bad('choice %s is tagged not in the text but repeats five words in a row from it' % L)
        if c.lower().startswith(('all of the above', 'none of the above')):
            bad('choice %s: no "all of the above" choices' % L)
    if len(tags) == 3 and len(set(tags)) == 1:
        bad('all three other choices carry the same mistake tag')
    for u in USED_BEFORE:
        if u.lower() in (q['text'] + ' ' + ' '.join(ch)).lower():
            bad('reuses a subject from an earlier sheet: %s' % u)


def shown(c):
    """A choice as a student sees it, for measuring its length."""
    return H.unescape(re.sub(r'<[^>]+>', '', c))


def length_rank(q):
    """1 when no other choice is longer than the answer, up to 4 (or the number of choices) when all are."""
    a = len(shown(q['choices'][q['ans']]))
    return 1 + sum(1 for i, c in enumerate(q['choices']) if i != q['ans'] and len(shown(c)) > a)


def strictly_longest(q):
    a = len(shown(q['choices'][q['ans']]))
    return all(len(shown(c)) < a for i, c in enumerate(q['choices']) if i != q['ans'])


def check_items(items):
    out = []
    rq = items['rq']
    groups = {g: [q for q in rq if q['group'] == g] for g in ('practice', 'exit', 'lesson')}
    if len(groups['practice']) != len(PRACTICE) or len(groups['exit']) != len(EXIT) or len(groups['lesson']) != len(LESSON):
        out.append('expected %d practice, %d exit and %d lesson questions; found %d, %d and %d'
                   % (len(PRACTICE), len(EXIT), len(LESSON), len(groups['practice']), len(groups['exit']), len(groups['lesson'])))
        return out
    for i, q in enumerate(groups['practice']):
        if q['where'] != 'practice Q%d' % (i + 1):
            out.append('%s: practice questions out of order' % q['where'])
        check_question(q, PRACTICE[i], PRACTICE_SKILL[i], out)
    for i, q in enumerate(groups['exit']):
        check_question(q, EXIT[i], EXIT_SKILL[i], out)
    for q in groups['lesson']:
        if q['where'] not in LESSON:
            out.append('%s: a lesson question this checker has no key for' % q['where'])
        else:
            check_question(q, LESSON[q['where']], LESSON_SKILL[q['where']], out)
    # the practice section as a whole
    P = groups['practice']
    for L in 'ABCD':
        k = sum(1 for q in P if 'ABCD'[q['ans']] == L)
        if not 3 <= k <= 5:
            out.append('practice: the answer is %s in %d of %d questions' % (L, k, len(P)))
    # answer length must not give the answer away: by chance the answer is the longest of four choices in about a
    # quarter of the questions, so more than about a third is a pattern a student can learn to use
    for g, G in groups.items():
        ranks = [length_rank(q) for q in G]
        longest = sum(1 for q in G if strictly_longest(q))
        if longest * 3 > len(G) + 1:
            out.append('%s: the answer is the longest choice in %d of %d questions' % (g, longest, len(G)))
        upper = sum(1 for r in ranks if r <= 2)
        if upper * 8 > len(G) * 5:
            out.append('%s: the answer is one of the two longest choices in %d of %d questions' % (g, upper, len(G)))
    if sum(1 for q in P if length_rank(q) == 4) < 3:
        out.append('practice: the answer is the shortest choice in fewer than 3 of %d questions' % len(P))
    worded = [q for q in items['quick'] if q['item'] == 'choose' and q['kind'] not in FIXED]
    longest = sum(1 for q in worded if strictly_longest(q))
    if longest * 3 > len(worded) + 2:
        out.append('quick choices: the answer is the longest choice in %d of %d items' % (longest, len(worded)))
    run = max(len(m.group(0)) for m in re.finditer(r'(.)\1*', ''.join('ABCD'[q['ans']] for q in P)))
    if run > 2:
        out.append('practice: the same answer letter %d times in a row' % run)
    texts = [q['text'] for q in rq]
    if len(set(texts)) != len(texts):
        out.append('two questions share a text')
    order = items.get('skill_order', [])
    if {items['skills'][s] for s in order} != {q['skill_id'] for q in P}:
        out.append('the My Answers rows and the skills used in the practice section differ')
    # quick items
    quick = {q['where'].split()[-1]: q for q in items['quick']}
    if set(quick) != set(QUICK):
        out.append('quick items differ from this checker: %s' % sorted(set(quick) ^ set(QUICK)))
    for sid, q in quick.items():
        if sid not in QUICK:
            continue
        ans, skill = QUICK[sid]
        if q['ans'] != ans:
            out.append('%s: answer is option %d, this checker says %d' % (sid, q['ans'] + 1, ans + 1))
        if q['skill_id'] != skill:
            out.append('%s: skill is %s, this checker says %s' % (sid, q['skill_id'], skill))
        if len(set(q['choices'])) != len(q['choices']) or len(q['choices']) < 3:
            out.append('%s: needs at least three different options' % sid)
        if len(q['why'].split()) < 6:
            out.append('%s: needs an explanation' % sid)
        if q['item'] == 'tap' and set(q['notes']) != {str(i) for i in range(len(q['choices'])) if i != q['ans']}:
            out.append('%s: each other sentence needs its own note' % sid)
        for i, t in enumerate(q['tag_ids']):
            if (t == 'ok') != (i == q['ans']) or (t not in MISTAKE_IDS | {'ok', ''}):
                out.append('%s: tags and answer disagree, or an unknown tag' % sid)
        if q['kind'] in FIXED and len(q['choices']) != 4:
            out.append('%s: this kind of item has four fixed options' % sid)
        if sid.startswith('sk') != q['scored']:
            out.append('%s: Skill Practice items are scored and lesson items are not' % sid)
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != SKILL_IDS:
        out.append('each of the 10 skills needs the tab that teaches it: %s' % sorted(set(taught) ^ SKILL_IDS))
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    return out


# ------------------------------------------------------------------ the built page
def visible(page):
    s = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', page, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))


def ems(fragment):
    """Words set in italics inside a reason: they are quotations and must be in the text or the choices."""
    return [flat(H.unescape(re.sub(r'<[^>]+>', '', m))) for m in re.findall(r'<em>(.*?)</em>', fragment, flags=re.S)]


def quoted_ok(fragment, source, where, out):
    src = flat(source).lower()
    for e in ems(fragment):
        if e.lower().strip('.,;:?!') not in src and e.lower() not in src:
            out.append('%s: the reason quotes words that are not in the text or the choices: %r' % (where, e))


def check_page(page, items):
    out = []
    m = re.search(r'var KEY\s*=\s*(\[.*?\]);', page, flags=re.S)
    key = json.loads(m.group(1)) if m else []
    if ''.join('ABCD'[k['ans']] for k in key) != PRACTICE:
        out.append('page: the scoring key is not %s' % PRACTICE)
    if [items['skills'].get(k['skill']) for k in key] != PRACTICE_SKILL:
        out.append('page: the skills in the scoring key differ from this checker')
    if not all(k.get('place') in KINDS for k in key):
        out.append('page: a question in the scoring key has no type of text')
    P = [q for q in items['rq'] if q['group'] == 'practice']
    blocks = re.split(r'(?=<div class="q rq" id="q\d+")', page)[1:]
    if len(blocks) != len(PRACTICE):
        out.append('page: found %d practice questions' % len(blocks))
    for i, b in enumerate(blocks[:len(PRACTICE)]):
        n = i + 1
        b = b.split('<div class="submit-row">')[0]
        head = re.match(r'<div class="q rq" id="q(\d+)" data-skill="([^"]+)"', b)
        if not head or int(head.group(1)) != n or head.group(2) != PRACTICE_SKILL[i]:
            out.append('page Q%d: number or skill tag differs' % n)
        labs = re.findall(r'<label class="choice" id="c%d_(\d)"((?: data-m="[^"]*" data-lab="[^"]*")?)>' % n, b)
        if [x[0] for x in labs] != list('0123'):
            out.append('page Q%d: needs choices 0 to 3' % n)
            continue
        for j, (_, extra) in enumerate(labs):
            mm = re.search(r'data-m="([^"]*)" data-lab="([^"]*)"', extra)
            if (j == 'ABCD'.index(PRACTICE[i])) == bool(mm):
                out.append('page Q%d: choice %s should %s a mistake label' % (n, 'ABCD'[j], 'not carry' if mm else 'carry'))
            elif mm and (mm.group(1) not in MISTAKE_IDS or not mm.group(2)):
                out.append('page Q%d: choice %s has an unknown mistake label' % (n, 'ABCD'[j]))
            elif mm and i < len(P) and mm.group(1) != P[i]['tag_ids'][j]:
                out.append('page Q%d: choice %s carries a different label from the items file' % (n, 'ABCD'[j]))
        rows = re.findall(r'<div class="each-row( each-ok)?" data-i="(\d)">', b)
        if [r[1] for r in rows] != list('0123') or [bool(r[0]) for r in rows] != [j == 'ABCD'.index(PRACTICE[i]) for j in range(4)]:
            out.append('page Q%d: the reasons shown after scoring do not line up with the key' % n)
        if len(re.findall(r'name="q%d" value="\d"' % n, b)) != 4:
            out.append('page Q%d: needs four answer buttons' % n)
        if b.count('<u>') != (1 if PRACTICE_SKILL[i] in FUNCTION_SKILLS else 0) or b.count('<u>') != b.count('</u>'):
            out.append('page Q%d: a function question shows one underlined part and other questions show none (found %d)' % (n, b.count('<u>')))
        if i < len(P):
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem'] + ' ' + P[i]['intro']
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
    # lesson and exit questions: the answer a tap is checked against, and a note on every choice
    lesson = [q for q in items['rq'] if q['group'] == 'lesson']
    lq = re.findall(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)" data-skill="([^"]+)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(lq) != len(lesson):
        out.append('page: found %d lesson questions' % len(lq))
    for q, (a, sk, body) in zip(lesson, lq):
        if 'ABCD'[int(a)] != LESSON.get(q['where']) or sk != LESSON_SKILL.get(q['where']):
            out.append('page, %s: answer or skill differs from this checker' % q['where'])
        check_lis(body, int(a), q, 'page, ' + q['where'], out)
        if body.count('<u>') != (1 if sk in FUNCTION_SKILLS else 0):
            out.append('page, %s: a function question shows one underlined part and other questions show none' % q['where'])
    ex = [q for q in items['rq'] if q['group'] == 'exit']
    eq = re.findall(r'<div class="lq exitq rexit" id="exit(\d)" data-ans="(\d)" data-skill="([^"]+)" data-why="([^"]*)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(eq) != len(EXIT):
        out.append('page: found %d exit questions' % len(eq))
    for i, (num, a, sk, why, body) in enumerate(eq[:len(EXIT)]):
        if int(num) != i + 1 or 'ABCD'[int(a)] != EXIT[i] or sk != EXIT_SKILL[i] or len(why) < 20:
            out.append('page, exit %d: answer, skill or explanation differs from this checker' % (i + 1))
        if i < len(ex):
            check_lis(body, int(a), ex[i], 'page, exit %d' % (i + 1), out)
        if body.count('<u>') != (1 if sk in FUNCTION_SKILLS else 0):
            out.append('page, exit %d: a function question shows one underlined part and other questions show none' % (i + 1))
    # quick items
    found = {}
    for sk, cls, sid, a in re.findall(r'<div data-skill="([^"]+)" class="sk (tapq|jumpq chooseq)" id="(\w+)" data-ans="(\d)"', page):
        found[sid] = (int(a), sk)
    if found != QUICK:
        diff = sorted(k for k in set(found) | set(QUICK) if found.get(k) != QUICK.get(k))
        out.append('page: quick items differ from this checker: %s' % diff)
    # the labels the results count, the words, the links
    mm = re.search(r'var MISS\s*=\s*(\{.*?\});', page, flags=re.S)
    miss = json.loads(mm.group(1)) if mm else {}
    labs = set(re.findall(r'data-lab="([^"]+)"', page))
    if not labs or labs - set(miss):
        out.append('page: a label on a choice has no meaning in the results table: %s' % sorted(labs - set(miss)))
    text = visible(page)
    lit_dashes = sum(q['text'].count('\u2014') for q in items['rq'] if q['src']) + sum(w.count('\u2014') for _, w in items.get('snippets', []))
    if text.count('\u2014') != lit_dashes:
        out.append('page: %d em dashes in the copy; only the %d inside quoted literature are allowed' % (text.count('\u2014'), lit_dashes))
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + list(miss) + list(miss.values())
    text += ' ' + ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    for word in (r'\btraps?\b', r'\breal SAT\b', r'\bwrong\b', r'\bgauntlet\b', r'\btricks?\b', r'!(?=[\s"\u201d]|$)'):
        hits = [h for h in re.finditer(word, text, flags=re.I)]
        allowed = sum(len(re.findall(word, q['text'], flags=re.I)) for q in items['rq'] if q['src'])
        if len(hits) > allowed:
            out.append('page: wording to reread (%s): ...%s...' % (word, ' '.join(text[max(0, hits[-1].start() - 40):hits[-1].end() + 30].split())))
    links = {l for l in re.findall(r'href="(https?://[^"]+)"', page) if not l.startswith(('https://api.fontshare.com/', 'https://fonts.googleapis.com/'))}
    if 'href="../../index.html"' not in page:
        out.append('page: the link back to the library is missing')
    if not links <= LINKS or not {l for l in LINKS if 'test-prep' in l} <= links:
        out.append('page: links differ from the expected list: %s' % sorted(links ^ LINKS))
    for need in ('id="timerVal"', 'id="keyBody"', 'id="skillRows"', 'id="placeRows"', 'id="missRows"', 'id="skScore"', 'id="ruleBox"', 'SAT-style' if False else 'id="scoreBody"'):
        if need not in page:
            out.append('page: missing %s' % need)
    if 'Literary passages are quoted from works in the public domain.' not in page or 'All passages and questions are original' in page:
        out.append('page: the footer should say that literary passages are quoted')
    return out


def check_lis(body, ans, q, where, out):
    lis = re.findall(r'<li class="lq-c hl-zone"((?: data-m="[^"]*" data-lab="[^"]*")?) data-note="([^"]*)"', body)
    if len(lis) != 4:
        out.append('%s: needs four choices' % where)
        return
    src = q['text'] + ' ' + ' '.join(q['choices']) + ' ' + q['stem'] + ' ' + q['intro']
    for j, (extra, note) in enumerate(lis):
        mm = re.search(r'data-m="([^"]*)"', extra)
        if (j == ans) == bool(mm):
            out.append('%s: choice %s should %s a mistake label' % (where, 'ABCD'[j], 'not carry' if mm else 'carry'))
        elif mm and mm.group(1) != q['tag_ids'][j]:
            out.append('%s: choice %s carries a different label from the items file' % (where, 'ABCD'[j]))
        if len(H.unescape(note)) < 20:
            out.append('%s: choice %s has no note' % (where, 'ABCD'[j]))
        quoted_ok(H.unescape(note), src, where, out)


# ------------------------------------------------------------------ planted errors
OTHER_SKILL = {PURP: VERB, VERB: PURP, PLIT: PURP, FSEN: FLINK, FLINK: FSEN, FPHR: FDET, FDET: FSEN, MOVES: SHIFT, SHIFT: MOVES, SPOEM: MOVES}


def planted(page, items):
    made = caught = 0
    missed = []

    def try_items(name, fn):
        nonlocal made, caught
        it = copy.deepcopy(items)
        if fn(it) is False:
            return
        made += 1
        if check_items(it):
            caught += 1
        else:
            missed.append(name)

    def try_page(name, a, b, count=1):
        nonlocal made, caught
        if page.count(a) < 1:
            missed.append(name + ' (could not plant)')
            made += 1
            return
        made += 1
        if check_page(page.replace(a, b, count) if count else page.replace(a, b), items):
            caught += 1
        else:
            missed.append(name)
    for qi, q in enumerate(items['rq']):
        w = q['where']
        other = (q['ans'] + 1) % 4

        def move_key(it, qi=qi, other=other):
            x = it['rq'][qi]
            x['tags'][x['ans']], x['tags'][other] = x['tags'][other], 'ok'
            x['tag_ids'][x['ans']], x['tag_ids'][other] = x['tag_ids'][other], 'ok'
            x['ans'] = other
        try_items(w + ': key moved', move_key)
        try_items(w + ': second answer marked', lambda it, qi=qi, other=other: it['rq'][qi]['tags'].__setitem__(other, 'ok'))
        try_items(w + ': reason removed', lambda it, qi=qi, other=other: it['rq'][qi]['reasons'].__setitem__(other, ''))
        try_items(w + ': proof not in text', lambda it, qi=qi: it['rq'][qi]['proof'].__setitem__(0, it['rq'][qi]['proof'][0] + ' indeed'))
        try_items(w + ': skill changed', lambda it, qi=qi: it['rq'][qi].__setitem__('skill_id', OTHER_SKILL[it['rq'][qi]['skill_id']]))
        try_items(w + ': duplicate choice', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][(other + 1) % 4]))
        try_items(w + ': unknown tag', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'too-wide'))
        try_items(w + ': text too long', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' and so on' * 60))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
            if q['tag_ids'][j] == 'text.too-strong':
                try_items('%s: strong word removed from %s' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['choices'].__setitem__(j, STRONG.sub('some', it['rq'][qi]['choices'][j])))
        if q['src']:
            try_items(w + ': source line removed', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', ''))
        # the rules this sheet adds
        try_items(w + ': question of another family', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', STEM_STRUCTURE if it['rq'][qi]['stem'] != STEM_STRUCTURE else STEM_PURPOSE))
        if q['under']:
            try_items(w + ': underline removed', lambda it, qi=qi: it['rq'][qi].__setitem__('under', []))
            try_items(w + ': second underline', lambda it, qi=qi: it['rq'][qi]['under'].append(it['rq'][qi]['text'].split('. ')[0]))
            try_items(w + ': underlined words not in the text', lambda it, qi=qi: it['rq'][qi]['under'].__setitem__(0, it['rq'][qi]['under'][0][:-4] + 'xyz.'))
            for j in range(4):
                if q['tag_ids'][j] == 'text.other-part':
                    try_items('%s: choice %s points to the underlined words' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, [it['rq'][qi]['under'][0]]))
        else:
            try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [it['rq'][qi]['text'].split('. ')[0] + '.']))
        if q['skill_id'] in PURPOSE_SKILLS or q['skill_id'] in FUNCTION_SKILLS:
            try_items(w + ': a choice begins another way', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, 'The text ' + it['rq'][qi]['choices'][other][3:]))
    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                x['choices'][x['ans']] += ' and that is the point the text goes on to make'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the longest choice', lambda it, g=g: pad_answers(it, g))

    def pad_quick(it):
        for x in it['quick']:
            if x['item'] == 'choose' and x['kind'] not in FIXED:
                x['choices'][x['ans']] += ' and that is the point the line goes on to make'
    try_items('quick choices: every answer made the longest choice', pad_quick)

    def trim_wrong(it):
        # the other way to make the pattern: cut the choices that are not the answer in most practice questions
        n = 0
        for x in it['rq']:
            if x['group'] == 'practice' and n < 10:
                n += 1
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:max(12, len(x['choices'][x['ans']]) - 6 - j)]
    try_items('practice: wrong choices cut shorter than the answer', trim_wrong)
    for qi, q in enumerate(items['quick']):
        w = q['where']
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])))
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', 'structure-sequence-of-moves'))
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''))
    try_items('a taught skill dropped', lambda it: it['taught'].pop('structure-poem'))
    # the page
    for i, L in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(L)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '\0', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="text-structure"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '\0', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.too-narrow" data-lab="Too narrow">' % (n, a))
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    try_page('page: em dash in copy', 'Say what it does', 'Say what it does \u2014 all of it')
    try_page('page: the word trap', 'Say what it does', 'Say what it does and avoid the trap')
    try_page('page: the word wrong', 'Say what it does', 'Say what it does and skip the wrong choices')
    try_page('page: exclamation point', 'Say what it does', 'Say what it does!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: footer line restored', 'Literary passages are quoted from works in the public domain.', '')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"Too narrow":', '"Too narro":')
    try_page('page: a label that says wrong', '"Different part of the text"', '"Wrong part of the text"', 0)
    for q in items['rq']:
        # the underline as the page shows it: take the first plain words of the underlined part
        if q['under']:
            lead = re.match(r"[A-Za-z ,]+", q['under'][0]).group(0).rstrip()
            try_page('page, %s: underline removed' % q['where'], '<u>' + lead, '<span>' + lead)
    plain = [q for q in items['rq'] if not q['under'] and q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", plain['text']).group(0).rstrip()
    try_page('page, %s: underline added' % plain['where'], lead, '<u>' + lead[:20] + '</u>' + lead[20:])
    print('planted errors: %d made, %d caught' % (made, caught))
    for x in missed:
        print('  MISSED:', x)
    return made == caught


def main(argv):
    page = open(argv[0], encoding='utf-8').read()
    items = json.load(open(argv[1], encoding='utf-8'))
    problems = check_items(items) + check_page(page, items)
    n_rq, n_quick = len(items['rq']), len(items['quick'])
    for p in problems:
        print('PROBLEM', p)
    print('%d questions with a reason for every choice and %d quick items checked against this checker\'s own key and skill tags: %d problem(s)' % (n_rq, n_quick, len(problems)))
    if '--planted' in argv:
        if problems:
            print('fix the problems above before planting errors')
            return 1
        return 0 if planted(page, items) else 1
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
