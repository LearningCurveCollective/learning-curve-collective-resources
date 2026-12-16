/* ───────── Sheet 7 widgets: multiply the units, powers, orders, square and multiply, the Fermat test, drill, proof builder, checklist ───────── */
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
function isPrime(n){ if (n < 2) return false; for (var d = 2; d * d <= n; d++) { if (n % d === 0) return false; } return true; }
/* the prime-power form of n as pairs [p, e], primes in increasing order; factorize(1) is empty */
function factorize(n){
    var out = [], d = 2;
    while (d * d <= n) { if (n % d === 0) { var e = 0; while (n % d === 0) { n = n / d; e++; } out.push([d, e]); } d++; }
    if (n > 1) out.push([n, 1]);
    return out;
}
/* phi(n) from the prime-power form: the product of p^e - p^(e-1) */
function phi(n){ var r = 1; factorize(n).forEach(function(f){ var pe = Math.pow(f[0], f[1]); r *= pe - pe / f[0]; }); return r; }
function divisors(n){ var out = []; for (var d = 1; d <= n; d++) { if (n % d === 0) out.push(d); } return out; }

/* the units modulo n, for n >= 2 */
function units(n){ var out = []; for (var a = 1; a < n; a++) { if (gcd(a, n) === 1) out.push(a); } return out; }
/* a^e modulo n by square and multiply; every product stays below n * n, far below 2^53 for n up to 9999 */
function powMod(a, e, n){ var r = 1 % n, b = a % n; while (e > 0) { if (e % 2 === 1) r = (r * b) % n; b = (b * b) % n; e = Math.floor(e / 2); } return r; }
/* the order of the unit a modulo n: the smallest k >= 1 with a^k = 1 */
function order(a, n){ var k = 1, v = a % n; while (v !== 1) { v = (v * a) % n; k++; } return k; }
/* a^1, ..., a^k reduced modulo n */
function powersOf(a, n, k){ var out = [], v = 1; for (var i = 0; i < k; i++) { v = (v * a) % n; out.push(v); } return out; }
function binary(e){ return e.toString(2); }
/* e as a sum of different powers of 2, largest first: 8 + 4 + 1 */
function binSum(e){ var out = [], b = binary(e); for (var i = 0; i < b.length; i++) { if (b.charAt(i) === '1') out.push(fmt(Math.pow(2, b.length - 1 - i))); } return out.join(' + '); }
function sup(base, e){ return base + '<sup>' + e + '</sup>'; }
function prodHtml(n){ var out = []; factorize(n).forEach(function(f){ for (var i = 0; i < f[1]; i++) out.push(f[0]); }); return out.join(' · '); }

/* ───────── tab 1: multiply every unit modulo n by a ───────── */
var mu = { n: 7, a: 3 };
function muSet(n, a){ mu.n = n; mu.a = a; byId('mu-n').value = n; byId('mu-a').value = a; muDraw(); }
function muRead(){ mu.n = clampInt(byId('mu-n').value, 2, 60, 7); mu.a = clampInt(byId('mu-a').value, 1, Math.max(1, mu.n - 1), 1); byId('mu-n').value = mu.n; byId('mu-a').value = mu.a; muDraw(); }
function muDraw(){
    var n = mu.n, a = mu.a, U = units(n), g = gcd(a, n), h = '', R = [], seen = {}, distinct = 0, out;
    U.forEach(function(u){
        var v = (a * u) % n; R.push(v); if (!seen[v]) { seen[v] = 1; distinct++; }
        h += '<span class="rw-cell ' + (gcd(v, n) === 1 ? 'unit' : 'zero') + '"><span class="rx">' + u + '</span><span class="rp">' + v + '</span></span>';
    });
    byId('mu-grid').innerHTML = h;
    var list = U.length <= 24 ? ': ' + R.join(', ') : '';
    if (g === 1) {
        out = '<span class="big">The bottom row is the top row, rearranged</span><br>' + nw('gcd(' + a + ', ' + n + ') = 1') + ', so ' + a + ' is a unit modulo ' + n + '. There ' + plural(U.length, 'is ', 'are ') + nw('φ(' + n + ') = ' + U.length) + ' ' + plural(U.length, 'unit', 'units') + '. The remainders of ' + nw(a + ' · u') + ' are ' + plural(U.length, 'that unit again', 'the same ' + U.length + ' units') + list + '. <span class="ok">Each unit appears exactly once</span> (Theorem 1), so the product of the bottom row is congruent to the product of the top row.'
            + (a === 1 ? ' With a = 1 nothing moves.' : '');
    } else {
        out = '<span class="big">The bottom row is not a rearrangement</span><br>' + nw('gcd(' + a + ', ' + n + ') = ' + g) + ', so ' + a + ' is not a unit modulo ' + n + '. Every product ' + nw(a + ' · u') + ' is a multiple of ' + g + ', and so is its remainder modulo ' + n + ', because ' + g + ' divides ' + n + '. <span class="no">None of the remainders is a unit</span>' + list + '. The ' + U.length + ' ' + plural(U.length, 'cell holds', 'cells hold') + ' only ' + distinct + ' different ' + plural(distinct, 'value', 'values') + '. Theorem 1 needs ' + nw('gcd(a, n) = 1') + '.';
    }
    byId('mu-out').innerHTML = out;
}

