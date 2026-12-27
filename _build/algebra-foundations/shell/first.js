/* Algebra Foundations: first equations (Sheet 4).  Works with linear.js.
   A one- or two-step equation is the linear model's own problem, solved in the undo order.  Three more
   kinds of question are built on it:

     move: x - 6 = 10                the student picks the move that gets the variable alone (one-step equations)
     do: 3x + 4 = 19                 the first move is named, and the student gives the number side after it
     check: 3x - 5 = 13 ; x = 6      the student substitutes the value and says whether it is a solution

   Pure functions with no page access: runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./linear.js'); }
var F = AF.F, LN = AF.linear;
function math(tex) { return '$' + tex + '$'; }
function num(a) { return LN.signedTex(a); }
function par(a) { return '(' + num(a) + ')'; }

/* ---------- reading ---------- */
function make(src) {
    var m = /^\s*(move|do|check)\s*:\s*(.*)$/.exec(src), kind = m ? m[1] : 'eq', body = m ? m[2] : src, parts, eq, val = null, vm;
    if (kind === 'check') {
        parts = body.split(';');
        if (parts.length !== 2) throw new Error('a check needs an equation and a value: ' + src);
        body = parts[0];
    }
    eq = LN.make(body, { undo: true });
    if (eq.kind !== 'eq') throw new Error('an equation is needed: ' + src);
    if (kind === 'eq') { eq.src = src; return eq; }
    var prob = { kind: kind, src: src, v: eq.v, eq: eq, undo: true };
    var base = LN.solve(eq);
    if (base.concl.kind !== 'one') throw new Error('an equation with one solution is needed: ' + src);
    if (kind === 'check') {
        vm = /^\s*([A-Za-z])\s*=\s*(-?\d+)\s*$/.exec(parts[1]);
        if (!vm || vm[1] !== eq.v) throw new Error('the value to check is written like "x = 6": ' + src);
        prob.value = F(parseInt(vm[2], 10));
        prob.side = sideOf(eq);
        if (!prob.side) throw new Error('a check needs a number on one side: ' + src);
        return prob;
    }
    if (!base.steps.length || base.steps[0].type === 'flip') throw new Error('nothing to undo in: ' + src);
    if (kind === 'move' && base.steps.filter(function (s) { return s.type !== 'flip'; }).length !== 1) throw new Error('a move question needs a one-step equation: ' + src);
    if (kind === 'move') options(prob);                 /* stops here when the equation has no four moves to offer */
    return prob;
}
/* which side holds the variable, when the other side is one number */
function sideOf(eq) {
    function isNumber(sd) { return sd.length === 1 && sd[0].t === 'T' && !sd[0].v; }
    function holds(sd) { return sd.some(function (ch) { return ch.t !== 'T' || ch.v; }); }
    if (isNumber(eq.R) && holds(eq.L)) return 'L';
    if (isNumber(eq.L) && holds(eq.R)) return 'R';
    return null;
}
function sideName(s) { return s === 'L' ? 'left' : 'right'; }
function other(s) { return s === 'L' ? 'R' : 'L'; }

