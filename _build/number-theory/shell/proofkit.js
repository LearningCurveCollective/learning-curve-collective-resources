
/* ───────── Proof kit (shared by the proof-series sheets): citation links and the marks switch ───────── */
/* ---- citation links (a.ref): hover, or tap on a phone, to read the cited result; the link itself opens it ---- */
var refPop = null, refShown = null, refShowT = 0, refHideT = 0, refPtr = '', refBack = null;
function refTarget(a) { return document.getElementById('ref-' + a.getAttribute('data-ref')); }
function refTitle(t) {
    var s = t.getAttribute('data-ref-title'); if (s) return s;
    var ft = t.querySelector('.fc-title'); if (!ft) return '';
    var c = ft.cloneNode(true); c.querySelectorAll('.status-pill').forEach(function(e){ e.remove(); });
    return c.textContent.replace(/\s+/g, ' ').trim();
}
function refFill(a) {
    var t = refTarget(a); if (!t) return false;
    if (!refPop) {
        refPop = document.createElement('div'); refPop.className = 'ref-pop'; refPop.id = 'ref-pop'; refPop.setAttribute('role', 'tooltip'); refPop.hidden = true;
        refPop.innerHTML = '<div class="rp-title"></div><div class="rp-body"></div><div class="rp-foot"></div>';
        document.body.appendChild(refPop);
        refPop.addEventListener('pointerenter', function(){ clearTimeout(refHideT); });
        refPop.addEventListener('pointerleave', function(e){ if (e.pointerType === 'mouse') refHideSoon(); });
    }
    var title = refTitle(t), ext = a.getAttribute('target') === '_blank';
    refPop.querySelector('.rp-title').textContent = title;
    var body = refPop.querySelector('.rp-body'); body.innerHTML = '';
    Array.prototype.forEach.call(t.childNodes, function(n){
        if (n.nodeType === 1 && (n.classList.contains('fc-title') || n.hasAttribute('data-ref-skip'))) return;
        body.appendChild(n.cloneNode(true));
    });
    body.querySelectorAll('[id]').forEach(function(e){ e.removeAttribute('id'); });
    body.querySelectorAll('.mk-bar').forEach(function(e){ e.remove(); });
    body.querySelectorAll('a.ref').forEach(function(l){ var sp = document.createElement('span'); while (l.firstChild) sp.appendChild(l.firstChild); l.parentNode.replaceChild(sp, l); });
    var foot = refPop.querySelector('.rp-foot'); foot.innerHTML = '';
    var go = document.createElement(ext ? 'a' : 'button'); go.className = 'rp-go';
    if (ext) { go.href = a.getAttribute('href'); go.target = '_blank'; go.rel = 'noopener'; go.textContent = 'Open Sheet ' + t.getAttribute('data-ref-sheet') + ' in a new tab'; }
    else { go.type = 'button'; go.textContent = 'Go to ' + (t.getAttribute('data-ref-go') || title.split(':')[0]); go.addEventListener('click', function(){ refGo(a); }); }
    foot.appendChild(go);
    return true;
}
function refPlace(a) {
    var r = a.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight, pw = refPop.offsetWidth, ph = refPop.offsetHeight;
    var left = Math.max(8, Math.min(r.left + r.width / 2 - pw / 2, vw - pw - 8)), top = r.bottom + 8;
    if (top + ph > vh - 8 && r.top - ph - 8 >= 8) top = r.top - ph - 8;       // no room below, and room above
    refPop.style.left = Math.round(left + window.pageXOffset) + 'px'; refPop.style.top = Math.round(top + window.pageYOffset) + 'px';
}
function refShow(a) {
    clearTimeout(refShowT); clearTimeout(refHideT);
    if (refShown === a) return;
    if (refShown) { refShown.classList.remove('on'); refShown.removeAttribute('aria-describedby'); refShown = null; }
    if (!refFill(a)) return;
    refShown = a; a.classList.add('on'); a.setAttribute('aria-describedby', 'ref-pop');
    refPop.hidden = false; kitFit(refPop); refPlace(a);
    if (refPop.textContent.indexOf('$') >= 0 && window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([refPop]).then(function(){ if (refShown === a) { kitFit(refPop); refPlace(a); } }, function(){});
}
function refHide() {
    clearTimeout(refShowT); clearTimeout(refHideT);
    if (refShown) { refShown.classList.remove('on'); refShown.removeAttribute('aria-describedby'); refShown = null; }
    if (refPop) refPop.hidden = true;
}
function refHideSoon() { clearTimeout(refHideT); refHideT = setTimeout(refHide, 220); }
function refTopGap() { var bar = document.querySelector('.tab-buttons'); return (bar && getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight : 0) + 14; }
function refScrollTo(el, center) {
    var r = el.getBoundingClientRect(), gap = refTopGap();
    window.scrollTo({ top: Math.max(0, r.top + window.pageYOffset - (center ? Math.max(gap, (window.innerHeight - r.height) / 2) : gap)) });
}
function refFlash(el) { el.classList.remove('ref-flash'); void el.offsetWidth; el.classList.add('ref-flash'); setTimeout(function(){ el.classList.remove('ref-flash'); }, 2400); }
function refGo(a) {
    var t = refTarget(a); if (!t || t.closest('.ref-store')) return;
    var cur = document.querySelector('.tab-content.active'), tab = t.closest('.tab-content');
    refBack = { tab: cur ? cur.id.slice(4) : '', y: window.pageYOffset, link: a };
    refHide();
    if (tab && tab !== cur) goTab(tab.id.slice(4));
    for (var p = t.parentElement; p && p !== tab; p = p.parentElement)
        if (p.classList.contains('example-body') && !p.classList.contains('open') && p.previousElementSibling) toggleExample(p.previousElementSibling);
    setTimeout(function(){ refScrollTo(t, false); refFlash(t); }, 30);
    refBackShow();
}
function refBackShow() {
    var b = document.getElementById('ref-back');
    if (!b) {
        b = document.createElement('div'); b.id = 'ref-back'; b.className = 'ref-back';
        b.innerHTML = '<button type="button" class="rb-go">&larr; Back to where you were</button><button type="button" class="rb-x" aria-label="Hide this button">&times;</button>';
        document.body.appendChild(b);
        b.querySelector('.rb-go').addEventListener('click', refReturn);
        b.querySelector('.rb-x').addEventListener('click', function(){ b.hidden = true; refBack = null; });
    }
    b.hidden = false;
}
function refReturn() {
    var b = document.getElementById('ref-back'), k = refBack; if (b) b.hidden = true; refBack = null; if (!k) return;
    var cur = document.querySelector('.tab-content.active');
    if (k.tab && (!cur || cur.id !== 'tab-' + k.tab)) goTab(k.tab);
    setTimeout(function(){
        if (k.link && k.link.getClientRects().length) { refScrollTo(k.link, true); refFlash(k.link); }
        else window.scrollTo({ top: k.y });
    }, 30);
}
function refLinkOf(e) { return e.target && e.target.closest ? e.target.closest('a.ref') : null; }
document.addEventListener('pointerdown', function(e){ refPtr = e.pointerType || ''; }, true);
document.addEventListener('pointerover', function(e){
    if (e.pointerType !== 'mouse') return;
    var a = refLinkOf(e); if (!a) return;
    clearTimeout(refHideT); clearTimeout(refShowT);
    refShowT = setTimeout(function(){ refShow(a); }, 140);
});
document.addEventListener('pointerout', function(e){
    if (e.pointerType !== 'mouse') return;
    var a = refLinkOf(e); if (!a || (e.relatedTarget && a.contains(e.relatedTarget))) return;
    clearTimeout(refShowT); refHideSoon();
});
document.addEventListener('focusin', function(e){ var a = refLinkOf(e), kb = false; if (!a) return; try { kb = a.matches(':focus-visible'); } catch (err) {} if (kb) refShow(a); });
document.addEventListener('focusout', function(e){ if (refLinkOf(e)) refHideSoon(); });
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && refShown) refHide(); });
document.addEventListener('click', function(e){
    var a = refLinkOf(e);
    if (!a) { if (refShown && !(refPop && refPop.contains(e.target))) refHide(); return; }
    var touch = e.detail !== 0 && (refPtr === 'touch' || refPtr === 'pen' || (!refPtr && window.matchMedia && window.matchMedia('(hover: none)').matches));
    if (touch) {
        e.preventDefault();
        if (refShown === a) { refHide(); return; }
        refShow(a);
        if (refShown === a) { var over = refPop.getBoundingClientRect().bottom - window.innerHeight + 10, room = a.getBoundingClientRect().top - refTopGap(); if (over > 0 && room > 0) window.scrollBy(0, Math.min(over, room)); }
        return;
    }   // on a touch screen a tap shows the statement; the pop-up has the way on
    if (a.getAttribute('target') === '_blank') { refHide(); return; }                             // an earlier sheet: the link opens it in a new tab
    e.preventDefault(); refGo(a);
});