/* ───────── tab 2: the powers of a modulo n ───────── */
var pw = { n: 10, a: 3 };
function pwSet(n, a){ pw.n = n; pw.a = a; byId('pw-n').value = n; byId('pw-a').value = a; pwDraw(); }
function pwRead(){ pw.n = clampInt(byId('pw-n').value, 2, 100, 10); pw.a = clampInt(byId('pw-a').value, 1, Math.max(1, pw.n - 1), 1); byId('pw-n').value = pw.n; byId('pw-a').value = pw.a; pwDraw(); }
/* how many exponents the grid shows: up to phi(n), and twice that for a small phi(n) so the repeat is visible */
function pwCount(n){ var f = phi(n); return f <= 6 ? 2 * f : f; }
function pwDraw(){
    var n = pw.n, a = pw.a, f = phi(n), g = gcd(a, n), K = pwCount(n), P = powersOf(a, n, K), h = '', out;
    P.forEach(function(v, i){ h += '<span class="rw-cell' + (v === 1 ? ' one' : '') + (g === 1 && i + 1 === f ? ' tgt' : '') + '"><span class="rx">' + (i + 1) + '</span><span class="rp">' + v + '</span></span>'; });
    byId('pw-grid').innerHTML = h;
    if (g === 1) {
        var d = order(a, n);
        out = '<span class="big">' + sup(a, f) + ' ≡ 1 (mod ' + n + ')</span><br>' + nw('gcd(' + a + ', ' + n + ') = 1') + ' and ' + nw('φ(' + n + ') = ' + f) + '. Euler\'s theorem (Theorem 4) says that the cell ' + nw('k = ' + f) + ', outlined above, holds 1. <span class="ok">It does.</span> '
            + (d === f ? 'It is the first 1 in the row.' : 'The first 1 in the row is already at ' + nw('k = ' + d) + ', and ' + d + ' divides ' + f + '. Tab 3 explains why.')
            + (K > f ? ' After ' + nw('k = ' + f) + ' the row starts over (Theorem 5).' : '');
    } else {
        out = '<span class="big">No power of ' + a + ' is 1 modulo ' + n + '</span><br>' + nw('gcd(' + a + ', ' + n + ') = ' + g) + ', so ' + a + ' is not a unit modulo ' + n + ', and Euler\'s theorem makes no claim about it. Every power of ' + a + ' is a multiple of ' + g + ', and so is its remainder modulo ' + n + ', because ' + g + ' divides ' + n + '. <span class="no">So no cell holds 1</span>, however far the row goes.';
    }
    byId('pw-out').innerHTML = out;
}

