#!/usr/bin/env python3
"""Answer and tag checker for SAT Reading 8: Cross-Text Connections.

Usage:  python3 verify_reading8.py <built html> reading8_items.json [--planted]

The checker has its own answer key and its own skill tag for every question, typed here by hand and never read
from the content file. It checks the items file the build writes (every question with its two texts, choices, key,
tags, reasons, and the words in the texts that each reason points to) and then the built page (what a student's
browser will actually score against). With --planted it damages copies of the items and of the page in many small
ways and confirms that each one is reported. It needs only the Python standard library.

Rules this sheet adds to the ones in the checkers of SAT Reading 3 to 7:
- every question has two texts, labeled Text 1 and Text 2, each of 40 to 90 words and no more than 160 together,
  with no source line (every text on this sheet is ours);
- the question follows the form of its skill: a response question asks how the author of Text 2, or someone named
  in Text 2, would respond to or describe something in Text 1; an agreement question asks what both would agree
  with; a difference question names a side in each text; a relationship question asks how the two texts relate;
- a person the question places in a text is named in that text;
- part of Text 1 is underlined when, and only when, the question says "underlined";
- the answer's proof points to words in Text 1 and to words in Text 2;
- every choice is a full sentence; a relationship choice begins "Text 2", and a difference choice has two halves;
- the tags follow the skill: an agreement question has a choice that only one author holds, an "agrees in part"
  question has an answer with "but" and a choice that goes too far, a response question has a choice that gets
  the link backward or belongs to the other author, a difference question has a choice that gives each side the
  other's view, and a relationship question has a choice that gets the link backward;
- the answer is never the only choice with a cautious word (may, could, probably); an "agrees in part" question
  has at least three choices with "but"; across the sheet at least three answers use a strong word that the texts
  support, and the answer is the only choice without a strong word in no more than a quarter of the questions;
- dollar signs: at most one in each text and each choice and none in a reason, because the results report for a
  tutor loads a math renderer that reads two dollar signs in one line as a formula;
- quick items: "Name the response", "Both or one" and "Name the relationship" offer the same fixed options every
  time, and a "State the view" item has an option that is a view the author only reports;
- mistake ids are the ids of the library's mistake list (diagnostic-platform/mistakes.json), type "text".
"""
import copy, html as H, json, re, sys

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'CBADCADBDACBADBC'
EXIT = 'BADC'
LESSON = {'Respond, worked example': 'B', 'Respond, Try It 1': 'C', 'Respond, Try It 2': 'A', 'Respond, Try It 3': 'D',
          'Agree, worked example': 'D', 'Agree, Try It 1': 'B', 'Agree, Try It 2': 'C',
          'Relate, worked example': 'A', 'Relate, Try It 1': 'B', 'Relate, Try It 2': 'C'}
EACH = 'cross-text-each-position'
RESPOND, PARTIAL, AGREE = 'cross-text-response', 'cross-text-partial-agreement', 'cross-text-agree'
RELATE, DIFFER = 'cross-text-relationship', 'cross-text-difference'
# the five rows of My Answers, in order; with EACH, the six ids under "cross-text" in the skills map
SKILL_LIST = [RESPOND, PARTIAL, AGREE, RELATE, DIFFER]
SKILL_IDS = set(SKILL_LIST) | {EACH}
PRACTICE_SKILL = [RESPOND, AGREE, AGREE, PARTIAL, DIFFER, RESPOND, AGREE, RELATE, PARTIAL, RESPOND, AGREE, RESPOND, DIFFER, PARTIAL, RELATE, RESPOND]
EXIT_SKILL = [RESPOND, PARTIAL, AGREE, DIFFER]
LESSON_SKILL = {'Respond, worked example': RESPOND, 'Respond, Try It 1': RESPOND, 'Respond, Try It 2': PARTIAL, 'Respond, Try It 3': PARTIAL,
                'Agree, worked example': AGREE, 'Agree, Try It 1': AGREE, 'Agree, Try It 2': AGREE,
                'Relate, worked example': RELATE, 'Relate, Try It 1': DIFFER, 'Relate, Try It 2': RELATE}
# questions in which part of Text 1 is underlined
UNDERLINED = {'Respond, Try It 1', 'practice Q6', 'practice Q12'}
# the tab that teaches each skill
TAUGHT_TAB = {EACH: 'gameplan', RESPOND: 'respond', PARTIAL: 'respond', AGREE: 'agree', RELATE: 'relate', DIFFER: 'relate'}
# quick items: id -> (index of the answer, skill)
QUICK = {'tiG1': (1, EACH), 'tiG2': (2, EACH),
         'skA1': (1, EACH), 'skA2': (2, EACH), 'skA3': (0, EACH), 'skA4': (0, EACH), 'skA5': (2, EACH), 'skA6': (1, EACH),
         'skB1': (0, RESPOND), 'skB2': (1, RESPOND), 'skB3': (2, PARTIAL), 'skB4': (2, PARTIAL), 'skB5': (1, RESPOND), 'skB6': (0, RESPOND),
         'skC1': (0, AGREE), 'skC2': (1, AGREE), 'skC3': (2, AGREE), 'skC4': (0, AGREE), 'skC5': (3, AGREE), 'skC6': (2, AGREE),
         'skD1': (2, RELATE), 'skD2': (1, RELATE), 'skD3': (0, RELATE), 'skD4': (1, DIFFER), 'skD5': (2, DIFFER), 'skD6': (0, DIFFER)}
# the kinds of quick item, by the set they belong to (the first three of Set D name a relationship, the last three a difference)
QUICK_KIND = {'tiG': 'State the view', 'skA': 'State the view', 'skB': 'Name the response', 'skC': 'Both or one',
              'skD1': 'Name the relationship', 'skD2': 'Name the relationship', 'skD3': 'Name the relationship',
              'skD4': 'Find the difference', 'skD5': 'Find the difference', 'skD6': 'Find the difference'}
# quick items whose options are the same fixed list every time; the answer-length rule does not apply to them
OPTIONS = {'Name the response': ['Agrees', 'Disagrees', 'Agrees in part'],
           'Both or one': ['Both authors', 'Only the author of Text 1', 'Only the author of Text 2', 'Neither author'],
           'Name the relationship': ['Text 2 supports Text 1.', 'Text 2 challenges Text 1.', 'Text 2 explains what Text 1 describes.']}
