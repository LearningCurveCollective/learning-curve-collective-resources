#!/usr/bin/env python3
"""Answer and tag checker for SAT Reading 9: Reading Skills, Mixed Review.

Usage:  python3 verify_reading9.py <built html> reading9_items.json [--planted]

The checker has its own answer key and its own skill tag for every question, typed here by hand and never read
from the content file, and its own copy of every table and graph with a truth test for every choice that states
data. It checks the items file the build writes (every question with its text, choices, key, tags, reasons, and
the words in the text that each reason points to) and then the built page (what a student's browser will actually
score against). With --planted it damages copies of the items and of the page in many small ways and confirms that
each one is reported. It needs only the Python standard library.

This sheet reviews the six kinds of question of SAT Reading 3 to 8, so it applies the rule of each kind:
- the question follows the form of its skill (main idea, detail, purpose, function, structure, support or weaken,
  quotation, data, logical completion, response, agreement), and the choices follow the form of the question:
  a purpose choice begins "To" and has no period, a function or structure choice begins "It", a choice that
  completes a text begins in lower case, a quotation choice is a quotation listed for the book;
- part of a text is underlined when, and only when, this checker expects it, and a function or response question
  says "underlined";
- a data choice is true or false to this checker's copy of the display as its tag says, and every number it
  writes is used by its truth test; the display in the items file and on the page equals this checker's copy;
- a main idea question has a choice that is too narrow; an evidence question has a choice that does the opposite
  and a choice that is on the topic but off the claim; a "not too strong" question has a choice that goes too
  far; a "link is not a cause" question has a choice that reads the link as a cause; an "agrees in part" question
  has an answer with "but" and at least three choices with "but"; an agreement question has a choice that only
  one author holds;
- the answer is never the only choice with a cautious word, and answer length does not give the answer away in
  any group of questions or quick items;
- the only texts that two questions share are the three pairs of the tab "Same Text, Different Question";
- quick items: a "Name the type" item offers four of the six kinds in their fixed order, and its answer is the
  kind that the key words of its question name; an "Answer this question" item offers the same three statements
  for each question about one text; a "Name the miss" item offers labels of the mistake table;
- mistake ids are the ids of the library's mistake list (diagnostic-platform/mistakes.json).
"""
import copy, html as H, json, re, sys
from collections import Counter

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'BDACBADCADBCABDCBADCAB'
EXIT = 'CADBAB'
LESSON = {'Name, worked example': 'A', 'Name, Try It 1': 'B', 'Name, Try It 2': 'C',
          'Same text, Try It 1': 'B', 'Same text, Try It 2': 'D', 'Same text, Try It 3': 'C', 'Same text, Try It 4': 'A',
          'Same text, Try It 5': 'A', 'Same text, Try It 6': 'D',
          'Methods, Try It 1': 'C', 'Methods, Try It 2': 'B', 'Methods, Try It 3': 'D'}
NAME = 'reading-name-the-question'
MI, MT, MP = 'main-idea-informational', 'main-idea-author-turn', 'main-idea-poem'
DF, DW, CH = 'stated-detail-find', 'stated-detail-why-how', 'literary-detail-character'
PW, PL = 'purpose-whole-text', 'purpose-literary'
FS, FP, ST = 'function-of-sentence', 'function-of-phrase', 'structure-sequence-of-moves'
SU, WK, QU = 'evidence-support-claim', 'evidence-weaken-claim', 'evidence-quotation-illustrates'
TC, TK, GT, GK = 'quant-table-compare', 'quant-table-complete-claim', 'quant-graph-compare-trend', 'quant-graph-complete-claim'
FL, MB, CE, AC = 'completion-follow-the-logic', 'completion-must-be-true', 'completion-cause-effect-chain', 'completion-after-contrast'
CR, NS, LC = 'conclusion-from-results', 'conclusion-not-too-strong', 'logic-link-not-cause'
RESP, PART, AGREE = 'cross-text-response', 'cross-text-partial-agreement', 'cross-text-agree'
# the six rows of My Answers, in order, and the skills that each row counts
AREAS = [('Main idea and details', [MI, MT, MP, DF, DW, CH]), ('Structure and purpose', [PW, PL, FS, FP, ST]),
         ('Textual evidence', [SU, WK, QU]), ('Tables and graphs', [TC, TK, GT, GK]),
         ('Inferences', [FL, MB, CE, AC, CR, NS, LC]), ('Two texts', [RESP, PART, AGREE])]
AREA_OF = {s: a for a, ss in AREAS for s in ss}
SKILL_IDS = set(AREA_OF) | {NAME}
MAIN, DETAIL, PURPOSE, DATA = {MI, MT, MP}, {DF, DW}, {PW, PL}, {TC, TK, GT, GK}
EVIDENCE, COMPLETE, PAIRS = {SU, WK}, {FL, MB, CE, AC, CR, NS, LC}, {RESP, PART, AGREE}
PRACTICE_SKILL = [MI, PW, SU, TK, FL, FS, PART, MP, GK, CR, PL, WK, MT, GT, AC, ST, QU, CH, TC, LC, FP, RESP]
# how many practice questions each row of My Answers counts
PRACTICE_AREAS = {'Main idea and details': 4, 'Structure and purpose': 5, 'Textual evidence': 3, 'Tables and graphs': 4, 'Inferences': 4, 'Two texts': 2}
EXIT_SKILL = [MI, FS, SU, TK, NS, RESP]
LESSON_SKILL = {'Name, worked example': ST, 'Name, Try It 1': DW, 'Name, Try It 2': WK,
                'Same text, Try It 1': MI, 'Same text, Try It 2': PW, 'Same text, Try It 3': FS, 'Same text, Try It 4': DF,
                'Same text, Try It 5': PART, 'Same text, Try It 6': AGREE,
                'Methods, Try It 1': SU, 'Methods, Try It 2': TK, 'Methods, Try It 3': CE}
# questions in which part of the text is underlined
UNDERLINED = {'Same text, Try It 3', 'Same text, Try It 4', 'Same text, Try It 5', 'Same text, Try It 6',
              'practice Q6', 'practice Q7', 'practice Q21', 'practice Q22', 'exit E2', 'exit E6'}
# the second question on a text keeps the underline of the first, and its own question does not mention it
CARRIED = {'Same text, Try It 4', 'Same text, Try It 6'}
# the only questions that share a text
SAME_TEXT = [('Same text, Try It 1', 'Same text, Try It 2'), ('Same text, Try It 3', 'Same text, Try It 4'), ('Same text, Try It 5', 'Same text, Try It 6')]
# the book each literary question draws on (keys of this checker's table of sources)
SOURCE = {'practice Q8': 'lazarus', 'practice Q11': 'burnett', 'practice Q17': 'austen', 'practice Q18': 'eliot'}
LIT = {'lazarus': 3295, 'burnett': 113, 'austen': 1342, 'eliot': 550}       # Project Gutenberg ebook numbers
TAUGHT_TAB = {NAME: 'name'}
# quick items: id -> (index of the answer, skill)
QUICK = {'tiG1': (1, NAME), 'tiG2': (1, NAME),
         'skA1': (3, NAME), 'skA2': (0, NAME), 'skA3': (2, NAME), 'skA4': (1, NAME), 'skA5': (3, NAME), 'skA6': (2, NAME), 'skA7': (0, NAME), 'skA8': (1, NAME),
         'skB1': (1, MI), 'skB2': (2, PW), 'skB3': (0, FS), 'skB4': (2, DF), 'skB5': (0, CR), 'skB6': (1, PW),
         'skC1': (1, MT), 'skC2': (0, NS), 'skC3': (1, SU), 'skC4': (2, TC), 'skC5': (0, LC), 'skC6': (2, RESP),
         'skD1': (1, MT), 'skD2': (0, FS), 'skD3': (2, SU), 'skD4': (1, TC), 'skD5': (2, MB), 'skD6': (0, RESP)}
QUICK_KIND = {'tiG': 'Name the type', 'skA': 'Name the type', 'skB': 'Answer this question', 'skC': 'Name the miss', 'skD': 'Quick question'}
# the six kinds of question, in the order a "Name the type" item lists them, and the key words that name each
TYPES = ['Main idea or detail', 'Structure or purpose', 'Textual evidence', 'Tables and graphs', 'Inference', 'Two texts']
TYPE_WORDS = [(r'^Based on the texts,', 'Two texts'), (r'data from the (table|graph)', 'Tables and graphs'),
              (r'most logically completes the text', 'Inference'), (r'^Which (finding, if true,|quotation from)', 'Textual evidence'),
              (r'main purpose|function of the underlined|overall structure', 'Structure or purpose'),
              (r'main idea of the text|^According to the text,|^Based on the text,', 'Main idea or detail')]
# the answer of each remaining quick item, typed here in words
QUICK_ANSWER = {'skB1': 'More people ride the buses now that they come more often.',
                'skB2': 'To report what happened after a town changed its bus schedule',
                'skB3': 'It gives the result of the change that the text describes.',
                'skB4': 'On rainy days, the shop sold an average of 140 loaves.',
                'skB5': 'The bakers were right about rainy days.',
                'skB6': 'To describe how a shop tested a belief about its sales',
                'skC1': 'Too narrow', 'skC2': 'Too strong', 'skC3': 'On the topic, off the claim',
                'skC4': 'Read a different row, column or line', 'skC5': 'Link read as a cause', 'skC6': "The other author's view",
                'skD1': 'Most accidents happen on the way down.', 'skD2': 'It gives the reason for the delay in the next sentence.',
                'skD3': 'Beds with eggshells had fewer slugs than beds without them.', 'skD4': 'In the morning, the wait is shorter at Eastside.',
                'skD5': 'got fertilizer.', 'skD6': 'depends on a reason that is not true.'}
# the question each "Answer this question" item asks about its text, and the form of the statement that answers it
FIT_Q = {'skB1': 'Which one states the main idea of the text?', 'skB2': 'Which one states the main purpose of the text?',
         'skB3': 'Which one describes the function of the last sentence?', 'skB4': 'Which one is a detail that the text states?',
         'skB5': 'Which one is a conclusion that the records support, although the text does not state it?',
         'skB6': 'Which one states the main purpose of the text?'}
QUICK_FORM = {'Name the type': r'^.+\? What kind of question is this\?$',
              'Answer this question': r'^.+\. Which one .+\?$',
              'Name the miss': r'^.+ Question: .+\? A choice that misses: .+\. How does this choice miss\?$',
              'Quick question': r'^.+(\?|\u2026|_{6,} Which ending must be true\?)$'}
# the questions this sheet asks, by skill
MAIN_Q = 'Which choice best states the main idea of the text?'
DETAIL_Q = re.compile(r'^According to the text, (what|why|how|which|where|when) .+\?$')
CHARACTER_Q = re.compile(r'^Based on the text, what is true about .+\?$')
PURPOSE_Q = 'Which choice best states the main purpose of the text?'
FUNCTION_Q = {FS: 'Which choice best describes the function of the underlined sentence in the text as a whole?',
              FP: 'Which choice best describes the function of the underlined portion in the text as a whole?'}
STRUCTURE_Q = 'Which choice best describes the overall structure of the text?'
EVIDENCE_Q = re.compile(r'^Which finding, if true, would most directly (support|weaken) (.+)\?$')
QUOTE_Q = re.compile(r'^Which quotation from (.+) most effectively illustrates the claim\?$')
DATA_COMPLETE = re.compile(r'^Which choice most effectively uses data from the (table|graph) to complete the (statement|text)\?$')
DATA_DESCRIBE = re.compile(r'^Which choice best describes data from the (table|graph) that support (.+)\?$')
COMPLETE_Q = 'Which choice most logically completes the text?'
RESPONSE_Q = re.compile(r'^Based on the texts, how would (the author of Text 2|the researchers in Text 2|(.+) \(Text 2\)) most likely respond to the underlined (claim|argument|point) in Text 1\?$')
AGREE_Q = 'Based on the texts, both authors would most likely agree with which statement?'
BLANK = '______'
OPP, STRONGT, OTHER = 'text.reversed', 'text.too-strong', 'text.other-author'
NARROW, OFF, TASK, ROW, CAUSE = 'text.too-narrow', 'text.off-claim', 'text.half-the-task', 'data.other-row-or-column', 'text.link-as-cause'
MISTAKE_IDS = {NARROW, 'text.too-broad', 'text.not-in-text', OPP, STRONGT, 'text.half-right', 'text.same-words', 'text.not-the-answer',
               'text.outside-knowledge', 'text.other-part', OFF, TASK, ROW, CAUSE, OTHER}
