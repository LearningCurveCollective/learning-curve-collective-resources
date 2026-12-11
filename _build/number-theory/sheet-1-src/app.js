
/* ───────── Sheet 1 widgets: hop checker, q and r, class grid, representatives, tables, drill, proof builder, checklist ───────── */
var NS = 'http://www.w3.org/2000/svg';
function svgEl(tag, attrs, text){ var e = document.createElementNS(NS, tag); for (var k in attrs) { if (Object.prototype.hasOwnProperty.call(attrs, k)) e.setAttribute(k, attrs[k]); } if (text !== undefined) e.textContent = text; return e; }
function clearEl(e){ while (e.firstChild) e.removeChild(e.firstChild); }
/* Figures are drawn at one SVG unit per screen pixel, so labels stay readable on a phone.
   A hidden tab has no width yet: fall back to the full width, and redraw when the tab opens. */
function boxW(svg){ return Math.round(svg.getBoundingClientRect().width); }
function figW(svg, h){ var w = boxW(svg); w = w ? Math.max(290, Math.min(700, w)) : 700; svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); return w; }
function mod(a, n){ return ((a % n) + n) % n; }
function fdiv(a, n){ return Math.floor(a / n); }
function fmt(v){ return v < 0 ? '−' + Math.abs(v) : String(v); }
function par(v){ return v < 0 ? '(' + fmt(v) + ')' : String(v); }
function readInt(id, lo, hi, dflt){ var v = parseInt(document.getElementById(id).value, 10); if (isNaN(v)) v = dflt; return Math.max(lo, Math.min(hi, v)); }
function typeset(el){ try { if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise(el ? [el] : undefined).catch(function(){}); } catch (e) {} }
function parseWhole(s){ s = String(s).replace(/−/g, '-').replace(/\s+/g, ''); if (!/^[+-]?\d+$/.test(s)) return null; return parseInt(s, 10); }

