#!/usr/bin/env python3
"""Answer-key check for SAT Grammar 6: Apostrophes.

    python3 verify_apostrophes.py apostrophes_items.json [../../test-prep/sat/SAT-Grammar-6-Apostrophes.html]

content_apostrophes.py gives every item its key. This file holds a second analysis of every item, written
separately: what each word in the blank is (a plain plural, an owner, a contraction, a pronoun), how many
owners there are, and which words in the sentence say so. The checker forms the answer from that analysis
with its own rules and compares it with the key. It also reads every other choice and names why it does not
fit; a choice that differs from the answer only in one owner against several is accepted only when the
analysis names a clue and the clue is in the sentence.

With the built sheet as a second argument it also checks that the page carries the same keys, that each
walkthrough ends on the keyed answer, and that every word with an apostrophe on the page is on the reviewed list
(apostrophes_reviewed_words.txt).
"""
import html as htmllib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IRREG = {'child': 'children', 'woman': 'women', 'man': 'men', 'person': 'people'}
ALLOW_SS = ('class', 'bus', 'boss', 'business', 'Dickens')     # one owner whose own word ends in s: class's


def plural(n):
    if n in IRREG:
        return IRREG[n]
    if re.search(r'(s|x|z|ch|sh)$', n):
        return n + 'es'
    if re.search(r'[^aeiou]y$', n):
        return n[:-1] + 'ies'
    return n + 's'


def possessive(word, is_plural):
    return word + ("'" if is_plural and word.endswith('s') else "'s")


def leaf_of(word, is_plural):
    return (2 if is_plural else 0) + (1 if word.endswith('s') else 0)


class N:
    """A noun in the blank: its base form, sg or pl, whether it owns the next noun, and the words that settle sg or pl."""
    def __init__(self, lemma, num, owner, clue=None):
        self.lemma, self.num, self.owner, self.clue = lemma, num, owner, clue

    def forms(self):
        pl = plural(self.lemma)
        return {('plain', 'sg'): self.lemma, ('plain', 'pl'): pl, ('poss', 'sg'): possessive(self.lemma, False), ('poss', 'pl'): possessive(pl, True)}

    def want(self):
        return ('poss' if self.owner else 'plain', self.num)

    def form(self):
        return self.forms()[self.want()]

    def judge(self, tok):
        """'same', 'no' (cannot be right), or 'number' (right kind of word, other number)."""
        kinds = [k for k, v in self.forms().items() if v == tok]
        if not kinds:
            return 'no'
        if self.want() in kinds:
            return 'same'
        return 'number' if any(k[0] == self.want()[0] for k in kinds) else 'no'


class C(N):
    """One noun with 's standing for is or has."""
    def __init__(self, lemma, verb):
        N.__init__(self, lemma, 'sg', False)
        self.verb = verb

    def form(self):
        return self.lemma + "'s"

    def judge(self, tok):
        return 'same' if tok == self.form() else 'no'


PRON = {'its': ('it', 'poss'), "it's": ('it', 'contr'), 'their': ('they', 'poss'), "they're": ('they', 'contr'), 'there': ('there', 'place'),
        "there's": ('there', 'contr'), 'whose': ('who', 'poss'), "who's": ('who', 'contr'), 'who': ('who', 'plain'), 'whom': ('who', 'plain'),
        'your': ('you', 'poss'), "you're": ('you', 'contr'), "she's": ('she', 'contr')}


class P:
    """A pronoun in the blank: it / they / who / you / there / she, its role, and the noun it stands for (the clue for it against they)."""
    def __init__(self, base, role, ant=None):
        self.base, self.role, self.clue = base, role, ant

    def form(self):
        got = [w for w, v in PRON.items() if v == (self.base, self.role)]
        assert len(got) == 1, (self.base, self.role)
        return got[0]

    def judge(self, tok):
        if tok not in PRON:
            return 'no'
        base, role = PRON[tok]
        if (base, role) == (self.base, self.role):
            return 'same'
        return 'number' if role == self.role and {base, self.base} == {'it', 'they'} else 'no'


