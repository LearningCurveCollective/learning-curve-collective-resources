/* Algebra Foundations: problem patterns for formulas (Sheet 6).
   Each pattern makes fresh problems of one shape (the same moves, in the same order): a formula from its list of
   real formulas, or a formula of the same shape with letters and numbers drawn at random.
   AF.formulaGen.fresh(name, rng) gives the text form of a new problem; the page uses it for More Practice
   and for "Try a similar one", and the checker runs every pattern thousands of times.
   The first two letters of a pattern's name say which skill it practices (PATTERN_SKILL in content.py). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./formula.js'); }
var L = AF.formula;

/* letters that read clearly beside numbers: no l, o, e, i or q, and no letter in both cases */
var POOL = ['a', 'b', 'c', 'd', 'h', 'k', 'm', 'n', 'p', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B', 'C', 'F', 'P', 'R', 'T', 'V'];
function draw(r, n) {
    var out = [], seen = {}, l, k;
    while (out.length < n) { l = r.pick(POOL); k = l.toLowerCase(); if (!seen[k]) { seen[k] = true; out.push(l); } }
    return out;
}
function num(r) { return r.int(2, 9); }
function eq(a, b, v, flip) { return (flip ? b + ' = ' + a : a + ' = ' + b) + ' ; ' + v; }
function coin(r) { return r.int(0, 1) === 1; }

/* ---------- the patterns ----------
   shapes: the orders of moves a problem of this pattern may need (see shape() in formula.js).
   real: formulas from science, geometry and money with this shape, each with the letter to solve for. */
var P = {};
function def(name, shapes, real, fn) { P[name] = { name: name, shapes: shapes, real: real, fn: fn, ans: 'formula' }; }
function both(list) { var out = []; list.forEach(function (s) { out.push(s + '>flip|right'); out.push(s + '|left'); }); return out; }

/* one move: undo an addition or a subtraction */
def('oa1', both(['sub']), ['K = C + 273 ; C', 'S = C + m ; C', 'T = p + x ; p', 'S = C + m ; m'], function (r) {
    var l = draw(r, 3), k = r.int(0, 2);
    return eq(l[0], k === 0 ? l[1] + ' + ' + l[2] : k === 1 ? l[2] + ' + ' + l[1] : l[1] + ' + ' + r.int(2, 30), l[1], coin(r));
});
def('oa2', both(['add']), ['P = R - C ; R', 'N = G - d ; G', 'C = K - 273 ; K'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], l[1] + ' - ' + (coin(r) ? l[2] : r.int(2, 30)), l[1], coin(r));
});
/* one move: undo a multiplication */
def('om1', both(['div']), ['d = rt ; t', 'd = rt ; r', 'A = bh ; h', 'V = IR ; I', 'F = ma ; a', 'F = ma ; m', 'W = Fd ; d', 'P = IV ; V', 'C = \u03c0d ; d'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], coin(r) ? l[2] + l[1] : l[1] + l[2], l[1], coin(r));
});
def('om2', both(['div']), ['C = 2\u03c0r ; r', 'V = abh ; h', 'I = Prt ; t', 'I = Prt ; r', 'I = Prt ; P', 'P = 4s ; s', 'E = mc^2 ; m', 'V = \u03c0r^2h ; h', 'A = 2\u03c0rh ; h'], function (r) {
    var l = draw(r, 4), k = r.int(0, 2);
    return eq(l[0], k === 0 ? num(r) + l[1] : k === 1 ? num(r) + l[2] + l[1] : l[2] + l[3] + l[1], l[1], coin(r));
});
/* one move: undo a division */
def('od1', both(['mul']), ['s = d/t ; d', 'D = m/V ; m', 'P = F/A ; F', 'a = F/m ; F', 'I = V/R ; V', 'r = C/n ; C'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], l[1] + '/' + (coin(r) ? l[2] : num(r)), l[1], coin(r));
});