FIXED = set(OPTIONS)
QUICK_FORM = {'State the view': r'^.+ (Which statement gives the view that this author holds|What is the view of the author of Text [12])\?$',
              'Name the response': r'^Text 1: .+ Text 2: .+ The author of Text 2 \.\.\.$',
              'Both or one': r'^Statement: .+ Who would agree with this statement\?$',
              'Name the relationship': r'^Text 1: .+ Text 2: .+ How do the two texts relate\?$',
              'Find the difference': r'^Text 1: .+ Text 2: .+ The two texts differ about \.\.\.$'}
# the questions this sheet asks, by skill
RESPONSE_Q = re.compile(r'^Based on the texts, how would (the author of Text 2|(.+) \(Text 2\)) most likely (respond to|describe) (.+) in Text 1\?$')
AGREE_Q = re.compile(r'^Based on the texts, (both authors|(.+) \(Text 1\) and (.+) \(Text 2\)) would most likely agree with which statement\?$')
DIFFER_Q = re.compile(r'^Which choice best describes a difference in how (.+) \(Text 1\) and (.+) \(Text 2\) (.+)\?$')
RELATE_Q = 'Which choice best describes the relationship between the two texts?'
OPP, STRONGT, OTHER = 'text.reversed', 'text.too-strong', 'text.other-author'
# the ids of the kit's mistake table; this sheet's questions use all but too-narrow (quick items only), too-broad and outside-knowledge
MISTAKE_IDS = {'text.too-narrow', 'text.too-broad', 'text.not-in-text', OPP, STRONGT, 'text.half-right', 'text.same-words', 'text.not-the-answer',
               'text.outside-knowledge', OTHER}
