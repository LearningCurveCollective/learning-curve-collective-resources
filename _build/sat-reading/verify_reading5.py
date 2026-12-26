#!/usr/bin/env python3
"""Answer and tag checker for SAT Reading 5: Textual Evidence.

Usage:  python3 verify_reading5.py <built html> reading5_items.json [--planted]

The checker has its own answer key and its own skill tag for every question, typed here by hand and never read
from the content file. It checks the items file the build writes (every question with its choices, key, tags,
reasons, and the words in the text that each reason points to) and then the built page (what a student's browser
will actually score against). With --planted it damages copies of the items and of the page in many small ways and
confirms that each one is reported. It needs only the Python standard library.

Rules this sheet adds to the ones in verify_reading3.py and verify_reading4.py:
- the question matches the skill: support, weaken, a statement that illustrates, or a quotation that illustrates,
  and the claim it names (hypothesis, account, prediction ...) is a word of the text;
- every text is ours, so no question carries a source line, and nothing is underlined;
- in a quotation question the text opens with the title, the claim follows "In the novel", "In the story" or "In
  the poem", every choice is a quotation, and each quotation is one the build recorded for the source check, from
  the work the question names (check_sources.py then compares each one with the book);
- every question has a choice that is on the topic and off the claim, a "match every part" question has a choice
  that covers half of the claim, and a "sort the finding" item offers Supports, Weakens and Neither;
- mistake ids are the ids of the library's mistake list (diagnostic-platform/mistakes.json), type "text".
"""
import copy, html as H, json, re, sys

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'ACBDBDACBADCCDBA'
EXIT = 'CADB'
LESSON = {'Support, worked example': 'B', 'Support, Try It 1': 'D', 'Support, Try It 2': 'C',
          'Parts, worked example': 'A', 'Parts, Try It 1': 'C', 'Parts, Try It 2': 'B',
          'Quotations, worked example': 'D', 'Quotations, Try It 1': 'A', 'Quotations, Try It 2': 'B'}
STATE, SUP, WEAK = 'evidence-state-the-claim', 'evidence-support-claim', 'evidence-weaken-claim'
PARTS, EX = 'evidence-match-every-part', 'evidence-example-illustrates'
QUO, QPOEM = 'evidence-quotation-illustrates', 'evidence-quotation-poem'
SKILL_IDS = {STATE, SUP, WEAK, PARTS, EX, QUO, QPOEM}     # the 7 ids under "coe-textual" in the skills map
QUOTE_SKILLS = {QUO, QPOEM}
PRACTICE_SKILL = [SUP, QUO, WEAK, PARTS, EX, QPOEM, SUP, WEAK, QUO, PARTS, SUP, QPOEM, EX, WEAK, PARTS, SUP]
EXIT_SKILL = [SUP, WEAK, PARTS, QPOEM]
LESSON_SKILL = {'Support, worked example': SUP, 'Support, Try It 1': WEAK, 'Support, Try It 2': SUP,
                'Parts, worked example': PARTS, 'Parts, Try It 1': PARTS, 'Parts, Try It 2': EX,
                'Quotations, worked example': QUO, 'Quotations, Try It 1': QUO, 'Quotations, Try It 2': QPOEM}
# quick items: id -> (index of the answer, skill)
QUICK = {'tiG1': (1, SUP),
         'skA1': (0, STATE), 'skA2': (1, STATE), 'skA3': (2, STATE), 'skA4': (0, STATE), 'skA5': (1, STATE), 'skA6': (2, STATE),
         'skB1': (0, SUP), 'skB2': (1, WEAK), 'skB3': (2, SUP), 'skB4': (1, WEAK), 'skB5': (0, SUP), 'skB6': (2, SUP),
         'skC1': (2, PARTS), 'skC2': (0, PARTS), 'skC3': (1, PARTS), 'skC4': (1, PARTS), 'skC5': (0, PARTS), 'skC6': (2, PARTS),
         'skD1': (1, QUO), 'skD2': (0, QUO), 'skD3': (2, QUO), 'skD4': (0, QPOEM), 'skD5': (1, QPOEM), 'skD6': (2, QPOEM)}