/* ---- marks switch: the color and bold marks in worked steps, on or off (remembered in this browser for every sheet) ---- */
var MK_KEY = 'lcc-proof-marks';
function mkIsOn() { return !document.documentElement.classList.contains('mk-hide'); }
function mkPaint() {
    var on = mkIsOn();
    document.querySelectorAll('.mk-toggle').forEach(function(b){
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var l = b.querySelector('.mk-lab'); if (l) l.textContent = 'Color and bold: ' + (on ? 'on' : 'off');
    });
}
function mkSet(on, keep) {
    var y0 = keep ? keep.getBoundingClientRect().top : 0;
    document.documentElement.classList.toggle('mk-hide', !on);
    try { localStorage.setItem(MK_KEY, on ? 'on' : 'off'); } catch (e) {}
    mkPaint();
    if (keep) window.scrollBy(0, keep.getBoundingClientRect().top - y0);      // the button that was pressed stays where it is
}
try { if (localStorage.getItem(MK_KEY) === 'off') document.documentElement.classList.add('mk-hide'); } catch (e) {}
document.addEventListener('click', function(e){ var b = e.target && e.target.closest ? e.target.closest('.mk-toggle') : null; if (b) mkSet(!mkIsOn(), b); });
mkPaint();

/* ───────── a narrow screen: stacked chains and stacked Keys ───────── */
/* A formula cannot wrap, so on a phone held upright a formula can be wider than the place it has.
   Stacked chain: the kit made it one display formula. When its widest line is wider than the paragraph, the chain is
   drawn a little smaller so that it fits. It never goes below VC_MIN of the text size; a chain that would need less is
   left as it is, and the page test reports it.
   Stacked Key: when a name or a meaning holds a formula that is wider than its column, that one row is laid out with the
   name on a line of its own and the meaning under it (class kv-w), so both have the full width of the box. */
