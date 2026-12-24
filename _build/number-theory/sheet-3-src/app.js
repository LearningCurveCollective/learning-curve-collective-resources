
/* ───────── Sheet 3 widgets: combination explorer, down-and-back-up stepper, extended table, solution explorer, drill, proof builder, checklist ───────── */
var NS = 'http://www.w3.org/2000/svg';
function svgEl(tag, attrs, text){ var e = document.createElementNS(NS, tag); for (var k in attrs) { if (Object.prototype.hasOwnProperty.call(attrs, k)) e.setAttribute(k, attrs[k]); } if (text !== undefined) e.textContent = text; return e; }
function clearEl(e){ while (e.firstChild) e.removeChild(e.firstChild); }
function byId(id){ return document.getElementById(id); }
/* Figures are drawn at one SVG unit per screen pixel, so labels stay readable on a phone.
   A hidden tab has no width yet: fall back to the full width, and redraw when the tab opens. */
function boxW(svg){ return Math.round(svg.getBoundingClientRect().width); }
function readInt(id, lo, hi, dflt){ var v = parseInt(byId(id).value, 10); if (isNaN(v)) v = dflt; return Math.max(lo, Math.min(hi, v)); }
function typeset(el){ try { if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise(el ? [el] : undefined).catch(function(){}); } catch (e) {} }
function parseWhole(s){ s = String(s).replace(/−/g, '-').replace(/[\s,]+/g, ''); if (!/^[+-]?\d+$/.test(s)) return null; return parseInt(s, 10); }
function plural(n, one, many){ return n === 1 ? one : many; }
function randInt(lo, hi){ return lo + Math.floor(Math.random() * (hi - lo + 1)); }
/* a number with a real minus sign; prod(a, x) writes a(x); sum2(p, q) writes "p + q" or "p − q" */
function nn(v){ return v < 0 ? '−' + (-v) : String(v); }
function prod(a, x){ return a + '(' + nn(x) + ')'; }
function sum2(p, q){ return nn(p) + (q < 0 ? ' − ' + (-q) : ' + ' + q); }
function nw(s){ return '<span class="nw">' + s + '</span>'; }

/* ───────── number helpers (whole numbers far below 2^53) ───────── */
function gcd(a, b){ a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a; }
/* every line of Euclid's algorithm for a and b, as [dividend, divisor, quotient, remainder]; needs b > 0 */
function euclidLines(a, b){ var L = []; for (;;) { var q = Math.floor(a / b), r = a - q * b; L.push([a, b, q, r]); if (r === 0) break; a = b; b = r; } return L; }
/* the extended Euclidean table: rows [k, r, q, x, y], with a*x + b*y = r in every row. The quotient in row k divides
   r of row k-1 by r of row k; row 0 and the last row (r = 0) have none (null). Needs b > 0. */
function extTable(a, b){
    var rows = [[0, a, null, 1, 0], [1, b, null, 0, 1]];
    while (rows[rows.length - 1][1] !== 0) {
        var p = rows[rows.length - 2], c = rows[rows.length - 1], q = Math.floor(p[1] / c[1]);
        c[2] = q;
        rows.push([c[0] + 1, p[1] - q * c[1], null, p[3] - q * c[3], p[4] - q * c[4]]);
    }
    return rows;
}
/* Bézout coefficients from the row above the remainder 0 */
function bezout(a, b){ var rows = extTable(a, b), w = rows[rows.length - 2]; return { g: w[1], x: w[3], y: w[4] }; }

/* ───────── tab 1: combination explorer ───────── */
var CB_LO = -12, CB_HI = 47, cbMsg = '';
/* integers x, y with a*x + b*y = c whose larger coefficient is as small as possible; null when gcd(a, b) does not divide c */
function cbSolve(a, b, c){
    var g = gcd(a, b); if (c % g !== 0) return null;
    var B = bezout(a, b), k = c / g, X = B.x * k, Y = B.y * k, sx = b / g, sy = a / g;
    var t0 = Math.round((Y * sy - X * sx) / (sx * sx + sy * sy)), best = null;
    for (var t = t0 - 4; t <= t0 + 4; t++) {
        var x = X + sx * t, y = Y - sy * t, m = Math.max(Math.abs(x), Math.abs(y)), s = Math.abs(x) + Math.abs(y);
        if (best === null || m < best[2] || (m === best[2] && s < best[3])) best = [x, y, m, s];
    }
    return [best[0], best[1]];
}
function cbSet(a, b){ byId('cb-a').value = a; byId('cb-b').value = b; var s = cbSolve(a, b, gcd(a, b)); byId('cb-x').value = s[0]; byId('cb-y').value = s[1]; cbDraw(); }
function cbTarget(n){
    var a = readInt('cb-a', 1, 40, 6), b = readInt('cb-b', 1, 40, 15), g = gcd(a, b), s = cbSolve(a, b, n);
    if (!s) cbMsg = '<span class="no">You cannot reach ' + nn(n) + '.</span> Every combination of ' + a + ' and ' + b + ' is a multiple of ' + g + ' (Theorem 1), and ' + nn(n) + ' is not.';
    else if (Math.abs(s[0]) > 30 || Math.abs(s[1]) > 30) cbMsg = '<span class="ok">You can reach ' + nn(n) + ':</span> ' + nw(prod(a, s[0]) + ' + ' + prod(b, s[1]) + ' = ' + nn(n)) + '. These values of x and y are past the ends of the sliders, so the sliders have not moved.';
    else { byId('cb-x').value = s[0]; byId('cb-y').value = s[1]; cbMsg = '<span class="ok">You can reach ' + nn(n) + '.</span> The sliders moved to x = ' + nn(s[0]) + ' and y = ' + nn(s[1]) + ', one pair that reaches it.'; }
    cbDraw(true);
}
function cbDraw(keep){
    if (!keep) cbMsg = '';
    var a = readInt('cb-a', 1, 40, 6), b = readInt('cb-b', 1, 40, 15), x = readInt('cb-x', -30, 30, 0), y = readInt('cb-y', -30, 30, 0), g = gcd(a, b), v = a * x + b * y;
    byId('cb-xv').textContent = nn(x); byId('cb-yv').textContent = nn(y);
    var html = '';
    for (var n = CB_LO; n <= CB_HI; n++) html += '<button class="cb-cell' + (n % g === 0 ? ' reach' : '') + (n === v ? ' cur' : '') + '" onclick="cbTarget(' + n + ')" aria-label="Target ' + n + '">' + nn(n) + '</button>';
    byId('cb-grid').innerHTML = html;
    var out = '<span class="big">' + nw(prod(a, x) + ' + ' + prod(b, y) + ' = ' + nn(v)) + '</span><br>'
        + 'The two products are ' + nn(a * x) + ' and ' + nn(b * y) + ', and they add to ' + nn(v) + '.';
    if (v === g) out += ' <span class="ok">You have reached the GCD of ' + a + ' and ' + b + '.</span> Of all the positive numbers you can reach, it is the smallest.';
    else if (v < CB_LO || v > CB_HI) out += ' This value is outside the grid, which shows the numbers from ' + nn(CB_LO) + ' to ' + CB_HI + '.';
    out += '<br><span class="muted">gcd(' + a + ', ' + b + ') = ' + g + ', so ' + (g === 1 ? a + ' and ' + b + ' are coprime: they share no factor larger than 1. Their combinations reach every integer.' : a + ' and ' + b + ' are both multiples of ' + g + '. Every combination of them is a multiple of ' + g + ' too, which is why only the multiples of ' + g + ' are green.') + '</span>';
    if (cbMsg) out += '<br>' + cbMsg;
    byId('cb-out').innerHTML = out;
}

