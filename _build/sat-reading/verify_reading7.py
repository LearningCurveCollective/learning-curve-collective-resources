#!/usr/bin/env python3
"""Answer and tag checker for SAT Reading 7: Inferences.

Usage:  python3 verify_reading7.py <built html> reading7_items.json [--planted]

The checker has its own answer key and its own skill tag for every question, typed here by hand and never read
from the content file. It checks the items file the build writes (every question with its choices, key, tags,
reasons, and the words in the text that each reason points to) and then the built page (what a student's browser
will actually score against). With --planted it damages copies of the items and of the page in many small ways and
confirms that each one is reported. It needs only the Python standard library.

Rules this sheet adds to the ones in the checkers of SAT Reading 3 to 5:
- a completion question asks "Which choice most logically completes the text?", its text ends with the one blank,
  it has no source line, and every choice finishes the sentence;
- a story question has an introduction, a source that check_sources.py compares with the book, no blank, and asks
  what is most likely true about someone the text names;
- the tags follow the skill: an if-then question has a choice that turns the rule around, a link question has a
  choice that reads the link as a cause, a "not too strong" question has a choice that is too strong or too broad,
  and a question that turns or rules out an explanation has a choice that keeps the side the text sets aside;
- the two labels of the If-Then Claims tab are used only where that tab's skills are asked;
- "Use the rule" items: this checker holds the kind of rule and the fact of each item and works out by itself
  whether anything follows; "Must or could" items offer the same three options every time;
- mistake ids are the ids of the library's mistake list (diagnostic-platform/mistakes.json), type "text".
"""
import copy, html as H, json, re, sys

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'DBACCADBADCBBCAD'
EXIT = 'DACB'
LESSON = {'Argue, worked example': 'C', 'Argue, Try It 1': 'A', 'Argue, Try It 2': 'D', 'Argue, Try It 3': 'B',
          'Results, worked example': 'A', 'Results, Try It 1': 'C', 'Results, Try It 2': 'D',
          'Logic, worked example': 'B', 'Logic, Try It 1': 'C', 'Logic, Try It 2': 'A'}
FOLLOW, MUST = 'completion-follow-the-logic', 'completion-must-be-true'
CHAIN, TURN, RULE = 'completion-cause-effect-chain', 'completion-after-contrast', 'completion-rule-out-alternative'
STORY = 'literary-inference-implied'
RESULTS, EXPLAIN, NOTSTRONG = 'conclusion-from-results', 'conclusion-explain-result', 'conclusion-not-too-strong'
IF, ONLY, LINK = 'logic-if-then-allowed', 'logic-only-if-requires', 'logic-link-not-cause'
# the 12 ids under "inferences" in the skills map, in the order of the My Answers rows
SKILL_LIST = [FOLLOW, MUST, CHAIN, TURN, RULE, STORY, RESULTS, EXPLAIN, NOTSTRONG, IF, ONLY, LINK]
SKILL_IDS = set(SKILL_LIST)
PRACTICE_SKILL = [FOLLOW, CHAIN, RESULTS, TURN, RULE, MUST, CHAIN, RESULTS, EXPLAIN, NOTSTRONG, STORY, IF, ONLY, RULE, LINK, TURN]
EXIT_SKILL = [CHAIN, RESULTS, IF, NOTSTRONG]
LESSON_SKILL = {'Argue, worked example': CHAIN, 'Argue, Try It 1': TURN, 'Argue, Try It 2': RULE, 'Argue, Try It 3': STORY,
                'Results, worked example': RESULTS, 'Results, Try It 1': EXPLAIN, 'Results, Try It 2': NOTSTRONG,
                'Logic, worked example': IF, 'Logic, Try It 1': ONLY, 'Logic, Try It 2': LINK}
