#!/usr/bin/env python3
"""Planted-error test for the checker of ACT Reading: One Passage, Three Strategies.

    python3 planted_errors.py <built sheet .html>

Makes one deliberate mistake at a time in a copy of the built page (a moved key, a proof sentence that is off
by one, a changed year, a question asked before its paragraph is uncovered, an ACT number that is out of date,
an em dash, and so on) and confirms that verify_act_reading.py reports it. Each planted error also names the
check that is expected to catch it, so a mistake that is caught only by accident shows up here.
The page itself is never changed. Standard library only.
"""
import json
import re
import shutil
import sys

import verify_act_reading as V

BLOCK = re.compile(r'(<script type="application/json" id="ar-data">)(.*?)(</script>)', re.S)


def with_data(page, fn):
    m = BLOCK.search(page)
    D = json.loads(m.group(2).replace('<\\/', '</'))
    fn(D)
    return page[:m.start(2)] + json.dumps(D, ensure_ascii=False).replace('</', '<\\/') + page[m.end(2):]


def sub(page, old, new, count=1, at_least=None):
    n = page.count(old)
    assert (n >= at_least) if at_least else (n == count), 'planted error could not be made: %r is in the page %d times' % (old[:50], n)
    return page.replace(old, new)


def q(D, n):
    return D['questions'][n - 1]


def steps(D, k):
    return D['runs'][k]['steps']


def move_key(n):
    """Key another choice, keeping the explanations attached to the same choices."""
    def f(D):
        x = q(D, n)
        old, new = x['ans'], (x['ans'] + 1) % 4
        x['wrong'][str(old)] = x['wrong'].pop(str(new))
        x['ans'] = new
    return f


def swap_key_position(n):
    """Reorder the choices so the right answer sits under another letter (content still right, letter changed)."""
    def f(D):
        x = q(D, n)
        a, b = x['ans'], (x['ans'] + 2) % 4
        x['choices'][a], x['choices'][b] = x['choices'][b], x['choices'][a]
        x['wrong'][str(a)] = x['wrong'].pop(str(b))
        x['ans'] = b
    return f


def shift_proof(n):
    def f(D):
        x = q(D, n)
        p, s = x['model'][0].split('.')
        new = '%s.%d' % (p, int(s) + 1)
        if new in x['model'] or new not in D['sents']:
            new = '%s.%d' % (p, int(s) - 1)
        x['also'] = [a for a in x['also'] if a != new]
        x['model'][0] = new
    return f


def set_q(n, **kw):
    def f(D):
        q(D, n).update(kw)
    return f


def edit_q(n, fn):
    def f(D):
        fn(q(D, n))
    return f


def edit_steps(k, fn):
    def f(D):
        fn(steps(D, k))
    return f


def swap_steps(k, n1, n2):
    def f(st):
        i = next(i for i, s in enumerate(st) if s.get('t') == 'q' and s['n'] == n1)
        j = next(i for i, s in enumerate(st) if s.get('t') == 'q' and s['n'] == n2)
        st[i], st[j] = st[j], st[i]
    return edit_steps(k, f)


def pp_move_early(st):
    i = next(i for i, s in enumerate(st) if s.get('t') == 'q' and s['n'] == 6)
    s6 = st.pop(i)
    j = next(i for i, s in enumerate(st) if s.get('t') == 'read' and s['para'] == 4)
    s6['upto'] = 4
    s6['focus'] = [4]
    st.insert(j + 1, s6)


def pp_cover_proof(st):
    next(s for s in st if s.get('t') == 'q' and s['n'] == 4)['upto'] = 2


def pp_move_late(st):
    i = next(i for i, s in enumerate(st) if s.get('t') == 'q' and s['n'] == 3)
    s3 = st.pop(i)
    s3['upto'] = 7
    st.insert(len(st) - 1, s3)


def step_text(k, old, new):
    def f(st):
        hit = [s for s in st if old in s.get('html', '')]
        assert len(hit) == 1, 'step text %r found %d times' % (old, len(hit))
        hit[0]['html'] = hit[0]['html'].replace(old, new)
    return edit_steps(k, f)


def drop_q(k, n):
    def f(st):
        st[:] = [s for s in st if not (s.get('t') == 'q' and s['n'] == n)]
    return edit_steps(k, f)


