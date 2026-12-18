/* ───────── Sheet 9 widgets: the key builder, encrypt and decrypt, every message under one key, two attacks, drill, proof builder, checklist ───────── */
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
function lcm(a, b){ return a / gcd(a, b) * b; }
/* the remainder of a on division by n, from 0 to n - 1, also for a negative a */
function mod(a, n){ return ((a % n) + n) % n; }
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
/* the units modulo n, for n >= 2 */
function units(n){ var out = []; for (var a = 1; a < n; a++) { if (gcd(a, n) === 1) out.push(a); } return out; }
/* the inverse of a modulo n, from 1 to n - 1, for gcd(a, n) = 1 and n >= 2; null when there is none */
function inv(a, n){ a = mod(a, n); for (var x = 1; x < n; x++) { if ((a * x) % n === 1) return x; } return null; }
/* a division written out: 38 = 5 · 7 + 3 */
function qr(x, n){ var r = x % n; return fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n) + ' + ' + fmt(r); }
// The same line in two pieces, so that a long one can wrap before the remainder on a narrow screen.
function qrw(x, n){ var r = x % n; return nw(fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n)) + ' ' + nw('+ ' + fmt(r)); }
/* a^e reduced modulo n by square and multiply; every product stays below n^2, so n may be as large as a million */
function powMod(a, e, n){ var r = 1 % n, b = a % n; while (e > 0) { if (e % 2 === 1) r = (r * b) % n; b = (b * b) % n; e = Math.floor(e / 2); } return r; }
function binary(e){ return e.toString(2); }
/* e as a sum of different powers of 2, largest first: 16 + 4 + 2 + 1 */
function binSum(e){ var out = [], b = binary(e); for (var i = 0; i < b.length; i++) { if (b.charAt(i) === '1') out.push(fmt(Math.pow(2, b.length - 1 - i))); } return out.join(' + '); }
function sup(base, e){ return base + '<sup>' + e + '</sup>'; }

/* the rows [k, r_k, q_k, x_k, y_k] of the extended Euclidean table for the pair (a, b): a * x_k + b * y_k = r_k in every row */
function xtRows(a, b){
    var rows = [[0, a, null, 1, 0], [1, b, null, 0, 1]];
    while (rows[rows.length - 1][1] !== 0) {
        var p = rows[rows.length - 2], c = rows[rows.length - 1], q = Math.floor(p[1] / c[1]);
        c[2] = q; rows.push([c[0] + 1, p[1] - q * c[1], null, p[3] - q * c[3], p[4] - q * c[4]]);
    }
    return rows;
}
/* the inverse of a modulo n from 1 to n - 1, read from the table, or -1 when gcd(a, n) is not 1 */
function modInv(a, n){ a = mod(a, n); if (n < 2 || gcd(a, n) !== 1) return -1; if (a === 1) return 1; var r = xtRows(n, a); return mod(r[r.length - 2][4], n); }
/* the extended table as HTML, in the markup of the sheet's own tables */
function xtHtml(a, b){
    var rows = xtRows(a, b), last = rows.length - 2;
    var h = '<table class="rep xt"><tr><th>k</th><th>q<sub>k</sub></th><th>r<sub>k</sub></th><th>x<sub>k</sub></th><th>y<sub>k</sub></th><th class="chk">check: ' + fmt(a) + '·x<sub>k</sub> + ' + fmt(b) + '·y<sub>k</sub></th></tr>';
    rows.forEach(function(r){
        h += '<tr' + (r[0] === last ? ' class="ans"' : (r[1] === 0 ? ' class="zero"' : '')) + '><td>' + r[0] + '</td><td>' + (r[2] === null ? '' : fmt(r[2])) + '</td><td>' + fmt(r[1]) + '</td><td>' + fmt(r[3]) + '</td><td>' + fmt(r[4]) + '</td><td class="chk">' + nw(fmt(a) + '(' + fmt(r[3]) + ') + ' + fmt(b) + '(' + fmt(r[4]) + ') = ' + fmt(r[1])) + '</td></tr>';
    });
    return h + '</table>';
}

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
    for (var i = 1; i < used.length; i++) { var p = cur * used[i]; parts.push(nw(fmt(cur) + ' · ' + fmt(used[i])) + ' ' + nw('= ' + fmt(p)) + (p < n ? '' : ' ' + nw('≡ ' + fmt(p % n)))); cur = p % n; }
    return { text: parts.join(', then '), value: cur };
}
/* e = 16 + 4 + 2 + 1 = 10111, in pieces that can wrap before a plus sign or the last equals sign on a narrow screen */
function smBinary(e){
    var T = binSum(e).split(' + ');
    if (T.length < 2) return nw(fmt(e) + ' = ' + binary(e));
    return nw(fmt(e) + ' = ' + T[0]) + T.slice(1).map(function(t){ return ' ' + nw('+ ' + t); }).join('') + ' ' + nw('= ' + binary(e));
}
/* the square-and-multiply table for a^e modulo n, with the list of used values */
function sqTable(a, e, n){
    var C = smChain(a, e, n), used = C.filter(function(c){ return c.bit; }).map(function(c){ return c.v; });
    var heads = ['Exponent', 'Power of ' + fmt(a) + ', reduced modulo ' + fmt(n), 'Binary digit of ' + fmt(e), 'Used'];
    var h = '<table class="cmp sq"><tr class="hrow">' + heads.map(function(t){ return '<th>' + t + '</th>'; }).join('') + '</tr>';
    C.forEach(function(c){
        var cells = [fmt(c.ex), smWork(a, n, c), c.bit ? '1' : '0', c.bit ? 'yes' : 'no'];
        h += '<tr' + (c.bit ? ' class="used"' : '') + '>' + cells.map(function(t, i){ return '<td><span class="th-m">' + heads[i] + '</span>' + t + '</td>'; }).join('') + '</tr>';
    });
    return { html: h + '</table>', used: used, bits: C.length, ones: used.length };
}
/* "4 squarings and 3 more multiplications, 7 in all" */
function sqCost(t){ var a = t.bits - 1, b = t.ones - 1; return a + ' ' + plural(a, 'squaring', 'squarings') + ' and ' + b + ' more ' + plural(b, 'multiplication', 'multiplications') + ', ' + (a + b) + ' in all'; }