# the tab that teaches each skill
TAUGHT_TAB = {FOLLOW: 'gameplan', MUST: 'gameplan', CHAIN: 'argue', TURN: 'argue', RULE: 'argue', STORY: 'argue',
              RESULTS: 'results', EXPLAIN: 'results', NOTSTRONG: 'results', IF: 'logic', ONLY: 'logic', LINK: 'logic'}
# quick items: id -> (index of the answer, skill)
QUICK = {'tiG1': (1, FOLLOW),
         'skA1': (0, MUST), 'skA2': (2, MUST), 'skA3': (1, MUST), 'skA4': (0, MUST), 'skA5': (2, MUST), 'skA6': (1, MUST),
         'skB1': (1, CHAIN), 'skB2': (0, CHAIN), 'skB3': (2, TURN), 'skB4': (0, TURN), 'skB5': (2, RULE), 'skB6': (0, RULE),
         'skC1': (1, IF), 'skC2': (2, IF), 'skC3': (2, IF), 'skC4': (0, ONLY), 'skC5': (2, ONLY), 'skC6': (2, ONLY),
         'skD1': (1, NOTSTRONG), 'skD2': (0, NOTSTRONG), 'skD3': (2, NOTSTRONG), 'skD4': (1, LINK), 'skD5': (2, LINK), 'skD6': (0, LINK)}
# the kinds of quick item, by the set they belong to
QUICK_KIND = {'tiG1': 'Finish the text', 'skA': 'Must or could', 'skB': 'Finish the thought', 'skC': 'Use the rule', 'skD': 'Size the conclusion'}
# quick items whose options are the same fixed list every time; the answer-length rule does not apply to them
FIXED = {'Must or could'}
SURE = ['Must be true', 'Could be true', 'Cannot be true']
NOTHING = 'Nothing follows.'
# "Use the rule" items. The kind of rule ("if" = If P, then Q; "only" = Q only if P, or Q requires P) and the fact the
# item gives, typed here from reading each item. What follows is worked out below, never read from the content file.
RULE_CASES = {'skC1': ('if', 'not Q'), 'skC2': ('if', 'Q'), 'skC3': ('if', 'not P'),
              'skC4': ('only', 'Q'), 'skC5': ('only', 'P'), 'skC6': ('only', 'not P')}
FOLLOWS = {('if', 'P'): 'Q', ('if', 'not Q'): 'not P', ('only', 'Q'): 'P', ('only', 'not P'): 'not Q'}   # any other pair: nothing follows
# the two questions this sheet asks
COMPLETE = 'Which choice most logically completes the text?'
IMPLIED = re.compile(r'^Based on the text, what is most likely true about (.+)\?$')
BLANK = '_____'
# story questions: the row of the sheet's table of sources, and the person the question asks about
STORIES = {'Argue, Try It 3': ('island', 'the captain'), 'practice Q11': ('ghost', 'Mr. Otis')}
OPP, STRONGT, BROAD = 'text.reversed', 'text.too-strong', 'text.too-broad'
IFTHEN, CAUSE = 'text.reversed-if-then', 'text.link-as-cause'
MISTAKE_IDS = {'text.too-narrow', BROAD, 'text.not-in-text', OPP, STRONGT, 'text.half-right', 'text.same-words',
               'text.not-the-answer', 'text.outside-knowledge', IFTHEN, CAUSE}
NEEDS_CITE = {'text.too-narrow', OPP, 'text.half-right', 'text.same-words', 'text.not-the-answer'}
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|nowhere|proved|proves|prove|must|entirely|completely|impossible|certain|certainly|cannot|whole|rest of|any|alone|sure)\b', re.I)
TURN_WORD = re.compile(r'\b(but|yet|however|although|though)\b', re.I)
NEED_WORD = re.compile(r'\b(only if|only when|requires?|required|unless|needs?)\b', re.I)
LITERARY = {'Fiction'}
KINDS = {'Science', 'History', 'Social science', 'Arts'} | LITERARY
DIFFICULTY = {'easy', 'medium', 'hard'}
# titles a reason may set in italics although they are not words of the text or the choices
TITLES = {'Treasure Island', 'The Canterville Ghost', 'if', 'then', 'only if', 'if A, then B'}
# subjects of earlier sheets in the library (SAT Reading 1 to 6, the grammar sheets, the diagnostic); a text here should not reuse one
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
               'Mohs', 'Sears Tower', 'lichen', 'Ayumu', 'Monte Verde']
