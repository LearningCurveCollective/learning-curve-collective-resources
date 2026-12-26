/* Algebra Foundations: the fraction model (Sheet 2).
   A problem is written as short text.  There are four kinds:
       an expression    '12/18'    '2/3 * 5/7'    '3/4 : 2/5'    '1/4 + 2/3'    '6 * 2/3'    '-2/3 * 3/4 + 5/6'
       a missing number '2/3 = ?/12'
       'gcf(12, 18)'    the greatest common factor of two numbers
       'lcm(4, 6)'      the least common multiple of two numbers
       'rec(3/4)'       the reciprocal of a fraction or of a whole number
   In an expression + - * : are the four operations (a : is written with a division sign) and a / is a fraction bar.
   A negative sign can sit in front of a fraction (-3/4), on its numerator ((-3)/4) or on its denominator (3/(-4)).
   A negative number or fraction that follows an operation is written in parentheses: '1/2 - (-3/4)'.
   The model works a problem out one move per line, the way the sheet teaches it, and can make one named
   mistake on the way, so the page can grade a typed answer, a blank and a line of Find the Mistake.
   Pure functions with no page access, so the same file runs in the browser and in Node. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') AF = require('./core.js');
var F = AF.F, gcd = AF.gcd, lcm = AF.lcm;
var LIMIT = 2000;                           /* no line of any chain holds a number larger than this */

/* ---------- reading the text form ----------
   An expression is a row of operands with an operation between each pair: { xs: [...], ops: ['+', ...] }.
   Operands:  W a whole number { v, par }
              Q a fraction { sf, n, d, par }: sf is the sign in front (1 or -1); n and d are written as they
                stand, so a sign on the numerator or the denominator is the sign of n or d. */
function W(v, par) { return { t: 'W', v: v, par: !!par }; }
function Q(sf, n, d, par) { return { t: 'Q', sf: sf, n: n, d: d, par: !!par }; }
function parse(src) {
    var tk = [], re = /\s*(gcf|lcm|rec|\d+|[-+*:\/()=?,])/y, pos = 0, m, p = 0, a, b, xs, ops, x, to;
    while (pos < src.length) {
        re.lastIndex = pos; m = re.exec(src);
        if (!m) { if (/^\s*$/.test(src.slice(pos))) break; throw new Error('cannot read "' + src + '" at place ' + pos); }
        tk.push(m[1]); pos = re.lastIndex;
    }
    function peek() { return tk[p]; }
    function take(t) { if (tk[p] !== t) throw new Error('expected ' + t + ' in "' + src + '"'); p++; }
    function int() {
        var t = tk[p];
        if (t == null || !/^\d+$/.test(t)) throw new Error('expected a number in "' + src + '"');
        p++;
        return +t;
    }
    function den() {                          /* the bottom of a fraction: 4 or (-4) */
        var d, neg = false;
        if (peek() === '(') { p++; take('-'); d = int(); take(')'); neg = true; } else d = int();
        if (d < 2) throw new Error('a denominator is 2 or more: "' + src + '"');
        return neg ? -d : d;
    }
    function top(n) { if (n < 1) throw new Error('a numerator is 1 or more: "' + src + '"'); return n; }
    function operand(first) {
        var neg = false, n, d;
        if (peek() === '-') {
            if (!first) throw new Error('a negative number after an operation goes in parentheses: "' + src + '"');
            neg = true; p++;
        }
        if (peek() === '(') {
            if (neg) throw new Error('one negative sign in front is enough: "' + src + '"');
            p++; take('-'); n = int();
            if (peek() === ')') {
                p++;
                if (peek() === '/') { p++; d = den(); return Q(1, -top(n), d, false); }      /* (-3)/4 and (-3)/(-4) */
                if (first) throw new Error('a negative number at the start is written without parentheses: "' + src + '"');
                if (n === 0) throw new Error('zero is not negative: "' + src + '"');
                return W(-n, true);
            }
            take('/'); d = int(); take(')');
            if (d < 2) throw new Error('a denominator is 2 or more: "' + src + '"');
            if (first) throw new Error('a negative fraction at the start is written without parentheses: "' + src + '"');
            return Q(-1, top(n), d, true);
        }
        n = int();
        if (peek() === '/') {
            p++; d = den();
            if (neg && d < 0) throw new Error('two negative signs on one fraction are written (-a)/(-b): "' + src + '"');
            return Q(neg ? -1 : 1, top(n), d, false);
        }
        if (neg && n === 0) throw new Error('zero is not negative: "' + src + '"');
        return W(neg ? -n : n, false);
    }
    if (tk[0] === 'gcf' || tk[0] === 'lcm') {
        p = 1; take('('); a = int(); take(','); b = int(); take(')');
        if (p !== tk.length) throw new Error('cannot read the end of "' + src + '"');
        if (a < 2 || b < 2 || a === b) throw new Error('two different numbers, each 2 or more: "' + src + '"');
        return { kind: tk[0], a: a, b: b };
    }
    if (tk[0] === 'rec') {
        p = 1; take('('); x = operand(true); take(')');
        if (p !== tk.length) throw new Error('cannot read the end of "' + src + '"');
        if (x.t === 'W' ? (x.v === 0 || Math.abs(x.v) === 1) : (x.n < 0 || x.d < 0 || x.n === x.d)) throw new Error('a reciprocal is asked of a fraction with its sign in front, or of a whole number other than 0, 1 and -1: "' + src + '"');
        return { kind: 'rec', xs: [x], ops: [] };
    }
    xs = [operand(true)]; ops = [];
    while (peek() === '+' || peek() === '-' || peek() === '*' || peek() === ':') { ops.push(tk[p++]); xs.push(operand(false)); }
    if (peek() === '=') {
        x = xs[0];
        if (xs.length !== 1 || x.t !== 'Q' || x.sf < 0 || x.n < 0 || x.d < 0) throw new Error('a missing number follows one plain fraction: "' + src + '"');
        p++; take('?'); take('/'); to = int();
        if (p !== tk.length) throw new Error('cannot read the end of "' + src + '"');
        if (to < 2 || to === x.d || (to % x.d !== 0 && x.d % to !== 0)) throw new Error('the new denominator is a multiple or a factor of the old one: "' + src + '"');
        if (to < x.d && x.n % (x.d / to) !== 0) throw new Error('the numerator cannot be divided evenly: "' + src + '"');
        return { kind: 'fill', n: x.n, d: x.d, to: to };
    }
    if (p !== tk.length) throw new Error('cannot read the end of "' + src + '"');
    if (xs.length > 3) throw new Error('an expression has at most three numbers: "' + src + '"');
    if (!xs.some(function (y) { return y.t === 'Q'; })) throw new Error('no fraction in "' + src + '"');
    return { kind: 'value', xs: xs, ops: ops };
}
function clone(o) { return JSON.parse(JSON.stringify(o)); }

