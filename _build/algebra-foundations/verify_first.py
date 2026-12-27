# -*- coding: utf-8 -*-
"""Checks a sheet built on the first-equations model (shell/first.js on shell/linear.js): Algebra Foundations 4.

    python3 verify.py sheet-04            (verify.py hands a sheet of this kind to main() below)
    python3 verify.py sheet-04 --quick    fewer fresh problems
    python3 verify.py sheet-04 --pin      record the text as read, after reading what changed

The page's own model writes out everything it says about every problem (tools/dump_first.js).  This file holds
a second model of the same rules, written from the lesson and not from the page's code:

  * an equation is solved in the undo order (the number beside the piece with the variable first, then the
    number that multiplies or divides it), every line is checked against its label with exact arithmetic,
    the answer is checked with sympy, and each tagged wrong answer is the one its mistake produces;
  * a "move" question: the move the page calls right is the only one of the four that leaves the variable alone;
  * a "do" question: the number side after the named move;
  * a "check" question: the side with the variable is worked out at the value, line by line, and the verdict
    agrees with the solution of the equation.

The reader, the exact arithmetic and the checks that every equation sheet shares come from verify.py.
"""
import hashlib, html as htmllib, json, os, re, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series
import verify as V

fail, note = V.fail, V.note
read, ev, lin, same, solve, number, names, fr = V.read, V.ev, V.lin, V.same, V.solve, V.number, V.names, V.fr

UNDO_KEYS = ['sameOp', 'order', 'mulDiv', 'negLost', 'otherKind', 'oneSide']       # the order the page tries the named mistakes in
DO_KEYS = ['sameOp', 'mulDiv', 'negLost', 'otherKind', 'oneSide']
GOAL = {'const': 'Undo the addition or subtraction.', 'div': 'Undo the multiplication.', 'mul': 'Undo the division.', 'flip': 'Write the variable on the left.'}
DO_STEP = 'Do the move to both sides.'
TXT = {'pickConcl': 'Choose one of the answers first.', 'conclOff': 'The blanks are right. Look again at the answer you chose.',
       'L_printOne': 'Solve each equation, or answer the question beside it. Show each step.',
       'L_printWord': 'Write an equation for each problem. Then solve it, or answer the question the problem asks. Show each step.'}
YES, NO = 'Yes, it is a solution', 'No, it is not a solution'
MOST_SIDE, MOST_VALUE = 150, 60                 # the largest number a "do" answer and a value to check may have


# =========================================================================================================
# 1. The second model of the undo order
# =========================================================================================================
def holds(ch):
    return ch['v'] if ch['t'] == 'T' else True


def undo_shape(sd):
    """(place of the piece that holds the variable, place of the number beside it or -1) for a side in the undo shape, else None."""
    vi = ki = -1
    if not sd:
        return None
    for i, ch in enumerate(sd):
        if ch['t'] == 'Q' or ch.get('dec'):
            return None
        if ch['t'] in ('P', 'G') and not undo_shape(ch['inner']):
            return None
        if ch['t'] == 'P' and ch['m'].denominator != 1:
            return None
        if holds(ch):
            if vi >= 0:
                return None
            vi = i
        else:
            if ki >= 0:
                return None
            ki = i
    return (vi, ki) if vi >= 0 else None


def number_side(sd):
    return len(sd) == 1 and sd[0]['t'] == 'T' and not sd[0]['v'] and not sd[0].get('dec')


class UndoTwin(V.Twin):
    """An equation with a number on one side, solved by undoing: what was done to the variable last is undone first."""
    def run(self):
        hit = self.hit
        if not self.eq:
            raise ValueError('an equation is needed')
        if number_side(self.R) and undo_shape(self.L):
            vs = 'L'
        elif number_side(self.L) and undo_shape(self.R):
            vs = 'R'
        else:
            raise ValueError('not an equation with one piece that holds the variable and a number on the other side')
        self.vs = vs
        state = {'V': list(self.L if vs == 'L' else self.R), 'N': (self.R if vs == 'L' else self.L)[0]['c']}

        def put(nv, nn):
            state['V'], state['N'] = nv, nn
            if vs == 'L':
                self.L, self.R = nv, [V.T(nn, False)]
            else:
                self.R, self.L = nv, [V.T(nn, False)]
        for _ in range(12):
            Vs, N = state['V'], state['N']
            vi, ki = undo_shape(Vs)
            ch = Vs[vi]
            if ki >= 0:                                       # a number is added or subtracted: that was done last, so it is undone first
                q = Vs[ki]['c']
                c = ch['c'] if ch['t'] == 'T' else None
                so, os_ = hit('sameOp'), hit('oneSide')
                od = c is not None and c != 1 and (c.denominator == 1 or abs(c.numerator) == 1) and hit('order')
                if od:                                        # the mistake: multiply or divide first, and leave the number out of it
                    if c.denominator == 1:
                        put([V.T(1, True) if i == vi else x for i, x in enumerate(Vs)], N / c)
                        self.push('div')
                    else:
                        put([V.T(c.numerator, True) if i == vi else x for i, x in enumerate(Vs)], N * c.denominator)
                        self.push('mul')
                    continue
                put([x for i, x in enumerate(Vs) if i != ki], N + q if so else N if os_ else N - q)
                self.push('const')
                continue
            if ch['t'] == 'T' and ch['c'] == 1:
                break
            if ch['t'] == 'G' or (ch['t'] == 'T' and ch['c'].denominator != 1):       # the piece is divided by a number
                d = ch['d'] if ch['t'] == 'G' else ch['c'].denominator
                md, os_ = hit('mulDiv'), hit('oneSide')
                nn = N / d if md else N if os_ else N * d
                if ch['t'] == 'T':
                    put([V.T(ch['c'].numerator, True)], nn)
                else:
                    m = ch['s'] * ch['m']
                    put(list(ch['inner']) if m == 1 else [{'t': 'P', 'm': Fr(m), 'inner': ch['inner'], 'dec': 0}], nn)
                self.push('mul')
                continue
            c = ch['c'] if ch['t'] == 'T' else ch['m']                                 # the piece is multiplied by a number
            md = hit('mulDiv')
            nl = c < 0 and hit('negLost')
            ok2 = hit('otherKind')
            iv = ch['t'] == 'T' and N != 0 and hit('mulDiv')                           # the second way to turn this step around: upside down
            os_ = hit('oneSide')
            nn = N * c if md else N / abs(c) if nl else N - c if ok2 else c / N if iv else N if os_ else N / c
            put([V.T(1, True)] if ch['t'] == 'T' else list(ch['inner']), nn)
            self.push('div')
        if vs == 'R':
            self.L, self.R = self.R, self.L
            self.push('flip')
        self.concl = ('one', state['N'])


def twin_mistakes(stmt):
    base, out = UndoTwin(stmt), []

    def add(key, at, concl):
        if concl == base.concl or any(o[2] == concl for o in out):
            return
        out.append((key, at, concl))
    for key in UNDO_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                r = UndoTwin(stmt, (key, at))
            except (ValueError, ZeroDivisionError):
                continue
            if r.injected_at is not None:
                add(key, at, r.concl)
    if base.concl[1] != 0:
        add('opposite', 0, ('one', -base.concl[1]))
    return base, out


def twin_blank(stmt, step, side, idx):
    base = UndoTwin(stmt)
    row = base.rows[step][1 if side == 'L' else 2]
    if row[idx]['t'] != 'T':
        raise ValueError('no plain term there')
    piece = lambda ch: (ch['c'], Fr(0)) if ch['v'] else (Fr(0), ch['c'])
    value, wrong = piece(row[idx]), []

    def add(key, val):
        if val != value and all(w[1] != val for w in wrong):
            wrong.append((key, val))
    for key in UNDO_KEYS:
        try:
            r = UndoTwin(stmt, (key, ('step', step)))
        except (ValueError, ZeroDivisionError):
            continue
        if r.injected_at != step or len(r.rows) <= step:
            continue
        rs = r.rows[step][1 if side == 'L' else 2]
        if len(rs) != len(row) or rs[idx]['t'] != 'T':
            continue
        add(key, piece(rs[idx]))
    if value != (0, 0):
        add('opposite', (-value[0], -value[1]))
    return value, wrong


def num_tex(a):
    """A whole number as the page writes it."""
    a = Fr(a)
    if a.denominator != 1:
        raise ValueError('a number that is not whole: %s' % a)
    return str(a.numerator)


def first_move(stmt):
    """(operation, number, twin): the move that starts the solution.  The number of a division carries its sign."""
    tw = UndoTwin(stmt)
    vsd = V.chunks(stmt[1] if tw.vs == 'L' else stmt[2])
    vi, ki = undo_shape(vsd)
    kind = tw.rows[0][0]
    if kind == 'const':
        q = vsd[ki]['c']
        return ('add' if q < 0 else 'sub'), abs(q), tw
    ch = vsd[vi]
    if kind == 'mul':
        return 'mul', Fr(ch['d'] if ch['t'] == 'G' else ch['c'].denominator), tw
    return 'div', (ch['c'] if ch['t'] == 'T' else ch['m']), tw


def move_text(op, a):
    return {'add': 'Add $%s$ to both sides', 'sub': 'Subtract $%s$ from both sides', 'mul': 'Multiply both sides by $%s$', 'div': 'Divide both sides by $%s$'}[op] % a


