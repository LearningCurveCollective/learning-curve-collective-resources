/* ───────── Sheet 8 widgets: the grid of remainders, the pair solver, three congruences, the units in the grid, drill, proof builder, checklist ───────── */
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
/* the smallest x >= 0 with x = a (mod m) and x = b (mod n), or null when no integer has both remainders */
function crt(a, m, b, n){ var L = lcm(m, n); for (var x = mod(b, n); x < L; x += n) { if (mod(x - a, m) === 0) return x; } return null; }
/* a division written out: 38 = 5 · 7 + 3 */
function qr(x, n){ var r = x % n; return fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n) + ' + ' + fmt(r); }
// The same line in two pieces, so that a long one can wrap before the remainder on a narrow screen.
function qrw(x, n){ var r = x % n; return nw(fmt(x) + ' = ' + fmt((x - r) / n) + ' · ' + fmt(n)) + ' ' + nw('+ ' + fmt(r)); }
/* the coefficient of t: "t" for 1, "7t" for 7 */
function ct(c){ return c === 1 ? 't' : fmt(c) + 't'; }

/* the grid of remainders as a table: row r = x mod m, column s = x mod n, and the cell holds the smallest x >= 0 with that pair.
   opt.units marks the cells that hold a number coprime to m * n and the unit headings; opt.pick makes each cell a button
   that calls the named function with (r, s); opt.sel = [r, s] outlines one cell */
function gridHtml(m, n, opt){
    var h = '<table class="op-table crt" aria-label="the grid of remainders modulo ' + m + ' and modulo ' + n + '"><tr><th class="corner"><i>r</i> \\ <i>s</i></th>', r, s;
    for (s = 0; s < n; s++) h += '<th' + (opt.units && gcd(s, n) === 1 ? ' class="u"' : '') + '>' + s + '</th>';
    h += '</tr>';
    for (r = 0; r < m; r++) {
        h += '<tr><th' + (opt.units && gcd(r, m) === 1 ? ' class="u"' : '') + '>' + r + '</th>';
        for (s = 0; s < n; s++) {
            var x = crt(r, m, s, n), cls = [];
            if (x === null) cls.push('zero'); else if (opt.units && gcd(x, m * n) === 1) cls.push('one');
            if (opt.sel && opt.sel[0] === r && opt.sel[1] === s) cls.push('sel');
            var inner = x === null ? '' : String(x);
            if (opt.pick) inner = '<button class="cell" aria-label="row ' + r + ', column ' + s + (x === null ? ': no number' : ': ' + x) + '" onclick="' + opt.pick + '(' + r + ', ' + s + ')">' + inner + '</button>';
            h += '<td' + (cls.length ? ' class="' + cls.join(' ') + '"' : '') + ' data-r="' + r + '" data-s="' + s + '">' + inner + '</td>';
        }
        h += '</tr>';
    }
    return h + '</table>';
}

