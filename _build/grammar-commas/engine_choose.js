/* Quick-choice items (Commas 2 and 3): the jump item's buttons and saved state, with a fixed explanation. */
var _jumpPaintBase = jumpPaint;
jumpPaint = function(box){
  if (!box.classList.contains('chooseq')) return _jumpPaintBase(box);
  var done = box.dataset.done === '1', opts = skList(box, '.jump-opt'), fb = box.querySelector('.sk-fb');
  opts.forEach(function(b){ b.classList.remove('right','wrong'); b.disabled = done; }); box.classList.toggle('done', done);
  if (!done) { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  var ans = +box.dataset.ans, pick = +box.dataset.pick, ok = pick === ans;
  opts[ans].classList.add('right'); if (!ok) opts[pick].classList.add('wrong');
  fb.className = 'sk-fb ' + (ok ? 'fb-ok' : 'fb-bad');
  fb.innerHTML = '<strong>' + (ok ? 'Correct.' : 'Not quite.') + '</strong> ' + (!ok && opts[pick].dataset.note ? opts[pick].dataset.note + ' ' : '') + box.dataset.why;
};
