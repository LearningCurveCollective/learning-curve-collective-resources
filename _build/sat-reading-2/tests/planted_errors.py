#!/usr/bin/env python3
"""Planted-error test for verify_sat_reading2.py.

Each case plants one mistake in a copy of the content (or of the built file) and
checks that the answer checker reports it. A case that slips through is a gap in
the checker.

    python3 tests/planted_errors.py [built.html]
"""
import copy
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import content as C0            # noqa: E402
import verify_sat_reading2 as V  # noqa: E402

NAMES = ['BLANK', 'TITLE', 'FILE_NAME', 'STORAGE_KEY', 'STEM_WORD', 'STEM_SEC', 'QTYPES', 'STRATEGIES',
         'SHEETS', 'ROUTE_NOTES', 'CROSS', 'QUESTIONS', 'DEMO']


def clone():
    ns = types.SimpleNamespace()
    for k in NAMES:
        setattr(ns, k, copy.deepcopy(getattr(C0, k)))
    return ns


def q(ns, n):
    return ns.QUESTIONS[n - 1]


def set_answer(n, i):
    def f(ns):
        q(ns, n)['answer'] = i
    return f


def swap_opts(n, i, j, move_key=False):
    def f(ns):
        x = q(ns, n)
        x['options'][i], x['options'][j] = x['options'][j], x['options'][i]
        if move_key:
            x['why'][i], x['why'][j] = x['why'][j], x['why'][i]
            x['knock'][i], x['knock'][j] = x['knock'][j], x['knock'][i]
            if x['answer'] == i:
                x['answer'] = j
            elif x['answer'] == j:
                x['answer'] = i
    return f


def edit(n, field, idx, old, new):
    def f(ns):
        x = q(ns, n)
        if idx is None:
            assert old in x[field], (n, field, old)
            x[field] = x[field].replace(old, new)
        else:
            assert old in x[field][idx], (n, field, idx, old)
            x[field][idx] = x[field][idx].replace(old, new)
    return f


def setv(n, field, value):
    def f(ns):
        q(ns, n)[field] = value
    return f


def pad_q1(ns):
    q(ns, 1)['text'][0] += ' ' + ' '.join(['Reports spread quickly.'] * 30)


def drop_route(ns):
    del ns.ROUTE_NOTES['inference']['C']


def bang_route(ns):
    ns.ROUTE_NOTES['punct']['B'] += ' Nice work!'


def cross_no_letter(ns):
    ns.CROSS['punct'] = (ns.CROSS['punct'][0], 'This choice follows the rules, so it stays.')


def sheet_link(ns):
    ns.SHEETS['g3'] = (ns.SHEETS['g3'][0], 'SAT-Grammar-3-Commas.html')


def reorder(ns):
    a, b = ns.QUESTIONS[10], ns.QUESTIONS[11]
    ns.QUESTIONS[10], ns.QUESTIONS[11] = b, a


