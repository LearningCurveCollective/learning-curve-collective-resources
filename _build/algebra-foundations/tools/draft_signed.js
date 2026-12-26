/* Algebra Foundations: prints fresh problems of each signed-number pattern, to pick the numbered sets from.
     node tools/draft_signed.js [seed] [count] [pattern ...] */
const AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/signed_gen.js');
const L = AF.signed, G = AF.signedGen, F = AF.F;
const seed = +process.argv[2] || 1, count = +process.argv[3] || 6, only = process.argv.slice(4);
const rng = AF.rng(seed);
Object.keys(G.patterns).forEach(function (name) {
    if (only.length && only.indexOf(name) === -1) return;
    const seen = {}, shapes = {}; let fails = 0;
    for (let i = 0; i < 300; i++) {
        const src = G.patterns[name].fn(rng);
        if (!src || !G.accept(name, src)) { fails++; continue; }
        seen[src] = F.str(L.solve(L.make(src)).concl.value); shapes[L.shape(L.make(src))] = (shapes[L.shape(L.make(src))] || 0) + 1;
    }
    console.log(name + '  (' + Object.keys(seen).length + ' different of 300, ' + fails + ' turned down)  ' + JSON.stringify(shapes));
    Object.keys(seen).slice(0, count).forEach(function (s) { console.log("    ('" + s + "', '" + name + "'),   # " + seen[s]); });
});