def move_options(op, n):
    """The four moves a card offers: (key, label, the mistake a wrong pick shows or None for the right one)."""
    a = num_tex(abs(n))
    if op in ('add', 'sub'):
        return [('add', move_text('add', a), None if op == 'add' else 'sameOp'), ('sub', move_text('sub', a), None if op == 'sub' else 'sameOp'),
                ('mul', move_text('mul', a), 'otherKind'), ('div', move_text('div', a), 'otherKind')]
    if n > 0:
        return [('add', move_text('add', a), 'otherKind'), ('sub', move_text('sub', a), 'otherKind'),
                ('mul', move_text('mul', a), None if op == 'mul' else 'mulDiv'), ('div', move_text('div', a), None if op == 'div' else 'mulDiv')]
    if op != 'div' or abs(n) == 1:
        raise ValueError('no four moves to offer')
    return [('add', move_text('add', a), 'otherKind'), ('divAbs', move_text('div', a), 'negLost'),
            ('mul', move_text('mul', num_tex(n)), 'mulDiv'), ('div', move_text('div', num_tex(n)), None)]


def number_after(tw):
    """The number side after the first line of a twin."""
    return tw.rows[0][2 if tw.vs == 'L' else 1][0]['c']


def do_wrongs(stmt):
    base = UndoTwin(stmt)
    right, out = number_after(base), []

    def add(key, val):
        if val != right and all(o[1] != val for o in out):
            out.append((key, val))
    for key in DO_KEYS:
        try:
            r = UndoTwin(stmt, (key, ('step', 0)))
        except (ValueError, ZeroDivisionError):
            continue
        if r.injected_at == 0:
            add(key, number_after(r))
    if right != 0:
        add('opposite', -right)
    return right, out


# =========================================================================================================
# 2. Checking one problem as the page shows it
# =========================================================================================================
def var_side(trees):
    """The chunks of the side that holds the variable in a line, and its shape."""
    try:
        sides = [V.chunks(t) for t in trees]
    except ValueError:
        return None, None
    sd = sides[0] if any(holds(c) for c in sides[0]) else sides[1]
    return sd, undo_shape(sd)


def check_chain(p, wrong_line=None):
    """Every line of an equation's chain against its label.  wrong_line: the step that is meant not to follow (Find the Mistake)."""
    v, bad = p['v'], []
    stem = read(p['stem'])
    sL, sR = V.row_trees(p['start'])
    if not (same(sL, stem[1], v) and same(sR, stem[2], v)):
        bad.append('the first line is not the problem')
    prev = (sL, sR)
    plus = lambda a, b: ('sum', [(1, ('paren', a)), (1, ('paren', b))])
    times = lambda a, k: (lambda env: ev(a, env) * k)
    for i, st in enumerate(p['steps']):
        rL, rR = V.row_trees(st['res'])
        kind, ok, why = st['type'], True, ''
        w = V.row_trees(st['work']) if st['work'] else None
        sd, shape = var_side(prev)
        strict = i != wrong_line
        if kind == 'const':
            op = V.op_of(st['move'], v)
            opv = number(op) if op is not None else None
            if op is None or w is None or opv is None:
                ok, why = False, 'cannot read the label'
            else:
                ok = same(w[0], plus(prev[0], op), v) and same(w[1], plus(prev[1], op), v) and same(rL, w[0], v) and same(rR, w[1], v)
                why = 'not the same operation on both sides'
                if ok and strict and (not shape or shape[1] < 0 or sd[shape[1]]['c'] != -opv):
                    ok, why = False, 'the label does not undo the number that stands with the variable'
        elif kind == 'mul':
            m = re.match(r'^Multiply both sides by \$(\d+)\$\.$', st['move'])
            k = int(m.group(1)) if m else 0
            ok = k > 1 and same(rL, times(prev[0], k), v) and same(rR, times(prev[1], k), v) and (w is None or (same(w[0], rL, v) and same(w[1], rR, v)))
            why = 'not both sides times %s' % k
            if ok and strict:
                ch = sd[shape[0]] if shape else None
                den = None if ch is None else ch['d'] if ch['t'] == 'G' else ch['c'].denominator if ch['t'] == 'T' else None
                if not shape or shape[1] >= 0 or den != k:
                    ok, why = False, 'the multiplier is not the number that divides the piece with the variable, or a number still stands beside it'
                elif '\\dfrac' in st['res']['L']['tex'] + st['res']['R']['tex']:
                    ok, why = False, 'a fraction is left'
                elif w is not None and any(re.match(r'^-\s*\\textcolor', st['work'][sd2]['tex']) for sd2 in ('L', 'R')):
                    ok, why = False, 'the multiplier is written after a minus sign: a negative side goes in parentheses, as in 4 times (-7)'
        elif kind == 'div':
            m = re.match(r'^Divide both sides by \$(.+?)\$\.$', st['move'])
            pv = number(read(m.group(1))) if m else None
            ok = pv not in (None, 0) and same(rL, times(prev[0], 1 / pv), v) and same(rR, times(prev[1], 1 / pv), v) \
                and (w is None or (same(w[0], rL, v) and same(w[1], rR, v)))
            why = 'not both sides divided by %s' % pv
            if ok and strict:
                ch = sd[shape[0]] if shape else None
                front = None if ch is None else ch['c'] if ch['t'] == 'T' else ch['m'] if ch['t'] == 'P' else None
                if not shape or shape[1] >= 0 or front != pv:
                    ok, why = False, 'the divisor is not the number in front of the piece with the variable, or a number still stands beside it'
        elif kind == 'flip':
            ok = same(rL, prev[1], v) and same(rR, prev[0], v) and lin(rL, v) == (1, 0)
            why = 'not the same equation turned around'
        else:
            ok, why = False, 'unknown move'
        if kind in GOAL and st['goal'] not in (GOAL[kind], DO_STEP, st['move']):
            bad.append('line %d has the short label "%s"' % (i + 1, st['goal']))
        if i == wrong_line:
            if ok:
                bad.append('line %d was meant not to follow, but it does' % (i + 1))
        elif not ok:
            bad.append('line %d (%s): %s' % (i + 1, st['move'], why))
        prev = (rL, rR)
    return bad, prev, stem


def eq_skill(stmt):
    """The skill an equation practices, from its shape."""
    tw = UndoTwin(stmt)
    kinds = [r[0] for r in tw.rows]
    moves = [k for k in kinds if k != 'flip']
    sd = V.chunks(stmt[1] if tw.vs == 'L' else stmt[2])
    vi, ki = undo_shape(sd)
    ch = sd[vi]
    if len(moves) == 1:
        if 'flip' in kinds:
            return 'onestep'
        if moves[0] == 'const':
            return 'oneadd'
        return 'negcoef' if moves[0] == 'div' and ch['c'] < 0 else 'onemul'
    if ch['t'] != 'T':
        return 'whole'
    return 'subvar' if ch['c'] < 0 and vi > 0 else 'two'


def check_eq(pid, p, use_sympy):
    """An equation to solve.  Returns a list of what is wrong with it as the page shows it."""
    v, bad = p['v'], list(V.style_lint(p))
    try:
        chain_bad, last, stem = check_chain(p)
        mine = solve(stem, v)
    except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        return ['cannot be read: %s' % e]
    bad += chain_bad
    if use_sympy:
        theirs = V.sympy_solve(stem, v)
        if theirs != mine:
            bad.append('sympy says %s, exact arithmetic says %s' % (theirs, mine))
    if mine[0] != 'one' or p['concl']['kind'] != 'one':
        return bad + ['the equation should have one solution (it has %s)' % mine[0]]
    val = fr(p['concl']['value'])
    if val != mine[1]:
        bad.append('the page answers %s, the solution is %s' % (val, mine[1]))
    if lin(last[0], v) != (1, 0) or lin(last[1], v) != (0, mine[1]):
        bad.append('the last line is not "%s = %s"' % (v, mine[1]))
    ans = read(p['answerTex'])
    if lin(ans[1], v) != (1, 0) or number(ans[2]) != mine[1]:
        bad.append('the answer key line is off: %s' % p['answerTex'])
    ck = p['check']
    if not ck:
        bad.append('no check line')
    else:
        nums = re.findall(r'\$(.+?)\$', ck['line'])
        try:
            x = number(read(nums[0])[2]); lv = number(read(nums[1])); rv = number(read(nums[2]))
            if x != mine[1] or lv != ev(stem[1], {v: x}) or rv != ev(stem[2], {v: x}) or lv != rv:
                bad.append('the check line has the wrong numbers: %s' % ck['line'])
        except (ValueError, IndexError, TypeError):
            bad.append('the check line cannot be read: %s' % ck['line'])
    for st in p['steps']:
        if st['goal'] != GOAL.get(st['type']):
            bad.append('the short label of a "%s" line is "%s"' % (st['type'], st['goal']))
    # the second model: the same moves, the same lines, the same tagged wrong answers
    try:
        base, mine_m = twin_mistakes(stem)
        if [r[0] for r in base.rows] != [s['type'] for s in p['steps']]:
            bad.append('the second model takes other moves: %s' % '>'.join(r[0] for r in base.rows))
        else:
            for i, (r, s) in enumerate(zip(base.rows, p['steps'])):
                rl, rr = V.row_trees(s['res'])
                if not same(rl, lambda e: V.side_val(r[1], e[v]), v) or not same(rr, lambda e: V.side_val(r[2], e[v]), v):
                    bad.append('the second model has another line %d' % (i + 1))
        theirs = [(m['key'], m['at'], ('one', fr(m['value']))) for m in p['mistakes']]
        if theirs != mine_m:
            bad.append('tagged wrong answers differ.\n        page:   %s\n        second: %s' % (theirs, mine_m))
        for key, at, concl in mine_m:
            if concl[1] == mine[1]:
                bad.append('the %s answer is the right answer' % key)
        want = [(True, None)] + [(False, k) for k, _, _ in mine_m] + [(False, None)]
        got = [(g['result']['ok'], g['result']['key']) for g in p['grades']]
        if got != want:
            bad.append('the card grades the right answer, each tagged wrong answer and a far-off number as %s' % got)
        if 'skill' in p and p['skill'] != eq_skill(stem):
            bad.append('skill tag %s does not fit (expected %s)' % (p['skill'], eq_skill(stem)))
    except (ValueError, ZeroDivisionError, KeyError) as e:
        bad.append('the second model cannot read it: %s' % e)
    if p['picks'] is not None or p['prompt'] or p['itemPrompt'] or p['label'] != v + ' =' or p['startLabel'] != 'Start with the equation.' or p['stemHtml'] != '$%s$' % p['stem']:
        bad.append('an equation to solve is shown with the words of another kind of question')
    if p.get('accept') is False:
        bad.append('it is not a problem its pattern %s makes (shape %s)' % (p.get('pat'), p['shape']))
    return bad


