var KEY = /*KEY*/;
var NQ = KEY.length, TIME = /*TIME*/;
var SKILL_ORDER = /*SKILL_ORDER*/;
var SKQ = /*SKQ*/;
var started = false, running = false, elapsed = 0, tick = null, submitted = false;
function fmt(s){ var m=Math.floor(s/60), r=s%60; return (m<10?'0':'')+m+':'+(r<10?'0':'')+r; }
function renderTimer(){ var left = TIME - elapsed; var el=document.getElementById('timerVal'); if(left>=0){ el.textContent = fmt(left); el.style.color = left<120 ? '#D9534F' : ''; } else { el.textContent = '+' + fmt(-left); el.style.color='#D9534F'; } }
function toggleTimer(){ if(running){ clearInterval(tick); running=false; document.getElementById('timerBtn').textContent='Resume'; } else { started=true; running=true; document.getElementById('timerBtn').textContent='Pause'; tick=setInterval(function(){ elapsed++; renderTimer(); },1000);} }
function resetTimer(){ clearInterval(tick); running=false; elapsed=0; started=false; document.getElementById('timerBtn').textContent='Start timer'; renderTimer(); }
function onAnswer(){ var c=0; for(var i=1;i<=NQ;i++){ if(document.querySelector('input[name=q'+i+']:checked')) c++; } document.getElementById('progress').textContent = c+' of '+NQ+' answered'; }
function strike(ev, n, i){ ev.preventDefault(); ev.stopPropagation(); document.getElementById('c'+n+'_'+i).classList.toggle('struck'); }
function toggleFlag(n){ document.getElementById('q'+n).classList.toggle('flagged'); }
function bar(label, b){ var pct=Math.round(100*b.c/b.t); return '<div class="skill-row"><span><strong>'+label+'</strong></span><div class="skill-bar"><div style="width:'+pct+'%"></div></div><span>'+b.c+' / '+b.t+'</span></div>'; }
function submitAll(){
  if(submitted) return;
  var blank=0; for(var i=1;i<=NQ;i++){ if(!document.querySelector('input[name=q'+i+']:checked')) blank++; }
  if(blank>0 && !confirm(blank+' question'+(blank>1?'s are':' is')+' unanswered. Submit anyway?')) return;
  submitted=true; if(running) toggleTimer();
  var correct=0, flagged=0, bySkill={}, byPlace={};
  var keyBody=document.getElementById('keyBody'); keyBody.innerHTML='';
  KEY.forEach(function(k){
    var sel=document.querySelector('input[name=q'+k.n+']:checked'); var you = sel? parseInt(sel.value) : -1;
    var ok = (you===k.ans); if(ok) correct++;
    if(document.getElementById('q'+k.n).classList.contains('flagged')) flagged++;
    bySkill[k.skill] = bySkill[k.skill] || {c:0,t:0}; bySkill[k.skill].t++; if(ok) bySkill[k.skill].c++;
    byPlace[k.place] = byPlace[k.place] || {c:0,t:0}; byPlace[k.place].t++; if(ok) byPlace[k.place].c++;
    document.getElementById('c'+k.n+'_'+k.ans).classList.add('correct');
    if(you>=0 && !ok) document.getElementById('c'+k.n+'_'+you).classList.add('wrong');
    document.getElementById('why'+k.n).classList.add('show');
    document.querySelectorAll('input[name=q'+k.n+']').forEach(function(r){ r.disabled=true; });
    var why=document.getElementById('why'+k.n).innerHTML.replace(/<span class="skill-tag"[^>]*>.*?<\/span>/g,'');
    keyBody.innerHTML += '<tr><td>'+k.n+'</td><td>'+k.skill+'</td><td>'+k.place+'</td><td><strong>'+k.L[k.ans]+'</strong></td><td class="'+(ok?'ok':'bad')+'">'+(you>=0?k.L[you]:'blank')+'</td><td>'+why+'</td></tr>';
  });
  document.getElementById('sCorrect').textContent = correct+' / '+NQ;
  document.getElementById('sTime').textContent = started ? fmt(elapsed) : 'untimed';
  document.getElementById('sBlank').textContent = blank;
  document.getElementById('sFlag').textContent = flagged;
  var rows=''; SKILL_ORDER.forEach(function(s){ if(bySkill[s]) rows += bar(s, bySkill[s]); });
  document.getElementById('skillRows').innerHTML=rows;
  rows=''; Object.keys(byPlace).sort().forEach(function(s){ rows += bar(s, byPlace[s]); });
  document.getElementById('placeRows').innerHTML=rows;
  document.getElementById('scoreEmpty').style.display='none'; document.getElementById('scoreBody').style.display='block';
  switchTab('score', document.getElementById('btn-score'));
  window.scrollTo({top:0,behavior:'smooth'});
}
function resetAll(){
  submitted=false; resetTimer();
  document.querySelectorAll('.choice').forEach(function(c){ c.classList.remove('correct','wrong','struck'); });
  document.querySelectorAll('.q input[type=radio]').forEach(function(r){ r.checked=false; r.disabled=false; });
  document.querySelectorAll('.q-why').forEach(function(w){ w.classList.remove('show'); });
  document.querySelectorAll('.q').forEach(function(q){ q.classList.remove('flagged'); });
  onAnswer();
  document.getElementById('scoreEmpty').style.display='block'; document.getElementById('scoreBody').style.display='none';
  switchTab('practice', document.getElementById('btn-practice'));
}
function switchTab(name, btn) {
    document.querySelectorAll('.tab-content').forEach(function(t){ t.classList.remove('active'); });
    document.querySelectorAll('.tab-button').forEach(function(b){ b.classList.remove('active'); });
    document.getElementById('tab-' + name).classList.add('active');
    if (btn) btn.classList.add('active');
    window.scrollTo({top:0});
}
function toggleExample(btn) { var body = btn.nextElementSibling; body.classList.toggle('open'); btn.classList.toggle('open'); }
function toggleSolution(btn) { toggleExample(btn); }
/* A lesson question shows the answer after any pick, so the first pick is the one that counts. Its state sits on the
   question (data-pick the last pick, data-fp the first pick, data-first 1 when the first pick was the answer, data-tries,
   data-done) and is saved with the Skill Practice items. lqPaint draws a question from that state. */
