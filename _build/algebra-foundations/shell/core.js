/* Algebra Foundations: shared core.
   Exact fractions, the reader for answers a student types, and answer matching.
   Pure functions with no page access, so the same file runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF = root.AF || {};

/* ---------- exact fractions ---------- */
function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a || 1; }
function lcm(a, b) { return Math.abs(a * b) / gcd(a, b); }
function F(n, d) {
    if (d == null) d = 1;
    if (d === 0) throw new Error('zero denominator');
    if (d < 0) { n = -n; d = -d; }
    var g = gcd(n, d);
    return { n: n / g, d: d / g };
}
F.add = function (a, b) { return F(a.n * b.d + b.n * a.d, a.d * b.d); };
F.sub = function (a, b) { return F(a.n * b.d - b.n * a.d, a.d * b.d); };
F.mul = function (a, b) { return F(a.n * b.n, a.d * b.d); };
F.div = function (a, b) { return F(a.n * b.d, a.d * b.n); };
F.neg = function (a) { return F(-a.n, a.d); };
F.abs = function (a) { return F(Math.abs(a.n), a.d); };
F.eq = function (a, b) { return a.n === b.n && a.d === b.d; };
F.sign = function (a) { return a.n < 0 ? -1 : 1; };
F.isInt = function (a) { return a.d === 1; };
F.num = function (a) { return a.n / a.d; };
F.str = function (a) { return a.d === 1 ? String(a.n) : a.n + '/' + a.d; };
/* LaTeX for a number: an integer, or a fraction with the sign in front */
F.tex = function (a) { return a.d === 1 ? String(a.n) : (a.n < 0 ? '-' : '') + '\\dfrac{' + Math.abs(a.n) + '}{' + a.d + '}'; };
/* true when the decimal form of the fraction ends (denominator has no prime factor but 2 and 5) */
F.ends = function (a) { var d = a.d; while (d % 2 === 0) d /= 2; while (d % 5 === 0) d /= 5; return d === 1; };
AF.F = F; AF.gcd = gcd; AF.lcm = lcm;

/* ---------- reading what a student types ----------
   readLin('3x + 2', 'x') gives { c: 3, k: 2 } as fractions: c times the variable plus k.
   Accepts integers, decimals, fractions (7/3), mixed numbers (2 1/3), a leading "x =",
   and terms such as -x, 2x, x/3, 2x/3, 2/3x and (2/3)x. Gives null when the text is not one of these. */
function clean(s) {
    return String(s == null ? '' : s).replace(/[\u2212\u2013\u2014]/g, '-').replace(/\u00d7/g, '*').replace(/,/g, '').trim();
}
function readLin(raw, v) {
    var s = clean(raw);
    if (s === '') return null;
    v = (v || 'x').toLowerCase();
    s = s.toLowerCase();
    var lead = new RegExp('^' + v + '\\s*=\\s*');
    s = s.replace(lead, '');
    var dec = s.indexOf('.') !== -1;
    var mixed = s.match(/^(-?)\s*(\d+)\s+(\d+)\s*\/\s*(\d+)$/);
    if (mixed) {
        if (+mixed[4] === 0) return null;
        var val = F.add(F(+mixed[2]), F(+mixed[3], +mixed[4]));
        if (mixed[1]) val = F.neg(val);
        return { c: F(0), k: val, hasVar: false, dec: false };
    }
    s = s.replace(/\s+/g, '').replace(/[()]/g, '').replace(/\*/g, '');
    if (s === '') return null;
    var re = /([+-]?)(\d+\.?\d*|\.\d+)?(?:\/(\d+))?([a-z])?(?:\/(\d+))?/y;
    var c = F(0), k = F(0), hasVar = false, pos = 0, first = true;
    while (pos < s.length) {
        re.lastIndex = pos;
        var m = re.exec(s);
        if (!m || m[0] === '') return null;
        if (!first && !m[1]) return null;                 /* two terms need a sign between them */
        if (m[2] == null && m[4] == null) return null;    /* a sign with nothing after it */
        if (m[3] != null && m[2] == null) return null;    /* "/3" with no numerator */
        if (m[3] != null && m[5] != null) return null;    /* two denominators */
        if (m[4] != null && m[4] !== v) return null;      /* another letter */
        var num;
        if (m[2] == null) num = F(1);
        else {
            var t = m[2], dp = t.indexOf('.') === -1 ? 0 : t.length - t.indexOf('.') - 1;
            if (dp > 6) return null;
            num = F(Math.round(parseFloat(t) * Math.pow(10, dp)), Math.pow(10, dp));
        }
        var den = m[3] != null ? +m[3] : (m[5] != null ? +m[5] : 1);
        if (den === 0) return null;
        var term = F.div(num, F(den));
        if (m[1] === '-') term = F.neg(term);
        if (m[4] != null) { c = F.add(c, term); hasVar = true; } else k = F.add(k, term);
        pos = re.lastIndex; first = false;
    }
    return { c: c, k: k, hasVar: hasVar, dec: dec };
}
/* a typed number against the exact value: equal, or a decimal within 0.001 of a value whose decimal form never ends */
function numMatch(typed, target) {
    if (!typed || typed.c.n !== 0) return false;
    if (F.eq(typed.k, target)) return true;
    return typed.dec && !F.ends(target) && Math.abs(F.num(typed.k) - F.num(target)) < 0.0011;
}
/* a typed expression against c times the variable plus k */
function linMatch(typed, target) {
    return !!typed && F.eq(typed.c, target.c) && F.eq(typed.k, target.k);
}
AF.readLin = readLin; AF.numMatch = numMatch; AF.linMatch = linMatch;

/* ---------- a small seeded random source, so fresh problems can be replayed in tests ---------- */
AF.rng = function (seed) {
    var a = seed >>> 0;
    var next = function () {
        a = (a + 0x6D2B79F5) >>> 0;
        var t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    return {
        next: next,
        int: function (lo, hi) { return lo + Math.floor(next() * (hi - lo + 1)); },
        pick: function (list) { return list[Math.floor(next() * list.length)]; }
    };
};

if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
