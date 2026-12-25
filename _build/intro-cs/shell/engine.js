var curTab = 'cheat';
function switchTab(name, btn) {
    document.querySelectorAll('.tab-content').forEach(function(t){ t.classList.remove('active'); });
    document.querySelectorAll('.tab-button').forEach(function(b){ b.classList.remove('active'); });
    document.getElementById('tab-' + name).classList.add('active');
    if (btn) btn.classList.add('active');
    curTab = name;
    window.scrollTo({ top: 0 });
    setTimeout(function() { if (window.MathJax && MathJax.typeset) MathJax.typeset(); }, 100);
}
function tabLabel(name){
    var b = Array.from(document.querySelectorAll('.tab-button')).find(function(b){ return (b.getAttribute('onclick')||'').indexOf("'" + name + "'") >= 0; });
    return b ? b.textContent.replace(/^[^\w]+/, '').trim() : 'Cheat Sheet';
}
function goTab(name) {
    var btn = Array.from(document.querySelectorAll('.tab-button')).find(function(b){ return (b.getAttribute('onclick')||'').indexOf("'" + name + "'") >= 0; });
    switchTab(name, btn);
}
function toggleExample(btn) { var body = btn.nextElementSibling; body.classList.toggle('open'); btn.classList.toggle('open'); if (body.classList.contains('open') && window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset(); }, 50); }
function toggleSolution(btn) { var body = btn.nextElementSibling; body.classList.toggle('open'); btn.classList.toggle('open'); if (body.classList.contains('open') && window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset(); }, 50); }

function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
/* QUIZ data is defined in the sheet's own script (opts[0] correct, shuffled on render) */

var quizState = {};
function buildQuiz(id) {
    var data = QUIZ[id]; var wrap = document.getElementById('quiz-' + id); wrap.innerHTML = '';
    quizState[id] = { score: 0, answered: 0 };
    document.getElementById('score-' + id).textContent = 'Score: 0 / ' + data.length;
    data.forEach(function(item, qi) {
        var opts = item.opts.map(function(o, i){ return { t: o, correct: i === 0 }; });
        shuffle(opts);
        var card = document.createElement('div'); card.className = 'q-card';
        var html = '<div class="q-head"><div class="q-num">' + (qi+1) + '</div><div style="flex:1;"><div class="q-text">' + item.q + '</div>';
        opts.forEach(function(o, oi) {
            html += '<button class="opt" data-correct="' + (o.correct?1:0) + '" onclick="answer(this,\'' + id + '\')"><span class="ltr">' + String.fromCharCode(65+oi) + '</span>' + o.t + '</button>';
        });
        html += '<div class="q-exp"><div class="verdict"></div>' + item.exp + (item.ref ? ' <button class="ref-link" onclick="goTab(\'' + item.ref + '\')">Review: ' + tabLabel(item.ref) + '</button>' : '') + '</div></div></div>';
        card.innerHTML = html; wrap.appendChild(card);
    });
    setTimeout(function(){ if (window.MathJax && MathJax.typeset) MathJax.typeset(); }, 80);
}
function answer(btn, id) {
    if (btn.classList.contains('locked')) return;
    var box = btn.parentElement; var opts = box.querySelectorAll('.opt'); var correct = btn.getAttribute('data-correct') === '1';
    opts.forEach(function(o){ o.classList.add('locked'); if (o.getAttribute('data-correct') === '1') o.classList.add('correct'); else o.classList.add('dim'); });
    if (!correct) btn.classList.add('wrong');
    var exp = box.querySelector('.q-exp'); var v = exp.querySelector('.verdict');
    v.textContent = correct ? 'Correct.' : 'Not quite.'; v.className = 'verdict ' + (correct ? 'ok' : 'no'); exp.classList.add('show');
    var s = quizState[id]; s.answered++; if (correct) s.score++;
    document.getElementById('score-' + id).textContent = 'Score: ' + s.score + ' / ' + QUIZ[id].length + (s.answered === QUIZ[id].length ? '  ·  done' : '');
}

