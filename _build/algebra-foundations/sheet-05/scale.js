/* Algebra Foundations 5: the See It figure, a balance scale with bags and blocks on both pans.
   AF.scale is the model: pure functions that hold what is on each pan and what each move does (runs in Node).
   AF.figure draws it and wires the buttons (browser only). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('../shell/core.js'); require('../shell/linear.js'); }
var L = AF.linear;

var MSG = {
    start: 'The two pans balance.',
    bag: 'One bag came off each pan, so the pans still balance.',
    block: 'One block came off each pan, so the pans still balance.',
    left: 'Something came off the left pan only, so the pans no longer balance. Undo the move to go on.',
    undo: 'The last move was undone.',
    split: function (k, n) { return 'The ' + k + ' bags balance ' + n + ' blocks, so one bag balances ' + (n / k) + (n / k === 1 ? ' block.' : ' blocks.'); },
    solved: function (v, val, total) { return 'One bag holds ' + val + (val === 1 ? ' block' : ' blocks') + ', so $' + v + ' = ' + val + '$. In the equation you started with, both sides come to $' + total + '$.'; }
};
var LABEL = { bag: 'Take 1 bag from each pan', block: 'Take 1 block from each pan', split: 'Split each pan into equal groups',
    left: 'Take from the left pan only', undo: 'Undo', reset: 'Start over' };

function count(side) {
    var x = 0, u = 0;
    side.forEach(function (ch) {
        if (ch.t !== 'T' || ch.c.d !== 1 || ch.c.n < 0) throw new Error('the scale holds whole, positive terms only');
        if (ch.v) x += ch.c.n; else u += ch.c.n;
    });
    return { x: x, u: u };
}
function sideTex(p, v) {
    var parts = [];
    if (p.x) parts.push((p.x === 1 ? '' : p.x) + v);
    if (p.u) parts.push(String(p.u));
    return parts.length ? parts.join(' + ') : '0';
}
function eqTex(st) { return sideTex(st.L, st.v) + (st.tipped ? ' \\ne ' : ' = ') + sideTex(st.R, st.v); }
function weight(st, p) { return p.x * st.val + p.u; }
/* -1: the left pan is lighter and rises.  0: level.  1: the left pan is heavier. */
function tilt(st) { var d = weight(st, st.L) - weight(st, st.R); return d < 0 ? -1 : d > 0 ? 1 : 0; }
function solved(st) {
    return !st.tipped && ((st.L.x === 1 && st.L.u === 0 && st.R.x === 0) || (st.R.x === 1 && st.R.u === 0 && st.L.x === 0));
}
function start(src) {
    var prob = L.make(src), res = L.solve(prob);
    if (res.concl.kind !== 'one' || res.concl.value.d !== 1 || res.concl.value.n < 1) throw new Error('the scale needs a whole, positive answer: ' + src);
    var st = { src: src, v: prob.v, val: res.concl.value.n, L: count(prob.L), R: count(prob.R), tipped: false, prev: null, log: [], msg: MSG.start };
    st.total = weight(st, st.L);
    return st;
}
function can(st, act) {
    if (act === 'undo') return !!st.prev;
    if (act === 'reset') return true;
    if (st.tipped || solved(st)) return false;
    if (act === 'bag') return st.L.x >= 1 && st.R.x >= 1;
    if (act === 'block') return st.L.u >= 1 && st.R.u >= 1;
    if (act === 'left') return st.L.x + st.L.u >= 1;
    if (act === 'split') {
        var bags = st.L.x && !st.L.u && !st.R.x ? st.L.x : (st.R.x && !st.R.u && !st.L.x ? st.R.x : 0);
        return bags >= 2;
    }
    return false;
}
function apply(st, act) {
    if (!can(st, act)) return st;
    if (act === 'undo') { var p = st.prev; return { src: p.src, v: p.v, val: p.val, total: p.total, L: p.L, R: p.R, tipped: p.tipped, prev: p.prev, log: p.log, msg: MSG.undo }; }
    if (act === 'reset') return start(st.src);
    var n = { src: st.src, v: st.v, val: st.val, total: st.total, L: { x: st.L.x, u: st.L.u }, R: { x: st.R.x, u: st.R.u }, tipped: false, prev: st, log: st.log.slice(), msg: '' };
    if (act === 'bag') { n.L.x--; n.R.x--; n.msg = MSG.bag; n.log.push('Subtract $' + st.v + '$ from both sides: $' + eqTex(n) + '$'); }
    else if (act === 'block') { n.L.u--; n.R.u--; n.msg = MSG.block; n.log.push('Subtract $1$ from both sides: $' + eqTex(n) + '$'); }
    else if (act === 'left') { if (n.L.x) n.L.x--; else n.L.u--; n.tipped = true; n.msg = MSG.left; }
    else if (act === 'split') {
        var onLeft = st.L.x > 0, k = onLeft ? st.L.x : st.R.x, blocks = onLeft ? st.R.u : st.L.u;
        if (onLeft) { n.L.x = 1; n.R.u = blocks / k; } else { n.R.x = 1; n.L.u = blocks / k; }
        n.msg = MSG.split(k, blocks); n.log.push('Divide both sides by $' + k + '$: $' + eqTex(n) + '$');
    }
    if (solved(n)) n.msg += ' ' + MSG.solved(n.v, n.val, n.total);
    return n;
}
function describe(st) {
    function pan(p) { return p.x + (p.x === 1 ? ' bag' : ' bags') + ' and ' + p.u + (p.u === 1 ? ' block' : ' blocks'); }
    var t = tilt(st);
    return 'Balance scale. Left pan: ' + pan(st.L) + '. Right pan: ' + pan(st.R) + '. ' + (t === 0 ? 'The pans balance.' : t < 0 ? 'The left pan is higher.' : 'The left pan is lower.');
}
AF.scale = { start: start, can: can, apply: apply, eqTex: eqTex, tilt: tilt, solved: solved, describe: describe, MSG: MSG, LABEL: LABEL };

