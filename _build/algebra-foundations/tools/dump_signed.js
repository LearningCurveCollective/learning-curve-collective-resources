/* Algebra Foundations: writes out everything the signed-number model says about a sheet's problems, for
   verify_signed.py to check.
     node dump_signed.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
   Output (JSON on stdout): the full chain, answer, mistake answers and blanks of every problem on the sheet;
   the chain of every way a named mistake can be made in it; the same for a sample of every pattern's fresh
   problems; one line (problem, answer) for thousands more; and a walk of the figure when the sheet has one. */
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/signed_gen.js');
const L = AF.signed, G = AF.signedGen, F = AF.F;
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);

function num(v) { if (v.d !== 1) throw new Error('a value that is not a whole number'); return v.n; }
function piece(p) { const o = { t: p.tex }; if (p.val != null) o.v = p.val; if (p.uid != null) o.u = p.uid; if (p.soft) o.s = 1; if (p.op) o.o = 1; return o; }
function row(r) { return r ? { tex: L.piecesTex(r.L), pieces: r.L.map(piece), made: r.made || [] } : null; }
function chain(prob, inj) {
    const r = L.solve(prob, inj);
    return {
        start: row(r.start),
        steps: r.steps.map(s => ({ type: s.type, move: s.move, plain: s.plain, goal: s.goal, fade: s.fade, work: row(s.work), res: row({ L: s.res.L, made: s.made }) })),
        value: num(r.concl.value), sites: r.sites, injectedAt: r.injectedAt
    };
}
function full(src, deep) {
    const prob = L.make(src), out = chain(prob, null);
    out.src = src; out.stem = L.stem(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.mistakes = L.mistakes(prob).map(m => ({ key: m.key, at: m.at, value: num(m.ans.value) }));
    if (deep) {                               /* every way one named mistake can be made, with its whole chain */
        out.runs = [];
        L.VALUE_KEYS.forEach(key => {
            const n = out.sites[key] || 0, ats = [];
            for (let i = 0; i < n; i++) ats.push(i);
            if (n > 1) ats.push('all');
            ats.forEach(at => { let c; try { c = chain(prob, { key: key, at: at }); } catch (e) { out.runs.push({ key: key, at: at, error: e.message }); return; } out.runs.push({ key: key, at: at, chain: c }); });
        });
    }
    return out;
}
const out = { problems: {}, blanks: [], find: [], samples: {}, runs: {}, grades: [], figure: null, txt: L.TXT, goal: L.GOAL, valueKeys: L.VALUE_KEYS };
function add(id, src, extra) { out.problems[id] = Object.assign(full(src, true), extra || {}); }

add('why', D.why.src, {});
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src, {}));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src, { skill: it.skill, mode: it.mode, work: !!it.work });
        const prob = L.make(it.src);
        it.blanks.forEach((b, k) => {
            const info = L.blank(prob, b[0], b[1], b[2]);
            out.blanks.push({ id: it.id, k: k, step: b[0], side: b[1], idx: b[2], value: info.value, made: info.made, wrong: info.wrong });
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
/* how a typed answer is graded on every printed problem: the right number, each mistake's number, another number */
Object.keys(out.problems).forEach(id => {
    const p = out.problems[id], prob = L.make(p.src);
    const tries = [p.value].concat(p.mistakes.map(m => m.value)).concat([p.value + 1000]);
    out.grades.push({ id: id, results: tries.map(v => { const r = L.grade(prob, { kind: 'one', typed: L.readAnswer(String(v)) }); return { typed: v, ok: r.ok, key: r.key }; }) });
});
/* fresh problems: a full look at some, and the answer of many */
Object.keys(G.patterns).forEach((name, pi) => {
    const rng = AF.rng(1000 + pi), seen = [];
    for (let i = 0; i < NFULL; i++) { const src = G.fresh(name, rng); const f = full(src, i < 6); f.accept = G.accept(name, src); seen.push(f); }
    out.samples[name] = seen;
    const rng2 = AF.rng(77000 + pi), lines = [];
    for (let i = 0; i < NANS; i++) {
        const src = G.fresh(name, rng2), prob = L.make(src), r = L.solve(prob);
        lines.push([src, L.stem(prob), num(r.concl.value), r.steps.map(s => s.type).join('>')]);
    }
    const pat = G.patterns[name];
    out.runs[name] = { shapes: pat.shapes instanceof RegExp ? { re: pat.shapes.source } : pat.shapes, limit: pat.limit, pool: pat.pool, lines: lines };
});
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const S = AF.line, ACTS = ['left', 'right', 'land', 'show', 'reset'];
    const fig = { min: S.MIN, max: S.MAX, labels: S.LABEL, fixed: { still: S.MSG.still, over: S.MSG.over }, presets: [] };
    function snap(st, act) {
        const can = {}; ACTS.forEach(a => { can[a] = S.can(st, a); });
        const w = S.want(st);
        return { act: act, pos: st.pos, from: st.from, i: st.i, done: st.done, msg: st.msg, log: st.log.slice(), arcs: st.arcs.map(a => [a.from, a.to]), can: can, say: S.describe(st), want: w ? [w.from, w.to] : null };
    }
    D.see.presets.forEach(src => {
        let st = S.start(src);
        const info = { src: src, tex: st.tex, first: st.first, jumps: st.jumps.map(j => ({ o: j.o, n: j.n, d: j.d })), walks: {} };
        function walk(name, fn) { st = S.start(src); const trail = [snap(st, 'start')]; fn(trail); info.walks[name] = trail; }
        function act(trail, a) { st = S.apply(st, a); trail.push(snap(st, a)); }
        function put(trail, p) { st = S.setPos(st, p); trail.push(snap(st, 'pos:' + p)); }
        function land(trail) { st = S.land(st); trail.push(snap(st, 'land')); }
        /* every jump with the buttons, one step at a time, then a press after the last jump and Start over */
        walk('buttons', trail => {
            let guard = 0;
            while (!st.done && guard++ < 200) {
                const w = S.want(st);
                if (st.pos === w.to) act(trail, 'land'); else act(trail, w.to > st.pos ? 'right' : 'left');
            }
            act(trail, 'land'); act(trail, 'show'); land(trail); act(trail, 'reset');
        });
        /* every jump by putting the dot down where it lands, as a drag or a tap does */
        walk('drag', trail => {
            let guard = 0;
            while (!st.done && guard++ < 20) { put(trail, S.want(st).to); land(trail); }
            put(trail, 0);
        });
        /* before each jump: land without moving, land the wrong way, land short or long, then let the figure show it */
        walk('wrong', trail => {
            let guard = 0;
            while (!st.done && guard++ < 20) {
                const w = S.want(st), d = w.to - w.from, back = w.from - Math.sign(d), far = w.to + Math.sign(d), near = w.to - Math.sign(d);
                land(trail);
                if (back >= S.MIN && back <= S.MAX) { put(trail, back); land(trail); }
                if (far >= S.MIN && far <= S.MAX) { put(trail, far); land(trail); }
                if (near !== w.from) { put(trail, near); land(trail); }
                put(trail, near === w.from ? far : near); put(trail, w.from);          /* moved and moved back: the first sentence returns */
                act(trail, 'show');
            }
        });
        /* the ends of the line: the dot stops there, and a place past the end is the end */
        walk('edges', trail => {
            for (let k = 0; k < 24; k++) act(trail, 'left');
            put(trail, -50); put(trail, 50); put(trail, 3.4); put(trail, -2.6);
            for (let k = 0; k < 24; k++) act(trail, 'right');
            act(trail, 'reset');
        });
        fig.presets.push(info);
    });
    out.figure = fig;
}
/* how typed answers are read and matched: the cases come from the checker, which holds its own expected values */
if (process.env.AF_TYPED) {
    const T = JSON.parse(process.env.AF_TYPED);
    out.typed = {
        reads: T.reads.map(c => { const r = L.readAnswer(c); return r ? [r.c.n, r.c.d, r.k.n, r.k.d] : null; }),
        matches: T.matches.map(c => AF.numMatch(L.readAnswer(c[0]), F(c[1], 1))),
        reject: T.bad.map(src => { try { L.make(src); return false; } catch (e) { return true; } }),
        take: T.good.map(src => { try { L.make(src); return true; } catch (e) { return false; } })
    };
}
process.stdout.write(JSON.stringify(out));
