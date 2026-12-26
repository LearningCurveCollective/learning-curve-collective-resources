/* Algebra Foundations: writes out everything the expression model says about a sheet's problems, for
   verify_expr.py to check.
     node dump_expr.js <sheet-data.json> <full-samples-per-pattern> <answer-only-runs-per-pattern> [figure.js]
   Output (JSON on stdout): the full chain, answer, mistake answers and blanks of every problem on the sheet;
   the chain of every way a named mistake can be made in it; how typed answers are graded; the same for a
   sample of every pattern's fresh problems; one line (problem, answer) for thousands more; and a walk of the
   figure when the sheet has one. */
const fs = require('fs'), path = require('path');
const AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/expr.js'); require('../shell/expr_gen.js');
const L = AF.expr, G = AF.exprGen, F = AF.F, S = AF.signed;
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NFULL = +(process.argv[3] || 40), NANS = +(process.argv[4] || 2000);

function concl(c) { return c.kind === 'expr' ? (c.items ? { poly: c.value, items: c.items.map(t => [t.c, t.mono]) } : { poly: c.value }) : [c.value.n, c.value.d]; }
function plain(tex) { return tex.replace(/[{}]/g, ''); }                          /* a line of terms as a student types it */
function polyText(p) { return plain(L.polyTex(p)); }
function termText(v) { return typeof v === 'number' ? String(v) : (v.c === 0 ? '0' : plain(L.termTex(v.c, v.mono))); }
function ansText(a) { return a.kind === 'expr' ? polyText(a.value) : (a.value.d === 1 ? String(a.value.n) : a.value.n + '/' + a.value.d); }
function piece(p) {
    const o = { t: p.tex };
    if (p.val != null) o.v = p.val;
    if (p.uid != null) o.u = p.uid;
    if (p.soft) o.s = 1;
    if (p.op) o.o = 1;
    if (p.s != null) o.sg = p.s;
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
        steps: r.steps.map(s => ({ type: s.type, move: s.move, plain: s.plain, goal: s.goal, fade: s.fade, work: row(s.work), res: row(s.res, s.made) })),
        value: concl(r.concl), sites: r.sites, injectedAt: r.injectedAt
    };
}
function full(src, deep) {
    const prob = L.make(src), out = chain(prob, null);
    out.src = src; out.kind = prob.kind; out.stem = L.stem(prob); out.stemHtml = L.stemHtml(prob); out.shape = L.shape(prob); out.answerTex = L.answerTex(prob);
    out.label = L.label(prob); out.prompt = L.prompt(prob); out.startLabel = L.startLabel(prob);
    out.mistakes = L.mistakes(prob).map(m => ({ key: m.key, at: m.at, value: concl(m.ans), text: ansText(m.ans) }));
    if (deep) {                               /* every way one named mistake can be made, with its whole chain */
        out.runs = [];
        L.keysOf(prob).forEach(key => {
            const n = out.sites[key] || 0, ats = [];
            for (let i = 0; i < n; i++) ats.push(i);
            if (n > 1) ats.push('all');
            ats.forEach(at => { let c; try { c = chain(prob, { key: key, at: at }); } catch (e) { out.runs.push({ key: key, at: at, error: e.message }); return; } out.runs.push({ key: key, at: at, chain: c }); });
        });
    }
    return out;
}
/* a typed answer, read and graded the way the page's cards do it */
function graded(prob, text) {
    const typed = L.readAnswer(text, prob);
    if (prob.kind === 'expr') { if (!typed) return { typed: text, unreadable: true }; const r = L.grade(prob, { kind: 'expr', typed: typed }); return { typed: text, ok: r.ok, key: r.key }; }
    if (!typed || typed.hasVar) return { typed: text, unreadable: true };
    const r = L.grade(prob, { kind: 'one', typed: typed });
    return { typed: text, ok: r.ok, key: r.key };
}
const out = { problems: {}, blanks: [], find: [], samples: {}, runs: {}, grades: [], figure: null, txt: L.TXT, goal: L.GOAL, most: L.MOST,
    keys: { expr: L.EXPR_KEYS, sub: L.SUB_KEYS, part: L.PART_KEYS, value: S.VALUE_KEYS } };
function add(id, src, extra) { out.problems[id] = Object.assign(full(src, true), extra || {}); }

