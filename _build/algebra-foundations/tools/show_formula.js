/* Algebra Foundations: prints a formula problem's chain with the places a blank can sit, for choosing blanks in content.py.
     node tools/show_formula.js 'y = mx + b ; x' 'A = (1/2)bh ; h'
   Each line of the chain is one step (numbered from 0).  Under it, every place that can carry a blank is listed as
   (step, side, place) with the mistakes a wrong entry there can show.  Last come the answers that the common
   mistakes give, each with the place where the mistake is made. */
const AF = require('../shell/core.js'); require('../shell/formula.js');
const L = AF.formula;

function txt(tex) {
    return tex.replace(/\\textcolor\{[^}]*\}/g, '').replace(/\\dfrac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)').replace(/\\dfrac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)')
        .replace(/\\cdot/g, '*').replace(/\\pi/g, 'π').replace(/\\left|\\right/g, '').replace(/\^\{(\d)\}/g, '^$1').replace(/[{}]/g, '');
}
process.argv.slice(2).forEach(function (src) {
    const prob = L.make(src), res = L.solve(prob);
    console.log('\n' + src + '    [' + L.shape(prob) + ']   ' + L.prompt(prob).replace(/\$/g, ''));
    console.log('      start   ' + txt(L.piecesTex(res.start.L)) + '  =  ' + txt(L.piecesTex(res.start.R)));
    res.steps.forEach(function (st, i) {
        console.log('  ' + i + '  ' + st.type.padEnd(5) + ' ' + txt(L.piecesTex(st.res.L)) + '  =  ' + txt(L.piecesTex(st.res.R)) + '      <' + st.move.replace(/\$/g, '') + '>');
        const places = [];
        ['L', 'R'].forEach(function (side) {
            st.res[side].forEach(function (p, idx) {
                try {
                    const b = L.blank(prob, i, side, idx);
                    places.push('(' + i + ", '" + side + "', " + idx + ') ' + txt(p.tex) + (b.wrong.length ? ' {' + b.wrong.map(function (w) { return w.key; }).join(',') + '}' : ''));
                } catch (e) {}
            });
        });
        console.log('            ' + (places.join('   ') || '(no place for a blank)'));
    });
    console.log('      answer  ' + txt(L.answerTex(prob)));
    console.log('      wrong answers: ' + L.mistakes(prob).map(function (m) { return m.key + '@' + m.at + ': ' + txt(m.tex); }).join('   '));
});
