/* app.js: the page code for the figures and practice sets of Intro to CS 1. The rules are in model.js. */
function $(id) { return document.getElementById(id); }
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
/* a row of choice chips: items is a list of [value, label] */
function chipRow(boxId, items, current, fn) {
    var box = $(boxId); if (!box) return; box.innerHTML = '';
    items.forEach(function (it) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'fc-chip' + (it[0] === current ? ' on' : '');
        b.textContent = it[1]; b.setAttribute('data-v', it[0]);
        b.onclick = function () { fn(it[0]); };
        box.appendChild(b);
    });
}

/* ───────── Lesson 1: find the three jobs ───────── */
var DEVICES = [
    { key: 'laptop', name: 'Laptop', cards: [
        ['Processing', 'A processor with several cores, and a graphics processor.'],
        ['Memory', 'RAM, often 8 to 32 GB.'],
        ['Storage', 'An SSD, often 256 GB to 2 TB.'],
        ['Input', 'Keyboard, trackpad, camera, microphone.'],
        ['Output', 'Display, speakers.']] },
    { key: 'phone', name: 'Phone', cards: [
        ['Processing', 'One chip that combines processor cores, a graphics processor and often an AI chip.'],
        ['Memory', 'RAM, built in.'],
        ['Storage', 'Flash storage, built in. This is where your apps and photos are kept.'],
        ['Input', 'Touchscreen, cameras, microphone, motion sensors.'],
        ['Output', 'Screen, speaker, vibration motor.']] },
    { key: 'console', name: 'Game console', cards: [
        ['Processing', 'A processor and a powerful graphics processor, because a game redraws millions of pixels many times a second.'],
        ['Memory', 'RAM, used by the game and its graphics.'],
        ['Storage', 'An SSD that holds installed games and saved progress.'],
        ['Input', 'Controllers.'],
        ['Output', 'Picture and sound, sent to a TV.']] },
    { key: 'microwave', name: 'Microwave oven', cards: [
        ['Processing', 'A small, inexpensive processor called a microcontroller.'],
        ['Memory', 'A little working memory on the same chip.'],
        ['Storage', 'Its program is kept permanently on the chip, so it is ready the moment you plug it in.'],
        ['Input', 'Keypad, door sensor.'],
        ['Output', 'Display, beeper, and a signal that turns the heating on and off.']] },
    { key: 'watch', name: 'Fitness watch', cards: [
        ['Processing', 'A small processor that uses very little power.'],
        ['Memory', 'A small amount of RAM.'],
        ['Storage', 'Flash storage for its software and your activity records.'],
        ['Input', 'Heart-rate sensor, motion sensor, buttons or a touchscreen.'],
        ['Output', 'Screen, vibration.']] },
    { key: 'brakes', name: 'Car brake controller', cards: [
        ['Processing', 'A microcontroller with one task: watch the wheels and adjust the brakes.'],
        ['Memory', 'A little working memory on the same chip.'],
        ['Storage', 'Its program is kept permanently on the chip.'],
        ['Input', 'Wheel-speed sensors, the brake pedal.'],
        ['Output', 'Signals to valves that ease and reapply brake pressure many times a second.']] }
];
var devCur = 'laptop', devOpen = {};
function devPick(k) { devCur = k; devOpen = {}; devRender(); }
function devRender() {
    chipRow('dev-chips', DEVICES.map(function (d) { return [d.key, d.name]; }), devCur, devPick);
    var d = DEVICES.filter(function (x) { return x.key === devCur; })[0], box = $('dev-cards'); box.innerHTML = '';
    d.cards.forEach(function (c, i) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'dev-card' + (devOpen[i] ? ' open' : '');
        b.innerHTML = '<span class="dev-job">' + c[0] + '</span><span class="dev-ans">' + (devOpen[i] ? esc(c[1]) : 'Tap to check') + '</span>';
        b.onclick = function () { devOpen[i] = !devOpen[i]; devRender(); };
        box.appendChild(b);
    });
}

/* ───────── Lesson 2: run the machine ───────── */
var MC_ACTIONS = [['install', 'Install Draft'], ['open', 'Open Draft'], ['type', 'Type a paragraph'], ['save', 'Save'], ['close', 'Close Draft'],
    ['sleep', 'Sleep'], ['wake', 'Wake'], ['cut', 'Cut the power'], ['on', 'Turn on'], ['reset', 'Start over']];
