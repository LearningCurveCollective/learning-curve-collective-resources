/* Algebra Foundations: the linear model.
   Reads a linear equation (or an expression to simplify) from a short text form, writes it in LaTeX,
   solves it one move per line, and reworks it with one named mistake at a time so that a wrong
   answer can be recognized. Pure functions with no page access: runs in the browser and in Node.

   Text form, one variable (any single letter):
     5x + 3 = 2x + 18        3(x + 2) = 21          8 - 3(x - 2) = 5        -(x - 4) = 7
     x/2 + x/3 = 5           2x/3 + 1 = 5           2/3 x + 1 = 1/2 x + 4   (x + 1)/3 = 5
     x/2 - (x - 1)/3 = 2     2(x + 1)/3 = 4         0.5x + 1.2 = 2.7        0.2(x + 3) = 1.4
     x/4 = 3/8               4/x = 2/5              (x + 1)/3 = (x - 2)/2   6/(x + 1) = 3/2
     -2(x - 4)               (no equals sign: an expression to distribute and combine)

   The undo order.  A problem made with make(src, { undo: true }) is solved the way a first equation is taught:
   one side is a number, and on the other side the last thing done to the variable is undone first, so
   x/3 - 2 = 4 adds 2 and then multiplies by 3, and 3(x + 2) = 15 divides by 3 before anything else.
   An equation that does not have that shape is solved in the usual order. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') AF = require('./core.js');
var F = AF.F, lcm = AF.lcm;
var HL = '#A85A14';                       /* the one color used in chains: what is done to both sides */

/* ---------- pieces of a side ---------- */
function T(c, v, st, dp) { return { t: 'T', c: c, v: !!v, st: st || 'int', dp: dp || 0 }; }        /* a term: c times the variable, or the number c */
function P(m, inner, mst, mdp) { return { t: 'P', m: m, inner: inner, mst: mst || 'int', mdp: mdp || 0 }; }   /* m(inner) */
function G(s, m, inner, d) { return { t: 'G', s: s, m: m, inner: inner, d: d }; }                   /* s * m(inner) / d, one fraction */
function Q(s, num, den) { return { t: 'Q', s: s, num: num, den: den }; }                            /* s * num / (den), variable underneath */
function cloneChunk(ch) {
    if (ch.t === 'T') return T(ch.c, ch.v, ch.st, ch.dp);
    if (ch.t === 'P') return P(ch.m, ch.inner.map(cloneChunk), ch.mst, ch.mdp);
    if (ch.t === 'G') return G(ch.s, ch.m, ch.inner.map(cloneChunk), ch.d);
    return Q(ch.s, ch.num, ch.den.map(cloneChunk));
}
function cloneSide(side) { return side.map(cloneChunk); }

/* ---------- reading the text form ---------- */
function tokens(s) {
    var out = [], i = 0, m, re = /\s*(\d+\.\d+|\d+|[A-Za-z]|[-+\/()=])/y;
    while (i < s.length) {
        re.lastIndex = i; m = re.exec(s);
        if (!m) { if (/^\s*$/.test(s.slice(i))) break; throw new Error('cannot read "' + s.slice(i) + '" in: ' + s); }
        out.push(m[1]); i = re.lastIndex;
    }
    return out;
}
function isNum(t) { return t != null && /^\d/.test(t); }
function isVar(t) { return t != null && /^[A-Za-z]$/.test(t); }
function numOf(t) {
    var dp = t.indexOf('.') === -1 ? 0 : t.length - t.indexOf('.') - 1;
    return { f: F(Math.round(parseFloat(t) * Math.pow(10, dp)), Math.pow(10, dp)), dp: dp, int: dp === 0 ? parseInt(t, 10) : null };
}
function parseSide(tk, pos, st, inner) {
    var chunks = [], first = true;
    while (pos < tk.length && tk[pos] !== ')' && tk[pos] !== '=') {
        var sign = 1;
        if (tk[pos] === '-') { sign = -1; pos++; }
        else if (tk[pos] === '+') { pos++; }
        else if (!first) throw new Error('a sign is missing before "' + tk[pos] + '"');
        var r = parseChunk(tk, pos, sign, st, inner);
        chunks.push(r.chunk); pos = r.pos; first = false;
    }
    return { chunks: chunks, pos: pos };
}
function parseChunk(tk, pos, s, st, nested) {
    var t = tk[pos];
    function setVar(name) { if (st.v == null) st.v = name; else if (st.v !== name) throw new Error('two different letters'); }
    function group() {
        if (nested) throw new Error('parentheses inside parentheses');
        var r = parseSide(tk, pos + 1, st, true);
        if (tk[r.pos] !== ')') throw new Error('a parenthesis is not closed');
        pos = r.pos + 1;
        r.chunks.forEach(function (c) { if (c.t !== 'T' || c.st !== 'int') throw new Error('inside parentheses, use whole-number terms'); });
        if (!r.chunks.length) throw new Error('empty parentheses');
        return r.chunks;
    }
    function whole(n) { if (n.int == null) throw new Error('a decimal cannot be part of a fraction here'); return n.int; }
    function over() {                       /* reads "/ number" when it is next; gives the number or null */
        if (tk[pos] === '/' && isNum(tk[pos + 1])) { var d = whole(numOf(tk[pos + 1])); pos += 2; if (d === 0) throw new Error('zero denominator'); return d; }
        return null;
    }
    var N, D, inner;
    if (isNum(t)) {
        N = numOf(t); pos++;
        if (tk[pos] === '/') {
            if (isNum(tk[pos + 1])) {
                D = whole(numOf(tk[pos + 1])); pos += 2;
                if (D === 0) throw new Error('zero denominator');
                var fr = F(s * whole(N), D);
                if (isVar(tk[pos])) { setVar(tk[pos]); pos++; return { chunk: T(fr, true, 'fr'), pos: pos }; }
                if (tk[pos] === '(') { inner = group(); return { chunk: P(fr, inner, 'fr'), pos: pos }; }
                return { chunk: T(fr, false, 'fr'), pos: pos };
            }
            pos++;
            if (isVar(tk[pos])) { setVar(tk[pos]); pos++; return { chunk: Q(s, whole(N), [T(F(1), true)]), pos: pos }; }
            if (tk[pos] === '(') { inner = group(); return { chunk: Q(s, whole(N), inner), pos: pos }; }
            throw new Error('nothing after the fraction bar');
        }
        if (isVar(tk[pos])) {
            setVar(tk[pos]); pos++;
            D = over();
            if (D != null) return { chunk: T(F(s * whole(N), D), true, 'ov'), pos: pos };
            return { chunk: T(F.mul(N.f, F(s)), true, N.dp ? 'dec' : 'int', N.dp), pos: pos };
        }
        if (tk[pos] === '(') {
            inner = group();
            D = over();
            if (D != null) return { chunk: G(s, whole(N), inner, D), pos: pos };
            return { chunk: P(F.mul(N.f, F(s)), inner, N.dp ? 'dec' : 'int', N.dp), pos: pos };
        }
        return { chunk: T(F.mul(N.f, F(s)), false, N.dp ? 'dec' : 'int', N.dp), pos: pos };
    }
    if (isVar(t)) {
        setVar(t); pos++;
        D = over();
        if (D != null) return { chunk: T(F(s, D), true, 'ov'), pos: pos };
        return { chunk: T(F(s), true), pos: pos };
    }
    if (t === '(') {
        inner = group();
        D = over();
        if (D != null) return { chunk: G(s, 1, inner, D), pos: pos };
        return { chunk: P(F(s), inner), pos: pos };
    }
    throw new Error('cannot read "' + t + '"');
}
/* make('5x + 3 = 2x + 18') gives an equation; make('-2(x - 4)') gives an expression to simplify */
function make(src, opt) {
    var prob = read(src);
    if (opt && opt.undo) prob.undo = true;
    return prob;
}
function read(src) {
    var tk = tokens(src), st = { v: null };
    var l = parseSide(tk, 0, st, false);
    if (!l.chunks.length) throw new Error('nothing to read in: ' + src);
    if (l.pos === tk.length) {
        if (!st.v) throw new Error('no variable in: ' + src);
        return { kind: 'expr', src: src, v: st.v, L: l.chunks, R: null };
    }
    if (tk[l.pos] !== '=') throw new Error('cannot read: ' + src);
    var r = parseSide(tk, l.pos + 1, st, false);
    if (r.pos !== tk.length || !r.chunks.length) throw new Error('cannot read the right side of: ' + src);
    if (!st.v) throw new Error('no variable in: ' + src);
    return { kind: 'eq', src: src, v: st.v, L: l.chunks, R: r.chunks };
}