/* ───────── tab 1: hop checker ───────── */
function cgSet(a, b, n){ document.getElementById('cg-a').value = a; document.getElementById('cg-b').value = b; document.getElementById('cg-n').value = n; cgDraw(); }
function cgDraw(){
    var a = readInt('cg-a', -30, 30, 0), b = readInt('cg-b', -30, 30, 0), n = readInt('cg-n', 2, 12, 7);
    document.getElementById('cg-n-out').textContent = n;
    var svg = document.getElementById('cg-svg'); clearEl(svg);
    var lo = Math.min(a, b) - 2, hi = Math.max(a, b) + 2;
    while (hi - lo < 14) { lo--; hi++; }
    var W = figW(svg, 150), X0 = 34, X1 = W - 34, Y = 92, span = hi - lo;
    function x(v){ return X0 + (v - lo) / span * (X1 - X0); }
    svg.appendChild(svgEl('line', { x1: X0 - 14, y1: Y, x2: X1 + 14, y2: Y, stroke: '#8B5E3C', 'stroke-width': 1.5 }));
    var px = (X1 - X0) / span, every = px >= 22 ? 1 : (px >= 11 ? 2 : (px >= 4.6 ? 5 : 10));
    for (var v = lo; v <= hi; v++) {
        svg.appendChild(svgEl('line', { x1: x(v), y1: Y - 4, x2: x(v), y2: Y + 4, stroke: '#C9C1B2', 'stroke-width': 1 }));
        if (v !== a && v !== b && mod(v, every) === 0 && Math.abs(x(v) - x(a)) > 30 && Math.abs(x(v) - x(b)) > 30) svg.appendChild(svgEl('text', { x: x(v), y: Y + 19, 'font-size': 10.5, fill: '#7A7A7A', 'text-anchor': 'middle' }, fmt(v)));
    }
    var d = a - b, dir = d >= 0 ? 1 : -1, dist = Math.abs(d), steps = Math.floor(dist / n), left = dist - steps * n, ok = (left === 0);
    for (var i = 0; i < steps; i++) {
        var p = b + dir * i * n, q = b + dir * (i + 1) * n, xm = (x(p) + x(q)) / 2, h = Math.min(34, 8 + Math.abs(x(q) - x(p)) * 0.4);
        svg.appendChild(svgEl('path', { d: 'M' + x(p).toFixed(1) + ',' + Y + ' Q' + xm.toFixed(1) + ',' + (Y - 2 * h).toFixed(1) + ' ' + x(q).toFixed(1) + ',' + Y, fill: 'none', stroke: ok ? '#21442B' : '#8B5E3C', 'stroke-width': 2 }));
    }
    if (!ok) {
        var last = b + dir * steps * n;
        svg.appendChild(svgEl('line', { x1: x(last), y1: Y - 10, x2: x(a), y2: Y - 10, stroke: '#C62828', 'stroke-width': 2.5, 'stroke-dasharray': '5 4' }));
        svg.appendChild(svgEl('text', { x: (x(last) + x(a)) / 2, y: Y - 16, 'font-size': 11, 'font-weight': 700, fill: '#C62828', 'text-anchor': 'middle' }, left + ' left over'));
        if (steps > 0) svg.appendChild(svgEl('circle', { cx: x(last), cy: Y, r: 4, fill: 'white', stroke: '#8B5E3C', 'stroke-width': 2 }));
    }
    svg.appendChild(svgEl('circle', { cx: x(b), cy: Y, r: 7, fill: '#21442B' }));
    svg.appendChild(svgEl('circle', { cx: x(a), cy: Y, r: 7, fill: '#DDA25E', stroke: '#8B5E3C', 'stroke-width': 1 }));
    if (a === b) {
        svg.appendChild(svgEl('text', { x: x(a), y: Y + 22, 'font-size': 12, 'font-weight': 700, fill: '#21442B', 'text-anchor': 'middle' }, 'a = b = ' + fmt(a)));
    } else {
        var close = Math.abs(x(a) - x(b)) < 70;
        svg.appendChild(svgEl('text', { x: x(b), y: Y + 22, 'font-size': 12, 'font-weight': 700, fill: '#21442B', 'text-anchor': 'middle' }, 'b = ' + fmt(b)));
        svg.appendChild(svgEl('text', { x: x(a), y: Y + (close ? 38 : 22), 'font-size': 12, 'font-weight': 700, fill: '#8B6914', 'text-anchor': 'middle' }, 'a = ' + fmt(a)));
    }
    var out = document.getElementById('cg-out'), k = d / n, diff = fmt(a) + ' − ' + par(b) + ' = ' + fmt(d);
    if (ok) {
        out.innerHTML = '<span class="big">' + fmt(a) + ' ≡ ' + fmt(b) + ' (mod ' + n + ')</span><br>'
            + 'a − b = ' + diff + ' = ' + par(k) + ' · ' + n + ', so ' + n + ' divides a − b, with k = ' + fmt(k) + '. '
            + (a === b ? 'No hops are needed: every integer is congruent to itself.' : 'It takes ' + steps + (steps === 1 ? ' hop' : ' hops') + ' of ' + n + ' to get from b to a.')
            + '<br><span class="muted">Both numbers leave remainder ' + mod(a, n) + ' when divided by ' + n + '.</span>';
    } else {
        out.innerHTML = '<span class="big">' + fmt(a) + ' ≢ ' + fmt(b) + ' (mod ' + n + ')</span><br>'
            + 'a − b = ' + diff + ', which is not a multiple of ' + n + '. The distance ' + dist + ' is ' + steps + ' · ' + n + ' + ' + left + ', so the hops stop ' + left + ' short of a.'
            + '<br><span class="muted">The remainders differ: ' + fmt(a) + ' mod ' + n + ' = ' + mod(a, n) + ' and ' + fmt(b) + ' mod ' + n + ' = ' + mod(b, n) + '.</span>';
    }
}

