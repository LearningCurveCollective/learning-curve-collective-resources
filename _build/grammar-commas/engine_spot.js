/* Commas 3: find the comma that has no job (class spotq). Same saved state as the tap-to-lift item. */
function spotTap(b){
  var box = b.closest('.spotq'); if (box.dataset.done === '1') return;
  box.dataset.pick = skList(box, '.spot-c').indexOf(b); box.dataset.tries = (+box.dataset.tries || 0) + 1; skFirst(box);
  if (+box.dataset.pick === +box.dataset.ans) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  spotPaint(box); skTally(); skSave();
}
function spotPaint(box){
  var cs = skList(box, '.spot-c'), fb = box.querySelector('.sk-fb'), pick = box.dataset.pick, done = box.dataset.done === '1';
  cs.forEach(function(c){ c.classList.remove('gone','bad'); c.disabled = done; });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ok = pick === +box.dataset.ans;
  cs[pick].classList.add(ok ? 'gone' : 'bad');
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why + ' Without it: <em>' + box.dataset.full + '</em>'; }
  else { fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + (cs[pick].dataset.note || 'That comma has a job.') + ' Tap a different comma.'; }
}
var _skPaintBase = skPaint;
skPaint = function(box){ if (box.classList.contains('spotq')) return spotPaint(box); return _skPaintBase(box); };
