/* ───────── Growth to Rotation 3 widgets: nine figures, question boxes, drill, proof builder, checklist ───────── */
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
function lines(id, arr){ byId(id).innerHTML = arr.map(function(s){ return '<span class="line">' + s + '</span>'; }).join(''); }

/* ───────── drawing: one SVG unit is one CSS pixel; a figure is drawn again when its tab opens or the window changes ───────── */
var SVGNS = 'http://www.w3.org/2000/svg';
var COL = { green: '#21442B', gold: '#DDA25E', copper: '#BC6C26', grid: '#ECE8DF', axis: '#8C8C8C', field: '#B9B4A8', text: '#4A4A4A', pale: '#FCEFD8' };
function svgEl(tag, attrs, text){ var e = document.createElementNS(SVGNS, tag); for (var k in attrs) { if (attrs.hasOwnProperty(k)) e.setAttribute(k, attrs[k]); } if (text !== undefined) e.textContent = text; return e; }
function clearEl(el){ while (el.firstChild) el.removeChild(el.firstChild); }
function boxW(el){ if (!el) return 0; var cs = window.getComputedStyle(el); return el.clientWidth - parseFloat(cs.paddingLeft || 0) - parseFloat(cs.paddingRight || 0); }
function figW(svg, h){ var w = boxW(svg.parentNode); if (!(w > 0)) w = 640; w = Math.max(240, Math.min(680, Math.floor(w))); svg.setAttribute('width', w); svg.setAttribute('height', h); svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); return w; }
function r1(v){ return Math.round(v * 10) / 10; }

/* ───────── complex numbers for the figures: the pair [a, b] stands for a + bi ───────── */
function cMul(z, w){ return [z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]]; }
function cAdd(z, w){ return [z[0] + w[0], z[1] + w[1]]; }
function cAbs(z){ return Math.sqrt(z[0] * z[0] + z[1] * z[1]); }
/* a + bi as text with at most d decimals: 3 + 2i, −1 + 3i, −i, 2.5i, 0 */
function cx(z, d){
    d = d === undefined ? 3 : d;
    var a = tr(z[0], d), b = tr(Math.abs(z[1]), d), neg = z[1] < 0;
    if (b === '0') return a;
    var bi = (b === '1' ? '' : b) + 'i';
    if (a === '0') return (neg ? '−' : '') + bi;
    return a + (neg ? ' − ' : ' + ') + bi;
}
/* v has at most d decimals. A value that is not 0 and rounds to 0 does not count: it is written with ≈ */
function near(v, d){ var m = Math.pow(10, d), q = Math.round(v * m); return Math.abs(v - q / m) < 1e-9 && !(q === 0 && v !== 0); }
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

/* ───────── angles in radians, and a few more tools for complex numbers ───────── */
function gcd(a, b){ return b ? gcd(b, a % b) : Math.abs(a); }
/* the fraction j/d of π as text: 0, π, π/3, 5π/12, 2π */
function piFrac(j, d){
    if (j === 0) return '0';
    var g = gcd(Math.abs(j), d), a = Math.abs(j) / g, b = d / g;
    return (j < 0 ? '−' : '') + (a === 1 ? '' : a) + 'π' + (b === 1 ? '' : '/' + b);
}
/* the point of the unit circle at the angle t, in radians, with exact zeros where the cosine or the sine is 0 */
function turn(t){ var c = Math.cos(t), s = Math.sin(t); return [Math.abs(c) < 1e-12 ? 0 : c, Math.abs(s) < 1e-12 ? 0 : s]; }
function cScale(z, k){ return [z[0] * k, z[1] * k]; }
function cSub(z, w){ return [z[0] - w[0], z[1] - w[1]]; }
/* a + bi with d decimals in both parts: 0.540 + 0.841i. A part that is exactly 0 is left out: 2.441, −0.167i */
function cxf(z, d){
    if (z[1] === 0) return fx(z[0], d);
    var b = fx(Math.abs(z[1]), d), neg = z[1] < 0 && parseFloat(b) !== 0;
    if (z[0] === 0) return (neg ? '−' : '') + b + 'i';
    return fx(z[0], d) + (neg ? ' − ' : ' + ') + b + 'i';
}
/* "= 0.75 + i" when both parts have at most d decimals, otherwise "≈ 0.629 + 0.938i" */
function cxEq(z, d){ return near(z[0], d) && near(z[1], d) ? '= ' + cx(z, d) : '≈ ' + cxf(z, d); }
function eqN(v, d){ return near(v, d) ? '= ' + tr(v, d) : '≈ ' + fx(v, d); }
function ring(p, z, rad, role){ return p.add('circle', { cx: r1(p.X(z[0])), cy: r1(p.Y(z[1])), r: rad, fill: 'none', stroke: COL.gold, 'stroke-width': 2.2, 'data-role': role }); }