/* ───────── tab 2: quotient and remainder on the number line ───────── */
function dvDraw(){
    var a = readInt('dv-a', -30, 30, 0), n = readInt('dv-n', 2, 12, 5);
    document.getElementById('dv-a-out').textContent = fmt(a); document.getElementById('dv-n-out').textContent = n;
    var q = fdiv(a, n), r = a - q * n;
    var svg = document.getElementById('dv-svg'); clearEl(svg);
    var W = figW(svg, 160), lo = q * n - n, hi = q * n + 2 * n, X0 = 50, X1 = W - 50, Y = 92, span = hi - lo;
    function x(v){ return X0 + (v - lo) / span * (X1 - X0); }
    svg.appendChild(svgEl('line', { x1: X0 - 26, y1: Y, x2: X1 + 26, y2: Y, stroke: '#8B5E3C', 'stroke-width': 1.5 }));
    for (var v = lo; v <= hi; v++) {
        var isMult = mod(v, n) === 0;
        if (isMult) {
            var kk = v / n, here = (kk === q);
            svg.appendChild(svgEl('line', { x1: x(v), y1: Y - 14, x2: x(v), y2: Y + 14, stroke: '#21442B', 'stroke-width': here ? 4 : 2.5 }));
            svg.appendChild(svgEl('text', { x: x(v), y: Y + 31, 'font-size': 13, 'font-weight': 700, fill: '#21442B', 'text-anchor': 'middle' }, fmt(v)));
            svg.appendChild(svgEl('text', { x: x(v), y: Y + 46, 'font-size': 10.5, fill: here ? '#21442B' : '#7A7A7A', 'font-weight': here ? 700 : 400, 'text-anchor': 'middle' }, par(kk) + ' · ' + n));
        } else {
            svg.appendChild(svgEl('line', { x1: x(v), y1: Y - 4, x2: x(v), y2: Y + 4, stroke: '#C9C1B2', 'stroke-width': 1 }));
        }
    }
    if (r > 0) {
        var yb = Y - 30;
        svg.appendChild(svgEl('path', { d: 'M' + x(q * n) + ',' + (yb + 8) + ' L' + x(q * n) + ',' + yb + ' L' + x(a) + ',' + yb + ' L' + x(a) + ',' + (yb + 8), fill: 'none', stroke: '#DDA25E', 'stroke-width': 3 }));
        svg.appendChild(svgEl('text', { x: (x(q * n) + x(a)) / 2, y: yb - 8, 'font-size': 13, 'font-weight': 700, fill: '#8B6914', 'text-anchor': 'middle' }, 'r = ' + r));
    }
    svg.appendChild(svgEl('circle', { cx: x(a), cy: Y, r: 7.5, fill: '#DDA25E', stroke: '#8B5E3C', 'stroke-width': 1.2 }));
    svg.appendChild(svgEl('text', { x: x(a), y: r > 0 ? Y - 12 : Y - 22, 'font-size': 12, 'font-weight': 700, fill: '#42260D', 'text-anchor': 'middle' }, 'a = ' + fmt(a)));
    svg.appendChild(svgEl('text', { x: x(q * n), y: Y + 61, 'font-size': 10.5, 'font-weight': 700, fill: '#21442B', 'text-anchor': 'middle' }, 'at or below a: q = ' + fmt(q)));
    var out = document.getElementById('dv-out');
    var html = '<span class="big">' + fmt(a) + ' = ' + par(q) + ' · ' + n + ' + ' + r + '</span><br>'
        + 'q = ' + fmt(q) + ' and r = ' + r + '. Check: 0 ≤ ' + r + ' &lt; ' + n + '. So ' + fmt(a) + ' mod ' + n + ' = ' + r + '.';
    if (r === 0) html += '<br><span class="muted">' + fmt(a) + ' is a multiple of ' + n + ', so nothing is left over.</span>';
    else if (a < 0) html += '<br><span class="muted">A common slip is to round toward zero: ' + fmt(a) + ' = ' + par(q + 1) + ' · ' + n + ' + ' + par(r - n) + '. The arithmetic is correct, but the remainder ' + fmt(r - n) + ' is negative, so that is not the division-algorithm line.</span>';
    else if (q === 0) html += '<br><span class="muted">' + a + ' is smaller than ' + n + ', so no whole copy of ' + n + ' fits: q = 0 and r = a.</span>';
    out.innerHTML = html;
}

