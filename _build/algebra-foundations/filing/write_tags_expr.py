# -*- coding: utf-8 -*-
"""Writes the tag file of a sheet built on the expression model (Sheet 3), for the shared question bank.

    python3 filing/write_tags_expr.py sheet-03                 writes out/algebra-foundations-expressions-evaluate-combine-distribute.json
    python3 filing/write_tags_expr.py sheet-03 FILE.json       writes FILE.json

The tag file lists every question of the sheet that carries a skill tag: its skill id (from the skills map),
its format, a short reminder of the question, the right answer, and each wrong answer the page recognizes with
the id of the mistake that produces it.  The format and the rules are in the tagging guide and in
diagnostic-platform/tags/README.md; check the result with diagnostic-platform/check_tags.py before filing it
in diagnostic-platform/tags/.

Everything comes from the built page and the page's own model (tools/dump_expr.js), which verify_expr.py has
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


def words(text):
    """Page text without its math marks: a power is written x^2, a typeset fraction top/bottom, a product with its sign."""
    t = text.replace('$', '')
    t = re.sub(r'\^\{(\d+)\}', r'^\1', t)
    for _ in range(3):
        t = re.sub(r'\\dfrac\{\s*([^{}]*?)\s*\}\{\s*([^{}]*?)\s*\}', lambda m: '%s/%s' % (m.group(1) if re.fullmatch(r'[\w()^ ]*\)|\w+', m.group(1).strip()) and ' ' not in m.group(1).strip().split('(')[0] else '(' + m.group(1) + ')', m.group(2)), t)
    t = re.sub(r'\\text\{([^}]*)\}', r'\1', t)
    t = t.replace('\\cdot', TIMES).replace('\\div', DIVIDED).replace('\\quad', ' ').replace('\\ ', ' ').replace('{', '').replace('}', '')
    t = ' '.join(t.split()).replace(' ,', ',')
    return re.sub(r'\s+\^', '^', re.sub(r'\s+\)', ')', re.sub(r'\(\s+', '(', t)))


def term_text(v):
    """A number or a term {c, mono} as a student types it: 12, -7, 4x, -x, 3x^2."""
    if not isinstance(v, dict):
        return str(v)
    c, mono = v['c'], v['mono']
    return str(c) if mono == '' else ('-' if c < 0 else '') + ('' if abs(c) == 1 else str(abs(c))) + mono


def ask(p):
    """One line that says what a typed problem asks for."""
    shown = words(p['stemHtml'])
    if p['kind'] == 'eval':
        return ('Find %s: %s.' % (p['label'].split(' =')[0], shown)) if p['label'] != '=' else 'Find the value of %s.' % shown
    if p['kind'] == 'part':
        return 'Name %s%s.' % (shown[0].lower(), shown[1:])
    return ('Simplify %s.' if p['kind'] == 'expr' else 'Find the value of %s.') % shown


def answer_text(p):
    """The right answer as a student types it."""
    t = words(p['answerTex'])
    return t.split('= ')[-1] if p['kind'] == 'eval' else t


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
    cmd = [V.node_bin(), os.path.join(ROOT, 'tools', 'dump_expr.js'), tmp, '1', '1']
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

    # an expression with its like terms still to combine, as the steps reach it: the page names any such answer the same way
    unfinished = {g['id']: [(r['typed'], r['key']) for r in g['results'] if r['key'] == 'notDone'] for g in dump['grades']}

    def typed(item, preview=None, word=False):
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'typed', difficulty(len(p['steps']), word), preview or ask(p), item.get('pat'))
        q['answer'] = answer_text(p)
        q['wrong'] = wrong_list([(m['text'], m['key']) for m in p['mistakes']] + unfinished.get(item['id'], []))
        return q

    questions = []
    # ---- the three opening questions (their answers and named wrong answers are in the page data)
    for item in D['prereq']:
        q = typed(item)
        q['difficulty'] = 'easy'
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
                     '%s: fill in %s in the steps for %s.' % (kind, 'the blank' if len(bs) == 1 else 'the %d blanks' % len(bs), words(p['stemHtml'])))
            q['answer'] = '; '.join(term_text(b['value']) for b in bs)
            q['wrong'] = [{'value': 'blank %d: %s' % (b['k'] + 1, term_text(w['value'])), 'mistake': mid(w['key']), 'note': said(w['key'])} for b in bs for w in b['wrong']]
            q['note'] = 'One line per step. The answer lists the blanks in order, and each wrong entry names its blank.'
            questions.append(q)
    # ---- Skill Practice
    for st in D['sets']:
        for item in st['items']:
            questions.append(typed(item))
    # ---- Find the Mistake
    for item in D['find']:
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'find', difficulty(len(p['steps'])), 'Find the mistake in a worked solution of %s.' % words(p['stemHtml']))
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
        'note': ('Written by filing/write_tags_expr.py from the built page. The tags were chosen while the sheet was built (Fable 5.2, 2026-12-26), and the '
                 'sheet\'s checker, verify_expr.py, recomputes each tagged wrong answer from the mistake it names with a second model. Keys: pre is the '
                 'opening check, s1-f and s1-q are the faded examples and the Quick Check of Skill 1, p-s1 is Skill Practice for Skill 1, p-mix is the '
                 'mixed set, find is Find the Mistake, word is the optional Word Problems, exit is the Exit Ticket. An answer is a whole number, or an '
                 'expression typed without parentheses, such as -2x + 10, with a power typed as x^2; the terms can be in any order. A wrong answer '
                 'tagged misread.stopped-early is an expression with its like terms still to combine, as the steps reach it; the page names every such '
                 'answer the same way. A wrong answer tagged procedure.unlike-terms-combined joins terms that are not like terms (3x + 4 written as 7x). '
                 'A wrong answer with the bare type "signs" is the right answer with every sign reversed, where no single named mistake produces it. '
                 'In "new_mistakes", "gap" is the skill the proposed mistake points to.'),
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
    """NEW_MISTAKE_TEXT names the skill a proposed mistake points to by its id in the skills map.  It may be a skill of
    an earlier sheet; verify_expr.py has checked that the id is in the map."""
    assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name), 'NEW_MISTAKE_TEXT points to "%s", which is not a skill id' % name
    return name


if __name__ == '__main__':
    main()
