/* Algebra Foundations: prints a fraction problem's chain with the places a blank can sit, for choosing blanks in content.py.
     node tools/show_frac.js '1/4 + 2/3' ['next problem' ...]        add --wrong to list each named mistake's answer
   Each line of the chain is one step (numbered from 0).  Under it, every number the move produced is listed as
   (step, 'L', place) with the value a student would type there and the mistakes the page can recognize. */
const AF = require('../shell/core.js'); require('../shell/frac.js');
const L = AF.frac, F = AF.F;
const wrong = process.argv.includes('--wrong');
function txt(tex) { return tex.replace(/\\dfrac\{ ?([^}]*?) ?\}\{ ?([^}]*?) ?\}/g, '[$1]/[$2]').replace(/\\text\{([^}]*)\}/g, '$1').replace(/\\ldots/g, '...').replace(/,\\ /g, ', ').replace(/\\cdot/g, '*').replace(/\\div/g, '/').replace(/\^\{(\d+)\}/g, '^$1').replace(/\( /g, '(').replace(/ \)/g, ')').replace(/ \^/g, '^').replace(/^- /, '-'); }

process.argv.slice(2).filter(a => a !== '--wrong').forEach(function (src) {
    const prob = L.make(src), res = L.solve(prob);
    console.log('\n' + src + '    [' + L.shape(prob) + ']');
    console.log('      start   ' + txt(L.stem(prob)));
    res.steps.forEach(function (st, i) {
        console.log('  ' + i + '  ' + st.type.padEnd(5) + ' ' + txt(L.piecesTex(st.res.L)).padEnd(34) + ' <' + st.move.replace(/\$/g, '') + '>');
        if (st.work) console.log('            work: ' + txt(L.piecesTex(st.work.L)));
        const places = st.made.map(function (idx) {
            const b = L.blank(prob, i, 'L', idx);
            return "(" + i + ", 'L', " + idx + ') ' + b.value + (b.wrong.length ? ' {' + b.wrong.map(w => w.key + ':' + w.value).join(', ') + '}' : '');
        });
        console.log('            ' + (places.join('   ') || '(no place for a blank)'));
    });
    console.log('      answer  ' + L.answerTex(prob) + '      sites ' + JSON.stringify(res.sites));
    if (wrong) L.mistakes(prob).forEach(function (w) { console.log('        ' + w.key + (w.at === 0 ? '' : ' at ' + w.at) + ' -> ' + F.str(w.ans.value)); });
});
