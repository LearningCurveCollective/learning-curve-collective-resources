/* Algebra Foundations: the signed-number model (Sheet 1).
   A problem is one expression in whole numbers, written as short text:
       '-3 + 7 - (-2)'    '(-2)(3)(-4)'    '-3^2'    '(-3)^2'    '8 - 2(3 - 5)'    'frac(8 + 4, 2 - 5)'
   + - * / are the four operations (a / is written with a division sign), ^ is a power, a number in front of
   parentheses multiplies them, and frac(top, bottom) is a fraction bar.  A negative number that follows an
   operation is written in parentheses, the way the page prints it.
   The model works the expression out one operation per line, in the order the sheet teaches, and can make
   one named mistake on the way, so the page can grade a typed answer, a blank and a line of Find the Mistake.
   Pure functions with no page access, so the same file runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') AF = require('./core.js');
var F = AF.F;
var LIMIT = 100000;                         /* no line of any chain holds a number larger than this */

/* ---------- reading the text form ----------
   A level is a row of operands with an operation between each pair: { xs: [...], ops: [{ o, jux }] }.
   Operands:  N a number { v, par }    P a power { b, e, neg }    G parentheses { in }
              O the opposite of a negative number, -(-3) { x }    F a fraction bar { top, bot } */
function N(v, par) { return { t: 'N', v: v, par: !!par }; }
function single(lv) { return lv.xs.length === 1 && lv.xs[0].t === 'N'; }
function parse(src) {
    var tk = [], re = /\s*(frac|\d+|[-+*\/^(),])/y, pos = 0, m, p = 0;
    while (pos < src.length) {
        re.lastIndex = pos; m = re.exec(src);
        if (!m) { if (/^\s*$/.test(src.slice(pos))) break; throw new Error('cannot read "' + src + '" at place ' + pos); }
        tk.push(m[1]); pos = re.lastIndex;
    }
    function peek() { return tk[p]; }
    function take(t) { if (tk[p] !== t) throw new Error('expected ' + t + ' in "' + src + '"'); p++; }
    function isInt(t) { return t != null && /^\d+$/.test(t); }
    function level() {
        var lv = { xs: [plain(operand(true))], ops: [] }, t;
        for (;;) {
            t = peek();
            if (t === '+' || t === '-' || t === '*' || t === '/') { p++; lv.ops.push({ o: t, jux: false }); lv.xs.push(plain(operand(false))); }
            else if (t === '(') {
                if (lv.ops.length && lv.ops[lv.ops.length - 1].o === '/') throw new Error('write the multiplication sign after a division: "' + src + '"');
                lv.ops.push({ o: '*', jux: true }); lv.xs.push(operand(false));
            } else break;
        }
        return lv;
    }
    function plain(x) {                       /* (3) is written only where a number multiplies it, as in 2(3) */
        if (x.t === 'N' && x.par && x.v >= 0) throw new Error('parentheses around a number that is not negative: "' + src + '"');
        return x;
    }
    function power(base, neg) {
        var t = peek();
        if (!isInt(t)) throw new Error('a power needs a whole-number exponent: "' + src + '"');
        p++;
        if (+t < 2 || +t > 6) throw new Error('exponents run from 2 to 6: "' + src + '"');
        if (base.t === 'N' && base.par && base.v >= 0) throw new Error('parentheses around a base that is not negative: "' + src + '"');
        return { t: 'P', b: base, e: +t, neg: neg };
    }
    function operand(first) {
        var neg = false, t = peek(), lv, inner, top, bot;
        if (t === '-') {
            if (!first) throw new Error('a negative number after an operation goes in parentheses: "' + src + '"');
            neg = true; p++; t = peek();
        }
        if (isInt(t)) {
            p++;
            if (peek() === '^') { p++; return power(N(+t), neg); }
            return N(neg ? -(+t) : +t);
        }
        if (t === '(') {
            p++; lv = level(); take(')');
            inner = single(lv) ? N(lv.xs[0].v, true) : { t: 'G', 'in': lv };
            if (peek() === '^') { p++; return power(inner, neg); }
            if (neg) {
                if (inner.t === 'N' && inner.v < 0) return { t: 'O', x: inner };
                throw new Error('a minus sign in front of parentheses belongs to a later sheet: "' + src + '"');
            }
            return inner;
        }
        if (t === 'frac') {
            if (neg) throw new Error('a minus sign in front of a fraction bar is not read: "' + src + '"');
            p++; take('('); top = level(); take(','); bot = level(); take(')');
            return { t: 'F', top: top, bot: bot };
        }
        throw new Error('cannot read "' + src + '"');
    }
    var out = level();
    if (p !== tk.length) throw new Error('cannot read the end of "' + src + '"');
    return out;
}
function clone(o) { return JSON.parse(JSON.stringify(o)); }

