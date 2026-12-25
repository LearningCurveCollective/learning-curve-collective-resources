/* ───────── Growth to Rotation 2 widgets: eight figures, question boxes, drill, proof builder, checklist ───────── */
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

/* ───────── complex numbers for the figures: the pair [a, b] stands for a + bi ───────── */
function cMul(z, w){ return [z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]]; }
function cAdd(z, w){ return [z[0] + w[0], z[1] + w[1]]; }
function cAbs(z){ return Math.sqrt(z[0] * z[0] + z[1] * z[1]); }
/* the angle of z in degrees, from 0 up to (not including) 360 */
function cDeg(z){ var d = Math.atan2(z[1], z[0]) * 180 / Math.PI; if (d < -1e-9) d += 360; return Math.abs(d) < 1e-9 ? 0 : d; }
/* i to the power k */
function cPow(k){ return [[1, 0], [0, 1], [-1, 0], [0, -1]][((k % 4) + 4) % 4]; }
var I_NAME = ['1', 'i', '−1', '−i'];
/* a + bi as text with at most d decimals: 3 + 2i, −1 + 3i, −i, 2.5i, 0 */
function cx(z, d){
    d = d === undefined ? 3 : d;
    var a = tr(z[0], d), b = tr(Math.abs(z[1]), d), neg = z[1] < 0;
    if (b === '0') return a;
    var bi = (b === '1' ? '' : b) + 'i';
    if (a === '0') return (neg ? '−' : '') + bi;
    return a + (neg ? ' − ' : ' + ') + bi;
}
function near(v, d){ var m = Math.pow(10, d); return Math.abs(v - Math.round(v * m) / m) < 1e-9; }
/* "= 5", "= √13 ≈ 3.606" or "≈ 1.118": the length of z, exact when it can be */
function lenEq(z){
    var n2 = z[0] * z[0] + z[1] * z[1], r = Math.sqrt(n2);
    if (near(r, 3)) return '= ' + tr(r, 3);
    if (near(n2, 0)) return '= √' + Math.round(n2) + ' ≈ ' + fx(r, 3);
    return '≈ ' + fx(r, 3);
}
function ab3(v){ return near(v, 3) ? tr(v, 3) : 'about ' + fx(v, 3); }
function eq3(v){ return near(v, 3) ? '= ' + tr(v, 3) : '≈ ' + fx(v, 3); }
function degS(d){ return tr(d, 1) + '°'; }
function sq(v){ return (v < 0 ? '(' + tr(v, 1) + ')' : tr(v, 1)) + '²'; }
function par(v){ return v < 0 ? '(' + tr(v, 1) + ')' : tr(v, 1); }
var SUP = ['⁰', '¹', '²', '³', '⁴', '⁵', '⁶', '⁷', '⁸', '⁹'];
function sup(n){ return String(n).split('').map(function(ch){ return SUP[parseInt(ch, 10)]; }).join(''); }

