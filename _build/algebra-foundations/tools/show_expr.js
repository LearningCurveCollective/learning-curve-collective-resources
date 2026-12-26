/* Algebra Foundations: prints an expression problem's chain with the places a blank can sit, for choosing blanks in content.py.
     node tools/show_expr.js '2(x + 3) - 4(x - 1)' ['3x^2 - 2x + 1 ; x = -2' ...]        add --wrong to list each named mistake's answer
   Each line of the chain is one step (numbered from 0).  Under it, every number or term the move produced is listed
   as (step, 'L', place) with what a student would type there and the mistakes the page can recognize. */
const AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/expr.js');
const L = AF.expr, F = AF.F;
const wrong = process.argv.includes('--wrong');
function txt(tex) { return tex.replace(/\\dfrac\{ ?([^}]*?) ?\}\{ ?([^}]*?) ?\}/g, '[$1]/[$2]').replace(/\\text\{([^}]*)\}/g, '$1').replace(/,\\quad/g, ',').replace(/\\cdot/g, '*').replace(/\\div/g, '/').replace(/\^\{(\d)\}/g, '^$1'); }
function show(v) { return typeof v === 'number' ? String(v) : L.termTex(v.c, v.mono); }
function answer(c) { return c.kind === 'expr' ? txt(L.polyTex(c.value)) : F.str(c.value); }

process.argv.slice(2).filter(a => a !== '--wrong').forEach(function (src) {
    const prob = L.make(src), res = L.solve(prob);
    console.log('\n' + src + '    [' + L.shape(prob) + ']    ' + L.prompt(prob).replace(/\$/g, ''));
    console.log('      start   ' + txt(L.piecesTex(res.start.L)) + (res.start.R ? ' = ' + txt(L.piecesTex(res.start.R)) : ''));
    res.steps.forEach(function (st, i) {
        console.log('  ' + i + '  ' + st.type.padEnd(7) + ' ' + txt(L.piecesTex(st.res.L)).padEnd(34) + ' <' + st.move.replace(/\$/g, '') + '>');
        if (st.work) console.log('            work: ' + txt(L.piecesTex(st.work.L)));
        const places = st.made.map(function (idx) {
            const b = L.blank(prob, i, 'L', idx);
            return '(' + i + ", 'L', " + idx + ') ' + show(b.value) + (b.wrong.length ? ' {' + b.wrong.map(w => w.key + ':' + show(w.value)).join(', ') + '}' : '');
        });
        console.log('            ' + (places.join('   ') || '(no place for a blank)'));
    });
    console.log('      answer  ' + txt(L.answerTex(prob)) + '      sites ' + JSON.stringify(res.sites));
    if (wrong) L.mistakes(prob).forEach(function (w) { console.log('        ' + w.key + (w.at === 0 ? '' : ' at ' + w.at) + ' -> ' + answer(w.ans)); });
});
