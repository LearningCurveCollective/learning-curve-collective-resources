/* ───────── Sheet 5 widgets: row explorer, linear congruence solver, multiplication table, inverse pairs, drill, proof builder, checklist ───────── */
function byId(id){ return document.getElementById(id); }
function typeset(el){ try { if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise(el ? [el] : undefined).catch(function(){}); } catch (e) {} }
function parseWhole(s){ s = String(s).replace(/−/g, '-').replace(/[\s,]+/g, ''); if (!/^[+-]?\d+$/.test(s)) return null; return parseInt(s, 10); }
function plural(n, one, many){ return n === 1 ? one : many; }
function randInt(lo, hi){ return lo + Math.floor(Math.random() * (hi - lo + 1)); }
function nw(s){ return '<span class="nw">' + s + '</span>'; }
/* a list in words: "2", "2 and 3", "2, 3 and 5" */
function listAnd(a){ return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
/* five digits or more get separators, as in the sheet: 2001 and 30,031 */
function fmt(n){ var s = String(Math.abs(n)); if (Math.abs(n) >= 10000) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, ','); return (n < 0 ? '−' : '') + s; }
function clampInt(v, lo, hi, dflt){ v = parseWhole(v); if (v === null) return dflt; return Math.min(hi, Math.max(lo, v)); }

/* ───────── number helpers (whole numbers far below 2^53) ───────── */
function gcd(a, b){ a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a; }
function mod(a, n){ return ((a % n) + n) % n; }
function isPrime(n){ if (n < 2) return false; for (var d = 2; d * d <= n; d++) { if (n % d === 0) return false; } return true; }
/* rows [k, r_k, q_k, x_k, y_k] of the extended Euclidean table for the pair (a, b), as in Sheet 3; q_k is null in row 0 and in the last row */
function xtRows(a, b){
    var rows = [[0, a, null, 1, 0], [1, b, null, 0, 1]];
    while (rows[rows.length - 1][1] !== 0) {
        var p = rows[rows.length - 2], c = rows[rows.length - 1], q = Math.floor(p[1] / c[1]);
        c[2] = q; rows.push([c[0] + 1, p[1] - q * c[1], null, p[3] - q * c[3], p[4] - q * c[4]]);
    }
    return rows;
}
/* the inverse of a modulo n from 0 to n - 1, or -1 when gcd(a, n) is not 1 */
function modInv(a, n){ a = mod(a, n); if (n < 2 || gcd(a, n) !== 1) return -1; if (n === 2) return a; var r = xtRows(n, a); return mod(r[r.length - 2][4], n); }
function units(n){ var out = []; for (var a = 1; a < n; a++) { if (gcd(a, n) === 1) out.push(a); } return out; }
function zeroDivs(n){ var out = []; for (var a = 1; a < n; a++) { if (gcd(a, n) > 1) out.push(a); } return out; }
function factMod(n){ var p = 1; for (var k = 2; k < n; k++) p = (p * k) % n; return p; }
/* the extended table as HTML, the markup of the sheet's own tables */
function xtHtml(a, b){
    var rows = xtRows(a, b), last = rows.length - 2;
    var h = '<div class="tbl-wrap"><table class="rep xt"><tr><th>k</th><th>q<sub>k</sub></th><th>r<sub>k</sub></th><th>x<sub>k</sub></th><th>y<sub>k</sub></th><th class="chk">check: ' + a + '·x<sub>k</sub> + ' + b + '·y<sub>k</sub></th></tr>';
    rows.forEach(function(r){
        h += '<tr' + (r[0] === last ? ' class="ans"' : (r[1] === 0 ? ' class="zero"' : '')) + '><td>' + r[0] + '</td><td>' + (r[2] === null ? '' : r[2]) + '</td><td>' + fmt(r[1]) + '</td><td>' + fmt(r[3]) + '</td><td>' + fmt(r[4]) + '</td><td class="chk">' + nw(a + '(' + fmt(r[3]) + ') + ' + b + '(' + fmt(r[4]) + ') = ' + fmt(r[1])) + '</td></tr>';
    });
    return h + '</table></div>';
}
/* "a · x = ax = q · n + r" with the division written out */
function divLine(a, x, n){ var p = a * x, q = Math.floor(p / n), r = p - q * n; return nw(a + ' · ' + x + ' = ' + fmt(p)) + (p >= n ? ' ' + nw('= ' + fmt(q) + ' · ' + n + (r ? ' + ' + r : '')) : ''); }