/* ---------- writing a line ----------
   A row is a list of pieces.  A number is its own piece (with val), so a blank can take its place.  A fraction
   is the pieces between an 'open' and a 'close' marker with a 'mid' marker between its top and its bottom, so
   the page can draw it with a blank inside.  A number a move produced has a uid, which it keeps on every later
   line, so the page can show a copy of a blank as the student's own entry.  The numerator of a fraction that
   a move produced carries the sign of the fraction: its negative sign in front, and the parentheses that only a
   negative fraction needs, are soft, and the page leaves them out beside a blank, where they would give the sign away. */
function lit(tex) { return { tex: tex }; }
var OPTEX = { '+': '+', '-': '-', '*': '\\cdot', ':': '\\div' };
var PARL = '\\biggl(', PARR = '\\biggr)';        /* parentheses as tall as the fraction they hold; each stands alone, so a line can be cut between them */
function numPiece(v, uid, fresh, out, made, part) {
    var p = { tex: String(v), val: v };
    if (uid != null) p.uid = uid;
    if (part) p.part = part;
    if (fresh) made.push(out.length);
    out.push(p);
    return out.length - 1;
}
/* the top or the bottom of a fraction in its work form: numbers with operation signs between them */
function emit(items, out, made) {
    items.forEach(function (it, k) {
        if (it.o) { out.push({ tex: it.o, op: true }); return; }
        var par = it.v < 0 && k > 0;
        if (par) out.push({ tex: '(', soft: true });
        numPiece(it.v, it.uid, false, out, made, null);
        if (par) out.push({ tex: ')', soft: true });
    });
}
function operandPieces(x, out, made, first) {
    var neg, par, softS, marks = [], ti;
    if (x.t === 'W') {
        par = x.v < 0 && (x.par || !first);
        if (par) out.push({ tex: '(', soft: true });
        numPiece(x.v, x.uid, x.fresh, out, made, 'w');
        if (par) out.push({ tex: ')', soft: true });
        return;
    }
    if (x.work) {
        out.push({ tex: '\\dfrac{', fr: 'open' }); emit(x.work.top, out, made);
        out.push({ tex: '}{', fr: 'mid' }); emit(x.work.bot, out, made);
        out.push({ tex: '}', fr: 'close' });
        return;
    }
    neg = x.sf < 0; par = neg && (x.par || !first); softS = x.nu != null;
    if (par) { marks.push(out.length); out.push(softS ? { tex: PARL, soft: true } : lit(PARL)); }
    if (neg) { marks.push(out.length); out.push(softS ? { tex: '-', soft: true } : lit('-')); }
    out.push({ tex: '\\dfrac{', fr: 'open' });
    ti = out.length;
    out.push({ tex: String(x.n), val: x.sf * x.n, part: 'n' });
    if (x.nu != null) out[ti].uid = x.nu;
    if (x.nf) made.push(ti);
    out.push({ tex: '}{', fr: 'mid' });
    numPiece(x.d, x.du, x.df, out, made, 'd');
    out.push({ tex: '}', fr: 'close' });
    if (par) { marks.push(out.length); out.push(softS ? { tex: PARR, soft: true } : lit(PARR)); }
    if (softS) marks.forEach(function (k) { out[k].own = ti - k; });      /* a soft piece names the number it belongs to */
}
function rowPieces(xs, ops, out, made) {
    xs.forEach(function (x, i) {
        if (i > 0) out.push({ tex: OPTEX[ops[i - 1]], op: true });
        operandPieces(x, out, made, i === 0);
    });
}
function piecesTex(ps) { return ps.map(function (p) { return p.tex; }).join(' '); }
/* a run of pieces between two blanks: an operation sign at an edge keeps its spacing */
function runTex(run) {
    var t = piecesTex(run);
    if (run[0].op) t = '{} ' + t;
    if (run[run.length - 1].op) t += ' {}';
    return t;
}
function fracTex(x) { return (x.sf < 0 ? '-' : '') + '\\dfrac{' + x.n + '}{' + x.d + '}'; }
function clearFresh(xs) { xs.forEach(function (x) { delete x.fresh; delete x.nf; delete x.df; }); }