/* ───────── a plane with the same unit on both axes: the complex plane ───────── */
function Plane(id, xr, yr, opt){
    opt = opt || {};
    var svg = byId(id); this.svg = svg; this.id = id;
    var bw = boxW(svg.parentNode); if (!(bw > 0)) bw = 640;
    this.small = bw < 430;
    var pad = opt.pad === undefined ? 12 : opt.pad, w = Math.max(240, Math.min(680, Math.floor(bw)));
    var u = Math.floor(Math.min(opt.maxU || 40, (w - 2 * pad) / (xr[1] - xr[0])) * 10) / 10;
    var h = Math.round(u * (yr[1] - yr[0]) + 2 * pad);
    w = Math.max(240, Math.min(w, Math.ceil(u * (xr[1] - xr[0]) + 2 * pad)));      /* no wider than the plane it shows */
    svg.setAttribute('width', w); svg.setAttribute('height', h); svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); clearEl(svg);
    this.w = w; this.h = h; this.u = u; this.x0 = xr[0]; this.x1 = xr[1]; this.y0 = yr[0]; this.y1 = yr[1];
    this.ox = Math.round(w / 2 - u * (xr[0] + xr[1]) / 2);      /* the pixel position of the number 0 */
    this.oy = Math.round(pad + u * yr[1]);
}
Plane.prototype.X = function(x){ return this.ox + this.u * x; };
Plane.prototype.Y = function(y){ return this.oy - this.u * y; };
Plane.prototype.add = function(tag, attrs, text){ var e = svgEl(tag, attrs, text); this.svg.appendChild(e); return e; };
Plane.prototype.seg = function(xa, ya, xb, yb, stroke, w, dash, role){
    var a = { x1: r1(this.X(xa)), y1: r1(this.Y(ya)), x2: r1(this.X(xb)), y2: r1(this.Y(yb)), stroke: stroke, 'stroke-width': w || 1, 'stroke-linecap': 'round' };
    if (dash) a['stroke-dasharray'] = dash; if (role) a['data-role'] = role; return this.add('line', a);
};
/* the grid, the two axes and their tick labels: 1, 2, 3 on the real axis and i, 2i, 3i on the imaginary axis */
Plane.prototype.axes = function(){
    var v, step = this.u < 17 ? 2 : 1;
    for (v = Math.ceil(this.x0); v <= this.x1; v++) if (v !== 0) this.seg(v, this.y0, v, this.y1, COL.grid, 1);
    for (v = Math.ceil(this.y0); v <= this.y1; v++) if (v !== 0) this.seg(this.x0, v, this.x1, v, COL.grid, 1);
    this.seg(this.x0, 0, this.x1, 0, COL.axis, 1.3, null, 'axis-re'); this.seg(0, this.y0, 0, this.y1, COL.axis, 1.3, null, 'axis-im');
    for (v = Math.ceil(this.x0 + 0.3); v <= this.x1 - 0.3; v++) if (v !== 0 && v % step === 0) this.add('text', { x: r1(this.X(v)), y: r1(this.Y(0) + 14), 'text-anchor': 'middle', 'class': 'tk tk-re' }, tr(v, 0));
    for (v = Math.ceil(this.y0 + 0.3); v <= this.y1 - 0.3; v++) if (v !== 0 && v % step === 0) this.add('text', { x: r1(this.X(0) - 5), y: r1(this.Y(v) + 4), 'text-anchor': 'end', 'class': 'tk tk-im' }, cx([0, v], 0));
};
/* a segment with an arrowhead at its end; nothing is drawn when it has no length */
Plane.prototype.arrow = function(xa, ya, xb, yb, stroke, w, role){
    var px = this.X(xb) - this.X(xa), py = this.Y(yb) - this.Y(ya), n = Math.sqrt(px * px + py * py);
    if (n < 1e-6) return null;
    var ux = px / n, uy = py / n, hl = Math.min(9, n * 0.45), hw = hl * 0.45, bx = this.X(xb) - ux * hl, by = this.Y(yb) - uy * hl;
    var g = this.add('g', role ? { 'data-role': role } : {});
    g.appendChild(svgEl('line', { x1: r1(this.X(xa)), y1: r1(this.Y(ya)), x2: r1(bx), y2: r1(by), stroke: stroke, 'stroke-width': w || 2, 'stroke-linecap': 'round' }));
    g.appendChild(svgEl('polygon', { points: [[this.X(xb), this.Y(yb)], [bx - uy * hw, by + ux * hw], [bx + uy * hw, by - ux * hw]].map(function(q){ return r1(q[0]) + ',' + r1(q[1]); }).join(' '), fill: stroke }));
    return g;
};
Plane.prototype.pts = function(list){ var me = this; return list.map(function(q){ return r1(me.X(q[0])) + ',' + r1(me.Y(q[1])); }).join(' '); };
Plane.prototype.poly = function(list, stroke, fill, w, role){ var a = { points: this.pts(list), fill: fill || 'none', stroke: stroke, 'stroke-width': w || 2, 'stroke-linejoin': 'round' }; if (role) a['data-role'] = role; return this.add('polygon', a); };
Plane.prototype.path = function(list, stroke, w, dash, role){ var a = { points: this.pts(list), fill: 'none', stroke: stroke, 'stroke-width': w || 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }; if (dash) a['stroke-dasharray'] = dash; if (role) a['data-role'] = role; return this.add('polyline', a); };
Plane.prototype.dot = function(x, y, rad, fill, role){ var a = { cx: r1(this.X(x)), cy: r1(this.Y(y)), r: rad || 4.5, fill: fill || COL.copper, stroke: 'white', 'stroke-width': 1.2 }; if (role) a['data-role'] = role; return this.add('circle', a); };
Plane.prototype.circle = function(rad, stroke, w, dash, role){ var a = { cx: r1(this.X(0)), cy: r1(this.Y(0)), r: r1(this.u * rad), fill: 'none', stroke: stroke, 'stroke-width': w || 1 }; if (dash) a['stroke-dasharray'] = dash; if (role) a['data-role'] = role; return this.add('circle', a); };
/* an arc about 0 from the angle a0 to the angle a1, in degrees, at the radius rad (in units of the plane) */
Plane.prototype.arc = function(rad, a0, a1, stroke, w, role){
    var list = [], n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 5));
    for (var k = 0; k <= n; k++) { var t = (a0 + (a1 - a0) * k / n) * Math.PI / 180; list.push([rad * Math.cos(t), rad * Math.sin(t)]); }
    return this.path(list, stroke, w || 1.6, null, role);
};
Plane.prototype.text = function(x, y, s, dx, dy, anchor, cls){ var a = { x: r1(this.X(x) + (dx || 0)), y: r1(this.Y(y) + (dy || 0)), 'text-anchor': anchor || 'middle' }; if (cls) a['class'] = cls; return this.add('text', a, s); };
/* a label next to the point z, on the side away from 0, kept inside the picture */
Plane.prototype.label = function(z, s, cls, away){
    var n = cAbs(z), d = away === undefined ? 11 : away, px, py, anchor, wd = s.length * (this.small ? 6 : 6.8);
    if (n < 1e-9) { px = this.X(0) + 8; py = this.Y(0) - 8; anchor = 'start'; }
    else { px = this.X(z[0]) + d * z[0] / n; py = this.Y(z[1]) - d * z[1] / n + 4; anchor = z[0] > 0.01 * n ? 'start' : z[0] < -0.01 * n ? 'end' : 'middle'; }
    if (anchor === 'start') px = Math.min(px, this.w - 3 - wd); else if (anchor === 'end') px = Math.max(px, 3 + wd); else px = Math.max(3 + wd / 2, Math.min(this.w - 3 - wd / 2, px));
    py = Math.max(12, Math.min(this.h - 5, py));
    var a = { x: r1(px), y: r1(py), 'text-anchor': anchor }; if (cls) a['class'] = cls; return this.add('text', a, s);
};