NEEDS_CITE = {'text.too-narrow', OPP, 'text.half-right', 'text.same-words', 'text.not-the-answer', OTHER}
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|nothing|nowhere|proved|proves|prove|must|entirely|completely|throughout|impossible|certain|certainly|cannot|whole|any|alone|sure|single)\b', re.I)
HEDGE = re.compile(r'\b(may|might|could|probably|perhaps|likely|possibly)\b', re.I)
KINDS = {'Science', 'History', 'Social science', 'Arts'}
DIFFICULTY = {'easy', 'medium', 'hard'}
EACH_WORDS, PAIR_WORDS = (40, 90), 160
# at least this many of the 30 answers use a strong word that the texts support
FIRM_ANSWERS = 3
# words a reason may set in italics although they are not words of the texts or the choices
TITLES = set()
# subjects of earlier sheets in the library (SAT Reading 1 to 7, the grammar sheets, the diagnostic); a text here should not reuse one
USED_BEFORE = ['plastic-eating', 'sea otter', 'cholera', 'bumblebee', "L'Anse aux Meadows", 'Sylvia Earle', 'quipu', 'Rachel Carson', 'Diego Rivera',
               'Eiffel', 'Voyager', 'Maya Lin', 'Mary Anning', 'Harriet Quimby', 'Ramanujan', 'Goodall', 'Dead Sea Scrolls', 'Nightingale', 'Mendeleev',
               'Tutankhamun', 'Golden Gate', 'saffron', 'Mount Erebus',
               # SAT Reading 3
               'slime mold', 'G\u00f6bekli', 'Lehmann', 'flytrap', 'Rosetta', 'leafcutter', 'Greenland shark', 'Pony Express', 'Asawa', 'Mozart', 'Hokusai',
               'Iyengar', 'H\u014dk\u016ble', 'Roman harbor', 'Hardin', 'Nicaragua', 'gecko', 'Mercator', 'saguaro', 'octopus', 'yogurt', 'hummingbird',
               'Brookfield', 'sourdough', 'flamingo', 'marathon', 'Little Women', 'Three Men in a Boat',
               # SAT Reading 4
               'shipping container', 'Great Wall', 'Cranford', 'Labov', 'Eratosthenes', 'tulip', 'dung beetle', 'Mischel', 'bowerbird', 'Stradivari',
               'Sequoyah', 'Kaufmann', 'Jane Jacobs', 'longitude', 'Bentley', 'Vienna', 'peppered moth', 'Penny Post',
               # found in other sheets when Reading 4 was drafted
               'tardigrade', 'Tharp', 'Braille', 'waggle', 'goldfish', 'sandwich shop', 'axolotl', 'cuttlefish', 'lyrebird', 'monarch', 'Erie Canal', 'Antikythera',
               'Lamarr', 'Bessie Coleman', 'kintsugi', 'tree ring', 'Douglass', 'continental drift', 'echolocat', 'time zone',
               # SAT Reading 5
               'archerfish', 'godwit', 'Reiniger', 'Vesuvius', 'Francesco Redi', 'Kuuk', 'Loftus', 'Nellie Bly', 'Heyerdahl', 'Monet', 'Chaser', 'Galton', 'Rapa Nui',
               'pitcher plant', 'Latan', 'Jacob Lawrence', 'minimum wage', 'tree shrew', 'Mill Street', 'night heron',
               # SAT Reading 6, and subjects set aside while Reading 7 was drafted
               'Mohs', 'Sears Tower', 'lichen', 'Ayumu', 'Monte Verde',
               # SAT Reading 7
               'stomata', 'wug', 'beewolf', 'Abraham Wald', 'magpie', 'Vinland', 'Smyrna', 'ultramarine', 'Tambora', 'Stroop', 'barn owl', 'pellagra',
               'Federalist', 'Ceylon', 'ultimatum', 'Kauai', 'Canterville', 'trilobite', 'Versailles', 'zebra', 'Messerli', 'Linear B', '\u00d6tzi', 'Asch',
               'Sinosauropteryx', 'Henrich', 'Dunbar',
               # found on other sheets by a search of the whole library when Reading 8 was checked (Words in Context, Reading 1)
               'Yellowstone', 'Tabby', 'KIC 8462852', 'Voynich']
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/'
LINKS = {SITE + 'SAT-Reading-7-Inferences.html', SITE + 'SAT-Reading-5-Textual-Evidence.html', SITE + 'SAT-Reading-3-Main-Idea-and-Details.html',
         SITE + 'SAT-Reading-2-Three-Strategies-Mixed-Review.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
FOOTER = 'All passages and questions are original to Learning Curve Collective.'
STOP = set('the a an and or but of to in on at for with by from as is are was were be been it its this that these those he she his her they them their not no'.split())
# words in a phrase such as "the authors of the 2010 study" that need not be in the text
PLAIN_WORDS = STOP | set('author authors team teams colleagues study view views account usual his her'.split())


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


def shown(c):
    """A choice as a student sees it, for measuring its length."""
    return H.unescape(re.sub(r'<[^>]+>', '', c))


def named_in(phrase, text):
    """Is the person or group a question places in a text named in that text?"""
    phrase = flat(H.unescape(re.sub(r'<[^>]+>', '', phrase)))
    names = [w.rstrip("'s").rstrip("'") for w in re.findall(r"\b[A-Z][A-Za-z\u00C0-\u024F']+", phrase)]
    if names:
        return all(n in text for n in names)
    rest = [w for w in re.findall(r"[a-z0-9]+", phrase.lower()) if w not in PLAIN_WORDS]
    return bool(rest) and all(w in text.lower() for w in rest)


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
    if q.get('difficulty') not in DIFFICULTY:
        bad('needs a difficulty (easy, medium or hard) for the tag file')
    # two texts
    texts = [flat(t) for t in q.get('texts') or []]
    if q['textkind'] != 'pair' or len(texts) != 2:
        bad('every question on this sheet has two texts')
        return
    text = flat(q['text'])
    if text != ' '.join(texts):
        bad('the stored text is not Text 1 followed by Text 2')
    counts = [len(t.split()) for t in texts]
    for i, n in enumerate(counts):
        if not EACH_WORDS[0] <= n <= EACH_WORDS[1]:
            bad('Text %d has %d words; this sheet keeps each text between %d and %d' % (i + 1, n, EACH_WORDS[0], EACH_WORDS[1]))
    if sum(counts) > PAIR_WORDS:
        bad('the two texts have %d words together; this sheet keeps a pair at %d or fewer' % (sum(counts), PAIR_WORDS))
    if q['src'] or q['intro']:
        bad('every text on this sheet is ours, so it has no source line')
    # the question follows the form of its skill
    stem = flat(H.unescape(re.sub(r'<[^>]+>', '', q['stem'])))
    one = two = None
    if skill in (RESPOND, PARTIAL):
        m = RESPONSE_Q.match(stem)
        if not m:
            bad('a response question asks how the author of Text 2, or someone named in Text 2, would respond to or describe something in Text 1')
        else:
            two = m.group(2)
    elif skill == AGREE:
        m = AGREE_Q.match(stem)
        if not m:
            bad('an agreement question asks which statement both would most likely agree with')
        else:
            one, two = m.group(2), m.group(3)
    elif skill == DIFFER:
        m = DIFFER_Q.match(stem)
        if not m:
            bad('a difference question names a side in Text 1 and a side in Text 2')
        else:
            one, two = m.group(1), m.group(2)
    elif stem != RELATE_Q:
        bad('a relationship question asks %r' % RELATE_Q)
    if one and not named_in(one, texts[0]):
        bad('the question places %r in Text 1, and Text 1 does not name them' % one)
    if two and not named_in(two, texts[1]):
        bad('the question places %r in Text 2, and Text 2 does not name them' % two)
    # underlines
    under = [flat(u) for u in q.get('under') or []]
    if ('underlined' in stem) != (w in UNDERLINED):
        bad('this checker expects %s' % ('the question to ask about the underlined claim' if w in UNDERLINED else 'no question about an underlined claim'))
    if 'underlined' in stem:
        if len(under) != 1 or under[0] not in texts[0]:
            bad('the question asks about the underlined claim, so one part of Text 1 is underlined')
        elif not any(flat(p) == under[0] or under[0] in flat(p) or flat(p) in under[0] for p in q['proof']):
            bad('the proof should include the underlined claim')
    elif under:
        bad('part of a text is underlined, and the question does not say "underlined"')
    # proof in both texts
    proofs = [flat(p) for p in q['proof'] or ['']]
    for pr in proofs:
        if not pr or pr not in text:
            bad('proof is not in the texts: %r' % pr)
    if not any(pr and pr in texts[0] for pr in proofs) or not any(pr and pr in texts[1] for pr in proofs):
        bad('the proof has to point to words in Text 1 and to words in Text 2')
    for i, c in enumerate(ch):
        s = shown(c)
        if not s[:1].isupper() or not s.rstrip().endswith('.'):
            bad('choice %s should be a full sentence' % 'ABCD'[i])
        if skill == RELATE and not s.startswith('Text 2 '):
            bad('choice %s of a relationship question should begin "Text 2"' % 'ABCD'[i])
        if skill == DIFFER and ', and ' not in s:
            bad('choice %s of a difference question needs two halves, one for each text' % 'ABCD'[i])
    tags = []
    for i, (c, tid, why, cites) in enumerate(zip(ch, q['tag_ids'], q['reasons'], q['cites'])):
        L = 'ABCD'[i]
        if len(why.split()) < 6 or not why.rstrip().endswith(('.', '?', '!')):
            bad('choice %s needs a reason that is a full sentence' % L)
        for ci in cites:
            if flat(ci) not in text:
                bad('choice %s points to words that are not in the texts: %r' % (L, ci))
        if tid == 'ok':
            continue
        tags.append(tid)
        if tid not in MISTAKE_IDS:
            bad('choice %s has an unknown mistake tag %r' % (L, tid))
        if tid in NEEDS_CITE and not cites:
            bad('choice %s (%s) has to point to words in the texts' % (L, tid))
        if tid == STRONGT and not STRONG.search(shown(c)):
            bad('choice %s is tagged too strong but has no strong word' % L)
        if tid == 'text.same-words':
            shared = {x.lower() for x in words(c)} & {x.lower() for x in words(text)} - STOP
            if not shared:
                bad('choice %s is tagged as reusing words from the texts but shares none' % L)
        if tid == 'text.not-in-text':
            cw = [x.lower() for x in words(shown(c))]
            tw = ' '.join(x.lower() for x in words(text))
            if any(' '.join(cw[j:j + 6]) in tw for j in range(max(0, len(cw) - 5))):
                bad('choice %s is tagged not in the text but repeats six words in a row from the texts' % L)
        if c.lower().startswith(('all of the above', 'none of the above')):
            bad('choice %s: no "all of the above" choices' % L)
    if len(tags) == 3 and len(set(tags)) == 1:
        bad('all three other choices carry the same mistake tag')
    # the tags follow the skill
    answer = shown(ch[q['ans']])
    if skill == AGREE and OTHER not in tags:
        bad('an agreement question needs a choice that only one author holds')
    if skill == PARTIAL:
        if STRONGT not in tags:
            bad('an "agrees in part" question needs a choice that goes too far')
        if ' but ' not in answer:
            bad('the answer to an "agrees in part" question has two parts joined by "but"')
        if sum(1 for c in ch if ' but ' in shown(c)) < 3:
            bad('an "agrees in part" question needs at least three choices with "but", so that the form does not give the answer away')
    if skill == RESPOND and not {OPP, OTHER} & set(tags):
        bad('a response question needs a choice that gets the link backward or belongs to the other author')
    if skill == DIFFER and OTHER not in tags:
        bad('a difference question needs a choice that gives each side the other side\'s view')
    if skill == RELATE and OPP not in tags:
        bad('a relationship question needs a choice that gets the link backward')
    if HEDGE.search(answer) and not any(HEDGE.search(shown(c)) for i, c in enumerate(ch) if i != q['ans']):
        bad('the answer is the only choice with a cautious word (may, could, probably)')
    # the results report for a tutor reads two dollar signs in one line as a formula
    if any(t.count('$') > 1 for t in texts + [shown(c) for c in ch]) or any('$' in r for r in q['reasons']):
        bad('dollar signs: at most one in each text and each choice, and none in a reason (two in one line turn into a formula in the results report)')
    for u in USED_BEFORE:
        if u.lower() in (q['text'] + ' ' + ' '.join(ch)).lower():
            bad('reuses a subject from an earlier sheet: %s' % u)


def length_rank(q):
    """1 when no other choice is longer than the answer, up to 4 (or the number of choices) when all are."""
    a = len(shown(q['choices'][q['ans']]))
    return 1 + sum(1 for i, c in enumerate(q['choices']) if i != q['ans'] and len(shown(c)) > a)


def strictly_longest(q):
    a = len(shown(q['choices'][q['ans']]))
    return all(len(shown(c)) < a for i, c in enumerate(q['choices']) if i != q['ans'])


def quick_kind(sid):
    return QUICK_KIND.get(sid) or QUICK_KIND.get(sid[:3])


def check_quick(sid, q, out):
    ans, skill = QUICK[sid]
    kind = quick_kind(sid)
    text = flat(q['text'])
    n = len(OPTIONS[kind]) if kind in FIXED else 3
    if q['ans'] != ans:
        out.append('%s: answer is option %d, this checker says %d' % (sid, q['ans'] + 1, ans + 1))
    if q['skill_id'] != skill:
        out.append('%s: skill is %s, this checker says %s' % (sid, q['skill_id'], skill))
    if q['kind'] != kind:
        out.append('%s: kind is %r, this checker says %r' % (sid, q['kind'], kind))
    if len(set(q['choices'])) != len(q['choices']) or len(q['choices']) != n:
        out.append('%s: needs %d different options' % (sid, n))
        return
    if len(q['why'].split()) < 6:
        out.append('%s: needs an explanation' % sid)
    if set(q['notes']) != {str(i) for i in range(len(q['choices'])) if i != q['ans']}:
        out.append('%s: each other option needs its own note' % sid)
    for i, t in enumerate(q['tag_ids']):
        if (t == 'ok') != (i == q['ans']) or (t not in MISTAKE_IDS | {'ok', ''}):
            out.append('%s: tags and answer disagree, or an unknown tag' % sid)
    tags = set(q['tag_ids'])
    if sid.startswith('sk') != q['scored']:
        out.append('%s: Skill Practice items are scored and lesson items are not' % sid)
    if not re.match(QUICK_FORM[kind], text):
        out.append('%s: a "%s" item does not have the form this checker expects' % (sid, kind.lower()))
    if kind in FIXED and q['choices'] != OPTIONS[kind]:
        out.append('%s: a "%s" item offers %s' % (sid, kind.lower(), ', '.join(OPTIONS[kind])))
    if kind == 'Name the response' and (skill == PARTIAL) != (q['choices'][q['ans']] == 'Agrees in part'):
        out.append('%s: the skill is "agrees in part" when, and only when, that is the answer' % sid)
    if kind == 'State the view' and OTHER not in tags:
        out.append('%s: a "state the view" item needs an option that is a view the author only reports' % sid)
    if '$' in text + ' '.join(q['choices']) + q['why'] + ' '.join(q['notes'].values()):
        out.append('%s: no dollar signs in a quick item (two in one line turn into a formula in the results report)' % sid)
    if kind == 'Find the difference':
        if OPP not in tags:
            out.append('%s: a "find the difference" item needs an option on which the two texts agree' % sid)
        if not all(c.endswith('.') and c[:1].islower() for c in q['choices']):
            out.append('%s: each option finishes the sentence "The two texts differ about"' % sid)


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
        lower = sum(1 for r in ranks if r == 4)
        if lower * 2 > len(G):
            out.append('%s: the answer is the shortest choice in %d of %d questions' % (g, lower, len(G)))
    if sum(1 for q in P if length_rank(q) == 4) < 3:
        out.append('practice: the answer is the shortest choice in fewer than 3 of %d questions' % len(P))
    # strong wording must not give the answer away either: some answers are firm, and the answer is seldom the only
    # choice without a strong word (a blind solver guessed many answers of the first draft from that alone)
    scored_q = [q for g in ('lesson', 'practice', 'exit') for q in groups[g] if len(q['choices']) == 4 and q['ans'] < 4]
    firm = sum(1 for q in scored_q if STRONG.search(shown(q['choices'][q['ans']])))
    if firm < FIRM_ANSWERS:
        out.append('strong words: only %d of %d answers use a strong word (no, nothing, all), so a strong word always marks a miss' % (firm, len(scored_q)))
    mild = [q['where'] for q in scored_q if not STRONG.search(shown(q['choices'][q['ans']]))
            and all(STRONG.search(shown(c)) for i, c in enumerate(q['choices']) if i != q['ans'])]
    if len(mild) * 4 > len(scored_q):
        out.append('strong words: the answer is the only choice without a strong word in %d of %d questions (%s)' % (len(mild), len(scored_q), ', '.join(mild)))
    worded = [q for q in items['quick'] if q['item'] == 'choose' and q['kind'] not in FIXED and q['ans'] < len(q['choices'])]
    longest = sum(1 for q in worded if strictly_longest(q))
    if longest * 3 > len(worded) + 2:
        out.append('quick choices: the answer is the longest choice in %d of %d items' % (longest, len(worded)))
    run = max(len(m.group(0)) for m in re.finditer(r'(.)\1*', ''.join('ABCD'[q['ans']] for q in P)))
    if run > 2:
        out.append('practice: the same answer letter %d times in a row' % run)
    texts = [t for q in rq for t in (q.get('texts') or [q['text']])]
    if len(set(texts)) != len(texts):
        out.append('two questions share a text')
    order = [items['skills'].get(s) for s in items.get('skill_order', [])]
    if order != SKILL_LIST:
        out.append('the My Answers rows should be the 5 skills in the order of this checker')
    if set(order) != {q['skill_id'] for q in P}:
        out.append('the My Answers rows and the skills used in the practice section differ')
    if items.get('lit'):
        out.append('this sheet quotes no book, so it has no table of sources')
    # quick items
    quick = {q['where'].split()[-1]: q for q in items['quick']}
    if set(quick) != set(QUICK):
        out.append('quick items differ from this checker: %s' % sorted(set(quick) ^ set(QUICK)))
    for sid, q in quick.items():
        if sid in QUICK:
            check_quick(sid, q, out)
    for kind in FIXED:
        got = [q['ans'] for q in items['quick'] if q['kind'] == kind]
        if got and max(got.count(a) for a in set(got)) * 2 > len(got) + 1:
            out.append('quick items, %s: one option is the answer in more than half of the items' % kind.lower())
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != SKILL_IDS:
        out.append('each of the 6 skills needs the tab that teaches it: %s' % sorted(set(taught) ^ SKILL_IDS))
    elif any(taught[s].get('tab') != TAUGHT_TAB[s] for s in SKILL_IDS):
        out.append('a skill is listed under a tab that does not teach it: %s' % sorted(s for s in SKILL_IDS if taught[s].get('tab') != TAUGHT_TAB[s]))
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    table = {m['id'] for m in items.get('mistakes', {}).values()}
    if not table or not table <= MISTAKE_IDS or OTHER not in table:
        out.append('the mistake table holds an id that is not in the list, or lacks "The other author\'s view": %s' % sorted(table ^ MISTAKE_IDS))
    if any('wrong' in (m['label'] + ' ' + m['means']).lower() for m in items.get('mistakes', {}).values()):
        out.append('a mistake label or its meaning says "wrong"')
    return out


# ------------------------------------------------------------------ the built page
def visible(page):
    s = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', page, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))


def ems(fragment):
    """Words set in italics inside a reason: they are quotations and must be in the texts or the choices."""
    return [flat(H.unescape(re.sub(r'<[^>]+>', '', m))) for m in re.findall(r'<em>(.*?)</em>', fragment, flags=re.S)]


def quoted_ok(fragment, source, where, out):
    src = flat(H.unescape(re.sub(r'<[^>]+>', '', source))).lower()
    for e in ems(fragment):
        if e in TITLES:
            continue
        if e.lower().strip('.,;:?!') not in src and e.lower() not in src:
            out.append('%s: the reason quotes words that are not in the texts or the choices: %r' % (where, e))


def pair_ok(block, q, where, out):
    """The two texts of a question as the page shows them: one box, both labels, an underline only when asked for."""
    if block.count('<div class="txt hl-zone pair">') != 1 or block.count('<p class="tx-lab">Text 1</p>') != 1 or block.count('<p class="tx-lab tx-two">Text 2</p>') != 1:
        out.append('%s: the page should show the two texts in one box, labeled Text 1 and Text 2' % where)
        return
    box = block.split('<div class="txt hl-zone pair">')[1].split('</div>')[0]
    first, second = box.split('<p class="tx-lab tx-two">Text 2</p>')
    want = 1 if q['where'] in UNDERLINED else 0
    if first.count('<u>') != want or second.count('<u>'):
        out.append('%s: %s' % (where, 'one part of Text 1 should be underlined' if want else 'nothing should be underlined'))
    vis = [flat(H.unescape(re.sub(r'<[^>]+>', '', x))) for x in (first.replace('Text 1', '', 1), second)]
    for i in (0, 1):
        if flat(q['texts'][i]) != vis[i]:
            out.append('%s: Text %d on the page differs from the items file' % (where, i + 1))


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
        if i < len(P):
            pair_ok(b, P[i], 'page Q%d' % n, out)
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem']
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
            vis = flat(H.unescape(re.sub(r'<[^>]+>', '', b)))
            for c in P[i]['choices']:
                if flat(shown(c)) not in vis:
                    out.append('page Q%d: a choice of the items file is not on the page: %r' % (n, shown(c)[:40]))
            if flat(shown(P[i]['stem'])) not in vis:
                out.append('page Q%d: the question of the items file is not on the page' % n)
    # lesson and exit questions: the answer a tap is checked against, and a note on every choice
    lesson = [q for q in items['rq'] if q['group'] == 'lesson']
    lq = re.findall(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)" data-skill="([^"]+)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(lq) != len(lesson):
        out.append('page: found %d lesson questions' % len(lq))
    for q, (a, sk, body) in zip(lesson, lq):
        if 'ABCD'[int(a)] != LESSON.get(q['where']) or sk != LESSON_SKILL.get(q['where']):
            out.append('page, %s: answer or skill differs from this checker' % q['where'])
        check_lis(body, int(a), q, 'page, ' + q['where'], out)
        pair_ok(body, q, 'page, ' + q['where'], out)
    ex = [q for q in items['rq'] if q['group'] == 'exit']
    eq = re.findall(r'<div class="lq exitq rexit" id="exit(\d)" data-ans="(\d)" data-skill="([^"]+)" data-why="([^"]*)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(eq) != len(EXIT):
        out.append('page: found %d exit questions' % len(eq))
    for i, (num, a, sk, why, body) in enumerate(eq[:len(EXIT)]):
        if int(num) != i + 1 or 'ABCD'[int(a)] != EXIT[i] or sk != EXIT_SKILL[i] or len(why) < 20:
            out.append('page, exit %d: answer, skill or explanation differs from this checker' % (i + 1))
        if i < len(ex):
            check_lis(body, int(a), ex[i], 'page, exit %d' % (i + 1), out)
            pair_ok(body, ex[i], 'page, exit %d' % (i + 1), out)
    # every pair of texts on the page: the 30 questions, the Game Plan example and the two pairs of Set C
    boxes = page.count('<div class="txt hl-zone pair">')
    if boxes != len(items['rq']) + 3 or page.count('<p class="tx-lab">Text 1</p>') != boxes or page.count('<p class="tx-lab tx-two">Text 2</p>') != boxes:
        out.append('page: expected %d pairs of texts, each labeled Text 1 and Text 2; found %d' % (len(items['rq']) + 3, boxes))
    if page.count('<div class="sk-text"><div class="txt hl-zone pair">') != 2:
        out.append('page: Set C of Skill Practice should print its two pairs of texts')
    if page.count('<u>') != len(UNDERLINED):
        out.append('page: expected %d underlined claims, found %d' % (len(UNDERLINED), page.count('<u>')))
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
    labs = {H.unescape(x) for x in re.findall(r'data-lab="([^"]+)"', page)}
    if not labs or labs - set(miss):
        out.append('page: a label on a choice has no meaning in the results table: %s' % sorted(labs - set(miss)))
    ids = set(re.findall(r'data-m="([^"]*)"', page))
    if not ids <= MISTAKE_IDS:
        out.append('page: a choice carries a mistake id that is not in the list: %s' % sorted(ids - MISTAKE_IDS))
    text = visible(page)
    if '\u2014' in text:
        at = text.index('\u2014')
        out.append('page: an em dash in the copy: ...%s...' % ' '.join(text[max(0, at - 40):at + 30].split()))
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + list(miss) + list(miss.values())
    later = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    if '\u2014' in later:
        out.append('page: an em dash in a label, a note or an explanation')
    text += ' ' + later
    for word in (r'\btraps?\b', r'\breal SAT\b', r'\bwrong\b', r'\bgauntlet\b', r'\btricks?\b', r'!(?=[\s"\u201d]|$)'):
        hits = [h for h in re.finditer(word, text, flags=re.I)]
        if hits:
            out.append('page: wording to reread (%s): ...%s...' % (word, ' '.join(text[max(0, hits[-1].start() - 40):hits[-1].end() + 30].split())))
    links = {l for l in re.findall(r'href="(https?://[^"]+)"', page) if not l.startswith(('https://api.fontshare.com/', 'https://fonts.googleapis.com/'))}
    if 'href="../../index.html"' not in page:
        out.append('page: the link back to the library is missing')
    if not links <= LINKS or not {l for l in LINKS if 'test-prep' in l} <= links:
        out.append('page: links differ from the expected list: %s' % sorted(links ^ LINKS))
    for need in ('id="timerVal"', 'id="keyBody"', 'id="skillRows"', 'id="placeRows"', 'id="missRows"', 'id="skScore"', 'id="ruleBox"', 'id="scoreBody"'):
        if need not in page:
            out.append('page: missing %s' % need)
    if FOOTER not in page or 'public domain' in page:
        out.append('page: the footer should say that all passages and questions are original, and nothing about the public domain')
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
OTHER_SKILL = {RESPOND: AGREE, PARTIAL: RESPOND, AGREE: RELATE, RELATE: DIFFER, DIFFER: PARTIAL, EACH: AGREE}
OTHER_STEM = {RESPOND: RELATE_Q, PARTIAL: RELATE_Q, AGREE: RELATE_Q, DIFFER: RELATE_Q,
              RELATE: 'Based on the texts, both authors would most likely agree with which statement?'}


def planted(page, items):
    made = caught = 0
    missed = []

    def try_items(name, fn, expect=None):
        nonlocal made, caught
        it = copy.deepcopy(items)
        if fn(it) is False:
            return
        made += 1
        found = check_items(it)
        if found and (expect is None or any(expect in m for m in found)):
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

    def retag(it, qi, old, new):
        x = it['rq'][qi]
        if not set(old) & set(x['tag_ids']):
            return False
        x['tag_ids'] = [new if t in old else t for t in x['tag_ids']]

    def set_texts(it, qi, texts):
        x = it['rq'][qi]
        x['texts'] = texts
        x['text'] = ' '.join(texts)

    for qi, q in enumerate(items['rq']):
        w = q['where']
        other = (q['ans'] + 1) % 4
        sk = q['skill_id']
        stem = flat(H.unescape(re.sub(r'<[^>]+>', '', q['stem'])))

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
        try_items(w + ': a mistake id of another sheet', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'text.link-as-cause'))
        try_items(w + ': Text 1 too long', lambda it, qi=qi: set_texts(it, qi, ['And so on ' * 30 + it['rq'][qi]['texts'][0], it['rq'][qi]['texts'][1]]))
        try_items(w + ': Text 2 too short', lambda it, qi=qi: set_texts(it, qi, [it['rq'][qi]['texts'][0], ' '.join(it['rq'][qi]['texts'][1].split()[:20])]))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        try_items(w + ': difficulty removed', lambda it, qi=qi: it['rq'][qi].pop('difficulty'))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
        # the rules this sheet adds
        try_items(w + ': the question of another skill', lambda it, qi=qi, sk=sk: it['rq'][qi].__setitem__('stem', OTHER_STEM[sk]))
        try_items(w + ': only one text', lambda it, qi=qi: it['rq'][qi].__setitem__('texts', it['rq'][qi]['texts'][:1]))
        try_items(w + ': set as one text', lambda it, qi=qi: it['rq'][qi].__setitem__('textkind', 'prose'))
        try_items(w + ': stored text out of step with the two texts', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' More.'))
        try_items(w + ': source line added', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', 'The following texts are from two essays.'))
        try_items(w + ': a source named', lambda it, qi=qi: it['rq'][qi].__setitem__('src', 'essay'))
        try_items(w + ': literary label', lambda it, qi=qi: it['rq'][qi].__setitem__('kind', 'Fiction'))
        try_items(w + ': a choice without its period', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][other].rstrip('.')))

        def one_side(it, qi=qi, side=0):
            x = it['rq'][qi]
            keep = [p for p in x['proof'] if flat(p) in flat(x['texts'][side])]
            if not keep or len(keep) == len(x['proof']):
                return False
            x['proof'] = keep
        try_items(w + ': proof from Text 1 alone', lambda it, qi=qi: one_side(it, qi, 0))
        try_items(w + ': proof from Text 2 alone', lambda it, qi=qi: one_side(it, qi, 1))
        if w in UNDERLINED:
            try_items(w + ': the underline removed', lambda it, qi=qi: it['rq'][qi].__setitem__('under', []))
            try_items(w + ': the underline moved to Text 2', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [' '.join(it['rq'][qi]['texts'][1].split()[:6])]))
            try_items(w + ': the question no longer says underlined', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].replace('the underlined claim', 'the claim')))
        else:
            try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [' '.join(it['rq'][qi]['texts'][0].split()[:6])]))
        if '(Text 2)' in stem:
            def swap(it, qi=qi):
                x = it['rq'][qi]
                set_texts(it, qi, [x['texts'][1], x['texts'][0]])
            try_items(w + ': the two texts traded places', swap)
            try_items(w + ': the question names someone who is in neither text', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'stem', re.sub(r'(would|and) [^()]+ \(Text 2\)', r'\1 Okonkwo (Text 2)', flat(H.unescape(re.sub(r'<[^>]+>', '', it['rq'][qi]['stem']))), count=1)))
        if sk == AGREE:
            try_items(w + ': no choice that only one author holds', lambda it, qi=qi: retag(it, qi, {OTHER}, 'text.not-in-text'))
        if sk == PARTIAL:
            try_items(w + ': no choice that goes too far', lambda it, qi=qi: retag(it, qi, {STRONGT}, 'text.not-in-text'))
            try_items(w + ': the answer loses its "but"', lambda it, qi=qi: it['rq'][qi]['choices'].__setitem__(
                it['rq'][qi]['ans'], it['rq'][qi]['choices'][it['rq'][qi]['ans']].replace(' but ', ' and ')))

            def lone_but(it, qi=qi):
                x = it['rq'][qi]
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j].replace(' but ', ' and ')
            try_items(w + ': the answer is the only choice with "but"', lone_but)

            def two_buts(it, qi=qi):
                x = it['rq'][qi]
                with_but = [j for j in range(4) if ' but ' in x['choices'][j]]
                others = [j for j in with_but if j != x['ans']]
                if len(with_but) != 3 or not others:
                    return False
                x['choices'][others[0]] = x['choices'][others[0]].replace(' but ', ' and ')
            try_items(w + ': only two choices with "but"', two_buts, expect='at least three choices with "but"')
        if sk == RESPOND:
            try_items(w + ': no choice that gets the link backward', lambda it, qi=qi: retag(it, qi, {OPP, OTHER}, 'text.not-in-text'))
        if sk == DIFFER:
            try_items(w + ': no choice that trades the two views', lambda it, qi=qi: retag(it, qi, {OTHER}, 'text.not-in-text'))
            try_items(w + ': a choice with one half', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other].split(', and ')[0] + '.'))
        if sk == RELATE:
            try_items(w + ': no choice that gets the link backward', lambda it, qi=qi: retag(it, qi, {OPP}, 'text.not-in-text'))
            try_items(w + ': a choice that does not begin "Text 2"', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other].replace('Text 2 ', 'The second text ', 1)))
        if STRONGT in q['tag_ids']:
            def soften(it, qi=qi):
                x = it['rq'][qi]
                j = x['tag_ids'].index(STRONGT)
                x['choices'][j] = 'It changed a little over the following years, but less than it might have.'
            try_items(w + ': a too-strong choice with no strong word', soften)

        def lone_hedge(it, qi=qi):
            x = it['rq'][qi]
            x['choices'] = [HEDGE.sub('does', c) for c in x['choices']]
            x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ', or so it may be.'
        try_items(w + ': the answer is the only cautious choice', lone_hedge)
        try_items(w + ': two dollar signs in one choice', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, 'It cost $5 at first and $9 later.'))
        try_items(w + ': a dollar sign in a reason', lambda it, qi=qi, other=other: it['rq'][qi]['reasons'].__setitem__(other, it['rq'][qi]['reasons'][other] + ' It cost $5.'))

    def no_firm_answers(it):
        for x in it['rq']:
            x['choices'][x['ans']] = STRONG.sub('some', x['choices'][x['ans']])
    try_items('no answer uses a strong word', no_firm_answers, expect='strong words: only')

    def lone_mild_answers(it):
        # same length, so that only the rule about strong words can catch it
        for x in it['rq']:
            for j in range(4):
                if j != x['ans'] and not STRONG.search(x['choices'][j]):
                    x['choices'][j] = x['choices'][j].replace(' the ', ' all ', 1).replace('It is ', 'No, is ', 1).replace('Text 2 ', 'Text 2 only ', 1)
    try_items('the answer is the only choice without a strong word in most questions', lone_mild_answers, expect='the only choice without a strong word')

    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ', and that is the point the second text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the longest choice', lambda it, g=g: pad_answers(it, g))

    def cut_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j].rstrip('.') + ', and that is the point the second text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the shortest choice', lambda it, g=g: cut_answers(it, g))

    def pad_quick(it):
        for x in it['quick']:
            if x['item'] == 'choose' and x['kind'] not in FIXED:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ' and that is the point the line goes on to make.'
    try_items('quick choices: every answer made the longest choice', pad_quick)

    def trim_other(it):
        # the other way to make the pattern: cut the choices that are not the answer in most practice questions
        n = 0
        for x in it['rq']:
            if x['group'] == 'practice' and n < 10:
                n += 1
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:max(12, len(x['choices'][x['ans']]) - 6 - j)].rstrip('. ') + '.'
    try_items('practice: other choices cut shorter than the answer', trim_other)
    for qi, q in enumerate(items['quick']):
        w = q['where']
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])))
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', OTHER_SKILL[it['quick'][qi]['skill_id']]))
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''))
        try_items(w + ': a note removed', lambda it, qi=qi: it['quick'][qi]['notes'].pop(sorted(it['quick'][qi]['notes'])[0]))
        try_items(w + ': kind renamed', lambda it, qi=qi: it['quick'][qi].__setitem__('kind', 'Quick check'))
        try_items(w + ': the question line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', re.sub(
            r'(Which statement gives the view that this author holds\?|What is the view of the author of Text [12]\?|The author of Text 2 \.\.\.|Who would agree with this statement\?|How do the two texts relate\?|The two texts differ about \.\.\.)$', '', it['quick'][qi]['text']).rstrip()))
        try_items(w + ': an option dropped', lambda it, qi=qi: it['quick'][qi]['choices'].pop())
        try_items(w + ': a dollar sign in the explanation', lambda it, qi=qi: it['quick'][qi].__setitem__('why', it['quick'][qi]['why'] + ' It cost $5.'))
        if q['kind'] in FIXED:
            try_items(w + ': an option renamed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(1, 'Partly agrees'))
        if q['kind'] in ('Name the response', 'Name the relationship', 'Find the difference'):
            try_items(w + ': the Text 2 line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace(' Text 2: ', ' ')))
        if q['kind'] == 'Both or one':
            try_items(w + ': the statement line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace('Statement: ', '')))
        if q['kind'] == 'State the view':
            try_items(w + ': no option that the author only reports', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'tag_ids', ['text.not-in-text' if t == OTHER else t for t in it['quick'][qi]['tag_ids']]))
        if q['kind'] == 'Find the difference':
            try_items(w + ': no option on which the texts agree', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'tag_ids', ['text.not-in-text' if t == OPP else t for t in it['quick'][qi]['tag_ids']]))
            try_items(w + ': an option that does not finish the sentence', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(
                0, it['quick'][qi]['choices'][0].capitalize()))
        if q['kind'] == 'Name the response':
            try_items(w + ': the skill and the answer disagree', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'skill_id', RESPOND if it['quick'][qi]['skill_id'] == PARTIAL else PARTIAL))

    def all_agree(it):
        for x in it['quick']:
            if x['kind'] == 'Name the response':
                x['ans'] = 0
    try_items('quick items: one fixed option is nearly always the answer', all_agree)
    try_items('a taught skill dropped', lambda it: it['taught'].pop(EACH))
    try_items('a skill moved to another tab', lambda it: it['taught'][AGREE].__setitem__('tab', 'relate'))
    try_items('a table of sources added', lambda it: it.__setitem__('lit', {'essay': {'title': 'An Essay'}}))
    try_items('a My Answers row dropped', lambda it: it['skill_order'].pop())
    try_items('two My Answers rows traded places', lambda it: it['skill_order'].insert(0, it['skill_order'].pop()))
    try_items('an older id in the mistake table', lambda it: it['mistakes']['opp'].__setitem__('id', 'reversed'))
    try_items('the label of this sheet dropped from the table', lambda it: it['mistakes'].pop('author'))
    try_items('a mistake meaning that says wrong', lambda it: it['mistakes']['author'].__setitem__('means', 'It names the wrong author.'))
    try_items('two questions share a text', lambda it: set_texts(it, 1, [it['rq'][0]['texts'][0], it['rq'][1]['texts'][1]]))
    # the page
    for i, L in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(L)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '\0', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="cross-text"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '\0', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.not-in-text" data-lab="Not in the text">' % (n, a))
        try_page('page Q%d: an older mistake id on a choice' % n, mm.group(0) if mm else '\0', re.sub(r'data-m="text\.', 'data-m="', mm.group(0)) if mm else '')
        q = [x for x in items['rq'] if x['group'] == 'practice'][i]
        lead = ' '.join(H.unescape(q['texts'][1]).split()[:4])
        raw = re.search(re.escape('<p class="tx-lab tx-two">Text 2</p><p>') + r'[^<]{12}', page[page.index('<div class="q rq" id="q%d"' % n):])
        try_page('page Q%d: Text 2 changed' % n, raw.group(0) if raw else '\0', (raw.group(0) if raw else '') + ' not')
        if q['where'] in UNDERLINED:
            u = re.search(r'<u>', page[page.index('<div class="q rq" id="q%d"' % n):])
            at = page.index('<div class="q rq" id="q%d"' % n) + (u.start() if u else 0)
            damaged = page[:at] + page[at:].replace('<u>', '', 1).replace('</u>', '', 1)
            made += 1
            if check_page(damaged, items):
                caught += 1
            else:
                missed.append('page Q%d: the underline removed' % n)
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    anchor = 'Keep the texts apart'
    try_page('page: em dash in copy', anchor, anchor + ' \u2014 all of it')
    try_page('page: the word trap', anchor, anchor + ' and avoid the trap')
    try_page('page: the word wrong', anchor, anchor + ' and skip the wrong choices')
    try_page('page: exclamation point', anchor, anchor + '!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: footer line removed', FOOTER, '')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"The other author\'s view":', '"The other author view":')
    try_page('page: a label that says wrong', 'data-lab="The other author&#x27;s view"' if 'data-lab="The other author&#x27;s view"' in page else 'data-lab="The other author\'s view"', 'data-lab="Wrong author"', 0)
    try_page('page: a Text 2 label removed', '<p class="tx-lab tx-two">Text 2</p>', '')
    try_page('page: a Text 1 label renamed', '<p class="tx-lab">Text 1</p>', '<p class="tx-lab">Passage 1</p>')
    try_page('page: a pair of Set C removed', '<div class="sk-text"><div class="txt hl-zone pair">', '<div class="sk-text"><div class="txt hl-zone">')
    first = [q for q in items['rq'] if q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", first['texts'][0]).group(0).rstrip()
    try_page('page, %s: underline added' % first['where'], lead, '<u>' + lead[:20] + '</u>' + lead[20:])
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
