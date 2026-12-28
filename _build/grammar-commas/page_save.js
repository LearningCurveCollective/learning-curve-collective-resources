/* lcc-save-all v1: SAT Grammar 1 and 2 save every answer (added by apply_page_save.py; README, "What a sheet saves").
   These two sheets have no builder, and before this script they saved only the Practice Section. This script changes
   nothing a student sees while working. It adds the other answers to what the results kit saves, in the same
   form the kit sheets (SAT Grammar 3 to 11, SAT Reading 3 to 9) use, puts them back when the sheet is opened again, and
   lists them in the results for a tutor.

     s.sk[id] = { d, f, t, p, sh, c, fp, own }     d '1' once answered, f '1' when the first try was right, t the number
                                                   of tries, p the last pick and fp the first pick (numbers from 0, in page order)
     lq7    the 7th lesson question on the page (the tag file's lesson-07)
     lqp2   the 2nd predict-first question (Grammar 1); own is the word the student typed before the choices showed
     lqf2   its first step (Same, So or Switch)
     tw3    the 3rd twins drill; no pick is kept, only the tries and whether the first pair was the right one
     sp5    the 5th sentence of the sentence-or-fragment sprint (Grammar 2; the tag file's drill-05); pick 0 Sentence, 1 Fragment
     spb5   the 5th item of the marks sprint (Grammar 2); no pick is kept
   s.sv = 2 marks an entry written by a sheet that saves every answer. */
