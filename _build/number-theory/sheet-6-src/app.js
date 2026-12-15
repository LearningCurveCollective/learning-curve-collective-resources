/* ───────── Sheet 6 widgets: units grid, prime-power grid, two-prime grid, totient calculator, sort by GCD, drill, proof builder, checklist ───────── */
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
function primeFactors(n){ return factorize(n).map(function(f){ return f[0]; }); }
/* phi(n) from the prime-power form: the product of p^e - p^(e-1) */
function phi(n){ var r = 1; factorize(n).forEach(function(f){ var pe = Math.pow(f[0], f[1]); r *= pe - pe / f[0]; }); return r; }
/* phi(n) by counting, straight from the definition (used to cross-check phi) */
function phiCount(n){ var k = 0; for (var a = 1; a <= n; a++) { if (gcd(a, n) === 1) k++; } return k; }
function coprimes(n){ var out = []; for (var a = 1; a <= n; a++) { if (gcd(a, n) === 1) out.push(a); } return out; }
function divisors(n){ var out = []; for (var d = 1; d <= n; d++) { if (n % d === 0) out.push(d); } return out; }
function withGcd(d, n){ var out = []; for (var a = 1; a <= n; a++) { if (gcd(a, n) === d) out.push(a); } return out; }
/* "2³ · 3² · 5" with HTML superscripts */
function pfHtml(n){ return factorize(n).map(function(f){ return f[0] + (f[1] > 1 ? '<sup>' + f[1] + '</sup>' : ''); }).join(' · '); }
function powHtml(p, e){ return p + (e > 1 ? '<sup>' + e + '</sup>' : ''); }

/* ───────── tab 1: the numbers 1 to n, with the ones coprime to n marked ───────── */
var ug = { n: 12, sel: null };
function ugSet(n){ ug.n = n; ug.sel = null; byId('ug-n').value = n; ugDraw(); }
function ugRead(){ ug.n = clampInt(byId('ug-n').value, 1, 120, 12); ug.sel = null; byId('ug-n').value = ug.n; ugDraw(); }
function ugPick(a){ ug.sel = a; ugDraw(); }
function ugDraw(){
    var n = ug.n, h = '', a, U = coprimes(n), P = primeFactors(n), out;
    for (a = 1; a <= n; a++) h += '<button type="button" class="ug-cell ' + (gcd(a, n) === 1 ? 'u' : 'x') + (ug.sel === a ? ' sel' : '') + '" onclick="ugPick(' + a + ')" aria-label="' + a + (gcd(a, n) === 1 ? ', coprime to ' : ', shares a factor with ') + n + '">' + a + '</button>';
    var grid = byId('ug-grid'); grid.style.gridTemplateColumns = 'repeat(10, 1fr)'; grid.innerHTML = h;
    if (n === 1) out = '<span class="big">φ(1) = 1</span><br>The only number from 1 to 1 is 1, and gcd(1, 1) = 1, so it is counted.';
    else if (isPrime(n)) out = '<span class="big">φ(' + n + ') = ' + (n - 1) + '</span><br>' + n + ' is prime. Its only prime factor is ' + n + ' itself, so the only number struck out is ' + n + '. ' + (n === 2 ? 'The number 1 is coprime to 2' : 'All ' + (n - 1) + ' numbers from 1 to ' + (n - 1) + ' are coprime to ' + n) + ': <span class="ok">φ(' + n + ') = ' + n + ' − 1 = ' + (n - 1) + '</span> (Theorem 2).';
    else {
        out = '<span class="big">φ(' + n + ') = ' + U.length + '</span><br>' + nw(n + ' = ' + pfHtml(n)) + ', so the prime ' + plural(P.length, 'factor of ' + n + ' is ', 'factors of ' + n + ' are ') + listAnd(P) + '. By Theorem 1, strike every multiple of ' + listAnd(P) + '. That removes ' + (n - U.length) + ' of the ' + n + ' numbers and leaves ' + U.length
            + (U.length <= 40 ? ': <span class="ok">' + U.join(', ') + '.</span>' : ', shown in green.');
    }
    if (ug.sel !== null && ug.sel <= n) {
        a = ug.sel; var g = gcd(a, n);
        out += '<br><span class="muted">Selected: gcd(' + a + ', ' + n + ') = ' + g + '. ' + (g === 1 ? a + ' is coprime to ' + n + ', so it is counted.' : a + ' is struck out: it shares the prime factor ' + primeFactors(g)[0] + ' with ' + n + '.') + '</span>';
    }
    byId('ug-out').innerHTML = out;
}