function pickChoice(li) {
  var lq = li.closest('.lq'); if (!lq || !lq.dataset.ans) return;
  lq.dataset.pick = Array.from(lq.querySelectorAll('.lq-c')).indexOf(li); lq.dataset.tries = (+lq.dataset.tries || 0) + 1; lq.dataset.done = '1';
  if (lq.dataset.fp === undefined) { lq.dataset.fp = lq.dataset.pick; lq.dataset.first = (+lq.dataset.pick === parseInt(lq.dataset.ans)) ? '1' : '0'; }
  lqPaint(lq); skSave();
}
function lqPaint(lq) {
  var items = Array.from(lq.querySelectorAll('.lq-c')), ans = parseInt(lq.dataset.ans), fb = lq.querySelector('.lq-fb');
  items.forEach(function(x){ x.classList.remove('right','wrong'); });
  if (lq.dataset.pick === undefined || lq.dataset.pick === '') { fb.className = 'lq-fb'; fb.textContent = ''; return; }
  var idx = +lq.dataset.pick; if (!items[idx] || !items[ans]) { fb.className = 'lq-fb'; fb.textContent = ''; return; }      /* a saved pick that is not one of the choices */
  if (idx === ans) { items[idx].classList.add('right'); fb.className = 'lq-fb ok'; fb.textContent = 'Correct.'; }
  else { items[idx].classList.add('wrong'); items[ans].classList.add('right'); fb.className = 'lq-fb bad'; fb.textContent = 'Not quite: the answer is ' + items[ans].querySelector('.ltr').textContent.replace('.', '') + '.'; }
}
/* Lesson questions take their ids from their order on the page: lq1, lq2, ... (a sheet's tag file calls them lesson-01,
   lesson-02, ...). The Exit Ticket questions keep the ids they are built with (exit1, ...). */
function lqIds(){ var n = 0; Array.from(document.querySelectorAll('.lq[data-ans]')).forEach(function(b){ if (b.classList.contains('exitq')) return; n++; if (!b.id) b.id = 'lq' + n; }); }
lqIds(); document.addEventListener('DOMContentLoaded', lqIds);
renderTimer();

