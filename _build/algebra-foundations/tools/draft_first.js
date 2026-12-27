/* Algebra Foundations: prints fresh problems of each first-equations pattern, for choosing the numbered problems in content.py.
     node tools/draft_first.js [seed] [how many of each] [pattern ...]
   Each line is a pattern, then problems with the answer in brackets. */
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/first.js'); require('../shell/first_gen.js');
const L = AF.first, G = AF.firstGen;
const seed = parseInt(process.argv[2] || '7', 10), n = parseInt(process.argv[3] || '8', 10), only = process.argv.slice(4);
const rng = AF.rng(seed);
Object.keys(G.patterns).forEach(function (name) {
    if (only.length && only.indexOf(name) === -1) return;
    const out = [], seen = {};
    let guard = 0;
    while (out.length < n && guard++ < 400) {
        const src = G.fresh(name, rng);
        if (seen[src]) continue;
        seen[src] = 1;
        const prob = L.make(src), c = L.solve(prob).concl;
        out.push(src + ' [' + (c.kind === 'one' ? AF.F.tex(c.value).replace(/\\dfrac\{(-?\d+)\}\{(\d+)\}/, '$1/$2') : c.kind) + ']');
    }
    console.log(name.padEnd(4) + out.join('  |  '));
});