CONTENT_CASES = [
    # --- a different choice keyed
    ('Q1 keyed as A (conspicuous)', set_answer(1, 0)),
    ('Q2 keyed as B (Moderate)', set_answer(2, 1)),
    ('Q3 keyed as C (gives an example)', set_answer(3, 2)),
    ('Q4 keyed as A (true detail)', set_answer(4, 0)),
    ('Q5 keyed as B (metal tools finding)', set_answer(5, 1)),
    ('Q6 keyed as D (occupied without interruption)', set_answer(6, 3)),
    ('Q7 keyed as B (comma splice)', set_answer(7, 1)),
    ('Q8 keyed as A (one mark only)', set_answer(8, 0)),
    ('Q9 keyed as A (no commas)', set_answer(9, 0)),
    ('Q10 keyed as B (comma after the subject)', set_answer(10, 1)),
    ('Q11 keyed as B (Therefore)', set_answer(11, 1)),
    ('Q12 keyed as A (difference, no background)', set_answer(12, 0)),
    # --- choices changed under the key
    ('Q2 choices C and D swapped, key not moved', swap_opts(2, 2, 3)),
    ('Q1 choices A and B swapped with the key (letters change)', swap_opts(1, 0, 1, move_key=True)),
    ('Q7 choice B becomes a second correct stop (semicolon)', edit(7, 'options', 1, 'underwater, in', 'underwater; in')),
    ('Q7 choice A becomes comma + and (a second correct stop)', edit(7, 'options', 0, 'underwater in', 'underwater, and in')),
    ('Q8 choice D becomes a second comma', edit(8, 'options', 3, 'cords:', 'cords,')),
    ('Q11 choice C becomes a second Switch word', edit(11, 'options', 2, 'Similarly,', 'Nevertheless,')),
    ('Q11 keyed word replaced by an unknown transition', edit(11, 'options', 3, 'However,', 'Meanwhile,')),
    ('Q12 choice A gains background (two choices do both jobs)',
     edit(12, 'options', 0, 'Unlike Voyager 1, Voyager 2 flew', 'Unlike Voyager 1, Voyager 2, one of two NASA space probes launched in 1977, flew')),
    ('Q12 keyed choice loses its contrast', edit(12, 'options', 1, 'but only Voyager 2 went on', 'and Voyager 2 went on')),
    ('Q5 keyed choice no longer compares pollen levels',
     edit(5, 'options', 0, 'Bees from colonies deprived of pollen damaged leaves far more often than bees from colonies given plenty of pollen did.',
          'Bees from several colonies damaged leaves in early spring.')),
    ('Q6 keyed choice names the wrong year', edit(6, 'options', 2, 'in 1021', 'in 993')),
    ('Q4 keyed choice drops the method', edit(4, 'options', 3, ' and demonstrated a method that shaped the study of disease', '')),
    ('Q11 two choices the same', edit(11, 'options', 0, 'For example,', 'Therefore,')),
    # --- the text changed so that the rule no longer gives the key
    ('Q8 opening comma removed', edit(8, 'text', 0, 'The quipu,', 'The quipu')),
    ('Q9 the word "first" removed', edit(9, 'text', 1, "Carson's first", "Carson's")),
    ('Q7 right side no longer starts the second sentence', edit(7, 'text', 2, '1970, she led', '1970, leading')),
    ('Q11 first sentence no longer sets up a switch', edit(11, 'text', 0, 'it was supposed to be taken down when the permit ended', 'it was built to last')),
    ('Q10 subject changed', edit(10, 'text', 0, 'in 1932 and', 'in 1932, and')),
    ('Q4 map drawn before the handle was removed', edit(4, 'text', 4, 'The map he later drew', 'The map he drew first')),
    ('Q3 underline removed', edit(3, 'text', 1, '<u>The full picture is less tidy.</u>', 'The full picture is less tidy.')),
    ('Q2 clue removed', edit(2, 'text', 1, 'bare walls and a single window', 'tall shelves and a wide window')),
    # --- facts
    ('Q6 year of cutting changed in the text', edit(6, 'text', 3, 'were cut in 1021', 'were cut in 1012')),
    ('Q7 hours changed', edit(7, 'text', 0, '7,000', '6,000')),
    ('Q12 Uranus year changed in the notes', edit(12, 'text', 2, 'Uranus in 1986', 'Uranus in 1985')),
    ('Q4 year changed', edit(4, 'text', 0, 'In 1854', 'In 1845')),
    ('Q9 year changed', edit(9, 'text', 4, 'Published in 1941', 'Published in 1951')),
    ('Q11 permit length changed', edit(11, 'text', 0, 'only twenty years', 'only thirty years')),
    ('Q1 time changed', edit(1, 'text', 2, 'about six weeks', 'about six days')),
    ('Q5 research group changed', edit(5, 'text', 1, 'ETH Zurich', 'Oxford')),
    # --- proof marking
    ('Q4 proof moved to the first sentence', lambda ns: q(ns, 4).update(proof=[0], need=[0], ok=[2])),
    ('Q6 proof misses the metal fact', lambda ns: q(ns, 6).update(proof=[0, 3], need=[3], ok=[2])),
    ('Q7 need points at the blank', setv(7, 'need', [1])),
    ('Q12 proof index out of range', lambda ns: q(ns, 12).update(proof=[1, 4], need=[1])),
    ('Q3 every part allowed (marking all would count)', setv(3, 'ok', [1, 3])),
    ('Q5 need not inside proof', setv(5, 'need', [1])),
    ('Q12 tap zone switched to the notes', setv(12, 'tap', 'text')),
    # --- structure and format
    ('Q1 text longer than 150 words', pad_q1),
    ('Q8 text shorter than 25 words', lambda ns: q(ns, 8)['text'].__setitem__(3, 'Officials tied knots.') or q(ns, 8)['text'].__setitem__(2, 'kept records.')),
    ('Q7 question wording changed', setv(7, 'prompt', ['Which choice completes the text?'])),
    ('Q5 stem key not in the question', setv(5, 'stem_key', 'best supports the claim')),
    ('Q2 question type set to punctuation', setv(2, 'qtype', 'punct')),
    ('Q8 linked to the wrong teaching sheet', setv(8, 'sheet', 'g4')),
    ('Q8 sheet key that does not exist', setv(8, 'sheet', 'g9')),
    ('Q3 marked words not in the choice', lambda ns: q(ns, 3)['knock'].__setitem__(1, 'describes the approach')),
    ('Q4 marked words on the correct choice', lambda ns: q(ns, 4)['knock'].__setitem__(3, 'demonstrated a method')),
    ('Q10 only three reasons', lambda ns: q(ns, 10).__setitem__('why', q(ns, 10)['why'][:3])),
    ('Q11 reason names the wrong family', edit(11, 'why', 1, 'Therefore is a So word', 'Therefore is a Same word')),
    ('Q12 reason gives the wrong rating', edit(12, 'why', 2, 'Difference: no.', 'Difference: yes.')),
    ('Q1 reason gives a wrong meaning', edit(1, 'why', 2, 'Lucrative means profitable', 'Lucrative means lasting')),
    ('route note missing for inference on Check Each Choice', drop_route),
    ('cross-out message without the letter slot', cross_no_letter),
    ('teaching sheet file name changed', sheet_link),
    ('questions 11 and 12 swapped', reorder),
    ('a question removed', lambda ns: ns.QUESTIONS.pop()),
    ('storage key changed', lambda ns: setattr(ns, 'STORAGE_KEY', 'lcc-sat-reading-2:v2')),
    ('Game Plan demo proof moved', lambda ns: ns.DEMO.update(proof=[0])),
    ('script tag in a choice', edit(3, 'options', 1, 'It describes', '<b>It</b> describes')),
    # --- wording
    ('em dash in a reason', edit(4, 'why', 0, 'This is true, but', 'This is true ' + chr(8212) + ' but')),
    ('exclamation point in a route note', bang_route),
    ('the word trap in a reason', edit(4, 'why', 2, 'The text does not say', 'This is a trap. The text does not say')),
    ('the word always in a job line', edit(4, 'job', None, 'Read for the big picture.', 'Always read for the big picture.')),
    ('reason starts with the feedback word', edit(1, 'why', 1, 'Negligible means', 'Correct. Negligible means')),
    ('"real SAT" claim in a strategy line', lambda ns: ns.STRATEGIES[0].update(line=ns.STRATEGIES[0]['line'] + ' These are real SAT questions.')),
]