/* ---------- the words on each line ---------- */
var OPNAME = { '+': 'addition', '-': 'subtraction', '*': 'multiplication', ':': 'division' };
var GOAL = {
    sign: 'Rewrite without a negative denominator.', simp: 'Simplify.', over1: 'Write the whole number as a fraction.',
    flip: 'Multiply by the reciprocal.', mul: 'Multiply the numerators and the denominators.',
    lcd: 'Rewrite with a common denominator.', add: 'Add the numerators.', sub: 'Subtract the numerators.',
    opp: 'Rewrite the subtraction as adding the opposite.', scale: 'Change the numerator the same way as the denominator.'
};
function m(v) { return '$' + v + '$'; }
function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
function plainMove(o, a, b) {
    if (o === '+') return 'Add ' + m(a) + ' and ' + m(b) + '.';
    if (o === '-') return 'Subtract ' + m(b) + ' from ' + m(a) + '.';
    return 'Multiply ' + m(a) + ' and ' + m(b) + '.';
}
var WHOLE = { simp: ' The denominator becomes $1$, so the result is a whole number.', mul: ' The denominator is $1$, so the product is a whole number.',
    rec: ' The denominator is $1$, so the reciprocal is a whole number.' };

/* ---------- working an expression out, one move per line ----------
   solve(prob) gives { start, steps, concl, check, sites, injectedAt }.  Each step has type, move (the full
   sentence), plain (the move without its reason, which Find the Mistake prints so that the label does not
   give the wrong line away), goal (the short one a Quick Check prints), fade (the sentence for a faded example
   when the move names a number the student is asked for, else null), work (the line that shows the arithmetic,
   or null), res (the line) and made (the places of the numbers the move produced, where a blank can sit).
   inj names one mistake to make on the way: { key, at } makes it at the at-th place where it can happen
   ('all' for every place), and { key, step } makes it at the step with that number, if it can happen there. */