NEEDS_CITE = {NARROW, OPP, 'text.half-right', 'text.same-words', 'text.not-the-answer', 'text.other-part', TASK}
MUST_BE_TRUE = {'ok', OFF, TASK}             # a data choice with one of these tags states the data correctly
MUST_BE_FALSE = {ROW, 'text.half-right'}     # a data choice with one of these tags misstates the data
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|nothing|nowhere|proved|proves|prove|must|entirely|completely|throughout|impossible|certain|certainly|cannot|whole|any|alone|sure|single|guarantees?)\b', re.I)
HEDGE = re.compile(r'\b(may|might|could|probably|perhaps|likely|possibly)\b', re.I)
TEXT_KINDS = {'Science', 'History', 'Social science', 'Arts', 'Fiction', 'Poetry', 'Table or graph'}
DIFFICULTY = {'easy', 'medium', 'hard'}
ONE_WORDS, EACH_WORDS, PAIR_WORDS = (30, 125), (40, 90), 160
# at least this many of the 40 answers use a strong word that the text supports
FIRM_ANSWERS = 3
# subjects of earlier sheets in the library (SAT Reading 1 to 8, Words in Context, the grammar sheets, the diagnostic); a text here should not reuse one
USED_BEFORE = ['plastic-eating', 'sea otter', 'cholera', 'bumblebee', "L'Anse aux Meadows", 'Sylvia Earle', 'quipu', 'Rachel Carson', 'Diego Rivera',
               'Eiffel', 'Voyager', 'Maya Lin', 'Mary Anning', 'Harriet Quimby', 'Ramanujan', 'Goodall', 'Dead Sea Scrolls', 'Nightingale', 'Mendeleev',
               'Tutankhamun', 'Golden Gate', 'saffron', 'Mount Erebus',
               # SAT Reading 3
               'slime mold', 'G\u00f6bekli', 'Lehmann', 'flytrap', 'Rosetta', 'leafcutter', 'Greenland shark', 'Pony Express', 'Asawa', 'Mozart', 'Hokusai',
               'Iyengar', 'H\u014dk\u016ble', 'Roman harbor', 'Hardin', 'Nicaragua', 'gecko', 'Mercator', 'saguaro', 'octopus', 'yogurt', 'hummingbird',
               'Brookfield', 'sourdough', 'flamingo', 'marathon', 'Little Women', 'Three Men in a Boat',
               # SAT Reading 4
               'shipping container', 'Great Wall', 'Cranford', 'Labov', 'Eratosthenes', 'tulip', 'dung beetle', 'Mischel', 'bowerbird', 'Stradivari',
               'Sequoyah', 'Kaufmann', 'Jane Jacobs', 'longitude', 'Bentley', 'Vienna', 'peppered moth', 'Penny Post',
               # found in other sheets when Reading 4 was drafted
               'tardigrade', 'Tharp', 'Braille', 'waggle', 'goldfish', 'sandwich shop', 'axolotl', 'cuttlefish', 'lyrebird', 'monarch', 'Erie Canal', 'Antikythera',
               'Lamarr', 'Bessie Coleman', 'kintsugi', 'tree ring', 'Douglass', 'continental drift', 'echolocat', 'time zone',
               # SAT Reading 5
               'archerfish', 'godwit', 'Reiniger', 'Vesuvius', 'Francesco Redi', 'Kuuk', 'Loftus', 'Nellie Bly', 'Heyerdahl', 'Monet', 'Chaser', 'Galton', 'Rapa Nui',
               'pitcher plant', 'Latan', 'Jacob Lawrence', 'minimum wage', 'tree shrew', 'Mill Street', 'night heron',
               # SAT Reading 6, and subjects set aside while Reading 7 was drafted
               'Mohs', 'Sears Tower', 'lichen', 'Ayumu', 'Monte Verde',
               # SAT Reading 7
               'stomata', 'wug', 'beewolf', 'Abraham Wald', 'magpie', 'Vinland', 'Smyrna', 'ultramarine', 'Tambora', 'Stroop', 'barn owl', 'pellagra',
               'Federalist', 'Ceylon', 'ultimatum', 'Kauai', 'Canterville', 'trilobite', 'Versailles', 'zebra', 'Messerli', 'Linear B', '\u00d6tzi', 'Asch',
               'Sinosauropteryx', 'Henrich', 'Dunbar',
               # found on other sheets by a search of the whole library when Reading 8 was checked (Words in Context, Reading 1)
               'Yellowstone', 'Tabby', 'KIC 8462852', 'Voynich',
               # SAT Reading 8
               'woodpecker', 'QWERTY', 'Ericsson', 'Karst', 'Parry', 'Stonehenge', 'Salem', 'Pullum', 'hot hand', 'learning styles', 'dodo', 'sliding rock',
               'Bayeux', 'Hamlet', 'Kahneman', 'Djehutihotep', 'power pos', 'Spinosaurus', 'handprint', 'Cahokia', 'guilty look',
               # found on other sheets by a search of the whole library when Reading 9 was planned
               'desert ant', 'sunflower', 'Hawthorne', 'Pando', 'Arctic tern', 'vanilla', 'Galileo', 'Kwolek', 'Alvarez', 'Neptune', 'Halley', 'Florence Price',
               'Lovelace', 'Maathai', 'Kusama', 'graphene', 'Ostrom', 'Frankenstein', 'Dracula', 'Sense and Sensibility', 'War of the Worlds', 'daffodil']
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/'
LINKS = {SITE + 'SAT-Reading-2-Three-Strategies-Mixed-Review.html', SITE + 'SAT-Reading-3-Main-Idea-and-Details.html',
         SITE + 'SAT-Reading-4-Text-Structure-and-Purpose.html', SITE + 'SAT-Reading-5-Textual-Evidence.html',
         SITE + 'SAT-Reading-6-Quantitative-Evidence.html', SITE + 'SAT-Reading-7-Inferences.html', SITE + 'SAT-Reading-8-Cross-Text-Connections.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
FOOTER = ('All informational texts and all questions are original to Learning Curve Collective. Every table, graph and survey on this sheet '
          'is made up for practice. The poem and the story excerpts are from works in the public domain.')
STOP = set('the a an and or but of to in on at for with by from as is are was were be been it its this that these those he she his her they them their not no'.split())
# words in a phrase such as "the researchers in Text 2" that need not be in the text
PLAIN_WORDS = STOP | set('author authors team teams colleagues study view views account usual researchers text'.split())


# ------------------------------------------------------------------ this checker's own copy of every table and graph
def T(title, heads, keys, rows, note=''):
    """A table. `keys` are this checker's short names for the columns after the first, used in the truth tests."""
    return {'type': 'table', 'title': title, 'heads': heads, 'keys': keys, 'rows': rows, 'note': note}


def B(title, cats, series, ylabel, ymax, step, xlabel=''):
    """A bar graph. `series` is [(name on the key, short name, values)]."""
    return {'type': 'bar', 'title': title, 'cats': cats, 'series': series, 'ylabel': ylabel, 'xlabel': xlabel, 'ymin': 0, 'ymax': ymax, 'step': step}


def L(title, xs, series, ylabel, ymax, step, xlabel, ymin=0):
    return {'type': 'line', 'title': title, 'xs': xs, 'series': series, 'ylabel': ylabel, 'xlabel': xlabel, 'ymin': ymin, 'ymax': ymax, 'step': step}


FIGS = {
    'soil': T('Soil Moisture at Root Depth (Percent)', ['Bed watered at', '1 hour after watering', '8 hours after watering'], ['h1', 'h8'],
              [['7 a.m.', 36, 30], ['Noon', 36, 15], ['9 p.m.', 36, 33]]),
    'ice': T('Time for a 50-Gram Ice Cube to Melt', ['Container', 'Time to melt (minutes)'], ['t'],
             [['Metal cup', 18], ['Glass cup', 31], ['Foam cup', 74], ['Foam cup with a lid', 96]]),
    'clinics': T('Average Wait at Two Clinics (Minutes)', ['Time of day', 'Eastside Clinic', 'Westside Clinic'], ['east', 'west'],
                 [['Morning', 12, 25], ['Afternoon', 30, 18]]),
    'commute': T('How Commuters in One City Get to Work (Percent of Commuters)', ['Year', 'Car', 'Bus', 'Bicycle', 'On foot'], ['car', 'bus', 'bike', 'foot'],
                 [['2015', 68, 18, 4, 10], ['2020', 61, 20, 9, 10], ['2025', 55, 21, 14, 10]]),
    'beans': B('Bean Seeds That Sprouted Within Two Weeks (Out of 100 Planted)', ['10\u00b0C', '15\u00b0C', '20\u00b0C', '25\u00b0C'],
               [('Sprouted', 'n', [10, 40, 80, 80])], 'Seeds that sprouted', 100, 20, 'Soil temperature'),
    'parks': L('Average Daily Visitors to Two City Parks', ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep'],
               [('Riverside Park', 'river', [2, 2, 4, 8, 8, 4]), ('Hilltop Park', 'hill', [6, 6, 6, 4, 2, 6])], 'Visitors (thousands)', 10, 2, 'Month'),
    'feeders': T('Visits to Two Bird Feeders in One Week', ['Kind of bird', 'Peanut feeder', 'Millet feeder'], ['peanut', 'millet'],
                 [['Sparrow', 14, 42], ['Finch', 38, 9], ['Chickadee', 27, 6], ['Jay', 12, 2]]),
    'maze': T('Average Time for Mice to Finish a Maze (Seconds)', ['Day', 'Quiet room', 'Noisy room'], ['quiet', 'noisy'],
              [['Day 1', 90, 92], ['Day 3', 55, 80], ['Day 5', 30, 71]]),
}
# the display of each data question, and the truth test of each choice in order A to D
Q = {
    'Methods, Try It 2': ('ice', ["d['Foam cup']['t'] == 74 and d['Metal cup']['t'] == 18 and d['Glass cup']['t'] == 31",
                                  "d['Foam cup']['t'] == 74 > max(d['Metal cup']['t'], d['Glass cup']['t']) and d['Foam cup with a lid']['t'] == 96",
                                  "d['Foam cup']['t'] == 96 and d['Foam cup with a lid']['t'] == 74",
                                  "d['Glass cup']['t'] - d['Metal cup']['t'] == 13"]),
    'practice Q4': ('commute', ["d['2015']['bike'] == 4 and d['2025']['bike'] == 14 and d['2015']['bike'] < d['2015']['foot'] and d['2025']['bike'] > d['2025']['foot']",
                                "d['2015']['bus'] == 18 and d['2025']['bus'] == 21 and set(col('foot')) == {10}",
                                "d['2015']['bike'] == 4 and d['2025']['bike'] == 14 and d['2015']['car'] == 68 and d['2025']['car'] == 55",
                                "d['2015']['bike'] == 4 and d['2025']['bike'] == 9 and d['2015']['car'] == 55 and d['2025']['car'] == 61"]),
    'practice Q9': ('beans', ["d['10\u00b0C'] == 10 and d['20\u00b0C'] == 80 and d['25\u00b0C'] <= d['20\u00b0C']",
                              "d['10\u00b0C'] == 10 and d['15\u00b0C'] == 40 and d['20\u00b0C'] == 80",
                              "d['10\u00b0C'] == 10 and d['20\u00b0C'] == 40 and d['25\u00b0C'] == 80",
                              "d['25\u00b0C'] == 8 * d['10\u00b0C']"]),
    'practice Q14': ('parks', ["all(d['hill'][m] > d['river'][m] for m in ['Apr', 'May', 'Jun'])",
                               "d['river']['Aug'] > d['river']['Jun'] and d['river']['Jul'] >= d['river']['Jun'] and d['hill']['Aug'] < d['hill']['Jun'] and d['hill']['Jul'] <= d['hill']['Jun']",
                               "d['river']['Aug'] > d['river']['Jun'] and d['hill']['Aug'] > d['hill']['Jun']",
                               "d['river']['Sep'] < d['river']['Jul']"]),
    'practice Q19': ('feeders', ["d['Finch']['peanut'] == 38 == max(col('peanut')) and col('peanut').count(38) == 1",
                                 "d['Jay']['peanut'] + d['Jay']['millet'] == 14 and all(d[b]['peanut'] + d[b]['millet'] > 14 for b in d if b != 'Jay')",
                                 "d['Sparrow']['peanut'] == 3 * d['Sparrow']['millet'] and len(d) - 1 == 3 and all(d[b]['millet'] > d[b]['peanut'] for b in d if b != 'Sparrow')",
                                 "d['Sparrow']['millet'] == 3 * d['Sparrow']['peanut'] and len(d) - 1 == 3 and all(d[b]['peanut'] > d[b]['millet'] for b in d if b != 'Sparrow')"]),
    'exit E4': ('maze', ["d['Day 5']['quiet'] == 30 and d['Day 1']['quiet'] == 90",
                         "abs(d['Day 1']['quiet'] - d['Day 1']['noisy']) <= 2 and d['Day 5']['noisy'] > 2 * d['Day 5']['quiet']",
                         "d['Day 5']['noisy'] > d['Day 1']['noisy'] and d['Day 1']['quiet'] > d['Day 3']['quiet'] > d['Day 5']['quiet']",
                         "d['Day 5']['quiet'] < d['Day 3']['quiet'] and d['Day 5']['noisy'] < d['Day 3']['noisy']"]),
}
# the quick item that reads a table: its display, and the truth test of each option
QUICK_DATA = {'skD4': ('clinics', ["d['Afternoon']['east'] < d['Afternoon']['west']", "d['Morning']['east'] < d['Morning']['west']",
                                   "all(d[t]['west'] < d[t]['east'] for t in d)"])}
# the displays that stand outside a question (the Game Plan example and the table of Set D), and every display in page order
FREE_FIGS = ['soil', 'clinics']
PAGE_FIGS = ['soil', 'ice', 'clinics', 'commute', 'beans', 'parks', 'feeders', 'maze']
# number words a data choice may write out
NUMBER_WORDS = {'twice': '2', 'three': '3', 'eight': '8'}


# ------------------------------------------------------------------ small tools
def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


def bare(fragment):
    return flat(H.unescape(re.sub(r'<[^>]+>', '', fragment)))


def shown(c):
    """A choice as a student sees it, for measuring its length."""
    return H.unescape(re.sub(r'<[^>]+>', '', c))


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def printed(v):
    """A cell as the page prints it: 1,064 with a comma; a string as typed."""
    return v if isinstance(v, str) else format(v, ',')


def num(v):
    if isinstance(v, str) and re.match(r'^-?[\d,]*\.?\d+$', v):
        v = v.replace(',', '')
        return float(v) if '.' in v else int(v)
    return v


def nums(s):
    """The numbers written in a sentence or in a truth test, without the commas inside them."""
    return re.findall(r'\d+(?:\.\d+)?', s.replace(',', ''))


def unused(sentence, expr):
    """The numbers of a sentence that its truth test does not use, counting repeats."""
    return sorted((Counter(nums(sentence)) - Counter(nums(expr))).elements())


def norm(x):
    if isinstance(x, str):
        return flat(x)
    if isinstance(x, (list, tuple)):
        return [norm(y) for y in x]
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items()}
    return x


