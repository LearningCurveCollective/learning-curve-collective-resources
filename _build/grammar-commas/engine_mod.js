/* Modifiers sheet: tap one piece of a sentence (class modq): the noun an opening phrase describes, or the list item that breaks
   the pattern. Same markup and saved state as the tap-to-lift item, so autosave, the results report and Reset work unchanged.
   The line under the sentence takes its label from data-lab. After the item is done, tapping another piece shows its note. */
var _liftPaintMod = liftPaint;
liftPaint = function(box){
  if (!box.classList.contains('modq')) return _liftPaintMod(box);
  var segs = skList(box, '.lift-seg'), left = box.querySelector('.lift-left'), fb = box.querySelector('.sk-fb'), done = box.dataset.done === '1';
  var pick = (done && box.dataset.peek !== undefined) ? box.dataset.peek : box.dataset.pick;
  segs.forEach(function(s){ s.classList.remove('out','bad','hit'); });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { left.classList.remove('show'); left.innerHTML = ''; fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ans = +box.dataset.extra, ok = pick === ans;
  if (done) { segs[ans].classList.add('hit'); left.classList.add('show'); left.innerHTML = '<span class="lift-lab">' + skEsc(box.dataset.lab) + '</span>' + box.dataset.core + OKM; }
  else { left.classList.remove('show'); left.innerHTML = ''; }
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why; return; }
  segs[pick].classList.add('bad');
  fb.className = 'sk-fb fb-bad';
  fb.innerHTML = '<strong>Not quite.</strong> ' + (segs[pick].dataset.miss || box.dataset.ask) + (done ? '' : ' Tap a different piece.');
};