function isNeg(x) { return x.t === 'W' ? x.v < 0 : (x.sf * x.n < 0) !== (x.d < 0); }
function solveValue(prob, inj) {
    var xs = clone(prob.xs), ops = prob.ops.slice(), steps = [], sites = {}, injectedAt = null, said = {}, uids = 0, guard = 0;
    var pending = prob.kind === 'rec';        /* a reciprocal still to take */
    function once(text) { if (said[text]) return ''; said[text] = true; return text; }       /* a reason for the order is given the first time it applies */
    function row() { var out = [], made = []; rowPieces(xs, ops, out, made); return { L: out, R: null, made: made }; }
    function hit(key) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        var yes = inj.step != null ? inj.step === steps.length : (inj.at === 'all' || inj.at === sites[key] - 1);
        if (yes && injectedAt == null) injectedAt = steps.length;
        return yes;
    }
    function big(v) { if (Math.abs(v) > LIMIT) throw new Error('a number in the chain is too large'); return v; }
    /* a fraction a move produced: the sign goes in front, and both of its numbers are new */
    function mkQ(n, d, reduce) {
        if (d === 0) throw new Error('a denominator of zero');
        var q = Q(n !== 0 && (n < 0) !== (d < 0) ? -1 : 1, big(Math.abs(n)), big(Math.abs(d)), false);
        q.nu = ++uids; q.du = ++uids; q.nf = true; q.df = true; q.born = steps.length;
        if (reduce) q.reduce = true;
        return q;
    }
    function mkW(v) { var w = W(big(v), false); w.uid = ++uids; w.fresh = true; w.born = steps.length; return w; }
    function mk(n, d, reduce) { return Math.abs(d) === 1 ? mkW(n * d) : mkQ(n, d, reduce); }       /* a fraction over 1 is written as a whole number */
    function put(i, x, count) { xs.splice(i, count, x); if (count > 1) ops.splice(i, count - 1); }

    function signStep() {
        var list = [], both = false, one;
        xs.forEach(function (x, i) { if (x.t === 'Q' && x.d < 0) list.push(i); });
        list.forEach(function (i) {
            var x = xs[i], top = x.sf * x.n, neg = top > 0;            /* the denominator is negative, so a positive numerator makes a negative fraction */
            if (top < 0) both = true;
            if (hit('prodSign')) neg = !neg;
            xs[i] = mkQ(neg ? -Math.abs(top) : Math.abs(top), -x.d, false);
        });
        one = list.length === 1;
        return { type: 'sign',
            move: !one ? 'Rewrite each fraction so that no denominator is negative. Count the negative signs of each fraction to find its sign.'
                : both ? 'A negative number divided by a negative number is positive, so both negative signs can be dropped.'
                : 'A negative sign in the denominator makes the whole fraction negative. Write the sign in front of the fraction.',
            plain: one ? 'Rewrite the fraction so that its denominator is not negative.' : 'Rewrite each fraction so that no denominator is negative.',
            fade: (one ? 'Rewrite the fraction so that its denominator is not negative.' : 'Rewrite each fraction so that no denominator is negative.') + ' Count the negative signs to find the sign.' };
    }
    function simpStep(i) {
        var x = xs[i], top = x.sf * x.n, g = gcd(top, x.d), found = x.born != null, work, r, whole;
        x.work = { top: [{ v: top, uid: x.nu }, { o: '\\div' }, { v: g }], bot: [{ v: x.d, uid: x.du }, { o: '\\div' }, { v: g }] };
        work = row();
        r = mk(top / g, x.d / g, false); xs[i] = r;
        whole = r.t === 'W' ? WHOLE.simp : '';
        return { type: 'simp', work: work, simp: { n: top, d: x.d, g: g },
            move: 'The greatest common factor of ' + m(Math.abs(top)) + ' and ' + m(x.d) + ' is ' + m(g) + '. Divide the numerator and the denominator by ' + m(g) + '.' + whole,
            plain: 'Simplify the fraction.',
            fade: found ? 'Divide the numerator and the denominator by their greatest common factor.' + whole : null };
    }
    function over1Step(i) {
        var a = xs[i], b = xs[i + 1], o = ops[i], wFirst = a.t === 'W', w, q, n, count = 0, found = false, last;
        if (b && (a.t === 'W') !== (b.t === 'W')) {
            w = wFirst ? a : b; q = wFirst ? b : a;
            if (o === '*' && w.v > 1 && q.d > 0 && hit('wholeBoth')) {                 /* the whole number multiplied into the top and the bottom */
                put(i, mk(w.v * q.sf * q.n, w.v * q.d, true), 2);
                return { type: 'mul', move: 'Multiply the whole number and the fraction.' };
            }
            if ((o === '+' || o === '-') && w.v > 0 && q.sf * q.n > 0 && q.d > 0) {     /* the whole number added to the top */
                n = o === '+' ? w.v + q.n : wFirst ? w.v - q.n : q.n - w.v;
                if (n > 0 && hit('wholeTop')) {
                    put(i, mk(n, q.d, true), 2);
                    return { type: o === '+' ? 'add' : 'sub', move: o === '+' ? 'Add the whole number and the fraction.' : wFirst ? 'Subtract the fraction from the whole number.' : 'Subtract the whole number from the fraction.' };
                }
            }
        }
        [i, i + 1].forEach(function (j) {
            var x = xs[j], f;
            if (!x || x.t !== 'W') return;
            count++; last = x.v; if (x.born != null) found = true;
            f = mkQ(x.v, 1, false);
            if (x.uid != null) f.nu = x.uid; else delete f.nu;      /* the numerator is the whole number itself, so it is not a new number */
            delete f.nf;
            xs[j] = f;
        });
        return { type: 'over1',
            move: count > 1 ? 'Write each whole number as a fraction with the denominator $1$.' : 'Write ' + m(last) + ' as a fraction with the denominator $1$.',
            plain: count > 1 ? 'Write each whole number as a fraction.' : 'Write the whole number as a fraction.',
            fade: found && count === 1 ? 'Write the whole number as a fraction with the denominator $1$.' : null };
    }
    function flipStep(i) {
        var a = xs[i], b = xs[i + 1], at = a.sf * a.n, bt = b.sf * b.n, was = fracTex(b), r;
        var lead = 'Dividing by a fraction is the same as multiplying by its reciprocal. ';
        var out = { type: 'flip', plain: 'Rewrite the division as a multiplication.',
            fade: lead + 'Flip the fraction that follows the division sign, and change the division to a multiplication.' };
        if (bt === 0) throw new Error('a division by zero');
        ops[i] = '*';
        if (Math.abs(bt) !== b.d && hit('noFlip')) { xs[i + 1] = mkQ(bt, b.d, false); out.move = out.plain; return out; }                 /* the second fraction is kept as it is */
        if (at !== 0 && Math.abs(at) !== a.d && hit('flipFirst')) {                                                                      /* the first fraction is flipped */
            xs[i] = mkQ(at < 0 ? -a.d : a.d, Math.abs(at), false); xs[i + 1] = mkQ(bt, b.d, false); out.move = out.plain; return out;
        }
        r = mkQ(bt < 0 ? -b.d : b.d, Math.abs(bt), false); xs[i + 1] = r;
        out.move = lead + 'Flip ' + m(was) + ' to get ' + m(fracTex(r)) + ', and change the division to a multiplication.';
        return out;
    }
    /* the reciprocal of the one fraction of a 'rec' problem */
    function recStep() {
        var x = xs[0], t = x.sf * x.n, r, whole;
        pending = false;
        if (hit('recOpp')) r = mk(-t, x.d, false);                     /* the opposite, not the reciprocal */
        else r = mk(t < 0 ? -x.d : x.d, Math.abs(t), true);
        xs[0] = r;
        whole = r.t === 'W' ? WHOLE.rec : '';
        return { type: 'flip', noEq: true, goal: 'Flip the fraction.', plain: 'Flip the fraction.',
            move: 'Flip the fraction: the numerator and the denominator trade places.' + (t < 0 ? ' The reciprocal of a negative number is negative, so the sign stays in front.' : '') + whole,
            fade: t < 0 ? 'Flip the fraction: the numerator and the denominator trade places. Then decide the sign of the reciprocal.' + whole : null };
    }
    function mulStep(i) {
        var a = xs[i], b = xs[i + 1], ta = a.sf * a.n, tb = b.sf * b.n, n = ta * tb, d = a.d * b.d, negs = (ta < 0 ? 1 : 0) + (tb < 0 ? 1 : 0), w, work, r, whole;
        w = Q(1, 0, 1, false);
        w.work = { top: [{ v: ta, uid: a.nu }, { o: '\\cdot' }, { v: tb, uid: b.nu }], bot: [{ v: a.d, uid: a.du }, { o: '\\cdot' }, { v: b.d, uid: b.du }] };
        put(i, w, 2); work = row();
        if (Math.abs(tb) !== b.d && hit('flipMul')) { n = ta * (tb < 0 ? -b.d : b.d); d = a.d * Math.abs(tb); }      /* the second fraction is flipped first */
        else if (a.d === b.d && a.d !== 1 && hit('keepDen')) d = a.d;                                              /* the common denominator is kept */
        else if (negs && n !== 0 && hit('prodSign')) n = -n;
        r = mk(n, d, true); xs[i] = r;
        whole = r.t === 'W' ? WHOLE.mul : '';
        return { type: 'mul', work: work,
            move: 'Multiply the numerators, and multiply the denominators.' + (negs === 2 ? ' Both fractions are negative, so the product is positive.' : negs === 1 ? ' One fraction is negative, so the product is negative.' : '') + whole,
            plain: 'Multiply the fractions.',
            fade: negs ? 'Multiply the numerators, and multiply the denominators. Count the negative signs to find the sign of the product.' + whole : null };
    }
    function oppStep(i) {
        var b = xs[i + 1], r = b.t === 'W' ? mkW(-b.v) : mkQ(Math.abs(b.sf * b.n), Math.abs(b.d), false);
        xs[i + 1] = r;
        if (!hit('subNeg')) ops[i] = '+';                              /* a - (-b) left as a - b */
        return { type: 'opp', move: 'Subtracting a negative number is the same as adding its opposite. Rewrite the subtraction as an addition.', plain: 'Rewrite the subtraction.' };
    }
    function intStep(i) {
        var a = xs[i].v, b = xs[i + 1].v, o = ops[i];
        put(i, mkW(o === '+' ? a + b : o === '-' ? a - b : a * b), 2);
        return { type: 'int', move: plainMove(o, a, b), goal: o === '+' ? 'Add.' : o === '-' ? 'Subtract.' : 'Multiply.' };
    }
    function lcdStep(i) {
        var a = xs[i], b = xs[i + 1], o = ops[i], ta = a.sf * a.n, tb = b.sf * b.n, D = lcm(a.d, b.d), pair = [[a, D / a.d, i], [b, D / b.d, i + 1]], work, den, moved = [];
        if (o === '+' ? ta + tb !== 0 : (tb > 0 && ta > tb && a.d > b.d)) {
            if (hit('addAcross')) {                                    /* the tops are added and the bottoms are added */
                put(i, mk(o === '+' ? ta + tb : ta - tb, o === '+' ? a.d + b.d : a.d - b.d, true), 2);
                return { type: o === '+' ? 'add' : 'sub', move: o === '+' ? 'Add the fractions.' : 'Subtract the fractions.' };
            }
        }
        den = hit('denOnly');                                          /* the new denominator is written and the numerator is kept */
        pair.forEach(function (t) {
            var x = t[0], k = t[1];
            if (k === 1) return;
            moved.push(t);
            x.work = { top: [{ v: x.sf * x.n, uid: x.nu }, { o: '\\cdot' }, { v: k }], bot: [{ v: x.d, uid: x.du }, { o: '\\cdot' }, { v: k }] };
        });
        work = row();
        moved.forEach(function (t) { var x = t[0]; xs[t[2]] = mkQ(den ? x.sf * x.n : x.sf * x.n * t[1], D, false); });
        var lead = 'The least common multiple of ' + m(a.d) + ' and ' + m(b.d) + ' is ' + m(D) + '. ';
        return { type: 'lcd', work: work,
            move: moved.length === 2 ? lead + 'Rewrite each fraction with the denominator ' + m(D) + ': multiply its numerator and its denominator by the same number.'
                : lead + 'Rewrite ' + m(fracTex(moved[0][0])) + ' with the denominator ' + m(D) + ': multiply its numerator and its denominator by ' + m(moved[0][1]) + '.',
            plain: 'Rewrite the fractions so that they have a common denominator.',
            fade: 'Find the least common multiple of the two denominators. Rewrite the fractions with that denominator: multiply a numerator and its denominator by the same number.' };
    }
    function addStep(i) {
        var a = xs[i], b = xs[i + 1], o = ops[i], ta = a.sf * a.n, tb = b.sf * b.n, D = a.d, n = o === '+' ? ta + tb : ta - tb, d = D, w, work, sum;
        w = Q(1, 0, 1, false);
        w.work = { top: [{ v: ta, uid: a.nu }, { o: o }, { v: tb, uid: b.nu }], bot: [{ v: D, uid: a.du }] };
        put(i, w, 2); work = row();
        if (o === '+') {
            if (ta < 0 && tb < 0) { if (hit('twoNeg')) n = -n; }
            else if (ta * tb < 0 && Math.abs(ta) !== Math.abs(tb)) {
                sum = Math.abs(ta) + Math.abs(tb);
                if (hit('sumSign')) n = sum; else if (hit('sumSign')) n = -sum; else if (hit('sumSign')) n = -n;
            }
            if (hit('addAcross')) d = 2 * D;                           /* the bottoms are added too */
        } else if (ta < 0 && tb > 0) { if (hit('twoNeg')) n = -n; }                    /* -2 - 3 worked as 5 */
        else if (ta > 0 && tb > ta) { if (hit('sumSign')) n = -n; }                    /* 3 - 8 worked as 5 */
        xs[i] = n === 0 ? mkW(0) : mk(n, d, true);
        return { type: o === '+' ? 'add' : 'sub', work: work,
            move: 'The denominators are the same. ' + (o === '+' ? 'Add' : 'Subtract') + ' the numerators, and keep the denominator.',
            plain: o === '+' ? 'Add the fractions.' : 'Subtract the fractions.' };
    }
    function stepOnce() {
        var i, x, o, a, b, why = '', info;
        for (i = 0; i < xs.length; i++) if (xs[i].t === 'Q' && xs[i].d < 0) return signStep();
        if (pending) return xs[0].t === 'W' ? over1Step(0) : recStep();
        for (i = 0; i < xs.length; i++) {                              /* a fraction a move just produced is simplified before anything else */
            x = xs[i];
            if (x.t === 'Q' && x.reduce) { delete x.reduce; if (gcd(x.n, x.d) > 1) return simpStep(i); }
        }
        if (xs.length === 1) return simpStep(0);
        for (i = 0; i < ops.length && ops[i] !== '*' && ops[i] !== ':'; i++) {}        /* multiply and divide first, from the left */
        if (i === ops.length) i = 0;
        o = ops[i]; a = xs[i]; b = xs[i + 1];
        if ((o === '*' || o === ':') && i > 0) why = once(cap(OPNAME[o]) + ' comes before ' + OPNAME[ops[i - 1]] + '. ');
        if (o === ':') info = (a.t === 'W' || b.t === 'W') ? over1Step(i) : flipStep(i);
        else if (o === '*') info = (a.t === 'W' && b.t === 'W') ? intStep(i) : (a.t === 'W' || b.t === 'W') ? over1Step(i) : mulStep(i);
        else if (o === '-' && isNeg(b)) info = oppStep(i);
        else if (a.t === 'W' && b.t === 'W') info = intStep(i);
        else if (a.t === 'W' || b.t === 'W') info = over1Step(i);
        else if (a.d !== b.d) info = lcdStep(i);
        else info = addStep(i);
        if (why) { info.plain = why + (info.plain || info.move); info.move = why + info.move; if (info.fade) info.fade = why + info.fade; }
        return info;
    }
    function done() {
        var x = xs[0];
        return !pending && xs.length === 1 && (x.t === 'W' || (x.d > 0 && gcd(x.n, x.d) === 1));
    }

    var start = row(), info, line, x;
    if (pending) start.L.unshift(lit('\\text{reciprocal of }'));        /* the first line names what is asked for */
    while (!done()) {
        if (++guard > 30) throw new Error('too many steps in "' + prob.src + '"');
        info = stepOnce(); line = row();
        clearFresh(xs);
        steps.push({ type: info.type, move: info.move, plain: info.plain || info.move, goal: info.goal || GOAL[info.type], fade: info.fade || null,
            work: info.work ? { L: info.work.L, R: null } : null, res: { L: line.L, R: null, noEq: !!info.noEq }, made: line.made, simp: info.simp || null });
    }
    x = xs[0];
    return { start: { L: start.L, R: null }, steps: steps, concl: { kind: 'one', value: x.t === 'W' ? F(x.v) : F(x.sf * x.n, x.d) }, check: null, sites: sites, injectedAt: injectedAt };
}

