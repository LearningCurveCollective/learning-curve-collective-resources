/* Algebra Foundations: formulas (Sheet 6).
   A problem is a formula and the letter to solve it for, written as text:

     y = mx + b ; x              A = (1/2)bh ; h              m = (a + b)/2 ; a
     I = V/R ; R                 P = 2(l + w) ; l             2x - 5y = 10 ; y

   The letter appears once.  The model peels the operations off it in reverse order, one move per line, and
   works out the answer each named mistake produces.  Answers are expressions with letters, so the model has
   its own reader and compares answers as fractions of polynomials.
   Pure functions with no page access: runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') AF = require('./core.js');
var F = AF.F;
var HL = '#A85A14';                          /* the one color used in chains: what is done to both sides */
var PI = '\u03c0';
function math(t) { return '$' + t + '$'; }
function hl(tex) { return '\\textcolor{' + HL + '}{' + tex + '}'; }
function clone(o) { return JSON.parse(JSON.stringify(o)); }
function isLetter(c) { return c != null && (/^[A-Za-z]$/.test(c) || c === PI); }

/* ---------- polynomials in several letters, and fractions of them ----------
   A polynomial is a table from a monomial ("b^1*h^1", "" for a number) to its coefficient, an exact fraction. */
function monoKey(pw) { return Object.keys(pw).filter(function (l) { return pw[l]; }).sort().map(function (l) { return l + '^' + pw[l]; }).join('*'); }
function monoPw(key) { var pw = {}; if (key) key.split('*').forEach(function (s) { var i = s.indexOf('^'); pw[s.slice(0, i)] = +s.slice(i + 1); }); return pw; }
function pNum(c) { var p = {}; if (c.n !== 0) p[''] = c; return p; }
function pLetter(l, pow) { var p = {}; p[l + '^' + (pow || 1)] = F(1); return p; }
function pAdd(a, b) {
    var p = {}, k;
    for (k in a) p[k] = a[k];
    for (k in b) { p[k] = p[k] ? F.add(p[k], b[k]) : b[k]; if (p[k].n === 0) delete p[k]; }
    return p;
}
function pNeg(a) { var p = {}, k; for (k in a) p[k] = F.neg(a[k]); return p; }
function pMul(a, b) {
    var p = {}, i, j, pw, q, key, c;
    for (i in a) for (j in b) {
        pw = monoPw(i); q = monoPw(j);
        for (key in q) pw[key] = (pw[key] || 0) + q[key];
        key = monoKey(pw); c = F.mul(a[i], b[j]);
        p[key] = p[key] ? F.add(p[key], c) : c;
        if (p[key].n === 0) delete p[key];
    }
    return p;
}
function pZero(a) { return Object.keys(a).length === 0; }
function pEq(a, b) {
    var ka = Object.keys(a), i;
    if (ka.length !== Object.keys(b).length) return false;
    for (i = 0; i < ka.length; i++) if (!b[ka[i]] || !F.eq(a[ka[i]], b[ka[i]])) return false;
    return true;
}
function R(n, d) { return { n: n, d: d || pNum(F(1)) }; }
function rNum(a, b) { return R(pNum(F(a, b == null ? 1 : b))); }
function rLetter(l, pow) { return R(pLetter(l, pow)); }
function rAdd(a, b) { return R(pAdd(pMul(a.n, b.d), pMul(b.n, a.d)), pMul(a.d, b.d)); }
function rNeg(a) { return R(pNeg(a.n), a.d); }
function rSub(a, b) { return rAdd(a, rNeg(b)); }
function rMul(a, b) { return R(pMul(a.n, b.n), pMul(a.d, b.d)); }
function rDiv(a, b) { if (pZero(b.n)) throw new Error('division by zero'); return R(pMul(a.n, b.d), pMul(a.d, b.n)); }
function rEq(a, b) { return pEq(pMul(a.n, b.d), pMul(b.n, a.d)); }
function rZero(a) { return pZero(a.n); }
function rOut(a) {                           /* for the checker: each polynomial as a list of [monomial, n, d] */
    function list(p) { return Object.keys(p).sort().map(function (k) { return [k, p[k].n, p[k].d]; }); }
    return { n: list(a.n), d: list(a.d) };
}

/* ---------- a side of a formula ----------
   A side is a list of terms.  A term is  s * (n/d) * top / bot : a sign, a whole number over a whole number, and
   two lists of factors.  A factor is a letter with a power, { l, p }, or a sum in parentheses, { g }.
     cf   the number is written as a fraction in front of the letters, as in (1/2)bh
     nb   the minus sign of the term is written in the denominator, as in (10 - 2x)/(-5)
     u, um, ub   the names of what a move made: the whole term, the multiplier in front of a group, the denominator */
function T(s, n, d, top, bot) { return { s: s, n: n, d: d, top: top || [], bot: bot || [], cf: false, nb: false }; }
function gcd(a, b) { return AF.gcd(a, b); }
function facVal(f) { return f.g ? sumVal(f.g) : rLetter(f.l, f.p); }
function termVal(t) {
    var v = rNum(t.s * t.n, t.d);
    t.top.forEach(function (f) { v = rMul(v, facVal(f)); });
    t.bot.forEach(function (f) { v = rDiv(v, facVal(f)); });
    return v;
}
function sumVal(sum) { var v = rNum(0); sum.forEach(function (t) { v = rAdd(v, termVal(t)); }); return v; }
function count(sum, v) {                     /* how many times the letter v is written in a side */
    var n = 0;
    function fac(f) { if (f.g) n += count(f.g, v); else if (f.l === v) n++; }
    sum.forEach(function (t) { t.top.forEach(fac); t.bot.forEach(fac); });
    return n;
}
function lettersOf(sum, acc) {
    acc = acc || {};
    function fac(f) { if (f.g) lettersOf(f.g, acc); else acc[f.l] = true; }
    sum.forEach(function (t) { t.top.forEach(fac); t.bot.forEach(fac); });
    return acc;
}
function holds(facs, v) { return facs.some(function (f) { return f.g ? count(f.g, v) > 0 : f.l === v; }); }
function alone(sum, v) {                     /* the side is the letter and nothing else */
    var t = sum[0];
    return sum.length === 1 && t.s === 1 && t.n === 1 && t.d === 1 && !t.bot.length && t.top.length === 1 && t.top[0].l === v && t.top[0].p === 1;
}
function unwrap(sum) {                       /* a side that is one sum in parentheses is that sum */
    var t = sum[0];
    if (sum.length === 1 && t.s === 1 && t.n === 1 && t.d === 1 && !t.bot.length && t.top.length === 1 && t.top[0].g) return unwrap(t.top[0].g);
    return sum;
}
function isZero(sum) { return sum.length === 1 && sum[0].n === 0; }

