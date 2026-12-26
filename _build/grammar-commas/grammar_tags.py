#!/usr/bin/env python3
"""grammar_tags.py: the skill and mistake tags of an SAT Grammar sheet, as a tag file for the diagnostic platform.

    python3 grammar_tags.py content_verbs            print the tag file of that sheet (JSON, the tagging guide's format)
    python3 grammar_tags.py content_verbs --check    check the tags against the sheet's questions; print one line
    python3 grammar_tags.py content_verbs --text     print the questions as plain text, for a tagger to read
    python3 grammar_tags.py --all [--check]          every content file (and tags_grammar file) that has a TAGS table

Torin, 2026-12-25 and 12-26: every question carries a skill tag and every wrong choice carries a mistake tag, for the
question bank, the skill tree and the diagnostic. The tags of a kit sheet (SAT Grammar 3 to 11) live in its content file,
in a table called TAGS at the end. SAT Grammar 1 and 2 have no builder (their pages are the shell the kit builds on), so
their tables live in tags_grammar1.py and tags_grammar2.py, which read the questions from the page itself.
The table only adds data: a page built from the content file is byte for byte the same with or without it, and no
student-facing words change. The rules for choosing tags are in the tagging guide
(https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7); the ids come from skill-map.json and mistakes.json in the
diagnostic platform's project files, where check_tags.py checks a printed tag file against those lists.

Keys of the TAGS table, in page order:
    L3     the third lesson question (a worked example or a try-it question under a rule)
    tiG1   a quick item in a lesson tab, under its id on the page; skA1 a Skill Practice item
    ex4    the fourth word of the possession tree explorer (Grammar 6)
    sp5    the fifth sentence of the sentence-or-fragment drill (Grammar 2)
    P4     Practice Section question 4          E1  Exit Ticket question 1
A choice question: 'P4': ('skill-id', {'A': 'type.name', 'C': ('type', 'what happened'), 'D': ...}), one entry for every
    letter except the answer (letters in page order). A tuple adds a note on what the student most likely did, and may
    carry 'gap:skill-id' (an earlier skill the choice points back to) or 'alt:type.name' (a second likely mistake).
    In place of the dict, one tag (a string or a tuple) gives every wrong choice the same tag.
A Skill Practice item with no choices (tap, place the commas, lift it out): 'skA1': 'skill-id'.
Difficulty is set by rule: lesson and quick items easy, Practice Section and Exit Ticket medium, except the keys named
in TAG_DIFFICULTY.
"""
import contextlib
import glob
import html as htmlmod
import importlib
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LETTERS = 'ABCDEFGH'
MISTAKE_RE = re.compile(r'^([a-z]+)(\.[a-z0-9]+(-[a-z0-9]+)*)?$')
SKILL_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
QUICK_KINDS = ('choose', 'jump', 'spot', 'tree')


