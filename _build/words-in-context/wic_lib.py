"""Helpers for the SAT Words in Context strategy sheet.

Built on the comma-series kit in ../grammar-commas (lib.py, engine.js, extra.css, kit_ext.js).
This file adds what a vocabulary sheet needs: questions with their own stem, the tap-the-clue item,
and the item where a student types a word of their own before the choices appear.

Every SAT-style question is written with its correct WORD (key), not a position, so the position
is worked out from the choices. Each one also records the clue (which has to appear in the text
word for word) and a plain prediction, for the checker in verify_wic.py.
"""
import html, json, re
import lib
from lib import *          # noqa: F401,F403  (ty, plain, attr, attr_html, sec, card, p, txt, hbox, idea, tech, label, tells, walk, check, choose, tablink, SITE, ITEMS, SKILL)

WSTEM = 'Which choice completes the text with the most logical and precise word or phrase?'
META = []           # one record per SAT-style question, for verify_wic.py
QUICK = []          # one record per quick item (tap the clue, quick choice), for verify_wic.py
GLOSS = []          # (word, meaning) pairs shown on the Strategy Tips tab


def mstem(word):
    return 'As used in the text, what does the word "%s" most nearly mean?' % word


def _stem(word):
    return mstem(word) if word else WSTEM


def _ans(choices, key, where):
    assert choices.count(key) == 1, '%s: key %r must appear once in %r' % (where, key, choices)
    return choices.index(key)


def _meta(where, text, choices, key, clue, mine, word, group, scored):
    META.append({'where': where, 'text': plain(text), 'choices': [plain(c) for c in choices], 'key': key, 'ans': choices.index(key),
                 'clue': clue, 'mine': mine, 'word': word or '', 'kind': 'meaning' if word else 'blank', 'group': group, 'scored': scored})


