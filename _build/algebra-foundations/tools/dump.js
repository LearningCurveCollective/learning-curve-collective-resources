/* Algebra Foundations: writes out everything the model says about a sheet's problems, for verify.py to check.
     node dump.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
   Output (JSON on stdout): the full chain, answer, mistake answers and blanks of every problem on the sheet;
   the same for a sample of every pattern's fresh problems; one line (problem, answer) for thousands more;
   and the figure's messages when the sheet has a figure. */
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/linear_gen.js');
const L = AF.linear, G = AF.linearGen, F = AF.F;
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);

function fr(a) { return a == null ? null : [a.n, a.d]; }
function val(v) { return v == null ? null : (v.c ? { c: fr(v.c), k: fr(v.k) } : fr(v)); }
function side(ps) { return ps ? { tex: L.piecesTex(ps), pieces: ps.map(p => L.piecesTex([p])) } : null; }
function row(r) { return r ? { L: side(r.L), R: side(r.R) } : null; }
function chain(prob, inj) {
    const r = L.solve(prob, inj);
    return {
        start: row(r.start),
        steps: r.steps.map(s => ({ type: s.type, move: s.move, goal: s.goal, work: row(s.work), res: row(s.res) })),
        concl: { kind: r.concl.kind, value: val(r.concl.value), stmt: r.concl.stmt || null, line: r.concl.line || null, wrong: !!r.concl.wrong },
        check: r.check ? { x: fr(r.check.x), left: fr(r.check.left), right: fr(r.check.right), line: r.check.line } : null,
        injectedAt: r.injectedAt
    };
}
function full(src) {
    const prob = L.make(src), out = chain(prob, null);
    out.src = src; out.v = prob.v; out.kind = prob.kind; out.stem = L.stem(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.mistakes = L.mistakes(prob).map(m => ({ key: m.key, at: m.at, value: val(m.ans.value) }));
    return out;
}
const out = { problems: {}, blanks: [], find: [], samples: {}, runs: {}, kindGrades: [], figure: null };
function add(id, src, extra) { out.problems[id] = Object.assign(full(src), extra || {}); }

add('why', D.why.src, {});
D.prereq.forEach(q => { if (q.kind === 'linear') add(q.id, q.src, { skill: q.skill }); });
D.see.presets.forEach((src, i) => add('see-' + (i + 1), src, {}));
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src, {}));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src, { skill: it.skill });
        const prob = L.make(it.src);
        it.blanks.forEach((b, k) => {
            if (b === 'concl') return;
            const info = L.blank(prob, b[0], b[1], b[2]);
            out.blanks.push({ id: it.id, k: k, step: b[0], side: b[1], idx: b[2], value: val(info.value), wrong: info.wrong.map(w => ({ key: w.key, value: val(w.value) })) });
        });
    });
});
D.sets.forEach(st => st.items.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) })));
D.exit.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) }));
if (D.word) D.word.items.forEach(q => add(q.id, q.src, { skill: q.skill }));
D.find.forEach(f => {
    const prob = L.make(f.src), c = chain(prob, f.inj);
    add(f.id, f.src, { skill: f.skill });
    out.find.push({ id: f.id, inj: f.inj, chain: c, wrongLine: c.concl.wrong ? 'concl' : c.injectedAt });
});
/* how each kind of answer is graded on a problem with one, no or every solution */
['pre-1', 's4-q1', 's4-q2', 's4-q3'].forEach(id => {
    const p = out.problems[id]; if (!p) return;
    const prob = L.make(p.src);
    ['one', 'none', 'all'].forEach(kind => out.kindGrades.push({ id: id, given: kind, result: L.grade(prob, { kind: kind }) }));
});
/* fresh problems: a full look at some, and the answer of many */
Object.keys(G.patterns).forEach((name, pi) => {
    const rng = AF.rng(1000 + pi), seen = [];
    for (let i = 0; i < NFULL; i++) { const src = G.fresh(name, rng); const f = full(src); f.accept = G.accept(name, src); seen.push(f); }
    out.samples[name] = seen;
    const rng2 = AF.rng(77000 + pi), lines = [];
    for (let i = 0; i < NANS; i++) {
        const src = G.fresh(name, rng2), prob = L.make(src), c = L.solve(prob).concl;
        lines.push([L.stem(prob), prob.v, c.kind, c.kind === 'one' ? fr(c.value) : null]);
    }
    out.runs[name] = { ans: G.patterns[name].ans, shapes: G.patterns[name].shapes, lines: lines };
});
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const S = AF.scale, fig = { presets: [], messages: S.MSG ? Object.keys(S.MSG).filter(k => typeof S.MSG[k] === 'string').map(k => S.MSG[k]) : [], labels: Object.keys(S.LABEL).map(k => S.LABEL[k]) };
    D.see.presets.forEach(src => {
        let st = S.start(src); const trail = [{ act: 'start', eq: S.eqTex(st), msg: st.msg, tilt: S.tilt(st), solved: S.solved(st), say: S.describe(st), L: st.L, R: st.R }];
        function go(act) { st = S.apply(st, act); trail.push({ act: act, eq: S.eqTex(st), msg: st.msg, tilt: S.tilt(st), solved: S.solved(st), say: S.describe(st), L: st.L, R: st.R, log: st.log.slice(), can: ['bag', 'block', 'split', 'left', 'undo'].filter(a => S.can(st, a)) }); }
        /* a drag: one bag or block from a pan or the shelf ('tray') to a pan or the shelf */
        function drag(item, from, to) { st = S.drop(st, item, from, to); trail.push({ act: 'drop:' + item + ':' + from + ':' + to, eq: S.eqTex(st), msg: st.msg, tilt: S.tilt(st), solved: S.solved(st), say: S.describe(st), L: st.L, R: st.R, log: st.log.slice(), can: ['bag', 'block', 'split', 'left', 'undo'].filter(a => S.can(st, a)) }); }
        go('left'); go('undo');
        if (S.drop) {
            drag('bag', 'L', 'tray'); drag('block', 'R', 'tray');                                    /* off one pan, then a different thing off the other: turned away */
            drag('bag', 'L', 'tray'); drag('block', 'L', 'tray');                                    /* a second thing off the pan that already changed: turned away */
            drag('bag', 'R', 'tray');                                                                /* the same thing off the other pan */
            drag('block', 'tray', 'R'); drag('block', 'tray', 'L');                                  /* on one pan, then on the other */
            drag('block', 'L', 'R'); drag('bag', 'tray', 'L'); drag('block', 'R', 'L');              /* across, a move that is turned away, then back */
            drag('bag', 'tray', 'L'); drag('bag', 'L', 'tray');                                      /* on, then straight back off */
            for (let k = 0; k < 8; k++) {                                                            /* a spare bag on each pan, again and again, until a pan has no room */
                drag('bag', 'tray', 'L'); if (!st.tipped) break;                                     /* the left pan is full: the bag is turned away */
                drag('bag', 'tray', 'R'); if (st.tipped) { go('undo'); drag('bag', 'tray', 'R'); break; }   /* the right pan is full */
            }
        }
        let guard = 0;
        while (!S.solved(st) && guard++ < 60) { if (S.can(st, 'bag')) go('bag'); else if (S.can(st, 'block')) go('block'); else if (S.can(st, 'split')) go('split'); else break; }
        if (S.drop) drag('block', 'tray', 'L');                                                      /* nothing moves once the equation is solved */
        fig.presets.push({ src: src, val: st.val, total: st.total, trail: trail });
    });
    /* the sentences the figure composes, with one block and with several, for verify.py to compare whole */
    fig.says = {};
    if (S.MSG && typeof S.MSG.solved === 'function') { fig.says.solved1 = S.MSG.solved('x', 1, 5); fig.says.solved3 = S.MSG.solved('n', 3, 11); }
    if (S.MSG && typeof S.MSG.split === 'function') { fig.says.split1 = S.MSG.split(2, 2); fig.says.split3 = S.MSG.split(2, 6); }
    if (S.MSG && typeof S.MSG.off === 'function') {
        fig.says.offYes = S.MSG.off('bag', 'L', true); fig.says.offNo = S.MSG.off('block', 'R', false);
        fig.says.onYes = S.MSG.on('block', 'R', true); fig.says.onNo = S.MSG.on('bag', 'L', false);
        fig.says.across = S.MSG.across('block', 'L'); fig.says.bothOff = S.MSG.both('bag', -1); fig.says.bothOn = S.MSG.both('block', 1);
        fig.says.wait = S.MSG.wait(S.MSG.fixOff('bag', 'R', true)); fig.says.full = S.MSG.full('bag', 'R'); fig.says.done = S.MSG.done;
    }
    out.figure = fig;
}
/* how typed answers are read and matched: the cases come from verify.py, which holds its own expected values */
if (process.env.AF_TYPED) {
    const T = JSON.parse(process.env.AF_TYPED);
    out.typed = {
        reads: T.reads.map(c => { const r = AF.readLin(c[0], c[1]); return r ? { c: fr(r.c), k: fr(r.k) } : null; }),
        matches: T.matches.map(c => AF.numMatch(AF.readLin(c[0], 'x'), F(c[1][0], c[1][1])))
    };
}
process.stdout.write(JSON.stringify(out));
