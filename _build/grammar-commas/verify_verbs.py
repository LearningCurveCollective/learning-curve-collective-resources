#!/usr/bin/env python3
"""Independent answer check for SAT Grammar 8: Verbs, Agreement and Tense.

    python3 verify_verbs.py [built.html]            check the content (and the built page, when a path is given)
    python3 verify_verbs.py [built.html] --planted  also plant errors and confirm that each one is caught

How it works. This file never reads an answer from the content file to decide what is right. It holds its own statement of
what each blank needs (SPEC: the kind of form, the number of the subject, and the time the text calls for) and its own verb
tagger (what each choice is: a real verb or not, singular or plural, and which time). An item passes only when exactly one
choice fits the statement and that choice is the one the content file keys. The tap-the-subject items are checked against
SUBJ_SPEC (the head word of the subject and its number).
"""
import copy, html, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---------------------------------------------------------------- the verb tagger
#        base        -s form      past        with has/had  -ing
VERBS = """
affect      affects      affected    affected    affecting
arrive      arrives      arrived     arrived     arriving
allow       allows       allowed     allowed     allowing
build       builds       built       built       building
calculate   calculates   calculated  calculated  calculating
capture     captures     captured    captured    capturing
carry       carries      carried     carried     carrying
climb       climbs       climbed     climbed     climbing
close       closes       closed      closed      closing
compose     composes     composed    composed    composing
connect     connects     connected   connected   connecting
contain     contains     contained   contained   containing
cost        costs        cost        cost        costing
create      creates      created     created     creating
draw        draws        drew        drawn       drawing
drink       drinks       drank       drunk       drinking
feed        feeds        fed         fed         feeding
give        gives        gave        given       giving
grow        grows        grew        grown       growing
hang        hangs        hung        hung        hanging
help        helps        helped      helped      helping
hold        holds        held        held        holding
last        lasts        lasted      lasted      lasting
lend        lends        lent        lent        lending
live        lives        lived       lived       living
mark        marks        marked      marked      marking
meet        meets        met         met         meeting
notice      notices      noticed     noticed     noticing
offer       offers       offered     offered     offering
open        opens        opened      opened      opening
pass        passes       passed      passed      passing
perform     performs     performed   performed   performing
plant       plants       planted     planted     planting
preserve    preserves    preserved   preserved   preserving
read        reads        read        read        reading
receive     receives     received    received    receiving
rely        relies       relied      relied      relying
rise        rises        rose        risen       rising
run         runs         ran         run         running
save        saves        saved       saved       saving
shape       shapes       shaped      shaped      shaping
share       shares       shared      shared      sharing
show        shows        showed      shown       showing
sink        sinks        sank        sunk        sinking
sit         sits         sat         sat         sitting
slow        slows        slowed      slowed      slowing
speak       speaks       spoke       spoken      speaking
stand       stands       stood       stood       standing
strengthen  strengthens  strengthened strengthened strengthening
study       studies      studied     studied     studying
suggest     suggests     suggested   suggested   suggesting
surprise    surprises    surprised   surprised   surprising
take        takes        took        taken       taking
test        tests        tested      tested      testing
use         uses         used        used        using
walk        walks        walked      walked      walking
win         wins         won         won         winning
work        works        worked      worked      working
"""
LEX = [tuple(line.split()) for line in VERBS.strip().splitlines()]
BASE = {v[0]: v for v in LEX}
SFORM = {v[1]: v for v in LEX}
PAST = {v[2]: v for v in LEX}
PP = {v[3]: v for v in LEX}
PP['been'] = ('be', 'is', 'was', 'been', 'being')
ING = {v[4]: v for v in LEX}
ING['being'] = PP['been']
BE = {'is': ('sg', 'present'), 'are': ('pl', 'present'), 'was': ('sg', 'past'), 'were': ('pl', 'past')}