/* ---------- the moves a student can pick ---------- */
function moveText(op, a) {            /* a is the number as it is written in the move */
    return op === 'add' ? 'Add ' + math(a) + ' to both sides' : op === 'sub' ? 'Subtract ' + math(a) + ' from both sides'
        : op === 'mul' ? 'Multiply both sides by ' + math(a) : 'Divide both sides by ' + math(a);
}
/* the first step of the equation, as an operation and its number */
function firstMove(prob) {
    var st = LN.solve(prob.eq).steps[0];
    if (st.type === 'const') return { op: F.sign(st.op) > 0 ? 'add' : 'sub', n: F.abs(st.op), st: st };
    if (st.type === 'mul') return { op: 'mul', n: F(st.k), st: st };
    return { op: 'div', n: st.p, st: st };
}
/* options(prob): the four moves on a move card, in a fixed order, each with the mistake a wrong pick shows */
function options(prob) {
    var mv = firstMove(prob), a = num(F.abs(mv.n)), neg = F.sign(mv.n) < 0, out;
    function o(key, op, n, why) { return { key: key, label: moveText(op, n), ok: why === true, why: why === true ? null : why }; }
    if (mv.op === 'add' || mv.op === 'sub') {
        out = [o('add', 'add', a, mv.op === 'add' ? true : 'sameOp'), o('sub', 'sub', a, mv.op === 'sub' ? true : 'sameOp'),
            o('mul', 'mul', a, 'otherKind'), o('div', 'div', a, 'otherKind')];
    } else if (!neg) {
        out = [o('add', 'add', a, 'otherKind'), o('sub', 'sub', a, 'otherKind'),
            o('mul', 'mul', a, mv.op === 'mul' ? true : 'mulDiv'), o('div', 'div', a, mv.op === 'div' ? true : 'mulDiv')];
    } else {
        /* a negative number in front of the variable: the move divides by the number with its sign */
        if (mv.op !== 'div' || F.eq(F.abs(mv.n), F(1))) throw new Error('a move question does not take this equation: ' + prob.src);
        out = [o('add', 'add', a, 'otherKind'), o('divAbs', 'div', a, 'negLost'), o('mul', 'mul', num(mv.n), 'mulDiv'), o('div', 'div', num(mv.n), true)];
    }
    return out;
}
/* picks(prob): what a card or an item offers in place of a typed answer; null when the answer is typed */
function picks(prob) {
    if (prob.kind === 'move') return { ask: 'Which move gets ' + math(prob.v) + ' alone?', first: true, options: options(prob).map(function (o) { return { key: o.key, label: o.label }; }) };
    if (prob.kind === 'check') return { ask: 'Is ' + math(prob.v + ' = ' + num(prob.value)) + ' a solution of ' + math(LN.stem(prob.eq)) + '?', first: false,
        options: [{ key: 'yes', label: 'Yes, it is a solution' }, { key: 'no', label: 'No, it is not a solution' }] };
    return null;
}

