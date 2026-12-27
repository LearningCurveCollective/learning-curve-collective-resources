/* Algebra Foundations: prints fresh problems of each formula pattern, for choosing the numbered problems in content.py.
     node tools/draft_formula.js [seed] [how many of each] [pattern ...]
   Each line is a pattern, then problems with the answer in brackets. */
const AF = require('../shell/core.js'); require('../shell/formula.js'); require('../shell/formula_gen.js');
const L = AF.formula, G = AF.formulaGen;
const seed = parseInt(process.argv[2] || '7', 10), n = parseInt(process.argv[3] || '8', 10), only = process.argv.slice(4);
const rng = AF.rng(seed);
function txt(tex) { return tex.replace(/\\dfrac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)').replace(/\\pi/g, 'π').replace(/\^\{(\d)\}/g, '^$1').replace(/[{}]/g, ''); }
Object.keys(G.patterns).forEach(function (name) {
    if (only.length && only.indexOf(name) === -1) return;
    const out = [], seen = {};
    let guard = 0;
    while (out.length < n && guard++ < 400) {
        const src = G.fresh(name, rng);
        if (seen[src]) continue;
        seen[src] = 1;
        out.push(src + ' [' + txt(L.answerTex(L.make(src))) + ']');
    }
    console.log(name.padEnd(4) + out.join('  |  '));
});
