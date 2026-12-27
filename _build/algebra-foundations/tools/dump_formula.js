/* Algebra Foundations: writes out everything the formula model says about a sheet's problems, for verify_formula.py to check.
     node dump_formula.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
     node dump_formula.js --grade <entries.json>
   First form (JSON on stdout): the full chain, answer, mistake answers and blank places of every problem on the sheet;
   the same for a sample of every pattern's fresh problems; one line (problem, answer, mistake answers) for thousands more;
   each Find the Mistake solution; and the figure's states and notes when the sheet has a figure.
   Second form: how the page reads and grades entries that the checker made up.  entries.json is a list of
   { src, answers: [text], blanks: [{ at: [step, side, place], entries: [text] }] }. */
(function () {
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/formula.js'); require('../shell/formula_gen.js');
const L = AF.formula, G = AF.formulaGen;

function val(r) { return r == null ? null : L.rOut(r); }
function piece(p) {
    const o = { tex: p.tex };
    ['uid', 's', 'fr', 'open', 'close', 'role', 'hl', 'soft'].forEach(k => { if (p[k] != null) o[k] = p[k]; });
    if (p.val != null) o.val = val(p.val);
    return o;
}
function side(ps) { return ps ? { tex: L.piecesTex(ps), pieces: ps.map(piece) } : null; }
function row(r) { return r ? { L: side(r.L), R: side(r.R) } : null; }
function chain(prob, inj) {
    const r = L.solve(prob, inj);
    return {
        start: row(r.start),
        steps: r.steps.map(s => ({ type: s.type, move: s.move, plain: s.plain, goal: s.goal, fade: s.fade || null, opnd: s.opnd == null ? null : s.opnd,
            work: row(s.work), res: row(s.res), wrongOrder: !!s.wrongOrder })),
        answer: { tex: r.concl.tex, value: val(r.concl.value) }, made: r.made, sites: r.sites, injectedAt: r.injectedAt
    };
}
function mistakeList(prob) { return L.mistakes(prob).map(m => ({ key: m.key, at: m.at, tex: m.tex, value: val(m.value) })); }
function full(src, q) {
    const prob = L.make(src), out = chain(prob, null);
    out.src = src; out.v = prob.v; out.vs = prob.vs; out.letters = prob.letters; out.stem = L.stem(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.prompt = L.prompt(prob, q || null); out.stemHtml = L.stemHtml(prob); out.label = L.label(prob); out.startLabel = L.startLabel(prob);
    out.mistakes = mistakeList(prob).map(m => {
        const c = chain(prob, { key: m.key, at: m.at });
        m.line = c.injectedAt; m.steps = c.steps.map(s => ({ type: s.type, L: s.res.L.tex, R: s.res.R.tex }));
        return m;
    });
    /* every place a blank can sit */
    out.blanks = [];
    out.steps.forEach((st, i) => ['L', 'R'].forEach(sd => st.res[sd].pieces.forEach((p, idx) => {
        let b;
        try { b = L.blank(prob, i, sd, idx); } catch (e) { return; }
        out.blanks.push({ at: [i, sd, idx], tex: p.tex, value: val(b.value), role: b.role, type: b.type, wrong: b.wrong.map(w => ({ key: w.key, value: val(w.value) })) });
    })));
    return out;
}

/* ---------- the second form: reading and grading ---------- */
if (process.argv[2] === '--grade') {
    const list = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
    const out = list.map(function (e) {
        const prob = L.make(e.src);
        function read(text, how) {
            let t;
            try { t = how(text, prob); } catch (err) { return { read: 'error', error: String(err.message || err) }; }
            if (!t) return { read: 'none' };
            if (t.say) {                         /* a note; what the same entry is graded as the second time comes with it */
                const o = { read: 'say', say: t.say, then: null };
                if (t.then && how === L.readAnswer) o.then = L.grade(prob, { kind: 'one', typed: t.then, text: text });
                return o;
            }
            return { read: 'ok', typed: t, two: !!t.r2, value: val(t.r) };
        }
        return {
            src: e.src,
            answers: (e.answers || []).map(function (text) {
                const r = read(text, L.readAnswer);
                if (r.read === 'ok') { r.result = L.grade(prob, { kind: 'one', typed: r.typed, text: text }); delete r.typed; }
                return r;
            }),
            blanks: (e.blanks || []).map(function (b) {
                return b.entries.map(function (text) {
                    const r = read(text, L.readBlank);
                    if (r.read === 'ok') { r.result = L.gradeBlank(prob, b.at[0], b.at[1], b.at[2], r.typed); delete r.typed; }
                    return r;
                });
            })
        };
    });
    process.stdout.write(JSON.stringify(out));
    return;
}

/* ---------- the first form ---------- */
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);
const out = { problems: {}, items: {}, find: {}, fresh: {}, txt: L.TXT, keys: L.KEYS, goals: L.GOAL, wide: L.wide, colorTypes: L.colorTypes };

function add(id, src, q) { out.problems[id] = full(src, q); }
add('why', D.why.src);
D.see.presets.forEach((src, i) => add('see-' + (i + 1), src));
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src);
        out.items[it.id] = { mode: it.mode, work: !!it.work, blanks: it.blanks, prompt: L.itemPrompt(L.make(it.src), it) };
    });
});
D.sets.forEach(s => s.items.forEach(q => add(q.id, q.src, q)));
D.exit.forEach(q => add(q.id, q.src, q));
if (D.word) D.word.items.forEach(q => add(q.id, q.src, q));
D.find.forEach(f => {
    add(f.id, f.src);
    const prob = L.make(f.src), c = chain(prob, f.inj), others = {};
    /* the line every other choice would make, at each place where it can happen */
    f.choices.forEach(key => {
        if (key === f.inj.key) return;
        others[key] = [];
        for (let at = 0; at < 8; at++) {
            let r;
            try { r = L.solve(prob, { key: key, at: at }); } catch (e) { continue; }
            if (r.injectedAt == null) break;
            const st = r.steps[r.injectedAt];
            others[key].push({ at: at, line: r.injectedAt, L: L.piecesTex(st.res.L), R: L.piecesTex(st.res.R) });
        }
    });
    out.find[f.id] = { src: f.src, inj: f.inj, choices: f.choices, chain: c, labels: c.steps.map(s => s.plain || s.move), others: others };
});

