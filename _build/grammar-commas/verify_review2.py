#!/usr/bin/env python3
"""Answer check for SAT Grammar 11 (mixed review of Grammar 8 to 10).

Usage: python3 verify_review2.py <sheet.html> review2_items.json [--planted]

Three layers, each typed apart from content_review2.py:
1. OWN: the answer to every item, typed after reading each completed sentence.
2. SPEC: what each blank needs (the subject and its number, the time, the noun, who the opening phrase describes,
   the other items of the list, the first thing in the comparison). A small tagger reads the four choices, and an item
   passes only when exactly one choice fits the statement and it is the keyed one.
3. The built page: the KEY array used for scoring and the data-ans attribute of every inline, exit and Skill Practice item.
It also checks the mix of question types, the spread of answer letters, that no em dash appears, and that none of the
subjects from the prep book's review (read for coverage only) appears on the page.
--planted plants errors in the items and in the page, one at a time and in memory, and confirms each is reported.
Needs no browser and writes no files.
"""
import copy, html, json, re, sys

OWN = {  # where -> the correct choice, as text
    'choose tiG1': 'Verb',
    'Read the Choices worked example': 'the young inventor built a windmill as her first machine.',
    'Read the Choices try it 1': 'is',
    'Read the Choices try it 2': 'them',
    'Read the Choices try it 3': 'that of the nearby pines.',
    'choose skA1': 'Verb', 'choose skA2': 'Pronoun', 'choose skA3': 'Modifier', 'choose skA4': 'Parallel structure',
    'choose skA5': 'Comparison', 'choose skA6': 'Verb', 'choose skA7': 'Pronoun', 'choose skA8': 'Parallel structure',
    'choose skB1': 'sits', 'choose skB2': 'date', 'choose skB3': 'opens', 'choose skB4': 'has taken', 'choose skB5': 'had formed', 'choose skB6': 'drawing',
    'choose skC1': 'its', 'choose skC2': 'them', 'choose skC3': 'its', 'choose skC4': 'Not clear', 'choose skC5': 'stage managers', 'choose skC6': 'whom',
    'choose skD1': 'Priya found a starfish.', 'choose skD2': 'the old train station was reopened by the mayor last year.', 'choose skD3': 'stir in',
    'choose skD4': 'repairing', 'choose skD5': 'that of a parrot', 'choose skD6': 'those of a butterfly',
    'practice Q1': 'resembles', 'practice Q2': 'they',
    'practice Q3': 'the researchers found that the shoreline had moved sixty feet inland.',
    'practice Q4': 'moved', 'practice Q5': 'milk', 'practice Q6': 'teachers', 'practice Q7': 'costs',
    'practice Q8': 'that of a city at sea level.', 'practice Q9': 'was searching',
    'practice Q10': 'the Great Pyramid of Giza took about twenty years to finish.',
    'practice Q11': 'This practice', 'practice Q12': 'come', 'practice Q13': 'repairing', 'practice Q14': 'contains', 'practice Q15': 'it',
    'practice Q16': 'Florence Nightingale drew charts showing that most soldiers had died of disease, not wounds.',
    'practice Q17': 'would discover', 'practice Q18': 'those of a chicken.', 'practice Q19': 'stand',
    'practice Q20': 'its bicycle repair workshop.', 'practice Q21': 'whom',
    'practice Q22': 'In 2015, the resort replaced its old chairlift with a cable car,',
    'exit E1': 'carries', 'exit E2': 'them', 'exit E3': 'the stone steps of the cathedral are slippery in the rain.',
    'exit E4': 'to sew', 'exit E5': 'those of a fishing boat.',
}

