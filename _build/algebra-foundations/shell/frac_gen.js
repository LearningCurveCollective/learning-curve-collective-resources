/* Algebra Foundations: problem patterns for fraction operations (Sheet 2).
   Each pattern makes fresh problems of one kind (the same moves, in the same order or one of a few orders)
   with clean numbers.  AF.fracGen.fresh(name, rng) gives the text form of a new problem; the page uses it
   for More Practice and for "Try a similar one", and the checker runs every pattern thousands of times.
   The first two letters of a pattern's name say which skill it practices (see PATTERN_SKILL in the sheet). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./frac.js'); }
var L = AF.frac, gcd = AF.gcd;

/* ---------- writing the text form ---------- */
function cop(a, b) { return gcd(a, b) === 1; }
function fr(q) { return q[0] + '/' + q[1]; }
function ng(q) { return '(-' + q[0] + '/' + q[1] + ')'; }                     /* a negative fraction that follows an operation */
function low(r, dlo, dhi) {                                                   /* a proper fraction in simplest form */
    var d = r.int(dlo, dhi), n = r.int(1, d - 1);
    return cop(n, d) ? [n, d] : null;
}
function any(r, dlo, dhi) {                                                   /* a fraction in simplest form that may be larger than 1 */
    var d = r.int(dlo, dhi), n = r.int(1, d + 4);
    return n !== d && cop(n, d) ? [n, d] : null;
}
function two(r, dlo, dhi, make) {                                             /* two fractions with different denominators */
    var a = (make || low)(r, dlo, dhi), b = (make || low)(r, dlo, dhi);
    return a && b && a[1] !== b[1] ? [a, b] : null;
}
function flipCoin(r) { return r.int(0, 1) === 1; }

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need, as a list or as a pattern to match. */
var P = {};
function def(name, shapes, fn, opt) { P[name] = { name: name, shapes: shapes, fn: fn, limit: (opt && opt.limit) || 150 }; }

/* equal fractions with a missing numerator */
function fillUp(r) { var q = low(r, 2, 10); return q && q[0] + '/' + q[1] + ' = ?/' + q[1] * r.int(2, 6); }
def('eq1', ['scale|one'], fillUp);
def('eq2', ['scale|one'], function (r) { var q = low(r, 2, 10), k = r.int(2, 6); return q && q[0] * k + '/' + q[1] * k + ' = ?/' + q[1]; });

/* the greatest common factor */
def('gc1', ['list>list>pick|one'], function (r) {
    var g = r.int(2, 9), p = r.int(1, 5), q = r.int(p + 1, 7);
    if (!cop(p, q) || g * q > 60) return null;
    return flipCoin(r) ? 'gcf(' + g * p + ', ' + g * q + ')' : 'gcf(' + g * q + ', ' + g * p + ')';
});

/* simplifying */
function reducible(r, gs, dhi, make) { var q = (make || low)(r, 2, dhi), g = r.pick(gs); return q && q[1] * g <= 96 ? [q[0] * g, q[1] * g] : null; }
def('sm1', ['simp|one'], function (r) { var q = reducible(r, [2, 3, 5], 9); return q && fr(q); });
def('sm2', ['simp|one'], function (r) { var q = reducible(r, [4, 6, 7, 8, 9, 10, 12], 9); return q && fr(q); });
def('sm3', ['simp|one'], function (r) {                                       /* larger than 1, or a whole number */
    var g = r.int(2, 9), d = r.int(2, 8), n = flipCoin(r) ? d * r.int(2, 6) : r.int(d + 1, 3 * d);
    return (n % d === 0 || cop(n, d)) && n * g <= 96 ? n * g + '/' + d * g : null;
});

/* reciprocals */
def('rc1', ['flip|one'], function (r) { var q = any(r, 2, 12); return q && q[0] > 1 ? 'rec(' + fr(q) + ')' : null; });
def('rc2', ['over1>flip|one', 'flip|one'], function (r) { var k = r.int(2, 12); return flipCoin(r) ? 'rec(' + k + ')' : 'rec(1/' + k + ')'; });