/* ───────── tab 1: the cubic formula for x^3 = px + q, and the number D under its square root ───────── */
var CB = [{ p: 6, q: 9 }, { p: 9, q: 28 }, { p: 15, q: 4 }];
var cb = { k: 0 };
function cbF(e, x){ return x * x * x - e.p * x - e.q; }
function cbD(e){ return e.q * e.q / 4 - e.p * e.p * e.p / 27; }
/* the real solutions between -6 and 6: a sign change on a grid of hundredths, then bisection */
function cbRoots(e){
    var out = [], j, a, b, m, k;
    for (j = -600; j < 600; j++) {
        a = j / 100; b = (j + 1) / 100;
        if (cbF(e, a) === 0) { out.push(a); continue; }
        if (cbF(e, a) * cbF(e, b) < 0) { for (k = 0; k < 60; k++) { m = (a + b) / 2; if (cbF(e, a) * cbF(e, m) <= 0) b = m; else a = m; } out.push((a + b) / 2); }
    }
    return out;
}
function cbSet(k){ cb.k = k; chipOn('cb-eqs', 'data-k', k); cbDraw(); }
function cbDraw(){
    var e = CB[cb.k], D = cbD(e), roots = cbRoots(e), h = e.q / 2, t = e.p / 3;
    var p = new Plot('cb-svg', 290, 240, [-5, 5], [-70, 70], { l: 44, r: 16, t: 14, b: 36 });
    p.yTicks([-60, -30, 0, 30, 60], function(v){ return tr(v, 0); }); p.xTicks(p.small ? [-4, -2, 0, 2, 4] : range(-5, 5), function(v){ return tr(v, 0); }); p.frame(); p.xLabel('x');
    p.curve(function(x){ return cbF(e, x); }, -5, 5, COL.green, 2.2).setAttribute('data-role', 'curve');
    roots.forEach(function(x, k){ p.dot(x, 0, 5, COL.copper).setAttribute('data-role', 'root'); p.text(x, 0, tr(x, 3), 0, k % 2 ? 22 : -10, 'middle', 'copper'); });
    var eqn = 'x³ = ' + e.p + 'x + ' + e.q, out = ['Equation <b>' + eqn + '</b>: p = ' + e.p + ' and q = ' + e.q + '.'];
    if (D >= 0) {
        var s = Math.sqrt(D), u = Math.cbrt(h + s), v = Math.cbrt(h - s), x = u + v;
        out.push('D = (q/2)² − (p/3)³ = ' + sq(h) + ' − ' + tr(t, 3) + '³ = ' + tr(h * h, 3) + ' − ' + tr(t * t * t, 3) + ' = <b>' + tr(D, 3) + '</b>, and √D = ' + tr(s, 3) + '.');
        out.push('x = ∛(' + tr(h, 3) + ' + ' + tr(s, 3) + ') + ∛(' + tr(h, 3) + ' − ' + tr(s, 3) + ') = ∛' + tr(h + s, 3) + ' + ∛' + tr(h - s, 3) + ' = ' + tr(u, 3) + ' + ' + tr(v, 3) + ' = <b class="g">' + tr(x, 3) + '</b>.');
        out.push('Check: ' + tr(x, 3) + '³ = ' + tr(x * x * x, 3) + ' and ' + e.p + ' · ' + tr(x, 3) + ' + ' + e.q + ' = ' + tr(e.p * x + e.q, 3) + '. The curve crosses the axis at x = ' + tr(x, 3) + '.');
    } else {
        var big = roots[roots.length - 1];
        out.push('D = (q/2)² − (p/3)³ = ' + sq(h) + ' − ' + tr(t, 3) + '³ = ' + tr(h * h, 3) + ' − ' + tr(t * t * t, 3) + ' = <b class="c">' + tr(D, 3) + '</b>.');
        out.push('The formula now asks for the square root of ' + tr(D, 3) + '. No real number has a negative square, so the formula cannot go on with real numbers.');
        out.push('The curve still crosses the axis. One crossing is x = ' + tr(big, 3) + ': ' + tr(big, 3) + '³ = ' + tr(big * big * big, 3) + ' and ' + e.p + ' · ' + tr(big, 3) + ' + ' + e.q + ' = ' + tr(e.p * big + e.q, 3) + '. The other two are at about ' + fx(roots[0], 3) + ' and ' + fx(roots[1], 3) + '.');
    }
    lines('cb-out', out);
}