# What each blank needs. Typed from the sentences, not from the answer key.
#   num:   (subject as printed, its number)          time: the form the time clue calls for
#   real:  the kind of form the blank needs          pron: (the noun, its number)
#   noun:  (the noun being renamed, its number)      name: nothing (the one choice with a noun in it)
#   clear: the nouns the pronoun could stand for     who:  person or thing
#   open:  who or what the opening phrase describes  end:  the noun the piece after the blank describes
#   par:   the other items of the list or pair       cmp:  (the first thing in the comparison, its number)
#   type:  nothing (worked out from the choices and the words before the blank)
SPEC = {
    'choose tiG1': ('type',),
    'Read the Choices worked example': ('open', 'the young inventor'),
    'Read the Choices try it 1': ('num', 'The schedule', 'sing'),
    'Read the Choices try it 2': ('pron', 'two rivers', 'pl'),
    'Read the Choices try it 3': ('cmp', 'The bark', 'sing'),
    'choose skA1': ('type',), 'choose skA2': ('type',), 'choose skA3': ('type',), 'choose skA4': ('type',),
    'choose skA5': ('type',), 'choose skA6': ('type',), 'choose skA7': ('type',), 'choose skA8': ('type',),
    'choose skB1': ('num', 'The box', 'sing'), 'choose skB2': ('num', 'The photographs', 'pl'), 'choose skB3': ('num', 'The mayor', 'sing'),
    'choose skB4': ('time', 'has'), 'choose skB5': ('time', 'had'), 'choose skB6': ('real', 'ing'),
    'choose skC1': ('pron', 'The theater', 'sing'), 'choose skC2': ('pron', 'The costumes', 'pl'), 'choose skC3': ('pron', 'Each', 'sing'),
    'choose skC4': ('clear', ['The director', 'the designer']), 'choose skC5': ('noun', 'The two apprentices', 'pl'), 'choose skC6': ('who', 'person'),
    'choose skD1': ('open', 'Priya'), 'choose skD2': ('open', 'the old train station'),
    'choose skD3': ('par', ['chop the onions', 'heat the oil']), 'choose skD4': ('par', ['hiking', 'painting']),
    'choose skD5': ('cmp', 'The beak', 'sing'), 'choose skD6': ('cmp', 'The wings', 'pl'),
    'practice Q1': ('num', 'The pattern', 'sing'), 'practice Q2': ('pron', 'Female elephants', 'pl'),
    'practice Q3': ('open', 'the researchers'), 'practice Q4': ('time', 'past'),
    'practice Q5': ('par', ['drive the tractor', 'mend the fences']), 'practice Q6': ('noun', 'Charlotte and Emily Bront\u00eb', 'pl'),
    'practice Q7': ('num', 'Saffron', 'sing'), 'practice Q8': ('cmp', 'its air', 'sing'),
    'practice Q9': ('time', 'was-ing'), 'practice Q10': ('open', 'the Great Pyramid of Giza'),
    'practice Q11': ('name',), 'practice Q12': ('num', 'The coins', 'pl'),
    'practice Q13': ('par', ['clearing fallen branches']), 'practice Q14': ('real', 'real'),
    'practice Q15': ('pron', "The school's marching band", 'sing'), 'practice Q16': ('open', 'Florence Nightingale'),
    'practice Q17': ('time', 'would'), 'practice Q18': ('cmp', 'its eggs', 'pl'),
    'practice Q19': ('num', 'two stone fountains', 'pl'), 'practice Q20': ('par', ['its rooftop garden', 'its recording studio']),
    'practice Q21': ('who', 'person'), 'practice Q22': ('end', 'a cable car'),
    'exit E1': ('num', 'The sound', 'sing'), 'exit E2': ('pron', 'The sea lions', 'pl'), 'exit E3': ('open', 'the stone steps'),
    'exit E4': ('par', ['to thread a needle', 'to pin a pattern']), 'exit E5': ('cmp', 'The sails', 'pl'),
}
MIX = {'Verbs: agreement': 4, 'Verbs: time and form': 4, 'Pronouns and nouns': 5, 'Modifiers': 4, 'Parallel structure': 3, 'Comparisons': 2}
# Subjects of the prep book's review questions, which were read for coverage only. None may appear here.
BOOK = ['rap music', 'kora', 'balafon', 'ngoni', 'juror', 'jury', 'alphabet', 'retrieval practice', 'flash card', 'Moby', 'Melville',
        'fern', 'spore', 'monarch', 'Samurai', 'Edo period', 'Meiji', 'hippocampus', 'episodic', 'propeller', 'cryo', 'Venice',
        'Wertm', 'Basilisks', 'neuroscientist', 'Shakespeare', 'fresco']

