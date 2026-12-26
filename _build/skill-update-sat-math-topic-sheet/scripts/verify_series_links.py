#!/usr/bin/env python3
"""
verify_series_links.py: checks the layer of links that series_links.py puts on the SAT Math sheets.

    python3 verify_series_links.py                    # check the library
    python3 verify_series_links.py -v                 # also print what each sheet carries
    python3 verify_series_links.py --sat DIR          # read the SAT sheets from another folder (a test copy)
    python3 verify_series_links.py --no-rebuild-check # skip check 2 (the planted-error test uses this to measure the others)

It reads the built pages (standard library only) and checks that:
  1. the tables in series_links.py agree with verify_series_order.py (the order, the four strategies) and add
     up to the approved totals
  2. every topic sheet, SAT Desmos 1 and 2 and the strategies sheet carry the layer as the tables describe it
     today (taking the layer off and putting it on again gives the same page), and SAT Desmos 3 and the ACT
     math sheets carry none
  3. every rule has its anchor (141 of them, rule-1 up on each sheet) and every Desmos move has its anchor (18)
  4. every link that opens at an anchor on a SAT sheet finds that anchor, once, on the page it opens
  5. every Desmos badge, on a rule or on a question, names the sheet and the move it opens, with the name
     that sheet prints for the move
  6. every strategy badge opens the anchor of the strategy it names
  7. every "Builds on:" line points to an earlier sheet and every "More on this:" line to a later one, and
     each names rules the target sheet has, with the names it prints
  8. every sentence that names a rule or a move of another sheet ("Rule 3 of Linear Equations") opens at it
  9. every question tag is one the page can show, every question with a Load into Desmos button names its
     move, and the tag line is drawn only where a solution is shown, so after the answer
 10. the legend explains each badge the sheet uses, and the exit card points to SAT Math Strategies once
"""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series_links as L

ROOT = L._root()
args = sys.argv[1:]
VERBOSE = '-v' in args
REBUILD_CHECK = '--no-rebuild-check' not in args
SAT_DIR = args[args.index('--sat') + 1] if '--sat' in args else os.path.join(ROOT, 'test-prep', 'sat')
ACT_DIR = os.path.join(ROOT, 'test-prep', 'act')
SITE = L.SITE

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


def text(s):
    return re.sub(r'<[^>]+>', '', s).strip()


TOPICS = [f for f, _ in L.ORDER]
D1, D2 = L.DESMOS_FILES
LAYERED = TOPICS + [D1, D2, L.STRATEGY_SHEET]
PAGE = {f: read(os.path.join(SAT_DIR, f + '.html')) for f in LAYERED + L.NO_LAYER}
BARE = {f: L.strip(p) for f, p in PAGE.items()}

# ---- 1: the tables
src = read(os.path.join(HERE, 'verify_series_order.py'))


def literal(name):
    m = re.search(r'^' + name + r' = (\[.*?^\])', src, flags=re.S | re.M)
    return ast.literal_eval(m.group(1)) if m else None


ok(literal('ORDER') == L.ORDER, 'the work-through order is the one in verify_series_order.py')
ok(literal('STRATEGIES') == [(a, n) for n, a in L.STRATEGIES.values()], 'the four strategies and their anchors are the ones in verify_series_order.py')
got = L.totals()
for k, want in L.TOTALS.items():
    ok(got[k] == want, 'the tables hold %d %s (the approved plan has %d)' % (got[k], k.replace('_', ' '), want))
for key, tab in L.LINKS.items():
    for rule, (target, nums, words) in tab.items():
        ok(key in L.TOPIC and target in L.TOPIC and target != key, 'LINKS: %s Rule %s links to another topic sheet' % (key, rule))
        ok(words and not words.endswith('.') and chr(8212) not in words, 'LINKS: the words of %s Rule %s end without a full stop' % (key, rule))
for key, tab in L.QTAGS.items():
    ok(key in L.TOPIC, 'QTAGS: %s is a topic sheet' % key)
    for q, v in tab.items():
        cs = v.split()
        ok(re.fullmatch(r'[PC]\d+', q) and all(c in L.STRATEGIES or re.fullmatch(r'd[12]\.\d+p?', c) for c in cs), 'QTAGS: %s %s holds known codes' % (key, q))
        ok(sum(L.is_desmos(c) for c in cs) <= 1 and len(set(cs)) == len(cs) and (not cs or not L.is_desmos(cs[-1]) or len(cs) == 1 or L.is_desmos(cs[0])),
           'QTAGS: %s %s names at most one move, listed first, and no code twice' % (key, q))