/* ---------- writing a level ----------
   A row is a list of pieces.  A number is its own piece (with val), so a blank can take its place;
   an operation sign is a piece with op, and parentheses and exponents are plain pieces.  A number found
   on the way has a uid, which it keeps on every later line, so the page can show a copy of a blank as
   the student's own entry.  Parentheses that only a negative number needs are soft: the page leaves
   them out beside a blank, where they would give the sign away. */
function lit(tex) { return { tex: tex }; }
function opTex(o) { return o === '*' ? '\\cdot' : o === '/' ? '\\div' : o; }
function copies(b, e) {
    var parts = [], i;
    for (i = 0; i < e; i++) parts.push(b < 0 ? '(' + b + ')' : String(b));
    return parts.join(b < 0 ? '' : ' \\cdot ');
}
function expandTex(x, prev) {              /* a power written out as a multiplication */
    var t = copies(x.b.v, x.e), wrap = x.neg || (prev && prev.o === '/');
    if (wrap) t = x.b.v < 0 ? '[' + t + ']' : '(' + t + ')';
    return (x.neg ? '-' : '') + t;
}
function soft(tex) { return { tex: tex, soft: true }; }       /* a parenthesis that is there only because its number is negative */
function numPiece(x, out, made) {
    var p = { tex: String(x.v), val: x.v };
    if (x.uid != null) p.uid = x.uid;                           /* the same number on a later line carries the same uid */
    if (x.fresh) made.push(out.length);
    out.push(p);
}
/* a power written out when its base was found on an earlier line: each copy is a number piece, in
   parentheses whatever its sign, so that a copy can repeat a blank without showing the sign */
function expandPieces(x, prev, out) {
    var wrap = x.neg || (prev && prev.o === '/'), i, p;
    if (x.neg) out.push(lit('-'));
    if (wrap) out.push(lit('['));
    for (i = 0; i < x.e; i++) { out.push(lit('(')); p = { tex: String(x.b.v), val: x.b.v, uid: x.b.uid }; out.push(p); out.push(lit(')')); }
    if (wrap) out.push(lit(']'));
}
function operandPieces(x, out, made, first, prev) {
    var jux = !!(prev && prev.jux), par;
    if (x.t === 'N') {
        par = jux || (x.v < 0 && (x.par || !first));
        if (par) out.push(jux ? lit('(') : soft('('));
        numPiece(x, out, made);
        if (par) out.push(jux ? lit(')') : soft(')'));
    } else if (x.t === 'P') {
        if (x.expand) { if (x.b.uid != null) expandPieces(x, prev, out); else out.push(lit(expandTex(x, prev))); return; }
        if (x.neg) out.push(lit('-'));
        if (x.b.t === 'N') {
            /* A base that follows a number with no sign between them needs its parentheses whatever its sign.
               So does a base found on an earlier line: a blank can stand for it, and a blank with an exponent
               and no parentheses would read as -3^2 once a student types -3 in it. */
            var found = x.b.uid != null, need = jux || x.b.v < 0 || found, hard = (jux && !x.neg) || found;
            if (need) out.push(hard ? lit('(') : soft('('));
            numPiece(x.b, out, made);
            if (need) out.push(hard ? lit(')') : soft(')'));
        } else { out.push(lit('(')); levelPieces(x.b['in'], out, made); out.push(lit(')')); }
        out.push(lit('^{' + x.e + '}'));
    } else if (x.t === 'G') {
        out.push(lit('(')); levelPieces(x['in'], out, made); out.push(lit(')'));
    } else if (x.t === 'O') {
        out.push(lit('-')); out.push(lit('(')); numPiece(x.x, out, made); out.push(lit(')'));
    } else {
        out.push(lit('\\dfrac{' + levelTex(x.top) + '}{' + levelTex(x.bot) + '}'));
    }
}
function levelPieces(lv, out, made) {
    lv.xs.forEach(function (x, i) {
        var prev = i > 0 ? lv.ops[i - 1] : null;
        if (prev && !prev.jux) out.push({ tex: opTex(prev.o), op: true });
        operandPieces(x, out, made, i === 0, prev);
    });
}
function piecesTex(ps) { return ps.map(function (p) { return p.tex; }).join(' '); }
function levelTex(lv) { var out = []; levelPieces(lv, out, []); return piecesTex(out); }
/* a run of pieces between two blanks: an operation sign at an edge keeps its spacing */
function runTex(run) {
    var t = piecesTex(run);
    if (run[0].op || run[0].tex.charAt(0) === '^') t = '{} ' + t;
    if (run[run.length - 1].op) t += ' {}';
    return t;
}
function clearFresh(o) {
    if (!o || typeof o !== 'object') return;
    if (Array.isArray(o)) { o.forEach(clearFresh); return; }
    delete o.fresh;
    Object.keys(o).forEach(function (k) { clearFresh(o[k]); });
}