def dup_q(k, n, instead_of):
    def f(st):
        for s in st:
            if s.get('t') == 'q' and s['n'] == instead_of:
                s['n'] = n
    return edit_steps(k, f)


def wrong_of(x, which=0):
    return x['wrong'][sorted(x['wrong'])[which]]


PLANTED = []


def plant(name, expect, fn, data=True, node=False):
    PLANTED.append((name, expect, (lambda page: with_data(page, fn)) if data else fn, node))


# ---------------------------------------------------------------- answers
for n in range(1, 10):
    plant('Q%d is keyed to another choice' % n, 'Q%d key letter agrees with the checker' % n, move_key(n))
    plant('Q%d: choices reordered, so the answer has a new letter' % n, 'Q%d key letter agrees with the checker' % n, swap_key_position(n))
    plant('Q%d: model proof is off by one sentence' % n, 'Q%d model proof ids are the ones the checker expects' % n, shift_proof(n))
plant('Q2: the keyed choice is reworded to say something else', 'Q2 keyed choice says what the checker expects',
      edit_q(2, lambda x: x['choices'].__setitem__(x['ans'], 'wanted to learn how old the oldest pines near Flagstaff were.')))
plant('Q5: a proof id that does not exist', 'Q5 proof sentence 9.9 exists', edit_q(5, lambda x: x['model'].__setitem__(0, '9.9')))
plant('Q7: a supporting sentence is also a model sentence', 'Q7 supporting sentences are not also model sentences', edit_q(7, lambda x: x['also'].append(x['model'][0])))
plant('Q9: four model proof sentences', 'Q9 has one to three model proof sentences', edit_q(9, lambda x: x['model'].append('6.2')))
plant('Q4: two choices are the same', 'Q4 choices differ', edit_q(4, lambda x: x['choices'].__setitem__((x['ans'] + 1) % 4, x['choices'][(x['ans'] + 2) % 4])))
plant('Q6: a choice loses its period', 'Q6 choices end with a period', edit_q(6, lambda x: x['choices'].__setitem__(0, x['choices'][0].rstrip('.'))))
plant('Q8: only three choices', 'Q8 has four choices', edit_q(8, lambda x: (x['choices'].pop(), x['wrong'].pop('3', None))))
plant('Q1: the key is padded so it is the longest once too often', 'the key is the longest choice in one to three questions',
      edit_q(1, lambda x: x['choices'].__setitem__(x['ans'], x['choices'][x['ans']].rstrip('.') + ' for dating the ruins.')))
plant('Q3: a choice is a word used in the passage', 'Q3: no choice is a word from the passage', edit_q(3, lambda x: x['choices'].__setitem__((x['ans'] + 1) % 4, 'counting.')))
# ---------------------------------------------------------------- explanations and labels
plant('Q2: an unknown label on a choice', 'Q2 choice', edit_q(2, lambda x: wrong_of(x).__setitem__(0, 'weird')))
plant('Q4: an empty explanation', 'has an explanation', edit_q(4, lambda x: wrong_of(x, 1).__setitem__(1, '')))
plant('Q6: one choice has no explanation', 'Q6 every other choice has an explanation', edit_q(6, lambda x: x['wrong'].pop(sorted(x['wrong'])[0])))
plant('Q1: the only "One part only" label is replaced', 'each of the six labels is used by some choice',
      edit_q(1, lambda x: [w.__setitem__(0, 'opposite') for w in x['wrong'].values() if w[0] == 'part']))
plant('Q3: a word question uses another label', 'Q3 (a word question) labels each other choice', edit_q(3, lambda x: wrong_of(x).__setitem__(0, 'absent')))
plant('Q6: a detail question uses the whole-passage label', 'Q6 does not use the whole-passage label', edit_q(6, lambda x: wrong_of(x).__setitem__(0, 'part')))
plant('Q1: the reason quotes words that are not in the passage', 'quoted words are in the passage',
      edit_q(1, lambda x: x.__setitem__('right', x['right'] + ' The passage calls this <em>a lucky accident of history</em>.')))
plant('Q4: the reason misquotes the passage', 'quoted words are in the passage',
      edit_q(4, lambda x: x.__setitem__('right', x['right'].replace('<em>is not the same as dating them</em>', '<em>is never the same as dating them</em>'))))