def tag(choice):
    """What a choice is: {'form': F (a real verb) | ING | TO | HAVING | CLAUSE, 'num': sg | pl | any, 'time': ...}.
    Raises KeyError for a form the tagger does not know, so nothing passes by default."""
    w = choice.strip().split()
    if w[0] == 'they':
        t = tag(' '.join(w[1:]))
        assert t['form'] == 'F' and t['num'] in ('pl', 'any'), choice
        return {'form': 'CLAUSE', 'num': 'pl', 'time': t['time']}
    if w[0] == 'to' and len(w) == 2 and w[1] in list(BASE) + ['be']:
        return {'form': 'TO', 'num': '', 'time': ''}
    if w[0] == 'having' and len(w) == 2 and w[1] in PP:
        return {'form': 'HAVING', 'num': '', 'time': ''}
    if len(w) == 1 and w[0] in ING:
        return {'form': 'ING', 'num': '', 'time': ''}
    if w[0] in ('will', 'would') and len(w) == 2 and w[1] in BASE:
        return {'form': 'F', 'num': 'any', 'time': 'future' if w[0] == 'will' else 'would'}
    if w[0] in ('has', 'have') and len(w) == 2 and w[1] in PP:
        return {'form': 'F', 'num': 'sg' if w[0] == 'has' else 'pl', 'time': 'upto'}
    if w[0] == 'had' and len(w) == 2 and w[1] in PP:
        return {'form': 'F', 'num': 'any', 'time': 'earlier'}
    if w[0] in BE and len(w) == 2 and w[1] in ING:
        num, t = BE[w[0]]
        return {'form': 'F', 'num': num, 'time': 'presentprog' if t == 'present' else 'inprogress'}
    if w[0] in BE and len(w) == 1:
        num, t = BE[w[0]]
        return {'form': 'F', 'num': num, 'time': t}
    if len(w) == 1 and w[0] in SFORM:
        return {'form': 'F', 'num': 'sg', 'time': 'present'}
    if len(w) == 1 and w[0] in BASE:            # a base form that is also a past form (cost) is read as the present plural
        return {'form': 'F', 'num': 'pl', 'time': 'present'}
    if len(w) == 1 and w[0] in PAST:
        return {'form': 'F', 'num': 'any', 'time': 'past'}
    raise KeyError('the tagger does not know the form "%s"' % choice)