def as_items(fig):
    """This checker's copy of a display, in the form the build writes to the items file."""
    t = fig['type']
    if t == 'table':
        return {'heads': fig['heads'], 'rows': [[printed(c) for c in r] for r in fig['rows']]}
    if t == 'bar':
        return {'cats': fig['cats'], 'series': [[n, v] for n, _, v in fig['series']], 'ylabel': fig['ylabel'], 'xlabel': fig['xlabel'], 'ymax': fig['ymax'], 'step': fig['step']}
    return {'xs': fig['xs'], 'series': [[n, v] for n, _, v in fig['series']], 'ylabel': fig['ylabel'], 'xlabel': fig['xlabel'],
            'ymin': fig['ymin'], 'ymax': fig['ymax'], 'step': fig['step']}


def same_fig(rec, fig):
    return bool(rec) and rec.get('type') == fig['type'] and flat(rec.get('title', '')) == flat(fig['title']) and norm(rec.get('data')) == norm(as_items(fig))


SAFE = {'all': all, 'any': any, 'max': max, 'min': min, 'sorted': sorted, 'len': len, 'list': list, 'set': set, 'zip': zip, 'round': round, 'sum': sum,
        'abs': abs, 'True': True, 'False': False, 'None': None}


def space(fig):
    """The names a truth test may use, built from this checker's copy of the display."""
    ns = {'__builtins__': {}, 'title': fig['title']}
    ns.update(SAFE)
    t = fig['type']
    if t == 'table':
        d = {str(printed(r[0])): {k: num(c) for k, c in zip(fig['keys'], r[1:])} for r in fig['rows']}
        ns['col'] = lambda k: [d[r][k] for r in d]
    elif t == 'bar':
        s = fig['series']
        d = dict(zip(fig['cats'], s[0][2])) if len(s) == 1 else {c: {k: v[i] for _, k, v in s} for i, c in enumerate(fig['cats'])}
    else:
        s = fig['series']
        d = dict(zip(fig['xs'], s[0][2])) if len(s) == 1 else {k: dict(zip(fig['xs'], v)) for _, k, v in s}
    ns['d'] = d
    return ns


def truth(expr, fig):
    """What this checker's data say about one choice: True, False, or the error."""
    try:
        return eval(expr, space(fig))
    except Exception as e:                      # a row or a column this checker does not have
        return 'error: %s' % e


def on_grid(fig):
    """Every value of a graph is on a line of the grid or halfway between two lines, and inside the plot."""
    def ok(v, lo, hi, step):
        return lo <= v <= hi and abs((v - lo) * 2 / step - round((v - lo) * 2 / step)) < 1e-9
    if fig['type'] in ('bar', 'line'):
        return all(ok(v, fig['ymin'], fig['ymax'], fig['step']) for _, _, vals in fig['series'] for v in vals)
    return True


def named_in(phrase, text):
    """Is the person or group a question places in a text named in that text?"""
    names = [w.rstrip("'s").rstrip("'") for w in re.findall(r"\b[A-Z][A-Za-z\u00C0-\u024F']+", phrase) if w != 'Text']
    if names:
        return all(n in text for n in names)
    rest = [w for w in re.findall(r"[a-z]+", phrase.lower()) if w not in PLAIN_WORDS]
    return all(w in text.lower() for w in rest)


def type_of(stem):
    """The kind of question that the key words of a question name."""
    for pat, kind in TYPE_WORDS:
        if re.search(pat, stem):
            return kind
    return None


def data_sentence(c):
    """A data choice with its number words written as digits, for the test that every number is used."""
    s = shown(c)
    for w, n in NUMBER_WORDS.items():
        s = re.sub(r'\b%s\b' % w, n, s)
    return s


# ------------------------------------------------------------------ the items file
def check_question(q, key, skill, out):
    w = q['where']

    def bad(msg):
        out.append('%s: %s' % (w, msg))
    ch = q['choices']
    if len(ch) != 4 or len(set(ch)) != 4:
        bad('needs four different choices')
        return
    if q['tags'].count('ok') != 1:
        bad('needs exactly one choice marked as the answer')
    elif q['tags'].index('ok') != q['ans']:
        bad('the marked answer and the stored answer differ')
    if 'ABCD'[q['ans']] != key:
        bad('answer is %s, this checker says %s' % ('ABCD'[q['ans']], key))
    if q['skill_id'] != skill:
        bad('skill is %s, this checker says %s' % (q['skill_id'], skill))
    if q['skill_id'] not in SKILL_IDS - {NAME}:
        bad('skill %s is not one of the skills this sheet reviews' % q['skill_id'])
    if q.get('difficulty') not in DIFFICULTY:
        bad('needs a difficulty (easy, medium or hard) for the tag file')
    text = flat(q['text'])
    stem = bare(q['stem'])
    tids = q['tag_ids']
    tags = [t for t in tids if t != 'ok']
    fig = q.get('fig')
    # the type of text
    kind = q['kind']
    want_kind = 'Table or graph' if skill in DATA else 'Poetry' if skill == MP else 'Fiction' if skill in (PL, CH, QU) else None
    if kind not in TEXT_KINDS or (want_kind and kind != want_kind) or (not want_kind and kind in ('Table or graph', 'Poetry', 'Fiction')):
        bad('type of text is %r; this checker expects %s' % (kind, want_kind or 'Science, History, Social science or Arts'))
    # the text: one text or two, its length, its source line
    if skill in PAIRS:
        texts = [flat(t) for t in q.get('texts') or []]
        if q['textkind'] != 'pair' or len(texts) != 2:
            bad('a question about two texts needs Text 1 and Text 2')
            return
        if text != ' '.join(texts):
            bad('the stored text is not Text 1 followed by Text 2')
        counts = [len(t.split()) for t in texts]
        for i, n in enumerate(counts):
            if not EACH_WORDS[0] <= n <= EACH_WORDS[1]:
                bad('Text %d has %d words; this sheet keeps each text of a pair between %d and %d' % (i + 1, n, EACH_WORDS[0], EACH_WORDS[1]))
        if sum(counts) > PAIR_WORDS:
            bad('the two texts have %d words together; this sheet keeps a pair at %d or fewer' % (sum(counts), PAIR_WORDS))
    else:
        texts = [text]
        if q['textkind'] != ('poem' if skill == MP else 'prose') or q.get('texts'):
            bad('this checker expects %s' % ('a poem' if skill == MP else 'one prose text'))
        n = len(text.replace('_', ' ').split())
        if not ONE_WORDS[0] <= n <= ONE_WORDS[1]:
            bad('the text has %d words; this sheet keeps a text between %d and %d' % (n, ONE_WORDS[0], ONE_WORDS[1]))
        if skill == MP and not 4 <= len(q.get('lines') or []) <= 16:
            bad('a poem needs its lines')
    src = SOURCE.get(w)
    if (q['src'] or None) != (src if src != 'austen' else None):
        bad('source is %r; this checker expects %r' % (q['src'], src if src != 'austen' else ''))
    if bool(q['intro']) != bool(q['src']) or (q['intro'] and not flat(q['intro']).startswith('The following text is ')):
        bad('a text from a book, and no other text, has a line that names the book')
    # the question follows the form of its skill
    two = None
    if skill in MAIN:
        if stem != MAIN_Q:
            bad('a main idea question asks %r' % MAIN_Q)
    elif skill in DETAIL:
        if not DETAIL_Q.match(stem):
            bad('a detail question begins "According to the text," and asks what, why or how')
    elif skill == CH:
        if not CHARACTER_Q.match(stem):
            bad('a character question asks what is true about someone, based on the text')
    elif skill in PURPOSE:
        if stem != PURPOSE_Q:
            bad('a purpose question asks %r' % PURPOSE_Q)
    elif skill in FUNCTION_Q:
        if stem != FUNCTION_Q[skill]:
            bad('a function question asks %r' % FUNCTION_Q[skill])
    elif skill == ST:
        if stem != STRUCTURE_Q:
            bad('a structure question asks %r' % STRUCTURE_Q)
    elif skill in EVIDENCE:
        m = EVIDENCE_Q.match(stem)
        if not m or m.group(1) != ('support' if skill == SU else 'weaken'):
            bad('an evidence question asks which finding, if true, would most directly %s a claim' % ('support' if skill == SU else 'weaken'))
    elif skill == QU:
        m = QUOTE_Q.match(stem)
        if not m or flat(m.group(1)) not in text:
            bad('a quotation question names the work, and the text names it too')
    elif skill in DATA:
        m = DATA_COMPLETE.match(stem) or DATA_DESCRIBE.match(stem)
        if not m:
            bad('a data question asks which choice uses data from the table or graph')
        elif fig and m.group(1) != ('table' if fig.get('type') == 'table' else 'graph'):
            bad('the question says %s and the display is a %s' % (m.group(1), fig.get('type')))
    elif skill in COMPLETE:
        if stem != COMPLETE_Q:
            bad('an inference question asks %r' % COMPLETE_Q)
    elif skill in (RESP, PART):
        m = RESPONSE_Q.match(stem)
        if not m:
            bad('a response question asks how the author of Text 2, or someone named in Text 2, would respond to the underlined part of Text 1')
        else:
            two = m.group(1)
    elif stem != AGREE_Q:
        bad('an agreement question asks %r' % AGREE_Q)
    if two and not named_in(two, texts[1]):
        bad('the question places %r in Text 2, and Text 2 does not name them' % two)
    # the blank
    blank = skill in COMPLETE or (skill in DATA and bool(DATA_COMPLETE.match(stem)))
    if blank != text.endswith(BLANK) or text.count(BLANK * 2) > 1 or (BLANK in text and not text.endswith(BLANK)):
        bad('the text ends in a blank when, and only when, the question asks which choice completes it')
    # underlines
    under = [flat(u) for u in q.get('under') or []]
    if (len(under) == 1) != (w in UNDERLINED) or len(under) > 1:
        bad('this checker expects %s' % ('one underlined part' if w in UNDERLINED else 'nothing underlined'))
    if ('underlined' in stem) != (w in UNDERLINED and w not in CARRIED):
        bad('the question says "underlined" when, and only when, it asks about the underlined part')
    if under:
        if under[0] not in texts[0]:
            bad('the underlined words are not in the text (in Text 1, for two texts)')
        elif 'underlined' in stem and not any(flat(p) == under[0] or under[0] in flat(p) or flat(p) in under[0] for p in q['proof']):
            bad('the proof should include the underlined words')
        if skill == FS and not re.match(r'^[A-Z].*[.?]$', under[0]):
            bad('a question about the underlined sentence needs a whole sentence underlined')
        if skill == FP and (under[0].endswith('.') or len(under[0].split()) > 12):
            bad('a question about the underlined portion needs part of a sentence underlined')
    # the display of a data question
    if (skill in DATA) != bool(fig):
        bad('a data question, and no other question, has a table or a graph')
    truths = None
    if skill in DATA and fig:
        if w not in Q:
            bad('a data question this checker has no display for')
        else:
            name, tests = Q[w]
            mine = FIGS[name]
            if not same_fig(fig, mine):
                bad('the display differs from this checker\'s copy (%s)' % name)
            if mine['type'] != ('table' if skill in (TC, TK) else mine['type']) or (skill in (GT, GK) and mine['type'] == 'table'):
                bad('a table skill needs a table and a graph skill needs a graph')
            if not on_grid(mine):
                bad('a value of the graph is not on a line of the grid or halfway between two lines')
            truths = [truth(t, mine) for t in tests]
            for i, (t, c) in enumerate(zip(truths, ch)):
                Lr = 'ABCD'[i]
                if t not in (True, False):
                    bad('choice %s: the truth test failed (%s)' % (Lr, t))
                elif tids[i] in MUST_BE_TRUE and not t:
                    bad('choice %s is tagged %s, so it has to state the data correctly; this checker finds it false' % (Lr, tids[i]))
                elif tids[i] in MUST_BE_FALSE and t:
                    bad('choice %s is tagged %s, so it has to misstate the data; this checker finds it true' % (Lr, tids[i]))
                left = unused(data_sentence(c), tests[i])
                if left:
                    bad('choice %s writes a number that its truth test does not use: %s' % (Lr, ', '.join(left)))
    # proof
    where_ok = text + ' ' + (fig.get('words', '') if fig else '')
    proofs = [flat(p) for p in q['proof'] or ['']]
    for pr in proofs:
        if not pr or pr not in flat(where_ok):
            bad('proof is not in the text: %r' % pr)
    if skill in PAIRS and (not any(pr and pr in texts[0] for pr in proofs) or not any(pr and pr in texts[1] for pr in proofs)):
        bad('the proof has to point to words in Text 1 and to words in Text 2')
    # the form of the choices
    for i, c in enumerate(ch):
        s = shown(c).strip()
        Lr = 'ABCD'[i]
        if skill in PURPOSE:
            if not s.startswith('To ') or s.endswith('.'):
                bad('choice %s of a purpose question begins "To" and has no period' % Lr)
        elif skill in FUNCTION_Q or skill == ST:
            if not s.startswith('It ') or not s.endswith('.'):
                bad('choice %s of a function or structure question begins "It" and ends with a period' % Lr)
            if skill == ST and ', then ' not in s:
                bad('choice %s of a structure question names two moves joined by "then"' % Lr)
        elif blank:
            if not s[:1].islower() or not s.endswith('.'):
                bad('choice %s finishes the sentence, so it begins in lower case and ends with a period' % Lr)
        elif skill == QU:
            if not re.match(r'^".+"$', flat(s)):
                bad('choice %s of a quotation question is a quotation' % Lr)
        elif skill in DETAIL:
            # the answer to "what did she find" can be a few words; the four choices then share one form
            if not s[:1].isupper() or len({shown(c).strip().endswith('.') for c in ch}) != 1:
                bad('the choices of a detail question are four full sentences, or four phrases with no period')
        elif not s[:1].isupper() or not s.endswith('.'):
            bad('choice %s should be a full sentence' % Lr)
    # reasons, cites, tags
    for i, (c, tid, why, cites) in enumerate(zip(ch, tids, q['reasons'], q['cites'])):
        Lr = 'ABCD'[i]
        if len(why.split()) < 6 or not why.rstrip().endswith(('.', '?', ')')):
            bad('choice %s needs a reason that is a full sentence' % Lr)
        if '$' in why:
            bad('choice %s: no dollar sign in a reason' % Lr)
        for ci in cites:
            if flat(ci) not in flat(where_ok):
                bad('choice %s points to words that are not in the text: %r' % (Lr, ci))
        if tid == 'ok':
            continue
        if tid not in MISTAKE_IDS:
            bad('choice %s has an unknown mistake tag %r' % (Lr, tid))
        if tid in NEEDS_CITE and not cites:
            bad('choice %s (%s) has to point to words in the text' % (Lr, tid))
        if tid == STRONGT and not STRONG.search(shown(c)):
            bad('choice %s is tagged too strong but has no strong word' % Lr)
        if tid == 'text.same-words':
            shared = {x.lower() for x in words(c)} & {x.lower() for x in words(text)} - STOP
            if not shared:
                bad('choice %s is tagged as reusing words from the text but shares none' % Lr)
        if tid == 'text.not-in-text' and skill != QU:
            cw = [x.lower() for x in words(shown(c))]
            tw = ' '.join(x.lower() for x in words(text))
            if any(' '.join(cw[j:j + 6]) in tw for j in range(max(0, len(cw) - 5))):
                bad('choice %s is tagged not in the text but repeats six words in a row from the text' % Lr)
        if tid == OTHER and skill not in PAIRS:
            bad('choice %s: "The other author\'s view" belongs to a question about two texts' % Lr)
        if tid == ROW and skill not in DATA:
            bad('choice %s: "Read a different row, column or line" belongs to a data question' % Lr)
        if c.lower().startswith(('all of the above', 'none of the above')):
            bad('choice %s: no "all of the above" choices' % Lr)
    if len(tags) == 3 and len(set(tags)) == 1 and skill != QU:
        bad('all three other choices carry the same mistake tag')
    # the tags follow the skill
    answer = shown(ch[q['ans']])
    if skill in MAIN and NARROW not in tags:
        bad('a main idea question needs a choice that is too narrow')
    if skill in EVIDENCE and (OPP not in tags or OFF not in tags):
        bad('an evidence question needs a choice that does the opposite and a choice that is on the topic but off the claim')
    if skill == QU:
        if set(tags) != {OFF}:
            bad('the other quotations of a quotation question are from the work and off the claim')
    if skill in DATA:
        if not set(tags) <= {OFF, TASK, ROW}:
            bad('a data choice that misses is off the claim, half of the task, or a misread row, column or line')
        if ROW not in tags:
            bad('a data question needs a choice that misstates the display')
    if skill == NS and STRONGT not in tags:
        bad('a "not too strong" question needs a choice that goes too far')
    if skill == LC and CAUSE not in tags:
        bad('a "link is not a cause" question needs a choice that reads the link as a cause')
    if skill == AGREE and OTHER not in tags:
        bad('an agreement question needs a choice that only one author holds')
    if skill == PART:
        if ' but ' not in answer:
            bad('the answer to an "agrees in part" question has two parts joined by "but"')
        if sum(1 for c in ch if ' but ' in shown(c)) < 3:
            bad('an "agrees in part" question needs at least three choices with "but", so that the form does not give the answer away')
    if skill == RESP and OPP not in tags:
        bad('a response question needs a choice that gets the link backward')
    if HEDGE.search(answer) and not any(HEDGE.search(shown(c)) for i, c in enumerate(ch) if i != q['ans']):
        bad('the answer is the only choice with a cautious word (may, could, probably)')
    for u in USED_BEFORE:
        if u.lower() in (q['text'] + ' ' + ' '.join(ch)).lower():
            bad('reuses a subject from an earlier sheet: %s' % u)