/* ───────── tab 1: the arc, the height and the tangent segment of one angle ───────── */
function arDraw(){
    var t = parseFloat(byId('ar-t').value), s = Math.sin(t), c = Math.cos(t), tn = Math.tan(t), k;
    byId('ar-t-out').textContent = tr(t, 2);
    var p = new Plane('ar-svg', [-0.3, 1.55], [-0.3, 2.15], { maxU: 150 });
    var sector = [[0, 0]], n = Math.max(2, Math.ceil(t / 0.05));
    for (k = 0; k <= n; k++) sector.push([Math.cos(t * k / n), Math.sin(t * k / n)]);
    p.poly([[0, 0], [1, 0], [1, tn]], 'none', '#FCEFD8', 1, 'big');             /* three regions, each inside the next */
    p.poly(sector, 'none', '#E7F0E2', 1, 'sector');
    p.poly([[0, 0], [1, 0], [c, s]], 'none', '#D0E2C8', 1, 'small');
    p.axes();
    p.arc(1, -14, 104, COL.field, 1.2, 'circle');
    p.seg(0, 0, 1, tn, COL.axis, 1.2, null, 'ray');
    p.seg(1, 0, c, s, COL.axis, 1, '3 3', 'chord');
    p.seg(c, s, c, 0, COL.copper, 2.8, null, 'height');
    p.seg(1, 0, 1, tn, COL.gold, 2.8, null, 'tangent');
    p.arc(1, 0, t * 180 / Math.PI, COL.green, 3.2, 'arc');
    p.dot(c, s, 4.5, COL.copper, 'P'); p.dot(1, tn, 4.5, COL.gold, 'Q');
    p.text(c, s / 2, 'sin θ', -6, 4, 'end', 'copper');
    var inside = t >= 0.75;                                   /* room for the arc's label between the height and the arc */
    p.text(1, tn * (inside ? 0.5 : 0.85), 'tan θ', 8, 4, 'start', 'gold');
    if (t >= 0.25) p.text(Math.cos(t / 2), Math.sin(t / 2), 'θ', inside ? -9 * Math.cos(t / 2) : 9 * Math.cos(t / 2) + 1, (inside ? 9 : -9) * Math.sin(t / 2) + 4, inside ? 'end' : 'start', 'green');
    p.text(c, s, 'T(θ)', -7, -7, 'end', 'copper');
    lines('ar-out', ['Angle θ = <b class="g">' + tr(t, 2) + '</b> radians, which is ' + fx(t * 180 / Math.PI, 1) + '°.',
        'Height sin θ ≈ <b class="c">' + fx(s, 4) + '</b>. Arc θ = <b class="g">' + tr(t, 2) + '</b>. Tangent segment tan θ ≈ <b>' + fx(tn, 4) + '</b>.',
        'Areas: small triangle ½ sin θ ≈ ' + fx(s / 2, 4) + ', sector θ/2 = ' + tr(t / 2, 3) + ', large triangle ½ tan θ ≈ ' + fx(tn / 2, 4) + '.',
        'Quotients: sin θ / θ ≈ ' + fx(s / t, 4) + ' and tan θ / θ ≈ ' + fx(tn / t, 4) + '.']);
}

