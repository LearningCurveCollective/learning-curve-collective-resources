#!/usr/bin/env python3
"""Independent answer check for SAT Grammar 10: Modifiers, Parallel Structure and Comparisons.

    python3 verify_modifiers.py [built.html]            check the content (and the built page, when a path is given)
    python3 verify_modifiers.py [built.html] --planted  also plant errors and confirm that each one is caught

How it works. This file never reads an answer from the content file to decide what is right. It holds its own statement of
what each blank lines up with (SPEC, typed apart from the content) and its own taggers for the choices. An item passes only
when exactly one choice fits the statement and that choice is the one the content file keys. The statements:

    O  opening phrase (and Like / Unlike openers): the head word of the noun the opener describes. The tagger reads the noun
       phrase at the start of each choice, up to its first verb, and takes its head: the last word before any "of", "to",
       "that" and so on. In a possessive ("Earle's walk") the head is the thing owned.
    E  a describing piece right after the blank: the word each choice has to end with.
    N  the blank holds a note in parentheses: the kind of thing the noun before the blank is.
    W  Works / Does not work: the head word the gold piece describes; the tagger reads the word the piece touches.
    P  a list or a pair: only the partner items printed in the text. The tagger works out their form (-ing, plain verb, verb
       with -s, past, to + verb, noun phrase, clause) and the form of each choice.
    PL the whole list is in the choices: a choice fits when its three items share one form.
    C  a comparison: the noun on the first side and its number. The tagger reads each choice as bare, a stand-in (that of,
       those of, the one), a possessive alone, or the noun repeated. A stand-in with a possessive after it does not fit.
    F  "what would you look for first": worked out from the four choices shown.
    K  count or amount: the noun after the blank.

The tap items are checked against TAP_SPEC (the head word of the answer, and whether the sentence works as written).
"""
import collections, copy, html, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DASH = chr(8212)
BLANK = re.compile(r'_{3,}')


def norm(s):
    return s.replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')


def words(s):
    return re.findall(r"[A-Za-z][A-Za-z'\-]*", norm(s))


def low(s):
    return [w.lower() for w in words(s)]


# ---------------------------------------------------------------- tagger 1: the head of the noun phrase that opens a clause
# the first verb of each clause this file reads (a clause with none of these is reported, not guessed at)
VERBS = set('''was were is are had has have took walked flew see consider rank realized showed became belonged received contained
filled sent chose submitted discovered won comes plucks hatch lays plays makes spotted follows dropped reads gives came
could likes'''.split())
ADVERBS = {'still', 'also', 'now', 'often'}
CUT = {'of', 'for', 'to', 'in', 'on', 'across', 'that', 'by', 'from', 'with', 'at'}


def subject_head(clause):
    ws = low(clause)
    for i, w in enumerate(ws):
        if w in VERBS:
            break
    else:
        raise KeyError('no known verb in "%s"' % clause)
    np = ws[:i]
    while np and np[-1] in ADVERBS:
        np.pop()
    for j, w in enumerate(np):
        if j and w in CUT:
            np = np[:j]
            break
    if not np:
        raise KeyError('no noun before the verb in "%s"' % clause)
    return np[-1][:-2] if np[-1].endswith("'s") else np[-1]


# ---------------------------------------------------------------- tagger 2: the form of a list item
BASES = set('''brief check inspect flood replace widen plant watch stay hang swallow swell make test record arrive stretch drink dust
open water damage remove keep coat repair cut dam cook swim bike pack fill paint haul see reshape plan like ask tell'''.split())
PAST = {'made', 'told'}
ADJ = {'easy', 'spacious', 'clear', 'short'}
ADJ_ING = {'nesting', 'surrounding'}
SUBJ = {'they', 'it', 'we', 'he', 'she'}
WH = {'how', 'whether', 'where', 'because', 'when', 'why'}
FINITE = {'is', 'are', 'was', 'were', 'eroded', 'support'}
DET = {'the', 'a', 'an', 'its', 'their'}
BE = {'is', 'are', 'was', 'were', 'has', 'have'}


def form(item):
    ws = low(item)
    if not ws:
        raise KeyError('an empty list item')
    w0 = ws[0]
    if w0 == 'to' and len(ws) > 1 and ws[1] in BASES:
        return 'to'
    if w0 == 'having':
        return 'having'
    if w0 in SUBJ or w0 in WH:
        return 'clause'
    if w0 in ADJ:
        return 'adj'
    if w0.endswith('ing') and w0 not in ADJ_ING:
        return 'ing'
    if w0 in BASES:
        return 'base'
    if w0 in PAST or (w0.endswith('ed') and (w0[:-2] in BASES or w0[:-1] in BASES)):
        return 'past'
    if w0 in BE or (w0.endswith('s') and (w0[:-1] in BASES or w0[:-2] in BASES)):
        return 'vs'
    for i, w in enumerate(ws[1:], 1):
        if w in FINITE and ws[i - 1] not in DET:
            return 'clause'
        if w.endswith('ing') and w not in ADJ_ING:
            return 'np+ing'
    return 'np'


def split_list(s):
    return [x for x in re.split(r', and |, or |, ', s.strip().rstrip('.')) if x]


# ---------------------------------------------------------------- tagger 3: the second side of a comparison
def cmp_shape(choice, head):
    c = norm(choice).strip().rstrip('.').lower()
    poss = bool(re.search(r"[a-z]'s(?![a-z])|s'(?![a-z])", c))
    if c in ('that', 'those'):
        return ('stand', 'sg' if c == 'that' else 'pl', False)
    m = re.match(r'(that|those) (of|in) ', c)
    if m:
        return ('stand', 'sg' if m.group(1) == 'that' else 'pl', poss)
    if c.startswith('the one '):
        return ('stand', 'sg', poss)
    if re.match(r'(that|those)(?![a-z])', c):
        raise KeyError('cannot read the stand-in in "%s"' % choice)
    if re.search(r'(?<![a-z])%s(?![a-z])' % re.escape(head), c):
        return ('repeat', None, poss)
    return ('poss', None, True) if poss else ('bare', None, False)