/* ───────── tab 2: down Euclid's algorithm, then back up ───────── */
var lad = { a: 252, b: 105, L: [], co: [], step: 0 };
function ladSet(a, b){ byId('lad-a').value = a; byId('lad-b').value = b; ladReset(); }
function ladReset(){
    lad.a = readInt('lad-a', 1, 999, 252); lad.b = readInt('lad-b', 1, 999, 105); lad.L = euclidLines(lad.a, lad.b); lad.step = 0;
    /* co[i] = [x, y] with A*x + B*y = g for the pair (A, B) of line i. The last pair has (0, 1); going up, (x, y) = (v, u - q*v). */
    var m = lad.L.length; lad.co = []; lad.co[m - 1] = [0, 1];
    for (var i = m - 2; i >= 0; i--) { var u = lad.co[i + 1][0], v = lad.co[i + 1][1]; lad.co[i] = [v, u - lad.L[i][2] * v]; }
    ladDraw();
}
/* parts of a step up: a sentence, then equations split at the equals sign so that the signs line up down the page */
function ladSay(t){ return '<div class="ll">' + t + '</div>'; }
function ladEq(lhs, rhs){ return '<span class="lh">' + lhs + '</span><span class="lf">' + rhs + '</span>'; }
function ladBold(s){ return '<b class="hl">' + s + '</b>'; }      /* the number that is swapped out */
function ladSoft(s){ return '<span class="hl">' + s + '</span>'; } /* what is swapped in */
function ladNext(){ if (lad.step < 2 * lad.L.length) { lad.step++; ladDraw(); } }
function ladAll(){ lad.step = 2 * lad.L.length; ladDraw(); }
function ladDraw(){
    var m = lad.L.length, s = lad.step, g = lad.L[m - 1][1];
    var filled = Math.max(0, s - m);                 // how many pairs, counted from the bottom, have their combination
    var rows = '<tr><th>pair</th><th>its division line</th><th class="fold">the GCD as a combination of the pair</th></tr>';
    for (var i = 0; i < Math.min(s, m); i++) {
        var ln = lad.L[i], has = (i >= m - filled), cur = (s <= m ? i === s - 1 : i === m - filled);
        rows += '<tr' + (cur ? ' class="cur"' : '') + '><td>' + nw('(' + ln[0] + ', ' + ln[1] + ')') + '</td><td>' + nw(ln[0] + ' = ' + ln[2] + ' · ' + ln[1] + ' + ' + ln[3]) + '</td><td class="fold' + (has ? ' same' : '') + '">'
            + (has ? nw(g + ' = ' + prod(ln[0], lad.co[i][0]) + ' + ' + prod(ln[1], lad.co[i][1])) : '<span class="muted">' + (s <= m ? 'filled in on the way up' : 'not yet') + '</span>') + '</td></tr>';
    }
    if (!s) rows += '<tr><td colspan="3" style="color:#7A7A7A;">No lines yet.</td></tr>';
    byId('lad-table').innerHTML = rows;
    byId('lad-next').disabled = (s === 2 * m); byId('lad-next').style.opacity = (s === 2 * m) ? 0.5 : 1;
    var out;
    if (!s) out = '<span class="big">Write gcd(' + lad.a + ', ' + lad.b + ') as ' + lad.a + 'x + ' + lad.b + 'y</span><br>Choose Next step. The first steps go down Euclid\'s algorithm.';
    else if (s <= m) {
        var L = lad.L[s - 1], A = L[0], B = L[1], q = L[2], r = L[3];
        out = '<span class="big">Down, line ' + s + ': ' + nw(A + ' = ' + q + ' · ' + B + ' + ' + r) + '</span><br>';
        if (r > 0) out += (q === 0 ? 'The first number is smaller, so this line only swaps the pair. ' : '') + 'The pair (' + A + ', ' + B + ') is replaced by the smaller pair (' + B + ', ' + r + '). By Euclid\'s step the GCD stays the same.';
        else out += 'The remainder is 0, so the algorithm stops: gcd(' + lad.a + ', ' + lad.b + ') = ' + g + '. This pair is the bottom of the ladder.<br><span class="muted">Next comes the base case: write ' + g + ' as a combination of the pair (' + A + ', ' + B + ').</span>';
    } else {
        var i2 = 2 * m - s, P = lad.L[i2], x = lad.co[i2][0], y = lad.co[i2][1];   // the pair that has just been filled in
        if (i2 === m - 1) {
            out = '<span class="big">Base case: ' + nw(g + ' = ' + prod(P[0], 0) + ' + ' + prod(P[1], 1)) + '</span><br>The pair (' + P[0] + ', ' + P[1] + ') takes one line, so ' + P[1] + ' divides ' + P[0] + ' and the GCD is ' + P[1] + ' itself. The coefficients 0 and 1 work.';
        } else {
            /* the pair below is (B, r) with g = B*u + r*v; line i2 + 1 says r = A - q*B; so g = A*v + B*(u - q*v) */
            var u = lad.co[i2 + 1][0], v = lad.co[i2 + 1][1], q2 = P[2], r2 = P[3], pv = (v < 0 ? '(' + nn(v) + ')' : v), w = q2 * v, sol = P[0] + ' − ' + q2 + ' · ' + P[1];
            out = '<span class="big">Up to line ' + (i2 + 1) + ': ' + nw(g + ' = ' + prod(P[0], x) + ' + ' + prod(P[1], y)) + '</span>';
            if (q2 === 0) out += '<br>Line ' + (i2 + 1) + ' only swapped the pair, so there is nothing to substitute. The pair below gave ' + nw(g + ' = ' + prod(P[1], u) + ' + ' + prod(r2, v)) + '. Write the same two terms in the other order.';
            else out += '<div class="lad-sub">'
                + ladSay('Start from the pair below, (' + P[1] + ', ' + r2 + '):')
                + ladEq(g, nw('= ' + prod(P[1], u)) + ' ' + nw('+ ' + ladBold(r2) + '(' + nn(v) + ')'))
                + ladSay('Solve line ' + (i2 + 1) + ' for its remainder:')
                + ladEq(ladBold(r2), nw('= ' + sol))
                + ladSay('Swap the bold ' + r2 + ' for ' + nw(sol) + ', then multiply out and collect the ' + P[1] + 's:')
                + ladEq(g, nw('= ' + prod(P[1], u)) + ' ' + nw('+ ' + ladSoft('(' + sol + ')') + '(' + nn(v) + ')'))
                + ladEq('', nw('= ' + prod(P[1], u)) + ' ' + nw('+ ' + prod(P[0], v)) + ' ' + nw('− ' + P[1] + '(' + q2 + ' · ' + pv + ')'))
                + ladEq('', nw('= ' + prod(P[0], v)) + ' ' + nw('+ ' + P[1] + '(' + nn(u) + (w < 0 ? ' + ' + (-w) : ' − ' + w) + ')'))
                + ladEq('', nw('= ' + prod(P[0], x)) + ' ' + nw('+ ' + prod(P[1], y)))
                + '</div>';
        }
        if (i2 === 0) out += '<div class="lad-done"><span class="ok">' + nw(prod(lad.a, x) + ' + ' + prod(lad.b, y) + ' = ' + g) + '</span>. Check: ' + nw(sum2(lad.a * x, lad.b * y) + ' = ' + g) + '.'
            + '<br><span class="muted">The induction in Proof 1 is this climb, written for any number of lines.</span></div>';
    }
    byId('lad-out').innerHTML = out;
}