def check_move(pid, p, kind):
    """A question that asks for the move ('move') or names the move and asks for the number side after it ('do')."""
    v, bad = p['v'], list(V.style_lint(dict(p, answerTex='')))
    try:
        stem = read(p['stem'])
        mine = solve(stem, v)
        op, n, tw = first_move(stem)
    except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        return ['cannot be read: %s' % e]
    if mine[0] != 'one':
        return ['the equation should have one solution']
    # the page's one line is the first line of the solution
    if len(p['steps']) != 1:
        return bad + ['a question about one move should show one line']
    try:
        chain_bad, last, _ = check_chain(p)
    except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        return ['cannot be read: %s' % e]
    bad += chain_bad
    st, r = p['steps'][0], tw.rows[0]
    rl, rr = last
    if st['type'] != r[0] or not same(rl, lambda e: V.side_val(r[1], e[v]), v) or not same(rr, lambda e: V.side_val(r[2], e[v]), v):
        bad.append('the second model starts with another move (%s)' % r[0])
    written = num_tex(n) if op == 'div' else num_tex(abs(n))
    label = move_text(op, written) + '.'
    if st['move'] != label:
        bad.append('the move is written "%s", expected "%s"' % (st['move'], label))
    ns = 'R' if tw.vs == 'L' else 'L'
    name = {'L': 'left', 'R': 'right'}[ns]
    if p['startLabel'] != 'Start with the equation.':
        bad.append('the first line is called "%s"' % p['startLabel'])
    if kind == 'move':
        moves = [k for k in [x[0] for x in tw.rows] if k != 'flip']
        if len(moves) != 1:
            bad.append('a question that asks for the move needs a one-step equation')
        try:
            opts = move_options(op, n)
        except ValueError as e:
            return bad + ['%s' % e]
        if [(o['key'], o['label'], None if o['ok'] else o['why']) for o in p['options']] != opts:
            bad.append('the four moves differ.\n        page:   %s\n        second: %s' % ([(o['key'], o['label'], o['why']) for o in p['options']], opts))
        right = [o for o in opts if o[2] is None]
        # the move the page calls right is the only one that leaves the variable alone
        alone = []
        for key, lab, _ in opts:
            m = re.match(r'^(Add|Subtract|Multiply both sides by|Divide both sides by) ?\$(-?\d+)\$', lab)
            k = Fr(int(m.group(2)))
            f = {'Add': lambda t: (lambda e: ev(t, e) + k), 'Subtract': lambda t: (lambda e: ev(t, e) - k),
                 'Multiply both sides by': lambda t: (lambda e: ev(t, e) * k), 'Divide both sides by': lambda t: (lambda e: ev(t, e) / k)}[m.group(1)]
            side = stem[1] if tw.vs == 'L' else stem[2]
            if same(f(side), ('sum', [(1, ('var', v))]), v):
                alone.append(key)
        if len(right) != 1 or alone != [right[0][0]]:
            bad.append('the moves that leave %s alone are %s, and the page calls %s right' % (v, alone, [o[0] for o in right]))
        pk = p['picks'] or {}
        if pk.get('ask') != 'Which move gets $%s$ alone?' % v or pk.get('first') is not True or [(o['key'], o['label']) for o in pk.get('options', [])] != [(o[0], o[1]) for o in opts]:
            bad.append('the answers offered on the card are not the four moves')
        a = num_tex(abs(n))
        what = {'add': '$%s$ is subtracted from $%s$' % (a, v), 'sub': '$%s$ is added to $%s$' % (a, v),
                'mul': '$%s$ is divided by $%s$' % (v, a), 'div': '$%s$ is multiplied by $%s$' % (v, num_tex(n))}[op]
        undo = {'add': 'Addition undoes subtraction', 'sub': 'Subtraction undoes addition', 'mul': 'Multiplication undoes division', 'div': 'Division undoes multiplication'}[op]
        c = p['concl']
        if right and (c['kind'] != right[0][0] or c['answer'] != right[0][1] or c['line'] != 'In this equation, %s. %s.' % (what, undo)):
            bad.append('the closing lines are off: %s / %s' % (c['line'], c['answer']))
        if st['goal'] != DO_STEP or st['fade'] != DO_STEP:
            bad.append('the line of a move question is labeled "%s"' % st['goal'])
        want_m = [(o[2], 0, o[0]) for o in opts if o[2] is not None]
        if [(m['key'], m['at'], m.get('pick')) for m in p['mistakes']] != want_m:
            bad.append('the tagged wrong picks differ: %s, expected %s' % (p['mistakes'], want_m))
        if [(g['given'], g['result']['ok'], g['result']['key']) for g in p['grades']] != [(o[0], o[2] is None, o[2]) for o in opts]:
            bad.append('the card grades the four moves as %s' % p['grades'])
        if p['prompt'] not in ('Which move gets $%s$ alone?' % v, '') or p['stemHtml'] != '$%s$ &nbsp; Name the move that gets $%s$ alone.' % (p['stem'], v) \
                or p['itemPrompt'] != 'Choose the move that gets $%s$ alone. Then do the move and fill in the blank.' % v:
            bad.append('the words around a move question are off: %s / %s / %s' % (p['prompt'], p['stemHtml'], p['itemPrompt']))
        if 'skill' in p and p['skill'] != 'inverse':
            bad.append('skill tag %s does not fit (expected inverse)' % p['skill'])
    else:
        right, wrongs = do_wrongs(stem)
        c = p['concl']
        if c['kind'] != 'one' or fr(c['value']) != right or c['side'] != ns:
            bad.append('the page gives the %s side as %s, it is the %s side, %s' % (c['side'], c['value'], ns, right))
        if right.denominator != 1 or abs(right) > MOST_SIDE:
            bad.append('the number side after the move is %s: a whole number up to %d is expected' % (right, MOST_SIDE))
        if [(m['key'], fr(m['value'])) for m in p['mistakes']] != wrongs:
            bad.append('tagged wrong answers differ.\n        page:   %s\n        second: %s' % ([(m['key'], fr(m['value'])) for m in p['mistakes']], wrongs))
        want = [(True, None)] + [(False, k) for k, _ in wrongs] + [(False, None)]
        if [(g['result']['ok'], g['result']['key']) for g in p['grades']] != want:
            bad.append('the card grades the right answer, each tagged wrong answer and a far-off number as %s' % [(g['result']['ok'], g['result']['key']) for g in p['grades']])
        ask = '%s. What is the %s side now?' % (move_text(op, written), name)
        if p['picks'] is not None or p['prompt'] not in (ask, '') or p['stemHtml'] != '$%s$ &nbsp; %s' % (p['stem'], ask) \
                or p['label'] != '\\text{%s side} =' % name.capitalize() or p['answerTex'] != '\\text{%s side} = %s' % (name, num_tex(right)) \
                or p['itemPrompt'] != 'The move is named above the line. Do it to both sides and fill in the blank.':
            bad.append('the words around a do question are off: %s / %s / %s / %s' % (p['prompt'], p['stemHtml'], p['label'], p['answerTex']))
        if st['goal'] != st['move'] or st['fade'] is not None:
            bad.append('the line of a do question should carry the move as its label')
        if 'skill' in p and p['skill'] != 'balance':
            bad.append('skill tag %s does not fit (expected balance)' % p['skill'])
    if p.get('accept') is False:
        bad.append('it is not a problem its pattern %s makes (shape %s)' % (p.get('pat'), p['shape']))
    return bad


