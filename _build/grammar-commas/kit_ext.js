/* Comma series: adds Skill Practice, the Exit Ticket and the takeaway to the results kit (autosave + report). */
(function(){
  function ext(){
    if (typeof RK_ADAPTER === 'undefined' || RK_ADAPTER.__commas) return; RK_ADAPTER.__commas = true;
    var snap0 = RK_ADAPTER.snapshot, rest0 = RK_ADAPTER.restore, col0 = RK_ADAPTER.collect;
    RK_ADAPTER.snapshot = function(){
      var s = snap0(); s.sk = {};
      skList(document, '.sk[id], .exitq[id]').forEach(function(b){
        var on = b.classList.contains('place') ? placeOn(b) : null;
        if (!b.dataset.tries && b.dataset.done !== '1' && !(on && on.length)) return;
        var o = { d: b.dataset.done || '', f: b.dataset.first === undefined ? '' : b.dataset.first, t: b.dataset.tries || '', p: b.dataset.pick === undefined ? '' : b.dataset.pick, sh: b.dataset.shown || '', c: b.dataset.checked || '' };
        if (on) o.on = on; s.sk[b.id] = o;
      });
      var r = document.getElementById('ruleBox'); s.rule = r ? r.value : '';
      return s;
    };
    RK_ADAPTER.restore = function(s){
      rest0(s);
      try { if (!s.submitted && s.ans && Object.keys(s.ans).length) { var tp = document.getElementById('tab-practice'); if (tp && !document.getElementById('restoredNote')) { var d = document.createElement('div'); d.id = 'restoredNote'; d.className = 'idea-box'; d.innerHTML = '<strong>Your earlier answers were restored.</strong> This browser saved the answers you picked last time. To start over, press <button class="btn btn-ghost" style="padding:2px 10px;font-size:13px;" onclick="rkgReset()">Start fresh</button>'; tp.insertBefore(d, tp.children[1] || null); } } } catch (e) {}
      Object.keys(s.sk || {}).forEach(function(id){
        var b = document.getElementById(id), o = s.sk[id]; if (!b) return;
        if (o.d) b.dataset.done = o.d; if (o.f !== '') b.dataset.first = o.f; if (o.t) b.dataset.tries = o.t; if (o.p !== '') b.dataset.pick = o.p; if (o.sh) b.dataset.shown = o.sh; if (o.c) b.dataset.checked = o.c;
        if (o.on) skList(b, '.gap').forEach(function(g){ g.classList.toggle('on', o.on.indexOf(+g.dataset.k) >= 0); });
        skPaint(b);
      });
      var r = document.getElementById('ruleBox'); if (r && s.rule) r.value = s.rule;
      skTally();
    };
    RK_ADAPTER.collect = function(){
      var c = col0(), items = [], att = 0, cor = 0;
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
      c.sections = [skill].concat(c.sections || []).concat([exit]);
      var r = document.getElementById('ruleBox'); if (r && r.value.trim()) c.takeaway = r.value.trim();
      return c;
    };
  }
  ext(); document.addEventListener('DOMContentLoaded', ext);
})();
