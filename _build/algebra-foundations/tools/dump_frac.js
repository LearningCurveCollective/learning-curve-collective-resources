/* Algebra Foundations: writes out everything the fraction model says about a sheet's problems, for
   verify_frac.py to check.
     node dump_frac.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
   Output (JSON on stdout): the full chain, answer, mistake answers and blanks of every problem on the sheet;
   the chain of every way a named mistake can be made in it; how typed answers are graded; the same for a
   sample of every pattern's fresh problems; one line (problem, answer) for thousands more; and a walk of the
   figure when the sheet has one. */
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/frac.js'); require('../shell/frac_gen.js');
const L = AF.frac, G = AF.fracGen, F = AF.F;
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);

function val(v) { return [v.n, v.d]; }
function text(v) { return v.d === 1 ? String(v.n) : v.n + '/' + v.d; }          /* a value as a student types it */
function piece(p) {
    const o = { t: p.tex };
    if (p.val != null) o.v = p.val;
    if (p.uid != null) o.u = p.uid;
    if (p.soft) o.s = 1;
    if (p.op) o.o = 1;
    if (p.fr) o.f = p.fr;
    if (p.part) o.p = p.part;
    if (p.own != null) o.w = p.own;
    return o;
}
function side(ps) { return ps ? { tex: L.piecesTex(ps), pieces: ps.map(piece) } : null; }
function row(r, made) {
    if (!r) return null;
    const o = side(r.L);
    o.made = made || []; o.R = side(r.R); o.noEq = !!r.noEq;
    return o;
}
function chain(prob, inj) {
    const r = L.solve(prob, inj);
    return {
        start: row(r.start),
        steps: r.steps.map(s => ({ type: s.type, move: s.move, plain: s.plain, goal: s.goal, fade: s.fade, work: row(s.work), res: row(s.res, s.made), simp: s.simp })),
        value: val(r.concl.value), sites: r.sites, injectedAt: r.injectedAt
    };
}
function keysOf(prob) { return prob.kind === 'fill' ? L.FILL_KEYS : prob.kind === 'value' ? L.VALUE_KEYS : prob.kind === 'rec' ? L.REC_KEYS : []; }
function full(src, deep) {
    const prob = L.make(src), out = chain(prob, null);
    out.src = src; out.kind = prob.kind; out.stem = L.stem(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.label = L.label(prob); out.prompt = L.prompt(prob); out.unsimplified = L.unsimplified(prob);
    out.mistakes = L.mistakes(prob).map(m => ({ key: m.key, at: m.at, value: val(m.ans.value) }));
    if (deep) {                               /* every way one named mistake can be made, with its whole chain */
        out.runs = [];
        keysOf(prob).forEach(key => {
            const n = out.sites[key] || 0, ats = [];
            for (let i = 0; i < n; i++) ats.push(i);
            if (n > 1) ats.push('all');
            ats.forEach(at => { let c; try { c = chain(prob, { key: key, at: at }); } catch (e) { out.runs.push({ key: key, at: at, error: e.message }); return; } out.runs.push({ key: key, at: at, chain: c }); });
        });
    }
    return out;
}
function graded(prob, typed) { const r = L.grade(prob, { kind: 'one', typed: L.readAnswer(typed) }); return { typed: typed, ok: r.ok, key: r.key }; }
const out = { problems: {}, blanks: [], find: [], samples: {}, runs: {}, grades: [], figure: null, txt: L.TXT, goal: L.GOAL,
    valueKeys: L.VALUE_KEYS, fillKeys: L.FILL_KEYS, recKeys: L.REC_KEYS };
function add(id, src, extra) { out.problems[id] = Object.assign(full(src, true), extra || {}); }

add('why', D.why.src, {});
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src, {}));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src, { skill: it.skill, mode: it.mode, work: !!it.work });
        const prob = L.make(it.src);
        it.blanks.forEach((b, k) => {
            const info = L.blank(prob, b[0], b[1], b[2]);
            const tries = [info.value].concat(info.wrong.map(w => w.value)).concat([info.value + 1000]).map(String).concat(['1/2', '', 'x']);
            out.blanks.push({ id: it.id, k: k, step: b[0], side: b[1], idx: b[2], value: info.value, made: info.made, numOnly: info.numOnly, wrong: info.wrong,
                graded: tries.map(t => { const r = L.gradeBlank(prob, b[0], b[1], b[2], L.readAnswer(t)); return { typed: t, ok: r.ok, key: r.key }; }) });
        });
    });
});
D.sets.forEach(st => st.items.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) })));
D.exit.forEach(q => add(q.id, q.src, { skill: q.skill, pat: q.pat, accept: G.accept(q.pat, q.src) }));
if (D.word) D.word.items.forEach(q => add(q.id, q.src, { skill: q.skill }));
D.find.forEach(f => {
    const prob = L.make(f.src), c = chain(prob, f.inj);
    add(f.id, f.src, { skill: f.skill });
    out.find.push({ id: f.id, inj: f.inj, chain: c, wrongLine: c.injectedAt });
});
/* how a typed answer is graded on every printed problem: the right answer, each mistake's answer, another number,
   the answer before its last simplifying step, and a missing number typed over its denominator */