# ---------------------------------------------------------------- what each blank needs (written apart from the content file)
ANY = None
NUM = 'number alone decides'      # every other choice has the other number; the keyed choice must also sit in the time given
#  where: (form, subject number, times, [the subject, for the reader])
SPEC = {
    'Find the subject worked example': ('F', 'pl', NUM, 'present', 'notebooks'),
    'Find the subject try it 1': ('F', 'sg', NUM, 'present', 'survey'),
    'Find the subject try it 2': ('F', 'pl', NUM, 'present', 'bells'),
    'Find the subject try it 3': ('F', 'sg', NUM, 'present', 'telescope'),
    'Singular or plural worked example': ('F', 'sg', NUM, 'present', 'discovery'),
    'Singular or plural try it 1': ('F', 'pl', NUM, 'present', 'library and museum'),
    'Singular or plural try it 2': ('F', 'sg', NUM, 'present', 'each'),
    'Singular or plural try it 3': ('F', 'sg', NUM, 'present', 'measuring'),
    'Match the time worked example': ('F', 'sg', {'earlier'}, '', 'she'),
    'Match the time try it 1': ('F', 'pl', {'present'}, '', 'kinds'),
    'Match the time try it 2': ('F', 'sg', {'upto'}, '', 'vault'),
    'Match the time try it 3': ('F', 'pl', {'would'}, '', 'astronauts'),
    'Real verb worked example': ('F', 'pl', ANY, '', 'quilt makers'),
    'Real verb try it 1': ('ING', '', ANY, '', ''),
    'Real verb try it 2': ('F', 'sg', ANY, '', 'honeybee'),
    'choose tiN1': ('F', 'sg', NUM, 'present', 'basket'), 'choose tiN2': ('F', 'pl', NUM, 'present', 'apples'),
    'choose tiN3': ('F', 'pl', NUM, 'present', 'coach and captain'), 'choose tiN4': ('F', 'sg', NUM, 'present', 'coach'),
    'choose tiT1': ('F', 'sg', {'past'}, '', 'town'), 'choose tiT2': ('F', 'sg', {'future'}, '', 'town'),
    'choose tiT3': ('F', 'sg', {'upto'}, '', 'library'), 'choose tiT4': ('F', 'sg', {'present'}, '', 'library'),
    'choose tiR1': ('F', 'sg', ANY, '', 'bridge'), 'choose tiR2': ('ING', '', ANY, '', ''),
    'choose tiR3': ('F', 'sg', ANY, '', 'bridge'), 'choose tiR4': ('TO', '', ANY, '', ''),
    'choose skB1': ('F', 'sg', NUM, 'present', 'price'), 'choose skB2': ('F', 'pl', NUM, 'present', 'tickets'),
    'choose skB3': ('F', 'sg', NUM, 'present', 'one'), 'choose skB4': ('F', 'pl', NUM, 'present', 'buses and tram'),
    'choose skB5': ('F', 'sg', NUM, 'present', 'growing'), 'choose skB6': ('F', 'sg', NUM, 'present', 'committee'),
    'choose skC1': ('F', 'pl', {'past'}, '', 'people'), 'choose skC2': ('F', 'sg', {'future'}, '', 'bridge'),
    'choose skC3': ('F', 'sg', {'upto'}, '', 'population'), 'choose skC4': ('F', 'sg', {'earlier'}, '', 'storm'),
    'choose skC5': ('F', 'pl', {'inprogress'}, '', 'hikers'), 'choose skC6': ('F', 'pl', {'present'}, '', 'they'),
    'choose skD1': ('F', 'sg', ANY, '', 'museum'), 'choose skD2': ('ING', '', ANY, '', ''), 'choose skD3': ('F', 'sg', ANY, '', 'museum'),
    'choose skD4': ('F', 'sg', ANY, '', 'guide'), 'choose skD5': ('TO', '', ANY, '', ''), 'choose skD6': ('F', 'pl', ANY, '', 'reeds'),
    'practice Q1': ('F', 'sg', NUM, 'present', 'migration'), 'practice Q2': ('F', 'sg', {'past'}, '', 'Fleming'),
    'practice Q3': ('F', 'pl', NUM, 'present', 'shape and wood'), 'practice Q4': ('F', 'sg', NUM, 'present', 'axolotl'),
    'practice Q5': ('F', 'pl', {'upto'}, '', 'members'), 'practice Q6': ('F', 'pl', NUM, 'past', 'fragments'),
    'practice Q7': ('F', 'sg', {'past'}, '', 'she'), 'practice Q8': ('F', 'sg', NUM, 'present', 'one'),
    'practice Q9': ('F', 'sg', ANY, '', 'hummingbird'), 'practice Q10': ('F', 'pl', NUM, 'present', 'walls'),
    'practice Q11': ('F', 'pl', {'earlier'}, '', 'scholars'), 'practice Q12': ('F', 'sg', NUM, 'present', 'counting'),
    'practice Q13': ('F', 'pl', NUM, 'present', 'rings'), 'practice Q14': ('F', 'pl', {'inprogress'}, '', 'astronomers'),
    'practice Q15': ('F', 'sg', NUM, 'present', 'orchestra'), 'practice Q16': ('F', 'pl', {'present'}, '', 'dozens of species'),
    'practice Q17': ('F', 'pl', {'would'}, '', 'machines'), 'practice Q18': ('ING', '', ANY, '', ''),
    'practice Q19': ('F', 'sg', NUM, 'present', 'argument'), 'practice Q20': ('F', 'pl', NUM, 'present', 'dials'),
    'exit E1': ('F', 'sg', NUM, 'present', 'collection'), 'exit E2': ('F', 'sg', {'upto'}, '', 'system'), 'exit E3': ('F', 'pl', ANY, '', 'glassmakers'),
}
# "What would you check first?" items: the answer is worked out from the four forms, with the sheet's own rule.
FIRST = ['choose tiG1', 'choose tiG2', 'choose tiG3', 'choose tiG4']
CHECKS = ['Singular or plural', 'The time', 'A real verb']
#  tap the subject: the head word of the subject and its number
SUBJ_SPEC = {'tiS1': ('shelves', 'pl'), 'tiS2': ('singer', 'sg'), 'tiS3': ('pines', 'pl'), 'tiS4': ('coach', 'sg'),
             'skA1': ('pile', 'sg'), 'skA2': ('painters', 'pl'), 'skA3': ('oaks', 'pl'), 'skA4': ('director', 'sg'),
             'skA5': ('reasons', 'pl'), 'skA6': ('results', 'pl')}
