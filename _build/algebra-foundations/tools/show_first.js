/* Algebra Foundations: prints a first-equations problem's chain with the places a blank can sit, for choosing blanks in content.py.
     node tools/show_first.js '2x + 6 = 14' 'move: x - 6 = 10' 'do: 3x + 4 = 19' 'check: 3x - 5 = 13 ; x = 6'
   Each line of the chain is one step (numbered from 0).  Under it, every place that can carry a blank is listed as
   (step, side, place) with the mistakes a wrong entry there can show. */
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/first.js');
const L = AF.first;

function txt(tex) { return tex.replace(/\\textcolor\{[^}]*\}/g, '').replace(/\\dfrac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)').replace(/\\cdot/g, '*').replace(/\\left|\\right/g, '').replace(/[{}]/g, ''); }

process.argv.slice(2).forEach(function (src) {
    const prob = L.make(src), res = L.solve(prob), pk = L.picks(prob);
    console.log('\n' + src + '    [' + L.shape(prob) + ']' + (L.prompt(prob) ? '   ' + L.prompt(prob).replace(/\$/g, '') : ''));
    console.log('      start   ' + txt(L.piecesTex(res.start.L)) + (res.start.R ? '  =  ' + txt(L.piecesTex(res.start.R)) : ''));
    res.steps.forEach(function (st, i) {
        console.log('  ' + i + '  ' + st.type.padEnd(6) + ' ' + txt(L.piecesTex(st.res.L)) + (st.res.R ? '  =  ' + txt(L.piecesTex(st.res.R)) : '') + '      <' + st.move.replace(/\$/g, '') + '>');
        const places = [];
        ['L', 'R'].forEach(function (side) {
            (st.res[side] || []).forEach(function (p, idx) {
                try {
                    const b = L.blank(prob, i, side, idx);
                    places.push('(' + i + ", '" + side + "', " + idx + ') ' + txt(L.piecesTex([p])) + (b.wrong.length ? ' {' + b.wrong.map(function (w) { return w.key; }).join(',') + '}' : ''));
                } catch (e) {}
            });
        });
        console.log('            ' + (places.join('   ') || '(no place for a blank)'));
    });
    const c = res.concl;
    console.log('      ' + c.kind + (c.kind === 'one' && prob.kind === 'eq' ? '  ' + txt(L.answerTex(prob)) : '  ' + (c.line || c.answer || '').replace(/\$/g, '')) + (pk ? '    picks: ' + pk.options.map(function (o) { return o.key; }).join(' ') : ''));
    console.log('      wrong answers: ' + L.mistakes(prob).map(function (m) { return m.key + (m.pick ? '<' + m.pick + '>' : ':' + AF.F.tex(m.ans.value)); }).join('  '));
});
