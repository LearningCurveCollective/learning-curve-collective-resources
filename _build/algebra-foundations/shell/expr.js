/* Algebra Foundations: the expression model (Sheet 3).
   A problem is written as short text, in one of four forms:
     a value to find      '3x^2 - 2x + 1 ; x = -2'     'A = frac(b h, 2) ; b = 6, h = 5'     (letters get values after the semicolon)
     an expression to     '3x + 4 + 2x - 5'     '2(x + 3) - 4(x - 1)'     '-(x - 3)'     '3 * 2x'     '-(-2x)'
       simplify
     a part to name       'coef(x, 3x^2 - 5x + 7)'     'const(4x - 9)'
     plain arithmetic     '-3 * (-7)'     (no letter: handed to the signed-number model of Sheet 1)
   A value is found by writing each value in parentheses in place of its letter, and then by the arithmetic of
   Sheet 1, which the signed-number model works out one operation per line.  An expression is simplified one
   move per line: each set of parentheses is distributed, like terms are put next to each other, and like
   terms are combined.  The model can make one named mistake on the way, so the page can grade a typed answer,
   a blank and a line of Find the Mistake.
   Pure functions with no page access, so the same file runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('./core.js'); require('./signed.js'); }
var F = AF.F, S = AF.signed;
var MOST = 250;                              /* a value given to a letter is a whole number from -MOST to MOST */

function m(t) { return '$' + t + '$'; }
function clone(o) { return JSON.parse(JSON.stringify(o)); }
function isInt(t) { return t != null && /^\d+$/.test(t); }
function isLetter(t) { return t != null && /^[A-Za-z]$/.test(t); }
function lit(tex) { return { tex: tex }; }
function listWords(parts) {                  /* a, b and c */
    if (parts.length < 2) return parts.join('');
    return parts.slice(0, -1).join(', ') + ' and ' + parts[parts.length - 1];
}
function tokens(src, re) {
    var tk = [], pos = 0, mm;
    while (pos < src.length) {
        re.lastIndex = pos; mm = re.exec(src);
        if (!mm) { if (/^\s*$/.test(src.slice(pos))) break; throw new Error('cannot read "' + src + '" at place ' + pos); }
        tk.push(mm[1]); pos = re.lastIndex;
    }
    return tk;
}

/* =====================================================================================================
   TERMS.  A term is a whole number times a product of letters: { c, mono }.  mono is the letters in order,
   each with its power when the power is not 1: '' (a plain number), 'x', 'x^2', 'xy'.
   ===================================================================================================== */
function monoKey(pw) {
    return Object.keys(pw).sort().map(function (l) { return pw[l] === 1 ? l : l + '^' + pw[l]; }).join('');
}
function monoPowers(mono) {
    var pw = {}, re = /([A-Za-z])(?:\^(\d+))?/g, mm;
    while ((mm = re.exec(mono))) pw[mm[1]] = (pw[mm[1]] || 0) + (mm[2] ? +mm[2] : 1);
    return pw;
}
function monoTex(mono) { return mono.replace(/\^(\d+)/g, '^{$1}'); }
function degree(mono) { var pw = monoPowers(mono), d = 0; Object.keys(pw).forEach(function (l) { d += pw[l]; }); return d; }
function monoTimes(a, b) {
    var pw = monoPowers(a), qw = monoPowers(b);
    Object.keys(qw).forEach(function (l) { pw[l] = (pw[l] || 0) + qw[l]; });
    return monoKey(pw);
}
/* the order kinds of terms are written in: the higher power first, then by letter, and plain numbers last */
function kindOrder(a, b) {
    var da = degree(a), db = degree(b);
    if (da !== db) return db - da;
    return a < b ? -1 : a > b ? 1 : 0;
}
function T(c, mono, uid) { var t = { t: 'T', c: c, mono: mono }; if (uid != null) t.uid = uid; return t; }
function termMag(c, mono) {                  /* a term without its sign */
    var a = Math.abs(c);
    return mono === '' ? String(a) : (a === 1 ? '' : a) + monoTex(mono);
}
function termTex(c, mono) { return (c < 0 ? '-' : '') + termMag(c, mono); }
/* a polynomial as a table from kind to coefficient, without zero entries */
function polyOf(items) {
    var p = {};
    items.forEach(function (t) { p[t.mono] = (p[t.mono] || 0) + t.c; });
    Object.keys(p).forEach(function (k) { if (p[k] === 0) delete p[k]; });
    return p;
}
function polyEq(a, b) {
    var ka = Object.keys(a), kb = Object.keys(b);
    return ka.length === kb.length && ka.every(function (k) { return a[k] === b[k]; });
}
function polyNeg(a) { var p = {}; Object.keys(a).forEach(function (k) { p[k] = -a[k]; }); return p; }
function polyTex(p) {
    var ks = Object.keys(p).sort(kindOrder);
    if (!ks.length) return '0';
    return ks.map(function (k, i) { return (i === 0 ? (p[k] < 0 ? '-' : '') : (p[k] < 0 ? ' - ' : ' + ')) + termMag(p[k], k); }).join('');
}

/* ---------- writing a line of terms ----------
   A piece is one term with its sign apart ({ s, tex, val }), the way the linear model writes a side, so a blank
   takes the place of a term with its sign.  A term a move produced has a uid, which it keeps on later lines. */
function termPiece(t) {
    var p = { s: t.c < 0 ? -1 : 1, tex: termMag(t.c, t.mono), val: { c: t.c, mono: t.mono } };
    if (t.uid != null) p.uid = t.uid;
    return p;
}
function chunkPiece(ch) {
    if (ch.t === 'T') return termPiece(ch);
    var a = Math.abs(ch.k), one = ch.inner.length === 1, inner = termsTex(ch.inner);
    if (ch.dot) return { s: ch.k < 0 ? -1 : 1, tex: a + ' \\cdot ' + (ch.inner[0].c < 0 ? '(' + inner + ')' : inner) };
    return { s: ch.k < 0 ? -1 : 1, tex: (ch.bare ? '' : a) + '(' + inner + ')', one: one };
}
function linePieces(items) { return items.map(chunkPiece); }
function termsTex(items) { return piecesTex(linePieces(items)); }
function piecesTex(ps) {
    if (!ps.length) return '0';
    if (ps[0].s == null) return S.piecesTex(ps);                 /* a line of arithmetic, written by the signed-number model */
    return ps.map(function (p, i) { return (i === 0 ? (p.s < 0 ? '-' : '') : (p.s < 0 ? ' - ' : ' + ')) + p.tex; }).join('');
}
/* a run of pieces between two blanks: a term in the middle of a line keeps its sign in front */
function runTex(run, startIdx) {
    if (run[0].s == null) return S.runTex(run);
    var t = piecesTex(run);
    return startIdx > 0 ? (run[0].s < 0 ? '{}' : '{} + ') + t : t;
}

