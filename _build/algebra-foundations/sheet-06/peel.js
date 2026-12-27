/* Algebra Foundations 6: the See It figure, a letter wrapped in layers.
   Each operation done to the letter is one layer around it: the first operation is the inside layer and the
   last one is the outside layer.  Under the formula sits a shelf of operations.  One of them, done to both
   sides, undoes the outside layer; the others are turned away with the reason.
   AF.peel is the model: pure functions that hold which layers are left and what each choice does (runs in Node).
   AF.figure draws it and lets a student press an operation or drag it onto the formula (browser only). */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('../shell/core.js'); require('../shell/formula.js'); }
var L = AF.formula;

/* the layer a move undoes, and the operation that undoes it: [layer sign, undoing sign] */
var PAIR = { sub: ['+', '-'], add: ['-', '+'], div: ['\\times', '\\div'], mul: ['\\div', '\\times'] };
var SAY = { '+': 'plus', '-': 'minus', '\\times': 'times', '\\div': 'divided by' };
var ORDER = ['\\times', '-', '\\div', '+'];                 /* the order of the operations on the shelf */
function doing(sign, tex) {
    if (sign === '+') return 'Adding $' + tex + '$ to both sides';
    if (sign === '-') return 'Subtracting $' + tex + '$ from both sides';
    if (sign === '\\times') return 'Multiplying both sides by $' + tex + '$';
    return 'Dividing both sides by $' + tex + '$';
}
function label(sign, tex) {
    var t = tex.replace(/\\pi/g, 'pi').replace(/[{}\\]/g, '');
    if (sign === '+') return 'Add ' + t + ' to both sides';
    if (sign === '-') return 'Subtract ' + t + ' from both sides';
    if (sign === '\\times') return 'Multiply both sides by ' + t;
    return 'Divide both sides by ' + t;
}
function opTex(sign, tex) { return sign + ' ' + tex; }
function wide(sign, tex) { return '{} ' + sign + ' ' + tex; }      /* on a layer or on the shelf: the sign stands off from what follows it */
function plus(sign) { return sign === '+' || sign === '-'; }

var MSG = {
    start: function (st) {
        var ls = st.all.slice().reverse().map(function (l) { return SAY[l.sign] + ' $' + l.tex + '$'; });
        return 'The layers show what happens to $' + st.v + '$, from the inside out: ' + ls.join(', then ') + '. The outside layer was done last, so it comes off first.';
    },
    peel: function (layer, other) {
        return doing(layer.undo, layer.tex) + ' undoes the $' + opTex(layer.sign, layer.tex) + '$ layer. The other side is now $' + other + '$.';
    },
    /* wrap: the layer just outside the one that was chosen */
    inner: function (layer, wrap) {
        var head = 'The $' + opTex(layer.sign, layer.tex) + '$ layer is inside the $' + opTex(wrap.sign, wrap.tex) + '$ layer. ' + doing(layer.undo, layer.tex);
        return head + (plus(layer.sign) ? ' now does not reach it.' : ' now would change the $' + opTex(wrap.sign, wrap.tex) + '$ layer too.') + ' Undo the outside layer first.';
    },
    same: function (layer, isOut) {
        return doing(layer.sign, layer.tex) + ' does not undo the $' + opTex(layer.sign, layer.tex) + '$ layer. The opposite operation undoes it' + (isOut ? '.' : ', after the layers outside it are off.');
    },
    solved: function (st) { return 'All the layers are off, so the formula is solved for $' + st.v + '$: $' + finalTex(st) + '$.'; },
    undo: 'The last move was undone.',
    done: 'This formula is solved. Choose Start over or another formula to go on.'
};
var LABEL = { undo: 'Undo', reset: 'Start over', shelf: 'Do one of these to both sides. Press it, or drag it onto the formula.' };