/* ───────── tab 2: the average velocity of the turning point over a step h ───────── */
var VL_H = [1, 0.5, 0.25, 0.1, 0.05, 0.01];
var vl = { lim: false };
function vlLim(){ vl.lim = !vl.lim; var b = byId('vl-lim'); b.classList.toggle('on', vl.lim); b.textContent = vl.lim ? 'Hide the arrow i · T(θ)' : 'Show the arrow i · T(θ)'; vlDraw(); }
function vlAvg(t, h){ return cScale(cSub(turn(t + h), turn(t)), 1 / h); }
function vlDraw(){
    var t = parseFloat(byId('vl-t').value), h = VL_H[parseInt(byId('vl-h').value, 10)], z = turn(t), w = turn(t + h), d = cSub(w, z), v = vlAvg(t, h), iz = cMul([0, 1], z);
    byId('vl-t-out').textContent = tr(t, 1); byId('vl-h-out').textContent = tr(h, 2);
    var p = new Plane('vl-svg', [-1.8, 1.8], [-1.8, 1.8], { maxU: 110 }); p.axes();
    p.circle(1, COL.field, 1.4, null, 'circle');
    p.seg(0, 0, z[0], z[1], COL.axis, 1.2, null, 'radius');
    p.seg(z[0], z[1], w[0], w[1], COL.gold, 1.4, '3 3', 'chord');
    if (vl.lim) p.arrow(z[0], z[1], z[0] + iz[0], z[1] + iz[1], COL.copper, 2, 'lim');
    p.arrow(z[0], z[1], z[0] + v[0], z[1] + v[1], COL.green, 2.8, 'avg');
    p.dot(w[0], w[1], 4.5, COL.gold, 'next'); p.dot(z[0], z[1], 5, COL.copper, 'z');
    var out = ['Position: T(θ) = T(' + tr(t, 1) + ') ' + cxEq(z, 3).replace(/^([=≈] )/, '$1<b class="c">') + '</b>. Step: h = <b>' + tr(h, 2) + '</b>.',
        'Change of position: T(θ + h) − T(θ) ≈ ' + cxf(d, 4) + '.',
        'Average velocity: (T(θ + h) − T(θ)) / h ≈ <b class="g">' + cxf(v, 3) + '</b>, an arrow of the length ' + fx(cAbs(v), 4) + '.'];
    if (vl.lim) out.push('The arrow i · T(θ) ' + cxEq(iz, 3).replace(/^([=≈] )/, '$1<b class="c">') + '</b> has the length 1. The average velocity differs from it by ' + fx(cAbs(cSub(v, iz)), 4) + '.');
    lines('vl-out', out);
}

/* ───────── tab 3, figure 1: the rule f′ = kf followed in n steps from the value 1 up to the input 1 ───────── */
var EM_K = [[1, 0], [0, 1], [-1, 0], [0, -1]], EM_KN = ['1', 'i', '−1', '−i'], EM_N = [1, 2, 4, 8, 16, 32, 64];
var em = { k: 0 };
function emK(k){ em.k = k; for (var j = 0; j < 4; j++) { var b = byId('em-k' + j); b.classList.toggle('on', j === k); b.setAttribute('aria-pressed', j === k ? 'true' : 'false'); } emDraw(); }
function emFactor(k, n){ return cAdd([1, 0], cScale(EM_K[k], 1 / n)); }
function emPath(k, n){ var m = emFactor(k, n), z = [1, 0], out = [z]; for (var j = 0; j < n; j++) { z = cMul(z, m); out.push(z); } return out; }
/* where the end point goes as n grows: e, T(1), 1/e or T(−1) */
function emGoal(k){ return k === 0 ? [Math.E, 0] : k === 2 ? [1 / Math.E, 0] : turn(k === 1 ? 1 : -1); }
function emDraw(){
    var n = EM_N[parseInt(byId('em-n').value, 10)], k = em.k, path = emPath(k, n), end = path[n], m = emFactor(k, n), goal = emGoal(k);
    byId('em-n-out').textContent = n;
    var p = new Plane('em-svg', [-1.3, 3.1], [-1.4, 1.4], { maxU: 140 }); p.axes();
    p.circle(1, COL.field, 1.2, '4 3', 'circle');
    ring(p, goal, 7, 'goal');
    p.path(path, COL.green, 2.4, null, 'path');
    if (n <= 16) path.forEach(function(q, j){ if (j > 0 && j < n) p.dot(q[0], q[1], 3, COL.green, 'step'); });
    p.dot(1, 0, 4, COL.green, 'start'); p.dot(end[0], end[1], 5, COL.copper, 'end');
    var goalName = ['e', 'T(1)', '1/e', 'T(−1)'][k];
    p.text(goal[0], goal[1], goalName, k === 0 || k === 2 ? 0 : 12, k === 0 || k === 2 ? -13 : (k === 1 ? -6 : 14), k === 0 || k === 2 ? 'middle' : 'start', 'gold');
    var mS = cx(m, 6), mP = /[ −]/.test(mS) ? '(' + mS + ')' : mS;
    lines('em-out', ['Rule f′ = kf with k = <b>' + EM_KN[k] + '</b>, followed in <b>' + n + '</b> ' + (n === 1 ? 'step' : 'steps') + ' of the length ' + tr(1 / n, 6) + '.',
        'Each step multiplies the value by 1 + k/n = ' + mS + '.',
        'End point: ' + mP + sup(n) + ' ' + cxEq(end, 3).replace(/^([=≈] )/, '$1<b class="c">') + '</b>, with the length ' + fx(cAbs(end), 4) + '.',
        'As n grows, the end point approaches the gold ring: ' + (k === 0 ? 'e ≈ ' + fx(Math.E, 3) : k === 2 ? '1/e ≈ ' + fx(1 / Math.E, 3) : goalName + ' ≈ ' + cxf(goal, 3) + ', a point of the unit circle') + '.']);
}