/* =====================================================================================================
   AN EXPRESSION TO SIMPLIFY
   ===================================================================================================== */
function parseExpr(src) {
    var tk = tokens(src, /\s*(\d+|[A-Za-z]|[-+*^()])/y), p = 0, items = [], sign, first = true;
    function peek() { return tk[p]; }
    function take(t) { if (tk[p] !== t) throw new Error('expected ' + t + ' in "' + src + '"'); p++; }
    function term(s) {
        var c = 1, has = false, pw = {}, l, e;
        if (isInt(peek())) { c = +tk[p++]; has = true; if (c === 0) throw new Error('a zero term in "' + src + '"'); }
        while (isLetter(peek())) {
            l = tk[p++]; e = 1;
            if (peek() === '^') { p++; if (!isInt(peek())) throw new Error('a power needs a whole-number exponent: "' + src + '"'); e = +tk[p++]; if (e < 2 || e > 3) throw new Error('exponents here are 2 or 3: "' + src + '"'); }
            pw[l] = (pw[l] || 0) + e; has = true;
        }
        if (!has) throw new Error('a term is missing in "' + src + '"');
        return T(s * c, monoKey(pw));
    }
    function inner() {
        var ts = [], s = 1, start = true, seen = {};
        for (;;) {
            if (peek() === '-') { s = -1; p++; } else if (peek() === '+') { if (start) throw new Error('a plus sign at the start of parentheses: "' + src + '"'); s = 1; p++; }
            else if (!start) break; else s = 1;
            var t = term(s);
            if (seen[t.mono]) throw new Error('like terms inside parentheses: "' + src + '"');
            seen[t.mono] = true; ts.push(t); start = false;
            if (peek() === ')' || peek() == null) break;
        }
        return ts;
    }
    function chunk(s) {
        var k, ts;
        if (peek() === '(') {
            p++; ts = inner(); take(')');
            if (s > 0 && first) throw new Error('parentheses with nothing in front start the line: "' + src + '"');
            if (s > 0 && ts.length === 1) throw new Error('one term in parentheses after a plus sign: "' + src + '"');
            return { t: 'P', k: s, bare: true, dot: false, inner: ts };
        }
        if (isInt(peek()) && tk[p + 1] === '(') {
            k = +tk[p++]; p++; ts = inner(); take(')');
            if (k < 2) throw new Error('the number in front of parentheses is 2 or more: "' + src + '"');
            return { t: 'P', k: s * k, bare: false, dot: false, inner: ts };
        }
        if (isInt(peek()) && tk[p + 1] === '*') {
            k = +tk[p++]; p++;
            if (k < 2) throw new Error('the number in front of a multiplication sign is 2 or more: "' + src + '"');
            if (peek() === '(') { p++; ts = inner(); take(')'); if (ts.length !== 1 || ts[0].c > 0) throw new Error('after a multiplication sign, parentheses hold one negative term: "' + src + '"'); }
            else { if (peek() === '-') throw new Error('a negative term after a multiplication sign goes in parentheses: "' + src + '"'); ts = [term(1)]; }
            if (ts[0].mono === '') throw new Error('a product of two plain numbers belongs to arithmetic: "' + src + '"');
            return { t: 'P', k: s * k, bare: false, dot: true, inner: ts };
        }
        return term(s);
    }
    while (p < tk.length) {
        sign = 1;
        if (peek() === '-') { sign = -1; p++; } else if (peek() === '+') { if (first) throw new Error('a plus sign at the start: "' + src + '"'); p++; }
        else if (!first) throw new Error('a sign is missing in "' + src + '"');
        items.push(chunk(sign)); first = false;
    }
    if (!items.length) throw new Error('nothing to read in "' + src + '"');
    return items;
}
function signNote(a, b) {
    if (a > 0 && b > 0) return '';
    return (a < 0) !== (b < 0) ? ' The signs differ, so the product is negative.' : ' The signs match, so the product is positive.';
}
var GOAL = {
    put: 'Substitute. Write each value in parentheses.', mul: 'Multiply the numbers.', dist: 'Distribute.', drop: 'Drop the parentheses.',
    group: 'Put like terms next to each other.', combine: 'Combine like terms.', terms: 'Write each term with its sign.',
    coef: 'Name the coefficient.', konst: 'Name the constant term.'
};
var FADE = {
    mul: 'Multiply the numbers. The letter stays.',
    combine: 'Combine like terms: add the coefficients of each kind of term.'
};
/* the wrong ways of combining unlike terms: everything into the first kind of letter term; the letter terms
   into one; the letter terms into a term with every letter */
function unlikeVariants(items) {
    var kinds = items.filter(function (t) { return t.c !== 0; }), vars = kinds.filter(function (t) { return t.mono !== ''; }), out = [], seen = {};
    var konst = kinds.filter(function (t) { return t.mono === ''; })[0], all = 0, sumV = 0;
    if (kinds.length < 2 || !vars.length) return out;
    kinds.forEach(function (t) { all += t.c; });
    vars.forEach(function (t) { sumV += t.c; });
    function add(list) {
        var key = JSON.stringify(polyOf(list));
        if (list.some(function (t) { return t.c === 0; }) || seen[key] || polyEq(polyOf(list), polyOf(items))) return;
        seen[key] = true; out.push(list);
    }
    add([T(all, vars[0].mono)]);
    if (vars.length > 1) {
        add([T(sumV, vars[0].mono)].concat(konst ? [T(konst.c, '')] : []));
        add([T(sumV, vars.map(function (t) { return t.mono; }).reduce(monoTimes))].concat(konst ? [T(konst.c, '')] : []));
    }
    return out;
}
/* solveExpr(prob, inj) gives { start, steps, concl, check, sites, injectedAt }.  Each step has type, move (the
   full sentence), plain (the sentence Find the Mistake prints), goal (the short label of a Quick Check), fade
   (the label of a faded example when the move names a result, else null), work, res and made (the places of the
   terms the move produced or moved, where a blank can sit).
   inj names one mistake to make on the way: { key, at } makes it at the at-th place where it can happen ('all'
   for every place), and { key, step } makes it at the step with that number, if it can happen there. */