function rowTex(row) { return L.piecesTex(row.L) + ' = ' + L.piecesTex(row.R); }
function start(src) {
    var prob = L.make(src), res = L.solve(prob), main = res.steps.filter(function (s) { return s.type !== 'flip'; });
    var flip = res.steps.length > main.length ? res.steps[res.steps.length - 1] : null;
    if (main.length < 1 || main.length > 3) throw new Error('the figure shows one, two or three layers: ' + src);
    var all = main.map(function (s, i) {
        if (!PAIR[s.type] || s.opnd.charAt(0) === '-') throw new Error('the figure shows layers that add, subtract, multiply or divide: ' + src);
        return { at: i, sign: PAIR[s.type][0], undo: PAIR[s.type][1], tex: s.opnd };
    });
    all.forEach(function (l, i) {                               /* two layers of the same kind can come off in either order, so the figure does not take them */
        if (i && plus(l.sign) === plus(all[i - 1].sign)) throw new Error('the figure shows layers that take turns, one that adds or subtracts and one that multiplies or divides: ' + src);
    });
    var st = { src: src, v: prob.v, side: prob.vs, all: all, rows: [res.start].concat(main.map(function (s) { return s.res; })), moves: main.map(function (s) { return s.plain; }),
        flip: flip ? { row: flip.res, move: flip.plain } : null, k: 0, prev: null, log: [], msg: '' };
    st.rows.forEach(function (row) {                           /* the letter stays on its own side while the layers come off */
        if (L.piecesTex(st.side === 'L' ? row.R : row.L).replace(/\\[a-zA-Z]+/g, '').indexOf(st.v) !== -1) throw new Error('the figure keeps the letter on one side: ' + src);
    });
    st.msg = MSG.start(st);
    return st;
}
/* the layers that are left, from the outside in */
function layers(st) { return st.all.slice(st.k); }
function solved(st) { return st.k === st.all.length; }
/* the operations on the shelf: for each layer that is left, the one that undoes it and the one that repeats it */
function chips(st) {
    var out = [];
    layers(st).forEach(function (l) {
        out.push({ id: l.at + 'u', at: l.at, undo: true, sign: l.undo, tex: l.tex });
        out.push({ id: l.at + 's', at: l.at, undo: false, sign: l.sign, tex: l.tex });
    });
    out.sort(function (a, b) { return (ORDER.indexOf(a.sign) - ORDER.indexOf(b.sign)) || (a.at - b.at); });
    return out;
}
function lineTex(st) { return solved(st) && st.flip ? rowTex(st.flip.row) : rowTex(st.rows[st.k]); }
function finalTex(st) { return st.flip ? rowTex(st.flip.row) : rowTex(st.rows[st.all.length]); }
function otherTex(st) { var row = st.rows[st.k]; return L.piecesTex(st.side === 'L' ? row.R : row.L); }
function copy(st, msg) {
    return { src: st.src, v: st.v, side: st.side, all: st.all, rows: st.rows, moves: st.moves, flip: st.flip, k: st.k, prev: st.prev, log: st.log, msg: msg };
}
function can(st, act) { return act === 'reset' ? true : act === 'undo' ? !!st.prev : false; }
function apply(st, act) {
    if (!can(st, act)) return st;
    if (act === 'undo') return copy(st.prev, MSG.undo);
    return start(st.src);
}
/* one operation from the shelf is chosen (pressed, or dropped on the formula): id as chips() names it */
function drop(st, id) {
    if (solved(st)) return copy(st, MSG.done);
    var chip = null;
    chips(st).forEach(function (c) { if (c.id === id) chip = c; });
    if (!chip) return st;
    var layer = st.all[chip.at];
    if (!chip.undo) return copy(st, MSG.same(layer, chip.at === st.k));
    if (chip.at !== st.k) return copy(st, MSG.inner(layer, st.all[chip.at - 1]));
    var n = copy(st, '');
    n.k = st.k + 1; n.prev = st; n.log = st.log.slice();
    n.log.push(st.moves[st.k].replace(/\.$/, '') + ': $' + rowTex(st.rows[n.k]) + '$');
    n.msg = MSG.peel(layer, otherTex(n));
    if (solved(n)) {
        if (n.flip) n.log.push(n.flip.move.replace(/\.$/, '') + ': $' + rowTex(n.flip.row) + '$');
        n.msg += ' ' + MSG.solved(n);
    }
    return n;
}
function describe(st) {
    var ls = layers(st).map(function (l) { return SAY[l.sign] + ' ' + l.tex.replace(/\\pi/g, 'pi').replace(/[{}\\]/g, ''); });
    if (!ls.length) return 'The letter ' + st.v + ' with no layers around it. The formula is solved for ' + st.v + '.';
    return 'The letter ' + st.v + ' inside ' + ls.length + (ls.length === 1 ? ' layer: ' : ' layers. From the outside in: ') + ls.join(', ') + '.';
}