def wq(text, choices, key, where, tag, clue, mine, word=None):
    """Inline question with instant feedback (pickChoice). `word` is set for a most-nearly-means question."""
    ans = _ans(choices, key, where)
    lib.ITEMS.append({'where': where, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': tag})
    _meta(where, text, choices, key, clue, mine, word, 'lesson', False)
    lis = ''.join('<li class="lq-c hl-zone" onclick="pickChoice(this)"><span class="ltr">%s.</span> %s</li>' % ('ABCD'[i], ty(c))
                  for i, c in enumerate(choices))
    return ('<div class="lq" data-ans="%d">%s<p class="lq-stem">%s</p><ol class="lq-choices">%s</ol><div class="lq-fb"></div></div>'
            % (ans, txt(text), ty(_stem(word)), lis))


def predict(sid, text, choices, key, why, clue, mine, kind='Your word, then theirs', notes=None, scored=False):
    """The method in one item: the student types a word of their own, then the choices appear.
    Built on the quick-choice item (classes jumpq chooseq), so scoring, saving and the report work the same way."""
    notes = notes or {}
    ans = _ans(choices, key, sid)
    if scored:
        lib.SKILL.append({'id': sid, 'kind': kind, 'q': plain(text), 'correct': plain(key)})
    lib.ITEMS.append({'where': 'predict ' + sid, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': kind})
    _meta('predict ' + sid, text, choices, key, clue, mine, None, 'skill' if scored else 'lesson', scored)
    btns = ' '.join('<button type="button" class="btn jump-opt" data-note="%s" onclick="jumpPick(this)">%s</button>'
                    % (attr_html(notes.get(c, '')), ty(c)) for c in choices)
    unknown = set(notes) - set(choices)
    assert not unknown, '%s: notes for words that are not choices: %s' % (sid, unknown)
    return ('<div class="sk jumpq chooseq predq" id="%s" data-ans="%d" data-why="%s">%s'
            '<div class="pred-row"><label class="pred-lab" for="%s-in">Your word for the blank</label>'
            '<input type="text" class="pred-in" id="%s-in" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="40" placeholder="a plain word or phrase" oninput="predInput(this)" onkeydown="predKey(event, this)">'
            '<button type="button" class="btn btn-green pred-go" disabled onclick="predShow(this)">Show the choices</button>'
            '<button type="button" class="pred-skip" onclick="predShow(this)">No word yet? Decide positive or negative, then show the choices</button></div>'
            '<div class="pred-note"></div><div class="jump-actions">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(why), txt(text), sid, sid, btns))


def tapclue(sid, segs, ans, why, mine, miss, kind='Tap the clue', scored=False):
    """Tap the part of the text that tells you what the blank means. `segs` are the parts in order;
    `miss` maps the index of each other part to the note shown when it is tapped."""
    assert 0 <= ans < len(segs) and set(miss) == set(range(len(segs))) - {ans}, sid
    full = ' '.join(segs)
    assert full.count('___') == 1, sid + ': one blank'
    if scored:
        lib.SKILL.append({'id': sid, 'kind': kind, 'q': plain(full), 'correct': 'Clue: ' + plain(segs[ans])})
    QUICK.append({'where': 'clue ' + sid, 'text': plain(full), 'choices': [plain(s) for s in segs], 'ans': ans, 'mine': mine, 'scored': scored})
    spans = ' '.join('<span role="button" tabindex="0" class="clue-seg" data-miss="%s" onclick="clueTap(this)" onkeydown="skKey(event, this)">%s</span>'
                     % (attr_html(miss.get(i, '')), ty(s)) for i, s in enumerate(segs))
    return ('<div class="sk cluq" id="%s" data-ans="%d" data-why="%s" data-mine="%s"><div class="clue-line">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(why), attr_html(mine), spans))


def quick(sid, line, options, key, why, kind, notes=None, scored=False, qtext=None):
    """Quick choice written with the correct option, not its position."""
    ans = _ans(options, key, sid)
    QUICK.append({'where': 'choose ' + sid, 'text': plain(qtext or line), 'choices': [plain(o) for o in options], 'ans': ans, 'key': plain(key), 'scored': scored})
    n = {options.index(k): v for k, v in (notes or {}).items()}
    return choose(sid, line, options, ans, why, kind, notes=n, scored=scored, qtext=qtext)


def practice_wq(n, text, choices, key, skill, feature, why, clue, mine, word=None):
    ans = _ans(choices, key, 'practice Q%d' % n)
    lib.ITEMS.append({'where': 'practice Q%d' % n, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': skill + ' / ' + feature})
    _meta('practice Q%d' % n, text, choices, key, clue, mine, word, 'practice', True)
    labs = ''.join(
        '<label class="choice" id="c%d_%d"><input type="radio" name="q%d" value="%d" onchange="onAnswer()"><span class="ltr">%s.</span>'
        '<span class="hl-zone">%s</span><button class="flag" style="margin-left:auto;" title="Cross out" onclick="strike(event,%d,%d)">&times;</button></label>'
        % (n, i, n, i, 'ABCD'[i], ty(c), n, i) for i, c in enumerate(choices))
    return ('<div class="q" id="q%d"><div class="q-head"><div class="q-num">%d</div><div class="q-stem" style="flex:1;"></div>'
            '<button class="flag" onclick="toggleFlag(%d)">Flag</button></div>%s'
            '<p class="q-stem hl-zone" style="margin:8px 0 4px;">%s</p>%s'
            '<div class="q-why" id="why%d"><span class="skill-tag">%s</span>'
            '<span class="skill-tag" style="background:rgba(221,162,94,0.18);color:#8B5E3C;">%s</span>%s</div></div>'
            % (n, n, n, txt(text), ty(_stem(word)), labs, n, skill, feature, ty(why)))


def exit_wq(n, text, choices, key, why, clue, mine, word=None):
    ans = _ans(choices, key, 'exit E%d' % n)
    lib.ITEMS.append({'where': 'exit E%d' % n, 'text': plain(text), 'choices': [plain(c) for c in choices], 'ans': ans, 'tag': 'Exit Ticket'})
    _meta('exit E%d' % n, text, choices, key, clue, mine, word, 'exit', True)
    lis = ''.join('<li class="lq-c hl-zone" onclick="exitPick(this)"><span class="ltr">%s.</span> %s</li>' % ('ABCD'[i], ty(c))
                  for i, c in enumerate(choices))
    return ('<div class="card exit-card"><div class="lq exitq" id="exit%d" data-ans="%d" data-why="%s">'
            '<p style="margin:0 0 4px;"><strong>Question %d</strong></p>%s<p class="lq-stem">%s</p>'
            '<ol class="lq-choices">%s</ol><div class="lq-fb"></div></div></div>'
            % (n, ans, attr_html(why), n, txt(text), ty(_stem(word)), lis))


def gloss(word, meaning):
    GLOSS.append((word, meaning))


def dump_all(path):
    json.dump({'items': lib.ITEMS, 'skill': lib.SKILL, 'meta': META, 'quick': QUICK, 'gloss': GLOSS},
              open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
