#!/usr/bin/env python3
"""Answer checker for SAT Reading 2: Three Strategies, Mixed Review.

    python3 verify_sat_reading2.py [--html built.html] [--library path/to/test-prep/sat]

It checks content.py against things restated here by hand, so that an edit to the
content that changes an answer, a proof, a number or a rule is caught:

  * a second answer key (the words of each correct choice) and a pinned letter key
  * a second proof key (a phrase from each part of the model highlight)
  * rule engines for the grammar questions (fence, lift-out, which-one, comma jobs),
    the transition families, and the SCORE grid for the Student Notes question
  * the number facts in each text, with the source each was checked against
  * structure, SAT format (25 to 150 words, one question per text), and wording rules

With --html it also checks the built file. With --library it checks that every
sheet this one links to exists in that folder.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LET = 'ABCD'
BLANK = '@BLANK'

# ---------------------------------------------------------------- second keys
# The correct choice, restated by hand. Short choices must match exactly;
# long ones must start with the words given.
KEY2 = {
    1: 'negligible',
    2: 'Simple',
    3: 'It signals that the simple account in the first sentence will be complicated',
    4: 'By tracking where cholera deaths occurred, Snow traced an outbreak to a water pump',
    5: 'Bees from colonies deprived of pollen damaged leaves far more often',
    6: 'people who had brought metal tools from elsewhere were active at the site in 1021.',
    7: 'underwater. In',
    8: 'cords,',
    9: 'book, <em>Under the Sea-Wind</em>,',
    10: '1933 depict',
    11: 'However,',
    12: 'Voyager 1 and Voyager 2, NASA space probes launched in 1977, both flew past Jupiter and Saturn, but only Voyager 2',
}
# Pinned letters. The independent solve of 2026-12-20 (no key given) returned the same string.
LETTER_KEY = '1B 2C 3A 4D 5A 6C 7C 8B 9D 10A 11D 12B'

# A phrase from each part of the model highlight. The chunks that hold these
# phrases must be exactly the chunks listed in `proof`.
PROOF2 = {
    1: ['breaks down only one kind of plastic'],
    2: ['bare walls and a single window'],
    3: ['guardians of kelp forests', 'ignored the starving urchins'],
    4: ['did more than explain one outbreak'],
    5: ['hypothesized that the bees damage leaves'],
    6: ['cut with metal blades', 'Metal was not produced', 'were cut in 1021'],
    7: ['has spent more than 7,000 hours', 'she led an all-female team'],
    8: ['a set of knotted'],
    9: ["Carson's first"],
    10: ['The murals that Diego Rivera painted'],
    11: ['supposed to be taken down', 'the tower still stands'],
    12: ['emphasize a difference between the two probes', 'audience unfamiliar with the Voyager mission'],
}

# kind -> (question type named on the Question First tab, SAT stem, blanks, underlines, tap zone)
STEM_WORD = 'Which choice completes the text with the most logical and precise word or phrase?'
STEM_SEC = 'Which choice completes the text so that it conforms to the conventions of Standard English?'
SHAPE = {
    1: dict(kind='wic', qtype='word', stem=STEM_WORD, blanks=1, under=0, tap='text', sheet='wic'),
    2: dict(kind='wic', qtype='word', stem='As used in the text, what does the word "modest" most nearly mean?', blanks=0, under=1, tap='text', sheet='wic'),
    3: dict(kind='purpose', qtype='mainpurpose', stem='Which choice best describes the function of the underlined sentence in the text as a whole?', blanks=0, under=1, tap='text', sheet=None),
    4: dict(kind='main', qtype='mainpurpose', stem='Which choice best states the main idea of the text?', blanks=0, under=0, tap='text', sheet=None),
    5: dict(kind='evidence', qtype='evidinf', stem="Which finding, if true, would most directly support the team's hypothesis?", blanks=0, under=0, tap='text', sheet=None),
    6: dict(kind='inference', qtype='evidinf', stem='Which choice most logically completes the text?', blanks=1, under=0, tap='text', sheet=None),
    7: dict(kind='punct', qtype='punct', stem=STEM_SEC, blanks=1, under=0, tap='text', sheet='g2'),
    8: dict(kind='punct', qtype='punct', stem=STEM_SEC, blanks=1, under=0, tap='text', sheet='g3'),
    9: dict(kind='punct', qtype='punct', stem=STEM_SEC, blanks=1, under=0, tap='text', sheet='g4'),
    10: dict(kind='punct', qtype='punct', stem=STEM_SEC, blanks=1, under=0, tap='text', sheet='g5'),
    11: dict(kind='trans', qtype='trans', stem='Which choice completes the text with the most logical transition?', blanks=1, under=0, tap='text', sheet='g1'),
    12: dict(kind='notes', qtype='notes', stem='Which choice most effectively uses relevant information from the notes to accomplish this goal?', blanks=0, under=0, tap='prompt', sheet='r1'),
}
SHEET_FILES = {
    'wic': 'SAT-Words-in-Context-Strategy.html',
    'g1': 'SAT-Grammar-1-Transitions.html',
    'g2': 'SAT-Grammar-2-Sentence-Boundaries.html',
    'g3': 'SAT-Grammar-3-Commas-1-Extra-Information.html',
    'g4': 'SAT-Grammar-4-Commas-2-Essential-or-Extra.html',
    'g5': 'SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html',
    'r1': 'SAT-Reading-1-Student-Notes.html',
}

# Number facts in each text and what they were checked against on 2026-12-19.
# `nums` is every number token the text may contain; `phrases` must appear in the text.
FACTS = {
    1: dict(nums=['2016'], phrases=['only one kind of plastic', 'about six weeks', 'thin film'],
            source='Yoshida et al., Science, 2016 (Ideonella sakaiensis; PET film, about six weeks at 30 C)'),
    2: dict(nums=[], phrases=[], source='Original fiction written for this sheet; no facts to check'),
    3: dict(nums=[], phrases=['Monterey Bay', 'Joshua Smith', 'ignored the starving urchins'],
            source='Smith et al., PNAS, 2021 (sea otters and urchins, Monterey Bay)'),
    4: dict(nums=['1854'], phrases=['Soho', 'Broad Street', 'John Snow', 'foul air', "removed the pump's handle", 'epidemiology'],
            source='1854 Broad Street cholera outbreak (encyclopedia entry; Snow, On the Mode of Communication of Cholera, 1855)'),
    5: dict(nums=[], phrases=['ETH Zurich', 'flowered weeks earlier', 'shortage of pollen'],
            source='Pashalidou et al., Science, 2020 (bumblebees damage leaves when pollen is scarce)'),
    6: dict(nums=['993', '1021'], phrases=["L'Anse aux Meadows", 'Newfoundland', 'three pieces of wood', 'metal blades'],
            source='Kuitems et al., Nature, 2021 (Norse presence in the Americas in 1021; 993 solar storm signal)'),
    7: dict(nums=['7,000', '1970'], phrases=['all-female team', 'two weeks', 'U.S. Virgin Islands', 'Twenty years later',
                                             'chief scientist of the National Oceanic and Atmospheric Administration'],
            source='Sylvia Earle biography (Tektite II, 1970; NOAA chief scientist, 1990 = 1970 + 20)'),
    8: dict(nums=[], phrases=['quipu', 'Inca Empire', 'knots', 'stood for numbers', 'population of a province'],
            source='Quipu (encyclopedia entry; knot type and position record decimal numbers; census records)'),
    9: dict(nums=['1962', '1941'], phrases=['Silent Spring', 'pesticides', 'Atlantic coast'],
            source='Rachel Carson bibliography (Under the Sea-Wind, 1941, her first book; Silent Spring, 1962)'),
    10: dict(nums=['1932', '1933'], phrases=['Detroit Institute of Arts', "Ford's River Rouge plant"],
             source='Detroit Industry Murals (painted 1932 to 1933; based on the Ford River Rouge plant)'),
    11: dict(nums=['1889'], phrases=["World's Fair", 'twenty years', 'radio antenna'],
             source='Eiffel Tower history (1889 Exposition; 20-year permit; kept for its value as an antenna)'),
    12: dict(nums=['1', '2', '1977', '1986', '1989', '2012', '2018'],
             phrases=['Jupiter and Saturn', 'only spacecraft to have visited Uranus and Neptune', 'interstellar space'],
             source='NASA Voyager mission pages (launch 1977; Uranus 1986; Neptune 1989; interstellar 2012 and 2018)'),
}
SAT_FORMAT_SOURCE = ('College Board, "What\'s on the SAT: Reading and Writing" '
                     '(satsuite.collegeboard.org/sat/whats-on-the-test/reading-writing), checked 2026-12-19: '
                     'passages of 25 to 150 words, one question each, similar skills grouped together.')

# Word senses for the two Words in Context questions.
SENSE = {
    1: dict(clue='small', senses={'conspicuous': 'noticeable', 'negligible': 'small', 'lucrative': 'money', 'inevitable': 'certain'},
            says={'conspicuous': 'easy to notice', 'negligible': 'too small to matter', 'lucrative': 'profitable', 'inevitable': 'certain to happen'}),
    2: dict(clue='plain', senses={'Bashful': 'shy', 'Moderate': 'middling', 'Simple': 'plain', 'Proper': 'respectable'},
            says={'Bashful': 'shy person', 'Moderate': 'not extreme', 'Simple': 'means simple', 'Proper': 'suitable or respectable'}),
}
# Transition families, as taught in SAT Grammar 1 (LINK).
FAMILY = {
    'For example,': 'Same', 'Similarly,': 'Same', 'In addition,': 'Same', 'Likewise,': 'Same', 'In fact,': 'Same',
    'Furthermore,': 'Same', 'Moreover,': 'Same', 'Specifically,': 'Same', 'Indeed,': 'Same',
    'Therefore,': 'So', 'As a result,': 'So', 'Thus,': 'So', 'Consequently,': 'So', 'For this reason,': 'So',
    'However,': 'Switch', 'Nevertheless,': 'Switch', 'Still,': 'Switch', 'In contrast,': 'Switch',
    'On the other hand,': 'Switch', 'Instead,': 'Switch', 'Yet': 'Switch', 'By contrast,': 'Switch',
}
BANNED = [r'\btraps?\b', r'\btricks?\b', r'\bhacks?\b', r'\bgauntlet\b', r'\bsprint\b', r'\bamazing\b', r'\bawesome\b',
          r'\boutstanding\b', r'\bnailed\b', r'\bcrush\w*\b', r'\bwrong\b', r'\bguarantee\w*\b', r'\bfastest\b',
          r'\binstantly\b', r'\breal SAT\b', r'\btest speed\b', r'\balways\b', r'\bnever\b']
EM_DASH, EN_DASH = chr(8212), chr(8211)


class Report:
    def __init__(self):
        self.passed = 0
        self.fails = []

    def ok(self, cond, cid, msg):
        if cond:
            self.passed += 1
        else:
            self.fails.append((cid, msg))
        return bool(cond)


def plain(s):
    return re.sub(r'<[^>]+>', '', s)


def words(s):
    return [w for w in plain(s).replace(BLANK, '______').split() if w]


def qmap(C):
    return {q.get('n'): q for q in C.QUESTIONS}


def text_join(q):
    return ' '.join(q['text'])


def filled_text(q):
    """The text as it reads with the keyed choice in the blank."""
    ans = q['options'][q['answer']] if 0 <= q['answer'] < len(q['options']) else '______'
    return ' '.join(ans if t == BLANK else t.replace('______', ans) for t in q['text'])


def nums_in(s):
    """Number tokens in a string: 7,000 stays one token; a trailing period or comma is dropped."""
    return re.findall(r'\d[\d,]*\d|\d', plain(s))


def all_strings(C):
    out = [('TITLE', C.TITLE)]
    for q in C.QUESTIONS:
        n = q.get('n')
        for k, v in q.items():
            if isinstance(v, str):
                out.append(('Q%s.%s' % (n, k), v))
            elif isinstance(v, list):
                for i, x in enumerate(v):
                    if isinstance(x, str):
                        out.append(('Q%s.%s[%d]' % (n, k, i), x))
    for s in C.STRATEGIES:
        for k in ('name', 'short', 'line'):
            out.append(('STRATEGIES.%s.%s' % (s['key'], k), s[k]))
        for i, x in enumerate(s['steps']):
            out.append(('STRATEGIES.%s.steps[%d]' % (s['key'], i), x))
    for kind, d in C.ROUTE_NOTES.items():
        for r, v in d.items():
            out.append(('ROUTE_NOTES.%s.%s' % (kind, r), v))
    for kind, pair in C.CROSS.items():
        for i, v in enumerate(pair):
            out.append(('CROSS.%s[%d]' % (kind, i), v))
    for k, v in C.QTYPES:
        out.append(('QTYPES.%s' % k, v))
    for k, (name, _) in C.SHEETS.items():
        out.append(('SHEETS.%s' % k, name))
    for i, x in enumerate(C.DEMO['text']):
        out.append(('DEMO.text[%d]' % i, x))
    out.append(('DEMO.prompt', C.DEMO['prompt']))
    out.append(('DEMO.note', C.DEMO['note']))
    return out


# ---------------------------------------------------------------- structure
def check_structure(C, R):
    Q = C.QUESTIONS
    R.ok(len(Q) == 12, 'S1', 'there must be 12 questions, found %d' % len(Q))
    R.ok([q.get('n') for q in Q] == list(range(1, len(Q) + 1)), 'S2', 'questions must be numbered 1 to 12 in order')
    kinds = set(C.ROUTE_NOTES)
    qtypes = [k for k, _ in C.QTYPES]
    for q in Q:
        n = q['n']
        tag = 'Q%d' % n
        shape = SHAPE.get(n, {})
        R.ok(q['kind'] in kinds, tag + '.kind', 'kind %r has no route notes' % q['kind'])
        R.ok(q['kind'] == shape.get('kind'), tag + '.kind2', 'kind is %r, expected %r' % (q['kind'], shape.get('kind')))
        R.ok(q['qtype'] in qtypes and q['qtype'] == shape.get('qtype'), tag + '.qtype',
             'question type is %r, expected %r' % (q['qtype'], shape.get('qtype')))
        R.ok(q['sheet'] == shape.get('sheet'), tag + '.sheet', 'teaching sheet is %r, expected %r' % (q['sheet'], shape.get('sheet')))
        R.ok(q['sheet'] is None or q['sheet'] in C.SHEETS, tag + '.sheet2', 'sheet key %r is not in SHEETS' % q['sheet'])
        opts = q['options']
        R.ok(len(opts) == 4, tag + '.opts', 'needs 4 choices, has %d' % len(opts))
        R.ok(len(set(opts)) == len(opts), tag + '.optsuniq', 'two choices are the same')
        R.ok(isinstance(q['answer'], int) and 0 <= q['answer'] < len(opts), tag + '.ans', 'answer index out of range')
        R.ok(len(q['why']) == 4 and all(isinstance(w, str) and len(w) > 20 for w in q['why']), tag + '.why',
             'needs a reason for each of the 4 choices')
        R.ok(len(q['knock']) == 4, tag + '.knock', 'knock needs 4 entries')
        for i, k in enumerate(q['knock'][:len(opts)]):
            if k:
                R.ok(k in opts[i], tag + '.knock%d' % i, 'marked words %r are not in choice %s' % (k, LET[i]))
                R.ok(i != q['answer'], tag + '.knockans%d' % i, 'the correct choice has words marked as the flaw')
        # SAT format: 25 to 150 words, one question
        wc = len(words(text_join(q)))
        R.ok(25 <= wc <= 150, tag + '.words', 'text has %d words; SAT texts have 25 to 150' % wc)
        blanks = q['text'].count(BLANK) + sum(t.count('______') for t in q['text'] if t != BLANK)
        R.ok(blanks == shape.get('blanks'), tag + '.blanks', 'text has %d blank(s), expected %s' % (blanks, shape.get('blanks')))
        under = sum(t.count('<u>') for t in q['text'])
        R.ok(under == shape.get('under') and under == sum(t.count('</u>') for t in q['text']), tag + '.under',
             'text has %d underlined part(s), expected %s' % (under, shape.get('under')))
        R.ok(q['prompt'][-1] == shape.get('stem'), tag + '.stem', 'question wording differs from the SAT stem for this type')
        R.ok(q['stem_key'] and q['stem_key'] in ' '.join(q['prompt']), tag + '.stemkey', 'stem_key is not in the question')
        # tags allowed in what the student taps and chooses
        for field in ('text', 'prompt', 'options'):
            for t in q[field]:
                bad = [m for m in re.findall(r'</?([a-zA-Z0-9]+)[^>]*>', t) if m not in ('u', 'em')]
                R.ok(not bad, tag + '.tags', 'tag <%s> is not allowed in %s' % (bad[0] if bad else '', field))
        for field in ('why', 'proof_note', 'job', 'gist', 'method', 'tap_prompt'):
            vals = q[field] if isinstance(q[field], list) else [q[field]]
            for t in vals:
                R.ok(t.count('<em>') == t.count('</em>') and not re.findall(r'<(?!/?em>)', t), tag + '.tags2',
                     'unbalanced or unexpected tag in %s' % field)
        # proof marking
        zone = q['text'] if q['tap'] == 'text' else q['prompt']
        R.ok(q['tap'] == shape.get('tap'), tag + '.tap', 'tap zone is %r, expected %r' % (q['tap'], shape.get('tap')))
        idx_ok = all(isinstance(i, int) and 0 <= i < len(zone) and zone[i] != BLANK for i in q['proof'] + q['need'] + q['ok'])
        R.ok(idx_ok, tag + '.proofidx', 'a proof index is out of range or points at the blank')
        R.ok(len(q['proof']) >= 1 and set(q['need']) <= set(q['proof']) and len(q['need']) >= 1, tag + '.need',
             '`need` must be a non-empty part of `proof`')
        R.ok(not (set(q['ok']) & set(q['proof'])), tag + '.okset', '`ok` overlaps `proof`')
        if idx_ok:
            tappable = [i for i, t in enumerate(zone) if t != BLANK]
            R.ok(len(set(q['proof']) | set(q['ok'])) < len(tappable), tag + '.notall',
                 'marking every part would count as finding the proof')
            R.ok(judge(q, q['proof']) == 'match' and judge(q, q['need']) == 'match', tag + '.judge', 'the model highlight is not judged a match')
            R.ok(judge(q, tappable) == 'wide', tag + '.judgewide', 'marking everything should be judged as too wide')
            others = [i for i in tappable if i not in q['proof'] and i not in q['ok']]
            R.ok(others and judge(q, others[:1]) == 'miss', tag + '.judgemiss', 'a part outside the proof should be judged a miss')
        # the same wording on every punctuation question
        if q['kind'] == 'punct':
            R.ok(q['choices_with_stem'] is True, tag + '.cws', 'punctuation choices should be shown with the question')
            R.ok(q['job'].startswith('Glance at the choices to see what changes.'), tag + '.job', 'punctuation job line should start the same way')
    # answer letters
    letters = [LET[q['answer']] for q in Q if isinstance(q['answer'], int) and 0 <= q['answer'] < 4]
    R.ok(all(letters.count(L) == 3 for L in LET), 'S3', 'each letter should be correct 3 times: %s' % ''.join(letters))
    R.ok(not re.search(r'(.)\1\1', ''.join(letters)), 'S4', 'the same letter is correct three times in a row')
    # question types are grouped the way the SAT groups them
    domains = [q['domain'] for q in Q]
    order = []
    for d in domains:
        if not order or order[-1] != d:
            order.append(d)
    R.ok(order == ['Craft and Structure', 'Information and Ideas', 'Standard English Conventions', 'Expression of Ideas'],
         'S5', 'domains are not in SAT module order: %s' % order)
    # strategies, route notes, cross-out prompts
    R.ok([s['key'] for s in C.STRATEGIES] == ['A', 'B', 'C'] and [s['tab'] for s in C.STRATEGIES] == ['a', 'b', 'c'], 'S6', 'strategies must be A, B, C')
    for kind in sorted({q['kind'] for q in Q}):
        for r in 'ABC':
            R.ok(len(C.ROUTE_NOTES.get(kind, {}).get(r, '')) > 40, 'S7.%s.%s' % (kind, r), 'no route note for kind %s, strategy %s' % (kind, r))
    R.ok('default' in C.CROSS and all(k == 'default' or k in kinds for k in C.CROSS), 'S8', 'CROSS needs a default and only known kinds')
    for k, pair in C.CROSS.items():
        R.ok(len(pair) == 2 and '{L}' in pair[1] and '{L}' not in pair[0], 'S9.' + k, 'cross-out messages for %s are malformed' % k)
    for k, (name, href) in C.SHEETS.items():
        R.ok(SHEET_FILES.get(k) == href, 'S10.' + k, 'link for %s is %r, expected %r' % (k, href, SHEET_FILES.get(k)))
    R.ok(C.FILE_NAME == 'SAT-Reading-2-Three-Strategies-Mixed-Review.html', 'S11', 'file name changed')
    R.ok(C.STORAGE_KEY == 'lcc-sat-reading-2-three-strategies:v1', 'S12', 'storage key changed: saved work would be lost')
    d = C.DEMO
    R.ok(len(d['text']) == 3 and d['proof'] == [2] and 'so many residents had joined' in d['text'][2], 'S13', 'Game Plan demo proof is off')


def judge(q, taps):
    """Same rule as judge() in engine.js."""
    okset = list(q['proof']) + list(q['ok'])
    need_all = all(i in taps for i in q['need'])
    inside = all(i in okset for i in taps)
    if need_all and inside:
        return 'match'
    if need_all:
        return 'wide'
    if any(i in q['proof'] for i in taps):
        return 'part'
    return 'miss'


# ---------------------------------------------------------------- keys
def check_keys(C, R):
    QM = qmap(C)
    for n, want in KEY2.items():
        q = QM.get(n)
        if not R.ok(q is not None, 'K%d' % n, 'question %d is missing' % n):
            continue
        got = q['options'][q['answer']] if 0 <= q['answer'] < len(q['options']) else ''
        match = (got == want) if len(want) < 40 else got.startswith(want)
        R.ok(match, 'K%d.key2' % n, 'second key disagrees: keyed choice is %r' % got[:60])
        hits = [i for i, o in enumerate(q['options']) if ((o == want) if len(want) < 40 else o.startswith(want))]
        R.ok(len(hits) == 1, 'K%d.once' % n, 'the second-key choice should appear exactly once')
    letters = ' '.join('%d%s' % (q['n'], LET[q['answer']]) for q in C.QUESTIONS if 0 <= q['answer'] < 4)
    R.ok(letters == LETTER_KEY, 'K.letters', 'letter key is %s, pinned key is %s' % (letters, LETTER_KEY))
    for n, phrases in PROOF2.items():
        q = QM.get(n)
        if q is None:
            continue
        zone = q['text'] if q['tap'] == 'text' else q['prompt']
        found = set()
        for ph in phrases:
            hit = [i for i, t in enumerate(zone) if t != BLANK and ph in plain(t)]
            R.ok(len(hit) == 1, 'K%d.proofphrase' % n, 'proof phrase %r should sit in exactly one part' % ph)
            found.update(hit)
        R.ok(found == set(q['proof']), 'K%d.proof2' % n, 'second proof key gives parts %s, content says %s' % (sorted(found), q['proof']))


# ---------------------------------------------------------------- rule engines
def only(R, cid, verdicts, q, what):
    good = [i for i, v in enumerate(verdicts) if v]
    R.ok(len(good) == 1, cid + '.one', '%s: %d choices pass the rule (%s)' % (what, len(good), ', '.join(LET[i] for i in good)))
    R.ok(good == [q['answer']], cid + '.is', '%s: the rule picks %s, the key says %s' % (what, ', '.join(LET[i] for i in good) or 'none', LET[q['answer']] if 0 <= q['answer'] < 4 else '?'))


def engine_wic(C, R):
    QM = qmap(C)
    for n, spec in SENSE.items():
        q = QM[n]
        tag = 'E%d' % n
        R.ok(set(q['options']) == set(spec['senses']), tag + '.words', 'choices changed: %s' % q['options'])
        verdicts = [spec['senses'].get(o) == spec['clue'] for o in q['options']]
        only(R, tag, verdicts, q, 'word sense matches the clue')
        for i, o in enumerate(q['options']):
            R.ok(spec['says'].get(o, '\0') in q['why'][i], tag + '.def%d' % i, 'reason for %s should give the meaning %r' % (o, spec['says'].get(o)))
        clue = ' '.join(plain(q['text'][i]) for i in q['proof'])
        if n == 1:
            R.ok('only one kind' in clue and 'six weeks' in clue and 'small piece' in clue, tag + '.clue', 'the clue no longer says the effect is small')
            R.ok(q['text'][-1].rstrip().endswith('is ______.'), tag + '.blankpos', 'the blank should end the last sentence')
        else:
            R.ok('bare walls' in clue and 'single window' in clue, tag + '.clue', 'the clue no longer describes a plain room')
            R.ok('<u>modest</u>' in text_join(q), tag + '.target', 'the word modest should be underlined')


def engine_reading(C, R):
    QM = qmap(C)
    # Q3 purpose: the keyed choice names a turn; what follows complicates the first sentence
    q = QM[3]
    a = q['options'][q['answer']] if 0 <= q['answer'] < 4 else ''
    v = [('signals' in o and 'complicated' in o) for o in q['options']]
    only(R, 'E3', v, q, 'function names a turn')
    R.ok(q['text'][1] == '<u>The full picture is less tidy.</u>', 'E3.under', 'the underlined sentence changed')
    R.ok('ignored the starving urchins' in q['text'][2] and 'yet the bare zones persisted' in q['text'][3], 'E3.turn', 'the complication after the underlined sentence changed')
    R.ok(q['need'] == [0, 2], 'E3.need', 'the proof needs the sentence before and the sentence after')
    # Q4 main idea: the keyed choice covers the story (pump) and the point (method)
    q = QM[4]
    v = [('pump' in o and 'method' in o and 'tracking where' in o) for o in q['options']]
    only(R, 'E4', v, q, 'main idea covers story and point')
    last = q['text'][-1]
    R.ok(q['proof'] == [len(q['text']) - 1] and 'plotting illness by location' in last and 'epidemiology' in last, 'E4.last', 'the last sentence should state the point of the text')
    R.ok('they removed' in q['text'][3] and 'later drew' in last, 'E4.order', 'the map must come after the handle was removed (history)')
    R.ok(q['options'][0].startswith('Officials in Soho removed the handle'), 'E4.detail', 'choice A should be the true detail')
    # Q5 evidence: the supporting finding compares pollen-short bees with well-fed bees on leaf damage
    q = QM[5]
    v = [('deprived of pollen' in o and 'plenty of pollen' in o and 'damaged leaves' in o and 'more often' in o) for o in q['options']]
    only(R, 'E5', v, q, 'finding tests the hypothesis')
    hyp = q['text'][q['proof'][0]] if q['proof'] else ''
    R.ok('damage leaves in response to a shortage of pollen' in hyp, 'E5.hyp', 'the hypothesis sentence changed')
    # Q6 inference: the conclusion uses only facts in the proof and names the year the trees were cut
    q = QM[6]
    v = [('metal tools' in o and 'elsewhere' in o and '1021' in o) for o in q['options']]
    only(R, 'E6', v, q, 'conclusion follows from the facts')
    ans = q['options'][q['answer']] if 0 <= q['answer'] < 4 else ''
    proof_text = ' '.join(q['text'][i] for i in q['proof'] if q['text'][i] != BLANK)
    R.ok(set(nums_in(ans)) <= set(nums_in(proof_text)), 'E6.nums', 'the conclusion uses a number that is not in the proof')
    R.ok(q['text'][-1].endswith('suggest that ______'), 'E6.blank', 'the blank should end the text')
    R.ok(all(o.endswith('.') and o[0].islower() for o in q['options']), 'E6.form', 'each choice should complete the sentence and end with a period')


def engine_fence(C, R):
    """Q7, SAT Grammar 2: two complete sentences need a stop (period, semicolon, or comma + FANBOYS)."""
    q = qmap(C)[7]
    t = q['text']
    ok_shape = R.ok(len(t) == 4 and t[1] == BLANK, 'E7.shape', 'the blank should sit between the first two parts')
    if not ok_shape:
        return
    left, right = t[0], t[2]
    R.ok(left == 'Oceanographer Sylvia Earle has spent more than 7,000 hours', 'E7.left', 'left side changed')
    R.ok(right.startswith('1970, she led an all-female team'), 'E7.right', 'right side changed')
    fanboys = {'for', 'and', 'nor', 'but', 'or', 'yet', 'so'}
    verdicts = []
    for o in q['options']:
        m = re.match(r'^underwater(?P<mark>[.;,:]?) (?P<conj>(?:and|but|so|yet|or|nor|for) )?(?P<word>[Ii]n)(?P<tail>,?)$', o)
        if not R.ok(m is not None, 'E7.parse', 'cannot read choice %r' % o):
            verdicts.append(False)
            continue
        mark, conj, word, tail = m.group('mark'), (m.group('conj') or '').strip(), m.group('word'), m.group('tail')
        # both sides are complete sentences: "Earle has spent ... underwater" / "In 1970, she led ..."
        if mark == '.':
            good = word == 'In'
        elif mark == ';':
            good = word == 'in'
        elif mark == ',' and conj in fanboys:
            good = word == 'in'
        else:
            good = False          # no mark (run-on), comma alone (a pause), or a colon misuse
        if tail:
            good = False          # a comma after "in" has no job
        verdicts.append(good)
    only(R, 'E7', verdicts, q, 'fence rule')
    R.ok('pause, not a stop' in q['why'][1], 'E7.why', 'the reason for the comma choice should name it a pause')


def engine_liftout(C, R):
    """Q8, SAT Grammar 3: extra information in the middle takes the same mark on each side."""
    q = qmap(C)[8]
    t = q['text']
    if not R.ok(len(t) >= 3 and t[1].endswith('______'), 'E8.shape', 'the blank should end the lift-out piece'):
        return
    opening = t[0][-1:]
    R.ok(opening == ',', 'E8.open', 'the piece should open with a comma, found %r' % opening)
    rest = t[0][:-1] + ' ' + t[2]
    R.ok(rest == 'The quipu served as a record-keeping tool in the Inca Empire.', 'E8.lift', 'with the piece lifted out the sentence reads: %r' % rest)
    verdicts = []
    for o in q['options']:
        m = re.match(r'^cords(?P<mark>[,;:.]?)$', o)
        if not R.ok(m is not None, 'E8.parse', 'cannot read choice %r' % o):
            verdicts.append(False)
            continue
        verdicts.append(m.group('mark') == opening and opening != '')
    only(R, 'E8', verdicts, q, 'marks match')


def engine_which_one(C, R):
    """Q9, SAT Grammar 4: a title that is not needed to tell which one takes two commas; a needed one takes none."""
    q = qmap(C)[9]
    t = q['text']
    if not R.ok(BLANK in t and t.index(BLANK) >= 1, 'E9.shape', 'the blank is missing'):
        return
    before = t[t.index(BLANK) - 1]
    unique = bool(re.search(r"\b(first|last|only|latest|final)$", before))
    R.ok(unique, 'E9.cue', 'the words before the blank no longer say which book (first)')
    verdicts = []
    for o in q['options']:
        m = re.match(r'^book(?P<c1>,?) <em>Under the Sea-Wind</em>(?P<c2>,?)$', o)
        if not R.ok(m is not None, 'E9.parse', 'cannot read choice %r' % o):
            verdicts.append(False)
            continue
        c = (bool(m.group('c1')), bool(m.group('c2')))
        verdicts.append(c == ((True, True) if unique else (False, False)))
    only(R, 'E9', verdicts, q, 'two commas or none')
    R.ok(t[0].startswith('Biologist Rachel Carson is best known'), 'E9.contrast', 'the first sentence (a needed name with no commas) changed')


def engine_comma_job(C, R):
    """Q10, SAT Grammar 5: no comma between a subject and its verb, or between a verb and what completes it."""
    q = qmap(C)[10]
    t = q['text']
    if not R.ok(len(t) >= 3 and t[1] == BLANK, 'E10.shape', 'the blank should follow the long subject'):
        return
    R.ok(t[0].startswith('The murals that Diego Rivera painted') and t[0].endswith('in 1932 and'), 'E10.subj', 'the subject changed')
    R.ok(t[2].startswith('blast furnaces, steel mills, and the workers'), 'E10.obj', 'what the murals depict changed')
    verdicts = []
    for o in q['options']:
        m = re.match(r'^1933(?P<c1>,?) depict(?P<c2>,?)$', o)
        if not R.ok(m is not None, 'E10.parse', 'cannot read choice %r' % o):
            verdicts.append(False)
            continue
        verdicts.append(not m.group('c1') and not m.group('c2'))
    only(R, 'E10', verdicts, q, 'every comma needs a job')


def engine_transition(C, R):
    """Q11, SAT Grammar 1 (LINK): the transition must come from the family the two sentences call for."""
    q = qmap(C)[11]
    t = q['text']
    R.ok('supposed to be taken down' in t[0] and t[1] == '______ the tower still stands.', 'E11.rel', 'the two sentences around the blank changed')
    relation = 'Switch'      # supposed to be taken down / still stands
    fams = [FAMILY.get(o) for o in q['options']]
    R.ok(all(fams), 'E11.known', 'a transition is not in the family table: %s' % q['options'])
    only(R, 'E11', [f == relation for f in fams], q, 'transition family')
    for i, (o, f) in enumerate(zip(q['options'], fams)):
        if f:
            R.ok(('is a %s word' % f) in q['why'][i], 'E11.why%d' % i, 'the reason for %s should call it a %s word' % (o, f))
    R.ok('Switch' in q['proof_note'], 'E11.note', 'the proof note should name the relationship')


def engine_score(C, R):
    """Q12, SAT Reading 1 (SCORE): rate each choice against the requirements in the question."""
    q = qmap(C)[12]
    prompt = ' '.join(q['prompt'])
    R.ok('emphasize a difference between the two probes' in prompt and 'audience unfamiliar with the Voyager mission' in prompt, 'E12.goal', 'the goal changed')
    R.ok(q.get('intro') == 'While researching a topic, a student has taken the following notes:', 'E12.intro', 'the notes lead-in changed')
    notes = ' '.join(q['text'])
    grid = []
    for o in q['options']:
        both = 'Voyager 1' in o and 'Voyager 2' in o
        difference = both and bool(re.search(r'\bUnlike\b|\bbut only\b|\bwhereas\b|\bwhile only\b', o))
        background = bool(re.search(r'NASA space probes?', o))
        grid.append((difference, background))
        R.ok(set(nums_in(o)) <= set(nums_in(notes)), 'E12.nums', 'a choice uses a number that is not in the notes: %r' % o[:50])
        for name in re.findall(r'Jupiter|Saturn|Uranus|Neptune|interstellar', o):
            R.ok(name in notes, 'E12.names', '%s is not in the notes' % name)
    R.ok(grid == [(True, False), (True, True), (False, True), (False, False)], 'E12.grid', 'SCORE grid changed: %s' % grid)
    only(R, 'E12', [d and b for d, b in grid], q, 'does both jobs')
    yn = lambda b: 'yes' if b else 'no'
    for i, (d, b) in enumerate(grid):
        R.ok(('Difference: %s' % yn(d)) in q['why'][i] and ('Background: %s' % yn(b)) in q['why'][i], 'E12.why%d' % i,
             'the reason for choice %s should say Difference: %s and Background: %s' % (LET[i], yn(d), yn(b)))
    # the difference in the keyed choice is true to the notes
    R.ok('Voyager 2 is the only spacecraft to have visited Uranus and Neptune.' in q['text'] and 'Both probes flew past Jupiter and Saturn.' in q['text'],
         'E12.true', 'the notes no longer support the keyed choice')


# ---------------------------------------------------------------- facts and wording
def check_facts(C, R):
    for q in C.QUESTIONS:
        n = q['n']
        spec = FACTS.get(n)
        if not R.ok(spec is not None, 'F%d' % n, 'no fact record for question %d' % n):
            continue
        txt = plain(filled_text(q))
        got = sorted(set(nums_in(txt)))
        R.ok(got == sorted(set(spec['nums'])), 'F%d.nums' % n, 'numbers in the text are %s, checked facts are %s' % (got, sorted(set(spec['nums']))))
        for ph in spec['phrases']:
            R.ok(ph in txt, 'F%d.phrase' % n, 'checked fact %r is no longer in the text' % ph)
        R.ok(len(spec['source']) > 20, 'F%d.source' % n, 'no source recorded')
    # arithmetic that the texts rely on
    R.ok(1970 + 20 == 1990, 'F7.calc', 'Earle: twenty years after 1970 should be 1990')
    R.ok(1889 + 20 == 1909, 'F11.calc', 'Eiffel Tower: a twenty-year permit from 1889 ends in 1909')


def check_wording(C, R):
    for where, s in all_strings(C):
        p = plain(s)
        R.ok(EM_DASH not in s, 'W.emdash', 'em dash in %s' % where)
        R.ok(EN_DASH not in s, 'W.endash', 'en dash in %s' % where)
        R.ok('!' not in p, 'W.bang', 'exclamation point in %s' % where)
        R.ok('  ' not in s and s == s.strip(), 'W.space', 'stray spaces in %s' % where)
        for pat in BANNED:
            R.ok(not re.search(pat, p, flags=re.I), 'W.word', 'retired word (%s) in %s' % (pat, where))
    for q in C.QUESTIONS:
        for i, w in enumerate(q['why']):
            R.ok(not re.match(r'^(Correct|Not quite)', w), 'W.fb', 'Q%d reason %d should not repeat the feedback word the sheet adds' % (q['n'], i))


def check_content(C):
    R = Report()
    try:
        check_structure(C, R)
        check_keys(C, R)
        engine_wic(C, R)
        engine_reading(C, R)
        engine_fence(C, R)
        engine_liftout(C, R)
        engine_which_one(C, R)
        engine_comma_job(C, R)
        engine_transition(C, R)
        engine_score(C, R)
        check_facts(C, R)
        check_wording(C, R)
    except Exception as e:                       # a broken content file is a failure, not a crash
        R.fails.append(('X', 'checker could not finish: %s: %s' % (type(e).__name__, e)))
    return R


# ---------------------------------------------------------------- the built file
def expected_data(C):
    sys.path.insert(0, HERE)
    import build_sat_reading2 as B
    return dict(
        title=C.TITLE, storageKey=C.STORAGE_KEY,
        questions=[B.js_question(q) for q in C.QUESTIONS],
        strategies=C.STRATEGIES, qtypes=[list(t) for t in C.QTYPES],
        routeNotes=C.ROUTE_NOTES, sheets={k: list(v) for k, v in C.SHEETS.items()},
        cross={k: list(v) for k, v in C.CROSS.items()}, demo=C.DEMO)


def check_html(C, html, library=None):
    R = Report()
    m = re.search(r'window\.SHEET_DATA = (\{.*?\});\n</script>', html, flags=re.S)
    if R.ok(m is not None, 'H1', 'the data block is missing'):
        try:
            data = json.loads(m.group(1).replace('<\\/', '</'))
        except ValueError as e:
            data = None
            R.ok(False, 'H2', 'the data block does not parse: %s' % e)
        if data is not None:
            want = json.loads(json.dumps(expected_data(C)))
            R.ok(data == want, 'H3', 'the data in the built file differs from content.py: rebuild')
            got_key = ' '.join('%d%s' % (q['n'], LET[q['answer']]) for q in data.get('questions', []))
            R.ok(got_key == LETTER_KEY, 'H4', 'key in the built file is %s' % got_key)
        R.ok('</' not in m.group(1), 'H5', 'a closing tag inside the data block is not escaped')
    scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, flags=re.S)
    body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', html, flags=re.S)
    R.ok(len(scripts) == 2, 'H6', 'expected 2 inline scripts, found %d' % len(scripts))
    R.ok(not re.search(r'<script[^>]*\bsrc=', html), 'H7', 'the sheet loads an outside script')
    opens, closes = len(re.findall(r'<div\b', body)), len(re.findall(r'</div>', body))
    R.ok(opens == closes, 'H8', 'div tags do not balance: %d open, %d close' % (opens, closes))
    title = 'SAT Reading 2: Three Strategies, Mixed Review'
    R.ok('<title>%s | Interactive Worksheet</title>' % title in html, 'H9', 'page title is off')
    R.ok('<h1>%s</h1>' % title in html, 'H10', 'header title is off')
    R.ok(html.count('class="lib-back"') == 1 and html.count('class="lib-back-foot"') == 1, 'H11', 'needs one Back to the library link in the header and one in the footer')
    R.ok(html.count('href="../../index.html"') == 2, 'H12', 'library links should point to ../../index.html')
    R.ok('<div class="footer">' in body and 'learningcurvecollective.com</a>' in body, 'H13', 'footer is missing')
    tabs = re.findall(r'<button class="tab-button[^"]*" data-tab="([^"]+)" data-group="[^"]+" onclick="switchTab\(\'([^\']+)\', this\)">', body)
    R.ok([a for a, b in tabs] == ['plan', 'a', 'b', 'c', 'compare', 'answers'] and all(a == b for a, b in tabs), 'H14', 'tab buttons are off: %s' % tabs)
    for a, _ in tabs:
        R.ok(len(re.findall(r'<div id="tab-%s" class="tab-content' % re.escape(a), body)) == 1, 'H15.' + a, 'tab pane %s is missing' % a)
    R.ok(body.count('class="tab-row-label"') == 3, 'H16', 'the tab bar needs three labeled rows')
    for r in 'ABC':
        R.ok('<div id="run-%s" class="run"></div>' % r in body, 'H17.' + r, 'run box %s is missing' % r)
    for hid in ('demo', 'compare-live', 'cmp-top', 'cmp-byq', 'cmp-feel', 'f-take', 'f-name', 'dl-report', 'clear-all', 'answers-live'):
        R.ok(len(re.findall(r'id="%s"' % hid, body)) == 1, 'H18.' + hid, 'element #%s should appear once' % hid)
    R.ok(EM_DASH not in html, 'H19', 'em dash in the built file')
    visible = plain(body)
    R.ok('SAT-style' in visible and not re.search(r'real SAT', visible, flags=re.I), 'H20', 'questions must be called SAT-style')
    R.ok('25 to 150 words' in visible, 'H21', 'the SAT format line (25 to 150 words) is missing from the Game Plan')
    R.ok('!' not in re.sub(r'<!DOCTYPE html>', '', visible), 'H22', 'exclamation point in the page text')
    for pat in BANNED:
        R.ok(not re.search(pat, visible, flags=re.I), 'H23', 'retired word (%s) in the page text' % pat)
    urls = set(re.findall(r'https?://[^\s"\'<>)]+', re.sub(r'data:image/[^"]+', '', html)))
    allowed = ('https://fonts.googleapis.com/', 'https://api.fontshare.com/', 'https://learningcurvecollective.com', 'http://www.w3.org/')
    for u in sorted(urls):
        R.ok(u.startswith(allowed), 'H24', 'unexpected outside address: %s' % u)
    hrefs = set(re.findall(r'href="([^"]+\.html)"', html)) | {v[1] for v in C.SHEETS.values()}
    for h in sorted(hrefs):
        if h == '../../index.html':
            continue
        R.ok(h in SHEET_FILES.values(), 'H25', 'link to an unknown sheet: %s' % h)
        if library:
            R.ok(os.path.isfile(os.path.join(library, h)), 'H26', 'linked sheet is not in the library folder: %s' % h)
    node = shutil.which('node')
    if node:
        for i, js in enumerate(scripts):
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(js)
            res = subprocess.run([node, '--check', f.name], capture_output=True, text=True)
            os.unlink(f.name)
            R.ok(res.returncode == 0, 'H27.%d' % i, 'script %d has a syntax error: %s' % (i + 1, res.stderr.strip().splitlines()[-1] if res.stderr.strip() else ''))
    R.ok('Correct.' in html and 'Not quite.' in html, 'H28', 'feedback wording is missing')
    return R


def main(argv):
    html_path = library = None
    i = 0
    while i < len(argv):
        if argv[i] == '--html':
            html_path = argv[i + 1]; i += 2
        elif argv[i] == '--library':
            library = argv[i + 1]; i += 2
        else:
            print(__doc__); return 2
    sys.path.insert(0, HERE)
    import content as C
    R = check_content(C)
    print('content: %d checks passed, %d failed' % (R.passed, len(R.fails)))
    for cid, msg in R.fails:
        print('  FAIL %-14s %s' % (cid, msg))
    total_fail = len(R.fails)
    if html_path:
        with open(html_path, encoding='utf-8') as f:
            H = check_html(C, f.read(), library)
        print('built file: %d checks passed, %d failed' % (H.passed, len(H.fails)))
        for cid, msg in H.fails:
            print('  FAIL %-14s %s' % (cid, msg))
        total_fail += len(H.fails)
    key = ' '.join('%d%s' % (q['n'], LET[q['answer']]) for q in C.QUESTIONS)
    print('key: ' + key)
    print('word counts: ' + ', '.join('%d:%d' % (q['n'], len(words(text_join(q)))) for q in C.QUESTIONS))
    print('SAT format source: ' + SAT_FORMAT_SOURCE)
    print('RESULT: ' + ('ALL CHECKS PASSED' if total_fail == 0 else '%d CHECK(S) FAILED' % total_fail))
    return 0 if total_fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
