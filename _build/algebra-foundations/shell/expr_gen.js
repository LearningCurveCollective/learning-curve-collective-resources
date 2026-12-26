/* Algebra Foundations: problem patterns for expressions (Sheet 3).
   Each pattern makes fresh problems of one kind (the same moves, in the same order or one of a few orders)
   with clean numbers.  AF.exprGen.fresh(name, rng) gives the text form of a new problem; the page uses it
   for More Practice and for "Try a similar one", and the checker runs every pattern thousands of times.
   The first two letters of a pattern's name say which skill it practices (see PATTERN_SKILL in the sheet). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./signed.js'); require('./expr.js'); }
var L = AF.expr;

/* ---------- writing the text form ---------- */
function flip(r) { return r.int(0, 1) === 1; }
function nz(r, lo, hi) { var v = r.int(lo, hi); return v === 0 ? null : v; }
function letter(r) { return r.pick(['x', 'x', 'x', 'y', 'a', 'n', 't', 'm', 'k', 'p']); }
function pair(r) { return r.pick([['x', 'y'], ['a', 'b'], ['m', 'n'], ['p', 'q'], ['s', 't']]); }
function term(c, mono) {                                                     /* 3x, -x, 7: a term with its sign */
    if (mono === '') return String(c);
    return (c < 0 ? '-' : '') + (Math.abs(c) === 1 ? '' : Math.abs(c)) + mono;
}
function sum(ts) {                                                           /* terms with a sign between them */
    return ts.map(function (t, i) { var s = term(t[0], t[1]); return i === 0 ? s : (t[0] < 0 ? ' - ' + s.slice(1) : ' + ' + s); }).join('');
}
function paren(k, ts) {                                                      /* k(...) as a chunk with its sign: 3(...), -2(...), -(...) */
    return (k === -1 ? '-' : k) + '(' + sum(ts) + ')';
}
function chain(chunks) {                                                     /* chunks that begin with their sign, joined into one line */
    return chunks.map(function (c, i) { return i === 0 ? c : (c.charAt(0) === '-' ? ' - ' + c.slice(1) : ' + ' + c); }).join('');
}
function vals(o) { return Object.keys(o).map(function (l) { return l + ' = ' + o[l]; }).join(', '); }
function shuffle(r, list) {
    var a = list.slice(), i, j, t;
    for (i = a.length - 1; i > 0; i--) { j = r.int(0, i); t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
}

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need, as a list or as a pattern to match. */
var P = {};
function def(name, shapes, fn, opt) { P[name] = { name: name, shapes: shapes, fn: fn, limit: (opt && opt.limit) || 150, zero: !!(opt && opt.zero) }; }
var ARITH = /^put(>[a-z]+){1,7}\|one$/;

/* reading the notation: one multiplication, one power or one division; then two moves */
def('nr1', ['put>mul|one', 'put>pow|one', 'put>quot|one'], function (r) {
    var x = letter(r), f = r.int(0, 4), pr, k;
    if (f === 0) return r.int(2, 9) + x + ' ; ' + x + ' = ' + r.int(2, 9);
    if (f === 1) return x + '^2 ; ' + x + ' = ' + r.int(2, 9);
    if (f === 2) { pr = pair(r); return pr[0] + ' ' + pr[1] + ' ; ' + pr[0] + ' = ' + r.int(2, 9) + ', ' + pr[1] + ' = ' + r.int(2, 9); }
    if (f === 3) { k = r.int(2, 9); return 'frac(' + x + ', ' + k + ') ; ' + x + ' = ' + k * r.int(2, 9); }
    return x + '^3 ; ' + x + ' = ' + r.int(2, 4);
});
def('nr2', ['put>pow>mul|one', 'put>add>mul|one', 'put>sub>mul|one', 'put>mul>quot|one', 'put>mul>mul|one'], function (r) {
    var x = letter(r), f = r.int(0, 4), k, a, v, pr;
    if (f === 0) return r.int(2, 6) + x + '^2 ; ' + x + ' = ' + r.int(2, 5);
    if (f === 1) return r.int(2, 6) + '(' + x + ' + ' + r.int(1, 9) + ') ; ' + x + ' = ' + r.int(1, 9);
    if (f === 2) { a = r.int(1, 6); return r.int(2, 6) + '(' + x + ' - ' + a + ') ; ' + x + ' = ' + (a + r.int(1, 8)); }
    if (f === 3) { k = r.int(2, 6); a = r.int(2, 6); v = r.int(2, 9); return (a * v) % k === 0 && a % k !== 0 ? 'frac(' + a + x + ', ' + k + ') ; ' + x + ' = ' + v : null; }
    pr = pair(r); return r.int(2, 5) + pr[0] + ' ' + pr[1] + ' ; ' + pr[0] + ' = ' + r.int(2, 6) + ', ' + pr[1] + ' = ' + r.int(2, 6);
});

/* a value that is not negative, in an expression of two or three terms */
def('se1', ['put>mul>add|one', 'put>mul>sub|one'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(1, 12), v = r.int(2, 9), f = r.int(0, 3);
    if (f === 0) return a + x + ' + ' + b + ' ; ' + x + ' = ' + v;
    if (f === 1) return a * v > b ? a + x + ' - ' + b + ' ; ' + x + ' = ' + v : null;
    if (f === 2) return b + ' + ' + a + x + ' ; ' + x + ' = ' + v;
    return a * v < b + 20 ? (b + 20) + ' - ' + a + x + ' ; ' + x + ' = ' + v : null;
});
def('se2', ARITH, function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 6), b = r.int(2, 6), v = r.int(2, 7), w = r.int(2, 7), f = r.int(0, 3), o = {};
    if (f === 0) return x + '^2 + ' + a + x + ' ; ' + x + ' = ' + v;
    if (f === 1) { o[pr[0]] = v; o[pr[1]] = w; return a + pr[0] + ' + ' + b + pr[1] + ' ; ' + vals(o); }
    if (f === 2) { o[pr[0]] = v; o[pr[1]] = w; return pr[0] + ' ' + pr[1] + ' + ' + r.int(1, 12) + ' ; ' + vals(o); }
    return a * v * v > b ? a + x + '^2 - ' + b + ' ; ' + x + ' = ' + v : null;
});
def('se3', ARITH, function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 5), b = r.int(2, 6), c = r.int(1, 9), v = r.int(2, 6), w = r.int(2, 6), f = r.int(0, 3), o = {}, k;
    if (f === 0) return a + x + '^2 + ' + b + x + ' + ' + c + ' ; ' + x + ' = ' + v;
    if (f === 1) { k = r.int(2, 6); return (v + c) % k === 0 ? 'frac(' + x + ' + ' + c + ', ' + k + ') ; ' + x + ' = ' + v : null; }
    if (f === 2) return a + '(' + x + ' + ' + b + ') - ' + c + ' ; ' + x + ' = ' + v;
    o[pr[0]] = v; o[pr[1]] = w; return a * v > b * w ? a + pr[0] + ' - ' + b + pr[1] + ' + ' + c + ' ; ' + vals(o) : null;
});