CHECK_GOALS = {'inner': ('Work out the parentheses.', 'Work out the top of the fraction.'), 'mult': ('Multiply.', 'Divide.', 'Multiply, then divide.', 'Take the opposite.'),
               'sum': ('Add.', 'Subtract.')}


def put_value(tex, v, a):
    """A side with the value written in parentheses in place of the letter."""
    return re.sub(r'(?<![\\A-Za-z])%s(?![A-Za-z])' % v, lambda m: '(%s)' % num_tex(a), tex)


def squeeze(tex):
    return re.sub(r'\s+|\{\}', '', tex)


def check_check(pid, p):
    """A question that gives a value and asks whether it is a solution."""
    v, bad = p['v'], []
    try:
        stem = read(p['stem'])
        mine = solve(stem, v)
        a = fr(p['value'])
        sides = [V.chunks(stem[1]), V.chunks(stem[2])]
    except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        return ['cannot be read: %s' % e]
    if mine[0] != 'one':
        return ['the equation should have one solution']
    vs = 'L' if number_side(sides[1]) and any(holds(c) for c in sides[0]) else 'R' if number_side(sides[0]) and any(holds(c) for c in sides[1]) else None
    if vs is None or p['side'] != vs:
        return ['a check needs a number alone on one side (the page works out the %s side)' % p['side']]
    side_tree = stem[1] if vs == 'L' else stem[2]
    N = ev(stem[2] if vs == 'L' else stem[1], {})
    total = ev(side_tree, {v: a})
    verdict = total == N
    if verdict != (mine[1] == a):
        bad.append('the two ways to decide disagree: the sides are %s and %s, and the solution is %s' % (total, N, mine[1]))
    if a.denominator != 1 or abs(a) > MOST_VALUE or total.denominator != 1:
        bad.append('the value %s or the side %s is not a whole number of a size for mental arithmetic' % (a, total))
    name, other = ('left', 'right') if vs == 'L' else ('right', 'left')
    stem_side = p['stem'].split('=')[0 if vs == 'L' else 1].strip()
    if p['start']['R'] is not None or squeeze(p['start']['L']['tex']) != squeeze(stem_side):
        bad.append('the first line is not the %s side of the equation' % name)
    if p['startLabel'] != 'Start with the %s side of $%s$.' % (name, p['stem']):
        bad.append('the first line is called "%s"' % p['startLabel'])
    types = [s['type'] for s in p['steps']]
    order = [t for t in ('put', 'inner', 'mult', 'sum') if t in types]
    if types != order or not types or types[0] != 'put':
        bad.append('the lines come in the order %s' % '>'.join(types))
    for i, st in enumerate(p['steps']):
        row = st['res']
        if row['R'] is not None or st['work'] is not None:
            bad.append('line %d of a check should show one side only' % (i + 1)); continue
        try:
            tree = read(row['L']['tex'])
        except ValueError as e:
            bad.append('line %d cannot be read: %s' % (i + 1, e)); continue
        if names(tree):
            bad.append('line %d still has the letter in it' % (i + 1)); continue
        if ev(tree, {}) != total:
            bad.append('line %d has the value %s, the side is %s' % (i + 1, ev(tree, {}), total))
        if st['type'] == 'put':
            if squeeze(row['L']['tex']) != squeeze(put_value(stem_side, v, a)):
                bad.append('the first line is $%s$, expected $%s$' % (row['L']['tex'], put_value(stem_side, v, a)))
            if st['move'] != 'Substitute: write $(%s)$ in place of $%s$.' % (num_tex(a), v) or st['goal'] != 'Substitute the value for $%s$, in parentheses.' % v or st['fade'] is not None:
                bad.append('the label of the first line is off: %s' % st['move'])
        else:
            goals = CHECK_GOALS.get(st['type'], ())
            if st['goal'] not in goals or st['fade'] != st['goal'] or not st['move'].startswith(st['goal'][:-1] + ': $') or not st['move'].endswith('$.'):
                bad.append('the label of line %d is off: %s / %s' % (i + 1, st['move'], st['goal']))
            said = (re.findall(r'\$([^$]+)\$', st['move']) or [''])[0].split('=')[0]
            if st['type'] == 'sum':
                want_goal = 'Subtract.' if ' - ' in said else 'Add.'
            elif st['type'] == 'mult':
                div, prod = '\\div' in said, re.search(r'\d\(', said) is not None
                want_goal = 'Multiply, then divide.' if div and prod else 'Divide.' if div else 'Multiply.' if prod else 'Take the opposite.'
            else:
                want_goal = st['goal']
            if st['goal'] != want_goal:
                bad.append('line %d is labeled "%s", and what it does is "%s"' % (i + 1, st['goal'], want_goal))
            for tex in re.findall(r'\$([^$]+)\$', st['move']):
                try:
                    t = read(tex)
                    if not (isinstance(t, tuple) and t[0] == 'eq') or ev(t[1], {}) != ev(t[2], {}):
                        bad.append('the label of line %d states $%s$, which is not true' % (i + 1, tex))
                except (ValueError, ZeroDivisionError) as e:
                    bad.append('the label of line %d cannot be read: %s' % (i + 1, e))
    if p['steps']:
        try:
            last = read(p['steps'][-1]['res']['L']['tex'])
            if number(last) != total or len(p['steps'][-1]['res']['L']['pieces']) != 1 or not re.fullmatch(r'-?\d+', squeeze(p['steps'][-1]['res']['L']['tex'])):
                bad.append('the last line is not the number %s' % total)
        except ValueError:
            pass
    c = p['concl']
    xv = '$%s = %s$' % (v, num_tex(a))
    line = 'The %s side is $%s$ and the %s side is $%s$. ' % (name, num_tex(total), other, num_tex(N)) \
        + ('The two sides are equal, so %s is a solution.' % xv if verdict else 'The two sides are not equal, so %s is not a solution.' % xv)
    if c['kind'] != ('yes' if verdict else 'no') or c['answer'] != (YES if verdict else NO) or c['line'] != line:
        bad.append('the closing lines are off: %s / %s' % (c['line'], c['answer']))
    pk = p['picks'] or {}
    if pk.get('ask') != 'Is %s a solution of $%s$?' % (xv, p['stem']) or pk.get('first') is not False or [(o['key'], o['label']) for o in pk.get('options', [])] != [('yes', YES), ('no', NO)]:
        bad.append('the answers offered on the card are not yes and no')
    want_m = [('checkSlip', 0, 'no' if verdict else 'yes')]
    if [(m['key'], m['at'], m.get('pick')) for m in p['mistakes']] != want_m:
        bad.append('the tagged wrong pick is %s, expected %s' % (p['mistakes'], want_m))
    if [(g['given'], g['result']['ok'], g['result']['key']) for g in p['grades']] != [('yes', verdict, None if verdict else 'checkSlip'), ('no', not verdict, 'checkSlip' if verdict else None)]:
        bad.append('the card grades yes and no as %s' % p['grades'])
    if p['prompt'] not in ('Is %s a solution of this equation?' % xv, '') or p['stemHtml'] != 'Is %s a solution of $%s$?' % (xv, p['stem']) \
            or p['itemPrompt'] != 'Fill in each blank. Then choose an answer under the last line.' or p['answerTex'] is not None:
        bad.append('the words around a check are off: %s / %s' % (p['prompt'], p['stemHtml']))
    if 'skill' in p and p['skill'] != 'check':
        bad.append('skill tag %s does not fit (expected check)' % p['skill'])
    if p.get('accept') is False:
        bad.append('it is not a problem its pattern %s makes (shape %s)' % (p.get('pat'), p['shape']))
    return bad


def check_problem(pid, p, use_sympy):
    if p['kind'] == 'eq':
        return check_eq(pid, p, use_sympy)
    if p['kind'] in ('move', 'do'):
        return check_move(pid, p, p['kind'])
    if p['kind'] == 'check':
        return check_check(pid, p)
    return ['an unknown kind of question: %s' % p['kind']]


# =========================================================================================================
# 3. Word problems
# =========================================================================================================
GERUND = {'add': 'Adding $%s$ to both sides', 'sub': 'Subtracting $%s$ from both sides', 'mul': 'Multiplying both sides by $%s$', 'div': 'Dividing both sides by $%s$'}


