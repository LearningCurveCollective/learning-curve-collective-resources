/* Words in Context: saves the word a student typed before the choices appeared, and adds it to the tutor report. */
(function(){
  function ext(){
    if (typeof RK_ADAPTER === 'undefined' || !RK_ADAPTER.__commas || RK_ADAPTER.__wic) return; RK_ADAPTER.__wic = true;
    var snap0 = RK_ADAPTER.snapshot, rest0 = RK_ADAPTER.restore, col0 = RK_ADAPTER.collect;
    RK_ADAPTER.snapshot = function(){
      var s = snap0(); s.pred = {};
      skList(document, '.predq[id]').forEach(function(b){ var w = b.querySelector('.pred-in').value; if (w.trim() || b.dataset.rev === '1') s.pred[b.id] = { w: w, r: b.dataset.rev || '' }; });
      return s;
    };
    RK_ADAPTER.restore = function(s){
      Object.keys(s.pred || {}).forEach(function(id){ var b = document.getElementById(id), o = s.pred[id]; if (!b || !b.classList.contains('predq')) return; b.querySelector('.pred-in').value = o.w || ''; if (o.r) b.dataset.rev = o.r; });
      rest0(s);
      skList(document, '.predq').forEach(predPaint);
    };
    RK_ADAPTER.collect = function(){
      var c = col0();
      (c.sections || []).forEach(function(sec){
        if (sec.key !== 'skill') return;
        sec.items.forEach(function(it){
          var b = document.getElementById('sk' + it.label); if (!b || !b.classList.contains('predq') || !it.answered) return;
          var w = b.querySelector('.pred-in').value.trim();
          it.yours = it.yours + (w ? ' (own word: ' + w + ')' : ' (no word typed first)');
        });
      });
      return c;
    };
  }
  ext(); document.addEventListener('DOMContentLoaded', ext);
})();
