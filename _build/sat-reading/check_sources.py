#!/usr/bin/env python3
"""Check that every literary text on a reading sheet is quoted word for word from its public-domain source.

Usage:  python3 check_sources.py reading3_items.json [--cache DIR] [--out sources_checked.json]

For each row of the sheet's LIT table the script reads the Project Gutenberg ebook from the GITenberg mirror
(https://raw.githubusercontent.com/GITenberg/<repo>/master/<file>; with --cache DIR it reads DIR/<gut>.txt when that
file exists, and saves what it downloads there). It then checks that each literary text in the items file, and each
short line recorded in SNIPPETS, appears in its source. The comparison ignores only layout: line breaks and
indentation, line numbers printed in the right margin of a poem, straight against curly quotation marks, and "--"
against a dash. It writes a record with the address
and the SHA-256 of each source file and the result for each excerpt, and exits with status 1 if any excerpt differs.
"""
import hashlib, json, os, re, sys, urllib.request


def norm(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    s = s.replace('\u2014', '--').replace('\u2013', '-').replace('_', '')
    return re.sub(r'\s+', ' ', s).strip()


def load(src, row, cache):
    url = 'https://raw.githubusercontent.com/GITenberg/%s/master/%s' % (row['repo'], row['file'])
    path = os.path.join(cache, '%s.txt' % row['gut']) if cache else None
    if path and os.path.exists(path):
        raw = open(path, 'rb').read()
    else:
        raw = urllib.request.urlopen(url, timeout=60).read()
        if path:
            os.makedirs(cache, exist_ok=True)
            open(path, 'wb').write(raw)
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('latin-1')
    # some ebooks of poems print a line number in the right margin every tenth line: layout, not words
    text = re.sub(r'[ \t]{4,}\d+[ \t]*(?=\r?\n)', '', text)
    return url, hashlib.sha256(raw).hexdigest(), norm(text)


def main(argv):
    items = json.load(open(argv[0], encoding='utf-8'))
    cache = argv[argv.index('--cache') + 1] if '--cache' in argv else None
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(os.path.dirname(os.path.abspath(argv[0])), 'sources_checked.json')
    lit = items['lit']
    excerpts = [(q['src'], q['where'], q['text']) for q in items['rq'] if q['src']] + [(s, 'quoted line', w) for s, w in items.get('snippets', [])]
    used = sorted({e[0] for e in excerpts})
    unknown = [s for s in used if s not in lit]
    sources, record, bad = {}, [], 0
    for s in used:
        if s in lit:
            sources[s] = load(s, lit[s], cache)
    for s, where, text in excerpts:
        ok = s in sources and norm(text) in sources[s][2]
        bad += 0 if ok else 1
        record.append({'source': s, 'where': where, 'words': len(text.split()), 'matches_source': ok, 'excerpt': norm(text)})
        print('%-4s %-11s %-34s %3d words  %s' % ('ok' if ok else 'DIFF', s, where, len(text.split()), norm(text)[:50]))
    unquoted = [q['where'] for q in items['rq'] if q['intro'] and not q['src']]
    json.dump({'sheet': items.get('title', ''), 'sources': {s: {'author': lit[s]['author'], 'title': lit[s]['title'], 'year': lit[s]['year'], 'gutenberg_ebook': lit[s]['gut'],
                                                              'read_from': sources[s][0], 'sha256': sources[s][1]} for s in sources},
               'excerpts': record}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d excerpts from %d sources; %d differ; %d unknown sources; %d texts with a source line but no source' % (len(excerpts), len(sources), bad, len(unknown), len(unquoted)))
    print('unused rows of LIT:', sorted(set(lit) - set(used)) or 'none')
    return 1 if bad or unknown or unquoted else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