class Item:
    def __init__(self, *slots, tail='', cap=False):
        self.slots, self.tail, self.cap = slots, tail, cap

    def expected(self):
        s = ' '.join(x.form() for x in self.slots) + self.tail
        return s[0].upper() + s[1:] if self.cap else s


class T:
    """A walk-the-tree item or an explorer word: the owner's base form and sg or pl."""
    def __init__(self, lemma, num):
        self.lemma, self.num = lemma, num

    def owner(self):
        return plural(self.lemma) if self.num == 'pl' else self.lemma

    def leaf(self):
        return leaf_of(self.owner(), self.num == 'pl')

    def word(self):
        return possessive(self.owner(), self.num == 'pl')


class Spot:
    """Find the extra apostrophe: the right analysis of each gold word, in order."""
    def __init__(self, *slots):
        self.slots = slots


class Owns:
    """Plural or possessive? Is the gold word an owner."""
    def __init__(self, word, owner):
        self.word, self.owner = word, owner


class Which:
    """Which word gets an apostrophe? Is each gold word an owner."""
    def __init__(self, w1, o1, w2, o2):
        self.words, self.owners = (w1, w2), (o1, o2)


def owner(lemma, num, clue=None):
    return N(lemma, num, True, clue)


def plain(lemma, num='pl', clue=None):
    return N(lemma, num, False, clue)