def html_cases(html):
    def rep(old, new, count=1):
        assert old in html, old[:60]
        return html.replace(old, new, count)
    cases = [
        ('built file: answer changed in the data', rep('"answer": 2,', '"answer": 3,')),
        ('built file: a choice changed in the data', rep('"negligible"', '"minimal"')),
        ('built file: a closing div removed', rep('</div>\n<div class="footer">', '\n<div class="footer">')),
        ('built file: em dash in the page text', rep('This sheet is a mixed review.', 'This sheet is a mixed review ' + chr(8212) + ' start here.')),
        ('built file: header library link removed', rep('class="lib-back"', 'class="lib-gone"')),
        ('built file: page title changed', rep('<title>SAT Reading 2: Three Strategies, Mixed Review', '<title>SAT Reading 2')),
        ('built file: script broken', rep("function mmss(t) {", "function mmss(t) {{")),
        ('built file: outside script added', rep('</body>', '<script src="https://cdn.example.com/x.js"></script></body>')),
        ('built file: tab pane renamed', rep('<div id="tab-compare" class="tab-content">', '<div id="tab-comp" class="tab-content">')),
        ('built file: tab button points to the wrong pane', rep("onclick=\"switchTab('answers', this)\"", "onclick=\"switchTab('answer', this)\"")),
        ('built file: "real SAT" claim', rep('It has 12 SAT-style questions', 'It has 12 real SAT questions')),
        ('built file: format line removed', rep('25 to 150 words', 'about 100 words')),
        ('built file: unescaped closing tag in the data', rep('<\\/em>', '</em>')),
        ('built file: link to a sheet that does not exist', rep('href="SAT-Reading-1-Student-Notes.html"', 'href="SAT-Reading-1.html"')),
        ('built file: run box removed', rep('<div id="run-B" class="run"></div>', '')),
        ('built file: exclamation point in the page text', rep('Try it here.', 'Try it here!')),
        ('built file: download button id duplicated', rep('<button class="btn" id="dl-report">', '<button class="btn" id="dl-report"></button><button class="btn" id="dl-report">')),
    ]
    return cases


