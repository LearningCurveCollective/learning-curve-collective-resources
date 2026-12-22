/* ───────── Growth to Rotation 1 widgets: ten figures, question boxes, drill, proof builder, checklist ───────── */
function byId(id){ return document.getElementById(id); }
function typeset(el){ try { if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise(el ? [el] : undefined).catch(function(){}); } catch (e) {} }
function randInt(lo, hi){ return lo + Math.floor(Math.random() * (hi - lo + 1)); }
/* a typed number: 2.25, 1,349.86, .5, -3, 72.9%, $901.73 or a simple fraction such as 9/4; null when it is not a number */
function parseNum(s){
    s = String(s).replace(/[−–]/g, '-').replace(/[\s,$%]+/g, '');
    var m = /^([+-]?(?:\d+\.?\d*|\.\d+))(?:\/(\d+\.?\d*|\.\d+))?$/.exec(s);
    if (!m) return null;
    var v = parseFloat(m[1]);
    if (m[2] !== undefined) { var q = parseFloat(m[2]); if (!q) return null; v = v / q; }
    return isFinite(v) ? v : null;
}
/* separators from five digits on, as in the sheet: 8760 and 525,600 */
function sep(s){ var neg = s.charAt(0) === '-'; if (neg) s = s.slice(1); var p = s.split('.'); if (p[0].length >= 5) p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ','); return (neg ? '−' : '') + p.join('.'); }
/* v with d decimals */
function fx(v, d){ var s = v.toFixed(d); if (parseFloat(s) === 0) s = (0).toFixed(d); return sep(s); }
/* v with at most d decimals: 172.8, 2.25, 300 */
function tr(v, d){ var s = v.toFixed(d); if (s.indexOf('.') >= 0) s = s.replace(/0+$/, '').replace(/\.$/, ''); if (parseFloat(s) === 0) s = '0'; return sep(s); }
function whole(n){ return sep(String(n)); }
function chipOn(boxId, attr, value){ Array.prototype.forEach.call(byId(boxId).querySelectorAll('.chip-btn'), function(b){ b.classList.toggle('on', parseFloat(b.getAttribute(attr)) === value); }); }
function lines(id, arr){ byId(id).innerHTML = arr.map(function(s){ return '<span class="line">' + s + '</span>'; }).join(''); }
/* (1 + r/n)^n without losing digits when n is large */
function compound(r, n){ return n <= 1000 ? Math.pow(1 + r / n, n) : Math.exp(n * Math.log1p(r / n)); }