# ---- 2: the pages carry today's layer, and only the pages that should
for f in LAYERED:
    ok(chr(8212) not in PAGE[f], f + ': no long dash on the page')
    ok(L.has_layer(PAGE[f]), f + ': the page carries the layer of links')
    if REBUILD_CHECK:
        try:
            again = L.apply(BARE[f], f)
        except AssertionError as e:
            again = None
            ok(False, '%s: the layer can be put on the page (%s)' % (f, e))
        if again is not None:
            ok(again == PAGE[f], f + ': the page carries the layer as series_links.py describes it today (rebuild the sheet if not)')
    for mark in (L.H0, L.H1, L.C0, L.C1, 'sl-link', 'st-badge', 'slTags', '"sl":'):
        ok(mark not in BARE[f], '%s: nothing of the layer is left when it is taken off (%s)' % (f, mark))
for f in L.NO_LAYER:
    ok(not L.has_layer(PAGE[f]) and L.H0 not in PAGE[f] and L.C0 not in PAGE[f], f + ': carries no layer')
act_pages = sorted(glob.glob(os.path.join(ACT_DIR, 'ACT-Math-*.html')))
for path in act_pages:
    p = read(path)
    ok(L.H0 not in p and L.C0 not in p and 'slTags' not in p and 'id="rule-' not in p, os.path.basename(path) + ': the ACT sheet was built from the bare Triangles shell')
if os.path.isdir(ACT_DIR):
    ok(len(act_pages) >= 12, 'the ACT math sheets were read (%d)' % len(act_pages))

# ---- 3: the anchors
IDS = {f: re.findall(r'\bid="([^"]+)"', p) for f, p in PAGE.items()}
PRINTED_RULES, PRINTED_MOVES = {}, {}
n_rule_ids = n_move_ids = 0
for f in TOPICS:
    PRINTED_RULES[f] = {c['key']: c['name'] for c in L.cards(BARE[f], 'Rule')}
    numbered = [k for k in PRINTED_RULES[f] if k.isdigit()]
    ok(numbered == [str(i + 1) for i in range(len(numbered))], f + ': the rules are numbered 1 up')
    on_cards = re.findall(r'<div class="ref-rule[^"]*" id="rule-(\d+)"><div class="ref-rule-line"><span class="rtag">(?:<span class="star">&#9733;</span>)?Rule (\d+)</span>', PAGE[f])
    ok([a for a, b in on_cards] == numbered and all(a == b for a, b in on_cards), f + ': every numbered rule card has the anchor of its own number')
    ok(sorted(i for i in IDS[f] if i.startswith('rule-')) == sorted('rule-' + k for k in numbered), f + ': no other element uses a rule anchor')
    ok('function goToHash()' in PAGE[f] and L.HASH_JS in PAGE[f], f + ': a link to an anchor scrolls to it once the math is typeset')
    n_rule_ids += len(on_cards)
for f in (D1, D2):
    PRINTED_MOVES[f] = {c['key']: c['name'] for c in L.cards(BARE[f], 'Move')}
    on_cards = re.findall(r'<div class="ref-rule[^"]*" id="(move-[0-9a-z-]+)"><div class="ref-rule-line"><span class="rtag">(?:<span class="star">&#9733;</span>)?Move ([^<]*)</span>', PAGE[f])
    want = [('move-' + k.replace(' with percents', '-percents'), k) for k in PRINTED_MOVES[f]]
    ok(on_cards == want, '%s: every move card has its anchor (found %r)' % (f, [a for a, _ in on_cards]))
    ok(sorted(i for i in IDS[f] if i.startswith('move-')) == sorted(a for a, _ in want), f + ': no other element uses a move anchor')
    ok('function goToHash()' in PAGE[f] and L.HASH_JS in PAGE[f], f + ': a link to an anchor scrolls to it once the math is typeset')
    n_move_ids += len(on_cards)
for name, anchor in L.STRATEGIES.values():
    ok(IDS[L.STRATEGY_SHEET].count(anchor) == 1 and '"name": "%s", "id": "%s"' % (name, anchor) in PAGE[L.STRATEGY_SHEET], "the strategies sheet has the anchor #%s for '%s'" % (anchor, name))
ok(L.HASH_JS in PAGE[L.STRATEGY_SHEET], 'the strategies sheet and the other sheets scroll to an anchor with the same script')
ok(n_rule_ids == 141, 'the 21 topic sheets carry 141 rule anchors (found %d)' % n_rule_ids)
ok(n_move_ids == 18, 'SAT Desmos 1 and 2 carry 18 move anchors (found %d)' % n_move_ids)
ok(sum(len([k for k in r if k.isdigit()]) for r in L.RULES.values()) == 141 and all(L.RULES[f] == PRINTED_RULES[f] for f in TOPICS), 'RULES lists every rule as its sheet prints it')
ok(all(L.MOVES['d' + f[len('SAT-Desmos-')]] == PRINTED_MOVES[f] for f in (D1, D2)), 'MOVES lists every move as its sheet prints it')