/* ---------- reading a problem ---------- */
function tokens(src) {
    var out = [], re = /\s*(\d+|[A-Za-z\u03c0]|[-+=()\/^;])/y, pos = 0, m;
    while (pos < src.length) {
        re.lastIndex = pos; m = re.exec(src);
        if (!m) { if (/^\s*$/.test(src.slice(pos))) break; throw new Error('cannot read "' + src + '" at ' + pos); }
        out.push(m[1]); pos = re.lastIndex;
    }
    return out;
}
function parseSide(tk, at, src) {
    var p = at;
    function fail(why) { throw new Error(why + ' in "' + src + '"'); }
    function items(t, where) {
        var any = false, x, pow, inner, c;
        for (;;) {
            x = tk[p];
            if (x != null && /^\d+$/.test(x)) { p++; if (where === 'top') t.n *= +x; else t.d *= +x; }
            else if (isLetter(x)) {
                p++; pow = 1;
                if (tk[p] === '^') { p++; if (!/^\d+$/.test(tk[p] || '')) fail('a power needs a whole number'); pow = +tk[p]; p++; }
                t[where].push({ l: x, p: pow });
            } else if (x === '(') {
                p++; inner = sum(); if (tk[p] !== ')') fail('a parenthesis is not closed'); p++;
                c = inner[0];
                if (inner.length === 1 && !c.top.length && !c.bot.length) {          /* a number in parentheses, such as (1/2): the term's coefficient */
                    if (where !== 'top' || c.s < 0) fail('a number in parentheses belongs in front of a term');
                    t.n *= c.n; t.d *= c.d; if (c.d !== 1) t.cf = true;
                } else t[where].push({ g: inner });
            } else break;
            any = true;
        }
        if (!any) fail('a term is missing');
    }
    function term() {
        var t = T(1, 1, 1);
        if (tk[p] === '-') { p++; t.s = -1; }
        items(t, 'top');
        if (tk[p] === '/') { p++; items(t, 'bot'); }
        if (t.d === 0) fail('a zero denominator');
        if (t.bot.length) t.cf = false;
        return t;
    }
    function sum() {
        var list = [term()], op, t;
        while (tk[p] === '+' || tk[p] === '-') { op = tk[p]; p++; t = term(); if (op === '-') t.s = -t.s; list.push(t); }
        return list;
    }
    var s = sum();
    return { sum: s, at: p };
}
var MADE = {};
function make(src) {
    if (MADE[src]) return MADE[src];
    var tk = tokens(src), a, b, v;
    a = parseSide(tk, 0, src);
    if (tk[a.at] !== '=') throw new Error('a formula needs an equals sign: ' + src);
    b = parseSide(tk, a.at + 1, src);
    if (tk[b.at] !== ';' || !isLetter(tk[b.at + 1]) || b.at + 2 !== tk.length) throw new Error('name the letter to solve for after a semicolon: ' + src);
    v = tk[b.at + 1];
    var nl = count(a.sum, v), nr = count(b.sum, v);
    if (nl + nr !== 1) throw new Error('the letter ' + v + ' has to appear once in: ' + src);
    var prob = { kind: 'formula', src: src, v: v, L: a.sum, R: b.sum, vs: nl ? 'L' : 'R' };
    var all = lettersOf(a.sum, lettersOf(b.sum));
    prob.letters = Object.keys(all).sort();
    powerOne(prob[prob.vs], v, src);
    MADE[src] = prob;
    return prob;
}
function powerOne(sum, v, src) {
    function fac(f) { if (f.g) powerOne(f.g, v, src); else if (f.l === v && f.p !== 1) throw new Error('the letter to solve for cannot carry a power: ' + src); }
    sum.forEach(function (t) { t.top.forEach(fac); t.bot.forEach(fac); });
}
function other(s) { return s === 'L' ? 'R' : 'L'; }

