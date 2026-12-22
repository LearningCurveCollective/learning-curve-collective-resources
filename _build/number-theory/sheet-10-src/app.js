/* ───────── Sheet 10 widgets: random numbers modulo n, the toy hash, the birthday problem, a source of bits, predicting a generator, drill, proof builder, checklist ───────── */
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
/* a division written out: 38 = 5 · 7 + 3 */
function qr(x, n){ var r = x % n; return fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n) + ' + ' + fmt(r); }
// The same line in two pieces, so that a long one can wrap before the remainder on a narrow screen.
function qrw(x, n){ var r = x % n; return nw(fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n)) + ' ' + nw('+ ' + fmt(r)); }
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

/* ───────── seeded random numbers ─────────
   A small general-purpose generator (not a cryptographic one). The page seeds it from the clock, so every visit differs.
   makeRng(seed) returns a function that gives whole numbers from 0 to 2^32 - 1; the same seed gives the same numbers. */
function makeRng(seed){
    var s = seed >>> 0;
    return function(){
        s = (s + 0x6D2B79F5) >>> 0;
        var t = s;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return (t ^ (t >>> 14)) >>> 0;
    };
}
var rng = makeRng(Date.now());
function rngSeed(seed){ rng = makeRng(seed); }
/* a whole number from 0 to N - 1, for N up to a few million */
function rngInt(N){ return Math.floor(rng() / 4294967296 * N); }

/* ───────── formatting of probabilities ───────── */
/* a fraction in lowest terms, as text: 8/11 */
function fracText(a, b){ var g = gcd(a, b) || 1; return (b / g === 1) ? fmt(a / g) : fmt(a / g) + '/' + fmt(b / g); }
/* a probability to four decimal places; very small and very large ones are named as such */
function prob(p){
    if (p <= 0) return '0';
    if (p >= 1) return '1';
    if (p < 0.00005) { var k = Math.floor(Math.log(p) / Math.LN10), m = p / Math.pow(10, k), ms = m.toFixed(1); if (ms === '10.0') { ms = '1.0'; k += 1; } return ms + ' × 10<sup>−' + (-k) + '</sup>'; }
    if (p > 0.99995) return 'more than 0.9999';
    return p.toFixed(4);
}

/* ───────── tab 1: random numbers modulo n ───────── */
var rd = { n: 55, k: 1 };
function rdSet(n, k){ rd.n = n; rd.k = k; byId('rd-n').value = n; byId('rd-k').value = k; rdDraw(); }
function rdRead(){ rd.n = clampInt(byId('rd-n').value, 2, 9999, 55); rd.k = clampInt(byId('rd-k').value, 1, 3, 1); byId('rd-n').value = rd.n; byId('rd-k').value = rd.k; rdDraw(); }
function rdExact(n, k){ var f = phi(n); return { f: f, p1: f / n, pk: Math.pow(f / n, k) }; }
function rdDraw(){
    var n = rd.n, k = rd.k, e = rdExact(n, k), f = e.f, bad = n - f;
    var one = nw(fmt(f) + '/' + fmt(n)) + (gcd(f, n) > 1 ? ' ' + nw('= ' + fracText(f, n)) : '') + ' ' + nw('≈ ' + prob(e.p1));
    var head = '<span class="big">P(' + (k === 1 ? 'the draw is' : 'all ' + k + ' draws are') + ' coprime to ' + fmt(n) + ') ≈ ' + prob(e.pk) + '</span><br>';
    var txt = nw('φ(' + fmt(n) + ') = ' + fmt(f)) + ': of the ' + fmt(n) + ' numbers from 0 to ' + fmt(n - 1) + ', ' + fmt(f) + ' ' + plural(f, 'is', 'are') + ' coprime to ' + fmt(n) + ' and ' + fmt(bad) + ' ' + plural(bad, 'shares', 'share') + ' a factor with it. '
        + (isPrime(n) ? fmt(n) + ' is prime, so only 0 shares a factor with it. ' : '')
        + 'One draw is coprime to ' + fmt(n) + ' with probability ' + one + '. ';
    if (k > 1) {
        var num = Math.pow(f, k), den = Math.pow(n, k);
        txt += 'By Theorem 2, ' + k + ' independent draws are all coprime with probability ' + nw('(' + fracText(f, n) + ')' + '<sup>' + k + '</sup>') + ' ' + nw('= ' + fracText(num, den)) + ' ' + nw('≈ ' + prob(e.pk)) + '. ';
    }
    var atLeast = 1 - e.pk, ub = Math.min(1, k * bad / n);
    txt += (k === 1 ? 'The draw shares' : 'At least one draw shares') + ' a factor with ' + fmt(n) + ' with probability ' + nw('1 − ' + prob(e.pk) + ' ≈ ' + prob(atLeast)) + '.'
        + (k > 1 ? ' The union bound gives at most ' + nw(k + ' · ' + fracText(bad, n) + ' ≈ ' + prob(ub)) + '.' : '');
    byId('rd-out').innerHTML = head + txt;
    byId('rd-out2').innerHTML = 'Choose "Run 1,000 trials" to compare this value with an experiment.';
}
/* one experiment of 1000 trials: the number of trials in which every draw is coprime to n */
function rdTrials(n, k){
    var hit = 0;
    for (var t = 0; t < 1000; t++) { var ok = true; for (var i = 0; i < k; i++) { if (gcd(rngInt(n), n) !== 1) ok = false; } if (ok) hit++; }
    return hit;
}
function rdRun(){
    var n = rd.n, k = rd.k, hit = rdTrials(n, k), e = rdExact(n, k);
    byId('rd-out2').innerHTML = '<span class="big">' + hit + ' of 1000 trials succeeded</span><br>In ' + hit + ' of 1000 trials ' + (k === 1 ? 'the draw was' : 'all ' + k + ' draws were') + ' coprime to ' + fmt(n) + ': a share of ' + (hit / 1000).toFixed(3) + '. The exact probability is about ' + prob(e.pk) + '. A run of 1000 trials usually lands within about 0.03 of the exact value. Run it again to see the count change.';
}