/* ───────── tab 3, figure 2: the n factors 1 + iθ/n multiplied one at a time ───────── */
var CP_N = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024];
function cpPath(t, n){ var m = [1, t / n], z = [1, 0], out = [z]; for (var j = 0; j < n; j++) { z = cMul(z, m); out.push(z); } return out; }
function cpDraw(){
    var t = parseFloat(byId('cp-t').value), n = CP_N[parseInt(byId('cp-n').value, 10)], path = cpPath(t, n), end = path[n], goal = turn(t), rho = Math.sqrt(1 + t * t / (n * n)), al = Math.atan(t / n);
    byId('cp-t-out').textContent = tr(t, 1); byId('cp-n-out').textContent = whole(n);
    var lim = 2.4, p = new Plane('cp-svg', [-lim, lim], [-lim, lim], { maxU: 90 }); p.axes();
    p.circle(1, COL.field, 1.4, null, 'circle');
    p.path(path, COL.green, n > 64 ? 1.8 : 2.2, null, 'path');
    if (n <= 32) path.forEach(function(q, j){ if (j > 0 && j < n) p.dot(q[0], q[1], 2.6, COL.green, 'step'); });
    p.dot(goal[0], goal[1], 5.5, COL.gold, 'goal'); p.dot(1, 0, 3.5, COL.green, 'start'); p.dot(end[0], end[1], 4.5, COL.copper, 'end');
    var outside = Math.abs(end[0]) > lim || Math.abs(end[1]) > lim;
    lines('cp-out', ['Input θ = <b>' + tr(t, 1) + '</b> in <b>' + whole(n) + '</b> ' + (n === 1 ? 'step' : 'steps') + '. Each step multiplies the value by 1 + iθ/n ' + (near(t / n, 6) ? '= ' : '≈ ') + cx([1, t / n], 6) + '.',
        'One factor has the length ' + fx(rho, 5) + (fx(rho, 5) === '1.00000' ? ' (a little more than 1)' : '') + ' and the angle ' + fx(al, 5) + '. The product has the length ' + fx(Math.pow(rho, n), 4) + ' and the angle ' + fx(n * al, 4) + '.',
        'End of the path: <b class="c">' + cxf(end, 3) + '</b>.' + (outside ? ' It lies outside the picture.' : ''),
        'Gold point: T(θ) = cos ' + tr(t, 1) + ' + i sin ' + tr(t, 1) + ' ≈ <b>' + cxf(goal, 3) + '</b>. Distance between the two: ' + fx(cAbs(cSub(end, goal)), 4) + '.']);
}