/* ---------- a missing number: 2/3 = ?/12 ---------- */
function solveFill(prob, inj) {
    var n = prob.n, d = prob.d, to = prob.to, up = to > d, k = up ? to / d : d / to, ans = up ? n * k : n / k, sites = {}, injectedAt = null, o = up ? '\\cdot' : '\\div';
    function hit(key) {
        sites[key] = (sites[key] || 0) + 1;
        if (!inj || inj.key !== key) return false;
        if (inj.step != null ? inj.step !== 0 : (inj.at !== 'all' && inj.at !== sites[key] - 1)) return false;
        injectedAt = 0;
        return true;
    }
    function fr(top, bot) { return [{ tex: '\\dfrac{', fr: 'open' }].concat(top, [{ tex: '}{', fr: 'mid' }], bot, [{ tex: '}', fr: 'close' }]); }
    function num(v, extra) { var p = { tex: String(v), val: v }, key; for (key in extra || {}) p[key] = extra[key]; return p; }
    var start = { L: fr([num(n)], [num(d)]), R: fr([lit('?')], [num(to)]) };
    var work = { L: fr([num(n), { tex: o, op: true }, num(k)], [num(d), { tex: o, op: true }, num(k)]), R: null };
    var shift = up ? to - d : -(d - to);
    if (hit('denOnly')) ans = n;                                       /* the numerator is kept */
    else if (n + shift > 0 && n + shift !== ans && hit('addSame')) ans = n + shift;       /* the same number is added to the top and the bottom */
    var res = { L: fr([num(ans, { uid: 1, part: 'n' })], [num(to, { part: 'd' })]), R: null };
    var step = { type: 'scale',
        move: 'The denominator changes from ' + m(d) + ' to ' + m(to) + ': it is ' + (up ? 'multiplied' : 'divided') + ' by ' + m(k) + '. ' + (up ? 'Multiply' : 'Divide') + ' the numerator by ' + m(k) + ' too.',
        plain: 'Change the numerator the same way as the denominator.', goal: GOAL.scale, fade: null, work: work, res: res, made: [1], simp: null };
    step.plain = step.goal;
    return { start: start, steps: [step], concl: { kind: 'one', value: F(ans) }, check: null, sites: sites, injectedAt: injectedAt };
}

