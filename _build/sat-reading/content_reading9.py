"""SAT Reading 9: Reading Skills, Mixed Review. Content only.

The last sheet of the reading-skills series. It reviews the six kinds of question taught in SAT Reading 3 to 8
(main idea and details, structure and purpose, textual evidence, tables and graphs, inferences, two texts) and
practices the step that comes before any of their methods: read the question first and name its type from its key
words. Words in Context has its own sheets and is not part of this review. Fix content here and rebuild. Do not
hand-edit the generated HTML.

Texts. Every informational text is original to Learning Curve Collective. The texts in the lessons, the Practice
Section and the Exit Ticket that name a real person, study or event were checked against sources for this build
(README.md lists them and says which details were not). Every table, graph and survey without a named researcher is
made up for practice, and so are the texts on the Game Plan tab and in Skill Practice. Four questions use works in
the public domain (LIT below); check_sources.py compares each excerpt and each quoted line with the book.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json). One skill per question: the rule that makes the answer right. The names are
the ones the earlier sheets use for the same ids. Every choice that is not the answer carries one mistake from
rlib.MISTAKES, with the ids of the library's mistake list (diagnostic-platform/mistakes.json): use_guide_ids() below.
write_tags.py turns the items file into the sheet's tag file. Rename a skill or a mistake in its table and nowhere
else.

My Answers. A mixed review has too many skills for one row each, so the rows are the six kinds of question (AREAS).
The key that the page scores with carries the kind; each question on the page still carries its own skill id.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading9.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 9: Reading Skills, Mixed Review'
FILE = 'SAT-Reading-9-Reading-Skills-Mixed-Review.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 9 &bull; Mixed Review'
TIME = 1680
SOURCE = 'sat-reading-mixed-review'      # the sheet's name in diagnostic-platform/tags/
CSS = FIG_CSS + PAIR_CSS

use_mistakes('part', 'off', 'task', 'row', 'cause', 'author')
use_guide_ids()

# The name a student sees -> the skill id in the skills map. NAME is the habit this sheet adds; the rest are the
# names that SAT Reading 3 to 8 use for the same ids.
NAME = 'Name the question type'
MAIN, TURN, POEM = 'Main idea: informational text', 'Main idea: text with a turn', 'Main idea: poem'
FIND, WHY, CHAR = 'Detail: find the line', 'Detail: why or how', 'Character: what is true'
PURP, PLIT = 'Purpose: informational text', 'Purpose: story or poem'
FSEN, FPHR, MOVES = 'Function: a sentence', 'Function: a phrase', 'Structure: two moves'
SUPPORT, WEAKEN, QUO = 'Support a claim', 'Weaken a claim', 'Quotation: story'
TCOMP, TCLAIM, GTREND, GCLAIM = 'Table: compare', 'Table: match the claim', 'Graph: compare or trend', 'Graph: match the claim'
FOLLOW, MUST, CHAIN, AFTER = 'Follow the facts', 'Must be true', 'Cause and effect', 'After a turn'
RESULTS, MILD, LINK = 'What the results show', 'Not too strong', 'A link is not a cause'
RESPOND, PARTIAL, AGREE = 'How Text 2 responds', 'Agrees in part', 'What both accept'
use_skills({
    NAME: 'reading-name-the-question',
    MAIN: 'main-idea-informational', TURN: 'main-idea-author-turn', POEM: 'main-idea-poem',
    FIND: 'stated-detail-find', WHY: 'stated-detail-why-how', CHAR: 'literary-detail-character',
    PURP: 'purpose-whole-text', PLIT: 'purpose-literary',
    FSEN: 'function-of-sentence', FPHR: 'function-of-phrase', MOVES: 'structure-sequence-of-moves',
    SUPPORT: 'evidence-support-claim', WEAKEN: 'evidence-weaken-claim', QUO: 'evidence-quotation-illustrates',
    TCOMP: 'quant-table-compare', TCLAIM: 'quant-table-complete-claim', GTREND: 'quant-graph-compare-trend', GCLAIM: 'quant-graph-complete-claim',
    FOLLOW: 'completion-follow-the-logic', MUST: 'completion-must-be-true', CHAIN: 'completion-cause-effect-chain', AFTER: 'completion-after-contrast',
    RESULTS: 'conclusion-from-results', MILD: 'conclusion-not-too-strong', LINK: 'logic-link-not-cause',
    RESPOND: 'cross-text-response', PARTIAL: 'cross-text-partial-agreement', AGREE: 'cross-text-agree',
})
# The six kinds of question: the rows of My Answers, in the order of the sheets that teach them.
A_MAIN, A_STRUCT, A_EVID = 'Main idea and details', 'Structure and purpose', 'Textual evidence'
A_DATA, A_INFER, A_TWO = 'Tables and graphs', 'Inferences', 'Two texts'
SKILL_ORDER = [A_MAIN, A_STRUCT, A_EVID, A_DATA, A_INFER, A_TWO]
AREA_OF = {}
for _area, _skills in ((A_MAIN, (MAIN, TURN, POEM, FIND, WHY, CHAR)), (A_STRUCT, (PURP, PLIT, FSEN, FPHR, MOVES)),
                       (A_EVID, (SUPPORT, WEAKEN, QUO)), (A_DATA, (TCOMP, TCLAIM, GTREND, GCLAIM)),
                       (A_INFER, (FOLLOW, MUST, CHAIN, AFTER, RESULTS, MILD, LINK)), (A_TWO, (RESPOND, PARTIAL, AGREE))):
    for _s in _skills:
        AREA_OF[_s] = _area
# Where the sheet teaches each skill: (tab id, tab name). Only the new skill is taught here for the first time;
# the others are reviewed, and the skills map already names the sheet that teaches each one.
TAUGHT = {NAME: ('name', 'Name the Question')}
SCI, HIS, SOC, ART, FIC, POE, DATA = 'Science', 'History', 'Social science', 'Arts', 'Fiction', 'Poetry', 'Table or graph'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('name', 'Name the Question', 'techniques'), ('same', 'Same Text, Different Question', 'techniques'), ('methods', 'Six Methods', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
_SAT = SITE + 'test-prep/sat/'
R2 = _SAT + 'SAT-Reading-2-Three-Strategies-Mixed-Review.html'
R3 = _SAT + 'SAT-Reading-3-Main-Idea-and-Details.html'
R4 = _SAT + 'SAT-Reading-4-Text-Structure-and-Purpose.html'
R5 = _SAT + 'SAT-Reading-5-Textual-Evidence.html'
R6 = _SAT + 'SAT-Reading-6-Quantitative-Evidence.html'
R7 = _SAT + 'SAT-Reading-7-Inferences.html'
R8 = _SAT + 'SAT-Reading-8-Cross-Text-Connections.html'
SHEET = {A_MAIN: (R3, 'SAT Reading 3: Main Idea and Details'), A_STRUCT: (R4, 'SAT Reading 4: Text Structure and Purpose'),
         A_EVID: (R5, 'SAT Reading 5: Textual Evidence'), A_DATA: (R6, 'SAT Reading 6: Quantitative Evidence'),
         A_INFER: (R7, 'SAT Reading 7: Inferences'), A_TWO: (R8, 'SAT Reading 8: Cross-Text Connections')}

FOOT_NOTE = ('All informational texts and all questions are original to Learning Curve Collective. Every table, graph and survey on this sheet '
             'is made up for practice. The poem and the story excerpts are from works in the public domain.')

# Literary sources. Each excerpt and each quoted line on the sheet is word for word from one of these. `gut` is the
# Project Gutenberg ebook number; `repo` and `file` say where check_sources.py reads the same ebook on the GITenberg
# mirror. `year` is the year the quoted work first appeared; `title` is the book the ebook reproduces.
LIT = {
    'lazarus': dict(author='Emma Lazarus', title='The Poems of Emma Lazarus, Volume 1', year=1883, gut=3295, repo='The-Poems-of-Emma-Lazarus-Volume-1_3295', file='3295.txt'),
    'burnett': dict(author='Frances Hodgson Burnett', title='The Secret Garden', year=1911, gut=113, repo='The-Secret-Garden_113', file='113.txt'),
    'austen': dict(author='Jane Austen', title='Pride and Prejudice', year=1813, gut=1342, repo='Pride-and-Prejudice_1342', file='1342.txt'),
    'eliot': dict(author='George Eliot', title='Silas Marner', year=1861, gut=550, repo='Silas-Marner_550', file='550.txt'),
}
# Every quotation used as an answer choice: (source, the exact words). check_sources.py reads these.
SNIPPETS = []


def qt(src, words):
    """A quotation used as an answer choice."""
    assert src in LIT, src
    SNIPPETS.append((src, plain(words)))
    return '"%s"' % words


# The questions this sheet asks, in the wording of the sheets that teach them.
MAIN_Q = 'Which choice best states the main idea of the text?'
PURPOSE_Q = 'Which choice best states the main purpose of the text?'
FUNC_S = 'Which choice best describes the function of the underlined sentence in the text as a whole?'
FUNC_P = 'Which choice best describes the function of the underlined portion in the text as a whole?'
STRUCT_Q = 'Which choice best describes the overall structure of the text?'
LOGIC_Q = 'Which choice most logically completes the text?'
BLANK = '______'
UNDERLINED = 'Based on the texts, how would the author of Text 2 most likely respond to the underlined claim in Text 1?'
BOTH = 'Based on the texts, both authors would most likely agree with which statement?'


def SUPPORTS(whose):
    return 'Which finding, if true, would most directly support %s?' % whose


def WEAKENS(whose):
    return 'Which finding, if true, would most directly weaken %s?' % whose


def ILLUS(title):
    return 'Which quotation from %s most effectively illustrates the claim?' % title


def COMPLETE(fig):
    return 'Which choice most effectively uses data from the %s to complete the text?' % fig


def DESCRIBE(fig, whose):
    return 'Which choice best describes data from the %s that support %s?' % (fig, whose)


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s, label_text='Compare your sentence'):
    return check(small('<strong>One way to say it:</strong> ' + s), label_text)


def two(one, two_):
    """Two short texts inside a quick item."""
    return '<span class="pv"><span class="tx-k">Text 1:</span> %s<br><span class="tx-k">Text 2:</span> %s</span>' % (one, two_)


def two_plain(one, two_):
    return 'Text 1: %s Text 2: %s' % (plain(one), plain(two_))


# The names of the six kinds, as the quick items show them.
K_MAIN, K_STRUCT, K_EVID, K_DATA, K_INFER, K_TWO = 'Main idea or detail', 'Structure or purpose', 'Textual evidence', 'Tables and graphs', 'Inference', 'Two texts'
KINDS = [K_MAIN, K_STRUCT, K_EVID, K_DATA, K_INFER, K_TWO]
NAME_Q = 'What kind of question is this?'


def name_item(sid, stem, options, key, why, notes, scored=True):
    """Name the kind of question from its wording. `options` are four of the six kinds, in the order of KINDS."""
    assert options == [k for k in KINDS if k in options] and len(options) == 4, sid
    return pick(sid, '<span class="pv">%s</span>%s' % (stem, NAME_Q), options, key, why, 'Name the type', NAME, notes, scored=scored,
                qtext='%s %s' % (plain(stem), NAME_Q))


# ====================================================================== GAME PLAN
GARDEN = ('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. '
          'Watering early in the morning gives the soil time to soak the water up, so more of it reaches the plant.')


def tab_gameplan():
    kinds = table(('Kind of question', 'Key words in the question', 'Taught in'), [
        ('Main idea and details', '<em>main idea</em>; <em>According to the text</em>; <em>Based on the text</em>', ext(R3, 'Reading 3')),
        ('Structure and purpose', '<em>main purpose</em>; <em>function of the underlined sentence</em>; <em>overall structure</em>', ext(R4, 'Reading 4')),
        ('Textual evidence', '<em>Which finding, if true</em>; <em>support</em> or <em>weaken</em>; <em>Which quotation</em>', ext(R5, 'Reading 5')),
        ('Tables and graphs', '<em>data from the table</em>; <em>data from the graph</em>', ext(R6, 'Reading 6')),
        ('Inferences', '<em>most logically completes the text</em>', ext(R7, 'Reading 7')),
        ('Two texts', '<em>Text 1</em> and <em>Text 2</em>; <em>Based on the texts</em>', ext(R8, 'Reading 8')),
    ], minw=560)
    soil = fig_table('Soil Moisture at Root Depth (Percent)', ['Bed watered at', '1 hour after watering', '8 hours after watering'],
                     [['7 a.m.', 36, 30], ['Noon', 36, 15], ['9 p.m.', 36, 33]])
    six = table(('The question', 'Its kind', 'The answer'), [
        (MAIN_Q, 'Main idea', 'Morning watering gets more water to the roots than midday watering does.'),
        (PURPOSE_Q, 'Purpose', 'To explain why morning is a better time to water plants than midday'),
        ('Which choice best describes the function of the second sentence in the text as a whole?', 'Function', 'It gives the reason that watering at midday wastes water.'),
        ('Which finding, if true, would most directly support the claim in the last sentence?', 'Textual evidence', 'Soil watered at 7 a.m. is still damp at root depth that evening. Soil watered at noon is dry at root depth by then.'),
        ('Which choice most effectively uses data from the table to support the claim in the last sentence?', 'Tables and graphs', 'Eight hours after watering, the bed watered at 7 a.m. held 30 percent moisture, and the bed watered at noon held 15 percent.'),
        ('The text continues: <em>A gardener who wants more water to reach the roots should therefore ______</em> Which choice most logically completes the text?', 'Inference', 'water early in the morning and not at midday.'),
    ], minw=600)
    demo1 = name_item('tiG1', 'Which choice best states the main purpose of the text?', [K_MAIN, K_STRUCT, K_EVID, K_INFER], K_STRUCT,
                      '<em>Main purpose</em> asks what the text is for. That is a question from Reading 4, and its answer names an action: <em>To explain</em>, <em>To describe</em>.',
                      {K_MAIN: 'The words are close to <em>main idea</em>, but <em>purpose</em> asks what the text is for, not what it says.',
                       K_EVID: 'An evidence question names a claim and asks which finding or quotation supports it. This question names no claim.',
                       K_INFER: 'An inference question ends with a blank to fill. This one asks about the purpose of a finished text.'}, scored=False)
    demo2 = name_item('tiG2', 'Which finding, if true, would most directly weaken the researchers\' hypothesis?', [K_MAIN, K_EVID, K_DATA, K_INFER], K_EVID,
                      '<em>Which finding, if true</em> and <em>weaken</em> are the key words. The answer is a new finding that makes the hypothesis less likely. That is a question from Reading 5.',
                      {K_MAIN: 'A detail question asks what the text states. This question asks about a finding that is not in the text.',
                       K_DATA: 'A data question names a table or a graph. This one names neither.',
                       K_INFER: 'An inference question asks what the text leads to. This one asks which new finding would count against a hypothesis.'}, scored=False)
    labels = table(('Label', 'What the choice does'), [(mtag(k), MISTAKES[k][2]) for k in
                   ('narrow', 'broad', 'notin', 'opp', 'strong', 'half', 'words', 'noans', 'part', 'off', 'task', 'row', 'cause', 'author')], minw=520, cls='lab-table')
    return ''.join([
        FIG_DEFS,
        sec(1, 'What This Sheet Covers'),
        card(p('Each of the last six sheets taught one kind of reading question, and you knew the kind before you began. On the test, nothing on the screen names it. College Board says that questions testing similar skills are grouped together, so you will often meet several of one kind in a row, but you still have to recognize the kind yourself. This sheet reviews all six kinds and practices the step that comes before any method: reading the question and naming its kind.')
             + kinds
             + p('Words in Context questions, which ask for the word that fits a blank or the meaning of a word, have their own sheets and are not part of this review.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')),
        sec(2, 'The Method: Start With the Question'),
        card(p('Each kind of question has its own method, and the methods start in different places. A main idea question starts with the first and last sentences. An evidence question starts with the claim. A data question starts with the labels. So before you read the text, find out which kind of question you have.')
             + steps3([('Read the question first', 'Find the question and read it before you read the text. Name its kind from its key words. The same key words tend to come up from one test to the next.'),
                       ('Use the method for that kind', 'Read the text the way that kind calls for, and decide on your own answer before you read the choices. The <strong>Six Methods</strong> tab has each method in one line.'),
                       ('Match, then reread the question', 'Choose the answer closest to yours. Then read the question once more and check that your choice answers it, and not a different question about the same text.')])
             + p('The third step matters because one text can be asked about in many ways. Here is the text from the Game Plans of the earlier sheets, with the table from Reading 6.', 'margin:14px 0 0;')
             + txt(GARDEN) + figblock(soil)
             + p('Six questions about it, and the answer to each:', 'margin:12px 0 0;')
             + six
             + p('The text is the same in every row. The question changes, and the answer changes with it. Notice that every answer in the table is true of the text. Under the question in its own row it is the answer. Under any of the other five questions it would miss, because it would answer a question that was not asked.', 'margin:12px 0 0;')
             + p('Try the first step. Name the kind of question from its wording.', 'margin:14px 0 0;') + demo1 + demo2
             + hbox(p('<strong>Each question tests one skill.</strong> A text about a study can come with a main idea question, an evidence question or an inference question. The subject of the text does not tell you which. The question does.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in the earlier sheets, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. This sheet uses the labels from all six sheets.')
             + labels
             + p('The label ' + mtag('noans') + ' is worth watching for on a mixed set. It marks a choice that is true of the text but answers a different question.', 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type. Then use the method for that type, and check that your answer addresses what the question asks.'),
    ])


# ====================================================================== NAME THE QUESTION
def tab_name():
    words = table(('If the question says', 'It is asking for', 'The answer usually looks like'), [
        ('<em>Which choice best states the main idea of the text?</em>', 'What the whole text says', 'A full statement about the subject of the text'),
        ('<em>According to the text,</em> or <em>Based on the text,</em>', 'One thing the text states', 'A short statement that matches one sentence of the text'),
        ('<em>Which choice best states the main purpose of the text?</em>', 'What the text is for', '<em>To explain</em>, <em>To describe</em>, <em>To argue</em> and what follows'),
        ('<em>function of the underlined sentence</em> or <em>overall structure</em>', 'What a part does, or how the parts are arranged', '<em>It gives</em>, <em>It presents</em>, <em>It describes ..., then ...</em>'),
        ('<em>Which finding, if true, would most directly support</em> (or <em>weaken</em>)', 'A new fact that makes a claim more likely (or less likely)', 'A finding that is not in the text'),
        ('<em>Which quotation ... most effectively illustrates the claim?</em>', 'A line from the work that shows what the claim says', 'A quotation'),
        ('<em>Which choice most effectively uses data from the table</em> (or <em>graph</em>)', 'Numbers that are true to the data and fit the claim', 'A sentence with numbers or a comparison in it'),
        ('<em>Which choice most logically completes the text?</em>', 'What the facts in the text lead to', 'The end of the sentence that has the blank'),
        ('<em>Based on the texts,</em> with Text 1 and Text 2', 'How two authors connect', 'A response, or a statement that both would accept'),
    ], minw=640)
    fosbury = rq(prose('Before the 1960s, high jumpers landed in sandpits or on low piles of matting, so they had to come down on their feet or land with great care. Then deep foam mats began to replace the pits. An American jumper named Dick Fosbury took advantage of the change: he went over the bar backward, head and shoulders first, and landed on his back. Fosbury won the gold medal at the 1968 Olympics in Mexico City, and his way of jumping has since become the dominant one.'),
                 STRUCT_Q, [
        ('It describes a limit that high jumpers once faced, then shows how one jumper used its removal to jump in a new way.', OK, 'The first sentence gives the limit: jumpers had to land with care. <em>Then</em> marks the change, and the rest of the text follows what Fosbury did with it.', ['they had to come down on their feet or land with great care', 'Then deep foam mats began to replace the pits']),
        ('It introduces a champion jumper, then compares his technique with those of the rivals he beat at the 1968 Olympics.', 'notin', 'The text names no rival and compares no techniques at the Olympics. It also begins with the landing pits, not with Fosbury.'),
        ('It presents a new way of jumping, then explains why most jumpers decided against using it.', 'opp', 'The last sentence says the reverse: Fosbury\'s way of jumping became the dominant one.', 'has since become the dominant one'),
        ('It traces the invention of foam landing mats, then lists the events in which they are now used.', 'notin', 'The mats get one sentence, and the text does not say who invented them or list any events.'),
    ], MOVES, HIS, ['they had to come down on their feet or land with great care', 'Then deep foam mats began to replace the pits'], diff='easy')
    army = rq(prose('In March 1974, farmers digging a well near the city of Xi\'an, in China, found pieces of a clay figure. Archaeologists who followed found an army: an estimated 8,000 soldiers made of terracotta, buried near the tomb of Qin Shi Huang, the first emperor of China. The soldiers look brown and gray today, but they were once painted in bright colors. Much of the paint was lost soon after the figures were uncovered, because the layer of lacquer under it can curl and flake off within minutes in dry air.'),
              'According to the text, why was much of the soldiers\' paint lost?', [
        ('The farmers who found the figures washed the paint off.', 'notin', 'The farmers found pieces of a figure. The text does not say that they washed anything.'),
        ('The lacquer beneath it curled and flaked in dry air.', OK, 'The last sentence answers the question after <em>because</em>: the lacquer under the paint can curl and flake off within minutes in dry air.', 'because the layer of lacquer under it can curl and flake off within minutes in dry air'),
        ('The colors faded slowly during the centuries underground.', 'opp', 'The text says that the paint was lost soon after the figures were uncovered, not during their time underground.', 'soon after the figures were uncovered'),
        ('The emperor ordered that the soldiers be left unpainted.', 'opp', 'The text says that the soldiers were once painted in bright colors.', 'they were once painted in bright colors'),
    ], WHY, HIS, 'because the layer of lacquer under it can curl and flake off within minutes in dry air', diff='easy')
    ikea = rq(prose('In one study, the researchers Michael Norton, Daniel Mochon and Dan Ariely asked some people to assemble a simple piece of furniture from a kit and gave other people the same piece already built. Asked what they would pay to keep it, the builders offered 63 percent more. The researchers concluded that people place a higher value on things because they have put those things together themselves, and they named the pattern the IKEA effect.'),
              WEAKENS('the researchers\' conclusion'), [
        ('Builders who were asked again a week later still offered more for their furniture than the other group did.', 'opp', 'This shows the higher value lasting. It makes the conclusion more likely, not less.', 'people place a higher value on things because they have put those things together themselves'),
        ('Most people in both groups said that they already owned a piece of furniture of the same kind.', 'off', 'This is true of both groups alike, so it cannot explain a difference between them. It leaves the conclusion where it was.'),
        ('People who only watched a stranger build their piece offered as much for it as the builders offered for theirs.', OK, 'The conclusion says that the higher value comes from building a thing yourself. If people who did no building offer just as much, the building is not what raises the value.', 'because they have put those things together themselves'),
        ('Builders who took a long time to finish offered more for their furniture than builders who finished quickly.', 'opp', 'More work and a higher value is what the conclusion predicts. This supports it.', 'people place a higher value on things because they have put those things together themselves'),
    ], WEAKEN, SOC, 'because they have put those things together themselves', diff='medium')
    alike = table(('These two look alike', 'What separates them'), [
        ('<em>main idea</em> and <em>main purpose</em>', 'The main idea is what the text says. The purpose is what the text is for, and its answer usually starts with <em>To</em> and a verb.'),
        ('<em>support</em> and <em>weaken</em>', 'One word. A choice that supports the claim is a common miss on a weaken question.'),
        ('<em>According to the text</em> and <em>most logically completes the text</em>', 'The first asks for something the text states. The second asks for something the text does not state but makes necessary.'),
        ('<em>function of the underlined sentence</em> and <em>main purpose of the text</em>', 'The first is about one sentence. The second is about the whole text.'),
        ('<em>Based on the text</em> and <em>Based on the texts</em>', 'One letter. The second has two texts, and the answer has to match both.'),
    ], minw=560)
    return ''.join([
        sec(1, 'Key Words in the Question'),
        card(label('Concept')
             + p('The wording of SAT reading questions tends to repeat. A few words in the question usually name its kind, and the kind tells you what the answer will look like before you have read a single choice.')
             + words
             + label('Worked Example') + rlesson(fosbury, 'Name, worked example')
             + walk(small('<strong>Read the question first.</strong> The key words are <em>overall structure</em>. This is a structure question from Reading 4. Its answer will describe what the parts of the text do, in order.')
                    + small('<strong>Use the method for that kind.</strong> Say what each part does. The first sentence describes how jumpers used to have to land. <em>Then</em> marks a change: foam mats. The rest follows one jumper who used the change, and what came of it.')
                    + small('<strong>Match, then reread the question.</strong> Choice A names both parts in order: a limit, then a jumper who used its removal. Choice B starts with Fosbury, but the text starts with the pits. Choice C ends with jumpers refusing the new way, and the text ends with it becoming dominant. Choice D makes the mats the subject of the whole text.'))),
        sec(2, 'Name It Before You Read the Text'),
        card(label('Concept')
             + p('On the next two questions, read the question before the text. Type what the question is asking for, then press <em>Show the choices</em>. Your sentence is not graded. Its job is to make you name the kind of question before you start reading.')
             + label('Try It') + rlesson(army, 'Name, Try It 1', first=True, ask='This question asks for &hellip;')
             + own_words('A detail that the text states: the reason the paint was lost. The key words are <em>According to the text</em> and <em>why</em>, so I will find the sentence about the paint and look for <em>because</em>.', 'Compare your answer')
             + label('Try It') + rlesson(ikea, 'Name, Try It 2', first=True, ask='This question asks for &hellip;')
             + own_words('A new finding that makes the conclusion less likely. The key words are <em>Which finding, if true</em> and <em>weaken</em>. First I will say the conclusion in my own words: people value a thing more because they built it.', 'Compare your answer'), green=True),
        sec(3, 'Questions That Look Alike'),
        card(label('Concept')
             + p('Some pairs of questions differ by a word or two. Reading the question a second time, after you choose, can catch a mix-up between them.')
             + alike),
    ])


# ====================================================================== SAME TEXT, DIFFERENT QUESTION
TOADS = ('In 1935, about a hundred cane toads were shipped from Hawaii to Queensland, Australia, where they were bred and released near fields of sugarcane. '
         'Growers hoped that the toads would eat the beetles that were damaging the cane. There is no evidence that the toads reduced the number of beetles. '
         'They did spread: by 2011, Australia had an estimated 200 million of them, and native predators that eat the poisonous toads often die. '
         'The animal brought in to solve one problem had become a larger one.')
BELL = ('In 1967, Jocelyn Bell was a graduate student at the University of Cambridge, checking the paper charts from a radio telescope. One day she noticed a signal that she could not explain. '
        '<u>It took up about a quarter of an inch of chart, a tiny fraction of all the paper the telescope had produced.</u> '
        'Bell kept track of the signal anyway and found that it was a string of pulses, one every one and a third seconds. Its source was a pulsar, a kind of star that no astronomer had identified before.')
FINES_1 = ('<u>Libraries should stop charging fines for late books.</u> The fines bring in little money, and they keep some readers away: a person who owes a fine often stops coming to the library at all. '
           'A library exists to lend books, and fines get in the way of that.')
FINES_2 = ('Fines do keep some readers away, and for children\'s books they should go. But a due date with no cost attached means little to some borrowers. '
           'After one library ended all of its fines, the wait for popular new books grew by weeks. For books in high demand, a small fine is still worth keeping.')


def tab_same():
    toads_main = rq(prose(TOADS), MAIN_Q, [
        ('About a hundred cane toads were shipped from Hawaii to Queensland in 1935.', 'narrow', 'True, but it is the first sentence only. The text goes on to what the toads failed to do and what they became.', 'about a hundred cane toads were shipped from Hawaii to Queensland'),
        ('Cane toads did not stop the beetles and became a serious pest themselves.', OK, 'The last sentence states the point, and the middle backs up both halves: no evidence of fewer beetles, then 200 million toads and dying predators.', 'The animal brought in to solve one problem had become a larger one'),
        ('Cane toads saved the sugarcane crop and then spread across much of Australia.', 'half', 'The toads did spread. But the text says there is no evidence that they reduced the number of beetles, so they did not save the crop.', 'There is no evidence that the toads reduced the number of beetles'),
        ('No animal should ever be moved from one part of the world to another.', 'broad', 'The text tells what happened with one animal in one country. It gives no rule for every animal.'),
    ], MAIN, SCI, 'The animal brought in to solve one problem had become a larger one', diff='easy')
    toads_purpose = rq(prose(TOADS), PURPOSE_Q, [
        ('To explain how sugarcane growers protect their crops from beetles', 'words', 'Growers and beetles are in the text, but it describes one attempt that did not work. It does not explain how growers protect their crops.', 'Growers hoped that the toads would eat the beetles'),
        ('To argue that cane toads should be removed from Australia', 'notin', 'The text reports what happened. It proposes nothing, so <em>argue</em> does not fit.'),
        ('To compare the wildlife of Hawaii with the wildlife of Australia', 'notin', 'Hawaii is only where the toads were shipped from. Nothing in the text compares the wildlife of the two places.'),
        ('To describe how an attempt to control a pest went badly', OK, 'The text follows one attempt from its start (toads brought in to eat beetles) to its result (no fewer beetles, and a new pest). <em>Describe</em> fits, because the text reports and does not argue.', 'The animal brought in to solve one problem had become a larger one'),
    ], PURP, SCI, 'The animal brought in to solve one problem had become a larger one', diff='medium')
    bell_func = rq(prose(BELL), FUNC_S, [
        ('It explains what caused the signal that Bell noticed.', 'part', 'The cause comes in the last sentence: a pulsar. The underlined sentence says how small the signal looked on the chart.', 'Its source was a pulsar'),
        ('It describes how the radio telescope recorded its data.', 'notin', 'The sentence mentions the chart, but it does not describe how the telescope worked.'),
        ('It shows how easy the signal would have been to miss.', OK, 'A quarter of an inch out of all that paper is very little. The next sentence begins <em>Bell kept track of the signal anyway</em>, which only makes sense if the signal was easy to pass over.', ['a tiny fraction of all the paper the telescope had produced', 'Bell kept track of the signal anyway']),
        ('It gives the reason that Bell stopped studying the signal.', 'opp', 'Bell did not stop. The next sentence says that she kept track of the signal anyway.', 'Bell kept track of the signal anyway'),
    ], FSEN, SCI, ['a tiny fraction of all the paper the telescope had produced', 'Bell kept track of the signal anyway'], diff='medium')
    bell_detail = rq(prose(BELL), 'According to the text, what did Bell find when she kept track of the signal?', [
        ('A string of pulses that came at a steady rate', OK, 'The fourth sentence states it: a string of pulses, one every one and a third seconds.', 'it was a string of pulses, one every one and a third seconds'),
        ('A fault in the paper charts of the telescope', 'notin', 'The text mentions the charts but reports no fault in them.'),
        ('A second signal about a quarter of an inch long', 'words', 'A quarter of an inch is the space the first signal took up on the chart. The text mentions no second signal.', 'It took up about a quarter of an inch of chart'),
        ('A star that astronomers had tracked for years', 'opp', 'The text says that no astronomer had identified this kind of star before.', 'a kind of star that no astronomer had identified before'),
    ], FIND, SCI, 'it was a string of pulses, one every one and a third seconds', diff='easy')
    fines_resp = rq(pair(FINES_1, FINES_2), UNDERLINED, [
        ('It is right for children\'s books, but for books in high demand a small fine is still useful.', OK, 'Text 2 accepts the claim for children\'s books (<em>they should go</em>) and limits it after <em>But</em>: for books in high demand, a small fine is worth keeping.', ['Libraries should stop charging fines for late books', 'for children\'s books they should go', 'For books in high demand, a small fine is still worth keeping']),
        ('It is right that fines bring in little money, but libraries need that money to buy new books.', 'notin', 'Text 2 says nothing about what fines bring in or what a library needs money for.'),
        ('It is right for books in high demand, but children\'s books should still carry a fine.', 'opp', 'This has the two kinds of book the other way around.', 'for children\'s books they should go'),
        ('It is mistaken, because fines have no effect on whether readers come to the library.', 'strong', 'Text 2 opens by granting that fines do keep some readers away. It limits the claim and does not reject it.'),
    ], PARTIAL, SOC, ['Libraries should stop charging fines for late books', 'for children\'s books they should go', 'For books in high demand, a small fine is still worth keeping'], diff='medium')
    fines_both = rq(pair(FINES_1, FINES_2), BOTH, [
        ('Libraries should end fines on every kind of book.', 'author', 'Only the author of Text 1 says this. The author of Text 2 would keep a small fine on books in high demand.', 'a small fine is still worth keeping'),
        ('A small fine helps keep popular books moving.', 'author', 'Only the author of Text 2 says this. Text 1 argues that fines get in the way of lending.', 'fines get in the way of that'),
        ('Fines supply most of the money a library has.', 'opp', 'Text 1 says that fines bring in little money, and Text 2 does not dispute it.', 'The fines bring in little money'),
        ('Fines keep some readers away from the library.', OK, 'Text 1 says that fines keep some readers away. Text 2 opens by granting the same thing: <em>Fines do keep some readers away</em>.', ['they keep some readers away', 'Fines do keep some readers away']),
    ], AGREE, SOC, ['they keep some readers away', 'Fines do keep some readers away'], diff='easy')
    return ''.join([
        sec(1, 'Main Idea or Main Purpose'),
        card(label('Concept')
             + p('The two questions on this text differ by one word. A main idea question asks what the text says. A purpose question asks what the text is for. Answer the first, then the second, and compare the two answers.')
             + label('Try It') + rlesson(toads_main, 'Same text, Try It 1')
             + label('Try It') + rlesson(toads_purpose, 'Same text, Try It 2')
             + hbox(p('<strong>Compare the two answers.</strong> The main idea answer is a statement about cane toads. The purpose answer is a statement about the text: it starts with <em>To</em> and a verb. Put the main idea answer under the purpose question and it would miss, although every word of it is true of the text.', 'margin:0;'))),
        sec(2, 'What a Sentence Does or What the Text States'),
        card(label('Concept')
             + p('One of the next two questions asks what the underlined sentence does. The other asks for a detail that the text states. Read each question before you look back at the text.')
             + label('Try It') + rlesson(bell_func, 'Same text, Try It 3')
             + label('Try It') + rlesson(bell_detail, 'Same text, Try It 4')
             + note('The function answer begins with <em>It</em> and a verb, because it says what a sentence does. The detail answer repeats, in other words, something the text says.'), green=True),
        sec(3, 'Two Texts, Two Questions'),
        card(label('Concept')
             + p('A pair of texts can be asked about in more than one way too. The first question below asks how one author would respond to the other. The second asks what both would accept. The method from Reading 8 is the same for both: say what Text 1 claims, say what Text 2 claims, then name the link.')
             + label('Try It') + rlesson(fines_resp, 'Same text, Try It 5')
             + label('Try It') + rlesson(fines_both, 'Same text, Try It 6')
             + note('Choices A and B of the second question are each held by one author. On the first question, a view that only one author holds can be the answer. On the second, it cannot.')),
    ])


# ====================================================================== SIX METHODS
def tab_methods():
    six = table(('Kind of question', 'Start here', 'Then', 'Review'), [
        ('Main idea', 'The first and last sentences', 'Say the point in your own words, read the middle to confirm it, and match.', ext(R3, 'Reading 3')),
        ('Detail', 'The words of the question', 'Find the sentence that answers it, and match the meaning of that sentence.', ext(R3, 'Reading 3')),
        ('Purpose, function, structure', 'The main idea', 'Say what the text or the underlined part does, starting with a verb. Match the verb, then the rest.', ext(R4, 'Reading 4')),
        ('Textual evidence', 'The claim', 'Say the claim in your own words. Ask of each choice: does this make the claim more likely, less likely, or neither?', ext(R5, 'Reading 5')),
        ('Tables and graphs', 'The labels, then the claim', 'Check each choice twice: is it true to the data, and does it fit every part of the claim?', ext(R6, 'Reading 6')),
        ('Inferences', 'The facts in the text', 'Finish the text yourself. Keep the choice that the facts make certain, and nothing stronger.', ext(R7, 'Reading 7')),
        ('Two texts', 'Text 1, by itself', 'Say what Text 1 claims, then what Text 2 claims. Name the link, then match.', ext(R8, 'Reading 8')),
    ], minw=640)
    molerat = rq(prose('Naked mole-rats live in large colonies in crowded underground tunnels, where the air can run short of oxygen. In a 2017 study, a team of biologists found that the animals survived 18 minutes with no oxygen at all and recovered once oxygen returned. The team proposed an explanation: when oxygen runs out, a mole-rat\'s cells switch from glucose, their usual fuel, to fructose, a sugar that the cells can keep turning into energy when no oxygen is left.'),
                 SUPPORTS('the team\'s explanation'), [
        ('Mole-rats kept without oxygen moved less and breathed more slowly than mole-rats breathing normal air.', 'off', 'This is about how the animals behaved. It says nothing about which sugar their cells were using.'),
        ('Mice kept without oxygen had more fructose in their blood than mole-rats kept without oxygen.', 'opp', 'If fructose is what keeps a mole-rat alive without oxygen, mice with even more of it should do as well. This makes the explanation less likely.', 'switch from glucose, their usual fuel, to fructose'),
        ('Mole-rats kept without oxygen had far more fructose in their tissues than mole-rats breathing normal air.', OK, 'The explanation says that the cells switch to fructose when oxygen runs out. More fructose in the animals without oxygen is what that switch would produce.', 'switch from glucose, their usual fuel, to fructose'),
        ('Mole-rats in the wild dig tunnels that are longer and deeper than the tunnels of other rodents.', 'off', 'This is about the tunnels. It does not bear on how the cells get energy without oxygen.'),
    ], SUPPORT, SCI, 'switch from glucose, their usual fuel, to fructose', diff='medium')
    ice = rq(prose('For a science fair, a student timed how long a 50-gram ice cube took to melt in four containers kept in the same room. She had made two predictions: that the foam cup would slow the melting more than the metal cup or the glass cup would, and that putting a lid on the foam cup would slow it further. Her results supported both predictions: ' + BLANK,
                   fig=fig_table('Time for a 50-Gram Ice Cube to Melt', ['Container', 'Time to melt (minutes)'],
                                 [['Metal cup', 18], ['Glass cup', 31], ['Foam cup', 74], ['Foam cup with a lid', 96]])),
             COMPLETE('table'), [
        ('the cube lasted 74 minutes in the foam cup, compared with 18 minutes in the metal cup and 31 minutes in the glass cup.', 'task', 'True to the table, and it supports the first prediction. It leaves out the lid, so it does not support both.', 'putting a lid on the foam cup would slow it further'),
        ('the cube lasted 74 minutes in the foam cup, longer than in metal or glass, and 96 minutes once the cup had a lid.', OK, 'Both parts are true to the table, and each matches one prediction: foam beat metal and glass, and the lid added 22 minutes.', ['the foam cup would slow the melting more than the metal cup or the glass cup would', 'putting a lid on the foam cup would slow it further']),
        ('the cube lasted 96 minutes in the foam cup without a lid and only 74 minutes once the cup had a lid.', 'row', 'This switches the last two rows. The table gives 74 minutes for the foam cup and 96 for the foam cup with a lid.'),
        ('the cube in the metal cup melted 13 minutes sooner than the cube in the glass cup did.', 'off', 'True to the table: 31 minus 18 is 13. But neither prediction is about metal against glass.'),
    ], TCLAIM, DATA, ['the foam cup would slow the melting more than the metal cup or the glass cup would', 'putting a lid on the foam cup would slow it further'], diff='medium')
    sparrows = rq(prose('In 1958, China\'s government called on citizens to wipe out four pests, among them the tree sparrow, which eats grain. People destroyed nests and made noise so that the birds could not rest, and the sparrow nearly vanished. But sparrows eat insects as well as grain. In the years that followed, locusts multiplied and destroyed crops, and in 1960 the government took the sparrow off its list. The planners of the campaign, it seems, had ' + BLANK),
                  LOGIC_Q, [
        ('expected locusts to do more harm to the crops than sparrows had done.', 'notin', 'Nothing in the text suggests that the planners expected any harm from locusts. Had they expected it, they would not have targeted the sparrow.'),
        ('picked the sparrow because it was the hardest of the four pests to kill.', 'notin', 'The text gives the reason the sparrow was picked: it eats grain. It says nothing about how hard any pest was to kill.'),
        ('shown that removing sparrows helps farmers in the long run.', 'opp', 'The locusts that followed destroyed crops. The campaign showed the reverse.', 'locusts multiplied and destroyed crops'),
        ('thought about the grain sparrows eat but not about the insects.', OK, 'The facts: sparrows were targeted for eating grain; they also eat insects; with the sparrows gone, locusts multiplied. The planners had counted one of the two things sparrows eat and left out the other.', ['which eats grain', 'But sparrows eat insects as well as grain']),
    ], CHAIN, HIS, ['which eats grain', 'But sparrows eat insects as well as grain'], diff='medium')
    return ''.join([
        sec(1, 'The Six Methods in One Table'),
        card(label('Concept')
             + p('Each kind of question has a place to start. The methods below are the ones from Reading 3 to 8, one line each. If you do not remember a method from its line, open that sheet before you go on.')
             + six
             + hbox(p('<strong>All of them share one habit.</strong> Decide what the answer should say before you read the choices. The choices are written to sound right, and your own answer gives you something to test them against.', 'margin:0;'))),
        sec(2, 'Evidence: Start With the Claim'),
        card(label('Concept')
             + p('The key words <em>Which finding, if true</em> tell you that the answer is not in the text. The text gives you a claim, and each choice is a new finding to test against it.')
             + label('Try It') + rlesson(molerat, 'Methods, Try It 1')
             + walk(small('<strong>The kind:</strong> textual evidence, support.')
                    + small('<strong>The claim:</strong> without oxygen, a mole-rat\'s cells switch from glucose to fructose.')
                    + small('<strong>If the claim is right, we should see</strong> more fructose in mole-rats that have no oxygen. Choice C is that finding. Choices A and D are about mole-rats and oxygen or tunnels, but neither one bears on the sugar.'), 'Check the method'), green=True),
        sec(3, 'Data: Labels, Claim, Two Checks'),
        card(label('Concept')
             + p('The key words <em>data from the table</em> tell you to read the labels before the numbers, then find the claim. Here the claim has two parts, so the answer has to cover both.')
             + label('Try It') + rlesson(ice, 'Methods, Try It 2')
             + walk(small('<strong>The kind:</strong> tables and graphs.')
                    + small('<strong>The labels:</strong> each row is a container, and each number is the minutes the ice took to melt. A larger number means slower melting.')
                    + small('<strong>The claim:</strong> two predictions. Foam slows melting more than metal or glass, and a lid slows it further.')
                    + small('<strong>Two checks:</strong> Choice C is not true to the table. Choices A and D are true to the table but do not cover both predictions. Choice B passes both checks.'), 'Check the method')),
        sec(4, 'Inference: Finish It First'),
        card(label('Concept')
             + p('The key words <em>most logically completes the text</em> tell you that the last sentence is unfinished and that the facts before it decide how it ends. List the facts, finish the sentence yourself, then look for your ending.')
             + label('Try It') + rlesson(sparrows, 'Methods, Try It 3', first=True, ask='The planners of the campaign had &hellip;')
             + own_words('The planners had thought about the grain that sparrows eat and had not thought about the insects that sparrows eat.'), green=True),
    ])


# ====================================================================== SKILL PRACTICE
BUS = 'For years, the buses in one small town came every half hour, and most of the seats stayed empty. Last spring the town began running a bus every ten minutes. Since then, the number of riders has doubled.'
BUS_OPTS = ['More people ride the buses now that they come more often.',
            'To report what happened after a town changed its bus schedule',
            'It gives the result of the change that the text describes.']
BREAD = 'The bakers at one shop believed that their bread sold better on rainy days. To check, the owner compared a month of sales records with the weather. On rainy days the shop had sold an average of 140 loaves, and on dry days it had sold 95.'
BREAD_OPTS = ['On rainy days, the shop sold an average of 140 loaves.',
              'The bakers were right about rainy days.',
              'To describe how a shop tested a belief about its sales']


def fit_item(sid, text, opts, order, q, key, why, notes, skill):
    """One short text (printed once above its three items), three statements that are all true of it, and a question
    that only one of them answers."""
    options = [opts[i] for i in order]
    return pick(sid, q, options, opts[key], why, 'Answer this question', skill,
                {opts[i]: ('noans', n) for i, n in notes.items()}, scored=True, qtext='%s %s' % (plain(text), q))


def miss_item(sid, setup, choice, options, key, why, notes, skill):
    """Name how a choice misses. `options` are labels from the Game Plan table."""
    line = '<span class="pv">%s</span><span class="pv"><span class="tx-k">A choice that misses:</span> %s</span>How does this choice miss?' % (setup, choice)
    return pick(sid, line, options, key, why, 'Name the miss', skill, notes, scored=True,
                qtext='%s A choice that misses: %s How does this choice miss?' % (plain(setup), plain(choice)))


def lab(key):
    return MISTAKES[key][1]


def quick_q(sid, text, q, options, key, why, notes, skill, kind='Quick question'):
    block = text if text.startswith('<span class="pv">') else '<span class="pv">%s</span>' % text
    return pick(sid, block + q, options, key, why, kind, skill, notes, scored=True, qtext='%s %s' % (plain(text.replace('<br>', ' ')), plain(q)))


def tab_skill():
    A = ''.join([
        name_item('skA1', 'Which choice most logically completes the text?', [K_MAIN, K_EVID, K_DATA, K_INFER], K_INFER,
                  '<em>Most logically completes the text</em> marks an inference question. The text ends in a blank, and the facts before it decide how it ends.',
                  {K_MAIN: 'A main idea or detail question is about a finished text. This one asks you to finish the text.',
                   K_EVID: 'An evidence question asks which finding would support or weaken a claim. This one asks what the facts lead to.',
                   K_DATA: 'A data question can end in a blank too, but its question names the table or the graph.'}),
        name_item('skA2', 'According to the text, why did the engineers move the bridge?', [K_MAIN, K_STRUCT, K_EVID, K_TWO], K_MAIN,
                  '<em>According to the text</em> asks for something the text states. Find the sentence that gives the reason.',
                  {K_STRUCT: 'A structure or purpose question asks what the text or a part of it does. This one asks what the text says about the bridge.',
                   K_EVID: 'An evidence question asks for a new finding. This one asks for a reason that is already in the text.',
                   K_TWO: 'The question says <em>the text</em>, not <em>the texts</em>. There is one text here.'}),
        name_item('skA3', 'Which choice most effectively uses data from the graph to complete the statement?', [K_STRUCT, K_EVID, K_DATA, K_INFER], K_DATA,
                  '<em>Data from the graph</em> marks a data question. Read the labels on the graph, then the claim, then check each choice against both.',
                  {K_STRUCT: 'Nothing here asks what the text or a sentence does.',
                   K_EVID: 'Close: a data question is an evidence question with numbers. When the question names a graph or a table, use the method from Reading 6.',
                   K_INFER: 'The statement does end in a blank. But the question names the graph, so the answer has to be true to the data first.'}),
        name_item('skA4', 'Which choice best describes the function of the underlined sentence in the text as a whole?', [K_MAIN, K_STRUCT, K_INFER, K_TWO], K_STRUCT,
                  '<em>Function</em> asks what the sentence does. The answer will begin with <em>It</em> and a verb.',
                  {K_MAIN: 'A main idea question is about what the whole text says. This one is about what one sentence does.',
                   K_INFER: 'There is no blank to fill. The question is about a sentence that is already in the text.',
                   K_TWO: '<em>The text as a whole</em> means one text.'}),
        name_item('skA5', 'Based on the texts, how would the author of Text 2 most likely respond to the claim in Text 1?', [K_MAIN, K_EVID, K_INFER, K_TWO], K_TWO,
                  '<em>The texts</em>, <em>Text 1</em> and <em>Text 2</em> mark a question about two texts. Say what each one claims before you read the choices.',
                  {K_MAIN: 'The question is not about what one text says. It asks how one author would answer the other.',
                   K_EVID: 'An evidence question asks which finding supports or weakens a claim. This one asks for an author\'s response.',
                   K_INFER: 'You do have to work out the response, but a question with two texts has its own method: one text at a time.'}),
        name_item('skA6', 'Which quotation from the poem most effectively illustrates the claim?', [K_MAIN, K_STRUCT, K_EVID, K_DATA], K_EVID,
                  '<em>Which quotation</em> and <em>illustrates the claim</em> mark an evidence question about a story or a poem. Say the claim first, then test each quotation against it.',
                  {K_MAIN: 'A main idea question asks what the poem says. This one gives you a claim about the poem and asks which lines show it.',
                   K_STRUCT: 'Nothing here asks what a part of the poem does or how the poem is arranged.',
                   K_DATA: 'A data question names a table or a graph. This one names a poem.'}),
        name_item('skA7', 'Which choice best states the main idea of the text?', [K_MAIN, K_STRUCT, K_EVID, K_INFER], K_MAIN,
                  '<em>Main idea</em> asks what the whole text says. Start with the first and last sentences.',
                  {K_STRUCT: 'A purpose question says <em>main purpose</em>. This one says <em>main idea</em>.',
                   K_EVID: 'An evidence question names a claim and asks for a finding or a quotation. This one asks for the point of the text.',
                   K_INFER: 'There is no blank to fill. The question is about a finished text.'}),
        name_item('skA8', 'Which finding, if true, would most directly support the students\' hypothesis?', [K_MAIN, K_EVID, K_DATA, K_INFER], K_EVID,
                  '<em>Which finding, if true</em> and <em>support</em> mark an evidence question. The answer is a new finding that makes the hypothesis more likely.',
                  {K_MAIN: 'A detail question asks what the text states. The findings in the choices are not in the text.',
                   K_DATA: 'A data question names a table or a graph. This one names neither.',
                   K_INFER: 'An inference question asks what the text leads to. This one asks what would back up a hypothesis.'}),
    ])
    q1, q2, q3 = 'Which one states the main idea of the text?', 'Which one states the main purpose of the text?', 'Which one describes the function of the last sentence?'
    q4, q5, q6 = 'Which one is a detail that the text states?', 'Which one is a conclusion that the records support, although the text does not state it?', 'Which one states the main purpose of the text?'
    B = ''.join([
        sktext(prose(BUS)),
        fit_item('skB1', BUS, BUS_OPTS, [1, 0, 2], q1, 0, 'A main idea is a statement about the subject of the text: here, the buses and their riders.',
                 {1: 'This says what the text is for. It answers a purpose question.', 2: 'This says what one sentence does. It answers a function question.'}, MAIN),
        fit_item('skB2', BUS, BUS_OPTS, [2, 0, 1], q2, 1, 'A purpose is what the text is for. Its answer starts with <em>To</em> and a verb.',
                 {0: 'This says what the text says. It answers a main idea question.', 2: 'This says what one sentence does. The question asks about the whole text.'}, PURP),
        fit_item('skB3', BUS, BUS_OPTS, [2, 1, 0], q3, 2, 'A function answer says what a sentence does. The last sentence reports what came of the change.',
                 {0: 'This is what the last sentence says, and the main idea of the text. The question asks what the sentence does.', 1: 'This is the purpose of the whole text, not the job of one sentence.'}, FSEN),
        sktext(prose(BREAD)),
        fit_item('skB4', BREAD, BREAD_OPTS, [2, 1, 0], q4, 0, 'The last sentence states it: an average of 140 loaves on rainy days.',
                 {1: 'The records support this, but the text never says it. It is a conclusion, not a stated detail.', 2: 'This says what the text is for. It answers a purpose question.'}, FIND),
        fit_item('skB5', BREAD, BREAD_OPTS, [1, 0, 2], q5, 1, 'The bakers believed that bread sold better on rainy days, and the records show 140 loaves against 95. The text stops before saying that the bakers were right.',
                 {0: 'The text states this in its last sentence. The question asks for a conclusion that the text leaves unstated.', 2: 'This says what the text is for. It is not a conclusion about bread and rain.'}, RESULTS),
        fit_item('skB6', BREAD, BREAD_OPTS, [0, 2, 1], q6, 2, 'The text tells how the owner checked a belief: records, weather, a comparison. <em>To describe</em> names that.',
                 {0: 'This is a detail from the last sentence. It gives one number from the records, not what the text is for.', 1: 'This is a conclusion about the bakers. A purpose answer is about the text and starts with <em>To</em>.'}, PURP),
    ])
    C = ''.join([
        miss_item('skC1', 'The new town pool cost more than planned and opened a year late. Still, it has been full every day since June, and swim lessons are booked through the fall. Most residents now say that it was worth the wait. <strong>Question:</strong> ' + MAIN_Q,
                  'The town pool opened a year later than planned.', [lab('broad'), lab('narrow'), lab('opp'), lab('notin')], lab('narrow'),
                  'The choice is true, but it covers the first sentence only. The text turns at <em>Still</em>, and its point comes after the turn.',
                  {lab('broad'): 'A choice that is too broad claims more than the text does. This one claims less: one fact from the first sentence.',
                   lab('opp'): 'The choice does not reverse the text. The pool did open a year late.',
                   lab('notin'): 'It is in the text: the first sentence says that the pool opened a year late.'}, TURN),
        miss_item('skC2', 'In one trial, students who slept eight hours before a test scored higher, on average, than students who slept six. <strong>Question:</strong> Which conclusion do the results support?',
                  'Sleeping eight hours guarantees a high score on any test.', [lab('strong'), lab('opp'), lab('narrow'), lab('half')], lab('strong'),
                  'An average in one trial supports <em>tend to score higher</em>. <em>Guarantees</em> and <em>any test</em> go much further than that.',
                  {lab('opp'): 'The choice points the same way as the results: more sleep, higher scores. It goes too far in that direction.',
                   lab('narrow'): 'The choice claims more than the trial shows, not less.',
                   lab('half'): 'No part of the choice matches the trial as written. The whole statement is pushed too far.'}, MILD),
        miss_item('skC3', 'A coach claims that stretching before practice reduces injuries. <strong>Question:</strong> Which finding, if true, would most directly support the coach\'s claim?',
                  'Players on the team say that they enjoy stretching together.', [lab('opp'), lab('off'), lab('task'), lab('strong')], lab('off'),
                  'The choice is about stretching, but enjoying it has no bearing on injuries. The claim is no more likely and no less likely than before.',
                  {lab('opp'): 'A reversed choice would make the claim less likely. This one leaves it where it was.',
                   lab('task'): 'The choice fits no part of the claim. It is about enjoying stretching, and the claim is about injuries.',
                   lab('strong'): 'The choice makes a small claim, not a large one. Its problem is that it is beside the point.'}, SUPPORT),
        miss_item('skC4', 'A table lists two trails. Pine Trail: 3 miles, 2 hours. Ridge Trail: 5 miles, 4 hours. <strong>Question:</strong> Which choice uses data from the table?',
                  'Pine Trail takes 4 hours to hike.', [lab('cause'), lab('off'), lab('row')], lab('row'),
                  'The 4 hours is in the table, but it belongs to Ridge Trail. Pine Trail takes 2 hours.',
                  {lab('cause'): 'The choice does not say that one thing causes another. It gives Pine Trail the hours of the other trail.',
                   lab('off'): 'The choice is not true to the table, so the question of whether it fits a claim never comes up.'}, TCOMP),
        miss_item('skC5', 'A survey found that towns with more bookstores also have more coffee shops. <strong>Question:</strong> Which statement does the survey support?',
                  'Opening a bookstore causes coffee shops to open nearby.', [lab('cause'), lab('opp'), lab('author')], lab('cause'),
                  'The survey shows that the two go together. It does not show that one brings the other. Larger towns may simply have more of both.',
                  {lab('opp'): 'The choice does not reverse the survey. It adds a cause that the survey cannot show.',
                   lab('author'): 'There is one survey here and no second author. The choice adds something that the survey itself cannot show.'}, LINK),
        miss_item('skC6', '<strong>Text 1:</strong> The new bike lanes have slowed traffic downtown, and the city should take them out. <strong>Text 2:</strong> Counts taken by the city show that car trips on those streets take no longer than they did before the lanes were built. <strong>Question:</strong> What does the author of Text 2 think?',
                  'The new bike lanes have slowed traffic.', [lab('off'), lab('half'), lab('author')], lab('author'),
                  'This is the view of the author of Text 1. The counts in Text 2 go against it.',
                  {lab('off'): 'That label is for a finding that has no bearing on a claim. This choice states a view, and the view belongs to Text 1.',
                   lab('half'): 'No part of the choice matches Text 2.'}, RESPOND),
    ])
    wait = fig_table('Average Wait at Two Clinics (Minutes)', ['Time of day', 'Eastside Clinic', 'Westside Clinic'], [['Morning', 12, 25], ['Afternoon', 30, 18]])
    D = ''.join([
        quick_q('skD1', 'Many hikers think that the hard part of a climb is going up. Rescue teams report otherwise: most accidents on the mountain happen on the way down, when hikers are tired and in a hurry.',
                MAIN_Q, ['Going up is the hardest part of a climb.', 'Most accidents happen on the way down.', 'Rescue teams work on the mountain.'], 'Most accidents happen on the way down.',
                'The text opens with what many hikers think and turns at <em>report otherwise</em>. The main idea comes after the turn.',
                {'Going up is the hardest part of a climb.': ('opp', 'This is what many hikers think. The text reports it and then goes against it.'),
                 'Rescue teams work on the mountain.': ('narrow', 'The text mentions rescue teams only as the source of the report.')}, TURN),
        quick_q('skD2', 'The bridge was closed for repairs in March. <u>Drivers had to take the ferry, which runs only twice an hour.</u> By April, the trip across the river was taking most people an extra forty minutes.',
                'What does the underlined sentence do?', ['It gives the reason for the delay in the next sentence.', 'It explains why the bridge needed repairs.', 'It shows that the ferry was faster than the bridge.'], 'It gives the reason for the delay in the next sentence.',
                'A ferry that runs only twice an hour is why the trip took forty minutes longer.',
                {'It explains why the bridge needed repairs.': ('notin', 'The text does not say why the bridge needed repairs.'),
                 'It shows that the ferry was faster than the bridge.': ('opp', 'The trip took an extra forty minutes by ferry.')}, FSEN),
        quick_q('skD3', 'A gardener claims that a ring of crushed eggshells keeps slugs away from lettuce.',
                'Which finding would support the claim?', ['Slugs are most active at night.', 'Beds with eggshells had as many slugs as beds without them.', 'Beds with eggshells had fewer slugs than beds without them.'], 'Beds with eggshells had fewer slugs than beds without them.',
                'If the eggshells work, the beds that have them should have fewer slugs.',
                {'Slugs are most active at night.': ('off', 'This is about slugs, but it does not bear on whether eggshells keep them away.'),
                 'Beds with eggshells had as many slugs as beds without them.': ('opp', 'This finding would weaken the claim: the eggshells made no difference.')}, SUPPORT),
        figblock(wait),
        quick_q('skD4', 'Use the table above.',
                'Which statement is true to the table?', ['In the afternoon, the wait is shorter at Eastside.', 'In the morning, the wait is shorter at Eastside.', 'At both times of day, the wait is shorter at Westside.'], 'In the morning, the wait is shorter at Eastside.',
                'In the Morning row, Eastside has 12 minutes and Westside has 25.',
                {'In the afternoon, the wait is shorter at Eastside.': ('row', 'In the Afternoon row, Eastside has 30 minutes and Westside has 18. The shorter wait at Eastside is in the Morning row.'),
                 'At both times of day, the wait is shorter at Westside.': ('half', 'True of the afternoon (18 against 30) and not of the morning (25 against 12).')}, TCOMP),
        quick_q('skD5', 'Every plant in the greenhouse that got fertilizer bloomed, and no plant that went without it bloomed. The rose bloomed. So the rose ' + BLANK,
                'Which ending must be true?', ['went without fertilizer.', 'bloomed before the other plants.', 'got fertilizer.'], 'got fertilizer.',
                'No plant without fertilizer bloomed. The rose bloomed, so it cannot be one of the plants that went without.',
                {'went without fertilizer.': ('opp', 'No plant that went without fertilizer bloomed, and the rose bloomed.'),
                 'bloomed before the other plants.': ('notin', 'The text says nothing about which plant bloomed first.')}, MUST),
        quick_q('skD6', two('The old cinema downtown should be turned into apartments, since nobody goes to films there anymore.', 'Last year the cinema downtown sold every seat at more than forty showings.'),
                'The author of Text 2 would most likely say that the argument in Text 1 &hellip;', ['depends on a reason that is not true.', 'is right about films downtown.', 'should apply to every old building.'], 'depends on a reason that is not true.',
                'Text 1 gives one reason: nobody goes to films there. Text 2 reports more than forty sold-out showings, which goes against that reason.',
                {'is right about films downtown.': ('opp', 'Forty sold-out showings go against <em>nobody goes to films there</em>.'),
                 'should apply to every old building.': ('notin', 'Neither text mentions any other building.')}, RESPOND),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with naming the question is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 26</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 26</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Name the Kind', 'Each item is a question with no text. Name its kind from its wording.', A, 0),
        setbox('B', 'Which Answer Fits This Question?', 'Two short texts, with three items after each. All three statements fit the text. Choose the one that answers the question asked.', B, 1),
        setbox('C', 'Name the Miss', 'Each item gives a short text or claim, a question, and one choice that misses. Choose the label that says how it misses. The labels are in the table on the Game Plan tab.', C, 2),
        setbox('D', 'One of Each Kind', 'Six quick questions, one for each kind. Read the question first.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    commute = fig_table('How Commuters in One City Get to Work (Percent of Commuters)', ['Year', 'Car', 'Bus', 'Bicycle', 'On foot'],
                        [['2015', 68, 18, 4, 10], ['2020', 61, 20, 9, 10], ['2025', 55, 21, 14, 10]])
    beans = fig_bar('Bean Seeds That Sprouted Within Two Weeks (Out of 100 Planted)', ['10&deg;C', '15&deg;C', '20&deg;C', '25&deg;C'],
                    [('Sprouted', [10, 40, 80, 80])], 'Seeds that sprouted', 100, 20, 'Soil temperature')
    parks = fig_line('Average Daily Visitors to Two City Parks', ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep'],
                     [('Riverside Park', [2, 2, 4, 8, 8, 4]), ('Hilltop Park', [6, 6, 6, 4, 2, 6])], 'Visitors (thousands)', 10, 2, 'Month')
    feeders = fig_table('Visits to Two Bird Feeders in One Week', ['Kind of bird', 'Peanut feeder', 'Millet feeder'],
                        [['Sparrow', 14, 42], ['Finch', 38, 9], ['Chickadee', 27, 6], ['Jay', 12, 2]])
    return [
        # 1
        rq(prose('The Lord Howe Island stick insect, named for the small Australian island where it lived, was thought to be extinct by 1920. Rats had come ashore from a ship that ran aground on the island in 1918, and within a few years no stick insects could be found. Then, in 2001, researchers climbed Ball\'s Pyramid, a steep spire of rock in the sea 23 kilometers away, and found 24 of the insects living under a single shrub. A species that had been given up for lost for about eighty years had survived after all.'),
           MAIN_Q, [
            ('Rats from a ship that ran aground in 1918 wiped out the stick insects on Lord Howe Island.', 'narrow', 'True of the second sentence. The text goes on to the discovery in 2001, which is its point.', 'Rats had come ashore from a ship that ran aground on the island in 1918'),
            ('An insect believed extinct for about eighty years was found alive on a rock in the sea.', OK, 'The first sentence says that the insect was thought extinct, and the last says that it had survived after all. The middle tells how it was found.', ['was thought to be extinct by 1920', 'had survived after all']),
            ('Researchers have returned the stick insect to Lord Howe Island now that the rats are gone.', 'notin', 'The text ends with the discovery on Ball\'s Pyramid. It says nothing about returning the insects or about the rats being gone.'),
            ('Ball\'s Pyramid is home to more kinds of insects than any other rock of its size.', 'notin', 'The text mentions one kind of insect on Ball\'s Pyramid and compares the rock with no other.'),
           ], MAIN, SCI, ['was thought to be extinct by 1920', 'had survived after all'], diff='easy'),
        # 2
        rq(prose('For centuries, Koreans wrote with Chinese characters, which were hard to learn, and most common people could not read. In the 1440s, King Sejong introduced a new alphabet, now called Hangul, with a small set of letters. The shapes of its basic consonants are based on the shapes that the mouth, tongue and throat take in making each sound, so the letters themselves are a guide to how they are spoken. Hangul is still the alphabet of Korea today.'),
           PURPOSE_Q, [
            ('To argue that Chinese characters are harder to learn than any other writing system', 'strong', 'The text says that the characters were hard to learn. It does not rank them against every other system, and it does not argue.'),
            ('To compare the alphabet of Korea with the alphabets used in Europe', 'notin', 'The text does not mention any European alphabet.'),
            ('To describe the reign of King Sejong and the changes he made to Korea\'s laws', 'notin', 'Sejong appears in one sentence, for one act: introducing the alphabet. The text says nothing about laws.'),
            ('To explain the origin and the design of the Korean alphabet', OK, 'The first two sentences tell why and when Hangul was introduced. The third tells how its letters were designed.', ['King Sejong introduced a new alphabet', 'The shapes of its basic consonants are based on']),
           ], PURP, HIS, ['King Sejong introduced a new alphabet', 'The shapes of its basic consonants are based on'], diff='medium'),
        # 3
        rq(prose('In northern Mozambique, Yao honey-hunters work with a wild bird, the greater honeyguide. The bird leads people to bees\' nests in trees. The people open the nest and take the honey, and the bird eats the wax that is left. To call a honeyguide, the hunters make a loud trill followed by a short grunt. The biologist Claire Spottiswoode hypothesized that honeyguides treat this particular call as a signal that a person is ready to follow them, and do not simply come to any human noise.'),
           SUPPORTS('Spottiswoode\'s hypothesis'), [
            ('Honeyguides led hunters far more often when the trill and grunt was played than when other human sounds were played.', OK, 'The hypothesis says that this call, and not just any human noise, tells the bird that a person is ready. A bird that leads more often after this call than after other human sounds is doing what the hypothesis predicts.', 'do not simply come to any human noise'),
            ('Honeyguides led hunters to bees\' nests more often in the morning than in the afternoon, whatever sound the hunters made.', 'off', 'This is about the time of day. It says nothing about whether the call matters.'),
            ('Honeyguides approached recordings of the trill and grunt and recordings of shouted words at about the same rate.', 'opp', 'If any human sound works as well as the call, the call is not a special signal. This would weaken the hypothesis.', 'do not simply come to any human noise'),
            ('Hunters who made the trill and grunt collected more honey from each nest than hunters in other regions did.', 'off', 'This is about how much honey the hunters took. The hypothesis is about what the call means to the bird.'),
           ], SUPPORT, SCI, 'do not simply come to any human noise', diff='medium'),
        # 4
        rq(prose('In 2016, a midsize city began building bike lanes that are separated from car traffic. A city planner claims that the lanes have changed how residents get to work: bicycling has grown, and it has grown mostly at the expense of driving. The city\'s surveys of commuters are consistent with her claim: from 2015 to 2025, ' + BLANK, fig=commute),
           COMPLETE('table'), [
            ('the share who bicycle rose from 4 percent to 14 percent, passing the share who travel on foot.', 'task', 'True to the table, and it covers the first part of the claim. It says nothing about driving.', 'it has grown mostly at the expense of driving'),
            ('the share who take the bus rose from 18 percent to 21 percent while the share on foot stayed at 10 percent.', 'off', 'True to the table, but the claim is about bicycling and driving. This choice is about the other two columns.'),
            ('the share who bicycle rose from 4 percent to 14 percent while the share who drive fell from 68 percent to 55 percent.', OK, 'Both numbers are true to the table, and together they cover both parts of the claim: bicycling up 10 points, driving down 13.', ['bicycling has grown', 'it has grown mostly at the expense of driving']),
            ('the share who bicycle rose from 4 percent to 9 percent while the share who drive rose from 55 percent to 61 percent.', 'row', 'The Car column reads 68, 61 and 55 from 2015 to 2025: the share who drive fell. This choice reads that column from the bottom up, and it stops the Bicycle column at 2020.'),
           ], TCLAIM, DATA, ['bicycling has grown', 'it has grown mostly at the expense of driving'], diff='medium'),
        # 5
        rq(prose('On September 1 and 2, 1859, a powerful solar storm reached Earth. Telegraph lines in Europe and North America failed, some operators received electric shocks, and a few found that they could send messages with their batteries disconnected, using only the current that the storm set up in the wires. In 1859, the telegraph was almost the only electrical network in use. Today, power grids, satellites and communication lines circle the planet. A solar storm of the same strength would therefore most likely ' + BLANK),
           LOGIC_Q, [
            ('do less harm than in 1859, since modern equipment is better built.', 'notin', 'The text says nothing about how well modern equipment is built. What it does say is that there is far more equipment for a storm to reach.'),
            ('disrupt far more systems than it did in 1859.', OK, 'The facts: the storm disrupted the one electrical network of 1859, and today there are many more such networks. The same storm would have much more to disrupt.', ['the telegraph was almost the only electrical network in use', 'Today, power grids, satellites and communication lines circle the planet']),
            ('cause about as much disruption as it did in 1859.', 'opp', 'The text sets the single network of 1859 against the many networks of today. With so much more to reach, a storm now would not stop at the disruption of 1859.', 'Today, power grids, satellites and communication lines circle the planet'),
            ('be easier to predict than the storm of 1859 was.', 'notin', 'The text says nothing about predicting solar storms, in 1859 or today.'),
           ], FOLLOW, SCI, ['the telegraph was almost the only electrical network in use', 'Today, power grids, satellites and communication lines circle the planet'], diff='easy'),
        # 6
        rq(prose('The Swedish artist Hilma af Klint painted her first abstract series in 1906, years before the painters usually credited with inventing abstract art made theirs. Few people knew of that work. <u>She showed these paintings only a handful of times, and she asked that they be kept from the public for at least twenty years after her death.</u> She died in 1944, leaving more than 1,200 paintings. Only decades later did museums and historians begin to give her work a place in the history of abstract art.'),
           FUNC_S, [
            ('It explains why few people knew of her abstract paintings.', OK, 'The sentence before it says <em>Few people knew of that work</em>. The underlined sentence gives the reason: she seldom showed the paintings and asked that they be kept back after her death.', ['Few people knew of that work', 'She showed these paintings only a handful of times']),
            ('It shows that her abstract works were made before 1906.', 'opp', 'The first sentence dates her first abstract series to 1906, not before it. The underlined sentence gives no dates for the paintings.', 'painted her first abstract series in 1906'),
            ('It describes the style of the paintings she made in 1906.', 'notin', 'The sentence is about who saw the paintings. It says nothing about how they look.'),
            ('It gives the reason that historians now credit her work.', 'part', 'The last sentence says that historians came to give her work a place. The underlined sentence explains the long delay before that, not the credit.', 'Only decades later did museums and historians begin to give her work a place'),
           ], FSEN, ART, ['Few people knew of that work', 'She showed these paintings only a handful of times'], diff='medium'),
        # 7
        rq(pair(
            'In 2014, the psychologists Pam Mueller and Daniel Oppenheimer reported that students who took lecture notes by hand answered conceptual questions better than students who typed their notes on laptops. The typists wrote more, but much of what they wrote copied the lecture word for word. <u>Writing by hand, the two argued, leads students to put ideas into their own words, and so they learn more.</u>',
            'In 2021, researchers at Tufts University repeated the experiment with more than 140 students. As before, the typed notes were longer and held more word-for-word copying. But on the quiz that followed, students who had written by hand and students who had typed scored about the same, on factual and conceptual questions alike.'),
           'Based on the texts, how would the researchers in Text 2 most likely respond to the underlined argument in Text 1?', [
            ('It is right that typists copy more of a lecture word for word, but that copying turns out to raise quiz scores.', 'half', 'The first part matches Text 2. The second does not: the two groups scored about the same, so the copying did not raise scores.', 'scored about the same'),
            ('It is right that students who write by hand learn more, but typed notes are not longer than handwritten ones.', 'opp', 'Both parts are reversed. Text 2 found the typed notes longer and found no difference in quiz scores.', 'the typed notes were longer'),
            ('It is mistaken about the notes, since typed and handwritten notes turned out to be much alike.', 'opp', 'Text 2 found the same difference in the notes that Text 1 reports: typed notes were longer and held more copying.', 'the typed notes were longer and held more word-for-word copying'),
            ('It is right about how the two kinds of notes differ, but that difference did not show up in quiz scores.', OK, 'Text 2 confirms the first half of the argument (<em>As before</em>, typed notes were longer and held more copying) and then turns with <em>But</em>: the two groups scored about the same.', ['leads students to put ideas into their own words, and so they learn more', 'As before, the typed notes were longer', 'scored about the same']),
           ], PARTIAL, SOC, ['leads students to put ideas into their own words, and so they learn more', 'As before, the typed notes were longer', 'scored about the same'], diff='hard'),
        # 8
        rq(poem([['Not like the brazen giant of Greek fame,', 'With conquering limbs astride from land to land;', 'Here at our sea-washed, sunset gates shall stand', 'A mighty woman with a torch, whose flame',
                  'Is the imprisoned lightning, and her name', 'Mother of Exiles. From her beacon-hand', 'Glows world-wide welcome; her mild eyes command', 'The air-bridged harbor that twin cities frame.',
                  '"Keep, ancient lands, your storied pomp!" cries she', 'With silent lips. "Give me your tired, your poor,', 'Your huddled masses yearning to be free,', 'The wretched refuse of your teeming shore.',
                  'Send these, the homeless, tempest-tost to me,', 'I lift my lamp beside the golden door!"']],
                intro='The following text is Emma Lazarus\'s 1883 poem "The New Colossus." It describes the Statue of Liberty, which was then being built for the harbor of New York. The "brazen giant" of the first line is a huge statue from ancient Greece.', src='lazarus'),
           MAIN_Q, [
            ('The speaker praises an ancient Greek statue as the model that the new statue copies.', 'opp', 'The poem opens with <em>Not like</em>. The new statue is set against the Greek one, not modeled on it.', 'Not like the brazen giant of Greek fame'),
            ('The speaker describes the harbor and the two cities that can be seen from the statue.', 'narrow', 'The harbor and the cities fill one line. The rest of the poem is about what the statue stands for.', 'The air-bridged harbor that twin cities frame'),
            ('The speaker presents the new statue as a figure of welcome and not a sign of conquest.', OK, 'The first lines set the statue against a giant with <em>conquering limbs</em>. The last lines give her words: she lifts her lamp for the tired, the poor and the homeless.', ['With conquering limbs astride from land to land', 'Glows world-wide welcome', 'I lift my lamp beside the golden door']),
            ('The speaker warns the ancient lands that their people will be turned away at the door.', 'opp', 'The statue asks the ancient lands to send their people to her, and she lifts her lamp to light the door for them.', 'Send these, the homeless, tempest-tost to me'),
           ], POEM, POE, ['With conquering limbs astride from land to land', 'Glows world-wide welcome', 'I lift my lamp beside the golden door'], diff='hard'),
        # 9
        rq(prose('A student planted 100 bean seeds at each of four soil temperatures and counted how many had sprouted after two weeks. She concluded that warmer soil helped the seeds sprout, but only up to a point: ' + BLANK, fig=beans),
           COMPLETE('graph'), [
            ('the count rose from 10 seeds at 10&deg;C to 80 at 20&deg;C and was no higher at 25&deg;C.', OK, 'True to the graph: the bars stand at 10, 40, 80 and 80. The rise shows that warmer soil helped, and the level bar at 25&deg;C shows the point where it stopped helping.', ['warmer soil helped the seeds sprout', 'but only up to a point']),
            ('the count rose from 10 seeds at 10&deg;C to 40 at 15&deg;C and rose again to 80 at 20&deg;C.', 'task', 'True to the graph, and it shows that warmer soil helped. It stops before the bar that shows the limit.', 'but only up to a point'),
            ('the count rose from 10 seeds at 10&deg;C to 40 at 20&deg;C and rose again to 80 at 25&deg;C.', 'row', 'The bar for 20&deg;C stands at 80, not 40, and the bar for 25&deg;C is no taller. This choice reads each number one bar too far to the right.'),
            ('the count at 25&deg;C was eight times the count at 10&deg;C.', 'task', 'True to the graph: 80 against 10. It shows that warmer soil helped but not that the help ran out.', 'but only up to a point'),
           ], GCLAIM, DATA, ['warmer soil helped the seeds sprout', 'but only up to a point'], diff='medium'),
        # 10
        rq(prose('In a 2006 experiment, the psychologists Henry Roediger and Jeffrey Karpicke had college students read a short passage. Some students then read it again, and others instead wrote down everything they could remember of it. On a test given five minutes later, the students who had reread the passage recalled more. On tests given two days and one week later, the students who had practiced recalling it did better. These results suggest that ' + BLANK),
           LOGIC_Q, [
            ('rereading helps memory more than practicing recall over days, though not within minutes.', 'opp', 'This has the two methods the other way around. Rereading won at five minutes, and practicing recall won at two days and one week.', 'On tests given two days and one week later, the students who had practiced recalling it did better'),
            ('students forget most of a passage within a week, whichever way they study it.', 'notin', 'The text compares the two groups. It does not say how much either group forgot.'),
            ('practicing recall helps memory more than rereading on every test, soon or late.', 'strong', 'On the test five minutes later, the students who reread did better. <em>Every test</em> ignores that result.'),
            ('practicing recall helps memory more than rereading over days, though not within minutes.', OK, 'Two results, two halves of the answer: rereading did better at five minutes, and practicing recall did better at two days and at one week.', ['the students who had reread the passage recalled more', 'the students who had practiced recalling it did better']),
           ], RESULTS, SOC, ['the students who had reread the passage recalled more', 'the students who had practiced recalling it did better'], diff='medium'),
        # 11
        rq(prose('Mistress Mary felt a little awkward as she went out of the room. Yorkshire people seemed strange, and Martha was always rather a puzzle to her. At first she had disliked her very much, but now she did not. The skipping-rope was a wonderful thing. She counted and skipped, and skipped and counted, until her cheeks were quite red, and she was more interested than she had ever been since she was born.',
                 intro='The following text is from Frances Hodgson Burnett\'s 1911 novel <em>The Secret Garden</em>. Mary, a lonely girl who has come to live in a house in Yorkshire, has just been given a skipping rope by Martha, a young servant.', src='burnett'),
           PURPOSE_Q, [
            ('To explain why Mary disliked the people of Yorkshire when she first arrived', 'words', 'The text says that Mary had disliked Martha at first. It gives no reason for the dislike, and it says that the dislike is over.', 'At first she had disliked her very much, but now she did not'),
            ('To show Mary beginning to take pleasure in something new', OK, 'The text moves from Mary feeling awkward to Mary skipping until her cheeks are red, <em>more interested than she had ever been</em>. It shows a change coming over her.', ['The skipping-rope was a wonderful thing', 'she was more interested than she had ever been since she was born']),
            ('To describe the rules of a game that Martha has taught Mary to play', 'notin', 'Mary counts and skips, but the text gives no rules and does not say that Martha taught her a game.'),
            ('To suggest that Mary is too awkward to learn how to use the skipping rope', 'opp', 'Mary feels awkward on leaving the room, and then she skips and counts until her cheeks are red. She learns quickly.', 'She counted and skipped, and skipped and counted'),
           ], PLIT, FIC, ['The skipping-rope was a wonderful thing', 'she was more interested than she had ever been since she was born'], diff='medium'),
        # 12
        rq(prose('Shown a spiky shape and a rounded shape and asked which one is called "kiki" and which "bouba," most people give the same answer. In one well-known report, about 95 percent matched "kiki" to the spiky shape. One proposed explanation points to the alphabet: the letter K is made of straight lines and sharp angles, and the letter B has curves. On this view, people learn the match from the shapes of the letters used to spell the two words.'),
           WEAKENS('the explanation'), [
            ('People who are shown the two words in print make the match faster than people who only hear the words spoken.', 'opp', 'If seeing the letters speeds up the match, the letters seem to matter. This supports the explanation.', 'people learn the match from the shapes of the letters'),
            ('People asked to draw a shape for a made-up word tend to draw the same few shapes again and again.', 'off', 'This is about drawing shapes for other words. It does not bear on where the match between these two words and shapes comes from.'),
            ('Adults who speak a language that has no written form match "kiki" to the spiky shape about as often as readers of English do.', OK, 'The explanation says that people learn the match from the shapes of letters. People who have never used letters could not have learned it that way, so if they make the same match, the explanation is in trouble.', 'people learn the match from the shapes of the letters'),
            ('Children who have learned to read match the words to the shapes more often than children who have not.', 'opp', 'If learning letters makes the match more common, letters seem to matter. This supports the explanation.', 'people learn the match from the shapes of the letters'),
           ], WEAKEN, SOC, 'people learn the match from the shapes of the letters', diff='hard'),
        # 13
        rq(prose('According to a popular story, engineers began calling a fault in a machine a "bug" in 1947, when operators of a computer at Harvard found a moth stuck in one of its parts. The moth is real: the operators taped it into their logbook beside the words "First actual case of bug being found." But that note makes sense only if "bug" already meant a fault. Thomas Edison had used the word that way in a letter in 1878. The moth did not give engineers the word. It gave them a joke.'),
           MAIN_Q, [
            ('The moth of 1947 did not create the word "bug" for a fault, since the word was already in use.', OK, 'The text opens with the popular story and turns at <em>But</em>. The last sentences give the point: the word was older than the moth.', ['But that note makes sense only if "bug" already meant a fault', 'The moth did not give engineers the word']),
            ('Engineers first called a fault a "bug" after a moth was found inside a computer at Harvard in 1947.', 'opp', 'This is the popular story. The text reports it and then shows that the word was in use long before.', 'Thomas Edison had used the word that way in a letter in 1878'),
            ('Thomas Edison wrote a letter in 1878 in which he used the word "bug" to mean a fault.', 'narrow', 'True, but the letter is one piece of evidence for the point. The point is about where the word did not come from.', 'Thomas Edison had used the word that way in a letter in 1878'),
            ('The story of the moth in the logbook was invented long after 1947 and has no basis in fact.', 'opp', 'The text says that the moth is real and that the operators taped it into the logbook. What the text corrects is the claim about the word.', 'The moth is real'),
           ], TURN, HIS, ['But that note makes sense only if "bug" already meant a fault', 'The moth did not give engineers the word'], diff='medium'),
        # 14
        rq(prose('A city\'s parks department counted the average number of daily visitors to two parks from April through September. Riverside Park has a swimming area, and Hilltop Park has little shade. The department concluded that July and August, the hottest months of the year, affected the two parks in opposite ways.', fig=parks),
           DESCRIBE('graph', 'the department\'s conclusion'), [
            ('From April to June, Hilltop Park drew more daily visitors than Riverside Park did.', 'off', 'True to the graph, but these are the months before the heat. The conclusion is about July and August.'),
            ('From June to August, visits rose at Riverside Park and fell at Hilltop Park.', OK, 'True to the graph: Riverside goes from 4 thousand in June to 8 thousand in July and August, and Hilltop goes from 6 thousand to 4 and then 2. One park up and one park down is what <em>opposite ways</em> means.', 'affected the two parks in opposite ways'),
            ('From June to August, visits rose at both parks, though faster at Riverside Park.', 'row', 'The line for Hilltop Park falls from June to August. Only the line for Riverside Park rises.'),
            ('In September, Riverside Park drew fewer daily visitors than it had drawn in July.', 'task', 'True to the graph, but it is about one park. The conclusion compares the two.', 'affected the two parks in opposite ways'),
           ], GTREND, DATA, 'affected the two parks in opposite ways', diff='medium'),
        # 15
        rq(prose('An elevated highway once ran through the center of Seoul, South Korea, above a buried stream called the Cheonggyecheon. In 2003, the city began tearing the highway down to uncover the stream, and one might have expected the cars that had used it to crowd the streets nearby. Yet after the stream reopened in 2005, the number of vehicles entering downtown Seoul fell by about 2 percent, while the use of buses and the subway rose. The change suggests that some of the people who had driven downtown ' + BLANK),
           LOGIC_Q, [
            ('moved their trips to the streets beside the restored stream.', 'opp', 'That is what one might have expected. <em>Yet</em> turns the text: fewer vehicles entered downtown, not the same number on different streets.', 'the number of vehicles entering downtown Seoul fell by about 2 percent'),
            ('stopped traveling to downtown Seoul for any reason.', 'strong', 'Fewer vehicles entered downtown, but more people rode buses and the subway. The text supports fewer car trips, not fewer trips of every kind.'),
            ('chose to drive downtown at less crowded times of the day.', 'notin', 'The text counts the vehicles that entered downtown. It says nothing about the time of day they entered.'),
            ('began taking the bus or the subway instead of driving.', OK, 'After the turn, two facts: fewer vehicles came downtown, and more people used buses and the subway. Together they point to drivers who changed how they traveled.', ['the number of vehicles entering downtown Seoul fell by about 2 percent', 'the use of buses and the subway rose']),
           ], AFTER, SOC, ['the number of vehicles entering downtown Seoul fell by about 2 percent', 'the use of buses and the subway rose'], diff='medium'),
        # 16
        rq(prose('In 1856, William Perkin, an eighteen-year-old chemistry student in London, set out to make quinine, a costly medicine for malaria, from a chemical found in coal tar. His attempts failed, and one of them left him with a dark residue. When Perkin treated the residue with alcohol, however, it gave a solution of intense purple that dyed silk and did not fade in washing or in light. He patented the dye that year and, with money from his father, built a factory to make it. The failed medicine had become one of the first synthetic dyes ever sold.'),
           STRUCT_Q, [
            ('It describes a costly medicine for malaria, then explains how a student found a cheaper way to make it.', 'opp', 'Perkin did not find a way to make quinine. The second sentence says that his attempts failed.', 'His attempts failed'),
            ('It presents a claim about who invented synthetic dye, then offers evidence against that claim.', 'notin', 'The text tells what Perkin did. It does not raise or dispute any claim about who came first.'),
            ('It recounts an experiment that failed at its goal, then describes the discovery and the business that came out of it.', OK, 'The first two sentences give the goal and the failure. <em>However</em> turns to the purple solution, and the rest follows the dye to a patent and a factory.', ['His attempts failed', 'however, it gave a solution of intense purple', 'built a factory to make it']),
            ('It explains how purple dye was made before 1856, then compares that method with a newer one.', 'notin', 'The text does not say how purple dye was made before Perkin, so it has no older method to compare with.'),
           ], MOVES, SCI, ['His attempts failed', 'however, it gave a solution of intense purple', 'built a factory to make it'], diff='medium'),
        # 17
        rq(prose('<em>Pride and Prejudice</em> is an 1813 novel by Jane Austen. Its main character, Elizabeth Bennet, is a young woman of modest means who often finds herself among people richer and grander than she is. In the novel, Austen shows that Elizabeth does not shrink when others try to overawe her: pressure of that kind makes her bolder.'),
           ILLUS('<em>Pride and Prejudice</em>'), [
            (qt('austen', 'There are few people whom I really love, and still fewer of whom I think well.'), 'off', 'Here Elizabeth says how few people she admires. The line shows her judgment of others, not how she answers pressure.'),
            (qt('austen', 'My courage always rises at every attempt to intimidate me.'), OK, '<em>Every attempt to intimidate me</em> is the pressure, and <em>my courage always rises</em> is the boldness that the claim describes.', 'pressure of that kind makes her bolder'),
            (qt('austen', 'I hope I never ridicule what is wise and good.'), 'off', 'Here Elizabeth says what she will not laugh at. The line is about her sense of humor.'),
            (qt('austen', 'Till this moment I never knew myself.'), 'off', 'Here Elizabeth sees that she has misjudged herself. The line shows her judging her own mistakes, not standing up to anyone.'),
           ], QUO, FIC, 'pressure of that kind makes her bolder', diff='medium'),
        # 18
        rq(prose('He began to think it was conscious of him, as his loom was, and he would on no account have exchanged those coins, which had become his familiars, for other coins with unknown faces. He handled them, he counted them, till their form and colour were like the satisfaction of a thirst to him; but it was only in the night, when his work was done, that he drew them out to enjoy their companionship. He had taken up some bricks in his floor underneath his loom, and here he had made a hole in which he set the iron pot that contained his guineas and silver coins, covering the bricks with sand whenever he replaced them.',
                 intro='The following text is from George Eliot\'s 1861 novel <em>Silas Marner</em>. Marner, a weaver who lives alone, has been saving the money he earns. In the first sentence, "it" is the money.', src='eliot'),
           'Based on the text, what is true about Marner?', [
            ('He thinks of his coins as companions and not only as money.', OK, 'The coins have <em>become his familiars</em>, and he takes them out at night <em>to enjoy their companionship</em>.', ['which had become his familiars', 'to enjoy their companionship']),
            ('He counts his coins by day so that he can stop working at night.', 'opp', 'He brings the coins out only in the night, when his work is done.', 'it was only in the night, when his work was done'),
            ('He keeps his coins in an iron pot on a shelf above his loom.', 'half', 'The iron pot is right. The place is not: the pot sits in a hole under the floor, underneath the loom.', 'in his floor underneath his loom'),
            ('He plans to exchange his old coins for new ones with brighter faces.', 'opp', 'He would on no account have exchanged those coins for others.', 'he would on no account have exchanged those coins'),
           ], CHAR, FIC, ['which had become his familiars', 'to enjoy their companionship'], diff='hard'),
        # 19
        rq(prose('A student kept two bird feeders in the same yard for a week and counted each visit. One feeder held peanuts, and the other held millet, a small round seed. She reported that one kind of bird preferred a different feeder from the other three: ' + BLANK, fig=feeders),
           COMPLETE('table'), [
            ('finches visited the peanut feeder 38 times, more often than any other kind of bird visited it.', 'off', 'True to the table, but it shows which bird used the peanut feeder most. It does not show a bird with a different preference.'),
            ('jays visited the two feeders only 14 times in all, fewer visits than any other kind of bird made.', 'off', 'True to the table: 12 and 2. But the statement is about which feeder a bird preferred, not how often it came.'),
            ('sparrows visited the peanut feeder three times as often as the millet feeder, while the other three birds favored millet seed.', 'row', 'This switches the two columns. Sparrows made 14 visits to the peanut feeder and 42 to the millet feeder, and the other three birds made more visits to the peanut feeder.'),
            ('sparrows visited the millet feeder three times as often as the peanut feeder, while the other three birds favored peanuts.', OK, 'True to the table: 42 is three times 14, and finches, chickadees and jays each made more visits to the peanut feeder. That is one bird preferring a different feeder from the other three.', 'one kind of bird preferred a different feeder from the other three'),
           ], TCOMP, DATA, 'one kind of bird preferred a different feeder from the other three', diff='medium'),
        # 20
        rq(prose('A survey of 2,000 adults found that those who own a dog walk about 20 minutes more each day, on average, than those who do not. A pet-supply company cited the survey in an advertisement that said, "Get a dog and you will walk more." The survey does not show that. It did not follow anyone before and after getting a dog, so its finding is also what one would see if ' + BLANK),
           LOGIC_Q, [
            ('owning a dog causes most adults to add twenty minutes to their daily walks.', 'cause', 'This is the advertisement\'s reading, and the text has just said that the survey does not show it. The blank asks for a different way to get the same finding.'),
            ('dog owners in the survey walked less each day than adults without dogs did.', 'opp', 'The survey found that dog owners walk more, not less.', 'those who own a dog walk about 20 minutes more each day'),
            ('people who already walk a great deal are the ones who get dogs.', OK, 'If people who like to walk are the ones who choose dogs, then dog owners would walk more even if the dog changed nothing. The survey cannot tell the two apart, because it did not follow anyone before and after.', ['The survey does not show that', 'It did not follow anyone before and after getting a dog']),
            ('adults who own dogs walk more each day than adults who own cats or birds do.', 'notin', 'The survey compared dog owners with everyone else. Cats and birds are not in the text.'),
           ], LINK, SOC, ['The survey does not show that', 'It did not follow anyone before and after getting a dog'], diff='hard'),
        # 21
        rq(prose('The sculptor El Anatsui, who was born in Ghana and has worked for most of his career in Nigeria, makes large wall hangings out of thousands of metal caps from liquor bottles. He and his assistants flatten the caps and link them with copper wire. <u>Although metal is stiff</u>, the finished sheets bend and fold like cloth. Because they can be folded and draped in many ways, a work looks a little different each time it is installed.'),
           FUNC_P, [
            ('It names a quality of the metal that makes the sheets\' behavior surprising.', OK, '<em>Although</em> sets up a contrast. Stiff metal is not expected to bend and fold like cloth, so naming the stiffness first makes the second half of the sentence stand out.', ['Although metal is stiff', 'the finished sheets bend and fold like cloth']),
            ('It explains why Anatsui chose bottle caps over other materials.', 'notin', 'The text does not say why he chose bottle caps.'),
            ('It describes a problem with the material that his assistants have been unable to solve.', 'opp', 'The same sentence says that the finished sheets bend and fold like cloth. The stiffness is not a problem left unsolved.', 'the finished sheets bend and fold like cloth'),
            ('It gives the reason that a work looks a little different each time it is installed.', 'part', 'That reason is in the last sentence: the sheets can be folded and draped in many ways. Stiffness would work against that.', 'Because they can be folded and draped in many ways'),
           ], FPHR, ART, ['Although metal is stiff', 'the finished sheets bend and fold like cloth'], diff='medium'),
        # 22
        rq(pair(
            'In the 1920s, the geologist J Harlen Bretz studied the scablands of eastern Washington, a region of bare rock cut by deep, dry channels. He argued that only floods of enormous size, lasting a short time, could have carved them. <u>But Bretz had no explanation for where so much water could have come from</u>, and most geologists of his day rejected the idea.',
            'The geologist Joseph Pardee had found signs of a vast lake that formed in western Montana during the last ice age, held back by a wall of glacial ice. In 1925 he suggested to Bretz that such a lake, draining suddenly, could supply the floods. Evidence gathered over the next thirty years pointed to this lake, now called Lake Missoula, as the source: when its ice dam broke, its water rushed west across Washington.'),
           'Based on the texts, how would Pardee (Text 2) most likely respond to the underlined point in Text 1?', [
            ('By agreeing that the floods lacked a source and that slow erosion carved the channels.', 'half', 'Pardee did not leave the floods without a source. He proposed one, and nothing in Text 2 mentions slow erosion.', 'could supply the floods'),
            ('By proposing a source for the water: a vast ice-age lake in Montana that drained suddenly.', OK, 'The underlined point is that Bretz could not say where the water came from. Pardee supplied the answer: a vast lake behind an ice dam, draining suddenly.', ['Bretz had no explanation for where so much water could have come from', 'such a lake, draining suddenly, could supply the floods']),
            ('By arguing that the channels were carved by glacial ice and not by moving water.', 'words', 'Glacial ice is in Text 2, but as the dam that held the lake back. Pardee\'s account still has water carving the channels.', 'held back by a wall of glacial ice'),
            ('By pointing out that the lake in Montana was too small to supply floods of that size.', 'opp', 'Pardee suggested that the lake could supply the floods, and Text 2 calls the lake vast.', 'could supply the floods'),
           ], RESPOND, SCI, ['Bretz had no explanation for where so much water could have come from', 'such a lake, draining suddenly, could supply the floods'], diff='medium'),
    ]


def clock(secs):
    return '%d:%02d' % (secs // 60, secs % 60)


def tab_practice(Q):
    n = len(Q)
    qs = ''.join(rpractice(i + 1, q) for i, q in enumerate(Q))
    bar = ('<div class="timer-bar"><span class="timer-val" id="timerVal">%s</span>'
           '<button class="btn btn-green" id="timerBtn" onclick="toggleTimer()">Start timer</button>'
           '<button class="btn btn-ghost" onclick="resetTimer()">Reset</button><span class="tp-sep"></span><span class="tp-label">Tools</span>'
           '<button class="tool-btn" data-tool="highlight" onclick="setTool(&quot;highlight&quot;, this)"><span class="tool-ico">&#9998;</span> Highlight</button>'
           '<button class="tool-btn" data-tool="cross" onclick="setTool(&quot;cross&quot;, this)"><span class="tool-ico">&#10005;</span> Cross out</button>'
           '<button class="tool-btn tp-clear" onclick="clearMarks()">Clear marks</button>'
           '<span class="progress" id="progress">0 of %d answered</span>'
           '<div class="tool-hint">No tool selected. Pick <strong>Highlight</strong>, then select text in a passage or choice. Pick <strong>Cross out</strong>, then click a choice to eliminate it or click a word to strike it.</div></div>' % (clock(TIME), n))
    return ''.join([
        sec(1, 'Practice Section: %d Questions' % n),
        card(p('<strong>How to use this.</strong> On the test, questions of one kind tend to come together. Here the six kinds are mixed, in no set order, so each question asks you to name its kind before you answer it. Read the question first and name its kind. Use the method for that kind, and decide on your own answer before you read the choices. Use <strong>Highlight</strong> to mark the key words in the question, and <strong>Cross out</strong> to remove choices as you rule them out. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by kind of question, and the reason for each choice appear on the My Answers tab and under each question.')
             + p('The timer is optional, and it starts only when you press <em>Start timer</em>. On the SAT, the Reading and Writing section gives you 64 minutes for 54 questions, a little over a minute each. These questions are all reading questions, which take longer than most, so %d minutes for these %d is a reasonable target once naming the question feels comfortable.' % (TIME // 60, n), 'margin-bottom:0;')),
        bar, '<div class="qgrid rgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    review = ''.join('<li><strong>%s:</strong> %s</li>' % (a, ext(*SHEET[a])) for a in SKILL_ORDER)
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by kind of question, a count of how your choices missed, and the full answer key will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By kind of question</h3><div id="skillRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 6px;">Each row has only a few questions, so read a low row as a pointer to what to review, not as a score. Each kind has its own sheet:</p>'
        '<ul style="font-size:13.5px;margin:0 0 0 20px;">%s</ul>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By type of text</h3><div id="placeRows"></div></div>' % (h3, review, h3),
        '<div class="card" style="border-left-color: var(--copper);"><h3 style="%scolor:var(--brown-dark);margin-bottom:6px;">How your choices missed</h3>'
        '<p style="font-size:13.5px;">On this sheet, each choice that misses carries a label. These are the labels on the choices you picked. If one label keeps coming up, that is the check to make before you choose. The table on the <strong>Game Plan</strong> tab says what each label means.</p>'
        '<div id="missRows"></div></div>' % h3,
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Now that you have submitted, the reason for each choice is also shown under each question on the Practice Section tab.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Kind</th><th>Text</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
        '<div style="text-align:center;margin-top:16px;"><button class="btn btn-ghost" onclick="resetAll()">Reset &amp; try again</button></div></div></div>' % h3,
    ])


# ====================================================================== STRATEGY TIPS
def tab_tips():
    num = [0]

    def tip(title, body):
        num[0] += 1
        return '<div class="tip"><h4><span class="tip-num">%d</span>%s</h4><p>%s</p></div>' % (num[0], ty(title), ty(body))
    return ''.join([
        sec(1, 'Strategy Tips: The Whole Series in One Page'),
        tech('Start With the Question',
             tip('Read the question before the text', 'A few key words name the kind of question: <em>main idea</em>, <em>main purpose</em>, <em>function</em>, <em>if true</em>, <em>data from the table</em>, <em>logically completes</em>, <em>Text 2</em>.')
             + tip('Know what the answer will look like', 'A purpose answer usually starts with <em>To</em>. A function answer usually starts with <em>It</em>. An evidence answer is a finding that is not in the text. A data answer has numbers or a comparison in it.')
             + tip('Decide before you read the choices', 'Say the main idea, the claim, or the end of the sentence in your own words first. Then look for it among the choices.'), 0),
        tech('One Line for Each Kind',
             tip('Main idea and details', 'For a main idea, read the first and last sentences. For a detail, find the sentence that answers the question.')
             + tip('Structure and purpose', 'Say what the text or the underlined part does, starting with a verb. Test the first words of each choice against your verb.')
             + tip('Textual evidence', 'Say the claim. A choice that supports it makes it more likely, and a choice that weakens it makes it less likely. Many choices do neither.')
             + tip('Tables and graphs', 'Read the labels, then the claim. Check each choice twice: true to the data, and fits every part of the claim.')
             + tip('Inferences', 'List the facts and finish the sentence yourself. Keep the choice that the facts make certain.')
             + tip('Two texts', 'Say what Text 1 claims, then what Text 2 claims, then name the link: agrees, disagrees, or agrees in part.'), 1),
        tech('After You Choose',
             tip('Reread the question', 'Check that your choice answers the question that was asked. A true statement about the text can still answer a different question.')
             + tip('Check every part', 'When a choice has two parts, test each part against the text or the data. Both have to hold.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common mistakes on a mixed set of reading questions. Review them so you know what to check when two choices both look possible.', 'font-size:14px;color:var(--text-medium);')
             + tells([('Common mistake 1: answering a different question', 'A choice gives the main idea when the question asked for the purpose, or a detail when it asked what a sentence does. <strong>Check:</strong> which key words are in the question?'),
                      ('Common mistake 2: mixing up support and weaken', 'On a weaken question, a choice that supports the claim sounds right because it fits the text. <strong>Check:</strong> does this make the claim more likely or less likely?'),
                      ('Common mistake 3: stopping at a true statement', 'On a data question, a choice can be true to the table and still not fit the claim. <strong>Check:</strong> does it cover every part of the claim?'),
                      ('Common mistake 4: choosing more than the text gives', 'On an inference question, a choice that could be true is easy to pick. <strong>Check:</strong> do the facts in the text make this certain?')])),
        idea('<strong>One habit to keep.</strong> Before you read a text, finish this sentence in your head: <em>This question asks for ___, so I will start with ___.</em>'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    maze = fig_table('Average Time for Mice to Finish a Maze (Seconds)', ['Day', 'Quiet room', 'Noisy room'], [['Day 1', 90, 92], ['Day 3', 55, 80], ['Day 5', 30, 71]])
    return [
        rq(prose('Each autumn, a Clark\'s nutcracker gathers pine seeds and buries them a few at a time across the mountainside, as many as 98,000 seeds in one season. Months later, the bird digs them up again, even from under deep snow. It does not recover every seed, and some of those left in the ground sprout. The whitebark pine depends on this bird more than on any other animal to spread its seeds. The nutcracker\'s habit of storing food thus feeds the bird and plants the forest as well.'),
           MAIN_Q, [
            ('A Clark\'s nutcracker can find the seeds it buried months earlier, even under deep snow.', 'narrow', 'True of the second sentence. The text goes on to what happens to the seeds the bird does not find.', 'even from under deep snow'),
            ('Whitebark pines are disappearing because nutcrackers eat most of their seeds.', 'opp', 'The text says the reverse: the pine depends on the bird to spread its seeds, and the bird\'s habit plants the forest.', 'plants the forest as well'),
            ('By storing seeds, the nutcracker feeds itself and also spreads the trees it feeds on.', OK, 'The last sentence states the point, and it draws on the whole text: the bird buries seeds, eats many of them later, and leaves some to sprout.', 'feeds the bird and plants the forest as well'),
            ('Birds that bury their food remember places better than birds that do not.', 'broad', 'The text describes one kind of bird. It compares the nutcracker with no other bird.'),
           ], MAIN, SCI, 'feeds the bird and plants the forest as well', diff='easy'),
        rq(prose('Around 1970, the Chinese scientist Tu Youyou was searching old medical texts for a treatment for malaria. The texts recommended a plant called sweet wormwood for fevers, but her team\'s first extracts of the plant did not work reliably. <u>Tu suspected that boiling the plant, as her team had been doing, was destroying the ingredient that fought the disease.</u> She switched to a solvent that boils at a lower temperature. The new extract cured malaria in every mouse and monkey tested, and in 2015 Tu received a Nobel Prize.'),
           FUNC_S, [
            ('It presents the idea that led Tu to change her method.', OK, 'The sentence gives Tu\'s suspicion about boiling. The next sentence gives what she did about it: she switched to a solvent that boils at a lower temperature.', ['Tu suspected that boiling the plant', 'She switched to a solvent that boils at a lower temperature']),
            ('It states the result that earned Tu a Nobel Prize.', 'part', 'The result is in the last sentence: the new extract cured every animal tested. The underlined sentence comes before any result.', 'The new extract cured malaria in every mouse and monkey tested'),
            ('It explains why old medical texts recommended the plant.', 'notin', 'The text says that old texts recommended the plant for fevers. It does not say why, and the underlined sentence is about Tu\'s own method.'),
            ('It shows that the plant had no effect on the disease.', 'opp', 'The plant did work once the method changed: the new extract cured malaria in the animals tested.', 'The new extract cured malaria in every mouse and monkey tested'),
           ], FSEN, SCI, ['Tu suspected that boiling the plant', 'She switched to a solvent that boils at a lower temperature'], diff='medium'),
        rq(prose('A vampire bat that goes about three nights without a meal of blood will starve. In many roosts, a bat that has fed well will bring up part of its meal for a hungry roostmate. The biologists Gerald Carter and Gerald Wilkinson hypothesized that this sharing is mostly a matter of returning favors: a bat gives food mainly to bats that have fed it before, whether or not they are its relatives.'),
           SUPPORTS('Carter and Wilkinson\'s hypothesis'), [
            ('Bats shared food far more often with their close relatives than with unrelated bats that had fed them before.', 'opp', 'The hypothesis says that past favors matter more than kinship. This finding puts kinship first, so it would weaken the hypothesis.', 'whether or not they are its relatives'),
            ('Bats that had gone without food the longest received the largest meals from the other bats in the roost.', 'off', 'This is about how hungry the receiving bat was. It says nothing about whether that bat had given food before.'),
            ('Bats shared food more often in large roosts than in small ones.', 'off', 'This is about the size of the roost. It does not bear on why a bat feeds one roostmate and not another.'),
            ('The food a bat had received from a roostmate predicted what it gave back far better than kinship did.', OK, 'The hypothesis has two parts: bats feed those that fed them, and kinship matters less. This finding matches both.', ['a bat gives food mainly to bats that have fed it before', 'whether or not they are its relatives']),
           ], SUPPORT, SCI, ['a bat gives food mainly to bats that have fed it before', 'whether or not they are its relatives'], diff='medium'),
        rq(prose('Researchers timed two groups of mice as each group learned the same maze over five days. One group ran the maze in a quiet room, and the other ran it in a room with loud, steady noise. The researchers concluded that the noise slowed the learning of the mice and not simply their running, pointing out that ' + BLANK, fig=maze),
           COMPLETE('table'), [
            ('the quiet group finished the maze in 30 seconds on day 5, down from 90 seconds on day 1.', 'task', 'True to the table, but it is about one group. The conclusion compares the two.', 'the noise slowed the learning of the mice and not simply their running'),
            ('the two groups took about the same time on day 1, but by day 5 the quiet group was more than twice as fast.', OK, 'True to the table: 90 and 92 seconds on day 1, then 30 and 71 on day 5. If noise only slowed running, the noisy group would be slower from the start. The gap opens as the days go by, which points to learning.', 'the noise slowed the learning of the mice and not simply their running'),
            ('the noisy group took longer on day 5 than on day 1, while the quiet group took less time each day.', 'row', 'The Noisy room column reads 92, 80 and 71. The noisy group got faster too, only more slowly.'),
            ('both groups finished the maze in less time on day 5 than they had on day 3.', 'off', 'True to the table, but it says what the two groups have in common. The conclusion is about how they differ.'),
           ], TCLAIM, DATA, 'the noise slowed the learning of the mice and not simply their running', diff='hard'),
        rq(prose('In a 1999 experiment, the psychologists Daniel Simons and Christopher Chabris showed people a video of two teams passing basketballs and asked them to count the passes made by one team. Partway through, a person in a gorilla suit walked into the middle of the players, faced the camera, thumped its chest and walked off. The gorilla was on screen for nine seconds. Afterward, half of the viewers said that they had not seen it. This result suggests that ' + BLANK),
           LOGIC_Q, [
            ('people can fail to see something in plain view when their attention is on a task.', OK, 'The facts: the gorilla was in plain view for nine seconds, the viewers were busy counting, and half of them missed it. <em>Can fail</em> fits a result in which half missed it and half did not.', ['asked them to count the passes made by one team', 'half of the viewers said that they had not seen it']),
            ('people often miscount moving objects when a video shows two teams at once.', 'notin', 'The text does not report how well anyone counted.'),
            ('viewers who notice an unexpected event can lose count of what they were asked to track.', 'notin', 'The text does not report anyone\'s count, so it cannot say what noticing the gorilla did to the counting.'),
            ('no one notices an unexpected event while paying close attention to something else.', 'strong', 'Half of the viewers did notice the gorilla. <em>No one</em> goes further than the result.'),
           ], MILD, SOC, ['asked them to count the passes made by one team', 'half of the viewers said that they had not seen it'], diff='medium'),
        rq(pair(
            'In the 1960s, a Tanzanian schoolboy named Erasto Mpemba was making ice cream in class when he noticed something odd: a hot mixture that he put in the freezer froze before a classmate\'s cooler one. He later ran tests on water with the physicist Denis Osborne, and in 1969 the two reported the same result. <u>Under some conditions, they claimed, hot water freezes sooner than cold water.</u>',
            'In 2016, the researchers Henry Burridge and Paul Linden cooled samples of hot and cold water under carefully controlled conditions and reviewed earlier studies as well. They found no evidence that the hot samples reached the freezing point first. They also showed that placing a thermometer one centimeter higher or lower in a sample could change the reading enough to make it appear that the hot water had cooled faster.'),
           'Based on the texts, how would Burridge and Linden (Text 2) most likely respond to the underlined claim in Text 1?', [
            ('It is confirmed by their own samples of hot water, which froze first.', 'opp', 'Their samples showed no such thing. They found no evidence that the hot samples reached the freezing point first.', 'They found no evidence that the hot samples reached the freezing point first'),
            ('It may reflect where the temperature was measured more than how the water behaved.', OK, 'Text 2 reports no evidence for the claim and offers a reason that earlier tests might have seemed to show it: a thermometer one centimeter off can make hot water appear to cool faster.', ['hot water freezes sooner than cold water', 'placing a thermometer one centimeter higher or lower']),
            ('It may hold for ice cream mixtures, but it has not yet been tested on samples of plain water.', 'half', 'Text 2 says nothing about ice cream, and the claim has been tested on water: by Mpemba and Osborne in Text 1 and by Burridge and Linden in Text 2.', 'cooled samples of hot and cold water'),
            ('It is probably correct, although the difference is too small for an ordinary thermometer to detect.', 'opp', 'Burridge and Linden found no evidence for the claim, so they would not call it correct.', 'They found no evidence that the hot samples reached the freezing point first'),
           ], RESPOND, SCI, ['hot water freezes sooner than cold water', 'placing a thermometer one centimeter higher or lower'], diff='medium'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Six questions, one of each kind. Each one takes your first answer, then shows the reason. Read the question first.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time you start a reading question. Make it an if-then. (Shape: "If the question says ___, I start with ___.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('This sheet ends the reading series. To review one kind of question, go back to its sheet:', 'font-size:14px;')
             + '<ul style="font-size:14px;margin:0 0 12px 20px;">%s</ul>' % ''.join('<li>%s</li>' % ext(*SHEET[a]) for a in SKILL_ORDER)
             + p('For more mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'name': tab_name(), 'same': tab_same(), 'methods': tab_methods(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': AREA_OF[q['skill']], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