/* ───────── tab 2: the toy hash ───────── */
var TH_START = 7, TH_MOD = 101;
function thSteps(word){
    var out = [], h = TH_START;
    for (var i = 0; i < word.length; i++) { var a = word.charCodeAt(i) - 65, s = h + a, c = s * s * s; out.push({ ch: word.charAt(i), a: a, h: h, s: s, c: c, h2: c % TH_MOD }); h = c % TH_MOD; }
    return out;
}
function thValue(word){ var st = thSteps(word); return st.length ? st[st.length - 1].h2 : TH_START; }
function thWords(len){ var out = ['']; for (var i = 0; i < len; i++) { var next = []; out.forEach(function(w){ for (var c = 0; c < 26; c++) next.push(w + String.fromCharCode(65 + c)); }); out = next; } return out; }
var TH_TWO = null, TH_THREE = null;
/* for every fingerprint: the two-letter words that have it, and the number of three-letter words that have it */
function thIndex(){
    if (TH_TWO) return;
    TH_TWO = []; TH_THREE = [];
    for (var i = 0; i < TH_MOD; i++) { TH_TWO.push([]); TH_THREE.push(0); }
    thWords(2).forEach(function(w){ TH_TWO[thValue(w)].push(w); });
    thWords(3).forEach(function(w){ TH_THREE[thValue(w)]++; });
}
var th = { w: 'NO' };
function thSet(w){ th.w = w; byId('th-w').value = w; thDraw(); }
function thRead(){ var w = String(byId('th-w').value).toUpperCase().replace(/[^A-Z]/g, '').slice(0, 8); th.w = w; byId('th-w').value = w; thDraw(); }
function thTable(word){
    var heads = ['Letter', 'Its number a', 'Add: h + a', 'Cube', 'Reduce modulo 101: the new h'];
    var h = '<table class="cmp th"><tr class="hrow">' + heads.map(function(t){ return '<th>' + t + '</th>'; }).join('') + '</tr>';
    thSteps(word).forEach(function(s){
        var cells = [s.ch, String(s.a), nw(s.h + ' + ' + s.a + ' = ' + s.s), nw(sup(s.s, 3) + ' = ' + fmt(s.c)), qrw(s.c, TH_MOD) + ', so ' + nw('h = ' + s.h2)];
        h += '<tr>' + cells.map(function(t, i){ return '<td><span class="th-m">' + heads[i] + '</span>' + t + '</td>'; }).join('') + '</tr>';
    });
    return h + '</table>';
}
function thDraw(){
    var w = th.w, tab = byId('th-tab'), out2 = byId('th-out2');
    if (!w) { byId('th-out').innerHTML = '<span class="big">Enter a word</span><br>Use one to eight letters from A to Z.'; tab.innerHTML = ''; out2.innerHTML = ''; out2.style.display = 'none'; return; }
    thIndex();
    var v = thValue(w), two = TH_TWO[v], others = two.filter(function(x){ return x !== w; });
    byId('th-out').innerHTML = '<span class="big">T(' + w + ') = ' + v + '</span><br>Start with ' + nw('h = ' + TH_START) + '. The table takes the ' + plural(w.length, 'letter', w.length + ' letters from left to right') + ': add the letter\'s number to h, cube the sum, and keep the remainder on division by 101.';
    tab.innerHTML = thTable(w);
    out2.style.display = '';
    out2.innerHTML = '<span class="big">' + two.length + ' two-letter words have the fingerprint ' + v + '</span><br>They are ' + listAnd(two) + '. '
        + (w.length === 2 ? (others.length ? 'So ' + w + ' collides with ' + plural(others.length, 'the other one', 'each of the other ' + others.length) + '. ' : '') : '')
        + 'Among the ' + fmt(17576) + ' three-letter words, ' + TH_THREE[v] + ' have this fingerprint. Theorem 4 promises that some fingerprint is shared by at least 7 two-letter words and by at least 175 three-letter words.';
}

