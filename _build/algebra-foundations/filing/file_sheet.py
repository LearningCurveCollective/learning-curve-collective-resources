#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The catalog step for filing an Algebra Foundations sheet in the library.

    python3 -B filing/file_sheet.py sheet-05 catalog.js catalog.new.js

Reads the library's catalog.js (read it again right before: other work edits it) and writes the changed copy to
the third path.  Nothing in the library is changed by this script: compare the two files, then copy the new one over.

  - If the catalog has no "Algebra Foundations" subject yet, the subject record goes in front of Algebra, with
    the six units as its steps.  (A step shows on the site only once it holds a sheet.)
  - The sheet's record goes at the end of the resources.

The text comes from series.py (the subject) and the sheet's content.py (CATALOG).  The script stops without writing
if the catalog is not in the state it expects, and it checks that nothing else in the catalog changed.
"""
import importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import series


def stop(msg):
    print('STOPPED:', msg)
    sys.exit(1)


def block(obj, indent):
    return '\n'.join(' ' * indent + line for line in json.dumps(obj, ensure_ascii=False, indent=1).split('\n'))


def parse(text):
    m = re.search(r'=\s*(\{.*\})\s*;?\s*$', text, flags=re.S)
    if not m:
        stop('could not find the catalog object')
    return json.loads(m.group(1))


def close_of(text, key):
    """Position of the ']' that closes the top-level list "key", found by counting brackets outside strings."""
    start = text.index('\n "%s": [' % key) + len('\n "%s": [' % key)
    depth, i, in_str = 1, start, False
    while i < len(text):
        c = text[i]
        if in_str:
            if c == '\\':
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c in '[{':
            depth += 1
        elif c in ']}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    stop('the end of "%s" was not found' % key)


def subject_record():
    return {
        'key': series.SUBJECT_KEY,
        'name': series.SUBJECT_NAME,
        'area': series.SUBJECT_AREA,
        'blurb': series.SUBJECT_BLURB,
        'tag': series.SUBJECT_TAG,
        'steps': [{'name': name, 'blurb': series.UNIT_BLURBS[letter]} for letter, name in series.UNITS],
    }


def sheet_record(sheet_dir, catalog):
    spec = importlib.util.spec_from_file_location('content', os.path.join(sheet_dir, 'content.py'))
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    n = C.SHEET['number']
    name = series.file_name(n)
    path = '%s/%s' % (series.FOLDER, name)
    paths = {r['path']: r['id'] for r in catalog['resources']}
    # "Builds on": the earlier sheets of the series whose skills this sheet's opening check uses, when they are filed
    earlier = sorted({s[4] for s in C.SKILLS if s[4]})
    builds_on = [paths['%s/%s' % (series.FOLDER, series.file_name(k))] for k in earlier
                 if '%s/%s' % (series.FOLDER, series.file_name(k)) in paths]
    return {
        'id': '%s--%s' % (series.FOLDER, name[:-5].lower()),
        'path': path,
        'title': series.full_title(n),
        'description': C.CATALOG['description'],
        'subject': series.SUBJECT_KEY,
        'topic': series.unit_name(series.SHEETS[n][0]),
        'order': n,
        'levels': list(series.LEVELS),
        'format': series.FORMAT,
        'tags': list(C.CATALOG['tags']),
        'content': series.CONTENT,
        'builds_on': builds_on,
    }


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    sheet, cat_in, cat_out = sys.argv[1:4]
    sheet_dir = sheet if os.path.isabs(sheet) else os.path.join(ROOT, sheet)
    with open(cat_in, encoding='utf-8') as f:
        s = f.read()
    old = parse(s)
    SUBJECT, REC = subject_record(), sheet_record(sheet_dir, old)

    dash = chr(8212)
    if dash in json.dumps([SUBJECT, REC], ensure_ascii=False):
        stop('an em dash in the catalog text')
    if any(r['id'] == REC['id'] or r['path'] == REC['path'] for r in old['resources']):
        stop('the sheet is already in the catalog')
    for lv in REC['levels']:
        if lv not in old['levels']:
            stop('level name not in the catalog: ' + lv)
    if REC['format'] not in old['formats']:
        stop('format name not in the catalog: ' + REC['format'])
    if REC['content'] not in [r['content'] for r in old['resources']]:
        stop('content type not used in the catalog: ' + REC['content'])
    if SUBJECT['area'] not in [a['key'] for a in old['areas']]:
        stop('area not in the catalog: ' + SUBJECT['area'])
    if REC['topic'] not in [st['name'] for st in SUBJECT['steps']]:
        stop('the sheet names a unit that is not one of the steps')
    for key in ('subjects', 'resources'):
        if s.count('\n "%s": [' % key) != 1:
            stop('the "%s" list was not found exactly once' % key)

    have = [x for x in old['subjects'] if x['key'] == SUBJECT['key']]
    add_subject = not have
    if have and have[0] != SUBJECT:
        print('NOTE: the catalog already has the subject, and its record differs from series.py. It is left as it is.')

    # the sheet's record, at the end of the resources (the later list first, so earlier positions stay valid)
    end = close_of(s, 'resources')
    body = s[:end].rstrip()
    if not body.endswith('}'):
        stop('the "resources" list does not end with a record')
    new = body + ',\n' + block(REC, 2) + '\n ' + s[end:]

    if add_subject:
        if any(x.get('tag') == SUBJECT['tag'] for x in old['subjects']):
            stop('another subject already uses the tile letters ' + SUBJECT['tag'])
        anchor = '\n  {\n   "key": "%s",' % series.SUBJECT_BEFORE
        if new.count(anchor) != 1:
            stop('the "%s" subject was not found exactly once' % series.SUBJECT_BEFORE)
        i = new.index(anchor) + 1
        if not (new.index('\n "subjects": [') < i < close_of(new, 'subjects')):
            stop('the "%s" record is not inside the subjects list' % series.SUBJECT_BEFORE)
        new = new[:i] + block(SUBJECT, 2) + ',\n' + new[i:]

    data = parse(new)
    keys_old = [x['key'] for x in old['subjects']]
    if add_subject:
        at = keys_old.index(series.SUBJECT_BEFORE)
        if [x['key'] for x in data['subjects']] != keys_old[:at] + [SUBJECT['key']] + keys_old[at:]:
            stop('the subject did not land in front of ' + series.SUBJECT_BEFORE)
        if data['subjects'][at] != SUBJECT:
            stop('the subject record changed on the way in')
        if data['subjects'][:at] + data['subjects'][at + 1:] != old['subjects']:
            stop('another subject changed')
    elif data['subjects'] != old['subjects']:
        stop('the subjects changed')
    if data['resources'][:-1] != old['resources'] or data['resources'][-1] != REC:
        stop('the sheet did not land at the end of the resources, or another record changed')
    for k in old:
        if k not in ('subjects', 'resources') and data[k] != old[k]:
            stop('another part of the catalog changed: ' + k)
    if set(data) != set(old):
        stop('the top level of the catalog changed')

    with open(cat_out, 'w', encoding='utf-8') as f:
        f.write(new)
    print('wrote %s: %d -> %d characters, %d -> %d sheets, %d -> %d subjects%s' % (
        cat_out, len(s), len(new), len(old['resources']), len(data['resources']), len(old['subjects']), len(data['subjects']),
        '' if add_subject else ' (the subject was already there)'))
    print('record:', REC['id'], '|', REC['title'], '| step:', REC['topic'], '| order', REC['order'], '| builds on', REC['builds_on'])


if __name__ == '__main__':
    main()