plant('Q6: an explanation gives a year the passage does not', 'number 1931 is in the passage', edit_q(6, lambda x: wrong_of(x).__setitem__(1, wrong_of(x)[1] + ' That was in 1931.')))
plant('Q5: an explanation names a letter', 'explanation does not name a letter', edit_q(5, lambda x: wrong_of(x).__setitem__(1, wrong_of(x)[1] + ' Compare it with choice A.')))
plant('a seventh label is added', 'six labels for a choice that does not work', lambda D: D['fails'].__setitem__('other', ['Other', 'Something else.']))
plant('Game Plan lists a label under another name', 'Game Plan lists the same six labels',
      lambda page: sub(page, '<div class="fail"><b>Opposite</b>', '<div class="fail"><b>Reversed</b>'), data=False)
# ---------------------------------------------------------------- question shape
plant('Q9 is filed under another ACT category', 'Q9 category is IKI', set_q(9, cat='KID'))
plant('Q7 is filed under Craft and Structure (too many for the ACT range)', 'share of the nine questions', set_q(7, cat='CS'))
plant('Q2 is marked as needing the whole passage', 'Q2 stem needs: scan', set_q(2, needs='whole'))
plant('Q3: the stem names the wrong paragraph', 'Q3 stem names its paragraph', edit_q(3, lambda x: x.__setitem__('stem', x['stem'].replace('fourth paragraph', 'fifth paragraph'))))
plant('Q8: the stem no longer names a paragraph', 'Q8 stem names its paragraph', edit_q(8, lambda x: x.__setitem__('stem', x['stem'].replace('The last paragraph', 'The ending'))))
plant('Q1: a whole-passage stem names a paragraph', 'Q1 stem names no paragraph', edit_q(1, lambda x: x.__setitem__('stem', 'The main idea of the first paragraph is that:')))
plant('Q6: the scan word is not in the stem', 'Q6 scan word is in the stem', set_q(6, scan='Pueblo Bonito'))
plant('Q5: the scan word is not in the passage', 'Q5 scan word is in the', set_q(5, scan='dendrochronology'))
plant('Q3: "where" points to another paragraph', 'Q3 "where" names each proof paragraph', set_q(3, where='paragraph 5, the sentence after the word'))
plant('Q1: the sort note belongs to another group', 'Q1 sort note opens with its group name', edit_q(1, lambda x: x.__setitem__('sort_note', 'Names the place. The stem gives the paragraph.')))
plant('Q4: no note for Questions First', 'Q4 has a note for qf', edit_q(4, lambda x: x['how'].__setitem__('qf', '')))
plant('the category names are changed', 'categories shown are the three ACT names', lambda D: D['cats'].__setitem__('CS', 'Craft & Structure'))
# ---------------------------------------------------------------- passage
plant('a sentence is cut from the data (ids would shift)', 'sentences per paragraph are as the checker expects', lambda D: D['sents'].pop('2.7'))
plant('the passage on one tab differs from the others', 'qf tab: passage text is the same as the data',
      lambda page: (lambda i: page[:i] + page[i:].replace('in 1894 to help', 'in 1895 to help', 1))(page.index('<div id="tab-qf"')), data=False)
plant('a sentence is not a tap target on one tab', 'pp tab: every sentence is a tap target',
      lambda page: (lambda i: page[:i] + page[i:].replace('<span class="sent" data-s="3.3">', '<span data-s="3.3">', 1))(page.index('<div id="tab-pp"')), data=False)
plant('a year is changed everywhere in the passage (1904 becomes 1905)', 'fact in sentence 2.7', lambda page: sub(page, 'In 1904 he began', 'In 1905 he began', at_least=4), data=False)
plant('the length of the floating record is changed everywhere', 'fact in sentence 4.2', lambda page: sub(page, 'a sequence 585 years long', 'a sequence 558 years long', at_least=4), data=False)
plant('the overlap is changed everywhere', 'fact in sentence 6.2', lambda page: sub(page, 'overlapped by twenty-six years', 'overlapped by sixteen years', at_least=4), data=False)
plant('the date of the find is changed everywhere', 'fact in sentence 5.6', lambda page: sub(page, 'June 22, 1929', 'June 12, 1929', at_least=4), data=False)
plant('the closing count of years is changed everywhere', 'fact in sentence 7.5', lambda page: sub(page, 'twenty-five years of patient measurement', 'thirty years of patient measurement', at_least=4), data=False)
plant('the note that the passage was written for this sheet is dropped', 'the passage is marked as written for this sheet',
      lambda page: sub(page, 'this passage was written by Learning Curve Collective for this sheet', 'from a published article', at_least=3), data=False)
