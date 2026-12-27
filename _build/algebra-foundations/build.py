#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Algebra Foundations: builds one sheet from its content file and the shared shell.

    python3 build.py sheet-05                 writes out/<sheet file>.html and out/<sheet>-data.json
    python3 build.py sheet-05 --out DIR       writes into DIR instead

The page is one self-contained HTML file: the shell's styles and scripts and the sheet's data are inlined.
Nothing here checks the mathematics; that is verify.py's job.  This file only lays the page out and refuses
to write a page with an em dash or a missing piece.
"""
import importlib.util, json, os, re, sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series

DASH = chr(8212)


def load_content(sheet_dir):
    spec = importlib.util.spec_from_file_location('content', os.path.join(sheet_dir, 'content.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(*parts):
    with open(os.path.join(*parts), encoding='utf-8') as f:
        return f.read()


def frac(expr):
    """The value of a formula such as '12 * F(5, 6)', as an exact fraction."""
    val = eval(expr, {'__builtins__': {}}, {'F': Fraction})
    val = Fraction(val)
    return {'n': val.numerator, 'd': val.denominator}


# ---------------------------------------------------------------------------------------------------------
# the data the page's engine reads (window.AF_DATA)
# ---------------------------------------------------------------------------------------------------------
def make_data(C):
    n = C.SHEET['number']
    skills = {}
    tab_label = {ln['tab']: ln['title'] for ln in C.LEARN}
    for key, sid, name, tab, sheet in C.SKILLS:
        skills[key] = {'id': sid, 'name': name, 'tab': tab, 'label': tab_label.get(tab), 'sheet': series.sheet_ref(sheet) if sheet else None}
    mistakes = {k: {'id': v[0], 'name': v[1], 'check': v[2]} for k, v in C.MISTAKES.items()}

    def pat_skill(pat):
        return C.PATTERN_SKILL[pat[:2]]

    prereq = []
    for i, q in enumerate(C.PREREQ):
        item = {'id': 'pre-%d' % (i + 1), 'kind': q['kind'], 'prompt': q['prompt'], 'skill': q['skill']}
        if q['kind'] != 'num':
            item['src'] = q['src']
        else:
            item.update(tex=q['tex'], answer=frac(q['answer']), steps=q['steps'],
                        wrongs=[{'key': k, 'value': frac(e)} for k, e in q['wrongs']])
        prereq.append(item)

    learn = []
    for i, ln in enumerate(C.LEARN):
        def items(kind, short):
            out = []
            for j, it in enumerate(ln[kind]):
                out.append({'id': '%s-%s%d' % (ln['tab'], short, j + 1), 'src': it['src'], 'skill': it.get('skill', ln['skill']),
                            'blanks': [b if b == 'concl' else list(b) for b in it['blanks']],
                            'mode': kind, 'work': it.get('work', kind == 'faded' and j == 0)})
            return out
        learn.append({'tab': ln['tab'], 'skill': ln['skill'], 'label': 'Skill %d' % (i + 1), 'title': ln['title'],
                      'worked': [w['src'] for w in ln['worked']], 'faded': items('faded', 'f'), 'quick': items('quick', 'q')})

    sets = []
    for key, label, title, mode in C.SET_INFO:
        sets.append({'key': key, 'label': label, 'title': (label + ': ' + title) if label != title.split()[0] else title, 'mode': mode,
                     'items': [{'id': 'p-%s-%02d' % (key, j + 1), 'src': src, 'pat': pat, 'skill': pat_skill(pat)}
                               for j, (src, pat) in enumerate(C.SETS[key])]})
    find = [{'id': 'find-%d' % (i + 1), 'src': f['src'], 'inj': {'key': f['inj'][0], 'at': f['inj'][1]}, 'skill': f['skill'], 'choices': f['choices']}
            for i, f in enumerate(C.FIND)]
    exit_items = [{'id': 'exit-%02d' % (i + 1), 'src': src, 'pat': pat, 'skill': pat_skill(pat)} for i, (src, pat) in enumerate(C.EXIT)]
    word = None
    if getattr(C, 'WORD', None):
        word = {'mode': C.WORD['mode'], 'title': T['word_title'],
                'items': [{'id': 'word-%d' % (i + 1), 'kind': 'word', 'src': w['src'], 'skill': w['skill'], 'label': w['label'],
                           'story': w['story'], 'let': w.get('let', ''), 'setup': w['setup'], 'answer': w['answer']} for i, w in enumerate(C.WORD['items'])]}
    return {
        'sheet': {'number': n, 'title': series.full_title(n), 'short': series.SHEETS[n][1], 'file': series.file_name(n),
                  'storage': C.SHEET['storage'], 'exitBar': C.SHEET['exit_bar'], 'kind': C.SHEET['kinds'][0], 'exitMode': C.SHEET.get('exit_mode', 'sol'),
                  'next': series.sheet_ref(C.SHEET['next']) if C.SHEET.get('next') else None, 'leads': C.SHEET['leads']},
        'skills': skills, 'mistakes': mistakes, 'patSkill': C.PATTERN_SKILL,
        'why': {'src': C.WHY['src'], 'marks': C.WHY['marks']}, 'prereq': prereq, 'see': {'presets': C.SEE['presets']},
        'learn': learn, 'sets': sets, 'find': find, 'word': word, 'exit': exit_items,
    }


# ---------------------------------------------------------------------------------------------------------
# the words every sheet's Practice and Check tabs share
# ---------------------------------------------------------------------------------------------------------
T = {
    'practice_intro': 'There is no time limit here. Work each problem on paper, one move per line, then enter your answer. '
                      'Each answer is checked as soon as you enter it. If an answer is not right, the full steps appear so you can compare them with your work.',
    'practice_format': 'You can enter fractions as 7/3 or 2.333; both are accepted. The numbered problems are the same for everyone, so a tutor can assign them by number.',
    'practice_sol': 'In some sets, an answer can also be No solution or All real numbers. Those sets show a button for each.',
    'find_intro': 'Each solution below has one line that does not follow from the line above it. Tap that line, then choose what went wrong. '
                  'The lines after it follow from the mistake, so look for the first line that is off.',
    'exit_intro': 'Ten mixed problems with no time limit. Work each one on paper, enter your answers, then press Check my Exit Ticket. '
                  'A score of %d or %d means you are ready for the next sheet. A lower score names the skills to review.',
    'results_intro': 'Your answers are saved in this browser, but they are not sent to your tutor automatically. Use the buttons below to share them.',
    'results_what': 'The tables count your first try at each numbered question.',
    'print_intro': 'Choose the sets to print. Each problem has room for your steps, and the answer key prints on its own page.',
    'faded_intro': 'Each example below is partly worked. Fill in the missing terms, one line at a time.',
    'word_title': 'Word Problems (Optional)',
    'word_intro': 'This tab is optional. Each problem is a short story that leads to an equation like the ones on this sheet.',
    'word_how': 'Choose a letter for the number the question asks for, write an equation, and solve it on paper with one move per line. Then enter your answer. '
                'There is no time limit. If an answer is not right, the steps show one way to write the equation and solve it.',
    'word_sol': 'If no number fits the story, choose No solution. If every number fits, choose All real numbers.',
    'word_format': 'Enter the number only, without its unit. You can enter a fraction as 15/2 or as 7.5.',
    'quick_intro': '%s problems. The move for each line is named above it, and each line has a blank to fill in.',
}


T_SHARED = dict(T)          # a sheet may reword some of these lines in its own TEXT table (a sheet of expressions has no equations to solve)


NUMBER_WORDS = {3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten', 12: 'Twelve'}


def tab_buttons(C):
    rows = [
        ('Start', 'start', [('why', 'Why It Matters'), ('see', 'See It')]),
        ('Learn', 'learn', [(ln['tab'], '%d %s' % (i + 1, ln['short'])) for i, ln in enumerate(C.LEARN)]),
        ('Practice', 'practice', [('practice', 'Skill Practice'), ('find', 'Find the Mistake')] + ([('word', T['word_title'])] if getattr(C, 'WORD', None) else [])),
        ('Check', 'check', [('exit', 'Exit Ticket'), ('results', 'Results for Your Tutor'), ('print', 'Printable Worksheet')]),
    ]
    out = ['<div class="tab-buttons">']
    first = True
    for label, group, tabs in rows:
        out.append('    <div class="tab-row"><span class="tab-row-label">%s</span>' % label)
        for name, text in tabs:
            out.append('        <button class="tab-button%s" data-group="%s" data-tab="%s" onclick="switchTab(\'%s\', this)">%s</button>'
                       % (' active' if first else '', group, name, name, text))
            first = False
        out.append('    </div>')
    out.append('</div>')
    return '\n'.join(out)


def head(title):
    return '<div class="section-header"><h2>%s</h2></div>' % title


def tab_why(C):
    w = C.WHY
    h = ['<div id="tab-why" class="tab-content active">', head('Why It Matters'), '<div class="card green">']
    h += ['<p>%s</p>' % p for p in w['paras']]
    h += ['<div id="af-why-chain"></div>', '<p style="margin-top:14px;margin-bottom:0">%s</p>' % w['after'], '</div>']
    h += ['<h3 class="af-h3">%s</h3>' % w['check_title'], '<p>%s</p>' % w['check_intro'], '<div id="af-prereq"></div>', '</div>']
    return '\n'.join(h)


def tab_see(C):
    s = C.SEE
    return '\n'.join([
        '<div id="tab-see" class="tab-content">', head(s['title']), '<p>%s</p>' % s['intro'],
        '<p class="af-howto"><strong>How to use it.</strong> %s</p>' % s['howto'],
        '<div id="af-figure"></div>', '<p style="margin-top:14px">%s</p>' % s['try'],
        '<div class="idea-box"><strong>The idea.</strong> %s</div>' % s['idea'], '</div>'])


def tab_skill(ln):
    tab = ln['tab']
    h = ['<div id="tab-%s" class="tab-content">' % tab,
         '<div class="section-header"><h2>%s</h2><button class="af-linkbtn" data-link="%s">Copy the link to this tab</button></div>' % (ln['title'], tab),
         '<p>%s</p>' % ln['intro'],
         '<div class="card af-steps"><span class="af-label">The steps</span><ol>']
    h += ['<li>%s</li>' % s for s in ln['steps']]
    h += ['</ol><p class="af-note">%s</p></div>' % ln['note']]
    for w in ln['worked']:
        h.append('<div class="card green"><span class="af-label gold">%s</span><div class="af-worked" data-src="%s"></div></div>' % (w['label'], w['src']))
    h.append('<h3 class="af-h3">Common Mistakes and What to Check</h3>')
    for i, (title, body, check) in enumerate(ln['mistakes']):
        h.append('<div class="warning-box"><h4>Common mistake %d: %s</h4><p>%s</p><p><strong>What to check:</strong> %s</p></div>' % (i + 1, title, body, check))
    h += ['<h3 class="af-h3">Faded Examples</h3>', '<p>%s</p>' % T['faded_intro'], '<div id="af-faded-%s"></div>' % tab,
          '<h3 class="af-h3">Quick Check: Can You Apply It?</h3>', '<p>%s</p>' % (T['quick_intro'] % NUMBER_WORDS[len(ln['quick'])]), '<div id="af-quick-%s"></div>' % tab, '</div>']
    return '\n'.join(h)


def tab_practice(C, data):
    sol = [s['title'] for s in data['sets'] if s['mode'] == 'sol']
    h = ['<div id="tab-practice" class="tab-content">', head('Skill Practice'), '<p>%s</p>' % T['practice_intro']]
    if sol:
        h.append('<p>%s</p>' % T['practice_sol'])
    h.append('<p class="af-small">%s</p>' % T['practice_format'])
    h.append('<div class="af-pills" id="af-pills">')
    for s in data['sets']:
        h.append('<button class="af-pill" data-set="%s">%s <small>0/%d</small></button>' % (s['key'], s['label'], len(s['items'])))
    h.append('</div><div id="af-sets">')
    for s in data['sets']:
        h.append('<div class="af-setbox" id="af-set-%s" hidden></div>' % s['key'])
    h.append('</div></div>')
    return '\n'.join(h)


def tab_word(C):
    h = ['<div id="tab-word" class="tab-content">', head(T['word_title']), '<p>%s</p>' % T['word_intro'], '<p>%s</p>' % T['word_how']]
    if C.WORD['mode'] == 'sol':
        h.append('<p>%s</p>' % T['word_sol'])
    h += ['<p class="af-small">%s</p>' % T['word_format'], '<p class="af-small af-setcount" id="af-word-count"></p>', '<div id="af-word"></div>', '</div>']
    return '\n'.join(h)


def tab_rest(C):
    bar = C.SHEET['exit_bar']
    return '\n'.join([
        '<div id="tab-find" class="tab-content">', head('Find the Mistake'), '<p>%s</p>' % T['find_intro'], '<div id="af-find"></div>', '</div>'] +
        ([tab_word(C)] if getattr(C, 'WORD', None) else []) + [
        '<div id="tab-exit" class="tab-content">', head('Exit Ticket'), '<p>%s</p>' % (T['exit_intro'] % (bar, len(C.EXIT))),
        '<div id="af-exit"></div><div id="af-exit-out"></div>', '</div>',
        '<div id="tab-results" class="tab-content">', head('Results for Your Tutor'), '<p>%s</p>' % T['results_intro'],
        '<p class="af-small">%s</p>' % T['results_what'], '<div id="af-results"></div>', '</div>',
        '<div id="tab-print" class="tab-content">', head('Printable Worksheet'), '<p>%s</p>' % T['print_intro'],
        '<div id="af-printopts" class="af-printopts card"></div>', '</div>'])


PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s | Learning Curve Collective</title>
<meta name="description" content="%(description)s">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&display=swap" rel="stylesheet">
<script>
window.AF_MJ = new Promise(function (done) { window.AF_MJ_READY = done; });
window.MathJax = {
    tex: { inlineMath: [["$","$"]], displayMath: [["$$","$$"]] },
    svg: { fontCache: 'global' },
    startup: { typeset: false, ready: function () { MathJax.startup.defaultReady(); MathJax.startup.promise.then(function () { window.AF_MJ_READY(); }); } }
};
</script>
<script id="MathJax-script" async src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js"></script>
<style>
%(css)s
</style>
</head>
<body>
<div class="header">
    <div class="header-left">
        <div class="header-logo"><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" aria-label="Learning Curve Collective home" style="display:flex;width:100%%;height:100%%;align-items:center;justify-content:center;"><img src="%(logo)s" alt="Learning Curve Collective logo"></a></div>
        <div class="header-text">
            <h1>%(title)s</h1>
            <div class="subtitle">INTERACTIVE WORKSHEET</div>
            <a href="../index.html" class="lib-back" style="display:inline-block;margin-top:6px;font-size:13px;font-weight:600;color:var(--gold);text-decoration:none;">&larr; Back to the library</a>
        </div>
    </div>
    <div class="header-right">
        <a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="font-family: 'Switzer', 'Space Grotesk', sans-serif; font-size: 18px; font-weight: 700; letter-spacing: 0.5px; color: white; text-decoration: none;">Learning Curve Collective</a>
        <div class="subtitle" style="margin-top: 4px;">%(series)s &bull; %(unit)s</div>
    </div>
</div>
<div class="container">
%(tabs)s
%(panes)s
</div>
<div class="footer"><p class="lib-back-foot" style="margin:0 0 10px;font-size:14px;font-weight:600;"><a href="../index.html" style="color:var(--gold-light, #E8C08A);text-decoration:none;">&larr; Back to the library</a></p>
    <p><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="color: white; text-decoration: none; font-family: 'Switzer', 'Space Grotesk', sans-serif; font-weight: 700; letter-spacing: 0.5px;">Learning Curve Collective</a>: %(title)s</p>
    <p style="font-size: 12px; margin-top: 10px;"><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="color: var(--gold-light); text-decoration: none;">learningcurvecollective.com</a></p>
</div>
<div id="af-print"></div>
<script>
window.AF_DATA = %(data)s;
</script>
<script>
%(js)s
</script>
</body>
</html>
'''


def build(sheet_dir):
    C = load_content(sheet_dir)
    T.clear()
    T.update(T_SHARED)
    unknown = set(getattr(C, 'TEXT', {})) - set(T_SHARED)
    if unknown:
        raise SystemExit('build.py stopped: TEXT rewords lines the builder does not have: %s' % ', '.join(sorted(unknown)))
    T.update(getattr(C, 'TEXT', {}))
    data = make_data(C)
    n = C.SHEET['number']
    shell = os.path.join(HERE, 'shell')
    scripts = ['core.js'] + list(C.SHEET.get('uses', []))          # a model may be built on another one (expr.js works with signed.js)
    for kind in C.SHEET['kinds']:
        scripts += ['%s.js' % kind, '%s_gen.js' % kind]
    js = [read(shell, name) for name in scripts]
    if C.SHEET.get('figure'):
        js.append(read(sheet_dir, C.SHEET['figure']))
    js.append(read(shell, 'engine.js'))
    css = read(shell, 'base.css').strip()
    if C.SHEET.get('figure_css'):                                  # a figure drawn with boxes brings its own styles
        css += '\n' + read(sheet_dir, C.SHEET['figure_css']).strip()
    panes = [tab_why(C), tab_see(C)] + [tab_skill(ln) for ln in C.LEARN] + [tab_practice(C, data), tab_rest(C)]
    page = PAGE % {
        'title': series.full_title(n), 'description': C.SHEET['description'],
        'css': css, 'logo': read(shell, 'logo-base64.txt').strip(),
        'series': series.SERIES, 'unit': series.unit_name(series.SHEETS[n][0]),
        'tabs': tab_buttons(C), 'panes': '\n\n'.join(panes),
        'data': json.dumps(data, ensure_ascii=True, separators=(',', ':')).replace('</', '<\\/'),
        'js': '\n'.join(js).replace('</script', '<\\/script'),
    }
    problems = []
    if DASH in page:
        problems.append('an em dash, near: ' + ' | '.join(page[max(0, m.start() - 40):m.start() + 20].replace('\n', ' ') for m in re.finditer(DASH, page)))
    for pane in re.findall(r'data-tab="(\w+)"', page):
        if 'id="tab-%s"' % pane not in page:
            problems.append('no pane for the tab "%s"' % pane)
    if problems:
        raise SystemExit('build.py stopped:\n  ' + '\n  '.join(problems))
    return page, data


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    sheet_dir = os.path.join(HERE, args[0]) if not os.path.isabs(args[0]) else args[0]
    out_dir = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, 'out')
    os.makedirs(out_dir, exist_ok=True)
    page, data = build(sheet_dir)
    name = series.file_name(data['sheet']['number'])
    with open(os.path.join(out_dir, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    with open(os.path.join(out_dir, os.path.basename(sheet_dir.rstrip('/')) + '-data.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write('\n')
    print('built %s (%d bytes)' % (os.path.join(out_dir, name), len(page.encode('utf-8'))))


if __name__ == '__main__':
    main()