# quick items whose options are the same fixed list every time; the answer-length rule does not apply to them
FIXED = {'Sort the finding'}
SORT = ['Supports', 'Weakens', 'Neither']
# quotation questions: the work the question names, and the row of the sheet's LIT table its quotations come from
QUOTES = {'Quotations, worked example': ('burnett', 'A Little Princess'), 'Quotations, Try It 1': ('dickens', 'Great Expectations'),
          'Quotations, Try It 2': ('henley', '"Invictus"'), 'practice Q2': ('doyle', '"A Scandal in Bohemia"'),
          'practice Q6': ('whitman', '"Song of the Open Road"'), 'practice Q9': ('twain', 'The Adventures of Tom Sawyer'),
          'practice Q12': ('hardy', '"The Darkling Thrush"'), 'exit E4': ('yeats', '"The Lake Isle of Innisfree"')}
# the quotation each "Say what it shows" item is built on
QUICK_QUOTES = {'skD1': 'bronte', 'skD2': 'carol', 'skD3': 'london', 'skD4': 'kipling', 'skD5': 'longfellow', 'skD6': 'stevenson'}
# the question each family of skills is asked with
STEM_SUPPORT = re.compile(r'^Which finding, if true, would most directly support (.+)\?$')
STEM_WEAKEN = re.compile(r'^Which finding, if true, would most directly weaken (.+)\?$')
STEM_EXAMPLE = re.compile(r'^Which statement, if true, would most effectively illustrate (.+)\?$')
STEM_QUOTE = 'Which quotation from %s most effectively illustrates the claim?'
STEMS = {SUP: STEM_SUPPORT, PARTS: STEM_SUPPORT, WEAK: STEM_WEAKEN, EX: STEM_EXAMPLE}
# the claim a question names has to be a word of its text: "the team's hypothesis" needs "hypothesized" or "hypothesis"
CLAIM_WORDS = {'hypothesis': 'hypothes', 'claim': 'claim', 'proposal': 'propos', 'account': 'account', 'explanation': 'expla',
               'prediction': 'predict', 'belief': 'belie', 'assumption': 'assum'}
OFF, TASK = 'text.off-claim', 'text.half-the-task'
MISTAKE_IDS = {'text.too-narrow', 'text.too-broad', 'text.not-in-text', 'text.reversed', 'text.too-strong', 'text.half-right', 'text.same-words',
               'text.not-the-answer', 'text.outside-knowledge', 'text.other-part', OFF, TASK}
NEEDS_CITE = {'text.too-narrow', 'text.reversed', 'text.half-right', 'text.same-words', 'text.not-the-answer', 'text.other-part', TASK}
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|proved|proves|prove|must|entirely|completely|impossible|certain)\b', re.I)
LITERARY = {'Fiction', 'Poetry'}
KINDS = {'Science', 'History', 'Social science', 'Arts'} | LITERARY
DIFFICULTY = {'easy', 'medium', 'hard'}
# titles a reason may set in italics although they are not words of the text or the choices
TITLES = {'The Adventures of Prince Achmed'}
# subjects of earlier sheets in the library (SAT Reading 1 to 4, the grammar sheets, the diagnostic); a text here should not reuse one
USED_BEFORE = ['plastic-eating', 'sea otter', 'cholera', 'bumblebee', "L'Anse aux Meadows", 'Sylvia Earle', 'quipu', 'Rachel Carson', 'Diego Rivera',
               'Eiffel', 'Voyager', 'Maya Lin', 'Mary Anning', 'Harriet Quimby', 'Ramanujan', 'Goodall', 'Dead Sea Scrolls', 'Nightingale', 'Mendeleev',
               'Tutankhamun', 'Golden Gate', 'saffron', 'Mount Erebus',
               # SAT Reading 3
               'slime mold', 'G\u00f6bekli', 'Lehmann', 'flytrap', 'Rosetta', 'leafcutter', 'Greenland shark', 'Pony Express', 'Asawa', 'Mozart', 'Hokusai',
               'Iyengar', 'H\u014dk\u016ble', 'Roman harbor', 'Hardin', 'Nicaragua', 'gecko', 'Mercator', 'saguaro', 'octopus', 'yogurt', 'hummingbird',
               'Brookfield', 'sourdough', 'flamingo', 'marathon',
               # SAT Reading 4
               'shipping container', 'Great Wall', 'Cranford', 'Labov', 'Eratosthenes', 'tulip', 'dung beetle', 'Mischel', 'bowerbird', 'Stradivari',
               'Sequoyah', 'Kaufmann', 'Jane Jacobs', 'longitude', 'Bentley', 'Vienna', 'peppered moth', 'Penny Post',
               # found in other sheets when Reading 4 was drafted
               'tardigrade', 'Tharp', 'Braille', 'waggle', 'goldfish', 'sandwich', 'axolotl', 'cuttlefish', 'lyrebird', 'monarch', 'Erie Canal', 'Antikythera',
               'Lamarr', 'Bessie Coleman', 'kintsugi', 'tree ring', 'Douglass', 'continental drift', 'echolocat', 'time zone']