/* ---------- writing LaTeX ---------- */
function pow10(n) { return Math.pow(10, n); }
function decStr(a, dp) {                    /* a >= 0 with dp decimal places, exactly */
    var scaled = Math.round(a.n * pow10(dp) / a.d), s = String(scaled);
    while (s.length <= dp) s = '0' + s;
    return s.slice(0, s.length - dp) + '.' + s.slice(s.length - dp);
}
function numTex(a, st, dp) {                /* a >= 0 */
    if (st === 'dec' && dp > 0) return decStr(a, dp);
    return a.d === 1 ? String(a.n) : '\\dfrac{' + a.n + '}{' + a.d + '}';
}
function sgn(ch) { return ch.t === 'T' ? F.sign(ch.c) : ch.t === 'P' ? F.sign(ch.m) : ch.s; }
function mag(ch, v) {                       /* the piece without its sign */
    var a;
    if (ch.t === 'T') {
        a = F.abs(ch.c);
        if (!ch.v) return numTex(a, ch.st, ch.dp);
        if (ch.st === 'ov' && a.d !== 1) return '\\dfrac{' + (a.n === 1 ? '' : a.n) + v + '}{' + a.d + '}';
        if (ch.st === 'dec' && ch.dp > 0) return decStr(a, ch.dp) + v;
        if (a.d === 1) return (a.n === 1 ? '' : a.n) + v;
        return '\\dfrac{' + a.n + '}{' + a.d + '}' + v;
    }
    if (ch.t === 'P') {
        a = F.abs(ch.m);
        return (a.n === 1 && a.d === 1 ? '' : numTex(a, ch.mst, ch.mdp)) + '(' + sideTex(ch.inner, v) + ')';
    }
    if (ch.t === 'G') return '\\dfrac{' + (ch.m === 1 ? sideTex(ch.inner, v) : ch.m + '(' + sideTex(ch.inner, v) + ')') + '}{' + ch.d + '}';
    return '\\dfrac{' + ch.num + '}{' + sideTex(ch.den, v) + '}';
}
function linVal(ch) { return ch.t === 'T' ? { c: ch.v ? ch.c : F(0), k: ch.v ? F(0) : ch.c } : null; }
function pieces(side, v) { return side.map(function (ch) { return { s: sgn(ch), tex: mag(ch, v), val: linVal(ch) }; }); }
function hl(tex) { return '\\textcolor{' + HL + '}{' + tex + '}'; }
function piecesTex(ps) {
    if (!ps.length) return '0';
    return ps.map(function (p, i) {
        var body = (p.pre ? hl(p.pre) : '') + p.tex;
        var op = i === 0 ? (p.s < 0 ? '-' : '') : (p.s < 0 ? ' - ' : ' + ');
        if (p.hl) return (i === 0 ? '' : ' ') + hl((i === 0 ? '' : '{}') + op.trim() + (i === 0 ? '' : ' ') + body);
        return op + body;
    }).join('');
}
function sideTex(side, v) { return piecesTex(pieces(side, v)); }
function signedTex(a) { return F.tex(a); }
function decTex(a) {                        /* a number whose decimal form ends, written as a decimal: 27/10 is 2.7 */
    var dp = 0;
    while (dp < 9 && (a.n * pow10(dp)) % a.d !== 0) dp++;
    if (dp === 0) return String(a.n / a.d);
    if (dp === 9) return F.tex(a);
    return (a.n < 0 ? '-' : '') + decStr(F.abs(a), dp);
}
function stem(prob) { return prob.kind === 'expr' ? sideTex(prob.L, prob.v) : sideTex(prob.L, prob.v) + ' = ' + sideTex(prob.R, prob.v); }