plant('one model label is missing', 'seven model labels for the passage map', lambda D: D['labels'].pop())
plant('a label gives a number that is not in the passage', 'label number 1620 is in the passage', lambda D: D['labels'].__setitem__(3, D['labels'][3].replace('1260', '1620')))
# ---------------------------------------------------------------- the three strategies
plant('Passage First: two questions out of printed order', 'Passage First: label the passage, then the questions in printed order', swap_steps('pf', 3, 4))
plant('Passage First: a question is missing', 'pf asks each of the nine questions once', drop_q('pf', 9))
plant('Questions First: a question is asked twice and another never', 'qf asks each of the nine questions once', dup_q('qf', 5, 6))
plant('Questions First: a scan stem is taken before a place stem', 'Questions First: place stems, then scan stems, then whole-passage stems', swap_steps('qf', 8, 2))
plant('Questions First: a whole-passage stem is taken early', 'Questions First: place stems, then scan stems, then whole-passage stems', swap_steps('qf', 1, 7))
plant('Questions First: place stems do not go down the passage', 'Questions First: place stems go down the passage once', swap_steps('qf', 4, 3))
plant('Questions First: the group 1 note lists another order', 'Questions First: group 1 note lists its questions in order', step_text('qf', 'Questions 4, 3 and 8', 'Questions 3, 4 and 8'))
plant('Questions First: the group 2 note lists another order', 'Questions First: group 2 note lists its questions in order', step_text('qf', 'Questions 2, 5, 6 and 7', 'Questions 2, 6, 5 and 7'))
plant('Questions First: the group 3 note names the wrong paragraphs left', 'Questions First: group 3 note names the paragraphs left to skim', step_text('qf', 'left: 1 and 6', 'left: 1 and 5'))
plant('Questions First: the group 3 note names the wrong paragraphs read', 'Questions First: group 3 note names the paragraphs already read', step_text('qf', 'paragraphs 2, 3, 4, 5 and 7', 'paragraphs 2, 3, 4 and 7'))
plant('Questions First: the order shown after sorting differs from the steps', 'Questions First: the order of work shown after sorting is the order of the steps',
      lambda D: D['runs']['qf'].__setitem__('orderLine', re.sub(r'4', '9', D['runs']['qf']['orderLine'], count=1)))
plant('Questions First: the passage is not covered while sorting', 'Questions First: the passage is covered until the stems are sorted', edit_steps('qf', lambda st: st[1].pop('upto')))
plant('Questions First: an outlined paragraph is not the one the stem names', 'Questions First: group 1 outlines the paragraph each stem names',
      edit_steps('qf', lambda st: next(s for s in st if s.get('t') == 'q' and s['n'] == 3).__setitem__('focus', [5])))
plant('Paragraph by Paragraph: a question comes before its paragraph is read', 'Paragraph by Paragraph: Q6 is asked only after its proof is uncovered', edit_steps('pp', pp_move_early))
plant('Paragraph by Paragraph: the proof is still covered when the question is asked', 'Paragraph by Paragraph: Q4 is asked only after its proof is uncovered', edit_steps('pp', pp_cover_proof))
plant('Paragraph by Paragraph: a paragraph says a question follows, and none does', 'and that is right', edit_steps('pp', pp_move_late))
plant('Paragraph by Paragraph: a paragraph names the wrong question', 'Paragraph by Paragraph: paragraph 4 names the questions that follow it', step_text('pp', 'question 3 asks about a word', 'question 5 asks about a word'))
plant('Paragraph by Paragraph: paragraphs are read out of order', 'Paragraph by Paragraph: reads paragraphs 1 to 7 in order',
      edit_steps('pp', lambda st: [s.__setitem__('para', 8 - s['para']) for s in st if s.get('t') == 'read' and s['para'] in (1, 7)]))