LINKS = {'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
FOOTER = 'Quotations from stories and poems are from works in the public domain.'
STOP = set('the a an and or but of to in on at for with by from as is are was were be been it its this that these those he she his her they them their not no'.split())


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


def quotation(c):
    """The words of a choice that is a quotation, as the build records them (line breaks of a poem as spaces), or None."""
    c = flat(shown(c))
    if len(c) < 3 or not (c.startswith('"') and c.endswith('"')):
        return None
    return flat(c[1:-1].replace(' / ', ' '))


def recorded(items):
    return {(src, flat(w)) for src, w in items.get('snippets', [])}


# ------------------------------------------------------------------ the items file
def check_question(q, key, skill, out, snippets=frozenset()):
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
    if q.get('difficulty') not in DIFFICULTY:
        bad('needs a difficulty (easy, medium or hard) for the tag file')
    n = len(q['text'].split())
    if not 25 <= n <= 150:
        bad('text has %d words; the SAT range is 25 to 150' % n)
    if not q['stem'].endswith('?'):
        bad('the question should end with a question mark')
    text = flat(q['text'])
    quote = skill in QUOTE_SKILLS
    if q.get('under') or 'underlined' in q['stem']:
        bad('nothing is underlined on this sheet')
    if q['src'] or q['intro']:
        bad('every text on this sheet is ours, so no question has a source line')
    if q['textkind'] != 'prose':
        bad('every text on this sheet is set as prose')
    if quote:
        src, title = QUOTES.get(w, ('', ''))
        if q['stem'] != STEM_QUOTE % title:
            bad('the question should name the work: %r' % (STEM_QUOTE % title))
        if not text.startswith(title + ' is '):
            bad('the text should open with the title of the work, %s' % title)
        if (skill == QPOEM) != (q['kind'] == 'Poetry') or q['kind'] not in LITERARY:
            bad('the skill %s does not go with a %s text' % (q['skill_id'], q['kind']))
        mark = re.search(r'In the (novel|story|poem), ', text)
        if not mark or (mark.group(1) == 'poem') != (skill == QPOEM):
            bad('the claim should follow "In the novel", "In the story" or "In the poem"')
        elif any(text.find(flat(pr)) < mark.start() for pr in q['proof'] or ['']):
            bad('the proof should be the claim, which follows "In the %s"' % mark.group(1))
        for i, c in enumerate(ch):
            L, qu = 'ABCD'[i], quotation(c)
            if qu is None:
                bad('choice %s should be a quotation, inside quotation marks' % L)
            elif (src, qu) not in snippets:
                bad('choice %s is not a quotation recorded for the source check under %r' % (L, src))
            if (skill == QPOEM) != (' / ' in c):
                bad('choice %s: a quotation from a poem shows its line breaks, and a quotation from a story has none' % L)
    else:
        m = STEMS[skill].match(q['stem']) if skill in STEMS else None
        if not m:
            bad('the question does not match the skill %s' % q['skill_id'])
        else:
            claim = m.group(1).split()[-1] if m.group(1).split()[-1] in CLAIM_WORDS else next((x for x in m.group(1).split() if x in CLAIM_WORDS), '')
            if not claim:
                bad('the question should name a claim of the text (a hypothesis, an account, a prediction ...)')
            elif CLAIM_WORDS[claim] not in text.lower():
                bad('the question asks about a %s, and the text never uses the word' % claim)
        if q['kind'] in LITERARY:
            bad('a %s question goes with an informational text' % q['skill_id'])
        for i, c in enumerate(ch):
            if quotation(c) is not None:
                bad('choice %s is a quotation, but this is not a quotation question' % 'ABCD'[i])
            elif not shown(c).rstrip().endswith('.'):
                bad('choice %s should be a full sentence' % 'ABCD'[i])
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
            bad('choice %s is tagged as describing a different part, but nothing is underlined' % L)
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
    if OFF not in tags:
        bad('needs a choice that is on the topic and off the claim')
    if skill == PARTS and TASK not in tags:
        bad('a "match every part" question needs a choice that covers half of the claim')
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
    snippets = recorded(items)
    groups = {g: [q for q in rq if q['group'] == g] for g in ('practice', 'exit', 'lesson')}
    if len(groups['practice']) != len(PRACTICE) or len(groups['exit']) != len(EXIT) or len(groups['lesson']) != len(LESSON):
        out.append('expected %d practice, %d exit and %d lesson questions; found %d, %d and %d'
                   % (len(PRACTICE), len(EXIT), len(LESSON), len(groups['practice']), len(groups['exit']), len(groups['lesson'])))
        return out
    for i, q in enumerate(groups['practice']):
        if q['where'] != 'practice Q%d' % (i + 1):
            out.append('%s: practice questions out of order' % q['where'])
        check_question(q, PRACTICE[i], PRACTICE_SKILL[i], out, snippets)
    for i, q in enumerate(groups['exit']):
        check_question(q, EXIT[i], EXIT_SKILL[i], out, snippets)
    for q in groups['lesson']:
        if q['where'] not in LESSON:
            out.append('%s: a lesson question this checker has no key for' % q['where'])
        else:
            check_question(q, LESSON[q['where']], LESSON_SKILL[q['where']], out, snippets)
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
    if {items['skills'].get(s) for s in order} != {q['skill_id'] for q in P}:
        out.append('the My Answers rows and the skills used in the practice section differ')
    # every quotation the build recorded names a row of the sheet's table of sources
    lit = items.get('lit', {})
    for src, wds in items.get('snippets', []):
        if src not in lit or len(wds.split()) < 4:
            out.append('a recorded quotation has no source, or is too short to check: %r' % wds[:50])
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
        if set(q['notes']) != {str(i) for i in range(len(q['choices'])) if i != q['ans']}:
            out.append('%s: each other option needs its own note' % sid)
        for i, t in enumerate(q['tag_ids']):
            if (t == 'ok') != (i == q['ans']) or (t not in MISTAKE_IDS | {'ok', ''}):
                out.append('%s: tags and answer disagree, or an unknown tag' % sid)
        if q['kind'] in FIXED:
            if q['choices'] != SORT:
                out.append('%s: a "sort the finding" item offers Supports, Weakens and Neither' % sid)
            if (q['skill_id'] == WEAK) != (q['ans'] == SORT.index('Weakens')):
                out.append('%s: the skill is "weaken a claim" exactly when the finding weakens it' % sid)
            if not re.match(r'^Claim: .+ Finding: .+ What does the finding do to the claim\?$', flat(q['text'])):
                out.append('%s: a "sort the finding" item gives a claim, a finding and the question' % sid)
        if sid in QUICK_QUOTES:
            said = flat(q['text']).replace(' / ', ' ')
            if not any(src == QUICK_QUOTES[sid] and wds in said for src, wds in snippets):
                out.append('%s: the quotation is not one recorded for the source check under %r' % (sid, QUICK_QUOTES[sid]))
        if sid.startswith('sk') != q['scored']:
            out.append('%s: Skill Practice items are scored and lesson items are not' % sid)
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != SKILL_IDS:
        out.append('each of the 7 skills needs the tab that teaches it: %s' % sorted(set(taught) ^ SKILL_IDS))
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    table = {m['id'] for m in items.get('mistakes', {}).values()}
    if not table or not table <= MISTAKE_IDS:
        out.append('the mistake table holds an id that is not in the list: %s' % sorted(table - MISTAKE_IDS))
    if any('wrong' in (m['label'] + ' ' + m['means']).lower() for m in items.get('mistakes', {}).values()):
        out.append('a mistake label or its meaning says "wrong"')
    return out


# ------------------------------------------------------------------ the built page
def visible(page):
    s = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', page, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))


def ems(fragment):
    """Words set in italics inside a reason: they are quotations and must be in the text or the choices."""
    return [flat(H.unescape(re.sub(r'<[^>]+>', '', m))) for m in re.findall(r'<em>(.*?)</em>', fragment, flags=re.S)]


def quoted_ok(fragment, source, where, out):
    src = flat(H.unescape(re.sub(r'<[^>]+>', '', source))).lower()
    for e in ems(fragment):
        if e in TITLES:
            continue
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
        if b.count('<u>'):
            out.append('page Q%d: nothing is underlined on this sheet' % n)
        if i < len(P):
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem']
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
            vis = flat(H.unescape(re.sub(r'<[^>]+>', '', b)))
            for c in P[i]['choices']:
                if flat(shown(c)) not in vis:
                    out.append('page Q%d: a choice of the items file is not on the page: %r' % (n, shown(c)[:40]))
    # lesson and exit questions: the answer a tap is checked against, and a note on every choice
    lesson = [q for q in items['rq'] if q['group'] == 'lesson']
    lq = re.findall(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)" data-skill="([^"]+)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(lq) != len(lesson):
        out.append('page: found %d lesson questions' % len(lq))
    for q, (a, sk, body) in zip(lesson, lq):
        if 'ABCD'[int(a)] != LESSON.get(q['where']) or sk != LESSON_SKILL.get(q['where']):
            out.append('page, %s: answer or skill differs from this checker' % q['where'])
        check_lis(body, int(a), q, 'page, ' + q['where'], out)
        if body.count('<u>'):
            out.append('page, %s: nothing is underlined on this sheet' % q['where'])
    ex = [q for q in items['rq'] if q['group'] == 'exit']
    eq = re.findall(r'<div class="lq exitq rexit" id="exit(\d)" data-ans="(\d)" data-skill="([^"]+)" data-why="([^"]*)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(eq) != len(EXIT):
        out.append('page: found %d exit questions' % len(eq))
    for i, (num, a, sk, why, body) in enumerate(eq[:len(EXIT)]):
        if int(num) != i + 1 or 'ABCD'[int(a)] != EXIT[i] or sk != EXIT_SKILL[i] or len(why) < 20:
            out.append('page, exit %d: answer, skill or explanation differs from this checker' % (i + 1))
        if i < len(ex):
            check_lis(body, int(a), ex[i], 'page, exit %d' % (i + 1), out)
        if body.count('<u>'):
            out.append('page, exit %d: nothing is underlined on this sheet' % (i + 1))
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
    ids = set(re.findall(r'data-m="([^"]*)"', page))
    if not ids <= MISTAKE_IDS:
        out.append('page: a choice carries a mistake id that is not in the list: %s' % sorted(ids - MISTAKE_IDS))
    text = visible(page)
    # an em dash is allowed only inside a quotation recorded for the source check, or in the title of Kipling's poem
    rest = flat(text).replace(' / ', ' ')
    for _, w in items.get('snippets', []):
        if '\u2014' in w:
            rest = rest.replace(flat(w), ' ')
    rest = rest.replace('"If\u2014"', ' ')
    if '\u2014' in rest:
        at = rest.index('\u2014')
        out.append('page: an em dash in the copy: ...%s...' % rest[max(0, at - 40):at + 30])
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + list(miss) + list(miss.values())
    later = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    if '\u2014' in later:
        out.append('page: an em dash in a label, a note or an explanation')
    text += ' ' + later
    quoted = ' '.join(w for _, w in items.get('snippets', []))
    for word in (r'\btraps?\b', r'\breal SAT\b', r'\bwrong\b', r'\bgauntlet\b', r'\btricks?\b', r'!(?=[\s"\u201d]|$)'):
        hits = [h for h in re.finditer(word, text, flags=re.I)]
        allowed = len(re.findall(word, quoted, flags=re.I))
        if len(hits) > allowed:
            out.append('page: wording to reread (%s): ...%s...' % (word, ' '.join(text[max(0, hits[-1].start() - 40):hits[-1].end() + 30].split())))
    links = {l for l in re.findall(r'href="(https?://[^"]+)"', page) if not l.startswith(('https://api.fontshare.com/', 'https://fonts.googleapis.com/'))}
    if 'href="../../index.html"' not in page:
        out.append('page: the link back to the library is missing')
    if not links <= LINKS or not {l for l in LINKS if 'test-prep' in l} <= links:
        out.append('page: links differ from the expected list: %s' % sorted(links ^ LINKS))
    for need in ('id="timerVal"', 'id="keyBody"', 'id="skillRows"', 'id="placeRows"', 'id="missRows"', 'id="skScore"', 'id="ruleBox"', 'id="scoreBody"'):
        if need not in page:
            out.append('page: missing %s' % need)
    if FOOTER not in page or 'All passages and questions are original' in page:
        out.append('page: the footer should say that the quotations are from works in the public domain')
    return out


def check_lis(body, ans, q, where, out):
    lis = re.findall(r'<li class="lq-c hl-zone"((?: data-m="[^"]*" data-lab="[^"]*")?) data-note="([^"]*)"', body)
    if len(lis) != 4:
        out.append('%s: needs four choices' % where)
        return
    src = q['text'] + ' ' + ' '.join(q['choices']) + ' ' + q['stem']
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
OTHER_SKILL = {STATE: SUP, SUP: WEAK, WEAK: SUP, PARTS: EX, EX: PARTS, QUO: QPOEM, QPOEM: QUO}


def other_stem(stem):
    if ' support ' in stem:
        return stem.replace(' support ', ' weaken ')
    if ' weaken ' in stem:
        return stem.replace(' weaken ', ' support ')
    if 'Which statement' in stem:
        return 'Which finding, if true, would most directly support the claim?'
    return 'Which statement, if true, would most effectively illustrate the claim?'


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
        quote = q['skill_id'] in QUOTE_SKILLS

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
        try_items(w + ': an older mistake id', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'reversed'))
        try_items(w + ': text too long', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' and so on' * 60))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        try_items(w + ': difficulty removed', lambda it, qi=qi: it['rq'][qi].pop('difficulty'))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
        # the rules this sheet adds
        try_items(w + ': question of another family', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', other_stem(it['rq'][qi]['stem'])))
        try_items(w + ': source line added', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', 'The following text is from a novel.'))
        try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [it['rq'][qi]['text'].split('. ')[0] + '.']))

        def no_off(it, qi=qi):
            x = it['rq'][qi]
            x['tag_ids'] = [TASK if t == OFF else t for t in x['tag_ids']]
            x['cites'] = [c or [x['proof'][0]] for c in x['cites']]
        try_items(w + ': no choice that is on the topic and off the claim', no_off)
        if q['skill_id'] == PARTS:
            def no_task(it, qi=qi):
                x = it['rq'][qi]
                x['tag_ids'] = ['text.reversed' if t == TASK else t for t in x['tag_ids']]
            try_items(w + ': no choice that covers half of the claim', no_task)
        if quote:
            try_items(w + ': a word of a quotation changed', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][other].replace(' the ', ' a ', 1).replace(' I ', ' we ', 1).replace(' and ', ' or ', 1)))
            try_items(w + ': quotation marks removed', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][other].strip('"')))
            try_items(w + ': the claim marker removed', lambda it, qi=qi: it['rq'][qi].__setitem__('text', re.sub(r'In the (novel|story|poem), ', 'Here, ', it['rq'][qi]['text'])))
            try_items(w + ': the title in the question changed', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', STEM_QUOTE % '"Another Work"'))
            try_items(w + ': proof taken from the background', lambda it, qi=qi: it['rq'][qi].__setitem__('proof', [it['rq'][qi]['text'].split('. ')[0]]))

            def other_source(it, qi=qi, other=other):
                qu = quotation(it['rq'][qi]['choices'][other])
                for s in it['snippets']:
                    if flat(s[1]) == qu:
                        s[0] = 'stevenson' if s[0] != 'stevenson' else 'kipling'
            try_items(w + ': a quotation recorded under another work', other_source)
            if q['skill_id'] == QPOEM:
                try_items(w + ': line breaks of a poem removed', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][other].replace(' / ', ' ')))
        else:
            try_items(w + ': a choice turned into a quotation', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, '"%s"' % it['rq'][qi]['choices'][other]))
            try_items(w + ': the claim word taken out of the text', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'text', re.sub('|'.join(CLAIM_WORDS.values()), 'thing', it['rq'][qi]['text'], flags=re.I)) or it['rq'][qi].__setitem__('proof', [it['rq'][qi]['text'].split()[0]]) or it['rq'][qi].__setitem__('cites', [[], [], [], []]))
            try_items(w + ': literary label on an informational text', lambda it, qi=qi: it['rq'][qi].__setitem__('kind', 'Fiction'))

    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group and x['skill_id'] not in QUOTE_SKILLS:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ', and that is the point the text goes on to make in its last few lines.'
            elif x['group'] == group:
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:30] + '"'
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
    try_items('practice: other choices cut shorter than the answer', trim_wrong)
    for qi, q in enumerate(items['quick']):
        w = q['where']
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])))
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', EX))
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''))
        try_items(w + ': a note removed', lambda it, qi=qi: it['quick'][qi]['notes'].pop(sorted(it['quick'][qi]['notes'])[0]))
        if q['kind'] in FIXED:
            try_items(w + ': an option renamed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(2, 'Does nothing'))
            try_items(w + ': the claim line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace('Claim: ', '')))
        if w.split()[-1] in QUICK_QUOTES:
            def change_quote(it, qi=qi):
                x = it['quick'][qi]
                head, tail = x['text'].split(' Which claim does')
                wds = head.split(' ')
                wds.insert(len(wds) - 2, 'truly')
                x['text'] = ' '.join(wds) + ' Which claim does' + tail
            try_items(w + ': a word added to the quotation', change_quote)
    try_items('a taught skill dropped', lambda it: it['taught'].pop(QPOEM))
    try_items('a recorded quotation with no source', lambda it: it['snippets'][0].__setitem__(0, 'nobody'))
    try_items('a My Answers row dropped', lambda it: it['skill_order'].pop())
    try_items('an older id in the mistake table', lambda it: it['mistakes']['opp'].__setitem__('id', 'reversed'))
    # the page
    for i, L in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(L)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '\0', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="coe-textual"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '\0', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.off-claim" data-lab="On the topic, off the claim">' % (n, a))
        try_page('page Q%d: an older mistake id on a choice' % n, mm.group(0) if mm else '\0', re.sub(r'data-m="text\.', 'data-m="', mm.group(0)) if mm else '')
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    anchor = 'Say what would show it'
    try_page('page: em dash in copy', anchor, anchor + ' \u2014 all of it')
    try_page('page: the word trap', anchor, anchor + ' and avoid the trap')
    try_page('page: the word wrong', anchor, anchor + ' and skip the wrong choices')
    try_page('page: exclamation point', anchor, anchor + '!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: footer line removed', FOOTER, '')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"On the topic, off the claim":', '"On the topic, off the clai":')
    try_page('page: a label that says wrong', '"Half of what the question asks"', '"Wrong half of the question"', 0)
    first = [q for q in items['rq'] if q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", first['text']).group(0).rstrip()
    try_page('page, %s: underline added' % first['where'], lead, '<u>' + lead[:20] + '</u>' + lead[20:])
    for q in [x for x in items['rq'] if x['group'] == 'practice' and x['skill_id'] in QUOTE_SKILLS]:
        # change a word of the quoted answer where the page shows it as a choice
        said = [w for w in words(shown(q['choices'][q['ans']])) if len(w) > 5][0]
        at = page.find('<label class="choice" id="c%d_%d"' % (int(q['where'].split('Q')[1]), q['ans']))
        pos = page.find(said, at) if at >= 0 else -1
        made += 1
        if pos < 0:
            missed.append('page, %s: a word of the quoted answer changed (could not plant)' % q['where'])
        elif check_page(page[:pos] + said[::-1] + page[pos + len(said):], items):
            caught += 1
        else:
            missed.append('page, %s: a word of the quoted answer changed' % q['where'])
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