def main():
    base = V.check_content(clone())
    if base.fails:
        print('The unchanged content does not pass: fix that first.')
        for f in base.fails:
            print('  ', f)
        return 1
    caught = missed = 0
    for name, plant in CONTENT_CASES:
        ns = clone()
        plant(ns)
        R = V.check_content(ns)
        if R.fails:
            caught += 1
            print('caught  %-62s %-14s %s' % (name[:62], R.fails[0][0], R.fails[0][1][:70]))
        else:
            missed += 1
            print('MISSED  %s' % name)
    # Every wrong letter on every question must be caught twice over:
    # by the second key and by that question's rule engine.
    deep = 0
    for n in range(1, 13):
        for i in range(4):
            if i == C0.QUESTIONS[n - 1]['answer']:
                continue
            ns = clone()
            q(ns, n)['answer'] = i
            ids = [cid for cid, _ in V.check_content(ns).fails]
            by_key = ('K%d.key2' % n) in ids
            by_rule = ('E%d.is' % n) in ids
            if by_key and by_rule:
                caught += 1
                deep += 1
            else:
                missed += 1
                print('MISSED  Q%d keyed as %s: second key %s, rule engine %s' % (n, 'ABCD'[i], by_key, by_rule))
    print('every wrong letter on every question: %d of 36 caught by both the second key and the rule engine' % deep)
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding='utf-8') as f:
            html = f.read()
        H0 = V.check_html(C0, html)
        if H0.fails:
            print('The unchanged built file does not pass: fix that first.', H0.fails)
            return 1
        for name, bad in html_cases(html):
            R = V.check_html(C0, bad)
            if R.fails:
                caught += 1
                print('caught  %-62s %-14s %s' % (name[:62], R.fails[0][0], R.fails[0][1][:70]))
            else:
                missed += 1
                print('MISSED  %s' % name)
    print('\nplanted errors: %d caught, %d missed' % (caught, missed))
    return 0 if missed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