/* ---------- arithmetic on sides ---------- */
function merge(side) {                      /* like terms joined at the place of the first one; zero terms dropped */
    var vi = -1, ki = -1, out = [];
    side.forEach(function (ch) {
        if (ch.t !== 'T') throw new Error('merge needs plain terms');
        if (ch.v) { if (vi < 0) { vi = out.length; out.push(T(ch.c, true)); } else out[vi].c = F.add(out[vi].c, ch.c); }
        else { if (ki < 0) { ki = out.length; out.push(T(ch.c, false)); } else out[ki].c = F.add(out[ki].c, ch.c); }
    });
    return out.filter(function (ch) { return ch.c.n !== 0; });
}
function plain(side) { return side.every(function (ch) { return ch.t === 'T'; }); }
function needsMerge(side) {
    var nv = 0, nk = 0, zero = false;
    side.forEach(function (ch) { if (ch.v) nv++; else nk++; if (ch.c.n === 0) zero = true; });
    return nv > 1 || nk > 1 || (zero && side.length > 1);
}
function coef(side) { var c = F(0); side.forEach(function (ch) { if (ch.v) c = F.add(c, ch.c); }); return c; }
function konst(side) { var k = F(0); side.forEach(function (ch) { if (!ch.v) k = F.add(k, ch.c); }); return k; }
function evalSide(side, x) {
    var tot = F(0);
    side.forEach(function (ch) {
        var val;
        if (ch.t === 'T') val = ch.v ? F.mul(ch.c, x) : ch.c;
        else if (ch.t === 'P') val = F.mul(ch.m, evalSide(ch.inner, x));
        else if (ch.t === 'G') val = F.mul(F(ch.s * ch.m, ch.d), evalSide(ch.inner, x));
        else val = F.div(F(ch.s * ch.num), evalSide(ch.den, x));
        tot = F.add(tot, val);
    });
    return tot;
}
function hasVar(side) {
    return side.some(function (ch) {
        if (ch.t === 'T') return ch.v && ch.c.n !== 0;
        if (ch.t === 'P' || ch.t === 'G') return hasVar(ch.inner);
        return true;
    });
}
function isDec(ch) { return (ch.t === 'T' && ch.st === 'dec' && ch.dp > 0) || (ch.t === 'P' && ch.mst === 'dec' && ch.mdp > 0); }
function decPlaces(ch) { return ch.t === 'T' ? ch.dp : ch.mdp; }
function isWhole(ch) { return !isDec(ch) && (ch.t === 'T' ? ch.c.d === 1 : ch.t === 'P' ? ch.m.d === 1 : false); }   /* a piece with no denominator and no decimal */
function isFrac(ch) {                       /* one fraction standing alone: the shape of a side of a proportion */
    if (ch.t === 'G' || ch.t === 'Q') return true;
    return ch.t === 'T' && ch.c.d !== 1 && (ch.st === 'ov' || (ch.st === 'fr' && !ch.v));
}
function fracParts(ch) {
    if (ch.t === 'G') return { s: ch.s, mult: ch.m, terms: ch.inner, den: ch.d };
    if (ch.t === 'Q') return { s: ch.s, mult: 1, terms: [T(F(ch.num), false)], den: ch.den };
    return { s: F.sign(ch.c), mult: 1, terms: [T(F(Math.abs(ch.c.n)), ch.v)], den: ch.c.d };
}
/* numerator A (terms, multiplier, sign) times B, where B is a whole number or the terms of a denominator */
function product(A, B, v) {
    var k, a, m;
    if (typeof B === 'number') {
        k = A.mult * B * A.s;
        if (A.terms.length === 1) {
            var t = A.terms[0];
            return { chunks: [T(F.mul(t.c, F(k)), t.v)], work: [{ s: A.s, tex: t.v ? B + ' \\cdot ' + mag(T(F.mul(t.c, F(A.mult)), true), v) : mag(T(F.mul(t.c, F(A.mult)), false), v) + ' \\cdot ' + B }] };
        }
        if (k === 1) return { chunks: cloneSide(A.terms), work: null };
        return { chunks: [P(F(k), cloneSide(A.terms))], work: null };
    }
    if (A.terms.length !== 1 || A.terms[0].v) throw new Error('not linear after cross-multiplying');
    a = F.mul(A.terms[0].c, F(A.mult * A.s));
    if (B.length === 1) {
        return { chunks: [T(F.mul(a, B[0].c), B[0].v)], work: [{ s: F.sign(a), tex: numTex(F.abs(a)) + ' \\cdot ' + (sgn(B[0]) < 0 ? '(' + sideTex(B, v) + ')' : mag(B[0], v)) }] };
    }
    m = a;
    if (m.n === 1 && m.d === 1) return { chunks: cloneSide(B), work: null };
    return { chunks: [P(m, cloneSide(B))], work: null };
}