/* ───────── tab 3: the birthday problem ───────── */
var bd = { n: 365, k: 23 };
function bdSet(n, k){ bd.n = n; bd.k = k; byId('bd-n').value = n; byId('bd-k').value = k; bdDraw(); }
function bdRead(){ bd.n = clampInt(byId('bd-n').value, 2, 1000000, 365); bd.k = clampInt(byId('bd-k').value, 1, 2000, 23); byId('bd-n').value = bd.n; byId('bd-k').value = bd.k; bdDraw(); }
/* the exact probability of a repeat among k draws from N values, and the two bounds */
function bdExact(N, k){
    var pairs = k * (k - 1) / 2, x = pairs / N, rep;
    if (k > N) rep = 1;
    else { var lg = 0; for (var i = 1; i < k; i++) lg += Math.log1p(-i / N); rep = -Math.expm1(lg); }
    return { pairs: pairs, x: x, rep: rep, low: -Math.expm1(-x), up: x };
}
function bdBar(label, v, cls, text){ var w = Math.max(0, Math.min(1, v)) * 100; return '<div class="bd-row"><span class="bd-lab">' + label + '</span><span class="bd-track"><span class="bd-fill ' + cls + '" style="width:' + w.toFixed(1) + '%"></span><span class="bd-half"></span></span><span class="bd-val">' + text + '</span></div>'; }
/* with 2 to N draws the exact value and the lower bound stay below 1, so a value that rounds to 1 is given in words */
var BD_NEAR1 = 'more than 0.9999';
function bdNear1(v){ return v > 0.99995; }
function bdDraw(){
    var N = bd.n, k = bd.k, e = bdExact(N, k);
    var head = '<span class="big">P(a repeat) ' + (k > N ? '= 1' : (k === 1 ? '= 0' : (bdNear1(e.rep) ? 'is ' + BD_NEAR1 : '≈ ' + prob(e.rep)))) + '</span><br>';
    var txt;
    if (k === 1) txt = 'One draw has nothing to repeat.';
    else if (k > N) txt = fmt(k) + ' draws from ' + fmt(N) + ' values: there are more draws than values, so a repeat is certain by the pigeonhole principle (Theorem 3).';
    else {
        /* a value of x with at most four decimals is printed in full with an equals sign */
        var xv = (e.pairs * 10000) % N === 0 ? '= ' + String(e.x) : '≈ ' + (e.x < 0.00005 ? prob(e.x) : e.x.toFixed(4));
        txt = fmt(k) + ' draws form ' + nw(fmt(k) + ' · ' + fmt(k - 1) + ' / 2 = ' + fmt(e.pairs)) + ' ' + plural(e.pairs, 'pair', 'pairs') + ', so ' + nw('x = ' + fmt(e.pairs) + '/' + fmt(N) + ' ' + xv) + '. Theorem 7 gives at least ' + (bdNear1(e.low) ? nw('1 − e<sup>−x</sup>') + ', which is ' + BD_NEAR1 : nw('1 − e<sup>−x</sup> ≈ ' + prob(e.low))) + ', and Theorem 6 gives at most ' + (e.up > 1 ? 'x, which is above 1 here and says nothing' : nw('x ' + xv)) + '. '
            + (e.rep >= 0.5 ? 'A repeat is at least as likely as not.' : 'A repeat is less likely than not.');
    }
    byId('bd-out').innerHTML = head + txt;
    byId('bd-bars').innerHTML = (k === 1 || k > N) ? '' : bdBar('lower bound', e.low, 'lo', bdNear1(e.low) ? BD_NEAR1 : prob(e.low)) + bdBar('exact', e.rep, 'ex', bdNear1(e.rep) ? BD_NEAR1 : prob(e.rep)) + bdBar('upper bound', e.up, 'up', e.up > 1 ? 'above 1' : prob(e.up));
    byId('bd-out2').innerHTML = 'Choose "Draw once" for one experiment, or "Run 1,000 trials" to count repeats in 1000 experiments.';
}
/* k draws from 0 to N - 1; first: the positions [i, j] (counted from 1) of the first repeat, or null */
function bdSample(N, k){
    var vals = [], seen = {}, first = null;
    for (var i = 0; i < k; i++) { var v = rngInt(N); vals.push(v); if (first === null && seen[v] !== undefined) first = [seen[v] + 1, i + 1]; if (seen[v] === undefined) seen[v] = i; }
    return { vals: vals, first: first };
}
function bdOnce(){
    var N = bd.n, k = bd.k, s = bdSample(N, k), show = s.vals.slice(0, 40), rv = s.first ? s.vals[s.first[1] - 1] : null;
    var list = show.map(function(v){ return (rv !== null && v === rv) ? '<b class="rep">' + fmt(v) + '</b>' : fmt(v); }).join(', ') + (k > 40 ? ', … (the first 40 of ' + fmt(k) + ' draws)' : '');
    byId('bd-out2').innerHTML = (s.first ? '<span class="big">A repeat: draws ' + s.first[0] + ' and ' + s.first[1] + ' both gave ' + fmt(rv) + '</span>' : '<span class="big">No repeat this time</span>')
        + '<br>The values are numbered from 0 to ' + fmt(N - 1) + '. The draws, in order: ' + list + '.';
}
/* the number of 1000 experiments in which k draws from N values contain a repeat */
function bdTrials(N, k){
    var stamp = new Int32Array(N), hit = 0;
    for (var t = 1; t <= 1000; t++) { for (var i = 0; i < k; i++) { var v = rngInt(N); if (stamp[v] === t) { hit++; break; } stamp[v] = t; } }
    return hit;
}
function bdRun(){
    var N = bd.n, k = bd.k, hit = bdTrials(N, k), e = bdExact(N, k);
    byId('bd-out2').innerHTML = '<span class="big">' + hit + ' of 1000 trials had a repeat</span><br>That is a share of ' + (hit / 1000).toFixed(3) + '. The exact probability is ' + (k > N ? '1' : (k === 1 ? '0' : (bdNear1(e.rep) ? BD_NEAR1 : 'about ' + prob(e.rep)))) + '. A run of 1000 trials usually lands within about 0.03 of the exact value.';
}

