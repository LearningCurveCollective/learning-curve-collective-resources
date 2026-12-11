
/* ───────── Sheet 2 widgets: divisor finder, factor table, Euclid stepper, method comparison, drill, proof builder, checklist ───────── */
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
function commas(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
function plural(n, one, many){ return n === 1 ? one : many; }
function randInt(lo, hi){ return lo + Math.floor(Math.random() * (hi - lo + 1)); }

/* ───────── number helpers (whole numbers below 2^53) ───────── */
function gcd(a, b){ a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a; }
/* every line of Euclid's algorithm for a and b, as [dividend, divisor, quotient, remainder]; needs b > 0 */
function euclidLines(a, b){ var L = []; for (;;) { var q = Math.floor(a / b), r = a - q * b; L.push([a, b, q, r]); if (r === 0) break; a = b; b = r; } return L; }
function divisors(n){ var lo = [], hi = []; for (var d = 1; d * d <= n; d++) { if (n % d === 0) { lo.push(d); if (d * d !== n) hi.unshift(n / d); } } return lo.concat(hi); }
/* Trial division as the sheet describes it: test 2, then the odd numbers, while the candidate squared is at most
   what is left. A candidate that divides is divided out and tested again. "trials" counts every test. */
function factorTD(n){
    var f = [], trials = 0, d = 2;
    function add(p){ if (f.length && f[f.length - 1][0] === p) f[f.length - 1][1]++; else f.push([p, 1]); }
    while (d * d <= n) { trials++; if (n % d === 0) { n = n / d; add(d); } else { d = (d === 2 ? 3 : d + 2); } }
    if (n > 1) add(n);
    return { f: f, trials: trials };
}
function isPrime(n){ if (n < 2) return false; if (n < 4) return true; if (n % 2 === 0) return false; for (var d = 3; d * d <= n; d += 2) { if (n % d === 0) return false; } return true; }
function facHtml(f, big){ if (!f.length) return '1'; return f.map(function(pe){ return (big ? commas(pe[0]) : pe[0]) + (pe[1] > 1 ? '<sup>' + pe[1] + '</sup>' : ''); }).join(' · '); }
function expOf(f, p){ for (var i = 0; i < f.length; i++) { if (f[i][0] === p) return f[i][1]; } return 0; }

/* ───────── tab 1: divisor finder ───────── */
function dgSet(a, b){ byId('dg-a').value = a; byId('dg-b').value = b; dgDraw(); }
function dgDraw(){
    var a = readInt('dg-a', 1, 999, 252), b = readInt('dg-b', 1, 999, 105), g = gcd(a, b);
    var da = divisors(a), db = divisors(b), com = divisors(g);
    function chips(list){ return list.map(function(d){ return '<span class="dg-chip' + (d === g ? ' g' : (g % d === 0 ? ' com' : '')) + '">' + d + '</span>'; }).join(''); }
    byId('dg-la').textContent = 'Divisors of ' + a + ' (' + da.length + ')';
    byId('dg-ca').innerHTML = chips(da);
    byId('dg-lb').textContent = 'Divisors of ' + b + ' (' + db.length + ')';
    byId('dg-cb').innerHTML = chips(db);
    var html = '<span class="big">gcd(' + a + ', ' + b + ') = ' + g + '</span><br>';
    if (g === 1) html += 'The only number on both lists is 1, so ' + a + ' and ' + b + ' are coprime.'
        + (a > 1 && b > 1 && !isPrime(a) && !isPrime(b) ? '<br><span class="muted">Neither number is prime. Coprime describes the pair: the two numbers share no prime factor.</span>' : '');
    else {
        html += 'On both lists: ' + com.join(', ') + '. The largest is ' + g + '.';
        if (a === b) html += '<br><span class="muted">The two numbers are equal, so every divisor is a common divisor and the GCD is the number itself.</span>';
        else if (g === Math.min(a, b)) html += '<br><span class="muted">' + g + ' divides ' + Math.max(a, b) + ', so the smaller number is the GCD (Theorem 1, fact 4).</span>';
        else html += '<br><span class="muted">The common divisors are exactly the divisors of ' + g + '. Tab 3 proves that this happens for every pair.</span>';
    }
    byId('dg-out').innerHTML = html;
}

/* ───────── tab 2: factor table ───────── */
function faSet(a, b){ byId('fa-a').value = a; byId('fa-b').value = b; faDraw(); }
function faDraw(){
    var a = readInt('fa-a', 2, 9999, 252), b = readInt('fa-b', 2, 9999, 105);
    var A = factorTD(a), B = factorTD(b), primes = [];
    A.f.concat(B.f).forEach(function(pe){ if (primes.indexOf(pe[0]) < 0) primes.push(pe[0]); });
    primes.sort(function(x, y){ return x - y; });
    function line(n, F){ return n + ' = ' + facHtml(F.f) + (F.f.length === 1 && F.f[0][1] === 1 ? ' <span class="muted">(prime)</span>' : '') + ' <span class="muted">after ' + F.trials + plural(F.trials, ' trial division', ' trial divisions') + '</span>'; }
    byId('fa-lines').innerHTML = line(a, A) + '<br>' + line(b, B);
    var rows = '<tr><th>prime</th><th>in ' + a + '</th><th>in ' + b + '</th><th>smaller: GCD</th><th>larger: LCM</th></tr>', gf = [], lf = [], g = 1, l = 1;
    primes.forEach(function(p){
        var e = expOf(A.f, p), f = expOf(B.f, p), mn = Math.min(e, f), mx = Math.max(e, f);
        if (mn > 0) gf.push([p, mn]); lf.push([p, mx]); g *= Math.pow(p, mn); l *= Math.pow(p, mx);
        rows += '<tr><td>' + p + '</td><td>' + e + '</td><td>' + f + '</td><td class="same">' + mn + '</td><td>' + mx + '</td></tr>';
    });
    byId('fa-table').innerHTML = rows;
    var html = '<span class="big">gcd(' + a + ', ' + b + ') = ' + (gf.length ? facHtml(gf) + (gf.length > 1 || gf[0][1] > 1 ? ' = ' + g : '') : '1') + '</span><br>';
    if (!gf.length) html += 'No prime appears in both factorizations, so every smaller exponent is 0 and the numbers are coprime.<br>';
    html += 'lcm(' + a + ', ' + b + ') = ' + facHtml(lf) + ' = ' + commas(l) + '. Check: ' + g + ' · ' + commas(l) + ' = ' + commas(g * l) + ' = ' + a + ' · ' + b + '.';
    html += '<br><span class="muted">Factoring took ' + A.trials + ' + ' + B.trials + ' = ' + (A.trials + B.trials) + ' trial divisions. Euclid\'s algorithm takes ' + euCount(a, b) + ' division ' + plural(euCount(a, b), 'line', 'lines') + ' for this pair (tab 3).</span>';
    byId('fa-out').innerHTML = html;
}
function euCount(a, b){ return euclidLines(Math.max(a, b), Math.min(a, b)).length; }

/* ───────── tab 3: Euclid's algorithm, one line at a time ───────── */
var eu = { a: 252, b: 105, lines: [], shown: 0 };
var EU_COLS = ['#21442B', '#8B5E3C', '#39864E', '#BC6C26', '#5E6C39', '#42260D'];
function euSet(a, b){ byId('eu-a').value = a; byId('eu-b').value = b; euReset(); }
function euReset(){ eu.a = readInt('eu-a', 1, 999, 252); eu.b = readInt('eu-b', 1, 999, 105); eu.lines = euclidLines(eu.a, eu.b); eu.shown = 0; euDraw(); }
function euNext(){ if (eu.shown < eu.lines.length) { eu.shown++; euDraw(); } }
function euAll(){ eu.shown = eu.lines.length; euDraw(); }
function euFig(){
    var svg = byId('eu-svg'); clearEl(svg);
    var long = Math.max(eu.a, eu.b), short = Math.min(eu.a, eu.b);
    var W = boxW(svg); W = W ? Math.max(290, Math.min(700, W)) : 700;
    var pad = 8, top = 8, s = Math.min((W - 2 * pad) / long, 230 / short);
    var rw = long * s, rh = Math.max(short * s, 2), H = Math.round(rh + top + 30), ox = (W - rw) / 2, oy = top;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var reg = { x: 0, y: 0, w: long, h: short };   // the part of the rectangle not yet cut, in number units
    function px(v){ return (v * s).toFixed(2); }
    for (var i = 0; i < eu.shown; i++) {
        var ln = eu.lines[i], B = ln[1], q = ln[2], r = ln[3], last = (r === 0), fill = last ? '#DDA25E' : EU_COLS[i % EU_COLS.length];
        if (q === 0) continue;                      // smaller number first: nothing is cut, the line only swaps the pair
        var alongX = (reg.w >= reg.h), side = B * s;
        if (side < 4) {                             // too small to draw one by one: draw the row of squares as a band
            svg.appendChild(svgEl('rect', { x: ox + reg.x * s, y: oy + reg.y * s, width: px(alongX ? q * B : B), height: Math.max(parseFloat(px(alongX ? B : q * B)), 2), fill: fill, opacity: 0.9 }));
        } else {
            for (var j = 0; j < q; j++) {
                var sx = ox + (reg.x + (alongX ? j * B : 0)) * s, sy = oy + (reg.y + (alongX ? 0 : j * B)) * s;
                svg.appendChild(svgEl('rect', { x: sx.toFixed(2), y: sy.toFixed(2), width: px(B), height: px(B), fill: fill, stroke: 'white', 'stroke-width': side >= 12 ? 1.5 : 0.6 }));
                if (side >= 18) svg.appendChild(svgEl('text', { x: (sx + side / 2).toFixed(1), y: (sy + side / 2 + Math.min(14, side * 0.36) * 0.36).toFixed(1), 'font-size': Math.min(14, side * 0.36).toFixed(1), 'font-weight': 700, fill: last ? '#42260D' : 'white', 'text-anchor': 'middle' }, String(B)));
            }
        }
        if (alongX) { reg.x += q * B; reg.w = r; } else { reg.y += q * B; reg.h = r; }
    }
    if (reg.w > 0 && reg.h > 0) {                    // what is left
        var lw = reg.w * s, lh = reg.h * s;
        svg.appendChild(svgEl('rect', { x: (ox + reg.x * s).toFixed(2), y: (oy + reg.y * s).toFixed(2), width: lw.toFixed(2), height: Math.max(lh, 1).toFixed(2), fill: '#F4F1EA', stroke: '#8B5E3C', 'stroke-width': 1.2, 'stroke-dasharray': '5 3' }));
        var lab = Math.max(reg.w, reg.h) + ' by ' + Math.min(reg.w, reg.h);
        if (lw >= lab.length * 7 + 8 && lh >= 16) svg.appendChild(svgEl('text', { x: (ox + reg.x * s + lw / 2).toFixed(1), y: (oy + reg.y * s + lh / 2 + 4).toFixed(1), 'font-size': 12, 'font-weight': 700, fill: '#8B5E3C', 'text-anchor': 'middle' }, lab));
    }
    svg.appendChild(svgEl('rect', { x: ox.toFixed(2), y: oy, width: rw.toFixed(2), height: rh.toFixed(2), fill: 'none', stroke: '#42260D', 'stroke-width': 1.5 }));
    svg.appendChild(svgEl('text', { x: W / 2, y: H - 9, 'font-size': 12, fill: '#4A4A4A', 'text-anchor': 'middle' }, long + ' by ' + short + ' rectangle' + (eu.shown === eu.lines.length ? ', cut into squares' : '')));
}
function euDraw(){
    euFig();
    var n = eu.shown, total = eu.lines.length, g = eu.lines[total - 1][1];
    var rows = '<tr><th>line</th><th>division line</th><th>what Euclid\'s step says</th></tr>';
    for (var i = 0; i < n; i++) {
        var ln = eu.lines[i], end = (ln[3] === 0);
        rows += '<tr><td>' + (i + 1) + '</td><td><span class="nw">' + ln[0] + ' = ' + ln[2] + ' · ' + ln[1] + ' + ' + ln[3] + '</span></td><td' + (end ? ' class="same"' : '') + '><span class="nw">gcd(' + ln[0] + ', ' + ln[1] + ')</span> <span class="nw">= gcd(' + ln[1] + ', ' + ln[3] + ')</span>' + (end ? ' <span class="nw">= ' + ln[1] + '</span>' : '') + '</td></tr>';
    }
    if (!n) rows += '<tr><td colspan="3" style="color:#7A7A7A;">No lines yet.</td></tr>';
    byId('eu-table').innerHTML = rows;
    byId('eu-next').disabled = (n === total);
    byId('eu-next').style.opacity = (n === total) ? 0.5 : 1;
    var html;
    if (!n) html = '<span class="big">gcd(' + eu.a + ', ' + eu.b + ') = ?</span><br>Choose Next line. The first line divides ' + eu.a + ' by ' + eu.b + '.';
    else {
        var L = eu.lines[n - 1], A = L[0], B = L[1], q = L[2], r = L[3];
        html = '<span class="big">Line ' + n + ': ' + A + ' = ' + q + ' · ' + B + ' + ' + r + '</span><br>';
        if (q === 0) html += 'No square of side ' + B + ' fits inside a side of length ' + A + ', so nothing is cut. This line only swaps the pair: the next line divides ' + B + ' by ' + A + '.';
        else if (r > 0) html += q + plural(q, ' square', ' squares') + ' of side ' + B + plural(q, ' fits', ' fit') + ' along the side of length ' + A + '. A strip ' + B + ' by ' + r + ' is left, so the next line divides ' + B + ' by ' + r + '.'
            + '<br><span class="muted">By Euclid\'s step, gcd(' + A + ', ' + B + ') = gcd(' + B + ', ' + r + '). The pair is smaller and the GCD is unchanged.</span>';
        else html += q + plural(q, ' square', ' squares') + ' of side ' + B + plural(q, ' fills', ' fill') + ' what was left, with nothing over. The remainder is 0, so the algorithm stops.'
            + '<br><span class="ok">gcd(' + eu.a + ', ' + eu.b + ') = ' + g + '</span>, ' + (total > 1 ? 'the last nonzero remainder' : 'the divisor in this line') + '. It took ' + total + plural(total, ' line', ' lines') + '.'
            + '<br><span class="muted">' + (g === 1 ? 'The GCD is 1, so ' + eu.a + ' and ' + eu.b + ' are coprime. No square tile larger than 1 by 1 covers the rectangle exactly.' : 'Every square in the picture has a side that is a multiple of ' + g + ', so ' + g + ' by ' + g + ' tiles cover the whole rectangle exactly.') + '</span>';
    }
    byId('eu-out').innerHTML = html;
}

/* ───────── tab 4: same pair, two methods ───────── */
var raceModeV = 'rand';
function raceLabel(){ byId('race-d-out').textContent = byId('race-d').value; }
function raceMode(m){ raceModeV = m; byId('race-m-rand').classList.toggle('on', m === 'rand'); byId('race-m-hard').classList.toggle('on', m === 'hard'); raceNew(); }
function randPrime(lo, hi, avoid){
    lo = Math.max(2, lo);
    for (var t = 0; t < 4000; t++) { var c = randInt(lo, hi); if (avoid.indexOf(c) < 0 && isPrime(c)) return c; }
    for (var c2 = lo; c2 <= hi; c2++) { if (avoid.indexOf(c2) < 0 && isPrime(c2)) return c2; }
    return 0;
}
function racePair(d, mode){
    var lo = Math.pow(10, d - 1), hi = Math.pow(10, d) - 1, a, b;
    if (mode === 'hard') {
        for (var t = 0; t < 200; t++) {
            var hd = Math.ceil(d / 2), p = randPrime(Math.pow(10, hd - 1), Math.pow(10, hd) - 1, []);
            var q = randPrime(Math.ceil(lo / p), Math.floor(hi / p), [p]), r = q ? randPrime(Math.ceil(lo / p), Math.floor(hi / p), [p, q]) : 0;
            if (p && q && r) { a = p * q; b = p * r; break; }
        }
    }
    if (!a) {
        if (d >= 3 && Math.random() < 0.5) { var g = randInt(2, d >= 4 ? 99 : 9); a = g * randInt(Math.ceil(lo / g), Math.floor(hi / g)); do { b = g * randInt(Math.ceil(lo / g), Math.floor(hi / g)); } while (b === a); }
        else { a = randInt(lo, hi); do { b = randInt(lo, hi); } while (b === a); }
    }
    return a >= b ? [a, b] : [b, a];
}
function raceCompute(a, b){ var A = factorTD(a), B = factorTD(b), L = euclidLines(a, b); return { A: A, B: B, t: A.trials + B.trials, lines: L.length, g: L[L.length - 1][1] }; }
function raceNew(){
    raceLabel();
    var d = readInt('race-d', 2, 14, 6), pair = racePair(d, raceModeV), a = pair[0], b = pair[1], R = raceCompute(a, b);
    byId('race-pair').innerHTML = 'a = ' + commas(a) + '<br>b = ' + commas(b);
    byId('race-table').innerHTML = '<tr><th>method</th><th>work</th><th>what it found</th></tr>'
        + '<tr><td class="l">Factoring by trial division</td><td><span class="nw">' + commas(R.A.trials) + ' + ' + commas(R.B.trials) + '</span> <span class="nw">= ' + commas(R.t) + '</span> trial divisions</td><td class="l">a = ' + facHtml(R.A.f, true) + '<br>b = ' + facHtml(R.B.f, true) + '</td></tr>'
        + '<tr><td class="l">Euclid\'s algorithm</td><td class="same">' + R.lines + ' division ' + plural(R.lines, 'line', 'lines') + '</td><td class="l">gcd = ' + commas(R.g) + '</td></tr>';
    var ratio = R.t / R.lines, html = '<span class="big">' + commas(R.t) + plural(R.t, ' trial division', ' trial divisions') + ' against ' + R.lines + ' division ' + plural(R.lines, 'line', 'lines') + '</span><br>'
        + 'Both methods give gcd(a, b) = ' + commas(R.g) + (R.g === 1 ? ', so this pair is coprime' : '') + '. For a pair of ' + d + '-digit numbers, Lamé\'s theorem allows at most ' + (5 * d) + ' lines.';
    if (ratio >= 3) html += '<br><span class="muted">Factoring took about ' + commas(Math.round(ratio)) + ' times as many steps as Euclid here. Each step is one division.</span>';
    else html += '<br><span class="muted">With numbers this small, or with small prime factors, the two counts are close. Try more digits, or products of two primes.</span>';
    byId('race-out').innerHTML = html;
}

/* ───────── GCD Drill ───────── */
var DR_KEY = 'lcc-nt2-gcd-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
        if (d.type === 'num') html += '<input type="text" class="small" id="dr-in-' + i + '" autocomplete="off" aria-label="Answer" onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"><button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
        else if (d.type === 'qr') html += '<label>q = <input type="text" class="small" id="dr-q-' + i + '" autocomplete="off"></label><label>r = <input type="text" class="small" id="dr-r-' + i + '" autocomplete="off" onkeydown="if(event.key===\'Enter\'){drillCheck(' + i + ');}"></label><button class="quiz-btn" onclick="drillCheck(' + i + ')">Check</button>';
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
    if (d.type === 'num') {
        var v = parseWhole(byId('dr-in-' + i).value);
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 6 or 180.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + ' Try again, or open the solution.'); }
    } else if (d.type === 'qr') {
        var q = parseWhole(byId('dr-q-' + i).value), r = parseWhole(byId('dr-r-' + i).value);
        if (q === null || r === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 3 and 95.'); return; }
        if (q === d.q_ans && r === d.r_ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT.qr + ' Try again, or open the solution.'); }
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

/* quick practice with new numbers */
var qp = { a: 0, b: 0, ans: 0, right: 0, total: 0, done: false };
var QP_G = [1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 18, 21];
function qpNew(){
    var g = QP_G[randInt(0, QP_G.length - 1)], top = Math.floor(399 / g), m, n;
    do { m = randInt(2, top); n = randInt(2, top); } while (m === n || g * m < 10 || g * n < 10);
    qp.a = g * Math.max(m, n); qp.b = g * Math.min(m, n); qp.ans = gcd(qp.a, qp.b); qp.done = false;
    byId('qp-q').textContent = 'gcd(' + qp.a + ', ' + qp.b + ') = ?';
    byId('qp-in').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var v = parseWhole(byId('qp-in').value);
    if (v === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 6 or 1.'; fb.classList.add('show'); return; }
    var ok = (v === qp.ans); qp.total++; if (ok) qp.right++; qp.done = true;
    var lines = euclidLines(qp.a, qp.b).map(function(l){ return '<span class="nw">' + l[0] + ' = ' + l[2] + ' · ' + l[1] + ' + ' + l[3] + '</span>'; }).join(', then ');
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + lines + '. The last nonzero remainder is ' + qp.ans + ', so the GCD is ' + qp.ans + '.'
        + (ok ? '' : (v > 0 && qp.a % v === 0 && qp.b % v === 0 ? ' Your answer divides both numbers, but a larger number does too.' : ' Check that your answer divides both numbers.'))
        + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt2-gcd-euclid-checklist'; var mcState = {};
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

function drawAll(){ dgDraw(); faDraw(); euReset(); raceNew(); }
/* the rectangle figure sizes itself to its box, so redraw it when a tab opens or the window changes */
function redrawFigs(){ euFig(); }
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
window.__nt2 = { gcd: gcd, euclidLines: euclidLines, factorTD: factorTD, divisors: divisors, racePair: racePair, raceCompute: raceCompute, isPrime: isPrime };
window.__verifyHooks = function(){ var r = {};
    dgSet(252, 105); r.dg1 = byId('dg-out').textContent; r.dgChips = byId('dg-ca').textContent + ' | ' + byId('dg-cb').textContent;
    dgSet(8, 15); r.dg2 = byId('dg-out').textContent;
    faSet(252, 105); r.fa1 = byId('fa-lines').textContent + ' || ' + byId('fa-out').textContent;
    faSet(8633, 7387); r.fa2 = byId('fa-lines').textContent + ' || ' + byId('fa-out').textContent;
    faSet(252, 105);
    euSet(252, 105); r.eu0 = byId('eu-out').textContent; euNext(); r.eu1 = byId('eu-out').textContent; euAll(); r.eu3 = byId('eu-out').textContent; r.euT = byId('eu-table').textContent;
    euSet(105, 252); euNext(); r.euSwap = byId('eu-out').textContent;
    euSet(252, 105);
    var R = raceCompute(8633, 7387); r.race = [R.A.trials, R.B.trials, R.lines, R.g];
    return r; };