/* several moves: a term to remove, then a number or a letter in front */
def('sa1', both(['sub>div']), ['y = mx + b ; x', 'y = mx + b ; m', 'v = u + at ; t', 'v = u + at ; a', 'P = 2b + 2w ; b', 'P = 2b + 2w ; w', 'C = a + bn ; n', 'A = P + Prt ; r', 'A = P + Prt ; t'], function (r) {
    var l = draw(r, 4), t = (coin(r) ? l[2] : num(r)) + l[1], c = coin(r) ? l[3] : String(r.int(2, 30));
    return eq(l[0], coin(r) ? t + ' + ' + c : c + ' + ' + t, l[1], coin(r));
});
def('sa2', both(['add>div']), ['P = nc - f ; n', 'y = mx - c ; x', 'N = pk - d ; k'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], (coin(r) ? l[2] : num(r)) + l[1] + ' - ' + (coin(r) ? l[3] : r.int(2, 30)), l[1], coin(r));
});
/* standard form: two terms on one side */
def('sa3', ['sub>div|left', 'sub>div>flip|right'], ['Ax + By = C ; y', 'ax + by = c ; x', '3x + 4y = 12 ; y', '2x + 5y = 20 ; y', '5x + 2y = 9 ; x'], function (r) {
    var l = draw(r, 3), a = num(r), b = num(r), c = r.int(2, 40);
    if (a === b) return null;
    return coin(r) ? eq(a + l[0] + ' + ' + b + l[1], coin(r) ? String(c) : l[2], coin(r) ? l[0] : l[1]) : eq(l[2], a + l[0] + ' + ' + b + l[1], coin(r) ? l[0] : l[1]);
});
/* parentheses: the outside number first */
def('sp1', both(['div>sub', 'div>add']), ['P = 2(b + w) ; b', 'P = 2(b + w) ; w', 'A = h(a + b) ; a', 'S = n(a + d) ; d'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], (coin(r) ? l[2] : num(r)) + '(' + l[1] + (coin(r) ? ' + ' : ' - ') + l[3] + ')', l[1], coin(r));
});
/* three terms: two to remove */
def('st1', both(['sub>sub', 'sub>add', 'add>sub', 'add>add']), ['P = a + b + c ; a', 'P = a + b + c ; b', 'T = x + y + z ; z'], function (r) {
    var l = draw(r, 4), k = r.int(0, 2), t = [l[1], l[2], l[3]];
    t.splice(0, 0, t.splice(k, 1)[0]);                                       /* the letter to solve for can stand anywhere */
    var first = r.int(0, 2), order = [t[0], t[1], t[2]];
    order.splice(first, 0, order.shift());
    if (order[0] !== t[0] && !coin(r)) return eq(l[0], order[0] + ' + ' + order[1] + (coin(r) ? ' + ' : ' - ') + order[2], t[0], coin(r));
    return eq(l[0], order[0] + (order[1] === t[0] || coin(r) ? ' + ' : ' - ') + order[1] + (order[2] === t[0] || coin(r) ? ' + ' : ' - ') + order[2], t[0], coin(r));
});
/* the letter is subtracted */
def('sn1', both(['sub>neg']), ['P = R - C ; C', 'x - y = 5 ; y', 'N = G - d ; d', 'y = b - x ; x'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], (coin(r) ? l[2] : String(r.int(2, 30))) + ' - ' + l[1], l[1], coin(r));
});
def('sn2', both(['sub>div>tidy']), ['y = 8 - 2x ; x', '2x - 5y = 10 ; y', 'A = b - cx ; x', '3x - 4y = 12 ; y'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], (coin(r) ? l[2] : String(r.int(2, 30))) + ' - ' + (coin(r) ? l[3] : num(r)) + l[1], l[1], coin(r));
});