function solveExpr(prob, inj) {
    var items = clone(prob.items), steps = [], sites = {}, injectedAt = null, uids = 0, guard = 0, said = {};
    function once(text) { if (said[text]) return ''; said[text] = true; return text; }
    function row() { return { L: linePieces(items), R: null }; }
    function hit(key) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        var yes = inj.step != null ? inj.step === steps.length : (inj.at === 'all' || inj.at === sites[key] - 1);
        if (yes && injectedAt == null) injectedAt = steps.length;
        return yes;
    }
    function push(type, move, plain, fade, work, made) {
        steps.push({ type: type, move: move, plain: plain || move, goal: GOAL[type], fade: fade || null, work: work || null, res: row(), made: made });
    }
    var start = row();

    /* 1. the parentheses, from the left */
    for (;;) {
        var at = -1, i;
        for (i = 0; i < items.length; i++) if (items[i].t === 'P') { at = i; break; }
        if (at < 0) break;
        if (++guard > 12) throw new Error('too many steps in "' + prob.src + '"');
        var pch = items[at], k = pch.k, neg = k < 0, unit = Math.abs(k) === 1, kTex = String(k), made = [], prods, move, work, j;
        if (pch.inner.length === 1) {                        /* a number times one term */
            var t = pch.inner[0], c = k * t.c;
            move = unit ? 'Take the opposite of ' + m(termTex(t.c, t.mono)) + '.' + (t.c < 0 ? ' The opposite of a negative term is positive.' : '')
                : 'Multiply the numbers: ' + m((neg ? kTex : k) + ' \\cdot ' + (t.c < 0 ? '(' + t.c + ')' : t.c)) + ' is ' + m(c) + '. The ' + m(monoTex(t.mono)) + ' stays.' + signNote(k, t.c);
            if ((neg || t.c < 0) && hit('prodSign')) c = -c;
            items.splice(at, 1, T(c, t.mono, ++uids));
            push('mul', move, unit ? 'Take the opposite.' : 'Multiply the numbers. The ' + m(monoTex(t.mono)) + ' stays.', unit ? 'Take the opposite of the term in parentheses.' : FADE.mul, null, [at]);
            continue;
        }
        if (k === 1) {                                       /* parentheses after a plus sign */
            prods = pch.inner.map(function (t2) { return T(t2.c, t2.mono, ++uids); });
            items.splice.apply(items, [at, 1].concat(prods));
            push('drop', 'The parentheses follow a plus sign, so drop them. Each term inside keeps its sign.', null, null, null, []);
            continue;
        }
        var doNeg = neg && hit('negDist'), doFirst = !doNeg && !unit && hit('firstOnly');
        prods = pch.inner.map(function (t2, n) {
            var c2 = k * t2.c;
            if (n > 0 && doNeg) c2 = Math.abs(k) * t2.c;
            if (n > 0 && doFirst) c2 = t2.c;
            if (!doNeg && !doFirst && !unit && (neg || t2.c < 0) && hit('prodSign')) c2 = -c2;
            return T(c2, t2.mono, ++uids);
        });
        work = linePieces(items.slice(0, at)).concat(pch.inner.map(function (t2) {
            return { s: 1, tex: (neg ? '(' + kTex + ')' : kTex) + '(' + termTex(t2.c, t2.mono) + ')' };
        }), linePieces(items.slice(at + 1)));
        if (unit) { kTex = '-1'; work = linePieces(items.slice(0, at)).concat(pch.inner.map(function (t2) { return { s: 1, tex: '(-1)(' + termTex(t2.c, t2.mono) + ')' }; }), linePieces(items.slice(at + 1))); }
        move = unit ? 'Distribute the negative sign: multiply each term inside the parentheses by ' + m('-1') + '.'
            : (neg && at > 0 ? once('The minus sign in front goes with the ' + m(Math.abs(k)) + '. ') : '') + 'Distribute the ' + m(kTex) + ': multiply each term inside the parentheses by ' + m(kTex) + '.';
        items.splice.apply(items, [at, 1].concat(prods));
        for (j = 0; j < prods.length; j++) made.push(at + j);
        push('dist', move, null, null, { L: work, R: null }, made);
    }

    /* 2. like terms next to each other, when they are not */
    var kinds = [], split = false, last = null;
    items.forEach(function (t) { if (kinds.indexOf(t.mono) === -1) kinds.push(t.mono); else if (last !== t.mono) split = true; last = t.mono; });
    if (split) {
        var order = kinds.slice().sort(kindOrder), sorted = [], moved = [];
        order.forEach(function (kd) { items.forEach(function (t, n) { if (t.mono === kd) sorted.push({ t: t, from: n }); }); });
        sorted.forEach(function (e, n) {
            if (e.from === n) return;
            moved.push(n);
            if (e.t.c < 0 && e.from > 0 && hit('signLost')) e.t.c = -e.t.c;      /* the term goes without the minus sign in front of it */
        });
        items = sorted.map(function (e) { return e.t; });
        push('group', 'Put like terms next to each other. Each term keeps the sign in front of it.', null, null, null, moved);
    }

    /* 3. like terms combined */
    var count = {}, any = items.some(function (t) { return t.c === 0; });
    items.forEach(function (t) { count[t.mono] = (count[t.mono] || 0) + 1; if (count[t.mono] > 1) any = true; });
    if (any) {
        var seenK = [], parts = [], wk = [], out = [], madeC = [], zeroOne = false, gone = [];
        items.forEach(function (t) { if (seenK.indexOf(t.mono) === -1) seenK.push(t.mono); });
        seenK.forEach(function (kd) {
            var ts = items.filter(function (t) { return t.mono === kd; }), sum = 0, coefs, shown;
            if (ts.length === 1) { wk.push(termPiece(ts[0])); if (ts[0].c !== 0) out.push(ts[0]); return; }
            ts.forEach(function (t) { sum += t.c; });
            coefs = ts.map(function (t, n) { return n === 0 ? String(t.c) : (t.c < 0 ? ' - ' : ' + ') + Math.abs(t.c); }).join('');
            wk.push({ s: 1, tex: kd === '' ? '(' + coefs + ')' : '(' + coefs + ')' + monoTex(kd) });
            parts.push(m(termsTex(ts)) + ' is ' + m(sum === 0 ? '0' : termTex(sum, kd)));
            if (sum === 0 && kd !== '') gone.push(kd);
            shown = sum;
            /* a letter with no number in front counted as nothing, beside a term that shows its number */
            if (kd !== '' && ts.some(function (t) { return Math.abs(t.c) === 1; }) && ts.some(function (t) { return Math.abs(t.c) !== 1; }) && hit('coefOne')) {
                shown = 0; ts.forEach(function (t) { if (Math.abs(t.c) !== 1) shown += t.c; });
            }
            if (shown !== 0) { madeC.push(out.length); out.push(T(shown, kd, ++uids)); } else zeroOne = true;
        });
        var vars = unlikeVariants(out), v;
        for (v = 0; v < vars.length; v++) if (hit('unlike')) { out = vars[v].map(function (t) { return T(t.c, t.mono, ++uids); }); madeC = out.map(function (t, n) { return n; }); break; }
        if (!out.length) { out = [T(0, '', ++uids)]; madeC = [0]; }
        items = out;
        push('combine', 'Combine like terms. ' + (parts.length === 2 ? parts.join(', and ') : listWords(parts)) + '.' +
            (gone.length && out.length && !(out.length === 1 && out[0].c === 0) ? ' No ' + listWords(gone.map(function (kd) { return m(monoTex(kd)); })) + ' term is left.' : ''),
            'Combine like terms.', FADE.combine, { L: wk, R: null }, madeC);
    }
    return { start: start, steps: steps, concl: { kind: 'expr', value: polyOf(items), items: items }, check: null, sites: sites, injectedAt: injectedAt };
}
var EXPR_KEYS = ['negDist', 'firstOnly', 'prodSign', 'signLost', 'coefOne', 'unlike'];