def plain(s):
    s = re.sub(r'<[^>]+>', ' ', str(s))
    s = htmlmod.unescape(s).replace('\u00a0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def short(s, n=300):
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


class Sheet:
    """title, file, the TAGS table and its settings, and the questions: (key, kind, stem, choices or None, answer index)."""


def load_kit(module):
    """A kit sheet: build its tabs the way build_sheet.py does, then read the items the helpers registered."""
    import lib
    with contextlib.redirect_stdout(io.StringIO()):
        C = importlib.import_module(module)
        C.build_tabs()
    s = Sheet()
    s.mod, s.title, s.file = C, C.TITLE, C.FILE
    s.questions, lesson, explorer, seen = [], 0, 0, set()
    for it in lib.ITEMS:
        w = it['where'].split()
        if w[0] == 'practice':
            key, kind = 'P' + w[1][1:], 'practice'
        elif w[0] == 'exit':
            key, kind = 'E' + w[1][1:], 'exit'
        elif w[0] in QUICK_KINDS:
            key, kind = w[1], 'quick'
        elif w[0] == 'explorer':
            explorer += 1
            key, kind = 'ex%d' % explorer, 'quick'
        else:
            lesson += 1
            key, kind = 'L%d' % lesson, 'lesson'
        s.why = getattr(s, 'why', {})
        s.why[key] = it.get('tag', '')
        s.questions.append((key, kind, it['text'], it['choices'], it['ans']))
        seen.add(key)
    for sk in lib.SKILL:
        if sk['id'] not in seen:
            s.why = getattr(s, 'why', {})
            s.questions.append((sk['id'], 'skill', '%s: %s (answer: %s)' % (sk['kind'], sk['q'], sk['correct']), None, None))
    return s


def load_page_module(module):
    """SAT Grammar 1 or 2: the tags module names the page; read its lesson, drill and practice questions."""
    with contextlib.redirect_stdout(io.StringIO()):
        C = importlib.import_module(module)
    page = open(os.path.join(HERE, C.PAGE), encoding='utf-8').read()
    s = Sheet()
    s.mod, s.title, s.file = C, C.TITLE, os.path.basename(C.PAGE)
    s.questions = []
    # Lesson questions: a .lq block with data-ans (twin drills, which carry data-twins, have no single answer).
    for n, m in enumerate(re.finditer(r'<div class="lq" data-ans="(\d+)">(.*?)<div class="lq-fb">', page, re.S)):
        body = m.group(2).replace('<span class="blank"></span>', ' ___ ')
        stem = plain(re.sub(r'<span class="vlab">(.*?)</span>', r' \1: ', body.split('<ol class="lq-choices">')[0]))
        ch = [plain(re.sub(r'<span class="ltr">.*?</span>', '', c)) for c in re.findall(r'<li class="lq-c[^"]*"[^>]*>(.*?)</li>', body, re.S)]
        s.questions.append(('L%d' % (n + 1), 'lesson', stem, ch, int(m.group(1))))
    spa = page.find('var SPA = ')
    if spa >= 0:
        rows, _ = json.JSONDecoder().raw_decode(page[spa + len('var SPA = '):])
        for n, (text, ok, why) in enumerate(rows):
            s.questions.append(('sp%d' % (n + 1), 'quick', plain(text) + ' [page note: %s]' % plain(why),
                                ['A sentence', 'Not a sentence'], 0 if ok else 1))
    key = json.loads(re.search(r'var KEY = (\[.*?\]);', page, re.S).group(1))
    for k in key:
        n = k['n']
        a = page.index('<div class="q" id="q%d">' % n)
        b = page.find('<div class="q" id="q%d">' % (n + 1), a)
        body = page[a:b if b > 0 else a + 6000]
        body = body.replace('<span class="blank"></span>', ' ___ ')
        txt = plain(''.join(re.findall(r'<div class="txt hl-zone">(.*?)</div>', body, re.S)))
        q = plain(''.join(re.findall(r'<p class="q-stem hl-zone"[^>]*>(.*?)</p>', body, re.S)))
        ch = [plain(c) for c in re.findall(r'<span class="ltr">[A-D]\.</span><span class="hl-zone">(.*?)</span>', body, re.S)]
        why = re.search(r'<div class="q-why"[^>]*>(.*?)</div>', body, re.S)
        s.why = getattr(s, 'why', {})
        s.why['P%d' % n] = plain(re.sub(r'<span class="skill-tag"[^>]*>(.*?)</span>', r'[\1] ', why.group(1))) if why else ''
        s.questions.append(('P%d' % n, 'practice', (txt + ' ' + q).strip(), ch, k['ans']))
    return s


def load(name):
    name = os.path.splitext(os.path.basename(name))[0]
    return load_page_module(name) if name.startswith('tags_') else load_kit(name)


def choice_tag(v):
    parts = (v,) if isinstance(v, str) else tuple(v)
    out = {'mistake': parts[0]}
    for p in parts[1:]:
        if p.startswith('gap:'):
            out['gap'] = p[4:]
        elif p.startswith('alt:'):
            out['alt'] = p[4:]
        else:
            out['note'] = p
    return out


def spread(t, choices, answer):
    """The TAGS entry's choice part as {letter: tag}, one for every wrong letter."""
    if t is None:
        return {}
    if isinstance(t, dict):
        return t
    return {LETTERS[i]: t for i in range(len(choices)) if i != answer}


def check(s):
    tags, probs = getattr(s.mod, 'TAGS', None), []
    if tags is None:
        return ['no TAGS table']
    keys = [q[0] for q in s.questions]
    probs += ['%s: key used twice on the page' % k for k in set(keys) if keys.count(k) > 1]
    probs += ['%s: no tag' % k for k in keys if k not in tags]
    probs += ['%s: not a question of this sheet' % k for k in tags if k not in keys]
    named = [k for ks in getattr(s.mod, 'TAG_DIFFICULTY', {}).values() for k in ks.split()]
    probs += ['TAG_DIFFICULTY: %s is not a question of this sheet' % k for k in named if k not in keys]
    for key, kind, stem, choices, answer in s.questions:
        t = tags.get(key)
        if t is None:
            continue
        skill, ct = (t, None) if isinstance(t, str) else (t[0], t[1])
        if not SKILL_RE.match(skill or ''):
            probs.append('%s: skill %r' % (key, skill))
        if choices is None:
            if ct:
                probs.append('%s: an item with no choices has choice tags' % key)
            continue
        wrong = {LETTERS[i] for i in range(len(choices)) if i != answer}
        cs = spread(ct, choices, answer)
        if set(cs) != wrong:
            probs.append('%s: tags for %s, wrong choices are %s' % (key, ''.join(sorted(cs)), ''.join(sorted(wrong))))
        for letter, v in cs.items():
            e = choice_tag(v)
            if not MISTAKE_RE.match(e['mistake']) and e['mistake'] != 'unclassified':
                probs.append('%s %s: mistake %r' % (key, letter, e['mistake']))
            if '.' not in e['mistake'] and 'note' not in e:
                probs.append('%s %s: a type with no named mistake needs a note' % (key, letter))
            if e.get('gap') == skill:
                probs.append('%s %s: the gap is the question\'s own skill' % (key, letter))
    return probs


def ident(source, key, kind):
    if kind in ('lesson', 'practice', 'exit'):
        return '%s:%s-%02d' % (source, kind, int(key[1:]))
    if key.startswith('ex'):
        return '%s:explorer-%02d' % (source, int(key[2:]))
    if key.startswith('sp'):
        return '%s:drill-%02d' % (source, int(key[2:]))
    return '%s:%s' % (source, key)


def export(s):
    C = s.mod
    level = {}
    for d, ks in getattr(C, 'TAG_DIFFICULTY', {}).items():
        for k in ks.split():
            level[k] = d
    out = {'guide': 1, 'source': C.TAG_SOURCE, 'title': s.title, 'file': 'test-prep/sat/' + s.file, 'published': True,
           'tagged_by': 'opus',
           'note': ('Tagged by Opus 5.5 (high effort) on %s, after the sheet was built; the table is in %s.py. Keys: lesson is a '
                    'worked example or try-it question under a rule, practice is the Practice Section, exit is the Exit Ticket, '
                    'and tiG1 or skA1 is a quick item under its id on the page (ti in a lesson tab, sk in Skill Practice); '
                    'explorer and drill are the possession tree explorer (Grammar 6) and the sentence-or-fragment drill '
                    '(Grammar 2). Choices are lettered in page order. Skill Practice items with no choices (tap, place the '
                    'commas, lift it out) carry a skill only, format other. Difficulty by rule: lesson and quick items easy, '
                    'Practice Section and Exit Ticket medium, except where the table says otherwise.%s'
                    % (getattr(C, 'TAG_DATE', '2026-12-26'), C.__name__, getattr(C, 'TAG_NOTE', ''))),
           'questions': []}
    for key, kind, stem, choices, answer in s.questions:
        t = C.TAGS[key]
        skill, ct = (t, None) if isinstance(t, str) else (t[0], t[1])
        diff = level.get(key, 'medium' if kind in ('practice', 'exit') else 'easy')
        q = {'id': ident(C.TAG_SOURCE, key, kind), 'skill': skill, 'format': 'choice' if choices else 'other',
             'difficulty': diff, 'set': 'practice', 'preview': short(plain(stem) + ('' if not choices else ' Choices: ' + ' / '.join(choices)))}
        if choices:
            q['answer'] = LETTERS[answer]
            q['choices'] = {k: choice_tag(v) for k, v in sorted(spread(ct, choices, answer).items())}
        else:
            q['note'] = 'Skill Practice item with no choices: the student taps or places marks. Skill only.'
        out['questions'].append(q)
    return out


def text(s):
    lines = []
    for key, kind, stem, choices, answer in s.questions:
        lines.append('%s [%s]: %s' % (key, kind, stem))
        if getattr(s, 'why', {}).get(key):
            lines.append('   [why] ' + s.why[key])
        for i, c in enumerate(choices or []):
            lines.append('   %s%s) %s' % ('*' if i == answer else ' ', LETTERS[i], c))
    return '\n'.join(lines)


def all_tables():
    names = []
    for f in sorted(glob.glob(os.path.join(HERE, 'content_*.py')) + glob.glob(os.path.join(HERE, 'tags_grammar*.py'))):
        if re.search(r'^TAGS = \{', open(f, encoding='utf-8').read(), re.M):
            names.append(os.path.splitext(os.path.basename(f))[0])
    return names


def main(argv):
    if argv and argv[0] == '--all':
        bad = 0
        for name in all_tables():   # one process per sheet: the kit's item lists are module-level
            r = subprocess.run([sys.executable, os.path.abspath(__file__), name] + argv[1:], capture_output=True, text=True)
            sys.stdout.write(r.stdout if '--check' in argv else '%s: %d bytes\n' % (name, len(r.stdout)))
            bad += r.returncode != 0
        return 1 if bad else 0
    s = load(argv[0])
    if '--text' in argv:
        print(text(s))
        return 0
    probs = check(s)
    if '--check' in argv:
        print('%s: %s' % (argv[0], 'clean, %d questions tagged' % len(s.questions) if not probs else '%d problems' % len(probs)))
        for p in probs:
            print('   ' + p)
        return 1 if probs else 0
    if probs:
        sys.exit('%s: the TAGS table has %d problems; run with --check' % (argv[0], len(probs)))
    print(json.dumps(export(s), ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
