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
  5. catalog.js lists the 21 sheets as "SAT Math 1" to "SAT Math 21" in this order, after the Desmos
     sheets, with whole-number orders that go up by one, and no sheet builds on a later sheet
  6. the strategies sheet (SAT-Math-Strategies.html) is not one of the 21 topics and takes no number: it has
     its four strategy anchors, it ends by pointing to the first topic, any link to it names the strategy
     (with that strategy's anchor) or the sheet, and catalog.js files it in its own group between the
     Desmos sheets and SAT Math 1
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
    ('SAT-Math-Systems-of-Equations', 'Systems of Equations'),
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

# The strategies sheet sits between the Desmos sheets and SAT Math 1 and is not a link in the chain. Any sheet may
# link to it. A link to one strategy carries that strategy's anchor and names the strategy; a link to the whole
# sheet says "SAT Math Strategies" or "Strategies". Neither carries a number.
STRATEGY_SHEET = 'SAT-Math-Strategies'
STRATEGY_TITLE = 'SAT Math Strategies'
STRATEGY_GROUP = 'Strategies'
STRATEGIES = [                                           # (the anchor on the page, the name a link uses)
    ('pick-a-number', 'Pick a number'),
    ('match-the-pattern', 'Match the pattern'),
    ('parameters-and-variables', 'Run a point through'),
    ('use-the-answer-choices', 'Use the answer choices'),
]
STRATEGY_NAME = dict(STRATEGIES)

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


LINK = re.compile(r'<a href="' + re.escape(SITE) + r'(SAT-Math-[^"#]+)\.html(#[^"]*)?"[^>]*>(.*?)</a>', re.S)
ANY_LINK = re.compile(r'<a href="([^"]+)"[^>]*>(.*?)</a>', re.S)
NUMBERED = re.compile(r'.{0,40}(?:SAT Math \d|\bMath \d+[A-C]?\b|\bsheet \d+[A-C]?\b|companion sheet|companion to).{0,40}', re.I)

strategy_links = 0


def series_links(f, html):
    """The links from one page to the topic sheets, as (file, label). A link to the strategies sheet is checked
    here and left out of the list, since it is labelled by strategy and not by topic."""
    global strategy_links
    out = []
    for tf, anchor, label in LINK.findall(html):
        if tf != STRATEGY_SHEET:
            out.append((tf, label))
            continue
        strategy_links += 1
        p = plain(label)
        if anchor:
            name = STRATEGY_NAME.get(anchor[1:])
            ok(name is not None, '%s: a link to the strategies sheet uses one of its four anchors (found %s)' % (f, anchor))
            ok(name is not None and name.lower() in p.lower(), "%s: the link to %s names the strategy '%s' (found '%s')" % (f, anchor, name, p))
        else:
            ok(p in (STRATEGY_TITLE, STRATEGY_GROUP), "%s: a link to the strategies sheet with no anchor is labelled '%s' or '%s' (found '%s')" % (f, STRATEGY_TITLE, STRATEGY_GROUP, p))
        ok(not re.search(r'\d', p), "%s: the label of a link to the strategies sheet has no number (found '%s')" % (f, p))
    return out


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
    for tf, label in series_links(f, html):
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
    for tf, label in series_links(f, html):
        ok(TITLE.get(tf) == plain(label), "%s: the link to %s is labelled '%s'" % (f, tf, plain(label)))
    hits = re.findall(r'.{0,40}(?:SAT Math \d|\bMath \d+[A-C]?\b).{0,40}', visible(html))
    ok(not hits, '%s: no SAT Math sheet numbers in the text: %r' % (f, hits[:3]))
act_links = 0
for path in sorted(glob.glob(os.path.join(ACT_DIR, 'ACT-Math-*.html'))):
    html = read(path)
    f = os.path.basename(path)
    for tf, label in series_links(f, html):
        act_links += 1
        p = plain(label)
        p = p[5:] if p.startswith('Open ') else p
        ok(tf in TITLE and p == 'SAT Math: ' + TITLE[tf], "%s: the link to %s is labelled '%s'" % (f, tf, p))
    hits = re.findall(r'.{0,40}SAT Math \d.{0,40}', visible(html))
    ok(not hits, '%s: no SAT Math sheet numbers in the text: %r' % (f, hits[:3]))
if os.path.isdir(ACT_DIR):
    ok(act_links > 0, 'the ACT math sheets were read (links to the series found: %d)' % act_links)

# ---- 6: the strategies sheet
strategy_path = os.path.join(SAT_DIR, STRATEGY_SHEET + '.html')
ok(os.path.exists(strategy_path), 'the strategies sheet is in the SAT folder (%s.html)' % STRATEGY_SHEET)
if os.path.exists(strategy_path):
    f = STRATEGY_SHEET
    html = read(strategy_path)
    ok('<title>' + STRATEGY_TITLE + '</title>' in html, f + ': the page title is ' + STRATEGY_TITLE)
    ok(chr(8212) not in html, f + ': no long dash on the page')
    for anchor, name in STRATEGIES:
        ok(html.count('id="%s"' % anchor) == 1, '%s: one strategy card has the anchor #%s' % (f, anchor))
        ok('"name": "%s", "id": "%s"' % (name, anchor) in html, "%s: the strategy at #%s is called '%s'" % (f, anchor, name))
    ok('function goToHash()' in html, f + ': a link such as #' + STRATEGIES[0][0] + ' opens the tab that holds the card')
    ok(not [1 for tf, _, _ in LINK.findall(html) if tf == STRATEGY_SHEET], f + ': no link to itself by its full address (links inside the page are #anchors)')
    for tf, label in series_links(f, html):
        ok(TITLE.get(tf) == plain(label), "%s: the link to %s is labelled '%s' (want '%s')" % (f, tf, plain(label), TITLE.get(tf)))
    ok('Ready for the next topic?' not in html and 'The previous sheet in the series' not in html,
       f + ': the strategies sheet is not a link in the chain (no next-topic or previous-sheet line)')
    firsts = re.findall(r'Ready for the first topic\?(.*?)</p>', html, flags=re.S)
    ok(len(firsts) == 1, '%s: one first-topic line (found %d)' % (f, len(firsts)))
    if len(firsts) == 1:
        links = ANY_LINK.findall(firsts[0])
        ok(len(links) == 1 and links[0][0] == SITE + ORDER[0][0] + '.html' and links[0][1] == ORDER[0][1] + ' &#8594;',
           '%s: the first-topic line links to %s, labelled %s (found %r)' % (f, ORDER[0][0], ORDER[0][1], links))
        ok(firsts[0].strip().startswith('Start the series with'), f + ': the wording of the first-topic line')
        after = html[html.index('Ready for the first topic?'):]
        ok(re.match(r'[^\n]*</p>\s*</div>', after) is not None, f + ': the first-topic line is the last line of its card')
    hits = NUMBERED.findall(visible(html))
    ok(not hits, '%s: no sheet numbers or companion wording in the text: %r' % (f, hits[:3]))
    if VERBOSE:
        print(' S %s  ->  %s  (%d links to it from other sheets)' % (STRATEGY_TITLE, ORDER[0][1], strategy_links))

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
    ok(index == list(range(index[0], index[0] + len(ORDER))), 'catalog.js: the %d entries sit together in the work-through order' % len(ORDER))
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

    # the strategies sheet: its own group, between the Desmos sheets and SAT Math 1
    sr = by_path.get('test-prep/sat/' + STRATEGY_SHEET + '.html')
    ok(sr is not None, 'catalog.js: an entry for ' + STRATEGY_SHEET)
    if sr is not None and desmos:
        ok(sr['title'] == STRATEGY_TITLE, "catalog.js: the title of %s is '%s' (found '%s')" % (STRATEGY_SHEET, STRATEGY_TITLE, sr['title']))
        ok(sr.get('subject') == 'sat' and sr.get('topic') == 'Math' and sr.get('group') == STRATEGY_GROUP and not sr.get('hidden'),
           'catalog.js: %s sits in the SAT Math step, in the %s group, and is not hidden' % (STRATEGY_SHEET, STRATEGY_GROUP))
        ok(max(r['order'] for r in desmos) < sr['order'] < orders[0],
           'catalog.js: the order of %s puts it after the Desmos sheets and before SAT Math 1 (found %r)' % (STRATEGY_SHEET, sr['order']))
        ok(max(res.index(r) for r in desmos) < res.index(sr) < index[0], 'catalog.js: %s is listed between the Desmos sheets and SAT Math 1' % STRATEGY_SHEET)
        ok(not re.search(r'SAT Math \d|companion', sr.get('description', ''), flags=re.I), 'catalog.js: the description of %s names no sheet number' % STRATEGY_SHEET)
        for b in sr.get('builds_on', []):
            ok(b in by_id and b not in series_ids, 'catalog.js: %s builds on a known sheet that is not a topic sheet (%s)' % (STRATEGY_SHEET, b))

    def group_names(o):
        # the groups of the step that holds the topic sheets, in the order the library shows them
        if isinstance(o, dict):
            g = o.get('groups')
            if isinstance(g, list) and any(isinstance(x, dict) and x.get('name') == 'Topic sheets' for x in g):
                return [x.get('name') for x in g]
            o = list(o.values())
        if isinstance(o, list):
            for v in o:
                found = group_names(v)
                if found:
                    return found
        return None
    names = group_names(cat)
    ok(names == ['Desmos', STRATEGY_GROUP, 'Topic sheets'], 'catalog.js: the Math step shows its groups in the order Desmos, %s, Topic sheets (found %r)' % (STRATEGY_GROUP, names))

print('%d checks on the series order, %d failed' % (checks, len(fails)))
sys.exit(1 if fails else 0)
