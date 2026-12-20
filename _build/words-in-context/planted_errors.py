"""Planted-error run for the Words in Context: Strategy checker.

    python3 planted_errors.py <wic_strategy_items.json> <built sheet .html> <folder with the three Words in Context sets>

Each case plants one mistake in a copy of the sheet or of its item data, runs verify_wic.py on the copy,
and expects the checker to fail with a message that names the mistake. The untouched sheet must pass.
"""
import sys, os, re, json, copy, subprocess, tempfile, shutil
ITEMS, SHEET, SETS = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
H0 = open(SHEET, encoding='utf-8').read()
D0 = json.load(open(ITEMS, encoding='utf-8'))
tmp = tempfile.mkdtemp()


def run(h, d):
    hp, dp = os.path.join(tmp, os.path.basename(SHEET)), os.path.join(tmp, 'items.json')
    open(hp, 'w', encoding='utf-8').write(h)
    json.dump(d, open(dp, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_wic.py'), dp, hp, SETS], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def sub(h, old, new, count=1):
    assert h.count(old) >= 1, 'planted-error setup: text not found: ' + old[:60]
    return h.replace(old, new, count)


def meta(d, where):
    return next(m for m in d['meta'] if m['where'] == where)


def both(h, d, where, old, new):
    """Change a choice on the page and in the data, so only the checks about the word itself can catch it."""
    m = meta(d, where)
    i = m['choices'].index(old); m['choices'][i] = new
    if m['key'] == old: m['key'] = new
    for it in d['items']:
        if it['where'] == where: it['choices'][i] = new
    n = int(where.split('Q')[1])
    blk = re.search(r'<div class="q" id="q%d">.*?<div class="q-why"' % n, h, re.S)
    h = h[:blk.start()] + blk.group(0).replace('<span class="hl-zone">%s</span>' % old, '<span class="hl-zone">%s</span>' % new) + h[blk.end():]
    return h, d


CASES = []
def case(name, expect):
    def deco(f):
        CASES.append((name, expect, f)); return f
    return deco

@case('answer key changed for practice question 4', 'key for question 4 does not match')
def _(h, d): return re.sub(r'(\{"n": 4, "ans": )(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 4), h, count=1), d
@case('answer position changed on an inline lesson question', 'the page and the data differ')
def _(h, d): return re.sub(r'<div class="lq" data-ans="(\d)">', lambda m: '<div class="lq" data-ans="%d">' % ((int(m.group(1)) + 1) % 4), h, count=1), d
@case('answer position changed on a type-your-word item', 'skC2: the page and the data differ')
def _(h, d): return re.sub(r'(id="skC2" data-ans=")(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 4), h), d
@case('answer position changed on a tap-the-clue item', 'skA3: answer position on the page differs')
def _(h, d): return re.sub(r'(id="skA3" data-ans=")(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 3), h), d
@case('answer position changed on an exit question', 'exit question 2: the page and the data differ')
def _(h, d): return re.sub(r'(id="exit2" data-ans=")(\d)', lambda m: m.group(1) + str((int(m.group(2)) + 1) % 4), h), d
@case('a choice reworded on the page only', 'question 1: choices on the page differ')
def _(h, d): return sub(h, '<span class="hl-zone">concise</span>', '<span class="hl-zone">succinct</span>'), d
@case('practice text edited on the page only', 'question 2: text on the page differs')
def _(h, d): return sub(h, 'Since the island has no rivers or lakes', 'Since the island has few rivers or lakes'), d
@case('em dash in the copy', 'em dash in the text')
def _(h, d): return sub(h, 'This sheet teaches that method.', 'This sheet teaches that method \u2014 step by step.'), d
@case('exclamation point in the copy', 'exclamation point in the text')
def _(h, d): return sub(h, 'This sheet teaches that method.', 'This sheet teaches that method!'), d
@case('study word in running text', 'study words in the text of the sheet: Prudent')
def _(h, d): return sub(h, 'a careful writer', 'a prudent writer'), d
@case('a form of a study word in running text', 'study words in the text of the sheet: Hinder')
def _(h, d): return sub(h, 'This sheet teaches that method.', 'This sheet teaches that method. Nothing hindered it.'), d
@case('link to a tab that does not exist', 'which does not exist')
def _(h, d): return sub(h, 'id="tab-tips"', 'id="tab-tipz"'), d
@case('a closing div removed', 'unbalanced div tags')
def _(h, d):
    i = h.index('<div class="q" id="q1">'); j = h.index('</div>', i)
    return h[:j] + h[j + 6:], d
@case('question count in the copy changed', 'the copy says the sets hold 120 questions')
def _(h, d): return sub(h, '120 more questions', '150 more questions'), d
@case('word-list count in the copy changed', 'the word list count in the copy does not match')
def _(h, d): return sub(h, 'These 40 words', 'These 45 words'), d
@case('link to a sheet that is not in the folder', 'link to a sheet that is not in the folder')
def _(h, d): return h.replace('/SAT-Grammar-1-Transitions.html"', '/SAT-Grammar-1-Transition.html"'), d
@case('study word used as a choice', 'uses the study word [\'Intricate\']')
def _(h, d): return both(h, d, 'practice Q1', 'elaborate', 'intricate')
@case('a form of a study word used as a choice', 'uses the study word [\'Impede\']')
def _(h, d): return both(h, d, 'practice Q14', 'stalled', 'impeded')
@case('the same choice twice in one question', 'practice Q2: four different choices needed')
def _(h, d): return both(h, d, 'practice Q2', 'stagnant', 'abundant')
@case('a choice repeated in another question', 'a choice is used in more than one item: elaborate')
def _(h, d): return both(h, d, 'practice Q2', 'stagnant', 'elaborate')
@case('an answer reused as a choice in another question', 'an answer is used in more than one item: boon')
def _(h, d): return both(h, d, 'practice Q2', 'stagnant', 'boon')
@case('a choice that is an answer choice in the practice sets', 'a choice here is an answer choice in the practice sets')
def _(h, d): return both(h, d, 'practice Q2', 'stagnant', 'skilled')
@case('a correct answer that is an answer choice in the practice sets', 'a correct answer or list word here is an answer choice in the practice sets')
def _(h, d): return both(h, d, 'practice Q2', 'scarce', 'skilled')
@case('clue that is not in the text', 'practice Q5: the clue is not in the text word for word')
def _(h, d): meta(d, 'practice Q5')['clue'] = 'growers picked hardly a third of their usual crop'; return h, d
@case('blank missing from a question', 'practice Q3: a blank question needs exactly one blank')
def _(h, d): meta(d, 'practice Q3')['text'] = meta(d, 'practice Q3')['text'].replace('_____', 'resistance'); return h, d
@case('two blanks in a question', 'practice Q4: a blank question needs exactly one blank')
def _(h, d): meta(d, 'practice Q4')['text'] = meta(d, 'practice Q4')['text'].replace('small laboratory', 'small _____'); return h, d
@case('the plain word is one of the choices', 'practice Q2: the plain word "abundant" is one of the choices')
def _(h, d): meta(d, 'practice Q2')['mine'] = 'abundant'; return h, d
@case('the tested word is used twice in a meaning question', 'the tested word should be in the text exactly once')
def _(h, d): m = meta(d, 'practice Q11'); m['text'] = m['text'].replace('late arrivals', 'marked arrivals'); return h, d
@case('answer letters out of balance', 'practice answers should be five of each letter')
def _(h, d):
    m = meta(d, 'practice Q1'); a = m['ans']; b = (a + 1) % 4
    m['choices'][a], m['choices'][b] = m['choices'][b], m['choices'][a]; m['ans'] = b
    return h, d
@case('three answers in a row with one letter', 'three practice answers in a row share a letter')
def _(h, d):
    p = [m for m in d['meta'] if m['group'] == 'practice']
    for m in p[:3]:
        k = m['choices'].index(m['key']); m['choices'][k], m['choices'][0] = m['choices'][0], m['choices'][k]; m['ans'] = 0
    return h, d
@case('an answer missing from the word list', 'answers missing from the word list')
def _(h, d): d['gloss'] = [g for g in d['gloss'] if g[0] != 'boon']; return h, d
@case('a list word that is not an answer', 'list words that are not an answer on the sheet')
def _(h, d): d['gloss'] = sorted(d['gloss'] + [['pivotal', 'very important']]); return h, d
@case('word list out of order', 'alphabetical order')
def _(h, d): d['gloss'][0], d['gloss'][1] = d['gloss'][1], d['gloss'][0]; return h, d
@case('the explanation bolds a different choice', 'practice Q1: the explanation')
def _(h, d): return sub(h, '<strong>Concise</strong> means', '<strong>Elaborate</strong> means'), d
@case('the explanation skips one of the choices', "practice Q1: the explanation does not mention ['technical']")
def _(h, d): return re.sub(r'<em>Technical</em> fits the topic of a telescope, but the clue is about length\. ', '', h, count=1), d
@case('the explanation does not quote the clue', 'practice Q4: the explanation does not quote the clue')
def _(h, d):
    i = h.index('id="why4"'); j = h.index('</div>', i)
    return h[:i] + h[i:j].replace('it had won three new grants and doubled its staff', 'the grants and the new staff') + h[j:], d
@case('a type-your-word item loses a note', 'skC4: each of the other three choices needs its own note')
def _(h, d):
    i = h.index('id="skC4"'); j = h.index('<div class="sk-fb">', i)
    return h[:i] + re.sub(r'data-note="[^"]{5,}"', 'data-note=""', h[i:j], count=1) + h[j:], d
@case('timer length changed', 'timer: 1200 seconds')
def _(h, d): return re.sub(r'\bTIME = 1200', 'TIME = 900', h, count=1), d

code, out = run(H0, copy.deepcopy(D0))
print('untouched sheet: %s' % ('passes' if code == 0 else 'FAILS\n' + out))
caught = 0
for name, expect, f in CASES:
    h, d = f(H0, copy.deepcopy(D0))
    assert h != H0 or d != D0, 'planted-error setup changed nothing: ' + name
    code, out = run(h, d)
    hit = code == 1 and expect in out
    caught += hit
    print('%s  %s' % ('caught' if hit else 'MISSED', name))
    if not hit:
        print('        expected: %s\n        got: %s' % (expect, ' | '.join(l for l in out.splitlines() if l.startswith('FAIL'))[:400]))
shutil.rmtree(tmp)
print('%d planted errors, %d caught' % (len(CASES), caught))
sys.exit(0 if code is not None and caught == len(CASES) else 1)
