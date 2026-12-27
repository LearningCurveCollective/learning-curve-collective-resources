/* Algebra Foundations: the page engine, shared by every sheet in the series.
   It draws what the sheet's data (window.AF_DATA) asks for: the worked chains, the faded examples and Quick
   Checks with their blanks, the practice cards, Find the Mistake, the Exit Ticket, Results for your tutor
   and the printable worksheet.  The algebra itself lives in the model files (core.js, linear.js, signed.js, ...):
   the sheet's data names its model (linear when it names none), and the engine works through that model alone. */
(function () {
'use strict';
var AF = window.AF, D = window.AF_DATA, KIND = D.sheet.kind || 'linear', L = AF[KIND], G = AF[KIND + 'Gen'];

/* ---------- the words the engine prints (the same on every sheet) ---------- */
var TXT = {
    correct: 'Correct.',
    notQuite: 'Not quite. ',
    unreadable: 'Enter a number, such as 4, -2.5 or 7/3.',
    unreadableExpr: 'Enter an expression, such as 3x - 5.',
    unreadableBlank: 'Fill in each blank with a number or a term, such as 12, -7 or 3x.',
    pickConcl: 'Choose one of the three answers under the last line.',
    blanksOff: 'Check each marked blank against the move written above its line.',
    conclOff: 'The blanks are right. Look again at the answer you chose under the last line.',
    laterTry: 'Correct. This one is recorded as needing a second try.',
    startEq: 'Start with the equation.',
    startExpr: 'Start with the expression.',
    answer: 'Answer:',
    colorNote: 'The part in <b>color</b> is what was done to both sides.',
    showSteps: 'Show the steps', hideSteps: 'Hide the steps', showFull: 'Show the full steps',
    similar: 'Try a similar one', check: 'Check',
    none: 'No solution', all: 'All real numbers', one: 'One solution', or: 'or',
    conclAsk: 'What does the last line say about the equation?',
    fadedPrompt: 'Fill in each blank. Type a term with its sign, such as 4x or -12.',
    quickPrompt: 'Solve. Fill in the blank on each line.',
    echoNote: 'A dashed box repeats what you typed in an earlier blank.', echoLabel: 'Your entry from an earlier blank',
    taught: 'This skill is taught in ', notYet: ', which is not in the library yet.',
    findPrompt: 'Tap the first line that does not follow from the line above it.',
    findProblem: 'The problem',
    findHit: 'Correct. That is the first line that does not follow.',
    findEarly: 'Not quite. That line follows from the line above it. Look further down.',
    findLate: 'Not quite. That line follows from the line above it, but an earlier line is already off. Look further up.',
    findWhy: 'What went wrong in that line?',
    findWhyNo: 'Not quite. Compare the marked line with the move written above it.',
    findFix: 'Here is the solution with that line corrected.',
    setCount: function (a, n, r) { return a + ' of ' + n + ' answered, ' + r + ' right on the first try'; },
    moreTitle: 'More Practice',
    moreText: 'These problems are new each time, so you can keep practicing after the numbered ones.',
    moreBtn: 'Make 5 new problems',
    newBadge: 'new',
    exitBtn: 'Check my Exit Ticket',
    exitOpen: function (list) { return 'Answer each problem first. Still open: ' + list.join(', ') + '.'; },
    exitScore: function (s, n) { return 'You scored ' + s + ' out of ' + n + '.'; },
    exitPass: 'You are ready for the next sheet.',
    exitReview: 'These are the skills to review. Each one opens its tab.',
    exitAgain: 'Try a new Exit Ticket',
    exitAgainNote: 'After you review, a new Exit Ticket gives you ten new problems.',
    exitNext: 'Next in this series: ', exitLeads: 'This sheet leads into ',
    notInLib: ' (not in the library yet)',
    linkCopy: 'Copy the link to this tab', linkCopied: 'Link copied',
    wordOff: 'Check that your equation matches the story. The steps below show one way to write it.',
    wordSkill: 'Skill used:',
    L_printWord: 'Write an equation for each problem and solve it. Show each step.',
    L_printWordSol: 'Write an equation for each problem and solve it. Show each step. Some answers are "no solution" or "all real numbers".',
    L_prereq: 'Before You Start', L_learnPart: 'faded examples and Quick Check', L_practice: 'Skill Practice', L_find: 'Find the Mistake',
    L_exit: 'Exit Ticket', L_more: 'More Practice and new Exit Tickets',
    L_resExit: 'Exit Ticket', L_resSections: 'Right on the first try, by section', L_resSkills: 'By skill', L_resMistakes: 'Mistakes that came up',
    L_key: 'Answer Key', L_printOne: 'Solve each equation. Show each step.',
    L_printSol: 'Solve each equation. Show each step. Some answers are "no solution" or "all real numbers".',
    L_printKey: 'Add the answer key on its own page', L_printBtn: 'Print the worksheet', L_printNone: 'Choose at least one set to print.'
};
if (L.TXT) Object.keys(L.TXT).forEach(function (k) { TXT[k] = L.TXT[k]; });      /* a model may word a few lines its own way */

/* ---------- small helpers ---------- */
function $(sel, root) { return (root || document).querySelector(sel); }
function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function M(tex) { return '$' + tex + '$'; }
function make(html) { var d = document.createElement('div'); d.innerHTML = html; return d.firstElementChild; }
function pad2(n) { return (n < 10 ? '0' : '') + n; }

/* A formula keeps the mark that follows it.  A line can break between a typeset formula and a comma or a period,
   which would leave the mark alone at the start of the next line.  So each formula goes in one span with the mark
   after it, and with an opening parenthesis in front of it. */
function glue(root) {
    $all('mjx-container', root).forEach(function (m) {
        var box = m.parentNode;
        if (!box || box.className === 'af-nb') return;
        var after = m.nextSibling, before = m.previousSibling;
        var tail = after && after.nodeType === 3 ? /^[,.;:?!)]+/.exec(after.nodeValue) : null;
        var lead = before && before.nodeType === 3 ? /\($/.exec(before.nodeValue) : null;
        if (!tail && !lead) return;
        var s = document.createElement('span');
        s.className = 'af-nb';
        box.insertBefore(s, m);
        if (lead) { before.nodeValue = before.nodeValue.slice(0, -1); s.appendChild(document.createTextNode('(')); }
        s.appendChild(m);
        if (tail) { after.nodeValue = after.nodeValue.slice(tail[0].length); s.appendChild(document.createTextNode(tail[0])); }
    });
}
/* MathJax typesets a piece of the page when it is first shown, one piece at a time */
var mjQueue = window.AF_MJ || Promise.resolve();
function typeset(node) {
    mjQueue = mjQueue.then(function () {
        if (window.MathJax && MathJax.typesetPromise) return MathJax.typesetPromise([node]).then(function () { glue(node); });
    }).catch(function (e) { if (window.console) console.error(e); });
    return mjQueue;
}

/* ---------- what the student has done, kept in this browser ---------- */
var KEY = D.sheet.storage + ':v1', NAMEKEY = 'lcc:student-name';
function blankState() { return { a: {}, more: {}, exit: null }; }
function load() {
    try { var o = JSON.parse(localStorage.getItem(KEY)); if (o && o.a) { o.more = o.more || {}; return o; } } catch (e) {}
    return blankState();
}
var S = load();
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
/* the first try at a numbered question is the one that is kept */
function record(id, rec) { if (!S.a[id]) { S.a[id] = rec; save(); refreshCounts(); } }
function recordMore(skill, ok, key) {
    var m = S.more[skill] || (S.more[skill] = { n: 0, ok: 0, mk: {} });
    m.n++; if (ok) m.ok++; else { var k = key || 'unclassified'; m.mk[k] = (m.mk[k] || 0) + 1; }
    save();
}
var rng = AF.rng((Date.now() ^ Math.floor(Math.random() * 1e9)) >>> 0);

/* what a typed answer says: a model may read answers its own way (a sheet of whole numbers does not read an expression) */
function readTyped(text, v, prob) { return L.readAnswer ? L.readAnswer(text, prob) : AF.readLin(text, v); }
/* an answer that was graded is read as it was typed: a reader's note with a reading behind it (say, then) is for the first try */
function readGraded(text, v, prob) { var t = readTyped(text, v, prob); return t && t.say && t.then ? t.then : t; }
/* the problem in one line of text, where no prompt stands over it; a model may add what its prompt would have said */
function stemOf(prob) { return L.stemHtml ? L.stemHtml(prob) : M(L.stem(prob)); }
function startOf(prob) { return L.startLabel ? L.startLabel(prob) : (prob.kind === 'expr' ? TXT.startExpr : TXT.startEq); }

/* ---------- writing a chain ---------- */
function runTex(run, startIdx) {
    if (L.runTex) return L.runTex(run, startIdx);
    var t = L.piecesTex(run);
    if (startIdx > 0) t = (run[0].s < 0 ? '{}' : '{} + ') + t;      /* a run in the middle of a side keeps its sign in front */
    return t;
}
/* A soft piece (a parenthesis or a sign that only a negative number needs) is left out beside a blank or a copy
   of one, where it would give the sign away.  It belongs to the number next to it, or to the one it names. */
function softGone(ps, at, i) {
    var p = ps[i];
    return !!p.soft && !!at[p.own != null ? i + p.own : (p.tex === '(' ? i + 1 : i - 1)];
}
/* the pieces from a up to b: math in runs, with each blank in its place.  A fraction that holds a blank is
   drawn as a top over a bottom, so that the blank can sit on either one. */
function spanHtml(ps, at, a, b) {
    var out = '', run = [], start = a, i = a, j, mid, any, p;
    function flush() { if (run.length) { out += M(runTex(run, start)); run = []; } }
    while (i < b) {
        p = ps[i];
        if (at[i]) { flush(); out += at[i]; i++; continue; }
        if (softGone(ps, at, i)) { i++; continue; }
        if (p.fr === 'open') {
            for (j = i + 1, mid = -1, any = false; ps[j].fr !== 'close'; j++) { if (ps[j].fr === 'mid') mid = j; else if (at[j]) any = true; }
            if (any) {
                flush();
                out += '<span class="af-fr"><span class="af-fr-t">' + spanHtml(ps, at, i + 1, mid) + '</span><span class="af-fr-b">' + spanHtml(ps, at, mid + 1, j) + '</span></span>';
                i = j + 1; continue;
            }
        }
        if (!run.length) start = i;
        run.push(p); i++;
    }
    flush();
    return out;
}
function sideHtml(ps, blankAt) {
    var at = ps.map(function (p, i) { return blankAt ? blankAt(i) : null; });
    return spanHtml(ps, at, 0, ps.length) || M('0');
}
function rowHtml(row, cls, blankFn, first) {
    var c = cls ? ' ' + cls : '';
    function side(ps, name) { return sideHtml(ps, blankFn ? function (i) { return blankFn(name, i); } : null); }
    if (!row.R) return '<div class="ch-l' + c + '"></div><div class="ch-e' + c + '">' + (first || row.noEq ? '' : M('=')) + '</div><div class="ch-r' + c + '">' + side(row.L, 'L') + '</div>';
    return '<div class="ch-l' + c + '">' + side(row.L, 'L') + '</div><div class="ch-e' + c + '">' + M('=') + '</div><div class="ch-r' + c + '">' + side(row.R, 'R') + '</div>';
}
function conclHtml(prob, res, lead) {       /* lead: the sentence that gives the reason already stands under the first line */
    var c = res.concl, h = '';
    if (c.kind === 'one') {
        h += '<div class="ch-end"><strong>' + TXT.answer + '</strong> ' + M(L.answerTex(prob)) + '</div>';
        if (res.check) h += '<div class="ch-end">' + res.check.line + '</div>';
    } else if (c.kind === 'expr') {
        h += '<div class="ch-end"><strong>' + TXT.answer + '</strong> ' + M(L.answerTex(prob)) + '</div>';
    } else {
        if (!lead) h += '<div class="ch-end">' + c.line + '</div>';
        h += '<div class="ch-end"><strong>' + TXT.answer + '</strong> ' + (c.answer || (c.kind === 'none' ? TXT.none : TXT.all)) + '.</div>';
    }
    return h;
}
/* the full chain for a problem: every move labeled, the work line where there is one, then the answer */
function chainHtml(prob, opt) {
    opt = opt || {};
    var res = L.solve(prob), h = '<div class="af-chain">', colored = false, pk = picksOf(prob), lead = !!(pk && pk.first);
    h += '<div class="ch-lab">' + startOf(prob) + '</div>' + rowHtml(res.start, '', null, true);
    if (lead) h += '<div class="ch-end">' + res.concl.line + '</div>';          /* a move that is picked: the reason comes before the move */
    res.steps.forEach(function (st, i) {
        h += '<div class="ch-lab"><span class="ch-n">' + (i + 1) + '</span>' + st.move + (opt.mark ? opt.mark(st) : '') + '</div>';
        if (st.work) { h += rowHtml(st.work, 'ch-w'); if ((L.colorTypes || ['var', 'const', 'div', 'clear']).indexOf(st.type) !== -1) colored = true; }        /* a model may name its own moves that are shown in color */
        h += rowHtml(st.res, '');
    });
    h += conclHtml(prob, res, lead) + '</div>';
    if (colored) h += '<p class="af-colornote">' + TXT.colorNote + '</p>';
    return h;
}

/* ---------- tabs ---------- */
var SHOWN = {}, BUILD = {};
function tabNames() { return $all('.tab-buttons .tab-button').map(function (b) { return b.getAttribute('data-tab'); }); }
function switchTab(name, btn, opts) {
    var pane = document.getElementById('tab-' + name);
    if (!pane) return;
    $all('.tab-content').forEach(function (t) { t.classList.remove('active'); });
    $all('.tab-button').forEach(function (b) { b.classList.remove('active'); });
    pane.classList.add('active');
    btn = btn || $('.tab-button[data-tab="' + name + '"]');
    if (btn) btn.classList.add('active');
    if (!opts || !opts.keepHash) { try { history.replaceState(null, '', '#' + name); } catch (e) {} }
    if (!SHOWN[name]) {
        SHOWN[name] = true;
        var after = BUILD[name] ? BUILD[name](pane) : null;       /* a builder may hand back work to do once the math is set */
        typeset(pane);
        if (after) mjQueue = mjQueue.then(after);
    }
    if (name === 'results') renderResults();
    if (!opts || !opts.keepScroll) window.scrollTo(0, 0);
}
window.switchTab = switchTab;
window.goTab = function (name) { switchTab(name); };
function addTabNav() {
    var btns = $all('.tab-buttons .tab-button');
    var names = btns.map(function (b) { return b.getAttribute('data-tab'); });
    var labels = btns.map(function (b) { return b.textContent.trim(); });
    window.__tabNavGo = function (i) { switchTab(names[i], btns[i]); };
    names.forEach(function (name, i) {
        var pane = document.getElementById('tab-' + name);
        if (!pane || $('.tab-nav', pane)) return;
        var html = i > 0 ? '<button class="tab-nav-prev" onclick="__tabNavGo(' + (i - 1) + ')">&larr; ' + esc(labels[i - 1]) + '</button>' : '<span></span>';
        html += i < names.length - 1
            ? '<button class="tab-nav-next" onclick="__tabNavGo(' + (i + 1) + ')"><span class="tab-nav-k">Next</span>' + esc(labels[i + 1]) + ' &rarr;</button>'
            : '<button class="tab-nav-next" onclick="__tabNavGo(0)"><span class="tab-nav-k">Done</span>Back to ' + esc(labels[0]) + ' &rarr;</button>';
        pane.appendChild(make('<div class="tab-nav">' + html + '</div>'));
    });
}
function fromHash() {
    var h = (location.hash || '').replace(/^#/, ''), set = null, m = h.match(/^practice-(\w+)$/);
    if (m) { h = 'practice'; set = m[1]; }
    if (tabNames().indexOf(h) === -1) return false;
    if (set) startSet = set;
    switchTab(h, null, { keepHash: true });
    if (set && SHOWN.practice) showSet(set);
    return true;
}
function copyLink(btn) {
    var url = location.href.split('#')[0] + '#' + btn.getAttribute('data-link');
    function done() { btn.textContent = TXT.linkCopied; setTimeout(function () { btn.textContent = TXT.linkCopy; }, 1800); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, done);
    else { var t = document.createElement('textarea'); t.value = url; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (e) {} document.body.removeChild(t); done(); }
}

/* ---------- feedback ---------- */
function mistakeOf(key) { return D.mistakes[key] || D.mistakes.unclassified; }
function fb(node, cls, html) { node.className = 'af-fb ' + cls; node.innerHTML = html; typeset(node); }
function sheetNote(skillKey) {
    var sk = D.skills[skillKey];
    if (!sk || !sk.sheet) return '';
    return ' ' + TXT.taught + (sk.sheet.href ? '<a href="' + sk.sheet.href + '">' + esc(sk.sheet.title) + '</a>.' : esc(sk.sheet.title) + TXT.notYet);
}

/* ---------- a practice card: one problem, one answer, checked at once ---------- */
var uid = 0;
function picksOf(prob) { return L.picks ? L.picks(prob) : null; }
function cardHtml(q, badge, mode, opt) {
    var prob = q.kind === 'num' ? null : L.make(q.src), id = 'in' + (++uid);
    var expr = prob && prob.kind === 'expr', word = q.kind === 'word';
    var stem = q.kind === 'num' ? q.tex : L.stem(prob);
    var pk = prob ? picksOf(prob) : null;           /* a model may offer answers to pick, in place of a typed one */
    var h = '<div class="af-card" data-qid="' + (q.id || '') + '"><div class="af-qhead"><div class="af-num' + (q.fresh ? ' fresh' : '') + '">' + badge + '</div><div class="af-qbody">';
    var prompt = q.prompt || (prob && L.prompt ? L.prompt(prob, q) : '');       /* a model may say what a bare problem asks for */
    if (prompt) h += '<div class="af-prompt">' + prompt + '</div>';
    h += (word ? '<div class="af-story">' + q.story + '</div>' : '<div class="af-stem">' + M(stem) + '</div>') + '<div class="af-ans">';
    if (pk) pk.options.forEach(function (o) { h += '<button class="af-btn alt" data-act="' + o.key + '">' + o.label + '</button>'; });
    else if (word) h += '<label for="' + id + '">' + esc(q.label) + ':</label>';        /* a word problem asks for a quantity by name */
    else if (prob && !expr) h += '<label for="' + id + '">' + M(L.label ? L.label(prob) : prob.v + ' =') + '</label>';
    var wide = expr ? 150 : (prob && L.wide) || 0;      /* a model whose answers are formulas asks for a wider box */
    if (!pk) h += '<input class="af-in" id="' + id + '" type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Your answer"' + (wide ? ' style="width:' + wide + 'px"' : '') + '>';
    if (!pk && (!opt || !opt.noCheck)) h += '<button class="af-btn" data-act="check">' + TXT.check + '</button>';
    if (!pk && mode === 'sol') h += '<span class="af-or">' + TXT.or + '</span><button class="af-btn alt" data-act="none">' + TXT.none + '</button><button class="af-btn alt" data-act="all">' + TXT.all + '</button>';
    h += '</div><div class="af-fb"></div><div class="af-row" hidden><button class="af-btn quiet" data-act="steps">' + TXT.showSteps + '</button>';
    if (q.pat && (!opt || !opt.noSimilar)) h += '<button class="af-btn quiet" data-act="similar">' + TXT.similar + '</button>';
    h += '</div><div class="af-stepsbox" hidden></div></div></div></div>';
    return h;
}
function stepsHtml(q) {
    if (q.kind === 'word') {            /* the letter, the equation the story leads to, its chain, the answer in the story's words, the skill */
        var sk = D.skills[q.skill];
        return '<p>' + (q.let ? q.let + ' ' : '') + q.setup + '</p>' + chainHtml(L.make(q.src)) + '<p class="af-wordans">' + q.answer + '</p>'
            + '<p class="af-small">' + TXT.wordSkill + ' <button class="ch-tag" onclick="goTab(\'' + sk.tab + '\')">' + esc(sk.label) + '</button></p>';
    }
    if (q.kind === 'num') return q.steps.map(function (s) { return '<p>' + s + '</p>'; }).join('') + '<div class="ch-end"><strong>' + TXT.answer + '</strong> ' + M(AF.F.tex(AF.F(q.answer.n, q.answer.d))) + '</div>';
    return chainHtml(L.make(q.src));
}
function gradeCard(q, given) {
    if (q.kind === 'num') {
        var ans = AF.F(q.answer.n, q.answer.d), i;
        if (AF.numMatch(given.typed, ans)) return { ok: true, key: null };
        for (i = 0; i < q.wrongs.length; i++) if (AF.numMatch(given.typed, AF.F(q.wrongs[i].value.n, q.wrongs[i].value.d))) return { ok: false, key: q.wrongs[i].key };
        return { ok: false, key: null };
    }
    return L.grade(L.make(q.src), given);
}
/* reads what is in the card; gives { given } or { say } when the entry cannot be read */
function readCard(card, q, act) {
    if (act !== 'check') return { given: { kind: act } };              /* a button that is an answer: its name is the answer */
    var prob = q.kind === 'num' ? null : L.make(q.src), text = $('.af-in', card).value;
    var typed = readTyped(text, prob ? prob.v : 'x', prob);
    if (typed && typed.say) {                                           /* a model's reader may ask for the entry again, in its own words */
        if (typed.then && card.__said === q.src + '|' + text.trim()) typed = typed.then;  /* the same entry, checked again, is graded as it reads */
        else { card.__said = q.src + '|' + text.trim(); return { say: typed.say }; }
    }
    if (prob && prob.kind === 'expr') return typed ? { given: { kind: 'expr', typed: typed, text: text } } : { say: TXT.unreadableExpr };
    /* an opening question asks for a number; a model whose own answers are not numbers words that note apart (unreadableNum) */
    if (!typed || typed.hasVar) return { say: q.kind === 'num' && TXT.unreadableNum ? TXT.unreadableNum : TXT.unreadable };
    return { given: { kind: 'one', typed: typed, text: text } };
}
function showCardResult(card, q, given, r) {
    var inp = $('.af-in', card);
    if (inp) { if (given.text != null) inp.value = given.text; inp.disabled = true; }
    $all('.af-ans button', card).forEach(function (b) { b.disabled = true; if (b.getAttribute('data-act') === given.kind) b.classList.add('on'); });
    card.classList.add(r.ok ? 'done-ok' : 'done-no');
    if (inp && (given.kind === 'one' || given.kind === 'expr')) inp.classList.add(r.ok ? 'right' : 'off');
    fb($('.af-fb', card), r.ok ? 'ok' : 'no', r.ok ? TXT.correct : TXT.notQuite + (q.kind === 'word' && !r.key ? TXT.wordOff : mistakeOf(r.key).check) + sheetNote(q.skill));
    $('.af-row', card).hidden = false;
    if (!r.ok) toggleSteps(card, q, true);
}
function toggleSteps(card, q, open) {
    var box = $('.af-stepsbox', card), btn = $('[data-act="steps"]', card);
    if (open == null) open = box.hidden;
    if (open && !box.innerHTML) { box.innerHTML = stepsHtml(q); typeset(box); }
    box.hidden = !open;
    if (btn) btn.textContent = open ? TXT.hideSteps : TXT.showSteps;
}
function answerCard(card, q, act) {
    var rd = readCard(card, q, act);
    if (rd.say) { fb($('.af-fb', card), 'note', rd.say); return; }
    var r = gradeCard(q, rd.given);
    showCardResult(card, q, rd.given, r);
    if (q.fresh) recordMore(q.skill, r.ok, r.key);
    else if (q.id) record(q.id, { ok: r.ok, k: r.ok ? null : (r.key || 'unclassified'), s: q.skill, g: { kind: rd.given.kind, text: rd.given.text } });
}
function restoreCard(card, q) {
    var rec = S.a[q.id];
    if (!rec || !rec.g) return;
    var prob = q.kind === 'num' ? null : L.make(q.src);
    var given = { kind: rec.g.kind, text: rec.g.text };
    if (rec.g.text != null) given.typed = readGraded(rec.g.text, prob ? prob.v : 'x', prob);
    showCardResult(card, q, given, gradeCard(q, given));
}
/* a new problem like q.  It is not q's own problem over again, and not one of `seen` (the problems already on the list it joins) */
function freshFrom(q, seen) {
    function bare(t) { return String(t).replace(/\s+/g, ''); }
    var src, i;
    for (i = 0; i < 40; i++) {
        src = G.fresh(q.pat, rng);
        if (bare(src) !== bare(q.src) && !(seen && seen.indexOf(bare(src)) !== -1)) break;
    }
    if (seen) seen.push(bare(src));
    return { id: null, src: src, pat: q.pat, skill: q.skill, fresh: true };
}
/* one listener for every card in a list */
function wireCards(root, find, mode) {
    root.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button[data-act]') : null;
        if (!b) return;
        var card = b.closest('.af-card'); if (!card || !root.contains(card)) return;
        var q = find(card), act = b.getAttribute('data-act');
        if (!q) return;
        if (act === 'steps') toggleSteps(card, q);
        else if (act === 'similar') {
            var fq = freshFrom(q), n = make(cardHtml(fq, TXT.newBadge, mode));
            n.__q = fq; card.parentNode.insertBefore(n, card.nextSibling); typeset(n);
            b.disabled = true;
        } else answerCard(card, q, act);
    });
    root.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' || !e.target.classList || !e.target.classList.contains('af-in') || e.target.classList.contains('bl')) return;
        var card = e.target.closest('.af-card'); if (!card || !root.contains(card)) return;
        var btn = $('[data-act="check"]', card); if (btn && !btn.disabled) btn.click();
    });
}