/* ── Flashcards: decks, term list, custom deck, persisted missed set ── */
var FC = [], fcDeck = [], fcIdx = 0, fcGot = 0, fcMiss = 0, fcRunMissed = [], fcFlipped = false, fcRound = 1;
var fcFilter = 'all', fcOrder = 'inorder', fcSide = 'term', fcStatus = {}, fcMissedSet = {}, fcCustomSet = {}, fcDefFirst = false;
var FC_TOPICS = {{FC_TOPICS}};   // must match the fc-data codes and the deck chips
var FC_TOPIC = {{FC_TOPIC}};
var FC_CKEY = '{{KEY}}-flashcards-custom';   // unique per sheet so decks don't collide in localStorage
var FC_KEY = '{{KEY}}-flashcards-missed';
function fcLoadMissed(){ try { var v = localStorage.getItem(FC_KEY); if (v) fcMissedSet = JSON.parse(v) || {}; var c = localStorage.getItem(FC_CKEY); if (c) fcCustomSet = JSON.parse(c) || {}; } catch(e){} }
function fcSaveCustom(){ try { localStorage.setItem(FC_CKEY, JSON.stringify(fcCustomSet)); } catch(e){} }
function fcSaveMissed(){ try { localStorage.setItem(FC_KEY, JSON.stringify(fcMissedSet)); } catch(e){} }
function fcHaptic(){ try { if (navigator.vibrate) navigator.vibrate(12); } catch(e){} }
function fcInit(){ var raw = document.getElementById('fc-data').textContent.trim();
    FC = raw.split(/\n---\n/).map(function(s, i){ var p = s.split('|||'); return { id: i, t: p[0].trim(), f: p[1].trim(), b: p[2].trim() }; });
    fcLoadMissed(); fcCounts(); fcRenderPick(); fcBuildDeck(); }
function fcCounts(){ ['all'].concat(FC_TOPICS).forEach(function(k){ var n = k==='all' ? FC.length : FC.filter(function(c){ return c.t===k; }).length; var el=document.getElementById('fcn-'+k); if (el) el.textContent='('+n+')'; });
    var el=document.getElementById('fcn-missed'); if (el) el.textContent='('+Object.keys(fcMissedSet).length+')';
    var ec=document.getElementById('fcn-custom'); if (ec) ec.textContent='('+Object.keys(fcCustomSet).length+')';
    var pc=document.getElementById('fc-pick-count'); if (pc) pc.textContent=Object.keys(fcCustomSet).length; }
function fcSetFilter(f, btn){ fcFilter = f; document.querySelectorAll('.fc-chip[data-filter]').forEach(function(b){ b.classList.toggle('on', b===btn); }); fcHaptic(); fcBuildDeck(); }
function fcSetOrder(o, btn){ fcOrder = o; document.querySelectorAll('.fc-chip[data-order]').forEach(function(b){ b.classList.toggle('on', b===btn); }); fcHaptic(); fcBuildDeck(); }
function fcBuildDeck(){ var ids = FC.filter(function(c){ return fcFilter==='all' || (fcFilter==='missed' ? !!fcMissedSet[c.id] : fcFilter==='custom' ? !!fcCustomSet[c.id] : c.t===fcFilter); }).map(function(c){ return c.id; });
    if (fcOrder !== 'inorder'){ for (var i = ids.length-1; i > 0; i--){ var j = Math.floor(Math.random()*(i+1)); var t = ids[i]; ids[i] = ids[j]; ids[j] = t; } }
    if (fcOrder === 'quick') ids = ids.slice(0, 10);
    fcDeck = ids; fcIdx = 0; fcGot = 0; fcMiss = 0; fcRunMissed = []; fcStatus = {}; fcRound = 1;
    document.getElementById('fc-done').style.display='none';
    var nm = FC_TOPIC[fcFilter] + (fcOrder==='quick' ? ' · quick test' : fcOrder==='shuffle' ? ' · shuffled' : '');
    document.getElementById('fc-deckname').textContent = nm;
    fcRenderList(); fcRender(); }