PRACTICE_MIX = {'Find the subject': 7, 'Singular or plural': 5, 'Match the time': 6, 'Real verb': 2}
# Subjects of the example sentences in the prep-book chapter that was read for coverage. None of them may appear on the sheet.
AVOID = ['woodpecker', 'alan chin', 'green tea', 'mechanical pencil', 'earthenware', 'elizabethan', 'radioactiv', 'pigeon', 'mariana',
         'genetically', 'charades', 'theater company', 'goodall', 'amy tan', 'kingston', 'florida', 'algonquin', 'galax', 'erdrich', 'thelonious',
         'punic', 'tribune', 'carnegie', 'vanderbilt', 'lead paint', 'peacock', 'edmund wilson', 'tomato', 'forestry', 'martha graham', 'fireside',
         'washington monument', 'gift tower', 'dinosaur', 'yucat', 'shakespeare', 'hamlet', 'preservative', 'vaccine', 'seneca falls', 'santa fe',
         'kite', 'concorde', 'prefab', 'joffrey', 'basket weaving', 'pangaea', 'racine', 'corneille', 'yurt', 'lincoln', 'inclined to help']
DASH = chr(8212)


def fits(t, spec):
    """Does a tagged choice meet the statement? With NUM, the time is left out here on purpose: number alone has to decide."""
    form, num, times = spec[0], spec[1], spec[2]
    if t['form'] != form:
        return False
    if form != 'F':
        return True
    if t['num'] not in ('any', num):
        return False
    if times is ANY or times == NUM:
        return True
    return t['time'] in times


def first_check(choices):
    tags = [tag(c) for c in choices]
    if any(t['form'] != 'F' for t in tags):
        return 2
    nums = {t['num'] for t in tags}
    return 0 if {'sg', 'pl'} <= nums else 1


# ---------------------------------------------------------------- the data
def load():
    import lib, content_verbs as C
    tabs, key = C.build_tabs()
    rows = C.practice_questions()
    copy_text = html.unescape(re.sub(r'<[^>]+>', ' ', ' '.join(tabs.values())))
    return {'items': copy.deepcopy(lib.ITEMS), 'skill': copy.deepcopy(lib.SKILL), 'subj': copy.deepcopy(C.SUBJ),
            'why': {'practice Q%d' % (i + 1): r[5] for i, r in enumerate(rows)}, 'skills': [r[3] for r in rows],
            'key': key, 'order': C.SKILL_ORDER, 'copy': copy_text, 'file': C.FILE}