SING_PRON = {'it', 'its', 'this', 'that', 'he', 'she', 'her', 'his', 'one', 'itself'}
PL_PRON = {'they', 'them', 'their', 'these', 'those', 'themselves'}
WHO = {'who', 'whom', 'which', 'whose'}
NOT_FOR_A_THING = {'he', 'she', 'her', 'his', 'one', 'this', 'that', 'these', 'those'}
PREPS = {'of', 'to', 'for', 'with', 'from', 'by', 'about'}
PAST = {'took', 'moved', 'discovered'}


def norm(s):
    return html.unescape(s).replace('\u2019', "'")


def has(text, phrase):
    """True when the phrase is in the text as whole words (so "its orbit" is not found in "its orbits")."""
    return re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text) is not None


def first(c):
    return c.split()[0].lower()


def verb_number(c):
    w = first(c)
    if w in ('is', 'was', 'has'):
        return 'sing'
    if w in ('are', 'were', 'have'):
        return 'pl'
    return 'sing' if w.endswith('s') else 'pl'


def verb_time(c):
    ws = c.lower().split()
    if ws[0] in ('has', 'have'):
        return 'has'
    if ws[0] in ('had', 'will', 'would'):
        return ws[0]
    if ws[0] in ('was', 'were') and len(ws) > 1 and ws[1].endswith('ing'):
        return 'was-ing'
    if ws[0] in PAST or ws[0].endswith('ed'):
        return 'past'
    return 'present'


def form(c):
    """The form of a list item or of a choice for a blank that may not take a real verb."""
    ws = c.lower().split()
    if ws[0] == 'to':
        return 'to'
    if ws[0] == 'having':
        return 'having'
    if ws[0] in ('she', 'he', 'they', 'it'):
        return 'clause'
    if ws[0] == 'its':
        return 'its + noun'
    if ws[0].endswith('ing'):
        return 'ing'
    if ws[0].endswith('ed'):
        return 'ed'
    return 'plain'


def real_form(c):
    f = form(c)
    return f if f in ('to', 'having', 'ing', 'clause') else 'real'


def pron_number(c):
    w = first(c)
    return 'sing' if w in SING_PRON else 'pl' if w in PL_PRON else '?'


def cmp_tag(c):
    low = c.lower()
    if "'" in c and low.startswith(('that of', 'those of')):
        return 'twice'
    return 'sing' if low.startswith('that of') else 'pl' if low.startswith('those of') else 'bare'


def qtype(it):
    """Name the question type from the four choices the item prints (and the words before the blank, when it prints them)."""
    text = norm(it['text'])
    m = re.search(r'The choices: (.*)$', text)
    if not m:
        return '?'
    ch = [c.strip().lower() for c in m.group(1).split(' / ')]
    if len(ch) != 4:
        return '?'
    if any(c.startswith(('that of', 'those of')) for c in ch):
        return 'Comparison'
    if all(c in SING_PRON | PL_PRON | WHO for c in ch):
        return 'Pronoun'
    if 'Before the blank:' in text:
        return 'Parallel structure'
    if all(len(c.split()) <= 2 for c in ch):
        return 'Verb'
    if all(len(c.split()) >= 4 for c in ch):
        return 'Modifier'
    return '?'