# ---------------------------------------------------------------------- the second analysis
SPEC = {
    'spot tiG1': Spot(P('it', 'contr'), owner('bakery', 'sg'), plain('baker')),
    'Plural worked example': Item(plain('volunteer')),
    'Plural try it 1': Item(owner('biologist', 'sg')),
    'Plural try it 2': Item(plain('artifact')),
    'Plural try it 3': Item(C('novel', 'has')),
    'choose tiP1': Owns('gardeners', True),
    'choose tiP2': Owns('gardeners', False),
    'choose tiP3': Owns('rivers', False),
    'choose tiP4': Owns('rivers', True),
    'Tree worked example': Item(owner('ferry', 'pl', 'two')),
    'Tree try it 1': Item(owner('child', 'pl')),
    'Tree try it 2': Item(owner('business', 'sg', 'A small')),
    'tree tiT1': T('wasp', 'pl'), 'tree tiT2': T('camera', 'sg'), 'tree tiT3': T('woman', 'pl'), 'tree tiT4': T('boss', 'sg'),
    'explorer bird': T('bird', 'sg'), 'explorer birds': T('bird', 'pl'), 'explorer class': T('class', 'sg'), 'explorer classes': T('class', 'pl'),
    'explorer child': T('child', 'sg'), 'explorer children': T('child', 'pl'), 'explorer city': T('city', 'sg'), 'explorer cities': T('city', 'pl'),
    'explorer woman': T('woman', 'sg'), 'explorer women': T('woman', 'pl'), 'explorer bus': T('bus', 'sg'), 'explorer buses': T('bus', 'pl'),
    'Two nouns worked example': Item(owner('bridge', 'sg'), plain('cable')),
    'Two nouns try it 1': Item(owner('canal', 'pl', 'two'), plain('lock')),
    'Two nouns try it 2': Item(owner('laboratory', 'sg'), owner('director', 'sg', 'she')),
    'choose tiW1': Which('museums', True, 'guides', False),
    'choose tiW2': Which('museums', False, 'guides', False),
    'choose tiW3': Which('museums', True, 'directors', True),
    'choose tiW4': Which('museums', False, 'guides', True),
    'Pronouns worked example': Item(P('it', 'poss', 'An octopus')),
    'Pronouns try it 1': Item(P('they', 'contr', 'hoverflies')),
    'Pronouns try it 2': Item(P('who', 'poss')),
    'Pronouns try it 3': Item(P('it', 'contr')),
    'choose tiE1': Item(P('it', 'poss')),
    'choose tiE2': Item(P('it', 'contr'), cap=True),
    'choose tiE3': Item(P('they', 'poss')),
    'choose tiE4': Item(P('they', 'contr'), cap=True),
    'choose tiE5': Item(P('there', 'place'), cap=True),
    'choose tiE6': Item(P('who', 'contr')),
    'tree skA1': T('hawk', 'sg'), 'tree skA2': T('hawk', 'pl'), 'tree skA3': T('child', 'pl'),
    'tree skA4': T('bus', 'sg'), 'tree skA5': T('bus', 'pl'), 'tree skA6': T('person', 'pl'),
    'spot skB1': Spot(owner('library', 'sg'), plain('map'), owner('river', 'sg')),
    'spot skB2': Spot(P('it', 'poss'), owner('farmer', 'sg'), owner('orchard', 'sg')),
    'spot skB3': Spot(P('they', 'contr'), owner('bridge', 'sg'), plain('driver')),
    'spot skB4': Spot(owner('child', 'pl'), plain('concert'), P('it', 'contr')),
    'spot skB5': Spot(owner('artist', 'pl'), P('they', 'poss'), owner('gallery', 'sg')),
    'spot skB6': Spot(P('who', 'poss'), owner('restaurant', 'sg'), P('she', 'contr')),
    'choose skC1': Item(owner('archive', 'sg'), plain('letter')),
    'choose skC2': Item(owner('river', 'pl', 'two'), plain('current')),
    'choose skC3': Item(owner('child', 'pl'), plain('book')),
    'choose skC4': Item(owner('school', 'sg'), owner('founder', 'sg')),
    'choose skC5': Item(owner('bus', 'sg'), plain('stop')),
    'choose skC6': Item(owner('hiker', 'pl'), plain('boot')),
    'choose skD1': Item(P('it', 'poss')),
    'choose skD2': Item(P('it', 'contr'), cap=True),
    'choose skD3': Item(P('they', 'poss')),
    'choose skD4': Item(P('they', 'contr')),
    'choose skD5': Item(P('there', 'place')),
    'choose skD6': Item(P('who', 'poss')),
    'practice Q1': Item(plain('farmer')),
    'practice Q2': Item(owner('hummingbird', 'sg', 'A ')),
    'practice Q3': Item(P('it', 'poss', 'The giant sequoia')),
    'practice Q4': Item(owner('telescope', 'sg'), plain('sensor')),
    'practice Q5': Item(P('they', 'poss', 'Monarch butterflies')),
    'practice Q6': Item(owner('explorer', 'pl', 'two')),
    'practice Q7': Item(C('factory', 'has')),
    'practice Q8': Item(owner('church', 'pl', 'three'), plain('bell')),
    'practice Q9': Item(owner('woman', 'pl')),
    'practice Q10': Item(P('it', 'contr', 'the red panda')),
    'practice Q11': Item(plain('letter')),
    'practice Q12': Item(owner('expedition', 'sg'), owner('leader', 'sg', 'she')),
    'practice Q13': Item(P('who', 'poss')),
    'practice Q14': Item(owner('class', 'sg', 'Each')),
    'practice Q15': Item(owner('year', 'sg', 'this'), plain('crowd')),
    'practice Q16': Item(P('there', 'place'), tail='.'),
    'practice Q17': Item(owner('barn', 'pl', 'all four')),
    'practice Q18': Item(P('they', 'contr')),
    'practice Q19': Item(owner('mayor', 'sg')),
    'practice Q20': Item(P('it', 'poss'), plain('spot')),
    'exit E1': Item(owner('theater', 'sg'), plain('rule')),
    'exit E2': Item(owner('team', 'pl', 'Both')),
    'exit E3': Item(P('it', 'poss')),
}
PO = ['Plain plural: no apostrophe', 'Owner: apostrophe']
WO = ['The first word', 'The second word', 'Both', 'Neither']
WHICH = {(True, False): 0, (False, True): 1, (True, True): 2, (False, False): 3}