def cmp_fits(shape, num):
    kind, n, poss = shape
    if kind == 'stand':
        return n == num and not poss
    if kind == 'repeat':
        return not poss
    return kind == 'poss'


# ---------------------------------------------------------------- the statements
def O(head):
    return {'k': 'O', 'head': head}


def E(head, piece):
    return {'k': 'E', 'head': head, 'piece': piece}


def N(noun, kind):
    return {'k': 'N', 'noun': noun, 'kind': kind}


def W(head):
    return {'k': 'W', 'head': head}


def P(partners, main=None):
    return {'k': 'P', 'partners': partners, 'main': main}


def C(head, num, word):
    return {'k': 'C', 'head': head, 'num': num, 'word': word}


def CW(head, num):
    return {'k': 'CW', 'head': head, 'num': num}


SPEC = {
    # opening phrases, and openers that start with Like or Unlike
    'Modifiers worked example 1': O('earle'), 'Modifiers try it 1': O('quimby'), 'Modifiers try it 2': O('reef'),
    'practice Q1': O('bridge'), 'practice Q3': O('goodall'), 'practice Q6': O('ramanujan'), 'practice Q9': O('falcons'),
    'practice Q12': O('lin'), 'practice Q20': O('ceres'), 'exit E1': O('curie'),
    'Comparisons try it 2': O('harpsichord'), 'practice Q19': O('platypus'), 'choose skD5': O('nadia'),
    # a describing piece right after the blank
    'Modifiers worked example 2': E('tomb', ', which'), 'Modifiers try it 3': E('canal', ' ('), 'practice Q7': E('gallium', ', a '),
    'practice Q14': E('kea', ' ('), 'practice Q17': E('ichthyosaur', ', which'), 'exit E2': E('cabin', ', which'),
    'Modifiers try it 4': N('river', 'river'),
    # works or does not work: the noun the gold piece describes
    'choose tiW1': W('hawk'), 'choose tiW2': W('hawk'), 'choose tiW3': W('cabin'), 'choose tiW4': W('cabin'),
    'choose skB1': W('puppy'), 'choose skB2': W('puppy'), 'choose skB3': W('captain'), 'choose skB4': W('captain'),
    'choose skB5': W('lim'), 'choose skB6': W('lim'),
    # lists and pairs: the partner items as printed
    'Parallel worked example': P(['checks', 'inspects']),
    'Parallel try it 1': P(['the length of each route', 'the height of each climb']),
    'Parallel try it 2': P(['widen', 'plant'], main='plans'),
    'Parallel try it 3': P(['the work of student volunteers']),
    'practice Q2': P(['cutting', 'damming'], main='reshape'),
    'practice Q5': P(['the slope of its bed', 'the volume of its water']),
    'practice Q8': P(['stay'], main='are'),
    'practice Q11': {'k': 'PL'},
    'practice Q13': P(['the arrival of rats']),
    'practice Q16': P(['swallow', 'swell']),
    'practice Q18': P(['to keep'], main='is'),
    'exit E3': P(['tested', 'recorded']),
    'choose skC1': P(['swimming', 'biking'], main='likes'), 'choose skC2': P(['stretch', 'drink'], main='told'),
    'choose skC3': P(['opens', 'waters']), 'choose skC4': P(['patience', 'a steady hand']),
    'choose skC5': P(['easy to reach']), 'choose skC6': P(['flooded']),
    # comparisons: the noun on the first side, its number, and the comparison word
    'Comparisons worked example': C('wingspan', 'sg', 'than'), 'Comparisons try it 1': C('rings', 'pl', 'than'),
    'practice Q4': C('gravity', 'sg', 'as'), 'practice Q10': C('winters', 'pl', 'than'), 'practice Q15': C('antlers', 'pl', 'than'),
    'exit E4': C('area', 'sg', 'than'),
    'choose skD1': C('streets', 'pl', 'than'), 'choose skD2': C('harvest', 'sg', 'than'), 'choose skD3': C('climate', 'sg', 'than'),
    'choose skD4': C('leaves', 'pl', 'than'), 'choose skD6': C('battery', 'sg', 'than'),
    'choose tiK1': CW('roads', 'pl'), 'choose tiK2': CW('roads', 'pl'), 'choose tiK3': CW('handwriting', 'sg'), 'choose tiK4': CW('handwriting', 'sg'),
    # what would you look for first
    'choose tiG1': {'k': 'F'}, 'choose tiG2': {'k': 'F'}, 'choose tiG3': {'k': 'F'}, 'choose tiG4': {'k': 'F'},
    # count or amount
    'choose tiO1': {'k': 'K', 'noun': 'visitors'}, 'choose tiO2': {'k': 'K', 'noun': 'shade'},
}
KIND_OF = {'waterway': 'river', 'span': 'bridge', 'crossing': 'bridge', 'engineer': 'person'}     # the first noun inside a note
COUNTABLE = {'visitors': 'fewer', 'shade': 'less'}
FIRST_KINDS = ['Describing phrase', 'List or pair', 'Comparison']
FIRST_NOUNS = {'ranger', 'elk', 'bridge', 'cabin'}
WORKS = ['Works', 'Does not work']
PLURAL_HEADS = {'rings', 'winters', 'antlers', 'streets', 'leaves', 'roads'}