/* ---------- Why It Matters: the later-course problem and the three questions ---------- */
BUILD.why = function (pane) {
    var box = $('#af-why-chain', pane), prob = L.make(D.why.src);
    box.innerHTML = chainHtml(prob, { mark: function (st) {
        var key = D.why.marks[st.type], sk = key && D.skills[key];
        return sk ? ' <button class="ch-tag" onclick="goTab(\'' + sk.tab + '\')">' + esc(sk.label) + '</button>' : '';
    } });
    var list = $('#af-prereq', pane);
    list.innerHTML = D.prereq.map(function (q, i) { return cardHtml(q, i + 1, 'one', { noSimilar: true }); }).join('');
    $all('.af-card', list).forEach(function (c, i) { c.__q = D.prereq[i]; restoreCard(c, D.prereq[i]); });
    wireCards(list, function (c) { return c.__q; }, 'one');
};

/* ---------- See It ---------- */
BUILD.see = function (pane) { if (AF.figure) AF.figure.mount($('#af-figure', pane), D.see, typeset); };

/* ---------- Learn: worked chains, faded examples, Quick Check ---------- */
/* a number from a blank that a later line carries down is shown as the student's own entry */
function echoBox(k) { return '<output class="af-echo" data-echo="' + k + '" aria-label="' + TXT.echoLabel + '"></output>'; }
function syncEchoes(box) {
    function entry(k) { var inp = $('.af-in.bl[data-k="' + k + '"]', box); return inp ? inp.value.replace(/^\s+|\s+$/g, '') : ''; }
    $all('.af-echo', box).forEach(function (e) {
        var t = entry(e.getAttribute('data-echo'));
        e.textContent = t.replace(/-/g, '\u2212');
        e.classList.toggle('has', !!t);
    });
    $all('.af-plus', box).forEach(function (e) {
        var t = entry(e.getAttribute('data-plus'));
        e.textContent = t && !/^[-+\u2212]/.test(t) ? '+' : '';
    });
}
/* In a line of terms, a blank or a copy that is not first on its side gets a plus sign in front once a term
   with no sign is typed in it.  The sign is not there before, so it gives nothing away. */
