
/* ───────── Sheet 4 widgets: sieve, Euclid's construction, lemma grid, even world, divisor builder, drill, proof builder, checklist ───────── */
function byId(id){ return document.getElementById(id); }
function typeset(el){ try { if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise(el ? [el] : undefined).catch(function(){}); } catch (e) {} }
function parseWhole(s){ s = String(s).replace(/−/g, '-').replace(/[\s,]+/g, ''); if (!/^[+-]?\d+$/.test(s)) return null; return parseInt(s, 10); }
function plural(n, one, many){ return n === 1 ? one : many; }
function randInt(lo, hi){ return lo + Math.floor(Math.random() * (hi - lo + 1)); }
function nw(s){ return '<span class="nw">' + s + '</span>'; }
/* a list in words: "2", "2 and 3", "2, 3 and 5" */
function listAnd(a){ return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
/* five digits or more get separators, as in the sheet: 9592 and 30,031 */
function fmt(n){ return n >= 10000 ? String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',') : String(n); }

/* ───────── number helpers (whole numbers up to 10^12 + 1, far below 2^53) ───────── */
function isPrime(n){ if (n < 2) return false; for (var d = 2; d * d <= n; d++) { if (n % d === 0) return false; } return true; }
/* the prime factors of n in nondecreasing order, by trial division */
function factor(n){ var out = [], d = 2; while (d * d <= n) { while (n % d === 0) { out.push(d); n = n / d; } d += (d === 2 ? 1 : 2); } if (n > 1) out.push(n); return out; }
/* prime-power form as [prime, exponent] pairs */
function ppf(n){ var out = []; factor(n).forEach(function(p){ if (out.length && out[out.length - 1][0] === p) out[out.length - 1][1]++; else out.push([p, 1]); }); return out; }
function tau(n){ return ppf(n).reduce(function(t, pe){ return t * (pe[1] + 1); }, 1); }
function divisors(n){ var out = []; for (var d = 1; d <= n; d++) { if (n % d === 0) out.push(d); } return out; }
function primesUpTo(x){ var out = []; for (var p = 2; p <= x; p++) { if (isPrime(p)) out.push(p); } return out; }
function ppfHtml(n){ return ppf(n).map(function(pe){ return pe[0] + (pe[1] > 1 ? '<sup>' + pe[1] + '</sup>' : ''); }).join(' · '); }

