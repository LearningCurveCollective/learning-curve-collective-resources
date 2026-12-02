#!/usr/bin/env python3
"""Build a comma-series sheet from a content module, on the SAT Grammar 2 shell.

Usage (from this folder):
    python3 build_sheet.py content_commas2 ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py <out_dir>

Same assembly as build_commas1.py, plus optional EXTRA_CSS / EXTRA_JS file lists on the content module
(sheet-specific additions, so the shared engine.js and extra.css stay as Commas 1 was built with).
"""
import importlib, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib


def load_kit(path):
    spec = importlib.util.spec_from_file_location('results_kit_generic', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(name):
    return open(os.path.join(HERE, name), encoding='utf-8').read()


def main(module, shell_path, kit_path, out_dir):
    C = importlib.import_module(module)
    kit = load_kit(kit_path)
    shell = kit.strip(open(shell_path, encoding='utf-8').read())
    head = shell[:shell.index('</style>')]
    head = re.sub(r'<title>.*?</title>', '<title>%s: Interactive Worksheet</title>' % C.TITLE, head, flags=re.S)
    header = shell[shell.index('<div class="header">'):shell.index('<div class="container">')]
    header = re.sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % C.TITLE, header, flags=re.S)
    header = re.sub(r'(<div class="subtitle" style="margin-top: 4px;">).*?(</div>)', lambda m: m.group(1) + C.SUBTITLE + m.group(2), header, flags=re.S)
    footer = shell[shell.index('<div class="footer">'):shell.index('<script>')]
    footer = footer.replace('SAT Grammar 2: Sentence Boundaries', C.TITLE)
    assert C.TITLE in header and C.TITLE in footer and C.SUBTITLE in header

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
    panes = ''.join('<div id="tab-%s" class="tab-content%s">%s</div>\n' % (tid, ' active' if i == 0 else '', tabs[tid]) for i, tid in enumerate(order))

    skq = {s['id']: {'kind': s['kind'], 'q': s['q'], 'correct': s['correct']} for s in lib.SKILL}
    js = read('engine.js')
    js = (js.replace('/*KEY*/', json.dumps(key)).replace('/*TIME*/', str(C.TIME))
            .replace('/*SKILL_ORDER*/', json.dumps(C.SKILL_ORDER)).replace('/*SKQ*/', json.dumps(skq, ensure_ascii=False)))
    js += ''.join('\n' + read(f) for f in getattr(C, 'EXTRA_JS', []))
    css = read('extra.css') + ''.join(read(f) for f in getattr(C, 'EXTRA_CSS', []))

    html = (head + css + '</style>\n</head>\n<body>\n' + header + '<div class="container">\n    <div class="tab-buttons tab-rows">' + rows + '</div>\n'
            + panes + '</div>\n' + footer + '<script>\n' + js + '\n</script>\n</body>\n</html>\n')
    html = kit.inject(html, path=C.FILE)
    j = html.rindex('</body>')
    html = html[:j] + '<script>\n' + read('kit_ext.js') + '</script>\n' + html[j:]

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, C.FILE)
    open(out, 'w', encoding='utf-8').write(html)
    lib.dump_items(os.path.join(HERE, module.replace('content_', '') + '_items.json'))
    print('built', out, len(html), 'bytes;', len(key), 'practice questions;', len(lib.SKILL), 'skill items;', len(lib.ITEMS), 'multiple-choice items')


if __name__ == '__main__':
    main(*sys.argv[1:5])