/* ---------- the words of each move ---------- */
function math(tex) { return '$' + tex + '$'; }
var GOAL = {
    cross: 'Cross-multiply.', clearF: 'Clear the fractions.', clearD: 'Clear the decimals.', dist: 'Distribute.',
    combine: 'Combine like terms.', 'var': 'Get the variable terms on one side.', 'const': 'Get the numbers on the other side.',
    div: 'Divide by the number in front of the variable.', flip: 'Write the variable on the left.'
};
/* the undo order names what is undone, and leaves the move to the student */
var GOAL_UNDO = { 'const': 'Undo the addition or subtraction.', div: 'Undo the multiplication.', mul: 'Undo the division.', flip: GOAL.flip };

/* ---------- solving, one move per line ----------
   solve(prob) gives { start, steps, concl, check, sites, injectedAt }.
   inj names one mistake to make on the way: { key, at } makes it at the at-th place where it can happen
   ('all' for every place), and { key, step } makes it at the step with that number, if it can happen there. */
function solve(prob, inj) {
    var v = prob.v, isEq = prob.kind === 'eq';
    var L = cloneSide(prob.L), R = isEq ? cloneSide(prob.R) : null;
    var steps = [], sites = {}, injectedAt = null, concl = null;
    function row(l, r) { return { L: pieces(l, v), R: r ? pieces(r, v) : null }; }
    function push(type, move, goal, work, extra) {
        var st = { type: type, move: move, goal: goal, work: work || null, res: row(L, R) };
        if (extra) Object.keys(extra).forEach(function (k) { st[k] = extra[k]; });
        steps.push(st);
    }
    function hit(key) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        var yes = inj.step != null ? inj.step === steps.length : (inj.at === 'all' || inj.at === sites[key] - 1);
        if (yes && injectedAt == null) injectedAt = steps.length;
        return yes;
    }
    function sides() { return isEq ? [L, R] : [L]; }
    function setSides(arr) { L = arr[0]; if (isEq) R = arr[1]; }
    var start = row(L, R);
    function finish() {
        var check = null;
        if (concl.kind === 'one' && injectedAt == null) {
            var lv = evalSide(prob.L, concl.value), rv = evalSide(prob.R, concl.value);
            var asDec = anyDec && F.ends(lv) && F.ends(rv);          /* a problem written in decimals is checked in decimals */
            var show = function (a) { return asDec ? decTex(a) : signedTex(a); };
            check = { x: concl.value, left: lv, right: rv,
                line: 'Check: substitute ' + math(v + ' = ' + signedTex(concl.value)) + ' into the original equation. The left side is ' + math(show(lv))
                    + ' and the right side is ' + math(show(rv)) + ', so the answer checks.' };
        }
        return { start: start, steps: steps, concl: concl, check: check, sites: sites, injectedAt: injectedAt };
    }

    /* ---------- the undo order ---------- */
    function undoSide(sd) {                 /* a side in the undo shape: one piece that holds the variable, and at most one number beside it */
        var vi = -1, ki = -1, ok = sd.length > 0;
        sd.forEach(function (ch, i) {
            var holds = ch.t === 'T' ? ch.v : true;
            if (ch.t === 'Q' || isDec(ch)) ok = false;
            if ((ch.t === 'P' || ch.t === 'G') && !undoSide(ch.inner)) ok = false;
            if (ch.t === 'P' && ch.m.d !== 1) ok = false;
            if (holds) { if (vi >= 0) ok = false; vi = i; } else { if (ki >= 0) ok = false; ki = i; }
        });
        return ok && vi >= 0 ? { vi: vi, ki: ki } : null;
    }
    function numberSide(sd) { return sd.length === 1 && sd[0].t === 'T' && !sd[0].v && !isDec(sd[0]); }
    function solveUndo(vs) {
        var V = vs === 'L' ? L : R, N = (vs === 'L' ? R : L)[0].c, guard = 0;
        function set(nv, nn) { V = nv; N = nn; if (vs === 'L') { L = V; R = [T(N, false)]; } else { R = V; L = [T(N, false)]; } }
        function both(a, b) { return vs === 'L' ? { L: a, R: b } : { L: b, R: a }; }
        function numPiece() { return pieces([T(N, false)], v); }
        /* a multiplier in front of a side; a negative number or term goes in parentheses: 4 times (-7), not -4 times 7 */
        function times(d, ps) {
            return ps.map(function (p) {
                if (p.s < 0 && ps.length === 1) return { s: 1, pre: d + ' \\cdot{}', tex: p.tex.indexOf('\\dfrac') === -1 ? '(-' + p.tex + ')' : '\\left(-' + p.tex + '\\right)' };
                return { s: p.s, pre: d + ' \\cdot{}', tex: p.tex };
            });
        }
        function over(pTex) { return both([{ s: 1, tex: '\\dfrac{' + sideTex(V, v) + '}{' + hl(pTex) + '}' }], [{ s: 1, tex: '\\dfrac{' + signedTex(N) + '}{' + hl(pTex) + '}' }]); }
        while (guard++ < 12) {
            var sh = undoSide(V), ch = V[sh.vi], q, c, d, work, text, nn, so, os, od, md, ok2, nl, iv;
            if (sh.ki >= 0) {
                /* a number is added to the piece with the variable, or subtracted from it: that was done last, so it is undone first */
                q = V[sh.ki].c;
                c = ch.t === 'T' ? ch.c : null;
                so = hit('sameOp'); os = hit('oneSide');
                od = c && !(c.n === 1 && c.d === 1) && (c.d === 1 || Math.abs(c.n) === 1) && hit('order');
                if (od) {
                    /* the multiplying or dividing is undone first, on the variable term and the other side only: the number is left out of the move */
                    work = c.d === 1 ? over(signedTex(c)) : both(times(c.d, pieces(V, v)), times(c.d, numPiece()));
                    text = c.d === 1 ? 'Divide both sides by ' + math(signedTex(c)) + '.' : 'Multiply both sides by ' + math(String(c.d)) + '.';
                    set(V.map(function (x, i) { return i === sh.vi ? T(c.d === 1 ? F(1) : F(c.n), true) : cloneChunk(x); }), c.d === 1 ? F.div(N, c) : F.mul(N, F(c.d)));
                    push(c.d === 1 ? 'div' : 'mul', text, GOAL_UNDO[c.d === 1 ? 'div' : 'mul'], work, c.d === 1 ? { p: c } : { k: c.d });
                    continue;
                }
                work = both(pieces(V, v).concat([opPiece(F.neg(q), false)]), numPiece().concat([opPiece(F.neg(q), false)]));
                text = F.sign(q) > 0 ? 'Subtract ' + math(mag(T(q, false), v)) + ' from both sides.' : 'Add ' + math(mag(T(q, false), v)) + ' to both sides.';
                nn = so ? F.add(N, q) : os ? N : F.sub(N, q);
                set(V.filter(function (x, i) { return i !== sh.ki; }).map(cloneChunk), nn);
                push('const', text, GOAL_UNDO['const'], work, { op: F.neg(q), opVar: false });
                continue;
            }
            if (ch.t === 'T' && ch.c.n === 1 && ch.c.d === 1) break;
            if (ch.t === 'G' || (ch.t === 'T' && ch.c.d !== 1)) {
                /* the piece is divided by a number: multiply both sides by it */
                d = ch.t === 'G' ? ch.d : ch.c.d;
                md = hit('mulDiv'); os = hit('oneSide');
                work = both(times(d, pieces(V, v)), times(d, numPiece()));
                nn = md ? F.div(N, F(d)) : os ? N : F.mul(N, F(d));
                if (ch.t === 'T') set([T(F(ch.c.n), true)], nn);
                else set(ch.s * ch.m === 1 ? cloneSide(ch.inner) : [P(F(ch.s * ch.m), cloneSide(ch.inner))], nn);
                push('mul', 'Multiply both sides by ' + math(String(d)) + '.', GOAL_UNDO.mul, work, { k: d });
                continue;
            }
            /* the piece is multiplied by a number: divide both sides by it */
            c = ch.t === 'T' ? ch.c : ch.m;
            md = hit('mulDiv'); nl = F.sign(c) < 0 && hit('negLost'); ok2 = hit('otherKind');
            iv = ch.t === 'T' && N.n !== 0 && hit('mulDiv'); os = hit('oneSide');        /* the second way to get this step backwards: the division upside down */
            work = over(signedTex(c));
            nn = md ? F.mul(N, c) : nl ? F.div(N, F.abs(c)) : ok2 ? F.sub(N, c) : iv ? F.div(c, N) : os ? N : F.div(N, c);
            set(ch.t === 'T' ? [T(F(1), true)] : cloneSide(ch.inner), nn);
            push('div', 'Divide both sides by ' + math(signedTex(c)) + '.', GOAL_UNDO.div, work, { p: c });
        }
        if (vs === 'R') { var t2 = L; L = R; R = t2; push('flip', 'Write the equation with the variable on the left.', GOAL_UNDO.flip, null); }
        concl = { kind: 'one', value: N };
        return finish();
    }
    function opPiece(c, isV) { return { s: F.sign(c), tex: mag(T(c, isV), v), hl: true }; }
    if (prob.undo && isEq) {
        if (numberSide(R) && undoSide(L)) return solveUndo('L');
        if (numberSide(L) && undoSide(R)) return solveUndo('R');
    }

    /* a proportion: one fraction equal to one fraction */
    var qAny = sides().some(function (sd) { return sd.some(function (ch) { return ch.t === 'Q'; }); });
    var prop = isEq && L.length === 1 && R.length === 1 && isFrac(L[0]) && isFrac(R[0]);
    if (qAny && !prop) throw new Error('a variable under a fraction bar is read only in a proportion: ' + prob.src);
    if (prop) {
        var A = fracParts(L[0]), B = fracParts(R[0]), pl, pr;
        var straightOk = true, sl = null, sr = null;
        try {
            if (B.terms.length === 1 && !B.terms[0].v) { sl = product(A, B.mult * B.s * B.terms[0].c.n, v); }
            else if (A.terms.length === 1 && !A.terms[0].v) { sl = product(B, A.mult * A.s * A.terms[0].c.n, v); }
            else straightOk = false;
            if (straightOk) {
                if (typeof A.den === 'number' && typeof B.den === 'number') sr = { chunks: [T(F(A.den * B.den), false)] };
                else if (typeof A.den === 'number') sr = product({ s: 1, mult: 1, terms: [T(F(A.den), false)] }, B.den, v);
                else if (typeof B.den === 'number') sr = product({ s: 1, mult: 1, terms: [T(F(B.den), false)] }, A.den, v);
                else straightOk = false;
            }
        } catch (e) { straightOk = false; }
        if (straightOk && hit('straight')) { pl = sl; pr = sr; L = pl.chunks; R = pr.chunks; push('cross', 'Cross-multiply: multiply each numerator by the denominator on the other side.', GOAL.cross, null); }
        else {
            pl = product(A, B.den, v); pr = product(B, A.den, v);
            L = pl.chunks; R = pr.chunks;
            var wk = (pl.work || pr.work) ? { L: pl.work || pieces(L, v), R: pr.work || pieces(R, v) } : null;
            push('cross', 'Cross-multiply: multiply each numerator by the denominator on the other side.', GOAL.cross, wk);
        }
    }

    /* clear fractions or decimals */
    var k = 1, anyDec = false, dens = {};
    sides().forEach(function (sd) { sd.forEach(function (ch) {
        var d = ch.t === 'T' ? ch.c.d : ch.t === 'P' ? ch.m.d : ch.t === 'G' ? ch.d : 1;
        if (isDec(ch)) { anyDec = true; d = pow10(decPlaces(ch)); }
        if (d > 1) dens[d] = true;
        k = lcm(k, d);
    }); });
    if (k > 1 && !isEq) throw new Error('an expression has no second side, so its denominators cannot be cleared: ' + prob.src);
    if (k > 1) {
        var skip = false;
        var hasWhole = sides().some(function (sd) { return sd.some(isWhole); });
        if (hasWhole) skip = hit('skipTerm');
        var kTex = String(k);
        var work = sides().map(function (sd) { return sd.map(function (ch) { return { s: sgn(ch), pre: kTex + ' \\cdot{}', tex: mag(ch, v) }; }); });
        var one = sides().every(function (sd) { return sd.length === 1; });
        var cleared = sides().map(function (sd) {
            var out = [];
            sd.forEach(function (ch) {
                if (skip && isWhole(ch)) { out.push(cloneChunk(ch)); return; }
                var m2;
                if (ch.t === 'T') out.push(T(F.mul(ch.c, F(k)), ch.v));
                else {
                    m2 = ch.t === 'P' ? F.mul(ch.m, F(k)) : F(ch.s * ch.m * k, ch.d);
                    if (m2.n === 1 && m2.d === 1) ch.inner.forEach(function (c2) { out.push(cloneChunk(c2)); });
                    else out.push(P(m2, cloneSide(ch.inner)));
                }
            });
            return out;
        });
        setSides(cleared);
        var nd = Object.keys(dens).length, who = one && isEq ? 'both sides' : (isEq ? 'every term on both sides' : 'every term');
        var move = anyDec ? 'Multiply ' + who + ' by ' + math(kTex) + ' to clear the decimals.'
            : nd === 1 ? 'Multiply ' + who + ' by ' + math(kTex) + ' to clear the ' + (countFr(prob) === 1 ? 'fraction' : 'fractions') + '.'
            : 'Multiply ' + who + ' by the LCD, ' + math(kTex) + '.';
        push('clear', move, anyDec ? GOAL.clearD : GOAL.clearF, { L: work[0], R: isEq ? work[1] : null }, { k: k });
    }

    /* distribute, one set of parentheses at a time */
    var guard = 0;
    while (guard++ < 20) {
        var found = null;
        sides().forEach(function (sd, si) { if (found) return; sd.forEach(function (ch, ci) { if (!found && ch.t === 'P') found = { si: si, ci: ci }; }); });
        if (!found) break;
        var sd0 = sides()[found.si], pch = sd0[found.ci], m = pch.m;
        var neg = F.sign(m) < 0, mAbs = F.abs(m), unit = mAbs.n === 1 && mAbs.d === 1;
        var doNeg = neg && pch.inner.length > 1 && hit('negDist');
        var doFirst = !doNeg && !unit && pch.inner.length > 1 && hit('firstOnly');
        var prods = pch.inner.map(function (t, i) {
            var c = F.mul(m, t.c);
            if (i > 0 && doNeg) c = F.mul(mAbs, t.c);
            if (i > 0 && doFirst) c = t.c;
            return T(c, t.v);
        });
        var mTex = signedTex(m);
        var wpieces = pch.inner.map(function (t) {
            var inner = (F.sign(t.c) < 0 ? '-' : '') + mag(t, v);
            return { s: 1, tex: (neg ? '(' + mTex + ')' : mTex) + '(' + inner + ')' };
        });
        var workSide = pieces(sd0.slice(0, found.ci), v).concat(wpieces, pieces(sd0.slice(found.ci + 1), v));
        var newSide = sd0.slice(0, found.ci).concat(prods, sd0.slice(found.ci + 1));
        var arr = sides(); arr[found.si] = newSide; setSides(arr);
        var other = isEq ? pieces(sides()[1 - found.si], v) : null;
        var dmove = unit ? 'Distribute the negative sign: multiply each term inside the parentheses by ' + math('-1') + '.'
            : 'Distribute the ' + math(mTex) + ': multiply each term inside the parentheses by ' + math(mTex) + '.';
        push('dist', dmove, GOAL.dist, isEq ? (found.si === 0 ? { L: workSide, R: other } : { L: other, R: workSide }) : { L: workSide, R: null },
            { side: found.si === 0 ? 'L' : 'R', at: found.ci, n: prods.length });
    }

    /* combine like terms */
    var ml = needsMerge(L), mr = isEq && needsMerge(R);
    if (ml || mr) {
        if (ml) L = merge(L);
        if (mr) R = merge(R);
        if (!L.length) L = [T(F(0), false)];
        if (isEq && !R.length) R = [T(F(0), false)];
        push('combine', !isEq ? 'Combine like terms.' : ml && mr ? 'Combine like terms on each side.' : ml ? 'Combine like terms on the left side.' : 'Combine like terms on the right side.', GOAL.combine, null);
    }

    if (!isEq) {
        concl = { kind: 'expr', value: { c: coef(L), k: konst(L) } };
        return { start: start, steps: steps, concl: concl, check: null, sites: sites, injectedAt: injectedAt };
    }

    function removeFromBoth(c, isV, type, own, wrongOther) {
        /* add the opposite of the term c (variable term when isV) to both sides; own names the side that holds the term */
        var op = F.neg(c);
        var text = (F.sign(c) > 0 ? 'Subtract ' + math(mag(T(c, isV), v)) + ' from both sides.' : 'Add ' + math(mag(T(c, isV), v)) + ' to both sides.');
        var work = { L: pieces(L, v).concat([opPiece(op, isV)]), R: pieces(R, v).concat([opPiece(op, isV)]) };
        var nl, nr;
        if (wrongOther) {      /* the term leaves its own side, but the other side gets the term itself and not its opposite */
            if (own === 'L') { nl = merge(L.concat([T(op, isV)])); nr = merge(R.concat([T(c, isV)])); }
            else { nr = merge(R.concat([T(op, isV)])); nl = merge(L.concat([T(c, isV)])); }
        } else { nl = merge(L.concat([T(op, isV)])); nr = merge(R.concat([T(op, isV)])); }
        L = nl.length ? nl : [T(F(0), false)];
        R = nr.length ? nr : [T(F(0), false)];
        push(type, text, GOAL[type], work, { op: op, opVar: isV });
    }
    function conclude() {
        var a = konst(L), b = konst(R), truth = F.eq(a, b), swap = hit('swapTF');
        var stmt = sideTex(L, v) + ' = ' + sideTex(R, v);
        var kind = (truth !== swap) ? 'all' : 'none';
        var line = 'The variable terms are gone, and the statement that is left, ' + math(stmt) + ', is ' + (truth !== swap ? 'true' : 'false') + '. '
            + (kind === 'all' ? 'Every value of ' + math(v) + ' makes the equation true, so the solution is all real numbers.'
                : 'No value of ' + math(v) + ' makes the equation true, so there is no solution.');
        concl = { kind: kind, value: null, stmt: stmt, truth: truth, line: line };
        if (swap) concl.wrong = true;
    }

    /* variable terms on one side */
    var a = coef(L), c = coef(R);
    if (a.n !== 0 && c.n !== 0) {
        var fromR = F.num(c) <= F.num(a);               /* take away the smaller variable term */
        removeFromBoth(fromR ? c : a, true, 'var', fromR ? 'R' : 'L', hit('sameOp'));
    }
    if (!hasVar(L) && !hasVar(R)) conclude();
    else {
        /* numbers on the other side */
        var vs = hasVar(L) ? 'L' : 'R';
        var q = konst(vs === 'L' ? L : R);
        if (q.n !== 0) removeFromBoth(q, false, 'const', vs, hit('sameOp'));
        var p = coef(vs === 'L' ? L : R), r = konst(vs === 'L' ? R : L);
        if (!(p.n === 1 && p.d === 1)) {
            var pTex = signedTex(p);
            var zero = r.n === 0 && hit('zeroNone');
            if (zero) {
                concl = { kind: 'none', value: null, wrong: true, stmt: sideTex(L, v) + ' = ' + sideTex(R, v),
                    line: 'One side is ' + math('0') + ', so there is no solution.' };
            } else {
                var inv = r.n !== 0 && !F.eq(F.div(p, r), F.div(r, p)) && hit('inverted');
                var val = inv ? F.div(p, r) : F.div(r, p);
                var wl = [{ s: 1, tex: '\\dfrac{' + sideTex(L, v) + '}{' + hl(pTex) + '}' }], wr = [{ s: 1, tex: '\\dfrac{' + sideTex(R, v) + '}{' + hl(pTex) + '}' }];
                if (vs === 'L') { L = [T(F(1), true)]; R = [T(val, false)]; } else { R = [T(F(1), true)]; L = [T(val, false)]; }
                push('div', 'Divide both sides by ' + math(pTex) + '.', GOAL.div, { L: wl, R: wr }, { p: p });
            }
        } else if (r.n === 0 && hit('zeroNone')) {
            concl = { kind: 'none', value: null, wrong: true, stmt: sideTex(L, v) + ' = ' + sideTex(R, v), line: 'One side is ' + math('0') + ', so there is no solution.' };
        }
        if (!concl) {
            if (vs === 'R') { var tmp = L; L = R; R = tmp; push('flip', 'Write the equation with the variable on the left.', GOAL.flip, null); }
            concl = { kind: 'one', value: konst(R) };
        }
    }
    return finish();
}
function countFr(prob) {
    var n = 0;
    [prob.L, prob.R].forEach(function (sd) { if (sd) sd.forEach(function (ch) { if ((ch.t === 'T' && ch.c.d > 1 && ch.st !== 'dec') || ch.t === 'G' || (ch.t === 'P' && ch.m.d > 1 && ch.mst !== 'dec')) n++; }); });
    return n;
}