/* ───────── tab 2: 1 to p^k with the multiples of p struck out ───────── */
var PK_MAX = { 2: 7, 3: 4, 5: 3, 7: 2, 11: 2 }, PK_COLS = { 2: 8, 3: 9, 5: 10, 7: 7, 11: 11 };
var pk = { p: 3, k: 3 };
function pkSetP(p){ pk.p = p; if (pk.k > PK_MAX[p]) pk.k = PK_MAX[p]; pkDraw(); }
function pkSetK(k){ pk.k = k; pkDraw(); }
function pkDraw(){
    var p = pk.p, k = pk.k, n = Math.pow(p, k), m = n / p, h = '', c = '', a;
    [2, 3, 5, 7, 11].forEach(function(q){ c += '<button class="chip-btn' + (q === p ? ' on' : '') + '" onclick="pkSetP(' + q + ')">' + q + '</button>'; });
    byId('pk-p').innerHTML = c; c = '';
    for (a = 1; a <= PK_MAX[p]; a++) c += '<button class="chip-btn' + (a === k ? ' on' : '') + '" onclick="pkSetK(' + a + ')">' + a + '</button>';
    byId('pk-k').innerHTML = c;
    for (a = 1; a <= n; a++) h += '<span class="ug-cell ' + (a % p === 0 ? 'xp' : 'u') + '">' + a + '</span>';
    var grid = byId('pk-grid'); grid.style.gridTemplateColumns = 'repeat(' + PK_COLS[p] + ', 1fr)'; grid.innerHTML = h;
    var out, mults = [];
    for (a = 1; a <= Math.min(m, 3); a++) mults.push(p + ' · ' + a);
    if (k === 1) out = '<span class="big">φ(' + p + ') = ' + p + ' − 1 = ' + (p - 1) + '</span><br>' + p + ' is prime. The only multiple of ' + p + ' from 1 to ' + p + ' is ' + p + ' itself, so ' + (p - 1) + ' ' + plural(p - 1, 'number is', 'numbers are') + ' left (Theorem 2, which is Theorem 3 with k = 1).';
    else out = '<span class="big">φ(' + n + ') = ' + n + ' − ' + m + ' = ' + (n - m) + '</span><br>' + nw(n + ' = ' + powHtml(p, k)) + '. The multiples of ' + p + ' from 1 to ' + n + ' are ' + (m <= 3 ? listAnd(mults.map(nw)) : nw(p + ' · 1, ' + p + ' · 2, …, ' + p + ' · ' + m)) + ': there are ' + (k > 2 ? nw(m + ' = ' + powHtml(p, k - 1)) : m) + ' of them. Every other number is coprime to ' + n + ', so <span class="ok">φ(' + n + ') = ' + n + ' − ' + m + ' = ' + (n - m) + '</span> (Theorem 3). In factored form: ' + nw(powHtml(p, k - 1) + ' · (' + p + ' − 1) = ' + m + ' · ' + (p - 1) + ' = ' + (n - m)) + '.';
    byId('pk-out').innerHTML = out;
}

/* ───────── tab 3: 1 to pq in q rows of p, with the multiples of p and of q marked ───────── */
var TP_PRIMES = [2, 3, 5, 7, 11, 13];
var tp = { p: 5, q: 3 };
function tpSetP(p){ if (p === tp.q) tp.q = tp.p; tp.p = p; tpDraw(); }
function tpSetQ(q){ if (q === tp.p) tp.p = tp.q; tp.q = q; tpDraw(); }
function tpDraw(){
    var p = tp.p, q = tp.q, n = p * q, h = '', c = '', a;
    TP_PRIMES.forEach(function(r){ c += '<button class="chip-btn' + (r === p ? ' on' : '') + '" onclick="tpSetP(' + r + ')">' + r + '</button>'; });
    byId('tp-p').innerHTML = c; c = '';
    TP_PRIMES.forEach(function(r){ c += '<button class="chip-btn' + (r === q ? ' on' : '') + '" onclick="tpSetQ(' + r + ')">' + r + '</button>'; });
    byId('tp-q').innerHTML = c;
    for (a = 1; a <= n; a++) h += '<span class="ug-cell ' + (a === n ? 'xb' : (a % p === 0 ? 'xp' : (a % q === 0 ? 'xq' : 'u'))) + '">' + a + '</span>';
    var grid = byId('tp-grid'); grid.style.gridTemplateColumns = 'repeat(' + p + ', 1fr)'; grid.innerHTML = h;
    byId('tp-out').innerHTML = '<span class="big">φ(' + n + ') = ' + n + ' − ' + q + ' − ' + p + ' + 1 = ' + ((p - 1) * (q - 1)) + '</span><br>' + nw(n + ' = ' + p + ' · ' + q) + '. Multiples of ' + p + ': ' + q + ' of them, the last column. Multiples of ' + q + ': ' + p + ' of them, one in each column. Only ' + n + ' is in both families. So ' + nw(q + ' + ' + p + ' − 1 = ' + (p + q - 1)) + ' numbers are struck, and <span class="ok">' + nw('φ(' + n + ') = ' + n + ' − ' + (p + q - 1) + ' = ' + ((p - 1) * (q - 1))) + '</span>. In factored form: ' + nw('(' + p + ' − 1)(' + q + ' − 1) = ' + (p - 1) + ' · ' + (q - 1) + ' = ' + ((p - 1) * (q - 1))) + ' (Theorem 4).';
}