/* what is wrong with a pair of numbers offered as the two primes of a key, as a sentence, or '' when they are two different primes */
function primeProblem(p, q){
    function why(x){ var f = factorize(x); return x < 2 ? '' : ' (' + x + ' = ' + f.map(function(t){ var a = []; for (var i = 0; i < t[1]; i++) a.push(t[0]); return a.join(' · '); }).join(' · ') + ')'; }
    if (!isPrime(p) && !isPrime(q)) return 'Neither ' + p + why(p) + ' nor ' + q + why(q) + ' is a prime.';
    if (!isPrime(p)) return p + ' is not a prime' + why(p) + '.';
    if (!isPrime(q)) return q + ' is not a prime' + why(q) + '.';
    return '';
}

/* ───────── tab 1: build a key ───────── */
var kb = { p: 5, q: 11, e: 7 };
function kbSet(p, q, e){ kb.p = p; kb.q = q; kb.e = e; byId('kb-p').value = p; byId('kb-q').value = q; byId('kb-e').value = e; kbDraw(); }
function kbRead(){ kb.p = clampInt(byId('kb-p').value, 2, 997, 5); kb.q = clampInt(byId('kb-q').value, 2, 997, 11); kb.e = clampInt(byId('kb-e').value, 1, 999999, 7); byId('kb-p').value = kb.p; byId('kb-q').value = kb.q; byId('kb-e').value = kb.e; kbDraw(); }
/* the allowed exponents nearest to e, one below and one above when they exist, from 2 to f - 1 */
function kbNear(e, f){ var out = [], a; for (a = Math.min(e, f) - 1; a >= 2; a--) { if (gcd(a, f) === 1) { out.push(a); break; } } for (a = e + 1; a < f; a++) { if (gcd(a, f) === 1) { out.push(a); break; } } return out; }
function kbDraw(){
    var p = kb.p, q = kb.q, e = kb.e, bad = primeProblem(p, q), tab = byId('kb-tab'), out2 = byId('kb-out2');
    tab.innerHTML = ''; out2.innerHTML = ''; out2.style.display = 'none';
    if (bad) { byId('kb-out').innerHTML = '<span class="big">Not a key</span><br><span class="no">' + bad + '</span> An RSA modulus is a product of two primes. Enter primes for p and q.'; return; }
    if (p === q) { byId('kb-out').innerHTML = '<span class="big">Not a key</span><br><span class="no">The two primes must be different.</span> For ' + nw('p = q = ' + p) + ' the modulus would be ' + nw(sup(p, 2) + ' = ' + fmt(p * p)) + ', and decryption fails for some messages. Tab 3 shows this case.'; return; }
    var n = p * q, f = (p - 1) * (q - 1), g = gcd(e, f);
    var head = '<span class="big">' + nw('n = ' + fmt(n)) + ' and ' + nw('φ(n) = ' + fmt(f)) + '</span><br>' + nw('n = ' + p + ' · ' + q + ' = ' + fmt(n)) + ' and ' + nw('φ(n) = ' + (p - 1) + ' · ' + (q - 1) + ' = ' + fmt(f)) + '. ';
    if (f <= 2) { byId('kb-out').innerHTML = head + '<span class="no">No exponent fits.</span> The exponent must satisfy ' + nw('1 < e < φ(n)') + ', and no whole number lies strictly between 1 and ' + f + '. Choose larger primes.'; return; }
    if (e === 1) { byId('kb-out').innerHTML = head + '<span class="no">e = 1 is not used.</span> It is coprime to φ(n), but ' + nw(sup('m', 1) + ' = m') + ', so every message would be its own ciphertext. Choose e with ' + nw('1 < e < ' + fmt(f)) + '.'; return; }
    if (e >= f) { byId('kb-out').innerHTML = head + '<span class="no">e is too large.</span> Choose e with ' + nw('1 < e < φ(n) = ' + fmt(f)) + '.'; return; }
    byId('kb-out').innerHTML = head + 'The table runs the extended Euclidean algorithm on ' + fmt(f) + ' and ' + fmt(e) + '.';
    tab.innerHTML = xtHtml(f, e); out2.style.display = '';
    if (g !== 1) {
        var near = kbNear(e, f);
        out2.innerHTML = '<span class="big">No private exponent exists</span><br>The last nonzero remainder is ' + g + ', so ' + nw('gcd(' + fmt(e) + ', ' + fmt(f) + ') = ' + g) + '. <span class="no">e shares the factor ' + g + ' with φ(n).</span> By Theorem 1, no d satisfies ' + nw(fmt(e) + ' · d ≡ 1 (mod ' + fmt(f) + ')') + '.' + (near.length ? ' The nearest allowed ' + plural(near.length, 'exponent is ', 'exponents are ') + listAnd(near.map(fmt)) + '.' : '');
        return;
    }
    var rows = xtRows(f, e), r = rows[rows.length - 2], y = r[4], d = mod(y, f), ed = e * d;
    out2.innerHTML = '<span class="big">d = ' + fmt(d) + '</span><br>The row with remainder 1 reads ' + nw(fmt(f) + '(' + fmt(r[3]) + ') + ' + fmt(e) + '(' + fmt(y) + ') = 1') + ', so the coefficient of e is ' + fmt(y) + '. '
        + (y < 0 ? 'It is negative, so add φ(n): ' + nw('d = ' + fmt(y) + ' + ' + fmt(f) + ' = ' + fmt(d)) + '. ' : 'It already lies from 1 to ' + fmt(f - 1) + '. ')
        + 'Check: ' + nw(fmt(e) + ' · ' + fmt(d) + ' = ' + fmt(ed)) + ' ' + nw('= ' + fmt((ed - 1) / f) + ' · ' + fmt(f) + ' + 1') + '. <span class="ok">Public key ' + nw('(' + fmt(n) + ', ' + fmt(e) + ')') + ', private exponent ' + fmt(d) + '.</span>'
        + (d === e ? ' Here d = e: this exponent is its own inverse, so the public key would also decrypt. Choose another e.' : '');
}

