#!/usr/bin/env python3
"""Build ACT Reading: One Passage, Three Strategies on the library's verbal sheet shell.

Usage (from this folder):
    python3 build_act_reading.py ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/act

The head styles, the header and the footer come from the live SAT Grammar 2 file (the same shell the comma
series and the Words in Context strategy sheet use). The results kit (autosave, "Results for your tutor")
comes from the SAT math skill folder; this sheet registers its own adapter with it. Everything else is in
this folder: content_act_reading.py (all copy), engine_act_reading.js, extra_act_reading.css.
"""
import importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))

ADAPTER = r'''
var RK_ADAPTER = {
    bannerHost: function() { return document.querySelector('.container'); },
    fabBottom: 16,
    hooks: [],
    snapshot: function() { return arSnapshot(); },
    restore: function(s) { arRestore(s); },
    collect: function() { return arCollect(); }
};
'''

ACT_MARK = ('ACT&reg; is a registered trademark of ACT Education Corp., which is not affiliated with and does not endorse this material. '
            'The passage and questions are original to Learning Curve Collective.')


def load_kit(path):
    spec = importlib.util.spec_from_file_location('results_kit_generic', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def own(name):
    return open(os.path.join(HERE, name), encoding='utf-8').read()


def main(shell_path, kit_path, out_dir):
    sys.path.insert(0, HERE)
    import ar_lib
    import content_act_reading as C
    kit = load_kit(kit_path)

    shell = kit.strip(open(shell_path, encoding='utf-8').read())
    head = shell[:shell.index('</style>')]
    head = re.sub(r'<title>.*?</title>', '<title>%s: Interactive Worksheet</title>' % C.TITLE, head, flags=re.S)
    header = shell[shell.index('<div class="header">'):shell.index('<div class="container">')]
    header = re.sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % C.TITLE, header, flags=re.S)
    header = re.sub(r'(<div class="subtitle" style="margin-top: 4px;">).*?(</div>)', lambda m: m.group(1) + C.SUBTITLE + m.group(2), header, flags=re.S)
    footer = shell[shell.index('<div class="footer">'):shell.index('<script>')]
    footer = footer.replace('SAT Grammar 2: Sentence Boundaries', C.TITLE)
    footer, n = re.subn(r'SAT&reg; is a registered trademark of College Board,.*?Learning Curve Collective\.', ACT_MARK, footer, flags=re.S)
    assert n == 1, 'the shell footer should carry one trademark line'
    assert C.TITLE in header and C.TITLE in footer and C.SUBTITLE in header and 'SAT' not in footer
    assert 'Back to the library' in header and 'Back to the library' in footer, 'the shell should carry the library links'

    tabs = C.build_tabs()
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

    d = ar_lib.data(C)
    html = (head + own('extra_act_reading.css') + '</style>\n</head>\n<body>\n' + header
            + '<div class="container">\n    <div class="tab-buttons tab-rows">' + rows + '</div>\n' + panes + '</div>\n' + footer
            + ar_lib.data_script(d) + '<script>\n' + own('engine_act_reading.js') + '\n</script>\n</body>\n</html>\n')
    kit.ADAPTERS['walk'] = ADAPTER
    html = kit.inject(html, family='walk', sheet_title=C.TITLE, path=C.FILE)

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, C.FILE)
    open(out, 'w', encoding='utf-8').write(html)
    words = sum(len(s.split()) for para in C.PARAS for s in para)
    print('built', out, len(html), 'bytes;', len(C.PARAS), 'paragraphs,', words, 'words;', len(C.QUESTIONS), 'questions;',
          ', '.join('%s %d steps' % (k, len(d['runs'][k]['steps'])) for k in C.RUN_ORDER))


if __name__ == '__main__':
    main(*sys.argv[1:4])