# tap items: the head word of the answer; for an opening phrase, whether the sentence works as written
TAP_SPEC = {
    'tiM1': ('ranger', True), 'tiM2': ('ranger', False), 'tiM3': ('cabin', True), 'tiM4': ('ortiz', False),
    'skA1': ('maya', True), 'skA2': ('bread', False), 'skA3': ('grandmother', True), 'skA4': ('grandmother', False),
    'skA5': ('buses', True), 'skA6': ('students', False),
    'tiL1': None, 'tiL2': None, 'tiL3': None,          # the item that breaks the pattern: worked out from the forms
}
K_DESC, K_ODD = 'Tap what it describes', 'Tap the item that breaks the pattern'
LABS = {True: 'The check', False: 'Rewritten'}
FIXED = 'With the pattern fixed'

PRACTICE_MIX = {'Modifiers': 9, 'Parallel structure': 7, 'Comparisons': 4}
SKILL_SETS = {'A': 6, 'B': 6, 'C': 6, 'D': 6}
# subjects of the prep book's own examples and questions: none of them may appear on the sheet
AVOID = [r'lisbon', r'\btrams?\b', r'boehm', r'josephine baker', r'allergic', r'rachel carson', r'silent spring', r'pigeon', r'franco-prussian',
         r'roosevelt', r'clara wieck', r'forty-niner', r'\bpolk\b', r'sutter', r'plastic bag', r'bioluminescen', r'guerr?illa', r'fertilizer',
         r'\blizards?\b', r'publishing compan', r'\bspiders?\b', r'\bemotions?\b', r'structural engineer', r'haiku', r'\bkigo\b', r'earthquake light',
         r'\bowls?\b', r'\bparrots?\b', r'toddler', r'isadora duncan', r'martha graham', r'medusa', r'\bpythons?\b', r'\btesla\b', r'\bjoule\b',
         r'\bedison\b', r'antarctic', r'ciliate', r'richard owen', r'\bdarwin\b', r'summer pasture', r'\btibet', r'\bnomads?\b', r'melanie klein',
         r'zircon', r'\bdiamonds?\b']


# ---------------------------------------------------------------- does a choice fit a statement?
def first_kind(text):
    choices = [c.strip() for c in text.split(':', 1)[1].split(' / ')]
    if len(choices) != 4:
        raise KeyError('expected four choices in "%s"' % text)
    if any(re.match(r'(that|those) of', c.lower()) for c in choices):
        return 2
    shared = [set(w[:-2] if w.endswith("'s") else w for w in low(c)) & FIRST_NOUNS for c in choices]
    if all(len(s) >= 2 for s in shared) and all(s == shared[0] for s in shared):
        return 0
    return 1


def fits(spec, text, choice):
    """True when the choice fits the statement. Raises KeyError when the tagger cannot read the choice."""
    k = spec['k']
    if k == 'O':
        return subject_head(choice) == spec['head']
    if k == 'E':
        ws = low(choice)
        return bool(ws) and ws[-1] == spec['head']
    if k == 'N':
        for w in low(choice):
            if w in KIND_OF:
                return KIND_OF[w] == spec['kind']
        raise KeyError('no known noun in the note "%s"' % choice)
    if k == 'P':
        return form(choice) == spec['need']
    if k == 'PL':
        items = split_list(choice)
        if len(items) != 3:
            raise KeyError('expected three items in "%s"' % choice)
        forms = [form(x) for x in items]
        return len(set(forms)) == 1 and forms[0] not in ('clause', 'np+ing')
    if k == 'C':
        return cmp_fits(cmp_shape(choice, spec['head']), spec['num'])
    raise KeyError('no rule for a statement of kind ' + k)


def computed_answer(spec, text, choices):
    """For the items whose answer is worked out from the sentence alone: the index of the right button."""
    k = spec['k']
    if k == 'F':
        return first_kind(text), FIRST_KINDS
    if k == 'W':
        m = re.search(r', which |, a (?=\w)| \(', text)
        if not m:
            raise KeyError('no describing piece found')
        return (0 if low(text[:m.start()])[-1] == spec['head'] else 1), WORKS
    if k == 'CW':
        if ' than ' not in text:
            raise KeyError('no "than" in the sentence')
        left, right = text.split(' than ', 1)
        if spec['head'] not in low(left):
            raise KeyError('"%s" is not on the first side of the comparison' % spec['head'])
        return (0 if cmp_fits(cmp_shape(right, spec['head']), spec['num']) else 1), WORKS
    if k == 'K':
        m = BLANK.search(text)
        after = low(text[m.end():]) if m else []
        if not after or after[0] != spec['noun']:
            raise KeyError('the word after the blank is not "%s"' % spec['noun'])
        want = COUNTABLE[spec['noun']]
        return choices.index(want), sorted(choices)
    return None


