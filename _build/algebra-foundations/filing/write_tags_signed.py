# -*- coding: utf-8 -*-
"""Writes the tag file of a sheet built on the signed-number model (Sheet 1), for the shared question bank.

    python3 filing/write_tags_signed.py sheet-01                 writes out/algebra-foundations-1.json
    python3 filing/write_tags_signed.py sheet-01 FILE.json       writes FILE.json

The tag file lists every question of the sheet that carries a skill tag: its skill id (from the skills map),
its format, a short reminder of the question, the right answer, and each wrong answer the page recognizes with
the id of the mistake that produces it.  The format and the rules are in the tagging guide and in
diagnostic-platform/tags/README.md; check the result with diagnostic-platform/check_tags.py before filing it
in diagnostic-platform/tags/.

Everything comes from the built page and the page's own model (tools/dump_signed.js), which verify_signed.py
has compared with its second model: run verify.py first.  The mistake ids that are not in the shared list yet
(NEW_MISTAKES in the sheet's content) are proposed in "new_mistakes", worded in NEW_MISTAKE_TEXT.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import series
import verify as V


def plain(src):
    """A problem's short text as a reader would write it by hand: a fraction bar as (top) / (bottom)."""
    t = re.sub(r'frac\(([^,]+),\s*([^)]+(?:\([^)]*\)[^)]*)*)\)', lambda m: '(%s) / (%s)' % (m.group(1).strip(), m.group(2).strip()), src)
    return t.replace(' * ', ' \u00d7 ').replace(' / ', ' \u00f7 ') if 'frac(' not in src else t.replace(' * ', ' \u00d7 ')


def words(text):
    """Page text without its math marks."""
    t = re.sub(r'\\text\{([^}]*)\}', r'\1', text.replace('$', ''))
    t = t.replace('\\qquad', ',').replace('\\ ', ' ').replace('{', '').replace('}', '')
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
    dump = json.loads(subprocess.run([V.node_bin(), os.path.join(ROOT, 'tools', 'dump_signed.js'), tmp, '1', '1'], check=True, capture_output=True, text=True).stdout)
    os.remove(tmp)
    P = dump['problems']
    skill_id = {k: sid for k, sid, name, tab, sh in C.SKILLS}
    mid = lambda key: C.MISTAKES[key][0]
    said = lambda key: C.MISTAKES[key][1]

    def wrong_list(pairs, lead=''):
        """[{value, mistake, note}] for (text of the wrong answer, mistake key) pairs."""
        return [{'value': v, 'mistake': mid(k), 'note': lead + said(k)} for v, k in pairs]

    def base(qid, skill, fmt, level, preview, pat=None):
        q = {'id': '%s:%s' % (source, qid), 'skill': skill_id[skill], 'format': fmt, 'difficulty': level, 'set': 'practice'}
        if pat:
            q['family'] = '%s:%s' % (source, pat)          # numbered problems made from one pattern are near-copies
        q['preview'] = preview
        return q

    def typed(item, preview, word=False):
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'typed', difficulty(len(p['steps']), word), preview, item.get('pat'))
        q['answer'] = str(p['value'])
        q['wrong'] = wrong_list([(str(m['value']), m['key']) for m in p['mistakes']])
        return q

    questions = []
    # ---- the three opening questions (their answers and named wrong answers are in the page data)
    for item in D['prereq']:
        shown = [words(x) for x in item['tex'].split('\\qquad')] if '\\text' not in item['tex'] else []      # the numbers printed under the prompt
        q = base(item['id'], item['skill'], 'typed', 'easy', words(item['prompt']) + (' Shown: %s.' % ' and '.join(shown) if shown else ''))
        q['answer'] = str(item['answer']['n'])
        q['wrong'] = wrong_list([(str(w['value']['n']), w['key']) for w in item['wrongs']])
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
            q['wrong'] = wrong_list([('blank %d: %d' % (b['k'] + 1, w['value']), w['key']) for b in bs for w in b['wrong']])
            q['note'] = 'One line per step. The answer lists the blanks in order, and each wrong entry names its blank.'
            questions.append(q)
    # ---- Skill Practice
    for st in D['sets']:
        for item in st['items']:
            questions.append(typed(item, 'Find the value of %s.' % plain(item['src'])))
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
        questions.append(typed(item, 'Find the value of %s.' % plain(item['src'])))

    data = {
        'guide': 1,
        'source': source,
        'title': series.full_title(n),
        'file': 'algebra-foundations/' + series.file_name(n),
        'published': True,
        'tagged_by': 'builder',
        'note': ('Written by filing/write_tags_signed.py from the built page. The tags were chosen while the sheet was built (Fable 5.2, 2026-12-25), and the '
                 'sheet\'s checker, verify_signed.py, recomputes each tagged wrong answer from the mistake it names with a second model. Keys: pre is the '
                 'opening check, s1-f and s1-q are the faded examples and the Quick Check of Skill 1, p-s1 is Skill Practice for Skill 1, p-mix is the '
                 'mixed set, find is Find the Mistake, word is the optional Word Problems, exit is the Exit Ticket. A wrong answer with the bare type '
                 '"signs" is the right size with the opposite sign, where no single named mistake produces it.'),
        'new_mistakes': [{'id': i, 'label': C.NEW_MISTAKE_TEXT[i][0], 'what': C.NEW_MISTAKE_TEXT[i][1], 'check': [m[2] for m in C.MISTAKES.values() if m[0] == i][0]}
                         for i in C.NEW_MISTAKES],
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


if __name__ == '__main__':
    main()
