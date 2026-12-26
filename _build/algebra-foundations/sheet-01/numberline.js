/* Algebra Foundations 1: the number line with jumps (the See It figure).
   A preset is a short line of additions and subtractions, such as '-3 + 7 - (-2)'.  The dot starts on the first
   number, and the student shows each operation as a jump: by dragging the dot, by tapping a number on the line,
   or with the buttons.  The page says whether the landing is the one the operation gives, and why.
   The first half is the figure's own model: pure functions, so the checker can walk every button and every
   landing in Node.  The second half draws it and listens for the mouse, the finger and the buttons. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('../shell/core.js'); require('../shell/signed.js'); }
var L = AF.signed;
var MIN = -10, MAX = 10;

/* ---------- the model ---------- */
var LABEL = { left: 'Move 1 left', right: 'Move 1 right', land: 'Land here', show: 'Show this jump', reset: 'Start over' };
function m(t) { return '$' + t + '$'; }
function pn(n) { return n < 0 ? '(' + n + ')' : String(n); }
function opTex(j) { return (j.o === '+' ? '+ ' : '- ') + pn(j.n); }
function side(d) { return d > 0 ? 'right' : 'left'; }
function rule(j) {                             /* the sentence that says which way this operation moves */
    if (j.o === '+') return j.n > 0 ? 'Adding a positive number moves to the right.' : 'Adding a negative number moves to the left.';
    return j.n > 0 ? 'Subtracting ' + m(j.n) + ' is the same as adding ' + m(-j.n) + ', so the dot moves to the left.'
                   : 'Subtracting ' + m(j.n) + ' is the same as adding ' + m(-j.n) + ', so the dot moves to the right.';
}
function why(j, from, to) {                    /* what a finished jump did */
    var len = Math.abs(j.d);
    if (j.o === '+') return 'Adding ' + m(j.n) + ' moves ' + m(len) + ' to the ' + side(j.d) + ', from ' + m(from) + ' to ' + m(to) + '.';
    return 'Subtracting ' + m(j.n) + ' is the same as adding ' + m(-j.n) + ', so the dot moves ' + m(len) + ' to the ' + side(j.d) + ', from ' + m(from) + ' to ' + m(to) + '.';
}
var MSG = {
    prompt: function (j, from) { return 'The dot is at ' + m(from) + '. Show ' + m(opTex(j)) + ': move the dot to where this jump lands.'; },
    right: function (j, from, to) { return 'Correct. ' + why(j, from, to); },
    shown: function (j, from, to) { return 'Here is the jump. ' + why(j, from, to); },
    wrongWay: function (j, from) { return 'Not quite. ' + rule(j) + ' Try the jump again from ' + m(from) + '.'; },
    wrongLength: function (j, from, got) { return 'Not quite. The dot moved the correct way, but this jump is ' + m(Math.abs(j.d)) + ' long and yours was ' + m(Math.abs(got)) + ' long. Try the jump again from ' + m(from) + '.'; },
    still: 'Move the dot first. Then land the jump.',
    moved: function (from, pos) { return 'The dot is ' + m(Math.abs(pos - from)) + ' to the ' + side(pos - from) + ' of ' + m(from) + '. Press Land here when the jump is the length you want.'; },
    done: function (tex, value) { return 'The dot ends at ' + m(value) + ', so ' + m(tex + ' = ' + value) + '.'; },
    over: 'Every jump is done. Choose another line of numbers, or press Start over.'
};
function start(src) {
    var lv = L.parse(src), jumps = [], at, i;
    if (!lv.xs.every(function (x) { return x.t === 'N'; }) || !lv.ops.length || !lv.ops.every(function (o) { return (o.o === '+' || o.o === '-') && !o.jux; }))
        throw new Error('the number line shows additions and subtractions of whole numbers: ' + src);
    at = lv.xs[0].v;
    if (at < MIN || at > MAX) throw new Error('the number line runs from ' + MIN + ' to ' + MAX + ': ' + src);
    for (i = 0; i < lv.ops.length; i++) {
        var n = lv.xs[i + 1].v, d = lv.ops[i].o === '+' ? n : -n;
        if (n === 0) throw new Error('a jump of zero shows nothing: ' + src);
        at += d;
        if (at < MIN || at > MAX) throw new Error('a jump leaves the number line: ' + src);
        jumps.push({ o: lv.ops[i].o, n: n, d: d });
    }
    return { src: src, tex: L.levelTex(lv), first: lv.xs[0].v, jumps: jumps, i: 0, from: lv.xs[0].v, pos: lv.xs[0].v, done: false,
        arcs: [], log: [], msg: MSG.prompt(jumps[0], lv.xs[0].v) };
}
function copy(st) {
    return { src: st.src, tex: st.tex, first: st.first, jumps: st.jumps, i: st.i, from: st.from, pos: st.pos, done: st.done,
        arcs: st.arcs.slice(), log: st.log.slice(), msg: st.msg };
}
function want(st) { var j = st.jumps[st.i]; return st.done ? null : { from: st.from, to: st.from + j.d, jump: j }; }
function jumpTex(j, from, to) {                /* the line a finished jump writes under the figure */
    if (j.o === '+') return from + ' + ' + pn(j.n) + ' = ' + to;
    return from + ' - ' + pn(j.n) + ' = ' + from + ' + ' + pn(-j.n) + ' = ' + to;
}
function clamp(p) { return Math.max(MIN, Math.min(MAX, Math.round(p))); }
/* the dot is moved to a place on the line, without landing yet */
function setPos(st, p) {
    if (st.done) return st;
    var n = copy(st);
    n.pos = clamp(p);
    n.msg = n.pos === n.from ? MSG.prompt(n.jumps[n.i], n.from) : MSG.moved(n.from, n.pos);
    return n;
}
function finish(n, j, from, to, lead) {
    n.arcs.push({ from: from, to: to });
    n.log.push(m(jumpTex(j, from, to)));
    n.i++; n.from = to; n.pos = to;
    if (n.i === n.jumps.length) { n.done = true; n.msg = lead + ' ' + MSG.done(n.tex, to); }
    else n.msg = lead + ' ' + MSG.prompt(n.jumps[n.i], to);
    return n;
}
/* the jump is landed where the dot is now */
function land(st) {
    if (st.done) return say(st, MSG.over);
    if (st.pos === st.from) return say(st, MSG.still);
    var n = copy(st), w = want(st), j = w.jump, got = st.pos - st.from;
    if (st.pos === w.to) return finish(n, j, w.from, w.to, MSG.right(j, w.from, w.to));
    n.pos = n.from;
    n.msg = (got > 0) !== (j.d > 0) ? MSG.wrongWay(j, n.from) : MSG.wrongLength(j, n.from, got);
    return n;
}
function say(st, text) { var n = copy(st); n.msg = text; return n; }
function can(st, act) {
    if (act === 'reset') return st.i > 0 || st.pos !== st.from;
    if (st.done) return false;
    if (act === 'left') return st.pos > MIN;
    if (act === 'right') return st.pos < MAX;
    if (act === 'land') return st.pos !== st.from;
    return act === 'show';
}
function apply(st, act) {
    if (!can(st, act)) return st;
    if (act === 'reset') return start(st.src);
    if (act === 'left') return setPos(st, st.pos - 1);
    if (act === 'right') return setPos(st, st.pos + 1);
    if (act === 'land') return land(st);
    var w = want(st);
    return finish(copy(st), w.jump, w.from, w.to, MSG.shown(w.jump, w.from, w.to));
}
function describe(st) {
    var t = 'Number line from ' + MIN + ' to ' + MAX + '. The dot is at ' + st.pos + '.';
    if (st.arcs.length) t += ' Jumps so far: ' + st.arcs.map(function (a) { return 'from ' + a.from + ' to ' + a.to; }).join(', ') + '.';
    if (!st.done && st.pos !== st.from) t += ' The jump being made starts at ' + st.from + '.';
    return t;
}
AF.line = { start: start, can: can, apply: apply, setPos: setPos, land: land, want: want, jumpTex: jumpTex, describe: describe, MSG: MSG, LABEL: LABEL, MIN: MIN, MAX: MAX };