# ---- 4: every link that opens at an anchor finds it
FRAG = re.compile(r'href=\\?"' + re.escape(SITE) + r'([^"#\\]+)\.html#([^"\\]+)\\?"')
n_frag = 0
for f in LAYERED:
    for target, frag in FRAG.findall(PAGE[f]):
        n_frag += 1
        ok(target in PAGE and IDS[target].count(frag) == 1, '%s: the link to %s#%s finds that anchor on the page it opens' % (f, target, frag))
        ok(target != f, '%s: no link with an anchor opens the sheet itself (%s)' % (f, frag))

# ---- 5 and 6: the badges, on rules and in the table of question tags
DZ = re.compile(r'<a class="dz-badge" href="([^"]+)" target="_blank" rel="noopener" title="([^"]*)" aria-label="([^"]*)">(.*?)</a>', flags=re.S)
ST = re.compile(r'<a href="([^"]+)" class="st-badge" target="_blank" rel="noopener" title="([^"]*)" aria-label="([^"]*)">(.*?)</a>', flags=re.S)
TITLE = {f: re.search(r'<title>(.*?)</title>', PAGE[f]).group(1) for f in (D1, D2, L.STRATEGY_SHEET)}
STRATEGY_BY_ANCHOR = {a: n for n, a in L.STRATEGIES.values()}
SL_TAG = {}
n_dz = n_st = 0
for f in LAYERED:
    m = re.search(r'^var SL_TAG = (\{.*\});$', PAGE[f], flags=re.M)
    SL_TAG[f] = json.loads(m.group(1)) if m else {}
    ok((m is not None) == (f in TOPICS), f + ': the table of question tags is on the topic sheets only')
    places = [('a rule', PAGE[f])] + [('question tag ' + c, v) for c, v in SL_TAG[f].items()]
    for where, blob in places:
        for href, title, aria, label in DZ.findall(blob):
            n_dz += 1
            m2 = re.fullmatch(re.escape(SITE) + r'(SAT-Desmos-([12])-[^#]+)\.html#move-(\d+)(-percents)?', href)
            ok(m2 is not None and m2.group(1) in (D1, D2), '%s, %s: a Desmos badge opens a move of SAT Desmos 1 or 2 (%s)' % (f, where, href))
            if not m2 or m2.group(1) not in PRINTED_MOVES:
                continue
            target, sheet, n, pct = m2.groups()
            key = n + (' with percents' if pct else '')
            name = L._attr(PRINTED_MOVES[target].get(key, '?'))
            ok(text(label) == 'Desmos %s &middot; Move %s' % (sheet, key), "%s, %s: the badge that opens %s reads 'Desmos %s, Move %s' (found '%s')" % (f, where, href[len(SITE):], sheet, key, text(label)))
            ok(title == '%s, Move %s: %s' % (TITLE[target], key, name), "%s, %s: the badge names Move %s as %s prints it (found '%s')" % (f, where, key, target, title))
            ok(aria == 'Desmos route: %s, Move %s, %s (opens in a new tab)' % (TITLE[target], key, name), '%s, %s: the spoken label of the badge for Move %s' % (f, where, key))
        for href, title, aria, label in ST.findall(blob):
            n_st += 1
            m2 = re.fullmatch(re.escape(SITE) + re.escape(L.STRATEGY_SHEET) + r'\.html#([a-z-]+)', href)
            name = STRATEGY_BY_ANCHOR.get(m2.group(1)) if m2 else None
            ok(name is not None, '%s, %s: a strategy badge opens one of the four strategies (%s)' % (f, where, href))
            ok(text(label) == name and title == TITLE[L.STRATEGY_SHEET] + ': ' + str(name) and str(name) in aria, "%s, %s: the badge that opens %s reads '%s' (found '%s')" % (f, where, href[len(SITE):], name, text(label)))
    for c, v in SL_TAG[f].items():
        ok(v == L.badge(c) and len(DZ.findall(v)) + len(ST.findall(v)) == 1, '%s: the question tag %s is one badge, the one series_links.py makes' % (f, c))

