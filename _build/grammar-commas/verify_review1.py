#!/usr/bin/env python3
"""Answer-key check for SAT Grammar 7 (mixed review).

Usage: python3 verify_review1.py <sheet.html> review1_items.json

The key below was typed separately from content_review1.py, after reading each completed sentence.
The script compares it with (1) the items file the builder writes and (2) the built page itself:
the KEY array used for scoring, and the data-ans attribute of every inline, exit and Skill Practice item.
It also checks that no item repeats a choice, that every keyed answer is one of the choices,
and that em dashes appear only in test material.
"""
import json, re, sys, html

OWN = {  # where -> the correct choice, as text
    'choose tiG1': 'Sentence boundary',
    'Read the Choices worked example': 'towns; however, only one of them',
    'Read the Choices try it 1': 'exhibit, which opened in March, features',
    'Read the Choices try it 2': "collection's maps",
    'Read the Choices try it 3': 'For this reason,',
    'choose skA1': 'Transition', 'choose skA2': 'Sentence boundary', 'choose skA3': 'Commas around a piece', 'choose skA4': 'Apostrophe',
    'choose skA5': 'Sentence boundary', 'choose skA6': 'Transition', 'choose skA7': 'Commas around a piece', 'choose skA8': 'Apostrophe',
    'choose skB1': 'Period or semicolon', 'choose skB2': 'Comma', 'choose skB3': 'No mark', 'choose skB4': 'Comma',
    'choose skB5': 'Period or semicolon', 'choose skB6': 'No mark',
    'choose skC1': 'Comma', 'choose skC2': 'No comma', 'choose skC3': 'No comma', 'choose skC4': 'Comma', 'choose skC5': 'No comma', 'choose skC6': 'Comma',
    'choose skD1': "owls'", 'choose skD2': 'owls', 'choose skD3': "owl's", 'choose skD4': "children's", 'choose skD5': "It's", 'choose skD6': 'their',
    'practice Q1': 'Indeed,', 'practice Q2': 'Mountains, flowing', 'practice Q3': 'Okafor, a researcher at a university in Accra,',
    'practice Q4': "workers' jobs", 'practice Q5': 'planned: in all,', 'practice Q6': 'For instance,', 'practice Q7': 'planet Mars',
    'practice Q8': '1931\u2014', 'practice Q9': 'apples; however, only two of them', 'practice Q10': 'its',
    'practice Q11': 'foundation in her earliest project,', 'practice Q12': 'However,', 'practice Q13': 'all. Using',
    'practice Q14': 'novelist Ada Reyes', 'practice Q15': 'Consequently,', 'practice Q16': 'last. Within a year, it predicted,',
    'practice Q17': "observatory's", 'practice Q18': 'popular are', 'practice Q19': 'laptops,', 'practice Q20': 'Mexico\u2014a journey that',
    'practice Q21': 'banks,', 'practice Q22': 'story, however: the',
    'exit E1': 'Instead,', 'exit E2': 'mile; however,', 'exit E3': 'Haddad, handed', 'exit E4': 'firms',
}
fails, n = [], [0]


def ok(cond, msg):
    n[0] += 1
    if not cond:
        fails.append(msg)
        print('FAIL', msg)


def norm(s):
    return html.unescape(s).replace('\u2019', "'")


def main(page_path, items_path):
    page = open(page_path, encoding='utf-8').read()
    items = json.load(open(items_path, encoding='utf-8'))['items']
    by = {it['where']: it for it in items}
    ok(set(by) == set(OWN), 'same items in the key and the items file: ' + str(sorted(set(by) ^ set(OWN))))
    for w, it in by.items():
        ch = [norm(c) for c in it['choices']]
        ok(len(set(ch)) == len(ch), w + ': a choice is repeated')
        ok(0 <= it['ans'] < len(ch), w + ': key out of range')
        if w in OWN:
            ok(ch[it['ans']] == OWN[w], '%s: builder keys "%s", checker keys "%s"' % (w, ch[it['ans']], OWN[w]))
            ok(ch.count(OWN[w]) == 1, w + ': the checker answer is not exactly one of the choices')
    # the page's scoring key
    m = re.search(r'var KEY = (\[.*?\]);', page, flags=re.S)
    ok(bool(m), 'KEY array found in the page')
    key = json.loads(m.group(1)) if m else []
    pq = [it for it in items if it['where'].startswith('practice Q')]
    ok(len(key) == len(pq) == 22, 'twenty-two practice questions in the page key')
    for k in key:
        w = 'practice Q%d' % k['n']
        ok(w in by and norm(by[w]['choices'][k['ans']]) == OWN.get(w), w + ': page key differs from the checker key')
    # data-ans on the page, item by item
    for sid in re.findall(r'class="sk jumpq chooseq" id="(\w+)" data-ans="(\d)"', page):
        w = 'choose ' + sid[0]
        ok(w in by and norm(by[w]['choices'][int(sid[1])]) == OWN.get(w), w + ': page data-ans differs from the checker key')
    ok(len(re.findall(r'class="sk jumpq chooseq"', page)) == sum(1 for w in OWN if w.startswith('choose')), 'every quick-choice item is on the page')
    ex = re.findall(r'class="lq exitq" id="exit(\d)" data-ans="(\d)"', page)
    ok(len(ex) == 4, 'four exit questions on the page')
    for num, a in ex:
        w = 'exit E' + num
        ok(norm(by[w]['choices'][int(a)]) == OWN[w], w + ': page data-ans differs from the checker key')
    lqs = re.findall(r'<div class="lq" data-ans="(\d)">', page)
    lw = [it['where'] for it in items if it['where'].startswith('Read the Choices')]
    ok(len(lqs) == len(lw) == 4, 'four inline questions on the page')
    for a, w in zip(lqs, lw):
        ok(norm(by[w]['choices'][int(a)]) == OWN[w], w + ': page data-ans differs from the checker key')
    # answer positions in the practice section
    letters = ''.join('ABCD'[it['ans']] for it in pq)
    ok(all(3 <= letters.count(L) <= 8 for L in 'ABCD'), 'practice answers spread over the four letters: ' + letters)
    ok(not re.search(r'(.)\1\1\1', letters), 'no letter is correct four times in a row: ' + letters)
    # em dashes only in test material
    body = re.sub(r'<style.*?</style>|<script.*?</script>', ' ', page, flags=re.S)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    test_text = ' '.join(it['text'] + ' ' + ' '.join(it['choices']) for it in items)
    allowed = set(re.findall(r'\S*\u2014\S*', test_text))
    for tok in set(re.findall(r'\S*\u2014\S*', text)):
        ok(tok in allowed, 'em dash outside test material: ' + tok)
    print('%s: %d checks, %d failed' % (page_path.split('/')[-1], n[0], len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