/* ───────── tab 1: one row of the times table ───────── */
var rw = { a: 3, n: 7, note: '' };
function rwSet(a, n){ rw.a = a; rw.n = n; rw.note = ''; byId('rw-a').value = a; byId('rw-n').value = n; rwDraw(); }
function rwRead(){
    var n = clampInt(byId('rw-n').value, 2, 30, 7), a = clampInt(byId('rw-a').value, -999, 999, 3), a0 = mod(a, n);
    rw.note = (a !== a0) ? 'The page reduced a = ' + fmt(a) + ' to ' + a0 + ' modulo ' + n + ', since the row of a class depends only on the class. ' : '';
    rw.a = a0; rw.n = n; byId('rw-a').value = a0; byId('rw-n').value = n; rwDraw();
}
function rwDraw(){
    var a = rw.a, n = rw.n, h = '', x, inv = -1, g = gcd(a, n);
    for (x = 0; x < n; x++) {
        var p = (a * x) % n, c = p === 1 ? ' one' : (p === 0 && x > 0 ? ' zero' : '');
        if (p === 1 && inv < 0) inv = x;
        h += '<div class="rw-cell' + c + '"><span class="rx">' + x + '</span><span class="rp">' + p + '</span></div>';
    }
    byId('rw-grid').innerHTML = h;
    var out;
    if (a === 0) out = '<span class="big">0 has no inverse modulo ' + n + '</span><br>Every product 0 · x is 0, so the row never shows a 1. The class 0 is left out of the definitions of unit and zero divisor.';
    else if (g === 1) {
        out = '<span class="big">' + a + '<sup>−1</sup> = ' + inv + ' modulo ' + n + '</span><br>' + divLine(a, inv, n) + ', so ' + nw(a + ' · ' + inv + ' ≡ 1 (mod ' + n + ')') + '. '
            + 'Since gcd(' + a + ', ' + n + ') = 1, Theorem 1 promised an inverse, and Theorem 2 says there is only one: <span class="ok">the row has exactly one 1.</span>'
            + (inv === a ? ' Here ' + a + ' is its own inverse.' : ' Also ' + inv + '<sup>−1</sup> = ' + a + ', by the same product.');
    } else {
        var seen = [], b = n / g;
        for (x = 0; x < n; x++) { var v = (a * x) % n; if (seen.indexOf(v) < 0) seen.push(v); }
        seen.sort(function(u, v){ return u - v; });
        out = '<span class="big">' + a + ' has no inverse modulo ' + n + '</span><br>gcd(' + a + ', ' + n + ') = ' + g + '. Every product ' + a + ' · x is a multiple of ' + g + ', and so is its remainder, so the row shows only ' + listAnd(seen) + ': <span class="no">the 1 never appears</span> (Theorem 1). '
            + 'The red cells show ' + nw(a + ' · ' + b + ' = ' + (a * b)) + ' ≡ 0 with ' + b + ' ≠ 0: ' + a + ' is a zero divisor modulo ' + n + ' (tab 3).';
    }
    byId('rw-out').innerHTML = rw.note + out;
}

