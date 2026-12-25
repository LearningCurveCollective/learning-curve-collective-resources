/* model.js: the arithmetic and the rules behind the figures of Intro to CS 1.
   Nothing in this file touches the page, so the checker can run it on its own and compare it with facts.py. */

/* ── when do more cores help? ── */
var CORES = [1, 2, 4, 8, 16];
var JOBS = {
    apps:  { kind: 'tasks',  tasks: 8, each: 1, name: 'Eight separate apps' },
    chain: { kind: 'serial', work: 8, name: 'One chain of steps' },
    photo: { kind: 'split',  work: 8, name: 'One photo filter' },
    video: { kind: 'mixed',  serial: 2, par: 6, name: 'One video export' }
};
function jobTime(job, n) {
    var j = JOBS[job];
    if (j.kind === 'tasks') return Math.ceil(j.tasks / n) * j.each;
    if (j.kind === 'serial') return j.work;
    if (j.kind === 'split') return j.work / n;
    return j.serial + j.par / n;
}
/* one list of [start, end, kind] bars for each core; kind is 'work' or 'order' (work that must happen in order) */
function jobBars(job, n) {
    var j = JOBS[job], rows = [], c, t;
    for (c = 0; c < n; c++) rows.push([]);
    if (j.kind === 'tasks') {
        for (t = 0; t < j.tasks; t++) rows[t % n].push([Math.floor(t / n) * j.each, Math.floor(t / n) * j.each + j.each, 'work']);
    } else if (j.kind === 'serial') {
        rows[0].push([0, j.work, 'order']);
    } else if (j.kind === 'split') {
        for (c = 0; c < n; c++) rows[c].push([0, j.work / n, 'work']);
    } else {
        rows[0].push([0, j.serial, 'order']);
        for (c = 0; c < n; c++) rows[c].push([j.serial, j.serial + j.par / n, 'work']);
    }
    return rows;
}
function fmtMin(t) { return String(Math.round(t * 1000) / 1000); }
function minSec(t) {
    var m = Math.floor(t), sec = Math.round((t - m) * 600) / 10;
    if (m && sec) return m + ' min ' + sec + ' s';
    if (m) return m + ' min';
    return sec + ' s';
}
function fmtX(x) { return String(Math.round(x * 100) / 100); }
function speedup(job, n) { return jobTime(job, 1) / jobTime(job, n); }

/* ── one small step, many times over ── */
var PIXELS = 64;
function pxRounds(workers) { return Math.ceil(PIXELS / workers); }

