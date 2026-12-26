#!/usr/bin/env python3
"""Write a reading sheet's tag file for the diagnostic platform.

Usage:  python3 write_tags.py <readingN_items.json> <out folder or file>

The tag file lists every question of a sheet with its skill id and, for each choice that is not the answer, the
mistake id from the library's mistake list (diagnostic-platform/mistakes.json). The tags are the ones the sheet was
built with: this script only copies them out of the items file that build_reading.py writes, so the tag file and
the page cannot disagree. Check the result with diagnostic-platform/check_tags.py; it should read "clean".

Keys after the colon in each id: lesson-01 ... are the lesson questions in page order, practice-01 ... the Practice
Section (q1 ... on the page), exit-01 ... the Exit Ticket, and a quick item keeps its id on the page (tiG1, skA1).
"""
import html as H, json, os, re, sys

# file name of the sheet -> its source name in the tag folder (built from the topic, not from the sheet number)
SOURCES = {
    'SAT-Reading-3-Main-Idea-and-Details.html': 'sat-reading-main-idea',
    'SAT-Reading-4-Text-Structure-and-Purpose.html': 'sat-reading-text-structure',
    'SAT-Reading-5-Textual-Evidence.html': 'sat-reading-textual-evidence',
    'SAT-Reading-6-Quantitative-Evidence.html': 'sat-reading-quantitative-evidence',
    'SAT-Reading-7-Inferences.html': 'sat-reading-inferences',
    'SAT-Reading-8-Cross-Text-Connections.html': 'sat-reading-cross-text',
    'SAT-Reading-9-Reading-Skills-Mixed-Review.html': 'sat-reading-mixed-review',
}
RETIRED = re.compile(r'\b(wrong|wrongly|trap|traps|trick|tricks)\b|!|\u2014|\u2013', re.I)
RULE_NOTE = (' Difficulty on this file was set by rule when the mistake ids were renamed (worked examples and quick items easy, '
             'poems hard, the rest medium), not question by question.')


def shown(s):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def preview(*parts):
    """A short reminder of the question in our own words: the opening of the text, then the question."""
    s = ' '.join(p for p in parts if p)
    s = s.replace('\u2014', ', ').replace('\u2013', '-').replace('!', '.')
    s = RETIRED.sub('', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= 290 else s[:287].rsplit(' ', 1)[0] + '...'


def opening(text, n):
    w = shown(text).split()
    return ' '.join(w[:n]) + (' ...' if len(w) > n else '')


def by_rule(q, group):
    if group == 'lesson':
        return 'easy' if 'worked example' in q['where'] else 'medium'
    return 'hard' if q.get('kind') == 'Poetry' else 'medium'


def main(argv):
    items = json.load(open(argv[0], encoding='utf-8'))
    source = SOURCES[items['file']]
    out = argv[1]
    if os.path.isdir(out):
        out = os.path.join(out, source + '.json')
    questions, counts, ruled = [], {'lesson': 0, 'practice': 0, 'exit': 0}, False
    for q in items['rq']:
        g = q['group']
        counts[g] += 1
        diff = q.get('difficulty')
        if not diff:
            diff, ruled = by_rule(q, g), True
        questions.append({
            'id': '%s:%s-%02d' % (source, g, counts[g]), 'skill': q['skill_id'], 'format': 'choice', 'difficulty': diff, 'set': 'practice',
            'preview': preview('%s text: %s' % (q['kind'], opening(q['text'], 14)), shown(q['stem'])),
            'answer': 'ABCD'[q['ans']],
            'choices': {'ABCD'[i]: t for i, t in enumerate(q['tag_ids']) if i != q['ans']},
        })
    for q in items['quick']:
        key = q['where'].split()[-1]
        choices = {}
        for i, t in enumerate(q['tag_ids']):
            if i == q['ans']:
                continue
            # an option with no named mistake carries the type alone, with a line on what happened: the data type when the
            # item is about reading or comparing values in a table or graph, the text type otherwise
            bare = 'data' if q['skill_id'].startswith('quant-') and not q['skill_id'].endswith('-complete-claim') else 'text'
            choices[str(i + 1)] = t or {'mistake': bare, 'note': 'Picked "%s", where the answer is "%s".' % (shown(q['choices'][i]), shown(q['choices'][q['ans']]))}
        entry = {'id': '%s:%s' % (source, key), 'skill': q['skill_id'], 'format': 'other' if q['item'] == 'tap' else 'choice', 'difficulty': 'easy', 'set': 'practice',
                 'preview': preview(opening((q['lead'] + ' ' if q['lead'] else '') + q['text'], 40)), 'answer': str(q['ans'] + 1), 'choices': choices}
        if q['item'] == 'tap':
            entry['note'] = 'Tap item: the student taps one part of a line. The numbers are the parts in order.'
        questions.append(entry)
    note = ('Written by _build/sat-reading/write_tags.py from the items file of the build, so the tags are the ones on the page. '
            'Keys: lesson is a lesson question (a miss allows another try), practice is the Practice Section, exit is the Exit Ticket, '
            'and tiG1 or skA1 is a quick item under its id on the page (ti in a lesson tab, sk in Skill Practice). '
            'A quick item has three or four options, numbered in page order.' + (RULE_NOTE if ruled else ''))
    data = {'guide': 1, 'source': source, 'title': items['title'], 'file': 'test-prep/sat/' + items['file'], 'published': True,
            'tagged_by': 'builder', 'note': note, 'questions': questions}
    json.dump(data, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    open(out, 'a', encoding='utf-8').write('\n')
    print('%s: %d questions (%d lesson, %d practice, %d exit, %d quick)' % (out, len(questions), counts['lesson'], counts['practice'], counts['exit'], len(items['quick'])))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