/* ---------- a check: the side with the variable, worked out one operation per line ---------- */
function checkChain(prob) {
    var eq = prob.eq, v = prob.v, a = prob.value, side = cloneSide(eq[prob.side]), N = eq[other(prob.side)][0].c, steps = [];
    function cloneSide(sd) { return JSON.parse(JSON.stringify(sd)); }
    function piece(s, tex, val) { var p = { s: s, tex: tex }; if (val != null) p.val = { c: F(0), k: val }; return p; }
    /* each piece of the side is one of: a number; a product c(a); a fraction; a group m(a + k) */
    var items = side.map(function (ch) {
        if (ch.t === 'T' && !ch.v) return { kind: 'num', value: ch.c };
        if (ch.t === 'T') return { kind: 'term', c: ch.c };
        if (ch.t === 'P') return { kind: 'group', m: ch.m, d: 1, inner: ch.inner };
        return { kind: 'group', m: F(ch.s * ch.m), d: ch.d, inner: ch.inner };
    });
    function innerTex(inner, put) {
        return inner.map(function (t, i) {
            var s = F.sign(t.c), mg = F.abs(t.c), body = t.v ? (F.eq(mg, F(1)) ? '' : num(mg)) + (put ? par(a) : v) : num(mg);
            return (i === 0 ? (s < 0 ? '-' : '') : (s < 0 ? ' - ' : ' + ')) + body;
        }).join('');
    }
    function innerValue(inner) { var t = F(0); inner.forEach(function (x) { t = F.add(t, x.v ? F.mul(x.c, a) : x.c); }); return t; }
    function rowOf(stage) {
        /* stage 0: the value is written in place of the letter; 1: the parentheses are worked out; 2: the products and quotients; 3: the sum */
        if (stage === 3) return [piece(F.sign(total) < 0 ? -1 : 1, num(F.abs(total)), total)];
        return items.map(function (it) {
            var s, mg, val, w;
            if (it.kind === 'num') return piece(F.sign(it.value) < 0 ? -1 : 1, num(F.abs(it.value)), it.value);
            if (it.kind === 'term') {
                s = F.sign(it.c); mg = F.abs(it.c); val = F.mul(it.c, a);
                if (stage >= 2 || (stage >= 1 && plainTerm(it))) return piece(F.sign(val) < 0 ? -1 : 1, num(F.abs(val)), val);
                if (mg.d !== 1) return piece(s, '\\dfrac{' + (mg.n === 1 ? '' : mg.n) + par(a) + '}{' + mg.d + '}');
                return piece(s, (mg.n === 1 ? '' : mg.n) + par(a));
            }
            s = F.sign(it.m); mg = F.abs(it.m); w = innerValue(it.inner); val = F.div(F.mul(it.m, w), F(it.d));
            if (stage >= 2) return piece(F.sign(val) < 0 ? -1 : 1, num(F.abs(val)), val);
            var top = stage === 0 ? innerTex(it.inner, true) : num(w), one = F.eq(mg, F(1));
            if (it.d !== 1) return piece(s, '\\dfrac{' + (one ? top : mg.n + '(' + top + ')') + '}{' + it.d + '}');
            return piece(s, (one ? '' : mg.n) + '(' + top + ')');
        });
    }
    function plainTerm(it) { return F.eq(F.abs(it.c), F(1)) && F.sign(it.c) > 0; }       /* a bare (a) has nothing to multiply */
    function bareMinus(it) { return F.eq(it.c, F(-1)) && F.sign(a) >= 0 && items.length > 1; }   /* 11 - (4): the next line subtracts */
    var total = F(0);
    items.forEach(function (it) { total = F.add(total, it.kind === 'num' ? it.value : it.kind === 'term' ? F.mul(it.c, a) : F.div(F.mul(it.m, innerValue(it.inner)), F(it.d))); });
    /* in a faded example the label of a line names the operation only: the full label would give the blank away */
    function push(type, move, goal, row) { steps.push({ type: type, move: move, goal: goal, fade: type === 'put' ? null : goal, work: null, res: { L: row, R: null } }); }
    var groups = items.filter(function (it) { return it.kind === 'group'; }), terms = items.filter(function (it) { return it.kind === 'term' && !plainTerm(it) && !bareMinus(it); });
    push('put', 'Substitute: write ' + math(par(a)) + ' in place of ' + math(v) + '.', 'Substitute the value for ' + math(v) + ', in parentheses.', rowOf(0));
    if (groups.length) {
        var g = groups[0], w0 = innerValue(g.inner), kk = g.inner.filter(function (t) { return !t.v; })[0];
        push('inner', (g.d !== 1 && F.eq(F.abs(g.m), F(1)) ? 'Work out the top of the fraction: ' : 'Work out the parentheses: ') + math(innerTex(g.inner, true) + ' = ' + num(w0)) + '.',
            g.d !== 1 && F.eq(F.abs(g.m), F(1)) ? 'Work out the top of the fraction.' : 'Work out the parentheses.', rowOf(1));
    } else if (items.some(function (it) { return it.kind === 'term' && plainTerm(it); }) && terms.length === 0 && items.length > 1) {
        /* x + 5 at 7: (7) + 5 has nothing to multiply, so the next line adds */
    }
    if (groups.length || terms.length) {
        var t0 = terms[0], g0 = groups[0], lab, goal;
        if (g0) {
            var w1 = innerValue(g0.inner), v1 = F.div(F.mul(g0.m, w1), F(g0.d));
            if (g0.d !== 1 && F.eq(F.abs(g0.m), F(1))) { lab = 'Divide: ' + math(num(F.mul(g0.m, w1)) + ' \\div ' + g0.d + ' = ' + num(v1)) + '.'; goal = 'Divide.'; }
            else if (g0.d === 1) { lab = 'Multiply: ' + math(num(g0.m) + par(w1) + ' = ' + num(v1)) + '.'; goal = 'Multiply.'; }
            else { lab = 'Multiply, then divide: ' + math(num(g0.m) + par(w1) + ' \\div ' + g0.d + ' = ' + num(v1)) + '.'; goal = 'Multiply, then divide.'; }
        } else {
            var v2 = F.mul(t0.c, a);
            if (t0.c.d !== 1 && Math.abs(t0.c.n) === 1) { lab = 'Divide: ' + math((t0.c.n < 0 ? '-' : '') + par(a) + ' \\div ' + t0.c.d + ' = ' + num(v2)) + '.'; goal = 'Divide.'; }
            else if (t0.c.d === 1 && F.eq(F.abs(t0.c), F(1))) { lab = 'Take the opposite: ' + math('-' + par(a) + ' = ' + num(v2)) + '.'; goal = 'Take the opposite.'; }
            else if (t0.c.d === 1) { lab = 'Multiply: ' + math(num(t0.c) + par(a) + ' = ' + num(v2)) + '.'; goal = 'Multiply.'; }
            else { lab = 'Multiply, then divide: ' + math(num(F(t0.c.n)) + par(a) + ' \\div ' + t0.c.d + ' = ' + num(v2)) + '.'; goal = 'Multiply, then divide.'; }
        }
        push('mult', lab, goal, rowOf(2));
    }
    if (items.length > 1) {
        var r2 = rowOf(2), first = r2[0], second = r2[1];
        var sum = (first.s < 0 ? '-' : '') + first.tex + (second.s < 0 ? ' - ' : ' + ') + second.tex;
        push('sum', (second.s < 0 ? 'Subtract: ' : 'Add: ') + math(sum + ' = ' + num(total)) + '.', second.s < 0 ? 'Subtract.' : 'Add.', rowOf(3));
    }
    var ok = F.eq(total, N), nm = sideName(prob.side), on = sideName(other(prob.side)), xv = math(v + ' = ' + num(a));
    var line = 'The ' + nm + ' side is ' + math(num(total)) + ' and the ' + on + ' side is ' + math(num(N)) + '. '
        + (ok ? 'The two sides are equal, so ' + xv + ' is a solution.' : 'The two sides are not equal, so ' + xv + ' is not a solution.');
    return { start: { L: LN.solve(eq).start[prob.side], R: null }, steps: steps, total: total, number: N,
        concl: { kind: ok ? 'yes' : 'no', line: line, answer: ok ? 'Yes, it is a solution' : 'No, it is not a solution' } };
}

