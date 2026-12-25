/* SAT Reading series: adds the skill tag of each question and the mistake label of each wrong pick to the results for a tutor. */
(function(){
  function ext(){
    if (typeof RK_ADAPTER === 'undefined' || !RK_ADAPTER.__commas || RK_ADAPTER.__read) return; RK_ADAPTER.__read = true;
    var col0 = RK_ADAPTER.collect;
    RK_ADAPTER.collect = function(){
      var c = col0();
      (c.sections || []).forEach(function(sec){
        if (sec.key === 'practice') sec.items.forEach(function(it){
          var q = document.getElementById('q' + it.n); if (q) it.skill = q.dataset.skill || '';
          if (!it.answered || it.ok) return;
          var ch = readPicked(it.n); if (!ch || !ch.dataset.lab) return;
          var row = document.querySelector('#each' + it.n + ' .each-row[data-i="' + ch.querySelector('input').value + '"] .each-why');
          it.mistake = ch.dataset.m; it.yours = it.yours + ' [' + ch.dataset.lab + ']';
          it.note = '<b>The choice picked (' + ch.dataset.lab + '):</b> ' + (row ? row.innerHTML : '') + ' <b>The answer:</b> ' + it.note;
        });
        if (sec.key === 'exit') sec.items.forEach(function(it, i){
          var lq = skList(document, '.exitq')[i]; if (!lq) return; it.skill = lq.dataset.skill || '';
          if (!it.answered || it.ok) return;
          var li = skList(lq, '.lq-c')[+lq.dataset.pick]; if (!li || !li.dataset.lab) return;
          it.mistake = li.dataset.m; it.yours = it.yours + ' [' + li.dataset.lab + ']';
          it.note = '<b>The choice picked (' + li.dataset.lab + '):</b> ' + (li.dataset.note || '') + ' <b>The answer:</b> ' + it.note;
        });
        if (sec.key === 'skill') sec.items.forEach(function(it){ var b = document.getElementById('sk' + it.label); if (b) it.skill = b.dataset.skill || ''; });
      });
      return c;
    };
  }
  ext(); document.addEventListener('DOMContentLoaded', ext);
})();