/* a fraction in front of the letters */
def('fc1', both(['mul>div']), ['A = (1/2)bh ; h', 'A = (1/2)bh ; b', 'V = (1/3)Bh ; h', 'V = (1/3)Bh ; B', 'K = (1/2)mv^2 ; m', 'd = (1/2)at^2 ; a'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], '(1/' + r.int(2, 5) + ')' + (coin(r) ? l[2] + l[1] : l[1] + l[2]), l[1], coin(r));
});
def('fc2', both(['mul>div>sub', 'mul>div>add']), ['A = (1/2)h(a + b) ; a', 'A = (1/2)h(a + b) ; b'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], '(1/' + r.int(2, 4) + ')' + l[2] + '(' + l[1] + (coin(r) ? ' + ' : ' - ') + l[3] + ')', l[1], coin(r));
});
/* a whole side over a number or a letter */
def('fw1', both(['mul>sub', 'mul>add']), ['m = (a + b)/2 ; a', 'm = (a + b)/2 ; b', 'z = (x - m)/s ; x', 'a = (v - u)/t ; v', 'y = (x - h)/k ; x'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], '(' + l[1] + (coin(r) ? ' + ' : ' - ') + l[2] + ')/' + (coin(r) ? l[3] : num(r)), l[1], coin(r));
});
def('fw2', both(['mul>sub>sub']), ['A = (a + b + c)/3 ; a', 'A = (a + b + c)/3 ; c'], function (r) {
    var l = draw(r, 4), t = [l[1], l[2], l[3]], k = r.int(0, 2);
    t.splice(k, 0, t.shift());
    return eq(l[0], '(' + t.join(' + ') + ')/' + r.int(3, 5), l[1], coin(r));
});
def('fw3', both(['mul>sub>neg']), ['a = (v - u)/t ; u', 'T = (a - b)/c ; b', 'z = (m - x)/s ; x'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], '(' + l[2] + ' - ' + l[1] + ')/' + (coin(r) ? l[3] : num(r)), l[1], coin(r));
});
/* the letter in the denominator */
def('fd1', ['mul>div|right', 'mul>div>flip|left'], ['I = V/R ; R', 's = d/t ; t', 'D = m/V ; V', 'P = F/A ; A', 'a = F/m ; m'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], (coin(r) ? l[2] : String(r.int(2, 30))) + '/' + l[1], l[1], coin(r));
});
def('fd2', ['mul>div|right', 'mul>div>flip|left'], ['F = mv^2/r ; r', 'P = nRT/V ; V', 'a = v^2/r ; r'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], (coin(r) ? l[2] : num(r)) + l[3] + '/' + l[1], l[1], coin(r));
});
def('fd3', ['mul>div|right', 'mul>div>flip|left'], ['a = (v - u)/t ; t', 'z = (x - m)/s ; s'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], '(' + l[2] + (coin(r) ? ' + ' : ' - ') + l[3] + ')/' + l[1], l[1], coin(r));
});
/* a fraction and a term to remove */
def('fp1', both(['sub>mul', 'add>mul']), ['y = x/a + b ; x', 'T = n/4 + 40 ; n'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], l[1] + '/' + (coin(r) ? l[2] : num(r)) + (coin(r) ? ' + ' : ' - ') + (coin(r) ? l[3] : r.int(2, 30)), l[1], coin(r));
});
var FRACS = ['2/3', '3/4', '9/5', '5/2', '3/2', '4/5', '2/5', '5/3'];
def('fp2', both(['sub>mul>div', 'add>mul>div']), ['F = (9/5)C + 32 ; C', 'y = (2/3)x + b ; x'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], '(' + r.pick(FRACS) + ')' + l[1] + (coin(r) ? ' + ' : ' - ') + (coin(r) ? l[2] : r.int(2, 40)), l[1], coin(r));
});
/* a product over a number or a letter */
def('fn1', both(['mul>div']), ['P = nRT/V ; T', 'P = nRT/V ; n', 'F = mv^2/r ; m', 'A = bh/2 ; h', 'V = Bh/3 ; B', 'I = kP/d^2 ; P'], function (r) {
    var l = draw(r, 4);
    return eq(l[0], (coin(r) ? l[2] + l[1] : l[1] + l[2]) + '/' + (coin(r) ? l[3] : num(r)), l[1], coin(r));
});
def('fn2', both(['mul>div>add', 'mul>div>sub']), ['C = (5/9)(F - 32) ; F', 'y = (2/3)(x - 6) ; x'], function (r) {
    var l = draw(r, 3);
    return eq(l[0], '(' + r.pick(FRACS) + ')(' + l[1] + (coin(r) ? ' + ' : ' - ') + (coin(r) ? l[2] : r.int(2, 40)) + ')', l[1], coin(r));
});

/* ---------- making a fresh problem ---------- */
/* A problem is turned away when a line has a fraction inside a fraction, when two terms of one side could be
   combined, or when a number has more than two digits. */
function clean(res, start) {
    var ok = true;
    function look(ps) {
        var counts = [0], frac = 0;
        ps.forEach(function (p, i) {
            var next = ps[i + 1];
            if (/\d{4}/.test(p.tex)) ok = false;
            if (p.fr === 'open') { frac++; if (frac > 1) ok = false; counts.push(0); return; }
            if (p.fr === 'mid') { counts[counts.length - 1] = 0; return; }
            if (p.fr === 'close') { frac--; counts.pop(); return; }
            if (p.open) { counts.push(0); return; }
            if (p.close) { counts.pop(); return; }
            if (/^[-+ ]*\d+$/.test(p.tex) && !(next && next.open)) {            /* a plain number that is a term of its own */
                counts[counts.length - 1]++;
                if (counts[counts.length - 1] > 1) ok = false;
            }
        });
    }
    [start].concat(res.steps.map(function (s) { return s.res; })).forEach(function (row) { look(row.L); look(row.R); });
    return ok;
}
function accept(name, src) {
    var pat = P[name], prob, res;
    try { prob = L.make(src); res = L.solve(prob); L.mistakes(prob); } catch (e) { return false; }
    if (pat.shapes.indexOf(L.shape(prob)) === -1) return false;
    if (prob.letters.length > 5) return false;
    if (prob.letters.indexOf(L.PI) !== -1 && (prob.letters.indexOf('p') !== -1 || prob.letters.indexOf('i') !== -1)) return false;
    return clean(res, res.start);
}
function fresh(name, rng) {
    var pat = P[name], i, src;
    if (!pat) throw new Error('no pattern named ' + name);
    for (i = 0; i < 2000; i++) {
        src = pat.real.length && rng.int(0, 3) === 0 ? rng.pick(pat.real) : pat.fn(rng);
        if (src && accept(name, src)) return src;
    }
    throw new Error('pattern ' + name + ' could not make a problem');
}
AF.formulaGen = { patterns: P, fresh: fresh, accept: accept, POOL: POOL };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
