#!/usr/bin/env python3
"""Independent answer check for SAT Grammar 9: Pronouns, Agreement and Clear Reference.

    python3 verify_pronouns.py [built.html]            check the content (and the built page, when a path is given)
    python3 verify_pronouns.py [built.html] --planted  also plant errors and confirm that each one is caught

How it works. This file never reads an answer from the content file to decide what is right. It holds its own statement of
what each blank stands for (SPEC, typed apart from the content) and its own tagger for the choices (what each word is: singular
or plural, a thing or a person, subject or possessive, a noun or a pronoun). An item passes only when exactly one choice fits
the statement and that choice is the one the content file keys. Four kinds of statement:

    AGREE  the noun the blank stands for (it must be printed in the text before the blank), its number, and the form needed
    NAME   every noun a pronoun could point to; a pronoun fits only when exactly one of them matches it and can do the action
    WHO    person or thing; who, whom or which is then worked out from the word next to the blank
    CLEAR  no statement at all: the nouns before the pronoun are counted from a word list (CLEAR_NOUNS)

The tap-the-noun items are checked against NOUN_SPEC (the head word of the noun and its number).
"""
import copy, html, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---------------------------------------------------------------- the tagger
#            number  kind     roles
PRON = {
    'it':         ('sg', 'thing', {'subj', 'obj'}),
    'its':        ('sg', 'thing', {'poss'}),
    'itself':     ('sg', 'thing', {'self'}),
    'they':       ('pl', 'they', {'subj'}),
    'them':       ('pl', 'they', {'obj'}),
    'their':      ('pl', 'they', {'poss'}),
    'themselves': ('pl', 'they', {'self'}),
    'this':       ('sg', 'dem', {'subj', 'obj', 'demadj'}),
    'that':       ('sg', 'dem', {'subj', 'obj', 'demadj'}),
    'these':      ('pl', 'dem', {'subj', 'obj', 'demadj'}),
    'those':      ('pl', 'dem', {'subj', 'obj', 'demadj'}),
    'he':         ('sg', 'he', {'subj'}),
    'him':        ('sg', 'he', {'obj'}),
    'his':        ('sg', 'he', {'poss'}),
    'himself':    ('sg', 'he', {'self'}),
    'she':        ('sg', 'she', {'subj'}),
    'her':        ('sg', 'she', {'poss', 'obj'}),
    'herself':    ('sg', 'she', {'self'}),
    'we':         ('pl', 'we', {'subj'}),
    'our':        ('pl', 'we', {'poss'}),
    'you':        ('pl', 'you', {'subj', 'obj'}),
    'your':       ('pl', 'you', {'poss'}),
    'one':        ('sg', 'one', {'subj', 'obj'}),
    "one's":      ('sg', 'one', {'poss'}),
}
CONTR = {"it's": 'sg', "they're": 'pl', "who's": 'sg'}          # a pronoun plus is, are or has: never a possessive
REL = {'who': 'person', 'whom': 'person', 'which': 'thing', 'whose': 'poss'}
# choices that are nouns, with the head word and its number
NOUNS = {'hillary': ('hillary', 'sg'), 'jupiter': ('jupiter', 'sg'), 'experienced readers': ('readers', 'pl'), 'residents': ('residents', 'pl'),
         'this discovery': ('discovery', 'sg'), 'this investigation': ('investigation', 'sg'), 'the viola': ('viola', 'sg'),
         'the tigris': ('tigris', 'sg'), 'the engineer': ('engineer', 'sg'), 'the lighthouse': ('lighthouse', 'sg')}
# verbs that show a number, for a verb inside a choice or right after a blank
VERB_NUM = {'has': 'sg', 'have': 'pl', 'is': 'sg', 'are': 'pl', 'was': 'sg', 'were': 'pl', 'curls': 'sg', 'curl': 'pl', 'invites': 'sg',
            'sees': 'sg', 'studies': 'sg', 'shelter': 'pl', 'grow': 'pl', 'flow': 'pl', 'differ': 'pl', 'inspects': 'sg', 'follows': 'sg',
            'return': 'pl', 'returns': 'sg', 'shine': 'pl', 'sell': 'pl', 'drain': 'pl', 'flies': 'sg'}
# verbs that can come right after who (WHO items)
REL_VERBS = {'drew', 'left', 'saw', 'feeds', 'was', 'walk', 'treated', 'won', 'wrote', 'are', 'had', 'showed', 'steers'}
PREPS = {'of', 'with', 'for', 'to', 'from', 'by', 'about'}
SG_HEADS = {'cactus', 'tigris', 'euphrates'}       # singular head words that the s-ending guess would get wrong
ADVERBS = {'also', 'still', 'now', 'then', 'often'}  # skipped when reading the verb after a blank


def tag(choice):
    c = choice.strip().lower().replace('\u2019', "'")
    if c in PRON:
        n, k, r = PRON[c]
        return {'type': 'pron', 'num': n, 'kind': k, 'roles': r, 'verb': None}
    if c in CONTR:
        return {'type': 'contr', 'num': CONTR[c]}
    if c in REL:
        return {'type': 'rel', 'kind': REL[c]}
    w = c.split()
    if len(w) == 2 and w[0] in PRON and w[1] in VERB_NUM:
        n, k, r = PRON[w[0]]
        return {'type': 'pron', 'num': n, 'kind': k, 'roles': r & {'subj'}, 'verb': VERB_NUM[w[1]]}
    if c in NOUNS:
        return {'type': 'noun', 'head': NOUNS[c][0], 'num': NOUNS[c][1]}
    raise KeyError('no tag for the choice "%s"' % choice)