var mcState = mcInit();
function mcDo(act) { mcState = mcAct(mcState, act); mcRender(); }
function mcItem(text, cls) { return '<div class="mc-item' + (cls ? ' ' + cls : '') + '">' + text + '</div>'; }
function mcRender() {
    var s = mcState, box = $('mc-btns'); if (!box) return; box.innerHTML = '';
    MC_ACTIONS.forEach(function (a) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'btn-small mc-btn mc-' + a[0]; b.textContent = a[1];
        b.setAttribute('data-act', a[0]); b.disabled = !mcCan(s, a[0]);
        b.onclick = function () { mcDo(a[0]); };
        box.appendChild(b);
    });
    var cpu, mem = '', sto = '', un = mcUnsaved(s);
    if (s.power === 'off') cpu = mcItem('Off', 'mc-dim');
    else if (s.power === 'sleep') cpu = mcItem('Paused', 'mc-dim');
    else cpu = mcItem(s.running ? 'Carrying out the instructions of Draft' : 'On, with no app to run', s.running ? 'mc-live' : '');
    if (s.power === 'off') mem = mcItem('Empty. There is no power.', 'mc-dim');
    else {
        if (s.running) {
            mem += mcItem('Draft: a working copy of its instructions', 'mc-app');
            mem += mcItem('Document: ' + (s.mem === 0 ? 'empty so far' : paras(s.mem)) + (un > 0 ? ' <b class="mc-warn">' + un + ' not saved</b>' : (s.saved !== null ? ' <b class="mc-ok">matches the saved file</b>' : '')), 'mc-doc');
        } else mem = mcItem('Nothing loaded', 'mc-dim');
        if (s.power === 'sleep') mem += mcItem('Still powered while the machine sleeps', 'mc-note');
    }
    if (s.installed) sto += mcItem('Draft: the instructions of the app', 'mc-app');
    if (s.saved !== null) sto += mcItem('Saved file: ' + (s.saved === 0 ? 'empty' : paras(s.saved)), 'mc-doc');
    if (!sto) sto = mcItem('Empty', 'mc-dim');
    $('mc-cpu-items').innerHTML = cpu; $('mc-mem-items').innerHTML = mem; $('mc-sto-items').innerHTML = sto;
    $('mc-mem').className = 'mc-box' + (s.power === 'off' ? ' mc-off' : s.power === 'sleep' ? ' mc-asleep' : '');
    $('mc-cpu').className = 'mc-box' + (s.power === 'on' ? '' : ' mc-off');
    $('mc-msg').textContent = s.msg;
    for (var g = 0; g < 3; g++) $('mc-g' + (g + 1)).className = s.goals[g] ? 'done' : '';
}

/* ───────── Lesson 3: one instruction at a time ───────── */
var toyState = null;
var TOY_WHAT = ['instruction', 'instruction', 'instruction', 'instruction', 'first number', 'second number', 'the answer goes here'];
function toyVal(id) { var v = parseInt($(id).value, 10); if (isNaN(v)) v = 0; v = Math.max(0, Math.min(99, v)); $(id).value = v; return v; }
function toyReset() { toyState = toyInit(toyVal('toy-a'), toyVal('toy-b')); toyState.caption = 'Press Step to fetch the first instruction.'; toyRender(); }
function toyStepBtn() { toyState = toyStep(toyState); toyRender(); }
function toyRunBtn() { var guard = 0; while (!toyState.halted && guard++ < 100) toyState = toyStep(toyState); toyRender(); }
function toyRender() {
    var s = toyState, rows = '', last = s.presses ? (s.stage + 2) % 3 : -1, hi = -1, hiData = -1;
    if (last === 0 || last === 1) hi = s.pc - 1;
    if (last === 2 && s.ir && s.ir.arg !== null) hiData = s.ir.arg;
    for (var i = 0; i < 7; i++) {
        var txt = i < 4 ? toyText(TOY_PROGRAM[i]) : String(s.cells[i]);
        rows += '<tr class="' + (i === hi ? 'toy-hi' : i === hiData ? 'toy-hid' : '') + '"><td>' + i + '</td><td class="toy-c">' + txt + '</td><td>' + TOY_WHAT[i] + '</td></tr>';
    }
    $('toy-cells').innerHTML = rows;
    $('toy-pc').textContent = s.pc;
    $('toy-ir').textContent = s.ir ? toyText(s.ir) : 'none yet';
    $('toy-reg').textContent = s.reg;
    for (var k = 0; k < 3; k++) $('toy-s' + k).className = (k === last ? 'on' : '');
    $('toy-cap').textContent = s.caption;
    $('toy-step').disabled = s.halted; $('toy-run').disabled = s.halted;
}