def length_rank(q):
    """1 when no other choice is longer than the answer, up to 4 (or the number of choices) when all are."""
    a = len(shown(q['choices'][q['ans']]))
    return 1 + sum(1 for i, c in enumerate(q['choices']) if i != q['ans'] and len(shown(c)) > a)


def strictly_longest(q):
    a = len(shown(q['choices'][q['ans']]))
    return all(len(shown(c)) < a for i, c in enumerate(q['choices']) if i != q['ans'])


def check_quick(sid, q, labels, out):
    ans, skill = QUICK[sid]
    kind = QUICK_KIND[sid[:3]]
    text = flat(q['text'])
    ch = q['choices']

    def bad(msg):
        out.append('%s: %s' % (sid, msg))
    if q['ans'] != ans:
        bad('answer is option %d, this checker says %d' % (q['ans'] + 1, ans + 1))
    if q['skill_id'] != skill:
        bad('skill is %s, this checker says %s' % (q['skill_id'], skill))
    if q['kind'] != kind:
        bad('kind is %r, this checker says %r' % (q['kind'], kind))
    n = 4 if kind == 'Name the type' else 3
    if len(set(ch)) != len(ch) or not (len(ch) == n or (kind == 'Name the miss' and len(ch) in (3, 4))):
        bad('needs %d different options' % n)
        return
    if not 0 <= q['ans'] < len(ch):
        bad('the answer is not one of the options')
        return
    if len(q['why'].split()) < 6:
        bad('needs an explanation')
    if set(q['notes']) != {str(i) for i in range(len(ch)) if i != q['ans']} or any(len(v.split()) < 5 for v in q['notes'].values()):
        bad('each other option needs its own note')
    for i, t in enumerate(q['tag_ids']):
        if (t == 'ok') != (i == q['ans']) or (t not in MISTAKE_IDS | {'ok', ''}):
            bad('tags and answer disagree, or an unknown tag')
    if sid.startswith('sk') != q['scored']:
        bad('Skill Practice items are scored and Game Plan items are not')
    if not re.match(QUICK_FORM[kind], text):
        bad('a "%s" item does not have the form this checker expects' % kind.lower())
    if '$' in text + ' '.join(ch) + q['why'] + ' '.join(q['notes'].values()):
        bad('no dollar signs in a quick item')
    picked = flat(shown(ch[q['ans']]))
    if kind == 'Name the type':
        stem = text[:-len(' What kind of question is this?')] if text.endswith(' What kind of question is this?') else text
        if ch != [t for t in TYPES if t in ch] or not set(ch) <= set(TYPES):
            bad('a "name the type" item offers four of the six kinds, in the order of the Game Plan table')
        if type_of(stem) is None or picked != type_of(stem):
            bad('the key words of the question name %r, and the answer is %r' % (type_of(stem), picked))
    else:
        if picked != QUICK_ANSWER[sid]:
            bad('the answer is %r, this checker says %r' % (picked, QUICK_ANSWER[sid]))
    if kind == 'Answer this question':
        if not text.endswith(FIT_Q[sid]):
            bad('this checker expects the question %r' % FIT_Q[sid])
        if [t for i, t in enumerate(q['tag_ids']) if i != q['ans']] != ['text.not-the-answer'] * 2:
            bad('the other two statements are true of the text and answer a different question')
        if 'main purpose' in FIT_Q[sid] and (not picked.startswith('To ') or picked.endswith('.')):
            bad('a statement of purpose begins "To" and has no period')
        if 'function' in FIT_Q[sid] and not picked.startswith('It '):
            bad('a statement of function begins "It"')
        if sum(1 for c in ch if c.startswith('To ')) != 1 or sum(1 for c in ch if c.startswith('It ')) > 1:
            bad('the three statements are one purpose (beginning "To"), and two that are not')
    if kind == 'Name the miss':
        if not set(ch) <= labels:
            bad('every option is a label of the mistake table: %s' % sorted(set(ch) - labels))
    if kind == 'Quick question':
        if any(t == '' for t in q['tag_ids']):
            bad('each other option of a quick question carries a mistake tag')
    if sid in QUICK_DATA:
        name, tests = QUICK_DATA[sid]
        got = [truth(t, FIGS[name]) for t in tests]
        if got != [i == ans for i in range(len(tests))]:
            bad('this checker\'s copy of the table makes the options %s' % got)


