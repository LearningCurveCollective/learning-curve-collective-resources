/* Verbs sheet: tap the subject of the boxed verb (class subjq). Same markup and saved state as the tap-to-lift item,
   so autosave, the results report and Reset work unchanged. After the item is done, tapping another piece shows why it is not the subject. */
var _liftPaintBase = liftPaint;
liftPaint = function(box){
  if (!box.classList.contains('subjq')) return _liftPaintBase(box);
  var segs = skList(box, '.lift-seg'), left = box.querySelector('.lift-left'), fb = box.querySelector('.sk-fb'), done = box.dataset.done === '1';
  var pick = (done && box.dataset.peek !== undefined) ? box.dataset.peek : box.dataset.pick;
  segs.forEach(function(s){ s.classList.remove('out','bad','subj'); });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { left.classList.remove('show'); left.innerHTML = ''; fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ans = +box.dataset.extra, ok = pick === ans;
  if (done) { segs[ans].classList.add('subj'); left.classList.add('show'); left.innerHTML = '<span class="lift-lab">Subject + verb</span>' + box.dataset.core + OKM; }
  else { left.classList.remove('show'); left.innerHTML = ''; }
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why; return; }
  segs[pick].classList.add('bad');
  fb.className = 'sk-fb fb-bad';
  fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || 'That piece is not the subject. Ask who or what does the action of the boxed verb.') + (done ? '' : ' Tap a different piece.');
};