/* ───────── Lesson 3: when do more cores help? ───────── */
var jobCur = 'apps', coreCur = 1;
function jobSentence(job, n) {
    var t = jobTime(job, n), j = JOBS[job];
    if (job === 'apps') {
        if (n === 1) return 'One core takes the eight apps one after another.';
        if (n > j.tasks) return 'Eight cores take one app each. The other ' + (n - j.tasks) + ' have nothing to do.';
        return 'Each core takes one app at a time, so ' + n + ' apps run at once.';
    }
    if (job === 'chain') {
        if (n === 1) return 'One core works through the steps in order.';
        return 'Each step needs the result of the step before it, so the work cannot be shared. One core does all of it, and the other ' + (n - 1) + (n === 2 ? ' has' : ' have') + ' nothing to do.';
    }
    if (job === 'photo') {
        if (n === 1) return 'One core filters the whole photo.';
        return 'The photo is cut into ' + n + ' strips, one for each core. No strip depends on another, so they are filtered at the same time.';
    }
    if (n === 1) return 'One core does the ' + fmtMin(j.serial) + ' minutes that must happen in order, and then the ' + fmtMin(j.par) + ' minutes of frames.';
    return 'The first ' + fmtMin(j.serial) + ' minutes must happen in order, on one core. The other ' + fmtMin(j.par) + ' minutes of work are shared: ' + fmtMin(j.par) + ' \u00f7 ' + n + ' = ' + fmtMin(j.par / n) + ' minutes. In total, ' + fmtMin(j.serial) + ' + ' + fmtMin(j.par / n) + ' = ' + fmtMin(t) + ' minutes.';
}
function jobSummary(job, n) {
    var t = jobTime(job, n), x = speedup(job, n), s = 'Finished in ' + fmtMin(t) + (t === 1 ? ' minute' : ' minutes');
    if (t !== Math.floor(t)) s += ' (' + minSec(t) + ')';
    s += '. ';
    if (n > 1) s += (x === 1 ? 'That is no faster than one core. ' : 'That is ' + (Number(fmtX(x)) === x ? '' : 'about ') + fmtX(x) + ' times as fast as one core. ');
    return s + jobSentence(job, n);
}
function jobRender() {
    chipRow('job-chips', Object.keys(JOBS).map(function (k) { return [k, JOBS[k].name]; }), jobCur, function (k) { jobCur = k; jobRender(); });
    chipRow('core-chips', CORES.map(function (n) { return [n, String(n)]; }), coreCur, function (n) { coreCur = n; jobRender(); });
    var rows = jobBars(jobCur, coreCur), html = '', span = 8;
    rows.forEach(function (bars, c) {
        html += '<div class="job-row' + (coreCur > 8 ? ' job-thin' : '') + '"><span class="job-lab">' + (coreCur > 8 ? (c + 1) : 'core ' + (c + 1)) + '</span><span class="job-track">';
        bars.forEach(function (b) { html += '<i class="job-bar job-' + b[2] + '" style="left:' + (b[0] / span * 100) + '%; width:' + ((b[1] - b[0]) / span * 100) + '%;"></i>'; });
        html += '</span></div>';
    });
    html += '<div class="job-row job-axis"><span class="job-lab"></span><span class="job-track job-ticks">';
    for (var m = 0; m <= span; m += 2) html += '<em style="left:' + (m / span * 100) + '%;">' + m + '</em>';
    html += '</span></div><div class="job-axis-l">minutes</div>';
    html += '<div class="mini-legend"><span><i class="job-bar job-work"></i>work that can be shared</span><span><i class="job-bar job-order"></i>work that must happen in order</span></div>';
    $('job-chart').innerHTML = html;
    $('job-out').textContent = jobSummary(jobCur, coreCur);
}