def fits(it, spec):
    """Return the indexes of the choices that fit the statement, or a message."""
    ch = [norm(c) for c in it['choices']]
    text = norm(it['text'])
    kind = spec[0]
    if kind == 'num':
        if not has(text, spec[1]):
            return 'the subject "%s" is not in the sentence' % spec[1]
        return [i for i, c in enumerate(ch) if verb_number(c) == spec[2]]
    if kind == 'time':
        return [i for i, c in enumerate(ch) if verb_time(c) == spec[1]]
    if kind == 'real':
        return [i for i, c in enumerate(ch) if real_form(c) == spec[1]]
    if kind == 'pron':
        if not has(text, spec[1]):
            return 'the noun "%s" is not in the text' % spec[1]
        if any(pron_number(c) == '?' for c in ch):
            return 'a choice is not a pronoun the checker knows'
        # Every noun in these items is a thing, an animal or a group, so he, she, her and his cannot stand for it.
        # "One" does not point back to a noun, and this, that, these and those are pointing words, not the pronoun for a noun already named.
        return [i for i, c in enumerate(ch) if pron_number(c) == spec[2] and first(c) not in NOT_FOR_A_THING]
    if kind == 'noun':
        if not has(text, spec[1]):
            return 'the noun "%s" is not in the text' % spec[1]
        return [i for i, c in enumerate(ch) if (c.split()[-1].endswith('s')) == (spec[2] == 'pl')]
    if kind == 'name':
        return [i for i, c in enumerate(ch) if any(w.lower() not in SING_PRON | PL_PRON for w in c.split())]
    if kind == 'clear':
        if not all(has(text, n) for n in spec[1]):
            return 'a listed noun is not in the sentence'
        want = 'Clear' if len(spec[1]) == 1 else 'Not clear'
        return [i for i, c in enumerate(ch) if c == want]
    if kind == 'who':
        prev = text.split('_____')[0].split()[-1].lower()
        want = 'which' if spec[1] == 'thing' else 'whom' if prev in PREPS else 'who'
        return [i for i, c in enumerate(ch) if c == want]
    if kind == 'open':
        if not text.rstrip().endswith(', _____'):
            return 'the blank does not follow an opening phrase and a comma'
        return [i for i, c in enumerate(ch) if c.startswith(spec[1] + ' ')]
    if kind == 'end':
        return [i for i, c in enumerate(ch) if c.endswith(spec[1] + ',')]
    if kind == 'par':
        if not all(has(text, x) for x in spec[1]):
            return 'a listed item is not in the sentence'
        forms = {form(x) for x in spec[1]}
        if len(forms) != 1:
            return 'the listed items do not share a form: ' + str(sorted(forms))
        want = forms.pop()
        return [i for i, c in enumerate(ch) if form(c) == want]
    if kind == 'cmp':
        if not has(text, spec[1]):
            return 'the first thing "%s" is not in the sentence' % spec[1]
        return [i for i, c in enumerate(ch) if cmp_tag(c) == spec[2]]
    if kind == 'type':
        t = qtype(it)
        return [i for i, c in enumerate(ch) if c == t]
    return 'unknown kind ' + kind