function plusMark(k) { return '<span class="af-plus" data-plus="' + k + '" aria-hidden="true"></span>'; }
function blankInput(k) { return '<input class="af-in bl" data-k="' + k + '" type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Missing term">'; }
function itemHtml(item, num) {
    var prob = L.make(item.src), res = L.solve(prob), where = {}, echo = {}, echoes = 0, h, body = '';
    var madeAt = {};
    item.blanks.forEach(function (b, k) {
        if (b === 'concl') return;
        where[b[0] + '|' + b[1] + '|' + b[2]] = k;
        var p = res.steps[b[0]].res[b[1]][b[2]];
        if (p && p.uid != null) { echo[p.uid] = k; madeAt[p.uid] = b[0]; }
    });
    /* A model whose blanks are the moves themselves (L.blankInWork) has a move typed where it is first written: in the
       line of work above the result of its own step, when the item shows that line.  The result then repeats it.
       A line of work further down repeats it too: the blank stays on the line where the term first appears. */
    var first = {};
    if (L.blankInWork && item.work) res.steps.forEach(function (st, i) {
        if (st.work) ['L', 'R'].forEach(function (side) {
            st.work[side].forEach(function (p, idx) { if (p.uid != null && echo[p.uid] != null && madeAt[p.uid] === i && first[p.uid] == null) first[p.uid] = i + '|' + side + '|' + idx; });
        });
    });
    /* what stands in a place of a line: a blank, a copy of an earlier blank, or nothing special (wi: the step of a line of work) */
    function places(row, i, wi) {
        return function (side, idx) {
            var k = i == null ? null : where[i + '|' + side + '|' + idx], p = row[side][idx], mid = p.s != null && idx > 0;
            if (wi != null && p.uid != null && first[p.uid] === wi + '|' + side + '|' + idx) return (mid ? plusMark(echo[p.uid]) : '') + blankInput(echo[p.uid]);
            if (k != null && first[p.uid] != null) k = null;                /* typed in the line of work above: repeated here */
            if (k != null) return (mid ? plusMark(k) : '') + blankInput(k);
            if (p.uid == null || echo[p.uid] == null) return null;
            echoes++;
            return (mid ? plusMark(echo[p.uid]) : '') + echoBox(echo[p.uid]);
        };
    }
    var pk = picksOf(prob), pick = '';
    if (item.blanks.indexOf('concl') !== -1) {
        pick = '<div class="af-concl"><p>' + (pk ? pk.ask : TXT.conclAsk) + '</p><div class="af-row" style="margin-top:0">';
        (pk ? pk.options : ['one', 'none', 'all'].map(function (kd) { return { key: kd, label: TXT[kd] }; })).forEach(function (o) {
            pick += '<button class="af-btn alt" data-concl="' + o.key + '">' + o.label + '</button>';
        });
        pick += '</div></div>';
    }
    var top = '<div class="ch-lab">' + startOf(prob) + '</div>' + rowHtml(res.start, '', null, true);
    res.steps.forEach(function (st, i) {
        body += '<div class="ch-lab"><span class="ch-n">' + (i + 1) + '</span>' + (item.mode === 'quick' ? st.goal : (st.fade || st.move)) + '</div>';
        if (item.work && st.work) body += rowHtml(st.work, 'ch-w', places(st.work, null, i));
        body += rowHtml(st.res, '', places(st.res, i));
    });
    h = '<div class="af-item" data-qid="' + item.id + '"><div class="af-qhead"><div class="af-num">' + num + '</div><div class="af-qbody">';
    var own = L.itemPrompt ? L.itemPrompt(prob, item) : '';         /* a model may say what an item asks for when it is not a plain problem to solve */
    h += '<div class="af-prompt">' + (own || (item.mode === 'quick' ? TXT.quickPrompt : TXT.fadedPrompt)) + (echoes ? ' ' + TXT.echoNote : '') + '</div>';
    /* the answers to pick stand under the chain, or between the problem and its lines when the pick comes first */
    h += '<div class="af-chain">' + (pk && pk.first ? top + pick + body : top + body) + '</div>' + (pk && pk.first ? '' : pick);
    h += '<div class="af-row"><button class="af-btn" data-act="check">' + TXT.check + '</button><button class="af-btn quiet" data-act="steps" hidden>' + TXT.showFull + '</button></div>';
    h += '<div class="af-fb"></div><div class="af-stepsbox" hidden></div></div></div></div>';
    return h;
}
function readItem(box, item) {
    var g = { v: [], concl: null };
    $all('.af-in.bl', box).forEach(function (inp) { g.v[+inp.getAttribute('data-k')] = inp.value; });
    var on = $('[data-concl].on', box); if (on) g.concl = on.getAttribute('data-concl');
    return g;
}
/* marks each blank; gives { ready, ok, key, say } */
function gradeItem(box, item, g) {
    var prob = L.make(item.src), ok = true, key = null, unread = false, blanksOk = true;
    item.blanks.forEach(function (b, k) {
        if (b === 'concl') return;
        var inp = $('.af-in.bl[data-k="' + k + '"]', box), typed = L.readBlank ? L.readBlank(g.v[k], prob) : readTyped(g.v[k], prob.v);
        inp.classList.remove('right', 'off');
        if (!typed) { unread = true; return; }
        var r = L.gradeBlank(prob, b[0], b[1], b[2], typed);
        inp.classList.add(r.ok ? 'right' : 'off');
        if (!r.ok) { ok = false; blanksOk = false; if (!key) key = r.key || 'unclassified'; }
    });
    if (unread) return { ready: false, say: TXT.unreadableBlank };
    if (item.blanks.indexOf('concl') !== -1) {
        if (!g.concl) return { ready: false, say: TXT.pickConcl };
        var r2 = L.grade(prob, { kind: g.concl });
        $all('[data-concl]', box).forEach(function (b) { b.classList.remove('hit', 'miss'); });
        if (!r2.ok) { ok = false; if (!key) key = r2.key || 'unclassified'; }
    }
    return { ready: true, ok: ok, key: key, blanksOk: blanksOk };
}
function checkItem(box, item, restoring) {
    var g = restoring ? S.a[item.id].g : readItem(box, item), fbNode = $('.af-fb', box);
    if (restoring) {
        g.v.forEach(function (v, k) { var inp = $('.af-in.bl[data-k="' + k + '"]', box); if (inp && v != null) inp.value = v; });
        if (g.concl) $all('[data-concl]', box).forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-concl') === g.concl); });
    }
    var r = gradeItem(box, item, g);
    if (!r.ready) { fb(fbNode, 'note', r.say); return; }
    var first = !S.a[item.id];
    if (!restoring) record(item.id, { ok: r.ok, k: r.ok ? null : r.key, s: item.skill, g: g });
    var firstOk = S.a[item.id].ok;
    box.classList.remove('done-ok', 'done-no');
    box.classList.add(firstOk ? 'done-ok' : 'done-no');
    if (r.ok) fb(fbNode, 'ok', (first || firstOk || restoring) ? TXT.correct : TXT.laterTry);
    else fb(fbNode, 'no', TXT.notQuite + (r.blanksOk ? TXT.conclOff + ' ' : '') + (r.key && r.key !== 'unclassified' ? mistakeOf(r.key).check : (r.blanksOk ? '' : TXT.blanksOff)));
    $('[data-act="steps"]', box).hidden = r.ok;
    if (r.ok) $all('.af-in.bl, [data-concl]', box).forEach(function (i) { i.disabled = true; });
    syncEchoes(box);
}
function wireItems(root, find) {
    root.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button') : null; if (!b) return;
        var box = b.closest('.af-item'); if (!box || !root.contains(box)) return;
        var item = find(box); if (!item) return;
        if (b.hasAttribute('data-concl')) { $all('[data-concl]', box).forEach(function (x) { x.classList.toggle('on', x === b); }); return; }
        var act = b.getAttribute('data-act');
        if (act === 'check') checkItem(box, item, false);
        if (act === 'steps') {
            var sb = $('.af-stepsbox', box);
            if (!sb.innerHTML) { sb.innerHTML = chainHtml(L.make(item.src)); typeset(sb); }
            sb.hidden = !sb.hidden;
        }
    });
    root.addEventListener('input', function (e) {
        var box = e.target.closest ? e.target.closest('.af-item') : null;
        if (box && root.contains(box)) syncEchoes(box);
    });
    root.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' || !e.target.classList || !e.target.classList.contains('bl')) return;
        var box = e.target.closest('.af-item'); if (box) $('[data-act="check"]', box).click();
    });
}
D.learn.forEach(function (ln) {
    BUILD[ln.tab] = function (pane) {
        $all('.af-worked', pane).forEach(function (w) { w.innerHTML = chainHtml(L.make(w.getAttribute('data-src'))); });
        var byId = {};
        [['faded', '#af-faded-' + ln.tab], ['quick', '#af-quick-' + ln.tab]].forEach(function (pair) {
            var list = $(pair[1], pane);
            list.innerHTML = ln[pair[0]].map(function (it, i) { byId[it.id] = it; return itemHtml(it, i + 1); }).join('');
        });
        $all('.af-item', pane).forEach(function (box) { var it = byId[box.getAttribute('data-qid')]; if (S.a[it.id]) checkItem(box, it, true); });
        wireItems(pane, function (box) { return byId[box.getAttribute('data-qid')]; });
    };
});