/* =====================================================================================================
   A VALUE TO FIND.  The text before the semicolon is read into the tree the signed-number model works on
   (see signed.js), with a letter ({ t: 'V', name }) wherever a number could stand.
   ===================================================================================================== */
function N(v, par) { return { t: 'N', v: v, par: !!par }; }
function single(lv) { return lv.xs.length === 1 && lv.xs[0].t === 'N'; }
function parseEval(src) {
    var halves = src.split(';'), tk, p = 0, name = null, vals = {}, order = [], used = {};
    if (halves.length !== 2) throw new Error('one semicolon goes between the expression and its values: "' + src + '"');
    tk = tokens(halves[0], /\s*(frac|\d+|[A-Za-z]|[-+*\/^(),=])/y);
    function peek() { return tk[p]; }
    function take(t) { if (tk[p] !== t) throw new Error('expected ' + t + ' in "' + src + '"'); p++; }
    function power(base, neg) {
        var t = peek();
        if (!isInt(t)) throw new Error('a power needs a whole-number exponent: "' + src + '"');
        p++;
        if (+t < 2 || +t > 3) throw new Error('exponents here are 2 or 3: "' + src + '"');
        return { t: 'P', b: base, e: +t, neg: neg };
    }
    function level() {
        var lv = { xs: [operand(true)], ops: [] }, t;
        for (;;) {
            t = peek();
            if (t === '+' || t === '-' || t === '*' || t === '/') { p++; lv.ops.push({ o: t, jux: false }); lv.xs.push(operand(false)); }
            else if (t === '(' || isLetter(t)) {
                if (lv.ops.length && lv.ops[lv.ops.length - 1].o === '/') throw new Error('write the multiplication sign after a division: "' + src + '"');
                lv.ops.push({ o: '*', jux: true }); lv.xs.push(operand(false));
            } else break;
        }
        return lv;
    }
    function operand(first) {
        var neg = false, t = peek(), lv, inner, top, bot, v;
        if (t === '-') {
            if (!first) throw new Error('a negative number after an operation goes in parentheses: "' + src + '"');
            neg = true; p++; t = peek();
        }
        if (isInt(t)) {
            p++;
            if (peek() === '^') { p++; return power(N(+t), neg); }
            return N(neg ? -(+t) : +t);
        }
        if (isLetter(t)) {
            p++; v = { t: 'V', name: t }; used[t] = true;
            if (peek() === '^') { p++; return power(v, neg); }
            return neg ? { t: 'O', x: v } : v;
        }
        if (t === '(') {
            p++; lv = level(); take(')');
            inner = single(lv) ? N(lv.xs[0].v, true) : { t: 'G', 'in': lv };
            if (inner.t === 'N' && inner.v >= 0) throw new Error('parentheses around a number that is not negative: "' + src + '"');
            if (peek() === '^') { p++; return power(inner, neg); }
            if (neg) throw new Error('a minus sign in front of parentheses is not read in a value to find: "' + src + '"');
            return inner;
        }
        if (t === 'frac') {
            if (neg) throw new Error('a minus sign in front of a fraction bar is not read: "' + src + '"');
            p++; take('('); top = level(); take(','); bot = level(); take(')');
            return { t: 'F', top: top, bot: bot };
        }
        throw new Error('cannot read "' + src + '"');
    }
    if (isLetter(tk[0]) && tk[1] === '=') { name = tk[0]; p = 2; }
    var tree = level();
    if (p !== tk.length) throw new Error('cannot read the end of "' + halves[0] + '"');
    halves[1].split(',').forEach(function (part) {
        var mm = part.match(/^\s*([A-Za-z])\s*=\s*(-?\d+)\s*$/);
        if (!mm) throw new Error('a value is written as x = -2: "' + src + '"');
        if (vals[mm[1]] != null) throw new Error('two values for one letter: "' + src + '"');
        if (Math.abs(+mm[2]) > MOST) throw new Error('a value is from -' + MOST + ' to ' + MOST + ': "' + src + '"');
        vals[mm[1]] = +mm[2]; order.push(mm[1]);
    });
    Object.keys(used).forEach(function (l) { if (vals[l] == null) throw new Error('no value for ' + l + ' in "' + src + '"'); });
    order.forEach(function (l) { if (!used[l]) throw new Error('a value for ' + l + ', which is not in "' + src + '"'); if (l === name) throw new Error('a value for the letter the formula gives: "' + src + '"'); });
    return { name: name, tree: tree, vals: vals, order: order };
}
/* every level of a tree, the inner ones included */
function eachLevel(lv, fn) {
    fn(lv);
    lv.xs.forEach(function (x) {
        if (x.t === 'G') eachLevel(x['in'], fn);
        else if (x.t === 'P' && x.b.t === 'G') eachLevel(x.b['in'], fn);
        else if (x.t === 'F') { eachLevel(x.top, fn); eachLevel(x.bot, fn); }
    });
}
/* the tree with each value in place of its letter.  A number that came from a letter is marked sub and has a
   uid from 1001 up, so that a blank can stand for it on the first line and be repeated on later lines. */
