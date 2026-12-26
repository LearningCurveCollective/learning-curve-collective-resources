#!/usr/bin/env python3
"""Build a sheet of the SAT Reading series (SAT Reading 3 on) on the SAT Grammar 2 shell.

Usage (from this folder):
    python3 build_reading.py content_reading3 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

The assembly is the comma series' build_sheet.py, as build_wic.py uses it, with two differences: the shared parts
(lib.py, engine.js, engine_choose.js, extra.css, extra_choose.css, kit_ext.js) are read from the comma kit folder,
and the reading series' own parts (rlib.py, engine_read.js, extra_read.css, kit_ext_read.js) are read from this
folder and added after them. The build also writes <name>_items.json beside the builder: every question with its
key, its skill tag, the mistake tag and reason of every choice, and the words in the text each one points to.

A sheet with a dollar sign anywhere in its tabs or its Skill Practice items also gets report_plain_read.js, which
writes the results report for a tutor without the math renderer (two dollar amounts in one line would otherwise
be shown as a formula). A sheet without a dollar sign is built exactly as before.
"""
import importlib, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_kit(path):
    spec = importlib.util.spec_from_file_location('results_kit_generic', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(module, commas_dir, shell_path, kit_path, out_dir):
    commas_dir = os.path.abspath(commas_dir)
    sys.path.insert(0, commas_dir)
    sys.path.insert(0, HERE)
    import lib, rlib
    C = importlib.import_module(module)
    kit = load_kit(kit_path)

    def shared(name):
        return open(os.path.join(commas_dir, name), encoding='utf-8').read()

    def own(name):
        return open(os.path.join(HERE, name), encoding='utf-8').read()

    shell = kit.strip(open(shell_path, encoding='utf-8').read())
    head = shell[:shell.index('</style>')]
    head = re.sub(r'<title>.*?</title>', '<title>%s: Interactive Worksheet</title>' % C.TITLE, head, flags=re.S)
    header = shell[shell.index('<div class="header">'):shell.index('<div class="container">')]
    header = re.sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % C.TITLE, header, flags=re.S)
    header = re.sub(r'(<div class="subtitle" style="margin-top: 4px;">).*?(</div>)', lambda m: m.group(1) + C.SUBTITLE + m.group(2), header, flags=re.S)
    footer = shell[shell.index('<div class="footer">'):shell.index('<script>')]
    footer = footer.replace('SAT Grammar 2: Sentence Boundaries', C.TITLE)
    if getattr(C, 'FOOT_NOTE', None):
        orig = 'All passages and questions are original to Learning Curve Collective.'
        assert orig in footer, 'the shell footer changed'
        footer = footer.replace(orig, C.FOOT_NOTE)
    assert C.TITLE in header and C.TITLE in footer and C.SUBTITLE in header
    assert 'Back to the library' in header and 'Back to the library' in footer, 'the shell should carry the library links'

    tabs, key = C.build_tabs()
    rows, first = '', True
    for label, items in C.TABS:
        btns = ''
        for tid, tlabel, group in items:
            btns += '<button class="tab-button%s" id="btn-%s" data-group="%s" onclick="switchTab(\'%s\', this)">%s</button>' % (
                ' active' if first else '', tid, group, tid, tlabel)
            first = False
        rows += '<div class="tab-row"><span class="tab-row-label">%s</span>%s</div>' % (label, btns)
    order = [tid for _, items in C.TABS for tid, _, _ in items]
    assert set(order) == set(tabs), 'tabs and TABS differ: %s' % (set(order) ^ set(tabs))
    panes = ''.join('<div id="tab-%s" class="tab-content%s">%s</div>\n' % (tid, ' active' if i == 0 else '', tabs[tid]) for i, tid in enumerate(order))

    skq = {s['id']: {'kind': s['kind'], 'q': s['q'], 'correct': s['correct']} for s in lib.SKILL}
    miss = {v[1]: v[2] for v in rlib.MISTAKES.values()}
    js = shared('engine.js')
    js = (js.replace('/*KEY*/', json.dumps(key)).replace('/*TIME*/', str(C.TIME))
            .replace('/*SKILL_ORDER*/', json.dumps(C.SKILL_ORDER)).replace('/*SKQ*/', json.dumps(skq, ensure_ascii=False)))
    js += '\n' + shared('engine_choose.js') + '\n' + own('engine_read.js').replace('/*MISS*/', json.dumps(miss, ensure_ascii=False))
    css = shared('extra.css') + shared('extra_choose.css') + own('extra_read.css')
    css += getattr(C, 'CSS', '')        # styles that one sheet needs (the tables and graphs of SAT Reading 6)

    html = (head + css + '</style>\n</head>\n<body>\n' + header + '<div class="container">\n    <div class="tab-buttons tab-rows">' + rows + '</div>\n'
            + panes + '</div>\n' + footer + '<script>\n' + js + '\n</script>\n</body>\n</html>\n')
    html = kit.inject(html, path=C.FILE)
    j = html.rindex('</body>')
    money = any('$' in t for t in tabs.values()) or '$' in json.dumps(skq, ensure_ascii=False)
    plain = '<script>\n' + own('report_plain_read.js') + '</script>\n' if money else ''
    assert not money or ('window.MathJax = ' in html and '<body><div class="wrap">' in html), 'the results kit writes its report another way now: check report_plain_read.js'
    html = html[:j] + '<script>\n' + shared('kit_ext.js') + '</script>\n<script>\n' + own('kit_ext_read.js') + '</script>\n' + plain + html[j:]

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, C.FILE)
    open(out, 'w', encoding='utf-8').write(html)
    rlib.dump_all(os.path.join(HERE, module.replace('content_', '') + '_items.json'), {'lit': getattr(C, 'LIT', {}), 'snippets': [list(x) for x in getattr(C, 'SNIPPETS', [])],
                   'taught': {rlib.SKILLS[k]: {'tab': v[0], 'tab_name': v[1], 'label': k} for k, v in getattr(C, 'TAUGHT', {}).items()},
                   'skill_order': C.SKILL_ORDER, 'file': C.FILE, 'title': C.TITLE})
    print('built', out, len(html), 'bytes;', len(key), 'practice questions;', len(lib.SKILL), 'skill items;',
          len(rlib.RQ), 'questions with a reason for every choice;', len(rlib.QUICK), 'quick items;',
          'plain results report (the sheet has dollar signs)' if money else 'results report as the kit writes it')


if __name__ == '__main__':
    main(*sys.argv[1:6])