/* a negative value: parentheses do the work */
def('sn1', ['put>mul>add|one', 'put>mul>sub|one', 'put>neg|one', 'put>opp>add|one', 'put>pow|one'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(1, 12), v = -r.int(2, 9), f = r.int(0, 4);
    if (f === 0) return a + x + ' + ' + b + ' ; ' + x + ' = ' + v;
    if (f === 1) return '-' + x + ' ; ' + x + ' = ' + v;
    if (f === 2) return b + ' - ' + x + ' ; ' + x + ' = ' + v;
    if (f === 3) return x + '^2 ; ' + x + ' = ' + v;
    return a + x + ' - ' + b + ' ; ' + x + ' = ' + v;
});
def('sn2', ARITH, function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 6), b = r.int(1, 12), v = -r.int(2, 7), w = r.int(2, 7), f = r.int(0, 6), o = {};
    if (f === 0) return x + '^2 + ' + a + x + ' ; ' + x + ' = ' + v;
    if (f === 1) return (b + 10) + ' - ' + x + '^2 ; ' + x + ' = ' + v;
    if (f === 2) return '-' + x + '^2 ; ' + x + ' = ' + v;
    if (f === 3) { o[pr[0]] = w; o[pr[1]] = v; return a + pr[0] + ' - ' + pr[1] + ' ; ' + vals(o); }
    if (f === 4) return '-' + x + ' + ' + b + ' ; ' + x + ' = ' + v;
    if (f === 5) { o[pr[0]] = v; o[pr[1]] = -w; return pr[0] + ' ' + pr[1] + ' ; ' + vals(o); }
    return a + x + '^2 ; ' + x + ' = ' + v;
});
def('sn3', ARITH, function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 4), b = r.int(2, 6), c = r.int(1, 9), v = -r.int(2, 5), w = r.int(2, 6), f = r.int(0, 5), o = {}, k;
    if (f === 0) return a + x + '^2 - ' + b + x + ' + ' + c + ' ; ' + x + ' = ' + v;
    if (f === 1) { o[pr[0]] = v; o[pr[1]] = flip(r) ? w : -w; return Math.abs(v) !== w ? pr[0] + '^2 - ' + pr[1] + '^2 ; ' + vals(o) : null; }
    if (f === 2) return '-' + x + '^2 + ' + b + x + ' ; ' + x + ' = ' + v;
    if (f === 3) { k = r.int(2, 6); return (v - c) % k === 0 ? 'frac(' + x + ' - ' + c + ', ' + k + ') ; ' + x + ' = ' + v : null; }
    if (f === 4) return a + '(' + x + ' - ' + c + ') ; ' + x + ' = ' + v;
    return x + '^2 - ' + b + x + ' - ' + c + ' ; ' + x + ' = ' + v;
});