/* ---------- solving ---------- */
var DO_STEP = 'Do the move to both sides.';
function solve(prob, inj) {
    if (prob.kind === 'eq') return LN.solve(prob, inj);
    var base, st, mv, c;
    if (prob.kind === 'check') {
        c = checkChain(prob);
        return { start: c.start, steps: c.steps, concl: c.concl, check: null, sites: {}, injectedAt: null };
    }
    base = LN.solve(prob.eq, inj); st = base.steps[0]; mv = firstMove(prob);
    var step = { type: st.type, move: st.move, goal: prob.kind === 'move' ? DO_STEP : st.move, fade: prob.kind === 'move' ? DO_STEP : null, work: st.work, res: st.res };
    Object.keys(st).forEach(function (k) { if (!(k in step)) step[k] = st[k]; });
    if (prob.kind === 'move') {
        var a = num(F.abs(mv.n)), nn = num(mv.n);
        var what = mv.op === 'add' ? math(a) + ' is subtracted from ' + math(prob.v) : mv.op === 'sub' ? math(a) + ' is added to ' + math(prob.v)
            : mv.op === 'mul' ? math(prob.v) + ' is divided by ' + math(a) : math(prob.v) + ' is multiplied by ' + math(nn);
        var undo = mv.op === 'add' ? 'Addition undoes subtraction' : mv.op === 'sub' ? 'Subtraction undoes addition'
            : mv.op === 'mul' ? 'Multiplication undoes division' : 'Division undoes multiplication';
        var right = options(prob).filter(function (o) { return o.ok; })[0];
        return { start: base.start, steps: [step], concl: { kind: right.key, answer: right.label, line: 'In this equation, ' + what + '. ' + undo + '.' }, check: null, sites: base.sites, injectedAt: base.injectedAt };
    }
    /* do: the number side after the first move */
    var ns = sideOf(prob.eq) === 'L' ? 'R' : 'L';
    return { start: base.start, steps: [step], concl: { kind: 'one', value: doValue(base), side: ns }, check: null, sites: base.sites, injectedAt: base.injectedAt };
}
function doValue(res) {
    var st = res.steps[0], ps = (st.res.L.length === 1 && st.res.L[0].val && F.eq(st.res.L[0].val.c, F(0)) && !holdsVar(st.res.L)) ? st.res.L : st.res.R;
    return ps[0].val.k;
}
function holdsVar(ps) { return ps.some(function (p) { return !p.val || !F.eq(p.val.c, F(0)); }); }