/* ───────── tab 3: the extended Euclidean table, one row at a time ───────── */
var xt = { a: 240, b: 46, rows: [], shown: 2 };
function xtSet(a, b){ byId('xt-a').value = a; byId('xt-b').value = b; xtReset(); }
function xtReset(){ xt.a = readInt('xt-a', 1, 9999, 240); xt.b = readInt('xt-b', 1, 9999, 46); xt.rows = extTable(xt.a, xt.b); xt.shown = 2; xtDraw(); }
function xtNext(){ if (xt.shown < xt.rows.length) { xt.shown++; xtDraw(); } }
function xtAll(){ xt.shown = xt.rows.length; xtDraw(); }
function xtDraw(){
    var n = xt.shown, total = xt.rows.length, done = (n === total), a = xt.a, b = xt.b;
    var h = '<tr><th><i>k</i></th><th><i>q<sub>k</sub></i></th><th><i>r<sub>k</sub></i></th><th><i>x<sub>k</sub></i></th><th><i>y<sub>k</sub></i></th><th class="chk">check: <i>a x<sub>k</sub></i> + <i>b y<sub>k</sub></i></th></tr>';
    for (var i = 0; i < n; i++) {
        var w = xt.rows[i], cls = (done && i === total - 2) ? 'ans' : (w[1] === 0 ? 'zero' : (i === n - 1 && n > 2 ? 'cur' : ''));
        h += '<tr' + (cls ? ' class="' + cls + '"' : '') + '><td>' + w[0] + '</td><td>' + (w[2] !== null && i < n - 1 ? w[2] : '') + '</td><td>' + w[1] + '</td><td>' + nn(w[3]) + '</td><td>' + nn(w[4]) + '</td><td class="chk">' + nw(prod(a, w[3]) + ' + ' + prod(b, w[4]) + ' = ' + w[1]) + '</td></tr>';
    }
    byId('xt-table').innerHTML = h;
    byId('xt-next').disabled = done; byId('xt-next').style.opacity = done ? 0.5 : 1;
    var out;
    if (n === 2) out = '<span class="big">Rows 0 and 1 are the starting rows</span><br>Row 0 says ' + nw(prod(a, 1) + ' + ' + prod(b, 0) + ' = ' + a) + '. Row 1 says ' + nw(prod(a, 0) + ' + ' + prod(b, 1) + ' = ' + b) + '. Choose Next row.';
    else {
        var p = xt.rows[n - 3], c = xt.rows[n - 2], w2 = xt.rows[n - 1], q = c[2];
        function par(v){ return v < 0 ? '(' + nn(v) + ')' : String(v); }
        out = '<span class="big">Row ' + w2[0] + ': quotient ' + q + '</span><br>'
            + 'Divide: ' + nw(p[1] + ' = ' + q + ' · ' + c[1] + ' + ' + w2[1]) + ', so the quotient in row ' + c[0] + ' is ' + q + '. Row ' + w2[0] + ' is row ' + p[0] + ' minus ' + q + ' times row ' + c[0] + ':<br>'
            + 'r: ' + nw(p[1] + ' − ' + q + ' · ' + c[1] + ' = ' + w2[1]) + ', &nbsp; x: ' + nw(nn(p[3]) + ' − ' + q + ' · ' + par(c[3]) + ' = ' + nn(w2[3])) + ', &nbsp; y: ' + nw(nn(p[4]) + ' − ' + q + ' · ' + par(c[4]) + ' = ' + nn(w2[4])) + '.';
        if (q === 0) out += '<br><span class="muted">The first number is smaller than the second, so the first quotient is 0 and this row repeats row 0. From here the table runs as usual.</span>';
        if (w2[1] === 0) {
            var g = c[1];
            out += '<br>The remainder is 0, so the table stops. The answer is in row ' + c[0] + ': <span class="ok">' + nw(prod(a, c[3]) + ' + ' + prod(b, c[4]) + ' = ' + g) + '</span>, and ' + nw('gcd(' + a + ', ' + b + ') = ' + g) + '.'
                + '<br><span class="muted">Check: ' + nw(sum2(a * c[3], b * c[4]) + ' = ' + g) + '. The last row holds ' + nw(b + ' ÷ ' + g + ' = ' + (b / g)) + ' and ' + nw(a + ' ÷ ' + g + ' = ' + (a / g)) + ', apart from signs.</span>';
        } else out += '<br><span class="muted">Check the new row: ' + nw(prod(a, w2[3]) + ' + ' + prod(b, w2[4]) + ' = ' + w2[1]) + '.</span>';
    }
    byId('xt-out').innerHTML = out;
}