function substitute(prob, vals) {
    var tree = clone(prob.tree), n = 1000;
    function put(x) { var y = N(vals[x.name], true); y.sub = x.name; y.uid = ++n; return y; }
    eachLevel(tree, function (lv) {
        lv.xs.forEach(function (x, i) {
            if (x.t === 'V') lv.xs[i] = put(x);
            else if (x.t === 'O' && x.x.t === 'V') x.x = put(x.x);
            else if (x.t === 'P' && x.b.t === 'V') x.b = put(x.b);
        });
    });
    return tree;
}
/* the expression with its letters, as LaTeX */
function opTex(o) { return o === '*' ? '\\cdot' : o === '/' ? '\\div' : o; }
function algTex(lv) {
    var out = '';
    lv.xs.forEach(function (x, i) {
        var prev = i > 0 ? lv.ops[i - 1] : null, jux = !!(prev && prev.jux), t;
        if (prev && !jux) out += ' ' + opTex(prev.o) + ' ';
        if (x.t === 'N') t = (jux || (x.v < 0 && i > 0)) ? '(' + x.v + ')' : String(x.v);
        else if (x.t === 'V') t = x.name;
        else if (x.t === 'O') t = '-' + x.x.name;
        else if (x.t === 'P') t = (x.neg ? '-' : '') + (x.b.t === 'V' ? x.b.name : x.b.t === 'N' ? (x.b.v < 0 || jux ? '(' + x.b.v + ')' : String(x.b.v)) : '(' + algTex(x.b['in']) + ')') + '^{' + x.e + '}';
        else if (x.t === 'G') t = '(' + algTex(x['in']) + ')';
        else t = '\\dfrac{' + algTex(x.top) + '}{' + algTex(x.bot) + '}';
        out += t;
    });
    return out;
}
/* the first line: every value in parentheses, in the place of its letter */
function subPieces(lv, out, made) {
    function num(x) {
        var p = { tex: String(x.v), val: x.v };
        if (x.uid != null) p.uid = x.uid;
        if (x.sub) made.push(out.length);
        out.push(p);
    }
    function wrapped(x, need) { if (need) out.push(lit('(')); num(x); if (need) out.push(lit(')')); }
    lv.xs.forEach(function (x, i) {
        var prev = i > 0 ? lv.ops[i - 1] : null, jux = !!(prev && prev.jux);
        if (prev && !jux) out.push({ tex: opTex(prev.o), op: true });
        if (x.t === 'N') wrapped(x, !!x.sub || jux || (x.v < 0 && (x.par || i > 0)));
        else if (x.t === 'P') {
            if (x.neg) out.push(lit('-'));
            if (x.b.t === 'N') wrapped(x.b, !!x.b.sub || jux || x.b.v < 0);
            else { out.push(lit('(')); subPieces(x.b['in'], out, made); out.push(lit(')')); }
            out.push(lit('^{' + x.e + '}'));
        } else if (x.t === 'G') { out.push(lit('(')); subPieces(x['in'], out, made); out.push(lit(')')); }
        else if (x.t === 'O') { out.push(lit('-')); wrapped(x.x, true); }
        else out.push(lit('\\dfrac{' + subTex(x.top) + '}{' + subTex(x.bot) + '}'));
    });
}
function subTex(lv) { var out = []; subPieces(lv, out, []); return S.piecesTex(out); }

/* ---------- the slips of the first line ----------
   jux     a number next to a letter is not multiplied: the two are read as digits side by side, or added
   swap    two letters get each other's values
   oppNeg  the minus sign in front of a letter is left out when the letter's value is negative */
var SUB_KEYS = ['jux', 'swap', 'oppNeg'];
function digitsOf(a, v) { return (a < 0 ? -1 : 1) * (Math.abs(a) * Math.pow(10, String(v).length) + v); }
function subVariants(tree, prob) {
    var list = { jux: [], swap: [], oppNeg: [] }, i, j;
    eachLevel(tree, function (lv) {
        lv.xs.forEach(function (x, n) {
            var y = lv.xs[n + 1];
            if (lv.ops[n] && lv.ops[n].jux && x.t === 'N' && !x.sub && y.t === 'N' && y.sub) {
                if (y.v >= 0) list.jux.push({ lv: lv, i: n, how: 'digits' });
                list.jux.push({ lv: lv, i: n, how: 'add' });
            }
            if (x.t === 'O' && x.x.sub && x.x.v < 0) list.oppNeg.push({ lv: lv, i: n });
        });
    });
    for (i = 0; i < prob.order.length; i++) for (j = i + 1; j < prob.order.length; j++)
        if (prob.vals[prob.order[i]] !== prob.vals[prob.order[j]]) list.swap.push({ a: prob.order[i], b: prob.order[j] });
    return list;
}
function applyVariant(tree, prob, key, v) {
    if (key === 'jux') {
        if (v.how === 'digits') { v.lv.xs.splice(v.i, 2, N(digitsOf(v.lv.xs[v.i].v, v.lv.xs[v.i + 1].v))); v.lv.ops.splice(v.i, 1); }
        else v.lv.ops[v.i] = { o: '+', jux: false };
    } else if (key === 'oppNeg') v.lv.xs[v.i] = v.lv.xs[v.i].x;
    else eachLevel(tree, function (lv) {
        function turn(x) { if (x.sub === v.a) { x.v = prob.vals[v.b]; x.sub = v.b; } else if (x.sub === v.b) { x.v = prob.vals[v.a]; x.sub = v.a; } }
        lv.xs.forEach(function (x) { if (x.t === 'N') turn(x); else if (x.t === 'O') turn(x.x); else if (x.t === 'P' && x.b.t === 'N') turn(x.b); });
    });
}
function valueWords(prob) {
    return listWords(prob.order.map(function (l) { return m(l + ' = ' + prob.vals[l]); }));
}
function subMove(prob) {
    var counts = {};
    eachLevel(prob.tree, function (lv) { lv.xs.forEach(function (x) { var v = x.t === 'V' ? x : x.t === 'O' ? x.x : x.t === 'P' && x.b.t === 'V' ? x.b : null; if (v) counts[v.name] = (counts[v.name] || 0) + 1; }); });
    return 'Substitute: write ' + listWords(prob.order.map(function (l) { return m('(' + prob.vals[l] + ')') + ' in place of ' + (counts[l] > 1 ? 'each ' : '') + m(l); })) + '.';
}
function solveEval(prob, inj) {
    var tree = substitute(prob, prob.vals), sites = {}, mine = false, list, key, k, v, r, made = [], L0 = [], sInj = null, guard = 0;
    list = subVariants(tree, prob);
    SUB_KEYS.forEach(function (name) { if (list[name].length) sites[name] = list[name].length; });
    if (inj && SUB_KEYS.indexOf(inj.key) !== -1) {
        key = inj.key;
        if (inj.at === 'all') {                              /* every place, each in the first way that fits it */
            while ((v = subVariants(tree, prob)[key][0]) && ++guard < 12) { applyVariant(tree, prob, key, v); mine = true; if (key === 'swap') break; }
        } else {
            k = inj.step != null ? (inj.step === 0 ? 0 : -1) : inj.at;
            if (list[key][k]) { applyVariant(tree, prob, key, list[key][k]); mine = true; }
        }
    } else if (inj) sInj = inj.step != null ? { key: inj.key, step: inj.step - 1 } : inj;
    subPieces(tree, L0, made);
    r = S.solve({ src: prob.src, tree: tree }, sInj);
    Object.keys(r.sites).forEach(function (name) { sites[name] = r.sites[name]; });
    var move = subMove(prob), first = { type: 'put', move: move, plain: move, goal: GOAL.put, fade: GOAL.put, work: null, res: { L: L0, R: null }, made: made };
    return { start: prob.name ? { L: [lit(prob.name)], R: [lit(algTex(prob.tree))] } : { L: [lit(algTex(prob.tree))], R: null },
        steps: [first].concat(r.steps), concl: r.concl, check: null, sites: sites,
        injectedAt: mine ? 0 : (r.injectedAt != null ? r.injectedAt + 1 : null), tree: tree };
}