/* ───────── tab 2: solve ax ≡ b (mod n) ───────── */
var lc = { a: 17, b: 5, n: 60, note: '' };
function lcSet(a, b, n){ lc.a = a; lc.b = b; lc.n = n; lc.note = ''; byId('lc-a').value = a; byId('lc-b').value = b; byId('lc-n').value = n; lcDraw(); }
function lcRead(){
    var n = clampInt(byId('lc-n').value, 2, 999, 60), a = clampInt(byId('lc-a').value, -999, 999, 17), b = clampInt(byId('lc-b').value, -999, 999, 5);
    var a0 = mod(a, n), b0 = mod(b, n), notes = [];
    if (a !== a0) notes.push('a = ' + fmt(a) + ' was reduced to ' + a0);
    if (b !== b0) notes.push('b = ' + fmt(b) + ' was reduced to ' + b0);
    lc.note = notes.length ? 'Modulo ' + n + ', ' + listAnd(notes) + '. ' : '';
    lc.a = a0; lc.b = b0; lc.n = n; byId('lc-a').value = a0; byId('lc-b').value = b0; byId('lc-n').value = n; lcDraw();
}
/* the solution data for ax ≡ b (mod n): g, whether solvable, the reduced congruence, the inverse used, and the solutions */
function lcSolve(a, b, n){
    var g = gcd(a, n), r = { a: a, b: b, n: n, g: g, ok: b % g === 0, sols: [] };
    if (!r.ok) return r;
    r.a1 = a / g; r.b1 = b / g; r.n1 = n / g;
    r.inv = r.n1 === 1 ? 0 : modInv(r.a1, r.n1);
    r.x0 = r.n1 === 1 ? 0 : (r.inv * r.b1) % r.n1;
    for (var k = 0; k < g; k++) r.sols.push(r.x0 + k * r.n1);
    return r;
}
function lcDraw(){
    var a = lc.a, b = lc.b, n = lc.n, s = lcSolve(a, b, n), g = s.g, out, tbl = '';
    var cong = nw(a + 'x ≡ ' + b + ' (mod ' + n + ')');
    if (!s.ok) {
        out = '<span class="big">' + cong + ' has no solution</span><br>g = gcd(' + a + ', ' + n + ') = ' + g + ', and ' + g + ' does not divide ' + b + '. By Theorem 5 there is no solution: every value of ' + nw(a + 'x − ' + n + 'y') + ' is a multiple of ' + g + ', and ' + b + ' is not.';
    } else {
        out = '<span class="big">' + cong + ': ' + g + ' ' + plural(g, 'solution', 'solutions') + ' modulo ' + n + '</span><br>';
        if (a === 0) out += 'g = gcd(0, ' + n + ') = ' + n + ', which divides b = 0. Every class is a solution: 0 · x = 0 for all x.';
        else {
            out += 'g = gcd(' + a + ', ' + n + ') = ' + g + (g === 1 ? ', so Theorem 4 applies: exactly one solution, ' + nw('x ≡ ' + a + '<sup>−1</sup> · ' + b) + '. ' : ', and ' + g + ' divides ' + b + ', so Theorem 5 gives exactly ' + g + ' solutions. ');
            if (g > 1) out += 'Divide by ' + g + ': ' + nw(s.a1 + 'x ≡ ' + s.b1 + ' (mod ' + s.n1 + ')') + ', with gcd(' + s.a1 + ', ' + s.n1 + ') = 1. ';
            if (s.n1 === 1) out += 'Modulo 1 every integer is 0, so x<sub>0</sub> = 0. ';
            else if (s.a1 === 1) out += 'The coefficient is already 1, so x<sub>0</sub> = ' + s.x0 + '. ';
            else {
                out += 'The extended Euclidean algorithm on (' + s.n1 + ', ' + s.a1 + ') gives ' + s.a1 + '<sup>−1</sup> = ' + s.inv + ' modulo ' + s.n1 + ' (' + divLine(s.a1, s.inv, s.n1) + '). ';
                out += 'So x<sub>0</sub> ≡ ' + s.inv + ' · ' + s.b1 + ' = ' + fmt(s.inv * s.b1) + ' ≡ ' + s.x0 + ' (mod ' + s.n1 + '). ';
                tbl = xtHtml(s.n1, s.a1);
            }
            if (g > 1) out += 'Add multiples of ' + s.n1 + ' to reach every class modulo ' + n + '. ';
        }
        out += '<br><span class="ok">x ≡ ' + s.sols.join(', ') + ' (mod ' + n + ')</span>';
        if (a !== 0) {
            var shown = s.sols.slice(0, 3).map(function(x){ var p = a * x, q = Math.floor(p / n), r = p - q * n; return nw(a + ' · ' + x + ' = ' + fmt(p) + ' = ' + fmt(q) + ' · ' + n + (r ? ' + ' + r : '')); });
            out += '<br><span class="muted">Check: ' + shown.join('; ') + (s.sols.length > 3 ? '; and the same for the rest' : '') + '.</span>';
        }
    }
    byId('lc-out').innerHTML = lc.note + out;
    byId('lc-table').innerHTML = tbl;
}