# ---------------------------------------------------------------- what each blank needs
def A(head, num, who, role, verb=None):
    """The blank stands for `head` (printed in the text before the blank). `who`: thing, she, he, people, or we / you / one when the
    blank has to stay in that family. `role`: subj, obj, poss, self or demadj. `verb`: the number-marked verb right after the blank."""
    return {'kind': 'AGREE', 'head': head, 'num': num, 'who': who, 'role': role, 'verb': verb}


def NM(verb, cands, right, mode):
    """`cands`: (head, number, thing/he/she/person, can it do the action?) for every noun a pronoun could point to.
    `right`: the head word of the noun choice that is needed, or None when a pronoun is clear. `mode`: two, missing, sum or clear."""
    return {'kind': 'NAME', 'verb': verb, 'cands': cands, 'right': right, 'mode': mode}


def W(head, who):
    return {'kind': 'WHO', 'head': head, 'who': who}


SPEC = {
    # Find the Noun
    'Find the noun worked example': A('saguaro cactus', 'sg', 'thing', 'subj'),
    'Find the noun try it 1': A('reefs', 'pl', 'thing', 'subj', 'shelter'),
    'Find the noun try it 2': A('flamingos', 'pl', 'thing', 'obj'),
    'Find the noun try it 3': A('you', 'pl', 'you', 'poss'),
    # One or More Than One?
    'One or more worked example': A('penguins', 'pl', 'thing', 'poss'),
    'One or more try it 1': A('Philharmonic', 'sg', 'thing', 'subj', 'invites'),
    'One or more try it 2': A('Each', 'sg', 'thing', 'poss'),
    'One or more try it 3': A('handprints', 'pl', 'thing', 'self'),
    'choose tiC1': A('orchard', 'sg', 'thing', 'poss'),
    'choose tiC2': A('orchards', 'pl', 'thing', 'poss'),
    'choose tiC3': A('team', 'sg', 'thing', 'poss'),
    'choose tiC4': A('coach and the captain', 'pl', 'people', 'poss'),
    # Name It
    'Name it worked example': NM('has', [('Jupiter', 'sg', 'thing', True), ('Saturn', 'sg', 'thing', True), ('Jupiter and Saturn', 'pl', 'thing', True)], 'jupiter', 'two'),
    'Name it try it 1': NM(None, [('footbridge', 'sg', 'thing', False), ('river', 'sg', 'thing', False), ('walk', 'sg', 'thing', False),
                                  ('bank', 'sg', 'thing', False), ('market', 'sg', 'thing', False)], 'residents', 'missing'),
    'Name it try it 2': NM(None, [('John Snow', 'sg', 'he', True), ('cases', 'pl', 'thing', False), ('cholera', 'sg', 'thing', False),
                                  ('London', 'sg', 'thing', False), ('pump', 'sg', 'thing', False)], 'investigation', 'sum'),
    'Name it try it 3': NM('flow', [('Tigris and the Euphrates', 'pl', 'thing', True), ('Tigris', 'sg', 'thing', True), ('Euphrates', 'sg', 'thing', True),
                                    ('mountains', 'pl', 'thing', False), ('Turkey', 'sg', 'thing', False)], None, 'clear'),
    # Who, Whom, Which
    'Who whom which worked example': W('Marie Tharp', 'person'),
    'Who whom which try it 1': W('pilots', 'person'),
    'Who whom which try it 2': W('spacecraft', 'thing'),
    'Who whom which try it 3': W('visitors', 'person'),
    'choose tiW1': W('neighbor', 'person'), 'choose tiW2': W('neighbor', 'person'), 'choose tiW3': W('clock', 'thing'), 'choose tiW4': W('students', 'person'),
    # Skill Practice
    'choose skB1': A('library', 'sg', 'thing', 'poss'),
    'choose skB2': A('libraries', 'pl', 'thing', 'poss'),
    'choose skB3': A('Every one', 'sg', 'thing', 'poss'),
    'choose skB4': A('committee', 'sg', 'thing', 'poss'),
    'choose skB5': A('panels', 'pl', 'thing', 'demadj'),
    'choose skB6': A('ingredients', 'pl', 'thing', 'self'),
    'choose skD1': W('doctor', 'person'), 'choose skD2': W('doctor', 'person'), 'choose skD3': W('essay', 'thing'),
    'choose skD4': W('author', 'person'), 'choose skD5': W('players', 'person'), 'choose skD6': W('coach', 'person'),
    # Practice Section
    'practice Q1': A('baobab tree', 'sg', 'thing', 'subj'),
    'practice Q2': A('turbines', 'pl', 'thing', 'poss'),
    'practice Q3': NM('was', [('Tenzing Norgay', 'sg', 'he', True), ('Edmund Hillary', 'sg', 'he', True), ('Tenzing Norgay and Edmund Hillary', 'pl', 'he', True),
                              ('summit', 'sg', 'thing', False), ('Mount Everest', 'sg', 'thing', False)], 'hillary', 'two'),
    'practice Q4': W('Emmy Noether', 'person'),
    'practice Q5': A('Tardigrades', 'pl', 'thing', 'subj'),
    'practice Q6': A('NASA', 'sg', 'thing', 'subj', 'studies'),
    'practice Q7': A('ants', 'pl', 'thing', 'subj', 'grow'),
    'practice Q8': NM(None, [('Nicolas Appert', 'sg', 'he', True), ('food', 'sg', 'thing', False), ('jar', 'sg', 'thing', False),
                             ('months', 'pl', 'thing', False)], 'discovery', 'sum'),
    'practice Q9': A('cheetah', 'sg', 'thing', 'poss'),
    'practice Q10': A('tablets', 'pl', 'thing', 'obj'),
    'practice Q11': W('William', 'person'),
    'practice Q12': A('Europa', 'sg', 'thing', 'poss'),
    'practice Q13': NM(None, [('Braille', 'sg', 'thing', False), ('system', 'sg', 'thing', False), ('dots', 'pl', 'thing', False), ('letters', 'pl', 'thing', False),
                              ('numbers', 'pl', 'thing', False), ('fingertip', 'sg', 'thing', False), ('line', 'sg', 'thing', False)], 'readers', 'missing'),
    'practice Q14': A('eye', 'sg', 'thing', 'subj', 'sees'),
    'practice Q15': A('Wu', 'sg', 'she', 'poss'),
    'practice Q16': A('navigators', 'pl', 'people', 'subj'),
    'practice Q17': NM('differ', [('viola and the cello', 'pl', 'thing', True), ('viola', 'sg', 'thing', True), ('cello', 'sg', 'thing', True),
                                  ('notes', 'pl', 'thing', False)], None, 'clear'),
    'practice Q18': A('paintings', 'pl', 'thing', 'self'),
    'practice Q19': W('Hubble Space Telescope', 'thing'),
    'practice Q20': A('we', 'pl', 'we', 'poss'),
    # Exit Ticket
    'exit E1': A('rings', 'pl', 'thing', 'subj', 'are'),
    'exit E2': A('Fireflies', 'pl', 'thing', 'poss'),
    'exit E3': NM('inspects', [('engineer', 'sg', 'person', True), ('contractor', 'sg', 'person', True), ('tower', 'sg', 'thing', False)], 'engineer', 'two'),
    'exit E4': W('violinist', 'person'),
}
FIRST = ['choose tiG1', 'choose tiG2', 'choose tiG3', 'choose tiG4']
CHECKS = ['One or more than one', 'Pronoun or noun', 'Who, whom, which']
CLEAR = ['choose tiK1', 'choose tiK2', 'choose tiK3', 'choose tiK4', 'choose skC1', 'choose skC2', 'choose skC3', 'choose skC4', 'choose skC5', 'choose skC6']
CLEAR_CHOICES = ['Clear', 'Not clear']
# every word the Clear or Not clear sentences use: the nouns with their number and kind, then everything else
CLEAR_NOUNS = {'ferry': ('sg', 'thing'), 'tugboat': ('sg', 'thing'), 'harbor': ('sg', 'thing'), 'boats': ('pl', 'thing'), 'rosa': ('sg', 'she'),
               'sister': ('sg', 'she'), 'brothers': ('pl', 'people'), 'race': ('sg', 'thing'), 'bus': ('sg', 'thing'), 'station': ('sg', 'thing'),
               'buses': ('pl', 'thing'), 'maya': ('sg', 'she'), 'aunt': ('sg', 'she'), 'cousins': ('pl', 'people'), 'home': ('sg', 'thing'),
               'park': ('sg', 'thing'), 'playground': ('sg', 'thing'), 'builders': ('pl', 'people'), 'work': ('sg', 'thing'), 'may': ('sg', 'thing'),
               'trains': ('pl', 'thing')}
