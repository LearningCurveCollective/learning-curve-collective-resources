/* Algebra Foundations: problem patterns for signed numbers and the order of operations (Sheet 1).
   Each pattern makes fresh problems of one kind (the same moves, in the same order or one of a few orders)
   with clean numbers.  AF.signedGen.fresh(name, rng) gives the text form of a new problem; the page uses it
   for More Practice and for "Try a similar one", and the checker runs every pattern thousands of times.
   The first two letters of a pattern's name say which skill it practices (see PATTERN_SKILL in the sheet). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./signed.js'); }
var L = AF.signed;

/* ---------- writing the text form ---------- */
function pn(n) { return n < 0 ? '(' + n + ')' : String(n); }                 /* a number that follows an operation */
function nz(r, lo, hi) { var n = 0; while (n === 0) n = r.int(lo, hi); return n; }
function sg(r) { return r.int(0, 1) ? 1 : -1; }
function chain(first, rest) {                                                 /* first, then [op, number] pairs */
    return String(first) + rest.map(function (p) { return ' ' + p[0] + ' ' + pn(p[1]); }).join('');
}
function product(fs) {                                                        /* (-2)(3)(-4), or 2(3)(-4) when the first is positive */
    return fs.map(function (f, i) { return i === 0 && f > 0 ? String(f) : '(' + f + ')'; }).join('');
}

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need, as a list or as a pattern to match. */
var P = {};
function def(name, shapes, fn, opt) { P[name] = { name: name, shapes: shapes, fn: fn, limit: (opt && opt.limit) || 150, pool: (opt && opt.pool) || null }; }
var AS = '(add|sub|opp>add)';

/* the opposite of a number */
def('op1', ['neg|one'], function (r) { return '-(' + (-r.int(2, 30)) + ')'; });
def('op2', ['neg>add|one'], function (r) { return '-(' + (-r.int(2, 12)) + ') + ' + pn(nz(r, -12, 12)); });

/* adding a positive and a negative, or two negatives */
def('ad1', ['add|one'], function (r) { var a = r.int(1, 15), b = r.int(1, 15); return a === b ? null : -a + ' + ' + b; });
def('ad2', ['add|one'], function (r) { var a = r.int(1, 15), b = r.int(1, 15); return a === b ? null : a + ' + (' + -b + ')'; });
def('ad3', ['add|one'], function (r) { return -r.int(1, 15) + ' + (' + -r.int(1, 15) + ')'; });

/* subtracting by adding the opposite */
def('sb1', ['opp>add|one'], function (r) { var a = r.int(1, 12); return a + ' - ' + (a + r.int(1, 12)); });
def('sb2', ['opp>add|one'], function (r) { return -r.int(1, 12) + ' - ' + r.int(1, 12); });

/* subtracting a negative */
def('sn1', ['opp>add|one'], function (r) { return r.int(1, 12) + ' - (' + -r.int(1, 12) + ')'; });
def('sn2', ['opp>add|one'], function (r) { var a = r.int(1, 12), b = r.int(1, 12); return a === b ? null : -a + ' - (' + -b + ')'; });

/* several in one line */
function line(r, n) {
    var first = nz(r, -12, 12), rest = [], i, negs = first < 0 ? 1 : 0, subs = 0, t, o;
    for (i = 1; i < n; i++) { t = nz(r, -12, 12); o = r.int(0, 1) ? '+' : '-'; if (t < 0) negs++; if (o === '-') subs++; rest.push([o, t]); }
    return negs && subs ? chain(first, rest) : null;
}
def('ch1', /^(add|sub|opp)(>(add|sub|opp)){1,2}\|one$/, function (r) { return line(r, 3); });
def('ch2', /^(add|sub|opp)(>(add|sub|opp)){2,4}\|one$/, function (r) { return line(r, 4); });

