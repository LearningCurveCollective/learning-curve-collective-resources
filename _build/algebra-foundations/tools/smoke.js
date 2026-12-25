/* Reads a sheet's data file and runs every item through the model once: a quick look before the real checks. */
const fs = require('fs');
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/linear_gen.js');
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), L = AF.linear, F = AF.F;
const show = process.argv.includes('--show');
function row(r) { return L.piecesTex(r.L) + (r.R ? ' = ' + L.piecesTex(r.R) : ''); }
let n = 0;
for (const ln of D.learn) for (const it of ln.faded.concat(ln.quick)) {
  const prob = L.make(it.src), res = L.solve(prob);
  const parts = it.blanks.map(b => b === 'concl' ? 'concl:' + res.concl.kind : (() => { const i = L.blank(prob, b[0], b[1], b[2]); return b.join('') + '=' + F.str(i.value.c) + 'x+' + F.str(i.value.k) + ' wrong[' + i.wrong.map(w => w.key + ':' + F.str(w.value.c) + 'x+' + F.str(w.value.k)).join(' ') + ']'; })());
  if (show) { console.log(it.id, it.src, '|', L.shape(prob)); res.steps.forEach((s, i) => console.log('    ', i, s.type, '|', row(s.res))); console.log('     blanks:', parts.join('  ;  ')); }
  n++;
}
for (const f of D.find) {
  const prob = L.make(f.src), res = L.solve(prob, f.inj), good = L.solve(prob);
  if (res.injectedAt == null) throw new Error('no mistake made in ' + f.src);
  if (show) { console.log(f.id, f.src, '| wrong line', res.concl.wrong ? 'concl' : res.injectedAt); res.steps.forEach((s, i) => console.log('    ', i, s.move, '|', row(s.res))); console.log('     ->', res.concl.kind, res.concl.value ? F.str(res.concl.value) : res.concl.line, '| right:', good.concl.kind, good.concl.value ? F.str(good.concl.value) : ''); }
  n++;
}
for (const st of D.sets) for (const q of st.items) { if (!AF.linearGen.accept(q.pat, q.src)) throw new Error(q.id + ' ' + q.src + ' is not a ' + q.pat + ' problem: ' + L.shape(L.make(q.src))); n++; }
for (const q of D.exit) { if (!AF.linearGen.accept(q.pat, q.src)) throw new Error(q.id + ' ' + q.src + ' is not a ' + q.pat + ' problem'); n++; }
console.log(n, 'items read');