/* ───────── tab 2: the powers of i around a ring ───────── */
function pwN(){ return parseInt(byId('pw-n').value, 10); }
function pwStep(d){ byId('pw-n').value = d === 0 ? 0 : Math.max(0, Math.min(40, pwN() + d)); pwDraw(); }
function pwDraw(){
    var n = pwN(), r = n % 4, q = (n - r) / 4, k; byId('pw-n-out').textContent = n;
    var p = new Plane('pw-svg', [-1.75, 1.75], [-1.55, 1.55], { maxU: 78 });
    var rad = 19 / p.u, gap = Math.asin(Math.min(1, (rad + 5 / p.u) / 2)) * 2 * 180 / Math.PI;
    for (k = 0; k < 4; k++) {
        var a0 = 90 * k + gap, a1 = 90 * (k + 1) - gap, t = a1 * Math.PI / 180, on = (n > 0 && (r + 3) % 4 === k), col = on ? COL.copper : COL.field;
        p.arc(1, a0, a1, col, on ? 2.4 : 1.6, on ? 'last-step' : null);
        var tx = p.X(Math.cos(t)), ty = p.Y(Math.sin(t)), ux = -Math.sin(t), uy = -Math.cos(t), hl = 8, hw = 4;        /* the arrowhead points along the ring, counterclockwise */
        p.add('polygon', { points: [[tx + ux * 2, ty + uy * 2], [tx - ux * hl - uy * hw, ty - uy * hl + ux * hw], [tx - ux * hl + uy * hw, ty - uy * hl - ux * hw]].map(function(c){ return r1(c[0]) + ',' + r1(c[1]); }).join(' '), fill: col });
    }
    for (k = 0; k < 4; k++) {
        var z = cPow(k), here = (k === r);
        p.add('circle', { cx: r1(p.X(z[0])), cy: r1(p.Y(z[1])), r: 19, fill: here ? COL.green : 'white', stroke: here ? COL.green : COL.gold, 'stroke-width': 2, 'data-role': here ? 'now' : 'place' });
        p.add('text', { x: r1(p.X(z[0])), y: r1(p.Y(z[1]) + 5), 'text-anchor': 'middle', 'class': 'lab', style: here ? 'fill:white;' : '' }, I_NAME[k]);
    }
    p.add('text', { x: r1(p.X(0)), y: r1(p.Y(0) - 3), 'text-anchor': 'middle', 'class': 'lab', style: 'font-size:17px;' }, 'i' + sup(n) + ' = ' + I_NAME[r]);
    p.add('text', { x: r1(p.X(0)), y: r1(p.Y(0) + 16), 'text-anchor': 'middle' }, 'n = ' + n);
    if (n === 0) lines('pw-out', ['n = 0: i⁰ = <b class="g">1</b>, the starting value.', 'Each press of "Multiply by i" moves one place along the ring.']);
    else lines('pw-out', [q === 0 ? 'n = ' + n + ': fewer than four factors, so nothing has repeated yet. i' + sup(n) + ' = <b class="g">' + I_NAME[r] + '</b>.'
        : 'n = ' + n + ' = 4 · ' + q + ' + ' + r + '. Every four factors of i multiply to 1, so i' + sup(n) + ' = i' + sup(r) + ' = <b class="g">' + I_NAME[r] + '</b>.',
        'The last step, from n = ' + (n - 1) + ' to n = ' + n + ': ' + par2(I_NAME[(n - 1) % 4]) + ' · i = ' + I_NAME[r] + '.']);
}
function par2(s){ return s.charAt(0) === '−' ? '(' + s + ')' : s; }

/* ───────── tab 3, figure 1: a complex number as a point, its distance from 0 and its conjugate ───────── */
var pt = { conj: false };
function ptConj(){ pt.conj = !pt.conj; var b = byId('pt-conj'); b.classList.toggle('on', pt.conj); b.textContent = pt.conj ? 'Hide the conjugate' : 'Show the conjugate'; byId('pt-leg-conj').style.display = pt.conj ? '' : 'none'; ptDraw(); }
function ptWhere(a, b){
    if (a === 0 && b === 0) return 'It is the point 0, where the two axes cross.';
    if (b === 0) return 'It is a real number, on the real axis, ' + Math.abs(a) + ' to the ' + (a > 0 ? 'right' : 'left') + ' of 0.';
    if (a === 0) return 'It is on the imaginary axis, ' + Math.abs(b) + (b > 0 ? ' above 0.' : ' below 0.');
    return 'It is ' + Math.abs(a) + ' to the ' + (a > 0 ? 'right' : 'left') + ' of 0 and ' + Math.abs(b) + (b > 0 ? ' up.' : ' down.');
}
function ptDraw(){
    var a = parseInt(byId('pt-a').value, 10), b = parseInt(byId('pt-b').value, 10), z = [a, b], zc = [a, -b];
    byId('pt-a-out').textContent = tr(a, 0); byId('pt-b-out').textContent = tr(b, 0);
    var p = new Plane('pt-svg', [-5.6, 5.6], [-5.6, 5.6], { maxU: 30 }); p.axes();
    p.text(p.x1, 0, 'real axis', -3, -6, 'end'); p.text(0, p.y1, 'imaginary axis', 6, 11, 'start');
    if (a !== 0 && b !== 0) { p.seg(0, 0, a, 0, COL.gold, 2.6, null, 'leg-a'); p.seg(a, 0, a, b, COL.gold, 1.8, '4 3', 'leg-b'); }
    if (pt.conj && b !== 0) { p.seg(a, b, a, -b, COL.field, 1.2, '2 3'); p.seg(0, 0, a, -b, COL.gold, 1.6, null, 'radius-conj'); }
    p.seg(0, 0, a, b, COL.copper, 2.2, null, 'radius');
    if (pt.conj) { p.dot(a, -b, 4.5, COL.gold, 'conj'); if (b !== 0) p.label(zc, cx(zc), 'gold'); }
    p.dot(a, b, 5, COL.copper, 'z'); p.label(z, cx(z), 'copper');
    var out = ['<b class="c">z = ' + cx(z) + '</b> is the point (' + tr(a, 0) + ', ' + tr(b, 0) + '). ' + ptWhere(a, b),
        'Distance from 0: |z| = √(' + sq(a) + ' + ' + sq(b) + ') ' + lenEq(z) + '.'];
    if (pt.conj) out.push(b === 0 ? 'Conjugate: ' + cx(zc) + ', the same number, since z is real.' : 'Conjugate: <b>' + cx(zc) + '</b>, the mirror image of z in the real axis, at the same distance from 0.');
    lines('pt-out', out);
}