def check(D):
    """Returns a list of (code, message). Codes: KEY, FIT, TAG, SPEC, WHY, SUBJ, MIX, BAL, ROW, DUP, AVOID, DASH, FIRST."""
    out = []
    seen = set()
    for it in D['items']:
        w = it['where']
        if len(set(it['choices'])) != len(it['choices']):
            out.append(('DUP', w + ': two choices are the same'))
        if it['text'] in seen:
            out.append(('DUP', w + ': the same sentence is used twice'))
        seen.add(it['text'])
        if w in FIRST:
            try:
                want = first_check(it['text'].replace('Choices:', '').split(','))
            except KeyError as e:
                out.append(('TAG', '%s: %s' % (w, e))); continue
            if it['choices'] != CHECKS:
                out.append(('FIRST', w + ': the three buttons changed'))
            if want != it['ans']:
                out.append(('KEY', '%s: the forms call for "%s" but the key says "%s"' % (w, CHECKS[want], it['choices'][it['ans']])))
            continue
        if w not in SPEC:
            out.append(('SPEC', w + ': no statement of what this blank needs')); continue
        spec = SPEC[w]
        if it['text'].count('_____') != 1:
            out.append(('SPEC', w + ': the text needs exactly one blank'))
        try:
            tags = [tag(c) for c in it['choices']]
        except KeyError as e:
            out.append(('TAG', '%s: %s' % (w, e))); continue
        ok = [i for i, t in enumerate(tags) if fits(t, spec)]
        if len(ok) != 1:
            out.append(('FIT', '%s: %d choices fit (%s); exactly one should' % (w, len(ok), ', '.join(it['choices'][i] for i in ok) or 'none')))
        elif ok[0] != it['ans']:
            out.append(('KEY', '%s: "%s" fits, but the key says "%s"' % (w, it['choices'][ok[0]], it['choices'][it['ans']])))
        elif spec[2] == NUM:
            if tags[ok[0]]['time'] != spec[3]:
                out.append(('FIT', '%s: the keyed choice "%s" has the wrong time for the text' % (w, it['choices'][ok[0]])))
            if any(t['num'] == 'any' for i, t in enumerate(tags) if i != ok[0]):
                out.append(('FIT', w + ': a wrong choice fits either number, so number alone does not decide'))
        why = D['why'].get(w, '')
        m = re.search(r'The other three choices are (plural|singular)', why)
        if m and (spec[2] != NUM or spec[1] != ('sg' if m.group(1) == 'plural' else 'pl') or len(it['choices']) != 4):
            out.append(('WHY', w + ': the explanation says the other three choices are %s, and that does not match' % m.group(1)))
    for w in list(SPEC) + FIRST:
        if w not in {it['where'] for it in D['items']}:
            out.append(('SPEC', w + ': a statement with no item on the sheet'))
    # tap the subject
    for sj in D['subj']:
        sid = sj['id']
        if sid not in SUBJ_SPEC:
            out.append(('SUBJ', sid + ': no subject on record')); continue
        head, num = SUBJ_SPEC[sid]
        has = [i for i, piece in enumerate(sj['pieces']) if re.search(r'\b%s\b' % head, piece.lower())]
        if has != [sj['ans']]:
            out.append(('SUBJ', '%s: the subject "%s" is in piece %s, but the key is piece %d' % (sid, head, has, sj['ans'])))
        try:
            t = tag(sj['verb'])
        except KeyError as e:
            out.append(('TAG', '%s: %s' % (sid, e))); continue
        if t['form'] != 'F' or t['num'] != num:
            out.append(('SUBJ', '%s: the boxed verb "%s" does not show the number of "%s"' % (sid, sj['verb'], head)))
        piece = sj['pieces'][sj['ans']] if 0 <= sj['ans'] < len(sj['pieces']) else ''
        if sj['core'].lower() != (piece + ' ' + sj['verb']).lower():
            out.append(('SUBJ', '%s: the answer line "%s" is not the keyed piece and the verb' % (sid, sj['core'])))
    for sid in SUBJ_SPEC:
        if sid not in {sj['id'] for sj in D['subj']}:
            out.append(('SUBJ', sid + ': on record but not on the sheet'))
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
    for sj in D['subj']:
        m = re.search(r'<div class="sk lift subjq" id="%s" data-extra="(\d+)" data-core="([^"]*)"' % sj['id'], page)
        if not m or int(m.group(1)) != sj['ans'] or html.unescape(m.group(2)) != sj['core']:
            out.append(('PAGE', sj['id'] + ': the key on the page does not match the content'))
        else:
            block = page[m.start():page.index('<div class="lift-left">', m.start())]
            if len(re.findall(r'class="lift-seg"', block)) != len(sj['pieces']) or block.count('<b class="vb">') != 1:
                out.append(('PAGE', sj['id'] + ': the pieces on the page do not match the content'))
    text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', page, flags=re.S)))
    if DASH in text:
        out.append(('DASH', 'an em dash in the text of the built page'))
    return out


# ---------------------------------------------------------------- planted errors
def other_forms(choice, spec):
    """Other strings that the tagger knows and that fit the same statement: used to plant a second right answer."""
    w = choice.split()
    lemma = None
    for table in (SFORM, BASE, PAST, PP, ING):
        if w[-1] in table:
            lemma = table[w[-1]]; break
    if lemma is None or lemma[0] == 'be':
        return ['is', 'are', 'was', 'were', 'has been', 'have been', 'being', 'to be']
    b, s3, past, pp, ing = lemma
    return [b, s3, past, 'has ' + pp, 'have ' + pp, 'had ' + pp, 'will ' + b, 'would ' + b, 'is ' + ing, 'are ' + ing, 'was ' + ing, 'were ' + ing, ing, 'to ' + b]


