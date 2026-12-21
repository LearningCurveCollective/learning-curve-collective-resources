/* SAT Reading 2: Three Strategies, Mixed Review. Engine for the three strategy tabs,
   Compare, and Answers and Evidence. Content comes from window.SHEET_DATA. */
(function () {
'use strict';
var D = window.SHEET_DATA, Q = D.questions, STR = D.strategies, QT = D.qtypes, RN = D.routeNotes,
    SH = D.sheets, KEY = D.storageKey;
var LET = ['A', 'B', 'C', 'D'], RUNS = ['A', 'B', 'C'];
var STRBY = {}, RUNTAB = {};
STR.forEach(function (s) { STRBY[s.key] = s; RUNTAB[s.tab] = s.key; });
var S, restored = {A: false, B: false, C: false}, active = 'plan';
var armed = {}, answersOpen = false, ticks = 0;

function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function mmss(t) { var m = Math.floor(t / 60), s = t % 60; return m + ':' + (s < 10 ? '0' : '') + s; }
function has(a, x) { return a.indexOf(x) >= 0; }

/* ---------- state ---------- */
function newRun() { return {cur: 0, q: {}}; }
function fresh() { return {v: 1, name: '', takeaway: '', feel: {A: '', B: '', C: ''}, runs: {A: newRun(), B: newRun(), C: newRun()}}; }
function newQ() {
    return {step: 0, sum: '', typeOk: false, typeWrong: [], taps: [], checked: false, proof: '',
            picks: [], crossed: [], badCross: 0, flash: false, done: false, secs: 0, notesOpen: false};
}
function peek(r, n) { return S.runs[r].q[n] || null; }
function qst(r, n) { var run = S.runs[r]; if (!run.q[n]) run.q[n] = newQ(); return run.q[n]; }
function touched(st) { return !!st && (st.step > 0 || st.typeOk || st.typeWrong.length > 0 || st.taps.length > 0 || st.picks.length > 0 || st.crossed.length > 0 || st.badCross > 0 || st.done); }
function runTouched(r) { return Q.some(function (q) { return touched(peek(r, q.n)); }); }
function load() {
    S = fresh();
    try {
        var raw = window.localStorage.getItem(KEY);
        if (raw) {
            var o = JSON.parse(raw);
            if (o && o.v === 1 && o.runs && o.runs.A && o.runs.B && o.runs.C) {
                S = o;
                RUNS.forEach(function (r) {
                    var run = S.runs[r];
                    if (!(run.cur >= 0 && run.cur < Q.length)) run.cur = 0;
                    Object.keys(run.q).forEach(function (n) {
                        var base = newQ(), st = run.q[n];
                        Object.keys(base).forEach(function (k) { if (st[k] === undefined) st[k] = base[k]; });
                    });
                    restored[r] = runTouched(r);
                });
                if (!S.feel) S.feel = {A: '', B: '', C: ''};
            }
        }
    } catch (e) { S = fresh(); }
}
function save() { try { window.localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* storage may be unavailable */ } }

/* ---------- scoring helpers ---------- */
function firstTry(r, q, st) { return r === 'C' ? st.badCross === 0 : st.picks[0] === q.answer; }
function judge(q, taps) {
    var okset = q.proof.concat(q.ok);
    var needAll = q.need.every(function (i) { return has(taps, i); });
    var inside = taps.every(function (i) { return has(okset, i); });
    if (needAll && inside) return 'match';
    if (needAll) return 'wide';
    if (taps.some(function (i) { return has(q.proof, i); })) return 'part';
    return 'miss';
}
function runStats(r) {
    var o = {done: 0, first: 0, proof: 0, secs: 0, typeFirst: 0};
    Q.forEach(function (q) {
        var st = peek(r, q.n); if (!st) return;
        o.secs += st.secs;
        if (st.done) {
            o.done++;
            if (firstTry(r, q, st)) o.first++;
            if (st.proof === 'match') o.proof++;
            if (r === 'B' && st.typeWrong.length === 0) o.typeFirst++;
        }
    });
    return o;
}

/* ---------- pieces of a question ---------- */
function answerText(q) { return q.options[q.answer]; }
function fill(q, st, t) {
    if (t.indexOf('______') < 0) return t;
    var rep = (st && st.done) ? '<span class="filled">' + answerText(q) + '</span>' : '<span class="blank">______</span>';
    return t.replace('______', rep);
}
function chunkSpan(q, st, zone, i, t, canTap, tag) {
    var inZone = q.tap === zone, cls = 'chunk', attrs = '';
    var tapped = inZone && has(st.taps, i);
    if (inZone && st.checked) { if (has(q.proof, i)) cls += ' proof'; if (tapped) cls += ' mine'; }
    else if (tapped) cls += ' tapped';
    if (canTap && inZone && !st.checked) attrs = ' role="button" tabindex="0" aria-pressed="' + (tapped ? 'true' : 'false') + '" data-chunk="' + i + '"';
    tag = tag || 'span';
    return '<' + tag + ' class="' + cls + '"' + attrs + '>' + fill(q, st, t) + '</' + tag + '>';
}
function textHtml(q, st, canTap) {
    var zone = (canTap && q.tap === 'text' && !st.checked) ? ' tapzone' : '', h = '';
    if (q.intro) h += '<p class="intro">' + q.intro + '</p>';
    if (q.kind === 'notes') {
        h += '<ul class="pnotes' + zone + '">' + q.text.map(function (t, i) { return chunkSpan(q, st, 'text', i, t, canTap, 'li'); }).join('') + '</ul>';
    } else {
        h += '<p class="ptext' + zone + '">' + q.text.map(function (t, i) {
            if (t === '@BLANK') return (st.done ? '<span class="filled">' + answerText(q) + '</span>' : '<span class="blank">______</span>');
            return chunkSpan(q, st, 'text', i, t, canTap);
        }).join(' ') + '</p>';
    }
    return h;
}
function legend() {
    return '<div class="legend"><span><i class="lg-proof"></i>The proof</span><span><i class="lg-mine"></i>What you marked</span></div>';
}
function textCard(r, q, st, o) {
    var h = '<div class="textcard" data-part="text">';
    if (o.covered) {
        if (q.kind === 'notes') {
            h += '<div class="cover">The notes are covered. On this type of question you can often answer without them.<br><button class="btn ghost" data-act="notes">Show the notes</button></div>';
        } else {
            h += '<div class="cover">The text is covered for now. Read the question first.</div>';
        }
    } else {
        h += textHtml(q, st, o.canTap);
        if (st.checked && q.tap === 'text') h += legend();
    }
    return h + '</div>';
}
function qBox(q, st, o) {
    var zone = (o.canTap && q.tap === 'prompt' && !st.checked) ? ' tapzone' : '';
    var parts = q.prompt.map(function (t, i) {
        var txt = t;
        if (o.key && q.stemKey && txt.indexOf(q.stemKey) >= 0) txt = txt.replace(q.stemKey, '<b class="key">' + q.stemKey + '</b>');
        if (q.tap === 'prompt') return chunkSpan(q, st, 'prompt', i, txt, o.canTap);
        return txt;
    });
    var h = '<div class="qbox' + zone + '" data-part="question">' + parts.join(' ') + '</div>';
    if (st.checked && q.tap === 'prompt') h += legend();
    return h;
}
function optText(q, i, showKnock) {
    var t = q.options[i], k = q.knock[i];
    if (showKnock && k && t.indexOf(k) >= 0) t = t.replace(k, '<mark class="knock">' + k + '</mark>');
    return t;
}
/* mode: 'preview' (shown, not yet active), 'pick' (Text First and Question First), 'cross' (Check Each Choice) */
function optsHtml(r, q, st, mode) {
    var h = '<div class="opts" data-part="choices">';
    var cDone = st.crossed.length === 3;
    q.options.forEach(function (_, i) {
        var cls = 'opt', dis = false, why = '', knock = false;
        if (mode === 'preview') { cls += ' preview'; dis = true; }
        else if (mode === 'pick') {
            if (has(st.picks, i) && i !== q.answer) { cls += ' wrong'; dis = true; knock = true; why = '<div class="why bad"><strong>Not quite.</strong> ' + q.why[i] + '</div>'; }
            else if (st.done && i === q.answer) { cls += ' right'; dis = true; why = '<div class="why good"><strong>Correct.</strong> ' + q.why[i] + '</div>'; }
            else if (st.done) { dis = true; knock = true; why = '<div class="why">' + q.why[i] + '</div>'; }
        } else {
            if (has(st.crossed, i)) { cls += ' crossed'; dis = true; knock = true; why = '<div class="why bad">' + q.why[i] + '</div>'; }
            else if (cDone && i === q.answer) { cls += ' right'; dis = true; why = '<div class="why good"><strong>One choice is left.</strong> ' + q.why[i] + '</div>'; }
        }
        h += '<button type="button" class="' + cls + '" data-opt="' + i + '"' + (dis ? ' disabled' : '') + '><span class="ltr">' + LET[i] + '</span><span class="otext">' + optText(q, i, knock) + '</span></button>' + why;
    });
    return h + '</div>';
}
function proofFb(q, st) {
    var good = st.proof === 'match', msg;
    if (good) msg = '<strong>Correct.</strong> You marked the proof.';
    else if (st.proof === 'wide') msg = '<strong>Not quite.</strong> The proof is in what you marked, but you marked more than you need. The proof is shown in gold.';
    else if (st.proof === 'part') msg = '<strong>Not quite.</strong> You marked part of the proof. The full proof is shown in gold.';
    else msg = '<strong>Not quite.</strong> The proof is shown in gold. Compare it with what you marked.';
    return '<div class="fb ' + (good ? 'good' : 'bad') + '" data-part="prooffb">' + msg + '</div><div class="donecard">' + q.proofNote + '</div>';
}
function tapCard(q, st, label) {
    return '<div class="stepcard" data-part="tapstep"><span class="step-label">' + label + '</span><p>' + q.tapPrompt + '</p>' +
        '<p class="small">Tap a part to mark it. Tap it again to clear it.</p>' +
        '<button class="btn" data-act="check"' + (st.taps.length ? '' : ' disabled') + '>Check my proof</button></div>';
}
function sheetLink(q) {
    if (!q.sheet || !SH[q.sheet]) return '';
    return ' <a class="inlink" href="' + SH[q.sheet][1] + '">Taught in ' + SH[q.sheet][0] + ' &rarr;</a>';
}
function afterDone(r, q, idx) {
    var s = STRBY[r], h = '';
    h += '<div class="idea-box" data-part="fit"><strong>How ' + s.short + ' fit this question.</strong> ' + RN[q.kind][r] + '</div>';
    h += '<p class="method"><strong>Method:</strong> ' + q.method + sheetLink(q) + '</p>';
    var next = nextOpen(r, idx);
    if (next >= 0) h += '<button class="btn" data-act="next">Next question &rarr;</button>';
    else h += '<button class="btn gold" data-act="compare">Open Compare &rarr;</button>';
    return h;
}
function nextOpen(r, idx) {
    for (var k = 1; k <= Q.length; k++) {
        var j = (idx + k) % Q.length, st = peek(r, Q[j].n);
        if (!st || !st.done) return j;
    }
    return -1;
}

/* ---------- the three strategies ---------- */
function stageA(r, q, st, idx) {
    var left, right = '';
    left = textCard(r, q, st, {covered: false, canTap: st.step === 1});
    if (st.step === 0) {
        right += '<div class="stepcard" data-part="readstep"><span class="step-label">Step 1 &middot; Read the text</span>' +
            '<p>Read the text. Then say, in a few words, what it is about. You can type it here if that helps.</p>' +
            '<input class="sum" type="text" data-field="sum" maxlength="160" placeholder="In a few words (optional)" value="' + esc(st.sum) + '" aria-label="Your summary of the text">' +
            '<button class="btn" data-act="showq">Show the question</button></div>';
        return [left, right];
    }
    right += '<div class="donecard" data-part="gist">' + (st.sum ? '<p><strong>You wrote:</strong> ' + esc(st.sum) + '</p>' : '') + '<p><strong>One way to say it:</strong> ' + q.gist + '</p></div>';
    right += qBox(q, st, {canTap: st.step === 1, key: false});
    if (st.step === 1) {
        if (q.choicesWithStem) right += optsHtml(r, q, st, 'preview');
        right += tapCard(q, st, 'Step 2 &middot; Mark the proof');
        return [left, right];
    }
    right += proofFb(q, st);
    right += '<div class="stepcard" data-part="choosestep"><span class="step-label">Step 3 &middot; Choose</span><p>' + (st.done ? 'You chose. The reason for each choice is below it.' : 'Choose the answer your proof supports.') + '</p></div>';
    right += optsHtml(r, q, st, 'pick');
    if (st.done) right += afterDone(r, q, idx);
    return [left, right];
}
function stageB(r, q, st, idx) {
    var isNotes = q.kind === 'notes';
    var covered = isNotes ? !st.notesOpen : st.step === 0;
    var left = textCard(r, q, st, {covered: covered, canTap: st.step === 1}), right = '';
    right += qBox(q, st, {canTap: st.step === 1, key: st.typeOk});
    if (st.step === 0) {
        if (q.choicesWithStem) right += optsHtml(r, q, st, 'preview');
        right += '<div class="stepcard" data-part="typestep"><span class="step-label">Step 1 &middot; Name the type</span><p>Read the question. What type is it?</p><div class="chips">';
        QT.forEach(function (t) {
            var cls = 'chip', dis = st.typeOk;
            if (st.typeOk && t[0] === q.qtype) cls += ' right';
            if (has(st.typeWrong, t[0])) { cls += ' wrong'; dis = true; }
            right += '<button type="button" class="' + cls + '" data-type="' + t[0] + '"' + (dis ? ' disabled' : '') + '>' + t[1] + '</button>';
        });
        right += '</div>';
        if (st.typeOk) {
            right += '<div class="fb good" data-part="typefb"><strong>Correct.</strong> The words <em>' + q.stemKey + '</em> tell you the type.</div>' +
                '<p><strong>Your job:</strong> ' + q.job + '</p>' +
                '<button class="btn" data-act="showtext">' + (isNotes ? 'Mark the goal' : 'Show the text') + '</button>';
        } else if (st.typeWrong.length) {
            right += '<div class="fb bad" data-part="typefb"><strong>Not quite.</strong> Check the wording of the question, then try another type.</div>';
        }
        right += '</div>';
        return [left, right];
    }
    right += '<div class="donecard" data-part="job"><strong>Your job:</strong> ' + q.job + '</div>';
    if (st.step === 1) {
        if (q.choicesWithStem) right += optsHtml(r, q, st, 'preview');
        right += tapCard(q, st, 'Step 2 &middot; ' + (isNotes ? 'Mark the goal' : 'Read the text and mark the proof'));
        return [left, right];
    }
    right += proofFb(q, st);
    right += '<div class="stepcard" data-part="choosestep"><span class="step-label">Step 3 &middot; Choose</span><p>' + (st.done ? 'You chose. The reason for each choice is below it.' : 'Choose the answer your proof supports.') + '</p></div>';
    right += optsHtml(r, q, st, 'pick');
    if (st.done) right += afterDone(r, q, idx);
    return [left, right];
}
function crossText(q) { return D.cross[q.kind] || D.cross['default']; }
function stageC(r, q, st, idx) {
    var left = textCard(r, q, st, {covered: false, canTap: st.step === 1}), right = '';
    right += qBox(q, st, {canTap: st.step === 1, key: false});
    if (st.step === 0) {
        right += '<div class="stepcard" data-part="crossstep"><span class="step-label">Step 1 &middot; Cross out three choices</span>' +
            '<p>' + crossText(q)[0] + '</p>' +
            '<p class="small">Crossed out so far: ' + st.crossed.length + ' of 3</p></div>';
    } else {
        right += '<div class="donecard" data-part="crossdone">You crossed out three choices. The reason for each one is below it.</div>';
    }
    right += optsHtml(r, q, st, 'cross');
    if (st.flash && st.step === 0) right += '<div class="fb bad" data-part="crossfb"><strong>Not quite.</strong> ' + crossText(q)[1].replace('{L}', LET[q.answer]) + '</div>';
    if (st.step === 1 && !st.done) right += tapCard(q, st, 'Step 2 &middot; Mark the proof');
    if (st.done) { right += proofFb(q, st); right += afterDone(r, q, idx); }
    return [left, right];
}

/* ---------- a strategy tab ---------- */
function renderRun(r) {
    var box = document.getElementById('run-' + r); if (!box) return;
    var run = S.runs[r], s = STRBY[r], idx = run.cur, q = Q[idx], st = qst(r, q.n), stats = runStats(r), h = '';
    h += '<p class="run-line"><strong>' + s.name + '.</strong> ' + s.line + ' The 12 questions are the same on each strategy tab.</p>';
    h += '<div class="run-steps">' + s.steps.map(function (t, i) { return '<span><b>' + (i + 1) + '</b>' + t + '</span>'; }).join('') + '</div>';
    if (restored[r]) {
        h += '<div class="restored" data-part="restored"><span>Your earlier work on this tab was restored from this browser. Marked choices below are the ones you made before.</span>' +
            '<button class="linkbtn" data-act="keep">Keep going</button></div>';
    }
    if (stats.done === Q.length) {
        h += '<div class="runsum" data-part="runsum"><h3>You finished all 12 with ' + s.name + '</h3><p>Correct on the first try: ' + stats.first + ' of 12. Proof found: ' + stats.proof + ' of 12. Time: ' + mmss(stats.secs) + '.</p>' +
            '<p class="small">Try the same questions on another strategy tab, or open Compare to see your runs side by side.</p></div>';
    }
    h += '<div class="dots" aria-label="Questions">';
    Q.forEach(function (qq, i) {
        var t = peek(r, qq.n), cls = 'dot';
        if (t && t.done) cls += ' done' + (firstTry(r, qq, t) ? '' : ' slip');
        if (i === idx) cls += ' cur';
        h += '<button type="button" class="' + cls + '" data-go="' + i + '" aria-label="Question ' + qq.n + (t && t.done ? ', finished' : '') + '"' + (i === idx ? ' aria-current="true"' : '') + '>' + qq.n + '</button>';
    });
    h += '</div>';
    h += '<div class="run-meta"><span>Question ' + q.n + ' of 12</span><span>Time on this tab: <span id="time-' + r + '">' + mmss(stats.secs) + '</span></span>' +
        '<button class="linkbtn' + (armed['restart' + r] ? ' warn' : '') + '" data-act="restart">' + (armed['restart' + r] ? 'Press again to clear this tab' : 'Start this tab over') + '</button></div>';
    var showTag = !(r === 'B' && !st.typeOk) && !(r === 'A' && st.step === 0);
    h += '<div class="q-head"><span class="q-num">' + q.n + '</span>' + (showTag ? '<span class="q-tag">' + q.label + '</span><span class="q-dom">' + q.domain + '</span>' : '<span class="q-dom">SAT-style question</span>') + '</div>';
    var cols = (r === 'A' ? stageA : r === 'B' ? stageB : stageC)(r, q, st, idx);
    h += '<div class="q-cols" data-run="' + r + '" data-q="' + q.n + '" data-step="' + st.step + '"><div class="q-left">' + cols[0] + '</div><div class="q-right">' + cols[1] + '</div></div>';
    box.innerHTML = h;
}
function finish(r, q, st) { st.done = true; }
function scrollToRun(r) {
    var box = document.querySelector('#run-' + r + ' .dots'), bar = document.querySelector('.tab-buttons');
    if (!box) return;
    var off = (bar && window.getComputedStyle(bar).position === 'sticky') ? bar.offsetHeight + 8 : 8;
    var y = box.getBoundingClientRect().top + window.pageYOffset - off;
    window.scrollTo(0, Math.max(0, y));
}
function onRunClick(r, ev) {
    var run = S.runs[r], q = Q[run.cur], st = qst(r, q.n), t = ev.target, el, refocus = null, scroll = false;
    /* "Start this tab over" takes two presses in a row; anything else in between cancels it. */
    var wasArmed = !!armed['restart' + r];
    armed['restart' + r] = false;
    if ((el = t.closest('[data-chunk]'))) {
        var i = +el.getAttribute('data-chunk'), p = st.taps.indexOf(i);
        if (p >= 0) st.taps.splice(p, 1); else st.taps.push(i);
        refocus = '[data-chunk="' + i + '"]';
    } else if ((el = t.closest('[data-opt]'))) {
        if (el.disabled) return;
        var k = +el.getAttribute('data-opt');
        if (r === 'C') {
            if (st.step !== 0) return;
            if (k === q.answer) { st.badCross++; st.flash = true; }
            else if (!has(st.crossed, k)) { st.crossed.push(k); st.flash = false; if (st.crossed.length === 3) st.step = 1; }
        } else {
            if (st.step !== 2 || st.done || has(st.picks, k)) return;
            st.picks.push(k);
            if (k === q.answer) finish(r, q, st);
        }
    } else if ((el = t.closest('[data-type]'))) {
        if (el.disabled || st.typeOk) return;
        var key = el.getAttribute('data-type');
        if (key === q.qtype) st.typeOk = true; else if (!has(st.typeWrong, key)) st.typeWrong.push(key);
    } else if ((el = t.closest('[data-go]'))) {
        run.cur = +el.getAttribute('data-go'); scroll = true;
    } else if ((el = t.closest('[data-act]'))) {
        var act = el.getAttribute('data-act');
        if (el.disabled) return;
        if (act === 'showq') { st.step = 1; }
        else if (act === 'showtext') { st.step = 1; }
        else if (act === 'notes') { st.notesOpen = true; }
        else if (act === 'check') {
            if (!st.taps.length) return;
            st.checked = true; st.proof = judge(q, st.taps);
            if (r === 'C') finish(r, q, st); else st.step = 2;
        }
        else if (act === 'next') { var n = nextOpen(r, run.cur); if (n >= 0) run.cur = n; scroll = true; }
        else if (act === 'compare') { save(); window.goTab('compare'); return; }
        else if (act === 'keep') { restored[r] = false; }
        else if (act === 'restart') {
            if (wasArmed) { S.runs[r] = newRun(); restored[r] = false; scroll = true; }
            else { armed['restart' + r] = true; }
        }
    } else if (!wasArmed) { return; }
    save(); renderRun(r);
    if (scroll) scrollToRun(r);
    if (refocus) { var f = document.querySelector('#run-' + r + ' ' + refocus); if (f) f.focus(); }
}
function bindRun(r) {
    var box = document.getElementById('run-' + r);
    box.addEventListener('click', function (ev) { onRunClick(r, ev); });
    box.addEventListener('keydown', function (ev) {
        if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.closest && ev.target.closest('[data-chunk]')) { ev.preventDefault(); onRunClick(r, ev); }
    });
    box.addEventListener('input', function (ev) {
        if (ev.target.getAttribute('data-field') === 'sum') { var run = S.runs[r]; qst(r, Q[run.cur].n).sum = ev.target.value; save(); }
    });
}

/* ---------- Compare ---------- */
var FEEL = [['comfortable', 'Comfortable'], ['fine', 'Fine'], ['hard', 'Hard to use']];
function feelLabel(k) { for (var i = 0; i < FEEL.length; i++) if (FEEL[i][0] === k) return FEEL[i][1]; return 'not rated'; }
function renderCompare() {
    var box = document.getElementById('compare-live'); if (!box) return;
    var h = '<div class="tbl-wrap"><table class="tbl" id="cmp-runs"><thead><tr><th>Strategy</th><th class="num">Questions finished</th><th class="num">Correct on the first try</th><th class="num">Proof found</th><th class="num">Time</th></tr></thead><tbody>';
    RUNS.forEach(function (r) {
        var x = runStats(r);
        h += '<tr data-run="' + r + '"><td><strong>' + STRBY[r].name + '</strong></td><td class="num">' + x.done + ' of 12</td><td class="num">' + (x.done ? x.first + ' of ' + x.done : '') + '</td><td class="num">' + (x.done ? x.proof + ' of ' + x.done : '') + '</td><td class="num">' + (x.secs ? mmss(x.secs) : '') + '</td></tr>';
    });
    h += '</tbody></table></div><p class="swipe-note">On a phone, swipe the table sideways to see every column.</p>';
    h += '<div class="note-box"><strong>A note on fairness.</strong> The second and third time through, you already know the texts, so those runs are usually quicker. Compare how each strategy felt and which question types it suited, not only the totals.</div>';
    document.getElementById('cmp-top').innerHTML = h;

    h = '<div class="tbl-wrap"><table class="tbl" id="cmp-q"><thead><tr><th>Question</th>';
    RUNS.forEach(function (r) { h += '<th class="num">' + STRBY[r].name + '</th>'; });
    h += '</tr></thead><tbody>';
    Q.forEach(function (q) {
        h += '<tr><td>' + q.n + '. ' + q.label + '</td>';
        RUNS.forEach(function (r) {
            var st = peek(r, q.n);
            if (st && st.done) h += '<td class="num">' + (firstTry(r, q, st) ? '&#10003;' : '&#10007;') + ' ' + mmss(st.secs) + '</td>';
            else h += '<td class="num"></td>';
        });
        h += '</tr>';
    });
    h += '</tbody></table></div><p class="small">&#10003; correct on the first try &middot; &#10007; needed more than one try &middot; the time is how long you spent on that question.</p><p class="swipe-note">On a phone, swipe the table sideways to see every column.</p>';
    document.getElementById('cmp-byq').innerHTML = h;

    h = '';
    RUNS.forEach(function (r) {
        h += '<div class="feel-row" data-feel-run="' + r + '"><span class="feel-name">' + STRBY[r].name + '</span>';
        FEEL.forEach(function (f) { h += '<button type="button" class="chip' + (S.feel[r] === f[0] ? ' right' : '') + '" data-feel="' + f[0] + '" aria-pressed="' + (S.feel[r] === f[0] ? 'true' : 'false') + '">' + f[1] + '</button>'; });
        h += '</div>';
    });
    document.getElementById('cmp-feel').innerHTML = h;
    var c = document.getElementById('clear-all');
    c.textContent = armed.clear ? 'Press again to clear all of your work' : 'Clear all of my work';
    c.className = 'linkbtn' + (armed.clear ? ' warn' : '');
}
function report() {
    var L = [], d = new Date();
    L.push(D.title);
    L.push('Student: ' + (S.name || '(no name entered)'));
    L.push('Date: ' + d.toLocaleDateString());
    L.push('');
    L.push('SUMMARY');
    RUNS.forEach(function (r) {
        var x = runStats(r);
        L.push('  ' + STRBY[r].name + ': ' + x.done + ' of 12 finished; correct on the first try ' + x.first + '; proof found ' + x.proof + '; time ' + mmss(x.secs) + '; felt: ' + feelLabel(S.feel[r]) + (r === 'B' && x.done ? '; type named on the first try ' + x.typeFirst : ''));
    });
    L.push('');
    L.push('TAKEAWAY');
    L.push('  ' + (S.takeaway || '(none written)'));
    L.push('');
    L.push('QUESTION BY QUESTION');
    Q.forEach(function (q) {
        L.push('  ' + q.n + '. ' + q.label + ' (answer ' + LET[q.answer] + ')');
        RUNS.forEach(function (r) {
            var st = peek(r, q.n), s = '     ' + STRBY[r].name + ': ';
            if (!st || !st.done) { L.push(s + 'not finished'); return; }
            if (r === 'C') s += 'crossed out ' + st.crossed.map(function (i) { return LET[i]; }).join(', ') + '; tried to cross out the answer ' + st.badCross + ' time(s)';
            else s += 'chose ' + st.picks.map(function (i) { return LET[i]; }).join(', then ');
            s += '; proof ' + (st.proof === 'match' ? 'found' : st.proof === 'wide' ? 'found, with extra parts marked' : st.proof === 'part' ? 'partly found' : 'not found');
            s += '; time ' + mmss(st.secs);
            if (r === 'A' && st.sum) s += '; summary: "' + st.sum + '"';
            if (r === 'B' && st.typeWrong.length) s += '; type named after ' + (st.typeWrong.length + 1) + ' tries';
            L.push(s);
        });
    });
    L.push('');
    L.push('Learning Curve Collective: learningcurvecollective.com');
    return L.join('\n');
}
window.__sheetReport = report;
function bindCompare() {
    var tab = document.getElementById('tab-compare');
    tab.addEventListener('click', function (ev) {
        var el = ev.target.closest('[data-feel]');
        if (el) {
            var r = el.parentNode.getAttribute('data-feel-run'), v = el.getAttribute('data-feel');
            S.feel[r] = (S.feel[r] === v) ? '' : v; save(); renderCompare(); return;
        }
        if (ev.target.id === 'dl-report') {
            var blob = new Blob([report()], {type: 'text/plain'}), a = document.createElement('a');
            a.href = URL.createObjectURL(blob); a.download = 'SAT-Reading-2-results.txt';
            document.body.appendChild(a); a.click(); document.body.removeChild(a);
            setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
            return;
        }
        if (ev.target.id === 'clear-all') {
            if (armed.clear) {
                S = fresh(); restored = {A: false, B: false, C: false}; armed.clear = false; save();
                document.getElementById('f-name').value = ''; document.getElementById('f-take').value = '';
                RUNS.forEach(renderRun);
            } else { armed.clear = true; }
            renderCompare(); return;
        }
        if (armed.clear) { armed.clear = false; renderCompare(); }
    });
    var nm = document.getElementById('f-name'), tk = document.getElementById('f-take');
    nm.value = S.name || ''; tk.value = S.takeaway || '';
    nm.addEventListener('input', function () { S.name = nm.value; save(); });
    tk.addEventListener('input', function () { S.takeaway = tk.value; save(); });
}

/* ---------- Answers and Evidence ---------- */
function renderAnswers() {
    var box = document.getElementById('answers-live'); if (!box) return;
    if (!answersOpen) {
        box.innerHTML = '<div class="card"><p>The answers are hidden so that you can try the questions first.</p><button class="btn" id="show-answers">Show the answers</button></div>';
        return;
    }
    var shown = {step: 2, taps: [], checked: true, done: true}, h = '';
    Q.forEach(function (q) {
        h += '<div class="card ans-card" data-ans="' + q.n + '"><div class="q-head"><span class="q-num">' + q.n + '</span><span class="q-tag">' + q.label + '</span><span class="q-dom">' + q.domain + '</span></div>';
        h += textHtml(q, shown, false);
        h += '<div class="qbox" style="margin-top:12px;">' + q.prompt.map(function (t, i) { return q.tap === 'prompt' ? chunkSpan(q, shown, 'prompt', i, t, false) : t; }).join(' ') + '</div>';
        q.options.forEach(function (_, i) {
            h += '<p class="ans-opt' + (i === q.answer ? ' key' : '') + '"><span class="ltr">' + LET[i] + '.</span>' + optText(q, i, i !== q.answer) + (i === q.answer ? ' &#10003;' : '') + '<span class="why-in">' + q.why[i] + '</span></p>';
        });
        h += '<div class="donecard" style="margin-top:12px;"><p><strong>The proof (in gold):</strong> ' + q.proofNote + '</p><p><strong>Method:</strong> ' + q.method + sheetLink(q) + '</p></div></div>';
    });
    box.innerHTML = h;
}
function bindAnswers() {
    document.getElementById('tab-answers').addEventListener('click', function (ev) {
        if (ev.target.id === 'show-answers') { answersOpen = true; renderAnswers(); }
    });
}

/* ---------- Game Plan demo ---------- */
function bindDemo() {
    var box = document.getElementById('demo'); if (!box) return;
    var taps = [], checked = false, d = D.demo;
    function draw() {
        var h = '<p class="ptext' + (checked ? '' : ' tapzone') + '">' + d.text.map(function (t, i) {
            var cls = 'chunk', tapped = has(taps, i);
            if (checked) { if (has(d.proof, i)) cls += ' proof'; if (tapped) cls += ' mine'; } else if (tapped) cls += ' tapped';
            return '<span class="' + cls + '"' + (checked ? '' : ' role="button" tabindex="0" aria-pressed="' + (tapped ? 'true' : 'false') + '" data-demo="' + i + '"') + '>' + t + '</span>';
        }).join(' ') + '</p>';
        h += '<div class="qbox" style="margin-top:12px;">' + d.prompt + '</div>';
        if (!checked) h += '<p class="small">Tap the sentence that proves the answer. Tap it again to clear it.</p><button class="btn" data-demo-act="check"' + (taps.length ? '' : ' disabled') + '>Check my proof</button>';
        else {
            var good = taps.length === d.proof.length && d.proof.every(function (i) { return has(taps, i); });
            h += legend() + '<div class="fb ' + (good ? 'good' : 'bad') + '">' + (good ? '<strong>Correct.</strong> ' : '<strong>Not quite.</strong> The proof is shown in gold. ') + d.note + '</div><button class="btn ghost" data-demo-act="again">Try it again</button>';
        }
        box.innerHTML = h;
    }
    function act(ev) {
        var el = ev.target.closest('[data-demo]');
        if (el) { var i = +el.getAttribute('data-demo'), p = taps.indexOf(i); if (p >= 0) taps.splice(p, 1); else taps.push(i); draw(); var f = box.querySelector('[data-demo="' + i + '"]'); if (f) f.focus(); return; }
        el = ev.target.closest('[data-demo-act]');
        if (el && !el.disabled) { if (el.getAttribute('data-demo-act') === 'check') checked = true; else { checked = false; taps = []; } draw(); }
    }
    box.addEventListener('click', act);
    box.addEventListener('keydown', function (ev) { if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.closest('[data-demo]')) { ev.preventDefault(); act(ev); } });
    draw();
}