/* ---------- writing a side ---------- */
function letterTex(f) { return (f.l === PI ? '\\pi ' : f.l) + (f.p !== 1 ? '^{' + f.p + '}' : ''); }
function lettersTex(facs) { return facs.map(letterTex).join('').replace(/ $/, '').replace(/ (?=[\^\\])/g, ''); }
/* a whole number in front of letters: the 1 is not written */
function coefTex(n, facs) { return (n === 1 && facs.length ? '' : String(n)) + lettersTex(facs); }
function split(facs) { return { ls: facs.filter(function (f) { return !f.g; }), gs: facs.filter(function (f) { return f.g; }) }; }
function monoVal(n, facs) { var v = rNum(n); facs.forEach(function (f) { v = rMul(v, facVal(f)); }); return v; }
/* the pieces of a side.  A piece that a move made carries uid and val (what a blank in its place has to equal). */
function sumPieces(sum, out) { sum.forEach(function (t, i) { termPieces(t, i === 0, out); }); return out; }
function termPieces(t, first, out) {
    var lead = first ? (t.s < 0 ? '-' : '') : (t.s < 0 ? '- ' : '+ '), mid = !first;
    var top = split(t.top), bot = split(t.bot);
    if (top.gs.length > 1 || bot.gs.length > 1) throw new Error('a term holds one sum in parentheses at most');
    function put(tex, extra) {
        var p = { tex: lead + tex }, k;
        lead = '';
        if (extra) for (k in extra) p[k] = extra[k];
        out.push(p);
        return p;
    }
    function made(uid, val, role, asTerm) {         /* asTerm: the piece is a whole term of a sum, so a blank in its place takes a sign */
        var e = {};
        if (uid != null) { e.uid = uid; e.val = val; e.role = role; }
        if (asTerm && mid) e.s = t.s;
        return e;
    }
    function group(g) { put('(', { open: true }); sumPieces(g, out); out.push({ tex: ')', close: true }); }
    var whole = t.d === 1 && !t.bot.length;
    if (whole) {
        if (!top.gs.length) { put(coefTex(t.n, top.ls), made(t.u, termVal(t), 'term', true)); return; }
        if (t.n !== 1 || top.ls.length) put(coefTex(t.n, top.ls), made(t.um, monoVal(t.s * t.n, top.ls), 'mult', false));
        group(top.gs[0].g);
        return;
    }
    if (t.cf && !t.bot.length) {                 /* (1/2)bh: the fraction, then the letters */
        if (!top.gs.length) { put('\\dfrac{' + t.n + '}{' + t.d + '}' + lettersTex(top.ls), made(t.u, termVal(t), 'term', true)); return; }
        put('\\dfrac{' + t.n + '}{' + t.d + '}' + lettersTex(top.ls));
        group(top.gs[0].g);
        return;
    }
    put('\\dfrac{', { fr: 'open' });
    if (top.gs.length && t.n === 1 && !top.ls.length) sumPieces(top.gs[0].g, out);
    else if (top.gs.length) { put(coefTex(t.n, top.ls), made(t.um, monoVal(t.n, top.ls), 'mult', false)); group(top.gs[0].g); }
    else put(coefTex(t.n, top.ls), made(t.s > 0 ? t.u : null, monoVal(t.n, top.ls), 'term', false));
    out.push({ tex: '}{', fr: 'mid' });
    if (bot.gs.length && t.d === 1 && !bot.ls.length && !t.nb) sumPieces(bot.gs[0].g, out);
    else {
        var btex = (t.nb ? '-' : '') + coefTex(t.d, bot.ls) + (bot.gs.length ? '(' + sumTex(bot.gs[0].g) + ')' : '');
        var bval = monoVal((t.nb ? -1 : 1) * t.d, t.bot);
        out.push(made(t.ub, bval, 'bot', false)); out[out.length - 1].tex = btex;
    }
    out.push({ tex: '}', fr: 'close' });
}
function piecesTex(ps) {
    var s = '';
    ps.forEach(function (p, i) {
        var prev = ps[i - 1];
        var tight = !prev || prev.fr === 'open' || prev.fr === 'mid' || prev.open || p.fr === 'mid' || p.fr === 'close' || p.close || p.open;
        s += (tight ? '' : ' ') + p.tex;
    });
    return s;
}
/* a run of pieces after a blank: a term that starts with its operation keeps the spacing of an operation */
function runTex(run) {
    var t = piecesTex(run);
    return /^[-+] /.test(run[0].tex) ? '{} ' + t : t;
}
function sumTex(sum) { return piecesTex(sumPieces(sum, [])); }
function pieces(sum) { return sumPieces(sum, []); }

/* ---------- the moves ---------- */
function fresh(t) { delete t.u; delete t.um; delete t.ub; return t; }
function reduce(t) { var g = gcd(t.n, t.d); t.n /= g; t.d /= g; if (t.d === 1) t.cf = false; return t; }
/* letters that meet in a product join their powers */
function joinLetters(a, b) {
    var out = clone(a);
    b.forEach(function (f) {
        var same = f.g ? null : out.filter(function (x) { return x.l === f.l; })[0];
        if (same) same.p += f.p; else out.push(clone(f));
    });
    return out;
}
/* a product that a move makes is written with its letters in order: pi first, then by the alphabet */
function inOrder(facs) {
    function rank(f) { return f.g ? '~' : f.l === PI ? ' ' : f.l.toLowerCase() + (f.l === f.l.toLowerCase() ? 'b' : 'a'); }
    return facs.slice().sort(function (a, b) { return rank(a) < rank(b) ? -1 : rank(a) > rank(b) ? 1 : 0; });
}
function clash(top, bot) {
    return top.some(function (f) { return !f.g && bot.some(function (x) { return x.l === f.l; }); });
}
/* O with the term K added: sign is the sign the new term gets */
function addTerm(O, K, sign, uid) {
    var k = fresh(clone(K)); k.s = sign; k.u = uid;
    return isZero(O) ? [k] : clone(O).concat([k]);
}
/* O times the whole number n and the factors facs */
function mulBy(O, n, facs, uid) {
    var t;
    if (O.length === 1) {
        t = fresh(clone(O[0]));
        t.n *= n; t.top = facs.some(function (f) { return f.g; }) ? clone(facs).concat(t.top) : inOrder(joinLetters(t.top, facs));
        if (clash(t.top, t.bot)) throw new Error('a letter would be on the top and on the bottom');
        reduce(t); t.u = uid;
        return [t];
    }
    t = T(1, n, 1, clone(facs).concat([{ g: clone(O) }]));
    t.um = uid;
    return [t];
}
/* O divided by s * n * facs */
function divBy(O, s, n, facs, uid) {
    var t;
    if (O.length === 1) {
        t = clone(O[0]); delete t.ub;
        t.d *= n; t.bot = t.bot.length ? inOrder(joinLetters(t.bot, facs)) : clone(facs); t.s *= s; t.cf = false;
        if (clash(t.top, t.bot)) throw new Error('a letter would be on the top and on the bottom');
        reduce(t); t.ub = uid;
        return [t];
    }
    t = T(1, 1, n, [{ g: clone(O) }], clone(facs));
    t.nb = s < 0; t.ub = uid;
    return [t];
}
/* O with only its j-th term multiplied or divided: a term was left out of the move */
function partial(O, j, pl, uid) {
    var out = clone(O).map(fresh), one = pl.type === 'div' ? divBy([out[j]], 1, pl.n, pl.facs, uid) : mulBy([out[j]], pl.n, pl.facs, uid);
    out[j] = one[0];
    return out;
}
/* the opposite of O, with the first positive term written first */
function negate(O, nextUid) {
    var out = clone(O).map(function (t) { fresh(t); t.s = -t.s; t.u = nextUid(); return t; }), i;
    if (out.length > 1 && out[0].s < 0) for (i = 1; i < out.length; i++) if (out[i].s > 0) { out.unshift(out.splice(i, 1)[0]); break; }
    return out;
}
function monoTex(s, n, facs) {
    var sp = split(facs), bare = n === 1 && !sp.ls.length;
    if (!sp.gs.length) return (s < 0 ? '-' : '') + coefTex(n, sp.ls);
    if (bare) return s > 0 ? sumTex(sp.gs[0].g) : '-(' + sumTex(sp.gs[0].g) + ')';
    return (s < 0 ? '-' : '') + coefTex(n, sp.ls) + '(' + sumTex(sp.gs[0].g) + ')';
}