/* multiplying and dividing */
def('md1', ['mul|one'], function (r) {
    var a = r.int(2, 12), b = r.int(2, 12), f = r.int(0, 3);
    return f === 0 ? -a + ' * ' + b : f === 1 ? a + ' * (' + -b + ')' : f === 2 ? a + '(' + -b + ')' : '(' + -a + ')(' + b + ')';
});
def('md2', ['mul|one'], function (r) { var a = r.int(2, 12), b = r.int(2, 12); return r.int(0, 1) ? -a + ' * (' + -b + ')' : '(' + -a + ')(' + -b + ')'; });
def('md3', ['quot|one'], function (r) {
    var b = r.int(2, 12), a = b * r.int(2, 12), f = r.int(0, 3);
    return f === 0 ? -a + ' / ' + b : f === 1 ? a + ' / (' + -b + ')' : f === 2 ? 'frac(' + -a + ', ' + b + ')' : 'frac(' + a + ', ' + -b + ')';
});
def('md4', ['quot|one'], function (r) { var b = r.int(2, 12), a = b * r.int(2, 12); return r.int(0, 1) ? -a + ' / (' + -b + ')' : 'frac(' + -a + ', ' + -b + ')'; });

/* the sign of a product of several numbers */
function factors(r, n, hi) {
    var fs = [], i, negs = 0;
    for (i = 0; i < n; i++) { fs.push(sg(r) * r.int(n > 3 ? 1 : 2, hi)); if (fs[i] < 0) negs++; }
    return negs >= 2 ? fs : null;
}
def('sv1', ['mul>mul|one'], function (r) {
    var fs = factors(r, 3, 6);
    if (!fs) return null;
    return r.int(0, 2) ? product(fs) : chain(fs[0], [['*', fs[1]], ['*', fs[2]]]);
});
def('sv2', ['mul>mul>mul|one'], function (r) { var fs = factors(r, 4, 5); return fs ? product(fs) : null; });
def('sv3', ['quot>mul|one', 'mul>quot|one'], function (r) {
    var c = r.int(2, 9), k = r.int(2, 6), b = r.int(2, 6), s1 = sg(r), s2 = sg(r), s3 = sg(r);
    if (s1 + s2 + s3 === 3) return null;
    return r.int(0, 1) ? chain(s1 * c * k, [['/', s2 * c], ['*', s3 * b]]) : chain(s1 * c * k, [['*', s2 * b], ['/', s3 * c]]);
});

/* powers */
var POS = [[2, 3], [2, 4], [2, 5], [2, 6], [3, 2], [3, 3], [3, 4], [4, 2], [4, 3], [5, 2], [5, 3], [6, 2], [7, 2], [8, 2], [9, 2], [10, 2], [10, 3], [11, 2], [12, 2]];
var EVEN = [[2, 2], [3, 2], [4, 2], [5, 2], [6, 2], [7, 2], [8, 2], [9, 2], [10, 2], [11, 2], [12, 2], [20, 2], [2, 4], [3, 4], [1, 4], [1, 2], [2, 6], [10, 4]];
var ODD = [[1, 3], [2, 3], [3, 3], [4, 3], [5, 3], [6, 3], [10, 3], [1, 5], [2, 5], [3, 5]];
var BIG = { limit: 10000 }, FEW = { limit: 10000, pool: 10 };          /* a power may be large; there are ten odd powers to choose from */
def('ex1', ['pow|one'], function (r) { var p = r.pick(POS); return p[0] + '^' + p[1]; }, BIG);
def('nb1', ['pow|one'], function (r) { var p = r.pick(EVEN); return '-' + p[0] + '^' + p[1]; }, BIG);
def('nb2', ['pow|one'], function (r) { var p = r.pick(EVEN); return '(' + -p[0] + ')^' + p[1]; }, BIG);
def('nb3', ['pow|one'], function (r) { var p = r.pick(ODD); return '(' + -p[0] + ')^' + p[1]; }, FEW);
def('nb4', ['pow|one'], function (r) { var p = r.pick(ODD); return '-' + p[0] + '^' + p[1]; }, FEW);
def('nb5', new RegExp('^pow>pow>' + AS + '\\|one$'), function (r) {
    var a = r.int(2, 9), b = r.int(2, 9), f = r.int(0, 4);
    if (a === b) return null;
    return f === 0 ? '-' + a + '^2 + (' + -b + ')^2' : f === 1 ? '(' + -a + ')^2 - ' + b + '^2' : f === 2 ? '(' + -r.int(2, 4) + ')^3 + ' + b + '^2'
        : f === 3 ? '-' + a + '^2 - (' + -b + ')^2' : '(' + -a + ')^2 + (' + -r.int(2, 3) + ')^3';
});
def('nb6', ['pow>mul|one'], function (r) {
    var c = r.int(2, 6), a = r.int(2, 5), f = r.int(0, 3);
    return f === 0 ? c + '(' + -a + ')^2' : f === 1 ? c + ' * (' + -r.int(2, 3) + ')^3' : f === 2 ? '-' + a + '^2 * ' + c : '-' + a + '^2 * (' + -c + ')';
});