def run(page, items, quiet=False):
    fails, n = [], [0]

    def ok(cond, msg):
        n[0] += 1
        if not cond:
            fails.append(msg)
            if not quiet:
                print('FAIL', msg)

    by = {it['where']: it for it in items}
    ok(len(by) == len(items), 'every item has its own label')
    ok(set(by) == set(OWN), 'same items in the key and the items file: ' + str(sorted(set(by) ^ set(OWN))))
    ok(set(SPEC) == set(OWN), 'same items in the key and the statements: ' + str(sorted(set(SPEC) ^ set(OWN))))
    for w, it in by.items():
        ch = [norm(c) for c in it['choices']]
        ok(len(set(ch)) == len(ch), w + ': a choice is repeated')
        ok(0 <= it['ans'] < len(ch), w + ': key out of range')
        if w in OWN and 0 <= it['ans'] < len(ch):
            ok(ch[it['ans']] == OWN[w], '%s: builder keys "%s", checker keys "%s"' % (w, ch[it['ans']], OWN[w]))
            ok(ch.count(OWN[w]) == 1, w + ': the checker answer is not exactly one of the choices')
        if w in SPEC:
            f = fits(it, SPEC[w])
            ok(isinstance(f, list), '%s: %s' % (w, f))
            if isinstance(f, list):
                ok(len(f) == 1, '%s: %d choices fit the statement %s (need exactly one): %s' % (w, len(f), SPEC[w], [ch[i] for i in f]))
                ok(f == [it['ans']], '%s: the choice that fits the statement is not the keyed one' % w)
    # the page's scoring key
    m = re.search(r'var KEY = (\[.*?\]);', page, flags=re.S)
    ok(bool(m), 'KEY array found in the page')
    key = json.loads(m.group(1)) if m else []
    pq = [it for it in items if it['where'].startswith('practice Q')]
    ok(len(key) == len(pq) == 22, 'twenty-two practice questions in the page key')
    for k in key:
        w = 'practice Q%d' % k['n']
        ok(w in by and 0 <= k['ans'] < 4 and norm(by[w]['choices'][k['ans']]) == OWN.get(w), w + ': page key differs from the checker key')
    mix = {}
    for k in key:
        mix[k['skill']] = mix.get(k['skill'], 0) + 1
    ok(mix == MIX, 'the mix of question types is the planned one: ' + str(mix))
    for it in pq:
        ok(it['tag'].split(' / ')[0] in MIX, it['where'] + ': skill tag is one of the six rows')
    # data-ans on the page, item by item
    seen = re.findall(r'class="sk jumpq chooseq" id="(\w+)" data-ans="(\d)"', page)
    for sid, a in seen:
        w = 'choose ' + sid
        ok(w in by and int(a) < len(by[w]['choices']) and norm(by[w]['choices'][int(a)]) == OWN.get(w), w + ': page data-ans differs from the checker key')
    ok(len(re.findall(r'class="sk jumpq chooseq"', page)) == len(seen) == sum(1 for w in OWN if w.startswith('choose')), 'every quick-choice item is on the page')
    ex = re.findall(r'class="lq exitq" id="exit(\d)" data-ans="(\d)"', page)
    ok(len(ex) == 5, 'five exit questions on the page')
    for num, a in ex:
        w = 'exit E' + num
        ok(w in by and norm(by[w]['choices'][int(a)]) == OWN.get(w), w + ': page data-ans differs from the checker key')
    lqs = re.findall(r'<div class="lq" data-ans="(\d)">', page)
    lw = [it['where'] for it in items if it['where'].startswith('Read the Choices')]
    ok(len(lqs) == len(lw) == 4, 'four inline questions on the page')
    for a, w in zip(lqs, lw):
        ok(norm(by[w]['choices'][int(a)]) == OWN.get(w), w + ': page data-ans differs from the checker key')
    # every choice of every item is printed on the page
    flat = norm(re.sub(r'<[^>]+>', '', page))
    for w, it in by.items():
        for c in it['choices']:
            ok(norm(c) in flat, '%s: choice not found on the page: %s' % (w, c))
    # answer positions in the practice section
    letters = ''.join('ABCD'[it['ans']] if 0 <= it['ans'] < 4 else '?' for it in pq)
    ok(all(3 <= letters.count(L) <= 8 for L in 'ABCD'), 'practice answers spread over the four letters: ' + letters)
    ok(not re.search(r'(.)\1\1\1', letters), 'no letter is correct four times in a row: ' + letters)
    # wording
    body = re.sub(r'<style.*?</style>|<script.*?</script>', ' ', page, flags=re.S)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    ok('\u2014' not in text, 'no em dash on the page')
    for word in BOOK:
        ok(not re.search(r'\b' + re.escape(word), text, flags=re.I), 'a subject from the prep book appears: ' + word)
    return n[0], fails