/* ───────── tab 3, figure 2: adding w to every corner of a triangle ───────── */
var SF_TRI = [[-3, -2], [-1, -2], [-3, 1]];
function moveWords(c, d){
    var parts = [];
    if (c) parts.push(Math.abs(c) + ' to the ' + (c > 0 ? 'right' : 'left'));
    if (d) parts.push(Math.abs(d) + (d > 0 ? ' up' : ' down'));
    return parts.join(' and ');
}
function sfDraw(){
    var c = parseInt(byId('sf-c').value, 10), d = parseInt(byId('sf-d').value, 10), w = [c, d];
    byId('sf-c-out').textContent = tr(c, 0); byId('sf-d-out').textContent = tr(d, 0);
    var moved = SF_TRI.map(function(z){ return cAdd(z, w); });
    var p = new Plane('sf-svg', [-5.6, 3.6], [-4.6, 5.6], { maxU: 32 }); p.axes();
    p.poly(SF_TRI, COL.gold, COL.pale, 2, 'tri0');
    p.poly(moved, COL.green, 'rgba(33,68,43,0.10)', 2, 'tri1');
    SF_TRI.forEach(function(z, k){ p.arrow(z[0], z[1], moved[k][0], moved[k][1], COL.copper, 1.6, 'shift' + k); });
    if (c === 0 && d === 0) { lines('sf-out', ['w = <b class="c">0</b>: adding 0 leaves every point where it is.', 'The two triangles lie on top of each other.']); return; }
    lines('sf-out', ['w = <b class="c">' + cx(w) + '</b>: every point moves ' + moveWords(c, d) + '.',
        'Corners: ' + SF_TRI.map(function(z, k){ return cx(z) + ' → ' + cx(moved[k]); }).join('; ') + '.',
        'Each arrow has the length |w| ' + lenEq(w) + '. The green triangle has the same side lengths as the pale one, and it has not turned.']);
}

/* ───────── tab 4: multiply every point of a shape by i, by −1 or by −i ───────── */
var SHAPE = [[1, 0], [3, 0], [3, 1], [2, 1], [2, 3], [1, 3]], MARK = [3, 1];
var qt = { n: 0, last: 0 };
function qtMul(k){ if (k === 0) { qt.n = 0; qt.last = 0; } else { qt.n += k; qt.last = k; } qtDraw(); }
function qtDraw(){
    var m = cPow(qt.n), now = SHAPE.map(function(z){ return cMul(z, m); }), mk = cMul(MARK, m), before = cMul(MARK, cPow(qt.n - qt.last)), a0 = cDeg(MARK), turns = qt.n % 4;
    var p = new Plane('qt-svg', [-3.9, 3.9], [-3.9, 3.9], { maxU: 40 }); p.axes();
    p.circle(cAbs(MARK), COL.field, 1, '3 4', 'ring');
    p.poly(SHAPE, COL.gold, COL.pale, 2, 'shape0');
    p.poly(now, COL.green, 'rgba(33,68,43,0.10)', 2, 'shape1');
    p.seg(0, 0, MARK[0], MARK[1], COL.gold, 1.4, '4 3', 'radius0'); p.seg(0, 0, mk[0], mk[1], COL.copper, 1.8, null, 'radius1');
    if (turns) p.arc(0.8, a0, a0 + 90 * turns, COL.copper, 1.8, 'turn');
    p.dot(MARK[0], MARK[1], 4, COL.gold, 'mark0'); p.dot(mk[0], mk[1], 5, COL.copper, 'mark1'); p.label(mk, cx(mk), 'copper');
    if (qt.n === 0) { lines('qt-out', ['Start: the marked corner is at <b class="c">3 + i</b>. Its distance from 0 is √10 ≈ ' + fx(cAbs(MARK), 3) + '.', 'Press a button to multiply every point of the shape by the same number.']); return; }
    lines('qt-out', ['The last step multiplied every point by <b>' + I_NAME[qt.last] + '</b>. The marked corner went from ' + cx(before) + ' to <b class="c">' + cx(mk) + '</b>: a turn of ' + (90 * qt.last) + '° counterclockwise about 0.',
        'Its distance from 0 is still √10 ≈ ' + fx(cAbs(mk), 3) + '.',
        'Since the start: ' + qt.n + ' quarter ' + (qt.n === 1 ? 'turn' : 'turns') + ', ' + whole(90 * qt.n) + '° in all. ' + (turns === 0 ? 'That is a whole number of full turns, so the shape is back where it started.' : 'The green shape is the start shape times ' + I_NAME[turns] + '.')]);
}