def prepare(spec, w, text, out):
    """Checks a statement against the text and fills in what the taggers derive. False when the item cannot be checked."""
    k = spec['k']
    m = BLANK.search(text)
    if k in ('O', 'E', 'N', 'P', 'C') and not m:
        out.append(('TEXT', '%s: no blank in the text' % w)); return False
    if k == 'O' and not re.search(r',\s*$', text[:m.start()]):
        out.append(('TEXT', '%s: the blank does not come right after a comma' % w)); return False
    if k == 'E' and not text[m.end():].startswith(spec['piece']):
        out.append(('TEXT', '%s: no describing piece ("%s") right after the blank' % (w, spec['piece'].strip()))); return False
    if k == 'N':
        before = low(text[:m.start()])
        if not before or before[-1] != spec['noun']:
            out.append(('TEXT', '%s: the word before the blank is not "%s"' % (w, spec['noun']))); return False
    if k == 'P':
        before = norm(text[:m.start()])
        forms = set()
        for part in spec['partners']:
            if not re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(part), norm(text)):
                out.append(('PARTNER', '%s: the partner "%s" is not printed in the text' % (w, part))); return False
            forms.add(form(part))
        if len(forms) != 1:
            out.append(('PARTNER', '%s: the partners do not share one form (%s)' % (w, ', '.join(sorted(forms))))); return False
        spec['need'] = forms.pop()
        first = low(spec['partners'][0])[0]
        spec['shared_to'] = spec['need'] == 'base' and re.search(r'(?<![A-Za-z])to %s(?![A-Za-z])' % re.escape(first), before) is not None
    if k == 'C':
        before = low(text[:m.start()])
        if spec['head'] not in before or spec['word'] not in before[before.index(spec['head']):]:
            out.append(('TEXT', '%s: "%s" and then "%s" are not both printed before the blank' % (w, spec['head'], spec['word']))); return False
        if (spec['head'] in PLURAL_HEADS) != (spec['num'] == 'pl'):
            out.append(('SPEC', '%s: the number on record for "%s" looks off' % (w, spec['head']))); return False
        for verb, num in (('is', 'sg'), ('are', 'pl'), ('was', 'sg')):
            if verb in before[before.index(spec['head']):] and num != spec['num']:
                out.append(('TEXT', '%s: the verb "%s" does not agree with the number on record for "%s"' % (w, verb, spec['head']))); return False
    return True


def keyword(spec, choice):
    """A word the explanation has to mention."""
    k = spec['k']
    if k in ('O', 'E'):
        return [spec['head']]
    if k == 'N':
        return [spec['noun']]
    if k == 'P':
        ws = low(choice)
        return [ws[1] if ws[0] == 'to' and len(ws) > 1 else ws[0]] if form(choice) != 'np' else [low(choice)[1]]
    if k == 'PL':
        return [low(x)[0] for x in split_list(choice)]
    if k == 'C':
        c = norm(choice).strip().rstrip('.').lower()
        return [' '.join(c.split()[:2])] if cmp_shape(choice, spec['head'])[0] == 'stand' else [c]
    return []


# ---------------------------------------------------------------- load the content
def load():
    import lib, content_modifiers as CM
    tabs, key = CM.build_tabs()
    rows = CM.practice_questions()
    copy_text = html.unescape(re.sub(r'<[^>]+>', ' ', ' '.join(tabs.values())))
    why = {'practice Q%d' % (i + 1): lib.plain(r[5]) for i, r in enumerate(rows)}
    for n, txt in re.findall(r'id="exit(\d+)" data-ans="\d+" data-why="([^"]*)"', tabs['exit']):
        why['exit E' + n] = lib.plain(html.unescape(html.unescape(txt)))
    return {'items': copy.deepcopy(lib.ITEMS), 'skill': copy.deepcopy(lib.SKILL), 'tap': copy.deepcopy(CM.TAPQ),
            'why': why, 'skills': [r[3] for r in rows], 'key': key, 'order': CM.SKILL_ORDER, 'copy': copy_text, 'file': CM.FILE}


# ---------------------------------------------------------------- the check
def check_tap(tq, out):
    sid = tq['id']
    if sid not in TAP_SPEC:
        out.append(('SPEC', '%s: a tap item with no statement on record' % sid)); return
    pieces, ans, sentence = tq['pieces'], tq['ans'], norm(tq['sentence'])
    if not (0 <= ans < len(pieces)):
        out.append(('TAP', '%s: the key points outside the pieces' % sid)); return
    if TAP_SPEC[sid] is None:                      # the item that breaks the pattern
        if tq['kind'] != K_ODD or tq['lab'] != FIXED:
            out.append(('TAP', '%s: the kind or the label is not the one for a list item' % sid)); return
        forms = [form(x) for x in pieces]
        odd = [i for i, f in enumerate(forms) if forms.count(f) == 1]
        if len(pieces) != 3 or len(odd) != 1:
            out.append(('TAP', '%s: the three items do not have exactly one that differs (%s)' % (sid, ', '.join(forms)))); return
        if odd[0] != ans:
            out.append(('TAP', '%s: the forms say piece %d breaks the pattern, the key says piece %d' % (sid, odd[0] + 1, ans + 1))); return
        lead = sentence[:sentence.index(norm(pieces[0]))]
        core = norm(tq['core'])
        if not core.startswith(lead):
            out.append(('TAP', '%s: the fixed sentence does not start with the same lead-in' % sid)); return
        fixed = split_list(core[len(lead):])
        want = forms[(odd[0] + 1) % 3]
        if len(fixed) != 3 or any(form(x) != want for x in fixed):
            out.append(('TAP', '%s: the fixed sentence does not have three items of one form' % sid))
        return
    head, works = TAP_SPEC[sid]
    if tq['kind'] != K_DESC:
        out.append(('TAP', '%s: the kind is not the one for an opening phrase' % sid)); return

    def has(piece):
        return head in [x[:-2] if x.endswith("'s") else x for x in low(piece)]
    hits = [i for i, x in enumerate(pieces) if has(x)]
    if hits != [ans]:
        out.append(('TAP', '%s: the piece that names "%s" is %s, the key says piece %d' % (sid, head, hits or 'missing', ans + 1))); return
    if ',' not in sentence:
        out.append(('TAP', '%s: no comma after the opening phrase' % sid)); return
    opener, rest = sentence.split(',', 1)
    try:
        after = subject_head(rest)
    except KeyError as e:
        out.append(('TAG', '%s: %s' % (sid, e))); return
    possessive_only = has(pieces[ans]) and norm(pieces[ans]).rstrip().endswith("'s")
    calc = after == head and not possessive_only
    if calc != works:
        out.append(('TAP', '%s: the noun after the comma is "%s", so the sentence %s; the record says it %s'
                    % (sid, after, 'works' if calc else 'does not work', 'works' if works else 'does not work'))); return
    if tq['lab'] != LABS[works]:
        out.append(('TAP', '%s: the label under the sentence is "%s"; it should be "%s"' % (sid, tq['lab'], LABS[works]))); return
    core = norm(tq['core'])
    if works:
        if head not in low(core):
            out.append(('TAP', '%s: the check line does not name "%s"' % (sid, head)))
    else:
        if not core.startswith(opener + ',') or subject_head(core.split(',', 1)[1]) != head:
            out.append(('TAP', '%s: the rewritten sentence does not put "%s" right after the opening phrase' % (sid, head)))


