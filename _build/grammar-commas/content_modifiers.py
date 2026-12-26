"""SAT Grammar 10: Modifiers, Parallel Structure and Comparisons. Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
Three prep-book chapters (modification, parallel structure, comparisons) were used for coverage and structure only;
none of their sentences or questions are reused.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
import lib
from lib import *
from content_commas1 import ext, inl, rule, tab_score, EX
from content_verbs import chips, two, small, steps3, BAD, GOOD

TITLE = 'SAT Grammar 10: Modifiers, Parallel Structure and Comparisons'
FILE = 'SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 10 &bull; Modifiers, Lists and Comparisons'
TIME = 900
SKILL_ORDER = ['Modifiers', 'Parallel structure', 'Comparisons']
EXTRA_JS = ['engine_choose.js', 'engine_mod.js']
EXTRA_CSS = ['extra_choose.css', 'extra_mod.css']
G3 = SITE + 'test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html'
G5 = SITE + 'test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'
G8 = SITE + 'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html'
G9 = SITE + 'test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html'
G11 = SITE + 'test-prep/sat/SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('mod', 'Modifiers', 'techniques'), ('par', 'Parallel Structure', 'techniques'),
               ('cmp', 'Comparisons', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

KINDS = ['Describing phrase', 'List or pair', 'Comparison']
WORKS = ['Works', 'Does not work']
TAPQ = []           # tap items, for the key check


# ====================================================================== marks and small helpers
def M(t):
    """A describing phrase, highlighted in gold."""
    return '<span class="mo">%s</span>' % t


def D(t):
    """The noun a describing phrase describes, or one side of a comparison, underlined in green."""
    return '<span class="dn">%s</span>' % t


def opts(*choices):
    """The four choices of a question, one per line, inside a quick-choice item."""
    return '<span class="optl">%s</span>' % ''.join('<span>%s</span>' % c for c in choices)


def stack(lead, items, off=None, fix=''):
    """A list with its items stacked under the words that lead into it. `off` is the index of an item that breaks the pattern."""
    rows = ''.join('<div class="stack-item%s">%s%s</div>' % (' off' if i == off else '', ty(it), BAD if i == off else '')
                   for i, it in enumerate(items))
    return '<div class="stack"><div class="stack-lead">%s</div>%s%s</div>' % (ty(lead), rows, ('<div class="stack-fix">%s</div>' % ty(fix)) if fix else '')


def tap(sid, parts, ans, core, why, miss, lab, ask, kind, scored=False):
    """Tap one piece of a sentence. `parts` are the pieces in order. A piece written as {text} is a describing phrase, shown in gold;
    a piece written as [text] is plain text. Neither can be tapped. `ans` is the index of the answer among the pieces that can be
    tapped, `core` is the line shown under the sentence once the item is done (with the label `lab`), `ask` is the hint added
    after a miss, and `miss` gives the note for each other piece.
    Painted by engine_mod.js on the tap-to-lift item's markup and saved state."""
    out, words, pieces = [], [], []
    for part in parts:
        glue = ' ' if out else ''
        if part[0] in '{[':
            assert part[-1] in '}]', sid
            text = part[1:-1]
            out.append(glue + (M(ty(text)) if part[0] == '{' else '<span class="st">%s</span>' % ty(text)))
            words.append(glue + text)
        else:
            k = len(pieces)
            out.append(glue + '<span role="button" tabindex="0" class="lift-seg" data-t="%s"%s onclick="liftTap(this)" onkeydown="skKey(event, this)">%s</span>'
                       % (attr(ty(part)), (' data-miss="%s"' % attr_html(miss[k])) if k in miss else '', ty(part)))
            words.append(glue + part)
            pieces.append(part)
    k = len(pieces)
    assert 0 <= ans < k and all(0 <= i < k and i != ans for i in miss), sid
    assert len(miss) == k - 1, sid + ': every piece that is not the answer needs a note'
    sentence = ''.join(words) + '.'
    lib._sk(sid, kind, scored, sentence, core)
    TAPQ.append({'id': sid, 'kind': kind, 'sentence': sentence, 'pieces': pieces, 'ans': ans, 'lab': lab, 'core': plain(core)})
    return ('<div class="sk lift modq" id="%s" data-extra="%d" data-core="%s" data-why="%s" data-lab="%s" data-ask="%s"><div class="lift-line">%s<span class="lift-end">.</span></div>'
            '<div class="lift-left"></div><div class="sk-fb"></div></div>' % (sid, ans, attr_html(core), attr_html(why), attr(lab), attr_html(ask), ''.join(out)))


MARK_KEY = ('<p class="mark-key">In the examples on this sheet, the ' + M('describing phrase') + ' is highlighted in gold, and the '
            + D('noun it describes') + ' is underlined in green.</p>')
NOT_NOUN = 'This piece does not name a person or a thing. A describing phrase describes a noun.'
ASK_WHO = 'Ask who or what the gold phrase describes.'
ASK_FORM = 'Read how each item begins.'
K_DESC, K_ODD = 'Tap what it describes', 'Tap the item that breaks the pattern'
CHECK, REWRITE, FIXED = 'The check', 'Rewritten', 'With the pattern fixed'
OPENER = 'Hiking the ridge trail at dawn,'


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'An opening phrase describes the noun right after the comma',
             'Ask who or what the opening phrase describes. That noun comes first after the comma.'
             + EX % '<em>Hiking the ridge trail at dawn, <b>the ranger</b> spotted two elk.</em> Who was hiking? <em>The ranger.</em>', 'mod', 'Modifiers'),
        rule(2, True, 'A possessive names the thing owned',
             "<em>The ranger's map</em> is a map, not a ranger. When the opening phrase describes a person, a choice that starts with that person's possessive does not fit."
             + EX % "<em>Hiking the ridge trail at dawn, the ranger's map got soaked.</em> &#10007; The map was not hiking.", 'mod', 'Modifiers'),
        rule(3, False, 'A describing piece sits next to its noun',
             'A piece that starts with <em>which</em> or <em>who</em>, a noun phrase after a comma, and a note in parentheses each describe the noun they touch. Check the end of the choice that meets the piece.'
             + EX % '<em>The trail ends at <b>the lake</b>, which freezes by November.</em>', 'mod', 'Modifiers'),
        rule(4, True, 'Items in a list take the same form',
             'Read the first word or two of each item. When two items match, the third matches them.'
             + EX % '<em>The crew <b>cleared</b> the trail, <b>repaired</b> the bridge, and <b>posted</b> new signs.</em>', 'par', 'Parallel Structure'),
        rule(5, False, 'Two items joined by <em>and</em>, <em>or</em> or <em>but</em> match too',
             'So do the two halves of <em>both ... and</em>, <em>either ... or</em>, <em>not only ... but also</em> and a comparison with <em>than</em>.'
             + EX % '<em>Hikers may <b>camp</b> by the lake or <b>stay</b> in the cabin.</em>', 'par', 'Parallel Structure'),
        rule(6, False, 'Compare like with like',
             'Find the two things being compared. A thing is compared with the same kind of thing.'
             + EX % '<em>The trails in this park are steeper than <b>the trails</b> in the valley.</em>', 'cmp', 'Comparisons'),
        rule(7, False, '<em>That of</em> for one thing, <em>those of</em> for more than one',
             'These words stand in for the noun so that it does not have to be repeated. A possessive alone also works. The two are not used together.'
             + EX % "<em>Oslo's climate is colder than <b>that of</b> Rome.</em> &middot; <em>Oslo's climate is colder than <b>Rome's</b>.</em>", 'cmp', 'Comparisons'),
    ])


