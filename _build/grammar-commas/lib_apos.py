"""Helpers for SAT Grammar 6: Apostrophes, on top of lib.py (the comma series kit).

Three additions, painted by engine_apos.js and styled by extra_apos.css:
  ptree()   the possession tree diagram with its word explorer (not scored)
  tree()    a walk-the-tree item: two questions, then the tree writes the word
  wspot()   find the word whose apostrophe has no job (the comma kit's spot item, with words for buttons)
"""
import re

import lib
from lib import ty, plain, attr, attr_html

LEAVES = ["One owner, no s at the end: add 's", "One owner, ends in s: add 's",
          "More than one owner, no s at the end: add 's", "More than one owner, ends in s: add the apostrophe alone"]


def ptree(words):
    """The tree, then a row of owner words to tap. `words` is a list of (owner word, leaf 0-3, possessive form)."""
    def node(n, cls, body):
        return '<div class="pt-node %s" data-n="%s">%s</div>' % (cls, n, body)

    def leaf(n, cond, mark, ex):
        return '<li>%s</li>' % node('l%d' % n, 'pt-leaf', '<span class="pt-cond">%s</span><span class="pt-mark">%s</span><span class="pt-ex">%s</span>'
                                    % (cond, ty(mark), ty(ex)))

    def branch(n, name, kind, leaves):
        return ('<li>%s<ul>%s</ul></li>' % (node('b%d' % n, 'pt-branch', '<span class="pt-b">%s</span><span class="pt-sub">%s</span>'
                                                 '<span class="pt-k">Question 2</span>Does the owner word end in <em>s</em>?' % (name, kind)), leaves))
    tree = ('<div class="ptree"><ul><li>%s<ul>%s%s</ul></li></ul></div>' % (
        node('root', 'pt-root', '<span class="pt-k">Question 1</span><span class="pt-b">One owner or more than one?</span>'),
        branch(0, 'One owner', 'singular', leaf(0, 'No', "add 's", "bird's") + leaf(1, 'Yes', "add 's", "class's")),
        branch(1, 'More than one', 'plural', leaf(2, 'No', "add 's", "children's") + leaf(3, 'Yes', "add ' alone", "birds'"))))
    chips = ''.join('<button type="button" class="pt-chip" data-w="%s" data-leaf="%d" data-form="%s" aria-pressed="false" onclick="ptPick(this)">%s</button>'
                    % (attr(w), lf, attr_html(form), w) for w, lf, form in words)
    for w, lf, form in words:
        lib.ITEMS.append({'where': 'explorer ' + w, 'text': w, 'choices': LEAVES, 'ans': lf, 'tag': 'Tree explorer', 'word': form})
    return ('<div class="pt-wrap">%s<p class="pt-hint">Tap an owner word to trace its path through the tree.</p>'
            '<div class="pt-chips">%s</div><div class="pt-out" aria-live="polite">No word chosen yet.</div></div>' % (tree, chips))


def tree(sid, phrase, frame, own, owner, leaf, word, why, scored=False):
    """Walk the tree. `phrase` is the ownership written with of ("the wings of the hawks"), `frame` the same idea with ___ for
    the owner ("the ___ wings"), `own` the owner with its article ("the hawks"), `owner` the bare owner word ("hawks"),
    `leaf` the path (0 one owner without s, 1 one owner ending in s, 2 plural without s, 3 plural ending in s), `word` the possessive."""
    assert frame.count('___') == 1 and 0 <= leaf <= 3 and phrase.endswith(own), sid
    full = frame.replace('___', word)
    lib._sk(sid, 'Walk the tree', scored, '%s = %s' % (phrase, frame), '%s (%s)' % (word, LEAVES[leaf]))
    lib.ITEMS.append({'where': 'tree ' + sid, 'text': phrase, 'choices': LEAVES, 'ans': leaf, 'tag': 'Walk the tree', 'word': word, 'owner': owner, 'frame': frame})

    def btn(s, v, text, off=False):
        return ('<button type="button" class="btn tree-opt" data-s="%d" data-v="%d"%s onclick="treePick(this)">%s</button>'
                % (s, v, ' disabled' if off else '', text))
    return ('<div class="sk treeq" id="%s" data-ans="%d" data-word="%s" data-full="%s" data-own="%s" data-owner="%s" data-why="%s">'
            '<div class="tree-line"><span class="tree-of">%s</span> <span class="tree-eq">=</span> <span class="tree-frame">%s</span></div>'
            '<div class="tree-step"><span class="tree-q">1. One owner or more than one?</span><span class="tree-btns">%s %s</span></div>'
            '<div class="tree-step tree-step2 off"><span class="tree-q">2. Does the owner word end in <em>s</em>?</span><span class="tree-btns">%s %s</span></div>'
            '<div class="sk-fb"></div></div>'
            % (sid, leaf, attr_html(word), attr_html(full), attr_html(own), attr(owner), attr_html(why),
               ty(phrase), ty(frame).replace(lib.BLANK, '<span class="tree-slot"></span>'),
               btn(1, 0, 'One'), btn(1, 1, 'More than one'), btn(2, 0, 'No', True), btn(2, 1, 'Yes, it ends in s', True)))


def wspot(sid, sentence, ans, fix, why, notes, scored=False):
    """Find the word whose apostrophe has no job. Each {word} in `sentence` becomes a button. `ans` is the index (from 0) of the
    word that is incorrect, `fix` the word that belongs there, and `notes` names the job of each other apostrophe, with None at `ans`."""
    words = re.findall(r'\{([^}]*)\}', sentence)
    assert len(words) == len(notes) and notes[ans] is None and all(n for i, n in enumerate(notes) if i != ans), sid
    assert all("'" in w for w in words), sid
    k = [0]

    def put(m):
        i = k[0]
        k[0] += 1
        return fix if i == ans else m.group(1)
    full = re.sub(r'\{([^}]*)\}', put, sentence)
    shown = re.sub(r'[{}]', '', sentence)
    lib._sk(sid, 'Find the extra apostrophe', scored, shown, full)
    lib.ITEMS.append({'where': 'spot ' + sid, 'text': shown, 'choices': words, 'ans': ans, 'tag': 'Find the extra apostrophe', 'fix': fix})
    out, i = [], 0
    for part in re.split(r'(\{[^}]*\})', sentence):
        if part.startswith('{'):
            w = part[1:-1]
            out.append('<button type="button" class="spot-c wsp" data-note="%s" aria-label="%s" onclick="spotTap(this)">%s</button>'
                       % (attr_html(notes[i] or ''), attr(w), ty(w)))
            i += 1
        else:
            out.append(ty(part))
    return ('<div class="sk spotq wordq" id="%s" data-ans="%d" data-full="%s" data-why="%s"><div class="spot-line">%s</div><div class="sk-fb"></div></div>'
            % (sid, ans, attr_html(full), attr_html(why), ''.join(out)))