def check_word(C, D, P):
    items, src_items = D['word']['items'], C.WORD['items']
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    want_tabs = [ln['tab'] for ln in C.LEARN for _ in range(2)]
    if [tab_of.get(q['skill']) for q in items] != want_tabs:
        fail('Word Problems needs two problems for each skill tab, in the order of the tabs (now: %s)' % [tab_of.get(q['skill']) for q in items])
    kinds = []
    for q, w in zip(items, src_items):
        p, qid = P[q['id']], q['id']
        v, kind = p['v'], p['kind']
        kinds.append(kind)
        stem = read(p['stem'])
        sol = solve(stem, v)[1]
        src_nums = sorted(Fr(x) for x in re.findall(r'\d+(?:\.\d+)?', q['src']))
        plain_num = lambda t: Fr(t) if re.fullmatch(r'-?\d+(?:\.\d+)?', t.strip()) else None
        for part in ('story', 'let', 'setup', 'answer'):
            if re.search(r'\d', re.sub(r'\$[^$]*\$', ' ', q[part])):
                fail('%s %s: a number is written outside the math marks' % (qid, part))
        if p['prompt'] != '':
            fail('%s: a story asks its own question, and the card adds "%s"' % (qid, p['prompt']))
        if p['picks'] is not None:
            if q['label'].strip():
                fail('%s: a problem with answers to choose from has no answer box to name' % qid)
        else:
            if not q['label'].strip() or '$' in q['label']:
                fail('%s: the answer box needs a plain name' % qid)
            let_words = set(re.findall(r'[a-z]+', (q['let'] + ' ' + q['story']).lower()))
            for word in re.findall(r'[a-z]+', q['label'].lower()):
                if word not in ('in', 'of', 'the', 'a', 'on') and word not in let_words:
                    fail('%s: the answer box asks for "%s", and neither the story nor the line "%s" names it' % (qid, q['label'], q['let']))
                    break
        # the story: its numbers are the numbers of the problem, once each
        story_spans = re.findall(r'\$([^$]*)\$', q['story'])
        story_nums = [plain_num(t) for t in story_spans]
        if None in story_nums:
            fail('%s story: only plain numbers belong in the story (found $%s$)' % (qid, story_spans[story_nums.index(None)]))
            continue
        plain = re.sub(r'\$[^$]*\$', ' ', q['story'])
        for words, value in sorted(w.get('words', {}).items()):
            hits = len(re.findall(r'\b%s\b' % re.escape(words), plain))
            if not hits:
                fail('%s story: the words "%s" are not in the story' % (qid, words))
            story_nums += [Fr(value)] * hits
        if sorted(story_nums) != src_nums:
            fail('%s: the story has the numbers %s and the problem has %s' % (qid, [str(x) for x in sorted(story_nums)], [str(x) for x in src_nums]))
        if not q['story'].rstrip().endswith('?'):
            fail('%s story: it should end with the question' % qid)
        if not q['let'].startswith('Let $%s$ be ' % v) or q['let'].count('$') != 2:
            fail('%s: the first line should read "Let $%s$ be ..."' % (qid, v))
        for t in re.findall(r'\$([^$]*)\$', q['setup']):
            if t.strip() == v:
                continue
            if plain_num(t) is not None:
                if plain_num(t) not in src_nums:
                    fail('%s setup: the number $%s$ is not in the problem' % (qid, t))
            elif not V.piece_of(t, p['stem']):
                fail('%s setup: $%s$ is not a piece of the equation $%s$' % (qid, t, p['stem']))
        # the closing sentence
        env = {v: fr(p['value']) if kind == 'check' else sol}
        try:
            also = [Fr(eval(e, {'__builtins__': {}}, dict(env))) for e in w.get('also', [])]
        except Exception as e:
            fail('%s: a formula in "also" cannot be worked out (%s)' % (qid, e)); continue
        ans_nums = []
        for t in re.findall(r'\$([^$]*)\$', q['answer']):
            if plain_num(t) is not None:
                ans_nums.append(plain_num(t))
            elif squeeze(t) == squeeze('%s = %s' % (v, sol)):
                ans_nums.append(sol)
            elif not V.piece_of(t, p['stem']):
                fail('%s answer: $%s$ is not a piece of the equation $%s$' % (qid, t, p['stem']))
        allowed = set(src_nums) | set(also) | {sol}
        if kind == 'eq':
            first = sol
        elif kind == 'do':
            first = do_wrongs(stem)[0]
            allowed.add(first)
        elif kind == 'move':
            op, n, _ = first_move(stem)
            first = None
            if GERUND[op] % (num_tex(n) if op == 'div' else num_tex(abs(n))) not in q['answer']:
                fail('%s: the closing sentence should name the move, "%s"' % (qid, GERUND[op] % (num_tex(n) if op == 'div' else num_tex(abs(n)))))
            if sol not in ans_nums:
                fail('%s: the closing sentence should name the number the move finds, %s' % (qid, sol))
        else:
            a = fr(p['value'])
            side = stem[1] if p['side'] == 'L' else stem[2]
            total, N = ev(side, {v: a}), ev(stem[2] if p['side'] == 'L' else stem[1], {})
            first = None
            allowed.add(total)
            says_not = ' is not a solution' in q['answer']
            if says_not == (total == N) or (not says_not and ' is a solution' not in q['answer']):
                fail('%s: the closing sentence should say that the number %s a solution' % (qid, 'is' if total == N else 'is not'))
            if total not in ans_nums or a not in ans_nums:
                fail('%s: the closing sentence should name the value %s and what the side comes to, %s' % (qid, a, total))
        if first is not None and (not ans_nums or ans_nums[0] != first):
            fail('%s: the closing sentence should name the answer, %s, first (it has %s)' % (qid, first, [str(x) for x in ans_nums]))
        for x in ans_nums:
            if x not in allowed:
                fail('%s: the closing sentence has the number %s, which is neither the answer, a number of the story, nor a value listed in "also"' % (qid, x))
        for x, e in zip(also, w.get('also', [])):
            if x not in ans_nums:
                fail('%s: "also" lists %s = %s, which the closing sentence does not name' % (qid, e, x))
    if D['word']['mode'] != 'one':
        fail('the word problems of this sheet have one answer each: set mode to "one"')
    print('word problems: %d stories, each tied to its equation (numbers, setup line, closing sentence); kinds %s' % (len(items), ', '.join(kinds)))


# =========================================================================================================
# 4. The whole sheet
# =========================================================================================================
def check_num(q, src):
    """An opening question with a plain number answer: the builder's answer against this file's own."""
    kind = src['check'][0]
    if kind == 'sum':
        truth = Fr(src['check'][1]) + Fr(src['check'][2])
        want_tex = [r'%d + %d' % (src['check'][1], src['check'][2]), r'%d - %d' % (src['check'][1], -src['check'][2])]
        wrongs = {'sumSign': -(abs(Fr(src['check'][1])) + abs(Fr(src['check'][2]))), 'opposite': -truth}
    elif kind == 'quotient':
        truth = Fr(src['check'][1], src['check'][2])
        want_tex = [r'%d \div %d' % (src['check'][1], src['check'][2])]
        wrongs = {'prodSign': -truth}
    elif kind == 'value':
        tree = read(src['check'][1])
        truth = ev(tree, {src['check'][2]: Fr(src['check'][3])})
        want_tex = [src['check'][1]]
        wrongs = {}
        if '$%s$ is $%d$' % (src['check'][2], src['check'][3]) not in q['prompt']:
            fail('%s: the prompt should give the value of the letter' % q['id'])
    else:
        fail('%s: an unknown kind of opening question' % q['id']); return
    if q['tex'] not in want_tex:
        fail('%s: the card shows $%s$, and the question is about %s' % (q['id'], q['tex'], want_tex[0]))
    if fr([q['answer']['n'], q['answer']['d']]) != truth:
        fail('%s: the answer is %s' % (q['id'], truth))
    for wv in q['wrongs']:
        got = fr([wv['value']['n'], wv['value']['d']])
        if wv['key'] not in wrongs or got != wrongs[wv['key']] or got == truth:
            fail('%s: the wrong answer tagged %s is not what that mistake gives' % (q['id'], wv['key']))
    last = re.findall(r'\$([^$]+)\$', q['steps'][-1])
    if not last or number(read(last[-1])) != truth:
        fail('%s: the last step should end with the answer, %s' % (q['id'], truth))