CLEAR_OTHER = set('the passed as entered fishing told her that had won when reached was were already full emailed after got has a new finished in gave it they she'.split())
CLEAR_PRON = {'it': ('sg', {'thing'}), 'they': ('pl', {'thing', 'people', 'she'}), 'she': ('sg', {'she'})}

# tap the noun: the head word of the noun, its number, and the boxed pronoun
NOUN_SPEC = {'tiP1': ('ferries', 'pl', 'they'), 'tiP2': ('lamps', 'pl', 'they'), 'tiP3': ('tickets', 'pl', 'they'), 'tiP4': ('map', 'sg', 'it'),
             'skA1': ('pools', 'pl', 'they'), 'skA2': ('letters', 'pl', 'them'), 'skA3': ('repairs', 'pl', 'them'), 'skA4': ('volcano', 'sg', 'it'),
             'skA5': ('orchard', 'sg', 'its'), 'skA6': ('tern', 'sg', 'it')}
PRACTICE_MIX = {'Find the noun': 7, 'One or more than one': 6, 'Name it': 4, 'Who, whom, which': 3}
# subjects of the prep book's own examples and exercise: none of them may appear on the sheet
AVOID = ['cacao', 'tomato', 'synapse', 'jemison', 'working memory', 'prefrontal', 'liebeskind', 'gehry', 'copenhagen wheel', 'superpedestrian',
         'bicycle', 'wright brothers', 'internet', 'this technology', 'professional development', 'employees', 'mount hosmer', 'june mathis',
         'dickinson', 'huntington', 'middle ages', 'subway', 'deavere', 'noise-filtering', 'acoustic engineer', 'barrett browning', 'child labor',
         'that practice', 'tennis', 'miles davis', 'fitzgerald', 'ellington', 'churchill', 'kennedy', 'napoleon', 'einstein', 'edison', 'napper',
         'octopus', 'eniac', 'olmsted', 'vaux', 'central park', 'gobi', 'patagonia', 'himalayan', 'the writing itself', 'runners', 'dreaming']
DASH = chr(8212)
BLANK = re.compile(r'_{3,}')


def words(s):
    return re.findall(r"[A-Za-z][A-Za-z']*", s.replace('\u2019', "'"))


