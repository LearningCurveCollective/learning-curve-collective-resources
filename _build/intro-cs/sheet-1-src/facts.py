"""facts.py: every computed number that Intro to CS 1 states.

The templates never type one of these numbers by hand. They write [[name]] and assemble.py fills it in
from FACTS below, so a number can only change here. verify.py recomputes each one a second way.
"""
import math

# ---- the "pick a job, pick a processor" figure (tab 3) -------------------------------------------
CORES = [1, 2, 4, 8, 16]
JOBS = {
    # eight separate apps, one minute of work each: a core takes one app at a time
    'apps':  dict(kind='tasks', tasks=8, each=1.0),
    # one job whose every step needs the result of the step before: no splitting
    'chain': dict(kind='serial', work=8.0),
    # one photo filter that can be cut into as many equal strips as there are cores
    'photo': dict(kind='split', work=8.0),
    # a video export: 2 minutes that cannot be split, then 6 minutes that can
    'video': dict(kind='mixed', serial=2.0, par=6.0),
}


def job_time(job, n):
    """Minutes to finish the job with n cores."""
    j = JOBS[job]
    if j['kind'] == 'tasks':
        return math.ceil(j['tasks'] / n) * j['each']
    if j['kind'] == 'serial':
        return j['work']
    if j['kind'] == 'split':
        return j['work'] / n
    return j['serial'] + j['par'] / n


def fmt_min(t):
    """8 -> '8', 3.5 -> '3.5', 2.375 -> '2.375' (minutes, no trailing zeros)."""
    s = ('%.3f' % t).rstrip('0').rstrip('.')
    return s


def min_sec(t):
    """2.75 -> '2 min 45 s', 2.375 -> '2 min 22.5 s', 0.5 -> '30 s', 8 -> '8 min'."""
    m = int(t)
    sec = round((t - m) * 60, 1)
    sec_s = ('%.1f' % sec).rstrip('0').rstrip('.')
    if m and sec:
        return '%d min %s s' % (m, sec_s)
    if m:
        return '%d min' % m
    return '%s s' % sec_s


def speedup(job, n):
    return job_time(job, 1) / job_time(job, n)


def fmt_x(x):
    """Speedup to two decimals without trailing zeros: 3.368 -> '3.37', 4.0 -> '4'."""
    return ('%.2f' % x).rstrip('0').rstrip('.')


# ---- the brighten-a-picture figure (tab 3) ---------------------------------------------------------
PIXELS = 64


def rounds(workers):
    """Rounds needed when each worker changes one pixel per round."""
    return math.ceil(PIXELS / workers)


# ---- the ladder (tab 4): typical access times, in nanoseconds --------------------------------------
LADDER = [
    # key, name, time in ns
    ('cache', 'Cache', 1),
    ('ram', 'Memory (RAM)', 100),
    ('ssd', 'SSD', 100_000),
    ('hdd', 'Hard drive', 10_000_000),
]


def human_scale(ns):
    """If 1 nanosecond were stretched to 1 second: the stretched time in words."""
    s = ns  # one second per nanosecond
    if s < 60:
        return '%d second%s' % (s, '' if s == 1 else 's')
    if s < 3600:
        m, r = divmod(s, 60)
        return '%d minute%s %d seconds' % (m, '' if m == 1 else 's', r)
    if s < 2 * 86400:
        return 'about %d hours' % round(s / 3600)
    return 'about %d days' % round(s / 86400)


# ---- the work session figure (tab 4) ---------------------------------------------------------------
SWITCHES = 24
VM_SLOTS = [2, 3, 4, 6]
VM_APPS = [2, 3, 4, 5, 6]
VM_PATTERNS = ['rotate', 'favorites']


def vm_sequence(k, pattern):
    """The apps touched, as numbers 0..k-1, for one session of SWITCHES switches."""
    seq = []
    if pattern == 'rotate' or k <= 2:
        for i in range(SWITCHES):
            seq.append(i % k)
        return seq
    other = 0
    two = 0
    for i in range(SWITCHES):
        if i % 4 == 3:
            seq.append(2 + other % (k - 2))
            other += 1
        else:
            seq.append(two % 2)
            two += 1
    return seq


def vm_run(m, k, pattern):
    """Return (slow switches, list of True/False per switch: True = already in memory).

    Memory holds m apps and starts with apps 0..m-1 in it (app 0 used longest ago).
    When a needed app is on the drive, the app used longest ago is moved out to make room.
    """
    mem = list(range(min(m, 6)))       # least recently used first
    hits = []
    for a in vm_sequence(k, pattern):
        if a in mem:
            mem.remove(a)
            mem.append(a)
            hits.append(True)
        else:
            if len(mem) >= m:
                mem.pop(0)
            mem.append(a)
            hits.append(False)
    return hits.count(False), hits