/* ───────── tab 1: the grid of remainders for m and n ───────── */
var rg = { m: 3, n: 5, r: 2, s: 3 };
/* a new pair of moduli starts with the pair of remainders (2, 3), or the nearest cell that the grid has */
function rgStart(){ rg.r = Math.min(2, rg.m - 1); rg.s = Math.min(3, rg.n - 1); }
function rgSet(m, n){ rg.m = m; rg.n = n; byId('rg-m').value = m; byId('rg-n').value = n; rgStart(); rgDraw(); }
function rgRead(){ rg.m = clampInt(byId('rg-m').value, 2, 9, 3); rg.n = clampInt(byId('rg-n').value, 2, 9, 5); byId('rg-m').value = rg.m; byId('rg-n').value = rg.n; rgStart(); rgDraw(); }
function rgPick(r, s){
    rg.r = r; rg.s = s;
    Array.prototype.forEach.call(byId('rg-grid').querySelectorAll('td'), function(td){ td.classList.toggle('sel', td.getAttribute('data-r') === String(r) && td.getAttribute('data-s') === String(s)); });
    rgOut();
}
function rgDraw(){ byId('rg-grid').innerHTML = gridHtml(rg.m, rg.n, { pick: 'rgPick', sel: [rg.r, rg.s] }); rgOut(); }
function rgOut(){
    var m = rg.m, n = rg.n, r = rg.r, s = rg.s, g = gcd(m, n), L = lcm(m, n), mn = m * n, x = crt(r, m, s, n), out;
    if (g === 1) {
        out = '<span class="big">x ≡ ' + x + ' (mod ' + mn + ')</span><br>' + nw('gcd(' + m + ', ' + n + ') = 1') + ', so each of the ' + nw(m + ' · ' + n + ' = ' + mn) + ' cells holds exactly one number from 0 to ' + (mn - 1) + ' (Theorem 2). The cell in row ' + r + ' and column ' + s + ' holds ' + x + ': ' + nw(qr(x, m)) + ' and ' + nw(qr(x, n)) + '. <span class="ok">Every integer with this pair of remainders is in the class of ' + x + ' modulo ' + mn + '</span>: ' + x + ', ' + (x + mn) + ', ' + (x + 2 * mn) + ' and so on.';
    } else {
        var lead = nw('gcd(' + m + ', ' + n + ') = ' + g) + ', so the pairs repeat after ' + nw('lcm(' + m + ', ' + n + ') = ' + L) + ' steps, and only ' + L + ' of the ' + mn + ' cells hold a number. ';
        var diff = 'The difference of the two remainders is ' + nw(s + ' − ' + r + ' = ' + fmt(s - r));
        if (x === null) out = '<span class="big">No number has the pair (' + r + ', ' + s + ')</span><br>' + lead + '<span class="no">The cell in row ' + r + ' and column ' + s + ' is empty.</span> ' + diff + ', which is not a multiple of ' + g + ' (Theorem 7, tab 3).';
        else out = '<span class="big">x ≡ ' + x + ' (mod ' + L + ')</span><br>' + lead + 'The cell in row ' + r + ' and column ' + s + ' holds ' + x + ': ' + nw(qr(x, m)) + ' and ' + nw(qr(x, n)) + '. ' + diff + ', a multiple of ' + g + '. <span class="ok">The integers with this pair of remainders are the class of ' + x + ' modulo ' + L + '</span> (Theorem 7, tab 3).';
    }
    byId('rg-out').innerHTML = out;
}

/* ───────── tab 2: solve x = a (mod m), x = b (mod n) by substitution ───────── */
var sv = { a: 3, m: 7, b: 5, n: 11 };
function svSet(a, m, b, n){ sv.a = a; sv.m = m; sv.b = b; sv.n = n; byId('sv-a').value = a; byId('sv-m').value = m; byId('sv-b').value = b; byId('sv-n').value = n; svDraw(); }
function svRead(){
    sv.a = clampInt(byId('sv-a').value, 0, 9999, 3); sv.m = clampInt(byId('sv-m').value, 2, 999, 7); sv.b = clampInt(byId('sv-b').value, 0, 9999, 5); sv.n = clampInt(byId('sv-n').value, 2, 999, 11);
    byId('sv-a').value = sv.a; byId('sv-m').value = sv.m; byId('sv-b').value = sv.b; byId('sv-n').value = sv.n; svDraw();
}
/* the numbers of the substitution method. a0, b0: the reduced remainders. d = b0 - a0. ok: whether g = gcd(m, n) divides d.
   When ok: the congruence (m/g) t = d/g (mod n/g) has the solution t from 0 to n/g - 1, and x = a0 + m t lies from 0 to lcm(m, n) - 1 */
