"""SAT Grammar 7: Transitions and Punctuation, Mixed Review. Content only.

A cumulative review of SAT Grammar 1 to 6: transitions, sentence boundaries, the three comma sheets and apostrophes.
Every sentence, passage and question here is original to Learning Curve Collective.
A prep book's cumulative review was used for coverage only: which concepts to test and in what mix.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *
from content_commas1 import ext, G1, G2, C2, C3

TITLE = 'SAT Grammar 7: Transitions and Punctuation, Mixed Review'
FILE = 'SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 7 &bull; Mixed Review of Parts 1 to 6'
TIME = 1500
T, B, X, E, J, A = SKILL_ORDER = ['Transitions', 'Sentence boundaries', 'Extra information', 'Essential or extra', 'Comma jobs', 'Apostrophes']
EXTRA_JS = ['engine_choose.js']
EXTRA_CSS = ['extra_choose.css']
C1 = SITE + 'test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html'
G6 = SITE + 'test-prep/sat/SAT-Grammar-6-Apostrophes.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('types', 'Read the Choices', 'techniques'), ('map', 'Rules at a Glance', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

TYPES = ['Transition', 'Sentence boundary', 'Commas around a piece', 'Apostrophe']
SP = ['Period or semicolon', 'Comma', 'No mark']
CN = ['Comma', 'No comma']


def steps3(items):
    colors = ['#5E6C39', '#DDA25E', '#8B5E3C']
    return '<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">' + ''.join(
        '<div class="beast-tile" style="border-color:%s;"><div class="beast-letter" style="background:%s;">%d</div>'
        '<div class="beast-name">%s</div><div class="beast-desc">%s</div></div>' % (colors[i], colors[i], i + 1, ty(h), ty(b))
        for i, (h, b) in enumerate(items)) + '</div>'


def qtype(sid, choices, ans, why, scored=False):
    """Name the question type from its four answer choices."""
    line = 'The choices: ' + ' &middot; '.join('<em>%s</em>' % c for c in choices)
    return choose(sid, line, TYPES, ans, why, 'Name the question type', scored=scored, qtext='The choices: ' + ' / '.join(choices))


def table(heads, rows, minw=640):
    th = 'text-align:left;'
    td = 'text-align:left;vertical-align:top;'
    head = ''.join('<th style="%s">%s</th>' % (th, h) for h in heads)
    body = ''.join('<tr>' + ''.join('<td style="%s">%s</td>' % (td + ('font-weight:600;color:var(--green-dark);' if i == 0 else ''), ty(c))
                                    for i, c in enumerate(r)) + '</tr>' for r in rows)
    return ('<div class="series-table-wrap" style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin-top:10px;">'
            '<table class="data-table series-table" style="min-width:%dpx;width:100%%;"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (minw, head, body)
            + p('On a phone, swipe the table sideways to see every column.', 'font-size:12.5px;color:var(--text-medium);margin:8px 0 0;'))


SHEETS = [
    ('SAT Grammar 1: Transitions', G1), ('SAT Grammar 2: Sentence Boundaries', G2), ('SAT Grammar 3: Commas 1', C1),
    ('SAT Grammar 4: Commas 2', C2), ('SAT Grammar 5: Commas 3', C3), ('SAT Grammar 6: Apostrophes', G6),
]
G8 = SITE + 'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html'


# ====================================================================== GAME PLAN
def tab_gameplan():
    demo = qtype('tiG1', ['lake, which', 'lake. Which', 'lake; which', 'lake which,'], 1,
                 'The choices put a comma, a period, a semicolon or nothing between the same two chunks of words. That is a sentence boundary question. Decide whether each side is a complete sentence, then choose the mark.')
    covers = tells([
        ('Grammar 1: Transitions', 'Choose the word that shows how two sentences relate: Same, So, or Switch.<br>' + ext(G1, 'Open Grammar 1')),
        ('Grammar 2: Sentence Boundaries', 'Judge each side of the blank. Two sentences need a stop. A sentence and a fragment need a pause.<br>' + ext(G2, 'Open Grammar 2')),
        ('Grammar 3: Commas 1', 'Extra information lifts out and takes a mark at both ends.<br>' + ext(C1, 'Open Grammar 3')),
        ('Grammar 4: Commas 2', 'Ask which one. A name or a <em>who</em> part that tells which one takes no commas.<br>' + ext(C2, 'Open Grammar 4')),
        ('Grammar 5: Commas 3', 'Name the job of each comma. A comma with no job comes out.<br>' + ext(C3, 'Open Grammar 5')),
        ('Grammar 6: Apostrophes', 'One owner or more than one? Does the owner word end in <em>s</em>? Those two questions place the apostrophe. A plain plural takes none.<br>' + ext(G6, 'Open Grammar 6')),
    ], 3)
    return ''.join([
        sec(1, 'What This Review Covers'),
        card(p('Each of the first six grammar sheets practiced one skill at a time. On the test, the question types are mixed together, and no heading tells you which one you are looking at. This sheet practices that step: recognizing the question type, then using the check that fits it.')
             + p('There is no new rule here. If a section feels unfamiliar, the link in its box opens the sheet that teaches it.') + covers),
        sec(2, 'Start With the Choices'),
        card(p('The four answer choices usually show what a question is testing before you finish reading the passage. Look at what changes from one choice to the next.')
             + steps3([('Read the choices', 'Notice what changes from choice to choice: the word, the punctuation mark, or the apostrophe.'),
                       ('Name the question type', 'Transition, sentence boundary, commas around a piece, or apostrophe.'),
                       ('Use that check', 'Each type has one main check. Run it, then read your answer back in the whole sentence.')])
             + p('Try it on one set of choices. What type of question is this?', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>Each question tests one skill.</strong> Once you have named the question type, you know which check to use.', 'margin:0;')), green=True),
        sec(3, 'Four Question Types'),
        card(p('Almost every question on this sheet is one of these four types. The third column is the first check to run.')
             + table(('Question type', 'What changes in the choices', 'First check', 'Taught in'), [
                 ('Transition', 'A word or phrase such as <em>however</em>, <em>therefore</em> or <em>for example</em>, followed by a comma.',
                  'Sum up the sentence before the blank and the sentence after it. Decide: Same, So, or Switch.', ext(G1, 'Grammar 1')),
                 ('Sentence boundary', 'The mark between two chunks: period, semicolon, colon, dash, comma, or no mark.',
                  'Is each side a complete sentence? Two sentences need a stop. A comma alone cannot hold them apart.', ext(G2, 'Grammar 2')),
                 ('Commas around a piece', 'Commas or dashes that appear and disappear around a name, a description or a short phrase.',
                  'Lift the piece out. If it is extra, mark both ends. Then name the job of every other comma.', ext(C1, 'Grammar 3') + ' ' + ext(C2, 'Grammar 4') + ' ' + ext(C3, 'Grammar 5')),
                 ('Apostrophe', 'The same word with and without an apostrophe: <em>workers</em>, <em>worker\'s</em>, <em>workers\'</em>.',
                  'Does the word own the noun after it? If so, is there one owner or more than one?', ext(G6, 'Grammar 6')),
             ])
             + p('As you practice, start by identifying the question type. Then use the check that fits it, and make sure your answer works in the whole sentence.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')),
        idea('<strong>How to use this sheet.</strong> Warm up on the Skill Practice tab, work the Practice Section with or without the timer, and use the results on My Answers to see which of the six sheets to revisit first.'),
    ])


# ====================================================================== READ THE CHOICES
def tab_types():
    cues = tells([
        ('Transition', 'Four different linking words, each followed by a comma. The punctuation is the same in every choice.<br><em>However, &middot; Therefore, &middot; Similarly, &middot; For example,</em>'),
        ('Sentence boundary', 'The same words in every choice, with a different mark between them. Sometimes one word changes too, such as <em>it</em> and <em>which</em>.<br><em>dawn. It &middot; dawn, it &middot; dawn; and it &middot; dawn it</em>'),
        ('Commas around a piece', 'Commas or dashes move around a name or a describing phrase.<br><em>Ortiz, a retired pilot, &middot; Ortiz a retired pilot, &middot; Ortiz, a retired pilot</em>'),
        ('Apostrophe', 'One or two words repeated with the apostrophe in different places.<br><em>owls nests &middot; owl\'s nests &middot; owls\' nests &middot; owls nest\'s</em>'),
    ])
    we = lq('The reservoir supplies water to three ___ can meet demand in a dry summer.',
            ['towns, however, only one of them', 'towns; however, only one of which', 'towns; however, only one of them', 'towns, however. Only one of which'], 2,
            'Read the Choices worked example', 'Sentence boundary')
    t1 = lq("The museum's newest ___ a walk-through model of a coral reef.",
            ['exhibit, which opened in March features', 'exhibit which opened in March, features', 'exhibit, which opened in March, features', 'exhibit, which opened in March, features,'], 2,
            'Read the Choices try it 1', 'Commas around a piece')
    t2 = lq('Most of the ___ were printed before 1900, so the library keeps them in a climate-controlled room.',
            ["collections maps", "collection's maps", "collections map's", "collections' map's"], 1,
            'Read the Choices try it 2', 'Apostrophe')
    t3 = lq('The first frost usually arrives in late October. ___ gardeners in the valley cover their tomato plants by the middle of the month.',
            ['For this reason,', 'In contrast,', 'For example,', 'Nevertheless,'], 0,
            'Read the Choices try it 3', 'Transition')
    return ''.join([
        sec(1, 'What the Choices Tell You'),
        card(p('Before choosing an answer, name the question type. Each type has its own look.') + cues, green=True),
        tech('The Check for Each Type', label('Concept')
             + tells([
                 ('Transition: Same, So, or Switch', 'Cover the choices. Sum up the sentence before the blank and the one after it in a few words each. Then decide whether the second sentence continues the idea, gives a result, or changes direction.'),
                 ('Sentence boundary: judge each side', 'Read the words on each side of the blank as if they stood alone. Two complete sentences need a period, a semicolon, or a comma with a FANBOYS word. A colon or a dash also works when the second part explains the first.'),
                 ('Commas around a piece: lift it out', 'Read the sentence without the piece. If a complete sentence is left and you can still tell who or what is meant, the piece is extra: mark both ends with the same mark. If the piece tells which one, it takes no commas.'),
                 ('Apostrophe: who owns what?', 'An apostrophe shows that a noun owns the noun after it. One owner takes <em>\'s</em>. A plural owner that ends in <em>s</em> takes the apostrophe after the <em>s</em>. A plural that owns nothing takes no apostrophe.'),
             ]), 0),
        tech('Worked Example: When a Word Changes Too', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> Two things change: the mark before <em>however</em>, and the last word, <em>them</em> or <em>which</em>. This is still one question type, a sentence boundary. The last word decides whether the right side is a complete sentence.')
            + p('<strong>Judge each side.</strong> Left side: <em>The reservoir supplies water to three towns.</em> That is a complete sentence. Right side with <em>them</em>: <em>Only one of them can meet demand in a dry summer.</em> Complete. Right side with <em>which</em>: <em>Only one of which can meet demand.</em> That cannot stand alone.')
            + p('<strong>Choose the mark.</strong> With <em>them</em>, a complete sentence stands on each side of <em>however</em>, so a stop goes before it and a comma after it. A comma before <em>however</em> would leave two sentences held apart by commas alone.')
            + p('The answer is <strong>towns; however, only one of them</strong>.', 'margin-bottom:0;')), 1),
        tech('Try It', label('Try It')
             + p('Name the question type first. Then choose.', 'font-size:14px;color:var(--text-medium);')
             + t1 + check(p('<strong>Commas around a piece.</strong> <em>Which opened in March</em> lifts out: <em>The museum&rsquo;s newest exhibit features a walk-through model of a coral reef.</em> The piece takes a comma at both ends. No comma goes after <em>features</em>, because a verb takes no comma before what completes it.', 'margin:0;'))
             + t2 + check(p('<strong>Apostrophe.</strong> The maps belong to one collection, so <em>collection</em> takes <em>&rsquo;s</em>. <em>Maps</em> is a plain plural: there is more than one map, and the maps own nothing.', 'margin:0;'))
             + t3 + check(p('<strong>Transition.</strong> First sentence: frost comes in late October. Second sentence: gardeners cover their plants before then. The second is a result of the first, so the transition is a So word: <strong>For this reason,</strong>.', 'margin:0;')), 2),
    ])


# ====================================================================== RULES AT A GLANCE
def tab_map():
    rows = [
        ('Grammar 1: Transitions', 'The blank is a linking word between two sentences.',
         '<strong>Same</strong> (<em>in addition, for example, indeed</em>), <strong>So</strong> (<em>therefore, as a result</em>), or <strong>Switch</strong> (<em>however, in contrast</em>). Decide before you read the choices.',
         'Ticket sales fell. <b>As a result,</b> the theater cut its schedule.', ext(G1, 'Grammar 1')),
        ('Grammar 2: Two sentences', 'A complete sentence stands on each side of the blank.',
         'A stop: period, semicolon, or comma with a FANBOYS word. A colon or dash if the second sentence explains the first. A comma alone is a comma splice.',
         'The tide went out<b>;</b> the boats sat on the sand.', ext(G2, 'Grammar 2')),
        ('Grammar 2: Sentence and fragment', 'One side of the blank cannot stand alone.',
         'A pause, or no mark. An <em>-ing</em> phrase or a <em>which</em> part takes a comma. An opener ends with a comma. No period or semicolon.',
         'The tide went out<b>,</b> leaving the boats on the sand.', ext(G2, 'Grammar 2')),
        ('Grammar 3: Extra information', 'A piece in the middle of the sentence lifts out.',
         'A mark at both ends, and the two marks match: two commas or two dashes. Skip the piece and read the words on each side as one sentence.',
         'The pier<b>,</b> built in 1920<b>,</b> is closed.', ext(C1, 'Grammar 3')),
        ('Grammar 4: Essential or extra?', 'A name or a <em>who</em> part follows a noun.',
         'Ask which one. If the piece is needed to tell which one, no commas. If you can already tell, it is extra and takes a comma at both ends.',
         'The painter Ana Ruiz lives here. &middot; The town\'s mayor<b>,</b> Ana Ruiz<b>,</b> lives here.', ext(C2, 'Grammar 4')),
        ('Grammar 4: <em>however</em> between sentences', 'A transition sits between two complete sentences.',
         'A period or semicolon before it and a comma after it.',
         'The pier is closed<b>;</b> however<b>,</b> the beach is open.', ext(C2, 'Grammar 4')),
        ('Grammar 5: Every comma needs a job', 'A comma appears in some choices and not in others.',
         'Name its job: extra information, two sentences, an opener, a list, or two describing words. No comma between a subject and its verb or before a preposition.',
         'The pier near the old cannery is closed.', ext(C3, 'Grammar 5')),
        ('Grammar 6: Apostrophes', 'The choices move an apostrophe.',
         'One owner: <em>\'s</em>. A plural owner that ends in <em>s</em>: apostrophe after the <em>s</em>. A plural that owns nothing: no apostrophe. <em>Its</em> and <em>their</em> show ownership without an apostrophe.',
         'the pier\'s lights &middot; the boats\' sails &middot; the boats left &middot; its lights', ext(G6, 'Grammar 6')),
    ]
    order = tells([
        ('1. A linking word?', 'If the choices are four different transitions, it is a transition question. Decide Same, So, or Switch.'),
        ('2. Two sentences?', 'If a complete sentence stands on each side of the blank, the answer needs a stop, or a colon or dash that explains.'),
        ('3. A piece that lifts out?', 'Mark both ends with matching marks, or neither. For a name, ask which one.'),
        ('4. A comma left over?', 'Name its job. If you cannot, take it out.'),
        ('5. An apostrophe?', 'Find the owner. One owner or more than one? If the word owns nothing, it takes no apostrophe.'),
    ], 3)
    return ''.join([
        sec(1, 'Six Sheets on One Page'),
        card(p('This table gathers the main check from each sheet. Use it as a reference while you practice, and follow a link when a row needs a longer review.')
             + table(('Sheet', 'You will see', 'The check', 'Example', 'Review'), rows, 760), green=True),
        sec(2, 'An Order for Checking'),
        card(p('When you are not sure where to start, these five questions cover the six sheets in a workable order.') + order
             + hbox(p('<strong>Read your answer back in the whole sentence.</strong> A choice can fix the spot you were looking at and still leave a problem earlier or later in the sentence, such as a dash that opens a piece and a comma that closes it.', 'margin:0;'))),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KA, KB, KC, KD = 'Name the question type', 'Stop, pause, or no mark?', 'Comma or no comma?', 'Apostrophe or not?'
    Aset = ''.join([
        qtype('skA1', ['Therefore,', 'Similarly,', 'However,', 'For example,'], 0,
              'Four linking words with the same punctuation: a transition question. Decide Same, So, or Switch.', scored=True),
        qtype('skA2', ['harbor. The', 'harbor, the', 'harbor the', 'harbor; and the'], 1,
              'The words stay the same and the mark between them changes: a sentence boundary question. Judge each side of the blank.', scored=True),
        qtype('skA3', ['Ortiz, a retired pilot,', 'Ortiz a retired pilot,', 'Ortiz, a retired pilot', 'Ortiz a retired pilot'], 2,
              'Commas appear and disappear around <em>a retired pilot</em>. Lift the piece out and mark both ends or neither.', scored=True),
        qtype('skA4', ["teachers", "teacher's", "teachers'", "teachers's"], 3,
              'The same word with the apostrophe in different places: an apostrophe question. Find the owner.', scored=True),
        qtype('skA5', ['years, creating', 'years. Creating', 'years; creating', 'years creating'], 1,
              'A period, a semicolon, a comma or no mark between the same two chunks: a sentence boundary question.', scored=True),
        qtype('skA6', ['In other words,', 'Nevertheless,', 'As a result,', 'Likewise,'], 0,
              'Four linking words, each followed by a comma: a transition question.', scored=True),
        qtype('skA7', ['bridge{--}built in 1902{--}', 'bridge{--}built in 1902,', 'bridge, built in 1902{--}', 'bridge built in 1902,'], 2,
              'Dashes and commas move around <em>built in 1902</em>. The piece lifts out, and the two marks around it have to match.', scored=True),
        qtype('skA8', ["its", "it's", "its'", "their"], 3,
              '<em>Its</em>, <em>it\'s</em> and <em>its\'</em> differ only in the apostrophe: an apostrophe question. <em>It\'s</em> means <em>it is</em>.', scored=True),
    ])
    Bset = ''.join([
        choose('skB1', 'The ferry leaves at dawn {?} it returns after dark.', SP, 0,
               'A complete sentence stands on each side: <em>The ferry leaves at dawn. It returns after dark.</em> Two sentences need a stop.', KB,
               {1: 'A comma alone between two sentences is a comma splice.', 2: 'With no mark, two sentences run together.'}, scored=True),
        choose('skB2', 'The ferry leaves at dawn {?} returning after dark.', SP, 1,
               '<em>Returning after dark</em> has no subject and cannot stand alone. An <em>-ing</em> phrase after a complete sentence takes a comma.', KB,
               {0: 'A period or semicolon would leave <em>returning after dark</em> standing alone.'}, scored=True),
        choose('skB3', 'The ferry leaves at dawn {?} and returns after dark.', SP, 2,
               'Try the period: <em>Returns after dark.</em> That is not a sentence. Two verbs share one subject, so no mark goes before <em>and</em>.', KB,
               {1: 'A comma goes before <em>and</em> only when a complete sentence follows it.'}, scored=True),
        choose('skB4', 'Although the ferry leaves at dawn {?} few passengers miss it.', SP, 1,
               '<em>Although the ferry leaves at dawn</em> is an opener that cannot stand alone. A comma marks where it ends and the sentence begins.', KB,
               {0: 'A period or semicolon would leave the <em>although</em> part standing alone.'}, scored=True),
        choose('skB5', 'The ferry is late {?} however, no one on the dock seems worried.', SP, 0,
               'A complete sentence stands on each side of <em>however</em>, so a stop goes before it and a comma after it.', KB,
               {1: 'With a comma on each side of <em>however</em>, two sentences are held apart by commas alone.'}, scored=True),
        choose('skB6', 'Passengers wait on the dock {?} because the ferry is late.', SP, 2,
               'A <em>because</em> part that comes second usually takes no mark. It finishes the thought that the first part starts.', KB,
               {0: 'A period or semicolon would leave <em>because the ferry is late</em> standing alone.'}, scored=True),
    ])
    Cset = ''.join([
        choose('skC1', 'The lighthouse, built in 1870 {?} still guides ships into the bay.', CN, 0,
               '<em>Built in 1870</em> lifts out, and a comma already opens it. The piece needs a comma at both ends.', KC, scored=True),
        choose('skC2', 'The lighthouse on the north shore {?} still guides ships into the bay.', CN, 1,
               '<em>The lighthouse on the north shore</em> is the subject and <em>guides</em> is its verb. No comma separates them.', KC, scored=True),
        choose('skC3', 'The poet {?} Lena Hart will read at the library on Friday.', CN, 1,
               'Which poet? The name tells you, so it is needed and takes no commas.', KC, scored=True),
        choose('skC4', "The library's director, Lena Hart {?} will speak first.", CN, 0,
               'A library has one director, so the name is extra. A comma already opens it, and a second comma closes it.', KC, scored=True),
        choose('skC5', 'The shop sells maps {?} and compasses.', CN, 1,
               'Two things joined by <em>and</em> take no comma.', KC, scored=True),
        choose('skC6', 'The shop sells maps {?} compasses, and trail guides.', CN, 0,
               'This is a list of three. A comma follows each item before the last.', KC, scored=True),
    ])
    Dset = ''.join([
        choose('skD1', 'The two ___ nests are in the same tree.', ["owl's", "owls'", 'owls'], 1,
               'The nests belong to two owls. A plural owner that ends in <em>s</em> takes the apostrophe after the <em>s</em>.', KD, scored=True),
        choose('skD2', 'Several ___ nest in the old barn.', ['owls', "owl's", "owls'"], 0,
               'Here <em>nest</em> is a verb, and the owls own nothing. A plain plural takes no apostrophe.', KD, scored=True),
        choose('skD3', "One ___ wingspan can reach nearly five feet.", ["owls'", 'owls', "owl's"], 2,
               'The wingspan belongs to one owl. One owner takes <em>\'s</em>.', KD, scored=True),
        choose('skD4', 'The ___ coats hang by the door.', ["childrens'", "children's", 'childrens'], 1,
               '<em>Children</em> is a plural that does not end in <em>s</em>, so it takes <em>\'s</em>.', KD, scored=True),
        choose('skD5', '___ too early to tell whether the nest will last through the storm.', ['Its', "It's"], 1,
               'Try <em>it is</em>: <em>It is too early to tell.</em> That works, so the word is <em>it\'s</em>.', KD, scored=True),
        choose('skD6', 'The owls return to ___ nest every spring.', ["they're", 'there', 'their'], 2,
               'The nest belongs to the owls. <em>Their</em> shows ownership. <em>They\'re</em> means <em>they are</em>, and <em>there</em> names a place.', KD, scored=True),
    ])
    n = len(SKILL)

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with recognizing each question type is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of %d</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of %d</div></div></div>' % (n, n)
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Name the Question Type', 'Each item shows only the four answer choices from a question. Decide what the question is testing.', Aset, 0),
        setbox('B', 'Stop, Pause, or No Mark?', 'The square shows where a mark could go. Judge each side, then choose.', Bset, 1),
        setbox('C', 'Comma or No Comma?', 'The square shows where a comma could go. The items come in look-alike pairs.', Cset, 2),
        setbox('D', 'Apostrophe or Not?', 'Choose the form that fits the blank.', Dset, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))

    q('Crows are known to recognize individual human faces. ___ their memory for a face can last for years: in one long-running study, crows went on scolding a mask worn by the researchers who had trapped them more than ten years before.',
      ['Indeed,', 'Nevertheless,', 'In contrast,', 'Otherwise,'], 0, T, 'Same: adds emphasis',
      'The first sentence says crows recognize faces. The second makes the same point more strongly: they remember a face for years. That is a Same relationship, and <em>Indeed</em> adds emphasis. The other three change direction.')
    q('The Calder River begins in the Brenner ___ nearly four hundred miles before it reaches the sea.',
      ['Mountains, flowing', 'Mountains, it flows', 'Mountains; and it flows', 'Mountains; flowing'], 0, B, 'Sentence, then an -ing phrase',
      '<em>The Calder River begins in the Brenner Mountains</em> is a complete sentence. <em>Flowing nearly four hundred miles...</em> is not, so it takes a comma, not a semicolon. With <em>it flows</em>, the right side becomes a sentence, and a comma alone cannot hold two sentences apart. A FANBOYS word does not follow a semicolon.')
    q('Ordinary glass shatters when it is dropped. Chemist Dana ___ wondered whether a thin coating could change that.',
      ['Okafor a researcher at a university in Accra,', 'Okafor, a researcher at a university in Accra,', 'Okafor, a researcher at a university in Accra', 'Okafor{--}a researcher at a university in Accra,'], 1, X, 'Both ends',
      '<em>A researcher at a university in Accra</em> lifts out: <em>Chemist Dana Okafor wondered whether a thin coating could change that.</em> In the middle of a sentence, an extra piece takes a mark at both ends, and the two marks match.')
    q('A honeybee colony can hold tens of thousands of workers. The ___ change as they age: young bees clean the hive, and older bees gather nectar.',
      ['workers jobs', "worker's job's", "workers' jobs", "workers job's"], 2, A, 'Plural owner',
      'The jobs belong to many workers. A plural owner that ends in <em>s</em> takes the apostrophe after the <em>s</em>: <em>workers\'</em>. <em>Jobs</em> is a plain plural that owns nothing, so it takes no apostrophe.')
    q('Restoring the mural took far longer than the museum had ___ conservators spent six years cleaning it.',
      ['planned, in all,', 'planned: in all,', 'planned in all,', 'planned in all'], 1, B, 'Two sentences: a colon that explains',
      'A complete sentence stands on each side: <em>Restoring the mural took far longer than the museum had planned.</em> and <em>In all, conservators spent six years cleaning it.</em> The second explains the first, so a colon works. A comma alone is a comma splice, and no mark runs the two sentences together.')
    q("Small changes in a street's design can change how people drive. ___ when planners in one city narrowed its traffic lanes, drivers slowed down even though the speed limit stayed the same.",
      ['Nevertheless,', 'For instance,', 'Similarly,', 'Instead,'], 1, T, 'Same: gives an example',
      'The first sentence makes a general claim. The second gives one case of it: narrower lanes, slower drivers. A specific case of a general claim is an example. <em>Similarly</em> would need a second, separate situation to compare.')
    q('People have watched the night sky for thousands of years. The ___ has drawn special attention because its reddish color can be seen without a telescope.',
      ['planet, Mars,', 'planet Mars,', 'planet Mars{--}', 'planet Mars'], 3, E, 'A name that tells which one',
      'Which planet? There are several, and the name tells you which one, so <em>Mars</em> is needed and takes no commas. <em>The planet Mars</em> is the subject and <em>has drawn</em> is its verb, so no mark goes between them.')
    q("The harbor's oldest ferry{--}a steel boat launched in ___ still crosses the bay twice a day.",
      ['1931,', '1931', '1931{--}', '1931:'], 2, X, 'Matching marks',
      'A dash opens the extra piece <em>a steel boat launched in 1931</em>, so a dash closes it. Skip the piece and read the words on each side: <em>The harbor\'s oldest ferry still crosses the bay twice a day.</em>')
    q('The orchard grows a dozen kinds of ___ are sold outside the county.',
      ['apples, however, only two of them', 'apples; however, only two of which', 'apples, however. Only two of which', 'apples; however, only two of them'], 3, E, 'however between two sentences',
      'With <em>them</em>, a complete sentence stands on each side of <em>however</em>: <em>The orchard grows a dozen kinds of apples.</em> and <em>Only two of them are sold outside the county.</em> A semicolon goes before <em>however</em> and a comma after it. <em>Only two of which are sold</em> cannot stand alone after a period or a semicolon.')
    q('Each spring, the river rises over ___ banks and leaves a layer of silt on the nearby fields.',
      ['its', "it's", "its'", 'their'], 0, A, 'its and it\'s',
      'The banks belong to the river, one thing, so the word is <em>its</em>. <em>It\'s</em> means <em>it is</em>, <em>its\'</em> is not a word, and <em>their</em> needs a plural owner.')
    q('The architect first tested the idea of a floating ___ a small pavilion on Lake Brenner.',
      ['foundation, in her earliest project,', 'foundation. In her earliest project,', 'foundation in her earliest project;', 'foundation in her earliest project,'], 3, J, 'No comma before a preposition',
      '<em>In her earliest project</em> says where she tested the idea, so no comma goes before <em>in</em>. The comma after <em>project</em> has a job: it marks <em>a small pavilion on Lake Brenner</em> as extra information about the project. A period or a semicolon would leave a piece that cannot stand alone.')
    q('Solar panels produce the most electricity around midday. ___ household demand for electricity usually peaks in the evening, after the sun has set.',
      ['Likewise,', 'For example,', 'However,', 'Therefore,'], 2, T, 'Switch: changes direction',
      'First sentence: the supply is highest at midday. Second sentence: the demand is highest in the evening. The two times do not match, so the second sentence changes direction. That is a Switch.')
    q('For years, the lake was believed to hold no fish at ___ cameras lowered through the ice, biologists recorded three species there last winter.',
      ['all using', 'all. Using', 'all, using', 'all and used'], 1, B, 'Two sentences: a stop',
      'Left side: <em>For years, the lake was believed to hold no fish at all.</em> Complete. Right side: <em>Using cameras lowered through the ice, biologists recorded three species there last winter.</em> Also complete: the <em>-ing</em> opener belongs to the second sentence. Two sentences need a stop, and the period is the only stop among the choices.')
    q('Trained as a geologist before she turned to fiction, the ___ sets most of her stories in mining towns.',
      ['novelist, Ada Reyes,', 'novelist, Ada Reyes', 'novelist Ada Reyes,', 'novelist Ada Reyes'], 3, E, 'A name that tells which one',
      'Which novelist? Nothing else in the sentence says, so the name is needed and takes no commas. <em>The novelist Ada Reyes</em> is the subject and <em>sets</em> is its verb, so no comma follows the name.')
    q('By the 1870s, railroads in the United States ran on dozens of different local times, and schedules had become difficult to coordinate. ___ the railroads agreed in 1883 to divide the country into standard time zones.',
      ['Consequently,', 'Nonetheless,', 'For example,', 'In comparison,'], 0, T, 'So: gives a result',
      'First sentence: many local times made schedules hard to coordinate. Second sentence: the railroads adopted standard time zones. The second is a result of the first, so the transition is a So word.')
    q("When the town's first cinema opened, the local newspaper insisted that the craze would not ___ audiences would return to the theater.",
      ['last within a year it predicted', 'last, within a year, it predicted', 'last. Within a year, it predicted,', 'last within a year it predicted,'], 2, X, 'A stop, then an interrupter',
      'Two sentences meet after <em>last</em>, so a stop goes there. In the second sentence, <em>it predicted</em> interrupts <em>Within a year, audiences would return to the theater</em>, so it takes a comma on each side. Skip it and the sentence still reads as one piece.')
    q('The Tessin Observatory opened in 1974. The ___ largest telescope sits on a ridge two miles above sea level.',
      ['observatories', "observatory's", "observatories'", "observatorys'"], 1, A, 'One owner',
      'The telescope belongs to one observatory. One owner takes <em>\'s</em>: <em>observatory\'s</em>. <em>Observatories</em> is the plural, and <em>observatories\'</em> would mean more than one observatory owns it.')
    q('The features that make the trail so ___ its gentle grade, its shade, and its views of the bay.',
      ['popular, are', 'popular are:', 'popular; are', 'popular are'], 3, J, 'Subject and verb stay together',
      '<em>The features that make the trail so popular</em> is the subject, and <em>are</em> is its verb. No comma or semicolon separates them. A colon follows a complete sentence, and <em>The features that make the trail so popular are</em> is not complete.')
    q('Although the new battery stores less energy than those used in most phones and ___ it can be recharged thousands of times without wearing out.',
      ['laptops', 'laptops;', 'laptops,', 'laptops, but'], 2, B, 'An although opener ends with a comma',
      'Everything from <em>Although</em> to <em>laptops</em> is an opener that cannot stand alone, so a comma marks where it ends. A semicolon would leave it standing alone. <em>Although</em> already links the two parts, so <em>but</em> would be a second conjunction.')
    q('Each autumn, monarch butterflies fly as far as three thousand miles to the same mountain forests in central ___ has puzzled biologists for decades.',
      ['Mexico, this journey', 'Mexico this journey:', 'Mexico this journey', 'Mexico{--}a journey that'], 3, B, 'The choices change the right side',
      'With <em>this journey</em>, the right side is a complete sentence: <em>This journey has puzzled biologists for decades.</em> A comma alone or no mark cannot join it to the first sentence. <em>A journey that has puzzled biologists for decades</em> cannot stand alone. It renames the trip, and a dash can attach it to the end of the sentence.')
    q('From the day the bridge opened, when crowds lined both ___ it has been the busiest crossing in the city.',
      ['banks,', 'banks;', 'banks', 'banks:'], 0, X, 'The closing comma',
      '<em>When crowds lined both banks</em> is extra information about the day, and a comma opens it. A second comma closes it. Skip the piece: <em>From the day the bridge opened, it has been the busiest crossing in the city.</em> The words before <em>it</em> cannot stand alone, so a semicolon or a colon does not fit.')
    q("Most histories credit the recipe to a hotel chef in Vienna. The hotel's own records tell a different ___ dessert was on the menu ten years before he was hired.",
      ['story, however, the', 'story, however: the', 'story however the', 'story however, the'], 1, B, 'Two sentences: a colon that explains',
      'Here <em>however</em> belongs to the first sentence: <em>The hotel\'s own records tell a different story, however.</em> A second complete sentence follows and explains what the different story is, so a colon fits. With a comma or no mark there, two sentences run together.')
    return Q


def tab_practice(Q):
    n = len(Q)
    qs = ''.join(practice_q(i + 1, *row) for i, row in enumerate(Q))
    counts = {s: sum(1 for r in Q if r[3] == s) for s in SKILL_ORDER}
    bar = ('<div class="timer-bar"><span class="timer-val" id="timerVal">%d:00</span>'
           '<button class="btn btn-green" id="timerBtn" onclick="toggleTimer()">Start timer</button>'
           '<button class="btn btn-ghost" onclick="resetTimer()">Reset</button><span class="tp-sep"></span><span class="tp-label">Tools</span>'
           '<button class="tool-btn" data-tool="highlight" onclick="setTool(&quot;highlight&quot;, this)"><span class="tool-ico">&#9998;</span> Highlight</button>'
           '<button class="tool-btn" data-tool="cross" onclick="setTool(&quot;cross&quot;, this)"><span class="tool-ico">&#10005;</span> Cross out</button>'
           '<button class="tool-btn tp-clear" onclick="clearMarks()">Clear marks</button>'
           '<span class="progress" id="progress">0 of %d answered</span>'
           '<div class="tool-hint">No tool selected. Pick <strong>Highlight</strong>, then select text in a passage or choice. Pick <strong>Cross out</strong>, then click a choice to eliminate it or click a word to strike it.</div></div>' % (TIME // 60, n))
    return ''.join([
        sec(1, 'Practice Section: %d Questions' % n),
        card(p('<strong>How to use this.</strong> The timer is optional. The questions are mixed, as they are on the test: %d on transitions, %d on sentence boundaries, %d on commas, and %d on apostrophes. For each one, read the choices, name the question type, and use the check that fits. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by sheet and by pattern, and an explanation for each question appear on the My Answers tab.'
               % (counts[T], counts[B], counts[X] + counts[E] + counts[J], counts[A]))
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question, so %d minutes for these %d is a reasonable target.' % (TIME // 60, n), 'margin-bottom:0;')),
        bar, '<div class="qgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    links = ' &middot; '.join(ext(u, l) for l, u in SHEETS)
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by sheet and by pattern, and the full answer key with explanations will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By sheet</h3><div id="skillRows"></div>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By pattern</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row under <em>By sheet</em> matches one of the six grammar sheets. A row under about 80%% points to the sheet to review first. With only a few questions in each row, one miss moves the percentage a long way, so read the explanation before deciding.</p>'
        '<p style="font-size:13.5px;margin:10px 0 0;">%s</p></div>' % (h3, h3, links),
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Explanations are also shown under each question on the Practice Section tab now that you have submitted.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Sheet</th><th>Pattern</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
        '<div style="text-align:center;margin-top:16px;"><button class="btn btn-ghost" onclick="resetAll()">Reset &amp; try again</button></div></div></div>' % h3,
    ])


# ====================================================================== STRATEGY TIPS
def tab_tips():
    num = [0]

    def tip(title, body):
        num[0] += 1
        return '<div class="tip"><h4><span class="tip-num">%d</span>%s</h4><p>%s</p></div>' % (num[0], ty(title), ty(body))
    return ''.join([
        sec(1, 'Strategy Tips: The Whole Review in One Page'),
        tech('By Test Day',
             tip('Read the choices first', 'What changes from choice to choice tells you the question type: a linking word, a mark between two chunks, commas around a piece, or an apostrophe.')
             + tip('One check per type', 'Same, So, or Switch. Judge each side. Lift it out. Find the owner.')
             + tip('Read your answer back', 'Read the whole sentence with your choice in place. Check the marks earlier and later in the sentence too.'), 0),
        tech('Transitions',
             tip('Decide before you look', 'Sum up the two sentences, decide Same, So, or Switch, and then look for a choice in that family.')
             + tip('Example or similar case?', '<em>For example</em> introduces one case of the claim just made. <em>Similarly</em> introduces a second, separate situation.'), 1),
        tech('Sentence Boundaries',
             tip('A comma is a pause, not a stop', 'Two complete sentences need a period, a semicolon, or a comma with a FANBOYS word. A colon or a dash works when the second explains the first.')
             + tip('Judge the right side once per choice', 'When one choice says <em>it</em> or <em>them</em> and another says <em>which</em> or uses an <em>-ing</em> word, the right side is a sentence in one and a fragment in the other.')
             + tip('One conjunction is the limit', 'A sentence that opens with <em>although</em> or <em>because</em> does not also take <em>but</em> or <em>and</em> between its two parts.'), 2),
        tech('Commas',
             tip('Both ends or neither', 'An extra piece in the middle of a sentence takes a mark on each side, and the two marks match.')
             + tip('Ask which one', 'A name that tells which person or thing is meant takes no commas. A name that follows a description of the only one takes a comma at both ends.')
             + tip('Name the job', 'A comma between a subject and its verb, or before a preposition, has no job. Take it out.'), 0),
        tech('Apostrophes',
             tip('Find the owner first', 'If the word owns the noun after it, it takes an apostrophe. If it is only a plural, it takes none.')
             + tip('One owner or more than one?', 'One owner: <em>\'s</em>. A plural owner that ends in <em>s</em>: the apostrophe goes after the <em>s</em>.')
             + tip('Try <em>it is</em>', '<em>It\'s</em> means <em>it is</em>. If <em>it is</em> does not fit the sentence, the word is <em>its</em>.'), 1),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The museum expected about two hundred visitors on opening day. ___ more than a thousand people were waiting when the doors opened.',
                ['As a result,', 'In addition,', 'Instead,', 'For example,'], 2,
                'The museum expected two hundred, and more than a thousand came. The second sentence changes direction from the first, so the transition is a Switch word.')
    e2 = exit_q(2, 'The trail is steep for the first ___ it levels out near the lake.',
                ['mile, however,', 'mile; however,', 'mile however,', 'mile, however'], 1,
                'A complete sentence stands on each side of <em>however</em>: <em>The trail is steep for the first mile.</em> and <em>It levels out near the lake.</em> A stop goes before <em>however</em> and a comma after it.')
    e3 = exit_q(3, "The team's captain, Noor ___ the trophy to the school's oldest fan.",
                ['Haddad handed', 'Haddad, handed', 'Haddad; handed', 'Haddad, handing'], 1,
                'A team has one captain, so the name is extra and takes a comma at both ends. The first comma is given, so the second goes after <em>Haddad</em>. Skip the name: <em>The team\'s captain handed the trophy to the school\'s oldest fan.</em>')
    e4 = exit_q(4, 'The two ___ merged in 2019, and the new company kept both names.',
                ['firms', "firm's", "firms'", "firms's"], 0,
                '<em>Merged</em> is a verb, and the firms own nothing here. A plain plural takes no apostrophe.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions, one for each question type. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3, e4,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time you start a grammar question. Make it an if-then. (Shape: "If the choices change only the ___, I check ___.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('Use your results on the My Answers tab to choose a sheet to revisit:', 'font-size:14px;')
             + ''.join(p(ext(u, l), 'font-size:14px;margin:0 0 4px;') for l, u in SHEETS)
             + p('The grammar series continues with ' + ext(G8, 'SAT Grammar 8: Verbs, Agreement and Tense'), 'font-size:14px;margin:12px 0 0;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin:10px 0 0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'types': tab_types(), 'map': tab_map(),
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
TAG_SOURCE = 'sat-grammar-transitions-and-punctuation-mixed-review'
TAG_DIFFICULTY = {
    'hard': 'P11 P16 P20 P22',
}
TAGS = {
    'tiG1': ('boundary-read-both-sides', {'A': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'C': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'D': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.')}),
    'skA1': ('transition-name-relationship-first', {'B': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.'), 'C': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.'), 'D': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.')}),
    'skA2': ('boundary-read-both-sides', {'A': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'C': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'D': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.')}),
    'skA3': ('extra-info-two-marks-or-none', {'A': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.'), 'B': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.'), 'D': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.')}),
    'skA4': ('apostrophe-owner', {'A': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.')}),
    'skA5': ('boundary-read-both-sides', {'A': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'C': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.'), 'D': ('boundary', 'Names the kind of question wrongly: the choices make it a sentence boundary question.')}),
    'skA6': ('transition-name-relationship-first', {'B': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.'), 'C': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.'), 'D': ('transition', 'Names the kind of question wrongly: the choices make it a transition question.')}),
    'skA7': ('extra-info-two-marks-or-none', {'A': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.'), 'B': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.'), 'D': ('boundary', 'Names the kind of question wrongly: the choices make it a question about commas around a piece.')}),
    'skA8': ('apostrophe-owner', {'A': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it an apostrophe question.')}),
    'L1': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'B': ('boundary.fragment', '"only one of which can meet demand" is not a full sentence, so it cannot stand after the semicolon.'), 'D': ('boundary.fragment', '"Only one of which can meet demand" is not a full sentence, so it cannot stand alone after the period.')}),
    'L2': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.')}),
    'L3': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"collection\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.owner-without-apostrophe', '"collection\'s" owns what follows, so it needs an apostrophe. "maps" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-placement', '"collections\'" treats one owner as more than one; the owner is "collection\'s". "maps" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural')}),
    'L4': ('transition-result', {'B': ('transition.signals-contrast', '"in contrast" is a Switch word; the text needs So (a result).'), 'C': ('transition.signals-same-direction', '"for example" is a Same word; the text needs So (a result).'), 'D': ('transition.signals-contrast', '"nevertheless" is a Switch word; the text needs So (a result).')}),
    'skB1': ('boundary-two-sentences-need-stop', {'B': ('boundary.comma-splice', 'Only a comma between two full sentences.'), 'C': ('boundary.run-on', 'Nothing between two full sentences.')}),
    'skB2': ('extra-info-at-end', {'A': ('boundary.fragment', 'A stop leaves "returning after dark" standing alone as a fragment.'), 'C': ('boundary.extra-info-marks-missing', 'The -ing piece at the end needs its comma.')}),
    'skB3': ('boundary-fanboys-no-new-subject', {'A': ('boundary.fragment', 'A stop leaves "and returns after dark" standing alone as a fragment.'), 'B': ('boundary.comma-no-job', 'No new subject follows "and", so the comma has no job.')}),
    'skB4': ('intro-comma-clause-first', {'A': ('boundary.fragment', 'A stop leaves the although part standing alone as a fragment.'), 'C': ('boundary.opener-comma-missing', 'No comma closes the although opener.')}),
    'skB5': ('semicolon-before-transition', {'B': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'C': ('boundary.comma-with-transition', 'No stop before however; a comma after it joins two full sentences.')}),
    'skB6': ('no-comma-clause-second', {'A': ('boundary.fragment', 'A stop leaves the because part standing alone as a fragment.'), 'B': ('boundary.comma-no-job', 'A because part that comes second usually takes no comma.')}),
    'skC1': ('extra-info-two-marks-or-none', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.')}),
    'skC2': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'skC3': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra.')}),
    'skC4': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.')}),
    'skC5': ('series-pair-no-comma', {'A': ('boundary.comma-no-job', 'Two things joined by "and" take no comma.')}),
    'skC6': ('series-three-or-more', {'B': ('boundary.list-punctuation', 'A list of three or more takes a comma after each item but the last.')}),
    'skD1': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"owl\'s" treats more than one owner as one; the owners are "owls\'".'), 'C': ('form.owner-without-apostrophe', '"owls\'" owns what follows, so it needs an apostrophe.')}),
    'skD2': ('apostrophe-plain-plural', {'B': ('form.apostrophe-on-plural', '"owls" is a plain plural; it takes no apostrophe.'), 'C': ('form.apostrophe-on-plural', '"owls" is a plain plural; it takes no apostrophe.')}),
    'skD3': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"owls\'" treats one owner as more than one; the owner is "owl\'s".'), 'B': ('form.owner-without-apostrophe', '"owl\'s" owns what follows, so it needs an apostrophe.')}),
    'skD4': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', '"childrens\'" adds an s to a plural owner that does not end in s; the owner is "children\'s".'), 'C': ('form.owner-without-apostrophe', '"children\'s" owns what follows, so it needs an apostrophe.')}),
    'skD5': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "It\'s" (it is); "Its" is the owner word.')}),
    'skD6': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.'), 'B': ('form.word-choice', '"there" is a different word from "their".')}),
    'P1': ('transition-emphasis', {'B': ('transition.signals-contrast', '"nevertheless" is a Switch word; the text needs Same (more of the same).'), 'C': ('transition.signals-contrast', '"in contrast" is a Switch word; the text needs Same (more of the same).'), 'D': ('transition.signals-contrast', '"otherwise" is a Switch word; the text needs Same (more of the same).')}),
    'P2': ('extra-info-at-end', {'B': ('boundary.comma-splice', '"it flows ..." is a full sentence after only a comma.'), 'C': ('boundary.extra-joining-word', 'A semicolon and "and" together are one joining word too many.'), 'D': ('boundary.fragment', '"flowing ..." is not a full sentence, so it cannot stand after a semicolon.')}),
    'P3': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P4': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"workers\'" owns what follows, so it needs an apostrophe.'), 'B': ('form.apostrophe-placement', '"worker\'s" treats more than one owner as one; the owners are "workers\'". "jobs" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.owner-without-apostrophe', '"workers\'" owns what follows, so it needs an apostrophe. "jobs" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural')}),
    'P5': ('colon-list-or-explanation', {'A': ('boundary.comma-splice', 'Commas around "in all" leave two full sentences with no stop between them.'), 'C': ('boundary.comma-splice', 'Only the comma after "in all" sits between the two full sentences.'), 'D': ('boundary.run-on', 'Nothing separates the two full sentences.')}),
    'P6': ('transition-example', {'A': ('transition.signals-contrast', '"nevertheless" is a Switch word; the text needs Same (more of the same).'), 'C': ('transition.right-direction-other-job', '"similarly" is a Same word too, but it does a different job.'), 'D': ('transition.signals-contrast', '"instead" is a Switch word; the text needs Same (more of the same).')}),
    'P7': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name that tells which planet, so it is needed.'), 'B': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.'), 'C': ('boundary.comma-no-job', 'A lone dash between the subject and its verb has no job; the name is needed and takes no mark.')}),
    'P8': ('extra-info-marks-match', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P9': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'B': ('boundary.fragment', '"only two of which are sold ..." is not a full sentence, so it cannot stand after the semicolon.'), 'C': ('boundary.fragment', '"Only two of which are sold ..." is not a full sentence, so it cannot stand alone.')}),
    'P10': ('apostrophe-possessive-pronouns', {'B': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'D': ('form.pronoun-number', '"their" does not match the number of the noun.')}),
    'P11': ('no-comma-before-preposition', {'A': ('boundary.comma-no-job', 'A comma before "in" splits words that work together.'), 'B': ('boundary.fragment', '"In her earliest project, a small pavilion on Lake Brenner" has no verb, so it cannot stand alone after the period.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; "a small pavilion on Lake Brenner" is not one.')}),
    'P12': ('transition-contrast', {'A': ('transition.signals-same-direction', '"likewise" is a Same word; the text needs Switch (a turn).'), 'B': ('transition.signals-same-direction', '"for example" is a Same word; the text needs Switch (a turn).'), 'D': ('transition.signals-result', '"therefore" is a So word; the text needs Switch (a turn).')}),
    'P13': ('boundary-two-sentences-need-stop', {'A': ('boundary.run-on', 'Nothing separates the two full sentences.'), 'C': ('boundary.comma-splice', 'Only a comma between two full sentences.'), 'D': ('form.extra-verb', '"and used" turns the second sentence into a second verb, and "biologists recorded" no longer fits.')}),
    'P14': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name that tells which novelist, so it is needed.'), 'B': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra.'), 'C': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'P15': ('transition-result', {'B': ('transition.signals-contrast', '"nonetheless" is a Switch word; the text needs So (a result).'), 'C': ('transition.signals-same-direction', '"for example" is a Same word; the text needs So (a result).'), 'D': ('transition.signals-contrast', '"in comparison" is a Switch word; the text needs So (a result).')}),
    'P16': ('extra-info-two-marks-or-none', {'A': ('boundary.run-on', 'Nothing separates the two full sentences, and the comment "it predicted" has no commas.'), 'B': ('boundary.comma-splice', 'Only commas between two full sentences.'), 'D': ('boundary.run-on', 'Nothing separates the two full sentences.')}),
    'P17': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', '"observatory\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"observatories\'" puts the apostrophe after the s, as for more than one owner; the owner is "observatory\'s".'), 'D': ('form.apostrophe-placement', '"observatorys\'" treats one owner as more than one; the owner is "observatory\'s".')}),
    'P18': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'B': ('boundary.colon-or-dash', 'A colon needs a full sentence before it; "The features ... are" is not one.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; neither side here is one.')}),
    'P19': ('intro-comma-clause-first', {'A': ('boundary.opener-comma-missing', 'No comma closes the although opener.'), 'B': ('boundary.fragment', 'The semicolon leaves the although part standing alone as a fragment.'), 'D': ('boundary.extra-joining-word', '"Although" and "but" together are one joining word too many.')}),
    'P20': ('extra-info-at-end', {'A': ('boundary.comma-splice', '"this journey has puzzled ..." is a full sentence after only a comma.'), 'B': ('boundary.colon-or-dash', 'A colon here leaves "this journey" cut off from its verb.'), 'C': ('boundary.run-on', 'Nothing separates the two full sentences.')}),
    'P21': ('extra-info-two-marks-or-none', {'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P22': ('colon-list-or-explanation', {'A': ('boundary.comma-splice', 'Only commas around however leave two full sentences with no stop.'), 'C': ('boundary.run-on', 'Nothing separates the two full sentences.'), 'D': ('boundary.comma-splice', 'Only the comma after however sits between the two full sentences.')}),
    'E1': ('transition-alternative', {'A': ('transition.signals-result', '"as a result" is a So word; the text needs Switch (a turn).'), 'B': ('transition.signals-same-direction', '"in addition" is a Same word; the text needs Switch (a turn).'), 'D': ('transition.signals-same-direction', '"for example" is a Same word; the text needs Switch (a turn).')}),
    'E2': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'C': ('boundary.comma-with-transition', 'No stop before however; a comma after it joins two full sentences.'), 'D': ('boundary.comma-with-transition', 'Only a comma before however, and none after it.')}),
    'E3': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('form.no-real-verb', '"handing" is not a real verb, and the captain needs one.')}),
    'E4': ('apostrophe-plain-plural', {'B': ('form.apostrophe-on-plural', '"firms" is a plain plural; it takes no apostrophe.'), 'C': ('form.apostrophe-on-plural', '"firms" is a plain plural; it takes no apostrophe.'), 'D': ('form.apostrophe-on-plural', '"firms" is a plain plural; it takes no apostrophe.')}),
}
# ---------------------------------------------------------------- END OF TAGS