/* ───────── tab 3: residue class grid ───────── */
var rcSel = 5;
function rcSetN(){ var n = readInt('rc-n', 2, 12, 7); if (rcSel >= n) rcSel = n - 1; rcDraw(); }
function rcPick(j){ rcSel = j; rcDraw(); }
function rcDraw(){
    var n = readInt('rc-n', 2, 12, 7); document.getElementById('rc-n-out').textContent = n;
    var grid = document.getElementById('rc-grid');
    grid.style.gridTemplateColumns = '52px repeat(' + n + ', minmax(26px, 1fr))';
    var html = '<span class="rc-cell klab">class</span>';
    for (var j = 0; j < n; j++) html += '<button class="rc-cell head' + (j === rcSel ? ' on' : '') + '" onclick="rcPick(' + j + ')" aria-label="class of ' + j + '">[' + j + ']</button>';
    var members = [];
    for (var k = -2; k <= 3; k++) {
        html += '<span class="rc-cell klab">k = ' + fmt(k) + '</span>';
        for (var j2 = 0; j2 < n; j2++) { var v = k * n + j2; if (j2 === rcSel) members.push(v); html += '<button class="rc-cell' + (j2 === rcSel ? ' on' : '') + '" onclick="rcPick(' + j2 + ')">' + fmt(v) + '</button>'; }
    }
    grid.innerHTML = html;
    var j0 = rcSel;
    document.getElementById('rc-out').innerHTML = '<span class="big">[' + j0 + '] = { …, ' + members.map(fmt).join(', ') + ', … }</span><br>'
        + 'Every number in this column is ' + j0 + ' + ' + n + 'k for some integer k, so each one leaves remainder ' + j0 + ' when divided by ' + n + '.'
        + '<br><span class="muted">Other names for the same class: [' + fmt(j0 + n) + '], [' + fmt(j0 - n) + '], [' + fmt(j0 + 2 * n) + ']. There are ' + n + ' columns, so there are ' + n + ' classes modulo ' + n + '.</span>';
}
function partFig(){
    var svg = document.getElementById('part-svg'); if (!svg) return; clearEl(svg);
    var wide = (boxW(svg) || 700) >= 540;
    var W = figW(svg, wide ? 120 : 158);
    var cols = ['#21442B', '#DDA25E', '#8B5E3C'], Y = 34;
    var count = wide ? 18 : Math.max(9, Math.min(12, Math.floor((W - 30) / 26)));   // how many integers fit
    var lo = wide ? -6 : -3, hi = lo + count - 1, X0 = wide ? 40 : 22, STEP = (W - 2 * X0) / (count - 1), R = Math.min(10, STEP * 0.36);
    svg.setAttribute('aria-label', 'Number line from ' + lo + ' to ' + hi + ' with each integer colored by its class modulo 3');
    svg.appendChild(svgEl('line', { x1: X0 - 16, y1: Y, x2: W - X0 + 16, y2: Y, stroke: '#C9C1B2', 'stroke-width': 1.5 }));
    for (var v = lo; v <= hi; v++) {
        var cx = X0 + (v - lo) * STEP, c = mod(v, 3);
        svg.appendChild(svgEl('circle', { cx: cx, cy: Y, r: R, fill: cols[c] }));
        svg.appendChild(svgEl('text', { x: cx, y: Y + 28, 'font-size': wide ? 12 : 11, 'font-weight': 700, fill: cols[c] === '#DDA25E' ? '#8B6914' : cols[c], 'text-anchor': 'middle' }, fmt(v)));
    }
    var names = ['[0]:  …, −6, −3, 0, 3, 6, 9, …', '[1]:  …, −5, −2, 1, 4, 7, 10, …', '[2]:  …, −4, −1, 2, 5, 8, 11, …'];
    for (var i = 0; i < 3; i++) {
        var lx = wide ? 44 + i * 226 : 30, ly = wide ? 100 : 92 + i * 24;
        svg.appendChild(svgEl('circle', { cx: lx, cy: ly, r: 7, fill: cols[i] }));
        svg.appendChild(svgEl('text', { x: lx + 13, y: ly + 4, 'font-size': 11.5, fill: '#2D2D2D' }, names[i]));
    }
}