var GOAL = {
    sub: 'Undo the addition.', add: 'Undo the subtraction.', div: 'Undo the multiplication.', mul: 'Undo the division.',
    neg: 'Multiply both sides by $-1$.', tidy: 'Rewrite without a negative denominator.', flip: 'Write the variable on the left.',
    subPos: 'Remove the positive term.'             /* R - C, solved for C: nothing looks added, so the line names the term */
};
var KEYS = ['sameOp', 'order', 'mulDiv', 'negLost', 'negDist', 'otherKind', 'oneSide'];

/* plan(X, O, v): the next move on the side X that holds the letter, or null when the letter is alone.
   The move undoes the last operation done to the letter. */
function plan(X, O, v) {
    var i, t, K, f, rest;
    if (O.length === 1 && O[0].nb) return { type: 'tidy' };
    if (alone(X, v)) return null;
    if (X.length > 1) {
        for (i = 0; i < X.length; i++) if (!holds(X[i].top, v) && !holds(X[i].bot, v)) break;
        K = X[i];
        return { type: K.s > 0 ? 'sub' : 'add', K: K, at: i };
    }
    t = X[0];
    if (t.d !== 1 || t.bot.length) return { type: 'mul', n: t.d, facs: t.bot, inBot: holds(t.bot, v) };
    for (i = 0; i < t.top.length; i++) if (t.top[i].g ? count(t.top[i].g, v) : t.top[i].l === v) break;
    f = t.top[i]; rest = t.top.filter(function (x, j) { return j !== i; });
    if (t.s < 0 && t.n === 1 && !rest.length) return { type: 'neg', f: f };
    return { type: 'div', s: t.s, n: t.n, facs: rest, f: f };
}
function single(f) { return unwrap([T(1, 1, 1, [clone(f)])]); }
/* the side X after the move */
function nextX(X, pl) {
    var t;
    if (pl.type === 'sub' || pl.type === 'add') return unwrap(clone(X).filter(function (x, j) { return j !== pl.at; }));
    if (pl.type === 'mul') { t = clone(X[0]); t.d = 1; t.bot = []; t.cf = false; return unwrap([t]); }
    return single(pl.f);
}
/* the move done the other way round, on a side: used for a line where the moves are done in the wrong order */
function redo(pl, X3) {
    var out, t;
    if (pl.type === 'sub' || pl.type === 'add') { out = clone(X3); out.splice(pl.at === 0 ? 0 : out.length, 0, fresh(clone(pl.K))); return out; }
    if (pl.type === 'mul') {
        if (X3.length === 1 && X3[0].d === 1 && !X3[0].bot.length) { t = fresh(clone(X3[0])); t.d = pl.n; t.bot = clone(pl.facs); return [t]; }
        t = T(1, 1, pl.n, [{ g: clone(X3) }], clone(pl.facs)); return [t];
    }
    if (X3.length === 1 && X3[0].d === 1 && !X3[0].bot.length && X3[0].s > 0) { t = fresh(clone(X3[0])); t.n *= pl.n; t.s = pl.s; t.top = clone(pl.facs).concat(t.top); return [t]; }
    t = T(pl.s, pl.n, 1, clone(pl.facs).concat([{ g: clone(X3) }])); return [t];
}
function additive(pl) { return pl.type === 'sub' || pl.type === 'add'; }
function scaling(pl) { return (pl.type === 'mul' && !pl.inBot) || pl.type === 'div'; }
function plainK(K) { return K.d === 1 && !K.bot.length && !K.top.some(function (f) { return f.g; }); }

/* the number, letter or term a move works with, as it is written in the name of the move */
function opndTex(pl) {
    if (pl.type === 'sub' || pl.type === 'add') return sumTex([fresh(Object.assign(clone(pl.K), { s: 1 }))]);
    if (pl.type === 'mul') return monoTex(1, pl.n, pl.facs);
    if (pl.type === 'div') return monoTex(pl.s, pl.n, pl.facs);
    return null;
}
function moveText(pl, v) {
    if (pl.type === 'sub') return 'Subtract ' + math(opndTex(pl)) + ' from both sides.';
    if (pl.type === 'add') return 'Add ' + math(opndTex(pl)) + ' to both sides.';
    if (pl.type === 'mul') return 'Multiply both sides by ' + math(opndTex(pl)) + '.';
    if (pl.type === 'div') return 'Divide both sides by ' + math(opndTex(pl)) + '.';
    if (pl.type === 'neg') return 'Multiply both sides by $-1$.';
    if (pl.type === 'tidy') return 'Multiply the top and the bottom of the fraction by $-1$.';
    return 'Write the formula with ' + math(v) + ' on the left.';
}
var NOTE = { neg: ' Each term changes its sign.', tidy: ' Each term on the top changes its sign.' };

