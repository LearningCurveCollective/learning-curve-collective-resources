#!/usr/bin/env python3
"""assemble.py: build Intro to CS 1 from its parts and lint the result.

    python3 assemble.py [out.html]

Parts: body_top.html, tabs_a.html, tabs_b.html, practice.html (text), fc_data.txt (flashcards),
quiz.js (questions), model.js (rules of the figures), app.js (page code), sheet.css,
plus the shared shell in ../shell (base.css, engine.js, fc_studier.html, logo).
Numbers written as [[name]] come from facts.py; pictures written as [[FIG:name]] come from figs.py.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.join(HERE, '..', 'shell')
sys.path.insert(0, HERE)
import facts, figs  # noqa: E402

TITLE = 'Intro to CS 1: Inside a Computer | Learning Curve Collective'
DESCRIPTION = ('What the parts of a computer do: hardware and software, memory and storage, '
               'the processor and its cores, graphics processors, and the memory ladder.')
OUT_NAME = 'Intro-to-CS-1-Inside-a-Computer.html'
KEY = 'lcc-introcs-1'
FC_DECKS = [('pa', 'The Parts'), ('ms', 'Memory and Storage'), ('pr', 'The Processor'),
            ('lv', 'The Memory Ladder'), ('ap', 'Apply It')]
ANKI_DECK = 'Learning Curve Collective::Intro to CS 1 Inside a Computer'
ANKI_TAGS = 'LCC IntroCS Sheet1'
ANKI_FILE = 'Intro to CS 1 Inside a Computer - Anki - '

HEAD = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>%(title)s</title>
    <meta name="description" content="%(description)s">
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&display=swap" rel="stylesheet">
<style>
%(css)s
</style>
</head>
<body>
'''


def read(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def fill_facts(text, where):
    """Replace [[name]] with the value from facts.py, and [[FIG:name]] with the picture."""
    def one(m):
        k = m.group(1)
        if k.startswith('FIG:'):
            name = k[4:]
            if name not in figs.FIGS:
                raise SystemExit('%s: no picture named %s' % (where, name))
            return figs.FIGS[name]
        if k not in facts.FACTS:
            raise SystemExit('%s: no fact named %s' % (where, k))
        return str(facts.FACTS[k])
    return re.sub(r'\[\[([A-Za-z_0-9:]+)\]\]', one, text)


def parts():
    """The filled text of every source, by name. verify.py reads the same dictionary."""
    out = {}
    for name in ['body_top.html', 'tabs_a.html', 'tabs_b.html', 'practice.html', 'fc_data.txt', 'quiz.js', 'app.js', 'model.js']:
        out[name] = fill_facts(read(HERE, name), name)
    return out


def build():
    P = parts()
    chips = '\n                    '.join(
        '<button class="fc-chip" data-filter="%s" onclick="fcSetFilter(\'%s\',this)">%s <span class="fc-n" id="fcn-%s"></span></button>' % (c, c, n, c)
        for c, n in FC_DECKS)
    studier = read(SHELL, 'fc_studier.html').replace('{{FC_CHIPS}}', chips).replace('{{ANKI_LABEL}}', ANKI_DECK)
    engine = read(SHELL, 'engine.js')
    engine = (engine.replace('{{FC_TOPICS}}', '[' + ','.join("'%s'" % c for c, _ in FC_DECKS) + ']')
              .replace('{{FC_TOPIC}}', '{' + ', '.join("%s:'%s'" % (c, n) for c, n in FC_DECKS)
                       + ", all:'All cards', missed:'Missed', custom:'My deck'}")
              .replace('{{KEY}}', KEY).replace('{{ANKI_DECK}}', ANKI_DECK)
              .replace('{{ANKI_TAGS}}', ANKI_TAGS).replace('{{ANKI_FILE}}', ANKI_FILE))
    css = read(SHELL, 'base.css') + '\n' + read(HERE, 'sheet.css')
    practice = P['practice.html'].replace('{{FC_STUDIER}}', studier).replace('{{FC_DATA}}', P['fc_data.txt'].strip())
    body = P['body_top.html'].replace('{{LOGO}}', read(SHELL, 'logo-base64.txt').strip()) + P['tabs_a.html'] + P['tabs_b.html'] + practice
    script = '\n'.join([P['model.js'], P['quiz.js'], P['app.js'], engine])
    page = (HEAD % {'title': TITLE, 'description': DESCRIPTION, 'css': css}) + body + '\n<script>\n' + script + '\n</script>\n</body>\n</html>\n'
    return page, script


def find_node():
    """Path of Node, or None. The checks that need it say so when it is missing."""
    import shutil
    for p in ('/opt/node22/bin/node', shutil.which('node'), '/opt/homebrew/bin/node', '/usr/local/bin/node'):
        if p and os.path.exists(p):
            return p
    return None


def lint(page, script):
    bad = []
    left = sorted(set(re.findall(r'\{\{[A-Z_]+\}\}|\[\[[A-Za-z_0-9:]+\]\]', page)))
    if left:
        bad.append('unfilled placeholders: %s' % left)
    nohead = re.sub(r'<script.*?</script>|<style.*?</style>', '', page, flags=re.S)
    opens, closes = len(re.findall(r'<div\b', nohead)), len(re.findall(r'</div>', nohead))
    if opens != closes:
        bad.append('div balance: %d open, %d close' % (opens, closes))
    for tag in ['table', 'ul', 'ol', 'p', 'button', 'svg', 'span', 'li', 'tr', 'td', 'th', 'h2', 'h3', 'h4', 'h5', 'strong', 'em', 'a']:
        o, c = len(re.findall(r'<%s\b' % tag, nohead)), len(re.findall(r'</%s>' % tag, nohead))
        if o != c:
            bad.append('<%s> balance: %d open, %d close' % (tag, o, c))
    ids = re.findall(r'\bid="([^"]+)"', nohead)
    dup = sorted(set(i for i in ids if ids.count(i) > 1))
    if dup:
        bad.append('ids used twice: %s' % dup)
    # every id the scripts look up by a fixed name is on the page
    for want in sorted(set(re.findall(r"\$\('([a-z0-9-]+)'\)", script))):
        if want not in ids:
            bad.append('script looks up #%s, which is not on the page' % want)
    # flashcards
    m = re.search(r'<script type="text/plain" id="fc-data">(.*?)</script>', page, flags=re.S)
    cards = [c for c in m.group(1).strip().split('\n---\n')]
    codes = [c for c, _ in FC_DECKS]
    seen = {}
    for i, c in enumerate(cards):
        p = c.split('|||')
        if len(p) != 3 or not all(x.strip() for x in p):
            bad.append('flashcard %d is not "code ||| front ||| back"' % (i + 1)); continue
        if p[0].strip() not in codes:
            bad.append('flashcard %d has an unknown deck code %r' % (i + 1, p[0].strip()))
        if p[1].strip() in seen:
            bad.append('flashcards %d and %d have the same front' % (seen[p[1].strip()], i + 1))
        seen[p[1].strip()] = i + 1
    # the em dash is not used in this library's copy
    if chr(8212) in page:
        bad.append('em dash found %d time(s)' % page.count(chr(8212)))
    if '!' in re.sub(r'<!--.*?-->|<!DOCTYPE html>', '', nohead):
        bad.append('exclamation point in the page text')
    # scripts parse
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(script); tmp = f.name
    node = find_node()
    if node is None:
        print('note: Node was not found on this computer, so the page script was not syntax-checked here')
    else:
        r = subprocess.run([node, '--check', tmp], capture_output=True, text=True)
        if r.returncode:
            bad.append('script does not parse: ' + r.stderr.strip()[:400])
    os.unlink(tmp)
    return bad, len(cards)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out', OUT_NAME)
    page, script = build()
    bad, ncards = lint(page, script)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print('wrote %s (%d bytes, %d flashcards)' % (out, len(page.encode('utf-8')), ncards))
    for b in bad:
        print('LINT:', b)
    sys.exit(1 if bad else 0)