function fcRestart(){ fcBuildDeck(); }
function fcClearMissed(){ fcMissedSet = {}; fcSaveMissed(); fcCounts(); if (fcFilter==='missed') fcBuildDeck(); else fcRenderList(); }
function fcRenderList(){ var box = document.getElementById('fc-list'); if (!box) return; var html = '';
    if (!fcDeck.length){ box.innerHTML = '<p style="margin:0; color:var(--text-medium); font-size:13.5px;">Nothing in this deck yet' + (fcFilter==='missed' ? ': cards you mark &#10007; Missed land here.' : fcFilter==='custom' ? ': use <strong>Pick cards&hellip;</strong> above to choose some.' : '.') + '</p>'; return; }
    fcDeck.forEach(function(id, k){ var c = FC[id]; var st = fcStatus[id] || (fcMissedSet[id] ? 'miss' : '');
        html += '<button class="fc-term ' + st + (k===fcIdx ? ' current' : '') + '" onclick="fcJump(' + k + ')"><span class="fc-term-n">' + (k+1) + '</span>' + c.f + '</button>'; });
    box.innerHTML = html; if (window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset([box]); }, 30); }
function fcJump(k){ fcIdx = k; document.getElementById('fc-done').style.display='none'; fcHaptic(); fcRender(); }
function fcRender(){ var card = document.getElementById('fc-card'); fcFlipped = false; card.classList.remove('flipped');
    document.getElementById('fc-got').textContent = fcGot; document.getElementById('fc-miss').textContent = fcMiss;
    document.querySelectorAll('#fc-list .fc-term').forEach(function(b, k){ b.classList.toggle('current', k===fcIdx); });
    if (!fcDeck.length){ document.getElementById('fc-count').textContent = 'Empty deck'; document.getElementById('fc-front').innerHTML = 'Pick another deck above.'; document.getElementById('fc-back').innerHTML=''; document.getElementById('fc-hint').textContent=''; return; }
    if (fcIdx >= fcDeck.length){ fcFinish(); return; }
    var c = FC[fcDeck[fcIdx]];
    fcDefFirst = (fcSide === 'def') || (fcSide === 'random' && Math.random() < 0.5);
    document.getElementById('fc-count').textContent = (fcRound > 1 ? 'Review round · ' : '') + 'Card ' + (fcIdx+1) + ' / ' + fcDeck.length;
    document.getElementById('fc-label').textContent = fcDefFirst ? 'ANSWER: what was the question?' : 'QUESTION';
    document.getElementById('fc-front').innerHTML = fcDefFirst ? c.b : c.f; document.getElementById('fc-back').innerHTML = fcDefFirst ? c.f : c.b;
    document.getElementById('fc-hint').textContent = 'click to flip';
    if (window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset([card]); }, 30); }
function fcFlip(){ if (fcIdx >= fcDeck.length || !fcDeck.length) return; var card = document.getElementById('fc-card'); fcFlipped = !fcFlipped; card.classList.toggle('flipped', fcFlipped); fcHaptic();
    document.getElementById('fc-label').textContent = fcFlipped ? (fcDefFirst ? 'QUESTION' : 'ANSWER') : (fcDefFirst ? 'ANSWER: what was the question?' : 'QUESTION'); document.getElementById('fc-hint').textContent = fcFlipped ? 'mark yourself below' : 'click to flip'; }
function fcMark(ok){ if (fcIdx >= fcDeck.length || !fcDeck.length) return; if (!fcFlipped){ fcFlip(); return; }
    var id = fcDeck[fcIdx];
    if (ok){ fcGot++; fcStatus[id] = 'got'; delete fcMissedSet[id]; }
    else { fcMiss++; fcStatus[id] = 'miss'; fcMissedSet[id] = 1; fcRunMissed.push(id); }
    fcSaveMissed(); fcCounts(); fcHaptic();
    var b = document.querySelectorAll('#fc-list .fc-term')[fcIdx]; if (b){ b.classList.remove('got','miss'); b.classList.add(ok ? 'got' : 'miss'); }
    fcIdx++; fcRender(); }
