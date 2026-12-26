# -*- coding: utf-8 -*-
"""Writes the tag file of a sheet built on the fraction model (Sheet 2), for the shared question bank.

    python3 filing/write_tags_frac.py sheet-02                 writes out/algebra-foundations-fraction-operations.json
    python3 filing/write_tags_frac.py sheet-02 FILE.json       writes FILE.json

The tag file lists every question of the sheet that carries a skill tag: its skill id (from the skills map),
its format, a short reminder of the question, the right answer, and each wrong answer the page recognizes with
the id of the mistake that produces it.  The format and the rules are in the tagging guide and in
diagnostic-platform/tags/README.md; check the result with diagnostic-platform/check_tags.py before filing it
in diagnostic-platform/tags/.

Everything comes from the built page and the page's own model (tools/dump_frac.js), which verify_frac.py has
compared with its second model: run verify.py first.  The mistake ids that are not in the shared list yet
(NEW_MISTAKES in the sheet's content) are proposed in "new_mistakes", worded in NEW_MISTAKE_TEXT.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import series
import verify as V

TIMES, DIVIDED = '\u00d7', '\u00f7'


def plain(src):
    """A problem's short text as a reader would write it by hand: 3/4 is a fraction, a colon is a division."""
    m = re.match(r'^(gcf|lcm)\((\d+),\s*(\d+)\)$', src)
    if m:
        return 'the %s of %s and %s' % ('greatest common factor' if m.group(1) == 'gcf' else 'least common multiple', m.group(2), m.group(3))
    m = re.match(r'^rec\((.*)\)$', src)
    if m:
        return 'the reciprocal of %s' % m.group(1)
    return src.replace(' * ', ' %s ' % TIMES).replace(' : ', ' %s ' % DIVIDED)


def ask(p, src):
    """One line that says what a typed problem asks for."""
    if p['kind'] == 'fill':
        return 'Find the missing number in %s.' % plain(src)
    if p['kind'] in ('gcf', 'lcm', 'rec'):
        return 'Find %s.' % plain(src)
    if p['prompt']:                                   # a single fraction: "Simplify."
        return 'Simplify %s.' % plain(src)
    return 'Find the value of %s.' % plain(src)


def num(v):
    """[numerator, denominator] as a student types it."""
    return str(v[0]) if v[1] == 1 else '%d/%d' % (v[0], v[1])


def words(text):
    """Page text without its math marks: a typeset fraction becomes top/bottom."""
    t = text.replace('$', '')
    t = re.sub(r'\\dfrac\{\s*([^{}]*?)\s*\}\{\s*([^{}]*?)\s*\}', r'\1/\2', t)
    t = re.sub(r'\\text\{([^}]*)\}', r'\1', t)
    t = t.replace('\\cdot', TIMES).replace('\\div', DIVIDED).replace('\\qquad', ',').replace('\\ ', ' ').replace('{', '').replace('}', '')
    return ' '.join(t.split()).replace(' ,', ',')


def difficulty(n_steps, word=False):
    if n_steps >= 4:
        return 'hard'
    return 'medium' if n_steps >= 2 or word else 'easy'