/* ───────── tab 1: the sieve of Eratosthenes ───────── */
/* mark[n]: 0 = still standing, -1 = marked prime, p = crossed out in the step for the prime p */
var sv = { M: 100, mark: [], cur: 0, sel: 0, done: false, msg: null };
var SV_CLS = { 2: 'c2', 3: 'c3', 5: 'c5', 7: 'c7', 11: 'c11', 13: 'c11' };
function svReset(){ sv.M = parseInt(byId('sv-n').value, 10) || 100; sv.mark = []; for (var i = 0; i <= sv.M; i++) sv.mark.push(0); sv.cur = 0; sv.sel = 0; sv.done = false; sv.msg = null; svDraw(); }
function svStep(){
    if (sv.done) return;
    var p = 2; while (sv.mark[p] !== 0) p++;          /* the smallest number still standing */
    if (p * p > sv.M) {
        var left = 0; for (var n = p; n <= sv.M; n++) { if (sv.mark[n] === 0) { sv.mark[n] = -1; left++; } }
        sv.done = true; sv.cur = 0; sv.msg = { end: true, p: p, left: left };
    } else {
        sv.mark[p] = -1; var k = 0;
        for (var m = 2 * p; m <= sv.M; m += p) { if (sv.mark[m] === 0) { sv.mark[m] = p; k++; } }
        sv.cur = p; sv.msg = { end: false, p: p, k: k };
    }
}
function svNext(){ svStep(); sv.sel = 0; svDraw(); }
function svAll(){ while (!sv.done) svStep(); sv.sel = 0; svDraw(); }
function svInfo(n){ sv.sel = n; svDraw(); }
function svFound(){ var out = []; for (var n = 2; n <= sv.M; n++) { if (sv.mark[n] === -1) out.push(n); } return out; }
function svDraw(){
    var h = '', M = sv.M;
    for (var n = 1; n <= M; n++) {
        var c = n === 1 ? ' one' : (sv.mark[n] === -1 ? ' pr' : (sv.mark[n] > 0 ? ' ' + SV_CLS[sv.mark[n]] : ''));
        h += '<button class="sv-cell' + c + (n === sv.cur ? ' cur' : '') + (n === sv.sel ? ' sel' : '') + '" onclick="svInfo(' + n + ')" aria-label="' + n + '">' + n + '</button>';
    }
    byId('sv-grid').innerHTML = h;
    byId('sv-next').disabled = sv.done; byId('sv-next').style.opacity = sv.done ? 0.5 : 1;
    var out, m = sv.msg, found = svFound();
    if (!m) out = '<span class="big">The numbers 1 to ' + M + '</span><br>Nothing is crossed out yet. The number 1 is set aside: it is neither prime nor composite. Choose Next prime.';
    else if (!m.end) {
        var p = m.p;
        out = '<span class="big">' + p + ' is prime</span><br>'
            + (p === 2 ? '2 is the smallest integer greater than 1, so no smaller number could divide it.' : p + ' is still standing, so no smaller prime divides it.')
            + ' Its multiples ' + (2 * p) + ', ' + (3 * p) + ', ' + (4 * p) + ' and so on are composite. ' + m.k + ' of them were still standing and are now crossed out'
            + (p === 2 ? '.' : ', starting with ' + nw(p + ' · ' + p + ' = ' + (p * p)) + '. Each multiple of ' + p + ' between ' + p + ' and ' + (p * p) + ' has a smaller prime factor and was already gone.')
            + '<br><span class="muted">Primes marked so far: ' + found.join(', ') + '.</span>';
    } else {
        out = '<span class="big">The sieve is finished: ' + found.length + ' primes up to ' + M + '</span><br>'
            + 'The next number standing is ' + m.p + ', and ' + nw(m.p + ' · ' + m.p + ' = ' + (m.p * m.p)) + ' is greater than ' + M + '. A composite number up to ' + M + ' has a prime factor whose square is at most ' + M + ' (Theorem 2), so it has been crossed out already. '
            + '<span class="ok">Every number still standing is prime.</span> This last step marked ' + m.left + ' of them.';
    }
    if (sv.sel) {
        var s = sv.sel, f = factor(s);
        out += '<br><span class="muted">Selected: ';
        if (s === 1) out += '1 is neither prime nor composite. Its only positive divisor is 1.';
        else if (f.length === 1) out += s + ' is prime. Its only positive divisors are 1 and ' + s + '.';
        else out += nw(s + ' = ' + f.join(' · ')) + ' is composite. Its smallest prime factor is ' + f[0] + ', so the step for ' + f[0] + (sv.mark[s] > 0 ? ' crossed it out.' : ' crosses it out.');
        out += '</span>';
    }
    byId('sv-out').innerHTML = out;
}