/* solve(prob, inj): the chain.  inj names a mistake to make: { key, at } makes it at the at-th place where it can
   happen, { key, step, variant } at a given line.  The lines after a mistake follow from it. */
function solve(prob, inj) {
    if (!inj && prob._chain) return prob._chain;
    var v = prob.v, vs = prob.vs, X = clone(prob[vs]), O = clone(prob[other(vs)]), steps = [], uidN = 0, guard = 0, injectedAt = null, sites = {}, made = {};
    function uid() { made[++uidN] = steps.length; return uidN; }
    function row(x, o) { return vs === 'L' ? { L: pieces(x), R: pieces(o) } : { L: pieces(o), R: pieces(x) }; }
    function rowRaw(xp, op) { return vs === 'L' ? { L: xp, R: op } : { L: op, R: xp }; }
    var start = row(X, O);
    /* is this the place where the mistake is asked for? */
    function here(key, variant) {
        var list = sites[key] || (sites[key] = []);
        list.push({ step: steps.length, variant: variant || null });
        if (!inj || injectedAt != null || inj.key !== key) return false;
        if (inj.step != null) return inj.step === steps.length && (inj.variant || null) === (variant || null);
        return inj.at === list.length - 1;
    }
    function push(type, pl, work, x2, o2, extra) {
        var goal = type === 'sub' && X.length === 2 && X[1 - pl.at].s < 0 ? GOAL.subPos : GOAL[type];
        var st = { type: type, move: moveText(pl, v) + (NOTE[type] || ''), plain: moveText(pl, v), goal: goal, fade: goal, work: work, res: row(x2, o2), before: sumVal(O), opnd: opndTex(pl) };
        if (extra) Object.keys(extra).forEach(function (k) { st[k] = extra[k]; });
        steps.push(st);
        X = x2; O = o2;
    }
    function workAdd(pl, u) {
        var mag = sumTex([fresh(Object.assign(clone(pl.K), { s: 1 }))]), opTex = hl('{} ' + (pl.type === 'sub' ? '-' : '+') + ' ' + mag);
        function side(sum) { var ps = isZero(sum) ? [] : pieces(sum); ps.push({ tex: opTex, s: pl.type === 'sub' ? -1 : 1, uid: u, hl: true }); return ps; }
        return rowRaw(side(X), side(O));
    }
    function workMul(pl) {
        var d = hl(monoTex(1, pl.n, pl.facs));
        function side(sum) {
            var ps = pieces(sum);
            if (sum.length === 1) return [{ tex: d + ' \\cdot', hl: true }].concat(ps);
            return [{ tex: d, hl: true }, { tex: '(', open: true }].concat(ps).concat([{ tex: ')', close: true }]);
        }
        return rowRaw(side(X), side(O));
    }
    function workDiv(pl, u) {
        var k = hl(monoTex(pl.s, pl.n, pl.facs));
        function side(sum) { return [{ tex: '\\dfrac{', fr: 'open' }].concat(pieces(sum)).concat([{ tex: '}{', fr: 'mid' }, { tex: k, uid: u, hl: true }, { tex: '}', fr: 'close' }]); }
        return rowRaw(side(X), side(O));
    }
    function workNeg() {
        function side(sum) { return [{ tex: hl('-1'), hl: true }, { tex: '(', open: true }].concat(pieces(sum)).concat([{ tex: ')', close: true }]); }
        return rowRaw(side(X), side(O));
    }
    function kTerm(pl) { return T(1, pl.n, 1, clone(pl.facs)); }
    while (guard++ < 12) {
        var pl = plan(X, O, v), x2, o2, u, pl2, x3, t, g, wrong = null, lab = null;
        if (!pl) break;
        if (pl.type === 'tidy') {
            t = clone(O[0]); g = t.top[0].g;
            if (g.length > 1 && here('negDist')) { g[0].s = -g[0].s; g[0].u = uid(); injectedAt = steps.length; }
            else t.top[0].g = negate(g, uid);
            t.nb = false;
            delete t.ub;            /* the bottom is a new number now: a copy of the blank that held the old one would repeat the negative */
            push('tidy', pl, null, X, [t]);
            continue;
        }
        x2 = nextX(X, pl);
        /* the moves in the wrong order: the next move is done first, on a side that is not ready for it */
        if ((additive(pl) || scaling(pl)) && here('order')) {
            pl2 = null;
            try { pl2 = plan(x2, O, v); } catch (e) {}
            if (pl2 && ((additive(pl) && scaling(pl2)) || (scaling(pl) && additive(pl2)))) {
                x3 = nextX(x2, pl2); u = uid();
                o2 = pl2.type === 'sub' || pl2.type === 'add' ? addTerm(O, pl2.K, pl2.type === 'sub' ? -1 : 1, u)
                    : pl2.type === 'mul' ? mulBy(O, pl2.n, pl2.facs, u) : divBy(O, pl2.s, pl2.n, pl2.facs, u);
                injectedAt = steps.length;
                push(pl2.type, pl2, null, redo(pl, x3), o2, { wrongOrder: true });
                continue;
            }
            sites.order.pop();
        } else if (additive(pl) || scaling(pl)) {
            /* the place counts only when the next move is of the other kind */
            pl2 = null;
            try { pl2 = plan(x2, O, v); } catch (e2) {}
            if (!(pl2 && ((additive(pl) && scaling(pl2)) || (scaling(pl) && additive(pl2))))) sites.order.pop();
        }
        if (pl.type === 'sub' || pl.type === 'add') {
            u = uid();
            if (here('sameOp')) wrong = addTerm(O, pl.K, pl.K.s, u);
            else if (here('oneSide')) wrong = clone(O);
            else if (plainK(pl.K) && here('otherKind')) wrong = divBy(O, 1, pl.K.n, pl.K.top, u);
            o2 = wrong || addTerm(O, pl.K, -pl.K.s, u);
            if (wrong) injectedAt = steps.length;
            push(pl.type, pl, wrong ? null : workAdd(pl, u), x2, o2);
        } else if (pl.type === 'mul') {
            u = uid();
            if (here('mulDiv')) wrong = divBy(O, 1, pl.n, pl.facs, u);
            else if (here('oneSide')) wrong = clone(O);
            else if (O.length > 1 && !pl.inBot && here('order', 'first')) wrong = partial(O, 0, pl, u);
            else if (O.length > 1 && !pl.inBot && here('order', 'last')) wrong = partial(O, O.length - 1, pl, u);
            o2 = wrong || mulBy(O, pl.n, pl.facs, u);
            if (wrong) injectedAt = steps.length;
            lab = wrong ? null : workMul(pl);
            if (pl.inBot) {                     /* the letter was in the denominator: it is on the other side now */
                steps.push({ type: 'mul', move: moveText(pl, v), plain: moveText(pl, v), goal: GOAL.mul, fade: GOAL.mul, work: lab, res: row(x2, o2), before: sumVal(O), opnd: opndTex(pl), n: pl.n, facs: pl.facs });
                X = o2; O = x2; vs = other(vs);
            } else push('mul', pl, lab, x2, o2, { n: pl.n, facs: pl.facs });
        } else if (pl.type === 'div') {
            u = uid();
            if (here('mulDiv', 'times')) wrong = mulBy(O, pl.n, pl.facs, u).map(function (y) { y.s *= pl.s; return y; });
            else if (here('mulDiv', 'flip')) wrong = flipOver(O, pl, u);
            else if (pl.s < 0 && here('negLost')) wrong = divBy(O, 1, pl.n, pl.facs, u);
            else if (pl.s > 0 && !pl.facs.some(function (f) { return f.g; }) && here('otherKind')) wrong = addTerm(O, kTerm(pl), -1, u);
            else if (O.length > 1 && pl.s > 0 && here('order', 'first')) wrong = partial(O, 0, pl, u);
            else if (O.length > 1 && pl.s > 0 && here('order', 'last')) wrong = partial(O, O.length - 1, pl, u);
            o2 = wrong || divBy(O, pl.s, pl.n, pl.facs, u);
            if (wrong) injectedAt = steps.length;
            push('div', pl, wrong ? null : workDiv(pl, u), x2, o2, { s: pl.s, n: pl.n, facs: pl.facs });
        } else {                                /* neg */
            if (here('negLost')) wrong = clone(O);
            else if (O.length > 1 && here('negDist')) { wrong = clone(O); fresh(wrong[0]); wrong[0].s = -wrong[0].s; wrong[0].u = uid(); }
            o2 = wrong || negate(O, uid);
            if (wrong) injectedAt = steps.length;
            push('neg', pl, wrong ? null : workNeg(), x2, o2);
        }
    }
    if (guard >= 12) throw new Error('the formula takes too many moves: ' + prob.src);
    if (vs === 'R') { vs = 'L'; steps.push({ type: 'flip', move: moveText({ type: 'flip' }, v), plain: moveText({ type: 'flip' }, v), goal: GOAL.flip, fade: GOAL.flip, work: null, res: row(X, O), before: sumVal(O) }); }
    var res = { start: start, steps: steps, concl: { kind: 'one', value: sumVal(O), tex: sumTex(O) }, check: null, sites: sites, injectedAt: injectedAt, made: made, answer: O };
    if (!inj) prob._chain = res;
    return res;
}
/* K over O: the division done upside down */
function flipOver(O, pl, uid) {
    var t, o;
    if (O.length === 1) {
        o = O[0];
        t = T(pl.s * o.s, pl.n * o.d, o.n, inOrder(joinLetters(pl.facs, o.bot)), clone(o.top));
        reduce(t);
    } else t = T(pl.s, pl.n, 1, clone(pl.facs), [{ g: clone(O) }]);
    t.u = uid;
    return [t];
}