/* ───────── tab 3: the order of every unit modulo n ───────── */
var od = { n: 7 };
function odSet(n){ od.n = n; byId('od-n').value = n; odDraw(); }
function odRead(){ od.n = clampInt(byId('od-n').value, 2, 60, 7); byId('od-n').value = od.n; odDraw(); }
function odDraw(){
    var n = od.n, U = units(n), f = U.length, h = '', seen = {}, roots = [], maxOrd = 0;
    U.forEach(function(a){
        var d = order(a, n), P = powersOf(a, n, d);
        seen[d] = 1; if (d > maxOrd) maxOrd = d; if (d === f) roots.push(a);
        h += '<div class="sg-row' + (d === f ? ' top' : '') + '"><span class="sg-d">a = ' + a + '</span><span class="sg-list">' + P.map(function(v){ return '<span class="sg-chip' + (v === 1 ? ' one' : '') + '">' + v + '</span>'; }).join('') + '</span><span class="sg-c">order ' + d + '</span></div>';
    });
    byId('od-rows').innerHTML = h;
    var orders = divisors(f).filter(function(d){ return seen[d]; });
    var out = '<span class="big">φ(' + n + ') = ' + f + ', and every order divides ' + f + '</span><br>The ' + plural(orders.length, 'order that occurs is ', 'orders that occur are ') + listAnd(orders) + '. ' + plural(orders.length, 'It divides ', 'Each one divides ') + nw('φ(' + n + ') = ' + f) + ' (Theorem 7). ';
    if (roots.length) out += '<span class="ok">' + plural(roots.length, 'The highlighted row has', 'The highlighted rows have') + ' order ' + f + '</span>: ' + listAnd(roots) + ' ' + plural(roots.length, 'is a primitive root', 'are primitive roots') + ' modulo ' + n + ', and ' + plural(roots.length, 'that row contains', 'each of those rows contains') + ' every unit.';
    else out += '<span class="no">No unit has order ' + f + '</span>, so ' + n + ' has no primitive root. The largest order is ' + maxOrd + '.';
    byId('od-out').innerHTML = out;
}

/* ───────── tab 4: square and multiply ───────── */
var sm = { a: 3, e: 13, n: 100 };
function smSet(a, e, n){ sm.a = a; sm.e = e; sm.n = n; byId('sm-a').value = a; byId('sm-e').value = e; byId('sm-n').value = n; smDraw(); }
function smRead(){ sm.a = clampInt(byId('sm-a').value, 0, 9999, 3); sm.e = clampInt(byId('sm-e').value, 1, 1000000, 13); sm.n = clampInt(byId('sm-n').value, 2, 9999, 100); byId('sm-a').value = sm.a; byId('sm-e').value = sm.e; byId('sm-n').value = sm.n; smDraw(); }
/* the repeated squarings for a^e modulo n: one entry per binary digit of e, from the exponent 1 up.
   exact is true while no reduction has happened, so "=" is correct; after that the row is written with ≡ */