/* ───────── tab 4: a source of bits and two tests ───────── */
var LCG = { a: 12, c: 5, m: 101 };
/* 100 bits from one of the four sources */
function btBits(src, seed){
    var bits = [], i, r;
    if (src === 'alt') { for (i = 0; i < 100; i++) bits.push(i % 2); }
    else if (src === 'lcg') { var x = seed % LCG.m; for (i = 0; i < 100; i++) { x = (LCG.a * x + LCG.c) % LCG.m; bits.push(x % 2); } }
    else if (src === 'bias') { r = makeRng(seed); for (i = 0; i < 100; i++) bits.push(r() / 4294967296 < 0.6 ? 1 : 0); }
    else { r = makeRng(seed); for (i = 0; i < 100; i++) bits.push(r() >>> 31); }
    return bits;
}
function btOnes(bits){ return bits.reduce(function(s, b){ return s + b; }, 0); }
function btChanges(bits){ var c = 0; for (var i = 1; i < bits.length; i++) { if (bits[i] !== bits[i - 1]) c++; } return c; }
function btSet(src, seed){ byId('bt-src').value = src; byId('bt-seed').value = seed; btDraw(); }
function btNew(){ byId('bt-seed').value = rngInt(10000); btDraw(); }
function btDraw(){
    var src = byId('bt-src').value, seed = clampInt(byId('bt-seed').value, 0, 9999, 2026); byId('bt-seed').value = seed;
    var bits = btBits(src, seed), ones = btOnes(bits), ch = btChanges(bits), ok1 = ones >= 40 && ones <= 60, ok2 = ch >= 40 && ch <= 59, rows = [];
    for (var r = 0; r < 4; r++) { var groups = []; for (var g = 0; g < 5; g++) groups.push(bits.slice(r * 25 + g * 5, r * 25 + g * 5 + 5).join('')); rows.push('<span class="bt-line">' + groups.join(' ') + '</span>'); }
    byId('bt-bits').innerHTML = rows.join('');
    function verdict(ok){ return ok ? '<span class="ok">passes</span>' : '<span class="no">fails</span>'; }
    byId('bt-out').innerHTML = '<span class="big">' + ones + ' ' + plural(ones, 'one', 'ones') + ' and ' + ch + ' ' + plural(ch, 'change', 'changes') + '</span><br>Test 1 accepts from 40 to 60 ones: this string ' + verdict(ok1) + '. Test 2 accepts from 40 to 59 changes: this string ' + verdict(ok2) + '.';
    var x0 = seed % LCG.m, why;
    if (src === 'alt') why = 'The pattern has 50 ones, so test 1 accepts it. Every bit differs from the bit before it, so there are 99 changes and test 2 rejects it. The seed plays no part here. A string can be perfectly balanced and perfectly predictable.';
    else if (src === 'lcg') why = 'The toy generator starts from ' + nw('x<sub>0</sub> = ' + seed + ' mod 101 = ' + x0) + ', and the bits are the last binary digits of ' + nw('x<sub>1</sub>') + ' to ' + nw('x<sub>100</sub>') + '. '
        + (x0 === 73 ? '73 is the fixed point of the rule: ' + nw('12 · 73 + 5 = 881 = 8 · 101 + 73') + '. Every state is 73, so every bit is 1, and both tests reject the string.' : 'These 100 states are all the states except 73, in some order, so the string has 49 ones for every such seed. Both tests accept it. Yet three of the states reveal all the others (Theorem 8), and an observer could simply try all 101 seeds.');
    else if (src === 'bias') why = 'This source gives a 1 six times in ten on average, using the general-purpose generator with the seed ' + seed + '. Test 1 still accepts it in a little more than half of all runs: 100 bits are too few to show a bias of this size reliably. Choose "New seed" a few times and watch test 1.';
    else why = 'These bits come from a small general-purpose generator with the seed ' + seed + '. The same seed gives the same 100 bits every time. It passes both tests for most seeds. It is still not built for cryptography: this page offers only 10,000 seeds, so an observer could try every one of them.';
    byId('bt-out2').innerHTML = why;
}