/* ---------- wrong answers that named mistakes produce ---------- */
function mistakes(prob) {
    if (prob._mist) return prob._mist;
    var right = solve(prob).concl.value, out = [];
    KEYS.forEach(function (key) {
        var at, r;
        for (at = 0; at < 8; at++) {
            try { r = solve(prob, { key: key, at: at }); } catch (e) { if (at >= ((solve(prob).sites[key] || []).length)) break; continue; }
            if (r.injectedAt == null) break;
            if (rEq(r.concl.value, right) || out.some(function (o) { return rEq(o.value, r.concl.value); })) continue;
            out.push({ key: key, at: at, value: r.concl.value, tex: r.concl.tex });
        }
    });
    prob._mist = out;
    return out;
}
function answerTex(prob) { return prob.v + ' = ' + solve(prob).concl.tex; }

/* ---------- reading what a student types ----------
   readExpr gives { r, r2, r3, hasT }: the entry read the usual way; the entry read with letters and numbers written
   side by side taken as one piece (so A/lw is A over lw); the entry read with its one slash as the bar of a
   fraction (so y - b/m is y - b over m), which is never graded; and whether it still holds the letter to solve for. */
function cleanText(s) {
    return String(s == null ? '' : s).replace(/[\u2212\u2013\u2014]/g, '-').replace(/[\u00d7\u00b7\u22c5]/g, '*').replace(/\u00f7/g, '/')
        .replace(/\u00b2/g, '^2').replace(/\u00b3/g, '^3').trim();
}
function readExpr(raw, prob) {
    var s = cleanText(raw), v = prob.v, names = prob.letters, low = {}, tk = [], pos = 0, m, c, hasT = false;
    if (s === '') return null;
    names.forEach(function (l) { var k = l.toLowerCase(); low[k] = low[k] ? '?' : l; });
    var lead = new RegExp('^' + v + '\\s*=\\s*', 'i'), tail = new RegExp('\\s*=\\s*' + v + '$', 'i');
    s = s.replace(lead, '').replace(tail, '');
    var re = /\s*(\d+\.\d+|\.\d+|\d+|pi|[A-Za-z\u03c0]|[-+*\/^()])/iy;
    while (pos < s.length) {
        re.lastIndex = pos; m = re.exec(s);
        if (!m) { if (/^\s*$/.test(s.slice(pos))) break; return null; }
        c = m[1];
        if (/^pi$/i.test(c)) {
            if (names.indexOf(PI) !== -1) tk.push({ l: PI });
            else { tk.push(letter(c.charAt(0))); tk.push(letter(c.charAt(1))); if (!tk[tk.length - 1] || !tk[tk.length - 2]) return null; }
        } else if (isLetter(c)) { var lt = letter(c); if (!lt) return null; tk.push(lt); }
        else if (/^[\d.]/.test(c)) tk.push({ num: c });
        else tk.push({ op: c });
        pos = re.lastIndex;
    }
    function letter(ch) {
        var l = names.indexOf(ch) !== -1 ? ch : low[ch.toLowerCase()];
        if (!l || l === '?') return null;
        if (l === v) hasT = true;
        return { l: l };
    }
    function numVal(t) {
        var dp = t.indexOf('.') === -1 ? 0 : t.length - t.indexOf('.') - 1;
        if (dp > 6 || t.replace('.', '').length > 9) throw new Error('too long');
        return rNum(Math.round(parseFloat(t) * Math.pow(10, dp)), Math.pow(10, dp));
    }
    function parse(tight, list) {
        var p = 0, tk = list;
        function peek() { return tk[p]; }
        function isOp(o) { return tk[p] && tk[p].op === o; }
        function atom() {
            var t = tk[p], e;
            if (!t) throw new Error('end');
            if (t.num) { p++; return numVal(t.num); }
            if (t.l) { p++; return rLetter(t.l, 1); }
            if (t.op === '(') { p++; e = expr(); if (!isOp(')')) throw new Error('paren'); p++; return e; }
            throw new Error('unexpected');
        }
        function power() {
            var b = atom(), n, k, e;
            if (isOp('^')) {
                p++;
                if (!tk[p] || !tk[p].num || !/^\d$/.test(tk[p].num)) throw new Error('power');
                n = +tk[p].num; p++;
                e = rNum(1); for (k = 0; k < n; k++) e = rMul(e, b);
                return e;
            }
            return b;
        }
        function unary() {
            if (isOp('-')) { p++; return rNeg(unary()); }
            if (isOp('+')) { p++; return unary(); }
            return power();
        }
        function starts() { var t = tk[p]; return !!t && (t.l != null || t.op === '(' || (t.num != null && tk[p - 1] && !tk[p - 1].num)); }
        function chunk() { var a = unary(); while (starts()) a = rMul(a, power()); return a; }
        function term() {
            var a = tight ? chunk() : unary(), o;
            for (;;) {
                if (isOp('*') || isOp('/')) { o = tk[p].op; p++; a = o === '*' ? rMul(a, tight ? chunk() : unary()) : rDiv(a, tight ? chunk() : unary()); }
                else if (!tight && starts()) a = rMul(a, power());
                else break;
            }
            return a;
        }
        function expr() {
            var a = term(), o;
            while (isOp('+') || isOp('-')) { o = tk[p].op; p++; a = o === '+' ? rAdd(a, term()) : rSub(a, term()); }
            return a;
        }
        var e = expr();
        if (p !== tk.length) throw new Error('left over');
        return e;
    }
    var r, r2, r3 = null, depth = 0, bars = [];
    try { r = parse(false, tk); } catch (e) { return null; }
    try { r2 = parse(true, tk); } catch (e2) { r2 = null; }
    if (pZero(r.d) || (r2 && pZero(r2.d))) return null;
    if (r2 && rEq(r, r2)) r2 = null;
    tk.forEach(function (t, i) { if (t.op === '(') depth++; else if (t.op === ')') depth--; else if (t.op === '/' && depth === 0) bars.push(i); });
    if (bars.length === 1) {
        try { r3 = rDiv(parse(false, tk.slice(0, bars[0])), parse(false, tk.slice(bars[0] + 1))); } catch (e3) { r3 = null; }
        if (r3 && (pZero(r3.d) || rEq(r3, r) || (r2 && rEq(r3, r2)))) r3 = null;
    }
    return { r: r, r2: r2, r3: r3, hasT: hasT };
}
/* A card of this sheet takes a formula; a question from an earlier sheet takes a number.
   An entry that is the answer once its slash is read as a fraction bar is not graded the first time: the page asks
   for parentheses (say).  The same entry checked again is graded as it reads (then). */