def planted(D, page_path):
    runs = []       # (label, the code that has to fire, caught?)

    def run(label, code, mutate, page=None):
        E = copy.deepcopy(D)
        mutate(E)
        probs = check(E) if page is None else check_page(E, page)
        runs.append((label, code, any(c == code for c, _ in probs)))

    for n, it in enumerate(D['items']):
        w = it['where']
        for j in range(len(it['choices'])):                      # 1. the key moved to each other choice
            if j != it['ans']:
                run('%s: key moved to "%s"' % (w, it['choices'][j]), 'KEY', lambda E, n=n, j=j: E['items'][n].update(ans=j))
        if w in FIRST:
            continue
        spec = SPEC[w]
        wrong = [j for j in range(len(it['choices'])) if j != it['ans']]
        # 2. a second choice that also fits is planted in place of a wrong one
        alts = [f for f in other_forms(it['choices'][it['ans']], spec) if f not in it['choices'] and fits(tag(f), spec)]
        if alts:
            def two(E, n=n, j=wrong[0], f=alts[0]):
                E['items'][n]['choices'][j] = f
            run('%s: a second choice that fits ("%s")' % (w, alts[0]), 'FIT', two)
        # 3. the right choice is replaced by a form that does not fit
        bad = [f for f in other_forms(it['choices'][it['ans']], spec) if f not in it['choices'] and not fits(tag(f), spec)]
        def none(E, n=n, f=bad[0]):
            E['items'][n]['choices'][E['items'][n]['ans']] = f
        run('%s: the right choice replaced by "%s"' % (w, bad[0]), 'FIT', none)
    for n, sj in enumerate(D['subj']):                           # 4. tap the subject: key moved, and the verb's number flipped
        for j in range(len(sj['pieces'])):
            if j != sj['ans']:
                run('%s: subject moved to "%s"' % (sj['id'], sj['pieces'][j]), 'SUBJ', lambda E, n=n, j=j: E['subj'][n].update(ans=j))
        t = tag(sj['verb']); lemma = SFORM.get(sj['verb']) or BASE.get(sj['verb'])
        flip = {'is': 'are', 'are': 'is'}.get(sj['verb']) or (lemma[0] if t['num'] == 'sg' else lemma[1])
        run('%s: boxed verb changed to "%s"' % (sj['id'], flip), 'SUBJ', lambda E, n=n, f=flip: E['subj'][n].update(verb=f))
    # 5. the sheet as a whole
    def swap_why(E):
        E['why']['practice Q1'] = E['why']['practice Q1'].replace('are plural', 'are singular')
    run('Q1 explanation says the other choices are singular', 'WHY', swap_why)
    run('a practice question retagged as another skill', 'MIX', lambda E: E['skills'].__setitem__(0, 'Real verb'))
    run('a scored skill item dropped', 'MIX', lambda E: E['skill'].pop())
    run('a prep-book subject in the copy', 'AVOID', lambda E: E.update(copy=E['copy'] + ' The woodpecker taps.'))
    run('an em dash in the copy', 'DASH', lambda E: E.update(copy=E['copy'] + ' one ' + DASH + ' two'))
    run('a sentence used twice', 'DUP', lambda E: E['items'][20].update(text=E['items'][0]['text']))
    def move_right(E, q, to):
        prac = [it for it in E['items'] if it['where'].startswith('practice')]
        it = prac[q - 1]; right = it['choices'][it['ans']]
        it['choices'].remove(right); it['choices'].insert(to, right); it['ans'] = to; E['key'][q - 1]['ans'] = to

    def same_letter(E):                 # Q4 and Q5 key A; move Q6 to A and Q10 to D, so the counts stay five each
        move_right(E, 6, 0); move_right(E, 10, 3)
    run('three practice answers in a row under one letter', 'ROW', same_letter)
    run('practice answers out of balance', 'BAL', lambda E: move_right(E, 6, 0))
    run('a "what to check first" item dropped', 'SPEC', lambda E: E['items'].pop(3))
    run('a practice question dropped', 'SPEC', lambda E: E['items'].pop(-4))
    # 6. the built page changed by hand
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
        page_run('page: an exit key changed', 'id="exit2" data-ans="2"', 'id="exit2" data-ans="1"')
        page_run('page: a tap-the-subject key changed', 'id="skA3" data-extra="2"', 'id="skA3" data-extra="0"')
        page_run('page: an inline key changed', '<div class="lq" data-ans="1"', '<div class="lq" data-ans="3"')
        page_run('page: a quick-choice button reworded', '>rises</button>', '>rose</button>')
    return runs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    page = args[0] if args else None
    D = load()
    probs = check(D) + (check_page(D, page) if page else [])
    n_mc = len(D['items'])
    print('%d multiple-choice items, %d tap-the-subject items, %d statements on record' % (n_mc, len(D['subj']), len(SPEC) + len(FIRST) + len(SUBJ_SPEC)))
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