LINKS = {'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-5-Textual-Evidence.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
FOOTER = 'The two story excerpts are from works in the public domain.'
STOP = set('the a an and or but of to in on at for with by from as is are was were be been it its this that these those he she his her they them their not no'.split())


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


# ------------------------------------------------------------------ the items file
def check_question(q, key, skill, out, lit=()):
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
    if q.get('under') or 'underlined' in q['stem']:
        bad('nothing is underlined on this sheet')
    if q['textkind'] != 'prose':
        bad('every text on this sheet is set as prose')
    if skill == STORY:
        src, who = STORIES.get(w, ('', ''))
        m = IMPLIED.match(q['stem'])
        if not m or m.group(1) != who:
            bad('a story question asks what is most likely true about %s' % (who or 'someone the text names'))
        elif who.replace('the ', '') not in text and who.replace('the ', '') not in flat(q['intro']):
            bad('the question asks about %s, and the text never names that person' % who)
        if q['src'] != src or src not in lit:
            bad('a story question names its source, %r, a row of the sheet\'s table of sources' % src)
        if not q['intro']:
            bad('a story question has a line that introduces the text')
        if q['kind'] not in LITERARY:
            bad('a story question goes with a Fiction text')
        if BLANK in text:
            bad('a story question has no blank')
        for i, c in enumerate(ch):
            if not shown(c)[:1].isupper() or not shown(c).rstrip().endswith('.'):
                bad('choice %s should be a full sentence' % 'ABCD'[i])
    else:
        if q['stem'] != COMPLETE:
            bad('a completion question asks %r' % COMPLETE)
        if q['src'] or q['intro']:
            bad('an informational text on this sheet is ours, so it has no source line')
        if q['kind'] in LITERARY:
            bad('a %s question goes with an informational text' % q['skill_id'])
        if text.count(BLANK) != 1 or not text.endswith(BLANK) or text.endswith('_' + BLANK):
            bad('the text of a completion question ends with its one blank')
        for i, c in enumerate(ch):
            if not shown(c).rstrip().endswith('.'):
                bad('choice %s should finish the sentence, with a period' % 'ABCD'[i])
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
        if tid == STRONGT and not STRONG.search(c):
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
    # the tags follow the skill
    if skill == IF and IFTHEN not in tags:
        bad('an if-then question needs a choice that turns the rule around')
    if skill == LINK and CAUSE not in tags:
        bad('a link question needs a choice that reads the link as a cause')
    if skill == NOTSTRONG and not {STRONGT, BROAD} & set(tags):
        bad('a "not too strong" question needs a choice that is too strong or too broad')
    if skill in (TURN, RULE) and OPP not in tags:
        bad('this question needs a choice that keeps the side the text sets aside')
    if skill == TURN and not TURN_WORD.search(text):
        bad('an "after a turn" text needs a word that turns it (but, yet, however, although)')
    if skill == ONLY and not NEED_WORD.search(text):
        bad('an "only if" text needs a word for what is needed (only if, requires, unless)')
    if IFTHEN in tags and skill not in (IF, ONLY):
        bad('the label "If-then reversed" belongs to an if-then or an only-if question')
    if CAUSE in tags and skill != LINK:
        bad('the label "Link read as a cause" belongs to a link question')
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


def check_quick(sid, q, out):
    ans, skill = QUICK[sid]
    kind = QUICK_KIND.get(sid, QUICK_KIND.get(sid[:3]))
    text = flat(q['text'])
    if q['ans'] != ans:
        out.append('%s: answer is option %d, this checker says %d' % (sid, q['ans'] + 1, ans + 1))
    if q['skill_id'] != skill:
        out.append('%s: skill is %s, this checker says %s' % (sid, q['skill_id'], skill))
    if q['kind'] != kind:
        out.append('%s: kind is %r, this checker says %r' % (sid, q['kind'], kind))
    if len(set(q['choices'])) != len(q['choices']) or len(q['choices']) != 3:
        out.append('%s: needs three different options' % sid)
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
    if kind == 'Must or could':
        if q['choices'] != SURE:
            out.append('%s: a "must or could" item offers Must be true, Could be true and Cannot be true' % sid)
        if not re.match(r'^.+ Statement: .+ Given these facts, the statement \.\.\.$', text):
            out.append('%s: a "must or could" item gives the facts, a statement and the lead-in' % sid)
    elif kind in ('Finish the thought', 'Finish the text'):
        m = re.match(r'^.+ _+ Which ending (do the facts lead to|fits the word (however|although))\?$', text)
        if not m or len(re.findall(r'_{3,}', text)) != 1:
            out.append('%s: a "finish" item ends with one blank and the question' % sid)
        elif (skill == TURN) != bool(m.group(2)):
            out.append('%s: an "after a turn" item asks which ending fits the turning word, and the other items ask what the facts lead to' % sid)
        elif m.group(2) and not re.search(r'\b%s\b' % m.group(2), text.split(' Which ending')[0], flags=re.I):
            out.append('%s: the question names a word that is not in the item' % sid)
        if skill == TURN and not TURN_WORD.search(text):
            out.append('%s: an "after a turn" item needs a word that turns it (but, yet, however, although)' % sid)
        if skill in (TURN, RULE) and OPP not in tags:
            out.append('%s: this item needs an option that keeps the side the facts set aside' % sid)
    elif kind == 'Use the rule':
        m = re.match(r'^Rule: (.+) Fact: (.+) What follows\?$', text)
        case = RULE_CASES.get(sid)
        if not m or not case:
            out.append('%s: a "use the rule" item gives a rule, a fact and the question' % sid)
        else:
            rule = m.group(1)
            is_if = rule.startswith('If ')
            is_only = bool(re.search(r'\bonly if\b|\brequires\b', rule))
            if (case[0] == 'if') != is_if or (case[0] == 'only') != is_only:
                out.append('%s: the rule is not of the kind this checker expects (%s)' % (sid, case[0]))
            if (skill == IF) != (case[0] == 'if'):
                out.append('%s: the skill and the kind of rule differ' % sid)
            if q['choices'].count(NOTHING) != 1:
                out.append('%s: a "use the rule" item offers %r once' % (sid, NOTHING))
            else:
                answer = q['choices'][q['ans']]
                follows = FOLLOWS.get(case)
                if (answer == NOTHING) != (follows is None):
                    out.append('%s: by the rule and the fact, %s' % (sid, 'nothing follows' if follows is None else 'something follows: ' + follows))
                elif follows and follows.startswith('not') != bool(re.search(r'\b(not|no)\b', answer, flags=re.I)):
                    out.append('%s: what follows is %r, and the answer says the reverse' % (sid, follows))
                if follows is None and IFTHEN not in tags:
                    out.append('%s: when nothing follows, one option turns the rule around' % sid)
    elif kind == 'Size the conclusion':
        if not re.match(r'^Finding: .+ Which conclusion does the finding support\?$', text):
            out.append('%s: a "size the conclusion" item gives a finding and the question' % sid)
        if skill == LINK and CAUSE not in tags:
            out.append('%s: a link item needs an option that reads the link as a cause' % sid)
        if skill == NOTSTRONG and not {STRONGT, BROAD} & tags:
            out.append('%s: a "not too strong" item needs an option that is too strong or too broad' % sid)
    if CAUSE in tags and skill != LINK:
        out.append('%s: the label "Link read as a cause" belongs to a link item' % sid)


def check_items(items):
    out = []
    rq = items['rq']
    lit = items.get('lit', {})
    groups = {g: [q for q in rq if q['group'] == g] for g in ('practice', 'exit', 'lesson')}
    if len(groups['practice']) != len(PRACTICE) or len(groups['exit']) != len(EXIT) or len(groups['lesson']) != len(LESSON):
        out.append('expected %d practice, %d exit and %d lesson questions; found %d, %d and %d'
                   % (len(PRACTICE), len(EXIT), len(LESSON), len(groups['practice']), len(groups['exit']), len(groups['lesson'])))
        return out
    for i, q in enumerate(groups['practice']):
        if q['where'] != 'practice Q%d' % (i + 1):
            out.append('%s: practice questions out of order' % q['where'])
        check_question(q, PRACTICE[i], PRACTICE_SKILL[i], out, lit)
    for i, q in enumerate(groups['exit']):
        check_question(q, EXIT[i], EXIT_SKILL[i], out, lit)
    for q in groups['lesson']:
        if q['where'] not in LESSON:
            out.append('%s: a lesson question this checker has no key for' % q['where'])
        else:
            check_question(q, LESSON[q['where']], LESSON_SKILL[q['where']], out, lit)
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
    order = [items['skills'].get(s) for s in items.get('skill_order', [])]
    if order != SKILL_LIST:
        out.append('the My Answers rows should be the 12 skills in the order of this checker')
    if set(order) != {q['skill_id'] for q in P}:
        out.append('the My Answers rows and the skills used in the practice section differ')
    # every story text names a row of the sheet's table of sources, and every row is used
    if {q['src'] for q in rq if q['src']} != set(lit) or set(lit) != {s for s, _ in STORIES.values()}:
        out.append('the table of sources and the story questions differ')
    # quick items
    quick = {q['where'].split()[-1]: q for q in items['quick']}
    if set(quick) != set(QUICK):
        out.append('quick items differ from this checker: %s' % sorted(set(quick) ^ set(QUICK)))
    for sid, q in quick.items():
        if sid in QUICK:
            check_quick(sid, q, out)
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != SKILL_IDS:
        out.append('each of the 12 skills needs the tab that teaches it: %s' % sorted(set(taught) ^ SKILL_IDS))
    elif any(taught[s].get('tab') != TAUGHT_TAB[s] for s in SKILL_IDS):
        out.append('a skill is listed under a tab that does not teach it: %s' % sorted(s for s in SKILL_IDS if taught[s].get('tab') != TAUGHT_TAB[s]))
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    table = {m['id'] for m in items.get('mistakes', {}).values()}
    if not table or not table <= MISTAKE_IDS or not {IFTHEN, CAUSE} <= table:
        out.append('the mistake table holds an id that is not in the list, or lacks the two labels of the If-Then Claims tab: %s' % sorted(table ^ MISTAKE_IDS))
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
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem'] + ' ' + P[i]['intro']
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
            vis = flat(H.unescape(re.sub(r'<[^>]+>', '', b)))
            for c in P[i]['choices']:
                if flat(shown(c)) not in vis:
                    out.append('page Q%d: a choice of the items file is not on the page: %r' % (n, shown(c)[:40]))
            if (PRACTICE_SKILL[i] != STORY) != ('class="blank"' in b or '____' in vis):
                out.append('page Q%d: a completion question shows its blank, and a story question has none' % n)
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
    if '\u2014' in text:
        at = text.index('\u2014')
        out.append('page: an em dash in the copy: ...%s...' % ' '.join(text[max(0, at - 40):at + 30].split()))
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + list(miss) + list(miss.values())
    later = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    if '\u2014' in later:
        out.append('page: an em dash in a label, a note or an explanation')
    text += ' ' + later
    quoted = ' '.join(q['text'] for q in items['rq'] if q['src'])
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
        out.append('page: the footer should say that the two story excerpts are from works in the public domain')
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
OTHER_SKILL = {s: SKILL_LIST[(i + 1) % len(SKILL_LIST)] for i, s in enumerate(SKILL_LIST)}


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

    def retag(it, qi, old, new):
        x = it['rq'][qi]
        if not set(old) & set(x['tag_ids']):
            return False
        x['tag_ids'] = [new if t in old else t for t in x['tag_ids']]

    for qi, q in enumerate(items['rq']):
        w = q['where']
        other = (q['ans'] + 1) % 4
        story = q['skill_id'] == STORY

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
        try_items(w + ': a mistake id of another sheet', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'text.off-claim'))
        try_items(w + ': text too long', lambda it, qi=qi: it['rq'][qi].__setitem__('text', 'And so on ' * 60 + it['rq'][qi]['text']))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        try_items(w + ': difficulty removed', lambda it, qi=qi: it['rq'][qi].pop('difficulty'))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
        # the rules this sheet adds
        try_items(w + ': the other question asked', lambda it, qi=qi, story=story: it['rq'][qi].__setitem__(
            'stem', COMPLETE if story else 'Based on the text, what is most likely true about the study?'))
        try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [it['rq'][qi]['text'].split('. ')[0] + '.']))
        try_items(w + ': a choice without its period', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][other].rstrip('.')))
        if story:
            try_items(w + ': the introduction removed', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', ''))
            try_items(w + ': the source removed', lambda it, qi=qi: it['rq'][qi].__setitem__('src', ''))
            try_items(w + ': another source named', lambda it, qi=qi: it['rq'][qi].__setitem__('src', 'ghost' if it['rq'][qi]['src'] != 'ghost' else 'island'))
            try_items(w + ': informational label on a story', lambda it, qi=qi: it['rq'][qi].__setitem__('kind', 'Science'))
            try_items(w + ': a blank added to a story', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' ' + BLANK))
            try_items(w + ': the question asks about someone else', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', 'Based on the text, what is most likely true about the cook?'))
            try_items(w + ': a choice that is not a sentence', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other][:1].lower() + it['rq'][qi]['choices'][other][1:]))
        else:
            try_items(w + ': source line added', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', 'The following text is from a novel.'))
            try_items(w + ': a source named', lambda it, qi=qi: it['rq'][qi].__setitem__('src', 'island'))
            try_items(w + ': literary label on an informational text', lambda it, qi=qi: it['rq'][qi].__setitem__('kind', 'Fiction'))
            try_items(w + ': the blank removed', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'].replace(BLANK, 'something')))
            try_items(w + ': the blank moved off the end', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' again.'))
            try_items(w + ': a second blank', lambda it, qi=qi: it['rq'][qi].__setitem__('text', BLANK + ' ' + it['rq'][qi]['text']))
        if q['skill_id'] == IF:
            try_items(w + ': no choice that turns the rule around', lambda it, qi=qi: retag(it, qi, {IFTHEN}, 'text.not-in-text'))
        if q['skill_id'] == LINK:
            try_items(w + ': no choice that reads the link as a cause', lambda it, qi=qi: retag(it, qi, {CAUSE}, 'text.not-in-text'))
        if q['skill_id'] == NOTSTRONG:
            try_items(w + ': no choice that is too strong or too broad', lambda it, qi=qi: retag(it, qi, {STRONGT, BROAD}, 'text.not-in-text'))
        if q['skill_id'] in (TURN, RULE):
            try_items(w + ': no choice that keeps the side set aside', lambda it, qi=qi: retag(it, qi, {OPP}, 'text.not-in-text'))
        if q['skill_id'] == TURN:
            try_items(w + ': the turn word taken out', lambda it, qi=qi: it['rq'][qi].__setitem__('text', TURN_WORD.sub('and', it['rq'][qi]['text'])))
        if q['skill_id'] == ONLY:
            try_items(w + ': the word for what is needed taken out', lambda it, qi=qi: it['rq'][qi].__setitem__('text', NEED_WORD.sub('when', it['rq'][qi]['text'])))
        if q['skill_id'] not in (IF, ONLY):
            try_items(w + ': an if-then label where no rule is asked', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, IFTHEN))
        if q['skill_id'] != LINK:
            try_items(w + ': a cause label where no link is asked', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, CAUSE))
        if STRONGT in q['tag_ids']:
            def soften(it, qi=qi):
                x = it['rq'][qi]
                j = x['tag_ids'].index(STRONGT)
                x['choices'][j] = 'changed a little over the following years.'
            try_items(w + ': a too-strong choice with no strong word', soften)

    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ', and that is the point the text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the longest choice', lambda it, g=g: pad_answers(it, g))

    def pad_quick(it):
        for x in it['quick']:
            if x['item'] == 'choose' and x['kind'] not in FIXED and x['choices'][x['ans']] != NOTHING:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ' and that is the point the line goes on to make.'
            elif x['item'] == 'choose' and x['kind'] not in FIXED:
                for j in range(3):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:8] + '.'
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
        sid = w.split()[-1]
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])))
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', OTHER_SKILL[it['quick'][qi]['skill_id']]))
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''))
        try_items(w + ': a note removed', lambda it, qi=qi: it['quick'][qi]['notes'].pop(sorted(it['quick'][qi]['notes'])[0]))
        try_items(w + ': kind renamed', lambda it, qi=qi: it['quick'][qi].__setitem__('kind', 'Quick check'))
        try_items(w + ': the question line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', re.sub(r'(Which ending do the facts lead to\?|Which ending fits the word \w+\?|Given these facts, the statement \.\.\.|What follows\?|Which conclusion does the finding support\?)$', '', it['quick'][qi]['text']).rstrip()))
        if q['kind'] in FIXED:
            try_items(w + ': an option renamed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(1, 'May be true'))
            try_items(w + ': the statement line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace('Statement: ', '')))
        if q['kind'] == 'Use the rule':
            try_items(w + ': the fact line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace('Fact: ', '')))
            try_items(w + ': the "nothing follows" option renamed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(it['quick'][qi]['choices'].index(NOTHING), 'No conclusion.'))

            def other_rule(it, qi=qi):
                # an if rule turned into an only-if rule and the reverse: what follows changes, so the key no longer holds
                x = it['quick'][qi]
                if x['text'].startswith('Rule: If '):
                    x['text'] = x['text'].replace('Rule: If ', 'Rule: Only if ', 1)
                else:
                    x['text'] = re.sub(r'\bonly if\b|\brequires\b', 'happens if', x['text'], count=1)
            try_items(w + ': the rule changed to the other kind', other_rule)

            def swap_two(it, qi=qi):
                # the answer and its reverse trade places while the stored answer stays: the answer now says the reverse
                x = it['quick'][qi]
                a = x['ans']
                if x['choices'][a] == NOTHING:
                    return False
                b = next(j for j in range(3) if j != a and x['choices'][j] != NOTHING)
                x['choices'][a], x['choices'][b] = x['choices'][b], x['choices'][a]
            try_items(w + ': the answer says the reverse of what follows', swap_two)
            if FOLLOWS.get(RULE_CASES[sid]) is None:
                try_items(w + ': no option that turns the rule around', lambda it, qi=qi: it['quick'][qi].__setitem__(
                    'tag_ids', ['text.not-in-text' if t == IFTHEN else t for t in it['quick'][qi]['tag_ids']]))
        if q['kind'] == 'Size the conclusion':
            try_items(w + ': the finding line removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace('Finding: ', '')))
            try_items(w + ': no option of the kind the skill teaches', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'tag_ids', ['text.not-in-text' if t in (CAUSE, STRONGT, BROAD) else t for t in it['quick'][qi]['tag_ids']]))
        if q['kind'] in ('Finish the thought', 'Finish the text'):
            try_items(w + ': the blank removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', re.sub(r'_{3,}', 'do something.', it['quick'][qi]['text'])))
            if q['skill_id'] in (TURN, RULE):
                try_items(w + ': no option that keeps the side set aside', lambda it, qi=qi: it['quick'][qi].__setitem__(
                    'tag_ids', ['text.not-in-text' if t == OPP else t for t in it['quick'][qi]['tag_ids']]))
            if q['skill_id'] == TURN:
                try_items(w + ': the turn word taken out', lambda it, qi=qi: it['quick'][qi].__setitem__('text', TURN_WORD.sub('and', it['quick'][qi]['text'])))
                try_items(w + ': a turn item asks what the facts lead to', lambda it, qi=qi: it['quick'][qi].__setitem__(
                    'text', re.sub(r'Which ending fits the word \w+\?$', 'Which ending do the facts lead to?', it['quick'][qi]['text'])))
                try_items(w + ': the question names another turning word', lambda it, qi=qi: it['quick'][qi].__setitem__(
                    'text', re.sub(r'fits the word (\w+)\?$', lambda m: 'fits the word %s?' % ('although' if m.group(1) == 'however' else 'however'), it['quick'][qi]['text'])))
            else:
                try_items(w + ': an item with no turn asks about a turning word', lambda it, qi=qi: it['quick'][qi].__setitem__(
                    'text', it['quick'][qi]['text'].replace('Which ending do the facts lead to?', 'Which ending fits the word however?')))
        if q['skill_id'] != LINK:
            try_items(w + ': a cause label where no link is asked', lambda it, qi=qi: it['quick'][qi]['tag_ids'].__setitem__(
                (it['quick'][qi]['ans'] + 1) % 3, CAUSE))
    try_items('a taught skill dropped', lambda it: it['taught'].pop(STORY))
    try_items('a skill moved to another tab', lambda it: it['taught'][IF].__setitem__('tab', 'results'))
    try_items('a source with no story question', lambda it: it['lit'].__setitem__('nobody', dict(it['lit']['island'])))
    try_items('a My Answers row dropped', lambda it: it['skill_order'].pop())
    try_items('two My Answers rows traded places', lambda it: it['skill_order'].insert(0, it['skill_order'].pop()))
    try_items('an older id in the mistake table', lambda it: it['mistakes']['opp'].__setitem__('id', 'reversed'))
    try_items('a label of the If-Then Claims tab dropped from the table', lambda it: it['mistakes'].pop('cause'))
    try_items('a mistake meaning that says wrong', lambda it: it['mistakes']['ifthen'].__setitem__('means', 'It gets the rule wrong.'))
    # the page
    for i, L in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(L)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '\0', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="inferences"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '\0', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.not-in-text" data-lab="Not in the text">' % (n, a))
        try_page('page Q%d: an older mistake id on a choice' % n, mm.group(0) if mm else '\0', re.sub(r'data-m="text\.', 'data-m="', mm.group(0)) if mm else '')
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    anchor = 'Finish it yourself'
    try_page('page: em dash in copy', anchor, anchor + ' \u2014 all of it')
    try_page('page: the word trap', anchor, anchor + ' and avoid the trap')
    try_page('page: the word wrong', anchor, anchor + ' and skip the wrong choices')
    try_page('page: exclamation point', anchor, anchor + '!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: footer line removed', FOOTER, '')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"If-then reversed":', '"If-then reverse":')
    try_page('page: a label that says wrong', '"Link read as a cause"', '"Wrong cause"', 0)
    first = [q for q in items['rq'] if q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", first['text']).group(0).rstrip()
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