function readAnswer(raw, prob) {
    if (!prob) return AF.readLin(raw, 'x');
    var t = readExpr(raw, prob), right;
    if (t && !t.hasT && t.r3) {
        right = solve(prob).concl.value;
        if (!fits(t, right) && rEq(t.r3, right)) return { say: TXT.parens, then: t };
    }
    return t;
}
/* a blank can hold the variable: after both sides of I = V/R are multiplied by R, the left side is IR */
function readBlank(raw, prob) { return readExpr(raw, prob); }
function fits(typed, value) { return rEq(typed.r, value) || (!!typed.r2 && rEq(typed.r2, value)); }

function grade(prob, given) {
    var typed = given && given.typed, list, i;
    if (!given || given.kind !== 'one' || !typed || !typed.r) return { ok: false, key: null };
    if (typed.hasT) return { ok: false, key: 'notAlone' };
    if (fits(typed, solve(prob).concl.value)) return { ok: true, key: null };
    list = mistakes(prob);
    for (i = 0; i < list.length; i++) if (rEq(typed.r, list[i].value)) return { ok: false, key: list[i].key };
    for (i = 0; i < list.length; i++) if (typed.r2 && rEq(typed.r2, list[i].value)) return { ok: false, key: list[i].key };
    return { ok: false, key: null };
}