/* ───────── tab 5, figure 1: a number from its length and its angle ───────── */
function poPoint(r, t){ var a = r * Math.cos(t * Math.PI / 180), b = r * Math.sin(t * Math.PI / 180); return [Math.abs(a) < 1e-12 ? 0 : a, Math.abs(b) < 1e-12 ? 0 : b]; }
function poDraw(){
    var r = parseFloat(byId('po-r').value), t = parseInt(byId('po-t').value, 10), z = poPoint(r, t);
    byId('po-r-out').textContent = tr(r, 1); byId('po-t-out').textContent = t + '°';
    var p = new Plane('po-svg', [-3.6, 3.6], [-3.6, 3.6], { maxU: 42 }); p.axes();
    p.circle(r, COL.field, 1.2, '4 3', 'ring');
    if (z[0] !== 0 && z[1] !== 0) { p.seg(0, 0, z[0], 0, COL.gold, 2.6, null, 'leg-a'); p.seg(z[0], 0, z[0], z[1], COL.gold, 1.8, '4 3', 'leg-b'); }
    p.seg(0, 0, z[0], z[1], COL.copper, 2.2, null, 'radius');
    var ar = Math.min(0.75, r * 0.55);
    if (t > 0) { p.arc(ar, 0, t, COL.green, 2, 'angle'); var mid = t / 2 * Math.PI / 180; p.text((ar + 0.42) * Math.cos(mid), (ar + 0.42) * Math.sin(mid), t + '°', 0, 4, 'middle', 'green'); }
    p.dot(z[0], z[1], 5, COL.copper, 'z'); p.label(z, cx(z, 3), 'copper');
    var exact = near(z[0], 3) && near(z[1], 3);
    lines('po-out', ['Length r = <b>' + tr(r, 1) + '</b> and angle θ = <b class="g">' + t + '°</b>.',
        'Real part: r cos θ = ' + tr(r, 1) + ' · cos ' + t + '° ' + eq3(z[0]) + '. Imaginary part: r sin θ = ' + tr(r, 1) + ' · sin ' + t + '° ' + eq3(z[1]) + '.',
        'The number: z = ' + tr(r, 1) + '(cos ' + t + '° + i sin ' + t + '°) ' + (exact ? '= ' : '≈ ') + '<b class="c">' + cx(z, 3) + '</b>.']);
}

/* ───────── tab 5, figure 2: multiply every point of the shape by w = c + di ───────── */
function muDraw(){
    var c = parseFloat(byId('mu-c').value), d = parseFloat(byId('mu-d').value), w = [c, d];
    byId('mu-c-out').textContent = tr(c, 1); byId('mu-d-out').textContent = tr(d, 1);
    var now = SHAPE.map(function(z){ return cMul(z, w); }), mk = cMul(MARK, w);
    var p = new Plane('mu-svg', [-5.4, 5.4], [-5.4, 5.4], { maxU: 30 }); p.axes();
    p.poly(SHAPE, COL.gold, COL.pale, 2, 'shape0');
    p.poly(now, COL.green, 'rgba(33,68,43,0.10)', 2, 'shape1');
    p.seg(0, 0, MARK[0], MARK[1], COL.gold, 1.4, '4 3', 'radius0'); p.seg(0, 0, mk[0], mk[1], COL.green, 1.4, '4 3', 'radius1');
    p.arrow(0, 0, c, d, COL.copper, 2.4, 'w');
    p.dot(MARK[0], MARK[1], 4, COL.gold, 'mark0'); p.dot(mk[0], mk[1], 5, COL.green, 'mark1');
    if (c === 0 && d === 0) { p.dot(0, 0, 4.5, COL.copper, 'w-dot'); lines('mu-out', ['w = <b class="c">0</b>: every product is 0, so the whole shape lands on the point 0.', 'The number 0 has length 0 and no angle.']); return; }
    p.label(w, 'w', 'copper', 13); p.label(mk, cx(mk, 2), 'green');
    var aw = cDeg(w), az = cDeg(MARK), total = az + aw;
    lines('mu-out', ['w = <b class="c">' + cx(w) + '</b> has length ' + lenEq(w).replace(/^[=≈] /, '') + ' and angle ' + degS(aw) + '.',
        'The marked corner went from 3 + i (length ' + fx(cAbs(MARK), 3) + ', angle ' + degS(az) + ') to <b class="g">' + cx(mk, 2) + '</b> (length ' + fx(cAbs(mk), 3) + ', angle ' + degS(cDeg(mk)) + ').',
        'Lengths: ' + fx(cAbs(MARK), 3) + ' × ' + tr(cAbs(w), 3) + ' ≈ ' + fx(cAbs(mk), 3) + '. Angles: ' + degS(az) + ' + ' + degS(aw) + ' ≈ ' + degS(total) + (total >= 360 ? ', the same direction as ' + degS(total - 360) : '') + '.']);
}