/* ════════════ TOOLS: highlight / cross-out ════════════ */
var activeTool = null, justWrapped = false;
function setTool(tool, btn) {
  var off = (activeTool === tool); activeTool = off ? null : tool;
  document.querySelectorAll('.tool-btn[data-tool]').forEach(function(b){ b.classList.remove('active'); });
  document.body.classList.remove('mode-highlight','mode-cross');
  var hints = document.querySelectorAll('.tool-hint');
  if (!activeTool) { hints.forEach(function(h){ h.innerHTML = 'No tool selected. Pick <strong>Highlight</strong>, then select text in a passage or choice. Pick <strong>Cross out</strong>, then click a choice to eliminate it or click a word to strike it.'; }); return; }
  document.querySelectorAll('.tool-btn[data-tool="' + activeTool + '"]').forEach(function(b){ b.classList.add('active'); }); document.body.classList.add('mode-' + activeTool);
  var msg = activeTool === 'highlight'
    ? '<strong>Highlight on.</strong> Select any text in a passage, question, or answer choice to highlight it. Click a highlight to remove it. Answers still select normally.'
    : '<strong>Cross out on.</strong> Click an answer choice to eliminate it (click again to restore), or click a single word to strike it. Drag across text to strike a phrase. Turn the tool off to select an answer.';
  hints.forEach(function(h){ h.innerHTML = msg; });
}
function wrapSelection(cls) {
  var sel = window.getSelection(); if (!sel || sel.isCollapsed || sel.rangeCount === 0) return null;
  var range = sel.getRangeAt(0);
  var n = range.commonAncestorContainer; var zone = (n.nodeType === 1 ? n : n.parentElement).closest('.hl-zone');
  if (!zone || !zone.contains(range.startContainer) || !zone.contains(range.endContainer)) { sel.removeAllRanges(); return null; }
  var span = document.createElement('span'); span.className = cls;
  try { range.surroundContents(span); } catch (e) { var frag = range.extractContents(); span.appendChild(frag); range.insertNode(span); }
  sel.removeAllRanges(); return span;
}
document.addEventListener('mouseup', function(e) {
  if (!activeTool) return;
  var sel = window.getSelection();
  if (sel && !sel.isCollapsed && sel.toString().trim().length > 0) {
    var span = wrapSelection(activeTool === 'cross' ? 'struck' : 'hl');
    if (span) justWrapped = true;
  }
});
document.addEventListener('click', function(e) {
  if (justWrapped) { justWrapped = false; e.preventDefault(); e.stopPropagation(); return; }
  if (!activeTool) return;
  if (activeTool === 'highlight') {
    var hl = e.target.closest('.hl'); if (hl) { e.preventDefault(); e.stopPropagation(); unwrap(hl); }
    return;
  }
  // cross-out mode
  if (e.target.closest('.tool-btn') || e.target.closest('.tab-button') || e.target.closest('.btn') || e.target.closest('.sk') || e.target.closest('.tab-nav')) return;
  var st = e.target.closest('span.struck'); if (st) { e.preventDefault(); e.stopPropagation(); unwrap(st); return; }
  var lc = e.target.closest('.lq-c');
  if (lc) { e.preventDefault(); e.stopPropagation(); lc.classList.toggle('xstruck'); return; }
  var opt = e.target.closest('.choice');
  if (opt) { e.preventDefault(); e.stopPropagation(); opt.classList.toggle('struck'); return; }
  var zone = e.target.closest('.hl-zone'); if (zone) { e.preventDefault(); strikeWordAtClick(e); }
}, true);
function strikeWordAtClick(e) {
  var node, offset;
  if (document.caretRangeFromPoint) { var r = document.caretRangeFromPoint(e.clientX, e.clientY); if (!r) return false; node = r.startContainer; offset = r.startOffset; }
  else if (document.caretPositionFromPoint) { var p = document.caretPositionFromPoint(e.clientX, e.clientY); if (!p) return false; node = p.offsetNode; offset = p.offset; }
  else return false;
  if (node.nodeType !== 3 || !node.parentElement.closest('.hl-zone')) return false;
  var text = node.nodeValue, s = offset, t = offset;
  while (s > 0 && /\S/.test(text[s-1])) s--;
  while (t < text.length && /\S/.test(text[t])) t++;
  if (s === t) return false;
  var range = document.createRange(); range.setStart(node, s); range.setEnd(node, t);
  var span = document.createElement('span'); span.className = 'struck';
  try { range.surroundContents(span); } catch (err) { return false; }
  return true;
}
function unwrap(span) { var p = span.parentNode; while (span.firstChild) p.insertBefore(span.firstChild, span); p.removeChild(span); p.normalize(); }
function clearMarks() {
  if (!confirm('Clear all highlights and cross-outs?')) return;
  document.querySelectorAll('.hl').forEach(unwrap); document.querySelectorAll('span.struck').forEach(unwrap);
  document.querySelectorAll('.choice.struck').forEach(function(c){ c.classList.remove('struck'); });
  document.querySelectorAll('.lq-c.xstruck').forEach(function(c){ c.classList.remove('xstruck'); });
}