/* ---------- blanks ---------- */
function blank(prob, stepIndex, side, idx) {
    var res = solve(prob), st = res.steps[stepIndex], p = st && st.res[side] ? st.res[side][idx] : null, wrong = [];
    if (!p || p.uid == null) throw new Error('no blank can sit at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
    if (res.made[p.uid] !== stepIndex) throw new Error('the piece at step ' + stepIndex + ' ' + side + ' ' + idx + ' was not made by that move in ' + prob.src);
    function add(key, val) { if (!rEq(val, p.val) && !wrong.some(function (w) { return rEq(w.value, val); })) wrong.push({ key: key, value: val }); }
    if ((st.type === 'sub' || st.type === 'add') && p.role === 'term') add('sameOp', rNeg(p.val));
    if (st.type === 'div' && p.role === 'bot' && st.s < 0) add('negLost', rNeg(p.val));
    if (st.type === 'mul' && p.role === 'term') {
        var d = monoVal(st.n, st.facs);
        add('mulDiv', rDiv(st.before, d));
        add('oneSide', st.before);
    }
    if ((st.type === 'neg' || st.type === 'tidy') && p.role === 'term') add('negDist', rNeg(p.val));
    return { value: p.val, wrong: wrong, role: p.role, type: st.type };
}
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), i;
    if (!typed || !typed.r) return { ok: false, key: null };
    if (fits(typed, info.value)) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (fits(typed, info.wrong[i].value)) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- what the page writes around a problem ---------- */
function stem(prob) { return sumTex(prob.L) + ' = ' + sumTex(prob.R); }
function typingHint(prob) {
    var ans = solve(prob).answer, has = lettersOf(ans), pw = false, out = '';
    (function walk(sum) { sum.forEach(function (t) { t.top.concat(t.bot).forEach(function (f) { if (f.g) walk(f.g); else if (f.p !== 1) pw = true; }); }); })(ans);
    if (has[PI]) out += ' Type pi for $\\pi$.';
    if (pw) out += ' Type a power with ^, as in r^2.';
    return out;
}
function prompt(prob, q) {
    if (q && q.kind === 'word') return '';
    return 'Solve for ' + math(prob.v) + '.' + typingHint(prob);
}
/* the words above a faded example or a Quick Check.  A blank on a line that adds, subtracts or changes signs holds a
   whole term, and the term is typed with its sign. */
function itemPrompt(prob, item) {
    var res = solve(prob), signed = (item && item.blanks || []).some(function (b) {
        var st = res.steps[b[0]];
        return !!st && (st.type === 'sub' || st.type === 'add' || st.type === 'neg' || st.type === 'tidy');
    });
    return 'Solve for ' + math(prob.v) + '. Fill in each blank.' + (signed ? ' Type a term with its sign, such as -b or +d.' : '');
}
function stemHtml(prob) { return math(stem(prob)) + ' &nbsp; Solve for ' + math(prob.v) + '.'; }
function label(prob) { return prob.v + ' ='; }
function startLabel() { return 'Start with the formula.'; }
function shape(prob) { return solve(prob).steps.map(function (s) { return s.type; }).join('>') + '|' + (prob.vs === 'L' ? 'left' : 'right'); }

var TXT = {
    unreadable: 'Enter what the variable equals, such as (y - b)/m or 2A/b. Use / for a fraction, and put parentheses around a top or a bottom that has more than one term.',
    unreadableNum: 'Enter a number, such as 4, -2.5 or 7/3.',          /* the opening questions ask for a number */
    unreadableBlank: 'Fill in each blank with a number or a term, such as 2, -b or 2A.',
    parens: 'This entry is not graded yet. A top or a bottom with more than one term needs parentheses: type (y - b)/m for $\\dfrac{y - b}{m}$. '
        + 'Without them, y - b/m is read as $y - \\dfrac{b}{m}$. Change your entry if you meant the fraction. If you leave it as it is, it is graded as typed the next time.',
    startEq: 'Start with the formula.',
    /* a word problem of this sheet shows its formula, so a miss with no named mistake is not a slip in writing an equation */
    wordOff: 'Compare your work with the steps below, one line at a time. They show one way to solve the formula.',
    L_printOne: 'Solve each formula for the variable named beside it. Show each step.',
    L_printWord: 'Write the formula for each problem, then solve it for the variable the problem asks for. Show each step.'
};

AF.formula = { TXT: TXT, colorTypes: ['sub', 'add', 'mul', 'div', 'neg'], wide: 170, blankInWork: true, make: make, stem: stem, stemHtml: stemHtml, solve: solve, mistakes: mistakes, grade: grade,
    blank: blank, gradeBlank: gradeBlank, shape: shape, answerTex: answerTex, piecesTex: piecesTex, runTex: runTex, label: label, prompt: prompt, itemPrompt: itemPrompt,
    startLabel: startLabel, readAnswer: readAnswer, readBlank: readBlank, readExpr: readExpr, sumTex: sumTex, sumVal: sumVal, rEq: rEq, rOut: rOut, fits: fits,
    GOAL: GOAL, KEYS: KEYS, HL: HL, PI: PI };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