/* ---------- drawing ---------- */
var H = 150, Y = 104, GREEN = '#21442B', GOLD = '#BC6C26', INK = '#42260D';
var GRAB_TOP = Math.round(100 * (Y - 44) / H);        /* the part of the drawing that takes a press: from above the dot down to the numbers */
function view(narrow) { var w = narrow ? 360 : 640, pad = narrow ? 20 : 40; return { w: w, h: H, pad: pad, u: (w - 2 * pad) / (MAX - MIN) }; }
function xOf(v, narrow) { var g = view(narrow); return g.pad + (v - MIN) * g.u; }
function valueAt(x, narrow) { var g = view(narrow); return clamp((x - g.pad) / g.u + MIN); }
function minus(v) { return String(v).replace('-', '\u2212'); }
function signed(d) { return (d > 0 ? '+' : '\u2212') + Math.abs(d); }
function arc(x1, x2, d, color, dashed) {
    var y0 = Y - 13, h = 16 + Math.min(Math.abs(d), 8) * 5, xm = (x1 + x2) / 2;
    return '<path d="M ' + x1 + ' ' + y0 + ' Q ' + xm + ' ' + (y0 - 2 * h) + ' ' + x2 + ' ' + y0 + '" fill="none" stroke="' + color + '" stroke-width="2.5"'
        + (dashed ? ' stroke-dasharray="6 5"' : '') + ' marker-end="url(#af-tip-' + (dashed ? 'b' : 'a') + ')"/>'
        + '<text x="' + xm + '" y="' + (y0 - h - 7) + '" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="700" fill="' + color + '">' + signed(d) + '</text>';
}
function svg(st, narrow, lift) {
    var g = view(narrow), v, x, s, moved = !st.done && st.pos !== st.from;
    s = '<svg viewBox="0 0 ' + g.w + ' ' + g.h + '" role="img" aria-label="' + describe(st) + '" xmlns="http://www.w3.org/2000/svg"><defs>'
        + '<marker id="af-tip-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="' + GREEN + '"/></marker>'
        + '<marker id="af-tip-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="' + GOLD + '"/></marker></defs>';
    s += '<line x1="' + (g.pad - 12) + '" y1="' + Y + '" x2="' + (g.w - g.pad + 12) + '" y2="' + Y + '" stroke="' + INK + '" stroke-width="2.5" stroke-linecap="round"/>';
    for (v = MIN; v <= MAX; v++) {
        x = xOf(v, narrow);
        s += '<line x1="' + x + '" y1="' + (Y - (v % 5 === 0 ? 8 : 5)) + '" x2="' + x + '" y2="' + (Y + (v % 5 === 0 ? 8 : 5)) + '" stroke="' + INK + '" stroke-width="' + (v === 0 ? 2.5 : 1.5) + '"/>';
        if (!narrow || v % 2 === 0) s += '<text x="' + x + '" y="' + (Y + 27) + '" text-anchor="middle" font-family="Inter, sans-serif" font-size="13"' + (v === 0 ? ' font-weight="700"' : '') + ' fill="' + INK + '">' + minus(v) + '</text>';
    }
    st.arcs.forEach(function (a) { s += arc(xOf(a.from, narrow), xOf(a.to, narrow), a.to - a.from, GREEN, false); });
    if (moved) {
        s += arc(xOf(st.from, narrow), xOf(st.pos, narrow), st.pos - st.from, GOLD, true);
        s += '<circle cx="' + xOf(st.from, narrow) + '" cy="' + Y + '" r="7" fill="#FFFFFF" stroke="' + GOLD + '" stroke-width="2.5"/>';
    }
    x = xOf(st.pos, narrow);
    s += '<circle class="af-dot" cx="' + x + '" cy="' + Y + '" r="9" fill="' + (st.done ? GREEN : GOLD) + '" stroke="#FFFFFF" stroke-width="2"/>';
    if (moved) {                                 /* the number under the dot, shown above it (higher under a finger) */
        var by = Y - 34 - (lift || 0);
        s += '<g class="af-ghost"><rect x="' + (x - 17) + '" y="' + (by - 15) + '" width="34" height="22" rx="6" fill="#FFFFFF" stroke="' + GOLD + '" stroke-width="1.5"/>'
            + '<text x="' + x + '" y="' + (by + 1) + '" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="700" fill="' + INK + '">' + minus(st.pos) + '</text></g>';
    }
    return s + '</svg>';
}
AF.line.svg = svg; AF.line.xOf = xOf; AF.line.valueAt = valueAt; AF.line.view = view;

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), h = '<div class="af-pills" role="group" aria-label="Choose a line of numbers">';
            data.presets.forEach(function (src, i) { h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + L.stem(L.make(src)) + '$</button>'; });
            h += '</div><div class="af-figctl">';
            ['left', 'right', 'land', 'show', 'reset'].forEach(function (a) { h += '<button class="af-btn ' + (a === 'show' || a === 'reset' ? 'quiet' : 'alt') + '" data-move="' + a + '">' + LABEL[a] + '</button>'; });
            /* The drawing is redrawn while the dot moves, so the place a finger holds is a pad of its own over the line:
               a phone drops a drag whose first target has left the page. */
            h += '</div><div class="af-fig"><div class="af-figsvg" style="position:relative"><div class="af-figart"></div>'
                + '<div class="af-grab" data-grab="line" style="position:absolute;left:0;right:0;top:' + GRAB_TOP + '%;bottom:0"></div></div>'
                + '<div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div><ol class="af-figlog"></ol></div>';
            host.innerHTML = h;
            var box = host.querySelector('.af-figsvg'), art = host.querySelector('.af-figart'), drag = null, wasNarrow = null;
            function narrow() { return (host.clientWidth || 640) < 520; }
            function draw(lift) { art.innerHTML = svg(st, narrow(), lift); }
            function show() {
                wasNarrow = narrow();
                draw(0);
                host.querySelector('.af-figeq').innerHTML = '$' + st.tex + (st.done ? ' = ' + st.pos : '') + '$';
                host.querySelector('.af-figmsg').innerHTML = st.msg;
                host.querySelector('.af-figlog').innerHTML = st.log.map(function (l) { return '<li>' + l + '</li>'; }).join('');
                Array.prototype.forEach.call(host.querySelectorAll('[data-move]'), function (b) { b.disabled = !can(st, b.getAttribute('data-move')); });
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

            /* ---- dragging: a press on the line puts the dot under the pointer, the dot follows it, and letting go lands the jump ---- */
            function follow(e) {
                var r = box.querySelector('svg').getBoundingClientRect(), g = AF.line.view(drag.narrow);
                var p = valueAt((e.clientX - r.left) * g.w / r.width, drag.narrow);
                if (p !== st.pos || !drag.drawn) {
                    st = setPos(st, p); drag.drawn = true;
                    draw(drag.touch ? Math.min(26, 30 * g.w / r.width) : 0);       /* under a finger the number rides higher, clear of the fingertip */
                }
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
                drag = { id: e.pointerId, touch: e.pointerType === 'touch', narrow: narrow(), drawn: false };
                try { box.setPointerCapture(e.pointerId); } catch (err) {}
                box.classList.add('dragging');
                follow(e);
            });
            box.addEventListener('pointermove', function (e) { if (drag && e.pointerId === drag.id) { e.preventDefault(); follow(e); } });
            box.addEventListener('pointerup', function (e) {
                if (!drag || e.pointerId !== drag.id) return;
                follow(e);
                endDrag();
                if (st.pos !== st.from) st = land(st);
                show();
            });
            box.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.id) { endDrag(); st = setPos(st, st.from); show(); } });
            /* a finger that starts on the line moves the dot; it does not scroll the page */
            box.addEventListener('touchstart', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            box.addEventListener('touchmove', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