/* multiplying */
function product(r) { var a = low(r, 2, 9), b = low(r, 2, 9); return a && b && fr(a) + ' * ' + fr(b); }      /* the denominators may be the same */
def('mu1', ['mul|one'], product);
def('mu2', ['mul>simp|one'], function (r) {
    var a = low(r, 2, 9), b = any(r, 2, 9);
    return a && b ? (flipCoin(r) ? fr(a) + ' * ' + fr(b) : fr(b) + ' * ' + fr(a)) : null;
});
function ofNumber(r) { var q = low(r, 2, 9), k = r.int(2, 12); return q && (flipCoin(r) ? k + ' * ' + fr(q) : fr(q) + ' * ' + k); }
def('fn1', ['over1>mul>simp|one'], function (r) {                             /* the result is a whole number */
    var q = low(r, 2, 9), k = q && q[1] * r.int(1, 5);
    return q && k <= 40 ? (flipCoin(r) ? fr(q) + ' * ' + k : k + ' * ' + fr(q)) : null;
});
def('fn2', ['over1>mul|one', 'over1>mul>simp|one'], function (r) {            /* the result is a fraction */
    var src = ofNumber(r);
    return src && L.solve(L.make(src)).concl.value.d !== 1 ? src : null;
});

/* dividing */
function quotient(r) { var a = low(r, 2, 9), b = any(r, 2, 9); return a && b && fr(a) + ' : ' + fr(b); }
def('dv1', ['flip>mul|one'], quotient);
def('dv2', ['flip>mul>simp|one'], quotient);
def('dw1', ['over1>flip>mul|one', 'over1>flip>mul>simp|one'], function (r) { var q = any(r, 2, 9); return q && fr(q) + ' : ' + r.int(2, 9); });
def('dw2', ['over1>flip>mul|one', 'over1>flip>mul>simp|one'], function (r) { var q = low(r, 2, 9); return q && r.int(2, 12) + ' : ' + fr(q); });
def('md1', /^(mul|flip|simp)(>(mul|flip|simp)){2,4}\|one$/, function (r) {      /* three fractions, multiplied and divided from the left */
    var a = low(r, 2, 6), b = low(r, 2, 6), c = low(r, 2, 6);
    return a && b && c ? fr(a) + (flipCoin(r) ? ' * ' : ' : ') + fr(b) + (flipCoin(r) ? ' * ' : ' : ') + fr(c) : null;
});

/* the least common multiple */
def('lc1', ['list>pick|one'], function (r) { var a = r.int(2, 8), b = a * r.int(2, 4); return b <= 24 ? (flipCoin(r) ? 'lcm(' + a + ', ' + b + ')' : 'lcm(' + b + ', ' + a + ')') : null; });
def('lc2', ['list>pick|one'], function (r) {
    var a = r.int(2, 12), b = r.int(2, 12);
    return a !== b && a % b !== 0 && b % a !== 0 && AF.lcm(a, b) <= 60 ? 'lcm(' + a + ', ' + b + ')' : null;
});

/* adding and subtracting with the same denominator */
function same(r, o) {
    var d = r.int(3, 12), a = r.int(1, d - 1), b = r.int(1, d - 1);
    if (o === '-' && a <= b) return null;
    return a + '/' + d + ' ' + o + ' ' + b + '/' + d;
}
def('as1', ['add|one'], function (r) { return same(r, '+'); });
def('as2', ['add>simp|one'], function (r) { return same(r, '+'); });
def('as3', ['sub|one', 'sub>simp|one'], function (r) { return same(r, '-'); });

/* rewriting a fraction with a given denominator, on the way to a common denominator */
def('cf1', ['scale|one'], fillUp);

/* adding and subtracting with different denominators */
function plus(r, o, kind) {
    var t = two(r, 2, 12), a, b, g;
    if (!t) return null;
    a = t[0]; b = t[1]; g = gcd(a[1], b[1]);
    if (kind === 'multiple' ? (a[1] % b[1] !== 0 && b[1] % a[1] !== 0) : kind === 'coprime' ? g !== 1 : (g === 1 || a[1] % b[1] === 0 || b[1] % a[1] === 0)) return null;
    if (AF.lcm(a[1], b[1]) > 60) return null;
    if (o === '-' && a[0] * b[1] <= b[0] * a[1]) return null;                  /* a plain subtraction: the first fraction is the larger one */
    return fr(a) + ' ' + o + ' ' + fr(b);
}
var SUM = ['lcd>add|one', 'lcd>add>simp|one'], DIFF = ['lcd>sub|one', 'lcd>sub>simp|one'];
def('ad1', SUM, function (r) { return plus(r, '+', 'multiple'); });
def('ad2', SUM, function (r) { return plus(r, '+', 'coprime'); });
def('ad3', SUM, function (r) { return plus(r, '+', 'shared'); });
def('ad4', DIFF, function (r) { return plus(r, '-', 'multiple'); });
def('ad5', DIFF, function (r) { return plus(r, '-', flipCoin(r) ? 'coprime' : 'shared'); });

