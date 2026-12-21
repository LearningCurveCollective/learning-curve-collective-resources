/* ════════════ ACT Reading: one passage, three strategies ════════════ */
/* Content comes from the JSON block #ar-data, written by build_act_reading.py. Fix content in content_act_reading.py. */
var AR_DATA = JSON.parse(document.getElementById('ar-data').textContent);
var AR_KEYS = AR_DATA.order;
var AR_MAX = 3;                      /* most sentences a student may tap for one question */
var AR = arBlank();
var arActive = null;                 /* the strategy whose tab is open; its clock runs */

function arBlankRun(){ return { started: false, done: false, t: 0, step: 0, max: 0, labels: {}, shown: {}, sort: {}, tries: {}, q: {}, rate: 0 }; }
function arBlank(){ var o = { runs: {}, next: '', take: '' }; AR_KEYS.forEach(function(k){ o.runs[k] = arBlankRun(); }); return o; }
function arEl(id){ return document.getElementById(id); }
function arQ(n){ return AR_DATA.questions[n - 1]; }
function arQS(k, n){ var r = AR.runs[k]; if (!r.q[n]) r.q[n] = { ev: [], cmp: false, skip: false, pick: null }; return r.q[n]; }
function arSteps(k){ return AR_DATA.runs[k].steps; }
function arCur(k){ return arSteps(k)[AR.runs[k].step]; }
function arSave(){ if (typeof rkgSave === 'function') rkgSave(); }
function arFmt(s){ s = Math.round(s || 0); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
function arEsc(t){ return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function arPlain(h){ var d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+/g, ' ').trim(); }
function arList(root, sel){ return Array.prototype.slice.call(root.querySelectorAll(sel)); }
function arPlural(n, one, many){ return n === 1 ? one : many; }

/* ---------- tabs ---------- */
function switchTab(name, btn) {
    document.querySelectorAll('.tab-content').forEach(function(t){ t.classList.remove('active'); });
    document.querySelectorAll('.tab-button').forEach(function(b){ b.classList.remove('active'); });
    document.getElementById('tab-' + name).classList.add('active');
    btn = btn || document.getElementById('btn-' + name);
    if (btn) btn.classList.add('active');
    arActive = AR_KEYS.indexOf(name) >= 0 ? name : null;
    document.body.classList.toggle('ar-walking', !!arActive);
    if (name === 'compare') arCompareRender();
    window.scrollTo({top: 0});
}
function goTab(name){ switchTab(name, document.getElementById('btn-' + name)); }
function toggleExample(btn) { var body = btn.nextElementSibling; body.classList.toggle('open'); btn.classList.toggle('open'); }
function addTabNav() {
    var btns = Array.from(document.querySelectorAll('.tab-buttons .tab-button'));
    var names = btns.map(function(b){ var m = (b.getAttribute('onclick')||'').match(/switchTab\('([^']+)'/); return m ? m[1] : null; });
    var labels = btns.map(function(b){ return b.textContent.trim(); });
    function go(i){ switchTab(names[i], btns[i]); }
    window.__tabNavGo = go;
    names.forEach(function(name, i) {
        if (!name) return;
        var pane = document.getElementById('tab-' + name); if (!pane || pane.querySelector('.tab-nav')) return;
        var nav = document.createElement('div'); nav.className = 'tab-nav';
        var html = '';
        if (i > 0) html += '<button class="tab-nav-prev" onclick="__tabNavGo(' + (i-1) + ')">&larr; ' + labels[i-1] + '</button>';
        else html += '<span></span>';
        if (i < names.length - 1) html += '<button class="tab-nav-next" onclick="__tabNavGo(' + (i+1) + ')"><span class="tab-nav-k">Next</span>' + labels[i+1] + ' &rarr;</button>';
        else html += '<button class="tab-nav-next" onclick="__tabNavGo(0)"><span class="tab-nav-k">Done</span>Back to ' + labels[0] + ' &rarr;</button>';
        nav.innerHTML = html;
        pane.appendChild(nav);
    });
}
/* the passage column sticks just below the tab bar, whatever height the tab bar wraps to */
function fitBars(){ var t = document.querySelector('.tab-buttons'); if (t) document.documentElement.style.setProperty('--tabs-h', (getComputedStyle(t).position === 'sticky' ? Math.round(t.getBoundingClientRect().height) : 0) + 'px'); }
window.addEventListener('resize', fitBars);

/* ---------- steps ---------- */
function arStepName(k, i){
    var st = arSteps(k)[i];
    if (st.t === 'q') return 'Question ' + st.n;
    if (st.t === 'intro') return 'How this strategy works';
    if (st.t === 'done') return 'Finish';
    return st.title;
}
function arStepDone(k, i){
    var st = arSteps(k)[i], r = AR.runs[k];
    if (st.t === 'intro') return r.started;
    if (st.t === 'map') return AR_DATA.labels.every(function(_, j){ return !!r.shown[j + 1]; });
    if (st.t === 'sort') return AR_DATA.questions.every(function(q){ return r.sort[q.n] === q.needs; });
    if (st.t === 'q') return arQS(k, st.n).pick !== null;
    return true;
}
function arMove(k, i){
    var r = AR.runs[k], steps = arSteps(k);
    if (i < 0 || i >= steps.length) return;
    r.step = i; if (i > r.max) r.max = i;
    if (steps[i].t === 'done') r.done = true;
    arRender(k); arSave(); arScrollTop(k);
}
function arNext(k){ var r = AR.runs[k]; if (!arStepDone(k, r.step)) return; arMove(k, r.step + 1); }
function arBack(k){ arMove(k, AR.runs[k].step - 1); }
function arJump(k, i){ if (i <= AR.runs[k].max) arMove(k, i); }
function arStart(k){ AR.runs[k].started = true; arNext(k); }
function arReset(k){
    if (!confirm('Clear your work on ' + AR_DATA.runs[k].name + ' and start this strategy again?')) return;
    AR.runs[k] = arBlankRun();
    arList(arEl('pass-' + k), '.map-in').forEach(function(i){ i.value = ''; });
    arRender(k); arSave(); arScrollTop(k);
}
function arScrollTop(k){
    var walk = arEl('walk-' + k); if (!walk) return;
    var tabsH = parseInt(getComputedStyle(document.documentElement).getPropertyValue('--tabs-h'), 10) || 0;
    var y = walk.getBoundingClientRect().top + window.pageYOffset - tabsH - 8;
    window.scrollTo({top: Math.max(0, y)});
    var pass = arEl('pass-' + k), st = arCur(k), focus = arFocus(st);
    var target = focus.length ? pass.querySelector('.para[data-p="' + focus[0] + '"]') : null;
    arScrollPass(pass, target);
}
function arScrollPass(pass, el){
    if (pass.scrollHeight <= pass.clientHeight + 2) return;          /* the passage is not a scroll box right now */
    if (!el) { pass.scrollTop = 0; return; }
    var top = el.getBoundingClientRect().top - pass.getBoundingClientRect().top + pass.scrollTop;
    pass.scrollTop = Math.max(0, top - 14);
}
function arFocus(st){ return st.focus || (st.t === 'read' ? [st.para] : []); }

/* ---------- the clock ---------- */
function arClock(k){ var el = arEl('clock-' + k); if (el) el.textContent = arFmt(AR.runs[k].t); }
function arTick(){
    var k = arActive; if (!k || document.hidden) return;
    var r = AR.runs[k]; if (!r.started || r.done) return;
    r.t += 1; arClock(k);
}
setInterval(arTick, 1000);

/* ---------- rendering ---------- */
function arRender(k){
    var r = AR.runs[k], steps = arSteps(k), st = steps[r.step], walk = arEl('walk-' + k);
    arEl('stepno-' + k).textContent = 'Step ' + (r.step + 1) + ' of ' + steps.length;
    arEl('dots-' + k).innerHTML = steps.map(function(s, i){
        var seen = i <= r.max;
        return '<button type="button" class="walk-dot' + (s.t === 'q' ? ' q' : '') + (seen ? ' seen' : '') + (i === r.step ? ' now' : '') + '"' + (seen ? '' : ' disabled') +
            ' onclick="arJump(\'' + k + '\',' + i + ')" title="' + arEsc(arStepName(k, i)) + '" aria-label="Step ' + (i + 1) + ': ' + arEsc(arStepName(k, i)) + '"' + (i === r.step ? ' aria-current="step"' : '') + '></button>';
    }).join('');
    arClock(k);
    walk.classList.toggle('mode-q', st.t === 'q');
    walk.dataset.step = st.t;
    arPaint(k);
    arPanel(k);
}
function arPaint(k){
    var r = AR.runs[k], st = arCur(k), pass = arEl('pass-' + k);
    var qs = st.t === 'q' ? arQS(k, st.n) : null, q = qs ? arQ(st.n) : null;
    var tap = !!qs && !qs.cmp, shown = !!qs && qs.cmp;
    pass.classList.toggle('tap', tap);
    pass.classList.toggle('shown', shown);
    pass.classList.toggle('mapping', st.t === 'map');
    var upto = st.upto == null ? AR_DATA.labels.length : st.upto, focus = arFocus(st);
    arList(pass, '.para').forEach(function(el){
        var p = +el.dataset.p, covered = p > upto;
        el.classList.toggle('covered', covered);
        el.classList.toggle('focus', !covered && focus.indexOf(p) >= 0);
        var lab = el.querySelector('.para-label');
        if (lab) {
            var show = !!r.shown[p] && st.t !== 'map' && st.t !== 'intro', mine = (r.labels[p] || '').trim();
            lab.innerHTML = show ? (mine ? arEsc(mine) + ' <i>(model: ' + AR_DATA.labels[p - 1] + ')</i>' : AR_DATA.labels[p - 1]) : '';
        }
        var inp = el.querySelector('.map-in');
        if (inp) {
            var done = !!r.shown[p];
            if (inp.value !== (r.labels[p] || '')) inp.value = r.labels[p] || '';
            inp.readOnly = done;
            el.querySelector('.map-go').style.display = done ? 'none' : '';
            el.querySelector('.map-model').innerHTML = done ? '<b>A model label:</b> ' + AR_DATA.labels[p - 1] : '';
        }
    });
    arList(pass, '.sent').forEach(function(s){
        var id = s.dataset.s, picked = !!qs && qs.ev.indexOf(id) >= 0;
        var model = shown && q.model.indexOf(id) >= 0, near = shown && picked && !model && q.also.indexOf(id) >= 0, miss = shown && picked && !model && !near;
        s.className = 'sent' + (picked && !near && !miss ? ' picked' : '') + (model ? ' model' : '') + (near ? ' near' : '') + (miss ? ' miss' : '');
        if (tap) { s.setAttribute('tabindex', '0'); s.setAttribute('role', 'button'); s.setAttribute('aria-pressed', picked ? 'true' : 'false'); }
        else { s.removeAttribute('tabindex'); s.removeAttribute('role'); s.removeAttribute('aria-pressed'); }
    });
}
function arNav(k, opts){
    opts = opts || {};
    var r = AR.runs[k], steps = arSteps(k), last = r.step === steps.length - 1, ready = arStepDone(k, r.step);
    var nextName = last ? '' : (steps[r.step + 1].t === 'done' ? 'Finish this strategy' : 'Next: ' + arStepName(k, r.step + 1));
    var h = '<div class="step-nav">' + (r.step > 0 ? '<button type="button" class="step-back" onclick="arBack(\'' + k + '\')">&larr; Back</button>' : '<span></span>');
    if (!last) h += '<button type="button" class="btn btn-green step-next"' + (ready ? '' : ' disabled') + ' onclick="arNext(\'' + k + '\')">' + arEsc(opts.label || nextName) + ' &rarr;</button>';
    h += '</div>';
    if (!last && !ready && opts.wait) h += '<p class="step-wait">' + opts.wait + '</p>';
    return h;
}
function arPanel(k){
    var st = arCur(k), top = '', main = '';
    if (st.t === 'intro') {
        var r = AR.runs[k];
        top = '<div class="step-card"><h3>' + st.title + '</h3>' + st.html + '</div>';
        main = '<div class="step-card" style="border-left-color:var(--gold);"><p>The clock starts when you press the button, and it runs only while this tab is open. It stops when you finish the last question.</p>' +
            (r.started ? arNav(k, { label: 'Continue' }) : '<div class="step-nav"><span></span><button type="button" class="btn btn-green step-next" onclick="arStart(\'' + k + '\')">Start the clock and begin &rarr;</button></div>') + '</div>';
    } else if (st.t === 'map') { top = '<div class="step-card"><h3>' + st.title + '</h3>' + st.html + '</div>'; main = arMapMain(k); }
    else if (st.t === 'sort') { top = '<div class="step-card"><h3>' + st.title + '</h3>' + st.html + arBinKey() + '</div>'; main = arSortMain(k); }
    else if (st.t === 'stems') { top = '<div class="step-card"><h3>' + st.title + '</h3>' + st.html + '</div>'; main = '<div class="step-card" style="border-left-color:var(--gold);">' + arStemList() + arNav(k) + '</div>'; }
    else if (st.t === 'read' || st.t === 'note') { top = '<div class="step-card"><h3>' + st.title + '</h3>' + st.html + '</div>'; main = arNav(k); }
    else if (st.t === 'q') { top = arQTop(k, st); main = arQMain(k, st); }
    else if (st.t === 'done') { top = arDoneTop(k); main = arDoneMain(k); }
    arEl('top-' + k).innerHTML = top; arEl('main-' + k).innerHTML = main;
}

/* ---------- Passage First: the passage map ---------- */
function arMapMain(k){
    var r = AR.runs[k], n = AR_DATA.labels.length, got = AR_DATA.labels.filter(function(_, j){ return r.shown[j + 1]; }).length;
    return '<div class="step-card" style="border-left-color:var(--gold);"><p class="ev-count">Labels compared: ' + got + ' of ' + n + '</p>' +
        '<p style="font-size:13.5px;">The label boxes are in the passage, under each paragraph. If no label comes to mind, leave the box empty and compare anyway.</p>' +
        arNav(k, { wait: 'Compare all ' + n + ' labels to go on.' }) + '</div>';
}
function arLabel(k, p, inp){ var r = AR.runs[k]; if (r.shown[p]) return; r.labels[p] = inp.value.slice(0, 80); arSave(); }
function arLabelKey(e, k, p){ if (e.key === 'Enter') { e.preventDefault(); arShowLabel(k, p); } }
function arShowLabel(k, p){
    var r = AR.runs[k]; if (r.shown[p]) return;
    var inp = arEl('lab-' + k + '-' + p); r.labels[p] = inp ? inp.value.slice(0, 80) : (r.labels[p] || '');
    r.shown[p] = true; arPaint(k); arPanel(k); arSave();
}

/* ---------- Questions First: sorting the stems ---------- */
function arBinKey(){ return '<div class="bin-key">' + AR_DATA.bins.map(function(b){ return '<div><b>' + b[1] + '.</b> ' + b[2] + '</div>'; }).join('') + '</div>'; }
function arSortMiss(q, bin){
    if (bin === 'place') return 'This stem does not name a paragraph.';
    if (bin === 'scan') return q.needs === 'place' ? 'This stem does more than give you a word. It names the paragraph.' : 'There is no single name or term to look for here. The stem asks about the passage as a whole.';
    return q.needs === 'place' ? 'This stem names a paragraph, so it can be answered after reading that paragraph.' : 'This stem holds a name or a term you can find quickly, so it does not have to wait.';
}
function arSortMain(k){
    var r = AR.runs[k], done = 0, h = '';
    AR_DATA.questions.forEach(function(q){
        var pick = r.sort[q.n], ok = pick === q.needs; if (ok) done++;
        h += '<div class="sort-item' + (ok ? ' done' : '') + '" id="sort-' + k + '-' + q.n + '"><p class="sort-stem"><b>' + q.n + '.</b> ' + q.stem + '</p><div class="sort-opts">' +
            AR_DATA.bins.map(function(b){
                var cls = 'sort-opt' + (pick === b[0] ? (ok ? ' right' : ' wrong') : '');
                return '<button type="button" class="' + cls + '"' + (ok ? ' disabled' : '') + ' onclick="arSort(\'' + k + '\',' + q.n + ',\'' + b[0] + '\')">' + b[1] + '</button>';
            }).join('') + '</div><div class="sort-fb">' +
            (pick ? (ok ? '<strong>Correct.</strong> ' + q.sort_note : '<strong>Not quite.</strong> ' + arSortMiss(q, pick) + ' Try another group.') : '') + '</div></div>';
    });
    var n = AR_DATA.questions.length, tail = '<p class="ev-count">Sorted: ' + done + ' of ' + n + '</p>';
    if (done === n) tail += '<div class="order-line"><strong>Your order of work:</strong> ' + AR_DATA.runs[k].orderLine + '</div>';
    return h + tail + arNav(k, { wait: 'Sort all ' + n + ' stems to go on.' });
}
function arSort(k, n, bin){
    var r = AR.runs[k], q = arQ(n); if (r.sort[n] === q.needs) return;
    r.tries[n] = (r.tries[n] || 0) + 1; r.sort[n] = bin;
    arPaint(k); arPanel(k); arSave();
}
function arStemList(){ return '<ol class="stem-list">' + AR_DATA.questions.map(function(q){ return '<li><b>' + q.n + '.</b> ' + q.stem + '</li>'; }).join('') + '</ol>'; }

/* ---------- a question: tap the proof, compare, choose, read why ---------- */
function arQOrder(k, n){ var qs = arSteps(k).filter(function(s){ return s.t === 'q'; }).map(function(s){ return s.n; }); return (qs.indexOf(n) + 1) + ' of ' + qs.length + ' in this order'; }
function arQTop(k, st){
    var q = arQ(st.n);
    return '<div class="step-card"><div class="q-kicker"><span class="q-badge">Question ' + q.n + '</span><span class="skill-tag">' + AR_DATA.cats[q.cat] + '</span><span class="skill-tag alt">' + q.type + '</span><span class="q-ord">' + arQOrder(k, q.n) + '</span></div>' +
        '<div class="how-box"><b>With this strategy.</b> ' + q.how[k] + '</div></div>';
}
function arEv(q, qs){
    var hit = qs.ev.filter(function(id){ return q.model.indexOf(id) >= 0; }).length;
    var near = qs.ev.filter(function(id){ return q.model.indexOf(id) < 0 && q.also.indexOf(id) >= 0; }).length;
    return { hit: hit, near: near, extra: qs.ev.length - hit - near, all: hit === q.model.length, found: hit > 0 };
}
function arEvFb(q, qs){
    var e = arEv(q, qs), m = q.model.length, more = '';
    if (qs.skip) return '<div class="fb fb-part"><strong>Here is the model proof, in gold:</strong> ' + q.where + '. Read it before you look at the choices.</div>';
    if (e.near && e.hit) more += ' The other ' + arPlural(e.near, 'sentence you tapped supports', 'sentences you tapped support') + ' the answer too.';
    if (e.extra) more += ' The ' + arPlural(e.extra, 'sentence marked in gray is', 'sentences marked in gray are') + ' not needed for this question.';
    if (e.all) return '<div class="fb fb-ok"><strong>Your proof matches the model.</strong>' + more + '</div>';
    if (e.hit) return '<div class="fb fb-part"><strong>You found part of the model proof:</strong> ' + e.hit + ' of ' + m + ' sentences. The rest is in gold.' + more + '</div>';
    if (e.near) return '<div class="fb fb-part"><strong>Close.</strong> What you tapped supports the answer, but the gold ' + arPlural(m, 'sentence proves', 'sentences prove') + ' it more directly.' + more + '</div>';
    return '<div class="fb fb-bad"><strong>Not quite.</strong> The model proof is somewhere else: ' + q.where + '. Read the gold ' + arPlural(m, 'sentence', 'sentences') + ' before you look at the choices.</div>';
}
function arQMain(k, st){
    var q = arQ(st.n), qs = arQS(k, st.n), L = 'ABCD', h = '<p class="q-stem2">' + q.n + '. ' + q.stem + '</p>';
    if (!qs.cmp) {
        h += '<div class="ev-box"><div class="ev-h"><span class="ev-n">1</span>Find the proof</div>' +
            '<p>Tap the sentence or sentences in the passage that prove the answer. Choose up to three. Tap a marked sentence again to unmark it.</p>' +
            '<p class="ev-count" id="evc-' + k + '">' + (qs.ev.length ? 'Marked: ' + qs.ev.length + ' ' + arPlural(qs.ev.length, 'sentence', 'sentences') : 'Nothing marked yet') + '</p>' +
            '<div class="ev-actions"><button type="button" class="btn btn-green ev-go"' + (qs.ev.length ? '' : ' disabled') + ' onclick="arCompare(\'' + k + '\', false)">Compare with the model</button>' +
            '<button type="button" class="link-btn ev-skip" onclick="arCompare(\'' + k + '\', true)">I cannot find it. Show me the model.</button></div><div class="fb fb-part ev-flash" id="evf-' + k + '" style="display:none;margin:10px 0 0;"></div></div>' +
            '<div class="ev-box off"><div class="ev-h"><span class="ev-n">2</span>Choose the answer</div><p style="margin:0;">The four choices appear after you compare your proof with the model.</p></div>';
        return h + arNav(k, { wait: 'Answer the question to go on.' });
    }
    h += arEvFb(q, qs);
    h += '<div class="ev-box"><div class="ev-h"><span class="ev-n">2</span>Choose the answer</div><div class="ch-list">';
    q.choices.forEach(function(c, i){
        var picked = qs.pick !== null, cls = 'ch' + (picked && i === q.ans ? ' right' : '') + (picked && i === qs.pick && i !== q.ans ? ' wrong' : '');
        var mark = picked && i === q.ans ? '<span class="ch-mark">&#10003;</span>' : (picked && i === qs.pick ? '<span class="ch-mark">&#10007;</span>' : '');
        h += '<button type="button" class="' + cls + '"' + (picked ? ' disabled' : '') + ' onclick="arPick(\'' + k + '\',' + i + ')"><span class="ltr">' + L[i] + '.</span><span class="ch-t">' + c + '</span>' + mark + '</button>';
    });
    h += '</div></div>';
    if (qs.pick === null) return h + arNav(k, { wait: 'Answer the question to go on.' });
    var ok = qs.pick === q.ans;
    h += '<div class="fb ' + (ok ? 'fb-ok' : 'fb-bad') + ' ans-fb">' + (ok ? '<strong>Correct.</strong> The answer is ' + L[q.ans] + '.' : '<strong>Not quite.</strong> The answer is ' + L[q.ans] + '. Read why ' + L[qs.pick] + ' does not work, then why ' + L[q.ans] + ' does.') + '</div>';
    h += '<div class="own-line"><strong>In plain words:</strong> ' + q.own + '</div><div class="why-list">';
    q.choices.forEach(function(c, i){
        var key = i === q.ans, w = q.wrong[i], fail = key ? null : AR_DATA.fails[w[0]];
        h += '<div class="why-row' + (key ? ' is-key' : '') + (i === qs.pick ? ' is-pick' : '') + '"><div class="why-h"><span class="ltr">' + L[i] + '.</span><span class="why-tag">' + (key ? 'Supported by the passage' : fail[0]) + '</span>' +
            (i === qs.pick ? '<span class="why-you">Your pick</span>' : '') + '</div>' + (key ? q.right : w[1]) + '</div>';
    });
    return h + '</div>' + arNav(k);
}
function arFlash(k, msg){ var el = arEl('evf-' + k); if (!el) return; el.textContent = msg; el.style.display = ''; }
function arTap(k, id){
    var st = arCur(k); if (st.t !== 'q') return;
    var qs = arQS(k, st.n); if (qs.cmp) return;
    var i = qs.ev.indexOf(id);
    if (i >= 0) qs.ev.splice(i, 1);
    else { if (qs.ev.length >= AR_MAX) { arFlash(k, 'You can mark up to three sentences. Tap a marked sentence to unmark it.'); return; } qs.ev.push(id); }
    arPaint(k); arPanel(k); arSave();
}
function arCompare(k, skip){
    var st = arCur(k); if (st.t !== 'q') return;
    var qs = arQS(k, st.n), q = arQ(st.n); if (qs.cmp) return;
    if (!skip && !qs.ev.length) return;
    qs.cmp = true; qs.skip = !qs.ev.length;
    arPaint(k); arPanel(k); arSave();
    var pass = arEl('pass-' + k), first = pass.querySelector('.sent.model');
    if (first) { var pr = pass.getBoundingClientRect(), sr = first.getBoundingClientRect(); if (sr.top < pr.top || sr.bottom > pr.bottom) arScrollPass(pass, first); }
    var b = arEl('main-' + k).querySelector('.ch'); if (b) b.focus({preventScroll: true});
}
function arPick(k, i){
    var st = arCur(k); if (st.t !== 'q') return;
    var qs = arQS(k, st.n); if (!qs.cmp || qs.pick !== null) return;
    qs.pick = i; arPanel(k); arSave();
    var b = arEl('main-' + k).querySelector('.step-next'); if (b) b.focus({preventScroll: true});
}
function arPassEvent(e){
    var s = e.target.closest ? e.target.closest('.sent') : null; if (!s) return;
    var pass = s.closest('.walk-passage'); if (!pass || !pass.classList.contains('tap')) return;
    if (e.type === 'keydown') { if (e.key !== 'Enter' && e.key !== ' ') return; e.preventDefault(); }
    arTap(pass.dataset.run, s.dataset.s);
}

/* ---------- finishing a strategy ---------- */
function arScore(k){
    var r = AR.runs[k], o = { answered: 0, correct: 0, proof: 0, compared: 0 };
    AR_DATA.questions.forEach(function(q){
        var qs = r.q[q.n]; if (!qs) return;
        if (qs.cmp) { o.compared++; if (arEv(q, qs).found) o.proof++; }
        if (qs.pick !== null && qs.pick !== undefined) { o.answered++; if (qs.pick === q.ans) o.correct++; }
    });
    return o;
}
function arRateHtml(k){
    var r = AR.runs[k], h = '<div class="rate-row" role="group" aria-label="Rate ' + AR_DATA.runs[k].name + ' from 1 to 5">';
    for (var i = 1; i <= 5; i++) h += '<button type="button" class="rate-btn' + (r.rate === i ? ' on' : '') + '" aria-pressed="' + (r.rate === i) + '" onclick="arRate(\'' + k + '\',' + i + ')">' + i + '</button>';
    return h + '</div>';
}
function arRate(k, i){ var r = AR.runs[k]; r.rate = r.rate === i ? 0 : i; if (arCur(k).t === 'done') arPanel(k); arCompareRender(); arSave(); }
function arDoneTop(k){
    var s = arScore(k), n = AR_DATA.questions.length, r = AR.runs[k];
    return '<div class="step-card"><h3>' + AR_DATA.runs[k].name + ': finished</h3><div class="done-tiles">' +
        '<div class="readout-item"><div class="readout-label">Time</div><div class="readout-value exact-val">' + arFmt(r.t) + '</div></div>' +
        '<div class="readout-item"><div class="readout-label">Correct on the first pick</div><div class="readout-value exact-val">' + s.correct + ' of ' + n + '</div></div>' +
        '<div class="readout-item"><div class="readout-label">Proof found</div><div class="readout-value exact-val">' + s.proof + ' of ' + n + '</div></div></div>' +
        '<p style="margin-bottom:0;">Good effort. Use <strong>Back</strong> or the dots at the top to reread any explanation. The clock has stopped.</p></div>';
}
function arDoneMain(k){
    var i = AR_KEYS.indexOf(k), nk = AR_KEYS[(i + 1) % AR_KEYS.length], other = AR_KEYS.filter(function(x){ return x !== k && !AR.runs[x].done; });
    var h = '<div class="step-card" style="border-left-color:var(--gold);"><p><strong>How well did this order of work suit you?</strong></p>' + arRateHtml(k) +
        '<p class="rate-ends" style="margin:4px 0 12px;">1 = not for me. 5 = I would use it on test day.</p>';
    if (other.length) { if (other.indexOf(nk) < 0) nk = other[0]; h += '<p>When you are ready, try the same passage in a different order. You will remember some answers, and that is expected. Notice what the new order changes.</p>' +
        '<div class="step-nav"><button type="button" class="step-back" onclick="arBack(\'' + k + '\')">&larr; Back</button><button type="button" class="btn btn-green" onclick="goTab(\'' + nk + '\')">Try ' + AR_DATA.runs[nk].name + ' &rarr;</button></div>' +
        '<p style="margin:12px 0 0;font-size:13.5px;">Or <a href="#" class="tab-link" onclick="goTab(&quot;compare&quot;); return false;">open Compare</a> to see your runs side by side.</p>'; }
    else h += '<p>You have tried all three. Open Compare to see them side by side and choose one to keep.</p>' +
        '<div class="step-nav"><button type="button" class="step-back" onclick="arBack(\'' + k + '\')">&larr; Back</button><button type="button" class="btn btn-green" onclick="goTab(\'compare\')">Open Compare &rarr;</button></div>';
    return h + '</div>';
}

/* ---------- Compare ---------- */
function arStatus(k){ var r = AR.runs[k]; return r.done ? 'Finished' : r.started ? 'In progress: step ' + (r.step + 1) + ' of ' + arSteps(k).length : 'Not started'; }
function arCompareRender(){
    var body = arEl('cmpBody'); if (!body) return;
    var n = AR_DATA.questions.length;
    body.innerHTML = AR_KEYS.map(function(k){
        var r = AR.runs[k], s = arScore(k);
        return '<tr id="cmp-' + k + '"><td><b>' + AR_DATA.runs[k].name + '</b><span>' + arStatus(k) + '</span></td>' +
            '<td class="cmp-time">' + (r.started ? arFmt(r.t) : '&ndash;') + '</td>' +
            '<td class="cmp-correct">' + (s.answered ? s.correct + ' of ' + s.answered : '&ndash;') + '</td>' +
            '<td class="cmp-proof">' + (s.compared ? s.proof + ' of ' + s.compared : '&ndash;') + '</td>' +
            '<td>' + arRateHtml(k) + '</td></tr>';
    }).join('');
    arList(document, 'input[name="arNext"]').forEach(function(i){ i.checked = i.value === AR.next; });
    var t = arEl('arTake'); if (t && t.value !== AR.take && document.activeElement !== t) t.value = AR.take;
    var note = arEl('cmpNote'), done = AR_KEYS.filter(function(k){ return AR.runs[k].done; }).length;
    if (note) note.textContent = done === 0 ? 'The table fills in as you work through each strategy.' : done < AR_KEYS.length ? 'You have finished ' + done + ' of ' + AR_KEYS.length + ' strategies. The table fills in as you go.' : 'All three strategies are finished.';
}
function arPickNext(v){ AR.next = v; arSave(); }
function arTakeInput(el){ AR.take = el.value.slice(0, 600); arSave(); }

/* ---------- saving, and the results report (the results kit calls these) ---------- */
function arSnapshot(){ return JSON.parse(JSON.stringify(AR)); }
function arRestore(s){
    var fresh = arBlank(); if (!s || !s.runs) return;
    AR_KEYS.forEach(function(k){
        var a = s.runs[k], b = fresh.runs[k], n = arSteps(k).length; if (!a) return;
        b.started = !!a.started; b.done = !!a.done; b.t = Math.max(0, +a.t || 0);
        b.max = Math.min(n - 1, Math.max(0, parseInt(a.max, 10) || 0)); b.step = Math.min(b.max, Math.max(0, parseInt(a.step, 10) || 0));
        b.rate = Math.min(5, Math.max(0, parseInt(a.rate, 10) || 0));
        AR_DATA.labels.forEach(function(_, j){ var p = j + 1; if (a.labels && typeof a.labels[p] === 'string') b.labels[p] = a.labels[p].slice(0, 80); if (a.shown && a.shown[p]) b.shown[p] = true; });
        AR_DATA.questions.forEach(function(q){
            if (a.sort && a.sort[q.n]) b.sort[q.n] = String(a.sort[q.n]); if (a.tries && a.tries[q.n]) b.tries[q.n] = +a.tries[q.n] || 0;
            var x = a.q && a.q[q.n]; if (!x) return;
            var pick = (x.pick === null || x.pick === undefined) ? null : Math.min(q.choices.length - 1, Math.max(0, parseInt(x.pick, 10) || 0));
            b.q[q.n] = { ev: (x.ev || []).filter(function(id){ return typeof id === 'string'; }).slice(0, AR_MAX), cmp: !!x.cmp || pick !== null, skip: !!x.skip, pick: pick };
        });
    });
    fresh.next = AR_KEYS.concat(['unsure']).indexOf(s.next) >= 0 ? s.next : ''; fresh.take = typeof s.take === 'string' ? s.take.slice(0, 600) : '';
    AR = fresh;
    AR_KEYS.forEach(arRender); arCompareRender();
}
function arCollect(){
    var L = 'ABCD', sections = AR_KEYS.map(function(k){
        var r = AR.runs[k], s = arScore(k), items = AR_DATA.questions.map(function(q){
            var qs = r.q[q.n] || { ev: [], cmp: false, skip: false, pick: null }, answered = qs.pick !== null && qs.pick !== undefined, ok = answered && qs.pick === q.ans, e = arEv(q, qs);
            var proof = !qs.cmp ? '' : qs.skip ? ' (proof: asked to see the model)' : e.all ? ' (proof: found)' : e.hit ? ' (proof: partly found)' : e.near ? ' (proof: close)' : ' (proof: not found)';
            var note = q.right; if (answered && !ok) note = '<b>Why ' + L[qs.pick] + ' does not work:</b> ' + q.wrong[qs.pick][1] + ' <b>Why ' + L[q.ans] + ' does:</b> ' + q.right;
            return { n: q.n, label: 'Q' + q.n, tag: AR_DATA.cats[q.cat] + ' / ' + q.type, q: arPlain(q.stem), yours: answered ? L[qs.pick] + '. ' + arPlain(q.choices[qs.pick]) + proof : '', correct: L[q.ans] + '. ' + arPlain(q.choices[q.ans]), ok: ok, answered: answered, flagged: false, note: note };
        });
        return { key: k, title: AR_DATA.runs[k].name + (r.rate ? ' (rated ' + r.rate + ' of 5)' : ''), total: AR_DATA.questions.length, attempted: s.answered, correct: s.correct, finished: !!r.done, time: r.started ? r.t : 0, items: items };
    });
    var take = AR.take.trim(); if (AR.next && AR.next !== 'unsure') take = (take ? take + ' ' : '') + '[Will try next: ' + AR_DATA.runs[AR.next].name + ']';
    var out = { sections: sections }; if (take) out.takeaway = take; return out;
}

/* ---------- start ---------- */
(function(){
    AR_KEYS.forEach(function(k){
        var pass = arEl('pass-' + k); pass.addEventListener('click', arPassEvent); pass.addEventListener('keydown', arPassEvent);
        arRender(k);
    });
    arCompareRender(); addTabNav(); fitBars(); setTimeout(fitBars, 600);
    document.addEventListener('DOMContentLoaded', function(){ fitBars(); if (typeof rkgMountCard === 'function') rkgMountCard(arEl('cmpShare'), 'append'); });
})();