/* ───────── tab 3: the multiplication table modulo n ───────── */
var mt = { n: 7, sel: null };
function mtSet(n){ mt.n = n; mt.sel = null; mtDraw(); }
function mtPick(a, b){ mt.sel = [a, b]; mtDraw(); }
function mtDraw(){
    var n = mt.n, chips = '', h, a, b;
    for (var c = 2; c <= 13; c++) chips += '<button class="chip-btn' + (c === n ? ' on' : '') + '" onclick="mtSet(' + c + ')">' + c + '</button>';
    byId('mt-chips').innerHTML = chips;
    h = '<tr><th class="corner">×</th>'; for (b = 1; b < n; b++) h += '<th>' + b + '</th>'; h += '</tr>';
    for (a = 1; a < n; a++) {
        h += '<tr><th class="' + (gcd(a, n) === 1 ? 'u' : 'z') + '">' + a + '</th>';
        for (b = 1; b < n; b++) {
            var p = (a * b) % n, cls = p === 1 ? 'one' : (p === 0 ? 'zero' : '');
            if (mt.sel && mt.sel[0] === a && mt.sel[1] === b) cls += ' sel';
            h += '<td' + (cls.trim() ? ' class="' + cls.trim() + '"' : '') + ' onclick="mtPick(' + a + ', ' + b + ')">' + p + '</td>';
        }
        h += '</tr>';
    }
    byId('mt-table').innerHTML = h;
    var U = units(n), Z = zeroDivs(n), out;
    if (isPrime(n)) out = '<span class="big">' + n + ' is prime: every nonzero class is a unit</span><br>Every row has a 1, and no product is 0. Modulo ' + n + ', ' + (n === 2 ? 'the only nonzero class is 1, which is its own inverse' : 'the ' + U.length + ' classes 1 to ' + (n - 1) + ' all have inverses') + ' (Theorem 7). A product of two nonzero classes is never 0.';
    else out = '<span class="big">' + n + ' is composite: ' + U.length + ' ' + plural(U.length, 'unit', 'units') + ' and ' + Z.length + ' zero ' + plural(Z.length, 'divisor', 'divisors') + '</span><br>Units (rows with a 1): ' + U.join(', ') + '. Zero divisors (rows with a 0): ' + Z.join(', ') + '. Each nonzero class is one or the other (Theorem 6), and the zero divisors are the classes that share a factor with ' + n + '.';
    if (mt.sel) {
        a = mt.sel[0]; b = mt.sel[1]; var p = (a * b) % n;
        out += '<br><span class="muted">Selected: ' + divLine(a, b, n) + ', so ' + nw(a + ' · ' + b + ' ≡ ' + p + ' (mod ' + n + ')') + '.'
            + (p === 1 ? ' So ' + b + ' is the inverse of ' + a + (a === b ? ': it is its own inverse.' : ', and ' + a + ' is the inverse of ' + b + '.') : '')
            + (p === 0 ? ' A product of two nonzero classes is 0: ' + a + ' and ' + b + ' are zero divisors.' : '') + '</span>';
    }
    byId('mt-out').innerHTML = out;
}