/* formulas: sums and products, then a fraction bar */
def('sf1', ARITH, function (r) {
    var f = r.int(0, 4), a = r.int(2, 12), b = r.int(2, 12), c = r.int(2, 9);
    if (f === 0) return 'd = r t ; r = ' + r.int(2, 12) * 5 + ', t = ' + r.int(2, 6);
    if (f === 1) return a !== b ? 'P = 2l + 2w ; l = ' + Math.max(a, b) + ', w = ' + Math.min(a, b) : null;
    if (f === 2) return 'y = m x + b ; m = ' + (flip(r) ? -1 : 1) * r.int(2, 6) + ', x = ' + (flip(r) ? -1 : 1) * r.int(2, 6) + ', b = ' + (flip(r) ? -1 : 1) * r.int(1, 9);
    if (f === 3) return 'v = u + a t ; u = ' + r.int(0, 12) + ', a = ' + (flip(r) ? -1 : 1) * r.int(2, 9) + ', t = ' + r.int(2, 6);
    return 'V = l w h ; l = ' + r.int(2, 9) + ', w = ' + r.int(2, 6) + ', h = ' + c;
}, { limit: 400 });
def('sf2', ARITH, function (r) {
    var f = r.int(0, 4), a = r.int(2, 12), b = r.int(2, 12), c, k;
    if (f === 0) return (a * b) % 2 === 0 ? 'A = frac(b h, 2) ; b = ' + a + ', h = ' + b : null;
    if (f === 1) { k = r.int(-4, 20); return 'C = frac(5(F - 32), 9) ; F = ' + (32 + 9 * k); }
    if (f === 2) { k = r.int(-6, 20); return k !== 0 ? 'F = frac(9 C, 5) + 32 ; C = ' + 5 * k : null; }
    if (f === 3) { c = r.int(2, 12); return (a + b + c) % 3 === 0 ? 'm = frac(a + b + c, 3) ; a = ' + a + ', b = ' + b + ', c = ' + c : null; }
    k = r.int(2, 6); return (a * (b + k)) % 2 === 0 && b !== k ? 'A = frac(h(a + b), 2) ; h = ' + a + ', a = ' + b + ', b = ' + k : null;
}, { limit: 1000 });