def planted(page, items):
    """Plant one error at a time and confirm the check reports it."""
    plants = []
    for i, it in enumerate(items):                                  # the builder keys another choice
        bad = copy.deepcopy(items)
        bad[i]['ans'] = (it['ans'] + 1) % len(it['choices'])
        plants.append(('items: wrong key at ' + it['where'], page, bad))
    for i, it in enumerate(items):                                  # two choices trade places under the same key
        bad = copy.deepcopy(items)
        j = (it['ans'] + 1) % len(it['choices'])
        ch = bad[i]['choices']
        ch[it['ans']], ch[j] = ch[j], ch[it['ans']]
        plants.append(('items: choices swapped at ' + it['where'], page, bad))
    m = re.search(r'var KEY = (\[.*?\]);', page, flags=re.S)
    key = json.loads(m.group(1))
    for i in range(len(key)):                                       # the page scores another letter
        bad = copy.deepcopy(key)
        bad[i]['ans'] = (bad[i]['ans'] + 1) % 4
        plants.append(('page: KEY wrong at Q%d' % (i + 1), page[:m.start(1)] + json.dumps(bad) + page[m.end(1):], items))
    for pat in (r'(class="sk jumpq chooseq" id="\w+" data-ans=")(\d)', r'(class="lq exitq" id="exit\d" data-ans=")(\d)', r'(<div class="lq" data-ans=")(\d)'):
        for mm in re.finditer(pat, page):                           # an item on the page marks another choice right
            new = '1' if mm.group(2) == '0' else '0'
            plants.append(('page: data-ans wrong at ' + mm.group(1)[-40:], page[:mm.start(2)] + new + page[mm.end(2):], items))
    bad = copy.deepcopy(key)
    bad[0]['skill'] = bad[1]['skill']
    plants.append(('page: a question filed under another skill', page[:m.start(1)] + json.dumps(bad) + page[m.end(1):], items))
    plants.append(('page: an em dash in the copy', page.replace('Start With the Choices', 'Start With the Choices \u2014 First', 1), items))
    plants.append(('page: a subject from the prep book', page.replace('the old market square', 'the old Venice square', 1), items))
    bad = copy.deepcopy(items)                                      # a second choice that fits: two singular verbs
    q1 = next(it for it in bad if it['where'] == 'practice Q1')
    q1['choices'][2] = 'has resembled'
    plants.append(('items: two choices fit at practice Q1', page, bad))
    bad = copy.deepcopy(items)                                      # the subject is changed, so the verb no longer agrees
    q12 = next(it for it in bad if it['where'] == 'practice Q12')
    q12['text'] = q12['text'].replace('The coins', 'The coin')
    plants.append(('items: subject changed at practice Q12', page, bad))
    bad = copy.deepcopy(items)                                      # the list changes form, so the keyed item no longer matches
    q5 = next(it for it in bad if it['where'] == 'practice Q5')
    q5['text'] = q5['text'].replace('mend the fences', 'mending the fences')
    plants.append(('items: list changed at practice Q5', page, bad))
    bad = copy.deepcopy(items)                                      # the comparison starts from a plural, so that of no longer fits
    q8 = next(it for it in bad if it['where'] == 'practice Q8')
    q8['text'] = q8['text'].replace('its air', 'its airs')
    plants.append(('items: comparison changed at practice Q8', page, bad))
    caught = 0
    for name, pg, its in plants:
        _, fails = run(pg, its, quiet=True)
        if fails:
            caught += 1
        else:
            print('NOT CAUGHT', name)
    print('planted errors: %d of %d caught' % (caught, len(plants)))
    return caught == len(plants)


def main(argv):
    page = open(argv[1], encoding='utf-8').read()
    items = json.load(open(argv[2], encoding='utf-8'))['items']
    n, fails = run(page, items)
    print('%s: %d checks, %d failed' % (argv[1].split('/')[-1], n, len(fails)))
    good = not fails
    if '--planted' in argv:
        good = planted(page, items) and good
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
