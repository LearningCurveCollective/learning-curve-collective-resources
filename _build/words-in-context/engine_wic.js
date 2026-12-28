/* ════════════ Words in Context: tap the clue, and your word before the choices ════════════ */
/* Tap the clue (class cluq). Same saved state as the other tap items: pick, tries, done, first. */
function clueTap(el){
  var box = el.closest('.cluq'); if (box.dataset.done === '1') return;
  box.dataset.pick = skList(box, '.clue-seg').indexOf(el); box.dataset.tries = (+box.dataset.tries || 0) + 1; skFirst(box);
  if (+box.dataset.pick === +box.dataset.ans) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  cluePaint(box); skTally(); skSave();
}
function cluePaint(box){
  var segs = skList(box, '.clue-seg'), fb = box.querySelector('.sk-fb'), pick = box.dataset.pick, done = box.dataset.done === '1';
  segs.forEach(function(s){ s.classList.remove('found','bad'); if (done) s.removeAttribute('tabindex'); else s.setAttribute('tabindex', '0'); });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ok = pick === +box.dataset.ans;
  segs[pick].classList.add(ok ? 'found' : 'bad');
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why + ' A plain word for the blank: <em>' + box.dataset.mine + '</em>.'; }
  else { fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || 'That part does not tell you what the blank means.') + ' Tap a different part.'; }
}

/* Your word, then theirs (class predq, on top of the quick-choice item). The typed word is never graded. */
function predInput(inp){ var box = inp.closest('.predq'); if (box.dataset.rev === '1') return; box.querySelector('.pred-go').disabled = !inp.value.trim(); skSave(); }
function predKey(e, inp){ if (e.key === 'Enter' && inp.value.trim()) { e.preventDefault(); predShow(inp); } }
function predShow(el){ var box = el.closest('.predq'); if (box.dataset.rev === '1') return; box.dataset.rev = '1'; predPaint(box); skSave(); var b = box.querySelector('.jump-opt'); if (b) b.focus({preventScroll: true}); }
function predPaint(box){
  var rev = box.dataset.rev === '1' || box.dataset.done === '1', inp = box.querySelector('.pred-in'), w = inp.value.trim(), note = box.querySelector('.pred-note');
  if (rev) box.dataset.rev = '1';
  box.classList.toggle('revealed', rev); inp.readOnly = rev; box.querySelector('.pred-go').disabled = rev || !w;
  if (!rev) { note.innerHTML = ''; return; }
  note.innerHTML = w ? 'Your word: <strong>' + skEsc(w) + '</strong>. Now pick the choice closest to it.'
                     : 'No word typed this time. Pick the choice that fits the clue, and try a word of your own on the next one.';
}
var _skPaintWic = skPaint;
skPaint = function(box){ if (box.classList.contains('cluq')) return cluePaint(box); _skPaintWic(box); if (box.classList.contains('predq')) predPaint(box); };
var _skClearWic = skClear;
skClear = function(box){ if (box.classList.contains('predq')) { delete box.dataset.rev; box.querySelector('.pred-in').value = ''; } _skClearWic(box); };