/* ---------- the wrong answers that named mistakes produce ---------- */
var VALUE_KEYS = ['negDist', 'firstOnly', 'skipTerm', 'straight', 'sameOp', 'inverted'];
var UNDO_KEYS = ['sameOp', 'order', 'mulDiv', 'negLost', 'otherKind', 'oneSide'];      /* the mistakes of the undo order */
function keysOf(prob) { return prob.undo ? UNDO_KEYS : VALUE_KEYS; }
function sameAns(a, b) {
    if (a.kind !== b.kind) return false;
    if (a.kind === 'one') return F.eq(a.value, b.value);
    if (a.kind === 'expr') return F.eq(a.value.c, b.value.c) && F.eq(a.value.k, b.value.k);
    return true;
}
function mistakes(prob) {
    var base = solve(prob), out = [];
    function add(key, at, ans) {
        if (ans.kind !== 'one' && ans.kind !== 'expr') return;
        if (sameAns(ans, base.concl)) return;
        if (out.some(function (o) { return sameAns(o.ans, ans); })) return;
        out.push({ key: key, at: at, ans: { kind: ans.kind, value: ans.value } });
    }
    keysOf(prob).forEach(function (key) {
        var n = base.sites[key] || 0, ats = [], i;
        for (i = 0; i < n; i++) ats.push(i);
        if (n > 1) ats.push('all');
        ats.forEach(function (at) {
            var r;
            try { r = solve(prob, { key: key, at: at }); } catch (e) { return; }
            if (r.injectedAt != null) add(key, at, r.concl);
        });
    });
    if (base.concl.kind === 'one' && base.concl.value.n !== 0) add('opposite', 0, { kind: 'one', value: F.neg(base.concl.value) });
    if (base.concl.kind === 'expr' && (base.concl.value.c.n !== 0 || base.concl.value.k.n !== 0)) { /* no general sign rule for an expression */ }
    return out;
}
/* grade(prob, given): given is { kind: 'one', typed } with typed from AF.readLin, { kind: 'none' }, { kind: 'all' },
   or { kind: 'expr', typed }; { kind: 'one' } with no typed value answers only "one solution".
   Gives { ok, key }: key names the mistake when the wrong answer is a known one. */