/* ---------- the greatest common factor and the least common multiple of two numbers ---------- */
function factors(n) { var out = [], i; for (i = 1; i <= n; i++) if (n % i === 0) out.push(i); return out; }
function listRow(list, more) { return { L: [lit(list.join(',\\ ') + (more ? ',\\ \\ldots' : ''))], R: null, noEq: true }; }
function solveList(prob) {
    var a = prob.a, b = prob.b, steps = [], g = gcd(a, b), l = lcm(a, b), big = Math.max(a, b), small = Math.min(a, b), mult = [], i;
    function step(type, move, goal, res, made) { steps.push({ type: type, move: move, plain: move, goal: goal, fade: null, work: null, res: res, made: made, simp: null }); }
    function pick(v) { return { L: [{ tex: String(v), val: v, uid: 1, part: 'w' }], R: null, noEq: true }; }
    if (prob.kind === 'gcf') {
        step('list', 'List the factors of ' + m(a) + '.', 'List the factors of the first number.', listRow(factors(a)), []);
        step('list', 'List the factors of ' + m(b) + '.', 'List the factors of the second number.', listRow(factors(b)), []);
        step('pick', 'Choose the largest number that is in both lists.', 'Choose the largest number in both lists.', pick(g), [0]);
    } else {
        for (i = big; i <= l; i += big) mult.push(i);
        step('list', 'List the multiples of the larger number, ' + m(big) + ', until one of them can be divided evenly by ' + m(small) + '.', 'List multiples of the larger number.', listRow(mult, true), []);
        step('pick', 'Choose the first multiple in the list that ' + m(small) + ' divides evenly.', 'Choose the first one the smaller number divides.', pick(l), [0]);
    }
    return { start: { L: [lit(prob.kind === 'gcf' ? '\\text{GCF of }' : '\\text{LCM of }'), { tex: String(a), val: a }, lit('\\text{ and }'), { tex: String(b), val: b }], R: null }, steps: steps,
        concl: { kind: 'one', value: F(prob.kind === 'gcf' ? g : l) }, check: null, sites: {}, injectedAt: null };
}
function solve(prob, inj) {
    if (prob.kind === 'fill') return solveFill(prob, inj);
    if (prob.kind === 'gcf' || prob.kind === 'lcm') return solveList(prob);
    return solveValue(prob, inj);
}