/* ───────── tab 4: solution explorer for ax + by = c ───────── */
var SE_HX = 12, SE_HY = 8;
function seSet(a, b, c){ byId('se-a').value = a; byId('se-b').value = b; byId('se-c').value = c; seDraw(true); }
/* the integer solution of a*x + b*y = c that is nearest the origin; null when gcd(a, b) does not divide c */
function seBase(a, b, c){
    var g = gcd(a, b); if (c % g !== 0) return null;
    var B = bezout(a, b), k = c / g, X = B.x * k, Y = B.y * k, sx = b / g, sy = a / g;
    var t0 = Math.round((Y * sy - X * sx) / (sx * sx + sy * sy)), best = null;
    for (var t = t0 - 2; t <= t0 + 2; t++) { var x = X + sx * t, y = Y - sy * t, d = x * x + y * y; if (best === null || d < best[2] || (d === best[2] && x > best[0])) best = [x, y, d]; }
    return [best[0], best[1]];
}
function seState(){
    var a = readInt('se-a', 1, 300, 6), b = readInt('se-b', 1, 300, 15), c = readInt('se-c', -999, 999, 9), t = readInt('se-t', -8, 8, 0), g = gcd(a, b), base = seBase(a, b, c);
    var S = { a: a, b: b, c: c, t: t, g: g, ok: !!base, sx: b / g, sy: a / g };
    if (base) { S.X = base[0]; S.Y = base[1]; S.x = S.X + S.sx * t; S.y = S.Y - S.sy * t; S.cx = S.X; S.cy = S.Y; }
    else { var n2 = a * a + b * b; S.cx = Math.round(a * c / n2); S.cy = Math.round(b * c / n2); }
    return S;
}
/* the slope of a*x + b*y = c as text: -a/b, and the same in lowest terms when that reads differently */
function seSlope(S){
    function fr(n, d){ return d === 1 ? String(n) : n + '/' + d; }
    var raw = '−' + fr(S.a, S.b), low = '−' + fr(S.sy, S.sx);
    return raw === low ? raw : raw + ' = ' + low;
}
function seFig(S){
    var svg = byId('se-svg'); clearEl(svg);
    var W = boxW(svg); W = W ? Math.max(280, Math.min(560, W)) : 560;
    var u = Math.min(20, (W - 48) / (2 * SE_HX)), pw = 2 * SE_HX * u, ph = 2 * SE_HY * u, ox = (W - pw) / 2 + 10, oy = 12, H = Math.round(ph + oy + 30);
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var x0 = S.cx - SE_HX, y1 = S.cy + SE_HY;
    function px(x){ return ox + (x - x0) * u; }
    function py(y){ return oy + (y1 - y) * u; }
    svg.appendChild(svgEl('rect', { x: (ox - u / 2).toFixed(1), y: (oy - u / 2).toFixed(1), width: (pw + u).toFixed(1), height: (ph + u).toFixed(1), fill: 'white', stroke: '#E2E2E2', 'stroke-width': 1 }));
    var x, y;
    /* the axes, when they pass through the picture */
    if (x0 <= 0 && 0 <= x0 + 2 * SE_HX) svg.appendChild(svgEl('line', { x1: px(0).toFixed(1), y1: (oy - u / 2).toFixed(1), x2: px(0).toFixed(1), y2: (oy + ph + u / 2).toFixed(1), stroke: '#B9B1A2', 'stroke-width': 1.2 }));
    if (y1 - 2 * SE_HY <= 0 && 0 <= y1) svg.appendChild(svgEl('line', { x1: (ox - u / 2).toFixed(1), y1: py(0).toFixed(1), x2: (ox + pw + u / 2).toFixed(1), y2: py(0).toFixed(1), stroke: '#B9B1A2', 'stroke-width': 1.2 }));
    for (x = x0; x <= x0 + 2 * SE_HX; x++) { for (y = y1 - 2 * SE_HY; y <= y1; y++) svg.appendChild(svgEl('circle', { cx: px(x).toFixed(1), cy: py(y).toFixed(1), r: u >= 16 ? 1.7 : 1.3, fill: '#C9C1B2' })); }
    /* the line a x + b y = c, clipped to the picture */
    var xa = x0 - 0.5, xb = x0 + 2 * SE_HX + 0.5, ya = (S.c - S.a * xa) / S.b, yb = (S.c - S.a * xb) / S.b, ylo = y1 - 2 * SE_HY - 0.5, yhi = y1 + 0.5, s0 = 0, s1 = 1;
    if (ya !== yb) { var sA = (ylo - ya) / (yb - ya), sB = (yhi - ya) / (yb - ya); s0 = Math.max(s0, Math.min(sA, sB)); s1 = Math.min(s1, Math.max(sA, sB)); }
    if (s0 < s1 && (ya !== yb || (ya >= ylo && ya <= yhi))) svg.appendChild(svgEl('line', { x1: px(xa + s0 * (xb - xa)).toFixed(1), y1: py(ya + s0 * (yb - ya)).toFixed(1), x2: px(xa + s1 * (xb - xa)).toFixed(1), y2: py(ya + s1 * (yb - ya)).toFixed(1), stroke: S.ok ? '#39864E' : '#C62828', 'stroke-width': 2, 'stroke-linecap': 'round', opacity: 0.75 }));
    function inside(xx, yy){ return xx >= x0 && xx <= x0 + 2 * SE_HX && yy >= y1 - 2 * SE_HY && yy <= y1; }
    var curIn = false;
    if (S.ok) {
        /* where the gold dot's label goes: up and to the right of the dot, to the left when it would leave the picture, below the dot in the top rows */
        var lab = '(' + nn(S.x) + ', ' + nn(S.y) + ')', lw = lab.length * 6.4 + 10, lx = px(S.x) + 10, ly = py(S.y) - 10, labLow = false;
        if (lx + lw > ox + pw + u / 2) lx = px(S.x) - 10 - lw;
        if (ly - 16 < oy - u / 2) { ly = py(S.y) + 26; labLow = true; }
        /* one step from the gold dot to the next solution: a/g down, then b/g to the right. Drawn when both dots are in the picture and the labels have room. */
        if (inside(S.x, S.y) && inside(S.x + S.sx, S.y - S.sy) && !labLow) {
            var sL = px(S.x), sT = py(S.y), sB = py(S.y - S.sy), sR = px(S.x + S.sx), SC = '#A85A14';
            var yRight = sL - 7 - (String(S.sy).length + 1) * 7 < ox - u / 2, xAbove = sB + 16 > oy + ph + u / 2;      /* no room on the left, no room underneath */
            if (!(yRight && xAbove)) {
                svg.appendChild(svgEl('path', { 'class': 'se-step', d: 'M' + sL.toFixed(1) + ' ' + sT.toFixed(1) + ' V' + sB.toFixed(1) + ' H' + sR.toFixed(1), fill: 'none', stroke: SC, 'stroke-width': 1.6, 'stroke-dasharray': '5 4' }));
                svg.appendChild(svgEl('text', { 'class': 'se-step-y', x: (sL + (yRight ? 6 : -6)).toFixed(1), y: ((sT + sB) / 2 + 4).toFixed(1), 'font-size': 11.5, 'font-weight': 700, fill: SC, stroke: '#fff', 'stroke-width': 3, 'stroke-linejoin': 'round', 'paint-order': 'stroke', 'text-anchor': yRight ? 'start' : 'end' }, '−' + S.sy));
                svg.appendChild(svgEl('text', { 'class': 'se-step-x', x: ((sL + sR) / 2).toFixed(1), y: (sB + (xAbove ? -6 : 14)).toFixed(1), 'font-size': 11.5, 'font-weight': 700, fill: SC, stroke: '#fff', 'stroke-width': 3, 'stroke-linejoin': 'round', 'paint-order': 'stroke', 'text-anchor': 'middle' }, '+' + S.sx));
            }
        }
        for (var t = -60; t <= 60; t++) { var sxp = S.X + S.sx * t, syp = S.Y - S.sy * t; if (inside(sxp, syp) && t !== S.t) svg.appendChild(svgEl('circle', { cx: px(sxp).toFixed(1), cy: py(syp).toFixed(1), r: 5, fill: '#39864E', stroke: 'white', 'stroke-width': 1.2 })); }
        if (inside(S.x, S.y)) {
            curIn = true;
            svg.appendChild(svgEl('circle', { cx: px(S.x).toFixed(1), cy: py(S.y).toFixed(1), r: 6.5, fill: '#DDA25E', stroke: '#42260D', 'stroke-width': 1.6 }));
            svg.appendChild(svgEl('rect', { x: lx.toFixed(1), y: (ly - 14).toFixed(1), width: lw.toFixed(1), height: 19, rx: 5, fill: '#FCEFD8', stroke: '#DDA25E', 'stroke-width': 1 }));
            svg.appendChild(svgEl('text', { x: (lx + lw / 2).toFixed(1), y: ly.toFixed(1), 'font-size': 12, 'font-weight': 700, fill: '#42260D', 'text-anchor': 'middle' }, lab));
        }
    }
    /* tick labels at multiples of 4 */
    for (x = x0; x <= x0 + 2 * SE_HX; x++) { if (x % 4 === 0) svg.appendChild(svgEl('text', { x: px(x).toFixed(1), y: (oy + ph + u / 2 + 14).toFixed(1), 'font-size': 10, fill: '#7A7A7A', 'text-anchor': 'middle' }, nn(x))); }
    for (y = y1 - 2 * SE_HY; y <= y1; y++) { if (y % 4 === 0) svg.appendChild(svgEl('text', { x: (ox - u / 2 - 5).toFixed(1), y: (py(y) + 3.5).toFixed(1), 'font-size': 10, fill: '#7A7A7A', 'text-anchor': 'end' }, nn(y))); }
    return curIn;
}
function seDraw(reset){
    if (reset) byId('se-t').value = 0;
    var S = seState(), a = S.a, b = S.b, c = S.c;
    byId('se-tv').textContent = nn(S.t);
    var curIn = seFig(S), eq = a + 'x + ' + b + 'y = ' + nn(c), out = '<span class="big">' + nw(eq) + '</span><br>';
    if (!S.ok) out += '<span class="no">No solution in integers.</span> gcd(' + a + ', ' + b + ') = ' + S.g + ', and ' + S.g + ' does not divide ' + nn(c) + '.'
        + '<br><span class="muted">Every value of ' + a + 'x + ' + b + 'y is a multiple of ' + S.g + '. The line passes between the grid points and never through one.</span>'
        + '<br><span class="muted">Slope of the line: ' + nw(seSlope(S)) + '. The line goes ' + S.sy + ' down for every ' + S.sx + ' to the right.</span>';
    else {
        function stepStr(v0, s, up){ return nn(v0) + (up ? ' + ' : ' − ') + (s === 1 ? '' : s) + 't'; }
        out += 'gcd(' + a + ', ' + b + ') = ' + S.g + ', and ' + S.g + ' divides ' + nn(c) + ', so there are integer solutions.'
            + '<br>All solutions: ' + nw('x = ' + stepStr(S.X, S.sx, true)) + ', ' + nw('y = ' + stepStr(S.Y, S.sy, false)) + ', for any integer t.'
            + '<br>Slope of the line: ' + nw(seSlope(S)) + '. One step of t moves the gold dot ' + S.sx + ' to the right and ' + S.sy + ' down, to the next solution.'
            + '<br><span class="ok">t = ' + nn(S.t) + ': (x, y) = (' + nn(S.x) + ', ' + nn(S.y) + ')</span>. Check: ' + nw(prod(a, S.x) + ' + ' + prod(b, S.y)) + ' ' + nw('= ' + sum2(a * S.x, b * S.y) + ' = ' + nn(c)) + '.'
            + (curIn ? '' : ' <span class="muted">This solution is outside the picture.</span>');
        /* solutions with x >= 0 and y >= 0: t from ceil(-X/sx) to floor(Y/sy) */
        var lo = Math.ceil(-S.X / S.sx), hi = Math.floor(S.Y / S.sy), cnt = Math.max(0, hi - lo + 1), list = [];
        for (var t = lo; t <= hi && list.length < 4; t++) list.push('(' + (S.X + S.sx * t) + ', ' + (S.Y - S.sy * t) + ')');
        out += '<br><span class="muted">With x ≥ 0 and y ≥ 0: ' + (cnt === 0 ? 'no solutions.' : cnt + plural(cnt, ' solution: ', ' solutions' + (cnt > 4 ? ', for example ' : ': ')) + list.join(', ') + '.') + '</span>';
    }
    byId('se-out').innerHTML = out;
}