var VC_MIN = 0.8;
function vcFit(el) {
    var svg = el.querySelector('mjx-container svg'), room = el.clientWidth;
    if (!svg || !room || el._vcRoom === room) return;          // not drawn yet, inside a closed tab or drop-down, or already fitted to this width
    el._vcRoom = room;
    el.style.fontSize = '';
    var w = svg.getBoundingClientRect().width;
    if (w > room) { var k = Math.floor(1000 * room / w) / 1000; if (k >= VC_MIN) el.style.fontSize = (100 * k).toFixed(1) + '%'; }
}
function kvOver(cell) {
    if (cell.scrollWidth > cell.clientWidth + 1) return true;
    var right = cell.getBoundingClientRect().right + 1, ms = cell.querySelectorAll('mjx-container'), i;
    for (i = 0; i < ms.length; i++) if (ms[i].getBoundingClientRect().right > right) return true;
    return false;
}
function kvFit(dl) {
    if (!dl.clientWidth) return;                               // inside a closed tab or drop-down
    var was = Array.prototype.slice.call(dl.querySelectorAll('.kv-w')), wide = [], names = dl.children, i;
    was.forEach(function(e){ e.classList.remove('kv-w'); });   // measure every row in the two-column layout
    for (i = 0; i < names.length; i++) {
        var dt = names[i], dd = dt.nextElementSibling;
        if (dt.tagName !== 'DT' || !dd || dd.tagName !== 'DD' || dd.classList.contains('kv-n')) continue;
        if (kvOver(dt) || kvOver(dd)) wide.push(dt, dd);
    }
    wide.forEach(function(e){ e.classList.add('kv-w'); });
}
function kitFit(root) {
    (root || document).querySelectorAll('.vc').forEach(vcFit);
    (root || document).querySelectorAll('dl.kv').forEach(kvFit);
}
if (window.ResizeObserver) {
    /* the observer also reports a chain or a Key when its tab or drop-down opens, and when MathJax has drawn it */
    var kitSeen = new ResizeObserver(function(list){ requestAnimationFrame(function(){ list.forEach(function(e){ if (e.target.classList.contains('vc')) vcFit(e.target); else kvFit(e.target); }); }); });
    document.querySelectorAll('.vc, dl.kv').forEach(function(el){ kitSeen.observe(el); });
} else {
    window.addEventListener('resize', function(){ kitFit(); });
    document.addEventListener('click', function(){ setTimeout(kitFit, 80); });
}
/* once more when MathJax has drawn the page for the first time (it loads after this script) */
(function kitWait(n){
    if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(function(){ kitFit(); }, function(){});
    else if (n < 300) setTimeout(function(){ kitWait(n + 1); }, 100);
})(0);
