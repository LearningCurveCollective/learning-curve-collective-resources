/* Algebra Foundations: problem patterns for first equations (Sheet 4).
   Each pattern makes fresh problems of one shape (the same moves, in the same order) with clean numbers.
   AF.firstGen.fresh(name, rng) gives the text form of a new problem; the page uses it for More Practice
   and for "Try a similar one", and the checker runs every pattern thousands of times.
   The first two letters of a pattern's name say which skill it practices (PATTERN_SKILL in content.py). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./linear.js'); require('./first.js'); }
var L = AF.first, F = AF.F;

/* ---------- writing the text form ---------- */
function tm(c, v) { var a = Math.abs(c); return v ? (a === 1 ? v : a + v) : String(a); }
function lt(c, v) { return { s: c < 0 ? -1 : 1, text: tm(c, v) }; }
function side(parts) {
    return parts.map(function (p, i) { return (i === 0 ? (p.s < 0 ? '-' : '') : (p.s < 0 ? ' - ' : ' + ')) + p.text; }).join('');
}
function ov(s, d, v) { return { s: s, text: v + '/' + d }; }                                   /* x/d */
function grp(m, b, v) { var am = Math.abs(m); return { s: m < 0 ? -1 : 1, text: (am === 1 ? '' : am) + '(' + side([lt(1, v), lt(b, '')]) + ')' }; }   /* m(x + b) */
function frg(b, d, v) { return { s: 1, text: '(' + side([lt(1, v), lt(b, '')]) + ')/' + d }; }  /* (x + b)/d */
function eq(l, r) { return side(l) + ' = ' + side(r); }
function num(n) { return [lt(n, '')]; }

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need.
   ans: int (a whole number, not zero), frac (a fraction in lowest terms), pick (the answer is picked), side (the number side after a move). */
var VARS = ['x', 'x', 'x', 'x', 'x', 'n', 't', 'y', 'a', 'm', 'k', 'p', 'w'];
var P = {};
function def(name, shapes, ans, fn) { P[name] = { name: name, shapes: shapes, ans: ans, fn: fn }; }
function nz(r, lo, hi) { var n = 0; while (n === 0) n = r.int(lo, hi); return n; }

/* one-step equations that undo adding or subtracting */
def('oa1', ['const|one'], 'int', function (r, v) { var a = r.int(2, 15), x = r.int(1, 20); return eq([lt(1, v), lt(a, '')], num(x + a)); });
def('oa2', ['const|one'], 'int', function (r, v) { var a = r.int(2, 15), x = r.int(1, 25); return eq([lt(1, v), lt(-a, '')], num(x - a)); });
def('oa3', ['const|one'], 'int', function (r, v) {                       /* a negative number on the page or in the answer */
    var a = nz(r, -15, 15), x = nz(r, -20, 20);
    if (x > 0 && x + a >= 0) return null;
    return eq([lt(1, v), lt(a, '')], num(x + a));
});
def('oa4', ['const|one'], 'int', function (r, v) { var a = r.int(2, 15), x = nz(r, -12, 20); return eq([lt(a, ''), lt(1, v)], num(x + a)); });   /* the number stands first */

/* one-step equations that undo multiplying or dividing */
def('om1', ['div|one'], 'int', function (r, v) { var a = r.int(2, 12), x = r.int(1, 12); return eq([lt(a, v)], num(a * x)); });
def('om2', ['mul|one'], 'int', function (r, v) { var d = r.int(2, 9), q = r.int(1, 12); return eq([ov(1, d, v)], num(q)); });
def('om3', ['div|one', 'mul|one'], 'int', function (r, v) {              /* a negative number on the right */
    var a = r.int(2, 12), q = r.int(1, 12);
    return r.int(0, 1) ? eq([lt(a, v)], num(-a * q)) : eq([ov(1, a, v)], num(-q));
});
def('om4', ['div|one'], 'frac', function (r, v) { var a = r.int(2, 9), b = nz(r, -20, 20); if (b % a === 0) return null; return eq([lt(a, v)], num(b)); });

/* one-step equations of either kind, with the variable on the right */
def('of1', ['const>flip|one'], 'int', function (r, v) { var a = nz(r, -15, 15), x = nz(r, -20, 20); return eq(num(x + a), [lt(1, v), lt(a, '')]); });
def('of2', ['div>flip|one', 'mul>flip|one'], 'int', function (r, v) {
    var a = r.int(2, 12), q = nz(r, -12, 12);
    return r.int(0, 1) ? eq(num(a * q), [lt(a, v)]) : eq(num(q), [ov(1, a, v)]);
});

/* a negative sign on the variable */
def('on1', ['div|one'], 'int', function (r, v) { var b = nz(r, -20, 20); return eq([lt(-1, v)], num(b)); });
def('on2', ['div|one'], 'int', function (r, v) { var a = r.int(2, 12), x = nz(r, -12, 12); return eq([lt(-a, v)], num(-a * x)); });

