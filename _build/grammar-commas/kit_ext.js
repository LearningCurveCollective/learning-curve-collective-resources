/* Comma series: adds the lesson questions, Skill Practice, the Exit Ticket and the takeaway to the results kit (autosave + report).

   What a sheet saves (one entry in the browser's storage, under RK_CFG.key; README, "What a sheet saves"):
     s.ans[n]     Practice Section question n: the number of the choice picked, from 0.
     s.sk[id]     every other question, under the id of its element on the page: lq3 the third lesson question, tiG1 or skA1
                  a quick item, exit2 the second Exit Ticket question. d '1' once it is finished, t the number of tries,
                  f '1' when the first try was right, p the last pick and fp the first pick (numbers from 0, in page order),
                  on the commas placed, sh '1' when the answer was shown, c '1' when Check was pressed,
                  w the choices that missed and own the sentence typed first (lesson questions of the reading series).
     s.sv         2 from the version that saves the lesson questions. Entries saved before it stay readable. */
(function(){
  function ext(){
    if (typeof RK_ADAPTER === 'undefined' || RK_ADAPTER.__commas) return; RK_ADAPTER.__commas = true;
    var snap0 = RK_ADAPTER.snapshot, rest0 = RK_ADAPTER.restore, col0 = RK_ADAPTER.collect;
    RK_ADAPTER.snapshot = function(){
      var s = snap0(); s.sv = 2; s.sk = {};
      skList(document, '.sk[id], .lq[id]').forEach(function(b){
        var on = b.classList.contains('place') ? placeOn(b) : null, typed = b.classList.contains('sumq') ? b.dataset.typed : undefined;      /* the sentence typed first, on a reading question that asks for one */
        if (!b.dataset.tries && b.dataset.done !== '1' && !(on && on.length) && typed === undefined) return;
        var o = { d: b.dataset.done || '', f: b.dataset.first === undefined ? '' : b.dataset.first, t: b.dataset.tries || '', p: b.dataset.pick === undefined ? '' : b.dataset.pick, sh: b.dataset.shown || '', c: b.dataset.checked || '' };
        if (on) o.on = on;
        if (b.dataset.fp !== undefined && b.dataset.fp !== '') o.fp = b.dataset.fp; if (b.classList.contains('rlq') && b.dataset.miss) o.w = b.dataset.miss; if (typed !== undefined) o.own = typed;
        s.sk[b.id] = o;
      });
      var r = document.getElementById('ruleBox'); s.rule = r ? r.value : '';
      return s;
    };
    RK_ADAPTER.restore = function(s){
      rest0(s);
      try { if (!s.submitted && s.ans && Object.keys(s.ans).length) { var tp = document.getElementById('tab-practice'); if (tp && !document.getElementById('restoredNote')) { var d = document.createElement('div'); d.id = 'restoredNote'; d.className = 'idea-box'; d.innerHTML = '<strong>Your earlier answers were restored.</strong> This browser saved the answers you picked last time. To start over, press <button class="btn btn-ghost" style="padding:2px 10px;font-size:13px;" onclick="rkgReset()">Start fresh</button>'; tp.insertBefore(d, tp.children[1] || null); } } } catch (e) {}
      Object.keys(s.sk || {}).forEach(function(id){
        var b = document.getElementById(id), o = s.sk[id]; if (!b || !o || typeof o !== 'object') return;
        /* one record at a time: a record this sheet cannot read is left out, and the records after it still come back */
        try {
        var has = function(v){ return v !== undefined && v !== null && v !== ''; }, lq = b.classList.contains('lq'), nch = lq ? skList(b, '.lq-c').length : 0;
        var choice = function(v){ return !lq || (/^\d+$/.test(String(v)) && +v < nch); };      /* on a lesson or Exit Ticket question a pick is the number of a choice */
        if (has(o.p) && !choice(o.p)) return;
        if (o.d) b.dataset.done = o.d; if (o.f !== '') b.dataset.first = o.f; if (o.t) b.dataset.tries = o.t; if (o.p !== '') b.dataset.pick = o.p; if (o.sh) b.dataset.shown = o.sh; if (o.c) b.dataset.checked = o.c;
        if (has(o.fp) && choice(o.fp)) b.dataset.fp = o.fp;
        /* an answer saved before first picks were kept: the pick saved is the first pick when there was one try so far, when the item takes one pick only, or when the first try was right */
        else if (has(o.p) && (+o.t === 1 || (o.d === '1' && (b.classList.contains('exitq') || b.classList.contains('jumpq') || b.classList.contains('pairq') || o.f === '1')))) b.dataset.fp = o.p;
        /* tried more than once before first picks were kept: the first pick is not known, and a later pick must not be taken for it */
        else if (+o.t > 1) b.dataset.fp = '';
        if (b.classList.contains('exitq') && o.d === '1' && o.p !== '' && o.f === '') { b.dataset.first = (+o.p === +b.dataset.ans) ? '1' : '0'; b.dataset.tries = '1'; }
        if (o.w && b.classList.contains('rlq')) b.dataset.miss = o.w; if (o.own !== undefined && b.classList.contains('sumq')) b.dataset.typed = o.own;
        if (o.on && o.on.indexOf) skList(b, '.gap').forEach(function(g){ g.classList.toggle('on', o.on.indexOf(+g.dataset.k) >= 0); });
        skPaint(b);
        } catch (e) { try { skClear(b); } catch (e2) {} }
      });
      var r = document.getElementById('ruleBox'); if (r && s.rule) r.value = s.rule;
      skTally();
    };
    RK_ADAPTER.collect = function(){
      var c = col0(), items = [], att = 0, cor = 0;
      /* lesson questions: the first pick is the answer that counts */
      var litems = [], latt = 0, lcor = 0;
      skList(document, '.lq[id]').forEach(function(lq){
        if (lq.classList.contains('exitq')) return;
        var ch = skList(lq, '.lq-c').map(function(x){ return x.textContent.replace(/\s+/g, ' ').trim(); });
        var tried = +lq.dataset.tries > 0, ok = lq.dataset.first === '1', fp = lq.dataset.fp; if (tried) latt++; if (ok) lcor++;
        var q = skList(lq, '.txt, .lq-stem').map(function(e){ return e.textContent.replace(/\s+/g, ' ').trim(); }).join(' ');
        litems.push({ n: litems.length + 1, label: 'L' + lq.id.slice(2), tag: 'Lesson question', q: q, yours: tried && fp !== undefined && fp !== '' && ch[+fp] ? ch[+fp] : '', correct: ch[+lq.dataset.ans] || '', ok: ok, answered: tried, note: '' });
      });
      var lesson = { key: 'lesson', title: 'Lesson questions', total: litems.length, attempted: latt, correct: lcor, finished: latt === litems.length, time: 0, items: litems };
      Object.keys(SKQ).forEach(function(id, n){
        var b = document.getElementById(id), m = SKQ[id]; if (!b) return;
        var done = b.dataset.done === '1', first = b.dataset.first === '1'; if (done) att++; if (first) cor++;
        var yours = '';
        if (done) {
          if (b.classList.contains('pairq')) yours = b.dataset.pick === '1' ? 'A pair: it lifts out' : 'Not a pair: two separate jobs';
          else if (b.classList.contains('jumpq')) yours = skList(b, '.jump-opt')[+b.dataset.pick].textContent;
          else yours = first ? 'Correct on the first try' : (b.dataset.shown === '1' ? 'Asked to see the answer' : 'Needed more than one try (' + b.dataset.tries + ')');
        }
        items.push({ n: n + 1, label: id.slice(2), tag: m.kind, q: m.q, yours: yours, correct: m.correct, ok: first, answered: done, note: '' });
      });
      var skill = { key: 'skill', title: 'Skill Practice', total: items.length, attempted: att, correct: cor, finished: att === items.length, time: 0, items: items };
      var eitems = [], eatt = 0, ecor = 0;
      skList(document, '.exitq').forEach(function(lq, n){
        var ch = skList(lq, '.lq-c').map(function(x){ return x.textContent.replace(/\s+/g, ' ').trim(); });
        var done = lq.dataset.done === '1', ans = +lq.dataset.ans, pick = done ? +lq.dataset.pick : -1, ok = done && pick === ans; if (done) eatt++; if (ok) ecor++;
        var txt = lq.querySelector('.txt'); 
        eitems.push({ n: n + 1, label: 'E' + (n + 1), tag: 'Exit Ticket', q: txt ? txt.textContent.trim() : '', yours: done ? ch[pick] : '', correct: ch[ans], ok: ok, answered: done, note: lq.dataset.why || '' });
      });
      var exit = { key: 'exit', title: 'Exit Ticket', total: eitems.length, attempted: eatt, correct: ecor, finished: eatt === eitems.length, time: 0, items: eitems };
      /* the lesson questions go last: the three sections that were there before keep their places for anything that reads them by position */
      c.sections = [skill].concat(c.sections || []).concat([exit]).concat(litems.length ? [lesson] : []);
      var r = document.getElementById('ruleBox'); if (r && r.value.trim()) c.takeaway = r.value.trim();
      return c;
    };
  }
  ext(); document.addEventListener('DOMContentLoaded', ext);
})();