# ---- 7: the Builds on and More on this lines
LINE = re.compile(r'<div class="sl-link"><strong>(Builds on|More on this):</strong> (Rule \d+|Rules \d+(?:, \d+)* and \d+) of <a href="' + re.escape(SITE) +
                  r'(SAT-Math-[^"#]+)\.html#rule-(\d+)" [^>]*title="([^"]*)">([^<]*)</a>, ([^<]*)\.</div>')
n_lines = n_builds = 0
for f in TOPICS:
    found = LINE.findall(PAGE[f])
    ok(len(found) == PAGE[f].count('<div class="sl-link">'), '%s: every link line has the expected form' % f)
    ok(len(found) == len(L.LINKS.get(f, {})), '%s: one link line for each rule in LINKS (found %d)' % (f, len(found)))
    for label, said, target, frag, tip, shown, words in found:
        n_lines += 1
        n_builds += label == 'Builds on'
        nums = re.findall(r'\d+', said)
        ok(target in L.TOPIC and target != f and shown == L.TOPIC.get(target), "%s: the link line to %s names the topic, '%s'" % (f, target, L.TOPIC.get(target)))
        if target not in L.TOPIC:
            continue
        ok((label == 'Builds on') == (L.POS[target] < L.POS[f]), "%s: '%s' points to a%s sheet (%s)" % (f, label, 'n earlier' if label == 'Builds on' else ' later', L.TOPIC[target]))
        ok(nums[0] == frag and all(n in PRINTED_RULES[target] for n in nums), '%s: the link line opens %s at the first rule it names (%s)' % (f, target, said))
        want = L.TOPIC[target] + ', ' + '; '.join('Rule %s: %s' % (n, L._attr(PRINTED_RULES[target].get(n, '?'))) for n in nums)
        ok(tip == want, "%s: the link line names %s of %s as that sheet prints it (found '%s')" % (f, said, target, tip))
ok(n_lines == L.TOTALS['links'] and n_builds == L.TOTALS['links_builds_on'], 'the sheets carry %d link lines, %d of them Builds on (found %d and %d)' % (L.TOTALS['links'], L.TOTALS['links_builds_on'], n_lines, n_builds))

# ---- 8: sentences that name a rule or a move of another sheet open at it
RULE_REF = re.compile(r'Rules? (\d+)(?: (?:and|to|through) \d+)? of <a href="' + re.escape(SITE) + r'(SAT-Math-[^"#]+)\.html(#[^"]*)?"')
MOVE_REF = re.compile(r'Moves? (\d+)(?: and \d+)? of <a href="' + re.escape(SITE) + r'(SAT-Desmos-[12]-[^"#]+)\.html(#[^"]*)?"')
n_refs = 0
for f in LAYERED:
    for n, target, frag in RULE_REF.findall(PAGE[f]):
        n_refs += 1
        ok(frag == '#rule-' + n and n in PRINTED_RULES.get(target, {}), '%s: "Rule %s of %s" opens at that rule (found %s)' % (f, n, target, frag or 'no anchor'))
    for n, target, frag in MOVE_REF.findall(PAGE[f]):
        n_refs += 1
        ok(frag == '#move-' + n and n in PRINTED_MOVES.get(target, {}), '%s: "Move %s of %s" opens at that move (found %s)' % (f, n, target, frag or 'no anchor'))


# ---- 9: the question tags
def body(page, start, stop):
    a = page.index(start)
    return page[a:page.index(stop, a + len(start))]


n_qd = n_qs = 0
for f in TOPICS:
    p = PAGE[f]
    qs = L.questions(p)
    want = {q: v.split() for q, v in L.QTAGS.get(f, {}).items()}
    got_tags = {q: item['sl'] for q, item in qs.items() if 'sl' in item}
    ok(got_tags == want, '%s: the questions carry the tags in QTAGS (found %d tagged, want %d)' % (f, len(got_tags), len(want)))
    for q, cs in got_tags.items():
        n_qd += sum(L.is_desmos(c) for c in cs)
        n_qs += sum(not L.is_desmos(c) for c in cs)
        ok(all(c in SL_TAG[f] for c in cs), '%s %s: the page can draw every tag of the question (%s)' % (f, q, ' '.join(cs)))
        ok(L.stem_key(qs[q]['stem']) == L.STEMS.get(f, {}).get(q), '%s %s: the tagged question is the one the tags were chosen for' % (f, q))
    ok(sorted(SL_TAG[f]) == sorted({c for cs in got_tags.values() for c in cs}), f + ': the table of tags holds the tags in use and no others')
    for q, item in qs.items():
        if item.get('desmos'):
            ok(sum(L.is_desmos(c) for c in item.get('sl', [])) == 1, '%s %s: a question with a Load into Desmos button names its move' % (f, q))
    # where the tag line is drawn: under a solution only
    ok(p.count('slTags(p)') == 3 and p.count('function slTags(p)') == 1, f + ': the tag line is drawn in two places')
    results = body(p, 'function renderGauntletResults(host) {', '\n}\n')
    ok(results.count('slTags(p)') == 1 and results.index("p.trap + '</div>'") < results.index('slTags(p)'), f + ': the practice set draws the tags in the scored results, after the solution')
    ok('slTags' not in body(p, 'function renderGauntlet() {', '\n}\n'), f + ': the practice set draws no tag while a question is open')
    ch = body(p, 'function renderChallenge() {', '\n}\n')
    a, b = ch.index('if (!st.checked) {'), ch.index('} else {', ch.index('if (!st.checked) {'))
    ok(ch.count('slTags(p)') == 1 and 'slTags' not in ch[:b] and ch.index("p.trap + '</div>'", b) < ch.index('slTags(p)'), f + ': a challenge question draws its tags after it is checked, under the solution')
    others = re.findall(r'^var (?:STEPS|FLUENCY|EXIT) = .*$', p, flags=re.M)
    ok(len(others) == 3 and not any('"sl":' in o for o in others), f + ': only practice and challenge questions carry tags')
