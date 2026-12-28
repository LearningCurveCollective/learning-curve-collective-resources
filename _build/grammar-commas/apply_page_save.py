#!/usr/bin/env python3
"""Put page_save.js into the two hand-built grammar sheets (SAT Grammar 1 and 2), so that they save every answer.

    python3 apply_page_save.py PAGE.html [PAGE.html ...]      add the script, or replace an older copy of it
    python3 apply_page_save.py --check PAGE.html [...]        say whether each page holds the current script; change nothing
    python3 apply_page_save.py --strip PAGE.html [...]        take the script out again

The script goes in as the last script on the page, just before </body>, between two marker comments. Nothing else on the
page changes, and the page's first <script> stays where it is: the builders of the other sheets cut the header and the footer
out of SAT Grammar 2 at that tag. Running it twice gives the same page as running it once. README, "What a sheet saves".
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BEGIN, END = '<script>/* lcc-save-all:begin */\n', '\n/* lcc-save-all:end */</script>\n'
BLOCK = re.compile(re.escape(BEGIN) + r'.*?' + re.escape(END), re.S)
NEEDS = ('function pickChoice(', 'RK_ADAPTER', '</body>')


def block():
    js = open(os.path.join(HERE, 'page_save.js'), encoding='utf-8').read().strip()
    if '</script' in js.lower() or 'lcc-save-all:end' in js:
        sys.exit('page_save.js must not hold a closing script tag or the end marker')
    return BEGIN + js + END


def strip(page):
    return BLOCK.sub('', page)


def apply(page):
    page = strip(page)
    for need in NEEDS:
        if need not in page:
            raise ValueError('the page has no %r: this script is for the hand-built grammar sheets only' % need)
    end = page.rindex('</body>')      # the last one: the report the page writes holds a </body> of its own, inside a string
    if page[end:].strip() != '</body>\n</html>':
        raise ValueError('the page should end with </body> and </html>')
    first = page.index('<script>')
    out = page[:end] + block() + page[end:]
    if out.index('<script>') != first:
        raise ValueError("the page's first <script> moved")
    return out


def main(argv):
    mode = 'apply'
    if argv and argv[0] in ('--check', '--strip'):
        mode, argv = argv[0][2:], argv[1:]
    if not argv:
        sys.exit(__doc__)
    bad = 0
    for path in argv:
        page = open(path, encoding='utf-8').read()
        name = os.path.basename(path)
        try:
            new = strip(page) if mode == 'strip' else apply(page)
        except ValueError as e:
            print('STOP  %s: %s' % (name, e))
            bad += 1
            continue
        if mode == 'check':
            ok = new == page
            print('%s  %s' % ('ok   ' if ok else 'STALE', name) + ('' if ok else ': run apply_page_save.py on it'))
            bad += 0 if ok else 1
            continue
        if new == page:
            print('same  %s' % name)
        else:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
            print('%s  %s' % ('wrote' if mode == 'apply' else 'strip', name))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