/* ---------- tabs ---------- */
window.switchTab = function (name, btn) {
    document.querySelectorAll('.tab-content').forEach(function (t) { t.classList.remove('active'); });
    document.querySelectorAll('.tab-button').forEach(function (b) { b.classList.remove('active'); });
    document.getElementById('tab-' + name).classList.add('active');
    if (btn) btn.classList.add('active');
    active = name;
    if (RUNTAB[name]) renderRun(RUNTAB[name]);
    if (name === 'compare') renderCompare();
    if (name === 'answers') renderAnswers();
    window.scrollTo(0, 0);
};
window.goTab = function (name) {
    var b = document.querySelector('.tab-button[data-tab="' + name + '"]');
    window.switchTab(name, b);
};
function addTabNav() {
    var btns = Array.from(document.querySelectorAll('.tab-buttons .tab-button'));
    var names = btns.map(function (b) { var m = (b.getAttribute('onclick') || '').match(/switchTab\('([^']+)'/); return m ? m[1] : null; });
    var labels = btns.map(function (b) { return b.textContent.trim(); });
    function go(i) { window.switchTab(names[i], btns[i]); }
    window.__tabNavGo = go;
    names.forEach(function (name, i) {
        if (!name) return;
        var pane = document.getElementById('tab-' + name); if (!pane || pane.querySelector('.tab-nav')) return;
        var nav = document.createElement('div'); nav.className = 'tab-nav';
        var html = '';
        if (i > 0) html += '<button class="tab-nav-prev" onclick="__tabNavGo(' + (i - 1) + ')">&larr; ' + labels[i - 1] + '</button>';
        else html += '<span></span>';
        if (i < names.length - 1) html += '<button class="tab-nav-next" onclick="__tabNavGo(' + (i + 1) + ')"><span class="tab-nav-k">Next</span>' + labels[i + 1] + ' &rarr;</button>';
        else html += '<button class="tab-nav-next" onclick="__tabNavGo(0)"><span class="tab-nav-k">Done</span>Back to ' + labels[0] + ' &rarr;</button>';
        nav.innerHTML = html;
        pane.appendChild(nav);
    });
}
function setBarHeight() {
    var bar = document.querySelector('.tab-buttons');
    if (bar) document.documentElement.style.setProperty('--tabh', bar.offsetHeight + 'px');
}

window.addEventListener('DOMContentLoaded', function () {
    load();
    RUNS.forEach(function (r) { bindRun(r); renderRun(r); });
    bindCompare(); renderCompare();
    bindAnswers(); renderAnswers();
    bindDemo();
    setBarHeight(); window.addEventListener('resize', setBarHeight);
    setInterval(function () {
        if (document.visibilityState !== 'visible') return;
        var r = RUNTAB[active]; if (!r) return;
        var run = S.runs[r], st = qst(r, Q[run.cur].n);
        if (st.done) return;
        st.secs++; ticks++;
        var el = document.getElementById('time-' + r); if (el) el.textContent = mmss(runStats(r).secs);
        if (ticks % 5 === 0) save();
    }, 1000);
    window.addEventListener('pagehide', save);
    addTabNav();
});
})();