function svSolve(a, m, b, n){
    var a0 = mod(a, m), b0 = mod(b, n), g = gcd(m, n), d = b0 - a0, o = { a0: a0, b0: b0, g: g, L: lcm(m, n), d: d, ok: d % g === 0 };
    if (!o.ok) return o;
    o.m1 = m / g; o.n1 = n / g; o.d1 = d / g;
    o.t = o.n1 === 1 ? 0 : (inv(o.m1, o.n1) * mod(o.d1, o.n1)) % o.n1;
    o.x = a0 + m * o.t;
    return o;
}
/* adds the steps that solve c0 t = d0 (mod k), for gcd(c0, k) = 1 and k >= 2, to the list S */
function svLinear(S, c0, d0, k){
    var c = mod(c0, k), rhs = mod(d0, k), K = fmt(k), red = [];
    if (c !== c0) red.push(nw(fmt(c0) + ' ≡ ' + fmt(c)));
    if (rhs !== d0) red.push(nw(fmt(d0) + ' ≡ ' + fmt(rhs)));
    if (red.length) S.push('Reduce modulo ' + K + ': ' + red.join(' and ') + ', so the congruence reads ' + nw(ct(c) + ' ≡ ' + fmt(rhs) + ' (mod ' + K + ')') + '.');
    if (c === 1) { S.push('The coefficient of t is 1, so no inverse is needed: ' + nw('t ≡ ' + fmt(rhs) + ' (mod ' + K + ')') + '.'); return; }
    var I = inv(c, k), p = I * rhs;
    S.push('The inverse of ' + fmt(c) + ' modulo ' + K + ' is ' + fmt(I) + ', because ' + nw(fmt(c) + ' · ' + fmt(I) + ' = ' + qr(c * I, k)) + '.');
    S.push('Multiply by ' + fmt(I) + ': ' + nw('t ≡ ' + fmt(I) + ' · ' + fmt(rhs) + ' = ' + fmt(p) + (p >= k ? ' ≡ ' + fmt(p % k) : '')) + ' ' + nw('(mod ' + K + ')') + '.');
}
function svDraw(){
    var a = sv.a, m = sv.m, b = sv.b, n = sv.n, o = svSolve(a, m, b, n), S = [], out;
    var A = fmt(o.a0), B = fmt(o.b0), M = fmt(m), N = fmt(n), g = o.g, mn = fmt(m * n), red = [];
    if (o.a0 !== a) red.push(nw(fmt(a) + ' ≡ ' + A + ' (mod ' + M + ')'));
    if (o.b0 !== b) red.push(nw(fmt(b) + ' ≡ ' + B + ' (mod ' + N + ')'));
    if (red.length) S.push('Reduce the ' + plural(red.length, 'remainder', 'remainders') + ' first: ' + red.join(' and ') + '.');
    S.push('From the first congruence, ' + nw('x = ' + A + ' + ' + M + 't') + ' for an integer t.');
    S.push('Put it into the second: ' + nw(A + ' + ' + M + 't ≡ ' + B + ' (mod ' + N + ')') + ', so ' + nw(M + 't ≡ ' + B + ' − ' + A + ' = ' + fmt(o.d)) + ' ' + nw('(mod ' + N + ')') + '.');
    if (g === 1) svLinear(S, m, o.d, n);
    else {
        S.push('The moduli share a factor: ' + nw('gcd(' + M + ', ' + N + ') = ' + fmt(g)) + '. By Theorem 7 (tab 3) a solution exists exactly when ' + fmt(g) + ' divides ' + fmt(o.d) + '.');
        if (!o.ok) S.push(fmt(g) + ' does not divide ' + fmt(o.d) + ', so no integer t works.');
        else {
            S.push(fmt(g) + ' divides ' + fmt(o.d) + '. Divide the congruence, modulus included, by ' + fmt(g) + ': ' + nw(ct(o.m1) + ' ≡ ' + fmt(o.d1) + ' (mod ' + fmt(o.n1) + ')') + '.');
            if (o.n1 === 1) S.push('Modulo 1 every integer t works.'); else svLinear(S, o.m1, o.d1, o.n1);
        }
    }
    if (o.ok) {
        S.push('Take ' + nw('t = ' + fmt(o.t)) + ': ' + nw('x = ' + A + ' + ' + M + ' · ' + fmt(o.t) + ' = ' + fmt(o.x)) + '.');
        S.push('Check: ' + nw(qr(o.x, m)) + ' and ' + nw(qr(o.x, n)) + '.');
    }
    byId('sv-steps').innerHTML = S.map(function(s){ return '<li>' + s + '</li>'; }).join('');
    if (!o.ok) out = '<span class="big">No solution</span><br>' + nw('gcd(' + M + ', ' + N + ') = ' + fmt(g)) + ' does not divide ' + nw(B + ' − ' + A + ' = ' + fmt(o.d)) + '. <span class="no">No integer satisfies both congruences</span> (Theorem 7, tab 3). Modulo ' + fmt(g) + ' the first congruence says ' + nw('x ≡ ' + fmt(o.a0 % g)) + ' and the second says ' + nw('x ≡ ' + fmt(o.b0 % g)) + '.';
    else if (g === 1) out = '<span class="big">x ≡ ' + fmt(o.x) + ' (mod ' + mn + ')</span><br>' + nw('gcd(' + M + ', ' + N + ') = 1') + ', so the solutions are exactly one class modulo ' + nw(M + ' · ' + N + ' = ' + mn) + ' (Theorem 2). <span class="ok">' + fmt(o.x) + ' is the solution from 0 to ' + fmt(m * n - 1) + '.</span> The next two are ' + fmt(o.x + m * n) + ' and ' + fmt(o.x + 2 * m * n) + '.';
    else out = '<span class="big">x ≡ ' + fmt(o.x) + ' (mod ' + fmt(o.L) + ')</span><br>The moduli share the factor ' + fmt(g) + ', and the test of Theorem 7 passes. <span class="ok">The solutions are one class modulo ' + nw('lcm(' + M + ', ' + N + ') = ' + fmt(o.L)) + '</span>, not modulo ' + nw(M + ' · ' + N + ' = ' + mn) + '. The next two are ' + fmt(o.x + o.L) + ' and ' + fmt(o.x + 2 * o.L) + '.';
    byId('sv-out').innerHTML = out;
}