plant('Paragraph by Paragraph: a whole-passage question comes before the last paragraph', 'Paragraph by Paragraph', swap_steps('pp', 1, 8))
plant('Paragraph by Paragraph: the passage is not covered at the start', 'Paragraph by Paragraph: the passage starts covered', edit_steps('pp', lambda st: st[1].__setitem__('upto', 7)))
plant('a strategy has another name in the data', 'pf is named Passage First', lambda D: D['runs']['pf'].__setitem__('name', 'Read First'))
plant('the groups for sorting are in another order', 'three groups for sorting stems', lambda D: D['bins'].reverse())
plant('a strategy has no finish step', 'starts with an introduction and ends with a finish step', edit_steps('pp', lambda st: st.pop()))
# ---------------------------------------------------------------- printed key
plant('printed key: a letter differs from the data', 'printed key Q5: letter agrees with the data',
      lambda page: (lambda i: page[:i] + re.sub(r'<span class="key-letter">[A-D]</span>', '<span class="key-letter">B</span>', page[i:], count=1))(page.index('id="key-5"')), data=False)
plant('printed key: the answer text differs from the data', 'printed key Q2: answer text agrees with the data',
      lambda page: (lambda i: page[:i] + page[i:].replace('<span class="key-text">wanted a record', '<span class="key-text">needed a record', 1))(page.index('id="key-2"')), data=False)
plant('printed key: the model proof shown is another sentence', 'printed key Q3: model proof is the same sentences',
      lambda page: (lambda i: page[:i] + page[i:].replace('He could say that a beam', 'He could not say that a beam', 1))(page.index('id="key-3"')), data=False)
plant('printed key: one entry is missing', 'printed key has nine entries', lambda page: sub(page, '<div class="key-q" id="key-9">', '<div class="key-x" id="key-9">'), data=False)
# ---------------------------------------------------------------- ACT facts
plant('Game Plan: the old 40-question, 35-minute format', 'Game Plan: 36 questions in 40 minutes', lambda page: sub(page, 'gives you 36 questions in 40 minutes', 'gives you 40 questions in 35 minutes'), data=False)
plant('Game Plan: the number of scored questions is off', 'Game Plan: 27 of the 36 scored', lambda page: sub(page, 'lists 27 of the 36 as scored', 'lists 30 of the 36 as scored'), data=False)
plant('Game Plan: a category share is off', 'Game Plan: Key Ideas and Details share', lambda page: sub(page, '<td>44 to 52 percent</td>', '<td>52 to 60 percent</td>'), data=False)
plant('Game Plan: a fact tile is off', 'Game Plan: fact tiles', lambda page: sub(page, '<div class="gp-fact"><b>9</b>', '<div class="gp-fact"><b>10</b>'), data=False)
plant('Game Plan: questions for each passage is off', 'Game Plan: four sets of 9', lambda page: sub(page, 'four sets of 9 questions', 'four sets of 10 questions'), data=False)
plant('Game Plan: the passage is called official', 'Game Plan: the passage is called ACT-style, not official', lambda page: sub(page, 'they are not taken from an official ACT', 'they are taken from an official ACT'), data=False)
plant('Game Plan: the date the facts were checked is dropped', 'Game Plan: says when the facts were checked', lambda page: sub(page, 'website in December 2026', 'website'), data=False)
plant("Game Plan: ACT's tip is misreported", 'Game Plan: ACT tips are reported as ACT gives them', lambda page: sub(page, 'read the entire passage carefully before you begin answering', 'read the questions before the passage'), data=False)
# ---------------------------------------------------------------- wording and page furniture
DASH = chr(8212)
plant('an em dash in a strategy note', 'no em dash in the page text or the data', edit_q(2, lambda x: x['how'].__setitem__('pf', x['how']['pf'].replace(', so use', ' ' + DASH + ' so use'))))
plant('an em dash on the Game Plan', 'no em dash in the page text or the data', lambda page: sub(page, 'find the proof before you choose.', 'find the proof ' + DASH + ' then choose.'), data=False)
plant('an em dash in a feedback line in the script', 'no em dash in the sheet script', lambda page: sub(page, "'Your proof matches the model.'", "'Your proof matches the model " + DASH + " well done.'", at_least=1) if "'Your proof matches the model.'" in page else sub(page, 'Your proof matches the model.', 'Your proof matches the model ' + DASH + ' well done.', at_least=1), data=False)
plant('retired wording: "trap"', 'retired wording is not used', lambda page: sub(page, 'These are common ways a choice goes off.', 'These are the traps the test sets.'), data=False)
plant('retired feedback: "Wrong."', 'retired wording is not used', lambda page: sub(page, "'<strong>Not quite.</strong> The answer is '", "'<strong>Wrong.</strong> The answer is '"), data=False)
plant('an exclamation point in feedback', 'no exclamation points in the sheet copy', lambda page: sub(page, "'<strong>Correct.</strong> The answer is '", "'<strong>Correct!</strong> The answer is '"), data=False)
plant('the trademark line names the earlier owner', 'ACT trademark line', lambda page: sub(page, 'registered trademark of ACT Education Corp.,', 'registered trademark of ACT, Inc.,'), data=False)
plant('the SAT trademark line from the shell is left in', 'no SAT trademark line left from the shell',
      lambda page: sub(page, 'The passage and questions are original to Learning Curve Collective.', 'The passage and questions are original to Learning Curve Collective. SAT&reg; is a registered trademark of College Board.'), data=False)