/* ───────── tab 4: predict a linear congruential generator ───────── */
var pg = { m: 101, x: [10, 24, 91] };
function pgSet(m, a, b, c){ byId('pg-m').value = m; byId('pg-0').value = a; byId('pg-1').value = b; byId('pg-2').value = c; pgRead(); }
function pgRead(){
    pg.m = clampInt(byId('pg-m').value, 2, 9999, 101); byId('pg-m').value = pg.m;
    pg.x = [0, 1, 2].map(function(i){ var v = clampInt(byId('pg-' + i).value, 0, pg.m - 1, 0); byId('pg-' + i).value = v; return v; });
    pgDraw();
}
/* every pair [a, c] from 0 to m - 1 whose rule turns x0 into x1 and x1 into x2 */
function pgFits(m, x){
    var out = [];
    for (var a = 0; a < m; a++) { var c = mod(x[1] - a * x[0], m); if ((a * x[1] + c) % m === x[2]) out.push([a, c]); }
    return out;
}
function pgNext(m, a, c, x, count){ var out = []; for (var i = 0; i < count; i++) { x = (a * x + c) % m; out.push(x); } return out; }
function pgDraw(){
    var m = pg.m, x = pg.x, d0 = mod(x[1] - x[0], m), d1 = mod(x[2] - x[1], m), g = gcd(d0, m), out = byId('pg-out'), out2 = byId('pg-out2');
    var diffs = nw('x<sub>1</sub> − x<sub>0</sub> = ' + x[1] + ' − ' + x[0] + (x[1] - x[0] < 0 ? ' ≡ ' + d0 : ' = ' + d0)) + ' and ' + nw('x<sub>2</sub> − x<sub>1</sub> = ' + x[2] + ' − ' + x[1] + (x[2] - x[1] < 0 ? ' ≡ ' + d1 : ' = ' + d1)) + ', modulo ' + fmt(m) + '. ';
    out2.style.display = '';
    if (g === 1) {
        var iv = modInv(d0, m), prod = d1 * iv, a = prod % m, raw = x[1] - a * x[0], c = mod(raw, m), nx = pgNext(m, a, c, x[2], 5);
        out.innerHTML = '<span class="big">a = ' + fmt(a) + ' and c = ' + fmt(c) + '</span><br>' + diffs + nw('gcd(' + fmt(d0) + ', ' + fmt(m) + ') = 1') + ', so Theorem 8 applies. The inverse of ' + fmt(d0) + ' modulo ' + fmt(m) + ' is ' + fmt(iv) + ': ' + nw(fmt(d0) + ' · ' + fmt(iv) + ' = ' + fmt(d0 * iv)) + ' ' + nw('= ' + fmt((d0 * iv - 1) / m) + ' · ' + fmt(m) + ' + 1') + '. So ' + nw('a ≡ ' + fmt(d1) + ' · ' + fmt(iv) + ' = ' + fmt(prod)) + (prod === a ? '' : ' ' + nw('≡ ' + fmt(a))) + ' and ' + nw('c ≡ ' + x[1] + ' − ' + fmt(a) + ' · ' + x[0] + ' = ' + fmt(raw)) + (raw === c ? '' : ' ' + nw('≡ ' + fmt(c))) + '.';
        out2.innerHTML = '<span class="big">Next outputs: ' + nx.map(fmt).join(', ') + '</span><br>Check with the outputs you entered: ' + nw(fmt(a) + ' · ' + x[0] + ' + ' + fmt(c) + ' = ' + fmt(a * x[0] + c) + (a * x[0] + c === x[1] ? '' : ' ≡ ' + x[1])) + ' and ' + nw(fmt(a) + ' · ' + x[1] + ' + ' + fmt(c) + ' = ' + fmt(a * x[1] + c) + (a * x[1] + c === x[2] ? '' : ' ≡ ' + x[2])) + '. <span class="ok">Three outputs were enough to predict the generator.</span>';
        return;
    }
    var fits = pgFits(m, x), why = (d0 === 0 ? 'The first two outputs are equal, so their difference is 0 and has no inverse.' : nw('gcd(' + fmt(d0) + ', ' + fmt(m) + ') = ' + fmt(g)) + ', so ' + fmt(d0) + ' has no inverse modulo ' + fmt(m) + '.');
    if (!fits.length) {
        out.innerHTML = '<span class="big">No rule of this form fits</span><br>' + diffs + why + ' <span class="no">Theorem 8 does not apply,</span> and a search through every a from 0 to ' + fmt(m - 1) + ' finds no pair (a, c) that produces these three outputs in a row. Check the numbers you entered.';
        out2.innerHTML = ''; out2.style.display = 'none'; return;
    }
    var shown = fits.slice(0, 4).map(function(f){ return nw('(' + fmt(f[0]) + ', ' + fmt(f[1]) + ')'); }), nx0 = pgNext(m, fits[0][0], fits[0][1], x[2], 5);
    var same = fits.every(function(f){ return pgNext(m, f[0], f[1], x[2], 5).join() === nx0.join(); });
    out.innerHTML = '<span class="big">' + fmt(fits.length) + ' ' + plural(fits.length, 'pair fits', 'pairs (a, c) fit') + '</span><br>' + diffs + why + ' <span class="no">Theorem 8 does not apply.</span> A search through every a from 0 to ' + fmt(m - 1) + ' finds ' + fmt(fits.length) + ' ' + plural(fits.length, 'pair', 'pairs') + ' (a, c) that ' + plural(fits.length, 'produces', 'produce') + ' these three outputs: ' + shown.join(', ') + (fits.length > 4 ? ' and ' + fmt(fits.length - 4) + ' more' : '') + '.';
    out2.innerHTML = '<span class="big">Next outputs: ' + nx0.map(fmt).join(', ') + '</span><br>' + (same ? (fits.length > 1 ? 'Every pair that fits gives these same outputs. So a and c are not determined here, and the generator is predicted all the same.' : 'The one pair that fits gives these outputs.') : 'These come from the first pair. Other pairs give other outputs, so more outputs are needed to decide.');
}