# ---- the toy processor (tab 3) -----------------------------------------------------------------------
TOY_A, TOY_B = 12, 30
TOY_EX_A, TOY_EX_B = 9, 16      # worked example 5

# ---- the lost essay (worked example 2): minutes written, minute of the one save -----------------
ESSAY_TOTAL, ESSAY_SAVED = 40, 15

# ---- quiz B: a hand trace, and a job with a part that cannot be divided ------------------------------
Q_TOY_A, Q_TOY_B = 20, 7
Q_SERIAL, Q_PAR, Q_N = 3.0, 12.0, 4

# ---- clock arithmetic ------------------------------------------------------------------------------
GHZ = 3
LIGHT_M_PER_S = 299_792_458


def build_facts():
    F = {}
    for job in JOBS:
        for n in CORES:
            t = job_time(job, n)
            F['t_%s_%d' % (job, n)] = fmt_min(t)
            F['ms_%s_%d' % (job, n)] = min_sec(t)
            F['x_%s_%d' % (job, n)] = fmt_x(speedup(job, n))
    # worked example: the video export, 8 cores against 16
    t8, t16 = job_time('video', 8), job_time('video', 16)
    F['video_8_to_16_x'] = fmt_x(t8 / t16)
    F['video_8_to_16_saved_s'] = fmt_min((t8 - t16) * 60)
    F['video_serial'] = fmt_min(JOBS['video']['serial'])
    F['video_par'] = fmt_min(JOBS['video']['par'])
    F['video_total'] = fmt_min(JOBS['video']['serial'] + JOBS['video']['par'])
    F['video_limit_x'] = fmt_x(job_time('video', 1) / JOBS['video']['serial'])
    F['video_par_8'] = fmt_min(JOBS['video']['par'] / 8)
    F['video_par_16'] = fmt_min(JOBS['video']['par'] / 16)
    F['video_par_4'] = fmt_min(JOBS['video']['par'] / 4)
    F['video_par_2'] = fmt_min(JOBS['video']['par'] / 2)
    # pixels
    F['pixels'] = str(PIXELS)
    for w in (1, 4, 64):
        F['rounds_%d' % w] = str(rounds(w))
    # ladder
    for key, _name, ns in LADDER:
        F['ns_%s' % key] = format(ns, ',')
        F['human_%s' % key] = human_scale(ns)
    d = dict((k, ns) for k, _n, ns in LADDER)
    F['ram_over_cache'] = format(d['ram'] // d['cache'], ',')
    F['ssd_over_ram'] = format(d['ssd'] // d['ram'], ',')
    F['hdd_over_ram'] = format(d['hdd'] // d['ram'], ',')
    F['hdd_over_ssd'] = format(d['hdd'] // d['ssd'], ',')
    # work session
    F['switches'] = str(SWITCHES)
    for m in VM_SLOTS:
        for k in VM_APPS:
            for p in VM_PATTERNS:
                F['slow_%d_%d_%s' % (m, k, p)] = str(vm_run(m, k, p)[0])
    # toy processor
    F['toy_a'], F['toy_b'], F['toy_sum'] = str(TOY_A), str(TOY_B), str(TOY_A + TOY_B)
    F['toy_steps'] = str(4 * 3)
    F['toy_ex_a'], F['toy_ex_b'], F['toy_ex_sum'] = str(TOY_EX_A), str(TOY_EX_B), str(TOY_EX_A + TOY_EX_B)
    F['toy_ex_double'] = str(TOY_EX_A + TOY_EX_A)
    # the lost essay (worked example 2)
    F['essay_total'], F['essay_saved'], F['essay_lost'] = str(ESSAY_TOTAL), str(ESSAY_SAVED), str(ESSAY_TOTAL - ESSAY_SAVED)
    # quiz B numbers
    F['q_toy_a'], F['q_toy_b'] = str(Q_TOY_A), str(Q_TOY_B)
    F['q_toy_sum'], F['q_toy_diff'] = str(Q_TOY_A + Q_TOY_B), str(Q_TOY_A - Q_TOY_B)
    F['q_serial'], F['q_par'], F['q_n'] = fmt_min(Q_SERIAL), fmt_min(Q_PAR), str(Q_N)
    F['q_time'] = fmt_min(Q_SERIAL + Q_PAR / Q_N)
    F['q_all_div'] = fmt_min((Q_SERIAL + Q_PAR) / Q_N)
    F['q_total'] = fmt_min(Q_SERIAL + Q_PAR)
    F['q_par_share'] = fmt_min(Q_PAR / Q_N)
    # clock
    F['ghz'] = str(GHZ)
    F['ticks_per_s'] = format(GHZ * 10 ** 9, ',')
    F['light_cm_per_tick'] = str(round(LIGHT_M_PER_S / (GHZ * 10 ** 9) * 100))
    return F


FACTS = build_facts()

if __name__ == '__main__':
    for k in sorted(FACTS):
        print('%-28s %s' % (k, FACTS[k]))