/* ───────── tab 2: encrypt a message, then decrypt it ───────── */
var ed = { p: 5, q: 11, e: 7, m: 13 };
function edSet(p, q, e, m){ ed.p = p; ed.q = q; ed.e = e; ed.m = m; byId('ed-p').value = p; byId('ed-q').value = q; byId('ed-e').value = e; byId('ed-m').value = m; edDraw(); }
function edRead(){ ed.p = clampInt(byId('ed-p').value, 2, 997, 5); ed.q = clampInt(byId('ed-q').value, 2, 997, 11); ed.e = clampInt(byId('ed-e').value, 1, 999999, 7); ed.m = clampInt(byId('ed-m').value, 0, 999999, 13);
    byId('ed-p').value = ed.p; byId('ed-q').value = ed.q; byId('ed-e').value = ed.e; byId('ed-m').value = ed.m; edDraw(); }
function edDraw(){
    var p = ed.p, q = ed.q, e = ed.e, m = ed.m, bad = primeProblem(p, q);
    ['ed-enc', 'ed-dec'].forEach(function(id){ byId(id).innerHTML = ''; });
    ['ed-mid', 'ed-out2'].forEach(function(id){ byId(id).innerHTML = ''; byId(id).style.display = 'none'; });
    function stop(html){ byId('ed-out').innerHTML = '<span class="big">Not a key</span><br>' + html; }
    if (bad) { stop('<span class="no">' + bad + '</span> Enter primes for p and q.'); return; }
    if (p === q) { stop('<span class="no">The two primes must be different.</span> Tab 3 shows what goes wrong when ' + nw('p = q') + '.'); return; }
    var n = p * q, f = (p - 1) * (q - 1), g = gcd(e, f);
    if (e < 2 || e >= f) { stop('<span class="no">The exponent must satisfy ' + nw('1 < e < φ(n) = ' + fmt(f)) + '.</span>'); return; }
    if (g !== 1) { stop('<span class="no">' + nw('gcd(' + fmt(e) + ', ' + fmt(f) + ') = ' + g) + ', so this e has no private exponent</span> (Theorem 1). Build a key in tab 1 first.'); return; }
    var d = modInv(e, f);
    if (m >= n) { byId('ed-out').innerHTML = '<span class="big">The message is too large</span><br><span class="no">A message is a number from 0 to ' + nw('n − 1 = ' + fmt(n - 1)) + '.</span> The numbers ' + fmt(m) + ' and ' + fmt(m % n) + ' have the same remainder modulo ' + fmt(n) + ', so they would have the same ciphertext.'; return; }
    var c = powMod(m, e, n), T1 = sqTable(m, e, n), T2 = sqTable(c, d, n), back = powMod(c, d, n), gm = gcd(m, n);
    byId('ed-out').innerHTML = '<span class="big">Key: ' + nw('n = ' + fmt(n)) + ', ' + nw('e = ' + fmt(e)) + ', ' + nw('d = ' + fmt(d)) + '</span><br>' + nw('n = ' + p + ' · ' + q) + ' and ' + nw('φ(n) = ' + fmt(f)) + '. Encrypt ' + nw('m = ' + fmt(m)) + ' with the public key: ' + smBinary(e) + ' in binary.';
    byId('ed-enc').innerHTML = T1.html;
    var P1 = smProduct(n, T1.used), P2 = smProduct(n, T2.used), mid = byId('ed-mid'), out2 = byId('ed-out2');
    mid.style.display = ''; out2.style.display = '';
    mid.innerHTML = '<span class="big">' + nw('c = ' + sup(fmt(m), fmt(e)) + ' mod ' + fmt(n)) + ' ' + nw('= ' + fmt(c)) + '</span><br>Multiply the rows marked yes: ' + P1.text + '. That took ' + sqCost(T1) + '. Now decrypt ' + nw('c = ' + fmt(c)) + ' with ' + nw('d = ' + fmt(d)) + ': ' + smBinary(d) + ' in binary.';
    byId('ed-dec').innerHTML = T2.html;
    out2.innerHTML = '<span class="big">' + nw(sup(fmt(c), fmt(d)) + ' mod ' + fmt(n)) + ' ' + nw('= ' + fmt(back)) + '</span><br>Multiply the rows marked yes: ' + P2.text + '. That took ' + sqCost(T2) + '. <span class="ok">The message ' + fmt(m) + ' is back.</span>'
        + (c === m ? ' This message is its own ciphertext. Tab 3 explains which messages are.' : '')
        + (gm > 1 && m > 0 ? ' Note that ' + nw('gcd(' + fmt(m) + ', ' + fmt(n) + ') = ' + fmt(gm)) + ', so Theorem 2 does not cover this message. Theorem 4 in tab 3 does.' : '');
}

