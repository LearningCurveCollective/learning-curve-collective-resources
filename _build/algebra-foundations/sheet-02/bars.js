/* Algebra Foundations 2: fraction bars (the See It figure).
   A preset is a sum of two fractions with different denominators, such as '1/4 + 2/3'.  Each bar is one whole,
   cut into as many pieces as its denominator says, with as many pieces shaded as its numerator says.  The
   student cuts every piece of a bar into smaller equal pieces, which changes how the fraction is written and
   not how much is shaded, until both bars have pieces of the same size.  Then the shaded pieces of the bottom
   bar can be put on the top bar and counted together: by dragging them, or with a button.
   The first half is the figure's own model: pure functions, so the checker can walk every button in Node.
   The second half draws it and listens for the mouse, the finger and the buttons. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') AF = require('../shell/core.js');
var gcd = AF.gcd, lcm = AF.lcm;
var CUTS = [1, 2, 3, 4, 5, 6], MOST = 24;      /* a piece can be cut into 1 to 6 pieces, and a bar holds 24 pieces at most */

/* ---------- the model ---------- */
var LABEL = { add: 'Add the pieces', show: 'Show a common denominator', reset: 'Start over' };
function m(t) { return '$' + t + '$'; }
function fr(n, d) { return '\\dfrac{' + n + '}{' + d + '}'; }
function parse(src) {
    var mm = String(src).match(/^\s*(\d+)\/(\d+)\s*\+\s*(\d+)\/(\d+)\s*$/), a, b, l;
    if (!mm) throw new Error('the bars show a sum of two fractions: ' + src);
    a = [+mm[1], +mm[2]]; b = [+mm[3], +mm[4]];
    if (a[1] < 2 || b[1] < 2 || a[0] < 1 || b[0] < 1 || a[0] >= a[1] || b[0] >= b[1]) throw new Error('each fraction is between 0 and 1: ' + src);
    if (a[1] === b[1]) throw new Error('the two denominators differ: ' + src);
    if (a[0] * b[1] + b[0] * a[1] > a[1] * b[1]) throw new Error('the sum fits on one bar: ' + src);
    l = lcm(a[1], b[1]);
    if (l > MOST || CUTS.indexOf(l / a[1]) === -1 || CUTS.indexOf(l / b[1]) === -1) throw new Error('the common denominator is out of reach of the cuts: ' + src);
    return { a: a, b: b };
}
/* what the bars show now: the pieces of each bar, the shaded ones, and whether the pieces match */
function look(st) {
    var p1 = st.a[1] * st.k1, p2 = st.b[1] * st.k2;
    return { p1: p1, s1: st.a[0] * st.k1, p2: p2, s2: st.b[0] * st.k2, match: p1 === p2 };
}
var MSG = {
    prompt: function (st) {
        return 'Each bar is one whole. The top bar shows ' + m(fr(st.a[0], st.a[1])) + ' and the bottom bar shows ' + m(fr(st.b[0], st.b[1])) + '. '
            + 'Cut the bars until every piece is the same size. Then drag the shaded pieces of the bottom bar onto the top bar.';
    },
    cut: function (st, bar) {
        var v = look(st), q = bar === 1 ? st.a : st.b, k = bar === 1 ? st.k1 : st.k2, name = bar === 1 ? 'top' : 'bottom', other = bar === 1 ? 'bottom' : 'top';
        var first = k === 1 ? 'The ' + name + ' bar is back to ' + m(q[1]) + ' pieces, so it shows ' + m(fr(q[0], q[1])) + ' again.'
            : 'Each piece of the ' + name + ' bar is cut into ' + m(k) + ', so the bar has ' + m(q[1] * k) + ' pieces and ' + m(fr(q[0], q[1])) + ' is written ' + m(fr(q[0] * k, q[1] * k)) + '. The shaded amount has not changed.';
        if (v.match) return first + ' Both bars now have ' + m(v.p1) + ' pieces, so every piece is the same size. Drag the shaded pieces of the bottom bar onto the top bar, or press ' + LABEL.add + '.';
        return first + ' The ' + other + ' bar has ' + m(bar === 1 ? v.p2 : v.p1) + ' pieces, so the pieces of the two bars are still different sizes.';
    },
    notYet: function (st) {
        var v = look(st);
        return 'Not yet. A piece of the top bar is ' + m(fr(1, v.p1)) + ' of the whole and a piece of the bottom bar is ' + m(fr(1, v.p2)) + ', so the pieces cannot be counted together. '
            + 'Cut the bars until every piece is the same size.';
    },
    added: function (st) {
        var v = look(st), n = v.s1 + v.s2, g = gcd(n, v.p1), l = lcm(st.a[1], st.b[1]);
        var t = 'Correct. ' + m(v.s1) + ' pieces and ' + m(v.s2) + ' pieces of the same size make ' + m(n) + ' pieces: ' + m(fr(v.s1, v.p1) + ' + ' + fr(v.s2, v.p2) + ' = ' + fr(n, v.p1)) + '.';
        if (g > 1) t += ' The sum can be simplified: ' + m(fr(n, v.p1) + ' = ' + (v.p1 / g === 1 ? '1' : fr(n / g, v.p1 / g))) + '.';
        if (v.p1 > l) t += ' The least common denominator, ' + m(l) + ', would also work, with fewer pieces.';
        return t;
    },
    shown: function (st) {
        var v = look(st);
        return 'The least common multiple of ' + m(st.a[1]) + ' and ' + m(st.b[1]) + ' is ' + m(v.p1) + ', so both bars are cut into ' + m(v.p1) + ' pieces: '
            + m(fr(st.a[0], st.a[1]) + ' = ' + fr(v.s1, v.p1)) + ' and ' + m(fr(st.b[0], st.b[1]) + ' = ' + fr(v.s2, v.p2)) + '. Now drag the shaded pieces of the bottom bar onto the top bar, or press ' + LABEL.add + '.';
    },
    missed: 'Drop the pieces on the top bar to add them.',
    over: 'The pieces are added. Choose another pair of fractions, or press Start over.'
};
function start(src) {
    var q = parse(src), st = { src: src, a: q.a, b: q.b, k1: 1, k2: 1, done: false, msg: '' };
    st.msg = MSG.prompt(st);
    return st;
}
function copy(st) { return { src: st.src, a: st.a, b: st.b, k1: st.k1, k2: st.k2, done: st.done, msg: st.msg }; }
function say(st, text) { var n = copy(st); n.msg = text; return n; }
/* act: 'cut1:3' (cut each piece of the top bar into 3), 'cut2:4', 'add', 'show', 'reset', 'miss' (the pieces were let go off the top bar) */
function can(st, act) {
    var mm = /^cut([12]):(\d)$/.exec(act), k;
    if (act === 'reset') return st.done || st.k1 !== 1 || st.k2 !== 1;
    if (st.done) return false;
    if (mm) { k = +mm[2]; return CUTS.indexOf(k) !== -1 && (mm[1] === '1' ? st.a[1] : st.b[1]) * k <= MOST && k !== (mm[1] === '1' ? st.k1 : st.k2); }
    if (act === 'show') { k = lcm(st.a[1], st.b[1]); return st.a[1] * st.k1 !== k || st.b[1] * st.k2 !== k; }
    return act === 'add' || act === 'miss';
}
function apply(st, act) {
    var mm = /^cut([12]):(\d)$/.exec(act), n, l;
    if (!can(st, act)) return st.done && (act === 'add' || act === 'miss') ? say(st, MSG.over) : st;
    if (act === 'reset') return start(st.src);
    n = copy(st);
    if (mm) { if (mm[1] === '1') n.k1 = +mm[2]; else n.k2 = +mm[2]; n.msg = MSG.cut(n, +mm[1]); return n; }
    if (act === 'show') { l = lcm(st.a[1], st.b[1]); n.k1 = l / st.a[1]; n.k2 = l / st.b[1]; n.msg = MSG.shown(n); return n; }
    if (act === 'miss') return say(st, MSG.missed);
    if (!look(st).match) return say(st, MSG.notYet(st));
    n.done = true; n.msg = MSG.added(st);
    return n;
}
/* the line of math under the bars */
function eqTex(st) {
    var v = look(st), t = fr(st.a[0], st.a[1]) + ' + ' + fr(st.b[0], st.b[1]), n = v.s1 + v.s2, g = gcd(n, v.p1);
    if (st.k1 !== 1 || st.k2 !== 1) t += ' = ' + fr(v.s1, v.p1) + ' + ' + fr(v.s2, v.p2);
    if (st.done) { t += ' = ' + fr(n, v.p1); if (g > 1) t += ' = ' + (v.p1 / g === 1 ? '1' : fr(n / g, v.p1 / g)); }
    return t;
}
function describe(st) {
    var v = look(st);
    if (st.done) return 'One bar cut into ' + v.p1 + ' equal pieces. ' + v.s1 + ' pieces are shaded green and ' + v.s2 + ' pieces are shaded gold, ' + (v.s1 + v.s2) + ' in all. The bottom bar is empty.';
    return 'Two bars of the same length. The top bar is cut into ' + v.p1 + ' equal pieces and ' + v.s1 + ' are shaded. The bottom bar is cut into ' + v.p2 + ' equal pieces and ' + v.s2 + ' are shaded.';
}
AF.bars = { start: start, can: can, apply: apply, look: look, eqTex: eqTex, describe: describe, parse: parse, MSG: MSG, LABEL: LABEL, CUTS: CUTS, MOST: MOST };

