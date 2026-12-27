# -*- coding: utf-8 -*-
"""Writes the tag file of a sheet built on the formula model (Sheet 6), for the shared question bank.

    python3 filing/write_tags_formula.py sheet-06                 writes out/algebra-foundations-rearranging-formulas.json
    python3 filing/write_tags_formula.py sheet-06 FILE.json       writes FILE.json

The tag file lists every question of the sheet that carries a skill tag: its skill id (from the skills map),
its format, a short reminder of the question, the right answer, and each wrong answer the page recognizes with
the id of the mistake that produces it.  The format and the rules are in the tagging guide and in
diagnostic-platform/tags/README.md; check the result with diagnostic-platform/check_tags.py before filing it
in diagnostic-platform/tags/.

An answer on this sheet is a formula, so it is written the way a student types it: / for a fraction, with
parentheses around a top or a bottom of more than one term, ^ for a power and pi for the Greek letter.  The page
takes any equal form; the tag file lists one.

Everything comes from the built page and the page's own model (tools/dump_formula.js), which verify_formula.py
has compared with its second model: run verify.py first.  The mistake ids that are not in the shared list yet
(NEW_MISTAKES in the sheet's content) are proposed in "new_mistakes", worded in NEW_MISTAKE_TEXT.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import series
import verify as V
import verify_formula as VF

PI = VF.PI


def words(text):
    """Page text without its math marks: a typeset fraction is written top/bottom, pi as the Greek letter."""
    t = text.replace('&nbsp;', ' ').replace('$', '')
    part = lambda s: s.strip() if re.fullmatch(r'-?[\w\\ ^]+', s.strip()) and ' ' not in s.strip().replace('\\pi ', '') else '(' + s.strip() + ')'
    for _ in range(3):
        # a fraction in front of letters or parentheses keeps its own parentheses: (1/2)bh
        t = re.sub(r'\\dfrac\{\s*([^{}]*?)\s*\}\{\s*([^{}]*?)\s*\}(?=\s*[A-Za-z(\\])', lambda m: '(%s/%s)' % (part(m.group(1)), part(m.group(2))), t)
        t = re.sub(r'\\dfrac\{\s*([^{}]*?)\s*\}\{\s*([^{}]*?)\s*\}', lambda m: '%s/%s' % (part(m.group(1)), part(m.group(2))), t)
    t = re.sub(r'\\text\{([^}]*)\}', r'\1', t)
    t = re.sub(r'\\pi\s*', PI, t)
    t = t.replace('\\left(', '(').replace('\\right)', ')')
    t = t.replace('\\cdot', '\u00d7').replace('\\div', '\u00f7').replace('\\quad', ' ').replace('\\ ', ' ').replace('{', '').replace('}', '')
    t = ' '.join(t.split()).replace(' ,', ',').replace(' ?', '?')
    return re.sub(r'\s+\)', ')', re.sub(r'\(\s+', '(', t))


def num_text(v):
    """An exact number as a student types it: 12, -7, 5/2."""
    n, d = (v['n'], v['d']) if isinstance(v, dict) else v
    return str(n) if d == 1 else '%d/%d' % (n, d)


def typed(tex):
    """A formula of the page as a student types it: (y - b)/m, 2A/b, V/(pi*r^2)."""
    t = tex.strip()
    if t.startswith('+ '):
        return '+' + typed(t[2:])
    if t.startswith('- ') and not re.search(r'[-+] ', t[2:]):
        return '-' + typed(t[2:])
    return VF.plain(VF.read_tex(t), star='\\pi' in t or PI in t)


def poly_typed(p):
    """A polynomial of the checker as a student types it, with a positive term first when there is one."""
    def term(mono, c):
        star = any(l == PI for l, pw in mono)
        mono = sorted(mono, key=lambda lp: lp[0] != PI)                      # pi first, as it is written: 2*pi*r*h
        letters = ('*' if star else '').join(('pi' if l == PI else l) + ('^%d' % pw if pw != 1 else '') for l, pw in mono)
        a = abs(c)
        coef = '' if (a == 1 and letters) else (str(a.numerator) if a.denominator == 1 else '(%d/%d)' % (a.numerator, a.denominator))
        return coef + ('*' if star and coef else '') + letters
    items = sorted(p.items(), key=lambda kv: (kv[1] < 0, kv[0]))
    if not items:
        return '0'
    out = ''
    for i, (mono, c) in enumerate(items):
        out += (('-' if c < 0 else '') if i == 0 else (' - ' if c < 0 else ' + ')) + term(mono, c)
    return out


def rat_typed(r):
    """A value of the checker as a student types it.  A number or a negative sign in the denominator goes to the top."""
    n, d = dict(r.n), dict(r.d)
    if len(d) == 1:
        (mono, c), = d.items()
        if not mono or c < 0:
            k = c if not mono else -1
            n = dict((m, x / k) for m, x in n.items())
            d = {mono: c / k}
    if len(d) == 1 and list(d.items())[0] == ((), 1):
        return poly_typed(n)
    top, bot = poly_typed(n), poly_typed(d)
    one_factor = len(d) == 1 and re.fullmatch(r'\d+|[A-Za-z](\^\d+)?|pi', bot)
    return '%s/%s' % ('(%s)' % top if len(n) > 1 else top, bot if one_factor else '(%s)' % bot)


def difficulty(steps, word=False):
    n = len([s for s in steps if s['type'] != 'flip'])
    if n >= 4:
        return 'hard'
    return 'medium' if n >= 2 or word else 'easy'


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
    cmd = [V.node_bin(), os.path.join(ROOT, 'tools', 'dump_formula.js'), tmp, '1', '1']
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

    def still_there(p):
        """One answer that still holds the variable to solve for: the formula solved for another of its letters.
        The page names every such answer the same way, whatever else it holds."""
        left, right = [VF.val(VF.read_tex(s)) for s in p['stem'].split(' = ')]
        for w in p['letters']:
            if w == p['v']:
                continue
            try:
                r = VF.solve_for(left, right, w)
            except ValueError:
                continue
            if any(l == p['v'] for poly in (r.n, r.d) for mono in poly for l, pw in mono):
                return rat_typed(r)
        return None

    def question(item, lead=None, word=False):
        """One card: a formula to solve for one of its letters, typed."""
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'typed', difficulty(p['steps'], word),
                 lead if lead is not None else 'Solve %s for %s.' % (words('$' + p['stem'] + '$'), words('$' + p['v'] + '$')), item.get('pat'))
        q['answer'] = typed(p['answer']['tex'])
        pairs = [(typed(m['tex']), m['key']) for m in p['mistakes']]
        other = still_there(p)
        if other:
            pairs.append((other, 'notAlone'))
        q['wrong'] = wrong_list(pairs, q['answer'])
        return q

    questions = []
    # ---- the three opening questions (their answers and named wrong answers are in the page data)
    for item in D['prereq']:
        q = base(item['id'], item['skill'], 'typed', 'easy', '%s: %s.' % (words(item['prompt']).rstrip('.'), words('$' + item['tex'] + '$')))
        q['answer'] = num_text(item['answer'])
        q['wrong'] = wrong_list([(num_text(w['value']), w['key']) for w in item['wrongs']], q['answer'])
        questions.append(q)
    # ---- faded examples and Quick Checks: an item is one question; each blank has its own wrong entries
    for ln in D['learn']:
        for item in ln['faded'] + ln['quick']:
            p = P[item['id']]
            places = dict((tuple(b['at']), b) for b in p['blanks'])
            bs = [places[tuple(at)] for at in item['blanks']]
            kind = 'Faded example' if item['mode'] == 'faded' else 'Quick Check'
            wrong = [{'value': 'blank %d: %s' % (i + 1, rat_typed(VF.from_out(w['value']))), 'mistake': mid(w['key']), 'note': said(w['key'])}
                     for i, b in enumerate(bs) for w in b['wrong']]
            q = base(item['id'], item['skill'], 'typed', difficulty(p['steps']),
                     '%s: fill in %s in the steps that solve %s for %s.' % (kind, 'the blank' if len(bs) == 1 else 'the %d blanks' % len(bs),
                                                                         words('$' + p['stem'] + '$'), words('$' + p['v'] + '$')))
            q['answer'] = '; '.join(typed(b['tex']).lstrip('+') for b in bs)
            q['wrong'] = wrong
            q['note'] = 'One line per move. The answer lists the blanks in order, and each wrong entry names its blank.'
            questions.append(q)
    # ---- Skill Practice
    for st in D['sets']:
        for item in st['items']:
            questions.append(question(item))
    # ---- Find the Mistake
    for item in D['find']:
        p = P[item['id']]
        q = base(item['id'], item['skill'], 'find', difficulty(p['steps']),
                 'Find the mistake in a worked solution of %s for %s.' % (words('$' + p['stem'] + '$'), words('$' + p['v'] + '$')))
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
        'note': ('Written by filing/write_tags_formula.py from the built page. The tags were chosen while the sheet was built (Fable 5.2, 2026-12-26), and the '
                 'sheet\'s checker, verify_formula.py, recomputes each tagged wrong answer from the mistake it names with a second model. Keys: pre is the '
                 'opening check, s1-f and s1-q are the faded examples and the Quick Check of Skill 1, p-s1 is Skill Practice for Skill 1, p-mix is the '
                 'mixed set, find is Find the Mistake, word is the optional Word Problems, exit is the Exit Ticket. Every question of the sheet itself is '
                 'typed, and its answer is a formula: what the variable equals, written with / for a fraction, parentheses around a top or a bottom of '
                 'more than one term, ^ for a power and pi for the Greek letter. The page takes any equal form of an answer and of a wrong answer. '
                 'It names every answer that still holds the variable to solve for with the mistake "%s"; each card lists one such answer, the formula '
                 'solved for another of its letters. In "new_mistakes", "gap" is the skill the proposed mistake points to.' % mid('notAlone')),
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