/* fresh problems of every pattern */
Object.keys(G.patterns).forEach(function (name, pi) {
    const rng = AF.rng(6100 + pi), fulls = [], lines = [];
    let i;
    for (i = 0; i < NFULL; i++) fulls.push(full(G.fresh(name, rng)));
    for (i = 0; i < NANS; i++) {
        const src = G.fresh(name, rng), prob = L.make(src);
        lines.push([src, L.stem(prob), L.answerTex(prob), L.shape(prob), L.mistakes(prob).map(m => [m.key, m.at, m.tex])]);
    }
    out.fresh[name] = { shapes: G.patterns[name].shapes, real: G.patterns[name].real, accepts: G.patterns[name].real.map(src => G.accept(name, src)), full: fulls, lines: lines };
});
/* which pattern takes each numbered problem */
out.accept = {};
D.sets.forEach(s => s.items.forEach(q => { out.accept[q.id] = G.accept(q.pat, q.src); }));
D.exit.forEach(q => { out.accept[q.id] = G.accept(q.pat, q.src); });

/* the figure: every state on the way to the solved formula, and what each operation on the shelf does there */
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const P = AF.peel;
    function snap(st) {
        return { k: st.k, solved: P.solved(st), msg: st.msg, log: st.log.slice(), line: P.lineTex(st), other: P.otherTex(st), final: P.finalTex(st), side: st.side, v: st.v,
            layers: P.layers(st).map(l => ({ at: l.at, sign: l.sign, undo: l.undo, tex: l.tex })), chips: P.chips(st).map(c => ({ id: c.id, at: c.at, undo: c.undo, sign: c.sign, tex: c.tex })),
            describe: P.describe(st), html: P.html(st), canUndo: P.can(st, 'undo'), canReset: P.can(st, 'reset') };
    }
    out.figure = { msg: { undo: P.MSG.undo, done: P.MSG.done }, label: P.LABEL, presets: [], refused: {} };
    D.see.presets.forEach(function (src) {
        let st = P.start(src);
        const walk = { src: src, states: [] };
        for (let guard = 0; guard < 6; guard++) {
            const s = snap(st), tries = {};
            s.chips.forEach(c => { tries[c.id] = snap(P.drop(st, c.id)); });
            s.tries = tries;
            s.unknown = snap(P.drop(st, '9u'));
            s.undo = snap(P.apply(st, 'undo'));
            s.reset = snap(P.apply(st, 'reset'));
            walk.states.push(s);
            if (s.solved) break;
            const right = s.chips.filter(c => c.undo && c.at === s.k)[0];
            st = P.drop(st, right.id);
        }
        out.figure.presets.push(walk);
    });
    ['d = rt ; t', 'I = V/R ; R', '2x - 5y = 10 ; y', 'F = (9/5)C + 32 ; C', 'P = a + b + c ; a', 'P = R - C ; C', 'A = (1/2)h(a + b) ; a'].forEach(function (src) {
        try { P.start(src); out.figure.refused[src] = null; } catch (e) { out.figure.refused[src] = String(e.message); }
    });
}
process.stdout.write(JSON.stringify(out));
}());