/* ---------- drawing ---------- */
var H = 178, BH = 46, YA = 14, YB = 116, GREEN = '#21442B', GOLD = '#DDA15E', GOLDLINE = '#BC6C26', INK = '#42260D', PAPER = '#FFFDF8';
function view(narrow) { var w = narrow ? 320 : 600, pad = narrow ? 6 : 12; return { w: w, h: H, pad: pad, bw: w - 2 * pad }; }
function bar(g, y, pieces, groups, fills) {
    /* fills: [{ from, to, color, dashed }] in pieces.  groups: how many pieces make one piece of the uncut bar. */
    var s = '<rect x="' + g.pad + '" y="' + y + '" width="' + g.bw + '" height="' + BH + '" fill="' + PAPER + '"/>', i, x, u = g.bw / pieces;
    fills.forEach(function (f) {
        if (f.to <= f.from) return;
        s += '<rect class="af-fill" x="' + (g.pad + f.from * u) + '" y="' + y + '" width="' + ((f.to - f.from) * u) + '" height="' + BH + '" fill="' + f.color + '"' + (f.dashed ? ' fill-opacity="0.18"' : '') + '/>';
    });
    for (i = 1; i < pieces; i++) {
        x = g.pad + i * u;
        s += '<line x1="' + x + '" y1="' + y + '" x2="' + x + '" y2="' + (y + BH) + '" stroke="' + INK + '" stroke-width="' + (i % groups === 0 ? 2 : 1) + '"' + (i % groups === 0 ? '' : ' stroke-dasharray="4 3"') + '/>';
    }
    return s + '<rect x="' + g.pad + '" y="' + y + '" width="' + g.bw + '" height="' + BH + '" fill="none" stroke="' + INK + '" stroke-width="2.5"/>';
}
/* lift: while the shaded pieces of the bottom bar are being dragged, how far they have moved (in drawing units) */
function svg(st, narrow, lift) {
    var g = view(narrow), v = look(st), s, u2 = g.bw / v.p2, top = [{ from: 0, to: v.s1, color: GREEN }], bottom = [];
    if (st.done) top.push({ from: v.s1, to: v.s1 + v.s2, color: GOLD });
    bottom.push({ from: 0, to: v.s2, color: GOLD, dashed: st.done || !!lift });
    s = '<svg viewBox="0 0 ' + g.w + ' ' + g.h + '" role="img" aria-label="' + describe(st) + '" xmlns="http://www.w3.org/2000/svg">';
    s += bar(g, YA, v.p1, st.k1, top) + bar(g, YB, v.p2, st.k2, bottom);
    if (lift) {                                  /* the pieces in the hand */
        s += '<g class="af-ghost" transform="translate(' + lift.dx + ' ' + lift.dy + ')"><rect x="' + g.pad + '" y="' + YB + '" width="' + (v.s2 * u2) + '" height="' + BH + '" fill="' + GOLD + '" fill-opacity="0.85" stroke="' + GOLDLINE + '" stroke-width="2"/>';
        for (var i = 1; i < v.s2; i++) s += '<line x1="' + (g.pad + i * u2) + '" y1="' + YB + '" x2="' + (g.pad + i * u2) + '" y2="' + (YB + BH) + '" stroke="' + GOLDLINE + '" stroke-width="1"/>';
        s += '</g>';
    }
    return s + '</svg>';
}
AF.bars.svg = svg; AF.bars.view = view; AF.bars.geo = { H: H, BH: BH, YA: YA, YB: YB };

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), h = '<div class="af-pills" role="group" aria-label="Choose two fractions">';
            data.presets.forEach(function (src, i) { var q = parse(src); h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + fr(q.a[0], q.a[1]) + ' + ' + fr(q.b[0], q.b[1]) + '$</button>'; });
            h += '</div>';
            [1, 2].forEach(function (bar) {
                h += '<div class="af-cuts" role="group" aria-label="Cut the ' + (bar === 1 ? 'top' : 'bottom') + ' bar"><span class="af-cutlab">' + (bar === 1 ? 'Top bar' : 'Bottom bar') + ': cut each piece into</span>';
                CUTS.forEach(function (k) { h += '<button class="af-cut" data-move="cut' + bar + ':' + k + '">' + k + '</button>'; });
                h += '</div>';
            });
            /* The drawing is redrawn while the pieces move, so the place a finger holds is a pad of its own over the bottom bar:
               a phone drops a drag whose first target has left the page. */
            h += '<div class="af-fig"><div class="af-figsvg" style="position:relative"><div class="af-figart"></div>'
                + '<div class="af-grab" data-grab="bar" style="position:absolute;left:0;right:0;top:' + (100 * (YB - 8) / H) + '%;bottom:0"></div></div>'
                + '<div class="af-figctl">';
            ['add', 'show', 'reset'].forEach(function (a) { h += '<button class="af-btn ' + (a === 'add' ? 'alt' : 'quiet') + '" data-move="' + a + '">' + LABEL[a] + '</button>'; });
            h += '</div><div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div></div>';
            host.innerHTML = h;
            var box = host.querySelector('.af-figsvg'), art = host.querySelector('.af-figart'), drag = null, wasNarrow = null;
            function narrow() { return (host.clientWidth || 640) < 520; }
            function draw(lift) { art.innerHTML = svg(st, narrow(), lift); }
            function show() {
                wasNarrow = narrow();
                draw(null);
                host.querySelector('.af-figeq').innerHTML = '$' + eqTex(st) + '$';
                host.querySelector('.af-figmsg').innerHTML = st.msg;
                Array.prototype.forEach.call(host.querySelectorAll('[data-move]'), function (b) {
                    var act = b.getAttribute('data-move'), mm = /^cut([12]):(\d)$/.exec(act);
                    if (mm) { b.classList.toggle('on', +mm[2] === (mm[1] === '1' ? st.k1 : st.k2)); b.disabled = st.done || (!can(st, act) && !b.classList.contains('on')); }
                    else b.disabled = act === 'add' ? st.done : !can(st, act);
                });
                box.classList.toggle('done', st.done);
                typeset(host.querySelector('.af-fig'));
            }
            host.addEventListener('click', function (e) {
                var b = e.target.closest ? e.target.closest('button') : null; if (!b || b.disabled) return;
                if (b.hasAttribute('data-eq')) {
                    st = start(data.presets[+b.getAttribute('data-eq')]);
                    Array.prototype.forEach.call(host.querySelectorAll('[data-eq]'), function (x) { x.classList.toggle('on', x === b); });
                } else if (b.hasAttribute('data-move')) st = apply(st, b.getAttribute('data-move'));
                else return;
                show();
            });
            window.addEventListener('resize', function () { if (!drag && wasNarrow !== null && narrow() !== wasNarrow) show(); });

            /* ---- dragging: a press on the bottom bar picks its shaded pieces up, they follow the pointer, and letting go over the top bar adds them ---- */
            function where(e) {                      /* the pointer in drawing units */
                var r = box.querySelector('svg').getBoundingClientRect(), g = view(drag.narrow);
                return { x: (e.clientX - r.left) * g.w / r.width, y: (e.clientY - r.top) * g.h / r.height };
            }
            function follow(e) {
                var p = where(e), g = view(drag.narrow), v = look(st), wide = v.s2 * g.bw / v.p2;
                drag.dx = Math.max(0, Math.min(g.bw - wide, p.x - drag.x0));
                drag.dy = Math.max(YA - YB, Math.min(0, p.y - drag.y0));
                draw({ dx: drag.dx, dy: drag.dy });
            }
            function endDrag() {
                if (!drag) return;
                try { box.releasePointerCapture(drag.id); } catch (err) {}
                box.classList.remove('dragging');
                drag = null;
            }
            box.addEventListener('pointerdown', function (e) {
                var g = e.target.closest ? e.target.closest('[data-grab]') : null;
                if (!g || drag || st.done || (e.button != null && e.button > 0)) return;
                e.preventDefault();
                drag = { id: e.pointerId, narrow: narrow(), dx: 0, dy: 0 };
                var p = where(e); drag.x0 = p.x; drag.y0 = p.y;
                try { box.setPointerCapture(e.pointerId); } catch (err) {}
                box.classList.add('dragging');
                follow(e);
            });
            box.addEventListener('pointermove', function (e) { if (drag && e.pointerId === drag.id) { e.preventDefault(); follow(e); } });
            box.addEventListener('pointerup', function (e) {
                if (!drag || e.pointerId !== drag.id) return;
                follow(e);
                var moved = drag.dy, over = moved <= (YA - YB) / 2;      /* let go nearer the top bar than the bottom bar */
                endDrag();
                if (over) st = apply(st, 'add'); else if (moved < -6) st = apply(st, 'miss');
                show();
            });
            box.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.id) { endDrag(); show(); } });
            /* a finger that starts on the bottom bar moves the pieces; it does not scroll the page */
            box.addEventListener('touchstart', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            box.addEventListener('touchmove', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