/* the parts of an expression */
function partExpr(r, one) {
    var x = letter(r), three = flip(r), cs, ts;
    cs = [nz(r, -9, 9), nz(r, -9, 9), nz(r, -12, 12)];
    if (cs.indexOf(null) !== -1) return null;
    if (one) cs[three && flip(r) ? 0 : 1] = flip(r) ? 1 : -1;
    else if (Math.abs(cs[0]) === 1 || Math.abs(cs[1]) === 1) return null;
    ts = three ? [[cs[0], x + '^2'], [cs[1], x], [cs[2], '']] : [[cs[1], x], [cs[2], '']];
    if (!three && flip(r)) ts.reverse();
    return { x: x, ts: ts, three: three, cs: cs };
}
def('tc1', ['terms>coef|one', 'terms>konst|one'], function (r) {
    var q = partExpr(r, false), f;
    if (!q) return null;
    f = r.int(0, 2);
    if (f === 0) return 'const(' + sum(q.ts) + ')';
    return 'coef(' + (q.three && f === 2 ? q.x + '^2' : q.x) + ', ' + sum(q.ts) + ')';
}, { zero: true });
def('co1', ['terms>coef|one'], function (r) {
    var q = partExpr(r, true), want;
    if (!q) return null;
    want = q.ts.filter(function (t) { return Math.abs(t[0]) === 1 && t[1] !== ''; })[0];
    return want ? 'coef(' + want[1] + ', ' + sum(q.ts) + ')' : null;
});
def('co2', ['combine|expr'], function (r) {
    var x = letter(r), a = r.int(2, 9), f = r.int(0, 5);
    if (f === 0) return a + x + ' + ' + x;
    if (f === 1) return x + ' + ' + a + x;
    if (f === 2) return a + x + ' - ' + x;
    if (f === 3) return '-' + x + ' + ' + (a + 1) + x;
    if (f === 4) return x + ' + ' + a + x + ' + ' + x;
    return a + x + '^2 + ' + x + '^2';
});

/* which terms are like terms */
def('li1', ['group>combine|expr', 'combine|expr'], function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 9), b = r.int(2, 9), c = r.int(2, 9), f = r.int(0, 3), ts;
    if (f === 0) ts = [[a, pr[0]], [b, pr[1]], [c, pr[0]]];
    else if (f === 1) ts = [[a, x], [b, ''], [c, x]];
    else if (f === 2) ts = [[a, ''], [b, x], [c, '']];
    else ts = [[a, pr[0]], [c, pr[0]], [b, pr[1]]];
    return sum(ts);
});
def('li2', ['group>combine|expr', 'combine|expr'], function (r) {
    var x = letter(r), pr = pair(r), a = r.int(2, 9), b = r.int(2, 9), c = r.int(2, 9), d = r.int(2, 9), f = r.int(0, 3), ts;
    if (f === 0) ts = [[a, x + '^2'], [b, x], [c, x + '^2']];
    else if (f === 1) ts = [[a, x], [b, x + '^2'], [c, x], [d, x + '^2']];
    else if (f === 2) ts = [[a, pr[0] + pr[1]], [b, pr[0]], [c, pr[0] + pr[1]]];
    else ts = [[a, x + '^2'], [b, x], [c, ''], [d, x]];
    return sum(ts);
});