/* ───────── tab 2: Euclid's construction ───────── */
var EU_BASE = [2, 3, 5, 7, 11, 13, 17, 19, 23], EU_MAX = 1e12;
var eu = { list: [2, 3, 5], note: '' };
function euProd(list){ return list.reduce(function(a, p){ return a * p; }, 1); }
function euSet(list){ eu.list = list.slice(); eu.note = ''; euDraw(); }
function euToggle(p){
    var i = eu.list.indexOf(p); eu.note = '';
    if (i >= 0) eu.list.splice(i, 1);
    else if (euProd(eu.list) * p > EU_MAX) eu.note = 'Adding ' + p + ' would take the product past 10<sup>12</sup>, so the page leaves it off.';
    else eu.list.push(p);
    euDraw();
}
/* the smallest prime factor of N = product + 1, or 0 when adding it would pass the limit */
function euNextPrime(){ var P = euProd(eu.list), q = factor(P + 1)[0]; return P * q > EU_MAX ? 0 : q; }
function euAdd(){
    if (!eu.list.length) { euSet([2]); return; }
    var q = euNextPrime(); if (!q) return;
    eu.list.push(q); eu.note = '<span class="ok">' + fmt(q) + ' joined the list.</span>'; euDraw();
}
function euDraw(){
    var extra = eu.list.filter(function(p){ return EU_BASE.indexOf(p) < 0; });
    byId('eu-chips').innerHTML = EU_BASE.concat(extra).map(function(p){
        return '<button class="chip-btn' + (eu.list.indexOf(p) >= 0 ? ' on' : '') + '" onclick="euToggle(' + p + ')" aria-pressed="' + (eu.list.indexOf(p) >= 0) + '">' + fmt(p) + '</button>'; }).join('');
    var btn = byId('eu-add'), out;
    if (!eu.list.length) {
        out = '<span class="big">The list is empty</span><br>Put at least one prime on the list.';
        btn.disabled = false; btn.style.opacity = 1; byId('eu-out').innerHTML = out; return;
    }
    var L = eu.list, P = euProd(L), N = P + 1, f = factor(N), fs = f.filter(function(p, i){ return f.indexOf(p) === i; });
    out = '<span class="big">' + nw(L.map(fmt).join(' · ') + ' + 1') + ' ' + nw('= ' + fmt(N)) + '</span><br>';
    var shown = L.slice(0, 3).map(function(p){ return nw(fmt(N) + ' = ' + fmt(P / p) + '(' + fmt(p) + ') + 1'); });
    out += 'Divide N = ' + fmt(N) + ' by ' + (L.length === 1 ? 'the prime on the list' : 'each prime on the list') + ': ' + shown.join(', ') + (L.length > 3 ? ', and the same for the rest' : '') + '. The remainder is 1' + (L.length === 1 ? '' : ' each time') + ', so no prime on the list divides N.<br>';
    if (f.length === 1) out += '<span class="ok">N = ' + fmt(N) + ' is prime,</span> and it is not on the list.';
    else out += '<span class="ok">N = ' + nw(fmt(N) + ' = ' + f.map(fmt).join(' · ')) + ' is composite.</span> Its prime ' + plural(fs.length, 'factor, ', 'factors, ') + listAnd(fs.map(fmt)) + plural(fs.length, ', is', ', are') + ' not on the list.';
    var q = euNextPrime();
    btn.disabled = !q; btn.style.opacity = q ? 1 : 0.5;
    if (eu.note) out += '<br>' + eu.note;
    if (!q) out += '<br><span class="muted">The next product would pass 10<sup>12</sup>, so the page stops here. The argument does not stop: it works for every finite list of primes.</span>';
    byId('eu-out').innerHTML = out;
}

