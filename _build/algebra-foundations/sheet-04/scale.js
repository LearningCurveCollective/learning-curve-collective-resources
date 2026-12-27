/* Algebra Foundations 5: the See It figure, a balance scale with bags and blocks on both pans.
   AF.scale is the model: pure functions that hold what is on each pan and what each move does (runs in Node).
   AF.figure draws it, wires the buttons and lets a student drag bags and blocks by hand (browser only).

   A move is one of two kinds.  A button does a whole step at once (one bag from each pan, one block from each
   pan, a split).  A drag changes one pan: the scale tips, and from there the only moves that go on are the same
   change on the other pan (the pans balance again and the step is written down) or Undo.  So every line the
   scale shows as balanced comes from doing the same thing to both sides. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('../shell/core.js'); require('../shell/linear.js'); }
var L = AF.linear;

var PAN = { L: 'left', R: 'right' };
function otherPan(pan) { return pan === 'L' ? 'R' : 'L'; }
var MSG = {
    start: 'The two pans balance.',
    bag: 'One bag came off each pan, so the pans still balance.',
    block: 'One block came off each pan, so the pans still balance.',
    undo: 'The last move was undone.',
    split: function (k, n) { return 'The ' + k + ' bags balance ' + n + ' blocks, so one bag balances ' + (n / k) + (n / k === 1 ? ' block.' : ' blocks.'); },
    solved: function (v, val, total) { return 'One bag holds ' + val + (val === 1 ? ' block' : ' blocks') + ', so $' + v + ' = ' + val + '$. In the equation you started with, both sides come to $' + total + '$.'; },
    /* one pan changed: what happened, then how to put it right (canMatch: the other pan can get the same change) */
    off: function (item, pan, canMatch) {
        return 'A ' + item + ' came off the ' + PAN[pan] + ' pan only, so the pans no longer balance. ' + MSG.fixOff(item, otherPan(pan), canMatch);
    },
    on: function (item, pan, canMatch) {
        return 'A ' + item + ' went on the ' + PAN[pan] + ' pan only, so the pans no longer balance. ' + MSG.fixOn(item, otherPan(pan), canMatch);
    },
    across: function (item, from) {
        return 'A ' + item + ' moved from the ' + PAN[from] + ' pan to the ' + PAN[otherPan(from)] + ' pan. One pan lost a ' + item + ' and the other gained one, so the pans no longer balance. ' + MSG.fixAcross;
    },
    fixOff: function (item, pan, canMatch) {
        return canMatch ? 'Take a ' + item + ' off the ' + PAN[pan] + ' pan too, or undo the move.' : 'The ' + PAN[pan] + ' pan has no ' + item + ' to take off, so undo the move.';
    },
    fixOn: function (item, pan, canMatch) {
        return canMatch ? 'Put a ' + item + ' on the ' + PAN[pan] + ' pan too, or undo the move.' : 'The ' + PAN[pan] + ' pan has no room for another ' + item + ', so undo the move.';
    },
    fixAcross: 'Undo the move to go on.',
    both: function (item, d) { return 'One ' + item + (d < 0 ? ' came off each pan' : ' went on each pan') + ', so the pans balance again.'; },
    wait: function (fix) { return 'The pans do not balance yet. ' + fix; },
    full: function (item, pan) { return 'The ' + PAN[pan] + ' pan has no room for another ' + item + '.'; },
    done: 'This equation is solved. Choose Start over or another equation to go on.'
};
var LABEL = { bag: 'Take 1 bag from each pan', block: 'Take 1 block from each pan', split: 'Split each pan into equal groups',
    left: 'Take from the left pan only', undo: 'Undo', reset: 'Start over' };