/* ───────── Lesson 3: one small step, many times over ───────── */
var PX_PICTURE = ['SSSSSSSS', 'SSSGGSSS', 'SSGGGGSS', 'SGGGGGGS', 'SSGGGGSS', 'SSSYYSSS', 'SSSYYSSS', 'GGGGGGGG'];
var PX_DIM = { S: '#8C8C8C', G: '#21442B', Y: '#6B4423' }, PX_BRIGHT = { S: '#F5E4CC', G: '#39864E', Y: '#DDA25E' };
var PX_OPTIONS = [[1, '1 core'], [4, '4 cores'], [64, '64 small cores']];
var pxWorkers = 1, pxRound = 0, pxLit = [], pxTimer = null, PX_MS = 90;
/* the pixels that are brightened in a given round: each worker has its own share of the picture */
function pxBatch(workers, round) {
    var out = [], share = PIXELS / workers;
    for (var w = 0; w < workers; w++) if (round < share) out.push(w * share + round);
    return out;
}
function pxPick(w) { pxWorkers = w; pxReset(); }
function pxReset() {
    if (pxTimer) { clearInterval(pxTimer); pxTimer = null; }
    pxRound = 0; pxLit = []; pxRender();
}
function pxTick() {
    var total = pxRounds(pxWorkers);
    if (pxRound >= total) { clearInterval(pxTimer); pxTimer = null; return; }
    pxBatch(pxWorkers, pxRound).forEach(function (i) { pxLit[i] = true; });
    pxRound++; pxRender();
    if (pxRound >= total) { clearInterval(pxTimer); pxTimer = null; pxRender(); }
}
function pxRun() { if (pxTimer || pxRound >= pxRounds(pxWorkers)) return; pxTimer = setInterval(pxTick, PX_MS); }
function pxRender() {
    chipRow('px-chips', PX_OPTIONS, pxWorkers, pxPick);
    var g = $('px-grid'), html = '';
    for (var i = 0; i < PIXELS; i++) { var ch = PX_PICTURE[Math.floor(i / 8)].charAt(i % 8); html += '<i style="background:' + (pxLit[i] ? PX_BRIGHT[ch] : PX_DIM[ch]) + ';"></i>'; }
    g.innerHTML = html;
    var total = pxRounds(pxWorkers), done = pxRound >= total, label = PX_OPTIONS.filter(function (o) { return o[0] === pxWorkers; })[0][1];
    $('px-count').textContent = 'Round ' + pxRound + ' of ' + total;
    $('px-run').disabled = done;
    $('px-out').textContent = done
        ? 'Done in ' + total + (total === 1 ? ' round' : ' rounds') + '. ' + (pxWorkers === 1 ? 'One core brightened the ' + PIXELS + ' pixels one at a time.' : pxWorkers === PIXELS ? 'There was one small core for each pixel, so the whole picture changed at once.' : 'Each of the ' + pxWorkers + ' cores took its own quarter of the picture: ' + PIXELS + ' \u00f7 ' + pxWorkers + ' = ' + total + ' rounds.')
        : (pxRound === 0 ? 'With ' + label + ', this will take ' + total + (total === 1 ? ' round' : ' rounds') + '. Press Run to watch.' : 'Working: ' + (pxRound * pxWorkers) + ' of ' + PIXELS + ' pixels brightened.');
}