/* ───────── tab 3: which products does d divide? ───────── */
var LG_N = 12, lg = { d: 6, sel: null };
function lgSet(d){ lg.d = d; lg.sel = null; lgDraw(); }
function lgPick(a, b){ lg.sel = [a, b]; lgDraw(); }
function lgDraw(){
    var d = lg.d, chips = '', h, a, b, nIn = 0, nSplit = 0, first = null;
    for (var c = 2; c <= LG_N; c++) chips += '<button class="chip-btn' + (c === d ? ' on' : '') + '" onclick="lgSet(' + c + ')">' + c + '</button>';
    byId('lg-chips').innerHTML = chips;
    h = '<tr><th class="corner">×</th>'; for (b = 1; b <= LG_N; b++) h += '<th>' + b + '</th>'; h += '</tr>';
    for (a = 1; a <= LG_N; a++) {
        h += '<tr><th>' + a + '</th>';
        for (b = 1; b <= LG_N; b++) {
            var cls = '';
            if (a % d === 0 || b % d === 0) { cls = 'in'; nIn++; }
            else if ((a * b) % d === 0) { cls = 'split'; nSplit++; if (!first) first = [a, b]; }
            if (lg.sel && lg.sel[0] === a && lg.sel[1] === b) cls += ' sel';
            h += '<td' + (cls ? ' class="' + cls.trim() + '"' : '') + ' onclick="lgPick(' + a + ', ' + b + ')">' + (a * b) + '</td>';
        }
        h += '</tr>';
    }
    byId('lg-table').innerHTML = h;
    var f = factor(d), prime = (f.length === 1);
    var out = '<span class="big">d = ' + d + (prime ? ' is prime' : ' ' + nw('= ' + f.join(' · ')) + ' is composite') + '</span><br>'
        + 'Of the 144 products, ' + d + ' divides ' + (nIn + nSplit) + '. In ' + nIn + ' of them it divides one of the two factors (green). In ' + nSplit + ' of them it divides neither factor (gold).<br>';
    if (prime) out += '<span class="ok">No gold cells.</span> When the prime ' + d + ' divides a product, it divides one of the factors. That is Euclid\'s lemma (Theorem 4).';
    else out += '<span class="no">Gold cells appear.</span> For example ' + nw(first[0] + ' · ' + first[1] + ' = ' + (first[0] * first[1])) + ': ' + d + ' divides ' + (first[0] * first[1]) + ', and ' + d + ' divides neither ' + first[0] + ' nor ' + first[1] + '. Euclid\'s lemma is a statement about primes.';
    if (lg.sel) {
        a = lg.sel[0]; b = lg.sel[1]; var pr = a * b;
        out += '<br><span class="muted">Selected: ' + nw(a + ' · ' + b + ' = ' + pr) + '. '
            + (pr % d === 0 ? d + ' divides ' + pr + ', since ' + nw(pr + ' = ' + d + ' · ' + (pr / d)) + '.' : d + ' does not divide ' + pr + '.') + ' '
            + d + (a % d === 0 ? ' divides ' : ' does not divide ') + a + ', and ' + d + (b % d === 0 ? ' divides ' : ' does not divide ') + b + '.</span>';
    }
    byId('lg-out').innerHTML = out;
}

/* ───────── tab 4: the even world ───────── */
/* every nondecreasing list of E-primes (even numbers that are not multiples of 4) with product n, for an even n.
   Write n = 2^k * m with m odd. Each E-prime is 2 times an odd number, so a list has k entries 2*a_i, and the odd parts a_i multiply to m. */
function ewWays(n){
    var k = 0, m = n, out = [];
    while (m % 2 === 0) { m = m / 2; k++; }
    (function rec(left, slots, min, acc){
        if (slots === 1) { if (left >= min) out.push(acc.concat([left])); return; }
        for (var a = min; Math.pow(a, slots) <= left; a += 2) { if (left % a === 0) rec(left / a, slots - 1, a, acc.concat([a])); }
    })(m, k, 1, []);
    return out.map(function(L){ return L.map(function(a){ return 2 * a; }); });
}
var EW_SHOW = 12;
function ewSet(n){ byId('ew-n').value = n; ewDraw(); }
function ewDraw(){
    var raw = byId('ew-n').value.trim(), n = /^\d+$/.test(raw) ? parseInt(raw, 10) : NaN, out;
    if (isNaN(n) || n < 2 || n > 2000) out = '<span class="no">Enter an even number from 2 to 2000.</span>';
    else if (n % 2) out = '<span class="no">' + n + ' is odd, so it is not in the even world.</span> Enter an even number from 2 to 2000.';
    else {
        var W = ewWays(n), k = W[0].length;
        if (k === 1) out = '<span class="big">' + n + ' is an E-prime</span><br>' + n + ' is not a multiple of 4, so it is not a product of two even numbers.';
        else {
            out = '<span class="big">' + n + ' in the even world: ' + W.length + plural(W.length, ' way', ' ways') + '</span>'
                + '<ul class="ew-list">' + W.slice(0, EW_SHOW).map(function(L){ return '<li>' + n + ' = ' + L.join(' · ') + '</li>'; }).join('') + '</ul>'
                + (W.length > EW_SHOW ? 'The first ' + EW_SHOW + ' of ' + W.length + ' ways are shown. ' : '')
                + (W.length > 1 ? '<span class="no">Factoring into E-primes is not unique here.</span>' : 'This number has only one factorization into E-primes.')
                + ' Every way uses ' + k + ' E-primes, because each E-prime holds a single factor of 2 and ' + n + ' holds ' + k + ' of them.';
        }
        out += '<br><span class="muted">In the integers: ' + nw(n + ' = ' + ppfHtml(n)) + (isPrime(n) ? ', a prime' : '') + '. By Theorem 6 there is no other way.</span>';
    }
    byId('ew-out').innerHTML = out;
}

