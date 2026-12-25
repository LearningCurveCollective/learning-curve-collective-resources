/* Drafts the fixed problem sets from the patterns with a fixed seed, for review before they are frozen in content.py. */
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/linear_gen.js');
const SETS = {
  s1: 'vb0 vb0 vb1 vb1 vb1 vb2 vb2 vb2 vb2 vb3 vb3 vb3 vb3 vb4 vb4 vb4 vb5 vb5 vb5 vb5 vb6 vb6 vb7 vb7 vb8',
  s2: 'df1 df1 df1 df2 df2 df2 df3 df3 df3 df4 df4 df4 df5 df5 df6 df6 df7 df7 df7 df8 df8 df9 df9 df10 df10',
  s3: 'cf1 cf1 cf2 cf2 cf3 cf3 cf5 cf5 cf4 cf4 cf7 cf6 cf6 dc1 dc1 dc4 dc2 dc3 pr1 pr1 pr2 pr2 pr3 pr5 cf8',
  s4: 'sp1n sp1a sp3z sp1a sp1n sp2n sp2a sp6 sp2a sp2n sp3y sp4n sp4a sp7a sp6 sp7n sp5n sp3z sp5a sp7n sp7a sp8a sp6 sp8n sp5a',
  mix: 'vb3 df2 cf1 sp1n vb4 df5 cf5 pr1 sp2a vb5 df7 dc1 cf4 sp3z pr2 df4 vb7 cf6 sp7n df9 dc2 pr3 cf8 sp5a df10',
  exit: 'vb3 df3 cf5 vb5 sp2n df7 pr2 dc1 sp7a df9'
};
const seen = new Set(); const seed = +(process.argv[2] || 5);
let k = 0;
for (const [name, list] of Object.entries(SETS)) {
  console.log("    '" + name + "': [");
  const answers = [];
  list.split(' ').forEach((pat, i) => {
    let src, tries = 0, ans;
    do {
      const rng = AF.rng(seed * 7919 + (k++) * 104729);
      const letter = (name === 's1' || name === 's2') && i < 12 ? 'x' : null;
      src = AF.linearGen.fresh(pat, rng, letter);
      const c = AF.linear.solve(AF.linear.make(src)).concl;
      ans = c.kind === 'one' ? AF.F.str(c.value) : c.kind;
      tries++;
    } while ((seen.has(src) || (ans !== 'none' && ans !== 'all' && answers.slice(-6).includes(ans))) && tries < 200);
    seen.add(src); answers.push(ans);
    console.log("        ('" + src + "', '" + pat + "'),   # " + (i + 1) + ': ' + ans);
  });
  console.log('    ],');
}