function smChain(a, e, n){
    var out = [], v = a % n, exact = a < n, b = binary(e), i;
    for (i = 0; i < b.length; i++) {
        var bit = b.charAt(b.length - 1 - i) === '1';
        if (i === 0) out.push({ ex: 1, v: v, prev: null, sq: null, bit: bit, exact: exact });
        else { var prev = v, sq = v * v, was = exact; v = sq % n; exact = exact && sq < n; out.push({ ex: Math.pow(2, i), v: v, prev: prev, sq: sq, bit: bit, exact: was }); }
    }
    return out;
}
function smWork(a, n, c){
    if (c.prev === null) return sup(fmt(a), 1) + (a < n ? ' = ' + fmt(c.v) : ' = ' + fmt(a) + ' ≡ ' + fmt(c.v));
    var lhs = (c.ex === 2 && c.prev === a) ? sup(fmt(a), 2) : sup(fmt(a), fmt(c.ex)) + (c.exact ? ' = ' : ' ≡ ') + sup(fmt(c.prev), 2);
    return lhs + ' = ' + fmt(c.sq) + (c.sq < n ? '' : ' ≡ ' + fmt(c.v));
}
/* the running product of the rows marked yes */
function smProduct(n, used){
    var cur = used[0], parts = [];
    for (var i = 1; i < used.length; i++) { var p = cur * used[i]; parts.push(nw(fmt(cur) + ' · ' + fmt(used[i]) + ' = ' + fmt(p) + (p < n ? '' : ' ≡ ' + fmt(p % n)))); cur = p % n; }
    return { text: parts.join(', then '), value: cur };
}
/* e = 8 + 4 + 1 = 1101, in pieces that can wrap before a plus sign or the last equals sign on a narrow screen */
function smBinary(e, s){
    if (s < 2) return nw(fmt(e) + ' = ' + binary(e));
    var T = binSum(e).split(' + ');
    return nw(fmt(e) + ' = ' + T[0]) + T.slice(1).map(function(t){ return ' ' + nw('+ ' + t); }).join('') + ' ' + nw('= ' + binary(e));
}
function smDraw(){
    var a = sm.a, e = sm.e, n = sm.n, C = smChain(a, e, n), b = C.length, used = C.filter(function(c){ return c.bit; }).map(function(c){ return c.v; }), s = used.length;
    var heads = ['Exponent', 'Power of ' + fmt(a) + ', reduced modulo ' + fmt(n), 'Binary digit of ' + fmt(e), 'Used'];
    var h = '<table class="cmp sq"><tr class="hrow">' + heads.map(function(t){ return '<th>' + t + '</th>'; }).join('') + '</tr>';
    C.forEach(function(c){
        var cells = [fmt(c.ex), smWork(a, n, c), c.bit ? '1' : '0', c.bit ? 'yes' : 'no'];
        h += '<tr' + (c.bit ? ' class="used"' : '') + '>' + cells.map(function(t, i){ return '<td><span class="th-m">' + heads[i] + '</span>' + t + '</td>'; }).join('') + '</tr>';
    });
    byId('sm-table').innerHTML = h + '</table>';
    var ans = powMod(a, e, n), R = s > 1 ? smProduct(n, used) : null;
    var out = '<span class="big">' + sup(fmt(a), fmt(e)) + ' ≡ ' + fmt(ans) + ' (mod ' + fmt(n) + ')</span><br>' + smBinary(e, s) + ' in binary: ' + (b === 1 ? 'a single digit. ' : b + ' digits, ' + (s === 1 ? 'and only the first is 1. ' : 'of which ' + s + ' are 1. '))
        + (b > 1 ? 'The table uses ' + (b - 1) + ' ' + plural(b - 1, 'squaring', 'squarings') + '. ' : 'No squaring is needed. ')
        + (s > 1 ? 'Multiply the rows marked yes: ' + R.text + '. ' : 'Only one row is marked yes, so the answer is that row. ')
        + '<span class="ok">' + nw('Total: ' + (b - 1) + ' + ' + (s - 1) + ' = ' + (b + s - 2)) + ' ' + plural(b + s - 2, 'multiplication', 'multiplications') + ' modulo ' + fmt(n) + '.</span> The direct way takes ' + nw('e − 1 = ' + fmt(e - 1)) + '.';
    byId('sm-out').innerHTML = out;
}