/* a term keeps the sign in front of it */
def('ks1', ['group>combine|expr'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(1, 12), c = r.int(1, 12), f = r.int(0, 2);
    if (f === 0) return sum([[b, ''], [-a, x], [c, '']]);
    if (f === 1) return sum([[a + 1, x], [-b, ''], [-r.int(2, a), x]]);
    return b !== c ? sum([[-b, ''], [a, x], [c, '']]) : null;
});
def('ks2', ['group>combine|expr'], function (r) {
    var x = letter(r), a = nz(r, -9, 9), b = nz(r, -12, 12), c = nz(r, -9, 9), d = nz(r, -12, 12), f = r.int(0, 1);
    if (a == null || b == null || c == null || d == null) return null;
    if (f === 0 ? (b > 0 && c > 0) : (a > 0 && b > 0 && c > 0 && d > 0)) return null;      /* a term with a minus sign has to move */
    if (Math.abs(a) === 1 || Math.abs(c) === 1) return null;
    return f === 0 ? sum([[a, x], [b, ''], [c, x], [d, '']]) : sum([[b, ''], [a, x], [d, ''], [c, x]]);
});

/* combining like terms */
def('cl1', ['group>combine|expr'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(1, 12), c = r.int(2, 9), d = r.int(1, 12);
    return flip(r) ? sum([[a, x], [b, ''], [c, x], [d, '']]) : sum([[b, ''], [a, x], [d, ''], [c, x]]);
});
def('cl2', ['group>combine|expr'], function (r) {
    var x = letter(r), pr = pair(r), a = nz(r, -9, 9), b = nz(r, -12, 12), c = nz(r, -9, 9), d = nz(r, -12, 12), two = flip(r);
    if (a == null || b == null || c == null || d == null) return null;
    if (a > 0 && b > 0 && c > 0 && d > 0) return null;
    return two ? sum([[a, pr[0]], [b, pr[1]], [c, pr[0]], [d, pr[1]]]) : sum([[a, x], [b, ''], [c, x], [d, '']]);
});
def('cl3', ['group>combine|expr'], function (r) {
    var x = letter(r), pr = pair(r), cs = [], i, f = r.int(0, 1), ks, ts;
    for (i = 0; i < 6; i++) { cs.push(nz(r, -9, 9)); if (cs[i] == null) return null; }
    ks = f === 0 ? [x + '^2', x, ''] : [pr[0], pr[1], ''];
    ts = [[cs[0], ks[0]], [cs[1], ks[1]], [cs[2], ks[2]], [cs[3], ks[0]], [cs[4], ks[1]]];
    if (flip(r)) ts.push([cs[5], ks[2]]);
    return sum(flip(r) ? ts : [ts[1], ts[0], ts[2], ts[4], ts[3]].concat(ts.slice(5)));
});

/* a number times one term */
def('mt1', ['mul|expr'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(2, 9), f = r.int(0, 2);
    if (f === 0) return a + ' * ' + b + x;
    if (f === 1) return a + '(' + b + x + ')';
    return a + ' * ' + b + x + '^2';
});
def('mt2', ['mul|expr'], function (r) {
    var x = letter(r), a = r.int(2, 9), b = r.int(2, 9), f = r.int(0, 5);
    if (f === 0) return '-' + a + ' * ' + b + x;
    if (f === 1) return a + '(-' + b + x + ')';
    if (f === 2) return '-(-' + b + x + ')';
    if (f === 3) return '-' + a + '(-' + b + x + ')';
    if (f === 4) return a + ' * (-' + b + x + ')';
    return '-' + a + '(' + b + x + ')';
});

/* distributing a positive number */
def('dp1', ['dist|expr'], function (r) {
    var x = letter(r), k = r.int(2, 9), a = r.int(2, 6), c = r.int(1, 9), f = r.int(0, 2);
    if (f === 0) return paren(k, [[1, x], [c, '']]);
    if (f === 1) return paren(k, [[a, x], [c, '']]);
    return paren(k, [[c, ''], [a, x]]);
});
def('dp2', ['dist|expr'], function (r) {
    var x = letter(r), k = r.int(2, 9), a = r.int(1, 6), c = r.int(1, 9), f = r.int(0, 2);
    if (f === 0) return paren(k, [[a, x], [-c, '']]);
    if (f === 1) return paren(k, [[c, ''], [-a, x]]);
    return paren(k, [[-a, x], [c, '']]);
});
def('dp3', ['dist|expr'], function (r) {
    var x = letter(r), pr = pair(r), k = r.int(2, 7), a = nz(r, -6, 6), b = nz(r, -6, 6), c = nz(r, -9, 9), f = r.int(0, 1);
    if (a == null || b == null || c == null) return null;
    return f === 0 ? paren(k, [[Math.abs(a), x + '^2'], [b, x], [c, '']]) : paren(k, [[Math.abs(a), pr[0]], [b, pr[1]]].concat(flip(r) ? [[c, '']] : []));
});