function fcSkip(){ if (!fcDeck.length) return; fcIdx = (fcIdx + 1) % fcDeck.length; fcHaptic(); fcRender(); }
function fcFinish(){ var d = document.getElementById('fc-done'); d.style.display='block';
    document.getElementById('fc-count').textContent = 'Deck complete';
    document.getElementById('fc-front').innerHTML = 'Round done: ' + fcGot + ' got, ' + fcMiss + ' missed.'; document.getElementById('fc-back').innerHTML=''; document.getElementById('fc-hint').textContent='';
    if (fcRunMissed.length){ d.innerHTML = '<p style="margin-bottom:8px;"><strong>' + fcRunMissed.length + ' missed this round.</strong> They are saved in the Missed deck; review them now or come back later.</p><button class="btn-small" onclick="fcReview()">Review ' + fcRunMissed.length + ' missed now</button>';
    } else { d.innerHTML = '<p style="margin:0;"><strong>Clean sweep.</strong> Try the shuffled or quick-test order next time.</p>'; } }
function fcReview(){ fcDeck = fcRunMissed.slice(); fcRunMissed = []; fcIdx = 0; fcRound++; fcStatus = {}; document.getElementById('fc-done').style.display='none'; fcRenderList(); fcRender(); }
function fcSetSide(s, btn){ fcSide = s; document.querySelectorAll('.fc-chip[data-side]').forEach(function(b){ b.classList.toggle('on', b===btn); }); fcHaptic(); fcRender(); }
/* custom deck picker */
function fcTogglePick(){ var p = document.getElementById('fc-pick-panel'), b = document.getElementById('fc-pick-btn'); var open = p.style.display === 'none'; p.style.display = open ? 'block' : 'none'; b.classList.toggle('on', open); fcHaptic(); if (open && window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset([p]); }, 30); }
function fcRenderPick(){ var box = document.getElementById('fc-pick-groups'); if (!box) return; var html = '';
    FC_TOPICS.forEach(function(t){ html += '<div class="fc-pick-group"><div class="fc-pick-head">' + FC_TOPIC[t] + ' <button onclick="fcPickTopic(\'' + t + '\',true)">select all</button><button onclick="fcPickTopic(\'' + t + '\',false)">none</button></div><div class="fc-pick-grid">';
        FC.filter(function(c){ return c.t===t; }).forEach(function(c){ var on = !!fcCustomSet[c.id]; html += '<label class="fc-pick' + (on ? ' on' : '') + '"><input type="checkbox" ' + (on ? 'checked' : '') + ' onchange="fcPickOne(' + c.id + ', this.checked)"><span>' + c.f + '</span></label>'; });
        html += '</div></div>'; });
    box.innerHTML = html; fcCounts(); if (window.MathJax && MathJax.typeset) setTimeout(function(){ MathJax.typeset([box]); }, 30); }
function fcPickOne(id, on){ if (on) fcCustomSet[id] = 1; else delete fcCustomSet[id]; fcSaveCustom(); fcHaptic();
    var inp = document.querySelector('#fc-pick-groups input[onchange*="fcPickOne(' + id + ',"]'); if (inp) inp.parentElement.classList.toggle('on', on);
    fcCounts(); if (fcFilter==='custom') fcBuildDeck(); }