/* ───────── tab 4: pair each class with its inverse ───────── */
var WP_BASE = [5, 7, 11, 13, 4, 8, 12, 15];
var wp = { n: 11 };
function wpSet(n){ wp.n = n; byId('wp-n').value = n; wpDraw(); }
function wpRead(){ wp.n = clampInt(byId('wp-n').value, 2, 30, 11); byId('wp-n').value = wp.n; wpDraw(); }
/* the inverse pairs modulo n: pairs [a, a^-1] with a < a^-1, the self-inverse units, and the zero divisors */
/* two different factors below n whose product is a multiple of n: c and n/c, or c and 2c when n = c^2 (n composite, n > 4) */
function zeroPair(n){ var c = 2; while (n % c) c++; var d = n / c; return c === d ? [c, 2 * c] : [c, d]; }
function wpPairs(n){
    var r = { pairs: [], self: [], zd: zeroDivs(n) };
    for (var a = 1; a < n; a++) { if (gcd(a, n) !== 1) continue; var i = modInv(a, n); if (i === a) r.self.push(a); else if (a < i) r.pairs.push([a, i]); }
    return r;
}
function wpDraw(){
    var n = wp.n, P = wpPairs(n), h = '', chips = '';
    WP_BASE.forEach(function(c){ chips += '<button class="chip-btn' + (c === n ? ' on' : '') + '" onclick="wpSet(' + c + ')">' + c + '</button>'; });
    byId('wp-chips').innerHTML = chips;
    P.self.forEach(function(a){ h += '<span class="wp-chip self">' + a + ' · ' + a + ' = ' + (a * a) + ' ≡ 1</span>'; });
    P.pairs.forEach(function(pr){ h += '<span class="wp-chip">' + pr[0] + ' · ' + pr[1] + ' = ' + (pr[0] * pr[1]) + ' ≡ 1</span>'; });
    P.zd.forEach(function(a){ h += '<span class="wp-chip zd">' + a + ': no inverse</span>'; });
    byId('wp-list').innerHTML = h;
    var f = factMod(n), out, zp = zeroPair(n);
    var prodWords = n === 2 ? '1' : '1 · 2 · ⋯ · ' + (n - 1);
    if (isPrime(n)) {
        out = '<span class="big">' + n + ' is prime: ' + (n - 1) + '! ≡ ' + f + ' ≡ −1 (mod ' + n + ')</span><br>'
            + (n <= 3 ? 'The product ' + prodWords + ' is ' + factMod(n) + ', and ' + f + ' ≡ −1 modulo ' + n + '. ' : 'The classes 2 to ' + (n - 2) + ' form ' + P.pairs.length + ' ' + plural(P.pairs.length, 'pair', 'pairs') + ', each with product ≡ 1, so their product is ≡ 1. ')
            + 'Only ' + listAnd(P.self) + (P.self.length === 1 ? ' is its' : ' are their') + ' own inverse (Theorem 8). What is left is ' + (n === 2 ? '1 ≡ −1' : '1 · ' + (n - 1) + ' ≡ −1') + ': <span class="ok">Wilson\'s theorem.</span>';
    } else {
        out = '<span class="big">' + n + ' is composite: ' + (n - 1) + '! ≡ ' + f + ' (mod ' + n + ')</span><br>'
            + 'The ' + P.zd.length + ' zero ' + plural(P.zd.length, 'divisor', 'divisors') + ' ' + listAnd(P.zd) + ' ' + plural(P.zd.length, 'has', 'have') + ' no inverse, so the pairing breaks down. '
            + (P.self.length > 2 ? 'And ' + P.self.length + ' classes are their own inverse, ' + listAnd(P.self) + ', where a prime modulus allows only 1 and ' + (n - 1) + '. ' : '')
            + (n === 4 ? 'The product 1 · 2 · 3 = 6 ≡ 2 modulo 4: the one composite exception to "the product is 0".' : 'The product ' + prodWords + ' contains ' + zp[0] + ' and ' + zp[1] + ', whose product ' + (zp[0] * zp[1]) + ' is ' + (zp[0] * zp[1] === n ? n : 'a multiple of ' + n) + ', so it is ≡ 0 (the converse of Wilson\'s theorem in tab 4).');
    }
    byId('wp-out').innerHTML = out;
}