/* ---------- drawing ---------- */
function panSvg(p, cx, y, v) {
    /* bags in a row, then blocks in columns of two, centered on the tray */
    var bw = 30, bh = 38, gap = 4, bl = 15, cols = Math.ceil(p.u / 2), i, s = '';
    var width = p.x * (bw + gap) + cols * (bl + 3), x = cx - width / 2;
    for (i = 0; i < p.x; i++) {
        s += '<rect x="' + x + '" y="' + (y - bh) + '" width="' + bw + '" height="' + bh + '" rx="7" fill="#21442B"/>'
           + '<text x="' + (x + bw / 2) + '" y="' + (y - bh / 2 + 6) + '" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="19" fill="#FFFFFF">' + v + '</text>';
        x += bw + gap;
    }
    for (i = 0; i < p.u; i++) {
        var col = Math.floor(i / 2), rowi = i % 2;
        s += '<rect x="' + (x + col * (bl + 3)) + '" y="' + (y - bl - rowi * (bl + 2)) + '" width="' + bl + '" height="' + bl + '" rx="2" fill="#DDA25E" stroke="#BC6C26" stroke-width="1.5"/>';
    }
    return s;
}
function svg(st) {
    var t = AF.scale.tilt(st), ang = t * -7 * Math.PI / 180, cx = 320, cy = 40, arm = 180;
    /* a positive angle lowers the right end, which is what a lighter left pan does */
    var dx = arm * Math.cos(ang), dy = arm * Math.sin(ang);
    var lx = cx - dx, ly = cy - dy, rx = cx + dx, ry = cy + dy, drop = 96;
    function pan(px, py, p) {
        var ty = py + drop;
        return '<line x1="' + px + '" y1="' + py + '" x2="' + (px - 84) + '" y2="' + ty + '" stroke="#8B5E3C" stroke-width="2"/>'
             + '<line x1="' + px + '" y1="' + py + '" x2="' + (px + 84) + '" y2="' + ty + '" stroke="#8B5E3C" stroke-width="2"/>'
             + '<rect x="' + (px - 104) + '" y="' + ty + '" width="208" height="8" rx="4" fill="#8B5E3C"/>' + panSvg(p, px, ty, st.v);
    }
    return '<svg viewBox="0 0 640 232" role="img" aria-label="' + AF.scale.describe(st) + '" xmlns="http://www.w3.org/2000/svg">'
        + '<rect x="312" y="' + cy + '" width="16" height="164" fill="#42260D"/><rect x="250" y="' + (cy + 162) + '" width="140" height="12" rx="5" fill="#42260D"/>'
        + '<line x1="' + lx + '" y1="' + ly + '" x2="' + rx + '" y2="' + ry + '" stroke="#42260D" stroke-width="8" stroke-linecap="round"/>'
        + '<circle cx="' + cx + '" cy="' + cy + '" r="9" fill="#DDA25E" stroke="#42260D" stroke-width="3"/>'
        + pan(lx, ly, st.L) + pan(rx, ry, st.R) + '</svg>';
}
AF.scale.svg = svg;

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), which = 0, h = '<div class="af-pills" role="group" aria-label="Choose an equation">';
            data.presets.forEach(function (src, i) { h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + L.stem(L.make(src)) + '$</button>'; });
            h += '</div><div class="af-figctl">';
            ['bag', 'block', 'split', 'left', 'undo', 'reset'].forEach(function (a) { h += '<button class="af-btn ' + (a === 'undo' || a === 'reset' || a === 'left' ? 'quiet' : 'alt') + '" data-move="' + a + '">' + LABEL[a] + '</button>'; });
            h += '</div><div class="af-fig"><div class="af-figsvg"></div><div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div><ol class="af-figlog"></ol></div>';
            host.innerHTML = h;
            function show() {
                host.querySelector('.af-figsvg').innerHTML = svg(st);
                host.querySelector('.af-figeq').innerHTML = '$' + eqTex(st) + '$';
                host.querySelector('.af-figmsg').innerHTML = st.msg;
                host.querySelector('.af-figlog').innerHTML = st.log.map(function (l) { return '<li>' + l + '</li>'; }).join('');
                Array.prototype.forEach.call(host.querySelectorAll('[data-move]'), function (b) { b.disabled = !can(st, b.getAttribute('data-move')); });
                typeset(host.querySelector('.af-fig'));
            }
            host.addEventListener('click', function (e) {
                var b = e.target.closest ? e.target.closest('button') : null; if (!b || b.disabled) return;
                if (b.hasAttribute('data-eq')) {
                    which = +b.getAttribute('data-eq'); st = start(data.presets[which]);
                    Array.prototype.forEach.call(host.querySelectorAll('[data-eq]'), function (x) { x.classList.toggle('on', x === b); });
                } else if (b.hasAttribute('data-move')) st = apply(st, b.getAttribute('data-move'));
                else return;
                show();
            });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
