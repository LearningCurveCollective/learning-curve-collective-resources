/* Apostrophes (Grammar 6): the possession tree explorer, walk-the-tree items (class treeq),
   and find-the-extra-apostrophe items (class wordq, on the spot item's buttons and saved state). */

/* Tree explorer: tap an owner word and its path lights up. Not scored, not saved. */
function ptPick(btn){
  var wrap = btn.closest('.pt-wrap'), leaf = +btn.dataset.leaf, one = leaf < 2, s = (leaf & 1) === 1;
  skList(wrap, '.pt-chip').forEach(function(c){ c.classList.toggle('on', c === btn); c.setAttribute('aria-pressed', c === btn ? 'true' : 'false'); });
  skList(wrap, '.pt-node').forEach(function(n){ var k = n.dataset.n; n.classList.toggle('on', k === 'root' || k === 'b' + (leaf >> 1) || k === 'l' + leaf); });
  wrap.querySelector('.pt-out').innerHTML = '<em>' + skEsc(btn.dataset.w) + '</em>: ' + (one ? 'one owner' : 'more than one owner') + ', and the word '
    + (s ? 'ends' : 'does not end') + ' in <em>s</em>. Add ' + (leaf === 3 ? 'the apostrophe alone' : '<strong>&rsquo;s</strong>') + ': <strong>' + btn.dataset.form + '</strong>.';
}

/* Walk the tree: question 1 (one owner or more than one), then question 2 (does the owner word end in s).
   data-ans is the path, 0 to 3: (question 1 answer) * 2 + (question 2 answer). data-pick holds the last finished walk.
   data-s1 holds a question 1 answer while question 2 is still open; it is not saved. */
function treeOpts(box, s){ return skList(box, '.tree-opt[data-s="' + s + '"]'); }
function treeHasPick(box){ return box.dataset.pick !== undefined && box.dataset.pick !== ''; }
function treeS1(box){
  if (box.dataset.s1 !== undefined) return +box.dataset.s1;
  if (treeHasPick(box) && (+box.dataset.pick >> 1) === (+box.dataset.ans >> 1)) return +box.dataset.ans >> 1;
  return null;
}
function treePick(btn){
  var box = btn.closest('.treeq'); if (box.dataset.done === '1') return;
  var v = +btn.dataset.v;
  if (btn.dataset.s === '1') { box.dataset.s1 = v; delete box.dataset.pick; treePaint(box); return; }
  var s1 = treeS1(box); if (s1 === null) return;
  box.dataset.pick = s1 * 2 + v; delete box.dataset.s1; box.dataset.tries = (+box.dataset.tries || 0) + 1; skFirst(box);
  if (+box.dataset.pick === +box.dataset.ans) { box.dataset.done = '1'; box.dataset.first = (+box.dataset.tries === 1) ? '1' : '0'; }
  treePaint(box); skTally(); skSave();
}
function treePaint(box){
  var done = box.dataset.done === '1', ans = +box.dataset.ans, a1 = ans >> 1, a2 = ans & 1;
  var o1 = treeOpts(box, 1), o2 = treeOpts(box, 2), fb = box.querySelector('.sk-fb'), s1 = treeS1(box);
  o1.concat(o2).forEach(function(b){ b.classList.remove('on','right','wrong'); b.disabled = done; });
  o2.forEach(function(b){ b.disabled = done || s1 === null; });
  box.querySelector('.tree-step2').classList.toggle('off', !done && s1 === null);
  box.classList.toggle('done', done);
  box.querySelector('.tree-slot').innerHTML = done ? box.dataset.word : '';
  if (done) {
    o1[a1].classList.add('right'); o2[a2].classList.add('right');
    fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why + ' Written out: <em>' + box.dataset.full + '</em>'; return;
  }
  if (box.dataset.s1 !== undefined) { o1[+box.dataset.s1].classList.add('on'); fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  if (!treeHasPick(box)) { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  var p1 = +box.dataset.pick >> 1, p2 = +box.dataset.pick & 1; fb.className = 'sk-fb fb-bad';
  if (p1 !== a1) { o1[p1].classList.add('wrong'); fb.innerHTML = '<strong>Not quite.</strong> Go back to question 1 and read the owner again: <em>' + box.dataset.own + '</em>. Is that one, or more than one?'; }
  else { o1[p1].classList.add('right'); o2[p2].classList.add('wrong'); fb.innerHTML = '<strong>Not quite.</strong> Question 1 is right. For question 2, look at the last letter of the owner word: <em>' + skEsc(box.dataset.owner) + '</em>.'; }
}

/* Find the extra apostrophe: the spot item with words for buttons. */
var _spotPaintWord = spotPaint;
spotPaint = function(box){
  if (!box.classList.contains('wordq')) return _spotPaintWord(box);
  var cs = skList(box, '.spot-c'), fb = box.querySelector('.sk-fb'), pick = box.dataset.pick, done = box.dataset.done === '1';
  cs.forEach(function(c){ c.classList.remove('gone','bad'); c.disabled = done; });
  box.classList.toggle('done', done);
  if (pick === undefined || pick === '') { fb.className = 'sk-fb'; fb.innerHTML = ''; return; }
  pick = +pick; var ok = pick === +box.dataset.ans;
  cs[pick].classList.add(ok ? 'gone' : 'bad');
  if (ok) { fb.className = 'sk-fb fb-ok'; fb.innerHTML = '<strong>Correct.</strong> ' + box.dataset.why + ' Corrected: <em>' + box.dataset.full + '</em>'; }
  else { fb.className = 'sk-fb fb-bad'; fb.innerHTML = '<strong>Not quite.</strong> ' + (cs[pick].dataset.note || 'That apostrophe has a job.') + ' Tap a different word.'; }
};

var _skPaintTree = skPaint;
skPaint = function(box){ if (box.classList.contains('treeq')) return treePaint(box); return _skPaintTree(box); };
var _skClearTree = skClear;
skClear = function(box){ delete box.dataset.s1; _skClearTree(box); };
document.addEventListener('DOMContentLoaded', function(){ skList(document, '.treeq').forEach(treePaint); });