(function(){
  if (window.__lccSaveAll) return; window.__lccSaveAll = 1;
  var list = function(root, sel){ return Array.prototype.slice.call(root.querySelectorAll(sel)); };
  var save = function(){ if (typeof rkgSave === 'function') rkgSave(); };
  /* a predict-first question holds its first step inside it, so a question's choices are the ones whose nearest question it is */
  var own = function(lq, sel){ return list(lq, sel || '.lq-c').filter(function(x){ return x.closest('.lq') === lq; }); };
  var kindOf = function(b){ return b.classList.contains('twin') ? 'tw' : !b.dataset.ans ? '' : b.classList.contains('predict') ? 'lqp' : b.classList.contains('fam-step') ? 'lqf' : 'lq'; };
  var quiet = false;      /* true while saved answers are being put back: nothing is counted as a new try */
  var REC = {};           /* sprint answers, which have no element of their own on the page */

  /* ids by order on the page, one count for each kind */
  function ids(){
    var n = {};
    list(document, '.lq').forEach(function(b){ var k = kindOf(b); if (!k || b.classList.contains('exitq')) return; n[k] = (n[k] || 0) + 1; if (!b.id) b.id = k + n[k]; });
  }
  ids();

  /* a lesson question: the sheet's own pickChoice draws it, then the pick is noted on the question */
  var pick0 = window.pickChoice;
  if (typeof pick0 === 'function') window.pickChoice = function(li){
    pick0.apply(this, arguments);
    var lq = li && li.closest ? li.closest('.lq') : null;
    if (quiet || !lq || !lq.id || !lq.dataset.ans) return;
    if (lq.classList.contains('predict') && !lq.classList.contains('revealed')) return;      /* its choices are still covered */
    var i = own(lq).indexOf(li); if (i < 0) return;
    lq.dataset.pick = i; lq.dataset.tries = (+lq.dataset.tries || 0) + 1; lq.dataset.done = '1';
    if (lq.dataset.fp === undefined) { lq.dataset.fp = i; lq.dataset.first = i === parseInt(lq.dataset.ans) ? '1' : '0'; }
    save();
  };
  /* predict first: the typed word is kept by the sheet in data-pred once the choices show */
  var reveal0 = window.revealChoices;
  if (typeof reveal0 === 'function') window.revealChoices = function(){ var r = reveal0.apply(this, arguments); if (!quiet) save(); return r; };
  /* twins: a try is counted each time the page judges a pair, which it does whenever two or more choices are crossed out */
  var twin0 = window.pickTwin;
  if (typeof twin0 === 'function') window.pickTwin = function(li){
    var d = li && li.closest ? li.closest('.twin') : null, was = !d || d.classList.contains('done');
    twin0.apply(this, arguments);
    if (quiet || was || !d.id || list(d, '.tstruck').length < 2) return;
    var ok = d.classList.contains('done');
    d.dataset.tries = (+d.dataset.tries || 0) + 1; if (d.dataset.first === undefined) d.dataset.first = ok ? '1' : '0'; if (ok) d.dataset.done = '1';
    save();
  };
  /* the two sprints (Grammar 2): each sentence keeps its first answer however many times the sprint is run */
  function wrapSprint(name){
    var f0 = window[name]; if (typeof f0 !== 'function') return;
    window[name] = function(a){
      var live = typeof sp === 'object' && sp && !sp.done && sp.i < sp.order.length;
      var k = live ? sp.order[sp.i] : -1, mode = live ? sp.mode : '', r0 = live ? sp.right : 0, n0 = live ? sp.times.length : 0;
      var r = f0.apply(this, arguments);
      if (!live || sp.times.length === n0) return r;      /* nothing was answered */
      var id = (mode === 'a' ? 'sp' : 'spb') + (k + 1), ok = sp.right > r0, o = REC[id] || (REC[id] = { d: '1', f: ok ? '1' : '0', t: '0', p: '', sh: '', c: '' });
      o.t = String(+o.t + 1);
      if (mode === 'a') { o.p = a ? '0' : '1'; if (o.fp === undefined) o.fp = o.p; }
      save(); return r;
    };
  }
  wrapSprint('spAnswerA'); wrapSprint('spAnswerB');

  function entry(b){
    var o = { d: b.dataset.done || '', f: b.dataset.first === undefined ? '' : b.dataset.first, t: b.dataset.tries || '', p: b.dataset.pick === undefined ? '' : b.dataset.pick, sh: '', c: '' };
    if (b.dataset.fp !== undefined) o.fp = b.dataset.fp;
    if (b.classList.contains('predict') && b.classList.contains('revealed')) o.own = b.dataset.pred || '';
    return o;
  }
  function put(b, o){
    var has = function(v){ return v !== undefined && v !== null && v !== ''; }, twin = b.classList.contains('twin'), nch = own(b).length;
    var choice = function(v){ return /^\d+$/.test(String(v)) && +v < nch; };      /* a pick is the number of a choice */
    if (!twin && has(o.p) && !choice(o.p)) return;      /* a record this sheet cannot read is left out */
    if (o.d) b.dataset.done = o.d; if (has(o.f)) b.dataset.first = o.f; if (o.t) b.dataset.tries = o.t;
    if (!twin && has(o.p)) b.dataset.pick = o.p; if (!twin && has(o.fp) && choice(o.fp)) b.dataset.fp = o.fp;
    if (twin) {
      if (o.d === '1' && !b.classList.contains('done') && b.dataset.twins) { var it = list(b, '.lq-c'), pr = b.dataset.twins.split(','); it.forEach(function(x){ x.classList.remove('tstruck'); }); pr.forEach(function(k){ if (it[+k]) pickTwin(it[+k]); }); }
      return;
    }
    if (b.classList.contains('predict') && o.own && !b.classList.contains('revealed')) {
      var inp = b.querySelector('.pred-row input'), btn = b.querySelector('.pred-row button');
      if (inp && btn) { inp.value = o.own; revealChoices(btn); }
    }
    if (o.p !== '' && o.p !== undefined) { var li = own(b)[+o.p]; if (li) pickChoice(li); }
  }
  /* one record at a time: a record that cannot be put back is cleared, and the ones after it still come back */
  function safe(b, o){ try { put(b, o); } catch (e) { ['pick', 'fp', 'tries', 'done', 'first'].forEach(function(k){ delete b.dataset[k]; }); } }
  var text = function(e){ return e.textContent.replace(/\s+/g, ' ').trim(); };
  var esc = function(t){ return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };

  function ext(){
    if (typeof RK_ADAPTER === 'undefined' || RK_ADAPTER.__saveAll) return; RK_ADAPTER.__saveAll = true;
    ids();
    var snap0 = RK_ADAPTER.snapshot, rest0 = RK_ADAPTER.restore, col0 = RK_ADAPTER.collect;
    RK_ADAPTER.snapshot = function(){
      var s = snap0(); s.sv = 2; s.sk = {};
      list(document, '.lq[id]').forEach(function(b){
        if (!kindOf(b) || b.classList.contains('exitq')) return;
        if (!b.dataset.tries && b.dataset.done !== '1' && !(b.classList.contains('predict') && b.classList.contains('revealed'))) return;
        s.sk[b.id] = entry(b);
      });
      Object.keys(REC).forEach(function(id){ s.sk[id] = REC[id]; });
      return s;
    };
    RK_ADAPTER.restore = function(s){
      rest0(s);
      var sk = (s && s.sk) || {}, later = [];
      quiet = true;
      try {
        Object.keys(sk).forEach(function(id){
          var b = document.getElementById(id), o = sk[id]; if (!o || typeof o !== 'object') return;
          if (!b) { if (/^spb?\d+$/.test(id)) REC[id] = o; return; }
          if (!kindOf(b)) return;
          if (b.classList.contains('predict')) later.push(id); else safe(b, o);      /* a predict-first question needs its first step back before its choices can show */
        });
        later.forEach(function(id){ safe(document.getElementById(id), sk[id]); });
      } catch (e) {}
      quiet = false;
    };
    RK_ADAPTER.collect = function(){
      var c = col0(), secs = [];
      var sec = function(key, title, items){ if (!items.length) return; var att = items.filter(function(i){ return i.answered; }).length; secs.push({ key: key, title: title, total: items.length, attempted: att, correct: items.filter(function(i){ return i.ok; }).length, finished: att === items.length, time: 0, items: items }); };
      var lesson = [], twins = [];
      list(document, '.lq[id]').forEach(function(b){
        var k = kindOf(b); if (!k || b.classList.contains('exitq')) return;
        var tried = +b.dataset.tries > 0, ok = b.dataset.first === '1';
        if (k === 'tw') {
          var it = list(b, '.lq-c').map(text), pr = (b.dataset.twins || '').split(',');
          twins.push({ n: twins.length + 1, label: 'T' + b.id.slice(2), tag: 'Twins', q: it.join(' / '), yours: !tried ? '' : ok ? 'Found the pair on the first try' : b.dataset.done === '1' ? 'Found the pair after ' + b.dataset.tries + ' tries' : 'Not found yet (' + b.dataset.tries + ' tries)', correct: pr.map(function(x){ return it[+x] || ''; }).join(' and '), ok: ok, answered: tried, note: '' });
          return;
        }
        var ch = own(b).map(text), fp = b.dataset.fp, q = own(b, '.txt, .lq-stem').map(text).join(' ');
        /* the word typed first is the student's own: the report prints a note as markup and reads dollar signs as math, so it is escaped and put in a span a math renderer skips */
        var typed = k === 'lqp' && b.dataset.pred ? '<b>The word typed first:</b> <span class="mathjax_ignore tex2jax_ignore">' + esc(b.dataset.pred) + '</span>' : '';
        lesson.push({ n: lesson.length + 1, label: (k === 'lq' ? 'L' : k === 'lqp' ? 'P' : 'S') + b.id.slice(k.length), tag: k === 'lq' ? 'Lesson question' : k === 'lqp' ? 'Predict first' : 'Same, So or Switch', q: q, yours: tried && fp !== undefined && ch[+fp] ? ch[+fp] : '', correct: ch[parseInt(b.dataset.ans)] || '', ok: ok, answered: tried, note: typed });
        if (typed) lesson[lesson.length - 1].own = b.dataset.pred;
      });
      sec('lesson', 'Lesson questions', lesson); sec('twins', 'Twins drills', twins);
      var strip = function(h){ var d = document.createElement('div'); d.innerHTML = h || ''; return text(d); };
      var sprint = function(arr, prefix, key, title, row){
        if (!arr || !arr.length) return;
        sec(key, title, arr.map(function(it, i){ var o = REC[prefix + (i + 1)]; return row(it, i, o); }));
      };
      sprint(typeof SPA !== 'undefined' ? SPA : null, 'sp', 'sprint', 'Sentence or fragment sprint', function(it, i, o){
        var names = ['Sentence', 'Fragment'];
        return { n: i + 1, label: 'Sp' + (i + 1), tag: 'Sentence or fragment', q: strip(it[0]), yours: o && o.fp !== undefined ? names[+o.fp] || '' : '', correct: it[1] ? names[0] : names[1], ok: !!o && o.f === '1', answered: !!o, note: strip(it[2]) };
      });
      sprint(typeof SPB !== 'undefined' ? SPB : null, 'spb', 'sprintb', 'Marks sprint', function(it, i, o){
        return { n: i + 1, label: 'M' + (i + 1), tag: 'Posts and marks', q: strip(String(it[0]).replace('___', '_____')), yours: !o ? '' : o.f === '1' ? 'Right on the first try' : 'Missed on the first try', correct: (it[3] || []).join('  '), ok: !!o && o.f === '1', answered: !!o, note: strip(it[4]) };
      });
      c.sections = (c.sections || []).concat(secs);      /* the Practice Section keeps its place as the first section */
      return c;
    };
  }
  ext(); document.addEventListener('DOMContentLoaded', ext);
})();