/* ───────── tab 4: swapping representatives ───────── */
var arRows = [];
function arBase(){ return { n: readInt('ar-n', 2, 12, 7), a: readInt('ar-a', -50, 50, 3), b: readInt('ar-b', -50, 50, 5) }; }
function arReset(){ var s = arBase(); document.getElementById('ar-n-out').textContent = s.n; arRows = [[s.a, s.b], [s.a + s.n, s.b + s.n], [s.a - s.n, s.b - 2 * s.n]]; arDraw(); }
function arAdd(){
    var s = arBase(), tries = 0, row;
    do { var u = Math.floor(Math.random() * 13) - 6, w = Math.floor(Math.random() * 13) - 6; row = [s.a + u * s.n, s.b + w * s.n]; tries++; }
    while (tries < 60 && arRows.some(function(r){ return r[0] === row[0] && r[1] === row[1]; }));
    arRows.push(row); if (arRows.length > 7) arRows.splice(1, 1); arDraw();
}
function arDraw(){
    var s = arBase(), n = s.n, sum = mod(s.a + s.b, n), prod = mod(s.a * s.b, n);
    var html = '<tr><th>from the class of a</th><th>from the class of b</th><th>sum</th><th>sum mod ' + n + '</th><th>product</th><th>product mod ' + n + '</th></tr>';
    arRows.forEach(function(r){ html += '<tr><td>' + fmt(r[0]) + '</td><td>' + fmt(r[1]) + '</td><td>' + fmt(r[0] + r[1]) + '</td><td class="same">' + mod(r[0] + r[1], n) + '</td><td>' + fmt(r[0] * r[1]) + '</td><td class="same">' + mod(r[0] * r[1], n) + '</td></tr>'; });
    document.getElementById('ar-table').innerHTML = html;
    document.getElementById('ar-out').innerHTML = '<span class="big">[' + fmt(s.a) + '] + [' + fmt(s.b) + '] = [' + sum + '] &nbsp;and&nbsp; [' + fmt(s.a) + '] · [' + fmt(s.b) + '] = [' + prod + ']</span><br>'
        + 'Every row uses different members of the two classes, and every row lands on the same two remainders modulo ' + n + ': ' + sum + ' for the sum and ' + prod + ' for the product.'
        + '<br><span class="muted">That is the content of Theorem 6 below: the class of the answer does not depend on which representatives you pick.</span>';
}