def check(D):
    out = []
    seen = {}
    spec_all = copy.deepcopy(SPEC)
    for it in D['items']:
        w, text, choices, ans = it['where'], it['text'], it['choices'], it['ans']
        if text in seen:
            out.append(('DUP', '%s: uses the same sentence as %s' % (w, seen[text])))
        seen[text] = w
        if w not in spec_all:
            out.append(('SPEC', '%s: no statement on record' % w)); continue
        spec = spec_all[w]
        if len(set(choices)) != len(choices) or not (0 <= ans < len(choices)):
            out.append(('KEY', '%s: two choices are the same, or the key points outside them' % w)); continue
        if w.startswith(('practice', 'exit')) or not w.startswith('choose'):
            if len(choices) != 4:
                out.append(('KEY', '%s: expected four choices' % w)); continue
        try:
            calc = computed_answer(spec, text, choices)
            if calc is not None:
                idx, labels = calc
                if spec['k'] != 'K' and choices != labels:
                    out.append(('KEY', '%s: the buttons are not %s' % (w, ' / '.join(labels))))
                elif idx != ans:
                    out.append(('KEY', '%s: the sentence says "%s", the key says "%s"' % (w, choices[idx], choices[ans])))
                continue
            if not prepare(spec, w, text, out):
                continue
            ok = [i for i, c in enumerate(choices) if fits(spec, text, c)]
            if spec['k'] == 'P':
                forms = [form(c) for c in choices]
                other = 'to' if spec['shared_to'] else ('base' if spec['need'] == 'to' else None)
                if other and other in forms:
                    out.append(('TWO', '%s: "%s" could also be defended, because "to" may be left out or repeated' % (w, choices[forms.index(other)])))
                    continue
                if spec['main']:
                    mf = 'be' if spec['main'] in BE else form(spec['main'])
                    clash = [c for i, c in enumerate(choices) if i not in ok and forms[i] == mf]
                    if clash and mf != spec['need']:
                        out.append(('TWO', '%s: "%s" has the form of the main verb "%s" and could be read as a second verb for the subject' % (w, clash[0], spec['main'])))
                        continue
        except KeyError as e:
            out.append(('TAG', '%s: %s' % (w, e.args[0]))); continue
        if len(ok) == 0:
            out.append(('NONE', '%s: no choice fits the statement on record' % w))
        elif len(ok) > 1:
            out.append(('TWO', '%s: more than one choice fits (%s)' % (w, ' | '.join(choices[i] for i in ok))))
        elif ok[0] != ans:
            out.append(('KEY', '%s: the statement points to "%s", the key says "%s"' % (w, choices[ok[0]], choices[ans])))
        elif w in D['why']:
            miss = [kw for kw in keyword(spec, choices[ans]) if kw not in norm(D['why'][w]).lower()]
            if miss:
                out.append(('WHY', '%s: the explanation does not mention "%s"' % (w, miss[0])))
    have = set(it['where'] for it in D['items'])
    for w in SPEC:
        if w not in have:
            out.append(('SPEC', '%s: a statement on record with no item on the sheet' % w))
    # pairs of Works / Does not work items share a head and split one each way
    by_where = {it['where']: it for it in D['items']}
    for a, b in (('tiW1', 'tiW2'), ('tiW3', 'tiW4'), ('skB1', 'skB2'), ('skB3', 'skB4'), ('skB5', 'skB6'), ('tiK1', 'tiK2'), ('tiK3', 'tiK4')):
        ia, ib = by_where.get('choose ' + a), by_where.get('choose ' + b)
        if ia and ib and ia['ans'] == ib['ans']:
            out.append(('PAIR', 'choose %s: this item and %s are a pair, so one works and one does not' % (a, b)))
    # tap items
    tapped = set()
    for tq in D['tap']:
        tapped.add(tq['id'])
        try:
            check_tap(tq, out)
        except KeyError as e:
            out.append(('TAG', '%s: %s' % (tq['id'], e.args[0])))
    for sid in TAP_SPEC:
        if sid not in tapped:
            out.append(('SPEC', '%s: a tap statement on record with no item on the sheet' % sid))
    setA = [tq for tq in D['tap'] if tq['id'].startswith('skA')]
    if sum(1 for tq in setA if tq['lab'] == LABS[True]) != 3 or len(setA) != 6:
        out.append(('SETA', 'Set A: the sheet says three of the six sentences work as written'))
    # Skill Practice: four sets of six
    sets = collections.Counter(s['id'][2] for s in D['skill'])
    if dict(sets) != SKILL_SETS:
        out.append(('SKILL', 'Skill Practice is not four sets of six (%s)' % dict(sets)))
    # the practice section: mix, balance, runs
    mix = collections.Counter(D['skills'])
    if dict(mix) != PRACTICE_MIX:
        out.append(('MIX', 'the practice mix is %s, not %s' % (dict(mix), PRACTICE_MIX)))
    letters = [k['ans'] for k in D['key']]
    if sorted(collections.Counter(letters).values()) != [5, 5, 5, 5]:
        out.append(('BAL', 'the practice answers are not five of each letter'))
    if any(letters[i] == letters[i + 1] == letters[i + 2] for i in range(len(letters) - 2)):
        out.append(('ROW', 'three practice answers in a row share a letter'))
    if [k['skill'] for k in D['key']] != D['skills'] or set(D['skills']) - set(D['order']):
        out.append(('MIX', 'the skills in the key do not match the questions'))
    lowcopy = norm(D['copy']).lower()
    for pat in AVOID:
        m = re.search(pat, lowcopy)
        if m:
            out.append(('AVOID', 'the sheet uses "%s", a subject from the prep book\'s own examples' % m.group(0)))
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
                if [norm(b) for b in btns] != [norm(c) for c in it['choices']]:
                    out.append(('PAGE', sid + ': the buttons on the page are not the choices in the content'))
        elif w.startswith('exit E'):
            n = w[6:]
            m = re.search(r'id="exit%s" data-ans="(\d+)"' % n, page)
            if not m or int(m.group(1)) != it['ans']:
                out.append(('PAGE', 'exit %s: the key on the page does not match the content' % n))
    inline = [it['ans'] for it in D['items'] if not it['where'].startswith(('practice', 'exit', 'choose'))]
    if [int(x) for x in re.findall(r'<div class="lq" data-ans="(\d+)"', page)] != inline:
        out.append(('PAGE', 'the inline questions on the page do not match the content'))
    for tq in D['tap']:
        m = re.search(r'<div class="sk lift modq" id="%s" data-extra="(\d+)" data-core="([^"]*)" data-why="[^"]*" data-lab="([^"]*)"' % tq['id'], page)
        if not m or int(m.group(1)) != tq['ans'] or norm(html.unescape(html.unescape(m.group(2)))) != norm(tq['core']) or html.unescape(m.group(3)) != tq['lab']:
            out.append(('PAGE', tq['id'] + ': the key, the line under the sentence or its label does not match the content'))
        else:
            block = page[m.start():page.index('<div class="lift-left">', m.start())]
            segs = [norm(html.unescape(re.sub(r'<[^>]+>', '', s))) for s in re.findall(r'<span role="button" tabindex="0" class="lift-seg"[^>]*>(.*?)</span>', block)]
            if segs != [norm(x) for x in tq['pieces']]:
                out.append(('PAGE', tq['id'] + ': the pieces on the page do not match the content'))
    if page.count('0 of 24') != 2 or len(re.findall(r'class="sk [^"]*" id="sk[A-D]\d"', page)) != 24:
        out.append(('PAGE', 'Skill Practice on the page is not 24 items with a "0 of 24" readout'))
    text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', page, flags=re.S)))
    if DASH in text:
        out.append(('DASH', 'an em dash in the text of the built page'))
    return out