/* ---------- the words on each line ---------- */
var WORDS = { 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six' };
var OPNAME = { '+': 'addition', '-': 'subtraction', '*': 'multiplication', '/': 'division' };
var WHERE = { top: '', paren: 'Inside the parentheses, ', ftop: 'On top of the fraction bar, ', fbot: 'Under the fraction bar, ' };
var GOAL = {
    pow: 'Work out the power.', mul: 'Multiply.', quot: 'Divide.', opp: 'Rewrite the subtraction as adding the opposite.',
    add: 'Add.', sub: 'Subtract.', neg: 'Take the opposite.'
};
function m(v) { return '$' + v + '$'; }
function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
function say(where, text) { var pre = WHERE[where]; return pre ? pre + text.charAt(0).toLowerCase() + text.slice(1) : text; }
function plainMove(o, a, b) {
    if (o === '+') return 'Add ' + m(a) + ' and ' + m(b) + '.';
    if (o === '-') return 'Subtract ' + m(b) + ' from ' + m(a) + '.';
    if (o === '*') return 'Multiply ' + m(a) + ' and ' + m(b) + '.';
    return 'Divide ' + m(a) + ' by ' + m(b) + '.';
}
function signNote(a, b, word) {            /* the reason for the sign of a product or a quotient */
    if (a === 0 || b === 0 || (a > 0 && b > 0)) return '';
    return (a < 0) !== (b < 0) ? ' The signs differ, so the ' + word + ' is negative.' : ' The signs match, so the ' + word + ' is positive.';
}
function addMove(a, b) {
    var t = plainMove('+', a, b);
    if (a < 0 && b < 0) return t + ' Both are negative, so add the sizes and keep the negative sign.';
    if (a * b < 0) return t + (Math.abs(a) === Math.abs(b) ? ' The two numbers are opposites, so their sum is ' + m(0) + '.' : ' The signs differ, so subtract the sizes and keep the sign of the number with the larger size.');
    return t;
}
/* The same sentences for a faded example: a number the student found on an earlier line is not named, and
   neither is its sign, because that number is a blank on the line above.  who(x, now, lv) names an operand;
   when several numbers of its level were found on the same line it says which one. */
var NTH = ['first', 'second', 'third', 'fourth'];
function who(x, now, lv) {
    if (x.born == null) return m(x.v);
    var same = lv.xs.filter(function (y) { return y.t === 'N' && y.born === x.born; });
    return 'the ' + (same.length > 1 ? NTH[same.indexOf(x)] + ' ' : '') + (x.born === now - 1 ? 'number you just found' : 'number you found earlier');
}
var SIGNS = ' Look at the two signs, then use the rule for adding that fits them.';
var COUNT = ' Count the negatives to find the sign.';
/* whole is true when the two numbers are all that the line above holds */
function fadeBinary(o, a, b, now, lv, whole) {
    var found = a.born != null || b.born != null, both = a.born != null && b.born != null, A = who(a, now, lv), B = who(b, now, lv);
    var two = whole ? 'the two numbers on the line above' : 'the two numbers you found';
    if (!found) return null;
    if (o === '+') return (both ? 'Add ' + two + '.' : 'Add ' + A + ' and ' + B + '.') + SIGNS;
    if (o === '-') return both ? (whole ? 'Subtract the second number on the line above from the first.' : 'Subtract the second number you found from the first.') : 'Subtract ' + B + ' from ' + A + '.';
    if (o === '*') return (both ? 'Multiply ' + two + '.' : 'Multiply ' + A + ' and ' + B + '.') + COUNT;
    return (both ? (whole ? 'Divide the first number on the line above by the second.' : 'Divide the first number you found by the second.') : 'Divide ' + A + ' by ' + B + '.') + COUNT;
}
function fadePow(x, now) {
    if (x.b.born == null) return null;
    return 'Work out the power. Its base is ' + (x.b.born === now - 1 ? 'the number you just found' : 'the number you found earlier') + ', so multiply ' + WORDS[x.e] + ' copies of that number together.' + (x.neg ? ' The negative sign in front stays in front.' : '');
}
function powMove(x) {
    var b = x.b.v, e = x.e, w = WORDS[e];
    if (b >= 0 && !x.neg) return 'Work out the power: ' + m(b + '^{' + e + '}') + ' means ' + w + ' copies of ' + m(b) + ' multiplied together.';
    if (b >= 0) return 'Work out the power. The exponent applies to ' + m(b) + ' only, so ' + m(b + '^{' + e + '}') + ' means ' + w + ' copies of ' + m(b) + ' multiplied together, and the negative sign stays in front.';
    return 'Work out the power. The parentheses make ' + m(b) + ' the base, so ' + m('(' + b + ')^{' + e + '}') + ' means ' + w + ' copies of ' + m(b) + ' multiplied together. '
        + cap(w) + ' negatives multiply to a ' + (e % 2 ? 'negative' : 'positive') + '.' + (x.neg ? ' The negative sign in front stays in front.' : '');
}

/* ---------- working an expression out, one operation per line ----------
   solve(prob) gives { start, steps, concl, check, sites, injectedAt }.  Each step has type, move (the full
   sentence), plain (the move without its sign rule, which Find the Mistake prints so that the label does not
   give the wrong line away), goal (the short one a Quick Check prints), fade (the sentence for a faded example when the move
   names a number from an earlier line, else null), work (a power written out, or null), res (the line) and
   made (the places of the numbers the move produced, where a blank can sit).
   inj names one mistake to make on the way: { key, at } makes it at the at-th place where it can happen
   ('all' for every place), and { key, step } makes it at the step with that number, if it can happen there. */
function isN(x) { return x && x.t === 'N'; }
function isAS(op) { return op && (op.o === '+' || op.o === '-'); }
function isMD(op) { return op && (op.o === '*' || op.o === '/'); }
function big(v) { if (Math.abs(v) > LIMIT) throw new Error('a number in the chain is too large'); return v; }
function solve(prob, inj) {
    var top = clone(prob.tree), steps = [], sites = {}, injectedAt = null, guard = 0, said = {}, uids = 0;
    function once(text) { if (said[text]) return ''; said[text] = true; return text; }       /* a reason for the order is given the first time it applies */
    function row() { var out = [], made = []; levelPieces(top, out, made); return { L: out, R: null, made: made }; }
    function hit(key) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        var yes = inj.step != null ? inj.step === steps.length : (inj.at === 'all' || inj.at === sites[key] - 1);
        if (yes && injectedAt == null) injectedAt = steps.length;
        return yes;
    }
    function fresh(v, par) { var n = N(big(v), par); n.fresh = true; n.born = steps.length; n.uid = ++uids; return n; }
    /* inside a fraction no number is a blank, so the usual sentence stands there */
    function fade(where, why, text) { return text && where !== 'ftop' && where !== 'fbot' ? say(where, why + text) : null; }
    function whole(lv) { return lv === top && lv.xs.length === 2; }
    function put(lv, i, n, count) { lv.xs.splice(i, count, n); if (count > 1) lv.ops.splice(i, count - 1); }
    function nextJux(lv, i) { return !!(lv.ops[i] && lv.ops[i].jux); }

    /* the places where the operations get done in another order */
    function orderSite(lv, where) {
        var xs = lv.xs, ops = lv.ops, a, b, v, i, allN = xs.every(isN);
        if (ops.length >= 2 && isAS(ops[0]) && isMD(ops[1]) && isN(xs[0]) && isN(xs[1])) {        /* adding or subtracting before a multiplication or division */
            a = xs[0].v; b = xs[1].v;
            if (hit('order')) { var first = ops[0].o; put(lv, 0, fresh(first === '+' ? a + b : a - b), 2); return { type: 'order', move: say(where, plainMove(first, a, b)) }; }
        }
        if (ops.length >= 1 && isN(xs[0]) && xs[1].t === 'P' && isN(xs[1].b) && !xs[1].neg && !ops[0].jux) {    /* an operation before a power */
            a = xs[0].v; b = xs[1].b.v;
            v = ops[0].o === '+' ? a + b : ops[0].o === '-' ? a - b : ops[0].o === '*' ? a * b : (b !== 0 && a % b === 0 ? a / b : null);
            if (v != null && hit('order')) {
                var mv = plainMove(ops[0].o, a, b);
                xs[1].b = fresh(v, v < 0); put(lv, 0, xs[1], 2);
                return { type: 'order', move: say(where, mv) };
            }
        }
        if (allN) {
            for (i = 0; i < ops.length && !isMD(ops[i]); i++) {}
            if (i < ops.length && ops[i].o === '/' && ops[i + 1] && ops[i + 1].o === '*') {              /* a multiplication before the division to its left */
                a = xs[i + 1].v; b = xs[i + 2].v; v = a * b;
                if (v !== 0 && xs[i].v % v === 0 && hit('order')) { put(lv, i + 1, fresh(v), 2); return { type: 'order', move: say(where, plainMove('*', a, b)) }; }
            }
            if (ops.length >= 2 && ops.every(isAS) && ops[0].o === '-' && ops[1].o === '+') {             /* an addition before the subtraction to its left */
                a = xs[1].v; b = xs[2].v;
                if (hit('order')) { put(lv, 1, fresh(a + b), 2); return { type: 'order', move: say(where, plainMove('+', a, b)) }; }
            }
        }
        return null;
    }
    function doPow(lv, i, where) {
        var x = lv.xs[i], b = x.b.v, e = x.e, val = Math.pow(b, e), why = '', work;
        if (x.neg) val = -val;
        if (i > 0) why = once('Powers come before ' + OPNAME[lv.ops[i - 1].o] + '. ');
        var move = say(where, why + powMove(x)), fd = fade(where, why, fadePow(x, steps.length));
        x.expand = true; work = row(); delete x.expand;
        if (e % 2 === 0 && (x.neg || b < 0) && hit('negPow')) val = -val;
        else if (e % 2 === 1 && b < 0 && !x.neg && hit('prodSign')) val = -val;
        else if (b * e !== Math.pow(b, e) && hit('powMul')) val = (x.neg ? -1 : 1) * b * e;
        put(lv, i, fresh(val), 1);
        return { type: 'pow', move: move, plain: say(where, why + 'Work out the power.'), fade: fd, work: { L: work.L, R: null } };
    }
    function doMulDiv(lv, i, where) {
        var a = lv.xs[i].v, b = lv.xs[i + 1].v, o = lv.ops[i].o, val, why = '', nxt = lv.ops[i + 1];
        if (o === '/' && (b === 0 || a % b !== 0)) throw new Error('a division that does not come out even');
        val = o === '*' ? a * b : a / b;
        if (i > 0 && isAS(lv.ops[i - 1])) why = once(cap(OPNAME[o]) + ' comes before ' + OPNAME[lv.ops[i - 1].o] + '. ');
        else if (isMD(nxt) && nxt.o !== o) why = once('Multiplication and division go from left to right. ');
        var move = say(where, why + plainMove(o, a, b) + signNote(a, b, o === '*' ? 'product' : 'quotient'));
        var fd = fade(where, why, fadeBinary(o, lv.xs[i], lv.xs[i + 1], steps.length, lv, whole(lv)));
        if (val !== 0 && (a < 0 || b < 0) && hit('prodSign')) val = -val;
        put(lv, i, fresh(val, val < 0 && lv.xs[i].par && nextJux(lv, i + 1)), 2);
        return { type: o === '*' ? 'mul' : 'quot', move: move, plain: say(where, why + plainMove(o, a, b)), fade: fd };
    }
    function doFrac(lv, i, where) {
        var x = lv.xs[i], a = x.top.xs[0].v, b = x.bot.xs[0].v, val;
        if (b === 0 || a % b !== 0) throw new Error('a fraction that does not come out even');
        val = a / b;
        var move = say(where, 'The fraction bar means division. ' + plainMove('/', a, b) + signNote(a, b, 'quotient'));
        if (val !== 0 && (a < 0 || b < 0) && hit('prodSign')) val = -val;
        put(lv, i, fresh(val), 1);
        return { type: 'quot', move: move, plain: say(where, 'The fraction bar means division. ' + plainMove('/', a, b)) };
    }
    function doAddSub(lv, where) {
        var xs = lv.xs, ops = lv.ops, a = xs[0].v, b = xs[1].v, val, j, n = 0, sum, move, fd;
        if (!needsOpp(lv)) {
            if (ops[0].o === '-') {                                /* a plain subtraction of whole numbers */
                var why = ops[1] && ops[1].o === '+' ? once('Addition and subtraction go from left to right. ') : '';
                move = say(where, why + plainMove('-', a, b)); fd = fade(where, why, fadeBinary('-', xs[0], xs[1], steps.length, lv, whole(lv)));
                put(lv, 0, fresh(a - b), 2);
                return { type: 'sub', move: move, fade: fd };
            }
            val = a + b; move = say(where, addMove(a, b)); fd = fade(where, '', fadeBinary('+', xs[0], xs[1], steps.length, lv, whole(lv)));
            if (a < 0 && b < 0) { if (hit('twoNeg')) val = -val; }
            else if (a * b < 0 && Math.abs(a) !== Math.abs(b)) {
                sum = Math.abs(a) + Math.abs(b);
                if (hit('sumSign')) val = sum; else if (hit('sumSign')) val = -sum; else if (hit('sumSign')) val = -val;
            }
            put(lv, 0, fresh(val), 2);
            return { type: 'add', move: move, plain: say(where, plainMove('+', a, b)), fade: fd };
        }
        for (j = 0; j < ops.length; j++) if (ops[j].o === '-') n++;
        move = say(where, n > 1 ? 'Rewrite each subtraction as adding the opposite.' : 'Rewrite the subtraction as adding the opposite.');
        for (j = 0; j < ops.length; j++) {
            if (ops[j].o !== '-') continue;
            b = xs[j + 1].v;
            if (b < 0 && hit('subNeg')) { xs[j + 1] = fresh(-b); continue; }           /* a - (-b) left as a - b */
            ops[j] = { o: '+', jux: false };
            xs[j + 1] = fresh(-b);
        }
        return { type: 'opp', move: move, plain: say(where, n > 1 ? 'Rewrite each subtraction.' : 'Rewrite the subtraction.') };
    }
    /* true when a subtraction in the row cannot be done as a plain subtraction of whole numbers */
    function needsOpp(lv) {
        var acc = lv.xs[0].v, j, b;
        for (j = 0; j < lv.ops.length; j++) {
            b = lv.xs[j + 1].v;
            if (lv.ops[j].o === '+') acc += b;
            else { if (acc < 0 || b < 0 || acc - b < 0) return true; acc -= b; }
        }
        return false;
    }
    function stepLevel(lv, where) {
        var xs = lv.xs, ops = lv.ops, i, x, r, v;
        r = orderSite(lv, where);
        if (r) return r;
        for (i = 0; i < xs.length; i++) {                      /* 1. parentheses and fraction bars, from the left */
            x = xs[i];
            if (x.t === 'G') {
                r = stepLevel(x['in'], 'paren');
                if (single(x['in'])) { v = x['in'].xs[0]; xs[i] = N(v.v, v.v < 0 && nextJux(lv, i)); xs[i].fresh = v.fresh; xs[i].born = v.born; xs[i].uid = v.uid; }
                return r;
            }
            if (x.t === 'P' && x.b.t === 'G') {
                r = stepLevel(x.b['in'], 'paren');
                if (single(x.b['in'])) { v = x.b['in'].xs[0]; x.b = N(v.v, v.v < 0); x.b.fresh = v.fresh; x.b.born = v.born; x.b.uid = v.uid; }
                return r;
            }
            if (x.t === 'F') {
                if (!single(x.top)) return stepLevel(x.top, 'ftop');
                if (!single(x.bot)) return stepLevel(x.bot, 'fbot');
            }
            if (x.t === 'O') {
                v = x.x.v; put(lv, i, fresh(-v), 1);
                return { type: 'neg', move: say(where, 'Take the opposite of ' + m(v) + '.') };
            }
        }
        for (i = 0; i < xs.length; i++) if (xs[i].t === 'P') return doPow(lv, i, where);          /* 2. powers */
        for (i = 0; i < xs.length; i++) {                                                          /* 3. multiply and divide, from the left */
            if (xs[i].t === 'F') return doFrac(lv, i, where);
            if (isMD(ops[i])) return xs[i + 1].t === 'F' ? doFrac(lv, i + 1, where) : doMulDiv(lv, i, where);
        }
        return doAddSub(lv, where);                                                                /* 4. add and subtract, from the left */
    }

    var start = row();
    while (!single(top)) {
        if (++guard > 40) throw new Error('too many steps in "' + prob.src + '"');
        var info = stepLevel(top, 'top'), line = row();
        clearFresh(top);
        steps.push({ type: info.type, move: info.move, plain: info.plain || info.move, goal: info.type === 'order' || info.type === 'opp' ? info.move : say(whereOf(info.move), GOAL[info.type]),
            fade: info.fade || null, work: info.work || null, res: { L: line.L, R: null }, made: line.made });
    }
    return { start: { L: start.L, R: null }, steps: steps, concl: { kind: 'one', value: F(top.xs[0].v) }, check: null, sites: sites, injectedAt: injectedAt };
}
function whereOf(move) {                     /* the place a move names, read back from its first words */
    var k;
    for (k in WHERE) if (WHERE[k] && move.indexOf(WHERE[k]) === 0) return k;
    return 'top';
}