/* ---------- wrong answers that named mistakes produce ---------- */
var DO_KEYS = ['sameOp', 'mulDiv', 'negLost', 'otherKind', 'oneSide'];
function mistakes(prob) {
    if (prob.kind === 'eq') return LN.mistakes(prob);
    var out = [];
    if (prob.kind === 'move') { options(prob).forEach(function (o) { if (!o.ok) out.push({ key: o.why, at: 0, pick: o.key }); }); return out; }
    if (prob.kind === 'check') {
        var c = checkChain(prob).concl.kind;
        return [{ key: 'checkSlip', at: 0, pick: c === 'yes' ? 'no' : 'yes' }];
    }
    var right = doValue(LN.solve(prob.eq));
    function add(key, val) {
        if (F.eq(val, right) || out.some(function (o) { return F.eq(o.ans.value, val); })) return;
        out.push({ key: key, at: 0, ans: { kind: 'one', value: val } });
    }
    DO_KEYS.forEach(function (key) {
        var r;
        try { r = LN.solve(prob.eq, { key: key, step: 0 }); } catch (e) { return; }
        if (r.injectedAt === 0) add(key, doValue(r));
    });
    if (right.n !== 0) add('opposite', F.neg(right));
    return out;
}
function answerTex(prob) {
    if (prob.kind === 'eq') return LN.answerTex(prob);
    if (prob.kind === 'do') { var r = solve(prob).concl; return '\\text{' + sideName(r.side) + ' side} = ' + num(r.value); }
    return null;
}
function grade(prob, given) {
    if (prob.kind === 'eq') return LN.grade(prob, given);
    var list = mistakes(prob), i;
    if (prob.kind === 'do') {
        if (given.kind !== 'one' || given.typed === undefined) return { ok: false, key: null };
        if (AF.numMatch(given.typed, solve(prob).concl.value)) return { ok: true, key: null };
        for (i = 0; i < list.length; i++) if (AF.numMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
        return { ok: false, key: null };
    }
    if (given.kind === solve(prob).concl.kind) return { ok: true, key: null };
    for (i = 0; i < list.length; i++) if (list[i].pick === given.kind) return { ok: false, key: list[i].key };
    return { ok: false, key: null };
}

/* ---------- blanks ---------- */
function blank(prob, stepIndex, side, idx) {
    if (prob.kind === 'eq') return LN.blank(prob, stepIndex, side, idx);
    if (prob.kind === 'check') {
        var st = checkChain(prob).steps[stepIndex], p = st && side === 'L' ? st.res.L[idx] : null;
        if (!p || !p.val) throw new Error('no number at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
        var wrong = p.val.k.n !== 0 && stepIndex > 0 ? [{ key: 'opposite', value: { c: F(0), k: F.neg(p.val.k) } }] : [];
        return { value: p.val, wrong: wrong, numOnly: true };
    }
    if (stepIndex !== 0) throw new Error('a ' + prob.kind + ' question has one step: ' + prob.src);
    var info = LN.blank(prob.eq, 0, side, idx);
    info.wrong = info.wrong.filter(function (w) { return DO_KEYS.indexOf(w.key) !== -1 || w.key === 'opposite'; });
    return info;
}
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), i;
    if (!typed) return { ok: false, key: null };
    if (AF.linMatch(typed, info.value) || (info.numOnly && AF.numMatch(typed, info.value.k))) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (AF.linMatch(typed, info.wrong[i].value)) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- what the page writes around a problem ---------- */
function stem(prob) { return LN.stem(prob.kind === 'eq' ? prob : prob.eq); }
function doAsk(prob) {
    var mv = firstMove(prob), ns = sideOf(prob.eq) === 'L' ? 'right' : 'left';
    return moveText(mv.op, num(mv.op === 'div' ? mv.n : F.abs(mv.n))) + '. What is the ' + ns + ' side now?';
}
function prompt(prob, q) {
    if (q && q.kind === 'word') return '';                 /* a story asks its own question */
    if (prob.kind === 'move') return picks(prob).ask;
    if (prob.kind === 'do') return doAsk(prob);
    if (prob.kind === 'check') return 'Is ' + math(prob.v + ' = ' + num(prob.value)) + ' a solution of this equation?';
    return '';
}
/* what a faded example or a Quick Check question asks for, when it is not a plain equation to solve */
function itemPrompt(prob) {
    if (prob.kind === 'move') return 'Choose the move that gets ' + math(prob.v) + ' alone. Then do the move and fill in the blank.';
    if (prob.kind === 'do') return 'The move is named above the line. Do it to both sides and fill in the blank.';
    if (prob.kind === 'check') return 'Fill in each blank. Then choose an answer under the last line.';
    return '';
}
/* the problem in one line, for the printable worksheet */
function stemHtml(prob) {
    var eq = math(stem(prob));
    if (prob.kind === 'move') return eq + ' &nbsp; Name the move that gets ' + math(prob.v) + ' alone.';
    if (prob.kind === 'do') return eq + ' &nbsp; ' + doAsk(prob);
    if (prob.kind === 'check') return 'Is ' + math(prob.v + ' = ' + num(prob.value)) + ' a solution of ' + eq + '?';
    return eq;
}
function label(prob) {
    if (prob.kind === 'do') return '\\text{' + (sideOf(prob.eq) === 'L' ? 'Right' : 'Left') + ' side} =';
    return prob.v + ' =';
}
function startLabel(prob) {
    if (prob.kind === 'check') return 'Start with the ' + sideName(prob.side) + ' side of ' + math(stem(prob)) + '.';
    return 'Start with the equation.';
}
function shape(prob) {
    if (prob.kind === 'eq') return LN.shape(prob);
    var r = solve(prob);
    return prob.kind + ':' + r.steps.map(function (s) { return s.type; }).join('>') + '|' + r.concl.kind;
}

/* the lines of the shared wording that read differently on a sheet with answers to pick */
var TXT = {
    pickConcl: 'Choose one of the answers first.',
    conclOff: 'The blanks are right. Look again at the answer you chose.',
    L_printOne: 'Solve each equation, or answer the question beside it. Show each step.',
    L_printWord: 'Write an equation for each problem. Then solve it, or answer the question the problem asks. Show each step.'
};

AF.first = { TXT: TXT, colorTypes: ['const', 'div', 'mul'], make: make, stem: stem, stemHtml: stemHtml, solve: solve, mistakes: mistakes, grade: grade, blank: blank, gradeBlank: gradeBlank, shape: shape,
    answerTex: answerTex, piecesTex: LN.piecesTex, label: label, prompt: prompt, itemPrompt: itemPrompt, startLabel: startLabel, picks: picks, options: options, firstMove: firstMove,
    checkChain: checkChain, sideOf: sideOf, GOAL: LN.GOAL_UNDO, KEYS: LN.UNDO_KEYS, DO_KEYS: DO_KEYS, DO_STEP: DO_STEP };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