/* ───────── tab 4: divisor builder ───────── */
var db = { n: 360, pf: [], pick: [] };
function dbSet(n){ byId('db-n').value = n; dbReset(); }
function dbReset(){
    var raw = byId('db-n').value.trim(), n = /^\d+$/.test(raw) ? parseInt(raw, 10) : NaN;
    if (isNaN(n) || n < 2 || n > 9999) { db.n = 0; byId('db-rows').innerHTML = ''; byId('db-lab').innerHTML = ''; byId('db-list').innerHTML = ''; byId('db-out').innerHTML = '<span class="no">Enter a whole number from 2 to 9999.</span>'; return; }
    db.n = n; db.pf = ppf(n); db.pick = db.pf.map(function(){ return 0; }); dbDraw();
}
function dbPick(i, e){ db.pick[i] = e; dbDraw(); }
function dbDraw(){
    var n = db.n, d = 1;
    byId('db-rows').innerHTML = db.pf.map(function(pe, i){
        var row = '<div class="db-row"><span class="db-p">copies of ' + pe[0] + '</span>';
        for (var e = 0; e <= pe[1]; e++) row += '<button class="chip-btn' + (db.pick[i] === e ? ' on' : '') + '" onclick="dbPick(' + i + ', ' + e + ')" aria-label="' + e + ' copies of ' + pe[0] + '">' + e + '</button>';
        return row + '</div>'; }).join('');
    db.pf.forEach(function(pe, i){ d *= Math.pow(pe[0], db.pick[i]); });
    var cnt = tau(n), choices = db.pf.map(function(pe){ return '(' + pe[1] + ' + 1)'; }).join('');
    var out = '<span class="big">' + nw('d = ' + db.pf.map(function(pe, i){ return pe[0] + '<sup>' + db.pick[i] + '</sup>'; }).join(' · ') + ' = ' + d) + '</span><br>'
        + nw(n + ' = ' + ppfHtml(n)) + '. No exponent in d is larger than the one in ' + n + ', so <span class="ok">' + d + ' divides ' + n + '</span>: ' + nw(n + ' = ' + d + ' · ' + (n / d)) + '.<br>'
        + 'Number of choices: ' + nw(choices + ' = ' + cnt) + '. So ' + n + ' has ' + cnt + ' positive divisors (Theorem 8)' + (cnt === 2 ? ', which means it is prime.' : '.');
    byId('db-out').innerHTML = out;
    byId('db-lab').innerHTML = 'All ' + cnt + ' divisors of ' + n;
    byId('db-list').innerHTML = divisors(n).map(function(x){ return '<span class="dg-chip' + (x === d ? ' cur' : '') + '">' + x + '</span>'; }).join('');
}