/* =====================================================================================================
   A PART TO NAME: the coefficient of a kind of term, or the constant term
   ===================================================================================================== */
function parsePart(src) {
    var mm = src.match(/^\s*(coef|const)\(\s*(?:([A-Za-z](?:\^\d)?)\s*,)?(.*)\)\s*$/), items, want, hitT;
    if (!mm) throw new Error('cannot read "' + src + '"');
    if ((mm[1] === 'coef') !== (mm[2] != null)) throw new Error('coef names a letter and const does not: "' + src + '"');
    items = parseExpr(mm[3]);
    if (items.some(function (t) { return t.t !== 'T'; })) throw new Error('the expression of a part to name has no parentheses: "' + src + '"');
    if (items.length < 2) throw new Error('a part is named in an expression of two or more terms: "' + src + '"');
    want = mm[1] === 'coef' ? monoKey(monoPowers(mm[2])) : '';
    hitT = items.filter(function (t) { return t.mono === want; });
    if (hitT.length !== 1) throw new Error('one term of that kind, no more and no fewer: "' + src + '"');
    if (Object.keys(polyOf(items)).length !== items.length) throw new Error('like terms in an expression whose parts are named: "' + src + '"');
    return { items: items, want: want, what: mm[1] === 'coef' ? 'coef' : 'konst' };
}
var PART_KEYS = ['signLost', 'coefOne', 'otherTerm'];
function solvePart(prob, inj) {
    var items = prob.items, target = items.filter(function (t) { return t.mono === prob.want; })[0], c = target.c, sites = {}, injectedAt = null, list = [], made = [], shown = c, move;
    function hit(key, step) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        var yes = inj.step != null ? inj.step === step : (inj.at === 'all' || inj.at === sites[key] - 1);
        if (yes && injectedAt == null) injectedAt = step;
        return yes;
    }
    items.forEach(function (t, i) {
        if (i > 0) list.push(lit(',\\quad'));
        made.push(list.length);
        list.push({ tex: termTex(t.c, t.mono), val: { c: t.c, mono: t.mono }, uid: i + 1 });
    });
    if (c < 0 && hit('signLost', 1)) shown = -c;
    else if (prob.what === 'coef' && Math.abs(c) === 1 && hit('coefOne', 1)) shown = 0;
    else items.forEach(function (t) { if (t !== target && Math.abs(t.c) !== Math.abs(c) && hit('otherTerm', 1)) shown = t.c; });
    if (prob.what === 'coef') {
        move = 'The coefficient of ' + m(monoTex(prob.want)) + ' is the number in front of ' + m(monoTex(prob.want)) + ', with its sign.'
            + (Math.abs(c) === 1 ? ' No number is written in front, so ' + m(termTex(c, prob.want)) + ' means ' + m((c < 0 ? '-' : '') + '1' + monoTex(prob.want)) + '.' : '');
    } else move = 'The constant term is the term with no letter, with its sign.';
    return { start: { L: [lit(termsTex(items))], R: null },
        steps: [{ type: 'terms', move: 'Write each term with the sign in front of it.', plain: 'Write each term with the sign in front of it.', goal: GOAL.terms, fade: null, work: null, res: { L: list, R: null, noEq: true }, made: made },
                { type: prob.what, move: move, plain: move, goal: prob.what === 'coef' ? 'Name the coefficient of ' + m(monoTex(prob.want)) + '.' : GOAL.konst, fade: null, work: null, res: { L: [{ tex: String(shown), val: shown, uid: 100 }], R: null, noEq: true }, made: [0] }],
        concl: { kind: 'one', value: F(shown) }, check: null, sites: sites, injectedAt: injectedAt };
}

/* =====================================================================================================
   A PROBLEM
   ===================================================================================================== */