def main(args, C, sheet_dir):
    quick, pin = '--quick' in args, '--pin' in args
    n = C.SHEET['number']
    V.check_next(C)
    out_dir = os.path.join(HERE, 'out')
    page_path = args[args.index('--page') + 1] if '--page' in args else os.path.join(out_dir, series.file_name(n))
    data_path = args[args.index('--data') + 1] if '--data' in args else os.path.join(out_dir, os.path.basename(sheet_dir.rstrip('/')) + '-data.json')
    with open(page_path, encoding='utf-8') as f:
        page = f.read()
    D = json.loads(re.search(r'window\.AF_DATA = (.*?);\n</script>', page, flags=re.S).group(1).replace('<\\/', '</'))
    if '--page' in args and '--data' not in args:     # a page checked on its own carries its data inside
        data_path = '/tmp/af-verify-data-%d.json' % os.getpid()
        with open(data_path, 'w', encoding='utf-8') as f:
            json.dump(D, f)
    else:
        with open(data_path, encoding='utf-8') as f:
            if json.load(f) != D:
                fail('the data file beside the page is not the data inside the page: rebuild')
    cmd = [V.node_bin(), os.path.join(HERE, 'tools', 'dump_first.js'), data_path, '12' if quick else '40', '150' if quick else '2000']
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    env = dict(os.environ, AF_TYPED=json.dumps({'reads': [[t, v] for t, v, _ in V.TYPED_READS],
                                                'matches': [[t, list(map(int, tg.split('/')))] for t, tg, _ in V.TYPED_MATCHES]}))
    ran = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if ran.returncode:
        why = [x for x in ran.stderr.splitlines() if x.strip() and not x.startswith('    at ')]
        fail('the page\'s own model stopped while working the sheet out: %s' % (' / '.join(why[-3:])[:300] or 'no message'))
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for msg in V.FAILS:
            print('  - ' + msg)
        sys.exit(1)
    dump = json.loads(ran.stdout)
    P = dump['problems']
    if dump['keys'] != UNDO_KEYS or dump['doKeys'] != DO_KEYS:
        fail('the page tries the named mistakes in the order %s and %s' % (dump['keys'], dump['doKeys']))
    if dump['goal'] != GOAL or dump['doStep'] != DO_STEP or dump['txt'] != TXT:
        fail('the short labels of the moves or the model\'s own wording changed: %s / %s / %s' % (dump['goal'], dump['doStep'], dump['txt']))

    # ---- every problem printed on the sheet
    n_bad, by_kind = 0, {}
    for pid, p in sorted(P.items()):
        by_kind[p['kind']] = by_kind.get(p['kind'], 0) + 1
        bad = check_problem(pid, p, True)
        for b in bad:
            fail('%s  %s: %s' % (pid, p['src'], b))
        n_bad += bool(bad)
    print('problems on the sheet: %d checked line by line, with sympy and with the second model (%s); %d with a problem'
          % (len(P), ', '.join('%d %s' % (c, k) for k, c in sorted(by_kind.items())), n_bad))

    # ---- blanks
    nb, n_tries = 0, 0
    items = {it['id']: it for ln in D['learn'] for it in ln['faded'] + ln['quick']}
    for b in dump['blanks']:
        p = P[b['id']]
        v = p['v']
        got = (fr(b['value']['c']), fr(b['value']['k']))
        theirs = [(w['key'], (fr(w['value']['c']), fr(w['value']['k']))) for w in b['wrong']]
        try:
            piece = read(p['steps'][b['step']]['res'][b['side']]['pieces'][b['idx']])
            if p['kind'] == 'check':
                if b['side'] != 'L' or names(piece):
                    raise ValueError('a blank of a check holds a number of the side that is worked out')
                value = (Fr(0), ev(piece, {}))
                wrong = [('opposite', (Fr(0), -value[1]))] if value[1] != 0 and b['step'] > 0 else []
            else:
                value, wrong = twin_blank(read(p['stem']), b['step'], b['side'], b['idx'])
                wrong = [w for w in wrong if p['kind'] == 'eq' or w[0] in DO_KEYS + ['opposite']]
                if p['kind'] != 'eq' and b['step'] != 0:
                    raise ValueError('a question about one move has one line')
        except (ValueError, IndexError, KeyError) as e:
            fail('%s blank %d: the second model cannot find it (%s)' % (b['id'], b['k'], e)); continue
        if got != value or lin(piece, v) != value:
            fail('%s blank %d: expects %s, the line shows %s, the second model has %s' % (b['id'], b['k'], got, lin(piece, v), value))
        if theirs != wrong:
            fail('%s blank %d: tagged wrong entries differ.\n        page:   %s\n        second: %s' % (b['id'], b['k'], theirs, wrong))
        if value == (1, 0):
            fail('%s blank %d: the blank holds the variable alone, which gives nothing to work out' % (b['id'], b['k']))
        want = [(True, None)] + [(False, k) for k, _ in wrong] + [(False, None)]
        if [(t['result']['ok'], t['result']['key']) for t in b['tries']] != want:
            fail('%s blank %d: the entries %s are graded %s' % (b['id'], b['k'], [t['text'] for t in b['tries']], [(t['result']['ok'], t['result']['key']) for t in b['tries']]))
        n_tries += len(b['tries'])
        nb += 1
    for it in items.values():
        p = P[it['id']]
        has_pick = 'concl' in it['blanks']
        if has_pick != (p['picks'] is not None):
            fail('%s: %s' % (it['id'], 'the item asks for an answer to pick, and the problem has none' if has_pick else 'the problem has an answer to pick, and the item does not ask for it'))
        places = [tuple(b) for b in it['blanks'] if b != 'concl']
        if len(set(places)) != len(places) or not places:
            fail('%s: an item needs at least one blank, each in its own place' % it['id'])
        if p['kind'] == 'eq' and {b[0] for b in places} != set(i for i, s in enumerate(p['steps']) if s['type'] != 'flip') - ({len(p['steps']) - 1} if p['steps'][-1]['type'] == 'flip' and False else set()) \
                and {b[0] for b in places} != set(range(len(p['steps']))):
            fail('%s: each line of the solution should have a blank (blanks on lines %s of %d)' % (it['id'], sorted({b[0] + 1 for b in places}), len(p['steps'])))
    print('blanks: %d checked against the line they sit in and against the second model; %d entries graded' % (nb, n_tries))

    # ---- Find the Mistake
    lines_at, right_pos, longest = [], [], 0
    for f in dump['find']:
        p = dict(P[f['id']])
        if p['kind'] != 'eq':
            fail('%s: Find the Mistake takes an equation to solve' % f['id']); continue
        ch = f['chain']
        p.update(steps=ch['steps'], start=ch['start'])
        wl = f['wrongLine']
        try:
            bad, last, stem = check_chain(p, wrong_line=wl)
        except (ValueError, ZeroDivisionError) as e:
            fail('%s: cannot be read: %s' % (f['id'], e)); continue
        for b in bad:
            fail('%s: %s' % (f['id'], b))
        truth = solve(stem, p['v'])
        said = (ch['concl']['kind'], fr(ch['concl']['value']))
        if said == truth:
            fail('%s: the solution with the mistake still reaches the right answer' % f['id'])
        if said[0] != 'one' or solve(('eq', last[0], last[1]), p['v']) != said or lin(last[0], p['v']) != (1, 0):
            fail('%s: the last line and the answer do not agree' % f['id'])
        tw = UndoTwin(read(P[f['id']]['stem']), (f['inj']['key'], f['inj']['at']))
        if tw.injected_at != wl or tw.concl != said or [r[0] for r in tw.rows] != [s['type'] for s in ch['steps']]:
            fail('%s: the second model puts the mistake at %s with answer %s' % (f['id'], tw.injected_at, tw.concl))
        item = [x for x in D['find'] if x['id'] == f['id']][0]
        if item['choices'].count(item['inj']['key']) != 1 or len(set(item['choices'])) != len(item['choices']) or len(item['choices']) != 4:
            fail('%s: the four choices must be different and hold the right one once' % f['id']); continue
        # a wrong choice must not describe the wrong line too: that mistake, made at this line, gives another line
        for key in item['choices']:
            if key == item['inj']['key'] or key not in UNDO_KEYS:
                continue
            try:
                other = UndoTwin(read(P[f['id']]['stem']), (key, ('step', wl)))
            except (ValueError, ZeroDivisionError):
                continue
            if other.injected_at == wl and len(other.rows) > wl and all(
                    V.side_val(other.rows[wl][i], x) == V.side_val(tw.rows[wl][i], x) for i in (1, 2) for x in (Fr(2), Fr(-5), Fr(7, 3))):
                fail('%s: the choice "%s" describes the wrong line as well as "%s" does' % (f['id'], key, item['inj']['key']))
        lines_at.append(wl)
        right_pos.append(item['choices'].index(item['inj']['key']))
        texts = [C.MISTAKES[k][1] for k in item['choices']]
        if len(texts[right_pos[-1]]) == max(len(t) for t in texts):
            longest += 1
    if len(set(lines_at)) < 3:
        fail('Find the Mistake: the wrong line sits in the same place too often: %s' % lines_at)
    if any(right_pos.count(x) > 2 for x in set(right_pos)):
        fail('Find the Mistake: the right choice sits in the same place more than twice: %s' % right_pos)
    if longest > 1:
        fail('Find the Mistake: the right choice is the longest of its four in %d items; once at most' % longest)
    print('Find the Mistake: %d solutions; wrong line on lines %s; right choice in places %s, the longest of its four %d time(s)'
          % (len(dump['find']), [x + 1 for x in lines_at], [x + 1 for x in right_pos], longest))

    # ---- fresh problems: a full check of a sample, then the answers of thousands
    ns = nsbad = 0
    for name, sample in sorted(dump['samples'].items()):
        if name[:2] not in C.PATTERN_SKILL:
            fail('the pattern %s has no skill in PATTERN_SKILL' % name); continue
        skill = C.PATTERN_SKILL[name[:2]]
        for p in sample:
            p = dict(p, skill=skill, pat=name)
            bad = check_problem(name, p, False)
            ns += 1
            if bad:
                nsbad += 1
                if nsbad <= 12:
                    fail('fresh %s  %s: %s' % (name, p['src'], bad[0]))
    if nsbad > 12:
        fail('... and %d more fresh problems with a problem' % (nsbad - 12))
    total = 0
    for name, run in sorted(dump['runs'].items()):
        distinct, verdicts = set(), set()
        for kind, stem, v, ans, extra in run['lines']:
            total += 1
            distinct.add((stem, str(extra)))
            try:
                tree = read(stem)
                mine = solve(tree, v)
                if mine[0] != 'one':
                    fail('fresh %s  %s: not one solution' % (name, stem)); break
                x, want = mine[1], run['ans']
                if kind == 'eq':
                    clean = fr(ans) == x and ((want == 'int' and x.denominator == 1 and x != 0 and abs(x) <= 40)
                                              or (want == 'frac' and 1 < x.denominator <= 9 and abs(x.numerator) <= 30))
                elif kind == 'do':
                    right = do_wrongs(tree)[0]
                    clean = want == 'side' and fr(ans) == right and right.denominator == 1 and abs(right) <= MOST_SIDE
                elif kind == 'move':
                    op, n2, _ = first_move(tree)
                    clean = want == 'pick' and [o[0] for o in move_options(op, n2) if o[2] is None] == [ans]
                else:
                    a = fr(extra)
                    sides = [V.chunks(tree[1]), V.chunks(tree[2])]
                    side = tree[1] if number_side(sides[1]) else tree[2]
                    tot = ev(side, {v: a})
                    clean = want == 'pick' and ans == ('yes' if a == x else 'no') and tot.denominator == 1 and abs(a) <= MOST_VALUE
                    verdicts.add(ans)
            except (ValueError, ZeroDivisionError) as e:
                fail('fresh %s  %s: cannot be worked out (%s)' % (name, stem, e)); break
            if not clean:
                fail('fresh %s  %s: the answer %s is not right, or not the promised kind (%s)' % (name, stem, ans, run['ans'])); break
            if re.search(r'\d{4}|\.\d', stem):
                fail('fresh %s  %s: a number is too long, or a decimal' % (name, stem)); break
        if len(distinct) < (8 if quick else 15):
            fail('fresh %s: only %d different problems in %d runs' % (name, len(distinct), len(run['lines'])))
        if name.startswith('ck') and verdicts != {'yes', 'no'}:
            fail('fresh %s: the values to check should sometimes be solutions and sometimes not (now %s)' % (name, sorted(verdicts)))
    print('fresh problems: %d checked in full (%d with a problem), %d more answered from the printed problem; %d patterns' % (ns, nsbad, total, len(dump['runs'])))

    # ---- how a typed answer is read, and when a typed number counts as the answer
    for (text, v, want), got in zip(V.TYPED_READS, dump['typed']['reads']):
        mine = None if got is None else (str(fr(got['c'])), str(fr(got['k'])))
        if mine != want:
            fail('typed %r (variable %s) is read as %s, expected %s' % (text, v, mine, want))
    for (text, target, want), got in zip(V.TYPED_MATCHES, dump['typed']['matches']):
        if got != want:
            fail('typed %r for the answer %s: %s, expected %s' % (text, target, 'accepted' if got else 'not accepted', 'accepted' if want else 'not accepted'))
    print('typed answers: %d readings and %d matches agree with the table' % (len(V.TYPED_READS), len(V.TYPED_MATCHES)))

    # ---- the opening questions with a plain number answer
    for q, src in zip(D['prereq'], C.PREREQ):
        if q['kind'] == 'num':
            check_num(q, src)

    # ---- tags
    skills = {k: sid for k, sid, _, _, _ in C.SKILLS}
    questions = [(q['id'], q['skill']) for q in D['prereq']] + [(it['id'], it['skill']) for ln in D['learn'] for it in ln['faded'] + ln['quick']] \
        + [(q['id'], q['skill']) for s in D['sets'] for q in s['items']] + [(q['id'], q['skill']) for q in D['find'] + D['exit']] \
        + [(q['id'], q['skill']) for q in (D.get('word') or {'items': []})['items']]
    for qid, sk in questions:
        if sk not in skills:
            fail('%s has no skill tag in the table (%r)' % (qid, sk))
    if len(set(q for q, _ in questions)) != len(questions):
        fail('two questions share an id')
    for ids, what in ((list(skills.values()), 'skill'), ([m[0] for m in C.MISTAKES.values()], 'mistake')):
        if len(set(ids)) != len(ids):
            fail('two %s tags share an id' % what)
        for i in ids:
            if not re.match(r'^[a-z0-9]+(?:[-.][a-z0-9]+)*$', i):
                fail('%s tag id %r is not lower-case words joined by hyphens or dots' % (what, i))
    used = set()
    for p in list(P.values()) + [x for sample in dump['samples'].values() for x in sample]:
        used |= {mk['key'] for mk in p['mistakes']}
    for b in dump['blanks']:
        used |= {w['key'] for w in b['wrong']}
    used |= {k for f in D['find'] for k in f['choices']} | {w['key'] for q in D['prereq'] if q['kind'] == 'num' for w in q['wrongs']}
    for k in sorted(used - set(C.MISTAKES)):
        fail('the mistake %r has no tag in the table' % k)
    for k in sorted(set(C.MISTAKES) - used - {'unclassified'}):
        fail('the mistake tag %r is in the table but nothing on the sheet can produce it' % k)
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    for s in D['sets']:
        tab_skills = {k for k, tab in tab_of.items() if tab == s['key']}
        if tab_skills and any(q['skill'] not in tab_skills for q in s['items']):
            fail('set %s holds a problem tagged for another tab' % s['key'])
        if tab_skills and {q['skill'] for q in s['items']} != tab_skills:
            fail('set %s does not practice every skill of its tab (missing %s)' % (s['key'], sorted(tab_skills - {q['skill'] for q in s['items']})))
    for ln in D['learn']:
        tab_skills = {k for k, tab in tab_of.items() if tab == ln['tab']}
        if any(it['skill'] not in tab_skills for it in ln['faded'] + ln['quick']):
            fail('%s: a faded example or Quick Check question is tagged for another tab' % ln['tab'])
        if {it['skill'] for it in ln['quick']} != tab_skills:
            fail('%s: the Quick Check does not touch every skill of the tab (missing %s)' % (ln['tab'], sorted(tab_skills - {it['skill'] for it in ln['quick']})))
    # the ids against the shared lists
    shared = os.environ.get('AF_SHARED', '/mnt/project-files/diagnostic-platform')
    if os.path.exists(os.path.join(shared, 'skill-map.json')) and os.path.exists(os.path.join(shared, 'mistakes.json')):
        with open(os.path.join(shared, 'skill-map.json'), encoding='utf-8') as f:
            text = f.read()
        known_skills = set(re.findall(r'"id":\s*"([a-z0-9-]+)"', text))
        with open(os.path.join(shared, 'mistakes.json'), encoding='utf-8') as f:
            ml = json.load(f)
        known = {m['id'] for m in ml['mistakes']} | {t['id'] if isinstance(t, dict) else t for t in ml['types']} | {'unclassified'}
        for k, sid in skills.items():
            if sid not in known_skills:
                fail('skill id "%s" is not in the skill map' % sid)
        new = set(getattr(C, 'NEW_MISTAKES', []))
        for mid in sorted(m[0] for m in C.MISTAKES.values()):
            if mid in known:
                if mid in new:
                    note('the mistake id "%s" is now in the shared list: take it out of NEW_MISTAKES' % mid)
            elif mid not in new:
                fail('mistake id "%s" is not in the shared list and is not listed in NEW_MISTAKES' % mid)
        for mid in sorted(new - {m[0] for m in C.MISTAKES.values()}):
            fail('NEW_MISTAKES lists "%s", which the tag table does not use' % mid)
        for mid in sorted(new ^ set(getattr(C, 'NEW_MISTAKE_TEXT', {}))):
            fail('NEW_MISTAKES and NEW_MISTAKE_TEXT do not name the same ids ("%s")' % mid)
        for mid, (label, what, gap) in sorted(getattr(C, 'NEW_MISTAKE_TEXT', {}).items()):
            if gap not in known_skills:
                fail('NEW_MISTAKE_TEXT: "%s" points to the skill "%s", which is not in the skill map' % (mid, gap))
        print('shared lists: every skill id is in the skill map; every mistake id is in the mistake list or proposed in NEW_MISTAKES (%d)' % len(new))
    else:
        note('the shared skill map and mistake list are not on this machine: the ids were not compared with them')
    print('tags: %d questions, each with a skill tag; %d mistake tags in use' % (len(questions), len(used)))

    # ---- counts, repeats, and how often the right answer is in one place
    for s in D['sets']:
        if len(s['items']) != 25:
            fail('set %s has %d problems, not 25' % (s['key'], len(s['items'])))
    if len(D['exit']) != 10 or len(D['find']) != 5 or len(D['prereq']) != 3:
        fail('expected 10 Exit Ticket problems, 5 Find the Mistake and 3 opening questions')
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('%s needs 2 faded examples and 8 Quick Check questions' % ln['tab'])
        if ln['faded'] and not ln['faded'][0].get('work'):
            fail('%s: the first faded example of a tab shows the line of arithmetic above each result' % ln['faded'][0]['id'])
        for it in ln['quick']:
            if it.get('work'):
                fail('%s: a Quick Check does not show the line of arithmetic above a result' % it['id'])
    if {q['skill'] for q in D['exit']} != {k for k, tab in tab_of.items() if tab}:
        fail('the Exit Ticket should touch every skill of the sheet')
    seen = {}
    for pid, p in P.items():
        if pid.startswith(('p-', 'exit-', 'find-', 'word-')) or re.match(r's\d-[fqw]', pid):
            key = re.sub(r'^(move|do|check):\s*', '', p['src']) if p['kind'] != 'check' else p['src']
            if key in seen:
                fail('the same equation appears twice: %s (%s and %s)' % (p['src'], seen[key], pid))
            seen[key] = pid
    for group, ids in [('the Quick Check of %s' % ln['tab'], [it['id'] for it in ln['quick']]) for ln in D['learn']] \
            + [('set %s' % s['key'], [q['id'] for q in s['items']]) for s in D['sets']] + [('the Exit Ticket', [q['id'] for q in D['exit']])]:
        yn = [P[i]['concl']['kind'] for i in ids if P[i]['kind'] == 'check']
        if len(yn) >= 4 and not (0.35 <= yn.count('yes') / len(yn) <= 0.65):
            fail('%s: %d of %d values to check are solutions; about half is expected' % (group, yn.count('yes'), len(yn)))
        mv = [P[i]['concl']['kind'] for i in ids if P[i]['kind'] == 'move']
        if len(mv) >= 5 and max(mv.count(k) for k in set(mv)) > 0.5 * len(mv):
            fail('%s: one move is the right answer in more than half of the move questions (%s)' % (group, {k: mv.count(k) for k in sorted(set(mv))}))
        run, worst = 1, 1
        for a, b in zip(yn, yn[1:]):
            run = run + 1 if a == b else 1
            worst = max(worst, run)
        if worst > 3:
            fail('%s: the same answer, yes or no, is right %d times in a row' % (group, worst))

    # ---- word problems
    if D.get('word'):
        check_word(C, D, P)

    # ---- formulas in the lesson text
    static = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)
    forms = set(re.findall(r'\$([^$]+)\$', static))

    def data_strings(node, key=''):
        if isinstance(node, str):
            if key != 'src':
                forms.update(re.findall(r'\$([^$]+)\$', node))
        elif isinstance(node, dict):
            for k2, v2 in node.items():
                data_strings(v2, k2)
        elif isinstance(node, list):
            for v2 in node:
                data_strings(v2, key)
    data_strings(D)
    n_eq = 0
    for tex in sorted(forms):
        try:
            tree = read(tex)
        except ValueError as e:
            fail('formula $%s$ cannot be read: %s' % (tex, e)); continue
        if not (isinstance(tree, tuple) and tree[0] in ('eq', 'ne')):
            continue
        n_eq += 1
        claim = C.FORMULAS.get(tex)
        if claim is None:
            fail('formula $%s$ is in the lesson text but not in the FORMULAS table' % tex); continue
        vs = sorted(names(tree[1]) | names(tree[2]))
        if claim in ('true', 'false'):
            if vs or (ev(tree[1], {}) == ev(tree[2], {})) != (claim == 'true'):
                fail('formula $%s$ is not %s' % (tex, claim))
        elif claim != 'given':
            base = read(claim[1])
            bv = sorted(names(base[1]) | names(base[2]))[0]
            if claim[0] == 'solves':
                if lin(tree[1], bv) != (1, 0) or solve(base, bv) != ('one', number(tree[2])):
                    fail('formula $%s$ does not solve $%s$' % (tex, claim[1]))
            elif (solve(tree, bv) == solve(base, bv)) != (claim[0] == 'same'):
                fail('formula $%s$ should %s $%s$' % (tex, 'match' if claim[0] == 'same' else 'differ from', claim[1]))
    for tex in C.FORMULAS:
        if tex not in forms:
            fail('FORMULAS lists $%s$, which is not in the lesson text' % tex)
    said = [htmllib.unescape(re.sub(r'<[^>]+>', '', static))]

    def said_strings(node):
        if isinstance(node, str):
            said.append(node)
        elif isinstance(node, dict):
            for v2 in node.values():
                said_strings(v2)
        elif isinstance(node, list):
            for v2 in node:
                said_strings(v2)
    said_strings(D)
    said = '\n'.join(said)
    for a, b, equal, words in C.IDENTITIES:
        ta, tb = read(a), read(b)
        vs = sorted(names(ta) | names(tb)) or ['x']
        if same(ta, tb, vs[0]) != equal:
            fail('the lesson text treats $%s$ and $%s$ as %s' % (a, b, 'equal' if equal else 'different'))
        if words not in said:
            fail('the lesson no longer says "%s" (IDENTITIES checks that sentence: check the new wording and update the table)' % words)
    # a sentence of the form "$A$ is $B$" with plain arithmetic on both sides has to be in IDENTITIES, so that it is checked
    listed = ' '.join(w for _, _, _, w in C.IDENTITIES)
    for m in re.finditer(r'\$([^$=]*\d[^$=]*)\$(?:, which)? (?:is|gives) \$([^$=]+)\$', said):
        try:
            ta, tb = read(m.group(1)), read(m.group(2))
        except ValueError:
            continue
        if names(ta) or names(tb) or not re.search(r'[-+(]|\\div|\\cdot', m.group(1)):
            continue
        if m.group(0) not in listed and not any(m.group(0) in w or w in m.group(0) for _, _, _, w in C.IDENTITIES):
            if ev(ta, {}) != ev(tb, {}):
                fail('the lesson says "%s", and that is not so' % m.group(0))
    why = P['why']
    wsol = solve(read(why['stem']), why['v'])
    if wsol[0] != 'one' or ('$%s$' % wsol[1]) not in C.WHY['after']:
        fail('the Why It Matters paragraph should name the solution, %s' % (wsol[1],))
    for kind in {s['type'] for s in why['steps']} ^ set(C.WHY['marks']):
        fail('Why It Matters: the marks should name the moves of its solution, no more and no fewer ("%s")' % kind)
    WHY_MARKS = {'const': ('two', 'oneadd', 'whole', 'subvar'), 'div': ('two', 'onemul', 'negcoef', 'whole', 'subvar'), 'mul': ('two', 'onemul', 'whole'), 'flip': ('onestep',)}
    for kind, sk in C.WHY['marks'].items():
        if sk not in WHY_MARKS.get(kind, ()) or (len([s for s in why['steps'] if s['type'] != 'flip']) > 1 and kind != 'flip' and sk != eq_skill(read(why['stem']))):
            fail('Why It Matters: the move "%s" is marked with the skill "%s", which does not teach that move here' % (kind, sk))
    print('lesson text: %d formulas read, %d equations matched to their claims, %d identities' % (len(forms), n_eq, len(C.IDENTITIES)))

    # ---- the See It figure
    if dump['figure']:
        V.check_scale(dump, P)

    # ---- the text: nothing changed since it was read
    lines = V.page_text(page)
    templ = set()
    for p in list(P.values()) + [x for sample in dump['samples'].values() for x in sample] + [f['chain'] for f in dump['find']]:
        for st in p['steps']:
            templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', st['move']))
            templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', st['goal']))
        for extra in (p['concl'].get('line'), p['concl'].get('answer'), (p.get('check') or {}).get('line'), p.get('prompt'), p.get('itemPrompt'), p.get('startLabel'),
                      (p.get('picks') or {}).get('ask'), re.sub(r'\\text\{(\w+) side\}', r'\1 side', p.get('label') or '') if p.get('kind') == 'do' else None):
            if extra:
                templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', extra))
        for o in (p.get('picks') or {}).get('options', []):
            templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', o['label']))
        if p.get('stemHtml') and p.get('kind') != 'eq':
            templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', p['stemHtml']))
    for k, t in sorted(dump['txt'].items()):
        templ.add('MODEL  ' + t)
    if dump['figure']:
        for pre in dump['figure']['presets']:
            for t in pre['trail']:
                templ.add('FIGURE  ' + re.sub(r'\d+', 'N', t['msg']))
                templ.add('FIGURE  ' + re.sub(r'\d+', 'N', t['say']))
                for l in t.get('log', []):
                    templ.add('FIGURE  ' + re.sub(r'\$[^$]+\$', '$M$', l))
    text = sorted(lines | templ)
    if any(chr(8212) in t for t in text):
        fail('an em dash in the text')
    digest = hashlib.sha256('\n'.join(text).encode('utf-8')).hexdigest()
    pinned = os.path.join(sheet_dir, 'reviewed_text.txt')
    if pin:
        with open(pinned, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# The text of this sheet as it was last read in full. verify.py --pin rewrites this file.\n# sha256 %s\n' % digest)
            f.write('\n'.join(text) + '\n')
        print('text: %d lines recorded as read' % len(text))
    elif '--no-text' in args:
        old = []
        if os.path.exists(pinned):
            with open(pinned, encoding='utf-8') as f:
                old = [l.rstrip('\n') for l in f if not l.startswith('#')]
        print('text: %s (not counted in this run)' % ('unchanged' if sorted(old) == text else 'CHANGED since it was read'))
    elif not os.path.exists(pinned):
        fail('the text has not been recorded as read: run with --pin after reading it')
    else:
        with open(pinned, encoding='utf-8') as f:
            old = [l.rstrip('\n') for l in f if not l.startswith('#')]
        new_lines, gone = sorted(set(text) - set(old)), sorted(set(old) - set(text))
        if new_lines or gone:
            fail('the text changed since it was read (%d new, %d gone). New:\n        %s\n      Gone:\n        %s'
                 % (len(new_lines), len(gone), '\n        '.join(new_lines[:8]), '\n        '.join(gone[:8])))
        else:
            print('text: %d lines, unchanged since they were read' % len(text))

    for msg in V.NOTES:
        print('note: ' + msg)
    if V.FAILS:
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for msg in V.FAILS[:60]:
            print('  - ' + msg)
        raise SystemExit(1)
    print('\nALL CHECKS PASSED')