/* the order of operations: from left to right */
def('ol1', new RegExp('^(mul|quot)>' + AS + '\\|one$'), function (r) {
    var a = r.int(2, 20), b = r.int(2, 9), c = r.int(2, 9), f = r.int(0, 3);
    return f === 0 ? a + ' + ' + b + ' * ' + c : f === 1 ? a + ' - ' + b + ' * ' + c : f === 2 ? a + ' + ' + b * c + ' / ' + b : a + ' - ' + b * c + ' / ' + c;
});
def('ol2', ['quot>mul|one', 'mul>quot|one', 'sub>add|one'], function (r) {
    var b = r.int(2, 6), q = r.int(2, 8), c = r.int(2, 6), f = r.int(0, 2), x;
    if (f === 0) return b * q + ' / ' + b + ' * ' + c;
    if (f === 1) return b * q + ' * ' + c + ' / ' + b;
    x = r.int(2, 12);
    return (x + r.int(3, 12)) + ' - ' + x + ' + ' + r.int(2, 9);
});
def('ol3', new RegExp('^(mul|quot)>(mul|quot)>' + AS + '\\|one$'), function (r) {
    var a = r.int(2, 9), b = r.int(2, 9), c = r.int(2, 9), d = r.int(2, 9), f = r.int(0, 2);
    return f === 0 ? a + ' * ' + b + ' - ' + c + ' * ' + d : f === 1 ? a * b + ' / ' + a + ' + ' + c + ' * ' + d : a + ' * ' + b + ' - ' + c * d + ' / ' + d;
});

/* powers before the other operations */
def('ow1', new RegExp('^pow>(mul|quot|' + AS + ')\\|one$'), function (r) {
    var a = r.int(2, 9), b = r.int(2, 6), f = r.int(0, 4);
    return f === 0 ? a + ' * ' + b + '^2' : f === 1 ? a + ' + ' + b + '^2' : f === 2 ? a + ' - ' + b + '^2' : f === 3 ? r.int(2, 5) + ' * 2^3' : (b * b * r.int(2, 5)) + ' / ' + b + '^2';
});
def('ow2', new RegExp('^pow>(mul|quot)>' + AS + '\\|one$'), function (r) {
    var a = r.int(2, 30), b = r.int(2, 5), c = r.int(2, 4), f = r.int(0, 2);
    return f === 0 ? a + ' + ' + b + ' * ' + c + '^2' : f === 1 ? a + ' - ' + b + ' * ' + c + '^2' : b + ' * ' + c + '^2 - ' + a;
});

/* parentheses and fraction bars first */
def('og1', new RegExp('^(' + AS + '>){1,2}mul\\|one$'), function (r) {
    var a = r.int(2, 9), b = r.int(1, 9), c = r.int(1, 9), d = r.int(1, 9), f = r.int(0, 3);
    return f === 0 ? a + '(' + b + ' + ' + c + ')' : f === 1 ? a + '(' + b + ' - ' + c + ')' : f === 2 ? '(' + a + ' + ' + b + ')(' + c + ' - ' + d + ')' : '(' + b + ' - ' + c + ') * ' + a;
});
def('og2', new RegExp('^' + AS + '>mul>' + AS + '\\|one$'), function (r) {
    var a = r.int(2, 20), b = r.int(2, 6), c = r.int(1, 9), d = r.int(1, 9), f = r.int(0, 2);
    return f === 0 ? a + ' - ' + b + '(' + c + ' + ' + d + ')' : f === 1 ? a + ' + ' + b + '(' + c + ' - ' + d + ')' : a + ' - ' + b + '(' + c + ' - ' + d + ')';
});
def('og3', new RegExp('^((' + AS + '|mul)>){1,2}quot\\|one$'), function (r) {
    var q = nz(r, -9, 9), c = r.int(2, 9), d = r.int(1, 12), b = r.int(1, 12), f = r.int(0, 2), n;
    if (f === 0) { n = q * c; return 'frac(' + (n - b) + ' + ' + b + ', ' + c + ')'; }
    if (f === 1) { n = Math.abs(q) * (c - d); if (c === d) return null; return 'frac(' + (n + b) + ' - ' + b + ', ' + c + ' - ' + d + ')'; }
    n = r.int(2, 6); return 'frac(' + n + ' * ' + (c + d) + ', ' + c + ' + ' + d + ')';
});
def('og4', new RegExp('^' + AS + '>pow(>' + AS + ')?\\|one$'), function (r) {
    var a = r.int(1, 9), b = r.int(1, 9), c = r.int(2, 20), f = r.int(0, 2);
    if (a === b) return null;
    return f === 0 ? '(' + a + ' - ' + b + ')^2' : f === 1 ? '(' + a + ' + ' + b + ')^2 - ' + c : c + ' - (' + a + ' - ' + b + ')^2';
});

