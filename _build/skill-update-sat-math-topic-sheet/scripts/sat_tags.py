#!/usr/bin/env python3
"""sat_tags.py: the skill and mistake tags of an SAT Math topic sheet, as a tag file for the diagnostic platform.

    python3 sat_tags.py build_quadratics             print the tag file of that sheet (JSON, the tagging guide's format)
    python3 sat_tags.py build_quadratics --check     check the tags against the sheet's questions; print one line
    python3 sat_tags.py build_quadratics --text      print the questions as plain text, for a tagger to read
    python3 sat_tags.py --all [--check]              every builder that has a TAGS table

Torin, 2026-12-25 and 12-26: every question carries a skill tag and every wrong choice carries a mistake tag, for the
question bank, the skill tree and the diagnostic. The tags live in each builder, in a table called TAGS near the end
(SAT Math 2, Systems of Equations, keeps its own fuller version in build_systems.py and is not read by this script).
The table only adds data: the page a builder writes is byte for byte the same with or without it, and no student-facing
words change. The rules for choosing tags are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7).
The ids come from skill-map.json and mistakes.json in the diagnostic platform's project files; check a printed tag file
there with check_tags.py, which knows those lists. This script checks only what it can see from the sheet.

The TAGS table, one entry per question, keyed the way the page counts them:
    Q3   the Quick Check of worked step 3          F12  Skill Practice question 12
    P4   SAT-Style Practice question 4             C2   Challenge question 2 (C2a, C2b: its extra reps)
    X1   Exit Ticket question 1
A typed question: 'F12': 'skill-id'.
A multiple-choice question: 'P4': ('skill-id', {'A': 'type.name', 'C': ('type', 'what happened'), 'D': ...}),
    one entry for every letter except the answer. A tuple adds a note on what the student most likely did, and may
    carry 'gap:skill-id' (an earlier skill the choice points back to) or 'alt:type.name' (a second likely mistake).
TAG_DIFFICULTY names the Quick Check, Skill Practice and Exit Ticket questions that are medium or hard (the rest are
easy); practice and challenge questions keep the difficulty printed on the page, and an extra rep is medium.
"""
import contextlib
import glob
import importlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LETTERS = 'ABCDE'
DIFF_WORD = {'Easy': 'easy', 'Easy to medium': 'medium', 'Medium': 'medium', 'Medium to high': 'hard', 'High medium': 'hard',
             'Medium-hard': 'hard', 'Hard': 'hard'}   # the page's label, before any ' · blend' note
KEY_WORD = {'Q': 'quick', 'F': 'skill', 'P': 'practice', 'C': 'challenge', 'X': 'exit'}
# Codes of series_links.QTAGS that name a strategy of the skills map (the rest are Desmos moves with no strategy key).
STRATEGY_OF = {'d1.3': 'desmos-intersection', 'd1.4': 'desmos-intersection', 'd1.5': 'desmos-slider', 'd1.7': 'desmos-shade',
               'd1.9': 'desmos-regression', 'd2.1': 'desmos-regression', 'match': 'pattern-match', 'point': 'points-currency',
               'choices': 'backsolve', 'pick': 'pick-number'}
MISTAKE_RE = re.compile(r'^([a-z]+)(\.[a-z0-9]+(-[a-z0-9]+)*)?$')
SKILL_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def load(name):
    """The builder module, imported quietly (two builders write their page on import; the page comes out the same)."""
    name = os.path.splitext(os.path.basename(name))[0]
    with contextlib.redirect_stdout(io.StringIO()):
        return importlib.import_module(name)


def questions(b):
    """(key, item, options or None, correct index or None, accepted answers or None, printed difficulty or None, stem)
    for every question of the sheet, in page order."""
    out = []

    def one(key, it, stem_key, opts_key, diff=None):
        opts = it.get(opts_key)
        out.append((key, it, opts, it.get('correct') if opts is not None else None, it.get('accept'), diff, it.get(stem_key)))

    for i, s in enumerate(b.STEPS):
        one('Q%d' % (i + 1), s['micro'], 'q', 'opts')
    n = 0
    for sec in b.FLUENCY:
        for it in sec['items']:
            n += 1
            one('F%d' % n, it, 'q', 'opts')
    for pre, arr in (('P', b.GAUNTLET), ('C', b.CHALLENGE)):
        for i, p in enumerate(arr):
            one('%s%d' % (pre, i + 1), p, 'stem', 'options', DIFF_WORD[p['diff'].split(' · ')[0]])
            for j, x in enumerate(p.get('extras', [])):
                one('%s%d%s' % (pre, i + 1, 'abc'[j]), x, 'q', 'opts', 'medium')
    for i, it in enumerate(b.EXIT):
        one('X%d' % (i + 1), it, 'q', 'opts')
    return out