/* ───────── tab 5, figure 3: the product wz built as c steps of z and d steps of iz ───────── */
var ST_Z = [2, 1];
function stDraw(){
    var c = parseFloat(byId('st-c').value), d = parseFloat(byId('st-d').value), w = [c, d], z = ST_Z, iz = cMul([0, 1], z), cz = [c * z[0], c * z[1]], diz = [d * iz[0], d * iz[1]], wz = cMul(w, z), lz = cAbs(z);
    byId('st-c-out').textContent = tr(c, 1); byId('st-d-out').textContent = tr(d, 1);
    var p = new Plane('st-svg', [-4.1, 4.6], [-3.6, 5.1], { maxU: 40 }); p.axes();
    p.seg(0, 0, c, d, COL.gold, 1.2, '4 3', 'hyp0'); p.seg(0, 0, wz[0], wz[1], COL.green, 1.2, '4 3', 'hyp1');
    p.path([[0, 0], [c, 0], [c, d]], COL.gold, 3.2, null, 'path0');
    p.path([[0, 0], cz, wz], COL.green, 3.2, null, 'path1');
    p.arrow(0, 0, z[0], z[1], COL.copper, 2, 'z'); p.arrow(0, 0, iz[0], iz[1], COL.copper, 2, 'iz');
    p.text(z[0], z[1], 'z', 7, 15, 'start', 'copper'); p.text(iz[0], iz[1], 'iz', -7, -3, 'end', 'copper');
    p.dot(c, d, 4.5, COL.gold, 'w'); p.dot(wz[0], wz[1], 5, COL.green, 'wz');
    if (c !== 0 || d !== 0) { p.label(w, 'w', 'gold', 12); p.label(wz, 'wz', 'green', 12); }
    if (c === 0 && d === 0) { lines('st-out', ['w = <b>0</b> and z = <b class="c">2 + i</b>.', 'Both legs of the pale path have length 0, so the green path stays at 0. The product wz is <b class="g">0</b>.']); return; }
    lines('st-out', ['w = <b>' + cx(w) + '</b> and z = <b class="c">2 + i</b>, so iz = ' + cx(iz) + '.',
        'Green path: ' + tr(c, 1) + ' · z + ' + par(d) + ' · iz = (' + cx(cz) + ') + (' + cx(diz) + ') = <b class="g">' + cx(wz) + '</b>. That is the product wz.',
        'Legs of the pale triangle: ' + tr(Math.abs(c), 1) + ' and ' + tr(Math.abs(d), 1) + '. Legs of the green triangle: ' + ab3(Math.abs(c) * lz) + ' and ' + ab3(Math.abs(d) * lz) + '. Each green leg is |z| = √5 ≈ ' + fx(lz, 3) + ' times the pale one.',
        'From 0 to w: ' + ab3(cAbs(w)) + '. From 0 to wz: ' + ab3(cAbs(wz)) + ', which is √5 ≈ ' + fx(lz, 3) + ' times as long.']);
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

/* ───────── Plane Drill ───────── */
var DR_KEY = 'lcc-gr2-plane-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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

/* quick practice with new numbers: multiply a + bi by a power of i and give the real part of the product */
var QP_NAME = ['', 'i', 'i²', 'i³'];
var qp = { a: 0, b: 0, k: 0, right: 0, total: 0, done: false, tried: false };
function qpAns(a, b, k){ return cMul([a, b], cPow(k))[0]; }
function qpWhy(a, b, k){
    var z = cMul([a, b], cPow(k));
    return (k === 1 ? 'Multiplying by i' : QP_NAME[k] + ' = ' + I_NAME[k] + ', and multiplying by ' + I_NAME[k]) + ' turns every point through ' + (90 * k) + '° counterclockwise about 0. '
        + par2(I_NAME[k]) + ' · (' + cx([a, b]) + ') = ' + cx(z) + ', so the real part is ' + tr(z[0], 0) + '.';
}
function qpNew(){
    var a, b, k; do { a = randInt(-6, 6); b = randInt(-6, 6); k = randInt(1, 3); } while (a === 0 || b === 0 || (a === qp.a && b === qp.b && k === qp.k));
    qp.a = a; qp.b = b; qp.k = k; qp.done = false; qp.tried = false;
    byId('qp-q').innerHTML = 'Multiply <b>' + cx([a, b]) + '</b> by <b>' + QP_NAME[k] + '</b>. What is the real part of the product?';
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    if (qp.done) return;
    var v = parseNum(byId('qp-x').value), fb = byId('qp-fb');
    if (v === null) { fb.innerHTML = '<span class="v no">Enter a number.</span> For example 3 or -2.'; fb.classList.add('show'); return; }
    var ok = Math.abs(v - qpAns(qp.a, qp.b, qp.k)) <= 0.0005;
    if (!qp.tried) { qp.total++; if (ok) qp.right++; qp.tried = true; }
    if (ok) { qp.done = true; fb.innerHTML = '<span class="v ok">Correct.</span> ' + qpWhy(qp.a, qp.b, qp.k); }
    else fb.innerHTML = '<span class="v no">Not quite.</span> ' + (qp.k === 1 ? 'Distribute i over both parts' : 'First write ' + QP_NAME[qp.k] + ' as one of 1, i, −1, −i. Then distribute it over both parts') + ', and replace i² by −1. The real part is the part without i.';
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
var MC_KEY = 'lcc-gr2-rotation-checklist'; var mcState = {};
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
var TAB_DRAW = { t1: [cbDraw], t2: [pwDraw], t3: [ptDraw, sfDraw], t4: [qtDraw], t5: [poDraw, muDraw, stDraw] };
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
window.__gr2 = { parseNum: parseNum, sep: sep, fx: fx, tr: tr, cMul: cMul, cAdd: cAdd, cAbs: cAbs, cDeg: cDeg, cPow: cPow, cx: cx, lenEq: lenEq, cbF: cbF, cbD: cbD, cbRoots: cbRoots, poPoint: poPoint, moveWords: moveWords, qpAns: qpAns, qpWhy: qpWhy, CB: CB, SHAPE: SHAPE, MARK: MARK, SF_TRI: SF_TRI, ST_Z: ST_Z, cb: cb, pt: pt, qt: qt, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    function slide(id, v){ byId(id).value = v; }
    [0, 1, 2].forEach(function(k){ cbSet(k); r['cb' + k] = txt('cb-out'); }); cbSet(0);
    [0, 1, 2, 3, 4, 5, 10, 23, 37, 40].forEach(function(n){ slide('pw-n', n); pwDraw(); r['pw' + n] = txt('pw-out') + ' | ' + byId('pw-svg').textContent; });
    slide('pw-n', 39); pwStep(1); r.pwUp = txt('pw-out'); pwStep(1); r.pwTop = txt('pw-out'); pwStep(-1); r.pwDown = txt('pw-out'); pwStep(0); r.pwReset = txt('pw-out'); pwStep(-1); r.pwFloor = txt('pw-out');
    [[3, 2], [-4, 3], [0, 1], [0, 0], [5, 0], [-2, 0], [0, -3], [1, 1], [-5, -5], [3, -4]].forEach(function(a){ slide('pt-a', a[0]); slide('pt-b', a[1]); ptDraw(); r['pt' + a.join('_')] = txt('pt-out'); });
    ptConj(); [[3, 2], [5, 0], [0, -3]].forEach(function(a){ slide('pt-a', a[0]); slide('pt-b', a[1]); ptDraw(); r['ptc' + a.join('_')] = txt('pt-out') + ' | ' + byId('pt-conj').textContent; }); ptConj(); slide('pt-a', 3); slide('pt-b', 2); ptDraw();
    [[3, 2], [2, 1], [0, 0], [-2, -2], [4, 4], [0, 3], [-1, 0], [4, -2]].forEach(function(a){ slide('sf-c', a[0]); slide('sf-d', a[1]); sfDraw(); r['sf' + a.join('_')] = txt('sf-out'); }); slide('sf-c', 3); slide('sf-d', 2); sfDraw();
    qtMul(0); r.qt0 = txt('qt-out'); [1, 1, 1, 1, 2, 3, 2, 2].forEach(function(k, j){ qtMul(k); r['qt' + j + '_' + k] = txt('qt-out'); }); qtMul(0);
    [[2, 60], [2, 90], [1, 0], [3, 180], [0.5, 270], [2.5, 45], [1.5, 135], [3, 345], [2, 210], [1, 300]].forEach(function(a){ slide('po-r', a[0]); slide('po-t', a[1]); poDraw(); r['po' + a.join('_')] = txt('po-out'); }); slide('po-r', 2); slide('po-t', 60); poDraw();
    [[1, 0], [1, 1], [0, 1], [-1, 0], [0.5, 0], [0, 0], [-1, -1], [-0.5, 0.5], [1, -0.5], [0, -1], [0.5, 0.5]].forEach(function(a){ slide('mu-c', a[0]); slide('mu-d', a[1]); muDraw(); r['mu' + a.join('_')] = txt('mu-out'); }); slide('mu-c', 1); slide('mu-d', 0); muDraw();
    [[1.5, 1], [1, 0], [0, 1], [-1, -1], [0, 0], [1.5, 1.5], [-1, 1.5], [0.5, -0.5]].forEach(function(a){ slide('st-c', a[0]); slide('st-d', a[1]); stDraw(); r['st' + a.join('_')] = txt('st-out'); }); slide('st-c', 1.5); slide('st-d', 1); stDraw();
    r.qpWhy = [qpWhy(3, 2, 1), qpWhy(3, 2, 2), qpWhy(3, 2, 3), qpWhy(-4, 5, 1), qpWhy(-1, -6, 3), qpWhy(2, -1, 2)].join(' || ');
    r.cx = [[3, 2], [-1, 3], [0, -1], [0, 1], [2.5, 0], [0, 0], [0, 2.5], [-0.5, -0.5], [1, -1], [1e-13, -1e-13]].map(function(z){ return cx(z); }).join(' | ');
    r.parse = ['2.25', '1,349.86', '.5', '-3', '−0.6931', '72.9%', '$901.73', '9/4', '1/0', 'abc', '', '2..5', '1e3', ' 14 '].map(function(s){ return String(parseNum(s)); }).join(' | ');
    return r; };