/* ---------- Skill Practice ---------- */
var startSet = null, setBuilt = {};
function setOf(key) { return D.sets.filter(function (s) { return s.key === key; })[0]; }
function setTally(set) {
    var a = 0, r = 0;
    set.items.forEach(function (q) { var rec = S.a[q.id]; if (rec) { a++; if (rec.ok) r++; } });
    return { a: a, r: r, n: set.items.length };
}
function refreshCounts() {
    D.sets.forEach(function (set) {
        var t = setTally(set), pill = $('.af-pill[data-set="' + set.key + '"] small'), line = $('#af-set-' + set.key + ' .af-setcount');
        if (pill) pill.textContent = t.a + '/' + t.n;
        if (line) line.textContent = TXT.setCount(t.a, t.n, t.r);
    });
    var wc = $('#af-word-count');
    if (wc && D.word) { var wt = setTally(D.word); wc.textContent = TXT.setCount(wt.a, wt.n, wt.r); }
}
function showSet(key) {
    var set = setOf(key); if (!set) return;
    var host = $('#af-sets');
    $all('.af-pill').forEach(function (p) { p.classList.toggle('on', p.getAttribute('data-set') === key); });
    $all('.af-setbox', host).forEach(function (b) { b.hidden = true; });
    var box = $('#af-set-' + key);
    if (!setBuilt[key]) {
        setBuilt[key] = true;
        var byId = {};
        var h = '<div class="af-sethead"><h3>' + esc(set.title) + '</h3><span class="af-small af-setcount"></span></div><div class="af-cards">';
        set.items.forEach(function (q, i) { byId[q.id] = q; h += cardHtml(q, i + 1, set.mode); });
        h += '</div><div class="af-more"><h3>' + TXT.moreTitle + '</h3><p>' + TXT.moreText + '</p><button class="af-btn" data-more="' + key + '">' + TXT.moreBtn + '</button><div class="af-morelist" style="margin-top:14px"></div></div>';
        box.innerHTML = h;
        $all('.af-card', box).forEach(function (c) { var q = byId[c.getAttribute('data-qid')]; c.__q = q; restoreCard(c, q); });
        wireCards(box, function (c) { return c.__q; }, set.mode);
        $('[data-more]', box).addEventListener('click', function () {
            var list = $('.af-morelist', box), pats = set.items.map(function (q) { return q; }), k;
            var seen = $all('.af-card', box).map(function (c) { return c.__q ? String(c.__q.src).replace(/\s+/g, '') : ''; });      /* what the set shows already */
            for (k = 0; k < 5; k++) {
                var q = freshFrom(pats[rng.int(0, pats.length - 1)], seen), n = make(cardHtml(q, TXT.newBadge, set.mode, { noSimilar: true }));
                n.__q = q; list.appendChild(n); typeset(n);
            }
        });
        typeset(box);
    }
    box.hidden = false;
    refreshCounts();
    try { history.replaceState(null, '', '#practice-' + key); } catch (e) {}
}
BUILD.practice = function (pane) {
    $('#af-pills', pane).addEventListener('click', function (e) { var p = e.target.closest ? e.target.closest('.af-pill') : null; if (p) showSet(p.getAttribute('data-set')); });
    showSet(startSet || D.sets[0].key);
};