/* ───────── tab 3: three congruences ───────── */
var ch = { a: [2, 3, 2], n: [3, 5, 7] };
function chWrite(){ for (var i = 0; i < 3; i++) { byId('ch-a' + (i + 1)).value = ch.a[i]; byId('ch-n' + (i + 1)).value = ch.n[i]; } }
function chSet(a1, n1, a2, n2, a3, n3){ ch.a = [a1, a2, a3]; ch.n = [n1, n2, n3]; chWrite(); chDraw(); }
function chRead(){
    var da = [2, 3, 2], dn = [3, 5, 7];
    for (var i = 0; i < 3; i++) { ch.a[i] = clampInt(byId('ch-a' + (i + 1)).value, 0, 999, da[i]); ch.n[i] = clampInt(byId('ch-n' + (i + 1)).value, 2, 99, dn[i]); }
    chWrite(); chDraw();
}
/* the pairs of moduli that share a factor, as [n_i, n_j, gcd] */
function chShared(n){ var out = []; for (var i = 0; i < 3; i++) for (var j = i + 1; j < 3; j++) { var g = gcd(n[i], n[j]); if (g > 1) out.push([n[i], n[j], g]); } return out; }
/* the formula for pairwise coprime moduli: one row [a_i, n_i, N_i, N_i mod n_i, y_i, term] for each congruence */
function chRows(a, n){
    var N = n[0] * n[1] * n[2];
    return n.map(function(ni, i){ var Ni = N / ni, red = Ni % ni, y = ni === 1 ? 0 : inv(red, ni); return [a[i], ni, Ni, red, y, a[i] * Ni * y]; });
}
function chTable(heads, rows){
    return '<table class="cmp"><tr class="hrow">' + heads.map(function(t){ return '<th>' + t + '</th>'; }).join('') + '</tr>'
        + rows.map(function(R){ return '<tr>' + R.map(function(t, i){ return '<td><span class="th-m">' + heads[i] + '</span>' + t + '</td>'; }).join('') + '</tr>'; }).join('') + '</table>';
}
function chCong(raw, a, n){ return nw('x ≡ ' + (raw !== a ? fmt(raw) + ' ≡ ' : '') + fmt(a) + ' (mod ' + fmt(n) + ')'); }
function chDraw(){
    var n = ch.n, a = ch.a.map(function(v, i){ return mod(v, n[i]); }), sh = chShared(n), out, checks;
    function check(x){ return nw(qr(x, n[0])) + ', ' + nw(qr(x, n[1])) + ' and ' + nw(qr(x, n[2])); }
    if (!sh.length) {
        var N = n[0] * n[1] * n[2], R = chRows(a, n), sum = R[0][5] + R[1][5] + R[2][5], x = sum % N;
        var heads = ['Congruence', 'N<sub>i</sub> = N / n<sub>i</sub>', 'N<sub>i</sub> reduced modulo n<sub>i</sub>', 'Inverse y<sub>i</sub> modulo n<sub>i</sub>', 'Term a<sub>i</sub> N<sub>i</sub> y<sub>i</sub>'];
        byId('ch-table').innerHTML = chTable(heads, R.map(function(r, i){
            return [chCong(ch.a[i], r[0], r[1]), fmt(r[2]), r[2] >= r[1] ? nw(qr(r[2], r[1])) : fmt(r[2]),
                r[3] === 1 ? fmt(r[4]) + ', since ' + nw(fmt(r[2]) + ' ≡ 1') : fmt(r[4]) + ', since ' + nw(fmt(r[3]) + ' · ' + fmt(r[4]) + ' = ' + qr(r[3] * r[4], r[1])),
                nw(fmt(r[0]) + ' · ' + fmt(r[2]) + ' · ' + fmt(r[4]) + ' = ' + fmt(r[5]))];
        }));
        out = '<span class="big">x ≡ ' + fmt(x) + ' (mod ' + fmt(N) + ')</span><br>The moduli ' + n[0] + ', ' + n[1] + ' and ' + n[2] + ' are pairwise coprime, so the solutions are exactly one class modulo ' + nw('N = ' + n[0] + ' · ' + n[1] + ' · ' + n[2] + ' = ' + fmt(N)) + ' (Theorem 6). Add the terms: ' + nw(fmt(R[0][5])) + ' ' + nw('+ ' + fmt(R[1][5])) + ' ' + nw('+ ' + fmt(R[2][5])) + ' ' + nw('= ' + fmt(sum)) + (sum >= N ? ', and ' + qrw(sum, N) : '') + '. <span class="ok">Check:</span> ' + check(x) + '.';
    } else {
        var o1 = svSolve(a[0], n[0], a[1], n[1]), rows = [], o2 = null;
        function test(o, mm, nn){ return nw('gcd(' + fmt(mm) + ', ' + fmt(nn) + ') = ' + o.g) + (o.g === 1 ? ', so the test passes' : ', and ' + o.g + (o.ok ? ' divides ' : ' does not divide ') + fmt(o.d)); }
        rows.push(['1', chCong(ch.a[0], a[0], n[0]) + ', ' + chCong(ch.a[1], a[1], n[1]), test(o1, n[0], n[1]), o1.ok ? nw('x ≡ ' + fmt(o1.x) + ' (mod ' + fmt(o1.L) + ')') : 'no solution']);
        if (o1.ok) {
            o2 = svSolve(o1.x, o1.L, a[2], n[2]);
            rows.push(['2', nw('x ≡ ' + fmt(o1.x) + ' (mod ' + fmt(o1.L) + ')') + ', ' + chCong(ch.a[2], a[2], n[2]), test(o2, o1.L, n[2]), o2.ok ? nw('x ≡ ' + fmt(o2.x) + ' (mod ' + fmt(o2.L) + ')') : 'no solution']);
        }
        byId('ch-table').innerHTML = chTable(['Step', 'Pair of congruences', 'Test: does the GCD divide the difference of the remainders?', 'Result'], rows);
        var why = 'The moduli are not pairwise coprime: ' + listAnd(sh.map(function(p){ return nw('gcd(' + p[0] + ', ' + p[1] + ') = ' + p[2]); })) + '. The formula of Theorem 6 does not apply, so the table merges two congruences at a time with Theorem 7. ';
        if (o2 && o2.ok) out = '<span class="big">x ≡ ' + fmt(o2.x) + ' (mod ' + fmt(o2.L) + ')</span><br>' + why + '<span class="ok">Both tests pass.</span> The solutions are one class modulo ' + fmt(o2.L) + ', the least common multiple of the three moduli. Check: ' + check(o2.x) + '.';
        else out = '<span class="big">No solution</span><br>' + why + '<span class="no">Step ' + (o1.ok ? 2 : 1) + ' fails the test</span>, so no integer satisfies all three congruences.';
    }
    byId('ch-out').innerHTML = out;
}