/* ───────── tab 4, figure 1: the two descriptions of the exponential, read with k = i ───────── */
var ef = { n: 1000 };
function efMore(){ ef.n = ef.n === 1000 ? 100000 : 1000; var b = byId('ef-more'); b.classList.toggle('on', ef.n !== 1000); b.textContent = ef.n === 1000 ? 'Use 100,000 steps' : 'Use 1000 steps'; efDraw(); }
/* the product of n factors 1 + iθ/n, from its length and its angle */
function efB(t, n){ var len = Math.pow(1 + t * t / (n * n), n / 2), ang = n * Math.atan(t / n); return [len * Math.cos(ang), len * Math.sin(ang)]; }
function efDraw(){
    var j = parseInt(byId('ef-t').value, 10), t = j * Math.PI / 12, A = turn(t), B = efB(t, ef.n);
    byId('ef-t-out').textContent = piFrac(j, 12);
    var p = new Plane('ef-svg', [-1.6, 1.6], [-1.6, 1.6], { maxU: 120 }); p.axes();
    p.circle(1, COL.field, 1.4, null, 'circle');
    if (j > 0) p.arc(1, 0, j * 15, COL.green, 3.2, 'arc');
    p.seg(0, 0, A[0], A[1], COL.axis, 1.2, null, 'radius');
    ring(p, B, 8.5, 'B'); p.dot(A[0], A[1], 5, COL.green, 'A');
    p.label(A, 'θ = ' + piFrac(j, 12), 'green', 17);
    lines('ef-out', ['Input θ = <b>' + piFrac(j, 12) + '</b>' + (j ? ' ≈ ' + fx(t, 4) : '') + '.',
        'Description A, the rule f′ = i f from the value 1: <b class="g">' + cx(A, 4) + '</b>.',
        'Description B, the product of ' + whole(ef.n) + ' factors 1 + iθ/' + whole(ef.n) + ': <b class="c">' + cxf(B, 4) + '</b>.',
        'Distance between the two answers: ' + fx(cAbs(cSub(A, B)), 5) + '.']);
}

/* ───────── tab 4, figure 2: the terms (iθ)^k / k! added one at a time ───────── */
function seTerms(t, N){ var out = [], z = [1, 0]; for (var k = 0; k < N; k++) { out.push(z); z = cScale(cMul(z, [0, t]), 1 / (k + 1)); } return out; }
function seSum(t, N){ return seTerms(t, N).reduce(cAdd, [0, 0]); }
function seName(k){ return k === 0 ? '1' : k === 1 ? 'iθ' : '(iθ)' + sup(k) + '/' + k + '!'; }
function seDraw(){
    var t = parseFloat(byId('se-t').value), N = parseInt(byId('se-n').value, 10), terms = seTerms(t, N), sum = [0, 0], goal = turn(t), k;
    byId('se-t-out').textContent = tr(t, 1); byId('se-n-out').textContent = N;
    var p = new Plane('se-svg', [-1.5, 1.7], [-0.45, 2.35], { maxU: 140 }); p.axes();
    p.circle(1, COL.field, 1.2, '4 3', 'circle');
    for (k = 0; k < N; k++) { var nx = cAdd(sum, terms[k]); p.arrow(sum[0], sum[1], nx[0], nx[1], k === N - 1 ? COL.copper : COL.green, 2.2, k === N - 1 ? 'last' : 'term'); sum = nx; }
    p.dot(goal[0], goal[1], 5.5, COL.gold, 'goal'); p.dot(sum[0], sum[1], 3.5, COL.copper, 'end');
    lines('se-out', ['Input θ = <b>' + tr(t, 1) + '</b>, the first <b>' + N + '</b> ' + (N === 1 ? 'term' : 'terms') + ' of 1 + iθ + (iθ)²/2! + (iθ)³/3! + …',
        'Last term added: ' + (N === 1 ? '1' : seName(N - 1) + ' ' + cxEq(terms[N - 1], 5)) + '.',
        'Sum of the first ' + N + (N === 1 ? ' term' : ' terms') + ' ' + cxEq(sum, 4).replace(/^([=≈] )/, '$1<b class="c">') + '</b>.',
        'Gold point: cos θ + i sin θ ≈ <b>' + cxf(goal, 4) + '</b>. Distance between the two: ' + fx(cAbs(cSub(sum, goal)), 5) + '.']);
}