/* a whole number and a fraction */
def('wf1', ['over1>lcd>add|one'], function (r) { var q = low(r, 2, 9), k = r.int(1, 6); return q && (flipCoin(r) ? k + ' + ' + fr(q) : fr(q) + ' + ' + k); });
def('wf2', ['over1>lcd>sub|one'], function (r) { var q = low(r, 2, 9); return q && r.int(1, 5) + ' - ' + fr(q); });

/* where the negative sign of a fraction sits */
def('ns1', ['sign|one'], function (r) { var q = any(r, 2, 12); return q && (flipCoin(r) ? q[0] + '/(-' + q[1] + ')' : '(-' + q[0] + ')/(-' + q[1] + ')'); });
def('ns2', ['simp|one', 'sign>simp|one'], function (r) {
    var q = reducible(r, [2, 3, 4, 5, 6], 9, any), f = r.int(0, 3);
    if (!q || q[0] > 60) return null;
    return f === 0 ? '-' + fr(q) : f === 1 ? '(-' + q[0] + ')/' + q[1] : f === 2 ? q[0] + '/(-' + q[1] + ')' : '(-' + q[0] + ')/(-' + q[1] + ')';
});

/* negative fractions in the four operations */
function signed(a, b, o, f) {                                                 /* f: which of the two is negative (0 the first, 1 the second, 2 both) */
    return (f !== 1 ? '-' : '') + fr(a) + ' ' + o + ' ' + (f !== 0 ? ng(b) : fr(b));
}
def('nf1', ['mul|one', 'mul>simp|one'], function (r) { var t = two(r, 2, 9); return t && signed(t[0], t[1], '*', r.int(0, 2)); });
def('nf2', ['flip>mul|one', 'flip>mul>simp|one'], function (r) { var a = low(r, 2, 9), b = any(r, 2, 9); return a && b && signed(a, b, ':', r.int(0, 2)); });
def('nf3', /^(opp>)?(add|sub)(>simp)?\|one$/, function (r) {
    var d = r.int(3, 12), a = [r.int(1, d - 1), d], b = [r.int(1, d - 1), d], f = r.int(0, 3);
    return f === 3 ? (a[0] < b[0] ? fr(a) + ' - ' + fr(b) : null) : signed(a, b, r.pick(['+', '-']), f);
});
def('nf4', /^(opp>)?lcd>(add|sub)(>simp)?\|one$/, function (r) {
    var t = two(r, 2, 12), f = r.int(0, 3);
    if (!t || AF.lcm(t[0][1], t[1][1]) > 60) return null;
    return f === 3 ? (t[0][0] * t[1][1] < t[1][0] * t[0][1] ? fr(t[0]) + ' - ' + fr(t[1]) : null) : signed(t[0], t[1], r.pick(['+', '-']), f);
});
def('nf5', /^over1>[a-z0-9>]+\|one$/, function (r) {                          /* a whole number and a fraction, one of them negative */
    var q = low(r, 2, 9), k = r.int(1, 6), f = r.int(0, 4);
    if (!q) return null;
    return f === 0 ? -k + ' * ' + fr(q) : f === 1 ? k + ' * ' + ng(q) : f === 2 ? fr(q) + ' - ' + (k + 1) : f === 3 ? -k + ' + ' + fr(q) : (k + 1) + ' : ' + ng(q);
}, { limit: 120 });
def('nf6', /^[a-z0-9]+(>[a-z0-9]+){3,6}\|one$/, function (r) {                  /* three numbers: a product first, then a sum */
    var a = low(r, 2, 6), b = low(r, 2, 6), c = low(r, 2, 8), f = r.int(0, 2), o = r.pick(['+', '-']);
    if (!a || !b || !c) return null;
    return f === 0 ? '-' + fr(a) + ' * ' + fr(b) + ' ' + o + ' ' + fr(c) : f === 1 ? fr(c) + ' ' + o + ' ' + fr(a) + ' * ' + ng(b) : fr(a) + ' * ' + ng(b) + ' ' + o + ' ' + fr(c);
}, { limit: 120 });

/* ---------- making a fresh problem ---------- */
function bounded(res, limit) {
    var ok = true;
    function look(ps) { ps.forEach(function (p) { if (p.val != null && Math.abs(p.val) > limit) ok = false; }); }
    look(res.start.L);
    res.steps.forEach(function (s) { look(s.res.L); if (s.work) look(s.work.L); });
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
    for (var i = 0; i < 4000; i++) {
        var src = pat.fn(rng);
        if (src && accept(name, src)) return src;
    }
    throw new Error('pattern ' + name + ' could not make a problem');
}
AF.fracGen = { patterns: P, fresh: fresh, accept: accept };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