/* ───────── tab 4: the units modulo mn in the grid ───────── */
var ug = { m: 3, n: 5 };
function ugSet(m, n){ ug.m = m; ug.n = n; byId('ug-m').value = m; byId('ug-n').value = n; ugDraw(); }
function ugRead(){ ug.m = clampInt(byId('ug-m').value, 2, 9, 3); ug.n = clampInt(byId('ug-n').value, 2, 9, 5); byId('ug-m').value = ug.m; byId('ug-n').value = ug.n; ugDraw(); }
function ugDraw(){
    var m = ug.m, n = ug.n, g = gcd(m, n), mn = m * n, L = lcm(m, n), Um = units(m), Un = units(n), U = units(mn), out;
    var fm = Um.length, fn = Un.length, f = U.length;
    byId('ug-grid').innerHTML = gridHtml(m, n, { units: true });
    if (g === 1) {
        out = '<span class="big">φ(' + mn + ') = φ(' + m + ') · φ(' + n + ') = ' + fm + ' · ' + fn + ' = ' + f + '</span><br>' + nw('gcd(' + m + ', ' + n + ') = 1') + '. The ' + plural(fm, 'unit', 'units') + ' modulo ' + m + ' ' + plural(fm, 'is ', 'are ') + listAnd(Um) + ', and the ' + plural(fn, 'unit', 'units') + ' modulo ' + n + ' ' + plural(fn, 'is ', 'are ') + listAnd(Un) + '. The highlighted cells fill ' + fm + ' ' + plural(fm, 'row', 'rows') + ' crossed with ' + fn + ' ' + plural(fn, 'column', 'columns') + ': ' + nw(fm + ' · ' + fn + ' = ' + f) + ' ' + plural(f, 'cell', 'cells') + '. <span class="ok">' + plural(f, 'It holds the one unit', 'They hold the ' + f + ' units') + ' modulo ' + mn + '</span>' + (f <= 24 ? ': ' + U.join(', ') : '') + ' (Theorem 8).';
    } else {
        var H = 0; for (var x = 0; x < L; x++) { if (gcd(x, mn) === 1) H++; }
        out = '<span class="big">φ(' + mn + ') = ' + f + ', but φ(' + m + ') · φ(' + n + ') = ' + (fm * fn) + '</span><br>' + nw('gcd(' + m + ', ' + n + ') = ' + g) + ', so Theorem 8 does not apply. Only ' + L + ' of the ' + mn + ' cells hold a number, and each of those cells is the pair of remainders of ' + g + ' numbers from 0 to ' + (mn - 1) + '. <span class="no">The numbers no longer match the cells one for one.</span> The grid highlights the ' + H + ' ' + plural(H, 'cell whose number is', 'cells whose numbers are') + ' coprime to ' + mn + '. There are ' + nw('φ(' + mn + ') = ' + f) + ' units modulo ' + mn + ', while ' + nw('φ(' + m + ') · φ(' + n + ') = ' + fm + ' · ' + fn + ' = ' + (fm * fn)) + '.';
    }
    byId('ug-out').innerHTML = out;
}