# ---------------------------------------------------------------------- checks on the items file
def low1(s):
    return s[:1].lower() + s[1:]


def check_item(it, spec):
    """Problems with one item, as a list of strings."""
    out, w, ch, ans = [], it['where'], it['choices'], it['ans']
    if len(set(ch)) != len(ch):
        out.append('%s: two choices are the same' % w)
    if not 0 <= ans < len(ch):
        return out + ['%s: key %r is not a choice' % (w, ans)]
    if isinstance(spec, Item):
        exp = spec.expected()
        if ch[ans] != exp:
            out.append('%s: key is %r, the analysis gives %r' % (w, ch[ans], exp))
        if ch.count(exp) != 1:
            out.append('%s: %r should be among the choices once (found %d)' % (w, exp, ch.count(exp)))
        for s in spec.slots:
            if s.clue and s.clue not in it['text']:
                out.append('%s: the clue %r is not in the sentence' % (w, s.clue))
        for i, c in enumerate(ch):
            if c == exp:
                continue
            body = c[:len(c) - len(spec.tail)] if spec.tail and c.endswith(spec.tail) else c
            toks = (low1(body) if spec.cap else body).split(' ')
            if spec.tail and not c.endswith(spec.tail):
                continue                                    # a choice without the closing mark cannot be the answer
            if len(toks) != len(spec.slots):
                continue                                    # a different number of words cannot be the answer
            js = [s.judge(t) for s, t in zip(spec.slots, toks)]
            if 'no' in js:
                continue
            if all(j == 'same' for j in js):
                out.append('%s: choice %s (%r) also fits the analysis' % (w, 'ABCD'[i], c))
                continue
            for s, t, j in zip(spec.slots, toks, js):
                if j == 'number' and not (s.clue and s.clue in it['text']):
                    out.append('%s: choice %s (%r) differs only in one against several at %r, and no clue in the sentence settles it' % (w, 'ABCD'[i], c, t))
    elif isinstance(spec, T):
        if it['ans'] != spec.leaf():
            out.append('%s: path %d, the analysis gives %d' % (w, it['ans'], spec.leaf()))
        if it.get('word') != spec.word():
            out.append('%s: word %r, the analysis gives %r' % (w, it.get('word'), spec.word()))
        if w.startswith('tree'):
            if it.get('owner') != spec.owner():
                out.append('%s: owner %r, the analysis gives %r' % (w, it.get('owner'), spec.owner()))
            if not it['text'].endswith(' of the ' + spec.owner()):
                out.append('%s: the phrase %r does not end with the owner %r' % (w, it['text'], spec.owner()))
            if it.get('frame', '').count('___') != 1 or not it.get('frame', '').startswith('the ___ '):
                out.append('%s: frame %r' % (w, it.get('frame')))
            elif it['frame'][8:] != it['text'].split(' of the ')[0][4:]:
                out.append('%s: the frame %r and the phrase %r name different things' % (w, it['frame'], it['text']))
        elif it['text'] != spec.owner():
            out.append('%s: explorer word %r, the analysis gives %r' % (w, it['text'], spec.owner()))
    elif isinstance(spec, Spot):
        if len(ch) != len(spec.slots):
            return out + ['%s: %d gold words, %d in the analysis' % (w, len(ch), len(spec.slots))]
        exp = [s.form() for s in spec.slots]
        bad = [i for i, (c, e) in enumerate(zip(ch, exp)) if low1(c) != e and c != e]
        if bad != [ans]:
            out.append('%s: the analysis finds the incorrect word at %s, the key says %d' % (w, bad, ans))
        if low1(it.get('fix', '')) != exp[ans]:
            out.append('%s: the fix is %r, the analysis gives %r' % (w, it.get('fix'), exp[ans]))
        if not all("'" in c for c in ch):
            out.append('%s: a gold word has no apostrophe' % w)
        k = 0
        for c in ch:                                        # the gold words are in the sentence, in order
            k = it['text'].find(c, k)
            if k < 0:
                out.append('%s: %r is not in the sentence in order' % (w, c))
                break
            k += len(c)
    elif isinstance(spec, Owns):
        if ch != PO:
            out.append('%s: choices changed' % w)
        if ans != (1 if spec.owner else 0):
            out.append('%s: key %d, the analysis says owner=%s' % (w, ans, spec.owner))
        if (' ' + spec.word + ' ') not in it['text']:
            out.append('%s: %r is not in the sentence' % (w, spec.word))
    elif isinstance(spec, Which):
        if ch != WO:
            out.append('%s: choices changed' % w)
        if ans != WHICH[spec.owners]:
            out.append('%s: key %d, the analysis gives %d' % (w, ans, WHICH[spec.owners]))
        k1 = it['text'].find(spec.words[0])
        if k1 < 0 or it['text'].find(spec.words[1], k1 + 1) < 0:
            out.append('%s: the gold words are not in the sentence in order' % w)
    return out