/* how the things on a pan are drawn: bags in a row, then blocks in columns of two */
var BAG_W = 30, BAG_H = 38, BAG_GAP = 4, BLOCK = 15, BLOCK_GAP = 3, PAN_W = 208;
function panWidth(p) { return p.x * (BAG_W + BAG_GAP) + Math.ceil(p.u / 2) * (BLOCK + BLOCK_GAP); }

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
    var st = { src: src, v: prob.v, val: res.concl.value.n, L: count(prob.L), R: count(prob.R), tipped: false, pend: null, prev: null, log: [], msg: MSG.start };
    st.total = weight(st, st.L);
    if (panWidth(st.L) > PAN_W || panWidth(st.R) > PAN_W) throw new Error('the equation does not fit on the pans: ' + src);
    return st;
}
function has(p, item) { return (item === 'bag' ? p.x : p.u) >= 1; }
function room(p, item) { return panWidth({ x: p.x + (item === 'bag' ? 1 : 0), u: p.u + (item === 'block' ? 1 : 0) }) <= PAN_W; }
function change(st, pan, item, d) { if (item === 'bag') st[pan].x += d; else st[pan].u += d; }
/* the state after a move, before the move is made on it */
function next(st) {
    return { src: st.src, v: st.v, val: st.val, total: st.total, L: { x: st.L.x, u: st.L.u }, R: { x: st.R.x, u: st.R.u }, tipped: false, pend: null, prev: st, log: st.log.slice(), msg: '' };
}
/* the same state with another message: a move that was turned away changes nothing else */
function say(st, msg) {
    return { src: st.src, v: st.v, val: st.val, total: st.total, L: st.L, R: st.R, tipped: st.tipped, pend: st.pend, prev: st.prev, log: st.log, msg: msg };
}
/* with one pan changed: how to put the scale right */
function fix(st) {
    var p = st.pend;
    if (p.across) return MSG.fixAcross;
    var o = otherPan(p.pan);
    return p.d < 0 ? MSG.fixOff(p.item, o, has(st[o], p.item)) : MSG.fixOn(p.item, o, room(st[o], p.item));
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
    if (act === 'undo') return say(st.prev, MSG.undo);
    if (act === 'reset') return start(st.src);
    if (act === 'left') return drop(st, st.L.x ? 'bag' : 'block', 'L', 'tray');
    var n = next(st);
    if (act === 'bag') { n.L.x--; n.R.x--; n.msg = MSG.bag; n.log.push('Subtract $' + st.v + '$ from both sides: $' + eqTex(n) + '$'); }
    else if (act === 'block') { n.L.u--; n.R.u--; n.msg = MSG.block; n.log.push('Subtract $1$ from both sides: $' + eqTex(n) + '$'); }
    else if (act === 'split') {
        var onLeft = st.L.x > 0, k = onLeft ? st.L.x : st.R.x, blocks = onLeft ? st.R.u : st.L.u;
        if (onLeft) { n.L.x = 1; n.R.u = blocks / k; } else { n.R.x = 1; n.L.u = blocks / k; }
        n.msg = MSG.split(k, blocks); n.log.push('Divide both sides by $' + k + '$: $' + eqTex(n) + '$');
    }
    if (solved(n)) n.msg += ' ' + MSG.solved(n.v, n.val, n.total);
    return n;
}
/* one bag or block is dragged: item is 'bag' or 'block'; from and to are 'L', 'R' or 'tray' (the shelf of spares) */
function drop(st, item, from, to) {
    if (from === to || (item !== 'bag' && item !== 'block')) return st;
    if (solved(st)) return say(st, MSG.done);
    var p = st.pend, n;
    if (p) {
        var o = p.across ? null : otherPan(p.pan);
        var back = item === p.item && (p.across ? (from === p.to && to === p.from) : (p.d < 0 ? (from === 'tray' && to === p.pan) : (from === p.pan && to === 'tray')));
        if (back) return apply(st, 'undo');                                  /* putting it back is the same as Undo */
        var match = !p.across && item === p.item && (p.d < 0 ? (from === o && to === 'tray' && has(st[o], item)) : (from === 'tray' && to === o && room(st[o], item)));
        if (!match) return say(st, MSG.wait(fix(st)));
        n = next(st);
        change(n, o, item, p.d);
        n.msg = MSG.both(item, p.d);
        n.log.push((p.d < 0 ? 'Subtract $' : 'Add $') + (item === 'bag' ? st.v : '1') + (p.d < 0 ? '$ from both sides: $' : '$ to both sides: $') + eqTex(n) + '$');
        if (solved(n)) n.msg += ' ' + MSG.solved(n.v, n.val, n.total);
        return n;
    }
    if (from !== 'tray' && !has(st[from], item)) return st;
    if (to !== 'tray' && !room(st[to], item)) return say(st, MSG.full(item, to));
    n = next(st);
    n.tipped = true;
    if (from !== 'tray' && to !== 'tray') {
        change(n, from, item, -1); change(n, to, item, 1);
        n.pend = { across: true, item: item, from: from, to: to }; n.msg = MSG.across(item, from);
    } else if (to === 'tray') {
        change(n, from, item, -1);
        n.pend = { pan: from, item: item, d: -1 }; n.msg = MSG.off(item, from, has(n[otherPan(from)], item));
    } else {
        change(n, to, item, 1);
        n.pend = { pan: to, item: item, d: 1 }; n.msg = MSG.on(item, to, room(n[otherPan(to)], item));
    }
    return n;
}
function describe(st) {
    function pan(p) { return p.x + (p.x === 1 ? ' bag' : ' bags') + ' and ' + p.u + (p.u === 1 ? ' block' : ' blocks'); }
    var t = tilt(st);
    return 'Balance scale. Left pan: ' + pan(st.L) + '. Right pan: ' + pan(st.R) + '. ' + (t === 0 ? 'The pans balance.' : t < 0 ? 'The left pan is higher.' : 'The left pan is lower.');
}
AF.scale = { start: start, can: can, apply: apply, drop: drop, eqTex: eqTex, tilt: tilt, solved: solved, describe: describe, MSG: MSG, LABEL: LABEL };