/* ───────── Remainders Drill ───────── */
var DR_KEY = 'lcc-nt8-crt-drill-missed'; var drMissed = {}, drRight = {}, drTried = {}, drList = [];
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

/* quick practice with new numbers: a pair of congruences with coprime moduli from 3 to 11 */
var qp = { a: 0, m: 0, b: 0, n: 0, right: 0, total: 0, done: false };
function qpNew(){
    var a, m, b, n;
    do { m = randInt(3, 11); n = randInt(3, 11); a = randInt(0, m - 1); b = randInt(0, n - 1); }
    while (gcd(m, n) !== 1 || a === b || (a === qp.a && m === qp.m && b === qp.b && n === qp.n));
    qp.a = a; qp.m = m; qp.b = b; qp.n = n; qp.done = false;
    byId('qp-q').innerHTML = nw('x ≡ ' + a + ' (mod ' + m + ')') + ' and ' + nw('x ≡ ' + b + ' (mod ' + n + ')');
    byId('qp-x').value = ''; var fb = byId('qp-fb'); fb.classList.remove('show'); fb.innerHTML = '';
}
/* the working for the pair, in the words of the sheet: write x from the congruence with the larger modulus */
function qpWhy(a, m, b, n){
    var big = m > n ? [a, m, b, n] : [b, n, a, m], A = big[0], M = big[1], B = big[2], K = big[3];
    var c = M % K, d = B - A, rhs = mod(d, K), x = crt(a, m, b, n), t = (x - A) / M;
    var s = 'Write ' + nw('x = ' + A + ' + ' + M + 't') + ' and put it into the congruence modulo ' + K + ': ' + nw(A + ' + ' + M + 't ≡ ' + B + ' (mod ' + K + ')') + '. Since ' + nw(M + ' ≡ ' + c + ' (mod ' + K + ')') + ', this reads ' + nw(ct(c) + ' ≡ ' + B + ' − ' + A + ' = ' + fmt(d) + (d === rhs ? '' : ' ≡ ' + rhs)) + ' ' + nw('(mod ' + K + ')') + '. ';
    if (c === 1) s += 'So ' + nw('t ≡ ' + rhs + ' (mod ' + K + ')') + '. ';
    else { var I = inv(c, K), p = I * rhs; s += 'The inverse of ' + c + ' modulo ' + K + ' is ' + I + ', since ' + nw(c + ' · ' + I + ' = ' + qr(c * I, K)) + '. So ' + nw('t ≡ ' + I + ' · ' + rhs + ' = ' + p + (p >= K ? ' ≡ ' + t : '')) + ' ' + nw('(mod ' + K + ')') + '. '; }
    return s + 'Then ' + nw('x = ' + A + ' + ' + M + ' · ' + t + ' = ' + x) + '. Check: ' + nw(qr(x, m)) + ' and ' + nw(qr(x, n)) + '.';
}
function qpCheck(){
    var fb = byId('qp-fb');
    if (qp.done) { qpNew(); return; }
    var x = parseWhole(byId('qp-x').value);
    if (x === null) { fb.innerHTML = '<span class="v no">Enter a whole number.</span> For example 8.'; fb.classList.add('show'); return; }
    var ans = crt(qp.a, qp.m, qp.b, qp.n), mn = qp.m * qp.n, ok = (x === ans), near = (!ok && mod(x - ans, mn) === 0); qp.total++; if (ok) qp.right++; qp.done = true;
    fb.innerHTML = '<span class="v ' + (ok ? 'ok">Correct.' : 'no">Not quite.') + '</span> ' + (near ? 'Your number is in the right class, but the question asks for the solution from 0 to ' + (mn - 1) + ', which is ' + ans + '. ' : '') + qpWhy(qp.a, qp.m, qp.b, qp.n) + ' Choose New question for another.';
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
var MC_KEY = 'lcc-nt8-crt-checklist'; var mcState = {};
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

function drawAll(){ rgDraw(); svDraw(); chDraw(); ugDraw(); }

window.addEventListener('DOMContentLoaded', function() {
    buildQuiz('qa'); buildQuiz('qb');
    fcInit();
    drillBuild('all'); qpNew();
    pbInit(); mcInit();
    drawAll();
    addTabNav();
});

/* verification hooks (used by the build check; harmless in the browser) */
window.__nt8 = { gcd: gcd, lcm: lcm, mod: mod, inv: inv, crt: crt, isPrime: isPrime, factorize: factorize, phi: phi, units: units, svSolve: svSolve, chRows: chRows, chShared: chShared, qpWhy: qpWhy, rg: rg, sv: sv, ch: ch, ug: ug, qp: qp };
window.__verifyHooks = function(){ var r = {};
    function txt(id){ return byId(id).textContent; }
    /* a grid as text: one line per row, "." for an empty cell, "*" after a marked cell, "^" after the picked cell, "u" after a unit heading */
    function grid(id){ return Array.prototype.map.call(byId(id).querySelectorAll('tr'), function(tr){ return Array.prototype.map.call(tr.children, function(c){ return (c.textContent === '' ? '.' : c.textContent) + (c.classList.contains('one') ? '*' : '') + (c.classList.contains('sel') ? '^' : '') + (c.classList.contains('u') ? 'u' : ''); }).join(' '); }).join(' / '); }
    function steps(){ return Array.prototype.map.call(byId('sv-steps').children, function(li){ return li.textContent; }).join(' # ') + ' | ' + txt('sv-out'); }
    function tbl(id){ return Array.prototype.map.call(byId(id).querySelectorAll('tr'), function(tr){ return Array.prototype.map.call(tr.children, function(c){ var k = c.cloneNode(true), m = k.querySelector('.th-m'); if (m) k.removeChild(m); return k.textContent; }).join(' ; '); }).join(' / '); }
    rgSet(3, 5); r.rg3_5 = grid('rg-grid') + ' | ' + txt('rg-out'); rgPick(0, 0); r.rg3_5_00 = grid('rg-grid') + ' | ' + txt('rg-out'); rgSet(4, 6); r.rg4_6 = grid('rg-grid') + ' | ' + txt('rg-out'); rgPick(1, 3); r.rg4_6_13 = txt('rg-out'); rgPick(3, 0); r.rg4_6_30 = txt('rg-out'); rgSet(6, 9); r.rg6_9 = grid('rg-grid') + ' | ' + txt('rg-out'); rgSet(2, 4); r.rg2_4 = grid('rg-grid') + ' | ' + txt('rg-out'); rgSet(4, 9); r.rg4_9 = txt('rg-out'); rgSet(9, 9); r.rg9_9 = txt('rg-out'); rgSet(3, 5);
    svSet(3, 7, 5, 11); r.sv3_7_5_11 = steps(); svSet(2, 3, 3, 5); r.sv2_3_3_5 = steps(); svSet(7, 13, 4, 17); r.sv7_13_4_17 = steps(); svSet(1, 4, 24, 25); r.sv1_4_24_25 = steps(); svSet(1, 4, 3, 6); r.sv1_4_3_6 = steps(); svSet(1, 4, 2, 6); r.sv1_4_2_6 = steps(); svSet(9999, 7, 5, 11); r.svBigA = steps(); svSet(5, 12, 5, 12); r.svSame = steps(); svSet(5, 12, 6, 12); r.svSameNo = steps(); svSet(0, 999, 0, 998); r.svZero = steps(); svSet(123, 998, 4567, 999); r.svBig = steps(); svSet(3, 8, 1, 4); r.sv3_8_1_4 = steps(); svSet(3, 7, 5, 11);
    chSet(2, 3, 3, 5, 2, 7); r.chSunzi = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(1, 3, 2, 4, 3, 5); r.ch345 = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(2, 5, 3, 7, 5, 8); r.ch578 = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(1, 4, 3, 6, 2, 5); r.ch465 = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(1, 4, 2, 6, 2, 5); r.ch465no = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(14, 3, 3, 5, 2, 7); r.chRed = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(1, 6, 1, 10, 4, 15); r.ch61015 = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(1, 6, 3, 10, 13, 15); r.ch61015yes = tbl('ch-table') + ' | ' + txt('ch-out'); chSet(0, 97, 0, 98, 0, 99); r.chBig = txt('ch-out'); chSet(2, 3, 3, 5, 2, 7);
    ugSet(3, 5); r.ug3_5 = grid('ug-grid') + ' | ' + txt('ug-out'); ugSet(4, 5); r.ug4_5 = txt('ug-out'); ugSet(4, 9); r.ug4_9 = txt('ug-out'); ugSet(7, 8); r.ug7_8 = txt('ug-out'); ugSet(2, 4); r.ug2_4 = grid('ug-grid') + ' | ' + txt('ug-out'); ugSet(4, 6); r.ug4_6 = grid('ug-grid') + ' | ' + txt('ug-out'); ugSet(3, 6); r.ug3_6 = grid('ug-grid') + ' | ' + txt('ug-out'); ugSet(2, 3); r.ug2_3 = grid('ug-grid') + ' | ' + txt('ug-out'); ugSet(3, 5);
    r.qpWhy = [qpWhy(2, 3, 3, 5), qpWhy(3, 7, 5, 11), qpWhy(5, 11, 3, 7), qpWhy(1, 4, 2, 9), qpWhy(10, 11, 0, 3), qpWhy(0, 10, 8, 11)].join(' || ');
    return r; };