def around(text):
    """The text before the blank, the word right before it and the word right after it."""
    m = BLANK.search(text)
    if not m:
        return None
    before, after = words(text[:m.start()]), [x.lower() for x in words(text[m.end():]) if x.lower() not in ADVERBS]
    return text[:m.start()], (before[-1].lower() if before else ''), (after[0] if after else '')


def has_word(head, text):
    return re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(head), text, flags=re.I) is not None


def guess_num(head):
    h = head.lower()
    if ' and ' in h or h in ('we', 'you'):
        return 'pl'
    last = h.split()[-1]
    return 'pl' if last.endswith('s') and last not in SG_HEADS else 'sg'


# ---------------------------------------------------------------- does a choice fit a statement?
def fits_agree(t, s):
    if t['type'] != 'pron' or s['role'] not in t['roles']:
        return False
    if t.get('verb') and t['verb'] != t['num']:
        return False
    if s['who'] in ('we', 'you', 'one'):
        return t['kind'] == s['who']
    if t['num'] != s['num']:
        return False
    if s['role'] == 'demadj':
        return t['kind'] == 'dem'
    if s['num'] == 'pl':
        return t['kind'] in ('they', 'dem')
    return t['kind'] in {'thing': ('thing', 'dem'), 'she': ('she',), 'he': ('he',)}[s['who']]


def fits_name(t, s):
    vnum = VERB_NUM.get(s['verb']) if s['verb'] else None
    if t['type'] == 'noun':
        return t['head'] == s['right'] and (vnum is None or t['num'] == vnum)
    if t['type'] != 'pron' or 'subj' not in t['roles']:
        return False
    if vnum and t['num'] != vnum:
        return False
    kinds = {'thing': {'thing'}, 'dem': {'thing'}, 'he': {'he', 'person'}, 'she': {'she', 'person'}, 'they': {'thing', 'he', 'she', 'person'}}.get(t['kind'], set())
    if t['kind'] == 'dem' and t['num'] == 'pl':
        kinds = {'thing', 'he', 'she', 'person'}
    match = [c for c in s['cands'] if c[1] == t['num'] and c[2] in kinds and c[3]]
    return len(match) == 1


def who_answer(s, prev, nxt):
    if s['who'] == 'thing':
        return 'which'
    if prev in PREPS:
        return 'whom'
    return 'who' if nxt in REL_VERBS else 'whom'


def fits_who(t, s, prev, nxt, choice):
    return t['type'] == 'rel' and choice.strip().lower() == who_answer(s, prev, nxt)


def first_check(choices):
    tags = [tag(c) for c in choices]
    if sum(t['type'] == 'rel' for t in tags) >= 3:
        return 2
    if any(t['type'] == 'noun' for t in tags):
        return 1
    return 0 if {'sg', 'pl'} <= {t.get('num') for t in tags} else None


def clear_answer(text):
    """Clear when exactly one noun before the pronoun matches it. Returns (answer index, problem)."""
    m = re.search(r'\((\w+)\)\s*$', text)
    if not m:
        return None, 'no pronoun named at the end of the item'
    pron = m.group(1).lower()
    sent = words(text[:m.start()])
    low = [w.lower() for w in sent]
    unknown = [w for w in low if w not in CLEAR_NOUNS and w not in CLEAR_OTHER]
    if unknown:
        return None, 'word(s) not in the word list: %s' % ', '.join(unknown)
    if pron not in CLEAR_PRON or pron not in low:
        return None, 'the pronoun "%s" is not in the sentence' % pron
    num, kinds = CLEAR_PRON[pron]
    before = low[:low.index(pron)]
    n = sum(1 for w in before if w in CLEAR_NOUNS and CLEAR_NOUNS[w][0] == num and CLEAR_NOUNS[w][1] in kinds)
    return (0 if n == 1 else 1), None


# ---------------------------------------------------------------- the data
def load():
    import lib, content_pronouns as C
    tabs, key = C.build_tabs()
    rows = C.practice_questions()
    copy_text = html.unescape(re.sub(r'<[^>]+>', ' ', ' '.join(tabs.values())))
    return {'items': copy.deepcopy(lib.ITEMS), 'skill': copy.deepcopy(lib.SKILL), 'noun': copy.deepcopy(C.NOUNQ),
            'why': {'practice Q%d' % (i + 1): r[5] for i, r in enumerate(rows)}, 'skills': [r[3] for r in rows],
            'key': key, 'order': C.SKILL_ORDER, 'copy': copy_text, 'file': C.FILE}