function fcPickTopic(t, on){ FC.filter(function(c){ return c.t===t; }).forEach(function(c){ if (on) fcCustomSet[c.id] = 1; else delete fcCustomSet[c.id]; }); fcSaveCustom(); fcRenderPick(); if (fcFilter==='custom') fcBuildDeck(); }
function fcPickAll(on){ fcCustomSet = {}; if (on) FC.forEach(function(c){ fcCustomSet[c.id] = 1; }); fcSaveCustom(); fcRenderPick(); if (fcFilter==='custom') fcBuildDeck(); }
function fcStudyCustom(){ var btn = document.querySelector('.fc-chip[data-filter="custom"]'); fcSetFilter('custom', btn); document.getElementById('fc-pick-panel').style.display='none'; document.getElementById('fc-pick-btn').classList.remove('on'); }
/* Anki export: tab-separated text with Anki file headers; $..$ math -> \( .. \) which Anki's MathJax renders */
var FC_ANKI_DECK = '{{ANKI_DECK}}';
function fcAnkiField(s){
    s = String(s).replace(/\$\$([\s\S]+?)\$\$/g, function(_, m){ return '\\[' + m + '\\]'; });
    s = s.replace(/<svg[\s\S]*?<\/svg>/g, '');
    s = s.replace(/\$([^$]+?)\$/g, function(_, m){ return '\\(' + m + '\\)'; }).replace(/\\\$/g, '$');
    return s.replace(/\t/g, ' ').replace(/\r?\n/g, ' ').trim();
}
function fcExportAnki(scope){
    var ids = scope === 'all' ? FC.map(function(c){ return c.id; }) : fcDeck.slice();
    if (!ids.length){ alert('This deck is empty. Pick a deck with cards in it first.'); return; }
    var lines = ['#separator:tab', '#html:true', '#tags column:3', '#deck:' + FC_ANKI_DECK, '#notetype:Basic'];
    ids.forEach(function(id){ var c = FC[id];
        var tags = '{{ANKI_TAGS}} ' + (FC_TOPIC[c.t] || c.t).replace(/[^A-Za-z0-9]+/g, '_') + (fcMissedSet[id] ? ' missed' : '');
        lines.push(fcAnkiField(c.f) + '\t' + fcAnkiField(c.b) + '\t' + tags); });
    var label = scope === 'all' ? 'all' : (FC_TOPIC[fcFilter] || fcFilter).replace(/[^A-Za-z0-9]+/g, '_');
    var blob = new Blob([lines.join('\n') + '\n'], { type: 'text/plain;charset=utf-8' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = '{{ANKI_FILE}}' + label + '.txt';
    document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 500); fcHaptic();
}
function fcToggleAnkiHelp(){ var h = document.getElementById('fc-anki-help'); h.style.display = h.style.display === 'none' ? 'block' : 'none'; }
document.addEventListener('keydown', function(e) {
    if (!document.getElementById('tab-flash').classList.contains('active')) return;
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
    if (e.key === 'ArrowRight') fcSkip(); else if (e.key === ' ') { e.preventDefault(); fcFlip(); }
    else if (e.key === 'g' || e.key === 'G') fcMark(true); else if (e.key === 'm' || e.key === 'M') fcMark(false);
});

/* ── Flashcard Studier: Back (take back the last move) ──────────────────────────────────────────────
   Back returns to the card you were on before the last Got it, Missed, Skip or jump. If that move marked
   the card, the mark comes off (the Got and Missed counts, the Missed deck, the color in the question list)
   and the card comes back on the side that was showing, so it can be read again and marked properly.
   The left arrow key does the same. History is per deck: it clears when a deck is built or a review round starts.
   Self-contained: it wraps the Studier's own functions, so it can be pasted after any copy of the engine. */
var fcHist = [];
function fcBackState(){ var b = document.getElementById('fc-back-btn'); if (!b) return; b.disabled = !fcHist.length; b.style.opacity = fcHist.length ? '1' : '0.45'; b.style.cursor = fcHist.length ? 'pointer' : 'default'; }
function fcPush(marked){ var id = fcDeck[fcIdx];
    fcHist.push({ idx: fcIdx, id: id, marked: marked, flipped: !!fcFlipped, defFirst: (typeof fcDefFirst === 'undefined') ? null : !!fcDefFirst,
        prevStatus: (typeof fcStatus === 'undefined' || id == null) ? '' : (fcStatus[id] || ''), prevMissed: (typeof fcMissedSet === 'undefined' || id == null) ? false : !!fcMissedSet[id] });
    if (fcHist.length > 500) fcHist.shift(); }
function fcBack(){ if (!fcHist.length) return; var e = fcHist.pop();
    if (e.marked){
        if (e.marked === 'got') fcGot = Math.max(0, fcGot - 1);
        else { fcMiss = Math.max(0, fcMiss - 1); if (typeof fcRunMissed !== 'undefined'){ var k = fcRunMissed.lastIndexOf(e.id); if (k >= 0) fcRunMissed.splice(k, 1); } }
        if (typeof fcStatus !== 'undefined'){ if (e.prevStatus) fcStatus[e.id] = e.prevStatus; else delete fcStatus[e.id]; }
        if (typeof fcMissedSet !== 'undefined'){ if (e.prevMissed) fcMissedSet[e.id] = 1; else delete fcMissedSet[e.id]; if (typeof fcSaveMissed === 'function') fcSaveMissed(); }
        if (typeof fcCounts === 'function') fcCounts();
        var chip = document.querySelectorAll('#fc-list .fc-term')[e.idx];
        if (chip){ chip.classList.remove('got', 'miss'); var st = e.prevStatus || (e.prevMissed ? 'miss' : ''); if (st) chip.classList.add(st); }
    }
    fcIdx = e.idx; var done = document.getElementById('fc-done'); if (done) done.style.display = 'none';
    /* show the card the way it was left: the same side first, and flipped if it was flipped */
    var side = (typeof fcSide === 'undefined') ? null : fcSide;
    if (side !== null && e.defFirst !== null) fcSide = e.defFirst ? 'def' : 'term';
    fcRender();
    if (side !== null) fcSide = side;
    if (fcDeck.length && fcIdx < fcDeck.length){
        if (e.flipped) fcFlip(); else if (typeof fcHaptic === 'function') fcHaptic();
        var hint = document.getElementById('fc-hint'); if (hint && e.marked) hint.textContent = 'mark taken off: read it again, then mark yourself below';
    }
}
(function(){
    var mark = fcMark, skip = fcSkip, jump = fcJump, build = fcBuildDeck, review = fcReview, render = fcRender;
    fcMark = function(ok){ if (fcDeck.length && fcIdx < fcDeck.length && fcFlipped) fcPush(ok ? 'got' : 'miss'); mark(ok); };
    fcSkip = function(){ if (fcDeck.length) fcPush(''); skip(); };
    fcJump = function(k){ if (k !== fcIdx) fcPush(''); jump(k); };
    fcBuildDeck = function(){ fcHist = []; build(); };
    fcReview = function(){ fcHist = []; review(); };
    fcRender = function(){ render(); fcBackState(); };
    function ready(){
        var row = document.querySelector('.fc-actions');
        if (row && !document.getElementById('fc-back-btn')){   /* sheets built before Back existed: add the button */
            var b = document.createElement('button'); b.className = 'btn-small'; b.id = 'fc-back-btn'; b.setAttribute('onclick', 'fcBack()');
            b.style.background = '#E2E2E2'; b.style.color = 'var(--text-medium)'; b.title = 'Go back one card and take off its mark (left arrow)'; b.innerHTML = '&larr; Back';
            row.insertBefore(b, row.firstChild);
        }
        fcBackState();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
    document.addEventListener('keydown', function(e){
        if (e.key !== 'ArrowLeft') return;
        var card = document.getElementById('fc-card'), pane = card && card.closest ? card.closest('.tab-content') : null;
        if (pane && !pane.classList.contains('active')) return;
        if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
        fcBack();
    });
})();

/* ── Next / Back navigation at the bottom of every tab ── */
function addTabNav() {
    var btns = Array.from(document.querySelectorAll('.tab-buttons .tab-button')).filter(function(b){ return !b.getAttribute('data-nonav'); });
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
window.addEventListener('DOMContentLoaded', function() {
    Object.keys(QUIZ).forEach(function(id){ if (document.getElementById('quiz-' + id)) buildQuiz(id); });
    fcInit();
    addTabNav();
    /* a link such as sheet.html#t3 opens that tab */
    var h = (location.hash || '').slice(1); if (h && document.getElementById('tab-' + h)) goTab(h);
});
