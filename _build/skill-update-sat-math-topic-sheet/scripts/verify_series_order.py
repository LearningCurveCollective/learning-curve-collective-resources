#!/usr/bin/env python3
"""
verify_series_order.py: checks that the SAT Math topic series is wired in its work-through order.

ORDER below is the order Torin approved on 2026-12-23. The file names keep the numbers the sheets were
published with, so a file name does not say where a sheet sits in the series. This list does, and it is
the one place the order is written down for the checks.

    python3 verify_series_order.py              # check the library
    python3 verify_series_order.py -v           # also print the chain
    python3 verify_series_order.py --sat DIR    # read the SAT sheets from another folder (a test copy)

It reads the built pages and catalog.js (standard library only) and checks that:
  1. every sheet but the last ends its exit card with one "Ready for the next topic?" line that links to
     the next sheet in the order, named by its topic, and the last sheet has no such line
  2. every "The previous sheet in the series is" line links to the sheet before
  3. every link to a series sheet is labelled with the topic name alone, no sheet links to itself, and no
     visible text names a sheet by number or calls one a companion
  4. the Desmos sheets and the ACT math sheets label their links to the series by topic (the ACT sheets
     write "SAT Math: Topic", which is the title of the page they open)
  5. catalog.js lists the 20 sheets as "SAT Math 1" to "SAT Math 20" in this order, after the Desmos
     sheets, with whole-number orders that go up by one, and no sheet builds on a later sheet
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, 'catalog.js')):
    parent = os.path.dirname(ROOT)
    assert parent != ROOT, 'repo root with catalog.js not found above this script'
    ROOT = parent

SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/'

# (file name without .html, topic). The position in this list is the number shown in the library.
ORDER = [
    ('SAT-Math-1-Linear-Equations', 'Linear Equations'),
    ('SAT-Math-2-Quadratics', 'Quadratics'),
    ('SAT-Math-3-Functions', 'Functions'),
    ('SAT-Math-5-Ratios-Rates-Proportions', 'Ratios, Rates and Proportions'),
    ('SAT-Math-6-Percentages', 'Percentages'),
    ('SAT-Math-7-Exponents-and-Exponential-Models', 'Exponents and Exponential Models'),
    ('SAT-Math-10-Modeling-and-Scatterplots', 'Modeling and Scatterplots'),
    ('SAT-Math-11-Inequalities-and-Absolute-Value', 'Inequalities and Absolute Value'),
    ('SAT-Math-9-Polynomials-and-Factoring', 'Polynomials and Factoring'),
    ('SAT-Math-16-Center-Spread-and-Data-Displays', 'Center, Spread and Data Displays'),
    ('SAT-Math-4-Triangles', 'Triangles'),
    ('SAT-Math-4B-Special-Right-Triangles', 'Special Right Triangles'),
    ('SAT-Math-8-Circle-Equations', 'Circle Equations'),
    ('SAT-Math-8B-Arcs-Sectors-and-Angles', 'Arcs, Sectors and Angles'),
    ('SAT-Math-4C-Similar-Figures', 'Similar Figures'),
    ('SAT-Math-13-Trigonometry', 'Trigonometry'),
    ('SAT-Math-14-Area-and-Volume', 'Area and Volume'),
    ('SAT-Math-15-Probability-and-Two-Way-Tables', 'Probability and Two-Way Tables'),
    ('SAT-Math-12-Radical-and-Rational-Equations', 'Radical and Rational Equations'),
    ('SAT-Math-17-Studies-and-Margin-of-Error', 'Studies and Margin of Error'),
]
TITLE = dict(ORDER)
POS = {f: i + 1 for i, (f, _) in enumerate(ORDER)}

# A link whose label is not the topic name, and why it is allowed.
LABEL_EXCEPTIONS = {
    ('SAT-Math-2-Quadratics', 'SAT-Math-1-Linear-Equations', 'linear sheet'),   # "as on the linear sheet", inside a sentence
}

args = sys.argv[1:]
VERBOSE = '-v' in args
SAT_DIR = args[args.index('--sat') + 1] if '--sat' in args else os.path.join(ROOT, 'test-prep', 'sat')
ACT_DIR = os.path.join(ROOT, 'test-prep', 'act')

checks = 0
fails = []


def ok(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print('  FAIL ' + msg)


def read(path):
    return open(path, encoding='utf-8').read()


def plain(label):
    return re.sub(r'\s*&#8594;$', '', re.sub(r'<[^>]+>', '', label)).strip()


def strings_only(m):
    # inside a script, keep the quoted strings (question text lives there) and drop the code
    return ' '.join(re.findall(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', m.group(0)))


def visible(html):
    t = re.sub(r'<script\b.*?</script>', strings_only, html, flags=re.S)
    t = re.sub(r'<style\b.*?</style>', ' ', t, flags=re.S)
    t = re.sub(r'<!--.*?-->', ' ', t, flags=re.S)
    return re.sub(r'<[^>]+>', ' ', t)


LINK = re.compile(r'<a href="' + re.escape(SITE) + r'(SAT-Math-[^"#]+)\.html(?:#[^"]*)?"[^>]*>(.*?)</a>', re.S)
ANY_LINK = re.compile(r'<a href="([^"]+)"[^>]*>(.*?)</a>', re.S)
NUMBERED = re.compile(r'.{0,40}(?:SAT Math \d|\bMath \d+[A-C]?\b|\bsheet \d+[A-C]?\b|companion sheet|companion to).{0,40}', re.I)

# ---- 1 to 3: the topic sheets
for i, (f, title) in enumerate(ORDER):
    html = read(os.path.join(SAT_DIR, f + '.html'))
    ok('<title>SAT Math: ' + title + '</title>' in html, f + ': the page title is SAT Math: ' + title)
    ok(chr(8212) not in html, f + ': no long dash on the page')
    nexts = re.findall(r'Ready for the next topic\?(.*?)</p>', html, flags=re.S)
    if i < len(ORDER) - 1:
        nf, nt = ORDER[i + 1]
        ok(len(nexts) == 1, '%s: one next-topic line (found %d)' % (f, len(nexts)))
        if len(nexts) == 1:
            links = ANY_LINK.findall(nexts[0])
            ok(len(links) == 1 and links[0][0] == SITE + nf + '.html',
               '%s: the next link goes to %s (found %s)' % (f, nf, ' '.join(x[0] for x in links)))
            ok(len(links) == 1 and links[0][1] == nt + ' &#8594;',
               '%s: the next link is labelled %s (found %s)' % (f, nt, ' | '.join(x[1] for x in links)))
            ok(nexts[0].strip().startswith('Continue the series with'), f + ': the wording of the next-topic line')
            after = html[html.index('Ready for the next topic?'):]
            ok(re.match(r'[^\n]*</p>\s*</div>', after) is not None, f + ': the next-topic line is the last line of its card')
        if VERBOSE:
            shown = plain(nexts[0]).replace('&#8594;', '').strip() if len(nexts) == 1 else '??'
            print('%2d %s  ->  %s' % (i + 1, title, shown))
    else:
        ok(not nexts, f + ': the last sheet has no next-topic line')
        if VERBOSE:
            print('%2d %s  ->  (last sheet, no next link)' % (i + 1, title))
    for seg in re.findall(r'The previous sheet in the series is (.*?)</p>', html, flags=re.S):
        links = ANY_LINK.findall(seg)
        want = ORDER[i - 1] if i > 0 else (None, None)
        ok(i > 0 and len(links) == 1 and links[0][0] == SITE + want[0] + '.html' and links[0][1] == want[1] + ' &#8594;',
           '%s: the previous-sheet line points to %s (found %r)' % (f, want[0], links))
        if VERBOSE:
            print('      previous: ' + plain(seg))
    for tf, label in LINK.findall(html):
        ok(tf in TITLE, '%s: the link target %s is a sheet in the series' % (f, tf))
        if tf not in TITLE:
            continue
        p = plain(label)
        ok(p == TITLE[tf] or (f, tf, p) in LABEL_EXCEPTIONS, "%s: the link to %s is labelled '%s' (want '%s')" % (f, tf, p, TITLE[tf]))
        ok(tf != f, f + ': no link to itself')
    hits = NUMBERED.findall(visible(html))
    ok(not hits, '%s: no sheet numbers or companion wording in the text: %r' % (f, hits[:3]))

# ---- 4: the Desmos sheets and the ACT math sheets
for path in sorted(glob.glob(os.path.join(SAT_DIR, 'SAT-Desmos-*.html'))):
    html = read(path)
    f = os.path.basename(path)
    for tf, label in LINK.findall(html):
        ok(TITLE.get(tf) == plain(label), "%s: the link to %s is labelled '%s'" % (f, tf, plain(label)))
    hits = re.findall(r'.{0,40}(?:SAT Math \d|\bMath \d+[A-C]?\b).{0,40}', visible(html))
    ok(not hits, '%s: no SAT Math sheet numbers in the text: %r' % (f, hits[:3]))
act_links = 0
for path in sorted(glob.glob(os.path.join(ACT_DIR, 'ACT-Math-*.html'))):
    html = read(path)
    f = os.path.basename(path)
    for tf, label in LINK.findall(html):
        act_links += 1
        p = plain(label)
        p = p[5:] if p.startswith('Open ') else p
        ok(tf in TITLE and p == 'SAT Math: ' + TITLE[tf], "%s: the link to %s is labelled '%s'" % (f, tf, p))
    hits = re.findall(r'.{0,40}SAT Math \d.{0,40}', visible(html))
    ok(not hits, '%s: no SAT Math sheet numbers in the text: %r' % (f, hits[:3]))
if os.path.isdir(ACT_DIR):
    ok(act_links > 0, 'the ACT math sheets were read (links to the series found: %d)' % act_links)

# ---- 5: the catalog
js = read(os.path.join(ROOT, 'catalog.js'))
ok(chr(8212) not in js, 'catalog.js: no long dash')
cat = json.loads(js[js.index('{'):js.rindex('}') + 1])
res = cat['resources']
by_path = {r['path']: r for r in res}
by_id = {r['id']: r for r in res}
entries = []
for f, title in ORDER:
    r = by_path.get('test-prep/sat/' + f + '.html')
    ok(r is not None, 'catalog.js: an entry for ' + f)
    if r is not None:
        entries.append((f, title, r))
if len(entries) == len(ORDER):
    index = [res.index(r) for _, _, r in entries]
    ok(index == list(range(index[0], index[0] + len(ORDER))), 'catalog.js: the 20 entries sit together in the work-through order')
    orders = [r['order'] for _, _, r in entries]
    ok(all(isinstance(o, int) for o in orders), 'catalog.js: every order is a whole number (found %r)' % (orders,))
    ok(all(b == a + 1 for a, b in zip(orders, orders[1:])), 'catalog.js: the orders go up by one (found %r)' % (orders,))
    desmos = [r for r in res if r.get('subject') == 'sat' and re.match(r'SAT Desmos \d', r.get('title', ''))]
    ok(desmos and all(r['order'] < orders[0] for r in desmos), 'catalog.js: the Desmos sheets come before SAT Math 1')
    series_ids = {r['id']: POS[f] for f, _, r in entries}
    for n, (f, title, r) in enumerate(entries, 1):
        ok(r['title'] == 'SAT Math %d: %s' % (n, title), "catalog.js: the title of %s is 'SAT Math %d: %s' (found '%s')" % (f, n, title, r['title']))
        ok(r.get('subject') == 'sat' and r.get('group') == 'Topic sheets', 'catalog.js: %s sits in the SAT topic sheets group' % f)
        for b in r.get('builds_on', []):
            ok(b in by_id, 'catalog.js: %s builds on a known id (%s)' % (f, b))
            ok(series_ids.get(b, 0) < n, 'catalog.js: %s does not build on a later sheet (%s)' % (f, b))
        ok(not re.search(r'SAT Math \d|companion', r.get('description', ''), flags=re.I),
           'catalog.js: the description of %s names no sheet number' % f)
    numbered = [r['title'] for r in res if re.match(r'SAT Math \d', r.get('title', ''))]
    ok(len(numbered) == len(ORDER), 'catalog.js: exactly %d titles start with SAT Math and a number (found %d)' % (len(ORDER), len(numbered)))

print('%d checks on the series order, %d failed' % (checks, len(fails)))
sys.exit(1 if fails else 0)