/* ---------- drawing ---------- */
function nestHtml(st) {
    var ls = layers(st), h = '<div class="pl-core">$' + st.v + '$</div>', i;
    for (i = ls.length - 1; i >= 0; i--) {
        h = '<div class="pl-layer' + (i === 0 ? ' out' : '') + '" data-layer="' + ls[i].at + '"><div class="pl-tag">$' + wide(ls[i].sign, ls[i].tex) + '$</div>' + h + '</div>';
    }
    return '<div class="pl-nest">' + h + '</div>';
}
function html(st) {
    var nest = nestHtml(st), other = '<div class="pl-other">$' + otherTex(st) + '$</div>', eq = '<div class="pl-eqs">$=$</div>';
    var h = '<div class="pl-stage' + (solved(st) ? ' done' : '') + '" role="img" aria-label="' + describe(st) + '">' + (st.side === 'L' ? nest + eq + other : other + eq + nest) + '</div>';
    h += '<div class="pl-shelf"' + (solved(st) ? ' hidden' : '') + '><p>' + LABEL.shelf + '</p><div class="pl-chips">';
    chips(st).forEach(function (c) {
        h += '<button type="button" class="pl-chip" data-chip="' + c.id + '" aria-label="' + label(c.sign, c.tex) + '">$' + wide(c.sign, c.tex) + '$</button>';
    });
    return h + '</div></div>';
}
AF.peel = { start: start, layers: layers, chips: chips, drop: drop, apply: apply, can: can, solved: solved, lineTex: lineTex, finalTex: finalTex, otherTex: otherTex,
    describe: describe, html: html, MSG: MSG, LABEL: LABEL, PAIR: PAIR };

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), which = 0, h = '<div class="af-pills" role="group" aria-label="Choose a formula">';
            data.presets.forEach(function (src, i) {
                var p = L.make(src);
                h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + L.stem(p) + '$ <small>for $' + p.v + '$</small></button>';
            });
            h += '</div><div class="af-figctl">';
            ['undo', 'reset'].forEach(function (a) { h += '<button class="af-btn quiet" data-move="' + a + '">' + LABEL[a] + '</button>'; });
            h += '</div><div class="af-fig"><div class="pl-box"></div><div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div><ol class="af-figlog"></ol></div>';
            host.innerHTML = h;
            var box = host.querySelector('.pl-box'), drag = null, swallow = false;
            function show(focus) {
                box.innerHTML = html(st);
                host.querySelector('.af-figeq').innerHTML = '$' + lineTex(st) + '$';
                host.querySelector('.af-figmsg').innerHTML = st.msg;
                host.querySelector('.af-figlog').innerHTML = st.log.map(function (l) { return '<li>' + l + '</li>'; }).join('');
                Array.prototype.forEach.call(host.querySelectorAll('[data-move]'), function (b) { b.disabled = !can(st, b.getAttribute('data-move')); });
                typeset(host.querySelector('.af-fig'));
                if (focus) { var f = box.querySelector('[data-chip]') || host.querySelector('[data-move="reset"]'); if (f) f.focus(); }
            }
            host.addEventListener('click', function (e) {
                var b = e.target.closest ? e.target.closest('button') : null; if (!b || b.disabled) return;
                if (b.hasAttribute('data-eq')) {
                    which = +b.getAttribute('data-eq'); st = start(data.presets[which]);
                    Array.prototype.forEach.call(host.querySelectorAll('[data-eq]'), function (x) { x.classList.toggle('on', x === b); });
                } else if (b.hasAttribute('data-move')) st = apply(st, b.getAttribute('data-move'));
                else if (b.hasAttribute('data-chip')) {
                    /* The click that ends a drag is not a second choice.  It is told apart by what came before it, not by a timer:
                       a press that starts after the drag clears the mark, and a choice from the keyboard (detail 0) is never that click. */
                    if (swallow && e.detail !== 0) { swallow = false; return; }
                    swallow = false;
                    st = drop(st, b.getAttribute('data-chip'));
                    show(e.detail === 0);                                    /* chosen from the keyboard: keep the focus on the shelf */
                    return;
                } else return;
                show();
            });

            /* ---- dragging: an operation is picked up from the shelf and let go over the formula ---- */
            function overStage(x, y) {
                var r = box.querySelector('.pl-stage').getBoundingClientRect();
                return x >= r.left - 10 && x <= r.right + 10 && y >= r.top - 10 && y <= r.bottom + 10;
            }
            function place(e) {
                var lift = drag.touch ? 34 : 0, g = drag.ghost;                /* under a finger, the operation rides above the fingertip */
                g.style.left = (e.clientX - g.offsetWidth / 2) + 'px';
                g.style.top = (e.clientY - lift - g.offsetHeight / 2) + 'px';
                drag.over = overStage(e.clientX, e.clientY - lift);
                box.querySelector('.pl-stage').classList.toggle('over', drag.over);
            }
            function endDrag() {
                if (!drag) return;
                if (drag.ghost && drag.ghost.parentNode) drag.ghost.parentNode.removeChild(drag.ghost);
                if (drag.moved) { try { box.releasePointerCapture(drag.id); } catch (err) {} }
                box.classList.remove('dragging');
                drag = null;
            }
            box.addEventListener('pointerdown', function (e) {
                var c = e.target.closest ? e.target.closest('[data-chip]') : null;
                swallow = false;                                             /* a new press: its click is its own */
                if (!c || drag || (e.button != null && e.button > 0)) return;
                drag = { id: e.pointerId, chip: c.getAttribute('data-chip'), el: c, x: e.clientX, y: e.clientY, moved: false, ghost: null, touch: e.pointerType === 'touch', over: false };
            });
            box.addEventListener('pointermove', function (e) {
                if (!drag || e.pointerId !== drag.id) return;
                if (!drag.moved) {
                    if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) < 6) return;
                    drag.moved = true;
                    var g = drag.el.cloneNode(true);
                    g.className = 'pl-chip pl-ghost'; g.removeAttribute('data-chip'); g.setAttribute('aria-hidden', 'true'); g.tabIndex = -1;
                    box.appendChild(g);
                    drag.ghost = g;
                    drag.el.classList.add('lifted');
                    try { box.setPointerCapture(e.pointerId); } catch (err) {}
                    box.classList.add('dragging');
                }
                e.preventDefault();
                place(e);
            });
            box.addEventListener('pointerup', function (e) {
                if (!drag || e.pointerId !== drag.id) return;
                if (!drag.moved) { drag = null; return; }                    /* a press without a drag: the click that follows makes the choice */
                place(e);
                var over = drag.over, id = drag.chip;
                endDrag();
                swallow = true;                                              /* a click may follow at once, with no new press before it */
                if (over) st = drop(st, id);
                show();
            });
            box.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.id) { var moved = drag.moved; endDrag(); if (moved) show(); } });
            /* a finger that starts on an operation drags it; it does not scroll the page */
            box.addEventListener('touchmove', function (e) { if (drag && drag.moved) e.preventDefault(); }, { passive: false });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