/* ───────── tab 5, figure 1: the powers of z = r·e^(iθ) ───────── */
function dmPow(r, j, k){ var len = Math.pow(r, k), z = turn(k * j * Math.PI / 12); return [len * z[0], len * z[1]]; }
function dmDraw(){
    var r = parseFloat(byId('dm-r').value), j = parseInt(byId('dm-t').value, 10), n = parseInt(byId('dm-n').value, 10), k, pts = [[1, 0]];
    byId('dm-r-out').textContent = tr(r, 2); byId('dm-t-out').textContent = piFrac(j, 12); byId('dm-n-out').textContent = n;
    for (k = 1; k <= n; k++) pts.push(dmPow(r, j, k));
    var p = new Plane('dm-svg', [-3.3, 3.3], [-3.3, 3.3], { maxU: 62 }); p.axes();
    p.circle(1, COL.field, 1.4, null, 'circle');
    p.path(pts, COL.green, 1.6, '4 3', 'path');
    for (k = 1; k < n; k++) p.dot(pts[k][0], pts[k][1], 3.5, COL.green, 'power');
    p.seg(0, 0, pts[n][0], pts[n][1], COL.copper, 1.6, null, 'radius');
    p.dot(pts[n][0], pts[n][1], 5, COL.copper, 'last');
    if (n > 1) p.label(pts[1], 'z', 'green');
    p.label(pts[n], n === 1 ? 'z' : 'z' + sup(n), 'copper');
    var e = n === 1 ? '' : sup(n), full = n * j >= 24, red = (n * j) % 24;
    lines('dm-out', ['z = r·e<sup>iθ</sup> with r = <b>' + tr(r, 2) + '</b> and θ = <b class="g">' + piFrac(j, 12) + '</b>: z ' + cxEq(pts[1], 3) + '.',
        'z' + e + ' has the length r' + e + ' ' + eqN(Math.pow(r, n), 4) + ' and the angle ' + n + ' · ' + piFrac(j, 12) + ' = ' + piFrac(n * j, 12) + (full ? ', the same direction as the angle ' + piFrac(red, 12) : '') + '.',
        'z' + e + ' ' + cxEq(pts[n], 3).replace(/^([=≈] )/, '$1<b class="c">') + '</b>.']);
}

