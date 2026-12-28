/* ════════════ SAT Reading series: a reason for every choice, and a mistake label on every wrong one ════════════ */
var MISS = /*MISS*/;
function readNote(el){ var lab = el.dataset.lab, note = el.dataset.note || ''; return (lab ? '<span class="mtag">' + lab + '</span> ' : '') + note; }

/* A question inside a lesson: feedback on every pick, and another try after a miss. Its state sits on the question and is
   saved with the Skill Practice items: data-pick the last pick, data-fp the first pick, data-first 1 when the first pick
   was the answer, data-tries, data-miss the choices that missed (their numbers, in the order tried), data-done once the
   answer is found. rlqPaint draws a question from that state. */
function readPick(li){
  var lq = li.closest('.rlq'); if (!lq || lq.dataset.done === '1') return;
  var i = skList(lq, '.lq-c').indexOf(li), ok = i === +lq.dataset.ans;
  lq.dataset.pick = i; lq.dataset.tries = (+lq.dataset.tries || 0) + 1;
  if (lq.dataset.fp === undefined) { lq.dataset.fp = i; lq.dataset.first = ok ? '1' : '0'; }
  if (ok) lq.dataset.done = '1'; else if ((lq.dataset.miss || '').indexOf(i) < 0) lq.dataset.miss = (lq.dataset.miss || '') + i;
  rlqPaint(lq); skSave();
}
function rlqPaint(lq){
  var items = skList(lq, '.lq-c'), fb = lq.querySelector('.lq-fb'), ans = +lq.dataset.ans, pick = lq.dataset.pick, done = lq.dataset.done === '1';
  sumPaint(lq);
  items.forEach(function(x){ x.classList.remove('right','wrong'); });
  (lq.dataset.miss || '').split('').forEach(function(d){ if (items[+d]) items[+d].classList.add('wrong'); });
  lq.classList.toggle('locked', done);
  if (done) { items[ans].classList.add('right'); fb.className = 'lq-fb ok rfb'; fb.innerHTML = '<strong>Correct.</strong> ' + (items[ans].dataset.note || ''); }
  else if (pick === undefined || pick === '' || !items[+pick]) { fb.className = 'lq-fb'; fb.innerHTML = ''; }
  else { fb.className = 'lq-fb bad rfb'; fb.innerHTML = '<strong>Not quite.</strong> ' + readNote(items[+pick]) + ' Try another choice.'; }
}
var _lqPaintRead = lqPaint;
lqPaint = function(lq){ if (lq.classList.contains('rlq')) return rlqPaint(lq); _lqPaintRead(lq); };
/* Say it in your own words first: the choices stay covered until the student asks for them. The sentence is not graded.
   It is kept on the question (data-typed, an empty string when nothing was typed) so that the choices are still showing
   when the student comes back. */
function sumShow(el){
  var lq = el.closest('.sumq'); if (lq.classList.contains('revealed')) return;
  lq.dataset.typed = lq.querySelector('.sum-in').value.trim(); sumPaint(lq); skSave();
}
function sumPaint(lq){
  if (!lq.classList.contains('sumq') || lq.dataset.typed === undefined || lq.classList.contains('revealed')) return;
  var inp = lq.querySelector('.sum-in'), w = lq.dataset.typed; lq.classList.add('revealed'); if (inp.value.trim() !== w) inp.value = w; inp.readOnly = true;
  lq.querySelector('.sum-note').innerHTML = w ? 'Your sentence: <strong>' + skEsc(w) + '</strong> Now pick the choice closest to it.'
    : 'No sentence typed this time. Pick the choice that fits the whole text, and try a sentence of your own on the next one.';
}
function sumKey(e, inp){ if (e.key === 'Enter') { e.preventDefault(); sumShow(inp); } }

/* Tap the sentence (class tapq). Same saved state as the other tap items: pick, tries, done, first. */
function tapSeg(el){
  var box = el.closest('.tapq'); if (box.dataset.done === '1') return;
  box.dataset.pick = skList(box, '.tap-seg').indexOf(el); box.dataset.tries = (+box.dataset.tries || 0) + 1; skFirst(box);
  if (+box.dataset.pick === +box.dataset.ans) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  tapPaint(box); skTally(); skSave();
}
function tapPaint(box){
  var segs = skList(box, '.tap-seg'), fb = box.querySelector('.sk-fb'), pick = box.dataset.pick, done = box.dataset.done === '1';
  segs.forEach(function(s){ s.classList.remove('found','bad'); if (done) s.removeAttribute('tabindex'); else s.setAttribute('tabindex', '0'); });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ok = pick === +box.dataset.ans;
  segs[pick].classList.add(ok ? 'found' : 'bad');
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why; }
  else { fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || '') + ' Tap a different ' + (box.dataset.unit || 'sentence') + '.'; }
}
var _skPaintRead = skPaint;
skPaint = function(box){ if (box.classList.contains('tapq')) return tapPaint(box); _skPaintRead(box); };

/* Exit Ticket: after a miss, show the label and the reason for the choice that was picked, then the reason for the answer. */
var _exitPaintRead = exitPaint;
exitPaint = function(lq){
  _exitPaintRead(lq);
  if (!lq.classList.contains('rexit') || lq.dataset.done !== '1') return;
  var items = skList(lq, '.lq-c'), ans = +lq.dataset.ans, pick = +lq.dataset.pick, fb = lq.querySelector('.lq-fb');
  fb.classList.add('rfb');
  if (pick !== ans) fb.innerHTML = '<strong>Not quite.</strong> ' + readNote(items[pick]) + ' <strong>The answer is ' + 'ABCD'.charAt(ans) + '.</strong> ' + lq.dataset.why;
};

/* Practice Section: once it is scored, show the reason for every choice and count how the wrong picks missed. */
function readPicked(n){ var sel = document.querySelector('input[name=q' + n + ']:checked'); return sel ? document.getElementById('c' + n + '_' + sel.value) : null; }
function readAfterSubmit(){
  var counts = {}, order = [];
  KEY.forEach(function(k, i){
    var each = document.getElementById('each' + k.n); if (each) each.classList.add('show');
    var c = readPicked(k.n); if (!c || !c.dataset.lab) return;
    var lab = c.dataset.lab; if (!counts[lab]) { counts[lab] = []; order.push(lab); } counts[lab].push(k.n);
    var cell = document.querySelector('#keyBody tr:nth-child(' + (i + 1) + ') td.bad'); if (cell) cell.innerHTML += ' <span class="mtag">' + lab + '</span>';
  });
  order.sort(function(a, b){ return counts[b].length - counts[a].length; });
  var box = document.getElementById('missRows'); if (!box) return;
  box.innerHTML = order.length ? order.map(function(lab){
      var qs = counts[lab];
      return '<div class="miss-row"><span class="miss-n">' + qs.length + '</span><span class="miss-b"><span class="mtag">' + lab + '</span> ' + (MISS[lab] || '') +
             ' <span class="miss-q">Question' + (qs.length > 1 ? 's' : '') + ' ' + qs.join(', ') + '</span></span></div>'; }).join('')
    : '<p class="miss-none">None of the choices you picked carries a label, so there is nothing to count here.</p>';
}
var _submitRead = submitAll;
submitAll = function(){ var was = submitted; _submitRead(); if (!was && submitted) readAfterSubmit(); };
var _resetRead = resetAll;
resetAll = function(){ _resetRead(); skList(document, '.q-each').forEach(function(e){ e.classList.remove('show'); }); var box = document.getElementById('missRows'); if (box) box.innerHTML = ''; };