/* ---------- drawing ---------- */
var VIEW_W = 640, VIEW_H = 300, CX = 320, CY = 40, ARM = 180, DROP = 96;
var SHELF = { x: 232, y: 238, w: 176, h: 56, bag: { x: 277, y: 266 }, block: { x: 363, y: 266 } };       /* where the spares sit (centers) */
function bagSvg(x, y, v) {         /* (x, y): the top left corner */
    return '<g data-item="bag"><rect x="' + x + '" y="' + y + '" width="' + BAG_W + '" height="' + BAG_H + '" rx="7" fill="#21442B"/>'
         + '<text x="' + (x + BAG_W / 2) + '" y="' + (y + BAG_H / 2 + 6) + '" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="19" fill="#FFFFFF">' + v + '</text></g>';
}
function blockSvg(x, y) {
    return '<rect data-item="block" x="' + x + '" y="' + y + '" width="' + BLOCK + '" height="' + BLOCK + '" rx="2" fill="#DDA25E" stroke="#BC6C26" stroke-width="1.5"/>';
}
function panSvg(p, cx, y, v) {
    /* bags in a row, then blocks in columns of two, centered on the tray */
    var i, s = '', x = cx - panWidth(p) / 2;
    for (i = 0; i < p.x; i++) {
        s += bagSvg(x, y - BAG_H, v);
        x += BAG_W + BAG_GAP;
    }
    for (i = 0; i < p.u; i++) {
        var col = Math.floor(i / 2), rowi = i % 2;
        s += blockSvg(x + col * (BLOCK + BLOCK_GAP), y - BLOCK - rowi * (BLOCK + 2));
    }
    return s;
}
/* where the two trays hang: { L: { x, y }, R: { x, y } }, the middle of each tray's top edge */
function trays(st) {
    var ang = AF.scale.tilt(st) * -7 * Math.PI / 180;
    /* a positive angle lowers the right end, which is what a lighter left pan does */
    var dx = ARM * Math.cos(ang), dy = ARM * Math.sin(ang);
    return { beam: { x1: CX - dx, y1: CY - dy, x2: CX + dx, y2: CY + dy }, L: { x: CX - dx, y: CY - dy + DROP }, R: { x: CX + dx, y: CY + dy + DROP } };
}
function svg(st) {
    var t = trays(st), b = t.beam;
    function pan(name, top) {
        var c = t[name], p = st[name];
        return '<g data-pan="' + name + '"><line x1="' + c.x + '" y1="' + top + '" x2="' + (c.x - 84) + '" y2="' + c.y + '" stroke="#8B5E3C" stroke-width="2"/>'
             + '<line x1="' + c.x + '" y1="' + top + '" x2="' + (c.x + 84) + '" y2="' + c.y + '" stroke="#8B5E3C" stroke-width="2"/>'
             + '<rect class="af-tray" x="' + (c.x - PAN_W / 2) + '" y="' + c.y + '" width="' + PAN_W + '" height="8" rx="4" fill="#8B5E3C"/>' + panSvg(p, c.x, c.y, st.v)
             + '<rect class="af-grab" data-grab="' + name + '" x="' + (c.x - PAN_W / 2 - 6) + '" y="' + (c.y - 66) + '" width="' + (PAN_W + 12) + '" height="86" fill="transparent"/></g>';
    }
    return '<svg viewBox="0 0 ' + VIEW_W + ' ' + VIEW_H + '" role="img" aria-label="' + AF.scale.describe(st) + '" xmlns="http://www.w3.org/2000/svg">'
        + '<rect x="312" y="' + CY + '" width="16" height="164" fill="#42260D"/><rect x="250" y="' + (CY + 162) + '" width="140" height="12" rx="5" fill="#42260D"/>'
        + '<line x1="' + b.x1 + '" y1="' + b.y1 + '" x2="' + b.x2 + '" y2="' + b.y2 + '" stroke="#42260D" stroke-width="8" stroke-linecap="round"/>'
        + '<circle cx="' + CX + '" cy="' + CY + '" r="9" fill="#DDA25E" stroke="#42260D" stroke-width="3"/>'
        + pan('L', b.y1) + pan('R', b.y2)
        + '<g data-shelf="1"><rect x="' + SHELF.x + '" y="' + SHELF.y + '" width="' + SHELF.w + '" height="' + SHELF.h + '" rx="10" fill="#F3EFE6" stroke="#CDBF9E" stroke-width="1.5" stroke-dasharray="5 4"/>'
        + bagSvg(SHELF.bag.x - BAG_W / 2, SHELF.bag.y - BAG_H / 2, st.v) + blockSvg(SHELF.block.x - BLOCK / 2, SHELF.block.y - BLOCK / 2)
        + '<rect class="af-grab" data-grab="shelf-bag" x="' + SHELF.x + '" y="' + SHELF.y + '" width="' + (SHELF.w / 2) + '" height="' + SHELF.h + '" fill="transparent"/>'
        + '<rect class="af-grab" data-grab="shelf-block" x="' + (SHELF.x + SHELF.w / 2) + '" y="' + SHELF.y + '" width="' + (SHELF.w / 2) + '" height="' + SHELF.h + '" fill="transparent"/></g></svg>';
}
/* which thing a press on a pan picks up: the bags sit left of the blocks, so the side of the press decides */
function pick(st, pan, x) {
    var p = st[pan], c = trays(st)[pan];
    if (!p.x && !p.u) return null;
    if (!p.u) return 'bag';
    if (!p.x) return 'block';
    return x < c.x - panWidth(p) / 2 + p.x * (BAG_W + BAG_GAP) - BAG_GAP / 2 ? 'bag' : 'block';
}
/* which pan a point is over (with some room around it), or null */
function panAt(st, x, y) {
    var t = trays(st), out = null;
    ['L', 'R'].forEach(function (name) { var c = t[name]; if (Math.abs(x - c.x) <= PAN_W / 2 + 22 && y >= c.y - 112 && y <= c.y + 34) out = name; });
    return out;
}
AF.scale.svg = svg; AF.scale.pick = pick; AF.scale.panAt = panAt; AF.scale.trays = trays; AF.scale.SHELF = SHELF; AF.scale.VIEW = { w: VIEW_W, h: VIEW_H };

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), which = 0, h = '<div class="af-pills" role="group" aria-label="Choose an equation">';
            data.presets.forEach(function (src, i) { h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + L.stem(L.make(src)) + '$</button>'; });
            h += '</div><div class="af-figctl">';
            ['bag', 'block', 'split', 'left', 'undo', 'reset'].forEach(function (a) { h += '<button class="af-btn ' + (a === 'undo' || a === 'reset' || a === 'left' ? 'quiet' : 'alt') + '" data-move="' + a + '">' + LABEL[a] + '</button>'; });
            h += '</div><div class="af-fig"><div class="af-figsvg"></div><div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div><ol class="af-figlog"></ol></div>';
            host.innerHTML = h;
            var box = host.querySelector('.af-figsvg'), drag = null;
            function show() {
                box.innerHTML = svg(st);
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

            /* ---- dragging: a press on a pan or on the shelf picks one thing up; where it is let go decides the move ---- */
            function point(e) {                       /* the pointer in the drawing's own units */
                var r = box.querySelector('svg').getBoundingClientRect();
                return { x: (e.clientX - r.left) * VIEW_W / r.width, y: (e.clientY - r.top) * VIEW_H / r.height };
            }
            function place(e) {
                var p = point(e), r = box.querySelector('svg').getBoundingClientRect();
                var lift = drag.touch ? 30 * VIEW_W / r.width : 0;            /* under a finger, the thing rides 30 px above the fingertip */
                drag.ghost.setAttribute('transform', 'translate(' + p.x + ' ' + (p.y - lift) + ')' + (drag.touch ? ' scale(1.5)' : ''));
                var over = panAt(st, p.x, p.y - lift);
                drag.over = over;
                box.querySelector('svg').setAttribute('data-over', over && over !== drag.from ? over : '');
            }
            function endDrag() {
                if (!drag) return;
                try { box.releasePointerCapture(drag.id); } catch (err) {}
                box.classList.remove('dragging');
                drag = null;
            }
            box.addEventListener('pointerdown', function (e) {
                var g = e.target.closest ? e.target.closest('[data-grab]') : null;
                if (!g || drag || (e.button != null && e.button > 0)) return;
                var where = g.getAttribute('data-grab'), p = point(e), item, from;
                if (where === 'shelf-bag' || where === 'shelf-block') { item = where === 'shelf-bag' ? 'bag' : 'block'; from = 'tray'; }
                else { from = where; item = pick(st, where, p.x); }
                if (!item) return;
                e.preventDefault();
                var el = box.querySelector('svg'), ghost = document.createElementNS('http://www.w3.org/2000/svg', 'g');
                ghost.setAttribute('class', 'af-ghost');
                ghost.innerHTML = item === 'bag' ? bagSvg(-BAG_W / 2, -BAG_H / 2, st.v) : blockSvg(-BLOCK / 2, -BLOCK / 2);
                el.appendChild(ghost);
                if (from !== 'tray') {                                       /* the one that was picked up fades on its pan */
                    var same = el.querySelectorAll('[data-pan="' + from + '"] [data-item="' + item + '"]');
                    if (same.length) same[same.length - 1].setAttribute('opacity', '0.25');
                }
                drag = { id: e.pointerId, item: item, from: from, ghost: ghost, touch: e.pointerType === 'touch', over: null };
                try { box.setPointerCapture(e.pointerId); } catch (err) {}
                box.classList.add('dragging');
                place(e);
            });
            box.addEventListener('pointermove', function (e) { if (drag && e.pointerId === drag.id) { e.preventDefault(); place(e); } });
            box.addEventListener('pointerup', function (e) {
                if (!drag || e.pointerId !== drag.id) return;
                place(e);
                var to = drag.over || (drag.from === 'tray' ? null : 'tray'), item = drag.item, from = drag.from;
                endDrag();
                if (to && to !== from) st = drop(st, item, from, to);
                show();
            });
            box.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.id) { endDrag(); show(); } });
            /* a finger that starts on a bag or a block drags it; it does not scroll the page */
            box.addEventListener('touchstart', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            box.addEventListener('touchmove', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