def check_items(data, spec=None):
    spec = SPEC if spec is None else spec
    out, seen = [], []
    for it in data['items']:
        seen.append(it['where'])
        if it['where'] not in spec:
            out.append('%s: no analysis for this item' % it['where'])
            continue
        out += check_item(it, spec[it['where']])
    if len(set(seen)) != len(seen):
        out.append('two items share a name')
    out += ['%s: analysis without an item' % k for k in spec if k not in seen]
    by = {it['where']: it for it in data['items']}
    for s in data['skill']:                                 # what the results report prints as the right answer
        sid = s['id']
        it = by.get('choose ' + sid) or by.get('tree ' + sid) or by.get('spot ' + sid)
        if it is None:
            out.append('skill %s: no item' % sid)
        elif it['where'].startswith('choose') and s['correct'] != it['choices'][it['ans']]:
            out.append('skill %s: the report would print %r, the key is %r' % (sid, s['correct'], it['choices'][it['ans']]))
        elif it['where'].startswith('tree') and not s['correct'].startswith(it['word'] + ' ('):
            out.append('skill %s: the report would print %r, the word is %r' % (sid, s['correct'], it['word']))
        elif it['where'].startswith('spot'):
            words = it['choices']
            fixed = list(words)
            fixed[it['ans']] = it['fix']
            k, ok = 0, True
            for wd in fixed:
                k = s['correct'].find(wd, k)
                ok = ok and k >= 0
                k += len(wd) if ok else 0
            if not ok or re.search(r'(?<![A-Za-z])%s(?![A-Za-z\'])' % re.escape(words[it['ans']]), s['correct']):
                out.append('skill %s: the corrected sentence in the report is not the fixed one: %r' % (sid, s['correct']))
    prac = [it for it in data['items'] if it['where'].startswith('practice')]
    if [it['where'] for it in prac] != ['practice Q%d' % (i + 1) for i in range(len(prac))]:
        out.append('practice questions are not numbered in order')
    try:                                                    # no keyed answer may use a form marked incorrect on the reviewed list
        marked = set(w for w, st in reviewed_words().items() if st != 'ok')
    except IOError:
        marked = set()
    for it in data['items']:
        kind = it['where'].split(' ')[0]
        keyed = ' '.join(['' if kind in ('tree', 'explorer', 'spot') else it['choices'][it['ans']], it.get('word', ''), it.get('fix', '')])
        hit = [wd for wd in re.findall(r"[A-Za-z]+'[A-Za-z]*", keyed) if wd in marked]
        if hit:
            out.append('%s: the keyed answer uses %s, which the reviewed list marks as incorrect' % (it['where'], ', '.join(hit)))
    return out


