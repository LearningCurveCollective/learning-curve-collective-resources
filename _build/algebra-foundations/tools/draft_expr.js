/* Algebra Foundations: drafts problems for a sheet of expressions, to choose the fixed sets from.
     node tools/draft_expr.js <seed> <count> [pattern ...]
   Prints <count> fresh problems of each pattern (all patterns when none is named), each with its answer. */
const AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/expr.js'); require('../shell/expr_gen.js');
const L = AF.expr, G = AF.exprGen;
const rng = AF.rng(+(process.argv[2] || 1)), n = +(process.argv[3] || 8), names = process.argv.slice(4);
(names.length ? names : Object.keys(G.patterns)).forEach(function (name) {
    const seen = {}, out = [];
    for (let i = 0; i < 400 && out.length < n; i++) { const s = G.fresh(name, rng); if (!seen[s]) { seen[s] = true; out.push("('" + s + "', '" + name + "')  # " + L.answerTex(L.make(s)).replace(/\^\{(\d)\}/g, '^$1')); } }
    console.log('--- ' + name); out.forEach(function (o) { console.log('    ' + o); });
});