/* ---------- Find the Mistake ---------- */
function findHtml(item, num) {
    var prob = L.make(item.src), res = L.solve(prob, { key: item.inj.key, at: item.inj.at });
    var h = '<div class="af-item" data-qid="' + item.id + '"><div class="af-qhead"><div class="af-num">' + num + '</div><div class="af-qbody">';
    h += '<div class="af-prompt">' + TXT.findPrompt + '</div><div class="af-find"><div class="fm-given"><span class="af-label gold">' + TXT.findProblem + '</span> ' + stemOf(prob) + '</div>';
    res.steps.forEach(function (st, i) {
        h += '<div class="fm-lab"><span class="ch-n">' + (i + 1) + '</span>' + (st.plain || st.move) + '</div>';
        h += '<button class="ch-tap" data-line="' + i + '"><span class="ch-l">' + (st.res.R ? sideHtml(st.res.L) : '') + '</span><span class="ch-e">' + M('=') + '</span><span class="ch-r">' + sideHtml(st.res.R || st.res.L) + '</span></button>';
    });
    if (res.concl.kind !== 'one' && res.concl.line) h += '<button class="ch-tap" data-line="concl"><span class="fm-say">' + res.concl.line + '</span></button>';
    h += '</div><div class="af-fb"></div><div class="fm-why" hidden><p class="af-prompt" style="margin-top:12px">' + TXT.findWhy + '</p><div class="af-choices">';
    item.choices.forEach(function (key) { h += '<button class="af-choice" data-why="' + key + '">' + D.mistakes[key].name + '</button>'; });
    h += '</div><div class="af-fb"></div></div><div class="af-stepsbox" hidden></div></div></div></div>';
    return h;
}
function findLine(item) {
    var res = L.solve(L.make(item.src), { key: item.inj.key, at: item.inj.at });
    return res.concl.wrong ? 'concl' : String(res.injectedAt);
}
function alignTaps(root) {            /* the equals signs of the tappable lines sit in one column */
    $all('.af-find', root).forEach(function (f) {
        var ls = $all('.ch-tap .ch-l', f), w = 0;
        ls.forEach(function (l) { l.style.minWidth = ''; w = Math.max(w, l.getBoundingClientRect().width); });
        ls.forEach(function (l) { l.style.minWidth = Math.ceil(w) + 'px'; });
    });
}
BUILD.find = function (pane) {
    var list = $('#af-find', pane), byId = {}, tries = {};
    list.innerHTML = D.find.map(function (it, i) { byId[it.id] = it; return findHtml(it, i + 1); }).join('');
    function finish(box, item, restoring) {
        $all('.ch-tap', box).forEach(function (t) { t.disabled = true; if (t.getAttribute('data-line') === findLine(item)) t.classList.add('hit'); });
        $all('.af-choice', box).forEach(function (c) { c.disabled = true; if (c.getAttribute('data-why') === item.inj.key) c.classList.add('hit'); });
        $('.fm-why', box).hidden = false;
        var fbs = $all('.af-fb', box);
        if (restoring) fb(fbs[0], 'ok', TXT.findHit);
        fb(fbs[1], 'ok', TXT.correct + ' ' + TXT.findFix);
        var sb = $('.af-stepsbox', box); sb.innerHTML = chainHtml(L.make(item.src)); sb.hidden = false; typeset(sb);
        box.classList.add(S.a[item.id] && S.a[item.id].ok ? 'done-ok' : 'done-no');
    }
    list.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button') : null; if (!b || b.disabled) return;
        var box = b.closest('.af-item'); if (!box) return;
        var item = byId[box.getAttribute('data-qid')], t = tries[item.id] || (tries[item.id] = { line: 0, why: 0 }), fbs = $all('.af-fb', box);
        if (b.classList.contains('ch-tap')) {
            var want = findLine(item), got = b.getAttribute('data-line');
            if (got === want) {
                b.classList.add('hit'); $all('.ch-tap', box).forEach(function (x) { x.disabled = true; });
                fb(fbs[0], 'ok', TXT.findHit); $('.fm-why', box).hidden = false;
            } else {
                t.line++; b.classList.add('miss'); b.disabled = true;
                var early = want === 'concl' || (got !== 'concl' && +got < +want);
                fb(fbs[0], 'no', early ? TXT.findEarly : TXT.findLate);
            }
        } else if (b.classList.contains('af-choice')) {
            if (b.getAttribute('data-why') === item.inj.key) {
                record(item.id, { ok: t.line === 0 && t.why === 0, k: null, s: item.skill, g: { line: t.line, why: t.why } });
                finish(box, item, false);
            } else { t.why++; b.classList.add('miss'); b.disabled = true; fb(fbs[1], 'no', TXT.findWhyNo); }
        }
    });
    $all('.af-item', list).forEach(function (box) { var it = byId[box.getAttribute('data-qid')]; if (S.a[it.id]) finish(box, it, true); });
    return function () { alignTaps(pane); };
};