/* ───────── drawing: one SVG unit is one CSS pixel; a figure is drawn again when its tab opens or the window changes ───────── */
var SVGNS = 'http://www.w3.org/2000/svg';
var COL = { green: '#21442B', gold: '#DDA25E', copper: '#BC6C26', grid: '#ECE8DF', axis: '#8C8C8C', field: '#B9B4A8', text: '#4A4A4A', pale: '#FCEFD8' };
function svgEl(tag, attrs, text){ var e = document.createElementNS(SVGNS, tag); for (var k in attrs) { if (attrs.hasOwnProperty(k)) e.setAttribute(k, attrs[k]); } if (text !== undefined) e.textContent = text; return e; }
function clearEl(el){ while (el.firstChild) el.removeChild(el.firstChild); }
function boxW(el){ if (!el) return 0; var cs = window.getComputedStyle(el); return el.clientWidth - parseFloat(cs.paddingLeft || 0) - parseFloat(cs.paddingRight || 0); }
function figW(svg, h){ var w = boxW(svg.parentNode); if (!(w > 0)) w = 640; w = Math.max(240, Math.min(680, Math.floor(w))); svg.setAttribute('width', w); svg.setAttribute('height', h); svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); return w; }
function r1(v){ return Math.round(v * 10) / 10; }
/* tick values from lo to hi in steps of 1, 2 or 5 times a power of ten, about n of them */
function niceTicks(lo, hi, n){
    var raw = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), f = raw / p, step = (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p, out = [];
    for (var v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(Math.round(v / step) * step);
    return out;
}
function Plot(id, h, hSmall, xr, yr, pad){
    var svg = byId(id); this.svg = svg; this.id = id;
    var small = boxW(svg.parentNode) > 0 && boxW(svg.parentNode) < 430; this.small = small;
    this.h = small ? hSmall : h; this.w = figW(svg, this.h); clearEl(svg);
    this.x0 = xr[0]; this.x1 = xr[1]; this.y0 = yr[0]; this.y1 = yr[1];
    this.L = pad.l - (small ? 6 : 0); this.R = this.w - pad.r; this.T = pad.t; this.B = this.h - pad.b;
    var defs = svgEl('defs', {}), cp = svgEl('clipPath', { id: id + '-clip' });
    cp.appendChild(svgEl('rect', { x: this.L, y: this.T - 1, width: this.R - this.L, height: this.B - this.T + 2 })); defs.appendChild(cp); svg.appendChild(defs);
}
Plot.prototype.X = function(x){ return this.L + (x - this.x0) / (this.x1 - this.x0) * (this.R - this.L); };
Plot.prototype.Y = function(y){ return this.B - (y - this.y0) / (this.y1 - this.y0) * (this.B - this.T); };
Plot.prototype.add = function(tag, attrs, text){ var e = svgEl(tag, attrs, text); this.svg.appendChild(e); return e; };
Plot.prototype.pline = function(xa, ya, xb, yb, stroke, w, dash, clip){ var a = { x1: r1(xa), y1: r1(ya), x2: r1(xb), y2: r1(yb), stroke: stroke, 'stroke-width': w || 1, 'stroke-linecap': 'round' }; if (dash) a['stroke-dasharray'] = dash; if (clip) a['clip-path'] = 'url(#' + this.id + '-clip)'; return this.add('line', a); };
Plot.prototype.line = function(xa, ya, xb, yb, stroke, w, dash){ return this.pline(this.X(xa), this.Y(ya), this.X(xb), this.Y(yb), stroke, w, dash, true); };
Plot.prototype.ptext = function(px, py, s, anchor, cls){ var a = { x: r1(px), y: r1(py), 'text-anchor': anchor || 'middle' }; if (cls) a['class'] = cls; return this.add('text', a, s); };
Plot.prototype.text = function(x, y, s, dx, dy, anchor, cls){ return this.ptext(this.X(x) + (dx || 0), this.Y(y) + (dy || 0), s, anchor, cls); };
Plot.prototype.xTicks = function(vals, fmt, grid){ var me = this; vals.forEach(function(v){ var px = me.X(v); if (px < me.L - 0.5 || px > me.R + 0.5) return; if (grid !== false) me.pline(px, me.T, px, me.B, COL.grid, 1); me.pline(px, me.B, px, me.B + 4, COL.axis, 1); me.ptext(px, me.B + 16, fmt ? fmt(v) : String(v)); }); };
Plot.prototype.yTicks = function(vals, fmt, grid){ var me = this; vals.forEach(function(v){ var py = me.Y(v); if (py < me.T - 0.5 || py > me.B + 0.5) return; if (grid !== false) me.pline(me.L, py, me.R, py, COL.grid, 1); me.pline(me.L - 4, py, me.L, py, COL.axis, 1); me.ptext(me.L - 7, py + 4, fmt ? fmt(v) : String(v), 'end'); }); };
/* the frame: the left and bottom edges, and the lines x = 0 and y = 0 when they lie inside */
Plot.prototype.frame = function(){
    this.pline(this.L, this.B, this.R, this.B, COL.axis, 1); this.pline(this.L, this.T, this.L, this.B, COL.axis, 1);
    if (this.y0 < 0 && this.y1 > 0) this.pline(this.L, this.Y(0), this.R, this.Y(0), COL.axis, 1.2);
    if (this.x0 < 0 && this.x1 > 0) this.pline(this.X(0), this.T, this.X(0), this.B, COL.axis, 1.2);
};
Plot.prototype.xLabel = function(s){ this.ptext((this.L + this.R) / 2, this.h - 4, s); };
Plot.prototype.poly = function(pts, stroke, w, dash){ var me = this, a = { points: pts.map(function(p){ return r1(me.X(p[0])) + ',' + r1(me.Y(p[1])); }).join(' '), fill: 'none', stroke: stroke, 'stroke-width': w || 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'clip-path': 'url(#' + this.id + '-clip)' }; if (dash) a['stroke-dasharray'] = dash; return this.add('polyline', a); };
Plot.prototype.curve = function(f, a, b, stroke, w, dash){ var pts = [], n = 120, lo = this.y0 - 3 * (this.y1 - this.y0), hi = this.y1 + 3 * (this.y1 - this.y0); for (var i = 0; i <= n; i++) { var x = a + (b - a) * i / n; pts.push([x, Math.max(lo, Math.min(hi, f(x)))]); } return this.poly(pts, stroke, w, dash); };
Plot.prototype.dot = function(x, y, rad, fill){ return this.add('circle', { cx: r1(this.X(x)), cy: r1(this.Y(y)), r: rad || 4, fill: fill || COL.copper, stroke: 'white', 'stroke-width': 1.2 }); };
/* short dashes whose slope at (x, y) is slope(x, y): the slopes a rule asks for */
Plot.prototype.field = function(xs, ys, slope){
    var me = this, sx = (this.R - this.L) / (this.x1 - this.x0), sy = (this.B - this.T) / (this.y1 - this.y0), half = this.small ? 5 : 6.5;
    xs.forEach(function(x){ ys.forEach(function(y){ var m = slope(x, y), ux = sx, uy = m * sy, n = Math.sqrt(ux * ux + uy * uy), ax = half * ux / n, ay = half * uy / n; me.pline(me.X(x) - ax, me.Y(y) + ay, me.X(x) + ax, me.Y(y) - ay, COL.field, 1.2, null, true); }); });
};
function range(a, b, step){ var out = []; step = step || 1; for (var v = a; v <= b + 1e-9; v += step) out.push(Math.round(v * 1e6) / 1e6); return out; }

/* ───────── tab 1, figure 1: add a fixed amount (Rule A) or a fixed percent (Rule B) each hour ───────── */
var ga = { r: 0.2 };
function gaA(r, t){ return 100 + 100 * r * t; }
function gaB(r, t){ return 100 * Math.pow(1 + r, t); }
function gaRate(r){ ga.r = r; chipOn('ga-rates', 'data-r', r); gaDraw(); }
function gaDraw(){
    var T = parseInt(byId('ga-t').value, 10), r = ga.r, t; byId('ga-t-out').textContent = T;
    var ymax = Math.max(gaA(r, T), gaB(r, T)) * 1.1;
    var p = new Plot('ga-svg', 300, 240, [0, T], [0, ymax], { l: 56, r: 18, t: 14, b: 36 });
    p.yTicks(niceTicks(0, ymax, 5), whole); p.xTicks(range(0, T), String); p.frame(); p.xLabel('hours');
    var a = [], b = [];
    for (t = 0; t <= T; t++) { a.push([t, gaA(r, t)]); b.push([t, gaB(r, t)]); }
    p.poly(a, COL.gold, 2); p.poly(b, COL.green, 2);
    a.forEach(function(q){ p.dot(q[0], q[1], 3.5, COL.gold); }); b.forEach(function(q){ p.dot(q[0], q[1], 3.5, COL.green); });
    var A = gaA(r, T), B = gaB(r, T), pct = Math.round(r * 100);
    var out = ['After <b>' + T + '</b> ' + (T === 1 ? 'hour' : 'hours') + ' at ' + pct + '%: Rule A gives <b class="c">' + tr(A, 2) + '</b> and Rule B gives <b class="g">' + tr(B, 2) + '</b>.'];
    out.push(T === 1 ? 'After 1 hour the two rules agree.' : 'Rule B is ahead by ' + tr(B - A, 2) + '. It is ' + fx(B / A, 2) + ' times Rule A.');
    lines('ga-out', out);
    var h = '<table class="rep"><tr><th>Hour</th><th>Rule A</th><th>A added</th><th>Rule B</th><th>B added</th><th>B added ÷ B an hour before</th></tr><tr><td>0</td><td>100</td><td></td><td>100</td><td></td><td></td></tr>';
    for (t = 1; t <= T; t++) h += '<tr><td>' + t + '</td><td>' + tr(gaA(r, t), 2) + '</td><td>' + tr(100 * r, 2) + '</td><td>' + tr(gaB(r, t), 2) + '</td><td>' + tr(gaB(r, t) - gaB(r, t - 1), 2) + '</td><td class="ratio">' + tr(r, 2) + '</td></tr>';
    byId('ga-tab').innerHTML = h + '</table>';
}

/* ───────── tab 1, figure 2: the time to double (or triple) from any starting moment ───────── */
var dt = { b: 1.2, f: 2 };
function dtBase(b){ dt.b = b; chipOn('dt-rates', 'data-b', b); dtDraw(); }
function dtFac(f){ dt.f = f; chipOn('dt-facs', 'data-f', f); dtDraw(); }
function dtStep(b, f){ return Math.log(f) / Math.log(b); }
function dtDraw(){
    var t0 = parseInt(byId('dt-t0').value, 10) / 10, b = dt.b, f = dt.f, d = dtStep(b, f); byId('dt-t0-out').textContent = 't = ' + fx(t0, 1);
    var N = function(t){ return 100 * Math.pow(b, t); }, xmax = 4 + 2 * d + 0.5, ymax = N(4 + 2 * d) * 1.08;
    var p = new Plot('dt-svg', 300, 250, [0, xmax], [0, ymax], { l: 56, r: 16, t: 14, b: 36 });
    p.yTicks(niceTicks(0, ymax, 5), whole); p.xTicks(niceTicks(0, xmax, p.small ? 5 : 8), String); p.frame(); p.xLabel('hours');
    var k, t, word = f === 2 ? 'Doubled' : 'Tripled';
    for (k = 0; k < 3; k++) { t = t0 + k * d; p.line(t, 0, t, N(t), COL.gold, 1.4, '4 3'); p.line(0, N(t), t, N(t), COL.gold, 1.4, '4 3'); }
    p.curve(N, 0, xmax, COL.green, 2.2);
    for (k = 0; k < 3; k++) { t = t0 + k * d; p.dot(t, N(t), 4.5, COL.copper); if (p.X(t) - p.L < 34) p.text(t, N(t), tr(N(t), 0), 6, -10, 'start', 'copper'); else p.text(t, N(t), tr(N(t), 0), -7, -7, 'end', 'copper'); }
    for (k = 0; k < 2; k++) { var xa = p.X(t0 + k * d), xb = p.X(t0 + (k + 1) * d), y = p.B - 9; p.pline(xa + 2, y, xb - 2, y, COL.copper, 1.6); p.pline(xa + 2, y - 4, xa + 2, y + 4, COL.copper, 1.6); p.pline(xb - 2, y - 4, xb - 2, y + 4, COL.copper, 1.6); p.ptext((xa + xb) / 2, y - 6, fx(d, 2) + ' h', 'middle', 'copper'); }
    lines('dt-out', ['Start at t = ' + fx(t0, 1) + ': the amount is <b>' + fx(N(t0), 2) + '</b>.',
        word + ' at t = ' + fx(t0 + d, 2) + ': <b>' + fx(N(t0 + d), 2) + '</b>. ' + word + ' again at t = ' + fx(t0 + 2 * d, 2) + ': <b>' + fx(N(t0 + 2 * d), 2) + '</b>.',
        'Time from each mark to the next: <b class="g">' + fx(d, 2) + ' hours</b>, then <b class="g">' + fx(d, 2) + ' hours</b>.']);
}

/* ───────── tab 2, figure 1: one dollar at 100% a year, with the year split into n periods ───────── */
var cp = { n: 1, tried: [1] };
var CP_NAME = { 1: 'once a year', 2: 'twice a year', 4: 'each quarter', 12: 'each month', 52: 'each week', 365: 'each day', 8760: 'each hour', 525600: 'each minute' };
function cpSet(n){ cp.n = n; if (cp.tried.indexOf(n) < 0) { cp.tried.push(n); cp.tried.sort(function(a, b){ return a - b; }); } chipOn('cp-chips', 'data-n', n); cpDraw(); }
function cpDraw(){
    var n = cp.n, v = compound(1, n), k;
    var p = new Plot('cp-svg', 300, 250, [0, 1], [1, 2.9], { l: 44, r: 22, t: 14, b: 36 });
    p.yTicks([1, 1.5, 2, 2.5], function(v){ return tr(v, 1); }); p.xTicks([0, 0.25, 0.5, 0.75, 1], function(v){ return v === 0 ? 'start' : v === 1 ? '1 year' : (v * 12) + ' mo'; }); p.frame();
    if (n <= 52) { var pts = [[0, 1]], bal = 1; for (k = 1; k <= n; k++) { pts.push([k / n, bal]); bal = bal * (1 + 1 / n); pts.push([k / n, bal]); } p.poly(pts, COL.green, n <= 12 ? 2.2 : 1.6); }
    else p.curve(function(t){ return Math.exp(n * t * Math.log1p(1 / n)); }, 0, 1, COL.green, 2.2);
    cp.tried.forEach(function(m){ if (m !== n) p.dot(1, compound(1, m), 3.5, COL.gold); });
    p.dot(1, v, 5, COL.gold); p.text(1, v, fx(v, 6), -9, -9, 'end', 'green');
    lines('cp-out', ['Compounded ' + CP_NAME[n] + ': <b>' + whole(n) + '</b> ' + (n === 1 ? 'period' : 'periods') + '. Each one multiplies the balance by 1 + 1/' + whole(n) + (n === 1 ? ' = 2.' : ' = ' + tr(1 + 1 / n, 8) + '.'),
        'Balance after one year: (1 + 1/' + whole(n) + ')<sup>' + whole(n) + '</sup> = <b class="g">' + fx(v, 6) + '</b> dollars.',
        'Tried so far: ' + cp.tried.map(function(m){ return 'n = ' + whole(m) + ' gives ' + fx(compound(1, m), 6); }).join('; ') + '.']);
}

/* ───────── tab 2, figure 2: the same for a yearly rate r ───────── */
var CR_N = [1, 2, 12, 365, 10000, 1000000, 1000000000];
function crSet(pct){ byId('cr-r').value = pct; crDraw(); }
function crDraw(){
    var pct = parseInt(byId('cr-r').value, 10), r = pct / 100; byId('cr-r-out').textContent = pct + '%';
    var h = '<table class="rep"><tr><th>Periods n</th><th>Balance after one year, (1 + r/n)<sup>n</sup></th></tr>';
    CR_N.forEach(function(n, i){ h += '<tr' + (i === CR_N.length - 1 ? ' class="hl"' : '') + '><td>' + whole(n) + '</td><td>' + fx(compound(r, n), 6) + '</td></tr>'; });
    byId('cr-tab').innerHTML = h + '</table>';
    lines('cr-out', ['Yearly rate ' + pct + '%, so r = ' + tr(r, 2) + '. One dollar becomes (1 + ' + tr(r, 2) + '/n)<sup>n</sup> dollars.',
        'With more and more periods the balance levels off near <b class="g">' + fx(compound(r, CR_N[CR_N.length - 1]), 6) + '</b>.']);
}

/* ───────── tab 3, figure 1: slope and height on y = a^x ───────── */
var sh = { a: 2 };
var SH_YMAX = { '1.5': 4.2, '2': 9.2, '3': 30, '0.5': 4.6 };
function shBase(a){ sh.a = a; chipOn('sh-bases', 'data-a', a); shDraw(); }
function shDraw(){
    var x = parseInt(byId('sh-x').value, 10) / 10, a = sh.a, L = Math.log(a); byId('sh-x-out').textContent = fx(x, 1);
    var f = function(t){ return Math.pow(a, t); }, ymax = SH_YMAX[String(a)], y = f(x), m = L * y;
    var p = new Plot('sh-svg', 310, 250, [-2.2, 3.2], [0, ymax], { l: 40, r: 14, t: 14, b: 30 });
    p.yTicks(niceTicks(0, ymax, 5), String); p.xTicks(range(-2, 3), function(v){ return tr(v, 0); }); p.frame();
    p.curve(f, -2.2, 3.2, COL.green, 2.2);
    var sxp = (p.R - p.L) / 5.4, syp = (p.B - p.T) / ymax, w = (p.small ? 60 : 105) / Math.sqrt(sxp * sxp + m * m * syp * syp);   /* the tangent has the same length on the page at every slope */
    p.line(x - w, y - w * m, x + w, y + w * m, COL.copper, 2);
    p.line(x, 0, x, y, COL.gold, 1.4, '4 3');
    p.dot(x, y, 5, COL.copper);
    lines('sh-out', ['Point: x = ' + fx(x, 1) + '. Height: ' + tr(a, 1) + '<sup>' + fx(x, 1) + '</sup> = <b class="g">' + fx(y, 4) + '</b>.',
        'Slope of the tangent line there: <b class="c">' + fx(m, 4) + '</b>.',
        'Slope ÷ height: <b>' + fx(m / y, 4) + '</b>.']);
    var h = '<table class="rep"><tr><th>x</th><th>Height ' + tr(a, 1) + '<sup>x</sup></th><th>Slope</th><th>Slope ÷ height</th></tr>';
    [-1, 0, 1, 2, 3].forEach(function(t){ h += '<tr' + (Math.abs(t - x) < 1e-9 ? ' class="hl"' : '') + '><td>' + tr(t, 0) + '</td><td>' + fx(f(t), 4) + '</td><td>' + fx(L * f(t), 4) + '</td><td class="ratio">' + fx(L, 4) + '</td></tr>'; });
    byId('sh-tab').innerHTML = h + '</table>';
}

/* ───────── tab 3, figure 2: the base whose slope at 0 is 1 ───────── */
function fbStep(d){ var el = byId('fb-a'); el.value = Math.max(2000, Math.min(3000, parseInt(el.value, 10) + d)); fbDraw(); }
function fbDraw(){
    var v = parseInt(byId('fb-a').value, 10), a = v / 1000, L = Math.log(a); byId('fb-a-out').textContent = fx(a, 3);
    var p = new Plot('fb-svg', 300, 250, [-1.5, 1.5], [0, 4], { l: 34, r: 14, t: 14, b: 30 });
    p.yTicks([0, 1, 2, 3, 4], String); p.xTicks([-1, 0, 1], function(t){ return tr(t, 0); }); p.frame();
    p.curve(function(t){ return Math.pow(a, t); }, -1.5, 1.5, COL.green, 2.2);
    p.line(-1.5, 1 - 1.5 * L, 1.5, 1 + 1.5 * L, COL.copper, 2);
    p.line(-1.5, -0.5, 1.5, 2.5, COL.gold, 2.2, '6 5');
    p.dot(0, 1, 4.5, COL.copper);
    var msg = v === 2718 ? '<span class="ok">This is the closest base with three decimal places.</span> The next one, 2.719, gives ' + fx(Math.log(2.719), 4) + '.'
        : L < 1 ? 'The slope is below 1, so the tangent is flatter than the dashed line. Raise the base.' : 'The slope is above 1, so the tangent is steeper than the dashed line. Lower the base.';
    lines('fb-out', ['Base a = <b>' + fx(a, 3) + '</b>. Slope of y = a<sup>x</sup> at x = 0: <b class="c">' + fx(L, 4) + '</b>.', msg]);
}

/* ───────── tab 4, figure 1: the base for which the step from 0 to h has slope 1 ───────── */
var sb = { k: 1 };
function sbSet(k){ sb.k = k; chipOn('sb-chips', 'data-k', k); sbDraw(); }
function sbDraw(){
    var k = sb.k, h = 1 / k, a = compound(1, k);
    var p = new Plot('sb-svg', 300, 250, [-1.5, 1.5], [0, 4.2], { l: 34, r: 14, t: 14, b: 30 });
    p.yTicks([0, 1, 2, 3, 4], String); p.xTicks([-1, 0, 1], function(t){ return tr(t, 0); }); p.frame();
    p.line(-1.5, -0.5, 1.5, 2.5, COL.gold, 2);
    p.curve(function(t){ return Math.pow(a, t); }, -1.5, 1.5, COL.green, 2.2);
    p.dot(h, 1 + h, 4.5, COL.copper); p.dot(0, 1, 4.5, COL.copper);
    var hs = k === 1 ? '1' : '1/' + k;
    lines('sb-out', ['Step h = ' + hs + '. The curve must pass through (0, 1) and (' + tr(h, 3) + ', ' + tr(1 + h, 3) + ').',
        'So a<sup>' + hs + '</sup> = ' + tr(1 + h, 3) + ', and the base is a = ' + (k === 1 ? '2' : tr(1 + h, 3) + '<sup>' + k + '</sup> = <b class="g">' + fx(a, 6) + '</b>') + '.']);
}

/* ───────── tab 4, figure 2: the tangent to y = e^x ───────── */
function tgDraw(){
    var x = parseInt(byId('tg-x').value, 10) / 10, y = Math.exp(x); byId('tg-x-out').textContent = fx(x, 1);
    var p = new Plot('tg-svg', 310, 250, [-3, 2.4], [0, 8.4], { l: 34, r: 14, t: 14, b: 30 });
    p.yTicks([0, 2, 4, 6, 8], String); p.xTicks(range(-3, 2), function(t){ return tr(t, 0); }); p.frame();
    p.curve(Math.exp, -3, 2.4, COL.green, 2.2);
    p.line(x - 1 - 0.6, -0.6 * y, x + 1.2, 2.2 * y, COL.copper, 2);
    p.line(x, 0, x, y, COL.gold, 2.4); p.line(x - 1, 0, x, 0, COL.gold, 4);
    p.dot(x - 1, 0, 4, COL.gold); p.dot(x, y, 5, COL.copper);
    p.text(x - 0.5, 0, 'run 1', 0, -7, 'middle', 'gold');
    lines('tg-out', ['Point: x = ' + fx(x, 1) + '. Height: e<sup>' + fx(x, 1) + '</sup> = <b class="g">' + fx(y, 4) + '</b>.',
        'The tangent line meets the x-axis at x = ' + fx(x - 1, 1) + ', which is 1 unit to the left of the point.',
        'Slope = rise ÷ run = ' + fx(y, 4) + ' ÷ 1 = <b class="c">' + fx(y, 4) + '</b>, the same number as the height.']);
}

/* ───────── tab 5, figure 1: follow the rule slope = height in n steps from (0, 1) ───────── */
var ef = { n: 1, exact: false };
function efSet(n){ ef.n = n; chipOn('ef-chips', 'data-n', n); efDraw(); }
function efExact(){ ef.exact = !ef.exact; byId('ef-exact').classList.toggle('on', ef.exact); byId('ef-exact').textContent = ef.exact ? 'Hide the curve the paths approach' : 'Show the curve the paths approach'; byId('ef-leg-exact').style.display = ef.exact ? '' : 'none'; efDraw(); }
function efPath(n){ var pts = [], y = 1; for (var k = 0; k <= n; k++) { pts.push([k / n, y]); y = y * (1 + 1 / n); } return pts; }
function efDraw(){
    var n = ef.n, v = Math.pow(1 + 1 / n, n);
    var p = new Plot('ef-svg', 320, 260, [0, 1.12], [0.9, 2.9], { l: 40, r: 12, t: 14, b: 30 });
    p.yTicks([1, 1.5, 2, 2.5], function(t){ return tr(t, 1); }); p.xTicks([0, 0.25, 0.5, 0.75, 1], function(t){ return tr(t, 2); }); p.frame();
    p.field(range(0.05, 1.06, p.small ? 0.125 : 0.1), range(1, 2.81, 0.2), function(x, y){ return y; });
    if (ef.exact) { p.curve(Math.exp, 0, 1, COL.green, 2.2); p.dot(1, Math.E, 4, COL.green); }
    var pts = efPath(n); p.poly(pts, COL.copper, 2.2);
    if (n <= 16) pts.forEach(function(q){ p.dot(q[0], q[1], n <= 8 ? 4 : 3, COL.copper); }); else p.dot(1, v, 4, COL.copper);
    p.text(1, v, fx(v, 4), 8, ef.exact ? 14 : 4, 'start', 'copper');
    if (ef.exact) p.text(1, Math.E, fx(Math.E, 4), 8, -4, 'start', 'green');
    var out = ['<b>' + n + '</b> ' + (n === 1 ? 'step of length 1' : 'steps of length 1/' + n) + '. Each step multiplies the height by 1 + 1/' + n + ' = ' + tr(1 + 1 / n, 8) + '.',
        'Height at x = 1: (1 + 1/' + n + ')<sup>' + n + '</sup> = <b class="c">' + fx(v, 6) + '</b>.'];
    if (ef.exact) out.push('The green curve reaches <b class="g">' + fx(Math.E, 6) + '</b> at x = 1.');
    lines('ef-out', out);
}

/* ───────── tab 5, figure 2: the rule f' = k f and the solution that starts at height C ───────── */
var kf = { c: 1 };
function kfStart(c){ kf.c = c; chipOn('kf-cs', 'data-c', c); kfDraw(); }
function kfFormula(c, k){
    if (c === 0) return '0';
    if (k === 0) return tr(c, 1);
    var ex = (k === 1 ? '' : k === -1 ? '−' : tr(k, 1)) + 'x';
    return (c === 1 ? '' : c === -1 ? '−' : tr(c, 1) + ' ') + 'e<sup>' + ex + '</sup>';
}
function kfSays(c, k){
    if (c === 0) return 'The starting height is 0, so the starting slope is 0, and the solution never leaves 0.';
    if (k === 0) return 'Every slope is 0, so the solution stays at its starting value.';
    if (c > 0) return k > 0 ? 'The solution grows. At each point its slope ' + (k === 1 ? 'equals its height.' : 'is ' + tr(k, 1) + ' times its height.') : 'The solution decays toward 0. Its slope is negative, and it shrinks along with the height.';
    return k > 0 ? 'The solution lies below the axis and moves away from 0: a negative height gives a negative slope.' : 'The solution lies below the axis and rises toward 0.';
}
function kfDraw(){
    var k = parseInt(byId('kf-k').value, 10) / 10, c = kf.c; byId('kf-k-out').textContent = fx(k, 1);
    var p = new Plot('kf-svg', 320, 270, [-2, 2], [-3, 5], { l: 34, r: 12, t: 14, b: 30 });
    p.yTicks([-2, 0, 2, 4], function(t){ return tr(t, 0); }); p.xTicks([-2, -1, 0, 1, 2], function(t){ return tr(t, 0); }); p.frame();
    p.field(range(-1.75, 1.76, p.small ? 0.5 : 0.35), range(-2.5, 4.6, 0.5), function(x, y){ return k * y; });
    p.curve(function(x){ return c * Math.exp(k * x); }, -2, 2, COL.green, 2.4);
    p.dot(0, c, 5, COL.copper);
    lines('kf-out', ['Rule: f′(x) = ' + (k === 0 ? '0' : (k === 1 ? '' : k === -1 ? '−' : tr(k, 1) + ' ') + 'f(x)') + '. Starting value: f(0) = ' + tr(c, 1) + '.',
        'Solution: f(x) = <b class="g">' + kfFormula(c, k) + '</b>' + (c === 0 || k === 0 ? ' for every x.' : '.'), kfSays(c, k)]);
}

/* ───────── question boxes and predictions ───────── */
function askCheck(btn){
    var box = btn.closest('.ask'), v = parseNum(box.querySelector('input').value), tag = box.querySelector('.v');
    box.classList.remove('is-ok', 'is-no', 'is-empty');
    if (v === null) { box.classList.add('is-empty'); tag.textContent = 'Enter a number, such as 2.25 or 144.'; return; }
    var ok = Math.abs(v - parseFloat(box.getAttribute('data-ans'))) <= parseFloat(box.getAttribute('data-tol')) + 1e-12;
    box.classList.add(ok ? 'is-ok' : 'is-no'); tag.textContent = ok ? 'Correct.' : 'Not quite.';
    typeset(box);
}
function askKey(ev, input){ if (ev.key === 'Enter') askCheck(input); }
function predictPick(btn){
    var box = btn.closest('.predict');
    Array.prototype.forEach.call(box.querySelectorAll('.pr-opts .chip-btn'), function(b){ b.classList.toggle('on', b === btn); b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
    box.classList.add('picked');
}

/* ───────── Growth Drill ───────── */
var DR_KEY = 'lcc-gr1-growth-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
function drLoad(){ try { var v = localStorage.getItem(DR_KEY); if (v) drMissed = JSON.parse(v) || {}; } catch (e) {} }
function drSave(){ try { localStorage.setItem(DR_KEY, JSON.stringify(drMissed)); } catch (e) {} }
function drScore(){ var k = drList.filter(function(i){ return drRight[i]; }).length; byId('dr-score').textContent = 'Correct: ' + k + ' / ' + drList.length; }
function drillBuild(mode){
    drLoad(); var wrap = byId('drill-wrap'); wrap.innerHTML = ''; drRight = {}; drTried = {};
    drList = DRILL.map(function(_, i){ return i; }).filter(function(i){ return mode === 'all' || drMissed[i]; });
    if (!drList.length) { wrap.innerHTML = '<div class="idea-box"><p style="margin-bottom:0;">No missed items are saved. Choose All 20 to start a round.</p></div>'; drScore(); return; }
    drList.forEach(function(i, pos){
        var d = DRILL[i], div = document.createElement('div'); div.className = 'dr-item'; div.id = 'dr-' + i;
        var html = '<div class="dr-q"><span class="dr-tag">' + d.tag + '</span>' + (pos + 1) + '. ' + d.q + '</div><div class="dr-row">';
        if (d.type === 'num') html += '<input type="text" class="small" id="dr-in-' + i + '" autocomplete="off" inputmode="decimal" aria-label="Answer" onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"><button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
        else html += '<button class="yn" onclick="drillTF(' + i + ', true, this)">True</button><button class="yn" onclick="drillTF(' + i + ', false, this)">False</button>';
        html += '<button class="quiz-btn" style="background:#E2E2E2;" onclick="drillReveal(' + i + ')">Show solution</button></div><div class="dr-fb" id="dr-fb-' + i + '"></div>';
        div.innerHTML = html; wrap.appendChild(div);
    });
    drScore(); typeset(wrap);
}
function drShow(i, html){ var fb = byId('dr-fb-' + i); fb.innerHTML = html; fb.classList.add('show'); typeset(fb); }
function drMark(i, ok){
    var item = byId('dr-' + i);
    if (ok) { item.classList.remove('miss'); item.classList.add('ok'); drRight[i] = true; if (!drTried[i]) { delete drMissed[i]; drSave(); } }
    else { item.classList.remove('ok'); item.classList.add('miss'); drTried[i] = true; drMissed[i] = 1; drSave(); }
    drScore();
}
function drillCheck(i){
    var d = DRILL[i]; if (drRight[i]) return;
    var v = parseNum(byId('dr-in-' + i).value);
    if (v === null) { drShow(i, '<span class="v no">Enter a number.</span> For example 2.25 or 14.'); return; }
    if (Math.abs(v - d.ans) <= d.tol + 1e-12) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
    else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + ' Try again, or open the solution.'); }
}
function drillTF(i, choice, btn){
    var d = DRILL[i]; if (drRight[i] || drTried[i]) return;
    btn.classList.add('sel'); var ok = (choice === d.ans); drMark(i, ok); if (ok) drTried[i] = true;
    drShow(i, '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> The statement is ' + (d.ans ? 'true' : 'false') + '. ' + d.sol);
}
function drillReveal(i){
    var d = DRILL[i]; if (!drRight[i]) { drTried[i] = true; drMissed[i] = 1; drSave(); byId('dr-' + i).classList.add('miss'); }
    drShow(i, '<span class="v">Solution.</span> ' + (d.type === 'tf' ? 'The statement is ' + (d.ans ? 'true' : 'false') + '. ' : '') + d.sol);
}
function drillReset(){ drMissed = {}; drSave(); drillBuild('all'); }

/* quick practice with new numbers: the growth factor over several hours */
var QP_RATES = [5, 10, 20, 25, 50];
var qp = { p: 0, h: 0, right: 0, total: 0, done: false, tried: false };
function qpAns(p, h){ return Math.pow(1 + p / 100, h); }
function qpWhy(p, h){
    var b = tr(1 + p / 100, 2), full = tr(qpAns(p, h), 10), short = fx(qpAns(p, h), 3);
    return 'Each hour multiplies the amount by ' + b + ', so ' + h + ' hours multiply it by ' + b + '<sup>' + h + '</sup> = ' + full + (Number(full) === Number(short) ? '.' : ', which is ' + short + ' to three decimal places.');
}
function qpNew(){
    var p, h; do { p = QP_RATES[randInt(0, QP_RATES.length - 1)]; h = randInt(2, 5); } while (p === qp.p && h === qp.h);
    qp.p = p; qp.h = h; qp.done = false; qp.tried = false;
    byId('qp-q').innerHTML = 'An amount grows by <b>' + p + '%</b> each hour. By what factor does it grow over <b>' + h + '</b> hours?';
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    if (qp.done) return;
    var v = parseNum(byId('qp-x').value), fb = byId('qp-fb');
    if (v === null) { fb.innerHTML = '<span class="v no">Enter a number.</span> For example 1.728.'; fb.classList.add('show'); return; }
    var ok = Math.abs(v - qpAns(qp.p, qp.h)) <= 0.0015;
    if (!qp.tried) { qp.total++; if (ok) qp.right++; qp.tried = true; }
    if (ok) { qp.done = true; fb.innerHTML = '<span class="v ok">Correct.</span> ' + qpWhy(qp.p, qp.h); }
    else fb.innerHTML = '<span class="v no">Not quite.</span> Adding ' + qp.p + '% is multiplying by ' + tr(1 + qp.p / 100, 2) + '. Multiply that factor by itself once for each hour, and give three decimal places.';
    fb.classList.add('show'); byId('qp-score').textContent = 'Correct: ' + qp.right + ' of ' + qp.total;
}

/* ───────── Proof Builder ───────── */
var pbState = [];
function pbAccepted(p){ return [p.steps.map(function(_, i){ return i; })].concat(p.alt || []); }
function pbIsAccepted(p, order){ return pbAccepted(p).some(function(acc){ return acc.every(function(v, i){ return v === order[i]; }); }); }
function pbInit(){
    var wrap = byId('pb-wrap');
    wrap.innerHTML = PROOFS.map(function(p, pi){
        return '<div class="pb-card"><h3>' + p.title + '</h3><div class="givens"><span class="gk">Claim</span> ' + p.claim + '</div>'
            + '<ol class="pb-list" id="pb-list-' + pi + '">' + p.steps.map(function(s, si){
                return '<li class="pb-step" data-si="' + si + '"><div class="pb-move"><button aria-label="Move this line up" onclick="pbMove(' + pi + ', this, -1)">&#9650;</button><button aria-label="Move this line down" onclick="pbMove(' + pi + ', this, 1)">&#9660;</button></div><div class="pb-txt">' + s[0] + '<div class="pb-why">Why: ' + s[1] + '</div></div></li>'; }).join('') + '</ol>'
            + '<div class="dr-row"><button class="quiz-btn" onclick="pbCheck(' + pi + ')">Check order</button><button class="quiz-btn" style="background:#E2E2E2;" onclick="pbShuffle(' + pi + ')">Shuffle again</button><button class="quiz-btn" style="background:#E2E2E2;" onclick="pbShow(' + pi + ')">Show the proof</button><button class="mc-go" style="margin-left:0;" onclick="goTab(\'' + p.ref + '\')">Review: tab ' + p.ref.slice(1) + '</button></div>'
            + '<div class="dr-fb" id="pb-fb-' + pi + '"></div></div>';
    }).join('');
    PROOFS.forEach(function(_, pi){ pbShuffle(pi); });
    typeset(wrap);
}
function pbApply(pi){
    var st = pbState[pi], ol = byId('pb-list-' + pi), map = {};
    Array.prototype.forEach.call(ol.children, function(li){ map[li.getAttribute('data-si')] = li; });
    st.order.forEach(function(si, pos){
        var li = map[si]; ol.appendChild(li);
        li.className = 'pb-step' + (st.marks ? (st.marks[pos] ? ' ok' : ' bad') : '');
        var b = li.querySelectorAll('.pb-move button'); b[0].disabled = (pos === 0); b[1].disabled = (pos === st.order.length - 1);
    });
    ol.className = 'pb-list' + (st.solved ? ' solved' : '');
}
function pbFb(pi, html){ var fb = byId('pb-fb-' + pi); if (!html) { fb.classList.remove('show'); fb.innerHTML = ''; return; } fb.innerHTML = html; fb.classList.add('show'); }
function pbShuffle(pi){
    var p = PROOFS[pi], order;
    do { order = shuffle(p.steps.map(function(_, i){ return i; })); } while (pbIsAccepted(p, order));
    pbState[pi] = { order: order, solved: false, marks: null }; pbApply(pi); pbFb(pi, '');
}
function pbMove(pi, btn, dir){
    var st = pbState[pi]; if (st.solved) return;
    var li = btn.closest('.pb-step'), pos = st.order.indexOf(parseInt(li.getAttribute('data-si'), 10)), j = pos + dir;
    if (j < 0 || j >= st.order.length) return;
    var t = st.order[pos]; st.order[pos] = st.order[j]; st.order[j] = t; st.marks = null; pbApply(pi); pbFb(pi, '');
}
function pbCheck(pi){
    var p = PROOFS[pi], st = pbState[pi]; if (st.solved) return;
    var best = null, bestN = -1;
    pbAccepted(p).forEach(function(acc){ var k = acc.filter(function(v, i){ return v === st.order[i]; }).length; if (k > bestN) { bestN = k; best = acc; } });
    st.marks = st.order.map(function(v, i){ return v === best[i]; });
    if (bestN === st.order.length) { st.solved = true; pbApply(pi); pbFb(pi, '<span class="v ok">Correct.</span> Each line now shows the reason it is allowed. Read the proof once from top to bottom.'); }
    else { pbApply(pi); pbFb(pi, '<span class="v no">Not quite.</span> ' + bestN + ' of ' + st.order.length + ' lines are in place. The lines outlined in red need to move. For each one, ask what has to be on the page before it can be written.'); }
}
function pbShow(pi){
    var p = PROOFS[pi]; pbState[pi] = { order: p.steps.map(function(_, i){ return i; }), solved: true, marks: p.steps.map(function(){ return true; }) };
    pbApply(pi); pbFb(pi, '<span class="v">The proof in order.</span> The reason for each line is shown under it. Choose Shuffle again to try it yourself.');
}

/* ───────── Mastery checklist ───────── */
var MC_KEY = 'lcc-gr1-growth-checklist'; var mcState = {};
function mcLoad(){ try { var v = localStorage.getItem(MC_KEY); if (v) mcState = JSON.parse(v) || {}; } catch (e) {} }
function mcSave(){ try { localStorage.setItem(MC_KEY, JSON.stringify(mcState)); } catch (e) {} }
function mcScore(){ var k = CHECKLIST.filter(function(_, i){ return mcState[i]; }).length; byId('mc-score').textContent = k + ' of ' + CHECKLIST.length + ' mastered'; byId('mc-fill').style.width = (100 * k / CHECKLIST.length) + '%'; }
function mcInit(){
    mcLoad(); var wrap = byId('mc-wrap');
    wrap.innerHTML = CHECKLIST.map(function(c, i){
        return '<label class="mc-item' + (mcState[i] ? ' done' : '') + '" id="mc-' + i + '"><input type="checkbox"' + (mcState[i] ? ' checked' : '') + ' onchange="mcToggle(' + i + ', this.checked)"><span>' + c[1] + '</span><button class="mc-go" onclick="event.preventDefault(); goTab(\'' + c[0] + '\');">Review: tab ' + c[0].slice(1) + '</button></label>';
    }).join('');
    mcScore(); typeset(wrap);
}
function mcToggle(i, on){ if (on) mcState[i] = 1; else delete mcState[i]; mcSave(); byId('mc-' + i).classList.toggle('done', !!on); mcScore(); }
function mcReset(){ mcState = {}; mcSave(); mcInit(); }

/* ───────── drawing the figures of the open tab ───────── */
var TAB_DRAW = { t1: [gaDraw, dtDraw], t2: [cpDraw, crDraw], t3: [shDraw, fbDraw], t4: [sbDraw, tgDraw], t5: [efDraw, kfDraw] };
function drawTab(name){ (TAB_DRAW[name] || []).forEach(function(f){ f(); }); }
function drawAll(){ Object.keys(TAB_DRAW).forEach(drawTab); }
function openTab(){ var el = document.querySelector('.tab-content.active'); return el ? el.id.replace(/^tab-/, '') : ''; }
var engineSwitchTab = switchTab;
switchTab = function(name, btn){ engineSwitchTab(name, btn); drawTab(name); };
var resizeTimer = null;
window.addEventListener('resize', function(){ clearTimeout(resizeTimer); resizeTimer = setTimeout(function(){ drawTab(openTab()); }, 150); });

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__gr1 = { parseNum: parseNum, sep: sep, fx: fx, tr: tr, compound: compound, niceTicks: niceTicks, gaA: gaA, gaB: gaB, dtStep: dtStep, efPath: efPath, kfFormula: kfFormula, kfSays: kfSays, qpAns: qpAns, qpWhy: qpWhy, ga: ga, dt: dt, cp: cp, sh: sh, sb: sb, ef: ef, kf: kf, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    /* a table as text: cells joined by " ; ", rows by " / "; "*" marks a highlighted row */
    function tbl(id){ return Array.prototype.map.call(byId(id).querySelectorAll('tr'), function(row){ return Array.prototype.map.call(row.children, function(c){ return c.textContent; }).join(' ; ') + (row.classList.contains('hl') ? ' *' : ''); }).join(' / '); }
    function slide(id, v){ byId(id).value = v; }
    [[0.2, 6], [0.2, 10], [0.2, 1], [0.1, 12], [0.5, 4], [1, 12], [1, 3]].forEach(function(a){ gaRate(a[0]); slide('ga-t', a[1]); gaDraw(); r['ga' + a.join('_')] = txt('ga-out') + ' | ' + tbl('ga-tab'); }); gaRate(0.2); slide('ga-t', 6); gaDraw();
    [[1.2, 2, 0], [1.2, 2, 15], [1.2, 2, 40], [1.2, 3, 0], [1.5, 2, 0], [1.5, 3, 25]].forEach(function(a){ dtBase(a[0]); dtFac(a[1]); slide('dt-t0', a[2]); dtDraw(); r['dt' + a.join('_')] = txt('dt-out'); }); dtBase(1.2); dtFac(2); slide('dt-t0', 0); dtDraw();
    cp.tried = [1]; [1, 2, 4, 12, 52, 365, 8760, 525600].forEach(function(n){ cpSet(n); r['cp' + n] = txt('cp-out'); }); cp.tried = [1]; cpSet(1);
    [5, 50, 100, 200, 1, 137].forEach(function(q){ crSet(q); r['cr' + q] = txt('cr-out') + ' | ' + tbl('cr-tab'); }); crSet(50);
    [[2, 10], [2, 20], [2, 30], [2, 0], [2, -20], [3, 20], [3, 0], [1.5, 30], [0.5, 0], [0.5, -20], [0.5, 15]].forEach(function(a){ shBase(a[0]); slide('sh-x', a[1]); shDraw(); r['sh' + a.join('_')] = txt('sh-out') + ' | ' + tbl('sh-tab'); }); shBase(2); slide('sh-x', 10); shDraw();
    [2000, 2500, 2717, 2718, 2719, 3000].forEach(function(v){ slide('fb-a', v); fbDraw(); r['fb' + v] = txt('fb-out'); }); slide('fb-a', 2718); fbStep(1); r.fbStepUp = txt('fb-out'); fbStep(-1); fbStep(-1); r.fbStepDown = txt('fb-out'); slide('fb-a', 2000); fbDraw();
    [1, 2, 4, 10, 100, 1000].forEach(function(k){ sbSet(k); r['sb' + k] = txt('sb-out'); }); sbSet(1);
    [10, 0, 20, -15, 5].forEach(function(v){ slide('tg-x', v); tgDraw(); r['tg' + v] = txt('tg-out'); }); slide('tg-x', 10); tgDraw();
    [1, 2, 4, 8, 16, 64, 256].forEach(function(n){ efSet(n); r['ef' + n] = txt('ef-out'); }); efSet(4); efExact(); r.efExact = txt('ef-out') + ' | ' + txt('ef-exact'); efExact(); efSet(1);
    [[10, 1], [5, 2], [-10, 1], [0, 2], [10, 0], [10, -1], [-5, -1], [20, 0.5], [-10, 2]].forEach(function(a){ slide('kf-k', a[0]); kfStart(a[1]); r['kf' + a.join('_')] = txt('kf-out'); }); slide('kf-k', 10); kfStart(1);
    r.qpWhy = [qpWhy(20, 3), qpWhy(5, 2), qpWhy(50, 5), qpWhy(25, 4), qpWhy(10, 5)].join(' || ');
    r.parse = ['2.25', '1,349.86', '.5', '-3', '−0.6931', '72.9%', '$901.73', '9/4', '1/0', 'abc', '', '2..5', '1e3', ' 14 '].map(function(s){ return String(parseNum(s)); }).join(' | ');
    return r; };