function answerTex(prob) {                  /* the answer as it is written in an answer key */
    var c = solve(prob).concl;
    if (c.kind === 'one') return prob.v + ' = ' + signedTex(c.value);
    if (c.kind === 'expr') return sideTex(merge([T(c.value.c, true), T(c.value.k, false)]), prob.v) || '0';
    return null;
}
function grade(prob, given) {
    var base = solve(prob).concl, list, i;
    if (base.kind === 'expr') {
        if (AF.linMatch(given.typed, base.value)) return { ok: true, key: null };
        list = mistakes(prob);
        for (i = 0; i < list.length; i++) if (AF.linMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
        return { ok: false, key: null };
    }
    if (base.kind === 'one') {
        if (given.kind !== 'one') return { ok: false, key: base.value.n === 0 && given.kind === 'none' ? 'zeroNone' : 'missedOne' };
        if (given.typed === undefined) return { ok: true, key: null };            /* only the kind of answer was asked for */
        if (AF.numMatch(given.typed, base.value)) return { ok: true, key: null };
        list = mistakes(prob);
        for (i = 0; i < list.length; i++) if (AF.numMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
        return { ok: false, key: null };
    }
    if (given.kind === base.kind) return { ok: true, key: null };
    if (given.kind === 'one') {
        if (given.typed === undefined) return { ok: false, key: 'gaveNumber' };
        list = mistakes(prob);
        for (i = 0; i < list.length; i++) if (AF.numMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
        return { ok: false, key: 'gaveNumber' };
    }
    return { ok: false, key: 'swapTF' };
}

/* ---------- blanks: one piece of one line for the student to fill in ----------
   blank(prob, stepIndex, side, idx): side is 'L' or 'R'; idx is the place of a piece on that side, or 'all' for the whole side.
   Gives { value, wrong, numOnly }: the expected term as c times the variable plus k, sign included, and the
   terms that named mistakes at that step would put there. */
function sideValue(ps) {
    var c = F(0), k = F(0), ok = true;
    ps.forEach(function (p) { if (!p.val) ok = false; else { c = F.add(c, p.val.c); k = F.add(k, p.val.k); } });
    return ok ? { c: c, k: k } : null;
}
function pieceAt(rowSide, idx) {
    if (!rowSide) return null;
    if (idx === 'all') return sideValue(rowSide);
    var p = rowSide[idx];
    if (!p || !p.val) return null;
    return p.val;                                          /* the student types the term with its sign */
}
function blank(prob, stepIndex, side, idx) {
    var base = solve(prob), st = base.steps[stepIndex];
    if (!st) throw new Error('no step ' + stepIndex + ' in ' + prob.src);
    var value = pieceAt(st.res[side], idx);
    if (!value) throw new Error('no plain term at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
    var wrong = [];
    function add(key, val) {
        if (!val) return;
        if (F.eq(val.c, value.c) && F.eq(val.k, value.k)) return;
        if (wrong.some(function (w) { return F.eq(w.value.c, val.c) && F.eq(w.value.k, val.k); })) return;
        wrong.push({ key: key, value: val });
    }
    keysOf(prob).forEach(function (key) {
        var r;
        try { r = solve(prob, { key: key, step: stepIndex }); } catch (e) { return; }
        if (r.injectedAt !== stepIndex || !r.steps[stepIndex]) return;
        var rs = r.steps[stepIndex].res[side];
        if (!rs || rs.length !== st.res[side].length) return;
        add(key, pieceAt(rs, idx));
    });
    if (value.c.n !== 0 || value.k.n !== 0) add('opposite', { c: F.neg(value.c), k: F.neg(value.k) });
    return { value: value, wrong: wrong, numOnly: value.c.n === 0 };
}

/* gradeBlank(prob, stepIndex, side, idx, typed): typed is what AF.readLin made of the student's entry.
   Gives { ok, key }: key names the mistake when the entry is the term a known mistake would put there. */
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), i;
    if (!typed) return { ok: false, key: null };
    if (AF.linMatch(typed, info.value) || (info.numOnly && AF.numMatch(typed, info.value.k))) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (AF.linMatch(typed, info.wrong[i].value)) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- the shape of a problem: the moves its solution needs, in order ---------- */
function shape(prob) {
    var r = solve(prob);
    return r.steps.map(function (s) { return s.type; }).join('>') + '|' + r.concl.kind;
}

AF.linear = { make: make, stem: stem, solve: solve, mistakes: mistakes, grade: grade, blank: blank, gradeBlank: gradeBlank, shape: shape, answerTex: answerTex,
    sideTex: sideTex, piecesTex: piecesTex, HL: HL, GOAL: GOAL, GOAL_UNDO: GOAL_UNDO, VALUE_KEYS: VALUE_KEYS, UNDO_KEYS: UNDO_KEYS, keysOf: keysOf, signedTex: signedTex };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