/* ───────── Lesson 4: guess the wait ───────── */
var LAD_INFO = {
    cache: { real: 'about [[ns_cache]] nanosecond', size: 'kilobytes to megabytes', keeps: 'no' },
    ram: { real: 'about [[ns_ram]] nanoseconds', size: '8 to 32 GB in many laptops', keeps: 'no' },
    ssd: { real: 'about [[ns_ssd]] nanoseconds, which is 0.1 millisecond', size: '256 GB to 2 TB', keeps: 'yes' },
    hdd: { real: 'about [[ns_hdd]] nanoseconds, which is 10 milliseconds', size: '1 TB and up', keeps: 'yes' }
};
var LAD_ORDER = ['ssd', 'cache', 'hdd', 'ram'];      /* the order the choices are shown in */
var LAD_SAY = { cache: 'the cache', ram: 'memory', ssd: 'the SSD', hdd: 'the hard drive' };      /* each rung as it reads inside a sentence */
var ladDone = {}, ladWrong = {}, ladMsg = '';
function ladByKey(k) { return LADDER.filter(function (l) { return l.key === k; })[0]; }
function ladPick(rowKey, guessKey) {
    if (ladDone[rowKey]) return;
    var row = ladByKey(rowKey), guess = ladByKey(guessKey);
    if (rowKey === guessKey) { ladDone[rowKey] = true; ladMsg = 'Correct. On the stretched clock, a trip to ' + LAD_SAY[rowKey] + ' takes ' + humanScale(row.ns) + '.'; }
    else { ladWrong[rowKey + ':' + guessKey] = true; ladMsg = 'Not quite. ' + LAD_SAY[rowKey].charAt(0).toUpperCase() + LAD_SAY[rowKey].slice(1) + ' is ' + (guess.ns > row.ns ? 'faster' : 'slower') + ' than that. Try another.'; }
    if (LADDER.every(function (l) { return ladDone[l.key]; })) ladMsg = 'All four are matched. If a trip to the cache took ' + humanScale(1) + ', a trip to memory would take ' + humanScale(100) + ', a trip to the SSD ' + humanScale(100000) + ', and a trip to the hard drive ' + humanScale(10000000) + '.';
    ladRender();
}
function ladReset() { ladDone = {}; ladWrong = {}; ladMsg = ''; ladRender(); }
function ladRender() {
    var box = $('lad-rows'); if (!box) return; var html = '';
    LADDER.forEach(function (l) {
        html += '<div class="lad-row' + (ladDone[l.key] ? ' done' : '') + '" data-k="' + l.key + '"><div class="lad-name">' + l.name + '</div><div class="lad-opts">';
        LAD_ORDER.forEach(function (g) {
            var cls = 'fc-chip lad-opt' + (ladDone[l.key] && g === l.key ? ' right' : '') + (ladWrong[l.key + ':' + g] ? ' wrong' : '');
            html += '<button type="button" class="' + cls + '" data-g="' + g + '"' + (ladDone[l.key] || ladWrong[l.key + ':' + g] ? ' disabled' : '') + ' onclick="ladPick(\'' + l.key + '\',\'' + g + '\')">' + humanScale(ladByKey(g).ns) + '</button>';
        });
        html += '</div>';
        if (ladDone[l.key]) { var f = LAD_INFO[l.key]; html += '<div class="lad-facts">Real wait: ' + f.real + '. Typical size: ' + f.size + '. Keeps data without power: ' + f.keeps + '.</div>'; }
        html += '</div>';
    });
    html += '<div class="fig-btns" style="margin-top:8px;"><button type="button" class="btn-small" style="background:#8B5E3C;" onclick="ladReset()">Start over</button></div>';
    box.innerHTML = html;
    $('lad-out').textContent = ladMsg || 'Choose a wait for each rung. The four waits are each used once.';
}