def check(D):
    out = []
    seen = {}
    for it in D['items']:
        w, text, choices, ans = it['where'], it['text'], it['choices'], it['ans']
        if text in seen:
            out.append(('DUP', '%s uses the same sentence as %s' % (w, seen[text])))
        seen[text] = w
        if w in FIRST:
            try:
                calc = first_check([c.strip() for c in text.split(':', 1)[1].split(',')])
            except KeyError as e:
                out.append(('TAG', '%s: %s' % (w, e))); continue
            if choices != CHECKS or calc != ans:
                out.append(('KEY', '%s: the forms point to "%s", the key says "%s"' % (w, CHECKS[calc] if calc is not None else '?', choices[ans])))
            continue
        if w in CLEAR:
            calc, prob = clear_answer(text)
            if prob:
                out.append(('TAG', '%s: %s' % (w, prob)))
            elif choices != CLEAR_CHOICES or calc != ans:
                out.append(('KEY', '%s: the count of nouns says "%s", the key says "%s"' % (w, CLEAR_CHOICES[calc], choices[ans])))
            continue
        if w not in SPEC:
            out.append(('SPEC', w + ': no statement on record for this item')); continue
        s = SPEC[w]
        ctx = around(text)
        if ctx is None:
            out.append(('SPEC', w + ': no blank in the text')); continue
        before, prev, nxt = ctx
        try:
            tags = [tag(c) for c in choices]
        except KeyError as e:
            out.append(('TAG', '%s: %s' % (w, e))); continue
        if s['kind'] == 'AGREE':
            if not has_word(s['head'], before):
                out.append(('SPEC', '%s: the noun "%s" is not printed in the text before the blank' % (w, s['head'])))
            if s['who'] not in ('we', 'you', 'one') and guess_num(s['head']) != s['num']:
                out.append(('SPEC', '%s: "%s" does not look %s' % (w, s['head'], 'plural' if s['num'] == 'pl' else 'singular')))
            if s['verb'] and (nxt != s['verb'] or VERB_NUM.get(nxt) != s['num']):
                out.append(('SPEC', '%s: the verb after the blank is "%s", and the statement expects "%s" (%s)' % (w, nxt, s['verb'], s['num'])))
            if not s['verb'] and s['role'] == 'subj' and VERB_NUM.get(nxt) and VERB_NUM[nxt] != s['num']:
                out.append(('SPEC', '%s: the verb after the blank ("%s") does not agree with "%s"' % (w, nxt, s['head'])))
            fit = [fits_agree(t, s) for t in tags]
        elif s['kind'] == 'NAME':
            for c in s['cands']:
                if not has_word(c[0], before):
                    out.append(('SPEC', '%s: the noun "%s" is not printed in the text before the blank' % (w, c[0])))
                if guess_num(c[0]) != c[1]:
                    out.append(('SPEC', '%s: "%s" does not look %s' % (w, c[0], c[1])))
            if s['verb'] and nxt != s['verb']:
                out.append(('SPEC', '%s: the verb after the blank is "%s", and the statement expects "%s"' % (w, nxt, s['verb'])))
            nouns = [t for t in tags if t['type'] == 'noun']
            if len(nouns) != 1:
                out.append(('SPEC', '%s: a noun-or-pronoun item needs exactly one noun among the choices' % w))
            if s['mode'] in ('missing', 'sum') and has_word(s['right'], before):
                out.append(('SPEC', '%s: "%s" is already printed in the text, so a pronoun could point to it' % (w, s['right'])))
            if s['mode'] == 'two' and sum(1 for c in s['cands'] if c[3] and c[1] == VERB_NUM.get(s['verb'])) < 2:
                out.append(('SPEC', '%s: fewer than two nouns that a pronoun could point to' % w))
            if s['mode'] == 'two' and not any(has_word(s['right'], c[0]) for c in s['cands']):
                out.append(('SPEC', '%s: the noun that is needed is not one of the nouns in the text' % w))
            if s['mode'] == 'sum' and not any(re.match(r'(this|that|these|those) \w+', c.lower()) for c in choices):
                out.append(('SPEC', '%s: no choice of the form this + noun' % w))
            fit = [fits_name(t, s) for t in tags]
        else:
            if not has_word(s['head'], before):
                out.append(('SPEC', '%s: the noun "%s" is not printed in the text before the blank' % (w, s['head'])))
            fit = [fits_who(t, s, prev, nxt, c) for t, c in zip(tags, choices)]
        if sum(fit) != 1:
            out.append(('FIT', '%s: %d choice(s) fit the statement: %s' % (w, sum(fit), [c for c, f in zip(choices, fit) if f])))
        elif fit.index(True) != ans:
            out.append(('KEY', '%s: the statement gives "%s", the key says "%s"' % (w, choices[fit.index(True)], choices[ans])))
        # the explanation names the keyed choice and the noun
        why = D['why'].get(w)
        if why is not None:
            flat = html.unescape(re.sub(r'<[^>]+>', '', why)).lower()
            named = [x.lower() for x in re.findall(r'<em>(.*?)</em>', html.unescape(why))]
            right = choices[ans].lower()
            if not any(right == x or x.startswith(right + ' ') for x in named):
                out.append(('WHY', '%s: the explanation does not name the keyed choice "%s"' % (w, choices[ans])))
            head = s['right'] if s['kind'] == 'NAME' else s['head']
            if head and head.lower() not in flat:
                out.append(('WHY', '%s: the explanation does not name "%s"' % (w, head)))
    here = {it['where'] for it in D['items']}
    for w in list(SPEC) + FIRST + CLEAR:
        if w not in here:
            out.append(('SPEC', w + ': a statement with no item on the sheet'))
    # tap the noun
    for nq in D['noun']:
        sid = nq['id']
        if sid not in NOUN_SPEC:
            out.append(('NOUN', sid + ': no noun on record')); continue
        head, num, pron = NOUN_SPEC[sid]
        has = [i for i, piece in enumerate(nq['pieces']) if has_word(head, piece)]
        if has != [nq['ans']]:
            out.append(('NOUN', '%s: the noun "%s" is in piece %s, but the key is piece %d' % (sid, head, has, nq['ans'])))
        if nq['pron'].lower() != pron or PRON[pron][0] != num or guess_num(head) != num:
            out.append(('NOUN', '%s: the boxed pronoun "%s" does not match the number of "%s"' % (sid, nq['pron'], head)))
        sent = nq['sentence']
        m = re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(nq['pron']), sent)
        if not m or not has_word(head, sent[:m.start()]):
            out.append(('NOUN', '%s: the noun "%s" does not come before the pronoun' % (sid, head)))
        piece = nq['pieces'][nq['ans']] if 0 <= nq['ans'] < len(nq['pieces']) else ''
        bare = re.sub(r'^(of|in|for) ', '', piece.strip(' .,').lower())
        core = nq['core'].replace('\u2019', "'").lower()
        if bare not in core or has_word(pron, core):
            out.append(('NOUN', '%s: the answer line "%s" does not put the keyed piece back in place of the pronoun' % (sid, nq['core'])))
    for sid in NOUN_SPEC:
        if sid not in {nq['id'] for nq in D['noun']}:
            out.append(('NOUN', sid + ': on record but not on the sheet'))
    # the practice section as a whole
    letters = [k['ans'] for k in D['key']]
    prac = [it for it in D['items'] if it['where'].startswith('practice')]
    if letters != [it['ans'] for it in prac]:
        out.append(('KEY', 'the answer key sent to the page does not match the questions'))
    if len(letters) != 20 or sorted(letters.count(i) for i in range(4)) != [5, 5, 5, 5]:
        out.append(('BAL', 'practice answers are not five each of A, B, C and D: %s' % [letters.count(i) for i in range(4)]))
    if any(letters[i] == letters[i + 1] == letters[i + 2] for i in range(len(letters) - 2)):
        out.append(('ROW', 'the same answer letter comes three times in a row'))
    mix = {s: D['skills'].count(s) for s in D['order']}
    if mix != PRACTICE_MIX or [k['skill'] for k in D['key']] != D['skills']:
        out.append(('MIX', 'practice skills are %s, expected %s' % (mix, PRACTICE_MIX)))
    kinds = {'Find the noun': 'AGREE', 'One or more than one': 'AGREE', 'Name it': 'NAME', 'Who, whom, which': 'WHO'}
    for i, sk in enumerate(D['skills']):
        s = SPEC.get('practice Q%d' % (i + 1))
        if s and kinds.get(sk) != s['kind']:
            out.append(('MIX', 'practice Q%d is filed under "%s", but its statement is of kind %s' % (i + 1, sk, s['kind'])))
    scored = [s['id'] for s in D['skill']]
    if len(scored) != 24 or sorted(x[:3] for x in scored) != sorted(['skA'] * 6 + ['skB'] * 6 + ['skC'] * 6 + ['skD'] * 6):
        out.append(('MIX', 'Skill Practice should have four sets of six scored items: %s' % scored))
    low = D['copy'].lower()
    for word in AVOID:
        if word in low:
            out.append(('AVOID', 'the sheet uses "%s", a subject from the prep book\'s own examples' % word))
    if DASH in D['copy']:
        out.append(('DASH', 'an em dash in the copy'))
    return out