def check_items(items):
    out = []
    rq = items['rq']
    groups = {g: [q for q in rq if q['group'] == g] for g in ('practice', 'exit', 'lesson')}
    if len(groups['practice']) != len(PRACTICE) or len(groups['exit']) != len(EXIT) or len(groups['lesson']) != len(LESSON):
        out.append('expected %d practice, %d exit and %d lesson questions; found %d, %d and %d'
                   % (len(PRACTICE), len(EXIT), len(LESSON), len(groups['practice']), len(groups['exit']), len(groups['lesson'])))
        return out
    for i, q in enumerate(groups['practice']):
        if q['where'] != 'practice Q%d' % (i + 1):
            out.append('%s: practice questions out of order' % q['where'])
        check_question(q, PRACTICE[i], PRACTICE_SKILL[i], out)
    for i, q in enumerate(groups['exit']):
        if q['where'] != 'exit E%d' % (i + 1):
            out.append('%s: exit questions out of order' % q['where'])
        check_question(q, EXIT[i], EXIT_SKILL[i], out)
    for q in groups['lesson']:
        if q['where'] not in LESSON:
            out.append('%s: a lesson question this checker has no key for' % q['where'])
        else:
            check_question(q, LESSON[q['where']], LESSON_SKILL[q['where']], out)
    # the practice section as a whole
    P = groups['practice']
    for Lr in 'ABCD':
        k = sum(1 for q in P if 'ABCD'[q['ans']] == Lr)
        if not 4 <= k <= 7:
            out.append('practice: the answer is %s in %d of %d questions' % (Lr, k, len(P)))
    areas = Counter(AREA_OF.get(q['skill_id']) for q in P)
    if dict(areas) != PRACTICE_AREAS:
        out.append('practice: the six kinds of question should number %s; found %s' % (PRACTICE_AREAS, dict(areas)))
    for a, b in zip(P, P[1:]):
        if AREA_OF.get(a['skill_id']) == AREA_OF.get(b['skill_id']):
            out.append('%s and %s: two questions of one kind in a row, on a sheet that mixes the kinds' % (a['where'], b['where']))
    # answer length must not give the answer away: by chance the answer is the longest of four choices in about a
    # quarter of the questions, so more than about a third is a pattern a student can learn to use
    for g, G in groups.items():
        ranks = [length_rank(q) for q in G]
        longest = sum(1 for q in G if strictly_longest(q))
        if longest * 3 > len(G) + 1:
            out.append('%s: the answer is the longest choice in %d of %d questions' % (g, longest, len(G)))
        upper = sum(1 for r in ranks if r <= 2)
        if upper * 8 > len(G) * 5:
            out.append('%s: the answer is one of the two longest choices in %d of %d questions' % (g, upper, len(G)))
        lower = sum(1 for r in ranks if r == 4)
        if lower * 2 > len(G):
            out.append('%s: the answer is the shortest choice in %d of %d questions' % (g, lower, len(G)))
    if sum(1 for q in P if length_rank(q) == 4) < 4:
        out.append('practice: the answer is the shortest choice in fewer than 4 of %d questions' % len(P))
    # strong wording must not give the answer away either
    firm = sum(1 for q in rq if STRONG.search(shown(q['choices'][q['ans']])))
    if firm < FIRM_ANSWERS:
        out.append('strong words: only %d of %d answers use a strong word (no, nothing, all), so a strong word always marks a miss' % (firm, len(rq)))
    mild = [q['where'] for q in rq if not STRONG.search(shown(q['choices'][q['ans']]))
            and all(STRONG.search(shown(c)) for i, c in enumerate(q['choices']) if i != q['ans'])]
    if len(mild) * 4 > len(rq):
        out.append('strong words: the answer is the only choice without a strong word in %d of %d questions (%s)' % (len(mild), len(rq), ', '.join(mild)))
    run = max(len(m.group(0)) for m in re.finditer(r'(.)\1*', ''.join('ABCD'[q['ans']] for q in P)))
    if run > 2:
        out.append('practice: the same answer letter %d times in a row' % run)
    # the only shared texts are the three pairs of the tab "Same Text, Different Question"
    by_text = {}
    for q in rq:
        by_text.setdefault(flat(q['text']), []).append(q['where'])
    shared = sorted(tuple(v) for v in by_text.values() if len(v) > 1)
    if shared != sorted(SAME_TEXT):
        out.append('the questions that share a text should be the three pairs of the "Same Text" tab; found %s' % shared)
    for a, b in SAME_TEXT:
        qa, qb = [next((q for q in rq if q['where'] == x), None) for x in (a, b)]
        if qa and qb and (qa['skill_id'] == qb['skill_id'] or qa['under'] != qb['under']):
            out.append('%s and %s: the two questions on one text should test different skills and show the same text' % (a, b))
    if items.get('skill_order') != [a for a, _ in AREAS]:
        out.append('the My Answers rows should be the six kinds of question in the order of this checker')
    # the books
    lit = items.get('lit') or {}
    if {k: v.get('gut') for k, v in lit.items()} != LIT:
        out.append('the table of sources should list these books and no others: %s' % LIT)
    snips = [tuple(s) for s in items.get('snippets') or []]
    quote = next((q for q in rq if q['skill_id'] == QU), None)
    if quote and sorted(snips) != sorted(('austen', flat(shown(c)).strip('"')) for c in quote['choices']):
        out.append('the quotations checked against the book should be the four choices of the quotation question')
    # the displays that stand outside a question
    free = items.get('figs') or []
    if len(free) != len(FREE_FIGS) or not all(same_fig(r, FIGS[n]) for r, n in zip(free, FREE_FIGS)):
        out.append('the displays outside the questions differ from this checker\'s copies (%s)' % ', '.join(FREE_FIGS))
    # quick items
    labels = {m['label'] for m in items.get('mistakes', {}).values()}
    quick = {q['where'].split()[-1]: q for q in items['quick']}
    if set(quick) != set(QUICK):
        out.append('quick items differ from this checker: %s' % sorted(set(quick) ^ set(QUICK)))
    for sid, q in quick.items():
        if sid in QUICK:
            check_quick(sid, q, labels, out)
    named = Counter(q['choices'][q['ans']] for q in items['quick'] if q['kind'] == 'Name the type' and q['ans'] < len(q['choices']))
    if set(named) != set(TYPES) or max(named.values()) > 3:
        out.append('the "name the type" items should have each of the six kinds as an answer, and none more than three times: %s' % dict(named))
    for a, b, c in (('skB1', 'skB2', 'skB3'), ('skB4', 'skB5', 'skB6')):
        if all(x in quick for x in (a, b, c)):
            if not (set(quick[a]['choices']) == set(quick[b]['choices']) == set(quick[c]['choices'])):
                out.append('%s to %s: the three questions about one text offer the same three statements' % (a, c))
            if len({quick[x]['choices'][quick[x]['ans']] for x in (a, b, c) if quick[x]['ans'] < len(quick[x]['choices'])}) != 3:
                out.append('%s to %s: each statement answers one of the three questions' % (a, c))
    worded = [q for q in items['quick'] if q['kind'] != 'Name the type' and q['ans'] < len(q['choices'])]
    longest = sum(1 for q in worded if strictly_longest(q))
    if longest * 3 > len(worded) + 2:
        out.append('quick choices: the answer is the longest choice in %d of %d items' % (longest, len(worded)))
    for kind in set(QUICK_KIND.values()):
        got = [q['ans'] for q in items['quick'] if q['kind'] == kind]
        if got and max(got.count(a) for a in set(got)) * 2 > len(got) + 1:
            out.append('quick items, %s: one position is the answer in more than half of the items' % kind.lower())
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != set(TAUGHT_TAB) or any(taught[s].get('tab') != TAUGHT_TAB[s] for s in TAUGHT_TAB if s in taught):
        out.append('the one skill this sheet teaches is %s, on the tab "name"' % NAME)
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    if set(items.get('skills', {}).values()) != SKILL_IDS:
        out.append('the table of skills differs from this checker: %s' % sorted(set(items.get('skills', {}).values()) ^ SKILL_IDS))
    table = {m['id'] for m in items.get('mistakes', {}).values()}
    if table != MISTAKE_IDS:
        out.append('the mistake table differs from the list of this checker: %s' % sorted(table ^ MISTAKE_IDS))
    if any('wrong' in (m['label'] + ' ' + m['means']).lower() for m in items.get('mistakes', {}).values()):
        out.append('a mistake label or its meaning says "wrong"')
    return out


# ------------------------------------------------------------------ the built page
def visible(page):
    s = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', page, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))


def ems(fragment):
    """Words set in italics inside a reason: they are quotations and must be in the text, the choices or the display."""
    return [bare(m) for m in re.findall(r'<em>(.*?)</em>', fragment, flags=re.S)]


def quoted_ok(fragment, source, where, out):
    src = bare(source).lower()
    for e in ems(fragment):
        if e.lower().strip('.,;:?!') not in src and e.lower() not in src:
            out.append('%s: the reason quotes words that are not in the text, the choices or the display: %r' % (where, e))