/* every step in one expression */
def('oo1', new RegExp('^pow>mul>mul>' + AS + '\\|one$'), function (r) { return '(' + -r.int(1, 7) + ')^2 - 4(' + r.int(1, 4) + ')(' + nz(r, -6, 6) + ')'; });
def('oo2', new RegExp('^' + AS + '>pow>mul>' + AS + '\\|one$'), function (r) {
    var c = r.int(1, 9), d = r.int(1, 9);
    return c === d ? null : r.int(2, 20) + ' - ' + r.int(2, 5) + '(' + c + ' - ' + d + ')^2';
});
def('oo3', new RegExp('^' + AS + '>pow>mul>add\\|one$'), function (r) {
    var c = r.int(1, 9), d = r.int(1, 9);
    return c === d ? null : '-' + r.int(2, 6) + '^2 + ' + r.int(2, 6) + '(' + c + ' - ' + d + ')';
});
def('oo4', new RegExp('^pow>' + AS + '>(' + AS + '>)?quot\\|one$'), function (r) {
    var b = r.int(2, 6), c = nz(r, -6, 6), q = nz(r, -6, 6), a = q * c + b * b, d;
    if (Math.abs(c) === 1) return null;
    if (r.int(0, 1) && c > 0) { d = r.int(1, 9); return 'frac(' + a + ' - ' + b + '^2, ' + (c + d) + ' - ' + d + ')'; }
    return a > 0 ? 'frac(' + a + ' - ' + b + '^2, ' + c + ')' : null;
});
def('oo5', new RegExp('^' + AS + '>' + AS + '>mul>mul>' + AS + '\\|one$'), function (r) {
    var c = r.int(1, 9), d = r.int(1, 9), e = r.int(1, 9), g = r.int(1, 9);
    if (c === d || e === g) return null;
    return r.int(2, 6) + '(' + c + ' - ' + d + ') - ' + r.int(2, 6) + '(' + e + ' - ' + g + ')';
});
def('oo6', new RegExp('^pow>mul>[a-z>]+\\|one$'), function (r) {
    return r.int(2, 15) + ' + ' + r.int(2, 6) + ' * (' + -r.int(2, 6) + ') - ' + r.int(2, 5) + '^2';
});

/* ---------- making a fresh problem ---------- */
function bounded(res, limit) {
    var ok = true;
    function look(ps) { ps.forEach(function (p) { if (p.val != null && Math.abs(p.val) > limit) ok = false; }); }
    look(res.start.L);
    res.steps.forEach(function (s) { look(s.res.L); });
    return ok;
}
function accept(name, src) {
    var pat = P[name], prob, res;
    if (!pat) return false;
    try { prob = L.make(src); res = L.solve(prob); } catch (e) { return false; }
    var shape = res.steps.map(function (s) { return s.type; }).join('>') + '|' + res.concl.kind;
    if (pat.shapes instanceof RegExp ? !pat.shapes.test(shape) : pat.shapes.indexOf(shape) === -1) return false;
    if (!bounded(res, pat.limit)) return false;
    return res.concl.value.n !== 0;
}
function fresh(name, rng) {
    var pat = P[name];
    if (!pat) throw new Error('no pattern named ' + name);
    for (var i = 0; i < 2000; i++) {
        var src = pat.fn(rng);
        if (src && accept(name, src)) return src;
    }
    throw new Error('pattern ' + name + ' could not make a problem');
}
AF.signedGen = { patterns: P, fresh: fresh, accept: accept };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