# ---------------------------------------------------------------------- checks on the built page
def norm(s):
    return htmllib.unescape(s).replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\xa0', ' ')


def page_text(src):
    """Everything a student can read: the page text plus the feedback kept in data attributes."""
    body = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', src, flags=re.S)
    extra = ' '.join(htmllib.unescape(m) for m in re.findall(r'data-(?:why|note|full|word|form|own|left|tpl)="([^"]*)"', body))
    return norm(re.sub(r'<[^>]+>', ' ', body + ' ' + extra))


def apostrophe_words(src):
    return sorted(set(re.findall(r"[A-Za-z]+'[A-Za-z]*", page_text(src))))


def reviewed_words(path=None):
    path = path or os.path.join(HERE, 'apostrophes_reviewed_words.txt')
    out = {}
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line and not line.startswith('#'):
            w, _, status = line.partition('\t')
            out[w] = status
    return out


def check_reviewed(reviewed):
    """A word marked ok has to be a possible form: an apostrophe alone only after s."""
    return ['reviewed list: %r is marked ok, and an apostrophe alone can only follow s' % w
            for w, st in reviewed.items() if st == 'ok' and w.endswith("'") and not w[:-1].endswith('s')] + \
           ['reviewed list: %r is marked ok and has a doubled ending' % w
            for w, st in reviewed.items() if st == 'ok' and w.endswith("s's") and w[:-2] not in ALLOW_SS]