/* ───────── tab 3: the totient calculator ───────── */
var tc = { n: 360 };
function tcSet(n){ tc.n = n; byId('tc-n').value = n; tcDraw(); }
function tcRead(){ tc.n = clampInt(byId('tc-n').value, 1, 999999, 360); byId('tc-n').value = tc.n; tcDraw(); }
/* the working for phi(n), in the words of the sheet */
function tcWhy(n){
    var F = factorize(n), v = phi(n);
    if (n === 1) return 'The only number from 1 to 1 is 1, and gcd(1, 1) = 1. So φ(1) = 1.';
    if (F.length === 1 && F[0][1] === 1) return fmt(n) + ' is prime, so ' + nw('φ(' + fmt(n) + ') = ' + fmt(n) + ' − 1') + ' ' + nw('= ' + fmt(v)) + ' (Theorem 2).';
    if (F.length === 1) return nw(fmt(n) + ' = ' + pfHtml(n)) + ', a prime power. The multiples of ' + F[0][0] + ' are struck: ' + nw('φ(' + fmt(n) + ') = ' + fmt(n) + ' − ' + fmt(n / F[0][0])) + ' ' + nw('= ' + fmt(v)) + ' (Theorem 3).';
    var parts = F.map(function(f){ return Math.pow(f[0], f[1]); }), vals = parts.map(function(m){ return phi(m); });
    /* each factor, the line of values and the result may wrap as a unit, so a long product fits a phone */
    var prod = parts.map(function(m, i){ return nw((i ? '· ' : '') + 'φ(' + fmt(m) + ')'); }).join(' ') + ' ' + nw('= ' + vals.map(fmt).join(' · ')) + ' ' + nw('= ' + fmt(v));
    if (F.length === 2 && F[0][1] === 1 && F[1][1] === 1) return nw(fmt(n) + ' = ' + F[0][0] + ' · ' + F[1][0]) + ', two different primes. ' + nw('φ(' + fmt(n) + ') = (' + F[0][0] + ' − 1)(' + F[1][0] + ' − 1)') + ' ' + nw('= ' + fmt(F[0][0] - 1) + ' · ' + fmt(F[1][0] - 1) + ' = ' + fmt(v)) + ' (Theorem 4).';
    if (F.length === 2) { var p = F[0][0], q = F[1][0]; return nw(fmt(n) + ' = ' + pfHtml(n)) + ', two prime factors. ' + nw('φ(' + fmt(n) + ') =') + ' ' + prod + ' (Theorem 5). By the count: ' + nw(fmt(n) + ' − ' + fmt(n / p) + ' − ' + fmt(n / q)) + ' ' + nw('+ ' + fmt(n / (p * q)) + ' = ' + fmt(v)) + '.'; }
    return nw(fmt(n) + ' = ' + pfHtml(n)) + ', ' + F.length + ' prime factors. ' + nw('φ(' + fmt(n) + ') =') + ' ' + prod + ', by the multiplicative rule (stated in tab 3, proved in Sheet 8).';
}
function tcDraw(){
    var n = tc.n, v = phi(n), g = gcd(v, n);
    byId('tc-out').innerHTML = '<span class="big">φ(' + fmt(n) + ') = ' + fmt(v) + '</span><br>' + tcWhy(n)
        + (n > 1 ? '<br><span class="muted">Share of the numbers from 1 to ' + fmt(n) + ' that are coprime to it: ' + nw(fmt(v) + ' / ' + fmt(n)) + (g > 1 ? ' ' + nw('= ' + fmt(v / g) + ' / ' + fmt(n / g)) : '') + '.</span>' : '');
}