/* ───────── tab 3: every message under one key ───────── */
var mp = { p: 3, q: 11, e: 3 };
function mpSet(p, q, e){ mp.p = p; mp.q = q; mp.e = e; byId('mp-p').value = p; byId('mp-q').value = q; byId('mp-e').value = e; mpDraw(); }
function mpRead(){ mp.p = clampInt(byId('mp-p').value, 2, 13, 3); mp.q = clampInt(byId('mp-q').value, 2, 13, 11); mp.e = clampInt(byId('mp-e').value, 1, 200, 3); byId('mp-p').value = mp.p; byId('mp-q').value = mp.q; byId('mp-e').value = mp.e; mpDraw(); }
/* how many columns one block of the table has */
function mpWidth(p, q){ var n = p * q, M = Math.max(p, q); return n <= 11 ? n : (M >= 7 ? M : 2 * M); }
/* the facts about the rule m -> m^e mod n on 0, ..., n - 1 */
function mpFacts(n, e){
    var vals = [], count = {}, m, distinct = 0, fixed = [], clash = null;
    for (m = 0; m < n; m++) { var c = powMod(m, e, n); vals.push(c); if (!count[c]) { count[c] = []; distinct++; } count[c].push(m); if (c === m) fixed.push(m); }
    for (m = 0; m < n && !clash; m++) { if (count[vals[m]].length > 1 && vals[m] !== 0) clash = [vals[m], count[vals[m]]]; }
    for (m = 0; m < n && !clash; m++) { if (count[vals[m]].length > 1) clash = [vals[m], count[vals[m]]]; }
    return { vals: vals, count: count, distinct: distinct, fixed: fixed, clash: clash };
}
function mpDraw(){
    var p = mp.p, q = mp.q, e = mp.e, bad = primeProblem(p, q), out2 = byId('mp-out2');
    byId('mp-tab').innerHTML = ''; out2.innerHTML = ''; out2.style.display = 'none';
    if (bad) { byId('mp-out').innerHTML = '<span class="big">Not a key</span><br><span class="no">' + bad + '</span> Enter primes for p and q.'; return; }
    var n = p * q, same = (p === q), f = same ? p * (p - 1) : (p - 1) * (q - 1), g = gcd(e, f), F = mpFacts(n, e), W = mpWidth(p, q), h = '<table class="op-table row pv mp">', m, k;
    for (k = 0; k < n; k += W) {
        if (k) h += '<tr class="gap"><td colspan="' + (W + 1) + '"></td></tr>';
        h += '<tr><th class="corner">m</th>';
        for (m = k; m < Math.min(n, k + W); m++) h += '<th' + (gcd(m, n) > 1 ? ' class="nu"' : '') + '>' + m + '</th>';
        h += '</tr><tr><th class="corner">c</th>';
        for (m = k; m < Math.min(n, k + W); m++) h += '<td class="' + (F.count[F.vals[m]].length > 1 ? 'rep' : (F.vals[m] === m ? 'one' : '')) + '">' + F.vals[m] + '</td>';
        h += '</tr>';
    }
    byId('mp-tab').innerHTML = h + '</table>';
    byId('mp-out').innerHTML = '<span class="big">' + nw('n = ' + n) + ', ' + nw('c = ' + sup('m', e) + ' mod ' + n) + '</span><br>' + nw('n = ' + p + ' · ' + q) + (same ? ', which is not a product of two different primes. ' + nw('φ(' + n + ') = ' + sup(p, 2) + ' − ' + p + ' = ' + f) : ' and ' + nw('φ(n) = ' + (p - 1) + ' · ' + (q - 1) + ' = ' + f)) + ', and ' + nw('gcd(' + e + ', ' + f + ') = ' + g) + '.';
    out2.style.display = '';
    var lost = '';
    if (F.clash) lost = 'For example the messages ' + listAnd(F.clash[1].slice(0, 5)) + (F.clash[1].length > 5 ? ' and others' : '') + ' all have the ciphertext ' + F.clash[0] + '.';
    if (F.distinct < n) {
        out2.innerHTML = '<span class="big">Only ' + F.distinct + ' different ' + plural(F.distinct, 'ciphertext', 'ciphertexts') + ' for ' + n + ' messages</span><br><span class="no">Messages are lost.</span> ' + lost + ' No rule can decrypt such a ciphertext. '
            + (same ? 'The exponent ' + (g === 1 ? 'is coprime to φ(n), so the units still come back (Theorem 2). ' : 'is not coprime to φ(n) either. ') + 'The proof of Theorem 4 needs two different primes.' : 'The reason is ' + nw('gcd(' + e + ', ' + f + ') = ' + g) + ': this exponent is not allowed (Theorem 1).');
        return;
    }
    var d = modInv(e, f), ok = true;
    for (m = 0; m < n; m++) { if (powMod(F.vals[m], d, n) !== m) ok = false; }
    var nonUnits = n - phi(n);
    out2.innerHTML = '<span class="big">' + n + ' messages, ' + n + ' different ciphertexts</span><br><span class="ok">Every number from 0 to ' + (n - 1) + ' appears exactly once in the rows marked c</span> (Theorem 5). '
        + (e % f === 1 ? 'But this exponent leaves every message unchanged, so it hides nothing. ' : 'The private exponent is ' + nw('d = ' + d) + (ok ? ', and the page checked that ' + nw(sup('c', d) + ' mod ' + n) + ' returns all ' + n + ' messages. ' : '. ')
        + 'Of the messages, ' + nonUnits + ' share a factor with ' + n + ', and they come back too (Theorem 4). ' + plural(F.fixed.length, 'One message is its own ciphertext: ', F.fixed.length + ' messages are their own ciphertext: ') + F.fixed.join(', ') + '.');
}