/* ---------- a problem ---------- */
var MADE = {};
function make(src) {
    if (MADE[src]) return MADE[src];
    var prob = parse(src), res;
    prob.src = src;
    res = solve(prob);
    if (!res.steps.length) throw new Error('nothing to work out in "' + src + '"');
    MADE[src] = prob;
    return prob;
}
function stem(prob) {
    var s = solve(prob).start;
    return piecesTex(s.L) + (s.R ? ' = ' + piecesTex(s.R) : '');
}
function answerTex(prob) { return F.tex(solve(prob).concl.value); }
function label(prob) { return prob.kind === 'fill' ? '? =' : '='; }
/* a fraction on its own does not say what to do with it, so its card does */
function prompt(prob) { return prob.kind === 'value' && prob.xs.length === 1 ? TXT.simplify : ''; }
/* A typed answer on this sheet is a whole number or a fraction of two whole numbers, with an optional negative
   sign in front or on the numerator: 12, -7, 3/4, -5/2, (-5)/2, -(5/2).  A decimal, a mixed number and a negative
   denominator are not read, so the page asks for the form the sheet teaches.  The result keeps the numbers as
   they were typed (tn over td), so that 6/8 can be told from 3/4. */
function readAnswer(raw) {
    var s = String(raw == null ? '' : raw).replace(/[\u2212\u2013]/g, '-'), mm, neg, n, d;
    if (/\d\s+\d/.test(s)) return null;                 /* 1 1/2 is a mixed number, not 11/2 */
    s = s.replace(/\s+/g, '');
    mm = s.match(/^([+-]?)(\d+)$/) || s.match(/^\(([+-]?)(\d+)\)$/) || s.match(/^([+-]?)(\d+)\/(\d+)$/) || s.match(/^\(([+-]?)(\d+)\)\/(\d+)$/) || s.match(/^([+-]?)\((\d+)\/(\d+)\)$/) || s.match(/^\(([+-]?)(\d+)\/(\d+)\)$/);
    if (!mm || mm[2].length > 7 || (mm[3] && mm[3].length > 7)) return null;
    neg = mm[1] === '-'; n = +mm[2]; d = mm[3] == null ? 1 : +mm[3];
    if (d === 0) return null;
    return { c: F(0), k: F(neg ? -n : n, d), hasVar: false, dec: false, tn: neg ? -n : n, td: d, whole: mm[3] == null };
}
function lowest(t) { return t.whole || (t.td > 1 && gcd(t.tn, t.td) === 1); }