def plain(s):
    """A question as plain text, for the preview line of the tag file and the --text listing."""
    s = re.sub(r'\$\$(.+?)\$\$\s*', lambda m: m.group(1).strip() + '; ', str(s), flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s).replace(r'\$', '\x00').replace('$', '').replace('\x00', '$')
    for _ in range(3):
        s = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}(?=[A-Za-z(])', r'(\1/\2)', s)
        s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', s)
    for a, c in ((r'\neq', '≠'), (r'\leq', '≤'), (r'\geq', '≥'), (r'\le', '≤'), (r'\ge', '≥'), ('{,}', ','), (r'\left', ''),
                 (r'\right', ''), (r'\cdot', '·'), (r'\times', '×'), (r'\div', '÷'), (r'\sqrt', '√'), (r'\pi', 'π'),
                 (r'\theta', 'θ'), (r'^\circ', '°'), (r'\%', '%'), (r'\,', ' '), ('&nbsp;', ' '), ('&lt;', '<'), ('&gt;', '>'),
                 ('&amp;', '&'), ('&minus;', '-'), ('&deg;', '°'), ('&rarr;', '→')):
        s = s.replace(a, c)
    return re.sub(r'\s+', ' ', s).strip()


def short(s, n=300):
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


def choice_tag(v):
    """'type.name' or ('type.name', 'note', 'gap:skill', 'alt:type.name') -> the tag file's object for one choice."""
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


def check(b):
    """Problems with the TAGS table of builder module b, as a list of strings (empty when it is clean)."""
    tags, probs = getattr(b, 'TAGS', None), []
    if tags is None:
        return ['no TAGS table']
    qs = questions(b)
    keys = [q[0] for q in qs]
    probs += ['%s: no tag' % k for k in keys if k not in tags]
    probs += ['%s: not a question of this sheet' % k for k in tags if k not in keys]
    hard = getattr(b, 'TAG_DIFFICULTY', {})
    named = [k for ks in hard.values() for k in ks.split()]
    probs += ['TAG_DIFFICULTY: %s is not a Quick Check, Skill Practice or Exit Ticket question' % k for k in named if k not in keys or k[0] not in 'QFX']
    probs += ['TAG_DIFFICULTY: %s named twice' % k for k in set(named) if named.count(k) > 1]
    probs += ['TAG_DIFFICULTY: level %r' % d for d in hard if d not in ('medium', 'hard')]
    for key, it, opts, correct, accept, diff, stem in qs:
        t = tags.get(key)
        if t is None:
            continue
        skill, choices = (t, None) if isinstance(t, str) else (t[0], t[1])
        if not SKILL_RE.match(skill or ''):
            probs.append('%s: skill %r' % (key, skill))
        if opts is None:
            if choices:
                probs.append('%s: a typed question with choice tags' % key)
            continue
        if choices is None:
            probs.append('%s: a multiple-choice question with no choice tags' % key)
            continue
        want = {LETTERS[i] for i in range(len(opts)) if i != correct}
        if set(choices) != want:
            probs.append('%s: choice tags for %s, wrong choices are %s' % (key, ''.join(sorted(choices)), ''.join(sorted(want))))
        for letter, v in choices.items():
            c = choice_tag(v)
            if c['mistake'] != 'unclassified' and not MISTAKE_RE.match(c['mistake']):
                probs.append('%s %s: mistake %r' % (key, letter, c['mistake']))
            if 'gap' in c and not SKILL_RE.match(c['gap']):
                probs.append('%s %s: gap %r' % (key, letter, c['gap']))
    return probs


def export(b):
    """The tag file of builder module b, in the format of the tagging guide."""
    probs = check(b)
    if probs:
        sys.exit('sat_tags: %s: %s' % (b.__name__, '; '.join(probs[:12])))
    import series_links
    page = os.path.splitext(os.path.basename(b.OUT))[0]
    qtags = series_links.QTAGS.get(page, {})
    diff_of = {k: d for d, ks in getattr(b, 'TAG_DIFFICULTY', {}).items() for k in ks.split()}
    src = b.TAG_SOURCE
    out = []
    for key, it, opts, correct, accept, diff, stem in questions(b):
        t = b.TAGS[key]
        skill, choices = (t, None) if isinstance(t, str) else (t[0], t[1])
        m = re.fullmatch(r'([QFPCX])(\d+)([a-c]?)', key)
        qid = '%s:%s-%02d%s' % (src, KEY_WORD[m.group(1)], int(m.group(2)), m.group(3))
        q = {'id': qid, 'skill': skill, 'format': 'typed' if opts is None else 'choice',
             'difficulty': diff or diff_of.get(key, 'easy'), 'set': 'practice'}
        if m.group(1) in 'PC' and (m.group(3) or it.get('extras')):
            q['family'] = '%s:%s-%02d' % (src, KEY_WORD[m.group(1)], int(m.group(2)))
        codes = qtags.get(key, '').split() if not m.group(3) else []
        strat = [STRATEGY_OF[c] for c in codes if c in STRATEGY_OF]
        if strat:
            q['strategies'] = sorted(set(strat), key=strat.index)
        text = plain(stem)
        if opts is None:
            q['preview'] = short(text)
            q['answer'] = str(accept[0])
            q['wrong'] = []          # the page recognizes no wrong typed answers
        else:
            with_choices = text + '  ' + '  '.join('%s) %s' % (LETTERS[i], plain(o)) for i, o in enumerate(opts))
            q['preview'] = with_choices if len(with_choices) <= 300 else short(text)
            q['answer'] = LETTERS[correct]
            q['choices'] = {k: choice_tag(choices[k]) for k in sorted(choices)}
        out.append(q)
    return {'guide': 1, 'source': src, 'title': b.TAG_TITLE, 'file': 'test-prep/sat/' + os.path.basename(b.OUT),
            'published': True, 'tagged_by': 'opus',
            'note': ('Written by sat_tags.py from the TAGS table in %s.py. Tagged by Opus 5.5 at high effort on %s, after the sheet was '
                     'built, from the sheet\'s questions, worked solutions and trap notes. Keys: quick is the Quick Check of a worked step, '
                     'skill is Skill Practice, practice is SAT-Style Practice, challenge-02a is an extra rep of challenge question 2, exit '
                     'is the Exit Ticket. Typed questions carry a skill only: the page recognizes no wrong typed answers.'
                     % (b.__name__, getattr(b, 'TAG_DATE', '2026-12-26'))),
            'questions': out}


def text(b):
    """The questions as plain text, with the rule each worked step teaches, for a tagger."""
    lines = []
    for key, it, opts, correct, accept, diff, stem in questions(b):
        lines.append('%s%s: %s' % (key, ' [%s]' % diff if diff else '', plain(stem)))
        if opts is None:
            lines.append('   typed: %s' % ', '.join(map(str, accept or [])))
        else:
            lines += ['   %s%s) %s' % ('*' if i == correct else ' ', LETTERS[i], plain(o)) for i, o in enumerate(opts)]
        for k in ('trap', 'exp'):
            if it.get(k):
                lines.append('   [%s] %s' % (k, short(plain(it[k]), 700)))
    return '\n'.join(lines)


def main(argv):
    names = [a for a in argv if not a.startswith('--')]
    if '--all' in argv:
        names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'build_*.py')) + glob.glob(os.path.join(HERE, 'tags_*.py'))
                       if re.search(r'^TAGS = \{', open(p, encoding='utf-8').read(), re.M))
    if not names:
        sys.exit(__doc__)
    bad = 0
    for name in names:
        b = load(name)
        if '--text' in argv:
            print(text(b))
        elif '--check' in argv:
            probs = check(b)
            bad += bool(probs)
            print('%s: %s' % (b.__name__, 'clean, %d questions tagged' % len(b.TAGS) if not probs else '; '.join(probs)))
        else:
            print(json.dumps(export(b), ensure_ascii=False, indent=1))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
