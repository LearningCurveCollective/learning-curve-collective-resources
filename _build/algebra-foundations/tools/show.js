/* Algebra Foundations: prints a problem's chain with the places a blank can sit, for choosing blanks in content.py.
     node tools/show.js '6x + 5 = 2x + 29' ['next problem' ...]
   Each line of the chain is one step (numbered from 0).  Under it, every plain term is listed as (step, side, place)
   with the value a student would type there; a term with no listing cannot carry a blank. */
const AF = require('../shell/core.js'); require('../shell/linear.js');
const L = AF.linear;

function txt(tex) { return tex.replace(/\\dfrac\{([^}]*)\}\{([^}]*)\}/g, '($1)/($2)').replace(/\\cdot/g, '*').replace(/\\left|\\right/g, '').replace(/[{}]/g, ''); }
function fr(v) { return v == null ? '?' : (v.c ? JSON.stringify(v) : (v.d === 1 ? String(v.n) : v.n + '/' + v.d)); }

process.argv.slice(2).forEach(function (src) {
    const prob = L.make(src), res = L.solve(prob);
    console.log('\n' + src + '    [' + L.shape(prob) + ']');
    console.log('      start   ' + txt(L.piecesTex(res.start.L)) + (res.start.R ? '  =  ' + txt(L.piecesTex(res.start.R)) : ''));
    res.steps.forEach(function (st, i) {
        console.log('  ' + i + '  ' + st.type.padEnd(6) + ' ' + txt(L.piecesTex(st.res.L)) + (st.res.R ? '  =  ' + txt(L.piecesTex(st.res.R)) : '') + '      <' + st.goal.replace(/\$/g, '') + '>');
        const places = [];
        ['L', 'R'].forEach(function (side) {
            (st.res[side] || []).forEach(function (p, idx) {
                try {
                    const b = L.blank(prob, i, side, idx);
                    places.push("(" + i + ", '" + side + "', " + idx + ') ' + txt(L.piecesTex([p])) + (b.wrong.length ? ' {' + b.wrong.map(function (w) { return w.key; }).join(',') + '}' : ''));
                } catch (e) {}
            });
        });
        console.log('            ' + (places.join('   ') || '(no place for a blank)'));
    });
    const c = res.concl;
    console.log('      ' + c.kind + (c.kind === 'one' ? '  ' + txt(L.answerTex(prob)) : '  ' + (c.line || '').replace(/\$/g, '')));
});