/* ════════════ Skill items: lift, place, pair, jump ════════════ */
function skSave(){ if (typeof rkgSave === 'function') rkgSave(); }
function skCap(s){ return s.charAt(0).toUpperCase() + s.slice(1); }
function skEsc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function skList(box, sel){ return Array.prototype.slice.call(box.querySelectorAll(sel)); }
/* data-fp keeps the first pick of an item; data-pick moves on with every later try. An empty data-fp means the first
   pick is not known (an item tried more than once before first picks were kept), so a later pick is not taken for it. */
function skFirst(box){ if (box.dataset.fp === undefined) box.dataset.fp = box.dataset.pick; }
function skKey(e, el){ if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } }
var OKM = ' <span class="vm vm-ok">&#10003;</span>', BADM = ' <span class="vm vm-bad">&#10007;</span>';

/* Game Plan demo: one piece, commas showing */
function demoTap(el){ var box = el.closest('.liftdemo'); var out = el.classList.toggle('out'); box.querySelector('.lift-left').classList.toggle('show', out); el.setAttribute('aria-pressed', out ? 'true' : 'false'); }

/* Tap the piece that lifts out */
function liftTap(el){
  var box = el.closest('.lift');
  if (box.dataset.done === '1') { box.dataset.peek = skList(box, '.lift-seg').indexOf(el); liftPaint(box); return; }
  box.dataset.pick = skList(box, '.lift-seg').indexOf(el); box.dataset.tries = (+box.dataset.tries || 0) + 1; skFirst(box);
  if (+box.dataset.pick === +box.dataset.extra) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  liftPaint(box); skTally(); skSave();
}
function liftPaint(box){
  var segs = skList(box, '.lift-seg'), left = box.querySelector('.lift-left'), fb = box.querySelector('.sk-fb'), pick = (box.dataset.done === '1' && box.dataset.peek !== undefined) ? box.dataset.peek : box.dataset.pick;
  segs.forEach(function(s){ s.classList.remove('out','bad'); });
  box.classList.toggle('done', box.dataset.done === '1');
  if (pick === undefined || pick === '') { left.classList.remove('show'); left.innerHTML = ''; fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ok = pick === +box.dataset.extra;
  var rest = skCap(segs.filter(function(s, k){ return k !== pick; }).map(function(s){ return s.dataset.t; }).join(' ')) + '.';
  segs[pick].classList.add(ok ? 'out' : 'bad');
  left.classList.add('show'); left.innerHTML = '<span class="lift-lab">What is left</span>' + skEsc(rest) + (ok ? OKM : BADM);
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why + ' With its marks: <em>' + box.dataset.full + '</em>'; }
  else { fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || 'What is left is not a complete sentence. Tap a different piece.'); }
}