/* ───────── Inverses Drill ───────── */
var DR_KEY = 'lcc-nt5-inverses-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 5 or 13.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
        return;
    }
    var p = parseWhole(byId('dr-p-' + i).value), q = parseWhole(byId('dr-q-' + i).value);
    if (p === null || q === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 2 and 2.'); return; }
    if (p === d.ans[0] && q === d.ans[1]) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
    else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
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

/* quick practice with new numbers: the inverse of a modulo n, for a coprime pair with n from 7 to 40 */
var qp = { a: 0, n: 0, right: 0, total: 0, done: false };
function qpNew(){
    var n, a;
    do { n = randInt(7, 40); a = randInt(2, n - 2); } while (gcd(a, n) !== 1);
    qp.a = a; qp.n = n; qp.done = false;
    byId('qp-q').textContent = 'a = ' + a + ', n = ' + n;
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the explanation: the product that shows the inverse, and the Euclid lines that find it */
function qpWhy(a, n){
    var inv = modInv(a, n), rows = xtRows(n, a), g = rows[rows.length - 2];
    return 'gcd(' + a + ', ' + n + ') = 1, so an inverse exists. ' + divLine(a, inv, n) + ', so ' + a + '<sup>−1</sup> = ' + inv + ' modulo ' + n + '. From the extended Euclidean algorithm: ' + nw(n + '(' + fmt(g[3]) + ') + ' + a + '(' + fmt(g[4]) + ') = 1') + ', and ' + fmt(g[4]) + ' ≡ ' + inv + ' (mod ' + n + ').';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 5.'; fb.classList.add('show'); return; }
    var ans = modInv(qp.a, qp.n), ok = (mod(x, qp.n) === ans); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + (ok && x !== ans ? 'Your answer ' + fmt(x) + ' is congruent to ' + ans + ' modulo ' + qp.n + ', the class from 0 to ' + (qp.n - 1) + '. ' : '') + qpWhy(qp.a, qp.n) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt5-inverses-checklist'; var mcState = {};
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

function drawAll(){ rwDraw(); lcDraw(); mtDraw(); wpDraw(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt5 = { gcd: gcd, mod: mod, isPrime: isPrime, xtRows: xtRows, modInv: modInv, units: units, zeroDivs: zeroDivs, factMod: factMod, lcSolve: lcSolve, wpPairs: wpPairs, qpWhy: qpWhy, rw: rw, lc: lc, mt: mt, wp: wp };
window.__verifyHooks = function(){ var r = {};
    rwSet(3, 7); r.rw37 = byId('rw-out').textContent; rwSet(4, 8); r.rw48 = byId('rw-out').textContent; rwSet(6, 15); r.rw615 = byId('rw-out').textContent; rwSet(0, 9); r.rw09 = byId('rw-out').textContent; rwSet(3, 7);
    lcSet(17, 5, 60); r.lc1 = byId('lc-out').textContent + ' | ' + byId('lc-table').textContent; lcSet(6, 9, 15); r.lc2 = byId('lc-out').textContent; lcSet(6, 7, 15); r.lc3 = byId('lc-out').textContent; lcSet(12, 18, 30); r.lc4 = byId('lc-out').textContent; lcSet(17, 5, 60);
    mtSet(6); r.mt6 = byId('mt-out').textContent; mtSet(7); r.mt7 = byId('mt-out').textContent; mtPick(3, 5); r.mtSel = byId('mt-out').textContent; mtSet(7);
    wpSet(11); r.wp11 = byId('wp-out').textContent + ' | ' + byId('wp-list').textContent; wpSet(8); r.wp8 = byId('wp-out').textContent; wpSet(4); r.wp4 = byId('wp-out').textContent; wpSet(11);
    return r; };
