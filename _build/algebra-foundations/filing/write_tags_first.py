# -*- coding: utf-8 -*-
"""Writes the tag file of a sheet built on the first-equations model (Sheet 4), for the shared question bank.

    python3 filing/write_tags_first.py sheet-04                 writes out/algebra-foundations-one-and-two-step-equations.json
    python3 filing/write_tags_first.py sheet-04 FILE.json       writes FILE.json

The tag file lists every question of the sheet that carries a skill tag: its skill id (from the skills map),
its format, a short reminder of the question, the right answer, and each wrong answer the page recognizes with
the id of the mistake that produces it.  The format and the rules are in the tagging guide and in
diagnostic-platform/tags/README.md; check the result with diagnostic-platform/check_tags.py before filing it
in diagnostic-platform/tags/.

This sheet has two formats of question.  An equation to solve and a move to do are typed.  A move to choose
and a value to check are answered by pressing one of the answers on the card, so they are written as choice
questions: the preview lists the answers by letter, in the order the page shows them.

Everything comes from the built page and the page's own model (tools/dump_first.js), which verify_first.py has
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
LETTERS = 'ABCDEF'


def words(text):
    """Page text without its math marks: a typeset fraction is written top/bottom, a product and a quotient with their signs."""
    t = text.replace('&nbsp;', ' ').replace('$', '')
    for _ in range(3):
        t = re.sub(r'\\dfrac\{\s*([^{}]*?)\s*\}\{\s*([^{}]*?)\s*\}',
                   lambda m: '%s/%s' % (m.group(1) if re.fullmatch(r'-?\w+', m.group(1).strip()) else '(' + m.group(1).strip() + ')', m.group(2)), t)
    t = re.sub(r'\\text\{([^}]*)\}', r'\1', t)
    t = t.replace('\\left(', '(').replace('\\right)', ')')
    t = t.replace('\\cdot', TIMES).replace('\\div', DIVIDED).replace('\\quad', ' ').replace('\\ ', ' ').replace('{', '').replace('}', '')
    t = ' '.join(t.split()).replace(' ,', ',').replace(' ?', '?')
    return re.sub(r'\s+\)', ')', re.sub(r'\(\s+', '(', t))


def num_text(v):
    """An exact number as a student types it: 12, -7, 5/2."""
    n, d = (v['n'], v['d']) if isinstance(v, dict) else v
    return str(n) if d == 1 else '%d/%d' % (n, d)


def lin_text(v, var):
    """What a blank holds, {c, k} for c times the variable plus k, as a student types it: 12, -x, 3x."""
    c, k = v['c'], v['k']
    if c[0] == 0:
        return num_text(k)
    term = ('-' if c[0] < 0 else '') + ('' if abs(c[0]) == c[1] else num_text([abs(c[0]), c[1]])) + var
    if k[0] == 0:
        return term
    return '%s %s %s' % (term, '-' if k[0] < 0 else '+', num_text([abs(k[0]), k[1]]))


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
    cmd = [V.node_bin(), os.path.join(ROOT, 'tools', 'dump_first.js'), tmp, '1', '1']
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    dump = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
    os.remove(tmp)
    P = dump['problems']
    skill_id = {k: sid for k, sid, name, tab, sh in C.SKILLS}
    mid = lambda key: C.MISTAKES[key][0]
    said = lambda key: C.MISTAKES[key][1]

    def base(qid, skill, fmt, level, preview, pat=None):
        q = {'id': '%s:%s' % (source, qid), 'skill': skill_id[skill], 'format': fmt, 'difficulty': level, 'set': 'practice'}
        if pat:
            q['family'] = '%s:%s' % (source, pat)          # numbered problems made from one pattern are near-copies
        q['preview'] = preview
        return q

    def wrong_list(pairs, right):
        """[{value, mistake, note}] for (text of the wrong answer, mistake key) pairs; a value is listed once, under the
        mistake the page names for it (the first in the page's own order), and never when it equals the right answer."""
        out, seen = [], {right}
        for v, k in pairs:
            if v not in seen:
                seen.add(v)
                out.append({'value': v, 'mistake': mid(k), 'note': said(k)})
        return out

    def options_of(p):
        """The answers a card offers, in the page's order: [(letter, key, label)], and the key of the right one."""
        return [(LETTERS[i], o['key'], words(o['label'])) for i, o in enumerate(p['picks']['options'])], p['concl']['kind']

    def pick_key(p):
        """{key of a wrong answer: the mistake the page names for it}"""
        return {m['pick']: m['key'] for m in p['mistakes'] if m.get('pick')}

    def shorten(lead, tail, most=300):
        """lead + tail in at most `most` characters: the lead (a story) gives way, the answers to choose are kept."""
        if len(lead) + 1 + len(tail) <= most:
            return (lead + ' ' + tail).strip()
        room = most - len(tail) - 5
        return lead[:room].rstrip() + '... ' + tail

    def question(item, lead=None, word=False):
        """One card: an equation to solve or a move to do (typed), a move to choose or a value to check (choice)."""
        p = P[item['id']]
        level = difficulty(len(p['steps']), word)
        if p['picks']:
            opts, right = options_of(p)
            named = pick_key(p)
            shown = ' '.join('%s) %s' % (letter, label) for letter, key, label in opts)
            ask = lead if lead is not None else ('%s: %s' % (words('$' + p['stem'] + '$'), words(p['prompt'])) if p['kind'] == 'move' else words(p['stemHtml']))
            q = base(item['id'], item['skill'], 'choice', level, shorten(ask, shown), item.get('pat'))
            q['answer'] = [letter for letter, key, label in opts if key == right][0]
            q['choices'] = {letter: {'mistake': mid(named[key]), 'note': said(named[key])} for letter, key, label in opts if key != right}
            return q
        q = base(item['id'], item['skill'], 'typed', level,
                 lead if lead is not None else ('Solve %s.' % words('$' + p['stem'] + '$') if p['kind'] == 'eq' else
                                                '%s: %s' % (words('$' + p['stem'] + '$'), words(p['prompt']))), item.get('pat'))
        q['answer'] = num_text(p['concl']['value'])
        q['wrong'] = wrong_list([(num_text(m['value']), m['key']) for m in p['mistakes'] if m.get('value') is not None], q['answer'])
        return q

    questions = []
    # ---- the three opening questions (their answers and named wrong answers are in the page data)
    for item in D['prereq']:
        ask = words(item['prompt'])
        tex = words('$' + item['tex'] + '$')
        q = base(item['id'], item['skill'], 'typed', 'easy', 'Find the value of %s.' % tex if ask == 'Find the value.' else '%s: %s.' % (ask.rstrip('.'), tex))
        q['answer'] = num_text(item['answer'])
        q['wrong'] = wrong_list([(num_text(w['value']), w['key']) for w in item['wrongs']], q['answer'])
        questions.append(q)
    # ---- faded examples and Quick Checks: an item is one question; each blank and the answer to choose have their own wrong entries
    blanks = {}
    for b in dump['blanks']:
        blanks.setdefault(b['id'], []).append(b)
    for ln in D['learn']:
        for item in ln['faded'] + ln['quick']:
            p, bs = P[item['id']], sorted(blanks.get(item['id'], []), key=lambda b: b['k'])
            kind = 'Faded example' if item['mode'] == 'faded' else 'Quick Check'
            parts, wrong = [], []
            choice_first = bool(p['picks']) and p['picks']['first']
            if p['picks']:
                opts, right = options_of(p)
                named = pick_key(p)
                chosen = 'choice: %s' % [label for letter, key, label in opts if key == right][0]
                choice_wrong = [{'value': 'choice: %s' % label, 'mistake': mid(named[key]), 'note': said(named[key])} for letter, key, label in opts if key != right]
            if choice_first:
                parts.append(chosen)
                wrong += choice_wrong
            for i, b in enumerate(bs):
                parts.append(lin_text(b['value'], p['v']))
                wrong += [{'value': 'blank %d: %s' % (i + 1, lin_text(w['value'], p['v'])), 'mistake': mid(w['key']), 'note': said(w['key'])} for w in b['wrong']]
            if p['picks'] and not choice_first:
                parts.append(chosen)
                wrong += choice_wrong
            eqn, n_bl = words('$' + p['stem'] + '$'), 'the blank' if len(bs) == 1 else 'the %d blanks' % len(bs)
            if p['kind'] == 'move':
                ask = 'choose the move that gets %s alone in %s, then fill in the blank.' % (p['v'], eqn)
            elif p['kind'] == 'check':
                ask = 'fill in %s, then answer. %s' % (n_bl, words(p['stemHtml']))
            elif p['kind'] == 'do':
                ask = 'fill in %s. %s: %s' % (n_bl, eqn, words(p['prompt']))
            else:
                ask = 'fill in %s in the steps for %s.' % (n_bl, eqn)
            q = base(item['id'], item['skill'], 'typed', difficulty(len(p['steps'])), '%s: %s' % (kind, ask))
            q['answer'] = '; '.join(parts)
            q['wrong'] = wrong
            q['note'] = ('One line per step. The answer lists the blanks in order, with the answer that is chosen where the page puts it, '
                         'and each wrong entry names its blank or the choice.')
            questions.append(q)
    # ---- Skill Practice
    for st in D['sets']:
        for item in st['items']:
            questions.append(question(item))
    # ---- Find the Mistake
    for item in D['find']:
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'find', difficulty(len(p['steps'])), 'Find the mistake in a worked solution of %s.' % words('$' + p['stem'] + '$'))
        q['shows'] = mid(item['inj']['key'])
        questions.append(q)
    # ---- Word Problems (optional)
    for item in (D.get('word') or {}).get('items', []):
        story = words(item['story'])
        questions.append(question(item, story if len(story) <= 300 else story[:297] + '...', word=True))
    # ---- Exit Ticket
    for item in D['exit']:
        questions.append(question(item))

    new = []
    for i in getattr(C, 'NEW_MISTAKES', []):
        label, what, points = C.NEW_MISTAKE_TEXT[i]
        assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', points), 'NEW_MISTAKE_TEXT points to "%s", which is not a skill id' % points
        new.append({'id': i, 'label': label, 'what': what, 'check': [m[2] for m in C.MISTAKES.values() if m[0] == i][0], 'gap': points})
    data = {
        'guide': 1,
        'source': source,
        'title': series.full_title(n),
        'file': 'algebra-foundations/' + series.file_name(n),
        'published': True,
        'tagged_by': 'builder',
        'note': ('Written by filing/write_tags_first.py from the built page. The tags were chosen while the sheet was built (Fable 5.2, 2026-12-26), and the '
                 'sheet\'s checker, verify_first.py, recomputes each tagged wrong answer from the mistake it names with a second model. Keys: pre is the '
                 'opening check, s1-f and s1-q are the faded examples and the Quick Check of Skill 1, p-s1 is Skill Practice for Skill 1, p-mix is the '
                 'mixed set, find is Find the Mistake, word is the optional Word Problems, exit is the Exit Ticket. An equation to solve and a move to '
                 'do are typed, and the answer is one number. A move to choose and a value to check are answered by pressing one of the answers on '
                 'the card, so they are choice questions: the preview lists the answers by letter, in the order the page shows them. A wrong answer '
                 'with the bare type "signs" is the right answer with its sign reversed, where no single named mistake produces it. In "new_mistakes", '
                 '"gap" is the skill the proposed mistake points to.'),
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
        out_path, len(questions), ', '.join('%s %d' % kv for kv in sorted(kinds.items())),
        sum(len(q.get('wrong', [])) + len(q.get('choices', {})) for q in questions), len(data.get('new_mistakes', []))))


if __name__ == '__main__':
    main()