/* ───────── tab 4: operation tables ───────── */
var tbOpV = 'mul';
function tbOp(o){ tbOpV = o; document.getElementById('tb-add').classList.toggle('on', o === 'add'); document.getElementById('tb-mul').classList.toggle('on', o === 'mul'); tbDraw(); }
function tbDraw(){
    var n = readInt('tb-n', 2, 12, 6); document.getElementById('tb-n-out').textContent = n;
    var mul = tbOpV === 'mul', html = '<tr><th class="corner">' + (mul ? '×' : '+') + '</th>', zd = null;
    for (var j = 0; j < n; j++) html += '<th>' + j + '</th>';
    html += '</tr>';
    for (var i = 0; i < n; i++) {
        html += '<tr><th>' + i + '</th>';
        for (var j2 = 0; j2 < n; j2++) {
            var v = mul ? mod(i * j2, n) : mod(i + j2, n), cls = '';
            if (mul && v === 0 && i > 0 && j2 > 0) { cls = 'zero'; if (!zd) zd = [i, j2]; }
            else if (mul && v === 1) cls = 'one';
            html += '<td' + (cls ? ' class="' + cls + '"' : '') + '>' + v + '</td>';
        }
        html += '</tr>';
    }
    document.getElementById('tb-table').innerHTML = html;
    var out = document.getElementById('tb-out');
    if (!mul) out.innerHTML = '<span class="big">Addition modulo ' + n + '</span><br>Each row is the row above it shifted one place to the left, so every class appears once in every row and once in every column.';
    else if (zd) out.innerHTML = '<span class="big">Multiplication modulo ' + n + '</span><br>The red cells are products of two nonzero classes that come out to 0. For example ' + zd[0] + ' · ' + zd[1] + ' = ' + (zd[0] * zd[1]) + ' ≡ 0 (mod ' + n + '), although neither factor is 0. When that can happen, cancelling a common factor can fail.<br><span class="muted">Gold cells are products equal to 1. Sheet 4 explains which rows contain one.</span>';
    else out.innerHTML = '<span class="big">Multiplication modulo ' + n + '</span><br>No product of two nonzero classes is 0 here, and every nonzero row contains a 1 (gold).<br><span class="muted">Compare with n = 6. Sheet 4 connects this difference to whether the modulus is prime.</span>';
}

/* ───────── Remainder Drill ───────── */
var DR_KEY = 'lcc-nt1-remainder-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
function drLoad(){ try { var v = localStorage.getItem(DR_KEY); if (v) drMissed = JSON.parse(v) || {}; } catch (e) {} }
function drSave(){ try { localStorage.setItem(DR_KEY, JSON.stringify(drMissed)); } catch (e) {} }
function drScore(){ var k = drList.filter(function(i){ return drRight[i]; }).length; document.getElementById('dr-score').textContent = 'Correct: ' + k + ' / ' + drList.length; }
function drillBuild(mode){
    drLoad(); var wrap = document.getElementById('drill-wrap'); wrap.innerHTML = ''; drRight = {}; drTried = {};
    drList = DRILL.map(function(_, i){ return i; }).filter(function(i){ return mode === 'all' || drMissed[i]; });
    if (!drList.length) { wrap.innerHTML = '<div class="idea-box"><p style="margin-bottom:0;">No missed items are saved. Choose All 20 to start a round.</p></div>'; drScore(); return; }
    drList.forEach(function(i, pos){
        var d = DRILL[i], div = document.createElement('div'); div.className = 'dr-item'; div.id = 'dr-' + i;
        var html = '<div class="dr-q"><span class="dr-tag">' + d.tag + '</span>' + (pos + 1) + '. ' + d.q + '</div><div class="dr-row">';
        if (d.type === 'num') html += '<input type="text" class="small" id="dr-in-' + i + '" autocomplete="off" aria-label="Answer" onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"><button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
        else if (d.type === 'qr') html += '<label>q = <input type="text" class="small" id="dr-q-' + i + '" autocomplete="off"></label><label>r = <input type="text" class="small" id="dr-r-' + i + '" autocomplete="off" onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"></label><button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
        else html += '<button class="yn" onclick="drillTF(' + i + ', true, this)">True</button><button class="yn" onclick="drillTF(' + i + ', false, this)">False</button>';
        html += '<button class="quiz-btn" style="background:#E2E2E2;" onclick="drillReveal(' + i + ')">Show solution</button></div><div class="dr-fb" id="dr-fb-' + i + '"></div>';
        div.innerHTML = html; wrap.appendChild(div);
    });
    drScore(); typeset(wrap);
}
function drShow(i, html){ var fb = document.getElementById('dr-fb-' + i); fb.innerHTML = html; fb.classList.add('show'); typeset(fb); }
function drMark(i, ok){
    var item = document.getElementById('dr-' + i);
    if (ok) { item.classList.remove('miss'); item.classList.add('ok'); drRight[i] = true; if (!drTried[i]) { delete drMissed[i]; drSave(); } }
    else { item.classList.remove('ok'); item.classList.add('miss'); drTried[i] = true; drMissed[i] = 1; drSave(); }
    drScore();
}
function drillCheck(i){
    var d = DRILL[i]; if (drRight[i]) return;
    if (d.type === 'num') {
        var v = parseWhole(document.getElementById('dr-in-' + i).value);
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 5 or -3.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + ' Try again, or open the solution.'); }
    } else if (d.type === 'qr') {
        var q = parseWhole(document.getElementById('dr-q-' + i).value), r = parseWhole(document.getElementById('dr-r-' + i).value);
        if (q === null || r === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 5 or -3.'); return; }
        if (q === d.q_ans && r === d.r_ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT.qr + ' Try again, or open the solution.'); }
    }
}
function drillTF(i, choice, btn){
    var d = DRILL[i]; if (drRight[i] || drTried[i]) return;
    btn.classList.add('sel'); var ok = (choice === d.ans); drMark(i, ok); if (ok) drTried[i] = true;
    drShow(i, '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> The statement is ' + (d.ans ? 'true' : 'false') + ': ' + d.sol);
}
function drillReveal(i){
    var d = DRILL[i]; if (!drRight[i]) { drTried[i] = true; drMissed[i] = 1; drSave(); document.getElementById('dr-' + i).classList.add('miss'); }
    drShow(i, '<span class="v">Solution.</span> ' + (d.type === 'tf' ? 'The statement is ' + (d.ans ? 'true' : 'false') + ': ' : '') + d.sol);
}
function drillReset(){ drMissed = {}; drSave(); drillBuild('all'); }