add('why', D.why.src, {});
D.prereq.forEach(q => add(q.id, q.src, { skill: q.skill }));
D.learn.forEach(ln => {
    ln.worked.forEach((src, i) => add(ln.tab + '-w' + (i + 1), src, {}));
    ln.faded.concat(ln.quick).forEach(it => {
        add(it.id, it.src, { skill: it.skill, mode: it.mode, work: !!it.work });
        const prob = L.make(it.src);
        it.blanks.forEach((b, k) => {
            const info = L.blank(prob, b[0], b[1], b[2]);
            const other = typeof info.value === 'number' ? info.value + 1000 : { c: info.value.c + 1000, mono: info.value.mono };
            /* the right value written as a sum of two is work, not a result: a blank takes one number or one term */
            const split = typeof info.value === 'number' ? (info.value - 1) + ' + 1' : termText({ c: info.value.c - 1, mono: info.value.mono }) + ' + ' + termText({ c: 1, mono: info.value.mono });
            const tries = [termText(info.value)].concat(info.wrong.map(w => termText(w.value))).concat([termText(other), split, '', '?', '2(x']);
            /* a term is its number and its letter together: the number alone, or the number with another letter, is a different term */
            if (typeof info.value !== 'number' && info.value.c !== 0) {
                (info.value.mono ? [{ c: info.value.c, mono: '' }, { c: info.value.c, mono: info.value.mono === 'x' ? 'y' : 'x' }] : [{ c: info.value.c, mono: 'x' }]).forEach(v => tries.push(termText(v)));
            }
            out.blanks.push({ id: it.id, k: k, step: b[0], side: b[1], idx: b[2], value: info.value, made: info.made, numOnly: info.numOnly, wrong: info.wrong,
                graded: tries.map(t => { const r = L.gradeBlank(prob, b[0], b[1], b[2], (L.readBlank || L.readAnswer)(t)); return { typed: t, ok: r.ok, key: r.key }; }) });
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
/* how a typed answer is graded on every printed problem: the right answer, each mistake's answer, another answer,
   and (for an expression) the line before its like terms were combined */
Object.keys(out.problems).forEach(id => {
    const p = out.problems[id], prob = L.make(p.src), r = L.solve(prob);
    const tries = [ansText(r.concl)].concat(p.mistakes.map(m => m.text));
    if (r.concl.kind === 'expr') {
        const far = {}; Object.keys(r.concl.value).forEach(k => { far[k] = r.concl.value[k]; }); far[''] = (far[''] || 0) + 1000;
        tries.push(polyText(far));
        const last = r.steps[r.steps.length - 1];
        if (last.type === 'combine' && r.steps.length > 1) tries.push(plain(L.piecesTex(r.steps[r.steps.length - 2].res.L)));
        else if (last.type === 'combine') tries.push(plain(L.piecesTex(r.start.L)));
    } else tries.push(ansText({ kind: 'one', value: F.add(r.concl.value, F(1000)) }));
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
        lines.push([src, L.stem(prob), concl(r.concl), r.steps.map(s => s.type).join('>')]);
    }
    const pat = G.patterns[name];
    out.runs[name] = { shapes: pat.shapes instanceof RegExp ? { re: pat.shapes.source } : pat.shapes, limit: pat.limit, zero: !!pat.zero, lines: lines };
});
/* the algebra tiles: every button of every preset, and every tile dragged, in several orders */
if (process.argv[5]) {
    require(path.resolve(process.argv[5]));
    const T = AF.tiles;
    const fig = { labels: { one: T.LABEL.one, all: T.LABEL.all, reset: T.LABEL.reset, copy: {} }, most: T.MOST, room: T.ROOM,
        fixed: { missed: T.MSG.missed, over: T.MSG.over, sort: T.MSG.sort }, presets: [], refused: [] };
    [2, 3, -1, -2, -3].forEach(k => { fig.labels.copy[k] = T.LABEL.copy(k); });
    function snap(st, act) {
        const tiles = T.tilesOf(st), first = tiles.filter(t => t.where === 'mat')[0], can = {};
        ['copy', 'one', 'all', 'reset'].forEach(a => { can[a] = T.can(st, a); });
        if (first) ['put:' + first.id + ':x', 'put:' + first.id + ':u', 'put:' + first.id, 'miss:' + first.id, 'early:' + first.id].forEach(a => { can[a.replace(first.id, '#')] = T.can(st, a); });
        can['put:9.9.9.9:x'] = T.can(st, 'put:9.9.9.9:x');
        const tr = T.trays(st);
        return { act: act, stage: T.stage(st), msg: st.msg, eq: T.eqTex(st), line: T.lineTex(st), result: T.resultTex(st), say: T.describe(st), can: can,
            trays: { x: [tr.x.pos, tr.x.neg], u: [tr.u.pos, tr.u.neg] }, tiles: tiles.map(t => [t.id, t.kind, t.sign, t.where, t.open ? 1 : 0]) };
    }
    D.see.presets.forEach(src => {
        let st = T.start(src);
        const info = { src: src, tex: st.q.tex, walks: {} };
        function walk(name, fn) { st = T.start(src); const trail = [snap(st, 'start')]; fn(trail); info.walks[name] = trail; }
        function act(trail, a) { st = T.apply(st, a); trail.push(snap(st, a)); }
        function mat() { return T.tilesOf(st).filter(t => t.where === 'mat'); }
        function copies(trail) { let g = 0; while (T.stage(st) === 'copy' && g++ < 6) act(trail, 'copy'); }
        /* the buttons: the copies, one tile at a time to the end, then everything pressed once more */
        walk('buttons', trail => {
            act(trail, 'one'); act(trail, 'all'); act(trail, 'reset');
            copies(trail); act(trail, 'copy');
            let g = 0; while (T.stage(st) === 'sort' && g++ < 20) act(trail, 'one');
            act(trail, 'one'); act(trail, 'all'); act(trail, 'copy'); act(trail, 'put:0.0.0.0:x'); act(trail, 'reset'); act(trail, 'reset');
        });
        /* a tile pulled before the copies are made, then everything sorted at once */
        walk('all', trail => {
            const t = mat()[0];
            act(trail, 'early:' + t.id); act(trail, 'put:' + t.id + ':' + t.kind); act(trail, 'miss:' + t.id);
            copies(trail); act(trail, 'all'); act(trail, 'all'); act(trail, 'reset');
        });
        /* every tile dragged: first to the other tray, then let go off the trays, then to its own tray */
        walk('drags', trail => {
            copies(trail);
            let g = 0;
            while (T.stage(st) === 'sort' && g++ < 20) {
                const t = mat()[0];
                act(trail, 'put:' + t.id + ':' + (t.kind === 'x' ? 'u' : 'x')); act(trail, 'miss:' + t.id); act(trail, 'put:' + t.id); act(trail, 'put:' + t.id + ':' + t.kind);
            }
            act(trail, 'reset');
        });
        /* the tiles taken from the right end first, so the zero pairs form at other moments */
        walk('reverse', trail => {
            copies(trail);
            let g = 0;
            while (T.stage(st) === 'sort' && g++ < 20) { const ts = mat(), t = ts[ts.length - 1]; act(trail, 'put:' + t.id + ':' + t.kind); }
        });
        fig.presets.push(info);
    });
    /* expressions the tiles cannot show: each has to be refused */
    (process.env.AF_TILES_BAD ? JSON.parse(process.env.AF_TILES_BAD) : []).forEach(src => {
        let ok = true;
        try { T.start(src); } catch (e) { ok = false; }
        fig.refused.push(!ok);
    });
    out.figure = fig;
}
/* how typed answers are read and graded: the cases come from the checker, which holds its own expected values */
if (process.env.AF_TYPED) {
    const T = JSON.parse(process.env.AF_TYPED);
    out.typed = {
        reads: T.reads.map(c => { const r = L.readExprText(c); return r ? { poly: r.poly, terms: r.terms } : null; }),
        grades: T.grades.map(c => { const r = graded(L.make(c[0]), c[1]); return r.unreadable ? 'unreadable' : [r.ok, r.key]; }),
        reject: T.bad.map(src => { try { L.make(src); return false; } catch (e) { return true; } }),
        take: T.good.map(src => { try { L.make(src); return true; } catch (e) { return false; } }),
        full: T.good.map(src => { try { return full(src, true); } catch (e) { return { error: e.message }; } })      /* each form worked out in full */
    };
}
process.stdout.write(JSON.stringify(out));