# ---------------------------------------------------------------- the built page against the content
def check_page(D, path):
    out = []
    page = open(path, encoding='utf-8').read()
    m = re.search(r'var KEY = (\[.*?\]);', page)
    if not m or [k['ans'] for k in json.loads(m.group(1))] != [k['ans'] for k in D['key']]:
        out.append(('PAGE', 'KEY on the page does not match the content'))
    for it in D['items']:
        w = it['where']
        if w.startswith('choose '):
            sid = w.split()[1]
            m = re.search(r'<div class="sk jumpq chooseq" id="%s" data-ans="(\d+)"' % sid, page)
            if not m or int(m.group(1)) != it['ans']:
                out.append(('PAGE', sid + ': the key on the page does not match the content'))
            else:
                block = page[m.start():page.index('<div class="sk-fb">', m.start())]
                btns = [html.unescape(re.sub(r'<[^>]+>', '', b)) for b in re.findall(r'<button type="button" class="btn jump-opt"[^>]*>(.*?)</button>', block)]
                if btns != it['choices']:
                    out.append(('PAGE', sid + ': the buttons on the page are not the choices in the content'))
        elif w.startswith('exit E'):
            n = w[6:]
            m = re.search(r'id="exit%s" data-ans="(\d+)"' % n, page)
            if not m or int(m.group(1)) != it['ans']:
                out.append(('PAGE', 'exit %s: the key on the page does not match the content' % n))
    inline = [it['ans'] for it in D['items'] if not it['where'].startswith(('practice', 'exit', 'choose'))]
    if [int(x) for x in re.findall(r'<div class="lq" data-ans="(\d+)"', page)] != inline:
        out.append(('PAGE', 'the inline questions on the page do not match the content'))
    for nq in D['noun']:
        m = re.search(r'<div class="sk lift nounq" id="%s" data-extra="(\d+)" data-core="([^"]*)"' % nq['id'], page)
        if not m or int(m.group(1)) != nq['ans'] or html.unescape(html.unescape(m.group(2))).replace('\u2019', "'") != nq['core'].replace('\u2019', "'"):
            out.append(('PAGE', nq['id'] + ': the key on the page does not match the content'))
        else:
            block = page[m.start():page.index('<div class="lift-left">', m.start())]
            if len(re.findall(r'class="lift-seg"', block)) != len(nq['pieces']) or block.count('<b class="pb">') != 1:
                out.append(('PAGE', nq['id'] + ': the pieces on the page do not match the content'))
    text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', page, flags=re.S)))
    if DASH in text:
        out.append(('DASH', 'an em dash in the text of the built page'))
    return out


# ---------------------------------------------------------------- planted errors
FLIP = {'it': 'they', 'they': 'it', 'its': 'their', 'their': 'its', 'them': 'it', 'itself': 'themselves', 'themselves': 'itself',
        'this': 'these', 'these': 'this', 'her': 'their', 'your': 'our', 'our': 'your', 'they curl': 'it curls'}
