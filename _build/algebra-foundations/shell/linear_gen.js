/* Algebra Foundations: problem patterns for linear equations.
   Each pattern makes fresh problems of one shape (the same moves, in the same order) with clean numbers.
   AF.linearGen.fresh(name, rng) gives the text form of a new problem; the page uses it for More Practice
   and for "Try a similar one", and the checker runs every pattern thousands of times. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./linear.js'); }
var L = AF.linear, F = AF.F;

/* ---------- writing the text form ---------- */
function tm(c, v) { var a = Math.abs(c); return v ? (a === 1 ? v : a + v) : String(a); }
function lt(c, v) { return { s: c < 0 ? -1 : 1, text: tm(c, v) }; }
function side(parts) {
    return parts.map(function (p, i) { return (i === 0 ? (p.s < 0 ? '-' : '') : (p.s < 0 ? ' - ' : ' + ')) + p.text; }).join('');
}
function lin(a, b, v) { return side([lt(a, v), lt(b, '')]); }                     /* ax + b */
function grp(m, a, b, v) { var am = Math.abs(m); return { s: m < 0 ? -1 : 1, text: (am === 1 ? '' : am) + '(' + lin(a, b, v) + ')' }; }   /* m(ax + b) */
function frg(s, a, b, d, v) { return { s: s, text: '(' + lin(a, b, v) + ')/' + d }; }  /* (ax + b)/d */
function ov(c, d, v) { return { s: c < 0 ? -1 : 1, text: tm(c, v) + '/' + d }; }       /* cx/d */
function fr(n, d) { return { s: n < 0 ? -1 : 1, text: Math.abs(n) + '/' + d }; }       /* n/d */
function dec(n, dp, v) {                                                           /* n is the value times 10^dp; a closing zero is dropped (0.50 is written 0.5) */
    while (dp > 1 && n % 10 === 0) { n = n / 10; dp--; }
    var a = Math.abs(n), s = String(a);
    while (s.length <= dp) s = '0' + s;
    return { s: n < 0 ? -1 : 1, text: s.slice(0, s.length - dp) + '.' + s.slice(s.length - dp) + (v || '') };
}
function eq(l, r) { return side(l) + ' = ' + side(r); }
function gcd(a, b) { return AF.gcd(a, b); }

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need.  ans: int, frac, zero, none or all. */
var VARS = ['x', 'x', 'x', 'x', 'x', 'n', 't', 'y', 'a', 'm', 'k', 'p', 'w'];
var P = {};
function def(name, shapes, ans, fn) { P[name] = { name: name, shapes: shapes, ans: ans, fn: fn }; }
function nz(r, lo, hi) { var n = 0; while (n === 0) n = r.int(lo, hi); return n; }