/* ───────── tab 4: two attacks on small keys ───────── */
var AT_MAX = 9999999999999;
function atSetN(n){ byId('at-n').value = n; atFactor(); }
/* trial division by 2 and then by the odd numbers from 3: [smallest divisor found or 0, number of divisions made] */
function atTrial(n){
    var count = 1; if (n % 2 === 0) return [2, 1];
    for (var d = 3; d * d <= n; d += 2) { count++; if (n % d === 0) return [d, count]; }
    return [0, count];
}
function atFactor(){
    var n = clampInt(byId('at-n').value, 4, AT_MAX, 2021); byId('at-n').value = n;
    var T = atTrial(n), d = T[0], k = T[1], out;
    if (!d) out = '<span class="big">' + fmt(n) + ' is a prime</span><br>None of the ' + fmt(k) + ' ' + plural(k, 'division', 'divisions') + ' left the remainder 0, and the next candidate is larger than ' + nw('√n') + '. <span class="no">A prime cannot be an RSA modulus</span>: anyone could compute ' + nw('φ(n) = n − 1') + '.';
    else {
        var c = n / d, both = isPrime(c) && c !== d;
        out = '<span class="big">' + nw(fmt(n)) + ' ' + nw('= ' + fmt(d) + ' · ' + fmt(c)) + '</span><br>Found after ' + fmt(k) + ' ' + plural(k, 'division', 'divisions') + (d === 2 ? ': the first one, by 2. ' : ': by 2, and then by the odd numbers from 3 to ' + fmt(d) + '. ')
            + (both ? '<span class="ok">Both factors are prime</span>, so this is the factoring of an RSA modulus, and ' + nw('φ(n) = ' + fmt(d - 1) + ' · ' + fmt(c - 1)) + ' ' + nw('= ' + fmt((d - 1) * (c - 1))) + '. ' : (c === d ? 'The two factors are equal, so this is not an RSA modulus. ' : 'The factor ' + fmt(c) + ' is not prime, so this is not a product of two primes. '))
            + 'Checking the answer takes one multiplication. Finding it took ' + fmt(k) + ' ' + plural(k, 'division', 'divisions') + '.';
    }
    byId('at-out1').innerHTML = out;
}
function atSetG(a, b){ byId('at-a').value = a; byId('at-b').value = b; atGcd(); }
/* the lines [a, q, b, r] of Euclid's algorithm, larger number first */
function atLines(a, b){ var L = []; while (b) { var r = a % b; L.push([a, (a - r) / b, b, r]); a = b; b = r; } return L; }
function atGcd(){
    var a = clampInt(byId('at-a').value, 2, AT_MAX, 8633), b = clampInt(byId('at-b').value, 2, AT_MAX, 7387); byId('at-a').value = a; byId('at-b').value = b;
    var hi = Math.max(a, b), lo = Math.min(a, b), L = atLines(hi, lo), g = gcd(a, b), out;
    var lines = '<span class="at-lines">' + L.map(function(t){ return '<span class="at-line">' + nw(fmt(t[0])) + ' ' + nw('= ' + fmt(t[1]) + ' · ' + fmt(t[2])) + ' ' + nw('+ ' + fmt(t[3])) + '</span>'; }).join('') + '</span>';
    var count = L.length + ' ' + plural(L.length, 'line', 'lines');
    if (a === b) out = '<span class="big">The two numbers are equal</span><br>Enter two different moduli.';
    else if (g === 1) out = '<span class="big">gcd(' + fmt(a) + ', ' + fmt(b) + ') = 1</span><br>' + lines + 'Euclid\'s algorithm took ' + count + '. The last nonzero remainder is 1, so the two moduli share no prime. <span class="ok">This attack learns nothing from this pair.</span>';
    else if (g === lo) out = '<span class="big">gcd(' + fmt(a) + ', ' + fmt(b) + ') = ' + fmt(g) + '</span><br>' + lines + 'The smaller number divides the larger one, so these are not two RSA moduli.';
    else {
        var ca = a / g, cb = b / g, allPrime = isPrime(g) && isPrime(ca) && isPrime(cb), square = (ca === g || cb === g);
        out = '<span class="big">gcd(' + fmt(a) + ', ' + fmt(b) + ') = ' + fmt(g) + '</span><br>' + lines + 'Euclid\'s algorithm took ' + count + '. The last nonzero remainder is ' + fmt(g) + '. <span class="no">Both moduli are factored:</span> ' + nw(fmt(a)) + ' ' + nw('= ' + fmt(g) + ' · ' + fmt(ca)) + ' and ' + nw(fmt(b)) + ' ' + nw('= ' + fmt(g) + ' · ' + fmt(cb)) + '. '
            + (allPrime && !square ? 'All three factors are prime, so the two keys share the prime ' + fmt(g) + ' (Theorem 7), and both private exponents can now be computed.'
                : (allPrime ? 'One of the two numbers is the square of ' + fmt(g) + ', so these were not two RSA moduli. The common factor still splits both numbers.'
                : 'Not all of these factors are prime, so these were not two RSA moduli. The common factor still splits both numbers.'));
    }
    byId('at-out2').innerHTML = out;
}