plant('a library link is missing', 'library links in the header and the footer', lambda page: page.replace('Back to the library', 'Home', 1), data=False)
plant('the ACT link is not https', 'link to ACT test prep', lambda page: sub(page, 'href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html"', 'href="http://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html"'), data=False)
plant('the link to the Words in Context sheet is broken', 'link to the Words in Context strategy sheet', lambda page: sub(page, 'SAT-Words-in-Context-Strategy.html"', 'SAT-Words-In-Context.html"'), data=False)
plant('a tab has no pane', 'each tab button has its pane', lambda page: sub(page, '<div id="tab-compare" class="tab-content', '<div id="tab-compar" class="tab-content'), data=False)
plant('the page title is another sheet\'s', 'page title', lambda page: sub(page, '<title>ACT Reading: One Passage, Three Strategies: Interactive Worksheet</title>', '<title>SAT Grammar 2: Sentence Boundaries: Interactive Worksheet</title>'), data=False)
plant('the saved work would share another sheet\'s storage key', "results kit is attached with this sheet's own storage key",
      lambda page: sub(page, 'lcc-rk:act-reading-one-passage-three-strategies:progress', 'lcc-rk:sat-grammar-2:progress', at_least=1), data=False)
plant('"not sure yet" is missing from the Compare choices', 'Compare: one choice for each strategy', lambda page: sub(page, '<input type="radio" name="arNext" value="unsure"', '<input type="radio" name="arNext2" value="unsure"'), data=False)
plant('the caution about later runs is dropped from Compare', 'Compare: warns that later runs are quicker', lambda page: sub(page, 'longer than test pace', 'the same as test pace'), data=False)
plant('the data block is not valid', 'the data block parses', lambda page: sub(page, '<script type="application/json" id="ar-data">{', '<script type="application/json" id="ar-data">{,'), data=False)
plant('a script on the page has a syntax error', 'every script on the page parses', lambda page: sub(page, 'var AR_MAX = 3;', 'var AR_MAX = ;'), data=False, node=True)


def main(path):
    page = open(path, encoding='utf-8').read()
    n0, base = V.verify(page, run_node=False)
    if base:
        print('The unchanged page already fails %d checks; fix those first.' % len(base))
        return 1
    have_node = bool(shutil.which('node'))
    caught = total = skipped = 0
    for name, expect, fn, node in PLANTED:
        if node and not have_node:
            skipped += 1
            print('SKIPPED (node is not installed here):', name)
            continue
        total += 1
        try:
            bad = fn(page)
        except AssertionError as e:
            print('COULD NOT PLANT:', name, '|', e)
            continue
        if bad == page:
            print('COULD NOT PLANT (page unchanged):', name)
            continue
        _, fails = V.verify(bad, run_node=node)
        if not fails:
            print('MISSED:', name)
        elif not any(expect in f for f in fails):
            print('CAUGHT ONLY BY ANOTHER CHECK:', name, '| expected "%s", got: %s' % (expect, fails[0][:110]))
        else:
            caught += 1
    print('%d of %d planted errors caught by the expected check%s' % (caught, total, (' (%d skipped)' % skipped) if skipped else ''))
    return 0 if caught == total else 1


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