/* distributing a negative number */
def('dn1', ['dist|expr'], function (r) {
    var x = letter(r), k = -r.int(2, 9), a = r.int(1, 6), c = r.int(1, 9);
    return paren(k, [[a, x], [c, '']]);
});
def('dn2', ['dist|expr'], function (r) {
    var x = letter(r), k = -r.int(2, 9), a = r.int(1, 6), c = r.int(1, 9), f = r.int(0, 2);
    if (f === 0) return paren(k, [[a, x], [-c, '']]);
    if (f === 1) return paren(k, [[-a, x], [c, '']]);
    return paren(k, [[c, ''], [-a, x]]);
});
def('dn3', ['dist|expr'], function (r) {
    var x = letter(r), pr = pair(r), k = -r.int(2, 7), a = nz(r, -6, 6), b = nz(r, -6, 6), c = nz(r, -9, 9), f = r.int(0, 2);
    if (a == null || b == null || c == null) return null;
    if (f === 0) return paren(k, [[Math.abs(a), x + '^2'], [b, x], [c, '']]);
    if (f === 1) return paren(k, [[a, pr[0]], [b, pr[1]]].concat(flip(r) ? [[c, '']] : []));
    return paren(k, [[-Math.abs(a), x], [-Math.abs(c), '']]);
});

/* a minus sign in front of parentheses */
def('mb1', ['dist|expr'], function (r) {
    var x = letter(r), a = r.int(1, 9), c = r.int(1, 12), f = r.int(0, 3);
    if (f === 0) return paren(-1, [[a, x], [c, '']]);
    if (f === 1) return paren(-1, [[a, x], [-c, '']]);
    if (f === 2) return paren(-1, [[-a, x], [c, '']]);
    return paren(-1, [[c, ''], [-a, x]]);
});
def('mb2', ['dist>group>combine|expr', 'dist>combine|expr'], function (r) {
    var x = letter(r), a = r.int(1, 6), b = r.int(2, 9), c = r.int(1, 12), d = r.int(1, 12), f = r.int(0, 3);
    if (f === 0) return chain([String(d), paren(-1, [[a, x], [-c, '']])]);
    if (f === 1) return chain([String(d), paren(-1, [[a, x], [c, '']])]);
    if (f === 2) return chain([(a + b) + x, paren(-1, [[a, x], [c, '']])]);
    return chain([b + x, paren(-1, [[a, x], [-c, '']])]);
});
def('mb3', /^dist(>group)?(>combine)?\|expr$/, function (r) {
    var x = letter(r), a = r.int(1, 6), b = r.int(2, 9), c = r.int(1, 12), d = r.int(1, 12), f = r.int(0, 3);
    if (f === 0) return paren(-1, [[a, x + '^2'], [-b, x], [flip(r) ? c : -c, '']]);
    if (f === 1) return chain([b + x, paren(-1, [[c, ''], [-a, x]])]);
    if (f === 2) return chain([String(d), paren(-1, [[c, ''], [-a, x]]), b + x]);
    return chain([paren(-1, [[a, x], [-c, '']]), String(d)]);
});