ok(n_qd == L.TOTALS['desmos_question_tags'] and n_qs == L.TOTALS['strategy_question_tags'],
   'the questions carry %d Desmos tags and %d strategy tags (found %d and %d)' % (L.TOTALS['desmos_question_tags'], L.TOTALS['strategy_question_tags'], n_qd, n_qs))

# ---- 10: the legend and the exit card
n_rule_dz = n_rule_st = 0
for f in TOPICS:
    p = PAGE[f]
    lines = re.findall(r'<div class="ref-rule[^"]*"(?: id="[^"]*")?><div class="ref-rule-line">.*?</div>', p, flags=re.S)
    dz_new = sum(len(DZ.findall(seg)) for line in lines for seg in re.findall(re.escape(L.H0) + r'(.*?)' + re.escape(L.H1), line, flags=re.S))
    dz, st = sum(len(DZ.findall(line)) for line in lines), sum(len(ST.findall(line)) for line in lines)
    n_rule_dz += dz_new
    n_rule_st += st
    legend = body(p, '<div class="legend">', '</div>')
    ok((legend.count('<strong>Desmos route:</strong>') == 1) == (dz > 0) and legend.count('<strong>Desmos route:</strong>') <= 1, '%s: the legend explains the Desmos badge when a rule has one (%d badges)' % (f, dz))
    ok((legend.count('<strong>Strategy:</strong>') == 1) == (st > 0) and legend.count('<strong>Strategy:</strong>') <= 1, '%s: the legend explains the strategy badge when a rule has one (%d badges)' % (f, st))
    ok(len(re.findall(r'^\.dz-badge \{', p, flags=re.M)) == 1 and len(re.findall(r'^\.st-badge \{', p, flags=re.M)) == 1, f + ': the styles of both badges are on the page once')
    ok(p.count(L.EXIT_LINE) == 1, f + ': one line on the exit card points to SAT Math Strategies')
    if p.count(L.EXIT_LINE) == 1:
        at = p.index(L.EXIT_LINE)
        ok('Ready for the next topic?' not in p or at < p.index('Ready for the next topic?'), f + ': the strategies line comes before the next-topic line')
        ok(p.rfind('SAT-Desmos-', 0, at) > p.rfind('<div class="card"', 0, at), f + ': the strategies line follows a calculator line on the same card')
ok(n_rule_dz == L.TOTALS['desmos_rule_badges'] and n_rule_st == L.TOTALS['strategy_rule_badges'],
   'the rules carry %d Desmos badges from this layer and %d strategy badges (found %d and %d)' % (L.TOTALS['desmos_rule_badges'], L.TOTALS['strategy_rule_badges'], n_rule_dz, n_rule_st))

if VERBOSE:
    for f in TOPICS:
        p = PAGE[f]
        qs = L.questions(p)
        print('%-34s rules %d, link lines %d, tagged questions %2d of %2d' % (L.TOPIC[f], len([k for k in PRINTED_RULES[f] if k.isdigit()]), p.count('<div class="sl-link">'),
                                                                               sum('sl' in q for q in qs.values()), len(qs)))
    print('%d links open at an anchor; %d Desmos badges and %d strategy badges were read; %d sentences name a rule or a move of another sheet' % (n_frag, n_dz, n_st, n_refs))

print('%d checks on the links between sheets, %d failed' % (checks, len(fails)))
sys.exit(1 if fails else 0)