/* ---------- Word Problems (optional) ---------- */
BUILD.word = function (pane) {
    var list = $('#af-word', pane);
    list.innerHTML = D.word.items.map(function (q, i) { return cardHtml(q, i + 1, D.word.mode, { noSimilar: true }); }).join('');
    $all('.af-card', list).forEach(function (c, i) { c.__q = D.word.items[i]; restoreCard(c, D.word.items[i]); });
    wireCards(list, function (c) { return c.__q; }, D.word.mode);
    refreshCounts();
};

/* ---------- Exit Ticket ---------- */
var exitItems = null;
function exitRender(pane, items, restoring) {
    var list = $('#af-exit', pane), out = $('#af-exit-out', pane);
    exitItems = items;
    list.innerHTML = items.map(function (q, i) { return cardHtml(q, i + 1, D.sheet.exitMode || 'sol', { noCheck: true, noSimilar: true }); }).join('');
    $all('.af-card', list).forEach(function (c, i) { c.__q = items[i]; });
    out.innerHTML = '<div class="af-row"><button class="af-btn" id="af-exit-go">' + TXT.exitBtn + '</button></div><div class="af-fb"></div>';
    if (restoring) exitScore(pane, true);
    typeset(list);
}
function exitGiven(card, q) {
    var on = $('.af-ans .af-btn.alt.on', card);
    if (on) return { given: { kind: on.getAttribute('data-act') } };
    if (!$('.af-in', card) || !$('.af-in', card).value.trim()) return { open: true };
    return readCard(card, q, 'check');
}
function exitScore(pane, restoring) {
    var cards = $all('#af-exit .af-card', pane), open = [], given = [], out = $('#af-exit-out', pane);
    cards.forEach(function (c, i) {
        var q = c.__q, g;
        if (restoring) { var rec = S.a[q.id]; g = { given: { kind: rec.g.kind, text: rec.g.text } }; if (rec.g.text != null) g.given.typed = readGraded(rec.g.text, L.make(q.src).v, L.make(q.src)); }
        else g = exitGiven(c, q);
        if (g.open || g.say) open.push(i + 1);
        if (!restoring) fb($('.af-fb', c), 'note', g.say || '');           /* an entry that cannot be read gets its note under its own card */
        given.push(g.given);
    });
    if (open.length) { fb($('.af-fb', out), 'note', TXT.exitOpen(open)); return; }
    var score = 0, missed = [];
    cards.forEach(function (c, i) {
        var q = c.__q, r = gradeCard(q, given[i]);
        showCardResult(c, q, given[i], r);
        if (r.ok) score++; else if (missed.indexOf(q.skill) === -1) missed.push(q.skill);
        if (q.fresh) { if (!restoring) recordMore(q.skill, r.ok, r.key); }
        else if (!restoring) record(q.id, { ok: r.ok, k: r.ok ? null : (r.key || 'unclassified'), s: q.skill, g: { kind: given[i].kind, text: given[i].text } });
    });
    if (!restoring) { S.exit = S.exit || { runs: 0 }; S.exit.runs++; S.exit.last = { score: score, of: cards.length }; if (!S.exit.first) S.exit.first = { score: score, of: cards.length }; save(); }
    var h = '<div class="af-score"><h3>' + TXT.exitScore(score, cards.length) + '</h3>';
    if (score >= D.sheet.exitBar) {
        h += '<p>' + TXT.exitPass + '</p>';
        if (D.sheet.next) h += '<p>' + TXT.exitNext + (D.sheet.next.href ? '<a href="' + D.sheet.next.href + '">' + esc(D.sheet.next.title) + '</a>.' : esc(D.sheet.next.title) + TXT.notInLib + '.') + '</p>';
        D.sheet.leads.forEach(function (ld) { h += '<p>' + TXT.exitLeads + '<a href="' + ld.href + '">' + esc(ld.title) + '</a>.</p>'; });
    } else {
        h += '<p>' + TXT.exitReview + '</p><div class="af-row" style="margin:0 0 12px">';
        var tabsShown = [];             /* two missed skills of one tab give one button for that tab */
        missed.forEach(function (key) {
            var sk = D.skills[key];
            if (tabsShown.indexOf(sk.tab) !== -1) return;
            tabsShown.push(sk.tab);
            h += '<button class="af-btn alt" onclick="goTab(\'' + sk.tab + '\')">' + esc(sk.label) + '</button>';
        });
        h += '</div><p>' + TXT.exitAgainNote + '</p>';
    }
    h += '<div class="af-row"><button class="af-btn' + (score >= D.sheet.exitBar ? ' quiet' : '') + '" id="af-exit-new">' + TXT.exitAgain + '</button></div></div>';
    out.innerHTML = h;
    typeset(out);
}
BUILD.exit = function (pane) {
    var done = D.exit.every(function (q) { return S.a[q.id]; });
    exitRender(pane, D.exit, done);
    pane.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button') : null; if (!b || b.disabled) return;
        if (b.id === 'af-exit-go') exitScore(pane, false);
        else if (b.id === 'af-exit-new') { exitRender(pane, D.exit.map(function (q) { return freshFrom(q); }), false); window.scrollTo(0, 0); }
        else if (b.classList.contains('alt') && b.closest('#af-exit')) {
            var card = b.closest('.af-card'), was = b.classList.contains('on');
            $all('.af-btn.alt', card).forEach(function (x) { x.classList.remove('on'); });
            if (!was) { b.classList.add('on'); if ($('.af-in', card)) $('.af-in', card).value = ''; }
        } else if (b.getAttribute('data-act') === 'steps') toggleSteps(b.closest('.af-card'), b.closest('.af-card').__q);
    });
    pane.addEventListener('input', function (e) {
        if (e.target.classList && e.target.classList.contains('af-in') && e.target.closest('#af-exit')) $all('.af-btn.alt', e.target.closest('.af-card')).forEach(function (x) { x.classList.remove('on'); });
    });
};