/* quick practice with new numbers */
var qp = { a: 0, n: 0, ans: 0, right: 0, total: 0, done: false };
function qpNew(){
    var n = 3 + Math.floor(Math.random() * 10), neg = Math.random() < 0.5;
    var a = neg ? -(1 + Math.floor(Math.random() * 60)) : (n + Math.floor(Math.random() * 90));
    qp.a = a; qp.n = n; qp.ans = mod(a, n); qp.done = false;
    document.getElementById('qp-q').textContent = fmt(a) + ' mod ' + n + ' = ?';
    document.getElementById('qp-in').value = ''; var fb = document.getElementById('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    var fb = document.getElementById('qp-fb');
    if (qp.done) { qpNew(); return; }
    var v = parseWhole(document.getElementById('qp-in').value);
    if (v === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 5 or 0.'; fb.classList.add('show'); return; }
    var ok = (v === qp.ans), q = fdiv(qp.a, qp.n); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + fmt(qp.a) + ' = ' + par(q) + ' · ' + qp.n + ' + ' + qp.ans + ', and 0 ≤ ' + qp.ans + ' &lt; ' + qp.n + ', so the remainder is ' + qp.ans + '.'
        + (ok ? '' : (v < 0 || v >= qp.n ? ' Check that your answer is from 0 to ' + (qp.n - 1) + '.' : ' Check which multiple of ' + qp.n + ' is at or below ' + fmt(qp.a) + '.'))
        + ' Choose New question for another.';
    fb.classList.add('show');
    document.getElementById('qp-score').textContent = 'Correct: ' + qp.right + ' of ' + qp.total;
}

/* ───────── Proof Builder ───────── */
var pbState = [];
function pbAccepted(p){ return [p.steps.map(function(_, i){ return i; })].concat(p.alt || []); }
function pbIsAccepted(p, order){ return pbAccepted(p).some(function(acc){ return acc.every(function(v, i){ return v === order[i]; }); }); }
function pbInit(){
    var wrap = document.getElementById('pb-wrap');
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
    var st = pbState[pi], ol = document.getElementById('pb-list-' + pi), byId = {};
    Array.prototype.forEach.call(ol.children, function(li){ byId[li.getAttribute('data-si')] = li; });
    st.order.forEach(function(si, pos){
        var li = byId[si]; ol.appendChild(li);
        li.className = 'pb-step' + (st.marks ? (st.marks[pos] ? ' ok' : ' bad') : '');
        var b = li.querySelectorAll('.pb-move button'); b[0].disabled = (pos === 0); b[1].disabled = (pos === st.order.length - 1);
    });
    ol.className = 'pb-list' + (st.solved ? ' solved' : '');
}
function pbFb(pi, html){ var fb = document.getElementById('pb-fb-' + pi); if (!html) { fb.classList.remove('show'); fb.innerHTML = ''; return; } fb.innerHTML = html; fb.classList.add('show'); }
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
    pbApply(pi); pbFb(pi, '<span class="v">One order that works.</span> The reason for each line is shown under it. Choose Shuffle again to try it yourself.');
}

/* ───────── Mastery checklist ───────── */
var MC_KEY = 'lcc-nt1-modular-arithmetic-checklist'; var mcState = {};
function mcLoad(){ try { var v = localStorage.getItem(MC_KEY); if (v) mcState = JSON.parse(v) || {}; } catch (e) {} }
function mcSave(){ try { localStorage.setItem(MC_KEY, JSON.stringify(mcState)); } catch (e) {} }
function mcScore(){ var k = CHECKLIST.filter(function(_, i){ return mcState[i]; }).length; document.getElementById('mc-score').textContent = k + ' of ' + CHECKLIST.length + ' mastered'; document.getElementById('mc-fill').style.width = (100 * k / CHECKLIST.length) + '%'; }
function mcInit(){
    mcLoad(); var wrap = document.getElementById('mc-wrap');
    wrap.innerHTML = CHECKLIST.map(function(c, i){
        return '<label class="mc-item' + (mcState[i] ? ' done' : '') + '" id="mc-' + i + '"><input type="checkbox"' + (mcState[i] ? ' checked' : '') + ' onchange="mcToggle(' + i + ', this.checked)"><span>' + c[1] + '</span><button class="mc-go" onclick="event.preventDefault(); goTab(\'' + c[0] + '\');">Review: tab ' + c[0].slice(1) + '</button></label>';
    }).join('');
    mcScore(); typeset(wrap);
}
function mcToggle(i, on){ if (on) mcState[i] = 1; else delete mcState[i]; mcSave(); document.getElementById('mc-' + i).classList.toggle('done', !!on); mcScore(); }
function mcReset(){ mcState = {}; mcSave(); mcInit(); }

function drawAll(){ cgDraw(); dvDraw(); rcDraw(); arReset(); tbDraw(); partFig(); }
/* the three SVG figures size themselves to their box, so redraw them when a tab opens or the window changes */
function redrawFigs(){ cgDraw(); dvDraw(); partFig(); }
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
window.__verifyHooks = function(){ var r = {};
    cgSet(-2, 5, 7); r.cg1 = document.getElementById('cg-out').textContent;
    cgSet(9, 4, 3); r.cg2 = document.getElementById('cg-out').textContent;
    document.getElementById('dv-a').value = -17; document.getElementById('dv-n').value = 5; dvDraw(); r.dv = document.getElementById('dv-out').textContent;
    document.getElementById('rc-n').value = 7; rcSetN(); rcPick(5); r.rc = document.getElementById('rc-out').textContent;
    document.getElementById('ar-n').value = 7; document.getElementById('ar-a').value = 3; document.getElementById('ar-b').value = 5; arReset(); r.ar = document.getElementById('ar-out').textContent;
    document.getElementById('tb-n').value = 6; tbOp('mul'); r.tb6 = document.getElementById('tb-out').textContent;
    document.getElementById('tb-n').value = 7; tbDraw(); r.tb7 = document.getElementById('tb-out').textContent;
    return r; };