/* ───────── Bézout Drill ───────── */
var DR_KEY = 'lcc-nt3-bezout-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
function drLoad(){ try { var v = localStorage.getItem(DR_KEY); if (v) drMissed = JSON.parse(v) || {}; } catch (e) {} }
function drSave(){ try { localStorage.setItem(DR_KEY, JSON.stringify(drMissed)); } catch (e) {} }
function drScore(){ var k = drList.filter(function(i){ return drRight[i]; }).length; byId('dr-score').textContent = 'Correct: ' + k + ' / ' + drList.length; }
function drillBuild(mode){
    drLoad(); var wrap = byId('drill-wrap'); wrap.innerHTML = ''; drRight = {}; drTried = {};
    drList = DRILL.map(function(_, i){ return i; }).filter(function(i){ return mode === 'all' || drMissed[i]; });
    if (!drList.length) { wrap.innerHTML = '<div class="idea-box"><p style="margin-bottom:0;">No missed items are saved. Choose All 20 to start a round.</p></div>'; drScore(); return; }
    drList.forEach(function(i, pos){
        var d = DRILL[i], div = document.createElement('div'); div.className = 'dr-item'; div.id = 'dr-' + i;
        var enter = ' onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"', check = '<button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
        var html = '<div class="dr-q"><span class="dr-tag">' + d.tag + '</span>' + (pos + 1) + '. ' + d.q + '</div><div class="dr-row">';
        if (d.type === 'num') html += '<input type="text" class="small" id="dr-in-' + i + '" autocomplete="off" aria-label="Answer"' + enter + '>' + check;
        else if (d.type === 'xy') html += '<label>x = <input type="text" class="small" id="dr-p-' + i + '" autocomplete="off"></label><label>y = <input type="text" class="small" id="dr-q-' + i + '" autocomplete="off"' + enter + '></label>' + check;
        else if (d.type === 'pair') html += '<label>' + d.labels[0] + ' = <input type="text" class="small" id="dr-p-' + i + '" autocomplete="off"></label><label>' + d.labels[1] + ' = <input type="text" class="small" id="dr-q-' + i + '" autocomplete="off"' + enter + '></label>' + check;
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
    var again = ' Try again, or open the solution.';
    if (d.type === 'num') {
        var v = parseWhole(byId('dr-in-' + i).value);
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 6 or -2.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
        return;
    }
    var p = parseWhole(byId('dr-p-' + i).value), q = parseWhole(byId('dr-q-' + i).value);
    if (p === null || q === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example -1 and 3.'); return; }
    if (d.type === 'xy') {
        var val = d.a * p + d.b * q, shown = nw(prod(d.a, p) + ' + ' + prod(d.b, q) + ' = ' + nn(val));
        if (val === d.c) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> Your pair gives ' + shown + '. ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> Your pair gives ' + shown + ', and the target is ' + nn(d.c) + '. ' + DRILL_HINT[d.kind] + again); }
    } else {
        if (p === d.ans[0] && q === d.ans[1]) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
    }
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

/* quick practice with new numbers: find any x, y with a x + b y = gcd(a, b) */
var qp = { a: 0, b: 0, g: 0, right: 0, total: 0, done: false };
var QP_G = [1, 1, 1, 1, 2, 3, 4, 5, 6, 7];
function qpNew(){
    var g = QP_G[randInt(0, QP_G.length - 1)], top = Math.floor(99 / g), m, n;
    do { m = randInt(2, top); n = randInt(2, top); } while (m === n || gcd(m, n) !== 1 || g * m < 10 || g * n < 10);
    qp.a = g * Math.max(m, n); qp.b = g * Math.min(m, n); qp.g = g; qp.done = false;
    byId('qp-q').textContent = qp.a + 'x + ' + qp.b + 'y = ' + qp.g;
    byId('qp-x').value = ''; byId('qp-y').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value), y = parseWhole(byId('qp-y').value);
    if (x === null || y === null) { fb.innerHTML = '<span class="v no">Enter a whole number in both boxes.</span> For example -2 and 5.'; fb.classList.add('show'); return; }
    var val = qp.a * x + qp.b * y, ok = (val === qp.g), B = bezout(qp.a, qp.b); qp.total++; if (ok) qp.right++; qp.done = true;
    var lines = euclidLines(qp.a, qp.b).map(function(l){ return nw(l[0] + ' = ' + l[2] + ' · ' + l[1] + ' + ' + l[3]); }).join(', then ');
    var same = (x === B.x && y === B.y);
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> Your pair gives ' + nw(prod(qp.a, x) + ' + ' + prod(qp.b, y) + ' = ' + nn(val)) + (ok ? '.' : ', and the target is ' + qp.g + '.')
        + ' Euclid\'s algorithm: ' + lines + '. ' + (ok && same ? 'This is the pair the extended table gives.' : 'The extended table gives ' + nw('x = ' + nn(B.x) + ', y = ' + nn(B.y)) + ': ' + nw(prod(qp.a, B.x) + ' + ' + prod(qp.b, B.y) + ' = ' + qp.g) + '.')
        + (ok && !same ? ' Your pair is different and also correct, because a pair is not unique.' : '') + ' Choose New question for another.';
    fb.classList.add('show');
    byId('qp-score').textContent = 'Correct: ' + qp.right + ' of ' + qp.total;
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
var MC_KEY = 'lcc-nt3-bezout-checklist'; var mcState = {};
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

function drawAll(){ cbDraw(); ladReset(); xtReset(); seDraw(true); }
/* the grid picture sizes itself to its box, so redraw it when a tab opens or the window changes */
function redrawFigs(){ seFig(seState()); }
var switchTabBase = switchTab;
switchTab = function(name, btn){ switchTabBase(name, btn); redrawFigs(); };
var figTimer = null;
window.addEventListener('resize', function(){ clearTimeout(figTimer); figTimer = setTimeout(redrawFigs, 150); });

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt3 = { gcd: gcd, euclidLines: euclidLines, extTable: extTable, bezout: bezout, cbSolve: cbSolve, seBase: seBase, seState: seState, seSlope: seSlope };
window.__verifyHooks = function(){ var r = {};
    cbSet(6, 15); r.cb1 = byId('cb-out').textContent; cbTarget(9); r.cb9 = byId('cb-out').textContent + ' | ' + byId('cb-x').value + ',' + byId('cb-y').value; cbTarget(4); r.cb4 = byId('cb-out').textContent;
    cbSet(6, 15);
    ladSet(252, 105); r.lad0 = byId('lad-out').textContent; ladAll(); r.ladEnd = byId('lad-out').textContent; r.ladT = byId('lad-table').textContent;
    ladSet(252, 105);
    xtSet(240, 46); r.xt0 = byId('xt-out').textContent; xtNext(); r.xt1 = byId('xt-out').textContent; xtAll(); r.xtEnd = byId('xt-out').textContent; r.xtT = byId('xt-table').textContent;
    xtSet(240, 46);
    seSet(12, 7, 100); r.se1 = byId('se-out').textContent; seSet(6, 15, 4); r.se2 = byId('se-out').textContent; seSet(6, 15, 9);
    return r; };

/* ---- citation links (a.ref): hover, or tap on a phone, to read the cited result; the link itself opens it ---- */
var refPop = null, refShown = null, refShowT = 0, refHideT = 0, refPtr = '', refBack = null;
function refTarget(a) { return document.getElementById('ref-' + a.getAttribute('data-ref')); }
function refTitle(t) {
    var s = t.getAttribute('data-ref-title'); if (s) return s;
    var ft = t.querySelector('.fc-title'); if (!ft) return '';
    var c = ft.cloneNode(true); c.querySelectorAll('.status-pill').forEach(function(e){ e.remove(); });
    return c.textContent.replace(/\s+/g, ' ').trim();
}
function refFill(a) {
    var t = refTarget(a); if (!t) return false;
    if (!refPop) {
        refPop = document.createElement('div'); refPop.className = 'ref-pop'; refPop.id = 'ref-pop'; refPop.setAttribute('role', 'tooltip'); refPop.hidden = true;
        refPop.innerHTML = '<div class="rp-title"></div><div class="rp-body"></div><div class="rp-foot"></div>';
        document.body.appendChild(refPop);
        refPop.addEventListener('pointerenter', function(){ clearTimeout(refHideT); });
        refPop.addEventListener('pointerleave', function(e){ if (e.pointerType === 'mouse') refHideSoon(); });
    }
    var title = refTitle(t), ext = a.getAttribute('target') === '_blank';
    refPop.querySelector('.rp-title').textContent = title;
    var body = refPop.querySelector('.rp-body'); body.innerHTML = '';
    Array.prototype.forEach.call(t.childNodes, function(n){
        if (n.nodeType === 1 && (n.classList.contains('fc-title') || n.hasAttribute('data-ref-skip'))) return;
        body.appendChild(n.cloneNode(true));
    });
    body.querySelectorAll('[id]').forEach(function(e){ e.removeAttribute('id'); });
    body.querySelectorAll('a.ref').forEach(function(l){ var sp = document.createElement('span'); while (l.firstChild) sp.appendChild(l.firstChild); l.parentNode.replaceChild(sp, l); });
    var foot = refPop.querySelector('.rp-foot'); foot.innerHTML = '';
    var go = document.createElement(ext ? 'a' : 'button'); go.className = 'rp-go';
    if (ext) { go.href = a.getAttribute('href'); go.target = '_blank'; go.rel = 'noopener'; go.textContent = 'Open Sheet ' + t.getAttribute('data-ref-sheet') + ' in a new tab'; }
    else { go.type = 'button'; go.textContent = 'Go to ' + (t.getAttribute('data-ref-go') || title.split(':')[0]); go.addEventListener('click', function(){ refGo(a); }); }
    foot.appendChild(go);
    return true;
}
function refPlace(a) {
    var r = a.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight, pw = refPop.offsetWidth, ph = refPop.offsetHeight;
    var left = Math.max(8, Math.min(r.left + r.width / 2 - pw / 2, vw - pw - 8)), top = r.bottom + 8;
    if (top + ph > vh - 8 && r.top - ph - 8 >= 8) top = r.top - ph - 8;       // no room below, and room above
    refPop.style.left = Math.round(left + window.pageXOffset) + 'px'; refPop.style.top = Math.round(top + window.pageYOffset) + 'px';
}
function refShow(a) {
    clearTimeout(refShowT); clearTimeout(refHideT);
    if (refShown === a) return;
    if (refShown) { refShown.classList.remove('on'); refShown.removeAttribute('aria-describedby'); refShown = null; }
    if (!refFill(a)) return;
    refShown = a; a.classList.add('on'); a.setAttribute('aria-describedby', 'ref-pop');
    refPop.hidden = false; refPlace(a);
    if (refPop.textContent.indexOf('$') >= 0 && window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([refPop]).then(function(){ if (refShown === a) refPlace(a); }, function(){});
}
function refHide() {
    clearTimeout(refShowT); clearTimeout(refHideT);
    if (refShown) { refShown.classList.remove('on'); refShown.removeAttribute('aria-describedby'); refShown = null; }
    if (refPop) refPop.hidden = true;
}
function refHideSoon() { clearTimeout(refHideT); refHideT = setTimeout(refHide, 220); }
function refTopGap() { var bar = document.querySelector('.tab-buttons'); return (bar && getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight : 0) + 14; }
function refScrollTo(el, center) {
    var r = el.getBoundingClientRect(), gap = refTopGap();
    window.scrollTo({ top: Math.max(0, r.top + window.pageYOffset - (center ? Math.max(gap, (window.innerHeight - r.height) / 2) : gap)) });
}
function refFlash(el) { el.classList.remove('ref-flash'); void el.offsetWidth; el.classList.add('ref-flash'); setTimeout(function(){ el.classList.remove('ref-flash'); }, 2400); }
function refGo(a) {
    var t = refTarget(a); if (!t || t.closest('.ref-store')) return;
    var cur = document.querySelector('.tab-content.active'), tab = t.closest('.tab-content');
    refBack = { tab: cur ? cur.id.slice(4) : '', y: window.pageYOffset, link: a };
    refHide();
    if (tab && tab !== cur) goTab(tab.id.slice(4));
    for (var p = t.parentElement; p && p !== tab; p = p.parentElement)
        if (p.classList.contains('example-body') && !p.classList.contains('open') && p.previousElementSibling) toggleExample(p.previousElementSibling);
    setTimeout(function(){ refScrollTo(t, false); refFlash(t); }, 30);
    refBackShow();
}
function refBackShow() {
    var b = document.getElementById('ref-back');
    if (!b) {
        b = document.createElement('div'); b.id = 'ref-back'; b.className = 'ref-back';
        b.innerHTML = '<button type="button" class="rb-go">&larr; Back to where you were</button><button type="button" class="rb-x" aria-label="Hide this button">&times;</button>';
        document.body.appendChild(b);
        b.querySelector('.rb-go').addEventListener('click', refReturn);
        b.querySelector('.rb-x').addEventListener('click', function(){ b.hidden = true; refBack = null; });
    }
    b.hidden = false;
}
function refReturn() {
    var b = document.getElementById('ref-back'), k = refBack; if (b) b.hidden = true; refBack = null; if (!k) return;
    var cur = document.querySelector('.tab-content.active');
    if (k.tab && (!cur || cur.id !== 'tab-' + k.tab)) goTab(k.tab);
    setTimeout(function(){
        if (k.link && k.link.getClientRects().length) { refScrollTo(k.link, true); refFlash(k.link); }
        else window.scrollTo({ top: k.y });
    }, 30);
}
function refLinkOf(e) { return e.target && e.target.closest ? e.target.closest('a.ref') : null; }
document.addEventListener('pointerdown', function(e){ refPtr = e.pointerType || ''; }, true);
document.addEventListener('pointerover', function(e){
    if (e.pointerType !== 'mouse') return;
    var a = refLinkOf(e); if (!a) return;
    clearTimeout(refHideT); clearTimeout(refShowT);
    refShowT = setTimeout(function(){ refShow(a); }, 140);
});
document.addEventListener('pointerout', function(e){
    if (e.pointerType !== 'mouse') return;
    var a = refLinkOf(e); if (!a || (e.relatedTarget && a.contains(e.relatedTarget))) return;
    clearTimeout(refShowT); refHideSoon();
});
document.addEventListener('focusin', function(e){ var a = refLinkOf(e), kb = false; if (!a) return; try { kb = a.matches(':focus-visible'); } catch (err) {} if (kb) refShow(a); });
document.addEventListener('focusout', function(e){ if (refLinkOf(e)) refHideSoon(); });
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && refShown) refHide(); });
document.addEventListener('click', function(e){
    var a = refLinkOf(e);
    if (!a) { if (refShown && !(refPop && refPop.contains(e.target))) refHide(); return; }
    var touch = e.detail !== 0 && (refPtr === 'touch' || refPtr === 'pen' || (!refPtr && window.matchMedia && window.matchMedia('(hover: none)').matches));
    if (touch) {
        e.preventDefault();
        if (refShown === a) { refHide(); return; }
        refShow(a);
        if (refShown === a) { var over = refPop.getBoundingClientRect().bottom - window.innerHeight + 10, room = a.getBoundingClientRect().top - refTopGap(); if (over > 0 && room > 0) window.scrollBy(0, Math.min(over, room)); }
        return;
    }   // on a touch screen a tap shows the statement; the pop-up has the way on
    if (a.getAttribute('target') === '_blank') { refHide(); return; }                             // an earlier sheet: the link opens it in a new tab
    e.preventDefault(); refGo(a);
});