/* two-step equations (the check at the start of the sheet) */
def('ts1', ['const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = nz(r, -9, 9), b = nz(r, -12, 12); return eq([lt(a, v), lt(b, '')], [lt(a * x + b, '')]); });

/* variables on both sides */
def('vb0', ['var|one'], 'int', function (r, v) { var c = r.int(1, 8), d = nz(r, -15, 15); return eq([lt(c + 1, v)], [lt(c, v), lt(d, '')]); });
def('vb1', ['var>div|one'], 'int', function (r, v) { var c = r.int(1, 6), a = c + r.int(2, 6), x = r.int(1, 9); return eq([lt(a, v)], [lt(c, v), lt((a - c) * x, '')]); });
def('vb2', ['var>const>div|one'], 'int', function (r, v) { var c = r.int(1, 6), a = c + r.int(2, 6), x = r.int(1, 9), b = r.int(1, 15); return eq([lt(a, v), lt(b, '')], [lt(c, v), lt((a - c) * x + b, '')]); });
def('vb3', ['var>const>div|one'], 'int', function (r, v) {
    var c = r.int(1, 6), a = c + r.int(2, 6), x = nz(r, -9, 9), b = nz(r, -15, 15), d = (a - c) * x + b;
    if ((b > 0 && d > 0) || Math.abs(d) > 40) return null;     /* at least one subtraction on the page */
    return eq([lt(a, v), lt(b, '')], [lt(c, v), lt(d, '')]);
});
def('vb4', ['var>const>div>flip|one'], 'int', function (r, v) { var a = r.int(1, 6), c = a + r.int(2, 6), x = nz(r, -9, 9), d = nz(r, -15, 15); return eq([lt(a, v), lt((c - a) * x + d, '')], [lt(c, v), lt(d, '')]); });
def('vb5', ['var>const>div|one', 'var>const>div>flip|one'], 'int', function (r, v) {
    var a = nz(r, -7, 7), c = nz(r, -7, 7), x = nz(r, -9, 9), b = nz(r, -15, 15), d = (a - c) * x + b;
    if (a > 0 && c > 0) return null;                    /* a negative coefficient somewhere */
    if (r.int(0, 1)) return eq([lt(b, ''), lt(a, v)], [lt(c, v), lt(d, '')]);
    return eq([lt(a, v), lt(b, '')], [lt(d, ''), lt(c, v)]);
});
def('vb6', ['combine>var>const>div|one'], 'int', function (r, v) {
    var a = r.int(2, 6), e = nz(r, -4, 5), c = r.int(1, 5), x = nz(r, -9, 9), b = nz(r, -12, 12);
    if (a + e <= c + 1) return null;
    return eq([lt(a, v), lt(b, ''), lt(e, v)], [lt(c, v), lt((a + e - c) * x + b, '')]);
});
def('vb7', ['combine>var>const>div|one', 'combine>var>const>div>flip|one'], 'int', function (r, v) {
    var a = r.int(2, 7), e = nz(r, -4, 4), c = nz(r, -5, 6), x = nz(r, -9, 9), b = nz(r, -12, 12), f = nz(r, -9, 9);
    var d = (a + e - c) * x + b - f;
    return eq([lt(a, v), lt(b, ''), lt(e, v)], [lt(d, ''), lt(c, v), lt(f, '')]);
});
def('vb8', ['var>const>div|one', 'var>const>div>flip|one'], 'frac', function (r, v) {
    var c = r.int(1, 5), a = c + r.int(2, 6), b = nz(r, -9, 9), d = nz(r, -12, 12);
    return eq([lt(a, v), lt(b, '')], [lt(c, v), lt(d, '')]);
});

/* distribute first */
def('df1', ['dist>const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), b = r.int(1, 9), x = r.int(1, 9); return eq([grp(a, 1, b, v)], [lt(a * (x + b), '')]); });
def('df2', ['dist>const>div|one'], 'int', function (r, v) { var a = r.int(2, 6), b = r.int(1, 5), c = nz(r, -9, 9), x = nz(r, -8, 8); if (b === 1 && c > 0) return null; return eq([grp(a, b, c, v)], [lt(a * (b * x + c), '')]); });
def('df3', ['dist>combine>const>div|one'], 'int', function (r, v) {
    var a = r.int(2, 6), b = nz(r, -9, 9), c = nz(r, -12, 12), x = nz(r, -9, 9), d = a * (x + b) + c;
    return r.int(0, 1) ? eq([grp(a, 1, b, v), lt(c, '')], [lt(d, '')]) : eq([lt(c, ''), grp(a, 1, b, v)], [lt(d, '')]);
});
def('df4', ['dist>var>const>div|one', 'dist>var>const>div>flip|one'], 'int', function (r, v) {
    var a = r.int(2, 7), b = nz(r, -9, 9), c = r.int(1, 8), x = nz(r, -9, 9); if (Math.abs(a - c) < 2) return null;
    return eq([grp(a, 1, b, v)], [lt(c, v), lt((a - c) * x + a * b, '')]);
});
def('df5', ['dist>const>div|one'], 'int', function (r, v) { var a = r.int(2, 7), b = r.int(1, 9), x = nz(r, -9, 9); if (x === b) return null; return eq([grp(-a, 1, -b, v)], [lt(-a * (x - b), '')]); });
def('df6', ['dist>const>div|one'], 'int', function (r, v) { var a = r.int(1, 4), b = nz(r, -9, 9), x = nz(r, -9, 9); if (a * x + b === 0) return null; return eq([grp(-1, a, b, v)], [lt(-(a * x + b), '')]); });
def('df7', ['dist>combine>const>div|one'], 'int', function (r, v) { var c = r.int(1, 20), a = r.int(2, 6), b = r.int(1, 9), x = nz(r, -9, 9); if (c - a * (x - b) === 0) return null; return eq([lt(c, ''), grp(-a, 1, -b, v)], [lt(c - a * (x - b), '')]); });
def('df8', ['dist>combine>const>div|one'], 'int', function (r, v) { var c = r.int(1, 20), a = r.int(1, 4), b = nz(r, -9, 9), x = nz(r, -9, 9); if (c - (a * x + b) === 0) return null; return eq([lt(c, ''), grp(-1, a, b, v)], [lt(c - (a * x + b), '')]); });
def('df9', ['dist>dist>var>const>div|one', 'dist>dist>var>const>div>flip|one'], 'int', function (r, v) {
    var a = r.int(2, 7), b = nz(r, -8, 8), c = r.int(2, 7), x = nz(r, -9, 9); if (a === c) return null;
    var num = a * (x + b) - c * x; if (num % c !== 0) return null;
    var d = num / c; if (d === 0 || d === b || Math.abs(d) > 12) return null;
    return eq([grp(a, 1, b, v)], [grp(c, 1, d, v)]);
});
def('df10', ['dist>dist>combine>const>div|one'], 'int', function (r, v) {
    var a = r.int(2, 6), b = nz(r, -8, 8), c = r.int(2, 6), d = r.int(1, 8), x = nz(r, -9, 9); if (a - c === 0 || Math.abs(a - c) === 1) return null;
    return eq([grp(a, 1, b, v), grp(-c, 1, -d, v)], [lt(a * (x + b) - c * (x - d), '')]);
});

/* clear fractions */
def('cf1', ['clear>const|one'], 'int', function (r, v) { var a = r.int(2, 6), b = nz(r, -9, 9), q = nz(r, -8, 8); return eq([ov(1, a, v), lt(b, '')], [lt(q + b, '')]); });
def('cf2', ['clear>div|one'], 'int', function (r, v) { var b = r.int(3, 7), a = r.int(2, b - 1); if (gcd(a, b) !== 1) return null; var q = nz(r, -6, 6); return eq([ov(a, b, v)], [lt(a * q, '')]); });
def('cf3', ['clear>const|one'], 'int', function (r, v) { var b = r.int(2, 6), a = nz(r, -9, 9), c = nz(r, -8, 8); return eq([frg(1, 1, a, b, v)], [lt(c, '')]); });
def('cf4', ['clear>combine>div|one'], 'int', function (r, v) {
    var a = r.int(2, 6), b = r.int(2, 8); if (a === b) return null; var l = AF.lcm(a, b), s = r.int(0, 1) ? 1 : -1;
    var co = l / a + s * (l / b); if (co === 0 || Math.abs(co) === 1) return null;
    var q = nz(r, -4, 4); if (Math.abs(q * l) > 40) return null;                    /* the answer is q times the LCD */
    return eq([ov(1, a, v), ov(s, b, v)], [lt(co * q, '')]);
});
def('cf5', ['clear>const>div|one'], 'int', function (r, v) {
    var b = r.int(2, 5), a = r.int(2, b + 2); if (gcd(a, b) !== 1) return null; var q = nz(r, -5, 5), c = nz(r, -9, 9);       /* the answer is b times q */
    return eq([ov(a, b, v), lt(c, '')], [lt(a * q + c, '')]);
});
def('cf6', ['clear>var>const|one', 'clear>var>const>div|one', 'clear>var>const>flip|one', 'clear>var>const>div>flip|one'], 'int', function (r, v) {
    var b = r.int(2, 4), d = r.int(2, 6); if (b === d) return null; var a = r.int(1, b + 1), c = r.int(1, d + 1);
    if (gcd(a, b) !== 1 || gcd(c, d) !== 1) return null;
    var l = AF.lcm(b, d), x = l * nz(r, -3, 3), e = nz(r, -9, 9), f = (a * x) / b + e - (c * x) / d;
    if (f === 0 || Math.abs(f) > 30 || a * d === c * b) return null;
    return eq([{ s: 1, text: a + '/' + b + ' ' + v }, lt(e, '')], [{ s: 1, text: c + '/' + d + ' ' + v }, lt(f, '')]);
});
def('cf7', ['clear>const>div|one', 'clear>const|one'], 'int', function (r, v) {
    /* x/a + n1/b = n2/d, with the right side in lowest terms */
    var a = r.int(2, 4), b = r.pick([2, 3, 4, 6]), n1 = r.int(1, b - 1), x = nz(r, -9, 9);
    if (gcd(n1, b) !== 1 || x % a === 0) return null;
    var sum = F.add(F(x, a), F(n1, b));
    if (sum.d === 1 || sum.d > 12 || Math.abs(sum.n) > 30 || sum.d === a || sum.d === b) return null;
    return eq([ov(1, a, v), fr(n1, b)], [fr(sum.n, sum.d)]);
});
def('cf8', ['clear>dist>combine>const|one', 'clear>dist>combine>const>div|one'], 'int', function (r, v) {
    var a = r.int(2, 4), c = r.int(2, 5); if (a === c) return null; var l = AF.lcm(a, c), b = r.int(1, 6);
    var p = l / a, q = l / c; if (p - q === 0) return null;
    var x = nz(r, -12, 12), num = p * x - q * (x - b); if (num % l !== 0) return null; var d = num / l; if (d === 0) return null;
    return eq([ov(1, a, v), frg(-1, 1, -b, c, v)], [lt(d, '')]);
});
def('cf9', ['clear>dist>dist>combine>const>div|one'], 'int', function (r, v) {
    var b = r.int(2, 4), d = r.int(2, 6); if (b === d) return null; var l = AF.lcm(b, d), a = nz(r, -5, 5), c = nz(r, -5, 5);
    var p = l / b, q = l / d; if (p === 1 || q === 1) return null;
    var x = nz(r, -9, 9), num = p * (x + a) + q * (x + c); if (num % l !== 0) return null; var e = num / l; if (e === 0) return null;
    return eq([frg(1, 1, a, b, v), frg(1, 1, c, d, v)], [lt(e, '')]);
});

/* proportions */
def('pr1', ['cross>div|one'], 'int', function (r, v) { var c = r.int(2, 6), a = c * r.int(2, 4), b = r.int(1, 9); if (gcd(b, c) !== 1) return null; return r.int(0, 1) ? eq([ov(1, a, v)], [fr(b, c)]) : eq([fr(b, c)], [ov(1, a, v)]); });
def('pr2', ['cross>div>flip|one', 'cross>div|one'], 'int', function (r, v) {
    var b = r.int(2, 9), c = r.int(2, 9), x = r.int(2, 12); if (gcd(b, c) !== 1 || (b * x) % c !== 0) return null; var a = b * x / c; if (a === b || a > 40) return null;
    return r.int(0, 1) ? eq([{ s: 1, text: a + '/' + v }], [fr(b, c)]) : eq([fr(b, c)], [{ s: 1, text: a + '/' + v }]);
});
def('pr3', ['cross>dist>const>div|one'], 'int', function (r, v) {
    var b = r.int(2, 6), d = r.int(2, 6), c = r.int(1, 9), a = nz(r, -8, 8); if (b === d || gcd(c, d) !== 1) return null;
    var num = c * b - d * a; if (num % d !== 0) return null; var x = num / d; if (x === 0 || Math.abs(x) > 12) return null;
    return eq([frg(1, 1, a, b, v)], [fr(c, d)]);
});
def('pr4', ['cross>dist>dist>var>const|one', 'cross>dist>dist>var>const>flip|one', 'cross>dist>dist>var>const>div|one', 'cross>dist>dist>var>const>div>flip|one'], 'int', function (r, v) {
    var b = r.int(2, 5), d = r.int(2, 6), a = nz(r, -8, 8), c = nz(r, -8, 8); if (b === d || a === c) return null;
    var num = b * c - d * a, den = d - b; if (num % den !== 0) return null; var x = num / den; if (x === 0 || Math.abs(x) > 12) return null;
    return eq([frg(1, 1, a, b, v)], [frg(1, 1, c, d, v)]);
});
def('pr5', ['cross>dist>const>div>flip|one'], 'int', function (r, v) {
    var c = r.int(2, 5), d = r.int(2, 6), b = nz(r, -6, 6), x = nz(r, -9, 9); if (gcd(c, d) !== 1 || x + b === 0) return null;
    var num = c * (x + b); if (num % d !== 0) return null; var a = num / d; if (a <= 0 || a > 30 || a === c) return null;
    return eq([{ s: 1, text: a + '/(' + lin(1, b, v) + ')' }], [fr(c, d)]);
});

/* clear decimals */
def('dc1', ['clear>const>div|one'], 'int', function (r, v) { var a = r.int(2, 9), x = r.int(1, 9), b = r.int(1, 30); if (b % 10 === 0 || (a * x + b) % 10 === 0) return null; return eq([dec(a, 1, v), dec(b, 1)], [dec(a * x + b, 1)]); });
def('dc2', ['clear>var>const>div|one'], 'int', function (r, v) {
    var c = r.int(1, 5), a = c + r.int(2, 5), x = nz(r, -9, 9), b = r.int(1, 30), d = (a - c) * x + b; if (b % 10 === 0 || d <= 0 || d % 10 === 0 || a % 10 === 0) return null;
    return eq([dec(a, 1, v), dec(b, 1)], [dec(c, 1, v), dec(d, 1)]);
});
def('dc3', ['clear>dist>const>div|one'], 'int', function (r, v) { var a = r.int(2, 8), b = r.int(1, 9), x = r.int(1, 9); if ((a * (x + b)) % 10 === 0) return null; return eq([{ s: 1, text: '0.' + a + '(' + lin(1, b, v) + ')' }], [dec(a * (x + b), 1)]); });
def('dc4', ['clear>const>div|one'], 'int', function (r, v) {
    /* hundredths: 0.25x + 0.5 = 1.75 */
    var a = r.pick([5, 15, 25, 35, 45, 75, 125]), x = r.int(1, 8), b = r.pick([25, 50, 75, 125, 150, 175, 225]);
    if ((a * x + b) % 100 === 0) return null;
    return eq([dec(a, 2, v), dec(b, 2)], [dec(a * x + b, 2)]);
});

/* no solution, all real numbers, and the look-alikes with one solution */
def('sp1n', ['var|none'], 'none', function (r, v) { var a = r.int(2, 9), b = nz(r, -12, 12), d = nz(r, -12, 12); if (b === d) return null; return eq([lt(a, v), lt(b, '')], [lt(a, v), lt(d, '')]); });
def('sp1a', ['var|all'], 'all', function (r, v) { var a = r.int(2, 9), b = nz(r, -12, 12); return eq([lt(a, v), lt(b, '')], [lt(b, ''), lt(a, v)]); });
def('sp2n', ['dist>var|none'], 'none', function (r, v) { var a = r.int(2, 6), b = nz(r, -8, 8), c = nz(r, -30, 30); if (c === a * b) return null; return eq([grp(a, 1, b, v)], [lt(a, v), lt(c, '')]); });
def('sp2a', ['dist>var|all'], 'all', function (r, v) { var a = r.int(2, 6), b = nz(r, -8, 8); return eq([grp(a, 1, b, v)], [lt(a, v), lt(a * b, '')]); });
def('sp3z', ['var>const>div|one'], 'zero', function (r, v) { var c = r.int(1, 6), a = c + r.int(2, 6), b = nz(r, -12, 12); return eq([lt(a, v), lt(b, '')], [lt(c, v), lt(b, '')]); });
def('sp3y', ['dist>var>const>div|one', 'dist>var>const>div>flip|one'], 'zero', function (r, v) { var a = r.int(2, 6), b = nz(r, -8, 8), c = r.int(1, 8); if (Math.abs(a - c) < 2) return null; return eq([grp(a, 1, b, v)], [lt(c, v), lt(a * b, '')]); });
def('sp4n', ['combine>var|none'], 'none', function (r, v) { var a = r.int(2, 6), e = nz(r, -4, 5), b = nz(r, -12, 12), d = nz(r, -12, 12); if (b === d || a + e < 2) return null; return eq([lt(a, v), lt(b, ''), lt(e, v)], [lt(a + e, v), lt(d, '')]); });
def('sp4a', ['combine>var|all'], 'all', function (r, v) { var a = r.int(2, 6), e = nz(r, -4, 5), b = nz(r, -12, 12), f = nz(r, -9, 9); if (a + e < 2 || b - f === 0) return null; return eq([lt(a, v), lt(b, ''), lt(e, v)], [lt(f, ''), lt(a + e, v), lt(b - f, '')]); });
def('sp5n', ['dist>dist>var|none'], 'none', function (r, v) {
    /* a(kx + b) = c(mx + d) with ak = cm, so the variable terms match, and ab different from cd */
    var a = r.int(2, 4), c = r.int(2, 4), k = r.int(1, 3), b = nz(r, -6, 6), d = nz(r, -9, 9);
    var m = a * k / c; if (m !== Math.floor(m) || a * b === c * d) return null;
    return eq([grp(a, k, b, v)], [grp(c, m, d, v)]);
});
def('sp5a', ['dist>dist>var|all'], 'all', function (r, v) {
    var a = r.int(2, 4), c = r.int(2, 4), k = r.int(1, 3), b = nz(r, -6, 6); if (a === c) return null;
    var m = a * k / c, d = a * b / c; if (m !== Math.floor(m) || d !== Math.floor(d)) return null;
    return eq([grp(a, k, b, v)], [grp(c, m, d, v)]);
});
def('sp6', ['dist>var>const>div|one', 'dist>var>const>div>flip|one'], 'int', function (r, v) {
    var a = r.int(2, 7), b = nz(r, -9, 9), c = r.int(1, 8), x = nz(r, -9, 9); if (Math.abs(a - c) < 2) return null;
    return eq([grp(a, 1, b, v)], [lt(c, v), lt((a - c) * x + a * b, '')]);
});
def('sp7n', ['dist>combine>var|none'], 'none', function (r, v) { var a = r.int(2, 6), b = nz(r, -8, 8), c = nz(r, -9, 9), d = nz(r, -20, 20); if (a * b + c === d) return null; return eq([grp(a, 1, b, v), lt(c, '')], [lt(a, v), lt(d, '')]); });
def('sp7a', ['dist>combine>var|all'], 'all', function (r, v) { var a = r.int(2, 6), b = nz(r, -8, 8), c = nz(r, -9, 9); if (a * b + c === 0) return null; return eq([grp(a, 1, b, v), lt(c, '')], [lt(a, v), lt(a * b + c, '')]); });
def('sp8a', ['clear>var|all'], 'all', function (r, v) { var d = r.int(2, 5), b = nz(r, -6, 6); return eq([ov(1, d, v), lt(b, '')], [frg(1, 1, b * d, d, v)]); });
def('sp8n', ['clear>var|none'], 'none', function (r, v) { var d = r.int(2, 5), b = nz(r, -6, 6), c = nz(r, -20, 20); if (c === b * d) return null; return eq([ov(1, d, v), lt(b, '')], [frg(1, 1, c, d, v)]); });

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
    var shape = res.steps.map(function (s) { return s.type; }).join('>') + '|' + res.concl.kind;
    if (pat.shapes.indexOf(shape) === -1) return false;
    if (!bounded(res, 150)) return false;
    var val = res.concl.value;
    if (pat.ans === 'int') return res.concl.kind === 'one' && val.d === 1 && val.n !== 0 && Math.abs(val.n) <= 40;
    if (pat.ans === 'frac') return res.concl.kind === 'one' && val.d !== 1 && val.d <= 9 && Math.abs(val.n) <= 30;
    if (pat.ans === 'zero') return res.concl.kind === 'one' && val.n === 0;
    return res.concl.kind === pat.ans;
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
AF.linearGen = { patterns: P, fresh: fresh, accept: accept, VARS: VARS };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
