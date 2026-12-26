/* Algebra Foundations 3: algebra tiles (the See It figure).
   A preset is an expression in x, such as '3x + 2 - x - 4' or '4 - 2(x - 1)'.  The mat shows it as tiles: a long
   tile is x and a small square is 1; a red tile is negative.  Parentheses are a box of tiles with a number in
   front: one press makes the copies the number asks for, and a minus sign flips every tile to its opposite.
   Then the student sorts the tiles into two trays, one for each shape.  A positive and a negative tile of the same
   shape add to zero and leave the tray together.  What the trays hold at the end is the simplified expression.
   The first half is the figure's own model: pure functions, so the checker can walk every move in Node.
   The second half draws it and listens for the mouse, the finger and the buttons. */
(function (root) {
'use strict';
var AF = root.AF;
if (!AF && typeof require !== 'undefined') { AF = require('../shell/core.js'); require('../shell/signed.js'); require('../shell/expr.js'); }
var L = AF.expr;
var MOST = 12, ROOM = { x: 4, u: 7 };          /* the mat holds 12 tiles at most; a tray has room for 4 long tiles or 7 squares of one sign */

/* ---------- the model ---------- */
var NAME = { x: 'x', u: 'unit' };
function m(t) { return '$' + t + '$'; }
function mono(kind) { return kind === 'x' ? 'x' : ''; }
function copyLabel(k) { return k > 1 ? 'Make ' + k + ' copies' : k === -1 ? 'Take the opposite' : 'Make ' + (-k) + ' copies and flip them'; }
var LABEL = { one: 'Move one tile', all: 'Sort all the tiles', reset: 'Start over', copy: copyLabel };
function parse(src) {
    var prob = L.make(src), chunks = [], n = 0, most = { x: [0, 0], u: [0, 0] };
    if (prob.kind !== 'expr') throw new Error('the tiles show an expression to simplify: ' + src);
    function term(t, k) {
        if (t.mono !== 'x' && t.mono !== '') throw new Error('the tiles show x and 1 only: ' + src);
        var kind = t.mono === 'x' ? 'x' : 'u', c = t.c * k;
        n += Math.abs(c); most[kind][c < 0 ? 1 : 0] += Math.abs(c);
        return { c: t.c, kind: kind };
    }
    prob.items.forEach(function (it) {
        if (it.t === 'T') { chunks.push({ k: null, terms: [term(it, 1)] }); return; }
        if (it.k === 1 || it.dot || Math.abs(it.k) > 3) throw new Error('the tiles show a number from 2 to 3, or a minus sign, in front of parentheses: ' + src);
        chunks.push({ k: it.k, terms: it.inner.map(function (t) { return term(t, it.k); }) });
    });
    if (n > MOST) throw new Error('more than ' + MOST + ' tiles: ' + src);
    ['x', 'u'].forEach(function (kd) { if (most[kd][0] > ROOM[kd] || most[kd][1] > ROOM[kd]) throw new Error('a tray has no room for these tiles: ' + src); });
    return { chunks: chunks, tex: L.stem(prob), items: prob.items };
}
/* the tiles as they are now.  A tile's id says where it comes from: chunk.copy.term.number */
function tilesOf(st) {
    var out = [];
    st.q.chunks.forEach(function (ch, ci) {
        var open = ch.k != null && !st.made[ci], copies = ch.k == null || open ? 1 : Math.abs(ch.k), flip = ch.k != null && !open && ch.k < 0 ? -1 : 1, cp, ti, i, t;
        for (cp = 0; cp < copies; cp++) for (ti = 0; ti < ch.terms.length; ti++) {
            t = ch.terms[ti];
            for (i = 0; i < Math.abs(t.c); i++) out.push({ id: ci + '.' + cp + '.' + ti + '.' + i, kind: t.kind, sign: (t.c < 0 ? -1 : 1) * flip, chunk: ci, copy: cp, open: open, where: st.put[ci + '.' + cp + '.' + ti + '.' + i] || 'mat' });
        }
    });
    return out;
}
function nextParen(st) { for (var i = 0; i < st.q.chunks.length; i++) if (st.q.chunks[i].k != null && !st.made[i]) return i; return -1; }
/* what the trays hold: the tiles of each sign that were put there, and what is left once the zero pairs are gone */
function trays(st) {
    var t = { x: { pos: 0, neg: 0 }, u: { pos: 0, neg: 0 } };
    tilesOf(st).forEach(function (tile) { if (tile.where !== 'mat') t[tile.kind][tile.sign > 0 ? 'pos' : 'neg']++; });
    ['x', 'u'].forEach(function (kd) { t[kd].net = t[kd].pos - t[kd].neg; t[kd].pairs = Math.min(t[kd].pos, t[kd].neg); });
    return t;
}
function stage(st) {
    if (nextParen(st) !== -1) return 'copy';
    return tilesOf(st).some(function (t) { return t.where === 'mat'; }) ? 'sort' : 'done';
}
function trayTex(st, kind) { var n = trays(st)[kind].net; return n === 0 ? '0' : L.termTex(n, mono(kind)); }
function resultTex(st) {
    var t = trays(st), p = {};
    if (t.x.net) p.x = t.x.net;
    if (t.u.net) p[''] = t.u.net;
    return L.polyTex(p);
}
/* the line as it is written now: each set of parentheses that has been copied is written term by term */
function lineTex(st) {
    var items = [];
    st.q.chunks.forEach(function (ch, ci) {
        if (ch.k == null) items.push({ t: 'T', c: ch.terms[0].c, mono: mono(ch.terms[0].kind) });
        else if (!st.made[ci]) items.push(st.q.items[ci]);
        else ch.terms.forEach(function (t) { items.push({ t: 'T', c: ch.k * t.c, mono: mono(t.kind) }); });
    });
    return L.termsTex(items);
}
function innerTex(ch) { return L.termsTex(ch.terms.map(function (t) { return { t: 'T', c: t.c, mono: mono(t.kind) }; })); }
function parenTex(ch) { return (ch.k === -1 ? '-' : ch.k) + '(' + innerTex(ch) + ')'; }
function distTex(ch) { return L.termsTex(ch.terms.map(function (t) { return { t: 'T', c: ch.k * t.c, mono: mono(t.kind) }; })); }
var MSG = {
    sort: ' Drag each tile to the tray for its shape.',
    prompt: function (st) {
        var at = nextParen(st), ch, k, t = 'The mat shows ' + m(st.q.tex) + '. A long tile is ' + m('x') + ' and a small square is ' + m('1') + '. A red tile is negative.';
        if (at === -1) return t + MSG.sort;
        ch = st.q.chunks[at]; k = ch.k;
        t += ' The box holds the tiles of ' + m(innerTex(ch)) + '. ';
        t += k > 1 ? 'The ' + m(k) + ' in front asks for ' + m(k) + ' copies of the box.'
            : k === -1 ? 'The minus sign in front asks for the opposite of every tile in the box.'
            : 'The ' + m(k) + ' in front asks for ' + m(-k) + ' copies of the box, with every tile flipped to its opposite.';
        return t + ' Press ' + copyLabel(k) + '.';
    },
    copied: function (st, at) {
        var ch = st.q.chunks[at], k = ch.k, nx = nextParen(st), t;
        t = k > 1 ? 'There are now ' + m(k) + ' copies of ' + m(innerTex(ch)) + '. Every tile in the box was copied, so '
            : k === -1 ? 'Every tile in the box is flipped to its opposite, so '
            : 'There are now ' + m(-k) + ' copies of the box, and every tile is flipped to its opposite. So ';
        t += m(parenTex(ch)) + ' is ' + m(distTex(ch)) + '.';
        return t + (nx === -1 ? MSG.sort : ' Now press ' + copyLabel(st.q.chunks[nx].k) + '.');
    },
    early: function (st) { return 'The parentheses come first. Press ' + copyLabel(st.q.chunks[nextParen(st)].k) + '.'; },
    put: function (st, kind, paired) {
        return 'Correct. ' + (paired ? 'A positive tile and a negative tile of the same shape add to zero, so the pair is taken away. ' : '')
            + 'The ' + NAME[kind] + ' tray now shows ' + m(trayTex(st, kind)) + '.';
    },
    wrongTray: function (kind) {
        return 'Not quite. That is ' + (kind === 'x' ? 'an ' + m('x') + ' tile' : 'a unit tile') + ', and this tray is for ' + (kind === 'x' ? 'unit tiles' : m('x') + ' tiles')
            + '. Only like terms, which are tiles of the same shape, are counted together.';
    },
    missed: 'Drop the tile on a tray.',
    done: function (st) {
        return 'Every tile is sorted. The ' + NAME.x + ' tray shows ' + m(trayTex(st, 'x')) + ' and the ' + NAME.u + ' tray shows ' + m(trayTex(st, 'u')) + ', so '
            + m(st.q.tex + ' = ' + resultTex(st)) + '.';
    },
    over: 'The tiles are sorted. Choose another expression, or press Start over.'
};
function start(src) {
    var st = { src: src, q: parse(src), made: {}, put: {}, msg: '' };
    st.msg = MSG.prompt(st);
    return st;
}
function copy(st) {
    var n = { src: st.src, q: st.q, made: {}, put: {}, msg: st.msg };
    Object.keys(st.made).forEach(function (k) { n.made[k] = st.made[k]; });
    Object.keys(st.put).forEach(function (k) { n.put[k] = st.put[k]; });
    return n;
}
function say(st, text) { var n = copy(st); n.msg = text; return n; }
function matTile(st, id) { return tilesOf(st).filter(function (t) { return t.id === id && t.where === 'mat'; })[0] || null; }
/* act: 'copy' (the next set of parentheses), 'put:<tile>:x' and 'put:<tile>:u' (a tile dropped on a tray), 'miss:<tile>'
   (a tile let go anywhere else), 'early:<tile>' (a tile pulled before the copies are made), 'one', 'all', 'reset' */
function can(st, act) {
    var mm = /^(put|miss|early):([\d.]+)(?::([xu]))?$/.exec(act), sg = stage(st);
    if (act === 'reset') return Object.keys(st.made).length > 0 || Object.keys(st.put).length > 0;
    if (act === 'copy') return sg === 'copy';
    if (act === 'one' || act === 'all') return sg === 'sort';
    if (!mm) return false;
    if (mm[1] === 'early') return sg === 'copy' && !!matTile(st, mm[2]);
    if (mm[1] === 'put' && !mm[3]) return false;
    return sg === 'sort' && !!matTile(st, mm[2]);
}
function putTile(st, tile) {
    var n = copy(st), before = trays(st)[tile.kind].pairs;
    n.put[tile.id] = tile.kind;
    n.msg = stage(n) === 'done' ? (trays(n)[tile.kind].pairs > before ? 'A positive tile and a negative tile of the same shape add to zero, so the pair is taken away. ' : '') + MSG.done(n)
        : MSG.put(n, tile.kind, trays(n)[tile.kind].pairs > before);
    return n;
}
function apply(st, act) {
    var mm = /^(put|miss|early):([\d.]+)(?::([xu]))?$/.exec(act), n, at, tile, left;
    if (!can(st, act)) return stage(st) === 'done' && act !== 'reset' && act !== 'copy' ? say(st, MSG.over) : st;
    if (act === 'reset') return start(st.src);
    if (act === 'copy') { at = nextParen(st); n = copy(st); n.made[at] = true; n.msg = MSG.copied(n, at); return n; }
    if (act === 'one') { tile = tilesOf(st).filter(function (t) { return t.where === 'mat'; })[0]; return putTile(st, tile); }
    if (act === 'all') {
        n = copy(st);
        tilesOf(st).forEach(function (t) { if (t.where === 'mat') n.put[t.id] = t.kind; });
        n.msg = MSG.done(n);
        return n;
    }
    tile = matTile(st, mm[2]);
    if (mm[1] === 'early') return say(st, MSG.early(st));
    if (mm[1] === 'miss') return say(st, MSG.missed);
    if (mm[3] !== tile.kind) return say(st, MSG.wrongTray(tile.kind));
    return putTile(st, tile);
}
/* the line of math under the mat */
function eqParts(st) {
    var parts = [st.q.tex], line = lineTex(st);
    if (line !== st.q.tex) parts.push(line);
    if (stage(st) === 'done' && resultTex(st) !== line) parts.push(resultTex(st));
    return parts;
}
function eqTex(st) { return eqParts(st).join(' = '); }
/* On the page each part is set on its own, so that a long line can wrap at an equals sign on a phone. */
function eqHtml(st) {
    return eqParts(st).map(function (p, i) { return '<span style="display:inline-block;white-space:nowrap">$' + (i ? '{} = ' : '') + p + '$</span>'; }).join(' ');
}
function describe(st) {
    var ts = tilesOf(st), tr = trays(st), mat = ts.filter(function (t) { return t.where === 'mat'; }), count = {};
    function words(kind, sign, n) { return n + ' ' + (sign < 0 ? 'negative ' : 'positive ') + (kind === 'x' ? 'x' : 'unit') + (n === 1 ? ' tile' : ' tiles'); }
    function tray(kind) { var n = tr[kind].net; return n === 0 ? 'is empty' : 'holds ' + words(kind, n, Math.abs(n)); }
    mat.forEach(function (t) { var k = t.kind + (t.sign < 0 ? '-' : '+'); count[k] = (count[k] || 0) + 1; });
    var list = ['x+', 'x-', 'u+', 'u-'].filter(function (k) { return count[k]; }).map(function (k) { return words(k.charAt(0), k.charAt(1) === '-' ? -1 : 1, count[k]); });
    var all = list.length < 2 ? list.join('') : list.slice(0, -1).join(', ') + ' and ' + list[list.length - 1];
    return 'A mat and two trays. The mat ' + (list.length ? 'holds ' + all : 'is empty') + (nextParen(st) !== -1 ? ', some of them in a box' : '')
        + '. The x tray ' + tray('x') + '. The unit tray ' + tray('u') + '.';
}
AF.tiles = { start: start, can: can, apply: apply, stage: stage, tilesOf: tilesOf, trays: trays, eqTex: eqTex, resultTex: resultTex, lineTex: lineTex, describe: describe,
    parse: parse, MSG: MSG, LABEL: LABEL, MOST: MOST, ROOM: ROOM };

/* ---------- drawing ---------- */
var TW = { x: 64, u: 30 }, TH = 30, GAP = 6, SEP = 16, PAD = 10, ROW = 46, BOXP = 5, LAB = 40, TRAYH = 66, TITLE = 18;
var COLOR = { x: '#21442B', u: '#DDA15E', neg: '#B5533C', ink: '#42260D', paper: '#FFFDF8', line: '#CFC6B4', tray: '#F6F1E6', over: '#E3D5B5' };
function boxLabel(k) { return k === -1 ? '\u2212' : (k < 0 ? '\u2212' + (-k) : k) + ' \u00d7'; }
/* where everything sits, in drawing units: the tiles on the mat (grouped as they are written), the boxes, the trays */
function layout(st, narrow) {
    var w = narrow ? 320 : 600, ts = tilesOf(st), groups = [], x = PAD, y = PAD, rows = 1, place = {}, boxes = [], cur = null;
    ts.forEach(function (t) {
        var key = t.chunk + '.' + t.copy, ch = st.q.chunks[t.chunk];
        if (!cur || cur.key !== key) { cur = { key: key, tiles: [], box: ch.k != null, label: t.open ? boxLabel(ch.k) : null }; groups.push(cur); }
        cur.tiles.push(t);
    });
    groups.forEach(function (g) {
        var inner = 0, gw, tx;
        g.tiles.forEach(function (t, i) { inner += TW[t.kind] + (i ? GAP : 0); });
        gw = inner + (g.box ? 2 * BOXP : 0) + (g.label ? LAB : 0);
        if (x + gw > w - PAD && x > PAD) { x = PAD; y += ROW; rows++; }
        if (g.box) boxes.push({ x: x + (g.label ? LAB : 0), y: y - BOXP, w: inner + 2 * BOXP, h: TH + 2 * BOXP, label: g.label, lx: x + LAB / 2 - 2 });
        tx = x + (g.label ? LAB : 0) + (g.box ? BOXP : 0);
        g.tiles.forEach(function (t) { place[t.id] = { x: tx, y: y, w: TW[t.kind], h: TH }; tx += TW[t.kind] + GAP; });
        x += gw + SEP;
    });
    return { w: w, rows: rows, place: place, boxes: boxes };
}
/* the mat is as tall as the tallest it gets for this expression, so the trays do not move when the copies are made */
function geometry(st, narrow) {
    var now = layout(st, narrow), all = copy(st), rows, matH, w = now.w, tw, g;
    st.q.chunks.forEach(function (ch, i) { if (ch.k != null) all.made[i] = true; });
    rows = Math.max(now.rows, layout(all, narrow).rows, layout({ src: st.src, q: st.q, made: {}, put: {}, msg: '' }, narrow).rows);
    matH = 2 * PAD + rows * ROW - (ROW - TH);
    g = { w: w, matH: matH, place: now.place, boxes: now.boxes };
    if (narrow) {
        tw = w - 2 * PAD;
        g.tray = { x: { x: PAD, y: matH + 10, w: tw, h: TRAYH }, u: { x: PAD, y: matH + 10 + TRAYH + 8, w: tw, h: TRAYH } };
        g.h = matH + 10 + 2 * TRAYH + 8 + 4;
    } else {
        tw = (w - 3 * PAD) / 2;
        g.tray = { x: { x: PAD, y: matH + 10, w: tw, h: TRAYH }, u: { x: 2 * PAD + tw, y: matH + 10, w: tw, h: TRAYH } };
        g.h = matH + 10 + TRAYH + 4;
    }
    return g;
}
function tileSvg(kind, sign, x, y, cls) {
    var fill = sign < 0 ? COLOR.neg : COLOR[kind], ink = sign < 0 || kind === 'x' ? '#FFFFFF' : COLOR.ink, text = (sign < 0 ? '\u2212' : '') + (kind === 'x' ? 'x' : '1');
    return '<g' + (cls ? ' class="' + cls + '"' : '') + '><rect x="' + x + '" y="' + y + '" width="' + TW[kind] + '" height="' + TH + '" rx="4" fill="' + fill + '" stroke="' + COLOR.ink + '" stroke-width="1.5"/>'
        + '<text x="' + (x + TW[kind] / 2) + '" y="' + (y + TH / 2 + 5.5) + '" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" font-size="16" font-weight="700"' + (kind === 'x' ? ' font-style="italic"' : '') + ' fill="' + ink + '">' + text + '</text></g>';
}
/* lift: the tile in the hand and how far it has moved (in drawing units); over: the tray under it */
function svg(st, narrow, lift) {
    var g = geometry(st, narrow), ts = tilesOf(st), tr = trays(st), s, held = null;
    s = '<svg viewBox="0 0 ' + g.w + ' ' + g.h + '" role="img" aria-label="' + describe(st) + '" xmlns="http://www.w3.org/2000/svg"' + (lift && lift.over ? ' data-over="' + lift.over + '"' : '') + '>';
    s += '<rect class="af-mat" x="1" y="1" width="' + (g.w - 2) + '" height="' + (g.matH - 2) + '" rx="8" fill="' + COLOR.paper + '" stroke="' + COLOR.line + '" stroke-width="2"/>';
    g.boxes.forEach(function (b) {
        s += '<rect x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="6" fill="none" stroke="' + COLOR.ink + '" stroke-width="1.5" stroke-dasharray="5 4"/>';
        if (b.label) s += '<text x="' + b.lx + '" y="' + (b.y + b.h / 2 + 6) + '" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="700" fill="' + COLOR.ink + '">' + b.label + '</text>';
    });
    ts.forEach(function (t) {
        var p = g.place[t.id];
        if (t.where !== 'mat' || (lift && lift.id === t.id)) {      /* the place a tile has left */
            s += '<rect x="' + p.x + '" y="' + p.y + '" width="' + p.w + '" height="' + p.h + '" rx="4" fill="none" stroke="' + COLOR.line + '" stroke-width="1.5" stroke-dasharray="3 3"/>';
            if (lift && lift.id === t.id) held = t;
        } else s += tileSvg(t.kind, t.sign, p.x, p.y, 'af-tile');
    });
    ['x', 'u'].forEach(function (kd) {
        var b = g.tray[kd], n = tr[kd].net, i, x = b.x + 10;
        s += '<g data-tray="' + kd + '"><rect class="af-tray" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="8" fill="' + (lift && lift.over === kd ? COLOR.over : COLOR.tray) + '" stroke="' + COLOR.ink + '" stroke-width="2"/>'      /* the tray under the tile in the hand is shaded */
            + '<text x="' + (b.x + 10) + '" y="' + (b.y + 15) + '" font-family="Inter, Arial, sans-serif" font-size="12.5" font-weight="700" fill="' + COLOR.ink + '">' + (kd === 'x' ? 'x tiles' : 'unit tiles') + '</text>';
        for (i = 0; i < Math.abs(n); i++) { s += tileSvg(kd, n, x, b.y + TITLE + 6, 'af-sorted'); x += TW[kd] + GAP; }
        s += '</g>';
    });
    if (held) s += '<g class="af-ghost" transform="translate(' + lift.dx + ' ' + lift.dy + ')">' + tileSvg(held.kind, held.sign, g.place[held.id].x, g.place[held.id].y) + '</g>';
    return s + '</svg>';
}
AF.tiles.svg = svg; AF.tiles.geometry = geometry; AF.tiles.layout = layout; AF.tiles.size = { TW: TW, TH: TH };

if (typeof document !== 'undefined') {
    AF.figure = {
        mount: function (host, data, typeset) {
            var st = start(data.presets[0]), h = '<div class="af-pills" role="group" aria-label="Choose an expression">';
            data.presets.forEach(function (src, i) { h += '<button class="af-pill' + (i === 0 ? ' on' : '') + '" data-eq="' + i + '">$' + parse(src).tex + '$</button>'; });
            h += '</div>';
            /* The drawing is redrawn while a tile moves, so the place a finger holds is a pad of its own over the drawing:
               a phone drops a drag whose first target has left the page. */
            h += '<div class="af-fig"><div class="af-figctl">';
            ['copy', 'one', 'all', 'reset'].forEach(function (a) { h += '<button class="af-btn ' + (a === 'copy' ? 'alt' : 'quiet') + '" data-move="' + a + '">' + (a === 'copy' ? '' : LABEL[a]) + '</button>'; });
            h += '</div><div class="af-figsvg" style="position:relative"><div class="af-figart"></div>'
                + '<div class="af-grab" data-grab="mat" style="position:absolute;left:0;right:0;top:0;bottom:0;touch-action:auto"></div></div>'
                + '<div class="af-figeq"></div><div class="af-figmsg" aria-live="polite"></div></div>';
            host.innerHTML = h;
            var box = host.querySelector('.af-figsvg'), art = host.querySelector('.af-figart'), drag = null, wasNarrow = null;
            function narrow() { return (host.clientWidth || 640) < 520; }
            function draw(lift) { art.innerHTML = svg(st, narrow(), lift); }
            function show() {
                var at, sg = stage(st);
                wasNarrow = narrow();
                draw(null);
                host.querySelector('.af-figeq').innerHTML = eqHtml(st);
                host.querySelector('.af-figmsg').innerHTML = st.msg;
                Array.prototype.forEach.call(host.querySelectorAll('[data-move]'), function (b) {
                    var act = b.getAttribute('data-move');
                    if (act === 'copy') {
                        at = st.q.chunks.map(function (c, i) { return c.k != null && !st.made[i] ? i : -1; }).filter(function (i) { return i !== -1; })[0];
                        b.hidden = !st.q.chunks.some(function (c) { return c.k != null; });
                        if (at != null) b.textContent = copyLabel(st.q.chunks[at].k);
                    }
                    b.disabled = !can(st, act);
                });
                box.classList.toggle('done', sg !== 'sort');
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

            /* ---- dragging: a press on a tile picks it up, it follows the pointer, and letting go over a tray drops it there ---- */
            function where(e, isNarrow) {                 /* the pointer in drawing units */
                var r = box.querySelector('svg').getBoundingClientRect(), g = geometry(st, isNarrow);
                return { x: (e.clientX - r.left) * g.w / r.width, y: (e.clientY - r.top) * g.h / r.height };
            }
            function tileAt(p, isNarrow) {                /* the tile on the mat under a point, with a little slack around it */
                var g = geometry(st, isNarrow), hit = null;
                tilesOf(st).forEach(function (t) {
                    var q = g.place[t.id];
                    if (t.where === 'mat' && p.x >= q.x - 3 && p.x <= q.x + q.w + 3 && p.y >= q.y - 4 && p.y <= q.y + q.h + 4) hit = t;
                });
                return hit;
            }
            function trayAt(cx, cy, isNarrow) {           /* the tray under the middle of the tile in the hand */
                var g = geometry(st, isNarrow), hit = null;
                ['x', 'u'].forEach(function (kd) { var b = g.tray[kd]; if (cx >= b.x && cx <= b.x + b.w && cy >= b.y - 6 && cy <= b.y + b.h + 6) hit = kd; });
                return hit;
            }
            function follow(e) {
                var p = where(e, drag.narrow), g = geometry(st, drag.narrow), q = g.place[drag.id];
                drag.dx = Math.max(-q.x, Math.min(g.w - q.x - q.w, p.x - drag.x0));
                drag.dy = Math.max(-q.y, Math.min(g.h - q.y - q.h, p.y - drag.y0));
                drag.over = trayAt(q.x + q.w / 2 + drag.dx, q.y + q.h / 2 + drag.dy, drag.narrow);
                draw({ id: drag.id, dx: drag.dx, dy: drag.dy, over: drag.over });
            }
            function endDrag() {
                if (!drag) return;
                try { box.releasePointerCapture(drag.pid); } catch (err) {}
                box.classList.remove('dragging');
                drag = null;
            }
            box.addEventListener('pointerdown', function (e) {
                var g = e.target.closest ? e.target.closest('[data-grab]') : null, isNarrow = narrow(), p, t;
                if (!g || drag || (e.button != null && e.button > 0) || !box.querySelector('svg')) return;
                p = where(e, isNarrow); t = tileAt(p, isNarrow);
                if (!t) return;
                e.preventDefault();
                if (stage(st) === 'copy') { st = apply(st, 'early:' + t.id); show(); return; }
                drag = { pid: e.pointerId, id: t.id, narrow: isNarrow, dx: 0, dy: 0, x0: p.x, y0: p.y, over: null };
                try { box.setPointerCapture(e.pointerId); } catch (err) {}
                box.classList.add('dragging');
                follow(e);
            });
            box.addEventListener('pointermove', function (e) { if (drag && e.pointerId === drag.pid) { e.preventDefault(); follow(e); } });
            box.addEventListener('pointerup', function (e) {
                if (!drag || e.pointerId !== drag.pid) return;
                follow(e);
                var id = drag.id, over = drag.over, far = Math.abs(drag.dx) + Math.abs(drag.dy) > 8;
                endDrag();
                if (over) st = apply(st, 'put:' + id + ':' + over); else if (far) st = apply(st, 'miss:' + id);
                show();
            });
            box.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.pid) { endDrag(); show(); } });
            /* a finger that starts on a tile moves the tile; anywhere else on the drawing it scrolls the page as usual */
            box.addEventListener('touchstart', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            box.addEventListener('touchmove', function (e) { if (drag) e.preventDefault(); }, { passive: false });
            show();
        }
    };
}
if (typeof module !== 'undefined' && module.exports) module.exports = AF;
})(typeof window !== 'undefined' ? window : globalThis);