/* ───────── Lesson 4: a work session with six apps open ───────── */
var vmM = 3, vmK = 2, vmP = 'rotate', vmTimer = null, vmShown = SWITCHES, VM_MS = 380;
var VM_PATTERNS = [['rotate', 'Rotate through them in turn'], ['favorites', 'Two favorites, a glance at the others']];
function vmStop() { if (vmTimer) { clearInterval(vmTimer); vmTimer = null; } }
function vmSet(what, v) { vmStop(); if (what === 'm') vmM = v; else if (what === 'k') vmK = v; else vmP = v; vmShown = SWITCHES; vmRender(); }
function vmPlay() {
    vmStop(); vmShown = 0; vmRender();
    vmTimer = setInterval(function () { vmShown++; vmRender(); if (vmShown >= SWITCHES) vmStop(); }, VM_MS);
}
function vmNames(list) { return list.length ? list.map(function (a) { return VM_APPS[a]; }).join(', ') : 'none'; }
function vmSummary(m, k, p) {
    var r = vmRun(m, k, p), v = vmVerdict(r.slow), s = 'Waited for the drive on ' + r.slow + ' of ' + SWITCHES + ' switches. ';
    if (v === 'smooth') return s + (r.mem.length < VM_APPS.length
        ? 'Smooth. Each app you used was already in memory. The apps waiting on the drive were not needed, so they cost nothing.'
        : 'Smooth. All six apps fit in memory, so no switch had to wait for the drive.');
    if (v === 'some') return s + 'Mostly smooth. Your two main apps stay in memory, and an occasional switch waits for the drive.';
    return s + 'Thrashing. Most switches wait for the drive, because the apps in use do not fit in memory together.';
}
function vmStepLine(r, i) {
    var st = r.steps[i], name = VM_APPS[st.app];
    if (st.hit) return 'Switch ' + (i + 1) + ': ' + name + ' was already in memory.';
    return 'Switch ' + (i + 1) + ': ' + name + ' was on the drive. It was copied into memory' + (st.out === null ? '.' : ', and ' + VM_APPS[st.out] + ' was moved out to make room.');
}
function vmRender() {
    chipRow('vm-m', [2, 3, 4, 6].map(function (n) { return [n, n + ' apps']; }), vmM, function (v) { vmSet('m', v); });
    chipRow('vm-k', [2, 3, 4, 5, 6].map(function (n) { return [n, String(n)]; }), vmK, function (v) { vmSet('k', v); });
    chipRow('vm-p', VM_PATTERNS, vmP, function (v) { vmSet('p', v); });
    var r = vmRun(vmM, vmK, vmP, vmShown), html = '', i, onDrive = [];
    for (i = 0; i < SWITCHES; i++) {
        if (i < r.steps.length) html += '<i class="' + (r.steps[i].hit ? 'hit' : 'miss') + '" title="' + VM_APPS[r.steps[i].app] + '">' + VM_APPS[r.steps[i].app].charAt(0) + '</i>';
        else html += '<i class="todo"></i>';
    }
    $('vm-strip').innerHTML = html;
    for (i = 0; i < VM_APPS.length; i++) if (r.mem.indexOf(i) < 0) onDrive.push(i);
    $('vm-inmem').textContent = vmNames(r.mem); $('vm-ondrive').textContent = vmNames(onDrive);
    if (vmShown >= SWITCHES) $('vm-out').textContent = vmSummary(vmM, vmK, vmP);
    else if (vmShown === 0) $('vm-out').textContent = 'At the start, memory holds ' + vmNames(r.mem) + '.';
    else $('vm-out').textContent = vmStepLine(r, vmShown - 1);
}

/* ───────── Skill practice: sets 1 and 2 ───────── */
var drillState = {};
function drillBuild(id) {
    var d = DRILLS[id], order = shuffle(d.items.map(function (_, i) { return i; })), box = $('drill-' + id), html = '';
    drillState[id] = { right: 0, done: 0 };
    order.forEach(function (i) {
        html += '<div class="drill-line" id="dl-' + id + '-' + i + '"><div class="spec">' + d.items[i].q + '</div><div class="drill-opts">';
        d.choices.forEach(function (c, ci) { html += '<button type="button" class="fc-chip" onclick="drillPick(\'' + id + '\',' + i + ',' + ci + ',this)">' + c + '</button>'; });
        html += '</div><div class="why"></div></div>';
    });
    box.innerHTML = html; drillScore(id);
}
function drillScore(id) { var s = drillState[id], n = DRILLS[id].items.length; $('dscore-' + id).textContent = 'Score: ' + s.right + ' / ' + n + (s.done === n ? '  \u00b7  done' : ''); }
function drillPick(id, i, ci, btn) {
    var line = $('dl-' + id + '-' + i), d = DRILLS[id], it = d.items[i];
    if (line.classList.contains('ok') || line.classList.contains('no')) return;
    var ok = ci === it.a; line.classList.add(ok ? 'ok' : 'no');
    Array.prototype.forEach.call(line.querySelectorAll('.fc-chip'), function (b, k) { b.disabled = true; if (k === it.a) b.classList.add('right'); });
    if (!ok) btn.classList.add('wrong');
    line.querySelector('.why').textContent = (ok ? 'Correct. ' : 'Not quite. The answer is ' + d.choices[it.a].toLowerCase() + '. ') + it.why;
    drillState[id].done++; if (ok) drillState[id].right++; drillScore(id);
}

window.addEventListener('DOMContentLoaded', function () {
    devRender(); mcRender(); toyReset(); jobRender(); pxReset(); ladRender(); vmRender();
    drillBuild('s1'); drillBuild('s2');
});