Object.keys(out.problems).forEach(id => {
    const p = out.problems[id], prob = L.make(p.src), v = F(p.value[0], p.value[1]);
    const tries = [text(v)].concat(p.mistakes.map(m => text(F(m.value[0], m.value[1])))).concat([text(F.add(v, F(1000)))]);
    if (p.unsimplified) tries.push(p.unsimplified.text);
    if (prob.kind === 'fill') tries.push(v.n + '/' + prob.to);
    out.grades.push({ id: id, results: tries.map(t => graded(prob, t)) });
});
/* fresh problems: a full look at some, and the answer of many */
Object.keys(G.patterns).forEach((name, pi) => {
    const rng = AF.rng(1000 + pi), seen = [];
    for (let i = 0; i < NFULL; i++) { const src = G.fresh(name, rng); const f = full(src, i < 6); f.accept = G.accept(name, src); seen.push(f); }
    out.samples[name] = seen;
    const rng2 = AF.rng(77000 + pi), lines = [];
    for (let i = 0; i < NANS; i++) {
        const src = G.fresh(name, rng2), prob = L.make(src), r = L.solve(prob);
        lines.push([src, L.stem(prob), val(r.concl.value), r.steps.map(s => s.type).join('>')]);
    }
    const pat = G.patterns[name];
    out.runs[name] = { shapes: pat.shapes instanceof RegExp ? { re: pat.shapes.source } : pat.shapes, limit: pat.limit, lines: lines };
});
/* the fraction bars: every button of every preset, in several orders */
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const S = AF.bars;
    const ACTS = ['add', 'show', 'reset', 'miss'];
    S.CUTS.forEach(k => { ACTS.push('cut1:' + k); ACTS.push('cut2:' + k); });
    const fig = { labels: S.LABEL, cuts: S.CUTS, most: S.MOST, fixed: { missed: S.MSG.missed, over: S.MSG.over }, presets: [], refused: [] };
    function snap(st, act) {
        const can = {}; ACTS.forEach(a => { can[a] = S.can(st, a); });
        return { act: act, k1: st.k1, k2: st.k2, done: st.done, msg: st.msg, eq: S.eqTex(st), say: S.describe(st), can: can, look: S.look(st) };
    }
    D.see.presets.forEach(src => {
        let st = S.start(src);
        const info = { src: src, a: st.a, b: st.b, walks: {} };
        function walk(name, fn) { st = S.start(src); const trail = [snap(st, 'start')]; fn(trail); info.walks[name] = trail; }
        function act(trail, a) { st = S.apply(st, a); trail.push(snap(st, a)); }
        /* the short way: show the common denominator, add, then press everything once more */
        walk('show', trail => { act(trail, 'show'); act(trail, 'show'); act(trail, 'add'); act(trail, 'add'); act(trail, 'miss'); act(trail, 'cut1:2'); act(trail, 'show'); act(trail, 'reset'); act(trail, 'reset'); });
        /* adding too early, letting the pieces go off the bar, then every cut of each bar on its own */
        walk('cuts', trail => {
            act(trail, 'add'); act(trail, 'miss');
            S.CUTS.forEach(k => act(trail, 'cut1:' + k));
            act(trail, 'cut1:1'); act(trail, 'cut1:7'); act(trail, 'cut1:0');
            S.CUTS.forEach(k => act(trail, 'cut2:' + k));
            act(trail, 'add'); act(trail, 'reset');
        });
        /* every pair of cuts: add when the pieces match, and see the refusal when they do not */
        walk('pairs', trail => {
            S.CUTS.forEach(k1 => S.CUTS.forEach(k2 => {
                st = S.start(src); trail.push(snap(st, 'start'));
                if (k1 !== 1) act(trail, 'cut1:' + k1);
                if (k2 !== 1) act(trail, 'cut2:' + k2);
                act(trail, 'add');
                if (st.done) { act(trail, 'add'); act(trail, 'reset'); }
            }));
        });
        fig.presets.push(info);
    });
    /* sums the bars cannot show: each has to be refused */
    (process.env.AF_BARS_BAD ? JSON.parse(process.env.AF_BARS_BAD) : []).forEach(src => {
        let ok = true;
        try { S.start(src); } catch (e) { ok = false; }
        fig.refused.push(!ok);
    });
    out.figure = fig;
}
/* how typed answers are read and graded: the cases come from the checker, which holds its own expected values */
if (process.env.AF_TYPED) {
    const T = JSON.parse(process.env.AF_TYPED);
    out.typed = {
        reads: T.reads.map(c => { const r = L.readAnswer(c); return r ? [r.tn, r.td, !!r.whole] : null; }),
        grades: T.grades.map(c => { const r = L.grade(L.make(c[0]), { kind: 'one', typed: L.readAnswer(c[1]) }); return [r.ok, r.key]; }),
        reject: T.bad.map(src => { try { L.make(src); return false; } catch (e) { return true; } }),
        take: T.good.map(src => { try { L.make(src); return true; } catch (e) { return false; } }),
        full: T.good.map(src => { try { return full(src, true); } catch (e) { return { error: e.message }; } })      /* each form worked out in full */
    };
}
process.stdout.write(JSON.stringify(out));