/* ───────── Probability Drill ───────── */
var DR_KEY = 'lcc-nt10-prob-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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
    /* a fraction with the right value that is not in lowest terms is not counted as a miss */
    if (d.frac && q !== 0 && !(p === d.ans[0] && q === d.ans[1]) && p * d.ans[1] === q * d.ans[0]) { drShow(i, '<span class="v">Right value, not yet in lowest terms.</span> Divide both numbers by their greatest common divisor and enter the result.'); return; }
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

/* quick practice with new words: the toy fingerprint of a two-letter word */
var qp = { w: '', right: 0, total: 0, done: false };
function qpNew(){
    var w;
    do { w = String.fromCharCode(65 + randInt(0, 25)) + String.fromCharCode(65 + randInt(0, 25)); } while (w === qp.w);
    qp.w = w; qp.done = false;
    byId('qp-q').innerHTML = 'Find ' + nw('T(' + w + ')') + '.';
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the working for a fingerprint, in the words of the sheet */
function qpWhy(w){
    return 'Start with ' + nw('h = 7') + '. ' + thSteps(w).map(function(s){
        return s.ch + ' is ' + s.a + ': ' + nw(s.h + ' + ' + s.a + ' = ' + s.s) + ' and ' + nw(sup(s.s, 3) + ' = ' + fmt(s.c)) + ' ' + nw('= ' + fmt((s.c - s.h2) / TH_MOD) + ' · 101 + ' + s.h2) + ', so ' + nw('h = ' + s.h2) + '.'; }).join(' ') + ' So ' + nw('T(' + w + ') = ' + thValue(w)) + '.';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 51.'; fb.classList.add('show'); return; }
    var ans = thValue(qp.w), ok = (x === ans), first = thValue(qp.w.charAt(0)), rev = thValue(qp.w.charAt(1) + qp.w.charAt(0));
    qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> '
        + (!ok && x === first ? 'That is the value of h after the first letter. The second letter still has to be worked in. ' : '')
        + (!ok && x !== first && x === rev ? 'That is the fingerprint of the letters in the other order. Work from left to right. ' : '')
        + qpWhy(qp.w) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt10-prob-checklist'; var mcState = {};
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

function drawAll(){ rdDraw(); thDraw(); bdDraw(); btDraw(); pgDraw(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt10 = { gcd: gcd, mod: mod, isPrime: isPrime, factorize: factorize, phi: phi, modInv: modInv, makeRng: makeRng, rngSeed: rngSeed, rngInt: rngInt, prob: prob, fracText: fracText,
    rdExact: rdExact, rdTrials: rdTrials, thSteps: thSteps, thValue: thValue, thWords: thWords, bdExact: bdExact, bdSample: bdSample, bdTrials: bdTrials, btBits: btBits, btOnes: btOnes, btChanges: btChanges,
    pgFits: pgFits, pgNext: pgNext, qpWhy: qpWhy, rd: rd, th: th, bd: bd, pg: pg, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    /* a table as text: cells joined by " ; ", rows by " / "; the phone-only column labels are left out */
    function tbl(id){ return Array.prototype.map.call(byId(id).querySelectorAll('tr'), function(tr){ return Array.prototype.map.call(tr.children, function(c){ var k = c.cloneNode(true), m = k.querySelector('.th-m'); if (m) k.removeChild(m); return k.textContent; }).join(' ; '); }).join(' / '); }
    function bars(){ return Array.prototype.map.call(byId('bd-bars').querySelectorAll('.bd-row'), function(row){ return row.querySelector('.bd-lab').textContent + ' ' + row.querySelector('.bd-fill').style.width + ' ' + row.querySelector('.bd-val').textContent; }).join(' / '); }
    [[55, 1], [55, 2], [55, 3], [2021, 1], [30, 3], [101, 1], [2, 1], [9999, 3], [77, 1], [97, 2], [64, 2], [1000, 1]].forEach(function(a){ rdSet(a[0], a[1]); r['rd' + a.join('_')] = txt('rd-out'); });
    rngSeed(20261222); rdSet(55, 2); rdRun(); r['rdrun55_2'] = txt('rd-out2'); rdSet(2021, 1); rdRun(); r['rdrun2021_1'] = txt('rd-out2'); rdSet(55, 1);
    ['NO', 'ON', 'NOW', 'ER', 'KEY', 'PRIME', 'A', 'B', 'HI', 'ZZZZZZZZ', 'BNO', 'TEN', 'FOUR', ''].forEach(function(w){ thSet(w); r['th' + w] = txt('th-out') + ' | ' + tbl('th-tab') + ' | ' + txt('th-out2'); }); thSet('NO');
    [[365, 23], [101, 13], [365, 40], [1000, 38], [65536, 302], [365, 1], [365, 2], [365, 366], [20, 6], [2, 2], [2, 3], [1000000, 1178], [1000000, 2], [1000000, 2000], [10, 4], [12, 5], [365, 57], [365, 100], [7, 7]].forEach(function(a){ bdSet(a[0], a[1]); r['bd' + a.join('_')] = txt('bd-out') + ' | ' + bars(); });
    rngSeed(77); bdSet(365, 23); bdOnce(); r['bdonce365_23'] = txt('bd-out2'); bdRun(); r['bdrun365_23'] = txt('bd-out2'); bdSet(101, 13); bdRun(); r['bdrun101_13'] = txt('bd-out2'); bdSet(20, 50); bdOnce(); r['bdonce20_50'] = txt('bd-out2'); bdSet(1000000, 5); bdOnce(); r['bdonce1e6_5'] = txt('bd-out2'); bdSet(365, 23);
    [['gen', 2026], ['gen', 1], ['gen', 0], ['lcg', 10], ['lcg', 2026], ['lcg', 73], ['lcg', 174], ['alt', 5], ['bias', 2026], ['bias', 7], ['gen', 9999]].forEach(function(a){ btSet(a[0], a[1]); r['bt' + a.join('_')] = txt('bt-bits') + ' | ' + txt('bt-out') + ' | ' + txt('bt-out2'); }); btSet('gen', 2026);
    [[101, 10, 24, 91], [101, 29, 50, 100], [1000, 5, 112, 359], [100, 10, 30, 70], [11, 2, 7, 6], [11, 3, 5, 0], [101, 73, 73, 73], [101, 5, 5, 6], [100, 10, 30, 75], [9999, 1, 2, 4], [2, 0, 1, 0], [12, 3, 7, 3], [101, 91, 24, 10]].forEach(function(a){ pgSet(a[0], a[1], a[2], a[3]); r['pg' + a.join('_')] = txt('pg-out') + ' | ' + txt('pg-out2'); }); pgSet(101, 10, 24, 91);
    rngSeed(Date.now());
    ['NO', 'AB', 'ZZ', 'BA'].forEach(function(w){ r['qp' + w] = qpWhy(w).replace(/<[^>]+>/g, ''); });
    return r;
};