/* ───────── tab 5, figure 2: the path of e^(kt) for the rate constant k = a + bi ───────── */
function spF(a, b, t){ var len = Math.exp(a * t), z = turn(b * t); return [len * z[0], len * z[1]]; }
function spShape(a, b){
    if (a === 0 && b === 0) return 'the point stays at 1, because k = 0';
    if (b === 0) return a > 0 ? 'growth along the real axis, the function e<sup>at</sup> of Sheet 1' : 'decay along the real axis toward 0';
    var way = b > 0 ? 'counterclockwise' : 'clockwise';
    if (a === 0) return 'the unit circle, ' + way;
    return 'a spiral that winds ' + (a > 0 ? 'outward' : 'inward') + ', ' + way;
}
function spDraw(){
    var a = parseFloat(byId('sp-a').value), b = parseFloat(byId('sp-b').value), t = parseFloat(byId('sp-t').value), k = [a, b], f = spF(a, b, t), v = cMul(k, f), pts = [], n = Math.max(1, Math.round(t / 0.05)), j;
    byId('sp-a-out').textContent = tr(a, 2); byId('sp-b-out').textContent = tr(b, 1); byId('sp-t-out').textContent = tr(t, 1);
    for (j = 0; j <= n; j++) pts.push(spF(a, b, t * j / n));
    var p = new Plane('sp-svg', [-5.2, 5.2], [-5.2, 5.2], { maxU: 40 }); p.axes();
    p.circle(1, COL.field, 1.2, '4 3', 'circle');
    if (t > 0) p.path(pts, COL.green, 2.2, null, 'path');
    p.arrow(f[0], f[1], f[0] + v[0] / 2, f[1] + v[1] / 2, COL.gold, 2.2, 'vel');
    p.dot(1, 0, 3.5, COL.green, 'start'); p.dot(f[0], f[1], 5, COL.copper, 'f');
    lines('sp-out', ['Rate constant k = <b>' + cx(k, 2) + '</b>, time t = <b>' + tr(t, 1) + '</b>. Exponent: kt = ' + cx(cScale(k, t), 3) + '.',
        'Length: e<sup>at</sup> = e<sup>' + tr(a * t, 3) + '</sup> ' + eqN(Math.exp(a * t), 3) + '. Angle: bt = <b class="g">' + tr(b * t, 3) + '</b> radians.',
        'Position: f(t) = e<sup>kt</sup> ' + cxEq(f, 3).replace(/^([=≈] )/, '$1<b class="c">') + '</b>.',
        'Velocity: k · f(t) ' + cxEq(v, 3) + ', an arrow of the length ' + fx(cAbs(v), 3) + '. The figure draws it at half scale.',
        'Path: ' + spShape(a, b) + '.']);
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

/* ───────── Circle Drill ───────── */
var DR_KEY = 'lcc-gr3-circle-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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

/* quick practice with new numbers: the real part of r·e^(iθ) for an angle that is a multiple of π/2 or of π/3 */
var QP_ANG = [{ s: 'iπ/2', f: 'π/2', c: 0, cs: '0' }, { s: 'iπ', f: 'π', c: -1, cs: '−1' }, { s: '3πi/2', f: '3π/2', c: 0, cs: '0' },
    { s: 'iπ/3', f: 'π/3', c: 0.5, cs: '1/2' }, { s: '2πi/3', f: '2π/3', c: -0.5, cs: '−1/2' }, { s: '4πi/3', f: '4π/3', c: -0.5, cs: '−1/2' }, { s: '5πi/3', f: '5π/3', c: 0.5, cs: '1/2' }];
var qp = { r: 0, j: -1, right: 0, total: 0, done: false, tried: false };
function par2(s){ return s.charAt(0) === '−' ? '(' + s + ')' : s; }
function qpAns(r, j){ return QP_ANG[j].c === 0 ? 0 : r * QP_ANG[j].c; }
function qpName(r, j){ return (r === 1 ? '' : r) + 'e<sup>' + QP_ANG[j].s + '</sup>'; }
function qpWhy(r, j){
    var a = QP_ANG[j];
    return 'e<sup>iθ</sup> = cos θ + i sin θ, and cos ' + a.f + ' = ' + a.cs + '. The real part is ' + r + ' · ' + par2(a.cs) + ' = ' + tr(qpAns(r, j), 1) + '.';
}
function qpNew(){
    var r, j; do { r = randInt(1, 6); j = randInt(0, QP_ANG.length - 1); } while (r === qp.r && j === qp.j);
    qp.r = r; qp.j = j; qp.done = false; qp.tried = false;
    byId('qp-q').innerHTML = 'What is the real part of <b>' + qpName(r, j) + '</b>?';
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    if (qp.done) return;
    var v = parseNum(byId('qp-x').value), fb = byId('qp-fb');
    if (v === null) { fb.innerHTML = '<span class="v no">Enter a number.</span> For example 3, -2 or 3/2.'; fb.classList.add('show'); return; }
    var ok = Math.abs(v - qpAns(qp.r, qp.j)) <= 0.0005;
    if (!qp.tried) { qp.total++; if (ok) qp.right++; qp.tried = true; }
    if (ok) { qp.done = true; fb.innerHTML = '<span class="v ok">Correct.</span> ' + qpWhy(qp.r, qp.j); }
    else fb.innerHTML = '<span class="v no">Not quite.</span> Find the point of the unit circle at the angle ' + QP_ANG[qp.j].f + ' first. Its real part is the cosine of the angle. Then multiply by the length ' + qp.r + '.';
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
var MC_KEY = 'lcc-gr3-euler-checklist'; var mcState = {};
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
var TAB_DRAW = { t1: [arDraw], t2: [vlDraw], t3: [emDraw, cpDraw], t4: [efDraw, seDraw], t5: [dmDraw, spDraw] };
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
window.__gr3 = { parseNum: parseNum, sep: sep, fx: fx, tr: tr, cMul: cMul, cAdd: cAdd, cSub: cSub, cScale: cScale, cAbs: cAbs, cx: cx, cxf: cxf, cxEq: cxEq, eqN: eqN, piFrac: piFrac, turn: turn,
    vlAvg: vlAvg, emFactor: emFactor, emPath: emPath, emGoal: emGoal, cpPath: cpPath, efB: efB, seTerms: seTerms, seSum: seSum, dmPow: dmPow, spF: spF, spShape: spShape, qpAns: qpAns, qpWhy: qpWhy, qpName: qpName,
    VL_H: VL_H, EM_K: EM_K, EM_N: EM_N, CP_N: CP_N, QP_ANG: QP_ANG, vl: vl, em: em, ef: ef, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    function slide(id, v){ byId(id).value = v; }
    [0.05, 0.1, 0.5, 0.8, 1, 1.05, 1.1].forEach(function(t){ slide('ar-t', t); arDraw(); r['ar' + t] = txt('ar-out'); }); slide('ar-t', 0.8); arDraw();
    [[0, 0], [0, 5], [0.8, 1], [0.8, 3], [1.6, 2], [3.1, 4], [4.7, 5], [6.2, 0]].forEach(function(a){ slide('vl-t', a[0]); slide('vl-h', a[1]); vlDraw(); r['vl' + a.join('_')] = txt('vl-out'); });
    vlLim(); [[0, 5], [0.8, 1], [3.1, 4]].forEach(function(a){ slide('vl-t', a[0]); slide('vl-h', a[1]); vlDraw(); r['vll' + a.join('_')] = txt('vl-out') + ' | ' + byId('vl-lim').textContent; }); vlLim(); slide('vl-t', 0.8); slide('vl-h', 1); vlDraw();
    [0, 1, 2, 3].forEach(function(k){ [0, 1, 2, 4, 6].forEach(function(j){ slide('em-n', j); emK(k); r['em' + k + '_' + j] = txt('em-out'); }); }); slide('em-n', 2); emK(0);
    [[1, 0], [1, 1], [1, 2], [1, 6], [1, 10], [3.1, 2], [3.1, 10], [6.3, 0], [6.3, 10], [0.1, 3]].forEach(function(a){ slide('cp-t', a[0]); slide('cp-n', a[1]); cpDraw(); r['cp' + a.join('_')] = txt('cp-out'); }); slide('cp-t', 1); slide('cp-n', 2); cpDraw();
    [0, 1, 4, 6, 12, 18, 23, 24].forEach(function(j){ slide('ef-t', j); efDraw(); r['ef' + j] = txt('ef-out') + ' | ' + byId('ef-t-out').textContent; });
    efMore(); [6, 12, 24].forEach(function(j){ slide('ef-t', j); efDraw(); r['efm' + j] = txt('ef-out') + ' | ' + byId('ef-more').textContent; }); efMore(); slide('ef-t', 4); efDraw();
    [[1, 1], [1, 2], [1, 4], [1, 5], [1, 12], [2, 3], [2, 12], [0.1, 6], [0.5, 8]].forEach(function(a){ slide('se-t', a[0]); slide('se-n', a[1]); seDraw(); r['se' + a.join('_')] = txt('se-out'); }); slide('se-t', 1); slide('se-n', 4); seDraw();
    [[1, 2, 1], [1, 2, 3], [1, 2, 6], [1, 2, 12], [1.1, 2, 12], [0.9, 3, 8], [1, 6, 4], [1, 12, 5], [1.05, 1, 2], [1, 5, 7]].forEach(function(a){ slide('dm-r', a[0]); slide('dm-t', a[1]); slide('dm-n', a[2]); dmDraw(); r['dm' + a.join('_')] = txt('dm-out') + ' | ' + byId('dm-t-out').textContent; }); slide('dm-r', 1); slide('dm-t', 2); slide('dm-n', 3); dmDraw();
    [[0.1, 1, 3.1], [0, 1, 3.1], [0.1, 0, 2], [-0.1, 0, 2], [0, 0, 5], [-0.25, 2, 6.3], [0.25, -2, 6.3], [0.1, 1, 0], [0, -1.5, 1], [0.05, 0.5, 4]].forEach(function(a){ slide('sp-a', a[0]); slide('sp-b', a[1]); slide('sp-t', a[2]); spDraw(); r['sp' + a.join('_')] = txt('sp-out'); }); slide('sp-a', 0.1); slide('sp-b', 1); slide('sp-t', 3.1); spDraw();
    r.qpWhy = QP_ANG.map(function(_, j){ return qpWhy(j + 1 > 6 ? 6 : j + 1, j) + ' ## ' + qpName(j + 1 > 6 ? 6 : j + 1, j) + ' ## ' + qpAns(j + 1 > 6 ? 6 : j + 1, j); }).join(' || ');
    r.piFrac = [[0, 12], [1, 12], [2, 12], [3, 12], [4, 12], [6, 12], [8, 12], [12, 12], [18, 12], [24, 12], [30, 12], [-6, 12], [5, 12]].map(function(a){ return piFrac(a[0], a[1]); }).join(' | ');
    r.cx = [[3, 2], [-1, 3], [0, -1], [0, 1], [2.5, 0], [0, 0], [0, 2.5], [-0.5, -0.5], [1, -1], [1e-13, -1e-13]].map(function(z){ return cx(z); }).join(' | ');
    r.cxf = [[0.5403, 0.8415], [-1, 0], [0, -1], [0.75, 1], [1e-13, -1e-13], [-0.00004, 0.5]].map(function(z){ return cxf(z, 3) + ' ; ' + cxEq(z, 3); }).join(' | ');
    r.parse = ['2.25', '1,349.86', '.5', '-3', '−0.6931', '72.9%', '$901.73', '9/4', '1/0', 'abc', '', '2..5', '1e3', ' 14 '].map(function(s){ return String(parseNum(s)); }).join(' | ');
    return r; };