/* ───────── Primes Drill ───────── */
var DR_KEY = 'lcc-nt4-primes-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
        if (v === null) { drShow(i, '<span class="v no">Enter a whole number.</span> For example 6 or 24.'); return; }
        if (v === d.ans) { drMark(i, true); drShow(i, '<span class="v ok">Correct.</span> ' + d.sol); }
        else { drMark(i, false); drShow(i, '<span class="v no">Not quite.</span> ' + DRILL_HINT[d.kind] + again); }
        return;
    }
    var p = parseWhole(byId('dr-p-' + i).value), q = parseWhole(byId('dr-q-' + i).value);
    if (p === null || q === null) { drShow(i, '<span class="v no">Enter a whole number in both boxes.</span> For example 4 and 60.'); return; }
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

/* quick practice with new numbers: the smallest prime factor of n (n itself when n is prime) */
var qp = { n: 0, right: 0, total: 0, done: false };
function qpNew(){
    var n;
    if (Math.random() < 0.75) { do { n = randInt(49, 399); } while (n % 2 === 0 || n % 3 === 0 || n % 5 === 0); }
    else n = randInt(49, 399);
    qp.n = n; qp.done = false;
    byId('qp-q').textContent = 'n = ' + n;
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the explanation for n: its smallest prime factor, or the primes that were tested when n is prime */
function qpWhy(n){
    var f = factor(n), small = primesUpTo(Math.floor(Math.sqrt(n))), next = small[small.length - 1] + 1;
    while (!isPrime(next)) next++;
    if (f.length === 1) return n + ' is prime, so the answer is ' + n + ' itself. The primes whose square is at most ' + n + ' are ' + listAnd(small) + ', since ' + nw(next + ' · ' + next + ' = ' + (next * next)) + ' is too big. None of them divides ' + n + '.';
    var below = small.filter(function(p){ return p < f[0]; });
    return nw(n + ' = ' + f[0] + ' · ' + (n / f[0])) + ', so ' + f[0] + ' divides ' + n + '.' + (below.length ? ' The smaller ' + plural(below.length, 'prime ', 'primes ') + listAnd(below) + plural(below.length, ' does', ' do') + ' not divide ' + n + '.' : '') + ' The smallest prime factor is ' + f[0] + '.';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 7.'; fb.classList.add('show'); return; }
    var ans = factor(qp.n)[0], ok = (x === ans); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + qpWhy(qp.n) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt4-primes-checklist'; var mcState = {};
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

function drawAll(){ svReset(); euDraw(); lgDraw(); ewDraw(); dbReset(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt4 = { isPrime: isPrime, factor: factor, ppf: ppf, tau: tau, divisors: divisors, primesUpTo: primesUpTo, ewWays: ewWays, euProd: euProd, qpWhy: qpWhy, sv: sv, eu: eu, lg: lg, db: db };
window.__verifyHooks = function(){ var r = {};
    byId('sv-n').value = '100'; svReset(); r.sv0 = byId('sv-out').textContent; svNext(); r.sv1 = byId('sv-out').textContent; svNext(); r.sv2 = byId('sv-out').textContent; svAll(); r.svEnd = byId('sv-out').textContent; r.svPrimes = svFound().join(','); svInfo(91); r.sv91 = byId('sv-out').textContent; svReset();
    euSet([2, 3, 5]); r.eu1 = byId('eu-out').textContent; euSet([2, 3, 5, 7, 11, 13]); r.eu6 = byId('eu-out').textContent; euSet([2]); for (var i = 0; i < 9; i++) euAdd(); r.euChain = eu.list.join(',') + ' | ' + byId('eu-out').textContent; euSet([2, 3, 5]);
    lgSet(6); r.lg6 = byId('lg-out').textContent; lgSet(7); r.lg7 = byId('lg-out').textContent; lgPick(4, 9); r.lgSel = byId('lg-out').textContent; lgSet(6);
    ewSet(36); r.ew36 = byId('ew-out').textContent; ewSet(64); r.ew64 = byId('ew-out').textContent; ewSet(30); r.ew30 = byId('ew-out').textContent; ewSet(36);
    dbSet(360); dbPick(0, 1); dbPick(2, 1); r.db = byId('db-out').textContent + ' | ' + byId('db-lab').textContent; dbSet(360);
    return r; };