def check_page(data, src, reviewed=None):
    from bs4 import BeautifulSoup
    out = []
    soup = BeautifulSoup(src, 'html.parser')
    by = {it['where']: it for it in data['items']}
    m = re.search(r'var KEY = (\[.*?\]);', src)
    key = json.loads(m.group(1)) if m else []
    prac = [it for it in data['items'] if it['where'].startswith('practice')]
    if [k['ans'] for k in key] != [it['ans'] for it in prac]:
        out.append('page: the practice key on the page is not the key in the items file')
    for n, it in enumerate(prac, 1):
        q = soup.find(id='q%d' % n)
        got = [norm(l.find('span', class_='hl-zone').get_text()) for l in q.find_all('label', class_='choice')] if q else []
        if got != it['choices']:
            out.append('page: Q%d shows %r, the items file has %r' % (n, got, it['choices']))
    inline = [it for it in data['items'] if not it['where'].startswith(('practice', 'exit', 'choose', 'jump', 'spot', 'tree', 'explorer'))]
    lqs = [q for q in soup.find_all('div', class_='lq') if 'exitq' not in q.get('class', [])]
    if len(lqs) != len(inline):
        out.append('page: %d worked questions on the page, %d in the items file' % (len(lqs), len(inline)))
    for q, it in zip(lqs, inline):
        got = [norm(re.sub(r'^[A-D]\.\s*', '', li.get_text())) for li in q.find_all('li')]
        if int(q['data-ans']) != it['ans'] or got != it['choices']:
            out.append('page: %s on the page does not match the items file' % it['where'])
        nxt = q.find_next_sibling('div')                    # the walkthrough or answer check that follows the question
        strongs = [norm(s.get_text()) for s in nxt.find_all('strong')] if nxt else []
        if not strongs or strongs[-1] != it['choices'][it['ans']]:
            out.append('page: %s: the walkthrough ends on %r, the key is %r' % (it['where'], strongs[-1:] or None, it['choices'][it['ans']]))
    exits = soup.find_all('div', class_='exitq')
    ex = [it for it in data['items'] if it['where'].startswith('exit')]
    if [int(q['data-ans']) for q in exits] != [it['ans'] for it in ex]:
        out.append('page: the exit ticket keys do not match the items file')
    for it in data['items']:
        kind, _, sid = it['where'].partition(' ')
        if kind not in ('choose', 'spot', 'tree'):
            continue
        box = soup.find(id=sid)
        if box is None:
            out.append('page: no item %s' % sid)
            continue
        if int(box['data-ans']) != it['ans']:
            out.append('page: %s has key %s, the items file has %d' % (sid, box['data-ans'], it['ans']))
        if kind == 'tree':
            if norm(box['data-word']) != it['word']:
                out.append('page: %s writes %r, the items file has %r' % (sid, norm(box['data-word']), it['word']))
            if norm(box['data-full']) != it['frame'].replace('___', it['word']):
                out.append('page: %s writes out %r' % (sid, norm(box['data-full'])))
            if it['word'] not in norm(box['data-why']) and it['owner'] not in norm(box['data-why']).lower():
                out.append('page: %s: the explanation does not mention the owner word' % sid)
        if kind == 'choose':
            got = [norm(b.get_text()) for b in box.find_all('button', class_='jump-opt')]
            if got != it['choices']:
                out.append('page: %s shows %r' % (sid, got))
        if kind == 'spot':
            got = [norm(b.get_text()) for b in box.find_all('button', class_='spot-c')]
            if got != it['choices']:
                out.append('page: %s shows %r' % (sid, got))
            notes = [b.get('data-note', '') for b in box.find_all('button', class_='spot-c')]
            if [i for i, nt in enumerate(notes) if not nt] != [it['ans']]:
                out.append('page: %s: every correct gold word needs a note, and the incorrect one none' % sid)
            full = norm(box['data-full'])
            if it['fix'] not in full or re.search(r"(?<![A-Za-z])%s(?![A-Za-z'])" % re.escape(it['choices'][it['ans']]), full):
                out.append('page: %s: the corrected sentence is not fixed: %r' % (sid, full))
    for b in soup.find_all('button', class_='pt-chip'):
        it = by.get('explorer ' + b['data-w'])
        if it is None or int(b['data-leaf']) != it['ans'] or norm(b['data-form']) != it['word']:
            out.append('page: explorer word %s does not match the items file' % b['data-w'])
    leaves = {int(d['data-n'][1:]): norm(d.get_text(' ')) for d in soup.find_all('div', class_='pt-leaf')}
    for n, (mark, ex_word, num) in enumerate([("add 's", 'bird', 'sg'), ("add 's", 'class', 'sg'), ("add 's", 'child', 'pl'), ("add ' alone", 'bird', 'pl')]):
        t = T(ex_word, num)
        if t.leaf() != n or mark not in leaves.get(n, '') or t.word() not in leaves.get(n, ''):
            out.append('page: tree leaf %d reads %r' % (n, leaves.get(n)))
    reviewed = reviewed_words() if reviewed is None else reviewed
    out += check_reviewed(reviewed)
    new = [w for w in apostrophe_words(src) if w not in reviewed]
    if new:
        out.append('page: words with an apostrophe that are not on the reviewed list: ' + ', '.join(new))
    if '\u2014' in page_text(src):
        out.append('page: an em dash in student-facing text')
    return out


def main(argv):
    data = json.load(open(argv[1], encoding='utf-8'))
    out = check_items(data)
    n_page = 0
    if len(argv) > 2:
        src = open(argv[2], encoding='utf-8').read()
        page = check_page(data, src)
        n_page = len(page)
        out += page
    for line in out:
        print('FAIL', line)
    prac = [it['ans'] for it in data['items'] if it['where'].startswith('practice')]
    print('%d items checked against the second analysis (%d with a number clue); %d skill items; practice key A/B/C/D = %s; %d problem(s)%s'
          % (len(data['items']), sum(1 for v in SPEC.values() if isinstance(v, Item) and any(s.clue for s in v.slots)), len(data['skill']),
             '/'.join(str(prac.count(i)) for i in range(4)), len(out), (', %d of them on the page' % n_page) if len(argv) > 2 else ''))
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