/* ───────── RSA Drill ───────── */
var DR_KEY = 'lcc-nt9-rsa-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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

/* quick practice with new numbers: the private exponent of a small key */
var QP_PRIMES = [3, 5, 7, 11, 13, 17];
var qp = { p: 0, q: 0, e: 0, right: 0, total: 0, done: false };
/* the exponents offered for phi(n) = f: from 3 to 23, coprime to f, and not their own inverse */
function qpChoices(f){ var out = []; for (var e = 3; e < f && e <= 23; e += 2) { if (gcd(e, f) === 1 && modInv(e, f) !== e) out.push(e); } return out; }
function qpNew(){
    var p, q, e, list;
    do {
        var i = randInt(0, QP_PRIMES.length - 2), j = randInt(i + 1, QP_PRIMES.length - 1);
        p = QP_PRIMES[i]; q = QP_PRIMES[j]; list = qpChoices((p - 1) * (q - 1));
        e = list.length ? list[randInt(0, list.length - 1)] : 0;
    } while (!e || (p === qp.p && q === qp.q && e === qp.e));
    qp.p = p; qp.q = q; qp.e = e; qp.done = false;
    byId('qp-q').innerHTML = nw('p = ' + p) + ', ' + nw('q = ' + q) + ', ' + nw('e = ' + e);
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the working for the private exponent, in the words of the sheet */
function qpWhy(p, q, e){
    var n = p * q, f = (p - 1) * (q - 1), rows = xtRows(f, e), r = rows[rows.length - 2], y = r[4], d = mod(y, f), ed = e * d;
    var lines = atLines(f, e).filter(function(t){ return t[3] !== 0; }).map(function(t){ return nw(fmt(t[0]) + ' = ' + fmt(t[1]) + ' · ' + fmt(t[2]) + ' + ' + fmt(t[3])); }).join(', then ');
    return nw('n = ' + p + ' · ' + q + ' = ' + n) + ' and ' + nw('φ(n) = ' + (p - 1) + ' · ' + (q - 1) + ' = ' + f) + '. Euclid\'s algorithm: ' + lines + '. Working back through the lines gives ' + nw(f + '(' + fmt(r[3]) + ') + ' + e + '(' + fmt(y) + ') = 1') + ', so the coefficient of ' + e + ' is ' + fmt(y) + '. '
        + (y < 0 ? 'It is negative, so add φ(n): ' + nw('d = ' + fmt(y) + ' + ' + f + ' = ' + d) + '. ' : 'So ' + nw('d = ' + d) + '. ')
        + 'Check: ' + nw(e + ' · ' + d + ' = ' + fmt(ed)) + ' ' + nw('= ' + ((ed - 1) / f) + ' · ' + f + ' + 1') + '.';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 23.'; fb.classList.add('show'); return; }
    var n = qp.p * qp.q, f = (qp.p - 1) * (qp.q - 1), ans = modInv(qp.e, f), ok = (x === ans), near = (!ok && mod(x - ans, f) === 0), modN = (!ok && !near && x === modInv(qp.e, n));
    qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> '
        + (near ? 'Your number is in the right class modulo ' + f + ', but the private exponent is the one from 1 to ' + (f - 1) + ', which is ' + ans + '. ' : '')
        + (modN ? 'That is the inverse of ' + qp.e + ' modulo ' + nw('n = ' + n) + '. The private exponent is the inverse modulo ' + nw('φ(n) = ' + f) + '. ' : '')
        + qpWhy(qp.p, qp.q, qp.e) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt9-rsa-checklist'; var mcState = {};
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

function drawAll(){ kbDraw(); edDraw(); mpDraw(); atFactor(); atGcd(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt9 = { gcd: gcd, lcm: lcm, mod: mod, isPrime: isPrime, factorize: factorize, phi: phi, powMod: powMod, modInv: modInv, xtRows: xtRows, smChain: smChain, mpFacts: mpFacts, mpWidth: mpWidth, atTrial: atTrial, atLines: atLines, qpChoices: qpChoices, qpWhy: qpWhy, kb: kb, ed: ed, mp: mp, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    /* a table as text: cells joined by " ; ", rows by " / "; the phone-only column labels are left out; "*" marks a gold cell, "!" a repeated one, "#" a shaded heading */
    function tbl(id){ return Array.prototype.map.call(byId(id).querySelectorAll('tr'), function(tr){ return Array.prototype.map.call(tr.children, function(c){ var k = c.cloneNode(true), m = k.querySelector('.th-m'); if (m) k.removeChild(m); return k.textContent + (c.classList.contains('one') ? '*' : '') + (c.classList.contains('rep') ? '!' : '') + (c.classList.contains('nu') ? '#' : ''); }).join(' ; ') + (tr.classList.contains('ans') ? ' <ans>' : '') + (tr.classList.contains('used') ? ' <used>' : ''); }).join(' / '); }
    function kbT(){ return txt('kb-out') + ' | ' + tbl('kb-tab') + ' | ' + txt('kb-out2'); }
    function edT(){ return txt('ed-out') + ' | ' + tbl('ed-enc') + ' | ' + txt('ed-mid') + ' | ' + tbl('ed-dec') + ' | ' + txt('ed-out2'); }
    function mpT(){ return txt('mp-out') + ' | ' + tbl('mp-tab') + ' | ' + txt('mp-out2'); }
    [[5, 11, 7], [43, 47, 17], [7, 11, 17], [13, 17, 11], [5, 11, 5], [5, 11, 8], [5, 11, 1], [5, 11, 41], [5, 11, 9], [2, 3, 5], [2, 5, 3], [4, 11, 7], [6, 9, 5], [5, 5, 3], [997, 991, 65537], [3, 11, 3], [61, 67, 17]].forEach(function(a){ kbSet(a[0], a[1], a[2]); r['kb' + a.join('_')] = kbT(); }); kbSet(5, 11, 7);
    [[5, 11, 7, 13], [43, 47, 17, 1000], [7, 11, 17, 30], [5, 11, 7, 15], [5, 11, 7, 10], [5, 11, 7, 68], [5, 11, 5, 3], [5, 5, 3, 2], [4, 11, 3, 2], [5, 11, 41, 2], [997, 991, 65537, 999999], [997, 991, 65537, 123456], [5, 11, 7, 0], [5, 11, 7, 1], [3, 11, 3, 5], [7, 11, 17, 14]].forEach(function(a){ edSet(a[0], a[1], a[2], a[3]); r['ed' + a.join('_')] = edT(); }); edSet(5, 11, 7, 13);
    [[3, 11, 3], [5, 11, 7], [7, 11, 17], [5, 11, 5], [3, 3, 5], [3, 3, 3], [13, 13, 5], [2, 3, 5], [4, 5, 3], [11, 13, 7], [3, 5, 9], [5, 11, 41], [5, 5, 3], [2, 2, 3]].forEach(function(a){ mpSet(a[0], a[1], a[2]); r['mp' + a.join('_')] = mpT(); }); mpSet(3, 11, 3);
    [2021, 8633, 1022117, 1000036000099, 97, 4, 9, 30, 49, 1000003, 999999999989].forEach(function(n){ atSetN(n); r['atN' + n] = txt('at-out1'); }); atSetN(2021);
    [[8633, 7387], [7387, 8633], [4087, 4331], [2021, 8633], [1000036000099, 1000040000111], [55, 55], [55, 11], [12, 18], [323, 221]].forEach(function(a){ atSetG(a[0], a[1]); r['atG' + a.join('_')] = txt('at-out2'); }); atSetG(8633, 7387);
    r.qpWhy = [qpWhy(5, 11, 7), qpWhy(3, 11, 3), qpWhy(7, 11, 17), qpWhy(11, 13, 7), qpWhy(5, 13, 5), qpWhy(7, 13, 11)].join(' || ');
    r.qpChoices = [8, 12, 20, 24, 40, 48, 60, 72, 120].map(function(f){ return f + ': ' + qpChoices(f).join(' '); }).join(' | ');
    return r; };