/* ---------- Results for your tutor ---------- */
function resultsData() {
    var sections = [], skills = {}, mk = {};
    function add(label, ids) {
        var a = 0, r = 0;
        ids.forEach(function (id) { var rec = S.a[id]; if (rec) { a++; if (rec.ok) r++; } });
        sections.push({ label: label, right: r, answered: a, total: ids.length });
    }
    add(TXT.L_prereq, D.prereq.map(function (q) { return q.id; }));
    D.learn.forEach(function (ln) { add(ln.label + ': ' + TXT.L_learnPart, ln.faded.concat(ln.quick).map(function (q) { return q.id; })); });
    D.sets.forEach(function (st) { add(TXT.L_practice + ': ' + st.title, st.items.map(function (q) { return q.id; })); });
    add(TXT.L_find, D.find.map(function (q) { return q.id; }));
    if (D.word) add(D.word.title, D.word.items.map(function (q) { return q.id; }));
    add(TXT.L_exit, D.exit.map(function (q) { return q.id; }));
    function sk(key) { return skills[key] || (skills[key] = { key: key, name: D.skills[key].name, id: D.skills[key].id, right: 0, answered: 0 }); }
    Object.keys(S.a).forEach(function (id) {
        var rec = S.a[id]; if (!D.skills[rec.s]) return;
        var s = sk(rec.s); s.answered++; if (rec.ok) s.right++;
        if (!rec.ok && rec.k) mk[rec.k] = (mk[rec.k] || 0) + 1;
    });
    var moreN = 0, moreOk = 0;
    Object.keys(S.more).forEach(function (key) {
        var m = S.more[key]; if (!D.skills[key]) return;
        var s = sk(key); s.answered += m.n; s.right += m.ok; moreN += m.n; moreOk += m.ok;
        Object.keys(m.mk).forEach(function (k) { mk[k] = (mk[k] || 0) + m.mk[k]; });
    });
    if (moreN) sections.push({ label: TXT.L_more, right: moreOk, answered: moreN, total: null });
    var order = Object.keys(D.skills);
    var skillList = Object.keys(skills).map(function (k) { return skills[k]; }).sort(function (a, b) { return order.indexOf(a.key) - order.indexOf(b.key); });
    var mistakes = Object.keys(mk).map(function (k) { return { key: k, id: mistakeOf(k).id, name: mistakeOf(k).name, n: mk[k] }; }).sort(function (a, b) { return b.n - a.n || (a.id < b.id ? -1 : 1); });
    return { sections: sections, skills: skillList, mistakes: mistakes, exit: S.exit };
}
function studentName() { try { return localStorage.getItem(NAMEKEY) || ''; } catch (e) { return ''; } }
function today() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
function resultsText() {
    var r = resultsData(), out = [D.sheet.title, 'Student: ' + (studentName() || '(no name entered)'), 'Date: ' + today(), ''];
    if (r.exit && r.exit.first) out.push('Exit Ticket, first try: ' + r.exit.first.score + ' out of ' + r.exit.first.of + (r.exit.runs > 1 ? '; latest of ' + r.exit.runs + ' tries: ' + r.exit.last.score + ' out of ' + r.exit.last.of : ''));
    else out.push('Exit Ticket: not taken yet');
    out.push('', 'Right on the first try, by section:');
    r.sections.forEach(function (s) { out.push('  ' + s.label + ': ' + s.right + ' of ' + s.answered + ' answered' + (s.total != null ? ' (' + s.total + ' in the section)' : '')); });
    out.push('', 'By skill:');
    if (!r.skills.length) out.push('  No answers yet.');
    r.skills.forEach(function (s) { out.push('  ' + s.name + ': ' + s.right + ' of ' + s.answered + ' right'); });
    out.push('', 'Mistakes that came up:');
    if (!r.mistakes.length) out.push('  None recorded.');
    r.mistakes.forEach(function (m) { out.push('  ' + m.n + ' x ' + m.name); });
    return out.join('\n');
}
function resultsTables() {
    var r = resultsData(), h = '';
    h += '<h3 class="af-h3">' + TXT.L_resExit + '</h3><p>' + (r.exit && r.exit.first
        ? 'First try: <strong>' + r.exit.first.score + ' out of ' + r.exit.first.of + '</strong>.' + (r.exit.runs > 1 ? ' Latest of ' + r.exit.runs + ' tries: <strong>' + r.exit.last.score + ' out of ' + r.exit.last.of + '</strong>.' : '')
        : 'Not taken yet.') + '</p>';
    h += '<h3 class="af-h3">' + TXT.L_resSections + '</h3><div class="af-tablewrap"><table class="af-table"><tr><th>Section</th><th>Right on the first try</th><th>Answered</th><th>In the section</th></tr>';
    r.sections.forEach(function (s) { h += '<tr><td>' + esc(s.label) + '</td><td class="n">' + s.right + '</td><td class="n">' + s.answered + '</td><td class="n">' + (s.total != null ? s.total : '') + '</td></tr>'; });
    h += '</table></div><h3 class="af-h3">' + TXT.L_resSkills + '</h3>';
    if (!r.skills.length) h += '<p>No answers yet.</p>';
    else {
        h += '<div class="af-tablewrap"><table class="af-table"><tr><th>Skill</th><th>Right</th><th>Answered</th><th>Skill tag</th></tr>';
        r.skills.forEach(function (s) { h += '<tr><td>' + esc(s.name) + '</td><td class="n">' + s.right + '</td><td class="n">' + s.answered + '</td><td><code>' + esc(s.id) + '</code></td></tr>'; });
        h += '</table></div>';
    }
    h += '<h3 class="af-h3">' + TXT.L_resMistakes + '</h3>';
    if (!r.mistakes.length) h += '<p>None recorded.</p>';
    else {
        h += '<div class="af-tablewrap"><table class="af-table"><tr><th>What happened</th><th>Times</th><th>Mistake tag</th></tr>';
        r.mistakes.forEach(function (m) { h += '<tr><td>' + esc(m.name) + (m.n > 1 ? ' <strong>(repeated)</strong>' : '') + '</td><td class="n">' + m.n + '</td><td><code>' + esc(m.id) + '</code></td></tr>'; });
        h += '</table></div>';
    }
    return h;
}
function renderResults() {
    var host = $('#af-results'); if (!host) return;
    if (!host.__wired) {
        host.__wired = true;
        host.innerHTML = '<div class="af-name"><label for="af-name">Your name</label><input class="af-in" id="af-name" type="text" autocomplete="name"></div><div id="af-res-body"></div>'
            + '<div class="af-row"><button class="af-btn" id="af-res-dl">Download the report</button><button class="af-btn alt" id="af-res-copy">Copy a summary</button><button class="af-btn alt" id="af-res-mail">Email a summary</button></div>'
            + '<div class="af-fb"></div><div class="af-row" style="margin-top:26px"><button class="af-btn quiet" id="af-res-clear">Clear my answers on this sheet</button></div>';
        $('#af-name', host).value = studentName();
        $('#af-name', host).addEventListener('input', function (e) { try { localStorage.setItem(NAMEKEY, e.target.value); } catch (err) {} });
        host.addEventListener('click', function (e) {
            var b = e.target.closest ? e.target.closest('button') : null; if (!b) return;
            var note = $('.af-fb', host);
            if (b.id === 'af-res-copy') {
                var text = resultsText();
                if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { fb(note, 'note', 'Summary copied.'); }, function () { fb(note, 'note', 'Copying is not available in this browser. Use Download the report.'); });
                else fb(note, 'note', 'Copying is not available in this browser. Use Download the report.');
            } else if (b.id === 'af-res-mail') {
                location.href = 'mailto:?subject=' + encodeURIComponent(D.sheet.title + ': results') + '&body=' + encodeURIComponent(resultsText());
            } else if (b.id === 'af-res-dl') {
                var doc = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>' + esc(D.sheet.title) + ': results</title><style>body{font-family:Arial,Helvetica,sans-serif;max-width:820px;margin:24px auto;padding:0 16px;color:#2D2D2D;line-height:1.5}h1{color:#21442B;font-size:22px}h3{color:#21442B;margin:22px 0 6px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:6px 9px;border-bottom:1px solid #DDD}th{background:#F3EFE6}code{font-size:12px}</style></head><body><h1>'
                    + esc(D.sheet.title) + '</h1><p>Student: ' + esc(studentName() || '(no name entered)') + '<br>Date: ' + today() + '</p>' + resultsTables() + '<p style="margin-top:24px;font-size:12px;color:#666">Learning Curve Collective, learningcurvecollective.com</p></body></html>';
                var a = document.createElement('a');
                a.href = URL.createObjectURL(new Blob([doc], { type: 'text/html' }));
                a.download = D.sheet.file.replace(/\.html$/, '') + '-results-' + today() + '.html';
                document.body.appendChild(a); a.click(); document.body.removeChild(a);
                fb(note, 'note', 'The report was saved to your downloads.');
            } else if (b.id === 'af-res-clear') {
                if (b.getAttribute('data-sure')) { try { localStorage.removeItem(KEY); } catch (err) {} location.reload(); }
                else { b.setAttribute('data-sure', '1'); b.textContent = 'Press again to clear every answer on this sheet'; }
            }
        });
    }
    $('#af-res-body', host).innerHTML = resultsTables();
}