# ---------------------------------------------------------------- planted errors
def planted(D, page_path):
    runs = []       # (label, caught?)

    def run(label, mutate, tag=None):
        Ex = copy.deepcopy(D)
        mutate(Ex)
        probs = check(Ex)
        runs.append((label, any((tag is None or tag in msg or tag == code) for code, msg in probs)))

    def item(Ex, w):
        return next(it for it in Ex['items'] if it['where'] == w)

    for it in D['items']:
        w, spec, n, ans = it['where'], SPEC[it['where']], len(it['choices']), it['ans']
        k = spec['k']
        # 1. the key moved to each other choice
        for j in range(n):
            if j != ans:
                run('%s: key moved to choice %d' % (w, j + 1), lambda Ex, w=w, j=j: item(Ex, w).__setitem__('ans', j), w)
        # 2. the right choice swapped with a wrong one, key left alone
        j = (ans + 1) % n

        def swap(Ex, w=w, j=j, ans=ans):
            c = item(Ex, w)['choices']
            c[ans], c[j] = c[j], c[ans]
        run('%s: the right choice and another one changed places' % w, swap, w)
        right = it['choices'][ans]
        if k == 'O':
            head = spec['head']

            def poss(Ex, w=w, ans=ans, head=head):
                c = item(Ex, w)['choices']
                c[ans] = re.sub(r'(?i)(%s)(?![a-z])' % re.escape(head), r"\1's work", norm(c[ans]), count=1)
            run('%s: the right choice now starts with a possessive' % w, poss, w)
            run('%s: a second choice now starts with the right noun' % w,
                lambda Ex, w=w, j=j, right=right: item(Ex, w)['choices'].__setitem__(j, right.rstrip('.') + ', too.'), w)
            run('%s: the blank no longer follows a comma' % w,
                lambda Ex, w=w: item(Ex, w).__setitem__('text', re.sub(r',\s*(_{3,})', r' \1', item(Ex, w)['text'])), w)
        if k == 'E':
            run('%s: the right choice no longer ends with its noun' % w,
                lambda Ex, w=w, ans=ans: item(Ex, w)['choices'].__setitem__(ans, item(Ex, w)['choices'][ans] + ' nearby'), w)
            run('%s: a second choice now ends with the right noun' % w,
                lambda Ex, w=w, j=j, head=spec['head']: item(Ex, w)['choices'].__setitem__(j, item(Ex, w)['choices'][j] + ' and the ' + head), w)
            run('%s: the describing piece after the blank removed' % w,
                lambda Ex, w=w, piece=spec['piece']: item(Ex, w).__setitem__('text', item(Ex, w)['text'].replace('_' + piece, '_ and', 1)), w)
        if k == 'N':
            run('%s: the noun before the blank changed' % w,
                lambda Ex, w=w: item(Ex, w).__setitem__('text', item(Ex, w)['text'].replace('River', 'Bridge')), w)
        if k == 'P':
            first = spec['partners'][0]
            run('%s: a partner item reworded in the text' % w,
                lambda Ex, w=w, first=first: item(Ex, w).__setitem__('text', item(Ex, w)['text'].replace(first, 'zzz ' + first.split(' ', 1)[-1] if ' ' in first else 'zzz', 1)), w)
            run('%s: the right choice changed to another form' % w,
                lambda Ex, w=w, ans=ans: item(Ex, w)['choices'].__setitem__(ans, 'having ' + item(Ex, w)['choices'][ans]), w)
            if form(right) == 'base':
                run('%s: a choice with "to" added beside the plain verb' % w,
                    lambda Ex, w=w, j=j, right=right: item(Ex, w)['choices'].__setitem__(j, 'to ' + right), w)
            if form(right) == 'to':
                run('%s: a plain-verb choice added beside the "to" form' % w,
                    lambda Ex, w=w, j=j, right=right: item(Ex, w)['choices'].__setitem__(j, right[3:]), w)
            if spec['main'] and spec['main'] not in BE and form(spec['main']) != form(right):
                mf = form(spec['main'])
                base = low(right)[-1] if form(right) == 'to' else low(right)[0]
                stem = next((b for b in BASES if base.startswith(b[:3]) and (base.startswith(b) or b.startswith(base[:len(b) - 1]))), None)
                if stem:
                    alt = {'vs': stem + 's', 'base': stem, 'past': stem + 'ed'}.get(mf)
                    if alt and form(alt) == mf:
                        run('%s: a wrong choice given the form of the main verb' % w,
                            lambda Ex, w=w, j=j, alt=alt: item(Ex, w)['choices'].__setitem__(j, alt), w)
        if k == 'PL':
            run('%s: the last item of the right choice changed form' % w,
                lambda Ex, w=w, ans=ans: item(Ex, w)['choices'].__setitem__(ans, item(Ex, w)['choices'][ans].replace(', and coats', ', and coating')), w)
            run('%s: a second choice made parallel' % w,
                lambda Ex, w=w, j=j, right=right: item(Ex, w)['choices'].__setitem__(j, right.replace('a sealant', 'a clear sealant')), w)
        if k == 'C':
            head = spec['head']
            run('%s: the noun on the first side reworded' % w,
                lambda Ex, w=w, head=head: item(Ex, w).__setitem__('text', re.sub(r'(?i)(?<![a-z])%s(?![a-z])' % head, 'zzz', item(Ex, w)['text'])), w)
            for jj, c in enumerate(it['choices']):
                if jj != ans and cmp_shape(c, head)[0] == 'bare':
                    run('%s: a bare choice turned into a possessive alone' % w,
                        lambda Ex, w=w, jj=jj, c=c: item(Ex, w)['choices'].__setitem__(jj, c.rstrip('.') + "'s."), w)
                    break
            if cmp_shape(right, head)[0] == 'stand' and low(right)[0] in ('that', 'those'):
                flip = {'that': 'those', 'those': 'that'}[low(right)[0]]
                run('%s: that and those traded in the right choice' % w,
                    lambda Ex, w=w, ans=ans, flip=flip, right=right: item(Ex, w)['choices'].__setitem__(ans, flip + right[len(low(right)[0]):]), w)
                run('%s: a possessive added after the stand-in in the right choice' % w,
                    lambda Ex, w=w, ans=ans, right=right: item(Ex, w)['choices'].__setitem__(ans, right.rstrip('.') + "'s."), w)
        if k == 'W':
            m = re.search(r', which |, a (?=\w)| \(', it['text'])

            def retouch(Ex, w=w, cut=m.start(), works=(ans == 0), head=spec['head']):
                t = item(Ex, w)['text']
                item(Ex, w)['text'] = (t[:cut] + ' by the road' + t[cut:]) if works else (t[:cut] + ' and the ' + head + t[cut:])
            run('%s: the word the piece touches changed' % w, retouch, w)
        if k == 'CW':
            def other_side(Ex, w=w, works=(ans == 0)):
                t = item(Ex, w)['text']
                left, right_ = t.split(' than ', 1)
                item(Ex, w)['text'] = left + ' than ' + ('the old barn.' if works else right_.rstrip('.') + "'s.")
            run('%s: the second side of the comparison changed' % w, other_side, w)
        if k == 'K':
            run('%s: the noun after the blank changed' % w,
                lambda Ex, w=w, noun=spec['noun']: item(Ex, w).__setitem__('text', item(Ex, w)['text'].replace(noun, 'things')), w)
        if w in D['why']:
            run('%s: the explanation blanked' % w, lambda Ex, w=w: Ex['why'].__setitem__(w, 'See the rule.'), w)

    def tapitem(Ex, sid):
        return next(t for t in Ex['tap'] if t['id'] == sid)
    for tq in D['tap']:
        sid = tq['id']
        for j in range(len(tq['pieces'])):
            if j != tq['ans']:
                run('%s: tap key moved to piece %d' % (sid, j + 1), lambda Ex, sid=sid, j=j: tapitem(Ex, sid).__setitem__('ans', j), sid)
        if TAP_SPEC[sid] is None:
            run('%s: the fixed sentence left unfixed' % sid,
                lambda Ex, sid=sid: tapitem(Ex, sid).__setitem__('core', tapitem(Ex, sid)['sentence']), sid)
            run('%s: the odd item made to match' % sid,
                lambda Ex, sid=sid: tapitem(Ex, sid)['pieces'].__setitem__(tapitem(Ex, sid)['ans'], tapitem(Ex, sid)['pieces'][(tapitem(Ex, sid)['ans'] + 1) % 3]), sid)
        else:
            head, works = TAP_SPEC[sid]
            run('%s: the label under the sentence switched' % sid,
                lambda Ex, sid=sid, works=works: tapitem(Ex, sid).__setitem__('lab', LABS[not works]), sid)
            run('%s: a second piece now names the noun' % sid,
                lambda Ex, sid=sid, head=head: tapitem(Ex, sid)['pieces'].__setitem__((tapitem(Ex, sid)['ans'] + 1) % len(tapitem(Ex, sid)['pieces']), 'near the ' + head), sid)
            if works:
                run('%s: the check line no longer names the noun' % sid, lambda Ex, sid=sid: tapitem(Ex, sid).__setitem__('core', 'It was done at dawn.'), sid)
            else:
                run('%s: the rewritten sentence left as it was' % sid, lambda Ex, sid=sid: tapitem(Ex, sid).__setitem__('core', tapitem(Ex, sid)['sentence']), sid)
    # the sheet as a whole
    run('a tap item dropped', lambda Ex: Ex['tap'].pop(), 'SPEC')
    run('a multiple-choice item dropped', lambda Ex: Ex['items'].pop(5), 'SPEC')
    run('a sentence used twice', lambda Ex: Ex['items'][1].__setitem__('text', Ex['items'][0]['text']), 'DUP')
    run('a skill item dropped', lambda Ex: Ex['skill'].pop(), 'SKILL')
    run('a practice question moved to another skill', lambda Ex: Ex['skills'].__setitem__(0, 'Comparisons'), 'MIX')

    def unbalance(Ex):
        Ex['key'][0]['ans'] = (Ex['key'][0]['ans'] + 1) % 4
    run('practice answers out of balance', unbalance, 'BAL')

    def row(Ex):
        Ex['key'][1]['ans'] = Ex['key'][2]['ans'] = Ex['key'][0]['ans']
    run('three practice answers in a row under one letter', row, 'ROW')
    run('a subject from the prep book in the copy', lambda Ex: Ex.__setitem__('copy', Ex['copy'] + ' The owl listened.'), 'AVOID')
    run('an em dash in the copy', lambda Ex: Ex.__setitem__('copy', Ex['copy'] + ' one ' + DASH + ' two'), 'DASH')
    run('Set A no longer three and three', lambda Ex: tapitem(Ex, 'skA1').__setitem__('lab', LABS[False]), 'SETA')
    # the built page changed by hand
    if page_path:
        src = open(page_path, encoding='utf-8').read()
        tmp = os.path.join(tempfile.mkdtemp(), 'planted.html')      # outside the library folder, which publishes every file in it

        def page_run(label, old, new, count=1):
            assert old in src, label
            open(tmp, 'w', encoding='utf-8').write(src.replace(old, new, count))
            runs.append((label, any(c in ('PAGE', 'DASH') for c, _ in check_page(copy.deepcopy(D), tmp))))
        k = re.search(r'var KEY = \[\{"n": 1, "ans": (\d)', src)
        page_run('page: the first practice key changed', k.group(0), k.group(0)[:-1] + str((int(k.group(1)) + 1) % 4))
        page_run('page: a quick-choice key changed', 'id="skB1" data-ans="1"', 'id="skB1" data-ans="0"')
        page_run('page: an exit key changed', 'id="exit2" data-ans="0"', 'id="exit2" data-ans="1"')
        page_run('page: a tap key changed', 'id="skA2" data-extra="2"', 'id="skA2" data-extra="0"')
        page_run('page: an inline key changed', '<div class="lq" data-ans="2"', '<div class="lq" data-ans="3"')
        page_run('page: a quick-choice button reworded', '>Does not work</button>', '>Works</button>')
        page_run('page: a tap answer line reworded', 'data-core="Maya was running to catch the bus."', 'data-core="Maya was running."')
        page_run('page: a tap label changed', 'data-lab="Rewritten"', 'data-lab="The check"')
        page_run('page: a tap piece reworded', '>the bread</span>', '>the loaf</span>')
        page_run('page: a skill item removed', 'class="sk jumpq chooseq" id="skD6"', 'class="sk jumpq chooseq" id="xxD6"')
        page_run('page: an em dash added', '<p class="lq-stem">', '<p class="lq-stem">' + DASH + ' ')
    return runs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    page = args[0] if args else None
    D = load()
    probs = check(D) + (check_page(D, page) if page else [])
    print('%d multiple-choice items, %d tap items, %d statements on record' % (len(D['items']), len(D['tap']), len(SPEC) + len(TAP_SPEC)))
    for code, msg in probs:
        print('PROBLEM [%s] %s' % (code, msg))
    print('answer check: %d problem(s)%s' % (len(probs), '' if page else ' (content only; give the built page to check it too)'))
    bad = len(probs)
    if '--planted' in sys.argv:
        if probs:
            print('planted errors skipped: fix the problems above first'); sys.exit(1)
        runs = planted(D, page)
        missed = [r for r in runs if not r[1]]
        for label, _ in missed:
            print('NOT CAUGHT %s' % label)
        print('planted errors: %d planted, %d caught, %d missed' % (len(runs), len(runs) - len(missed), len(missed)))
        bad += len(missed)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