def read_figs(page):
    """Every table and graph of the page as a student sees it: the cells of a table, and for a graph the value of each
    bar and point, read against the labels of the axis."""
    out = []
    for piece in re.split(r'(?=<div class="fig" data-fig=")', page)[1:]:
        m = re.match(r'<div class="fig" data-fig="(\w+)"><div class="fig-title">(.*?)</div>', piece, flags=re.S)
        if not m:
            out.append({'type': '?'})
            continue
        f = {'type': m.group(1), 'title': bare(m.group(2))}
        kk = re.match(r'.*?</div><div class="fig-key">(.*?)</div>', piece[:piece.find('<svg viewBox="0 0 340')] if '<svg viewBox="0 0 340' in piece else '', flags=re.S)
        f['key'] = [bare(x) for x in re.findall(r'<span>(.*?)</span>', kk.group(1), flags=re.S)] if kk else []
        if f['type'] == 'table':
            tb = re.search(r'<table class="fig-table">(.*?)</table>', piece, flags=re.S)
            body = tb.group(1) if tb else ''
            f['heads'] = [bare(x) for x in re.findall(r'<th scope="col">(.*?)</th>', body, flags=re.S)]
            f['rows'] = [[bare(x) for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in re.findall(r'<tr>(.*?)</tr>', body.split('</thead>')[-1], flags=re.S)]
            nn = re.match(r'.*?</table></div><p class="fig-note">(.*?)</p>', piece, flags=re.S)
            f['note'] = bare(nn.group(1)) if nn else ''
            out.append(f)
            continue
        sv = re.search(r'<svg viewBox="0 0 340 [\d.]+" role="img" aria-label="[^"]*">(.*?)</svg>', piece, flags=re.S)
        svg = sv.group(1) if sv else ''
        ticks = [(float(y) - 4, float(t.replace(',', ''))) for y, t in re.findall(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end">([^<]*)</text>', svg)]
        f['yticks'] = [t for _, t in ticks]
        (y0, v0), (y1, v1) = (ticks[0], ticks[-1]) if len(ticks) > 1 else ((0, 0), (1, 1))
        val = lambda y: v0 + (y0 - y) * (v1 - v0) / (y0 - y1)
        labs = {}
        for x, y, t in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" text-anchor="middle">([^<]*)</text>', svg):
            labs.setdefault(float(x), []).append(H.unescape(t))
        f['xlabels'] = [(x, ' '.join(parts)) for x, parts in sorted(labs.items())]
        f['axes'] = [H.unescape(t) for t in re.findall(r'<text class="fg-ax"[^>]*>([^<]*)</text>', svg)]
        if f['type'] == 'bar':
            f['bars'] = [(int(s), float(x), val(float(base) - float(v) - float(r))) for s, x, base, v, r in
                         re.findall(r'<path class="fg-b(\d)" d="M([\d.]+) ([\d.]+) v-([\d.]+) a([\d.]+) ', svg)]
        else:
            f['lines'] = [[(float(a), val(float(b))) for a, b in (pt.split(',') for pt in pts.split())] for pts in re.findall(r'<polyline points="([^"]+)"', svg)]
        out.append(f)
    return out


def steps(lo, hi, step):
    out, v = [], lo
    while v <= hi + 1e-9:
        out.append(float(v))
        v += step
    return out


def fig_problems(seen, fig):
    """How one display of the page differs from this checker's copy; an empty list when it does not."""
    out = []
    if seen.get('type') != fig['type'] or flat(seen.get('title', '')) != flat(fig['title']):
        return ['is a %s titled %r' % (seen.get('type'), seen.get('title'))]
    if fig['type'] == 'table':
        if seen['heads'] != [flat(h) for h in fig['heads']]:
            out.append('the heads of the columns differ')
        if seen['rows'] != [[flat(printed(c)) for c in r] for r in fig['rows']]:
            out.append('a cell differs')
        if seen['note'] != fig['note']:
            out.append('the note under the table differs')
        return out
    lo, hi, step = fig['ymin'], fig['ymax'], fig['step']
    tol = (hi - lo) * 0.005
    if seen['yticks'] != steps(lo, hi, step):
        out.append('the labels of the vertical axis differ')
    if seen['axes'] != [fig['ylabel']] + ([fig['xlabel']] if fig['xlabel'] else []):
        out.append('the titles of the axes differ')
    names = [n for n, _, _ in fig['series']]
    if seen['key'] != (names if len(names) > 1 else []):
        out.append('the key differs')
    want_x = fig['cats'] if fig['type'] == 'bar' else fig['xs']
    if [t for _, t in seen['xlabels']] != want_x:
        out.append('the labels along the bottom differ')
        return out
    xs = [x for x, _ in seen['xlabels']]
    if fig['type'] == 'bar':
        want = [(si, ci, vals[ci]) for ci in range(len(want_x)) for si, (_, _, vals) in enumerate(fig['series'])]
        if len(seen['bars']) != len(want):
            out.append('the number of bars differs')
        elif any(s != si or abs(v - val) > tol or abs(x - xs[ci]) > 45 for (s, x, v), (si, ci, val) in zip(seen['bars'], want)):
            out.append('a bar is not at the height the data give it')
    else:
        if len(seen['lines']) != len(fig['series']):
            out.append('the number of lines differs')
        for line, (_, _, vals) in zip(seen['lines'], fig['series']):
            if len(line) != len(vals) or any(abs(x - xs[i]) > 0.3 or abs(v - vals[i]) > tol for i, (x, v) in enumerate(line)):
                out.append('a point is not where the data put it')
    return out


def text_ok(block, q, where, out):
    """The text of a question as the page shows it: the words of the items file, the underline, the two labels of a pair."""
    boxes = re.findall(r'<div class="txt hl-zone( pair| poem)?">(.*?)</div>', block, flags=re.S)
    if len(boxes) != 1:
        out.append('%s: the page should show one text box' % where)
        return
    cls, box = boxes[0]
    want_u = 1 if q['where'] in UNDERLINED else 0
    if q['textkind'] == 'pair':
        if cls != ' pair' or box.count('<p class="tx-lab">Text 1</p>') != 1 or box.count('<p class="tx-lab tx-two">Text 2</p>') != 1:
            out.append('%s: the page should show the two texts in one box, labeled Text 1 and Text 2' % where)
            return
        first, second = box.split('<p class="tx-lab tx-two">Text 2</p>')
        if first.count('<u>') != want_u or second.count('<u>'):
            out.append('%s: %s' % (where, 'one part of Text 1 should be underlined' if want_u else 'nothing should be underlined'))
        vis = [bare(x) for x in (first.replace('Text 1', '', 1), second)]
        for i in (0, 1):
            if flat(q['texts'][i]) != vis[i]:
                out.append('%s: Text %d on the page differs from the items file' % (where, i + 1))
    else:
        if cls != (' poem' if q['textkind'] == 'poem' else ''):
            out.append('%s: the text box is of the wrong kind' % where)
        intro = re.search(r'<p class="rq-intro">(.*?)</p>', box, flags=re.S)
        if bool(intro) != bool(q['intro']) or (intro and bare(intro.group(1)) != flat(q['intro'])):
            out.append('%s: the line that names the book differs from the items file' % where)
        body = re.sub(r'<p class="rq-intro">.*?</p>', '', box, flags=re.S)
        if body.count('<u>') != want_u:
            out.append('%s: %s' % (where, 'one part of the text should be underlined' if want_u else 'nothing should be underlined'))
        vis = bare(re.sub(r'<br>|</p>', ' ', body))
        if vis != flat(re.sub(r'_{3,}', '', q['text'])):
            out.append('%s: the text on the page differs from the items file' % where)
        if (q['text'].rstrip().endswith(BLANK)) != ('<span class="blank">' in body):
            out.append('%s: the blank on the page and in the items file differ' % where)
    if want_u:
        u = re.search(r'<u>(.*?)</u>', box, flags=re.S)
        if not u or bare(u.group(1)) != flat((q.get('under') or [''])[0]):
            out.append('%s: the underlined words differ from the items file' % where)
    if bool(q.get('fig')) != ('<div class="fig" data-fig="' in block):
        out.append('%s: the display is missing, or a display was added' % where)


def check_lis(body, ans, q, where, out):
    lis = re.findall(r'<li class="lq-c hl-zone"((?: data-m="[^"]*" data-lab="[^"]*")?) data-note="([^"]*)"', body)
    if len(lis) != 4:
        out.append('%s: needs four choices' % where)
        return
    src = q['text'] + ' ' + ' '.join(q['choices']) + ' ' + q['stem'] + ' ' + (q.get('fig') or {}).get('words', '') + ' ' + (q.get('intro') or '')
    for j, (extra, note) in enumerate(lis):
        mm = re.search(r'data-m="([^"]*)"', extra)
        if (j == ans) == bool(mm):
            out.append('%s: choice %s should %s a mistake label' % (where, 'ABCD'[j], 'not carry' if mm else 'carry'))
        elif mm and mm.group(1) != q['tag_ids'][j]:
            out.append('%s: choice %s carries a different label from the items file' % (where, 'ABCD'[j]))
        if len(H.unescape(note)) < 20:
            out.append('%s: choice %s has no note' % (where, 'ABCD'[j]))
        quoted_ok(H.unescape(note), src, where, out)
    vis = bare(body)
    for c in q['choices']:
        if flat(shown(c)) not in vis:
            out.append('%s: a choice of the items file is not on the page: %r' % (where, shown(c)[:40]))
    if bare(q['stem']) not in vis:
        out.append('%s: the question of the items file is not on the page' % where)


def check_page(page, items):
    out = []
    m = re.search(r'var KEY\s*=\s*(\[.*?\]);', page, flags=re.S)
    key = json.loads(m.group(1)) if m else []
    if ''.join('ABCD'[k['ans']] for k in key) != PRACTICE:
        out.append('page: the scoring key is not %s' % PRACTICE)
    if [k.get('skill') for k in key] != [AREA_OF[s] for s in PRACTICE_SKILL]:
        out.append('page: the kinds of question in the scoring key differ from this checker')
    if not all(k.get('place') in TEXT_KINDS for k in key):
        out.append('page: a question in the scoring key has no type of text')
    m = re.search(r'var SKILL_ORDER\s*=\s*(\[.*?\]);', page, flags=re.S)
    if not m or json.loads(m.group(1)) != [a for a, _ in AREAS]:
        out.append('page: the rows of My Answers are not the six kinds of question in order')
    P = [q for q in items['rq'] if q['group'] == 'practice']
    blocks = re.split(r'(?=<div class="q rq" id="q\d+")', page)[1:]
    if len(blocks) != len(PRACTICE):
        out.append('page: found %d practice questions' % len(blocks))
    for i, b in enumerate(blocks[:len(PRACTICE)]):
        n = i + 1
        b = b.split('<div class="submit-row">')[0]
        head = re.match(r'<div class="q rq" id="q(\d+)" data-skill="([^"]+)"', b)
        if not head or int(head.group(1)) != n or head.group(2) != PRACTICE_SKILL[i]:
            out.append('page Q%d: number or skill tag differs' % n)
        labs = re.findall(r'<label class="choice" id="c%d_(\d)"((?: data-m="[^"]*" data-lab="[^"]*")?)>' % n, b)
        if [x[0] for x in labs] != list('0123'):
            out.append('page Q%d: needs choices 0 to 3' % n)
            continue
        for j, (_, extra) in enumerate(labs):
            mm = re.search(r'data-m="([^"]*)" data-lab="([^"]*)"', extra)
            if (j == 'ABCD'.index(PRACTICE[i])) == bool(mm):
                out.append('page Q%d: choice %s should %s a mistake label' % (n, 'ABCD'[j], 'not carry' if mm else 'carry'))
            elif mm and (mm.group(1) not in MISTAKE_IDS or not mm.group(2)):
                out.append('page Q%d: choice %s has an unknown mistake label' % (n, 'ABCD'[j]))
            elif mm and i < len(P) and mm.group(1) != P[i]['tag_ids'][j]:
                out.append('page Q%d: choice %s carries a different label from the items file' % (n, 'ABCD'[j]))
        rows = re.findall(r'<div class="each-row( each-ok)?" data-i="(\d)">', b)
        if [r[1] for r in rows] != list('0123') or [bool(r[0]) for r in rows] != [j == 'ABCD'.index(PRACTICE[i]) for j in range(4)]:
            out.append('page Q%d: the reasons shown after scoring do not line up with the key' % n)
        if len(re.findall(r'name="q%d" value="\d"' % n, b)) != 4:
            out.append('page Q%d: needs four answer buttons' % n)
        if i < len(P):
            text_ok(b, P[i], 'page Q%d' % n, out)
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem'] + ' ' + (P[i].get('fig') or {}).get('words', '') + ' ' + (P[i].get('intro') or '')
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
            vis = bare(b)
            for c in P[i]['choices']:
                if flat(shown(c)) not in vis:
                    out.append('page Q%d: a choice of the items file is not on the page: %r' % (n, shown(c)[:40]))
            if bare(P[i]['stem']) not in vis:
                out.append('page Q%d: the question of the items file is not on the page' % n)
    # lesson and exit questions: the answer a tap is checked against, and a note on every choice
    lesson = [q for q in items['rq'] if q['group'] == 'lesson']
    lq = re.findall(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)" data-skill="([^"]+)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(lq) != len(lesson):
        out.append('page: found %d lesson questions' % len(lq))
    for q, (a, sk, body) in zip(lesson, lq):
        if 'ABCD'[int(a)] != LESSON.get(q['where']) or sk != LESSON_SKILL.get(q['where']):
            out.append('page, %s: answer or skill differs from this checker' % q['where'])
        check_lis(body, int(a), q, 'page, ' + q['where'], out)
        text_ok(body, q, 'page, ' + q['where'], out)
    ex = [q for q in items['rq'] if q['group'] == 'exit']
    eq = re.findall(r'<div class="lq exitq rexit" id="exit(\d)" data-ans="(\d)" data-skill="([^"]+)" data-why="([^"]*)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(eq) != len(EXIT):
        out.append('page: found %d exit questions' % len(eq))
    for i, (num_, a, sk, why, body) in enumerate(eq[:len(EXIT)]):
        if int(num_) != i + 1 or 'ABCD'[int(a)] != EXIT[i] or sk != EXIT_SKILL[i] or len(why) < 20:
            out.append('page, exit %d: answer, skill or explanation differs from this checker' % (i + 1))
        if i < len(ex):
            check_lis(body, int(a), ex[i], 'page, exit %d' % (i + 1), out)
            text_ok(body, ex[i], 'page, exit %d' % (i + 1), out)
    # the pairs of texts, the underlines and the displays of the whole page
    n_pairs = sum(1 for q in items['rq'] if q['textkind'] == 'pair')
    boxes = page.count('<div class="txt hl-zone pair">')
    if boxes != n_pairs or page.count('<p class="tx-lab">Text 1</p>') != boxes or page.count('<p class="tx-lab tx-two">Text 2</p>') != boxes:
        out.append('page: expected %d pairs of texts, each labeled Text 1 and Text 2; found %d' % (n_pairs, boxes))
    if page.count('<u>') != len(UNDERLINED) + 1:
        out.append('page: expected %d underlined parts (one for each question that has one, and one in Set D of Skill Practice), found %d' % (len(UNDERLINED) + 1, page.count('<u>')))
    seen = read_figs(page)
    if len(seen) != len(PAGE_FIGS):
        out.append('page: expected %d tables and graphs, found %d' % (len(PAGE_FIGS), len(seen)))
    for s, name in zip(seen, PAGE_FIGS):
        for p in fig_problems(s, FIGS[name]):
            out.append('page, display "%s": %s' % (name, p))
    # quick items
    found = {}
    for sk, cls, sid, a in re.findall(r'<div data-skill="([^"]+)" class="sk (tapq|jumpq chooseq)" id="(\w+)" data-ans="(\d)"', page):
        found[sid] = (int(a), sk)
    if found != QUICK:
        diff = sorted(k for k in set(found) | set(QUICK) if found.get(k) != QUICK.get(k))
        out.append('page: quick items differ from this checker: %s' % diff)
    # the labels the results count, the words, the links
    mm = re.search(r'var MISS\s*=\s*(\{.*?\});', page, flags=re.S)
    miss = json.loads(mm.group(1)) if mm else {}
    labs = {H.unescape(x) for x in re.findall(r'data-lab="([^"]+)"', page)}
    if not labs or labs - set(miss):
        out.append('page: a label on a choice has no meaning in the results table: %s' % sorted(labs - set(miss)))
    ids = set(re.findall(r'data-m="([^"]*)"', page))
    if not ids <= MISTAKE_IDS:
        out.append('page: a choice carries a mistake id that is not in the list: %s' % sorted(ids - MISTAKE_IDS))
    text = visible(page)
    if '\u2014' in text:
        at = text.index('\u2014')
        out.append('page: an em dash in the copy: ...%s...' % ' '.join(text[max(0, at - 40):at + 30].split()))
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + list(miss) + list(miss.values())
    later = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    if '\u2014' in later:
        out.append('page: an em dash in a label, a note or an explanation')
    # the poem and the quotations keep the punctuation of their books; the copy of this sheet has no exclamation point
    ours = visible(re.sub(r'<div class="txt hl-zone[^"]*"><p class="rq-intro">.*?</div>', ' ', page, flags=re.S)) + ' ' + later
    for word in (r'\btraps?\b', r'\breal SAT\b', r'\bwrong\b', r'\bgauntlet\b', r'\btricks?\b', r'!(?=[\s"\u201d]|$)'):
        hits = [h for h in re.finditer(word, ours, flags=re.I)]
        if hits:
            out.append('page: wording to reread (%s): ...%s...' % (word, ' '.join(ours[max(0, hits[-1].start() - 40):hits[-1].end() + 30].split())))
    links = {l for l in re.findall(r'href="(https?://[^"]+)"', page) if not l.startswith(('https://api.fontshare.com/', 'https://fonts.googleapis.com/'))}
    if 'href="../../index.html"' not in page:
        out.append('page: the link back to the library is missing')
    if links != LINKS:
        out.append('page: links differ from the expected list: %s' % sorted(links ^ LINKS))
    for need in ('id="timerVal"', 'id="keyBody"', 'id="skillRows"', 'id="placeRows"', 'id="missRows"', 'id="skScore"', 'id="ruleBox"', 'id="scoreBody"'):
        if need not in page:
            out.append('page: missing %s' % need)
    if FOOTER not in bare(page.split('<footer')[-1] if '<footer' in page else page):
        out.append('page: the footer should say which texts are ours, that the displays are made up, and that the poem and story excerpts are in the public domain')
    return out


# ------------------------------------------------------------------ planted errors
def other_skill(s):
    """A skill of another kind of question."""
    order = [MI, PW, SU, TK, FL, RESP]
    area = AREA_OF.get(s)
    return next(x for x in order if AREA_OF[x] != area)


def planted(page, items):
    made = caught = 0
    missed = []

    def try_items(name, fn, expect=None):
        nonlocal made, caught
        it = copy.deepcopy(items)
        if fn(it) is False:
            return
        made += 1
        found = check_items(it)
        if found and (expect is None or any(expect in m for m in found)):
            caught += 1
        else:
            missed.append(name)

    def try_page(name, a, b, count=1):
        nonlocal made, caught
        made += 1
        if page.count(a) < 1:
            missed.append(name + ' (could not plant)')
            return
        if check_page(page.replace(a, b, count) if count else page.replace(a, b), items):
            caught += 1
        else:
            missed.append(name)

    def try_damaged(name, damaged):
        nonlocal made, caught
        made += 1
        if damaged != page and check_page(damaged, items):
            caught += 1
        else:
            missed.append(name)

    def retag(it, qi, old, new):
        x = it['rq'][qi]
        if not set(old) & set(x['tag_ids']):
            return False
        x['tag_ids'] = [new if t in old else t for t in x['tag_ids']]

    def set_text(it, qi, text):
        x = it['rq'][qi]
        x['text'] = text

    for qi, q in enumerate(items['rq']):
        w = q['where']
        other = (q['ans'] + 1) % 4
        sk = q['skill_id']
        stem = bare(q['stem'])

        def move_key(it, qi=qi, other=other):
            x = it['rq'][qi]
            x['tags'][x['ans']], x['tags'][other] = x['tags'][other], 'ok'
            x['tag_ids'][x['ans']], x['tag_ids'][other] = x['tag_ids'][other], 'ok'
            x['ans'] = other
        try_items(w + ': key moved', move_key, expect='this checker says')
        try_items(w + ': second answer marked', lambda it, qi=qi, other=other: it['rq'][qi]['tags'].__setitem__(other, 'ok'))
        try_items(w + ': reason removed', lambda it, qi=qi, other=other: it['rq'][qi]['reasons'].__setitem__(other, ''))
        try_items(w + ': proof not in text', lambda it, qi=qi: it['rq'][qi]['proof'].__setitem__(0, it['rq'][qi]['proof'][0] + ' indeed'))
        try_items(w + ': skill changed', lambda it, qi=qi: it['rq'][qi].__setitem__('skill_id', other_skill(it['rq'][qi]['skill_id'])), expect='skill is')
        try_items(w + ': duplicate choice', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][(other + 1) % 4]))
        try_items(w + ': unknown tag', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'too-wide'))
        try_items(w + ': an older mistake id', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'reversed'))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        try_items(w + ': difficulty removed', lambda it, qi=qi: it['rq'][qi].pop('difficulty'))
        try_items(w + ': type of text changed', lambda it, qi=qi: it['rq'][qi].__setitem__(
            'kind', 'Fiction' if it['rq'][qi]['kind'] != 'Fiction' else 'Science'), expect='type of text')
        try_items(w + ': a dollar sign in a reason', lambda it, qi=qi, other=other: it['rq'][qi]['reasons'].__setitem__(other, it['rq'][qi]['reasons'][other] + ' It cost $5.'))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
        # the question of another kind
        swap = MAIN_Q if stem != MAIN_Q else PURPOSE_Q
        try_items(w + ': the question of another skill', lambda it, qi=qi, swap=swap: it['rq'][qi].__setitem__('stem', swap))
        # the underline
        if w in UNDERLINED:
            try_items(w + ': the underline removed', lambda it, qi=qi: it['rq'][qi].__setitem__('under', []))
            try_items(w + ': the underline is not in the text', lambda it, qi=qi: it['rq'][qi].__setitem__('under', ['Words that the text does not have.']))
        else:
            try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [' '.join(it['rq'][qi]['text'].split()[:6])]))
        if w in UNDERLINED and w not in CARRIED:
            try_items(w + ': the question no longer says underlined', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].replace('underlined ', '')))
        # the text
        if q['textkind'] == 'pair':
            try_items(w + ': only one text', lambda it, qi=qi: it['rq'][qi].__setitem__('texts', it['rq'][qi]['texts'][:1]))
            try_items(w + ': stored text out of step with the two texts', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' More.'))
            try_items(w + ': Text 2 too short', lambda it, qi=qi: (it['rq'][qi].__setitem__('texts', [it['rq'][qi]['texts'][0], ' '.join(it['rq'][qi]['texts'][1].split()[:20])]),
                                                                    it['rq'][qi].__setitem__('text', ' '.join(it['rq'][qi]['texts']))) and None)

            def one_side(it, qi=qi, side=0):
                x = it['rq'][qi]
                keep = [p for p in x['proof'] if flat(p) in flat(x['texts'][side])]
                if not keep or len(keep) == len(x['proof']):
                    return False
                x['proof'] = keep
            try_items(w + ': proof from Text 1 alone', lambda it, qi=qi: one_side(it, qi, 0))
            try_items(w + ': proof from Text 2 alone', lambda it, qi=qi: one_side(it, qi, 1))
        else:
            try_items(w + ': text too long', lambda it, qi=qi: set_text(it, qi, 'And so on ' * 45 + it['rq'][qi]['text']), expect='words')
            try_items(w + ': set as two texts', lambda it, qi=qi: it['rq'][qi].__setitem__('textkind', 'pair'))
        if not q['src']:
            try_items(w + ': a source named', lambda it, qi=qi: it['rq'][qi].__setitem__('src', 'burnett'), expect='source is')
        else:
            try_items(w + ': the line that names the book removed', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', ''))
            try_items(w + ': another book named as the source', lambda it, qi=qi: it['rq'][qi].__setitem__('src', 'austen'), expect='source is')
        # the blank and the form of the choices
        if q['text'].rstrip().endswith(BLANK):
            try_items(w + ': the blank removed', lambda it, qi=qi: set_text(it, qi, it['rq'][qi]['text'].rstrip().rstrip('_').rstrip() + ' more.'), expect='blank')
            try_items(w + ': a choice that begins with a capital', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other][:1].upper() + it['rq'][qi]['choices'][other][1:]), expect='lower case')
        else:
            try_items(w + ': a blank added', lambda it, qi=qi: set_text(it, qi, it['rq'][qi]['text'] + ' ' + BLANK * 2), expect='blank')
        if sk in PURPOSE:
            try_items(w + ': a purpose choice that does not begin "To"', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, 'It ' + it['rq'][qi]['choices'][other][3:]), expect='begins "To"')
            try_items(w + ': a purpose choice with a period', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other] + '.'), expect='begins "To"')
        elif sk in FUNCTION_Q or sk == ST:
            try_items(w + ': a function choice that does not begin "It"', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, 'To ' + it['rq'][qi]['choices'][other][3:]), expect='begins "It"')
            if sk == ST:
                try_items(w + ': a structure choice with one move', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                    other, it['rq'][qi]['choices'][other].split(', then ')[0] + '.'), expect='two moves')
        elif sk == QU:
            try_items(w + ': a choice that is not a quotation', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other].strip('"')), expect='is a quotation')
            try_items(w + ': a quotation that was not checked against the book', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, '"I am never so happy as when I am dancing."'), expect='quotations checked against the book')
            try_items(w + ': a quotation tagged as the opposite', lambda it, qi=qi: retag(it, qi, {OFF}, OPP), expect='off the claim')
        elif not q['text'].rstrip().endswith(BLANK) and (sk not in DETAIL or q['choices'][0].endswith('.')):
            try_items(w + ': a choice without its period', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(
                other, it['rq'][qi]['choices'][other].rstrip('.')), expect='full sentence')
        # the rules of each kind
        if sk in MAIN:
            try_items(w + ': no choice that is too narrow', lambda it, qi=qi: retag(it, qi, {NARROW}, 'text.not-in-text'), expect='too narrow')
        if sk in EVIDENCE:
            try_items(w + ': no choice that does the opposite', lambda it, qi=qi: retag(it, qi, {OPP}, 'text.not-in-text'), expect='does the opposite')
            try_items(w + ': no choice that is off the claim', lambda it, qi=qi: retag(it, qi, {OFF}, 'text.not-in-text'), expect='off the claim')
            try_items(w + ': support and weaken traded', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'stem', it['rq'][qi]['stem'].replace('support', 'WEAKEN').replace('weaken', 'support').replace('WEAKEN', 'weaken')), expect='most directly')
        if sk in DATA:
            name, tests = Q[w]
            for j in range(4):
                digits = re.findall(r'\d+', shown(q['choices'][j]))
                if digits:
                    def bump(it, qi=qi, j=j, dgt=digits[-1]):
                        c = it['rq'][qi]['choices'][j]
                        at = c.rindex(dgt)
                        it['rq'][qi]['choices'][j] = c[:at] + str(int(dgt) + 7) + c[at + len(dgt):]
                    try_items('%s: a number of choice %s changed' % (w, 'ABCD'[j]), bump, expect='truth test does not use')
            t_true = next(j for j in range(4) if q['tag_ids'][j] in (OFF, TASK))
            t_false = q['tag_ids'].index(ROW)
            try_items(w + ': a true choice tagged as a misread row', lambda it, qi=qi, j=t_true: it['rq'][qi]['tag_ids'].__setitem__(j, ROW), expect='finds it true')
            try_items(w + ': a false choice tagged as off the claim', lambda it, qi=qi, j=t_false: it['rq'][qi]['tag_ids'].__setitem__(j, OFF), expect='finds it false')
            try_items(w + ': a data choice tagged not in the text', lambda it, qi=qi, j=t_true: it['rq'][qi]['tag_ids'].__setitem__(j, 'text.not-in-text'), expect='a data choice that misses')
            try_items(w + ': the display removed', lambda it, qi=qi: it['rq'][qi].__setitem__('fig', None))
            try_items(w + ': the title of the display changed', lambda it, qi=qi: it['rq'][qi]['fig'].__setitem__('title', it['rq'][qi]['fig']['title'] + ' Again'), expect='differs from this checker')

            def cell(it, qi=qi):
                d = it['rq'][qi]['fig']['data']
                if 'rows' in d:
                    d['rows'][0][1] = str(int(d['rows'][0][1]) + 1)
                else:
                    d['series'][0][1][0] += 2
            try_items(w + ': a value of the display changed', cell, expect='differs from this checker')
            try_items(w + ': table and graph traded in the question', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'stem', it['rq'][qi]['stem'].replace('table', 'GRAPH').replace('graph', 'table').replace('GRAPH', 'graph')), expect='the display is a')
        else:
            try_items(w + ': a display added', lambda it, qi=qi: it['rq'][qi].__setitem__('fig', {'type': 'table', 'title': 'T', 'data': {}, 'words': ''}), expect='has a table or a graph')
        if sk == NS:
            try_items(w + ': no choice that goes too far', lambda it, qi=qi: retag(it, qi, {STRONGT}, 'text.not-in-text'), expect='goes too far')
        if sk == LC:
            try_items(w + ': no choice that reads the link as a cause', lambda it, qi=qi: retag(it, qi, {CAUSE}, 'text.not-in-text'), expect='link as a cause')
        if sk == AGREE:
            try_items(w + ': no choice that only one author holds', lambda it, qi=qi: retag(it, qi, {OTHER}, 'text.not-in-text'), expect='only one author')
        if sk == PART:
            try_items(w + ': the answer loses its "but"', lambda it, qi=qi: it['rq'][qi]['choices'].__setitem__(
                it['rq'][qi]['ans'], it['rq'][qi]['choices'][it['rq'][qi]['ans']].replace(' but ', ' and ')), expect='joined by "but"')

            def two_buts(it, qi=qi):
                x = it['rq'][qi]
                others = [j for j in range(4) if ' but ' in x['choices'][j] and j != x['ans']]
                for j in others[:max(1, len(others) - 1)]:
                    x['choices'][j] = x['choices'][j].replace(' but ', ' and ')
            try_items(w + ': fewer than three choices with "but"', two_buts, expect='at least three choices with "but"')
        if sk in (RESP, PART):
            try_items(w + ': the question names someone who is not in Text 2', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'stem', re.sub(r'how would .+? most likely', 'how would Okonkwo (Text 2) most likely', bare(it['rq'][qi]['stem']), count=1)), expect='does not name them')
        if sk == RESP:
            try_items(w + ': no choice that gets the link backward', lambda it, qi=qi: retag(it, qi, {OPP}, 'text.not-in-text'), expect='link backward')
        if STRONGT in q['tag_ids']:
            def soften(it, qi=qi):
                x = it['rq'][qi]
                j = x['tag_ids'].index(STRONGT)
                x['choices'][j] = ('it changed a little over the following years.' if x['choices'][j][:1].islower()
                                   else 'To describe a small change' if x['choices'][j].startswith('To ') else 'It changed a little over the following years.')
            try_items(w + ': a too-strong choice with no strong word', soften, expect='no strong word')
        if OTHER not in q['tag_ids'] and sk not in PAIRS:
            try_items(w + ': a label that belongs to two texts', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, OTHER), expect='belongs to a question about two texts')

        def lone_hedge(it, qi=qi):
            x = it['rq'][qi]
            x['choices'] = [HEDGE.sub('does', c) for c in x['choices']]
            a = x['choices'][x['ans']]
            x['choices'][x['ans']] = (a[:-1] if a.endswith('"') else a.rstrip('.')) + ', or so it may be' + ('"' if a.endswith('"') else '' if a.startswith('To ') else '.')
        try_items(w + ': the answer is the only cautious choice', lone_hedge, expect='only choice with a cautious word')
        try_items(w + ': reuses a subject of an earlier sheet', lambda it, qi=qi: set_text(it, qi, it['rq'][qi]['text'].replace(' ', ' QWERTY ', 1)), expect='reuses a subject')

    def no_firm_answers(it):
        for x in it['rq']:
            x['choices'][x['ans']] = STRONG.sub('some', x['choices'][x['ans']])
    try_items('no answer uses a strong word', no_firm_answers, expect='strong words: only')

    def lone_mild_answers(it):
        for x in it['rq']:
            for j in range(4):
                if j != x['ans'] and not STRONG.search(x['choices'][j]):
                    x['choices'][j] = x['choices'][j].replace(' the ', ' all ', 1).replace(' a ', ' no ', 1).replace(' to ', ' only to ', 1) + (' (always)' if not STRONG.search(x['choices'][j].replace(' the ', ' all ', 1).replace(' a ', ' no ', 1).replace(' to ', ' only to ', 1)) else '')
    try_items('the answer is the only choice without a strong word in most questions', lone_mild_answers, expect='the only choice without a strong word')

    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                a = x['choices'][x['ans']]
                x['choices'][x['ans']] = a.rstrip('.') + ', and that is the point the text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the longest choice', lambda it, g=g: pad_answers(it, g), expect='the longest choice')

    def cut_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j].rstrip('.') + ', and that is the point the text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the shortest choice', lambda it, g=g: cut_answers(it, g), expect='the shortest choice')

    def pad_quick(it):
        for x in it['quick']:
            if x['kind'] != 'Name the type':
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ' and that is the point the line goes on to make.'
    try_items('quick choices: every answer made the longest choice', pad_quick, expect='quick choices: the answer is the longest')

    def trim_other(it):
        n = 0
        for x in it['rq']:
            if x['group'] == 'practice' and n < 12:
                n += 1
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:max(12, len(x['choices'][x['ans']]) - 6 - j)].rstrip('. ') + '.'
    try_items('practice: other choices cut shorter than the answer', trim_other, expect='the longest choice')

    def all_b(it):
        for x in it['rq']:
            if x['group'] == 'practice' and x['ans'] == 2:
                x['tags'][2], x['tags'][1] = x['tags'][1], 'ok'
                x['tag_ids'][2], x['tag_ids'][1] = x['tag_ids'][1], 'ok'
                x['choices'][2], x['choices'][1] = x['choices'][1], x['choices'][2]
                x['ans'] = 1
    try_items('practice: no answer is C', all_b, expect='the answer is C in 0')
    try_items('practice: two questions traded places', lambda it: it['rq'].__setitem__(slice(12, 14), [it['rq'][13], it['rq'][12]]), expect='out of order')
    for qi, q in enumerate(items['quick']):
        w = q['where']
        sid = w.split()[-1]
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])), expect='this checker says')
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', other_skill(it['quick'][qi]['skill_id']) if it['quick'][qi]['skill_id'] != NAME else MI), expect='skill is')
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''), expect='needs an explanation')
        try_items(w + ': a note removed', lambda it, qi=qi: it['quick'][qi]['notes'].pop(sorted(it['quick'][qi]['notes'])[0]), expect='its own note')
        try_items(w + ': kind renamed', lambda it, qi=qi: it['quick'][qi].__setitem__('kind', 'Quick check'), expect='kind is')
        try_items(w + ': an option dropped', lambda it, qi=qi: it['quick'][qi]['choices'].pop() and None)
        try_items(w + ': a dollar sign in the explanation', lambda it, qi=qi: it['quick'][qi].__setitem__('why', it['quick'][qi]['why'] + ' It cost $5.'), expect='dollar')
        try_items(w + ': scored and unscored traded', lambda it, qi=qi: it['quick'][qi].__setitem__('scored', not it['quick'][qi]['scored']), expect='scored')
        try_items(w + ': the answer reworded', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(it['quick'][qi]['ans'], 'Something else'))
        if q['kind'] == 'Name the type':
            try_items(w + ': the question of another kind', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'text', ('Which choice best states the main idea of the text?' if type_of(it['quick'][qi]['text']) != 'Main idea or detail' else 'Which choice most logically completes the text?') + ' What kind of question is this?'),
                expect='key words of the question name')
            try_items(w + ': the options out of order', lambda it, qi=qi: it['quick'][qi]['choices'].reverse(), expect='four of the six kinds')
            try_items(w + ': the closing question removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace(' What kind of question is this?', '')), expect='form this checker expects')
        if q['kind'] == 'Answer this question':
            try_items(w + ': asks another question', lambda it, qi=qi: it['quick'][qi].__setitem__(
                'text', it['quick'][qi]['text'].rsplit('. Which one', 1)[0] + '. Which one is the longest sentence?'), expect='this checker expects the question')
            try_items(w + ': an option tagged not in the text', lambda it, qi=qi: it['quick'][qi]['tag_ids'].__setitem__(
                (it['quick'][qi]['ans'] + 1) % 3, 'text.not-in-text'), expect='answer a different question')
        if q['kind'] == 'Name the miss':
            try_items(w + ': an option that is not a label', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(
                (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices']), 'Too clever'), expect='label of the mistake table')
            try_items(w + ': the choice that misses removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].replace(' A choice that misses: ', ' ')), expect='form this checker expects')
        if q['kind'] == 'Quick question':
            try_items(w + ': an option with no mistake tag', lambda it, qi=qi: it['quick'][qi]['tag_ids'].__setitem__(
                (it['quick'][qi]['ans'] + 1) % 3, ''), expect='carries a mistake tag')
    try_items('the three statements of a text differ between its questions', lambda it: next(x for x in it['quick'] if x['where'].endswith('skB2'))['choices'].__setitem__(1, 'The town bought new buses last spring.'),
              expect='offer the same three statements')
    try_items('a taught skill dropped', lambda it: it['taught'].pop(NAME), expect='the one skill this sheet teaches')
    try_items('the taught skill moved to another tab', lambda it: it['taught'][NAME].__setitem__('tab', 'methods'), expect='the one skill this sheet teaches')
    try_items('a book dropped from the table of sources', lambda it: it['lit'].pop('eliot'), expect='table of sources')
    try_items('another ebook number', lambda it: it['lit']['burnett'].__setitem__('gut', 17396), expect='table of sources')
    try_items('a My Answers row dropped', lambda it: it['skill_order'].pop(), expect='My Answers rows')
    try_items('two My Answers rows traded places', lambda it: it['skill_order'].insert(0, it['skill_order'].pop()), expect='My Answers rows')
    try_items('an older id in the mistake table', lambda it: it['mistakes']['opp'].__setitem__('id', 'reversed'), expect='mistake table differs')
    try_items('a label dropped from the mistake table', lambda it: it['mistakes'].pop('author'), expect='mistake table differs')
    try_items('a mistake meaning that says wrong', lambda it: it['mistakes']['author'].__setitem__('means', 'It names the wrong author.'), expect='says "wrong"')
    try_items('two more questions share a text', lambda it: it['rq'][13].__setitem__('text', it['rq'][12]['text']), expect='share a text')
    try_items('the two questions of a "Same Text" pair on different texts', lambda it: it['rq'][4].__setitem__('text', it['rq'][4]['text'] + ' More.'), expect='share a text')
    try_items('the two questions of a "Same Text" pair on one skill', lambda it: (it['rq'][4].__setitem__('skill_id', MI), it['rq'][4].__setitem__('skill', it['rq'][3]['skill'])) and None,
              expect='should test different skills')
    try_items('a value of the Game Plan table changed', lambda it: it['figs'][0]['data']['rows'][1].__setitem__(2, '25'), expect='displays outside the questions')
    try_items('the table of Set D changed', lambda it: it['figs'][1]['data']['rows'][0].__setitem__(1, '26'), expect='displays outside the questions')
    try_items('a skill dropped from the table of skills', lambda it: it['skills'].pop('Main idea: poem'), expect='table of skills')
    try_items('a Skill Practice item left out of the report list', lambda it: it['skill'].pop(3) and None, expect='report list')
    # the page
    for i, Lr in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(Lr)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '\0', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="reading"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '\0', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.not-in-text" data-lab="Not in the text">' % (n, a))
        try_page('page Q%d: an older mistake id on a choice' % n, mm.group(0) if mm else '\0', re.sub(r'data-m="(text|data)\.', 'data-m="', mm.group(0)) if mm else '')
        start = page.index('<div class="q rq" id="q%d"' % n)
        box = re.search(r'<div class="txt hl-zone[^"]*">(?:<p class="rq-intro">.*?</p>)?(?:<p class="tx-lab">Text 1</p>)?<p[^>]*>[^<]{12}', page[start:], flags=re.S)
        try_damaged('page Q%d: the text changed' % n, page[:start] + page[start:].replace(box.group(0), box.group(0) + ' not', 1) if box else page)
        q = [x for x in items['rq'] if x['group'] == 'practice'][i]
        if q['where'] in UNDERLINED:
            at = start + page[start:].index('<u>')
            try_damaged('page Q%d: the underline removed' % n, page[:at] + page[at:].replace('<u>', '', 1).replace('</u>', '', 1))
        m = re.search(r'\{"n": %d, "ans": %d, "skill": "([^"]+)"' % (n, a), page)
        if m:
            try_page('page Q%d: counted under another row of My Answers' % n, m.group(0), m.group(0).replace(m.group(1), 'Two texts' if m.group(1) != 'Two texts' else 'Inferences'))
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    # the displays: one cell of every table, one bar, one point
    for m in list(re.finditer(r'<td>(\d+)</td>', page))[::5]:
        try_damaged('page: a cell of a table changed', page[:m.start()] + '<td>%d</td>' % (int(m.group(1)) + 1) + page[m.end():])
    m = re.search(r'<path class="fg-b0" d="M([\d.]+) ([\d.]+) v-([\d.]+) ', page)
    if m:
        try_damaged('page: a bar drawn at another height', page[:m.start()] + m.group(0).replace(' v-' + m.group(3), ' v-%.1f' % (float(m.group(3)) * 0.6)) + page[m.end():])
    m = re.search(r'<polyline points="([\d.]+),([\d.]+) ', page)
    if m:
        try_damaged('page: a point of a line moved', page[:m.start()] + '<polyline points="%s,%.1f ' % (m.group(1), float(m.group(2)) - 20) + page[m.end():])
    try_page('page: the title of a display changed', '<div class="fig-title">Visits to Two Bird Feeders in One Week</div>', '<div class="fig-title">Visits to Two Bird Feeders in One Day</div>')
    try_page('page: the title of an axis changed', 'Visitors (thousands)</text>', 'Visitors (hundreds)</text>')
    try_page('page: a head of a table changed', '<th scope="col">Quiet room</th>', '<th scope="col">Dark room</th>')
    try_page('page: a display removed', '<div class="fig" data-fig="bar">', '<div class="fig-off" data-off="bar">')
    anchor = 'Each question tests one skill.'
    try_page('page: em dash in copy', anchor, anchor + ' \u2014 all of it')
    try_page('page: the word trap', anchor, anchor + ' Avoid the trap.')
    try_page('page: the word wrong', anchor, anchor + ' Skip the wrong choices.')
    try_page('page: exclamation point', anchor, anchor[:-1] + '!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: a link to an earlier sheet removed', 'href="' + SITE + 'SAT-Reading-6-Quantitative-Evidence.html"', 'href="../../index.html"', 0)
    try_page('page: footer line changed', 'The poem and the story excerpts are from works in the public domain.', 'The poem and the story excerpts are ours.')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"The other author\'s view":', '"The other author view":')
    try_page('page: a label that says wrong', 'data-lab="Too narrow"', 'data-lab="Wrong part"', 0)
    try_page('page: a Text 2 label removed', '<p class="tx-lab tx-two">Text 2</p>', '')
    try_page('page: a Text 1 label renamed', '<p class="tx-lab">Text 1</p>', '<p class="tx-lab">Passage 1</p>')
    try_page('page: the line that names a book removed', '<p class="rq-intro">', '<p class="rq-note">')
    at = page.index('<div class="q rq" id="q4"')
    try_damaged('page: the blank of a practice question removed', page[:at] + page[at:].replace('<span class="blank"></span><span class="blank"></span>', '', 1))
    try_page('page: the rows of My Answers reordered', 'var SKILL_ORDER = ["Main idea and details", "Structure and purpose"', 'var SKILL_ORDER = ["Structure and purpose", "Main idea and details"')
    first = [q for q in items['rq'] if q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", first['text']).group(0).rstrip()
    try_page('page, %s: underline added' % first['where'], lead, '<u>' + lead[:20] + '</u>' + lead[20:])
    print('planted errors: %d made, %d caught' % (made, caught))
    for x in missed:
        print('  MISSED:', x)
    return made == caught


def main(argv):
    page = open(argv[0], encoding='utf-8').read()
    items = json.load(open(argv[1], encoding='utf-8'))
    problems = check_items(items) + check_page(page, items)
    n_rq, n_quick = len(items['rq']), len(items['quick'])
    for p in problems:
        print('PROBLEM', p)
    print('%d questions with a reason for every choice and %d quick items checked against this checker\'s own key and skill tags: %d problem(s)' % (n_rq, n_quick, len(problems)))
    if '--planted' in argv:
        if problems:
            print('fix the problems above before planting errors')
            return 1
        return 0 if planted(page, items) else 1
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