/* ───────── tab 4: the Fermat test ───────── */
var ft = { n: 91, a: 2 };
function ftSet(n, a){ ft.n = n; ft.a = a; byId('ft-n').value = n; byId('ft-a').value = a; ftDraw(); }
function ftRead(){ ft.n = clampInt(byId('ft-n').value, 3, 9999, 91); ft.a = clampInt(byId('ft-a').value, 2, ft.n - 1, 2); byId('ft-n').value = ft.n; byId('ft-a').value = ft.a; ftDraw(); }
/* true when a^(n-1) = 1 modulo n for every unit a: with n composite, n is then a Carmichael number */
function passesAll(n){ for (var a = 2; a < n; a++) { if (gcd(a, n) === 1 && powMod(a, n - 1, n) !== 1) return false; } return true; }
function ftDraw(){
    var n = ft.n, a = ft.a, g = gcd(a, n), v = powMod(a, n - 1, n), prime = isPrime(n), out;
    var fact = prime ? fmt(n) + ' is prime' : nw(fmt(n) + ' = ' + prodHtml(n));
    if (g > 1) {
        out = '<span class="big">gcd(' + fmt(a) + ', ' + fmt(n) + ') = ' + fmt(g) + '</span><br>The base shares the factor ' + fmt(g) + ' with ' + fmt(n) + ', so <span class="ok">' + fmt(n) + ' is composite</span>: ' + fmt(g) + ' divides it. The Fermat test is meant for a base with ' + nw('gcd(a, n) = 1') + '. For the record, ' + nw(sup(fmt(a), fmt(n - 1)) + ' ≡ ' + fmt(v) + ' (mod ' + fmt(n) + ')') + ', which is not 1. Trial division: ' + fact + '.';
    } else if (v !== 1) {
        out = '<span class="big">' + sup(fmt(a), fmt(n - 1)) + ' ≡ ' + fmt(v) + ' (mod ' + fmt(n) + ')</span><br>The result is not 1. If ' + fmt(n) + ' were prime, Theorem 2 would give 1, so <span class="ok">' + fmt(n) + ' is composite</span>. The test proves this without finding a factor. For comparison, trial division: ' + fact + '.';
    } else if (prime) {
        out = '<span class="big">' + sup(fmt(a), fmt(n - 1)) + ' ≡ 1 (mod ' + fmt(n) + ')</span><br>' + fmt(n) + ' passes the test for the base ' + fmt(a) + '. <span class="no">A pass proves nothing by itself.</span> Here trial division settles it: no prime up to the square root of ' + fmt(n) + ' divides it, so ' + fmt(n) + ' is prime, and by Theorem 2 it passes for every base from 1 to ' + fmt(n - 1) + '.';
    } else {
        out = '<span class="big">' + sup(fmt(a), fmt(n - 1)) + ' ≡ 1 (mod ' + fmt(n) + ')</span><br>' + fmt(n) + ' passes the test for the base ' + fmt(a) + ', <span class="no">and yet it is composite</span>: ' + fact + '. It is a pseudoprime to the base ' + fmt(a) + '. '
            + (passesAll(n) ? fmt(n) + ' passes for every base that is coprime to it, so it is a Carmichael number. Only a base that shares a factor with it shows that it is composite.' : 'Try another base.');
    }
    byId('ft-out').innerHTML = out;
}