ALSO = {('subj', 'sg'): 'this', ('subj', 'pl'): 'these', ('obj', 'pl'): 'these', ('obj', 'sg'): 'this'}


def planted(D, page_path):
    runs = []       # (label, the code that has to fire, caught?)

    def run(label, code, mutate, page=None):
        E = copy.deepcopy(D)
        mutate(E)
        probs = check(E) if page is None else check_page(E, page)
        codes = code if isinstance(code, tuple) else (code,)
        runs.append((label, '/'.join(codes), any(c in codes for c, _ in probs)))

    for n, it in enumerate(D['items']):
        w = it['where']
        right = it['choices'][it['ans']]
        wrong = [j for j in range(len(it['choices'])) if j != it['ans']]
        for j in wrong:                                           # 1. the key moved to each other choice
            run('%s: key moved to "%s"' % (w, it['choices'][j]), 'KEY', lambda E, n=n, j=j: E['items'][n].update(ans=j))
        if w in FIRST:
            continue
        if w in CLEAR:                                            # 2. Clear or Not clear: a word the list does not know
            run('%s: an unlisted word in the sentence' % w, 'TAG', lambda E, n=n: E['items'][n].update(text='The gardener ' + E['items'][n]['text']))
            continue
        s = SPEC[w]
        # 3. a second choice that fits: a copy of the right one, and another form that fits where there is one
        def twin(E, n=n, j=wrong[0], f=right):
            E['items'][n]['choices'][j] = f
        run('%s: the right choice appears twice' % w, 'FIT', twin)
        if s['kind'] == 'AGREE' and s['who'] == 'thing' and (s['role'], s['num']) in ALSO and tag(right).get('verb') is None:
            f = ALSO[(s['role'], s['num'])]
            if f not in [c.lower() for c in it['choices']]:
                def also(E, n=n, j=wrong[0], f=f):
                    E['items'][n]['choices'][j] = f
                run('%s: a second choice that fits ("%s")' % (w, f), 'FIT', also)
        # 4. the right choice replaced by one that does not fit
        if s['kind'] == 'AGREE' and right.lower() in FLIP:
            bad = FLIP[right.lower()]
        elif s['kind'] == 'WHO':
            bad = {'who': 'whom', 'whom': 'who', 'which': 'who'}[right.lower()]
        else:
            bad = it['choices'][wrong[0]]
        def none(E, n=n, f=bad):
            E['items'][n]['choices'][E['items'][n]['ans']] = f
        run('%s: the right choice replaced by "%s"' % (w, bad), 'FIT', none)
        # 5. the noun taken out of the text
        head = s['head'] if s['kind'] != 'NAME' else s['cands'][0][0]
        def gone(E, n=n, head=head):
            E['items'][n]['text'] = re.sub(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(head), 'Something', E['items'][n]['text'], flags=re.I)
        run('%s: the noun "%s" taken out of the text' % (w, head), 'SPEC', gone)
        # 6. the verb after the blank changed to the other number
        if s.get('verb'):
            pairs = {'has': 'have', 'was': 'were', 'are': 'is', 'invites': 'invite', 'sees': 'see', 'studies': 'study', 'shelter': 'shelters',
                     'grow': 'grows', 'flow': 'flows', 'differ': 'differs', 'inspects': 'inspect'}
            v2 = pairs[s['verb']]
            def verb(E, n=n, v=s['verb'], v2=v2):
                t = E['items'][n]['text']; m = BLANK.search(t)
                E['items'][n]['text'] = t[:m.end()] + t[m.end():].replace(' ' + v + ' ', ' ' + v2 + ' ', 1)
            run('%s: the verb after the blank changed to "%s"' % (w, v2), 'SPEC', verb)
        # 7. who or whom: the word next to the blank changed
        if s['kind'] == 'WHO' and s['who'] == 'person':
            ctx = around(it['text'])
            if ctx[1] in PREPS:
                def noprep(E, n=n, prev=ctx[1]):
                    t = E['items'][n]['text']; m = BLANK.search(t)
                    E['items'][n]['text'] = re.sub(r'\b%s\s*$' % prev, '', t[:m.start()]) + t[m.start():].replace(BLANK.search(t).group(0), BLANK.search(t).group(0) + ' had', 1)
                run('%s: the word before the blank taken out and a verb put after it' % w, ('KEY', 'FIT'), noprep)
            else:
                def addprep(E, n=n):
                    t = E['items'][n]['text']; m = BLANK.search(t)
                    E['items'][n]['text'] = t[:m.start()] + 'with ' + t[m.start():]
                run('%s: "with" put before the blank' % w, ('KEY', 'FIT'), addprep)
    # 8. Clear or Not clear: the nouns changed
    def clear_swap(sid, old, new):
        n = [i for i, it in enumerate(D['items']) if it['where'] == 'choose ' + sid][0]
        assert old in D['items'][n]['text'], sid
        run('%s: "%s" changed to "%s"' % (sid, old, new), 'KEY', lambda E: E['items'][n].update(text=E['items'][n]['text'].replace(old, new)))
    clear_swap('skC2', 'the station', 'the trains')
    clear_swap('skC1', 'the station', 'the trains')
    clear_swap('tiK2', 'The ferry', 'The buses')
    clear_swap('tiK1', 'the tugboat', 'the boats')
    clear_swap('skC6', 'The builders', 'The bus')
    clear_swap('skC5', 'The park', 'The builders')
    # 9. tap the noun: key moved, pronoun changed, answer line changed
    for n, nq in enumerate(D['noun']):
        for j in range(len(nq['pieces'])):
            if j != nq['ans']:
                run('%s: noun moved to "%s"' % (nq['id'], nq['pieces'][j]), 'NOUN', lambda E, n=n, j=j: E['noun'][n].update(ans=j))
        flip = {'it': 'they', 'they': 'it', 'them': 'it', 'its': 'their'}[nq['pron'].lower()]
        run('%s: boxed pronoun changed to "%s"' % (nq['id'], flip), 'NOUN', lambda E, n=n, f=flip: E['noun'][n].update(pron=f))
        run('%s: the answer line keeps the pronoun' % nq['id'], 'NOUN', lambda E, n=n: E['noun'][n].update(core=E['noun'][n]['core'] + ' and ' + E['noun'][n]['pron'].lower()))
        run('%s: the answer line names another noun' % nq['id'], 'NOUN', lambda E, n=n: E['noun'][n].update(core='the gardener waits'))
    # 10. the sheet as a whole
    run('Q1 explanation names another choice', 'WHY', lambda E: E['why'].update({'practice Q1': E['why']['practice Q1'].replace('<em>It</em>', '<em>They</em>')}))
    run('Q2 explanation does not name the noun', 'WHY', lambda E: E['why'].update({'practice Q2': E['why']['practice Q2'].replace('Wind turbines', 'The machines').replace('turbine', 'machine')}))
    run('a practice question retagged as another skill', 'MIX', lambda E: E['skills'].__setitem__(0, 'Name it'))
    run('a scored skill item dropped', 'MIX', lambda E: E['skill'].pop())
    run('a prep-book subject in the copy', 'AVOID', lambda E: E.update(copy=E['copy'] + ' The octopus hides.'))
    run('an em dash in the copy', 'DASH', lambda E: E.update(copy=E['copy'] + ' one ' + DASH + ' two'))
    run('a sentence used twice', 'DUP', lambda E: E['items'][20].update(text=E['items'][5]['text']))

    def move_right(E, q, to):
        prac = [it for it in E['items'] if it['where'].startswith('practice')]
        it = prac[q - 1]; right = it['choices'][it['ans']]
        it['choices'].remove(right); it['choices'].insert(to, right); it['ans'] = to; E['key'][q - 1]['ans'] = to

    def same_letter(E):                 # Q4 and Q6 key A; move Q5 to A and Q10 to C, so the counts stay five each
        move_right(E, 5, 0); move_right(E, 10, 2)
    run('three practice answers in a row under one letter', 'ROW', same_letter)
    run('practice answers out of balance', 'BAL', lambda E: move_right(E, 6, 1))
    run('a "what to check first" item dropped', 'SPEC', lambda E: E['items'].pop(3))
    run('a practice question dropped', 'SPEC', lambda E: E['items'].pop(-5))
    run('a tap-the-noun item dropped', 'NOUN', lambda E: E['noun'].pop())
    # 11. the built page changed by hand
    if page_path:
        src = open(page_path, encoding='utf-8').read()
        tmp = os.path.join(tempfile.mkdtemp(), 'planted.html')      # outside the library folder, which publishes every file in it

        def page_run(label, old, new, count=1):
            assert old in src, label
            open(tmp, 'w', encoding='utf-8').write(src.replace(old, new, count))
            E = copy.deepcopy(D)
            runs.append((label, 'PAGE', any(c == 'PAGE' for c, _ in check_page(E, tmp))))
        k = re.search(r'var KEY = \[\{"n": 1, "ans": (\d)', src)
        page_run('page: the first practice key changed', k.group(0), k.group(0)[:-1] + str((int(k.group(1)) + 1) % 4))
        page_run('page: a quick-choice key changed', 'id="skB1" data-ans="0"', 'id="skB1" data-ans="1"')
        page_run('page: an exit key changed', 'id="exit2" data-ans="3"', 'id="exit2" data-ans="1"')
        page_run('page: a tap-the-noun key changed', 'id="skA3" data-extra="1"', 'id="skA3" data-extra="0"')
        page_run('page: an inline key changed', '<div class="lq" data-ans="1"', '<div class="lq" data-ans="3"')
        page_run('page: a quick-choice button reworded', '>themselves</button>', '>themself</button>')
        page_run('page: a tap-the-noun answer line reworded', 'data-core="the archivist copied the letters by hand"', 'data-core="the archivist copied the trunk by hand"')
    return runs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    page = args[0] if args else None
    D = load()
    probs = check(D) + (check_page(D, page) if page else [])
    print('%d multiple-choice items, %d tap-the-noun items, %d statements on record'
          % (len(D['items']), len(D['noun']), len(SPEC) + len(FIRST) + len(CLEAR) + len(NOUN_SPEC)))
    for code, msg in probs:
        print('PROBLEM [%s] %s' % (code, msg))
    print('answer check: %d problem(s)%s' % (len(probs), '' if page else ' (content only; give the built page to check it too)'))
    bad = len(probs)
    if '--planted' in sys.argv:
        if probs:
            print('planted errors skipped: fix the problems above first'); sys.exit(1)
        runs = planted(D, page)
        missed = [r for r in runs if not r[2]]
        for label, code, _ in missed:
            print('NOT CAUGHT [%s] %s' % (code, label))
        print('planted errors: %d planted, %d caught, %d missed' % (len(runs), len(runs) - len(missed), len(missed)))
        bad += len(missed)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