/* distribute, then combine */
def('dc1', ['dist>combine|expr', 'dist>group>combine|expr'], function (r) {
    var x = letter(r), k = r.int(2, 6), a = r.int(1, 5), c = r.int(1, 9), d = r.int(2, 9), f = r.int(0, 3);
    if (f === 0) return chain([paren(k, [[a, x], [c, '']]), d + x]);
    if (f === 1) return chain([paren(k, [[a, x], [c, '']]), String(d)]);
    if (f === 2) return k * c !== d ? chain([paren(k, [[a, x], [-c, '']]), String(d)]) : null;
    return k * a !== d ? chain([paren(k, [[a, x], [c, '']]), term(-d, x)]) : null;
});
def('dc2', ['dist>group>combine|expr', 'dist>combine|expr'], function (r) {
    var x = letter(r), k = r.int(2, 6), a = r.int(1, 5), c = r.int(1, 9), d = r.int(2, 12), f = r.int(0, 3);
    if (f === 0) return k * c !== d ? chain([String(d), paren(k, [[a, x], [-c, '']])]) : null;
    if (f === 1) return chain([d + x, paren(k, [[a, x], [-c, '']])]);
    if (f === 2) return k * c !== d ? chain([String(d), paren(-k, [[a, x], [c, '']])]) : null;
    return k * a !== d ? chain([d + x, paren(-k, [[a, x], [-c, '']])]) : null;
});
def('dc3', /^dist>dist(>group)?>combine\|expr$/, function (r) {
    var x = letter(r), k = r.int(2, 5), j = r.int(2, 5), a = r.int(1, 4), b = r.int(1, 4), c = r.int(1, 9), d = r.int(1, 9), f = r.int(0, 3), s = flip(r) ? 1 : -1;
    if (f === 0) return chain([paren(k, [[a, x], [c, '']]), paren(j, [[b, x], [-d, '']])]);
    if (f === 1) return chain([paren(k, [[a, x], [s * c, '']]), paren(-j, [[b, x], [-d, '']])]);
    if (f === 2) return chain([paren(k, [[a, x], [-c, '']]), paren(-1, [[b, x], [s * d, '']])]);
    return chain([paren(-1, [[a, x], [-c, '']]), paren(j, [[b, x], [s * d, '']])]);
});

/* ---------- making a fresh problem ---------- */
function bounded(res, limit) {
    var ok = true;
    function look(ps) { ps.forEach(function (p) { var v = p.val; if (v == null) return; if (Math.abs(typeof v === 'number' ? v : v.c) > limit) ok = false; }); }
    look(res.start.L); if (res.start.R) look(res.start.R);
    res.steps.forEach(function (s) { look(s.res.L); if (s.work) look(s.work.L); });
    return ok;
}
/* every kind of term that is there before the like terms are combined is still there after */
function keepsKinds(res) {
    var before = res.start.L, kinds = {}, i;
    for (i = 0; i < res.steps.length; i++) { if (res.steps[i].type === 'combine') break; before = res.steps[i].res.L; }
    before.forEach(function (p) { if (p.val && p.val.mono != null) kinds[p.val.mono] = true; });
    return Object.keys(kinds).length === Object.keys(res.concl.value).length;
}
function accept(name, src) {
    var pat = P[name], prob, res;
    if (!pat) return false;
    try { prob = L.make(src); res = L.solve(prob); } catch (e) { return false; }
    var shape = res.steps.map(function (s) { return s.type; }).join('>') + '|' + res.concl.kind;
    if (pat.shapes instanceof RegExp ? !pat.shapes.test(shape) : pat.shapes.indexOf(shape) === -1) return false;
    if (!bounded(res, pat.limit)) return false;
    if (res.concl.kind === 'expr') return keepsKinds(res);
    return pat.zero || res.concl.value.n !== 0;
}
function fresh(name, rng) {
    var pat = P[name];
    if (!pat) throw new Error('no pattern named ' + name);
    for (var i = 0; i < 4000; i++) {
        var src = pat.fn(rng);
        if (src && accept(name, src)) return src;
    }
    throw new Error('pattern ' + name + ' could not make a problem');
}
AF.exprGen = { patterns: P, fresh: fresh, accept: accept };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
