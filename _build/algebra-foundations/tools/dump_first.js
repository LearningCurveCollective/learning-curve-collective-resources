/* Algebra Foundations: writes out everything the first-equations model says about a sheet's problems, for verify_first.py to check.
     node dump_first.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
   Output (JSON on stdout): the full chain, answer, picks, mistake answers and blanks of every problem on the sheet;
   the same for a sample of every pattern's fresh problems; one line (problem, answer) for thousands more;
   how each answer and each blank entry is graded; and the figure's messages when the sheet has a figure. */
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/linear.js'); require('../shell/first.js'); require('../shell/first_gen.js');
const L = AF.first, G = AF.firstGen, F = AF.F;
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);

function fr(a) { return a == null ? null : [a.n, a.d]; }
function val(v) { return v == null ? null : (v.c ? { c: fr(v.c), k: fr(v.k) } : fr(v)); }
function side(ps) { return ps ? { tex: L.piecesTex(ps), pieces: ps.map(p => L.piecesTex([p])) } : null; }
function row(r) { return r ? { L: side(r.L), R: side(r.R) } : null; }
function chain(prob, inj) {
    const r = L.solve(prob, inj), c = r.concl;
    return {
        start: row(r.start),
        steps: r.steps.map(s => ({ type: s.type, move: s.move, goal: s.goal, fade: s.fade || null, work: row(s.work), res: row(s.res) })),
        concl: { kind: c.kind, value: c.value == null ? null : val(c.value), side: c.side || null, line: c.line || null, answer: c.answer || null, wrong: !!c.wrong },
        check: r.check ? { x: fr(r.check.x), left: fr(r.check.left), right: fr(r.check.right), line: r.check.line } : null,
        injectedAt: r.injectedAt
    };
}
function typedNum(a) { return AF.readLin(a.d === 1 ? String(a.n) : a.n + '/' + a.d, 'x'); }
function full(src, q) {
    const prob = L.make(src), out = chain(prob, null), pk = L.picks(prob);
    out.src = src; out.v = prob.v; out.kind = prob.kind; out.stem = L.stem(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.prompt = L.prompt(prob, q || null); out.itemPrompt = L.itemPrompt(prob); out.stemHtml = L.stemHtml(prob); out.label = L.label(prob); out.startLabel = L.startLabel(prob);
    out.picks = pk;
    out.mistakes = L.mistakes(prob).map(m => m.pick ? { key: m.key, at: m.at, pick: m.pick } : { key: m.key, at: m.at, value: val(m.ans.value) });
    if (prob.kind === 'move') out.options = L.options(prob).map(o => ({ key: o.key, label: o.label, ok: o.ok, why: o.why }));
    if (prob.kind === 'check') { out.value = fr(prob.value); out.side = prob.side; }
    /* how the card grades each answer it can be given */
    out.grades = [];
    if (pk) pk.options.forEach(o => out.grades.push({ given: o.key, result: L.grade(prob, { kind: o.key }) }));
    else {
        const right = out.concl.value;
        out.grades.push({ given: right, result: L.grade(prob, { kind: 'one', typed: typedNum(F(right[0], right[1])) }) });
        out.mistakes.forEach(m => out.grades.push({ given: m.value, result: L.grade(prob, { kind: 'one', typed: typedNum(F(m.value[0], m.value[1])) }) }));
        out.grades.push({ given: [right[0] * 7 + 1000 * right[1], right[1]], result: L.grade(prob, { kind: 'one', typed: typedNum(F(right[0] * 7 + 1000 * right[1], right[1])) }) });
    }
    return out;
}
const out = { problems: {}, blanks: [], find: [], samples: {}, runs: {}, figure: null,
    txt: L.TXT, goal: L.GOAL, keys: L.KEYS, doKeys: L.DO_KEYS, doStep: L.DO_STEP };
function add(id, src, extra, q) { out.problems[id] = Object.assign(full(src, q), extra || {}); }

add('why', D.why.src, {});
D.prereq.forEach(q => { if (q.kind !== 'num') add(q.id, q.src, { skill: q.skill }); });
D.see.presets.forEach((src, i) => add('see-' + (i + 1), src, {}));
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src, {}));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src, { skill: it.skill, mode: it.mode });
        const prob = L.make(it.src);
        it.blanks.forEach((b, k) => {
            if (b === 'concl') return;
            const info = L.blank(prob, b[0], b[1], b[2]);
            const tries = [info.value].concat(info.wrong.map(w => w.value)).concat([{ c: info.value.c, k: F.add(info.value.k, F(1000)) }]).map(v => {
                const text = (v.c.n !== 0 ? (v.c.d === 1 ? (v.c.n === 1 ? '' : v.c.n === -1 ? '-' : v.c.n) : v.c.n + '/' + v.c.d) + prob.v : '') + (v.c.n !== 0 && v.k.n === 0 ? '' : (v.c.n !== 0 && v.k.n > 0 ? '+' : '') + (v.k.d === 1 ? v.k.n : v.k.n + '/' + v.k.d));
                return { text: text, result: L.gradeBlank(prob, b[0], b[1], b[2], AF.readLin(text, prob.v)) };
            });
            out.blanks.push({ id: it.id, k: k, step: b[0], side: b[1], idx: b[2], value: val(info.value), wrong: info.wrong.map(w => ({ key: w.key, value: val(w.value) })), numOnly: !!info.numOnly, tries: tries });
        });
    });
});
D.sets.forEach(st => st.items.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) })));
D.exit.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) }));
if (D.word) D.word.items.forEach(q => add(q.id, q.src, { skill: q.skill }, q));
D.find.forEach(f => {
    const prob = L.make(f.src), c = chain(prob, f.inj);
    add(f.id, f.src, { skill: f.skill });
    out.find.push({ id: f.id, inj: f.inj, chain: c, wrongLine: c.concl.wrong ? 'concl' : c.injectedAt });
});
/* fresh problems: a full look at some, and the answer of many */
Object.keys(G.patterns).forEach((name, pi) => {
    const rng = AF.rng(1000 + pi), seen = [];
    for (let i = 0; i < NFULL; i++) { const src = G.fresh(name, rng); const f = full(src); f.accept = G.accept(name, src); seen.push(f); }
    out.samples[name] = seen;
    const rng2 = AF.rng(77000 + pi), lines = [];
    for (let i = 0; i < NANS; i++) {
        const src = G.fresh(name, rng2), prob = L.make(src), c = L.solve(prob).concl;
        lines.push([prob.kind, L.stem(prob), prob.v, prob.kind === 'eq' || prob.kind === 'do' ? fr(c.value) : c.kind, prob.kind === 'check' ? fr(prob.value) : null]);
    }
    out.runs[name] = { ans: G.patterns[name].ans, shapes: G.patterns[name].shapes, lines: lines };
});
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const S = AF.scale, fig = { presets: [], messages: S.MSG ? Object.keys(S.MSG).filter(k => typeof S.MSG[k] === 'string').map(k => S.MSG[k]) : [], labels: Object.keys(S.LABEL).map(k => S.LABEL[k]) };
    D.see.presets.forEach(src => {
        let st = S.start(src); const trail = [{ act: 'start', eq: S.eqTex(st), msg: st.msg, tilt: S.tilt(st), solved: S.solved(st), say: S.describe(st), L: st.L, R: st.R }];
        function rec(act) { trail.push({ act: act, eq: S.eqTex(st), msg: st.msg, tilt: S.tilt(st), solved: S.solved(st), say: S.describe(st), L: st.L, R: st.R, log: st.log.slice(), can: ['bag', 'block', 'split', 'left', 'undo'].filter(a => S.can(st, a)) }); }
        function go(act) { st = S.apply(st, act); rec(act); }
        /* a drag: one bag or block from a pan or the shelf ('tray') to a pan or the shelf */
        function drag(item, from, to) { st = S.drop(st, item, from, to); rec('drop:' + item + ':' + from + ':' + to); }
        go('left'); go('undo');
        /* the equations of this sheet start with the bags on the left pan and loose blocks on the right pan */
        if (st.L.u > 0) { drag('block', 'L', 'tray'); drag('bag', 'L', 'tray'); drag('block', 'R', 'tray'); }      /* off one pan, a different thing (turned away), then the same thing off the other pan */
        else { drag('block', 'R', 'tray'); drag('bag', 'L', 'tray'); drag('block', 'tray', 'R'); }                 /* off one pan with nothing to match it, a drag that is turned away, then put back */
        drag('block', 'tray', 'R'); drag('block', 'tray', 'L');                                                    /* on one pan, then on the other */
        drag('block', 'L', 'R'); drag('bag', 'tray', 'L'); drag('block', 'R', 'L');                                /* across, a drag that is turned away, then back */
        drag('bag', 'tray', 'L'); drag('bag', 'L', 'tray');                                                        /* on, then straight back off */
        for (let k = 0; k < 8; k++) {                                                                              /* a spare bag on each pan, again and again, until a pan has no room */
            drag('bag', 'tray', 'L'); if (!st.tipped) break;                                                       /* the left pan is full: the bag is turned away */
            drag('bag', 'tray', 'R'); if (st.tipped) { go('undo'); drag('bag', 'tray', 'R'); break; }              /* the right pan is full */
        }
        let guard = 0;
        while (!S.solved(st) && guard++ < 60) { if (S.can(st, 'bag')) go('bag'); else if (S.can(st, 'block')) go('block'); else if (S.can(st, 'split')) go('split'); else break; }
        drag('block', 'tray', 'L');                                                                                /* nothing moves once the equation is solved */
        fig.presets.push({ src: src, val: st.val, total: st.total, trail: trail });
    });
    /* the sentences the figure composes, with one block and with several, for the checker to compare whole */
    fig.says = {};
    fig.says.solved1 = S.MSG.solved('x', 1, 5); fig.says.solved3 = S.MSG.solved('n', 3, 11);
    fig.says.split1 = S.MSG.split(2, 2); fig.says.split3 = S.MSG.split(2, 6);
    fig.says.offYes = S.MSG.off('bag', 'L', true); fig.says.offNo = S.MSG.off('block', 'R', false);
    fig.says.onYes = S.MSG.on('block', 'R', true); fig.says.onNo = S.MSG.on('bag', 'L', false);
    fig.says.across = S.MSG.across('block', 'L'); fig.says.bothOff = S.MSG.both('bag', -1); fig.says.bothOn = S.MSG.both('block', 1);
    fig.says.wait = S.MSG.wait(S.MSG.fixOff('bag', 'R', true)); fig.says.full = S.MSG.full('bag', 'R'); fig.says.done = S.MSG.done;
    out.figure = fig;
}
/* how typed answers are read and matched: the cases come from the checker, which holds its own expected values */
if (process.env.AF_TYPED) {
    const T = JSON.parse(process.env.AF_TYPED);
    out.typed = {
        reads: T.reads.map(c => { const r = AF.readLin(c[0], c[1]); return r ? { c: fr(r.c), k: fr(r.k) } : null; }),
        matches: T.matches.map(c => AF.numMatch(AF.readLin(c[0], 'x'), F(c[1][0], c[1][1])))
    };
}
process.stdout.write(JSON.stringify(out));