/* ---------- the printable worksheet ---------- */
function printGroups() {
    var groups = D.sets.map(function (s) { return { key: s.key, title: TXT.L_practice + ': ' + s.title, items: s.items, mode: s.mode }; });
    if (D.word) groups.push({ key: 'word', title: D.word.title, items: D.word.items, mode: D.word.mode, word: true });
    groups.push({ key: 'exit', title: TXT.L_exit, items: D.exit, mode: D.sheet.exitMode || 'sol' });
    return groups;
}
function buildPrint(keys, withKey) {
    var host = $('#af-print'), h = '<div class="pr-head"><h1>' + esc(D.sheet.title) + '</h1><div>Name: ______________________ &nbsp; Date: ____________</div></div>';
    var chosen = printGroups().filter(function (g) { return keys.indexOf(g.key) !== -1; });
    chosen.forEach(function (g) {
        var say = g.word ? (g.mode === 'sol' ? TXT.L_printWordSol : TXT.L_printWord) : (g.mode === 'sol' ? TXT.L_printSol : TXT.L_printOne);
        h += '<div class="pr-set"><h2>' + esc(g.title) + '</h2><p>' + say + '</p><div class="pr-grid' + (g.word ? ' pr-wide' : '') + '">';
        g.items.forEach(function (q, i) { h += '<div class="pr-q"><b>' + (i + 1) + '.</b> ' + (g.word ? q.story : stemOf(L.make(q.src))) + '</div>'; });
        h += '</div></div>';
    });
    if (withKey) {
        h += '<div class="pr-key"><div class="pr-head"><h1>' + esc(D.sheet.title) + ': ' + TXT.L_key + '</h1><div></div></div>';
        chosen.forEach(function (g) {
            h += '<div class="pr-set"><h2>' + esc(g.title) + '</h2><div class="pr-grid' + (g.word ? ' pr-wide' : '') + '">';
            g.items.forEach(function (q, i) {
                var prob = L.make(q.src), c = L.solve(prob).concl;
                h += '<div class="pr-q"><b>' + (i + 1) + '.</b> ' + (g.word ? stemOf(prob) + '<br>' + TXT.answer + ' ' : '')       /* a word problem's key gives its equation too */
                    + (c.answer || (c.kind === 'none' ? TXT.none : c.kind === 'all' ? TXT.all : M(L.answerTex(prob)))) + '</div>';
            });
            h += '</div></div>';
        });
        h += '</div>';
    }
    h += '<p class="pr-foot">Learning Curve Collective, learningcurvecollective.com</p>';
    host.innerHTML = h;
    return typeset(host).then(function () { return host; });
}
BUILD.print = function (pane) {
    var host = $('#af-printopts', pane), h = '';
    printGroups().forEach(function (g, i) { h += '<label><input type="checkbox" data-pr="' + g.key + '"' + (i === 0 ? ' checked' : '') + '>' + esc(g.title) + ' (' + g.items.length + ' problems)</label>'; });
    h += '<label style="margin-top:12px"><input type="checkbox" id="af-pr-key" checked>' + TXT.L_printKey + '</label>';
    h += '<div class="af-row"><button class="af-btn" id="af-pr-go">' + TXT.L_printBtn + '</button></div><div class="af-fb"></div>';
    host.innerHTML = h;
    $('#af-pr-go', host).addEventListener('click', function () {
        var keys = $all('[data-pr]', host).filter(function (c) { return c.checked; }).map(function (c) { return c.getAttribute('data-pr'); });
        if (!keys.length) { fb($('.af-fb', host), 'note', TXT.L_printNone); return; }
        fb($('.af-fb', host), 'note', '');
        buildPrint(keys, $('#af-pr-key', host).checked).then(function () {
            document.body.classList.add('af-printing');
            window.print();
        });
    });
};
window.addEventListener('afterprint', function () { document.body.classList.remove('af-printing'); });

/* ---------- start ---------- */
function start() {
    document.addEventListener('click', function (e) { var b = e.target.closest ? e.target.closest('.af-linkbtn') : null; if (b) copyLink(b); });
    addTabNav();
    if (!fromHash()) switchTab(tabNames()[0], null, { keepHash: true, keepScroll: true });
    window.addEventListener('hashchange', fromHash);
    window.addEventListener('resize', function () { if (SHOWN.find) alignTaps(document); });
}
window.AFE = { state: function () { return S; }, seed: function (n) { rng = AF.rng(n); }, buildPrint: buildPrint, resultsText: resultsText, resultsData: resultsData, TXT: TXT, ready: function () { return mjQueue; } };
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
