# wording_check.py: python3 wording_check.py sheet.html   (from the lcc-style-guide skill)
import re, sys, html
src = open(sys.argv[1], encoding='utf-8').read()
src = re.sub(r'<style.*?</style>|<!--.*?-->', ' ', src, flags=re.S)
scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', src, flags=re.S)
page = re.sub(r'<script.*?</script>', ' ', src, flags=re.S)
strings = []                       # student-facing text inside scripts lives in string literals
for js in scripts:
    js = re.sub(r'/\*.*?\*/', ' ', js, flags=re.S)
    strings += [a or b for a, b in re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js)]
text = page + ' \n '.join(s for s in strings if ' ' in s)
text = re.sub(r'\$\$.*?\$\$|\$[^$\n]*\$', ' MATH ', text, flags=re.S)     # leave typeset math out
text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
DASH = chr(8212)                   # the em dash, written this way so this file contains none
WATCH = (r"\b(always|never|exactly|every\w*|guarantee\w*|fastest|instantly|trap\w*|gauntlet|sprint|"
         r"power moves?|trick\w*|hack\w*|wrong|amazing|awesome|outstanding|nail(?:ed|s)?|crush\w*|"
         r"test speed|test-ready|los(?:e|es|t) the point)\b|!(?=[\s'\"]|$)|" + DASH)
seen = set()
for m in re.finditer(WATCH, text, flags=re.I):
    a, b = max(0, m.start() - 60), min(len(text), m.end() + 60)
    line = ' '.join(text[a:b].split())
    if line not in seen:
        seen.add(line)
        print('%-12s ...%s...' % (m.group(0), line))
print(len(seen), 'line(s) to reread;', text.count(DASH), 'em dash(es) in student-facing text')