/* ───────── tab 4: sort 1 to n by the GCD with n ───────── */
var sg = { n: 12 };
function sgSet(n){ sg.n = n; byId('sg-n').value = n; sgDraw(); }
function sgRead(){ sg.n = clampInt(byId('sg-n').value, 1, 72, 12); byId('sg-n').value = sg.n; sgDraw(); }
function sgDraw(){
    var n = sg.n, D = divisors(n), h = '', sizes = [];
    D.forEach(function(d){
        var L = withGcd(d, n); sizes.push(L.length);
        h += '<div class="sg-row' + (d === 1 ? ' top' : '') + '"><span class="sg-d">gcd ' + d + '</span><span class="sg-list">' + L.map(function(a){ return '<span class="sg-chip">' + a + '</span>'; }).join('') + '</span><span class="sg-c">' + L.length + ' = φ(' + (n / d) + ')</span></div>';
    });
    byId('sg-rows').innerHTML = h;
    var out;
    if (n === 1) out = '<span class="big">φ(1) = 1</span><br>The number 1 has one divisor, so there is one row, and it holds the number 1.';
    else out = '<span class="big">' + sizes.join(' + ') + ' = ' + n + '</span><br>' + n + ' has ' + D.length + ' divisors, so there are ' + D.length + ' rows. The row for d holds ' + nw('φ(' + n + ' / d)') + ' numbers (Theorem 7): the top row has ' + nw('φ(' + n + ') = ' + sizes[0]) + ' of them, and the last row holds only ' + n + ' itself, since ' + nw('φ(1) = 1') + '. Every number from 1 to ' + n + ' is in exactly one row, so <span class="ok">the row sizes add up to ' + n + '</span>: Gauss\'s sum (Theorem 8).';
    byId('sg-out').innerHTML = out;
}

/* ───────── Totient Drill ───────── */
var DR_KEY = 'lcc-nt6-totient-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 12 or 40.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
        return;
    }
    var p = parseWhole(byId('dr-p-' + i).value), q = parseWhole(byId('dr-q-' + i).value);
    if (p === null || q === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 11 and 13.'); return; }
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

/* quick practice with new numbers: phi(n) for a number n from 10 to 200 */
var qp = { n: 0, right: 0, total: 0, done: false };
function qpNew(){
    var n; do { n = randInt(10, 200); } while (n === qp.n);
    qp.n = n; qp.done = false;
    byId('qp-q').textContent = 'n = ' + n;
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 40.'; fb.classList.add('show'); return; }
    var ans = phi(qp.n), ok = (x === ans); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + tcWhy(qp.n) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt6-totient-checklist'; var mcState = {};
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

function drawAll(){ ugDraw(); pkDraw(); tpDraw(); tcDraw(); sgDraw(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt6 = { gcd: gcd, isPrime: isPrime, factorize: factorize, primeFactors: primeFactors, phi: phi, phiCount: phiCount, coprimes: coprimes, divisors: divisors, withGcd: withGcd, tcWhy: tcWhy, ug: ug, pk: pk, tp: tp, tc: tc, sg: sg, qp: qp };
window.__verifyHooks = function(){ var r = {};
    ugSet(12); r.ug12 = byId('ug-out').textContent; ugPick(8); r.ugSel8 = byId('ug-out').textContent; ugPick(5); r.ugSel5 = byId('ug-out').textContent; ugSet(37); r.ug37 = byId('ug-out').textContent; ugSet(1); r.ug1 = byId('ug-out').textContent; ugSet(97); r.ug97 = byId('ug-out').textContent; ugSet(12);
    pk.p = 3; pk.k = 3; pkDraw(); r.pk27 = byId('pk-out').textContent; pkSetP(2); pkSetK(7); r.pk128 = byId('pk-out').textContent; pkSetP(11); r.pk121 = byId('pk-out').textContent + ' | k=' + pk.k; pkSetK(1); r.pk11 = byId('pk-out').textContent; pkSetP(3); pkSetK(3);
    tp.p = 5; tp.q = 3; tpDraw(); r.tp15 = byId('tp-out').textContent; tpSetP(3); r.tpSwap = tp.p + ',' + tp.q + ' | ' + byId('tp-out').textContent; tpSetP(13); tpSetQ(11); r.tp143 = byId('tp-out').textContent; tp.p = 5; tp.q = 3; tpDraw();
    tcSet(360); r.tc360 = byId('tc-out').textContent; tcSet(97); r.tc97 = byId('tc-out').textContent; tcSet(1024); r.tc1024 = byId('tc-out').textContent; tcSet(221); r.tc221 = byId('tc-out').textContent; tcSet(72); r.tc72 = byId('tc-out').textContent; tcSet(1); r.tc1 = byId('tc-out').textContent; tcSet(30030); r.tc30030 = byId('tc-out').textContent; tcSet(360);
    sgSet(12); r.sg12 = byId('sg-out').textContent + ' | ' + byId('sg-rows').textContent; sgSet(1); r.sg1 = byId('sg-out').textContent + ' | ' + byId('sg-rows').textContent; sgSet(30); r.sg30 = byId('sg-out').textContent; sgSet(12);
    return r; };