/* ───────── Powers Drill ───────── */
var DR_KEY = 'lcc-nt7-fermat-euler-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 4 or 12.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
        return;
    }
    var p = parseWhole(byId('dr-p-' + i).value), q = parseWhole(byId('dr-q-' + i).value);
    if (p === null || q === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 3 and 8.'); return; }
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

/* quick practice with new numbers: a^e modulo n for a unit a, by reducing the exponent modulo phi(n) */
var QP_MODULI = [7, 9, 10, 11, 13, 14, 15, 16, 18, 20];
var qp = { a: 0, e: 0, n: 0, right: 0, total: 0, done: false };
function qpNew(){
    var a, e, n;
    do {
        n = QP_MODULI[randInt(0, QP_MODULI.length - 1)];
        var U = units(n).filter(function(u){ return u > 1; });
        a = U[randInt(0, U.length - 1)]; e = randInt(50, 999);
    } while (a === qp.a && n === qp.n);
    qp.a = a; qp.e = e; qp.n = n; qp.done = false;
    byId('qp-q').innerHTML = sup(a, e) + ' mod ' + n;
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the working for a^e modulo n, in the words of the sheet */
function qpWhy(a, e, n){
    var f = phi(n), r = e % f, q = (e - r) / f, P = powersOf(a, n, Math.max(r, 1)), ans = powMod(a, e, n);
    var s = nw('gcd(' + a + ', ' + n + ') = 1') + ' and ' + nw('φ(' + n + ') = ' + f) + ', so reduce the exponent modulo ' + f + ' (Theorem 5): ' + nw(e + ' = ' + q + ' · ' + f + ' + ' + r) + '. ';
    if (r === 0) return s + 'So ' + nw(sup(a, e) + ' ≡ ' + sup(a, 0) + ' = 1') + ' ' + nw('(mod ' + n + ')') + '.';
    if (r === 1) return s + 'So ' + nw(sup(a, e) + ' ≡ ' + sup(a, 1) + ' = ' + a) + ' ' + nw('(mod ' + n + ')') + '.';
    return s + 'So ' + nw(sup(a, e) + ' ≡ ' + sup(a, r)) + ' ' + nw('(mod ' + n + ')') + '. The powers ' + (r === 2 ? nw(sup(a, 1) + ' and ' + sup(a, 2)) + ' leave the remainders ' + P[0] + ' and ' + P[1] : nw(sup(a, 1) + ', …, ' + sup(a, r)) + ' leave the remainders ' + P.join(', ')) + ', so the answer is ' + ans + '.';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 4.'; fb.classList.add('show'); return; }
    var ans = powMod(qp.a, qp.e, qp.n), ok = (x === ans); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + qpWhy(qp.a, qp.e, qp.n) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt7-fermat-euler-checklist'; var mcState = {};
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

function drawAll(){ muDraw(); pwDraw(); odDraw(); smDraw(); ftDraw(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt7 = { gcd: gcd, isPrime: isPrime, factorize: factorize, phi: phi, units: units, divisors: divisors, powMod: powMod, order: order, powersOf: powersOf, binary: binary, binSum: binSum, smChain: smChain, qpWhy: qpWhy, passesAll: passesAll, pwCount: pwCount, mu: mu, pw: pw, od: od, sm: sm, ft: ft, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    function cells(id){ return Array.prototype.map.call(byId(id).querySelectorAll('.rw-cell'), function(c){ return c.querySelector('.rx').textContent + ':' + c.querySelector('.rp').textContent + (c.classList.contains('one') ? '*' : '') + (c.classList.contains('zero') ? '!' : '') + (c.classList.contains('tgt') ? '^' : ''); }).join(' '); }
    muSet(7, 3); r.mu7_3 = cells('mu-grid') + ' | ' + txt('mu-out'); muSet(10, 7); r.mu10_7 = cells('mu-grid') + ' | ' + txt('mu-out'); muSet(10, 2); r.mu10_2 = cells('mu-grid') + ' | ' + txt('mu-out'); muSet(12, 3); r.mu12_3 = cells('mu-grid') + ' | ' + txt('mu-out'); muSet(13, 1); r.mu13_1 = txt('mu-out'); muSet(2, 1); r.mu2_1 = cells('mu-grid') + ' | ' + txt('mu-out'); muSet(7, 3);
    pwSet(10, 3); r.pw10_3 = cells('pw-grid') + ' | ' + txt('pw-out'); pwSet(10, 9); r.pw10_9 = cells('pw-grid') + ' | ' + txt('pw-out'); pwSet(15, 2); r.pw15_2 = cells('pw-grid') + ' | ' + txt('pw-out'); pwSet(12, 6); r.pw12_6 = cells('pw-grid') + ' | ' + txt('pw-out'); pwSet(97, 5); r.pw97_5 = byId('pw-grid').children.length + ' | ' + txt('pw-out'); pwSet(10, 3);
    odSet(7); r.od7 = txt('od-rows') + ' | ' + txt('od-out'); odSet(8); r.od8 = txt('od-rows') + ' | ' + txt('od-out'); odSet(13); r.od13 = txt('od-out'); odSet(15); r.od15 = txt('od-out'); odSet(2); r.od2 = txt('od-rows') + ' | ' + txt('od-out'); odSet(7);
    smSet(3, 13, 100); r.sm3_13_100 = txt('sm-table') + ' | ' + txt('sm-out'); smSet(18, 23, 55); r.sm18_23_55 = txt('sm-table') + ' | ' + txt('sm-out'); smSet(2, 90, 91); r.sm2_90_91 = txt('sm-out'); smSet(2, 64, 100); r.sm2_64_100 = txt('sm-out'); smSet(7, 1, 13); r.sm7_1_13 = txt('sm-table') + ' | ' + txt('sm-out'); smSet(123, 1000000, 9999); r.smBig = txt('sm-out'); smSet(0, 5, 7); r.sm0 = txt('sm-out'); smSet(3, 13, 100);
    ftSet(91, 2); r.ft91_2 = txt('ft-out'); ftSet(91, 3); r.ft91_3 = txt('ft-out'); ftSet(341, 2); r.ft341_2 = txt('ft-out'); ftSet(561, 2); r.ft561_2 = txt('ft-out'); ftSet(561, 3); r.ft561_3 = txt('ft-out'); ftSet(97, 5); r.ft97_5 = txt('ft-out'); ftSet(221, 2); r.ft221_2 = txt('ft-out'); ftSet(91, 2);
    r.qpWhy = [qpWhy(7, 222, 10), qpWhy(2, 100, 13), qpWhy(3, 600, 7), qpWhy(5, 401, 16)].join(' || ');
    return r; };