var MADE = {};
function make(src) {
    if (MADE[src]) return MADE[src];
    var prob, q, res;
    if (/^\s*(coef|const)\(/.test(src)) { q = parsePart(src); prob = { kind: 'part', src: src, v: 'x', items: q.items, want: q.want, what: q.what }; }
    else if (src.indexOf(';') !== -1) { q = parseEval(src); prob = { kind: 'eval', src: src, v: 'x', name: q.name, tree: q.tree, vals: q.vals, order: q.order }; }
    else if (!/[A-Za-z]/.test(src.replace(/frac/g, ''))) prob = { kind: 'value', src: src, v: 'x', sp: S.make(src) };
    else prob = { kind: 'expr', src: src, v: 'x', items: parseExpr(src) };
    res = solve(prob);
    if (!res.steps.length) throw new Error('nothing to work out in "' + src + '"');
    if (prob.kind === 'eval' && res.steps.length < 2) throw new Error('nothing to work out after the values are in: "' + src + '"');
    MADE[src] = prob;
    return prob;
}
function solve(prob, inj) {
    if (prob.kind === 'value') return S.solve(prob.sp, inj);
    if (prob.kind === 'eval') return solveEval(prob, inj);
    if (prob.kind === 'part') return solvePart(prob, inj);
    return solveExpr(prob, inj);
}
function stem(prob) {
    if (prob.kind === 'value') return S.stem(prob.sp);
    if (prob.kind === 'eval') return (prob.name ? prob.name + ' = ' : '') + algTex(prob.tree);
    return termsTex(prob.items);
}
/* the problem in one line, for the places that print no prompt over it (the printable worksheet, Find the Mistake) */
function stemHtml(prob) {
    if (prob.kind === 'eval') return m(stem(prob)) + ' when ' + valueWords(prob);
    if (prob.kind === 'part') return (prob.what === 'coef' ? 'The coefficient of ' + m(monoTex(prob.want)) + ' in ' : 'The constant term of ') + m(stem(prob));
    return m(stem(prob));
}
function prompt(prob, q) {
    if (q && q.kind === 'word') return '';             /* a story says what it asks for */
    if (prob.kind === 'eval') return prob.name ? 'Find ' + m(prob.name) + ' when ' + valueWords(prob) + '.' : 'Find the value when ' + valueWords(prob) + '.';
    if (prob.kind === 'part') return prob.what === 'coef' ? 'Name the coefficient of ' + m(monoTex(prob.want)) + '.' : 'Name the constant term.';
    return prob.kind === 'expr' ? TXT.simplify : TXT.findValue;
}
function startLabel(prob) {
    if (prob.kind === 'eval') return (prob.name ? 'Start with the formula.' : 'Start with the expression.') + ' Here ' + valueWords(prob) + '.';
    return TXT.startEq;
}
function label(prob) {
    if (prob.kind === 'eval') return prob.name ? prob.name + ' =' : '=';
    if (prob.kind === 'part') return prob.what === 'coef' ? '\\text{coefficient} =' : '\\text{constant} =';
    return '=';
}
function answerTex(prob) {
    var c = solve(prob).concl;
    if (c.kind === 'expr') return termsTex(c.items);
    return (prob.kind === 'eval' && prob.name ? prob.name + ' = ' : '') + F.tex(c.value);
}

/* ---------- what a student types ----------
   A number: an optional sign and digits, as on Sheet 1.  An expression: terms with a sign between them, such
   as -2x + 10, 3x^2 - x or 5xy.  Parentheses are not read in an expression, because removing them is the
   exercise.  The result keeps how many terms were typed, so that 2x + 6 - 4x + 4 can be told from -2x + 10. */
function readExprText(raw) {
    var s = String(raw == null ? '' : raw).replace(/[\u2212\u2013]/g, '-').replace(/\u00b2/g, '^2').replace(/\u00b3/g, '^3').replace(/\s+/g, '').toLowerCase();
    s = s.replace(/\.$/, '').replace(/\+-/g, '-').replace(/(\d)[*\u00b7\u22c5]([a-z])/g, '$1$2');     /* a period at the end, + -2x, 2*x */
    var re = /([+-]?)(\d{1,6})?((?:[a-z](?:\^\d)?)*)/y, pos = 0, mm, poly = {}, n = 0, first = true, pw, c;
    if (s === '') return null;
    while (pos < s.length) {
        re.lastIndex = pos; mm = re.exec(s);
        if (!mm || mm[0] === '') return null;
        if (!first && !mm[1]) return null;                   /* two terms need a sign between them */
        if (mm[2] == null && !mm[3]) return null;            /* a sign with nothing after it */
        pw = monoPowers(mm[3]);
        if (Object.keys(pw).some(function (l) { return pw[l] > 9; })) return null;
        c = (mm[1] === '-' ? -1 : 1) * (mm[2] == null ? 1 : +mm[2]);
        var key = monoKey(pw);
        poly[key] = (poly[key] || 0) + c; n++;
        pos = re.lastIndex; first = false;
    }
    Object.keys(poly).forEach(function (k) { if (poly[k] === 0) delete poly[k]; });
    var ks = Object.keys(poly), hasVar = ks.some(function (k) { return k !== ''; });
    return { poly: poly, terms: n, hasVar: hasVar, c: F(hasVar ? 1 : 0), k: F(poly[''] || 0), dec: false };
}
function readAnswer(raw, prob) {
    if (prob && prob.kind !== 'expr') {
        if (prob.kind === 'eval' && prob.name) raw = String(raw == null ? '' : raw).replace(new RegExp('^\\s*' + prob.name + '\\s*=', 'i'), '');      /* A = 15 */
        var t = S.readAnswer(raw);
        if (t) { t.poly = {}; if (t.k.d === 1 && t.k.n !== 0) t.poly[''] = t.k.n; t.terms = 1; }
        return t;
    }
    return readExprText(raw);
}
/* a blank holds one number or one term: 3 - 8 or 4x + 2x typed in a blank is the work, not its result */
function readBlank(raw) { var t = readExprText(raw); return t && t.terms === 1 ? t : null; }
function typedPoly(typed) { return typed && typed.poly ? typed.poly : null; }

/* ---------- the wrong answers that named mistakes produce ---------- */
function runsOf(prob, base, keys, each) {
    keys.forEach(function (key) {
        var n = base.sites[key] || 0, ats = [], i;
        for (i = 0; i < n; i++) ats.push(i);
        if (n > 1) ats.push('all');
        ats.forEach(function (at) {
            var r;
            try { r = solve(prob, { key: key, at: at }); } catch (e) { return; }
            if (r.injectedAt != null) each(key, at, r);
        });
    });
}
function keysOf(prob) {
    return prob.kind === 'expr' ? EXPR_KEYS : prob.kind === 'part' ? PART_KEYS : prob.kind === 'eval' ? S.VALUE_KEYS.concat(SUB_KEYS) : S.VALUE_KEYS;
}
function mistakes(prob) {
    if (prob.kind === 'value') return S.mistakes(prob.sp);
    var base = solve(prob), out = [], isExpr = prob.kind === 'expr';
    function same(a, b) { return isExpr ? polyEq(a, b) : F.eq(a, b); }
    function add(key, at, value) {
        if (same(value, base.concl.value)) return;
        if (out.some(function (o) { return same(o.ans.value, value); })) return;
        out.push({ key: key, at: at, ans: { kind: base.concl.kind, value: value } });
    }
    runsOf(prob, base, keysOf(prob).filter(function (k) { return k !== 'unlike'; }), function (key, at, r) { add(key, at, r.concl.value); });
    if (isExpr) {
        unlikeVariants(base.concl.items).forEach(function (list, i) { add('unlike', i, polyOf(list)); });
        if (Object.keys(base.concl.value).length) add('opposite', 0, polyNeg(base.concl.value));
    } else if (base.concl.value.n !== 0) add('opposite', 0, F.neg(base.concl.value));
    return out;
}
/* grade(prob, given): given is { kind: 'one', typed } or { kind: 'expr', typed }, with typed from readAnswer.
   Gives { ok, key }: key names the mistake when the wrong answer is a known one.  An expression that equals the
   answer but still has like terms to combine is not finished, and is named so. */
function grade(prob, given) {
    if (prob.kind === 'value') return S.grade(prob.sp, given);
    var base = solve(prob).concl, list = mistakes(prob), i, tp;
    if (base.kind === 'expr') {
        tp = typedPoly(given.typed);
        if (given.kind !== 'expr' || !tp) return { ok: false, key: null };
        if (polyEq(tp, base.value)) return given.typed.terms > Math.max(1, Object.keys(base.value).length) ? { ok: false, key: 'notDone' } : { ok: true, key: null };
        for (i = 0; i < list.length; i++) if (polyEq(tp, list[i].ans.value)) return { ok: false, key: list[i].key };
        return { ok: false, key: null };
    }
    if (given.kind !== 'one') return { ok: false, key: null };
    if (given.typed === undefined) return { ok: true, key: null };
    if (AF.numMatch(given.typed, base.value)) return { ok: true, key: null };
    for (i = 0; i < list.length; i++) if (AF.numMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
    return { ok: false, key: null };
}

/* ---------- blanks: one number or one term of one line for the student to fill in ----------
   blank(prob, stepIndex, side, idx) gives { value, wrong, numOnly, made }.  value is a number, or a term
   { c, mono }; wrong lists what named mistakes, made at that step or (in arithmetic) an earlier one, would put there. */
function asTerm(v) { return typeof v === 'number' ? { c: v, mono: '' } : v; }
function sameTerm(a, b) { return a.c === b.c && (a.mono === b.mono || a.c === 0); }
function blank(prob, stepIndex, side, idx) {
    var base = solve(prob), st = base.steps[stepIndex], wrong = [], p, value, info;
    if (!st) throw new Error('no step ' + stepIndex + ' in ' + prob.src);
    p = side === 'L' ? st.res.L[idx] : null;
    if (!p || p.val == null) throw new Error('no number or term at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
    if (prob.kind === 'value') return S.blank(prob.sp, stepIndex, side, idx);
    if (prob.kind === 'eval' && stepIndex > 0) {
        info = S.blank({ src: prob.src, tree: base.tree }, stepIndex - 1, side, idx);
        return info;
    }
    value = asTerm(p.val);
    function add(key, val) {
        val = asTerm(val);
        if (sameTerm(val, value)) return;
        if (wrong.some(function (w) { return sameTerm(asTerm(w.value), val); })) return;
        wrong.push({ key: key, value: typeof p.val === 'number' ? val.c : val });
    }
    if (prob.kind === 'eval') {                              /* the value of another letter in this place */
        prob.order.forEach(function (l) { add('swap', prob.vals[l]); });
    } else if (prob.kind === 'part') {
        if (stepIndex === 0) { if (value.c < 0) add('signLost', { c: -value.c, mono: value.mono }); }
        else mistakes(prob).forEach(function (w) { if (w.key !== 'opposite') add(w.key, w.ans.value.n); });
    } else {
        EXPR_KEYS.forEach(function (key) {
            var r, rs, q;
            try { r = solve(prob, { key: key, step: stepIndex }); } catch (e) { return; }
            if (r.injectedAt !== stepIndex || !r.steps[stepIndex]) return;
            rs = r.steps[stepIndex].res.L;
            q = rs.length === st.res.L.length ? rs[idx] : rs.filter(function (x) { return x.val && x.val.mono === value.mono; })[0];
            if (q && q.val) add(key, q.val);
        });
    }
    if (value.c !== 0) add('opposite', { c: -value.c, mono: value.mono });
    return { value: p.val, wrong: wrong, numOnly: value.mono === '', made: st.made.indexOf(idx) !== -1 };
}
/* gradeBlank(prob, stepIndex, side, idx, typed): typed is what readAnswer made of the student's entry. */
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), tp = typedPoly(typed), i;
    function fits(v) { var t = asTerm(v), want = {}; if (t.c !== 0) want[t.mono] = t.c; return polyEq(tp, want); }
    if (!tp) return { ok: false, key: null };
    if (fits(info.value)) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (fits(info.wrong[i].value)) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- the shape of a problem: the moves its chain needs, in order ---------- */
function shape(prob) {
    var r = solve(prob);
    return r.steps.map(function (s) { return s.type; }).join('>') + '|' + r.concl.kind;
}

/* the words the page engine prints that differ on this sheet */
var TXT = {
    unreadable: 'Enter one number, such as 12 or -7.',
    unreadableExpr: 'Enter the simplified expression without parentheses, such as 3x - 5 or -2x + 7. Type a power with ^, as in x^2.',
    unreadableBlank: 'Fill in each blank with a number or a term, such as 12, -7, 4x or -3x.',
    startEq: 'Start with the expression.',
    startExpr: 'Start with the expression.',
    simplify: 'Simplify.',
    findValue: 'Find the value.',
    fadedPrompt: 'Fill in each blank with a number or a term. Type the sign in front when it is negative.',
    quickPrompt: 'Fill in each blank with a number or a term.',
    findFix: 'Here are the steps with that line corrected.',
    wordOff: 'Check that your expression matches the story. The steps below show one way to write it.',
    L_printWord: 'Write an expression for each problem. Then find its value or simplify it, as the problem asks. Show each step.',
    L_printOne: 'Find each value, simplify each expression, or name the part that is asked for. Show each step.'
};

AF.expr = { make: make, stem: stem, stemHtml: stemHtml, solve: solve, mistakes: mistakes, grade: grade, blank: blank, gradeBlank: gradeBlank, shape: shape, answerTex: answerTex,
    piecesTex: piecesTex, runTex: runTex, label: label, prompt: prompt, startLabel: startLabel, readAnswer: readAnswer, readBlank: readBlank, readExprText: readExprText,
    polyTex: polyTex, polyEq: polyEq, polyOf: polyOf, termTex: termTex, termsTex: termsTex, monoTex: monoTex, unlikeVariants: unlikeVariants, keysOf: keysOf,
    GOAL: GOAL, EXPR_KEYS: EXPR_KEYS, SUB_KEYS: SUB_KEYS, PART_KEYS: PART_KEYS, MOST: MOST, TXT: TXT };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