/* ---------- a problem ---------- */
var MADE = {};
function make(src) {
    if (MADE[src]) return MADE[src];
    var prob = { kind: 'value', src: src, tree: parse(src) };
    var res = solve(prob);
    if (!res.steps.length) throw new Error('nothing to work out in "' + src + '"');
    MADE[src] = prob;
    return prob;
}
function stem(prob) { return levelTex(prob.tree); }
function answerTex(prob) { return F.tex(solve(prob).concl.value); }
function label() { return '='; }
/* A typed answer on this sheet is one number: an optional sign, digits, and parentheses around it if the
   student likes.  An expression such as -4 + 9 or 8/2 is not read, because working it out is the exercise. */
function readAnswer(raw) {
    var s = String(raw == null ? '' : raw).replace(/[\u2212\u2013]/g, '-').replace(/(\d),(?=\d{3}(?:\D|$))/g, '$1');
    var mm = s.match(/^\s*(\(\s*)?([+-]?)\s*(\d+(?:\.\d+)?|\.\d+)\s*(\))?\s*$/);
    if (!mm || !!mm[1] !== !!mm[4]) return null;
    return AF.readLin(mm[2] + mm[3], 'x');
}

/* ---------- the wrong answers that named mistakes produce ---------- */
var VALUE_KEYS = ['subNeg', 'negPow', 'powMul', 'prodSign', 'twoNeg', 'sumSign', 'order'];
function runs(prob, base, each) {            /* every way one named mistake can be made in this problem */
    VALUE_KEYS.forEach(function (key) {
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
function mistakes(prob) {
    var base = solve(prob), out = [];
    function add(key, at, value) {
        if (F.eq(value, base.concl.value)) return;
        if (out.some(function (o) { return F.eq(o.ans.value, value); })) return;
        out.push({ key: key, at: at, ans: { kind: 'one', value: value } });
    }
    runs(prob, base, function (key, at, r) { add(key, at, r.concl.value); });
    if (base.concl.value.n !== 0) add('opposite', 0, F.neg(base.concl.value));
    return out;
}
/* grade(prob, given): given is { kind: 'one', typed } with typed from readAnswer.
   Gives { ok, key }: key names the mistake when the wrong answer is a known one. */
function grade(prob, given) {
    var base = solve(prob).concl, list, i;
    if (given.kind !== 'one') return { ok: false, key: null };
    if (given.typed === undefined) return { ok: true, key: null };
    if (AF.numMatch(given.typed, base.value)) return { ok: true, key: null };
    list = mistakes(prob);
    for (i = 0; i < list.length; i++) if (AF.numMatch(given.typed, list[i].ans.value)) return { ok: false, key: list[i].key };
    return { ok: false, key: null };
}

/* ---------- blanks: one number of one line for the student to fill in ----------
   blank(prob, stepIndex, side, idx): side is 'L' (an expression has one side); idx is the place of a number in the line.
   Gives { value, wrong, numOnly }: the number that belongs there and the numbers that named mistakes, made at
   that step or an earlier one, would put there.  A wrong line counts when it has the same form as the right
   one apart from the parentheses that only a negative number needs. */
function skeleton(ps) { return ps.filter(function (p) { return !p.soft; }).map(function (p) { return p.val == null ? p.tex : '#'; }).join(' '); }
function numbers(ps) { return ps.filter(function (p) { return p.val != null; }); }
function blank(prob, stepIndex, side, idx) {
    var base = solve(prob), st = base.steps[stepIndex], wrong = [];
    if (!st) throw new Error('no step ' + stepIndex + ' in ' + prob.src);
    var p = side === 'L' ? st.res.L[idx] : null;
    if (!p || p.val == null) throw new Error('no number at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
    var value = p.val, shape = skeleton(st.res.L), nth = numbers(st.res.L).indexOf(p);
    function add(key, val) {
        if (val === value) return;
        if (wrong.some(function (w) { return w.value === val; })) return;
        wrong.push({ key: key, value: val });
    }
    runs(prob, base, function (key, at, r) {
        var rs = r.steps[stepIndex];
        if (at === 'all' || r.injectedAt > stepIndex || !rs || skeleton(rs.res.L) !== shape) return;
        add(key, numbers(rs.res.L)[nth].val);
    });
    if (st.type === 'opp' && value > 0) add('subNeg', -value);          /* a - (-b): the negative kept after the rewrite */
    if (value !== 0) add('opposite', -value);
    return { value: value, wrong: wrong, numOnly: true, made: st.made.indexOf(idx) !== -1 };
}
/* gradeBlank(prob, stepIndex, side, idx, typed): typed is what readAnswer made of the student's entry. */
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), i;
    if (!typed) return { ok: false, key: null };
    if (AF.numMatch(typed, F(info.value))) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (AF.numMatch(typed, F(info.wrong[i].value))) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- the shape of a problem: the moves its chain needs, in order ---------- */
function shape(prob) {
    var r = solve(prob);
    return r.steps.map(function (s) { return s.type; }).join('>') + '|' + r.concl.kind;
}

/* the words the page engine prints that differ on a sheet of expressions */
var TXT = {
    unreadable: 'Enter a number, such as 12 or -7.',
    unreadableBlank: 'Fill in each blank with a number, such as 12 or -7.',
    startEq: 'Start with the expression.',
    fadedPrompt: 'Fill in each blank with a number. Type the negative sign when the number is negative.',
    quickPrompt: 'Find the value. Fill in the blank on each line.',
    findFix: 'Here are the steps with that line corrected.',
    wordOff: 'Check that your expression matches the story. The steps below show one way to write it.',
    L_printWord: 'Write an expression for each problem and find its value. Show each step.',
    L_printOne: 'Find the value of each expression. Show each step.'
};

AF.signed = { make: make, stem: stem, solve: solve, mistakes: mistakes, grade: grade, blank: blank, gradeBlank: gradeBlank, shape: shape, answerTex: answerTex,
    piecesTex: piecesTex, runTex: runTex, label: label, readAnswer: readAnswer, parse: parse, levelTex: levelTex, GOAL: GOAL, VALUE_KEYS: VALUE_KEYS, TXT: TXT };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