/* ── guess the wait: typical times in nanoseconds ── */
var LADDER = [
    { key: 'cache', name: 'Cache', ns: 1 },
    { key: 'ram', name: 'Memory (RAM)', ns: 100 },
    { key: 'ssd', name: 'SSD', ns: 100000 },
    { key: 'hdd', name: 'Hard drive', ns: 10000000 }
];
/* the wait if one nanosecond lasted one second */
function humanScale(ns) {
    var s = ns;
    if (s < 60) return s + ' second' + (s === 1 ? '' : 's');
    if (s < 3600) { var m = Math.floor(s / 60); return m + ' minute' + (m === 1 ? '' : 's') + ' ' + (s % 60) + ' seconds'; }
    if (s < 2 * 86400) return 'about ' + Math.round(s / 3600) + ' hours';
    return 'about ' + Math.round(s / 86400) + ' days';
}
function commas(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

/* ── a work session with six apps open ── */
var SWITCHES = 24;
var VM_APPS = ['Browser', 'Chat', 'Email', 'Music', 'Notes', 'Photos'];
function vmSequence(k, pattern) {
    var seq = [], i, other = 0, two = 0;
    if (pattern === 'rotate' || k <= 2) { for (i = 0; i < SWITCHES; i++) seq.push(i % k); return seq; }
    for (i = 0; i < SWITCHES; i++) {
        if (i % 4 === 3) { seq.push(2 + other % (k - 2)); other++; }
        else { seq.push(two % 2); two++; }
    }
    return seq;
}
/* memory holds m apps and starts with apps 0..m-1 in it; the app used longest ago is the one moved out.
   steps: one record for each switch, upTo: stop after that many switches (for the step by step replay). */
function vmRun(m, k, pattern, upTo) {
    var mem = [], i, seq = vmSequence(k, pattern), steps = [], slow = 0;
    for (i = 0; i < Math.min(m, VM_APPS.length); i++) mem.push(i);
    var n = (upTo === undefined) ? seq.length : Math.min(upTo, seq.length);
    for (i = 0; i < n; i++) {
        var a = seq[i], at = mem.indexOf(a), out = null;
        if (at >= 0) { mem.splice(at, 1); mem.push(a); steps.push({ app: a, hit: true, out: null }); }
        else { if (mem.length >= m) out = mem.shift(); mem.push(a); slow++; steps.push({ app: a, hit: false, out: out }); }
    }
    return { slow: slow, steps: steps, mem: mem.slice().sort(function (x, y) { return x - y; }), seq: seq };
}
function vmVerdict(slow) {
    if (slow === 0) return 'smooth';
    if (slow * 2 > SWITCHES) return 'thrash';
    return 'some';
}

/* ── one instruction at a time ── */
var TOY_PROGRAM = [
    { op: 'LOAD', arg: 4 },
    { op: 'ADD', arg: 5 },
    { op: 'STORE', arg: 6 },
    { op: 'STOP', arg: null }
];
function toyText(ins) { return ins.arg === null ? ins.op : ins.op + ' ' + ins.arg; }
function toyMeaning(ins) {
    if (ins.op === 'LOAD') return 'copy the number in cell ' + ins.arg + ' into the register';
    if (ins.op === 'ADD') return 'add the number in cell ' + ins.arg + ' to the register';
    if (ins.op === 'STORE') return 'copy the register into cell ' + ins.arg;
    return 'stop';
}
function toyInit(a, b) {
    return { pc: 0, ir: null, reg: 0, cells: [null, null, null, null, a, b, 0], stage: 0, halted: false, presses: 0, caption: '' };
}
/* one press of Step: stage 0 fetch, 1 decode, 2 execute */
function toyStep(s) {
    if (s.halted) return s;
    var t = { pc: s.pc, ir: s.ir, reg: s.reg, cells: s.cells.slice(), stage: s.stage, halted: false, presses: s.presses + 1, caption: '' };
    if (s.stage === 0) {
        t.ir = TOY_PROGRAM[s.pc];
        t.caption = 'Fetch. The counter says ' + s.pc + ', so the processor copies the instruction in cell ' + s.pc + ', ' + toyText(t.ir) + ', into itself. The counter moves on to ' + (s.pc + 1) + '.';
        t.pc = s.pc + 1; t.stage = 1;
    } else if (s.stage === 1) {
        t.caption = 'Decode. ' + toyText(s.ir) + ' means: ' + toyMeaning(s.ir) + '.';
        t.stage = 2;
    } else {
        var ins = s.ir;
        if (ins.op === 'LOAD') { t.reg = s.cells[ins.arg]; t.caption = 'Execute. The register now holds ' + t.reg + ', a copy of the number in cell ' + ins.arg + '.'; }
        else if (ins.op === 'ADD') { t.reg = s.reg + s.cells[ins.arg]; t.caption = 'Execute. ' + s.reg + ' + ' + s.cells[ins.arg] + ' = ' + t.reg + '. The register now holds ' + t.reg + '.'; }
        else if (ins.op === 'STORE') { t.cells[ins.arg] = s.reg; t.caption = 'Execute. Cell ' + ins.arg + ' now holds ' + s.reg + ', a copy of the register.'; }
        else { t.halted = true; t.caption = 'Execute. The program stops. The answer, ' + s.cells[6] + ', is in cell 6. That took ' + t.presses + ' stages for 4 instructions.'; }
        t.stage = 0;
    }
    return t;
}
function toyRunAll(a, b) { var s = toyInit(a, b), guard = 0; while (!s.halted && guard++ < 100) s = toyStep(s); return s; }

/* ── run the machine ── */
function mcInit() {
    return { power: 'on', installed: false, running: false, mem: null, saved: null, goals: [false, false, false], msg: 'The machine is on. Storage is empty, and so is memory. Start by installing Draft.' };
}
function mcUnsaved(s) { return s.running ? s.mem - (s.saved === null ? 0 : s.saved) : 0; }
function mcCan(s, act) {
    if (act === 'reset') return true;
    if (s.power === 'off') return act === 'on';
    if (s.power === 'sleep') return act === 'wake' || act === 'cut';
    if (act === 'install') return !s.installed;
    if (act === 'open') return s.installed && !s.running;
    if (act === 'type' || act === 'save' || act === 'close') return s.running;
    if (act === 'sleep' || act === 'cut') return true;
    return false;
}
function paras(n) { return n + (n === 1 ? ' paragraph' : ' paragraphs'); }
function mcAct(s, act) {
    if (act === 'reset') return mcInit();
    if (!mcCan(s, act)) return s;
    var t = { power: s.power, installed: s.installed, running: s.running, mem: s.mem, saved: s.saved, goals: s.goals.slice(), msg: '' }, lost;
    if (act === 'install') { t.installed = true; t.msg = 'Installed. The instructions for Draft were copied onto storage. The app is kept, but it is not running yet.'; }
    else if (act === 'open') {
        t.running = true;
        if (s.saved === null) { t.mem = 0; t.msg = 'Draft is running. A copy of its instructions is now in memory, where the processor can reach it. A new, empty document is in memory too.'; }
        else { t.mem = s.saved; t.msg = 'Draft is running. Its instructions and the saved file, ' + (s.saved === 0 ? 'which is empty' : paras(s.saved)) + ', were copied from storage into memory. Each of them is now in two places.'; }
    }
    else if (act === 'type') { t.mem = s.mem + 1; t.msg = 'You typed a paragraph. The document in memory has ' + paras(t.mem) + '. Storage has not changed.'; }
    else if (act === 'save') { t.saved = s.mem; t.msg = 'Saved. The document, ' + (s.mem === 0 ? 'which is still empty' : paras(s.mem)) + ', was copied from memory to storage. The working copy is still in memory.'; }
    else if (act === 'close') {
        lost = mcUnsaved(s); t.running = false; t.mem = null;
        t.msg = 'Draft was closed, and its part of memory was freed. ' + (lost > 0 ? paras(lost).replace(/^(\d+)/, '$1 unsaved') + ' went with it. A real app would ask before closing.' : 'Nothing was lost, because storage already had the latest version.');
    }
    else if (act === 'sleep') { t.power = 'sleep'; t.msg = 'Asleep. Memory is still powered, using a small amount of electricity, so nothing has been lost. The processor is paused.'; }
    else if (act === 'wake') { t.power = 'on'; t.msg = 'Awake. Memory still holds what it held before, so you can carry on at once.'; }
    else if (act === 'cut') {
        lost = mcUnsaved(s); t.power = 'off'; t.running = false; t.mem = null;
        t.msg = 'The power is gone, and memory has been cleared. ' + (lost > 0 ? paras(lost).replace(/^(\d+)/, '$1 unsaved') + (lost === 1 ? ' is' : ' are') + ' lost. ' : '') +
            (s.installed ? 'Storage still holds Draft' + (s.saved === null ? '.' : ' and the saved file, ' + (s.saved === 0 ? 'which is empty' : paras(s.saved)) + '.') : 'Storage is as it was.');
        if (lost > 0) t.goals[0] = true;
        if (s.saved !== null && s.saved >= 2) t.goals[1] = true;
    }
    else if (act === 'on') { t.power = 'on'; t.msg = 'The power is back. Memory starts out empty. Everything in storage is still there.'; }
    if (t.running && t.saved !== null && t.saved >= 1) t.goals[2] = true;   /* the first saved paragraph is in both places */
    return t;
}

if (typeof module !== 'undefined') {
    module.exports = { CORES: CORES, JOBS: JOBS, jobTime: jobTime, jobBars: jobBars, fmtMin: fmtMin, minSec: minSec, fmtX: fmtX, speedup: speedup,
        PIXELS: PIXELS, pxRounds: pxRounds, LADDER: LADDER, humanScale: humanScale, commas: commas,
        SWITCHES: SWITCHES, VM_APPS: VM_APPS, vmSequence: vmSequence, vmRun: vmRun, vmVerdict: vmVerdict,
        TOY_PROGRAM: TOY_PROGRAM, toyInit: toyInit, toyStep: toyStep, toyRunAll: toyRunAll, toyText: toyText,
        mcInit: mcInit, mcCan: mcCan, mcAct: mcAct, mcUnsaved: mcUnsaved };
}