def tab_gameplan():
    K = 'What to check first'
    drills = ''.join([
        choose('tiG1', 'Choices:' + opts('the ranger spotted two elk', 'two elk were spotted by the ranger',
                                         "the ranger's eyes spotted two elk", 'it was two elk that the ranger spotted'), KINDS, 0,
               "All four choices say nearly the same thing. What changes is the noun that comes first: <em>the ranger</em>, <em>two elk</em>, <em>the ranger's eyes</em> or <em>it</em>. Look for a describing phrase right before the blank, and ask who or what it describes.", K,
               qtext="Choices: the ranger spotted two elk / two elk were spotted by the ranger / the ranger's eyes spotted two elk / it was two elk that the ranger spotted"),
        choose('tiG2', 'Choices:' + opts('the roughness of its channel', 'how rough its channel is', 'its channel is rough', 'whether its channel is rough'), KINDS, 1,
               'One idea in four forms: a noun phrase, two pieces that start with a question word, and a full sentence. Look for a list or a pair around the blank, and match the form of the other items.', K,
               qtext='Choices: the roughness of its channel / how rough its channel is / its channel is rough / whether its channel is rough'),
        choose('tiG3', 'Choices:' + opts('Earth', 'that of Earth', 'those of Earth', "that of Earth's"), KINDS, 2,
               '<em>That of</em> and <em>those of</em> in the choices point to a comparison. Find the two things being compared, and check that they are the same kind of thing.', K,
               qtext="Choices: Earth / that of Earth / those of Earth / that of Earth's"),
        choose('tiG4', 'Choices:' + opts('the bridge near the old cabin', 'the old cabin near the bridge', "the old cabin's bridge", 'the bridge that the old cabin is near'), KINDS, 0,
               'The same words in a different order, so the choices end in different ways. Look for a describing piece right after the blank. It describes the noun it touches.', K,
               qtext="Choices: the bridge near the old cabin / the old cabin near the bridge / the old cabin's bridge / the bridge that the old cabin is near"),
    ])
    return ''.join([
        sec(1, 'What These Questions Look Like'),
        card(p('These questions use the same stem as the other grammar sheets: <em>"%s"</em> Here the choices are often longer than a word or two. In many of them, all four choices use nearly the same words in a different order.' % STEM)
             + p('This sheet covers three kinds of question. In each one, two parts of the sentence have to line up.')
             + tells([
                 ('1. A describing phrase and its noun', 'A describing phrase sits next to the noun it describes.<br><em>Hiking the ridge trail at dawn, <b>the ranger</b> spotted two elk.</em>'),
                 ('2. The items in a list', 'Items that do the same job take the same form.<br><em>The crew <b>cleared</b> the trail, <b>repaired</b> the bridge, and <b>posted</b> new signs.</em>'),
                 ('3. The two sides of a comparison', 'A thing is compared with the same kind of thing.<br><em>The trails in this park are steeper than <b>the trails</b> in the valley.</em>'),
             ], 3)
             + p('The first kind gets the most room on this sheet. The other two use the same habit: find the partner, and check the match.', 'margin:12px 0 0;')),
        sec(2, 'One Habit for All Three: Find the Partner'),
        card(p('In each kind of question, the blank has a <strong>partner</strong> somewhere else in the sentence. Find the partner before you choose.')
             + tells([
                 ('A describing phrase', 'Its partner is the noun it describes.<br>Ask: <strong>who or what?</strong>'),
                 ('An item in a list', 'Its partners are the other items.<br>Ask: <strong>what form do they take?</strong>'),
                 ('One side of a comparison', 'Its partner is the other side.<br>Ask: <strong>what is compared with what?</strong>'),
             ], 3)
             + p('Here is the habit at work on a describing phrase.', 'margin:12px 0 0;')
             + two('Lines up',
                   txt(M(OPENER) + ' ' + D('the ranger') + ' spotted two elk.' + GOOD)
                   + small('Who was hiking? <em>The ranger.</em> The ranger comes right after the comma.'),
                   'Does not line up',
                   txt(M(OPENER) + ' two elk were spotted by the ranger.' + BAD)
                   + small('Who was hiking? Still the ranger. But the noun right after the comma is <em>two elk</em>, so the sentence says the elk were hiking.'))
             + p('The second sentence can sound fine when you read quickly, because you know what the writer meant. The check is to read what the sentence says.', 'margin-bottom:0;'), green=True),
        sec(3, 'Read the Choices First'),
        card(p('Before you study the sentence, look at how the four choices differ. That tells you which kind of question it is.')
             + tells([
                 ('The same words in a different order', '<em>the ranger spotted two elk</em><br><em>two elk were spotted by the ranger</em><br>A describing phrase. Find it, then ask who or what it describes.'),
                 ('One item changes form', chips('flooding', 'to flood', 'flooded') + '<br>Look for a list or a pair around the blank. Match the form of the other items.'),
                 ('The thing compared changes', chips('Rome', "Rome's", 'that of Rome') + '<br>A comparison. Name the thing on each side of it.'),
             ], 3)
             + p('One verb in several forms can also be a verb question from SAT Grammar 8. Look around the blank first. If the blank is one item in a list or a pair, match the other items.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + label('Try It')
             + p('Each box shows the four choices from a question. What would you look for first?', 'margin:8px 0 0;') + drills),
        sec(4, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.')
             + steps3([('Read the choices', 'See what changes from one choice to the next: the order of the words, the form of one item, or the thing being compared.'),
                       ('Find the partner', 'The describing phrase next to the blank, the other items in the list, or the other side of the comparison.'),
                       ('Match, then reread', 'Pick the choice that lines up with its partner. Then reread the whole sentence and check what it says.')])
             + p('The tabs follow the three kinds. <strong>Modifiers</strong> covers describing phrases. <strong>Parallel Structure</strong> covers lists and pairs. <strong>Comparisons</strong> covers the two sides of a comparison.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then find the partner, and check that your answer fits the whole sentence.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(5, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> SAT Grammar 3 covered the commas around a describing piece. This sheet covers which noun the piece describes. SAT Grammar 5 covered the commas in a list, and this sheet covers the form of the items. ' + ext(G5, 'Open SAT Grammar 5: Commas 3')),
        idea('<strong>You do not need the grammar terms.</strong> Grammar books call these topics dangling modifiers, misplaced modifiers, parallel structure and faulty comparisons. The question asks you to choose the version that fits the sentence. It does not ask you to name the error.'),
        idea('<strong>Digital SAT tip.</strong> The choices in these questions can be long. Before you read all four in full, compare how each one begins and how it ends. In a describing-phrase question, that is often where the choices differ.'),
    ])


# ====================================================================== MODIFIERS
def tab_mod():
    K = 'Next to its noun?'
    we1 = lq('The marine biologist Sylvia Earle has spent more than 7,000 hours underwater. Diving off the coast of Hawaii in 1979 in a pressurized suit, ___',
             ['the ocean floor was walked on by Earle at a depth of about 380 meters.',
              "Earle's walk on the ocean floor took place at a depth of about 380 meters.",
              'Earle walked on the ocean floor at a depth of about 380 meters.',
              'a depth of about 380 meters was where Earle walked on the ocean floor.'], 2, 'Modifiers worked example 1', 'Opening phrase')
    t1 = lq("The first woman in the United States to earn a pilot's license, ___",
            ['Harriet Quimby flew alone across the English Channel in 1912.',
             "Harriet Quimby's flight across the English Channel took place in 1912.",
             'the English Channel was crossed by Harriet Quimby, flying alone, in 1912.',
             'a flight across the English Channel was made by Harriet Quimby in 1912.'], 0, 'Modifiers try it 1', 'Possessive after the comma')
    t2 = lq('Stretching more than 2,300 kilometers along the northeastern coast of Australia, ___',
            ['scientists consider the Great Barrier Reef the largest coral reef system on Earth.',
             'visitors to the Great Barrier Reef see the largest coral reef system on Earth.',
             'Earth has no coral reef system larger than the Great Barrier Reef.',
             'the Great Barrier Reef is the largest coral reef system on Earth.'], 3, 'Modifiers try it 2', 'Opening phrase')
    we2 = lq("In November 1922, the archaeologist Howard Carter was digging in Egypt's Valley of the Kings. There, ___, which held more than 5,000 objects.",
             ["a staircase leading to Tutankhamun's tomb was uncovered by Carter",
              "Carter uncovered a staircase leading to Tutankhamun's tomb",
              "Tutankhamun's tomb was found when Carter uncovered a staircase",
              "Tutankhamun's tomb lay beyond a staircase uncovered by Carter"], 1, 'Modifiers worked example 2', 'Piece after the blank')
    t3 = lq('The first leg of the race ___ (a waterway dug in the 1820s to carry coal to the coast).',
            ['follows the old canal past the mill', 'follows the old canal as far as the mill',
             'passes the mill and then follows the old canal', 'follows the old canal, which runs behind the mill'], 2, 'Modifiers try it 3', 'Parentheses')
    t4 = lq("The city's oldest bridge crosses the Marlow River ___.",
            ['(a span of gray stone built in 1790)', '(a slow, muddy waterway that floods each spring)',
             '(an engineer who also designed the town hall)', '(a crossing closed to cars since 1990)'], 1, 'Modifiers try it 4', 'Parentheses')
    taps = ''.join([
        tap('tiM1', ['{%s}' % OPENER, 'the ranger', 'spotted', 'two elk', 'near the creek'], 0, 'The ranger was hiking the ridge trail at dawn.',
            'Who was hiking? <em>The ranger.</em> That noun comes right after the comma, so the sentence works.',
            {1: NOT_NOUN, 2: 'Two elk were not hiking the trail. Ask who was.', 3: '<em>Near the creek</em> says where the elk were. Ask who was hiking.'},
            CHECK, ASK_WHO, K_DESC),
        tap('tiM2', ['{%s}' % OPENER, 'two elk', 'were spotted by', 'the ranger'], 2, OPENER + ' the ranger spotted two elk.',
            'Who was hiking? <em>The ranger.</em> But the noun right after the comma is <em>two elk</em>, so the sentence has to be rewritten with the ranger first.',
            {0: '<em>Two elk</em> come right after the comma, but they were not hiking the trail. Ask who was.', 1: NOT_NOUN},
            REWRITE, ASK_WHO, K_DESC),
        tap('tiM3', ['{Built from local pine,}', "the park's", 'oldest cabin', 'has stood', 'for ninety years'], 1, 'The oldest cabin was built from local pine.',
            "What was built from pine? <em>The cabin.</em> In <em>the park's oldest cabin</em>, the last word is the noun, and the whole noun comes right after the comma. The sentence works.",
            {0: "The park was not built from pine. <em>The park's</em> tells whose cabin it is. Ask what was built.", 2: NOT_NOUN,
             3: '<em>For ninety years</em> says how long. Ask what was built.'},
            CHECK, ASK_WHO, K_DESC),
        tap('tiM4', ['{A hiker since childhood,}', "Elena Ortiz's", 'favorite trail', 'follows', 'the creek'], 0, 'A hiker since childhood, Elena Ortiz likes the creek trail best.',
            'Who has been a hiker since childhood? <em>Elena Ortiz.</em> But the sentence names her only as an owner. The noun right after the comma is <em>trail</em>, and a trail is not a hiker.',
            {1: 'A trail is not a hiker. Ask who is.', 2: NOT_NOUN, 3: 'The creek is not a hiker. Ask who is.'},
            REWRITE, ASK_WHO, K_DESC),
    ])
    HAWK = 'which was circling slowly'
    SHELTER = 'a shelter built by the first ranger'
    drills = ''.join([
        choose('tiW1', 'The ranger pointed to a hawk above the ridge, ' + M(HAWK) + '.', WORKS, 1,
               'The piece touches <em>the ridge</em>, so the sentence says the ridge was circling.', K,
               qtext='The ranger pointed to a hawk above the ridge, which was circling slowly.'),
        choose('tiW2', 'The ranger pointed to a hawk, ' + M(HAWK + ' above the ridge') + '.', WORKS, 0,
               'The piece touches <em>a hawk</em>, and a hawk can circle.', K,
               qtext='The ranger pointed to a hawk, which was circling slowly above the ridge.'),
        choose('tiW3', 'The trail passes Miller Cabin, ' + M(SHELTER) + '.', WORKS, 0,
               'The piece touches <em>Miller Cabin</em>, and a cabin is a shelter.', K,
               qtext='The trail passes Miller Cabin, a shelter built by the first ranger.'),
        choose('tiW4', 'Miller Cabin stands beside the trail, ' + M(SHELTER) + '.', WORKS, 1,
               'The piece touches <em>the trail</em>, so the sentence calls the trail a shelter.', K,
               qtext='Miller Cabin stands beside the trail, a shelter built by the first ranger.'),
    ])
    return ''.join([
        sec(1, 'A Describing Phrase and Its Noun'),
        card(p('A <strong>describing phrase</strong> is a group of words that adds information about a noun. Grammar books call it a <em>modifier</em>. The phrase has no subject of its own, so it borrows one: the noun next to it.')
             + txt(M(OPENER) + ' ' + D('the ranger') + ' spotted two elk.')
             + p('Who was hiking? The phrase does not say. A reader takes the nearest noun, <em>the ranger</em>.')
             + p('That is the rule for this whole tab: <strong>a describing phrase sits next to the noun it describes</strong>. The phrase can come at the start of a sentence, in the middle or at the end. This tab begins with the start of the sentence.', 'margin-bottom:0;')
             + MARK_KEY),
        tech('The Opening Phrase', label('Concept')
             + p('An <strong>opening phrase</strong> comes first in a sentence and ends with a comma. It describes the noun that comes right after the comma.')
             + two('Lines up',
                   txt(M(OPENER) + ' ' + D('the ranger') + ' spotted two elk.' + GOOD)
                   + small('Who was hiking? <em>The ranger.</em> That noun comes right after the comma.'),
                   'Does not line up',
                   txt(M(OPENER) + ' two elk were spotted by the ranger.' + BAD)
                   + small('The noun right after the comma is <em>two elk</em>, so the sentence says the elk were hiking the trail.'))
             + hbox(p('<strong>The check:</strong> cover the rest of the sentence and ask <strong>who or what</strong> the opening phrase describes. Then look right after the comma. That noun belongs there.', 'margin:0;'))
             + p('In a question, the opening phrase is printed in the text and cannot move. The blank comes after the comma, so the choice has to begin with the right noun.', 'margin:12px 0 0;')
             + p('The noun can bring a few words with it: <em>the old log cabin</em>, <em>the naturalist Elena Ortiz</em>. What matters is the noun those words lead up to.', 'margin:8px 0 0;'), 0),
        tech('Four Shapes of Opening Phrase', label('Concept')
             + p('Many opening phrases begin with an <em>-ing</em> word, but not all of them do. Each shape below follows the same rule.')
             + tells([
                 ('An <em>-ing</em> word', '<em>Crossing the creek on a fallen log, <b>the hikers</b> kept their boots dry.</em>'),
                 ('A word such as <em>built</em>, <em>known</em> or <em>painted</em>', '<em>Built in 1932, <b>the cabin</b> still has its original stove.</em>'),
                 ('A noun phrase', '<em>A ranger for thirty years, <b>Elena Ortiz</b> knows the park by heart.</em>'),
                 ('A describing word', '<em>Steep and rocky, <b>the last mile</b> takes an hour.</em>'),
             ])
             + p('In each one, ask who or what. Who crossed the creek? <em>The hikers.</em> What was built in 1932? <em>The cabin.</em> Who has been a ranger for thirty years? <em>Elena Ortiz.</em> What is steep and rocky? <em>The last mile.</em>', 'margin:12px 0 0;')
             + idea('<strong>An opener with its own subject is different.</strong> <em>When the ranger reached the ridge, two elk were grazing by the creek.</em> The opener already says who reached the ridge, so it does not borrow the noun after the comma. An opener that only gives a time or a place is also fine: <em>At dawn, two elk crossed the trail.</em>'), 1),
        tech('The Possessive After the Comma', label('Concept')
             + p('A choice can start with the right person in a form that does not fit: a possessive.')
             + txt(M('A ranger for thirty years,') + " Elena Ortiz's knowledge of the park runs deep." + BAD)
             + p("The opening phrase describes a person, Elena Ortiz. But <em>Elena Ortiz's knowledge</em> is not a person. A possessive names the thing owned, so the noun right after the comma is <em>knowledge</em>, and knowledge has not been a ranger for thirty years.")
             + txt(M('A ranger for thirty years,') + ' ' + D('Elena Ortiz') + ' knows the park by heart.' + GOOD)
             + hbox(p("<strong>The check:</strong> in a possessive, the last word is the noun. <em>The ranger's map</em> is a map. <em>The park's oldest trail</em> is a trail.", 'margin:0;'))
             + p("The reverse also holds. If the opening phrase describes the thing, the possessive is fine: <em>Folded into a small square, the ranger's map fits in a shirt pocket.</em> What was folded? <em>The map.</em>", 'margin:12px 0 0;'), 2),
        tech('Worked example', label('Worked Example') + we1 + walk(
            p('<strong>Read the choices.</strong> All four give the same facts. What changes is the noun that comes first: <em>the ocean floor</em>, <em>Earle\'s walk</em>, <em>Earle</em> or <em>a depth</em>. That points to the opening phrase.')
            + p('<strong>Find the partner.</strong> The opening phrase is <em>Diving off the coast of Hawaii in 1979 in a pressurized suit</em>. Who was diving? <em>Earle.</em>')
            + p("<strong>Match, then reread.</strong> One choice begins with <strong>Earle</strong>. <em>Earle's walk</em> begins with her name, but the noun is <em>walk</em>, and a walk does not dive. The ocean floor and a depth were not diving either.")), 0),
        tech('Try it', label('Try It') + t1 + check(
            p("Who was the first woman in the United States to earn a pilot's license? <strong>Harriet Quimby</strong>, so her name comes right after the comma. <em>Harriet Quimby's flight</em> is a flight, not a woman. The English Channel and a flight do not earn licenses."))
             + t2 + check(
            p('What stretches along the coast of Australia? <strong>The Great Barrier Reef.</strong> Scientists, visitors and Earth do not stretch along a coast. The opening phrase begins with an <em>-ing</em> word and describes a thing, and the rule is the same.')), 1),
        tech('Describing Pieces in the Middle and at the End', label('Concept')
             + p('A describing piece can also come after its noun. Each of these three describes the noun right before it.')
             + tells([
                 ('A piece that starts with <em>which</em> or <em>who</em>', '<em>The trail ends at <b>the lake</b>, which freezes by November.</em><br>What freezes? <em>The lake.</em>'),
                 ('A noun phrase after a comma', '<em>The cabin has <b>a cast-iron stove</b>, a gift from the first ranger.</em><br>What was a gift? <em>The stove.</em>'),
                 ('A note in parentheses', '<em>The path climbs to <b>Eagle Point</b> (the highest spot in the park).</em><br>What is the highest spot? <em>Eagle Point.</em>'),
             ], 3)
             + p('When one of these pieces comes right after the blank, the piece cannot move. The choice has to <strong>end</strong> with the noun that the piece describes.', 'margin:12px 0 0;')
             + two('Lines up',
                   txt('The trail ends at ' + D('the lake') + ', ' + M('which freezes by November') + '.' + GOOD)
                   + small('The piece touches <em>the lake</em>.'),
                   'Does not line up',
                   txt('The lake is at the end of the trail, ' + M('which freezes by November') + '.' + BAD)
                   + small('The piece touches <em>the trail</em>, so the sentence says the trail freezes.'))
             + hbox(p('<strong>The check:</strong> read the last noun of each choice straight into the piece. <em>The lake, which freezes.</em> <em>The trail, which freezes.</em> Keep the choice whose last noun fits.', 'margin:0;'))
             + p('Some questions turn this around: the noun is printed, and the blank holds the describing piece. Then pick the piece that describes the noun it touches.', 'margin:12px 0 0;'), 2),
        tech('Worked example', label('Worked Example') + we2 + walk(
            p("<strong>Read the choices.</strong> The same words in four orders. The choices end with <em>Carter</em>, <em>Tutankhamun's tomb</em>, <em>a staircase</em> and <em>Carter</em>.")
            + p('<strong>Find the partner.</strong> A piece that starts with <em>which</em> comes right after the blank: <em>which held more than 5,000 objects</em>. What held the objects? <em>The tomb.</em>')
            + p("<strong>Match, then reread.</strong> One choice ends with the tomb: <strong>Carter uncovered a staircase leading to Tutankhamun's tomb</strong>. In the others, the piece would touch <em>Carter</em> or <em>a staircase</em>.")), 0),
        tech('Try it', label('Try It') + t3 + check(
            p('The note in parentheses describes a waterway, so the choice has to end with <strong>the old canal</strong>. One choice does: <em>passes the mill and then follows the old canal</em>. The other three end with <em>the mill</em>, and a mill is not a waterway.'))
             + t4 + check(
            p('Here the noun is printed and the blank holds the note. The note touches <em>the Marlow River</em>, so it has to describe a river: <strong>(a slow, muddy waterway that floods each spring)</strong>. The other notes describe the bridge or an engineer, and neither one is next to the blank.')), 1),
        tech('Try It: Tap What It Describes', label('Try It')
             + p('The opening phrase is highlighted in gold. Tap who or what it describes. That noun is not always right after the comma. When it is not, the feedback shows the sentence rewritten.') + taps, 2),
        tech('Try It: Next to Its Noun?', label('Try It')
             + p('Read the noun before the gold piece straight into it. Does the sentence say what the writer means? The items come in pairs.') + drills, 0),
    ])


# ====================================================================== PARALLEL STRUCTURE
def tab_par():
    K = 'Match the form'
    we = lq('Before each flight, a hot-air balloon pilot checks the weather, inspects the burner, and ___ the passengers on how to land.',
            ['briefing', 'to brief', 'briefs', 'having briefed'], 2, 'Parallel worked example', 'List of three')
    t1 = lq('A good trail map shows the length of each route, the height of each climb, and ___',
            ['where each water source is located.', 'the location of each water source.', 'each water source is located.', 'locating each water source.'],
            1, 'Parallel try it 1', 'List of three')
    t2 = lq('The city plans to widen the sidewalks, plant 300 trees, and ___ the old streetlights with LED lamps.',
            ['replacing', 'replaced', 'replacement of', 'replace'], 3, 'Parallel try it 2', 'List of three')
    t3 = lq('The success of the school garden depends on both the work of student volunteers and ___',
            ['local businesses support it.', 'whether local businesses support it.', 'the support of local businesses.', 'local businesses supporting it.'],
            2, 'Parallel try it 3', 'Pair')
    taps = ''.join([
        tap('tiL1', ['[The volunteers spent the morning]', 'clearing brush,', 'hauling gravel,', '[and]', 'to paint the trail markers'], 2,
            'The volunteers spent the morning clearing brush, hauling gravel, and painting the trail markers.',
            'The first two items begin with <em>-ing</em> words: <em>clearing</em>, <em>hauling</em>. The third begins with <em>to paint</em>.',
            {0: '<em>Clearing</em> matches <em>hauling</em>, so this item fits the pattern.', 1: '<em>Hauling</em> matches <em>clearing</em>, so this item fits the pattern.'},
            FIXED, ASK_FORM, K_ODD),
        tap('tiL2', ['[The new trail guide is]', 'clear,', 'short,', '[and]', 'it is easy to carry'], 2,
            'The new trail guide is clear, short, and easy to carry.',
            'The first two items are single describing words. The third is a whole sentence with its own subject, <em>it</em>.',
            {0: '<em>Clear</em> is a describing word, and so is <em>short</em>. This item fits the pattern.', 1: '<em>Short</em> is a describing word, and so is <em>clear</em>. This item fits the pattern.'},
            FIXED, ASK_FORM, K_ODD),
        tap('tiL3', ['[Before each hike, the ranger]', 'checks the forecast,', 'packed the first-aid kit,', '[and]', 'fills the water bottles'], 1,
            'Before each hike, the ranger checks the forecast, packs the first-aid kit, and fills the water bottles.',
            'Two of the verbs end in <em>-s</em>: <em>checks</em>, <em>fills</em>. <em>Packed</em> has moved to the past. The item that breaks the pattern is not always the last one.',
            {0: '<em>Checks</em> matches <em>fills</em>, so this item fits the pattern.', 2: '<em>Fills</em> matches <em>checks</em>, so this item fits the pattern.'},
            FIXED, ASK_FORM, K_ODD),
    ])
    return ''.join([
        sec(1, 'Items That Share a Job Share a Form'),
        card(p('A list puts several items side by side. Each item does the same job in the sentence, so each one takes the same form. Grammar books call this <em>parallel structure</em>.')
             + stack('The crew', ['<b>cleared</b> the trail,', '<b>repaired</b> the bridge, and', '<b>posted</b> new signs.'])
             + p('Each item begins with the same kind of word: <em>cleared</em>, <em>repaired</em>, <em>posted</em>. Stack the items like this in your head, and a mismatch is easier to see.')
             + stack('The crew', ['<b>cleared</b> the trail,', '<b>repaired</b> the bridge, and', '<b>new signs</b> were posted.'], off=2)
             + p('The third item has changed shape. It has its own subject, <em>new signs</em>, and the first two do not.')
             + hbox(p('<strong>The check:</strong> read the lead-in with each item by itself. <em>The crew cleared the trail. The crew repaired the bridge. The crew posted new signs.</em> Each one should make a sentence. <em>The crew new signs were posted</em> does not.', 'margin:0;'))),
        tech('Read the First Word of Each Item', label('Concept')
             + p('The form of an item shows in its first word or two. Find the items that are printed in the sentence, and read how each one begins.')
             + tells([
                 ('<em>-ing</em> words', '<em>The volunteers spent the day <b>clearing</b> brush, <b>hauling</b> gravel, and <b>painting</b> trail markers.</em>'),
                 ('Plain verbs', '<em>Visitors can <b>hike</b> the ridge, <b>fish</b> in the lake, or <b>camp</b> near the cabin.</em>'),
                 ('Verbs that share a time', '<em>Each morning the ranger <b>checks</b> the weather, <b>unlocks</b> the gate, and <b>raises</b> the flag.</em>'),
                 ('Noun phrases', '<em>The pack holds <b>a map</b>, <b>a compass</b>, and <b>a first-aid kit</b>.</em>'),
             ])
             + p('When two items are printed in the sentence and they match, the blank matches them.', 'margin:12px 0 0;')
             + p('The items do not have to be the same length. One can be two words and the next can be ten. Only the form has to match.', 'margin:8px 0 0;')
             + idea('<strong>The word <em>to</em>.</strong> <em>To</em> can appear once, before the first item, or before each item. <em>The crew plans <b>to clear</b> the trail, <b>repair</b> the bridge, and <b>post</b> new signs.</em> &#10003; <em>The crew plans <b>to clear</b> the trail, <b>to repair</b> the bridge, and <b>to post</b> new signs.</em> &#10003; A mix does not work: <em>to clear the trail, repair the bridge, and to post new signs.</em> &#10007;'), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> One verb in four forms: <em>briefing</em>, <em>to brief</em>, <em>briefs</em>, <em>having briefed</em>. Look around the blank. Two commas and the word <em>and</em> show a list of three.')
            + p('<strong>Find the partners.</strong> The other two items begin with <em>checks</em> and <em>inspects</em>.')
            + p('<strong>Match, then reread.</strong> The third item begins the same way: <strong>briefs</strong>. Read the lead-in with it: <em>A hot-air balloon pilot briefs the passengers on how to land.</em>')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('The first two items are noun phrases built the same way: <em>the length of each route</em>, <em>the height of each climb</em>. The third matches them: <strong>the location of each water source</strong>. The other choices turn the item into a piece with a verb in it.'))
             + t2 + check(
            p('<em>To</em> appears once, before the first item: <em>to widen</em>. The second item is the plain verb <em>plant</em>, so the third is the plain verb <strong>replace</strong>. Read the lead-in with it: <em>The city plans to replace the old streetlights.</em>')), 2),
        tech('Two Items: Pairs', label('Concept')
             + p('Two items joined by <em>and</em>, <em>or</em> or <em>but</em> match in the same way.')
             + txt('Hikers may <b>camp</b> by the lake or <b>stay</b> in the cabin.', 'The trail is known for <b>its steep climbs</b> and <b>its wide views</b>.')
             + p('With two items there is no comma to mark a list, so the first job is to find the pair. Look for <em>and</em>, <em>or</em> or <em>but</em> next to the blank. Then look to the other side of that word for the item the blank has to match.')
             + two('Lines up',
                   txt('The ranger enjoys <b>leading</b> night hikes and <b>teaching</b> visitors about the stars.' + GOOD),
                   'Does not line up',
                   txt('The ranger enjoys <b>leading</b> night hikes and <b>to teach</b> visitors about the stars.' + BAD))
             + p('Some pairs come with two markers. Whatever form follows the first marker also follows the second.', 'margin:12px 0 0;')
             + tells([
                 ('<em>both</em> ... <em>and</em>', '<em>The cabin is both <b>warm</b> and <b>dry</b>.</em>'),
                 ('<em>either</em> ... <em>or</em>, <em>neither</em> ... <em>nor</em>', '<em>Hikers can either <b>camp</b> by the lake or <b>stay</b> in the cabin.</em>'),
                 ('<em>not only</em> ... <em>but also</em>', '<em>The ranger not only <b>repaired</b> the bridge but also <b>repainted</b> it.</em>'),
                 ('<em>than</em>', '<em>It is easier <b>to climb</b> the ridge than <b>to cross</b> the creek.</em>'),
             ]), 0),
        tech('Try it', label('Try It') + t3 + check(
            p('<em>Both</em> and <em>and</em> mark a pair. After <em>both</em> comes a noun phrase, <em>the work of student volunteers</em>, so a noun phrase follows <em>and</em>: <strong>the support of local businesses</strong>. The other choices add a verb.')), 1),
        tech('Try It: Tap the Item That Breaks the Pattern', label('Try It')
             + p('Each sentence has a list of three. Read how each item begins, then tap the item that does not match the other two.') + taps, 2),
    ])


# ====================================================================== COMPARISONS
def tab_cmp():
    K, KO = 'Like with like?', 'Count or amount?'
    we = lq('The wingspan of the wandering albatross, which can exceed three meters, is greater than ___',
            ['any other living bird.', 'those of any other living bird.', "that of any other living bird's.", 'that of any other living bird.'],
            3, 'Comparisons worked example', 'That of, those of')
    t1 = lq('The rings of Uranus, first detected in 1977, are far darker than ___',
            ['Saturn.', 'those of Saturn.', 'that of Saturn.', "those of Saturn's."], 1, 'Comparisons try it 1', 'That of, those of')
    t2 = lq('Unlike a piano, ___',
            ['the strings of a harpsichord are plucked, not struck.', "a harpsichord's strings are plucked, not struck.",
             'a harpsichord plucks its strings instead of striking them.', 'the sound of a harpsichord comes from strings that are plucked, not struck.'],
            2, 'Comparisons try it 2', 'Like and unlike')
    drills = ''.join([
        choose('tiK1', 'The roads in the city are wider than the countryside.', WORKS, 1,
               'This compares roads with the countryside. Like with like: <em>wider than the roads in the countryside</em>, or <em>wider than those in the countryside</em>.', K),
        choose('tiK2', 'The roads in the city are wider than those in the countryside.', WORKS, 0,
               '<em>Those</em> stands in for <em>the roads</em>, so roads are compared with roads.', K),
        choose('tiK3', "My sister's handwriting is neater than my brother.", WORKS, 1,
               "This compares handwriting with a person. Like with like: <em>neater than my brother's</em>.", K),
        choose('tiK4', "My sister's handwriting is neater than my brother's.", WORKS, 0,
               "<em>My brother's</em> stands for <em>my brother's handwriting</em>, so handwriting is compared with handwriting.", K),
    ])
    other = ''.join([
        choose('tiO1', 'The park had ___ visitors this year than last year.', ['fewer', 'less'], 0,
               'Visitors can be counted one by one: <em>fewer visitors</em>.', KO),
        choose('tiO2', 'The ridge trail gets ___ shade than the valley trail.', ['fewer', 'less'], 1,
               'Shade is an amount, not a number of things: <em>less shade</em>.', KO),
    ])
    return ''.join([
        sec(1, 'Compare Like With Like'),
        card(p('A comparison sets two things side by side. The two things have to be the same kind of thing: a trail with a trail, a price with a price, a person with a person.')
             + two('Lines up',
                   txt(D('The trails') + ' in this park are steeper than ' + D('the trails') + ' in the valley.' + GOOD)
                   + small('Trails are compared with trails.'),
                   'Does not line up',
                   txt(D('The trails') + ' in this park are steeper than ' + D('the valley') + '.' + BAD)
                   + small('Trails are compared with a valley.'))
             + p('The second sentence can sound fine, because a reader knows what the writer means. But it says the trails are steeper than the valley itself.')
             + p('Words that signal a comparison: ' + chips('than', 'as', 'like', 'unlike', 'similar to', 'different from', 'compared with'))
             + hbox(p('<strong>The check:</strong> find the comparison word. Name the thing on each side of it. Are they the same kind of thing?', 'margin:0;'))),
        tech('Ways to Complete a Comparison', label('Concept')
             + p('The second side does not have to repeat every word of the first. Standard English has three ways to complete the same comparison.')
             + txt("Oslo's climate is colder than ___.")
             + tells([
                 ('Repeat the noun', '<em>colder than <b>the climate of Rome</b></em> &#10003;'),
                 ('Use <em>that of</em>', '<em>colder than <b>that of Rome</b></em> &#10003;<br><em>That</em> stands in for <em>the climate</em>.'),
                 ('Use a possessive alone', "<em>colder than <b>Rome's</b></em> &#10003;<br>The reader supplies <em>climate</em>."),
             ], 3)
             + p('Two versions do not work.', 'margin:12px 0 0;')
             + tells([
                 ('The thing is missing', '<em>colder than <b>Rome</b></em> &#10007;<br>A climate is compared with a city.'),
                 ('Two stand-ins at once', "<em>colder than <b>that of Rome's</b></em> &#10007;<br><em>That of</em> and the possessive each do the job. One is enough."),
             ]), 0),
        tech('<em>That of</em> or <em>Those of</em>?', label('Concept')
             + p('<em>That</em> stands in for one thing. <em>Those</em> stands in for more than one. Count the noun on the first side of the comparison.')
             + two('One thing: <em>that</em>',
                   txt(D('The roof') + ' of the new cabin is steeper than <b>that</b> of the old one.') + small('<em>That</em> = the roof.'),
                   'More than one: <em>those</em>',
                   txt(D('The windows') + ' of the new cabin are larger than <b>those</b> of the old one.') + small('<em>Those</em> = the windows.'))
             + p('This is the count from SAT Grammar 9: <em>that</em> for one thing, <em>those</em> for more than one. The verb gives a second clue. <em>Is</em> goes with a singular noun, and <em>are</em> goes with a plural one. ' + ext(G9, 'Open SAT Grammar 9: Pronouns'), 'margin-bottom:0;'), 1),
        tech('<em>Like</em> and <em>Unlike</em> at the Start of a Sentence', label('Concept')
             + p('An opener that starts with <em>like</em> or <em>unlike</em> is compared with the noun right after the comma. Those two nouns have to be the same kind of thing.')
             + two('Lines up',
                   txt('Unlike ' + D('the valley trails') + ', ' + D('the ridge trail') + ' stays open all winter.' + GOOD)
                   + small('Trails are compared with a trail.'),
                   'Does not line up',
                   txt('Unlike ' + D('the valley trails') + ', ' + D('hikers') + ' can use the ridge trail all winter.' + BAD)
                   + small('Trails are compared with hikers.'))
             + p("A possessive names the thing owned here too. <em>Like the rangers before her, <b>Elena Ortiz</b> keeps a daily log.</em> &#10003; <em>Like the rangers before her, <b>Elena Ortiz's log</b> is written by hand.</em> &#10007; The second sentence compares rangers with a log.", 'margin-bottom:0;'), 2),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>That of</em> and <em>those of</em> appear in the choices, so this is a comparison.')
            + p('<strong>Find the partner.</strong> The comparison word is <em>than</em>. On the first side is <em>the wingspan of the wandering albatross</em>. So the second side has to be a wingspan too.')
            + p("<strong>Match, then reread.</strong> <em>Wingspan</em> is one thing: <strong>that of any other living bird</strong>. <em>Any other living bird</em> alone compares a wingspan with a bird. <em>Those</em> is plural. <em>That of any other living bird's</em> uses two stand-ins where one is enough.")), 0),
        tech('Try it', label('Try It') + t1 + check(
            p("The sentence compares rings with rings. <em>Rings</em> is plural, and the verb <em>are</em> agrees: <strong>those of Saturn</strong>. <em>Saturn</em> alone compares rings with a planet. <em>That</em> is singular. <em>Those of Saturn's</em> uses two stand-ins where one is enough."))
             + t2 + check(
            p("<em>Unlike a piano</em> is compared with the noun right after the comma, so that noun has to be an instrument: <strong>a harpsichord</strong>. The other choices compare a piano with <em>the strings</em> or <em>the sound</em>. In <em>a harpsichord's strings</em>, the noun is <em>strings</em>.")), 1),
        tech('Try It: Like With Like?', label('Try It')
             + p('Name the thing on each side of <em>than</em>. Are they the same kind of thing? The items come in pairs.') + drills, 2),
        tech('Other Comparison Words', label('Concept')
             + p('Two more points about comparison words. They are short, and each has a quick check.')
             + tells([
                 ('Count or amount?', '<em>Many</em> and <em>fewer</em> go with things you can count: <em>many trails</em>, <em>fewer hikers</em>.<br><em>Much</em> and <em>less</em> go with an amount: <em>much snow</em>, <em>less rain</em>.'),
                 ('Words that go together', '<em>As</em> goes with <em>as</em>: <em>as steep as the canyon wall</em>.<br><em>More</em>, <em>less</em> or a word ending in <em>-er</em> goes with <em>than</em>: <em>steeper than</em>, <em>more crowded than</em>.'),
             ])
             + other, 0),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KB, KC, KD = 'Next to its noun?', 'Match the form', 'Like with like'
    PUP = 'which chewed through two pairs of shoes'
    SEN = 'a senior who had missed most of the season'
    LIM = '(a composer who grew up in our town)'
    A = ''.join([
        tap('skA1', ['{Running to catch the bus,}', 'Maya', 'dropped', 'her phone', 'on the sidewalk'], 0, 'Maya was running to catch the bus.',
            'Who was running? <em>Maya.</em> She comes right after the comma, so the sentence works.',
            {1: NOT_NOUN, 2: 'A phone does not run for a bus. Ask who was running.', 3: 'The sidewalk is where the phone landed. Ask who was running.'},
            CHECK, ASK_WHO, K_DESC, scored=True),
        tap('skA2', ['{Baked for an hour,}', 'the cook', 'took', 'the bread', 'out of the oven'], 2, 'Baked for an hour, the bread came out of the oven.',
            'What was baked for an hour? <em>The bread.</em> But the noun right after the comma is <em>the cook</em>, so the sentence says the cook was baked. It has to be rewritten with the bread first.',
            {0: '<em>The cook</em> comes right after the comma, but the cook was not baked. Ask what was.', 1: NOT_NOUN, 3: 'The oven did the baking. Ask what was baked.'},
            REWRITE, ASK_WHO, K_DESC, scored=True),
        tap('skA3', ['{A doctor for forty years,}', 'my grandmother', 'still reads', 'medical journals', 'each week'], 0, 'My grandmother has been a doctor for forty years.',
            'Who has been a doctor? <em>My grandmother.</em> She comes right after the comma, so the sentence works.',
            {1: NOT_NOUN, 2: 'Journals are not doctors. Ask who is.', 3: '<em>Each week</em> says when. Ask who has been a doctor.'},
            CHECK, ASK_WHO, K_DESC, scored=True),
        tap('skA4', ['{A doctor for forty years,}', "my grandmother's", 'advice', 'is trusted by', 'the whole family'], 0,
            'A doctor for forty years, my grandmother gives advice that the whole family trusts.',
            'Who has been a doctor? <em>My grandmother.</em> But the sentence names her only as an owner. The noun right after the comma is <em>advice</em>, and advice is not a doctor.',
            {1: 'Advice is not a doctor. Ask who is.', 2: NOT_NOUN, 3: 'The whole family trusts the advice. Ask who has been a doctor for forty years.'},
            REWRITE, ASK_WHO, K_DESC, scored=True),
        tap('skA5', ['{Painted bright yellow,}', "the school's", 'new buses', 'are easy to spot', 'in traffic'], 1, 'The new buses were painted bright yellow.',
            "What was painted bright yellow? <em>The buses.</em> In <em>the school's new buses</em>, the last word is the noun, and the whole noun comes right after the comma. The sentence works.",
            {0: "<em>The school's</em> tells whose buses they are. The school was not painted yellow. Ask what was.", 2: NOT_NOUN,
             3: 'Traffic was not painted yellow. Ask what was.'},
            CHECK, ASK_WHO, K_DESC, scored=True),
        tap('skA6', ['{Looking through the telescope,}', "Saturn's rings", 'were clear to', 'the students'], 2,
            "Looking through the telescope, the students could see Saturn's rings clearly.",
            "Who was looking? <em>The students.</em> But the noun right after the comma is <em>Saturn's rings</em>, so the sentence has to be rewritten with the students first.",
            {0: "<em>Saturn's rings</em> come right after the comma, but rings do not look through a telescope. Ask who was looking.", 1: NOT_NOUN},
            REWRITE, ASK_WHO, K_DESC, scored=True),
    ])
    B = ''.join([
        choose('skB1', 'We adopted a puppy from the shelter, ' + M(PUP) + '.', WORKS, 1,
               'The piece touches <em>the shelter</em>, so the sentence says the shelter chewed the shoes.', KB, scored=True,
               qtext='We adopted a puppy from the shelter, ' + PUP + '.'),
        choose('skB2', 'At the shelter, we adopted a puppy, ' + M(PUP) + '.', WORKS, 0,
               'The piece touches <em>a puppy</em>, and the puppy did the chewing.', KB, scored=True,
               qtext='At the shelter, we adopted a puppy, ' + PUP + '.'),
        choose('skB3', "The winning goal was scored by the team's captain, " + M(SEN) + '.', WORKS, 0,
               "The piece touches <em>the team's captain</em>, and the captain is the senior.", KB, scored=True,
               qtext="The winning goal was scored by the team's captain, " + SEN + '.'),
        choose('skB4', "The team's captain scored the winning goal, " + M(SEN) + '.', WORKS, 1,
               'The piece touches <em>the winning goal</em>, so the sentence calls the goal a senior.', KB, scored=True,
               qtext="The team's captain scored the winning goal, " + SEN + '.'),
        choose('skB5', 'The concert ended with a new piece by Rosa Lim ' + M(LIM) + '.', WORKS, 0,
               'The note touches <em>Rosa Lim</em>, and she is the composer.', KB, scored=True,
               qtext='The concert ended with a new piece by Rosa Lim ' + LIM + '.'),
        choose('skB6', "The concert ended with Rosa Lim's new piece " + M(LIM) + '.', WORKS, 1,
               "The note touches <em>piece</em>. In <em>Rosa Lim's new piece</em>, the noun is <em>piece</em>, so the sentence calls the piece a composer.", KB, scored=True,
               qtext="The concert ended with Rosa Lim's new piece " + LIM + '.'),
    ])
    C = ''.join([
        choose('skC1', 'On Saturdays, Dev likes swimming, biking, and ___ with his cousins.', ['cooking', 'to cook'], 0,
               'The first two items are <em>-ing</em> words: <em>swimming</em>, <em>biking</em>. The third matches: <em>cooking</em>.', KC, scored=True),
        choose('skC2', 'The coach told us to stretch, drink water, and ___ early.', ['arriving', 'arrive'], 1,
               '<em>To</em> appears once, before <em>stretch</em>. The next item is the plain verb <em>drink</em>, so the third is the plain verb <em>arrive</em>.', KC, scored=True),
        choose('skC3', 'Each morning, Ms. Tran opens the shop, waters the plants, and ___ the display cases.', ['dusts', 'dusting'], 0,
               'The first two verbs end in <em>-s</em>: <em>opens</em>, <em>waters</em>. The third matches: <em>dusts</em>.', KC, scored=True),
        choose('skC4', 'The job requires patience, a steady hand, and ___.', ['to see well', 'good eyesight'], 1,
               'The first two items are noun phrases: <em>patience</em>, <em>a steady hand</em>. The third matches: <em>good eyesight</em>.', KC, scored=True),
        choose('skC5', 'The new library is both ___ and easy to reach.', ['has a lot of space', 'spacious'], 1,
               '<em>Both</em> and <em>and</em> mark a pair. After <em>and</em> comes a describing phrase, <em>easy to reach</em>, so a describing word follows <em>both</em>: <em>spacious</em>.', KC, scored=True),
        choose('skC6', 'The storm not only flooded the road but also ___ two bridges.', ['damaged', 'damaging'], 0,
               '<em>Not only</em> is followed by <em>flooded</em>, so <em>but also</em> is followed by the same form: <em>damaged</em>.', KC, scored=True),
    ])
    Dq = ''.join([
        choose('skD1', 'The streets in the old town are narrower than ___.', ['the new town', 'those in the new town'], 1,
               'Streets are compared with streets. <em>Those</em> stands in for <em>the streets</em>.', KD, scored=True),
        choose('skD2', "This year's harvest was larger than ___.", ["last year's", 'last year'], 0,
               "A harvest is compared with a harvest. <em>Last year's</em> stands for <em>last year's harvest</em>.", KD, scored=True),
        choose('skD3', 'The climate of Norway is colder than ___ of Spain.', ['that', 'those'], 0,
               '<em>Climate</em> is one thing, and the verb <em>is</em> agrees: <em>that of Spain</em>.', KD, scored=True),
        choose('skD4', 'The leaves of a maple are wider than ___ of a willow.', ['that', 'those'], 1,
               '<em>Leaves</em> is plural, and the verb <em>are</em> agrees: <em>those of a willow</em>.', KD, scored=True),
        choose('skD5', 'Like her older brother, ___.', ['Nadia plays the cello', "Nadia's instrument is the cello"], 0,
               "<em>Like her older brother</em> is compared with the noun right after the comma. A person is compared with a person: <em>Nadia</em>. In <em>Nadia's instrument</em>, the noun is <em>instrument</em>.", KD, scored=True),
        choose('skD6', 'The battery in the new phone lasts longer than ___.', ['the old phone', 'the one in the old phone'], 1,
               'A battery is compared with a battery. <em>The one</em> stands in for <em>the battery</em>.', KD, scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with finding the partner is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Tap What It Describes', 'The opening phrase is highlighted in gold. Tap who or what it describes. Three of the six sentences work as written. In the other three, the noun is not where it belongs, and the feedback shows the sentence rewritten.', A, 0),
        setbox('B', 'Next to Its Noun?', 'Read the noun before the gold piece straight into it. Does the sentence say what the writer means? The items come in pairs.', B, 1),
        setbox('C', 'Match the Form', 'Find the list or the pair, and read how the other items begin. Then choose the form that matches.', C, 2),
        setbox('D', 'Like With Like', 'Name the thing on each side of the comparison. Choose the version that compares the same kind of thing.', Dq, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    MO, PA, CO = SKILL_ORDER
    q('The Golden Gate Bridge links San Francisco to the hills of Marin County. Completed in 1937, ___',
      ['engineers had designed the longest main span of any suspension bridge in the world.',
       'the bridge had the longest main span of any suspension bridge in the world for 27 years.',
       'San Francisco had the suspension bridge with the longest main span in the world for 27 years.',
       'the record for the longest main span of any suspension bridge belonged to it for 27 years.'], 1, MO, 'Opening phrase',
      'What was completed in 1937? <em>The bridge.</em> That noun comes right after the comma. Engineers, San Francisco and a record were not completed in 1937.')
    q('Beavers reshape a valley by cutting down trees, damming streams, and ___ the low ground behind their dams.',
      ['to flood', 'flooded', 'flooding', 'floods'], 2, PA, 'List of three',
      'The blank is the third item in a list. The first two begin with <em>-ing</em> words, <em>cutting</em> and <em>damming</em>, so the third does too: <em>flooding</em>. Read the lead-in with it: <em>by flooding the low ground</em>.')
    q('In 1960, Jane Goodall began studying wild chimpanzees at Gombe, in what is now Tanzania. Watching one chimpanzee strip the leaves from a twig and use it to fish for termites, ___',
      ['the idea that only humans make tools was overturned by Goodall.',
       "Goodall's notes showed that humans are not the only animals that make tools.",
       'Goodall realized that humans are not the only animals that make tools.',
       'it became clear to Goodall that humans are not the only animals that make tools.'], 2, MO, 'Opening phrase',
      "Who was watching the chimpanzee? <em>Goodall.</em> Her name comes right after the comma. <em>Goodall's notes</em> names the notes, and notes do not watch. An idea and <em>it</em> were not watching either.")
    q('On Mars, a dropped hammer would fall more slowly than it does on Earth: the surface gravity of Mars is only about 38 percent as strong as ___',
      ['that of Earth.', 'Earth.', 'those of Earth.', "that of Earth's."], 0, CO, 'That of, those of',
      "The sentence compares the surface gravity of Mars with the surface gravity of Earth. <em>Gravity</em> is one thing, so <em>that of Earth</em> stands in for it. <em>Earth</em> alone compares gravity with a planet. <em>Those</em> is plural, and <em>that of Earth's</em> uses two stand-ins where one is enough.")
    q('The speed of a river depends on the slope of its bed, the volume of its water, and ___',
      ['how rough its channel is.', 'the roughness of its channel.', 'its channel is rough.', 'whether its channel is rough.'], 1, PA, 'List of three',
      'The blank is the third item in a list. The first two are noun phrases built the same way: <em>the slope of its bed</em>, <em>the volume of its water</em>. The third matches them: <em>the roughness of its channel</em>. The other choices turn the item into a piece with a verb in it.')
    q('Srinivasa Ramanujan worked as a clerk in the Indian city of Madras and had almost no formal training in mathematics. Largely self-taught, ___',
      ["Ramanujan's letters to the Cambridge mathematician G. H. Hardy contained dozens of original formulas.",
       'the Cambridge mathematician G. H. Hardy received letters from Ramanujan that contained dozens of original formulas.',
       'dozens of original formulas filled the letters that Ramanujan sent to the Cambridge mathematician G. H. Hardy.',
       'Ramanujan sent dozens of original formulas in letters to the Cambridge mathematician G. H. Hardy.'], 3, MO, 'Possessive after the comma',
      "Who was largely self-taught? <em>Ramanujan</em>, as the first sentence says. His name comes right after the comma. <em>Ramanujan's letters</em> names the letters, and letters are not self-taught. A choice that begins with Hardy would say that Hardy was the one who taught himself.")
    q('In a well-known chemistry demonstration, a metal spoon melts as it stirs a cup of hot tea. ___, a metal that turns to liquid at about 30 degrees Celsius.',
      ['The spoon is made of gallium', 'Gallium is the key to the demonstration', 'Gallium is used to make the spoon', 'The spoon, made of gallium, melts in the tea'], 0, MO, 'Piece after the blank',
      'A noun phrase comes right after the blank: <em>a metal that turns to liquid at about 30 degrees Celsius</em>. It describes the noun it touches, so the choice has to end with <em>gallium</em>. The other choices end with <em>the demonstration</em>, <em>the spoon</em> and <em>the tea</em>.')
    q('Visitors to the reserve are asked to stay on the marked paths and ___ the nesting birds only from a distance.',
      ['watching', 'having watched', 'watch', 'watches'], 2, PA, 'Pair',
      'The word <em>and</em> joins two things that visitors are asked to do. The first is <em>to stay</em>, so the second is <em>watch</em>, and the word <em>to</em> does not have to be repeated. Read the lead-in with it: <em>Visitors are asked to watch the nesting birds only from a distance.</em>')
    q('Peregrine falcons hunt other birds in midair. Able to dive at more than 300 kilometers per hour, ___',
      ['the speed of the falcons makes them some of the fastest animals on Earth.',
       'the falcons are among the fastest animals on Earth.',
       'scientists rank the falcons among the fastest animals on Earth.',
       'Earth has few animals as fast as the falcons.'], 1, MO, 'Opening phrase',
      'What can dive at more than 300 kilometers per hour? <em>The falcons.</em> That noun comes right after the comma. In the first choice the noun is <em>speed</em>, and a speed does not dive. Scientists and Earth do not dive either.')
    q('Chicago and Rome lie at almost the same latitude, yet the winters in Chicago are far colder than ___',
      ['Rome.', 'that of Rome.', "those of Rome's.", 'the winters in Rome.'], 3, CO, 'Like with like',
      "The sentence compares winters with winters. <em>The winters in Rome</em> repeats the noun, so like is compared with like. <em>Rome</em> alone compares winters with a city. <em>That</em> is singular, and <em>winters</em> is plural. <em>Those of Rome's</em> uses two stand-ins where one is enough.")
    q('Preparing a fossil for display can take months. A technician ___',
      ['removes the surrounding rock, repairs any cracks, and coats the bone with a sealant.',
       'removes the surrounding rock, repairs any cracks, and coating the bone with a sealant.',
       'removes the surrounding rock, any cracks are repaired, and coats the bone with a sealant.',
       'removes the surrounding rock, repairs any cracks, and to coat the bone with a sealant.'], 0, PA, 'List of three',
      'Each choice is a list of three things the technician does. Read how each item begins. One choice keeps the same form all the way through: <em>removes</em>, <em>repairs</em>, <em>coats</em>. The others switch to <em>coating</em>, to <em>to coat</em>, or to an item with its own subject, <em>any cracks are repaired</em>.')
    q('In 1981, a national competition to design the Vietnam Veterans Memorial drew more than 1,400 entries. Still an undergraduate at Yale University, ___',
      ["Maya Lin's design was the one the judges chose.",
       'the judges chose the design submitted by Maya Lin.',
       'Maya Lin submitted the design that the judges chose.',
       'the design that the judges chose had been submitted by Maya Lin.'], 2, MO, 'Possessive after the comma',
      "Who was still an undergraduate? <em>Maya Lin.</em> Her name comes right after the comma. <em>Maya Lin's design</em> names the design, and a design is not a student. The judges were not undergraduates.")
    q("Biologists traced the decline of the island's seabirds to both the arrival of rats and ___",
      ['the nesting cliffs eroded.', 'the erosion of the nesting cliffs.', 'because the nesting cliffs eroded.', 'the nesting cliffs were eroding.'], 1, PA, 'Pair',
      '<em>Both</em> and <em>and</em> mark a pair. After <em>both</em> comes a noun phrase, <em>the arrival of rats</em>, so a noun phrase follows <em>and</em>: <em>the erosion of the nesting cliffs</em>. The other choices add a verb.')
    q('Astronomers from around the world travel to Hawaii to use ___ (a dormant volcano that rises more than 4,200 meters above sea level).',
      ['the telescopes on Mauna Kea', "Mauna Kea's telescopes", 'the Mauna Kea telescopes', 'the telescopes that Mauna Kea is known for'], 0, MO, 'Parentheses',
      'The note in parentheses describes a volcano, so the choice has to end with <em>Mauna Kea</em>. Two choices end with <em>telescopes</em>, which would call the telescopes a volcano, and one ends with <em>for</em>.')
    q('The antlers of a bull moose, which can span nearly two meters, are broader and heavier than ___',
      ['any other living deer.', 'that of any other living deer.', "those of any other living deer's.", 'those of any other living deer.'], 3, CO, 'That of, those of',
      'The sentence compares antlers with antlers. <em>Antlers</em> is plural, and the verb <em>are</em> agrees, so <em>those of</em> stands in for it. <em>Any other living deer</em> alone compares antlers with an animal. <em>That</em> is singular. Adding a possessive after <em>those of</em> uses two stand-ins where one is enough.')
    q('In some desert ant colonies, certain workers serve as living storage jars. They swallow nectar brought by other ants, swell to the size of grapes, and ___ from the ceiling of the nest until the colony needs food.',
      ['hanging', 'to hang', 'hangs', 'hang'], 3, PA, 'List of three',
      'The blank is the third thing these ants do. The first two verbs are <em>swallow</em> and <em>swell</em>, so the third is <em>hang</em>. Read the lead-in with it: <em>They hang from the ceiling of the nest.</em>')
    q('Mary Anning grew up in the English seaside town of Lyme Regis in the early 1800s. ___, which had lain in the rock for about 200 million years.',
      ['Anning and her brother uncovered the skeleton of an ichthyosaur in the cliffs near their home',
       'In the cliffs near their home, Anning and her brother uncovered the skeleton of an ichthyosaur',
       'The skeleton of an ichthyosaur was uncovered in the cliffs near their home by Anning and her brother',
       'The cliffs near their home were where the skeleton of an ichthyosaur was uncovered by Anning and her brother'], 1, MO, 'Piece after the blank',
      'A piece that starts with <em>which</em> comes right after the blank. What had lain in the rock for about 200 million years? <em>The ichthyosaur.</em> One choice ends with it. The others end with <em>their home</em> or <em>her brother</em>.')
    q('For a wildlife agency, it is usually far cheaper to keep an invasive species out of a lake than ___ the species once it has spread.',
      ['removing', 'removed', 'having removed', 'to remove'], 3, PA, 'Pair',
      '<em>Than</em> sets two actions side by side. The first is <em>to keep</em>, so the second is <em>to remove</em>. The pair reads <em>cheaper to keep a species out than to remove it</em>.')
    q('Unlike most other mammals, ___',
      ['laying eggs is how the platypus reproduces.', 'eggs are laid by the platypus.', 'the platypus lays eggs.', "the platypus's method of reproduction is to lay eggs."], 2, CO, 'Like and unlike',
      "<em>Unlike most other mammals</em> is compared with the noun right after the comma, so that noun has to be a mammal: <em>the platypus</em>. The other choices compare mammals with <em>laying eggs</em>, with <em>eggs</em> or with a <em>method</em>. In <em>the platypus's method</em>, the noun is <em>method</em>.")
    q('Ceres is the largest object in the asteroid belt. Orbiting the Sun between Mars and Jupiter, ___',
      ['Ceres was discovered in 1801 by the astronomer Giuseppe Piazzi.',
       'the astronomer Giuseppe Piazzi discovered Ceres in 1801.',
       'the discovery of Ceres was made in 1801 by the astronomer Giuseppe Piazzi.',
       'in 1801 the astronomer Giuseppe Piazzi discovered Ceres.'], 0, MO, 'Opening phrase',
      'What orbits the Sun between Mars and Jupiter? <em>Ceres.</em> That name comes right after the comma. The other choices begin with the astronomer, with <em>the discovery</em>, or with a date and then the astronomer.')
    return Q


def tab_practice(Q):
    n = len(Q)
    qs = ''.join(practice_q(i + 1, *row) for i, row in enumerate(Q))
    bar = ('<div class="timer-bar"><span class="timer-val" id="timerVal">15:00</span>'
           '<button class="btn btn-green" id="timerBtn" onclick="toggleTimer()">Start timer</button>'
           '<button class="btn btn-ghost" onclick="resetTimer()">Reset</button><span class="tp-sep"></span><span class="tp-label">Tools</span>'
           '<button class="tool-btn" data-tool="highlight" onclick="setTool(&quot;highlight&quot;, this)"><span class="tool-ico">&#9998;</span> Highlight</button>'
           '<button class="tool-btn" data-tool="cross" onclick="setTool(&quot;cross&quot;, this)"><span class="tool-ico">&#10005;</span> Cross out</button>'
           '<button class="tool-btn tp-clear" onclick="clearMarks()">Clear marks</button>'
           '<span class="progress" id="progress">0 of %d answered</span>'
           '<div class="tool-hint">No tool selected. Pick <strong>Highlight</strong>, then select text in a passage or choice. Pick <strong>Cross out</strong>, then click a choice to eliminate it or click a word to strike it.</div></div>' % n)
    return ''.join([
        sec(1, 'Practice Section: %d Questions' % n),
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: read the choices, find the partner, then match and reread. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. Highlighting the describing phrase or the other items in the list is a good habit here. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question. Some of these have long choices, but the texts are short, so 15 minutes for these %d is a reasonable target.' % n, 'margin-bottom:0;')),
        bar, '<div class="qgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


# ====================================================================== STRATEGY TIPS
def tab_tips():
    num = [0]

    def tip(title, body):
        num[0] += 1
        return '<div class="tip"><h4><span class="tip-num">%d</span>%s</h4><p>%s</p></div>' % (num[0], ty(title), ty(body))
    return ''.join([
        sec(1, 'Strategy Tips: The Whole Guide in One Page'),
        card('<h3 style="margin:0 0 8px;">The seven rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Read the choices first', 'The same words in a different order point to a describing phrase. One item in several forms points to a list or a pair. <em>That of</em> and <em>those of</em> point to a comparison.')
             + tip('Find the partner', 'The blank lines up with something that is printed in the sentence: a describing phrase, the other items in a list, or the other side of a comparison. Find it before you choose.')
             + tip('Read what the sentence says', 'A sentence can sound fine because you know what the writer meant. After you choose, reread it and check what it says.'), 0),
        tech('Modifiers',
             tip('Ask who or what', 'Cover the rest of the sentence and ask who or what the opening phrase describes.')
             + tip('Look right after the comma', 'That noun comes first after the comma. Compare how the four choices begin.')
             + tip('In a possessive, the last word is the noun', "<em>The ranger's map</em> is a map. If the opening phrase describes a person, a choice that begins with the person's possessive does not fit.")
             + tip('Check the end that touches', 'A piece that starts with <em>which</em>, a noun phrase after a comma, and a note in parentheses describe the noun right before them. When the piece follows the blank, compare how the four choices end.'), 1),
        tech('Parallel Structure',
             tip('Read the first word of each item', 'The form of an item shows in how it begins: <em>clearing</em>, <em>hauling</em>, <em>painting</em>. When two items match, the third matches them.')
             + tip('Try the lead-in with each item', '<em>The crew cleared the trail. The crew repaired the bridge. The crew posted new signs.</em> Each item should finish the sentence by itself.')
             + tip('Find the pair', 'Next to the blank, look for <em>and</em>, <em>or</em>, <em>but</em> or <em>than</em>. The item on the other side of that word is the one to match.'), 2),
        tech('Comparisons',
             tip('Name both sides', 'Find the comparison word, then name the thing on each side. A trail is compared with a trail, and a person with a person.')
             + tip('Count for <em>that</em> or <em>those</em>', '<em>That of</em> stands in for one thing. <em>Those of</em> stands in for more than one.')
             + tip('One stand-in is enough', "<em>That of Rome</em> works. <em>Rome's</em> works. <em>That of Rome's</em> uses both, so it does not."), 0),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'Born in Warsaw in 1867, ___',
                ["Marie Curie's two Nobel Prizes were in physics and chemistry.",
                 'Marie Curie won Nobel Prizes in both physics and chemistry.',
                 'Nobel Prizes in both physics and chemistry were won by Marie Curie.',
                 'physics and chemistry were the fields in which Marie Curie won Nobel Prizes.'], 1,
                "Who was born in Warsaw in 1867? <em>Marie Curie.</em> Her name comes right after the comma. <em>Marie Curie's two Nobel Prizes</em> names the prizes, and prizes are not born. The other two choices begin with the prizes and with two fields of science.")
    e2 = exit_q(2, "The hikers stopped for lunch at ___, which had been built from pine logs by the park's first ranger.",
                ['the lake beside the old cabin', 'the old cabin beside the lake', "the old cabin's lake", 'the old cabin, on the shore of the lake'], 0,
                'A piece that starts with <em>which</em> comes right after the blank. What had been built from pine logs? <em>The cabin.</em> One choice ends with <em>the old cabin</em>. The other three end with <em>the lake</em>, and a lake is not built from logs.')
    e3 = exit_q(3, 'To get ready for the science fair, the students tested their designs, recorded the results, and ___ a poster.',
                ['making', 'to make', 'makes', 'made'], 3,
                'The blank is the third item in a list. The first two verbs are <em>tested</em> and <em>recorded</em>, so the third matches them: <em>made</em>. Read the lead-in with it: <em>The students made a poster.</em>')
    e4 = exit_q(4, 'The surface area of the Pacific Ocean is greater than ___',
                ['all the continents combined.', 'those of all the continents combined.', 'that of all the continents combined.', "that of all the continents' combined."], 2,
                "The sentence compares a surface area with a surface area. <em>Surface area</em> is one thing, so <em>that of</em> stands in for it. <em>All the continents combined</em> alone compares an area with the continents. <em>Those</em> is plural, and the last choice adds a possessive after <em>that of</em>, which uses two stand-ins where one is enough.")
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3, e4,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices are long. Make it an if-then. (Shape: "If the sentence opens with a describing phrase, <span style="white-space:nowrap;">I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review the commas around a describing piece, go back to ' + ext(G3, 'SAT Grammar 3: Commas 1'), 'font-size:14px;')
             + p('To review the commas in a list, go back to ' + ext(G5, 'SAT Grammar 5: Commas 3'), 'font-size:14px;')
             + p('To review matching a verb to its subject and a pronoun to its noun, go back to ' + ext(G8, 'SAT Grammar 8: Verbs') + ' and ' + ext(G9, 'SAT Grammar 9: Pronouns'), 'font-size:14px;')
             + p('For mixed practice with verbs, pronouns and the three topics on this sheet, try ' + ext(G11, 'SAT Grammar 11: Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'mod': tab_mod(), 'par': tab_par(), 'cmp': tab_cmp(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': row[2], 'skill': row[3], 'place': row[4], 'L': 'ABCD'} for i, row in enumerate(Q)]
    return tabs, key


# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS
# Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
# wrong choice a mistake tag (an id of the shared mistake list, mistakes.json), for the question bank, the skill tree and
# the diagnostic. The rules are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7); the format of
# this table, and the command that prints the sheet's tag file, are in grammar_tags.py. The table is data only: the page
# this content file builds does not change with it. Tagged by Opus 5.5 (high effort) on 2026-12-26, after the sheet was built.
TAG_SOURCE = 'sat-grammar-modifiers-parallel-structure-and-comparisons'
TAG_DIFFICULTY = {
    'hard': 'P6 P12 P14 P17',
}
TAGS = {
    'tiG1': ('modifier-opening-phrase', {'B': ('form', 'Checked a list first; the choices change what comes right after the opening phrase.'), 'C': ('form', 'Checked a comparison first; the choices change what comes right after the opening phrase.')}),
    'tiG2': ('parallel-list', {'A': ('form', 'Checked a describing phrase first; the choices change the form of a list item.'), 'C': ('form', 'Checked a comparison first; the choices change the form of a list item.')}),
    'tiG3': ('comparison-that-of-those-of', {'A': ('form', 'Checked a describing phrase first; the choices change what is compared.'), 'B': ('form', 'Checked a list first; the choices change what is compared.')}),
    'tiG4': ('modifier-next-to-its-noun', {'B': ('form', 'Checked a list first; the choices change which noun sits next to the describing piece.'), 'C': ('form', 'Checked a comparison first; the choices change which noun sits next to the describing piece.')}),
    'L1': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the ocean floor right after the comma, but the opening phrase describes Earle.'), 'B': ('form.opening-phrase-other-noun', 'The possessive "Earle\'s walk" names the thing owned, so the opening phrase would describe it, not Earle.'), 'D': ('form.opening-phrase-other-noun', 'Puts a depth right after the comma, but the opening phrase describes Earle.')}),
    'L2': ('modifier-possessive-after-comma', {'B': ('form.opening-phrase-other-noun', 'The possessive "Harriet Quimby\'s flight" names the thing owned, so the opening phrase would describe it, not Quimby.'), 'C': ('form.opening-phrase-other-noun', 'Puts the English Channel right after the comma, but the opening phrase describes Quimby.'), 'D': ('form.opening-phrase-other-noun', 'Puts a flight right after the comma, but the opening phrase describes Quimby.')}),
    'L3': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts scientists right after the comma, but the opening phrase describes the reef.'), 'B': ('form.opening-phrase-other-noun', 'Puts visitors right after the comma, but the opening phrase describes the reef.'), 'C': ('form.opening-phrase-other-noun', 'Puts Earth right after the comma, but the opening phrase describes the reef.')}),
    'L4': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'The describing piece lands next to Carter, not the noun it describes.'), 'C': ('form.describing-piece-misplaced', 'The describing piece lands next to the staircase, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to Carter, not the noun it describes.')}),
    'L5': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'The describing piece lands next to the mill, not the noun it describes.'), 'B': ('form.describing-piece-misplaced', 'The describing piece lands next to the mill, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to the mill, not the noun it describes.')}),
    'L6': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'The piece describes the bridge, but it lands next to the river.'), 'C': ('form.describing-piece-misplaced', 'The piece describes a person the sentence never names.'), 'D': ('form.describing-piece-misplaced', 'The piece describes the bridge, but it lands next to the river.')}),
    'tiW1': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'Accepts a describing piece that sits next to the wrong noun.')}),
    'tiW2': ('modifier-next-to-its-noun', {'B': ('form', 'Calls a describing piece misplaced when it sits next to its noun.')}),
    'tiW3': ('modifier-next-to-its-noun', {'B': ('form', 'Calls a describing piece misplaced when it sits next to its noun.')}),
    'tiW4': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'Accepts a describing piece that sits next to the wrong noun.')}),
    'skB1': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'Accepts a describing piece that sits next to the wrong noun.')}),
    'skB2': ('modifier-next-to-its-noun', {'B': ('form', 'Calls a describing piece misplaced when it sits next to its noun.')}),
    'skB3': ('modifier-next-to-its-noun', {'B': ('form', 'Calls a describing piece misplaced when it sits next to its noun.')}),
    'skB4': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'Accepts a describing piece that sits next to the wrong noun.')}),
    'skB5': ('modifier-next-to-its-noun', {'B': ('form', 'Calls a describing piece misplaced when it sits next to its noun.')}),
    'skB6': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'Accepts a describing piece that sits next to the wrong noun.')}),
    'L7': ('parallel-list', {'A': ('form.not-parallel', '"briefing" does not match the form of the other items.'), 'B': ('form.not-parallel', '"to brief" does not match the form of the other items.'), 'D': ('form.not-parallel', '"having briefed" does not match the form of the other items.')}),
    'L8': ('parallel-list', {'A': ('form.not-parallel', '"where each water source is located" does not match the form of the other items.'), 'C': ('form.not-parallel', 'A full clause does not match the form of the other items.'), 'D': ('form.not-parallel', '"locating" does not match the form of the other items.')}),
    'L9': ('parallel-list', {'A': ('form.not-parallel', '"replacing" does not match the form of the other items.'), 'B': ('form.not-parallel', '"replaced" does not match the form of the other items.'), 'C': ('form.not-parallel', '"replacement of" does not match the form of the other items.')}),
    'L10': ('parallel-pair', {'A': ('form.not-parallel', 'A full clause does not match the form of the other items.'), 'B': ('form.not-parallel', '"whether ..." does not match the form of the other items.'), 'D': ('form.not-parallel', '"local businesses supporting it" does not match the form of the other items.')}),
    'L11': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares a thing with a place or a person, not like with like.'), 'B': ('form.pronoun-number', '"those" does not match the number of the thing compared.'), 'C': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'L12': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares a thing with a place or a person, not like with like.'), 'C': ('form.pronoun-number', '"that" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'L13': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Compares a piano with the strings of a harpsichord.'), 'B': ('form.unlike-comparison', "Compares a piano with a harpsichord's strings."), 'D': ('form.unlike-comparison', 'Compares a piano with the sound of a harpsichord.')}),
    'tiK1': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Accepts a comparison of unlike things.')}),
    'tiK2': ('comparison-like-with-like', {'B': ('form', 'Calls a like-with-like comparison broken.')}),
    'tiK3': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Accepts a comparison of unlike things.')}),
    'tiK4': ('comparison-like-with-like', {'B': ('form', 'Calls a like-with-like comparison broken.')}),
    'tiO1': ('idiom-confused-words', {'B': ('form.word-choice', '"less" is for amounts; visitors can be counted, so "fewer".')}),
    'tiO2': ('idiom-confused-words', {'A': ('form.word-choice', '"fewer" is for things you count; shade is an amount, so "less".')}),
    'skC1': ('parallel-list', {'B': ('form.not-parallel', '"to cook" does not match the form of the other items.')}),
    'skC2': ('parallel-list', {'A': ('form.not-parallel', '"arriving" does not match the form of the other items.')}),
    'skC3': ('parallel-list', {'B': ('form.not-parallel', '"dusting" does not match the form of the other items.')}),
    'skC4': ('parallel-list', {'A': ('form.not-parallel', '"to see well" does not match the form of the other items.')}),
    'skC5': ('parallel-pair', {'A': ('form.not-parallel', '"has a lot of space" does not match the form of the other items.')}),
    'skC6': ('parallel-pair', {'B': ('form.not-parallel', '"damaging" does not match the form of the other items.')}),
    'skD1': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Compares streets with a town.')}),
    'skD2': ('comparison-like-with-like', {'B': ('form.unlike-comparison', "Compares this year's harvest with last year itself.")}),
    'skD3': ('comparison-that-of-those-of', {'B': ('form.pronoun-number', '"those" does not match the number of the thing compared.')}),
    'skD4': ('comparison-that-of-those-of', {'A': ('form.pronoun-number', '"that" does not match the number of the thing compared.')}),
    'skD5': ('comparison-like-with-like', {'B': ('form.unlike-comparison', "Compares her brother with Nadia's instrument.")}),
    'skD6': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Compares a battery with a phone.')}),
    'P1': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts engineers right after the comma, but the opening phrase describes the bridge.'), 'C': ('form.opening-phrase-other-noun', 'Puts San Francisco right after the comma, but the opening phrase describes the bridge.'), 'D': ('form.opening-phrase-other-noun', 'Puts the record right after the comma, but the opening phrase describes the bridge.')}),
    'P2': ('parallel-list', {'A': ('form.not-parallel', '"to flood" does not match the form of the other items.'), 'B': ('form.not-parallel', '"flooded" does not match the form of the other items.'), 'D': ('form.not-parallel', '"floods" does not match the form of the other items.')}),
    'P3': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the idea right after the comma, but the opening phrase describes Goodall.'), 'B': ('form.opening-phrase-other-noun', 'The possessive "Goodall\'s notes" names the thing owned, so the opening phrase would describe it, not Goodall.'), 'D': ('form.opening-phrase-other-noun', 'Puts "it" right after the comma, but the opening phrase describes Goodall.')}),
    'P4': ('comparison-that-of-those-of', {'B': ('form.unlike-comparison', 'Compares a thing with a place or a person, not like with like.'), 'C': ('form.pronoun-number', '"those" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'P5': ('parallel-list', {'A': ('form.not-parallel', '"how rough its channel is" does not match the form of the other items.'), 'C': ('form.not-parallel', 'A full clause does not match the form of the other items.'), 'D': ('form.not-parallel', '"whether ..." does not match the form of the other items.')}),
    'P6': ('modifier-possessive-after-comma', {'A': ('form.opening-phrase-other-noun', 'The possessive "Ramanujan\'s letters" names the thing owned, so the opening phrase would describe it, not Ramanujan.'), 'B': ('form.opening-phrase-other-noun', 'Puts G. H. Hardy right after the comma, but the opening phrase describes Ramanujan.'), 'C': ('form.opening-phrase-other-noun', 'Puts formulas right after the comma, but the opening phrase describes Ramanujan.')}),
    'P7': ('modifier-next-to-its-noun', {'B': ('form.describing-piece-misplaced', 'The describing piece lands next to the demonstration, not the noun it describes.'), 'C': ('form.describing-piece-misplaced', 'The describing piece lands next to the spoon, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to the tea, not the noun it describes.')}),
    'P8': ('parallel-pair', {'A': ('form.not-parallel', '"watching" does not match the form of the other items.'), 'B': ('form.not-parallel', '"having watched" does not match the form of the other items.'), 'D': ('form.not-parallel', '"watches" does not match the form of the other items.')}),
    'P9': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the speed right after the comma, but the opening phrase describes the falcons.'), 'C': ('form.opening-phrase-other-noun', 'Puts scientists right after the comma, but the opening phrase describes the falcons.'), 'D': ('form.opening-phrase-other-noun', 'Puts Earth right after the comma, but the opening phrase describes the falcons.')}),
    'P10': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Compares winters with a city.'), 'B': ('form.pronoun-number', '"that" does not match the number of the thing compared.'), 'C': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'P11': ('parallel-list', {'B': ('form.not-parallel', '"coating" does not match the form of the other items.'), 'C': ('form.not-parallel', '"any cracks are repaired" does not match the form of the other items.'), 'D': ('form.not-parallel', '"to coat" does not match the form of the other items.')}),
    'P12': ('modifier-possessive-after-comma', {'A': ('form.opening-phrase-other-noun', 'The possessive "Maya Lin\'s design" names the thing owned, so the opening phrase would describe it, not Lin.'), 'B': ('form.opening-phrase-other-noun', 'Puts the judges right after the comma, but the opening phrase describes Lin.'), 'D': ('form.opening-phrase-other-noun', 'Puts the design right after the comma, but the opening phrase describes Lin.')}),
    'P13': ('parallel-pair', {'A': ('form.not-parallel', 'A full clause does not match the form of the other items.'), 'C': ('form.not-parallel', '"because ..." does not match the form of the other items.'), 'D': ('form.not-parallel', 'A full clause does not match the form of the other items.')}),
    'P14': ('modifier-next-to-its-noun', {'B': ('form.describing-piece-misplaced', 'The describing piece lands next to the telescopes, not the noun it describes.'), 'C': ('form.describing-piece-misplaced', 'The describing piece lands next to the telescopes, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to "is known for", not the noun it describes.')}),
    'P15': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares a thing with a place or a person, not like with like.'), 'B': ('form.pronoun-number', '"that" does not match the number of the thing compared.'), 'C': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'P16': ('parallel-list', {'A': ('form.not-parallel', '"hanging" does not match the form of the other items.'), 'B': ('form.not-parallel', '"to hang" does not match the form of the other items.'), 'C': ('form.not-parallel', '"hangs" does not match the form of the other items.')}),
    'P17': ('modifier-next-to-its-noun', {'A': ('form.describing-piece-misplaced', 'The describing piece lands next to their home, not the noun it describes.'), 'C': ('form.describing-piece-misplaced', 'The describing piece lands next to Anning and her brother, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to Anning and her brother, not the noun it describes.')}),
    'P18': ('parallel-pair', {'A': ('form.not-parallel', '"removing" does not match the form of the other items.'), 'B': ('form.not-parallel', '"removed" does not match the form of the other items.'), 'C': ('form.not-parallel', '"having removed" does not match the form of the other items.')}),
    'P19': ('comparison-like-with-like', {'A': ('form.unlike-comparison', 'Compares mammals with laying eggs.'), 'B': ('form.unlike-comparison', 'Compares mammals with eggs.'), 'D': ('form.unlike-comparison', "Compares mammals with the platypus's method.")}),
    'P20': ('modifier-opening-phrase', {'B': ('form.opening-phrase-other-noun', 'Puts the astronomer right after the comma, but the opening phrase describes Ceres.'), 'C': ('form.opening-phrase-other-noun', 'Puts the discovery right after the comma, but the opening phrase describes Ceres.'), 'D': ('form.opening-phrase-other-noun', 'Puts "in 1801" right after the comma, but the opening phrase describes Ceres.')}),
    'E1': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'The possessive "Marie Curie\'s two Nobel Prizes" names the thing owned, so the opening phrase would describe it, not Curie.'), 'C': ('form.opening-phrase-other-noun', 'Puts Nobel Prizes right after the comma, but the opening phrase describes Curie.'), 'D': ('form.opening-phrase-other-noun', 'Puts physics and chemistry right after the comma, but the opening phrase describes Curie.')}),
    'E2': ('modifier-next-to-its-noun', {'B': ('form.describing-piece-misplaced', 'The describing piece lands next to the lake, not the noun it describes.'), 'C': ('form.describing-piece-misplaced', 'The describing piece lands next to the lake, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The describing piece lands next to the lake, not the noun it describes.')}),
    'E3': ('parallel-list', {'A': ('form.not-parallel', '"making" does not match the form of the other items.'), 'B': ('form.not-parallel', '"to make" does not match the form of the other items.'), 'C': ('form.not-parallel', '"makes" does not match the form of the other items.')}),
    'E4': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares a surface area with the continents themselves.'), 'B': ('form.pronoun-number', '"those" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'skA1': 'modifier-opening-phrase',
    'skA2': 'modifier-opening-phrase',
    'skA3': 'modifier-opening-phrase',
    'skA4': 'modifier-possessive-after-comma',
    'skA5': 'modifier-possessive-after-comma',
    'skA6': 'modifier-opening-phrase',
}
# ---------------------------------------------------------------- END OF TAGS