/* Tap the gaps to place commas */
function placeOn(box){ return skList(box, '.gap.on').map(function(g){ return +g.dataset.k; }); }
function placeNeed(box){ return box.dataset.need ? box.dataset.need.split(',').map(Number) : []; }
function gapTap(b){ var box = b.closest('.place'); if (box.dataset.done === '1') return; b.classList.toggle('on'); box.dataset.checked = ''; placePaint(box); skSave(); }
function placeCheck(btn){
  var box = btn.closest('.place'); if (box.dataset.done === '1') return;
  var need = placeNeed(box), on = placeOn(box); box.dataset.tries = (+box.dataset.tries || 0) + 1; box.dataset.checked = '1';
  if (need.length === on.length && need.every(function(k){ return on.indexOf(k) >= 0; })) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  placePaint(box); skTally(); skSave();
}
function placeShow(btn){
  var box = btn.closest('.place'); if (box.dataset.done === '1') return; var need = placeNeed(box);
  skList(box, '.gap').forEach(function(g){ g.classList.toggle('on', need.indexOf(+g.dataset.k) >= 0); });
  box.dataset.done = '1'; box.dataset.first = '0'; box.dataset.shown = '1'; box.dataset.checked = '1';
  placePaint(box); skTally(); skSave();
}
function placePaint(box){
  var need = placeNeed(box), on = placeOn(box), fb = box.querySelector('.sk-fb'), done = box.dataset.done === '1', checked = box.dataset.checked === '1';
  box.classList.toggle('done', done);
  skList(box, '.gap').forEach(function(g){ g.classList.remove('good','bad'); if (checked && g.classList.contains('on')) g.classList.add(need.indexOf(+g.dataset.k) >= 0 ? 'good' : 'bad'); });
  box.querySelector('.place-count').textContent = done ? '' : (on.length + (on.length === 1 ? ' comma placed' : ' commas placed'));
  if (done) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>' + (box.dataset.shown === '1' ? 'Answer shown.' : 'Correct.') + '</strong> ' + box.dataset.why; return; }
  if (!checked) { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  var extra = on.filter(function(k){ return need.indexOf(k) < 0; }).length, miss = need.filter(function(k){ return on.indexOf(k) < 0; }).length, parts = [];
  if (extra) parts.push(extra + (extra === 1 ? ' comma does' : ' commas do') + ' not belong (shown in red)');
  if (miss) parts.push(miss + ' more ' + (miss === 1 ? 'is' : 'are') + ' needed');
  fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + skCap(parts.join(', and ')) + '. Lift out the piece you marked and read what is left.';
}

/* Pair or not a pair */
function pairPick(btn, v){ var box = btn.closest('.pairq'); if (box.dataset.done === '1') return; box.dataset.pick = v; skFirst(box); box.dataset.done = '1'; box.dataset.tries = '1'; box.dataset.first = ((v === 1) === (box.dataset.pair === '1')) ? '1' : '0'; pairPaint(box); skTally(); skSave(); }
function pairPaint(box){
  var done = box.dataset.done === '1', btns = skList(box, '.pair-btn'), left = box.querySelector('.lift-left'), fb = box.querySelector('.sk-fb');
  btns.forEach(function(b){ b.classList.remove('right','wrong'); b.disabled = done; }); box.classList.toggle('done', done);
  if (!done) { left.classList.remove('show'); left.innerHTML = ''; fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  var isPair = box.dataset.pair === '1', pick = +box.dataset.pick, ok = (pick === 1) === isPair;
  btns[isPair ? 0 : 1].classList.add('right'); if (!ok) btns[pick === 1 ? 0 : 1].classList.add('wrong');
  left.classList.add('show'); left.innerHTML = '<span class="lift-lab">What is left</span>' + box.dataset.left + (isPair ? OKM : BADM);
  fb.className = 'sk-fb ' + (ok ? 'fb-ok' : 'fb-bad'); fb.innerHTML = '<strong>' + (ok ? 'Correct.' : 'Not quite.') + '</strong> ' + (isPair ? 'A pair. ' : 'Not a pair. ') + box.dataset.why;
}

/* Jump the gap */
function jumpPick(btn){ var box = btn.closest('.jumpq'); if (box.dataset.done === '1') return; box.dataset.pick = skList(box, '.jump-opt').indexOf(btn); skFirst(box); box.dataset.done = '1'; box.dataset.tries = '1'; box.dataset.first = (+box.dataset.pick === +box.dataset.ans) ? '1' : '0'; jumpPaint(box); skTally(); skSave(); }
function jumpPaint(box){
  var done = box.dataset.done === '1', opts = skList(box, '.jump-opt'), fb = box.querySelector('.sk-fb');
  opts.forEach(function(b){ b.classList.remove('right','wrong'); b.disabled = done; }); box.classList.toggle('done', done);
  if (!done) { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  var ans = +box.dataset.ans, pick = +box.dataset.pick, ok = pick === ans;
  var read = function(i){ return box.dataset.tpl.replace('{x}', '<b>' + opts[i].innerHTML + '</b>'); };
  opts[ans].classList.add('right'); if (!ok) opts[pick].classList.add('wrong');
  fb.className = 'sk-fb ' + (ok ? 'fb-ok' : 'fb-bad');
  fb.innerHTML = ok ? '<strong>Correct.</strong> Jump the gap: <em>' + read(ans) + '</em>'
    : '<strong>Not quite.</strong> Jump the gap and read it: <em>' + read(pick) + '</em> The words on each side of the gap do not connect. The sentence needs <strong>' + opts[ans].innerHTML + '</strong>: <em>' + read(ans) + '</em>';
}
function skPaint(box){ if (box.classList.contains('lift')) liftPaint(box); else if (box.classList.contains('place')) placePaint(box); else if (box.classList.contains('pairq')) pairPaint(box); else if (box.classList.contains('jumpq')) jumpPaint(box); else if (box.classList.contains('exitq')) exitPaint(box); else if (box.classList.contains('lq')) lqPaint(box); }
function skClear(box){ ['pick','fp','tries','done','first','shown','checked'].forEach(function(k){ delete box.dataset[k]; }); skList(box, '.gap').forEach(function(g){ g.classList.remove('on'); }); skPaint(box); }
function skTally(){
  var all = skList(document, '#tab-skill .sk'); if (!all.length) return;
  var n = function(list, key){ return list.filter(function(b){ return b.dataset[key] === '1'; }).length; };
  document.getElementById('skScore').textContent = n(all, 'first') + ' of ' + all.length;
  document.getElementById('skDone').textContent = n(all, 'done') + ' of ' + all.length;
  skList(document, '.set-count').forEach(function(s){ var items = all.filter(function(b){ return b.id.charAt(2) === s.dataset.set; }); s.textContent = n(items, 'first') + ' of ' + items.length + ' correct on the first try'; });
}
function skReset(){ if (!confirm('Clear your Skill Practice answers and start those four sets again?')) return; skList(document, '#tab-skill .sk').forEach(skClear); skTally(); skSave(); }

/* ════════════ Exit Ticket ════════════ */
/* The first pick is the only pick: it is saved as the pick, the first pick, one try, and right or not (data-first). */
function exitPick(li){ var lq = li.closest('.exitq'); if (lq.dataset.done === '1') return; lq.dataset.pick = skList(lq, '.lq-c').indexOf(li); skFirst(lq); lq.dataset.done = '1'; lq.dataset.tries = '1'; lq.dataset.first = (+lq.dataset.pick === +lq.dataset.ans) ? '1' : '0'; exitPaint(lq); skSave(); }
function exitPaint(lq){
  var items = skList(lq, '.lq-c'), fb = lq.querySelector('.lq-fb'), done = lq.dataset.done === '1';
  items.forEach(function(x){ x.classList.remove('right','wrong'); }); lq.classList.toggle('locked', done);
  if (!done) { fb.className = 'lq-fb'; fb.innerHTML = ''; return; }
  var ans = +lq.dataset.ans, pick = +lq.dataset.pick; items[ans].classList.add('right'); if (pick !== ans) items[pick].classList.add('wrong');
  fb.className = 'lq-fb ' + (pick === ans ? 'ok' : 'bad'); fb.innerHTML = '<strong>' + (pick === ans ? 'Correct.' : 'Not quite.') + '</strong> ' + lq.dataset.why;
}
function saveRule(){ var s = document.getElementById('ruleStatus'); s.style.opacity = 1; clearTimeout(saveRule.t); saveRule.t = setTimeout(function(){ s.style.opacity = 0; }, 1200); skSave(); }
function copyRule(){
  var t = document.getElementById('ruleBox').value.trim(); if (!t) return;
  var done = function(){ var s = document.getElementById('ruleStatus'); s.textContent = 'copied ✓'; s.style.opacity = 1; setTimeout(function(){ s.style.opacity = 0; s.textContent = 'saved ✓'; }, 1400); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(done, done); else done();
}

/* ════════════ Next / Back navigation at the bottom of every tab ════════════ */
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
/* keep the sticky timer bar just below the sticky tab bar, whatever height the tab bar wraps to */
function fitBars(){ var t = document.querySelector('.tab-buttons'); if (t) document.documentElement.style.setProperty('--tabs-h', Math.round(t.getBoundingClientRect().height) + 'px'); }
window.addEventListener('resize', fitBars);
document.addEventListener('DOMContentLoaded', function(){ skTally(); addTabNav(); fitBars(); setTimeout(fitBars, 600); });
