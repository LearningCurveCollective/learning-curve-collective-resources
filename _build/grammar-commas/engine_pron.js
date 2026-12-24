/* Pronouns sheet: tap the noun that the boxed pronoun stands for (class nounq). Same markup and saved state as the tap-to-lift item,
   so autosave, the results report and Reset work unchanged. After the item is done, tapping another piece shows why it is not the noun. */
var _liftPaintPron = liftPaint;
liftPaint = function(box){
  if (!box.classList.contains('nounq')) return _liftPaintPron(box);
  var segs = skList(box, '.lift-seg'), left = box.querySelector('.lift-left'), fb = box.querySelector('.sk-fb'), done = box.dataset.done === '1';
  var pick = (done && box.dataset.peek !== undefined) ? box.dataset.peek : box.dataset.pick;
  segs.forEach(function(s){ s.classList.remove('out','bad','noun'); });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { left.classList.remove('show'); left.innerHTML = ''; fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ans = +box.dataset.extra, ok = pick === ans;
  if (done) { segs[ans].classList.add('noun'); left.classList.add('show'); left.innerHTML = '<span class="lift-lab">With the noun put back</span>' + box.dataset.core + OKM; }
  else { left.classList.remove('show'); left.innerHTML = ''; }
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why; return; }
  segs[pick].classList.add('bad');
  fb.className = 'sk-fb fb-bad';
  fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || 'That piece is not the noun. Ask who or what the boxed pronoun stands for.') + (done ? '' : ' Tap a different piece.');
};