/* two-step equations */
def('tw1', ['const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = r.int(1, 12), b = r.int(1, 15); return eq([lt(a, v), lt(b, '')], num(a * x + b)); });
def('tw2', ['const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = r.int(1, 12), b = r.int(1, 15); return eq([lt(a, v), lt(-b, '')], num(a * x - b)); });
def('tw3', ['const>div|one'], 'int', function (r, v) {                   /* a negative answer, or a negative number in front of the variable */
    var a = nz(r, -9, 9), x = nz(r, -12, 12), b = nz(r, -15, 15);
    if (Math.abs(a) === 1 || (a > 0 && x > 0)) return null;
    return eq([lt(a, v), lt(b, '')], num(a * x + b));
});
def('tw4', ['const>mul|one'], 'int', function (r, v) { var d = r.int(2, 9), q = nz(r, -9, 12), b = nz(r, -12, 12); return eq([ov(1, d, v), lt(b, '')], num(q + b)); });
def('tw5', ['const>div>flip|one'], 'int', function (r, v) { var a = r.int(2, 9), x = nz(r, -12, 12), b = nz(r, -15, 15); return eq(num(a * x + b), [lt(a, v), lt(b, '')]); });
def('tw6', ['const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = nz(r, -12, 12), b = r.int(1, 15); return eq([lt(b, ''), lt(a, v)], num(a * x + b)); });   /* the number stands first */
def('tw7', ['const>div|one'], 'frac', function (r, v) { var a = r.int(2, 8), b = nz(r, -12, 12), c = nz(r, -20, 20); if ((c - b) % a === 0) return null; return eq([lt(a, v), lt(b, '')], num(c)); });

/* two-step equations where a whole side is divided, or sits in parentheses */
def('tg1', ['mul>const|one'], 'int', function (r, v) { var d = r.int(2, 9), b = nz(r, -12, 12), q = r.int(1, 10); return eq([frg(b, d, v)], num(q)); });
def('tg2', ['div>const|one'], 'int', function (r, v) { var m = r.int(2, 9), b = nz(r, -12, 12), q = r.int(1, 10); return eq([grp(m, b, v)], num(m * q)); });
def('tg3', ['mul>const|one', 'div>const|one'], 'int', function (r, v) {    /* a negative number on the right */
    var m = r.int(2, 9), b = nz(r, -12, 12), q = r.int(1, 10);
    return r.int(0, 1) ? eq([frg(b, m, v)], num(-q)) : eq([grp(m, b, v)], num(-m * q));
});

/* two-step equations where the variable term is subtracted */
def('tv1', ['const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = nz(r, -10, 10), b = r.int(1, 20); return eq([lt(b, ''), lt(-a, v)], num(b - a * x)); });
def('tv2', ['const>div|one'], 'int', function (r, v) { var x = nz(r, -15, 15), b = r.int(1, 20); return eq([lt(b, ''), lt(-1, v)], num(b - x)); });

/* name the move (one-step equations) */
def('mv1', ['move:const|add', 'move:const|sub'], 'pick', function (r, v) { var a = r.int(2, 15), x = nz(r, -15, 20), s = r.int(0, 1) ? 1 : -1; return 'move: ' + eq([lt(1, v), lt(s * a, '')], num(x + s * a)); });
def('mv2', ['move:div|div', 'move:mul|mul'], 'pick', function (r, v) {
    var a = r.int(2, 12), q = nz(r, -12, 12);
    return 'move: ' + (r.int(0, 1) ? eq([lt(a, v)], num(a * q)) : eq([ov(1, a, v)], num(q)));
});
def('mv3', ['move:div|div'], 'pick', function (r, v) { var a = r.int(2, 12), q = nz(r, -12, 12); return 'move: ' + eq([lt(-a, v)], num(a * q)); });
def('mv4', ['move:const|add', 'move:const|sub', 'move:div|div', 'move:mul|mul'], 'pick', function (r, v) {    /* the variable on the right, or the number first */
    var a = r.int(2, 12), q = nz(r, -12, 12), k = r.int(0, 3);
    if (k === 0) return 'move: ' + eq(num(q + a), [lt(1, v), lt(a, '')]);
    if (k === 1) return 'move: ' + eq(num(q - a), [lt(1, v), lt(-a, '')]);
    if (k === 2) return 'move: ' + eq(num(a * q), [lt(a, v)]);
    return 'move: ' + eq([lt(a, ''), lt(1, v)], num(q + a));
});

/* do the move to both sides */
def('do1', ['do:const|one'], 'side', function (r, v) {
    var a = r.int(1, 9), x = nz(r, -10, 12), b = nz(r, -15, 15);
    return 'do: ' + eq([lt(a, v), lt(b, '')], num(a * x + b));
});
def('do2', ['do:div|one'], 'side', function (r, v) { var a = nz(r, -12, 12), x = nz(r, -12, 12); if (Math.abs(a) === 1) return null; return 'do: ' + eq([lt(a, v)], num(a * x)); });
def('do3', ['do:mul|one'], 'side', function (r, v) { var d = r.int(2, 9), q = nz(r, -12, 12); return 'do: ' + eq([ov(1, d, v)], num(q)); });
def('do4', ['do:const|one', 'do:div|one'], 'side', function (r, v) {     /* the variable on the right */
    var a = r.int(2, 9), x = nz(r, -10, 12), b = nz(r, -15, 15);
    return 'do: ' + (r.int(0, 1) ? eq(num(x + b), [lt(1, v), lt(b, '')]) : eq(num(a * x), [lt(a, v)]));
});
def('do5', ['do:div|one', 'do:mul|one'], 'side', function (r, v) {       /* a whole side in parentheses, or over a number */
    var m = r.int(2, 9), b = nz(r, -12, 12), q = nz(r, -10, 10);
    return 'do: ' + (r.int(0, 1) ? eq([grp(m, b, v)], num(m * q)) : eq([frg(b, m, v)], num(q)));
});

/* check an answer: the value is the solution, or the answer that a common mistake gives */
function withValue(r, src, yes) {
    var prob, wrongs, x;
    try { prob = AF.linear.make(src, { undo: true }); x = AF.linear.solve(prob).concl.value; } catch (e) { return null; }
    if (x.d !== 1) return null;
    if (yes) return 'check: ' + src + ' ; ' + prob.v + ' = ' + x.n;
    wrongs = AF.linear.mistakes(prob).filter(function (m) { return m.ans.value.d === 1 && Math.abs(m.ans.value.n) <= 60 && m.key !== 'oneSide'; });
    if (!wrongs.length) return null;
    return 'check: ' + src + ' ; ' + prob.v + ' = ' + r.pick(wrongs).ans.value.n;
}
var CK = ['check:put>sum|yes', 'check:put>sum|no', 'check:put>mult|yes', 'check:put>mult|no', 'check:put>mult>sum|yes', 'check:put>mult>sum|no',
    'check:put>inner>mult|yes', 'check:put>inner>mult|no'];
def('ck1', CK.slice(0, 4), 'pick', function (r, v) {                      /* a one-step equation */
    var a = r.int(2, 12), q = nz(r, -12, 12), k = r.int(0, 3);
    var src = k === 0 ? eq([lt(1, v), lt(a, '')], num(q + a)) : k === 1 ? eq([lt(1, v), lt(-a, '')], num(q - a)) : k === 2 ? eq([lt(a, v)], num(a * q)) : eq([ov(1, a, v)], num(q));
    return withValue(r, src, r.int(0, 1) === 1);
});
def('ck2', CK.slice(4, 6), 'pick', function (r, v) {                      /* a two-step equation */
    var a = nz(r, -9, 9), x = nz(r, -10, 10), b = nz(r, -15, 15), k = r.int(0, 2);
    if (Math.abs(a) === 1) return null;
    var src = k === 0 ? eq([lt(a, v), lt(b, '')], num(a * x + b)) : k === 1 ? eq([lt(b, ''), lt(a, v)], num(a * x + b)) : eq([ov(1, Math.abs(a), v), lt(b, '')], num(x + b));
    return withValue(r, src, r.int(0, 1) === 1);
});
def('ck3', CK.slice(6, 8), 'pick', function (r, v) {                      /* a whole side in parentheses, or over a number */
    var m = r.int(2, 9), b = nz(r, -12, 12), q = nz(r, -10, 10);
    var src = r.int(0, 1) ? eq([grp(m, b, v)], num(m * q)) : eq([frg(b, m, v)], num(q));
    return withValue(r, src, r.int(0, 1) === 1);
});

/* ---------- making a fresh problem ---------- */
function bounded(res, limit) {
    var ok = true;
    function look(ps) { if (!ps) return; ps.forEach(function (p) { if (p.val && (Math.abs(F.num(p.val.c)) > limit || Math.abs(F.num(p.val.k)) > limit)) ok = false; }); }
    res.steps.forEach(function (s) { look(s.res.L); look(s.res.R); });
    return ok;
}
function accept(name, src) {
    var pat = P[name], prob, res;
    try { prob = L.make(src); res = L.solve(prob); } catch (e) { return false; }
    if (pat.shapes.indexOf(L.shape(prob)) === -1) return false;
    if (!bounded(res, 150)) return false;
    var val = res.concl.value;
    if (pat.ans === 'int') return res.concl.kind === 'one' && val.d === 1 && val.n !== 0 && Math.abs(val.n) <= 40;
    if (pat.ans === 'frac') return res.concl.kind === 'one' && val.d !== 1 && val.d <= 9 && Math.abs(val.n) <= 30;
    if (pat.ans === 'side') return prob.kind === 'do' && val.d === 1 && Math.abs(val.n) <= 150;
    if (prob.kind === 'check') return Math.abs(prob.value.n) <= 60 && L.checkChain(prob).total.d === 1;
    return prob.kind === 'move';
}
function fresh(name, rng, fixedVar) {
    var pat = P[name];
    if (!pat) throw new Error('no pattern named ' + name);
    for (var i = 0; i < 2000; i++) {
        var v = fixedVar || rng.pick(VARS), src = pat.fn(rng, v);
        if (src && accept(name, src)) return src;
    }
    throw new Error('pattern ' + name + ' could not make a problem');
}
AF.firstGen = { patterns: P, fresh: fresh, accept: accept, VARS: VARS };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