def main():
    args = sys.argv[1:]
    sheet = args[0]
    sheet_dir = os.path.join(ROOT, sheet)
    C = V.load_content(sheet_dir)
    n = C.SHEET['number']
    # the source is named for the topic, not the sheet number, so that it still fits if the sheets are renumbered
    source = series.FOLDER + '-' + re.sub(r'[^a-z0-9]+', '-', series.SHEETS[n][1].lower()).strip('-')
    out_path = args[1] if len(args) > 1 else os.path.join(ROOT, 'out', source + '.json')
    page = open(os.path.join(ROOT, 'out', series.file_name(n)), encoding='utf-8').read()
    D = json.loads(re.search(r'window\.AF_DATA = (.*?);\n</script>', page, flags=re.S).group(1).replace('<\\/', '</'))
    tmp = '/tmp/af-tags-data-%d.json' % os.getpid()
    with open(tmp, 'w') as f:
        json.dump(D, f)
    cmd = [V.node_bin(), os.path.join(ROOT, 'tools', 'dump_frac.js'), tmp, '1', '1']
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    dump = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
    os.remove(tmp)
    P = dump['problems']
    skill_id = {k: sid for k, sid, name, tab, sh in C.SKILLS}
    mid = lambda key: C.MISTAKES[key][0]
    said = lambda key: C.MISTAKES[key][1]

    def wrong_list(pairs):
        """[{value, mistake, note}] for (text of the wrong answer, mistake key) pairs; a value is listed once, under the
        mistake the page names for it (the first in the page's own order)."""
        out, seen = [], set()
        for v, k in pairs:
            if v not in seen:
                seen.add(v)
                out.append({'value': v, 'mistake': mid(k), 'note': said(k)})
        return out

    def base(qid, skill, fmt, level, preview, pat=None):
        q = {'id': '%s:%s' % (source, qid), 'skill': skill_id[skill], 'format': fmt, 'difficulty': level, 'set': 'practice'}
        if pat:
            q['family'] = '%s:%s' % (source, pat)          # numbered problems made from one pattern are near-copies
        q['preview'] = preview
        return q

    def typed(item, preview=None, word=False):
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'typed', difficulty(len(p['steps']), word), preview or ask(p, item['src']), item.get('pat'))
        q['answer'] = num(p['value'])
        pairs = [(num(m['value']), m['key']) for m in p['mistakes']]
        if p.get('unsimplified'):                          # the answer before it is simplified, as the steps reach it
            pairs.append((p['unsimplified']['text'], p['unsimplified']['key']))
        q['wrong'] = wrong_list(pairs)
        return q

    questions = []
    # ---- the three opening questions (their answers and named wrong answers are in the page data)
    for item in D['prereq']:
        q = base(item['id'], item['skill'], 'typed', 'easy', '%s Shown: %s.' % (words(item['prompt']), words(item['tex'])))
        q['answer'] = num([item['answer']['n'], item['answer']['d']])
        q['wrong'] = wrong_list([(num([w['value']['n'], w['value']['d']]), w['key']) for w in item['wrongs']])
        questions.append(q)
    # ---- faded examples and Quick Checks: an item is one question, and each blank has its own wrong entries
    blanks = {}
    for b in dump['blanks']:
        blanks.setdefault(b['id'], []).append(b)
    for ln in D['learn']:
        for item in ln['faded'] + ln['quick']:
            p, bs = P[item['id']], sorted(blanks[item['id']], key=lambda b: b['k'])
            kind = 'Faded example' if item['mode'] == 'faded' else 'Quick Check'
            q = base(item['id'], item['skill'], 'typed', difficulty(len(p['steps'])),
                     '%s: fill in %s in the steps for %s.' % (kind, 'the blank' if len(bs) == 1 else 'the %d blanks' % len(bs), plain(item['src'])))
            q['answer'] = '; '.join(str(b['value']) for b in bs)
            q['wrong'] = [{'value': 'blank %d: %d' % (b['k'] + 1, w['value']), 'mistake': mid(w['key']), 'note': said(w['key'])} for b in bs for w in b['wrong']]
            q['note'] = 'One line per step. The answer lists the blanks in order, and each wrong entry names its blank.'
            questions.append(q)
    # ---- Skill Practice
    for st in D['sets']:
        for item in st['items']:
            questions.append(typed(item))
    # ---- Find the Mistake
    for item in D['find']:
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'find', difficulty(len(p['steps'])), 'Find the mistake in a worked solution of %s.' % plain(item['src']))
        q['shows'] = mid(item['inj']['key'])
        questions.append(q)
    # ---- Word Problems (optional)
    for item in (D.get('word') or {}).get('items', []):
        story = words(item['story'])
        questions.append(typed(item, story if len(story) <= 300 else story[:297] + '...', word=True))
    # ---- Exit Ticket
    for item in D['exit']:
        questions.append(typed(item))

    new = []
    for i in getattr(C, 'NEW_MISTAKES', []):
        label, what, points = C.NEW_MISTAKE_TEXT[i]
        new.append({'id': i, 'label': label, 'what': what, 'check': [m[2] for m in C.MISTAKES.values() if m[0] == i][0], 'gap': skill_id_of(points, C)})
    data = {
        'guide': 1,
        'source': source,
        'title': series.full_title(n),
        'file': 'algebra-foundations/' + series.file_name(n),
        'published': True,
        'tagged_by': 'builder',
        'note': ('Written by filing/write_tags_frac.py from the built page. The tags were chosen while the sheet was built (Fable 5.2, 2026-12-25), and the '
                 'sheet\'s checker, verify_frac.py, recomputes each tagged wrong answer from the mistake it names with a second model. Keys: pre is the '
                 'opening check, s1-f and s1-q are the faded examples and the Quick Check of Skill 1, p-s1 is Skill Practice for Skill 1, p-mix is the '
                 'mixed set, find is Find the Mistake, word is the optional Word Problems, exit is the Exit Ticket. An answer is a whole number or a '
                 'fraction in simplest form, typed as 3/4. A wrong answer tagged misread.stopped-early is the answer before it is simplified, as the '
                 'steps reach it; the page names every other fraction equal to the answer the same way. A wrong answer tagged misread.missed-condition '
                 'is a common factor that is not the greatest, or a common multiple that is not the least (one such multiple is listed; the page names '
                 'any of them). A wrong answer with the bare type "signs" is the right size with the opposite sign, where no single named mistake '
                 'produces it. In "new_mistakes", "gap" is the skill the proposed mistake points to.'),
        'new_mistakes': new,
        'questions': questions,
    }
    if not data['new_mistakes']:
        del data['new_mistakes']
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write('\n')
    kinds = {}
    for q in questions:
        kinds[q['format']] = kinds.get(q['format'], 0) + 1
    print('wrote %s: %d questions (%s), %d tagged wrong answers, %d proposed mistakes' % (
        out_path, len(questions), ', '.join('%s %d' % kv for kv in sorted(kinds.items())), sum(len(q.get('wrong', [])) for q in questions), len(data.get('new_mistakes', []))))


def skill_id_of(name, C):
    """NEW_MISTAKE_TEXT names the skill a proposed mistake points to by its id in the skills map."""
    ids = [sid for k, sid, nm, tab, sh in C.SKILLS]
    assert name in ids, 'NEW_MISTAKE_TEXT points to "%s", which the tag table does not list' % name
    return name


if __name__ == '__main__':
    main()