/* ---------- the wrong answers that named mistakes produce ---------- */
var VALUE_KEYS = ['wholeBoth', 'wholeTop', 'noFlip', 'flipFirst', 'flipMul', 'keepDen', 'addAcross', 'denOnly', 'subNeg', 'twoNeg', 'sumSign', 'prodSign'];
var FILL_KEYS = ['denOnly', 'addSame'], REC_KEYS = ['recOpp'];
function runs(prob, base, each) {            /* every way one named mistake can be made in this problem */
    (prob.kind === 'fill' ? FILL_KEYS : prob.kind === 'value' ? VALUE_KEYS : prob.kind === 'rec' ? REC_KEYS : []).forEach(function (key) {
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
    var base = solve(prob), out = [], g, l, i;
    function add(key, at, value) {
        if (F.eq(value, base.concl.value)) return;
        if (out.some(function (o) { return F.eq(o.ans.value, value); })) return;
        out.push({ key: key, at: at, ans: { kind: 'one', value: value } });
    }
    if (prob.kind === 'gcf') {
        g = gcd(prob.a, prob.b);
        for (i = g - 1; i >= 1; i--) if (g % i === 0) add('notGreatest', 0, F(i));         /* a common factor, but not the greatest */
        add('facMul', 0, F(lcm(prob.a, prob.b)));
        return out;
    }
    if (prob.kind === 'lcm') {
        l = lcm(prob.a, prob.b);
        add('notLeast', 0, F(prob.a * prob.b));                                           /* a common multiple, but not the least */
        if (gcd(prob.a, prob.b) > 1) add('facMul', 0, F(gcd(prob.a, prob.b)));
        return out;
    }
    runs(prob, base, function (key, at, r) { add(key, at, r.concl.value); });
    if ((prob.kind === 'value' || prob.kind === 'rec') && base.concl.value.n !== 0) add('opposite', 0, F.neg(base.concl.value));
    return out;
}
/* the fraction a student gives who stops before the last simplifying step: the right value in another form */
function unsimplified(prob) {
    var st, ps, t, b;
    if (prob.kind !== 'value' && prob.kind !== 'rec') return null;
    st = solve(prob).steps;
    if (st[st.length - 1].type !== 'simp') return null;
    t = st[st.length - 1].simp;
    return { key: 'notSimplest', text: t.n + '/' + t.d };
}
/* grade(prob, given): given is { kind: 'one', typed } with typed from readAnswer.
   Gives { ok, key }: key names the mistake when the wrong answer is a known one. */
function grade(prob, given) {
    var base = solve(prob).concl, t = given.typed, v, list, i;
    if (given.kind !== 'one') return { ok: false, key: null };
    if (t === undefined) return { ok: true, key: null };
    if (!t || t.tn == null) return { ok: false, key: null };
    if (prob.kind === 'fill') {                                        /* the missing number, typed alone or over its denominator */
        v = t.whole ? t.tn : t.td === prob.to ? t.tn : null;
        if (v === base.value.n) return { ok: true, key: null };
        list = mistakes(prob);
        for (i = 0; i < list.length; i++) if (v === list[i].ans.value.n) return { ok: false, key: list[i].key };
        return { ok: false, key: null };
    } else if (prob.kind === 'gcf' || prob.kind === 'lcm') {
        v = base.value.n;
        if (t.whole && t.tn === v) return { ok: true, key: null };
        if (t.whole && prob.kind === 'gcf' && t.tn >= 1 && t.tn < v && v % t.tn === 0) return { ok: false, key: 'notGreatest' };
        if (t.whole && prob.kind === 'lcm' && t.tn > v && t.tn % v === 0) return { ok: false, key: 'notLeast' };
        if (!t.whole) return { ok: false, key: null };
    } else if (F.eq(t.k, base.value)) return lowest(t) ? { ok: true, key: null } : { ok: false, key: 'notSimplest' };
    list = mistakes(prob);
    for (i = 0; i < list.length; i++) if (F.eq(t.k, list[i].ans.value)) return { ok: false, key: list[i].key };
    return { ok: false, key: null };
}

/* ---------- blanks: one number of one line for the student to fill in ----------
   blank(prob, stepIndex, side, idx): side is 'L'; idx is the place of a number in the line.
   Gives { value, wrong, numOnly }: the number that belongs there and the numbers that named mistakes, made at
   that step or an earlier one, would put there.  A wrong line counts when the same moves lead to it and it has
   the same form as the right one, apart from the signs and parentheses that only a negative number needs. */
function skeleton(ps) { return ps.filter(function (p) { return !p.soft; }).map(function (p) { return p.val == null ? p.tex : '#'; }).join(' '); }
function numbers(ps) { return ps.filter(function (p) { return p.val != null; }); }
function blank(prob, stepIndex, side, idx) {
    var base = solve(prob), st = base.steps[stepIndex], wrong = [], p, value, shape, nth, t, f;
    if (!st) throw new Error('no step ' + stepIndex + ' in ' + prob.src);
    p = side === 'L' ? st.res.L[idx] : null;
    if (!p || p.val == null) throw new Error('no number at step ' + stepIndex + ' ' + side + ' ' + idx + ' in ' + prob.src);
    value = p.val; shape = skeleton(st.res.L); nth = numbers(st.res.L).indexOf(p);
    function add(key, val) {
        if (val === value) return;
        if (wrong.some(function (w) { return w.value === val; })) return;
        wrong.push({ key: key, value: val });
    }
    runs(prob, base, function (key, at, r) {
        var rs = r.steps[stepIndex], k;
        if (at === 'all' || r.injectedAt > stepIndex || !rs || skeleton(rs.res.L) !== shape) return;
        for (k = 0; k <= stepIndex; k++) if (r.steps[k].type !== base.steps[k].type) return;       /* the same moves so far, so the line is the same line */
        add(key, numbers(rs.res.L)[nth].val);
    });
    if (st.type === 'simp' && st.simp) {                                /* divided by a common factor that is not the greatest one, or not divided */
        t = p.part === 'd' ? st.simp.d : st.simp.n;
        for (f = st.simp.g - 1; f >= 1; f--) if (st.simp.g % f === 0) add('notSimplest', t / f);
    }
    if (prob.kind === 'gcf' || prob.kind === 'lcm') mistakes(prob).forEach(function (o) { add(o.key, o.ans.value.n); });
    if ((prob.kind === 'value' || prob.kind === 'rec') && value !== 0 && p.part !== 'd') add('opposite', -value);
    return { value: value, wrong: wrong, numOnly: true, made: st.made.indexOf(idx) !== -1 };
}
/* gradeBlank(prob, stepIndex, side, idx, typed): typed is what readAnswer made of the student's entry. */
function gradeBlank(prob, stepIndex, side, idx, typed) {
    var info = blank(prob, stepIndex, side, idx), i;
    if (!typed || !typed.whole) return { ok: false, key: null };
    if (typed.tn === info.value) return { ok: true, key: null };
    for (i = 0; i < info.wrong.length; i++) if (typed.tn === info.wrong[i].value) return { ok: false, key: info.wrong[i].key };
    return { ok: false, key: null };
}

/* ---------- the shape of a problem: the moves its chain needs, in order ---------- */
function shape(prob) {
    var r = solve(prob);
    return r.steps.map(function (s) { return s.type; }).join('>') + '|' + r.concl.kind;
}

/* the words the page engine prints that differ on a sheet of fractions */
var TXT = {
    unreadable: 'Enter a whole number or a fraction, such as 12, 3/4 or -5/2. Put a negative sign in front. This sheet does not take decimals or mixed numbers.',
    unreadableBlank: 'Fill in each blank with a whole number, such as 12 or -7.',
    startEq: 'Start with the problem.',
    simplify: 'Simplify.',
    fadedPrompt: 'Fill in each blank with a whole number. Type the negative sign when the number is negative.',
    quickPrompt: 'Work the problem out. Fill in the blanks on each line.',
    findFix: 'Here are the steps with that line corrected.',
    wordOff: 'Check that what you wrote matches the story. The steps below show one way to write it.',
    L_printWord: 'Write the problem for each story and work it out. Show each step.',
    L_printOne: 'Work each problem out. Show each step, and give each fraction in simplest form.'
};

AF.frac = { make: make, stem: stem, solve: solve, mistakes: mistakes, unsimplified: unsimplified, grade: grade, blank: blank, gradeBlank: gradeBlank, shape: shape,
    answerTex: answerTex, piecesTex: piecesTex, runTex: runTex, label: label, prompt: prompt, readAnswer: readAnswer, parse: parse, GOAL: GOAL, VALUE_KEYS: VALUE_KEYS, FILL_KEYS: FILL_KEYS, REC_KEYS: REC_KEYS, TXT: TXT };
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
