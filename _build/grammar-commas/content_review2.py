"""SAT Grammar 11: Verbs, Pronouns and Modifiers, Mixed Review. Content only.

A cumulative review of SAT Grammar 8 to 10: verbs, pronouns, modifiers, parallel structure and comparisons.
Every sentence, passage and question here is original to Learning Curve Collective.
A prep book's second cumulative review was used for coverage only: which concepts to test and in what mix.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *
from content_commas1 import ext
from content_review1 import steps3, table

TITLE = 'SAT Grammar 11: Verbs, Pronouns and Modifiers, Mixed Review'
FILE = 'SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 11 &bull; Mixed Review of Parts 8 to 10'
TIME = 1500
VA, VT, PN, MO, PS, CO = SKILL_ORDER = ['Verbs: agreement', 'Verbs: time and form', 'Pronouns and nouns', 'Modifiers', 'Parallel structure', 'Comparisons']
EXTRA_JS = ['engine_choose.js']
EXTRA_CSS = ['extra_choose.css']
G7 = SITE + 'test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html'
G8 = SITE + 'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html'
G9 = SITE + 'test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html'
G10 = SITE + 'test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('types', 'Read the Choices', 'techniques'), ('map', 'Rules at a Glance', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

TYPES = ['Verb', 'Pronoun', 'Modifier', 'Parallel structure', 'Comparison']
CLEAR = ['Clear', 'Not clear']
SHEETS = [
    ('SAT Grammar 8: Verbs, Agreement and Tense', G8),
    ('SAT Grammar 9: Pronouns, Agreement and Clear Reference', G9),
    ('SAT Grammar 10: Modifiers, Parallel Structure and Comparisons', G10),
]


def qtype(sid, choices, ans, why, scored=False, lead=None):
    """Name the question type from its four answer choices. `lead` adds the words that come before the blank."""
    line = 'The choices: ' + ' &middot; '.join('<em>%s</em>' % c for c in choices)
    qtext = 'The choices: ' + ' / '.join(choices)
    if lead:
        line = 'Before the blank: <em>%s</em><br>' % lead + line
        qtext = 'Before the blank: %s. ' % lead + qtext
    return choose(sid, line, TYPES, ans, why, 'Name the question type', scored=scored, qtext=qtext)


# ====================================================================== GAME PLAN
def tab_gameplan():
    demo = qtype('tiG1', ['holds', 'hold', 'have held', 'are holding'], 0,
                 'The choices are four forms of one verb, and the words around the blank do not change. That is a verb question. One form is singular and three are plural, so find the subject.')
    covers = tells([
        ('Grammar 8: Verbs', 'Find the subject, then make the verb agree with it. Match the time to the clues in the passage. Check that the subject has a real verb.<br>' + ext(G8, 'Open Grammar 8')),
        ('Grammar 9: Pronouns', 'Find the noun the pronoun stands for, and count it. If a pronoun is not clear, name the noun.<br>' + ext(G9, 'Open Grammar 9')),
        ('Grammar 10: Modifiers, Parallel Structure and Comparisons', 'Find the partner and check that the two match: an opening phrase and the noun after the comma, the items in a list, the two things being compared.<br>' + ext(G10, 'Open Grammar 10')),
    ], 3)
    return ''.join([
        sec(1, 'What This Review Covers'),
        card(p('In Grammar 8, 9 and 10, each tab told you which rule you were practicing. On the test, the question types are mixed together, and no heading tells you which one you are looking at. This sheet practices that step: recognizing the question type, then using the check that fits it.')
             + p('There is no new rule here. If a section feels unfamiliar, the link in its box opens the sheet that teaches it.') + covers),
        sec(2, 'Start With the Choices'),
        card(p('The four answer choices usually show what a question is testing before you finish reading the passage. Look at what changes from one choice to the next.')
             + steps3([('Read the choices', 'Notice what changes from choice to choice: the form of a verb, a pronoun, the order of the words, or the form of one item in a list.'),
                       ('Name the question type', 'Verb, pronoun, modifier, parallel structure, or comparison.'),
                       ('Use that check', 'Each type has one main check. Run it, then read your answer back in the whole sentence.')])
             + p('Try it on one set of choices. What type of question is this?', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>Each question tests one skill.</strong> Once you have named the question type, you know which check to use.', 'margin:0;')), green=True),
        sec(3, 'Five Question Types'),
        card(p('Every question on this sheet is one of these five types. The third column is the first check to run.')
             + table(('Question type', 'What changes in the choices', 'First check', 'Taught in'), [
                 ('Verb', 'Forms of one verb, such as <em>grows</em>, <em>grow</em>, <em>grew</em> and <em>growing</em>.',
                  'If a singular form and a plural form both appear, find the subject. If every choice fits the subject, find the time clue.', ext(G8, 'Grammar 8')),
                 ('Pronoun', 'Short words such as <em>it</em>, <em>they</em>, <em>its</em> and <em>their</em>. Sometimes one noun in its singular and plural forms, or <em>who</em>, <em>whom</em> and <em>which</em>.',
                  'Find the noun the word stands for, and count it. If two nouns could fit, choose the answer that names one.', ext(G9, 'Grammar 9')),
                 ('Modifier', 'Long choices that put the same words in a different order, often after an opening phrase and a comma.',
                  'Ask who or what the opening phrase describes. That person or thing comes right after the comma.', ext(G10, 'Grammar 10')),
                 ('Parallel structure', 'One item of a list or a pair, written in different forms: <em>to plant</em>, <em>planting</em>, <em>planted</em>.',
                  'Find the other items. Items that share a job share a form, so the blank takes the same form as they do.', ext(G10, 'Grammar 10')),
                 ('Comparison', '<em>Than</em>, <em>like</em> or <em>unlike</em> near the blank, and choices that add or drop <em>that of</em> and <em>those of</em>.',
                  'Name the two things being compared. They have to be the same kind of thing.', ext(G10, 'Grammar 10')),
             ])
             + p('As you practice, start by identifying the question type. Then use the check that fits it, and make sure your answer works in the whole sentence.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')),
        idea('<strong>How to use this sheet.</strong> Warm up on the Skill Practice tab, work the Practice Section with or without the timer, and use the results on My Answers to see which of the three sheets to revisit first.'),
    ])


# ====================================================================== READ THE CHOICES
def tab_types():
    cues = tells([
        ('Verb', 'Four forms of one verb. The words around the blank stay the same.<br><em>carries &middot; carry &middot; carried &middot; carrying</em>'),
        ('Pronoun', 'Short words that stand for a noun. Sometimes the choices are one noun in its singular and plural forms.<br><em>it &middot; they &middot; its &middot; their</em>'),
        ('Modifier', 'Four long choices that say the same thing in a different order. Each one starts with a different person or thing.<br><em>the crew repaired the bridge &middot; the bridge was repaired by the crew</em>'),
        ('Parallel structure', 'One idea in four forms, at the end of a list or after <em>and</em> or <em>or</em>.<br><em>to sort &middot; sorting &middot; sorted &middot; they sort</em>'),
        ('Comparison', 'A comparing word such as <em>than</em> or <em>unlike</em> near the blank. The choices add or drop <em>that of</em> and <em>those of</em>.<br><em>other cities &middot; that of other cities &middot; those of other cities</em>'),
    ], 3)
    we = lq('Raised on a farm with no electricity, ___',
            ['a windmill was the first machine the young inventor built.', "the young inventor's first machine was a windmill.",
             'the young inventor built a windmill as her first machine.', 'it was a windmill that the young inventor built first.'], 2,
            'Read the Choices worked example', 'Modifier')
    t1 = lq('The schedule for the spring concerts and the summer workshops ___ posted in the lobby.',
            ['are', 'were', 'is', 'have been'], 2, 'Read the Choices try it 1', 'Verb')
    t2 = lq("The valley's two rivers rise every April, and the town has built a levee to hold ___ back.",
            ['it', 'them', 'this', 'her'], 1, 'Read the Choices try it 2', 'Pronoun')
    t3 = lq('The bark of the birch is paler than ___',
            ['that of the nearby pines.', 'the nearby pines.', 'those of the nearby pines.', "that of the nearby pines'."], 0,
            'Read the Choices try it 3', 'Comparison')
    return ''.join([
        sec(1, 'What the Choices Tell You'),
        card(p('Before choosing an answer, name the question type. Each type has its own look.') + cues
             + p('Forms of one verb can point to two types. When a list or a pair comes right before the blank, the question is about parallel structure. When no list is there, it is a verb question.', 'margin:12px 0 0;font-size:14px;'), green=True),
        tech('The Check for Each Type', label('Concept')
             + tells([
                 ('Verb: find the subject or the time clue', 'Start from the verb and ask who or what does it. Skip the pieces in between, then read the subject and the verb together. If every choice fits the subject, look for a date, a clue word, or the other verbs in the passage.'),
                 ('Pronoun: find the noun and count it', 'Ask who or what the pronoun stands for, and point to that noun in the text. One thing takes <em>it</em> or <em>its</em>. More than one takes <em>they</em>, <em>them</em> or <em>their</em>. If you can point to two nouns, or to none, choose the answer that names it.'),
                 ('Modifier: who or what does it describe?', 'An opening phrase describes the person or thing that comes right after the comma. Read the first words of each choice, and keep the one that starts with the right noun.'),
                 ('Parallel structure: match the other items', 'Items that share a job share a form. Find the items that are already written, and read the first word of each one. The item in the blank starts the same way.'),
                 ('Comparison: compare like with like', 'Name the two things being compared. Bark is compared with bark, not with a tree. <em>That of</em> stands for one thing, and <em>those of</em> stands for more than one.'),
             ]), 0),
        tech('Worked Example: Four Long Choices', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> All four say the same thing: a young inventor built a windmill first. What changes is the order of the words, and each choice starts with a different person or thing. An opening phrase and a comma come before the blank. That is a modifier question.')
            + p('<strong>Ask who or what the phrase describes.</strong> Who was raised on a farm with no electricity? <em>The young inventor.</em> She has to come right after the comma.')
            + p('<strong>Check the first words of each choice.</strong> <em>A windmill</em> was not raised on a farm. <em>The young inventor\'s first machine</em> names the machine: with the apostrophe, <em>inventor\'s</em> only says whose machine it was. <em>It</em> names no one.')
            + p('The answer is <strong>the young inventor built a windmill as her first machine</strong>.', 'margin-bottom:0;')), 1),
        tech('Try It', label('Try It')
             + p('Name the question type first. Then choose.', 'font-size:14px;color:var(--text-medium);')
             + t1 + check(p('<strong>Verb.</strong> <em>Is</em> is singular, and the other three choices are plural. What is posted in the lobby? <em>The schedule.</em> Skip <em>for the spring concerts and the summer workshops</em>. The <em>and</em> sits inside that phrase, so it does not make the subject plural: <em>The schedule is posted.</em>', 'margin:0;'))
             + t2 + check(p('<strong>Pronoun.</strong> What does the levee hold back? <em>The two rivers.</em> More than one, so <em>them</em>. <em>April</em>, <em>town</em> and <em>levee</em> are nearer to the blank, but the levee does not hold any of them back.', 'margin:0;'))
             + t3 + check(p('<strong>Comparison.</strong> Bark is compared with bark, not with trees. <em>That of</em> stands for <em>the bark of</em>. <em>Bark</em> is singular, so <em>those of</em> does not fit, even though <em>pines</em> is plural. An apostrophe after <em>pines</em> would show ownership a second time.', 'margin:0;')), 2),
    ])


# ====================================================================== RULES AT A GLANCE
def tab_map():
    rows = [
        ('Grammar 8: Find the subject', 'A singular verb form and a plural one among the choices.',
         'Start from the verb and ask who or what does it. Skip a phrase that starts with <em>of</em> or <em>in</em>, a piece between commas, and a <em>that</em> piece. When the order is flipped, look after the verb.',
         'The <b>trail</b> between the two lakes <b>closes</b> every winter.', ext(G8, 'Grammar 8')),
        ('Grammar 8: Singular or plural?', 'A subject that is hard to count.',
         'On a verb, <em>-s</em> means singular. <em>And</em> makes a plural. <em>Each</em>, <em>one of</em>, an <em>-ing</em> subject and a group noun are singular.',
         'Each of the cabins <b>has</b> a stove.', ext(G8, 'Grammar 8')),
        ('Grammar 8: Match the time', 'Choices that all fit the subject and differ in time.',
         'Find a date or a clue word, then look at the other verbs. <em>Has</em> reaches now. <em>Had</em> marks the earlier of two past events. <em>Would</em> looks ahead from the past.',
         'Since 1990, the park <b>has added</b> six trails.', ext(G8, 'Grammar 8')),
        ('Grammar 8: A real verb', '<em>-ing</em>, <em>to</em> and <em>having</em> forms among the choices.',
         'Does the subject already have a real verb? If not, the blank supplies one. If so, the blank takes an <em>-ing</em> form or a <em>to</em> form, unless a joining word such as <em>and</em> comes first.',
         'The river floods every spring, <b>leaving</b> rich soil on the fields.', ext(G8, 'Grammar 8')),
        ('Grammar 9: Find the noun and count it', 'A singular pronoun and a plural one: <em>it</em> and <em>they</em>, <em>its</em> and <em>their</em>.',
         'Ask who or what the pronoun stands for. Match the noun as the text prints it. A noun that renames another noun follows the same count.',
         'The ferries sound <b>their</b> horns.', ext(G9, 'Grammar 9')),
        ('Grammar 9: Name it', 'One noun among the pronouns, or <em>this</em> with and without a noun after it.',
         'Point from the pronoun to one noun in the text. If you can point to two, or to none, choose the answer with the noun.',
         '<b>This habit</b> saved the crew an hour each morning.', ext(G9, 'Grammar 9')),
        ('Grammar 9: Who, whom, which', 'Those three words among the choices.',
         '<em>Who</em> and <em>whom</em> are for people, and <em>which</em> is for things. Use <em>who</em> before a verb and <em>whom</em> after a word such as <em>of</em>, <em>with</em> or <em>for</em>.',
         'sixty passengers, most of <b>whom</b> commute to the city', ext(G9, 'Grammar 9')),
        ('Grammar 10: Modifiers', 'An opening phrase and a comma, then long choices in different orders.',
         'The person or thing the phrase describes comes right after the comma. A word with an apostrophe, as in <em>the crew\'s plan</em>, does not count: that choice names the plan. A <em>which</em> piece describes the noun right before it.',
         'Hiking since dawn, <b>the crew</b> reached the ridge by noon.', ext(G10, 'Grammar 10')),
        ('Grammar 10: Parallel structure', 'A list or a pair with one item in the blank.',
         'Items that share a job share a form. Read the first word of each item, and match it.',
         'to sweep the floor, <b>wipe</b> the tables, and <b>stack</b> the chairs', ext(G10, 'Grammar 10')),
        ('Grammar 10: Comparisons', '<em>Than</em>, <em>like</em> or <em>unlike</em>, with <em>that of</em> or <em>those of</em> in the choices.',
         'Compare like with like. <em>That of</em> stands for one thing, and <em>those of</em> stands for more than one. Neither takes an apostrophe as well: <em>that of the lake</em> or <em>the lake\'s</em>, not both.',
         'The bark of the birch is paler than <b>that of</b> the nearby pines.', ext(G10, 'Grammar 10')),
    ]
    order = tells([
        ('1. Forms of one verb?', 'Find the subject first. If every choice fits the subject, find the time clue.'),
        ('2. Pronouns?', 'Find the noun and count it. If two nouns could fit, choose the answer that names one.'),
        ('3. An opening phrase and a comma?', 'Ask who or what the phrase describes. That noun comes first.'),
        ('4. A list or a pair?', 'Match the form of the items that are already written.'),
        ('5. <em>Than</em>, <em>like</em> or <em>unlike</em>?', 'Name the two things. Compare like with like.'),
    ], 3)
    return ''.join([
        sec(1, 'Three Sheets on One Page'),
        card(p('This table gathers the main checks from each sheet. Use it as a reference while you practice, and follow a link when a row needs a longer review.')
             + table(('Sheet', 'You will see', 'The check', 'Example', 'Review'), rows, 760), green=True),
        sec(2, 'An Order for Checking'),
        card(p('When you are not sure where to start, these five questions go through the three sheets in order.') + order
             + hbox(p('<strong>Read your answer back in the whole sentence.</strong> A choice can sound fine beside the blank and still clash with a word much earlier in the sentence, such as a subject that sits ten words before its verb.', 'margin:0;'))),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KB, KC, KD = 'Choose the verb', 'Pronoun or noun?', 'Which one matches?'
    Aset = ''.join([
        qtype('skA1', ['grows', 'grow', 'have grown', 'are growing'], 0,
              'Four forms of one verb, one singular and three plural: a verb question. Find the subject.', scored=True),
        qtype('skA2', ['it', 'they', 'this', 'one'], 1,
              'Short words that stand for a noun: a pronoun question. Find the noun and count it.', scored=True),
        qtype('skA3', ['the hail damaged the greenhouse.', 'the greenhouse was damaged by the hail.', "the hail's force damaged the greenhouse.", 'damage to the greenhouse came from the hail.'], 2,
              'The same event in four orders, and each choice starts with a different thing: a modifier question. Ask who or what the opening phrase describes.', scored=True),
        qtype('skA4', ['painting them', 'painted them', 'to paint them', 'she painted them'], 3,
              'The words before the blank are a list: <em>sanded</em>, <em>primed</em>, and one more. Forms of one verb at the end of a list make a parallel structure question. Match the other items.',
              scored=True, lead='sanded the boards, primed them, and'),
        qtype('skA5', ['a wolf.', 'that of a wolf.', 'those of a wolf.', "that of a wolf's."], 4,
              'The choices add and drop <em>that of</em> and <em>those of</em>: a comparison question. Name the two things being compared.', scored=True),
        qtype('skA6', ['discovered', 'discovers', 'will discover', 'had discovered'], 0,
              'Four forms of one verb that differ in time: a verb question. No two of them differ only in number, so look for a time clue.', scored=True),
        qtype('skA7', ['who', 'whom', 'which', 'whose'], 1,
              'These words point back to a noun, as pronouns do: a pronoun question. Person or thing? Then look at the word next to the blank.', scored=True),
        qtype('skA8', ['toured the harbor', 'touring the harbor', 'to tour the harbor', 'she tours the harbor'], 3,
              'The words before the blank set up a pair joined by <em>and</em>. One half is written, and the choices give the other half in four forms: a parallel structure question.',
              scored=True, lead='plans to visit the museum and'),
    ])
    Bset = ''.join([
        choose('skB1', 'The box of old photographs ___ on the top shelf.', ['sits', 'sit'], 0,
               'What sits on the shelf? <em>The box.</em> Skip <em>of old photographs</em>: <em>The box sits.</em>', KB, scored=True),
        choose('skB2', 'The photographs in the box ___ from the 1920s.', ['dates', 'date'], 1,
               'What dates from the 1920s? <em>The photographs.</em> Skip <em>in the box</em>: <em>The photographs date.</em>', KB, scored=True),
        choose('skB3', 'The mayor, along with two council members, ___ the fair each year.', ['opens', 'open'], 0,
               'Lift out the piece between the commas: <em>The mayor opens.</em> <em>Along with</em> does not add to the subject.', KB, scored=True),
        choose('skB4', 'Since 2010, the fair ___ place every August.', ['took', 'has taken', 'will take'], 1,
               '<em>Since 2010</em> starts in the past and reaches the present, so the verb needs <em>has</em>.', KB, scored=True),
        choose('skB5', 'By the time the gates opened, a long line ___ outside.', ['forms', 'had formed', 'will form'], 1,
               'Two past events: the line formed first, and then the gates opened. <em>Had</em> marks the earlier one.', KB, scored=True),
        choose('skB6', 'The fair opens on Friday, ___ thousands of visitors to the riverfront.', ['draws', 'drawing'], 1,
               'The sentence already has its verb, <em>opens</em>. After a comma with no joining word, the <em>-ing</em> form adds a description.', KB, scored=True),
    ])
    Cset = ''.join([
        choose('skC1', 'The theater stores ___ oldest costumes in a cedar closet.', ['its', 'their'], 0,
               'Whose costumes? <em>The theater.</em> One theater: <em>its</em>.', KC, scored=True),
        choose('skC2', 'The costumes are fragile, so the crew hangs ___ in cloth bags.', ['it', 'them'], 1,
               'What does the crew hang in cloth bags? <em>The costumes.</em> More than one: <em>them</em>.', KC, scored=True),
        choose('skC3', 'Each of the costumes has ___ own label.', ['its', 'their'], 0,
               '<em>Each</em> points to one costume at a time, and the singular verb <em>has</em> agrees: <em>its</em>.', KC, scored=True),
        choose('skC4', 'The director showed the sketch to the designer before <b>she</b> left.', CLEAR, 1,
               '<em>She</em> could be the director or the designer. The sentence needs a noun there: <em>before the designer left</em>.', KC, scored=True,
               qtext='The director showed the sketch to the designer before she left. (she)'),
        choose('skC5', 'The two apprentices trained for a year to become ___.', ['a stage manager', 'stage managers'], 1,
               'Two apprentices do not become one stage manager. A noun that renames a plural noun is plural too.', KC, scored=True),
        choose('skC6', 'The actor to ___ the theater is dedicated performed there only once.', ['who', 'whom'], 1,
               '<em>To</em> comes right before the blank: <em>whom</em>. Check: <em>The theater is dedicated to her.</em>', KC, scored=True),
    ])
    Dset = ''.join([
        choose('skD1', 'Walking along the shore, ___', ['Priya found a starfish.', "a starfish caught Priya's eye."], 0,
               'Who was walking along the shore? <em>Priya.</em> She comes right after the comma.', KD,
               {1: 'With this choice, the starfish is the one walking along the shore.'}, scored=True),
        choose('skD2', 'Built in 1912, ___', ['the mayor reopened the old train station last year.', 'the old train station was reopened by the mayor last year.'], 1,
               'What was built in 1912? <em>The old train station.</em> It comes right after the comma.', KD,
               {0: 'With this choice, the mayor is the one built in 1912.'}, scored=True),
        choose('skD3', 'The recipe says to chop the onions, heat the oil, and ___ the rice.', ['stirring in', 'stir in'], 1,
               'The list follows <em>to</em>: <em>chop</em>, <em>heat</em>. The third item takes the same form: <em>stir in</em>.', KD, scored=True),
        choose('skD4', 'She spends her weekends hiking, painting, and ___ old radios.', ['to repair', 'repairing'], 1,
               'The first two items end in <em>-ing</em>: <em>hiking</em>, <em>painting</em>. The third matches: <em>repairing</em>.', KD, scored=True),
        choose('skD5', 'The beak of a toucan is longer than ___.', ['a parrot', 'that of a parrot'], 1,
               'A beak is compared with a beak, not with a whole bird. <em>That of</em> stands for <em>the beak of</em>.', KD, scored=True),
        choose('skD6', 'The wings of a moth are usually duller than ___.', ['that of a butterfly', 'those of a butterfly'], 1,
               '<em>Wings</em> is plural, so the phrase that stands for it is plural too: <em>those of</em>.', KD, scored=True),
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
        setbox('A', 'Name the Question Type', 'Each item shows the four answer choices from a question. Two items also show the words that come before the blank. Decide what the question is testing.', Aset, 0),
        setbox('B', 'Verbs', 'Find the subject or the time clue, then choose the form that fits.', Bset, 1),
        setbox('C', 'Pronouns and Nouns', 'Find the noun and count it. In one item, decide whether the pronoun in bold is clear.', Cset, 2),
        setbox('D', 'Modifiers, Lists and Comparisons', 'Find the partner: the noun an opening phrase describes, the other items in the list, or the other thing being compared.', Dset, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    PL3 = ' The other three choices are plural.'
    SG3 = ' The other three choices are singular.'

    q('The pattern of bones in the wings of a bat closely ___ the pattern in a human arm and hand.',
      ['resemble', 'resembles', 'have resembled', 'are resembling'], 1, VA, 'Phrase in between',
      'What resembles the pattern in a human arm? <em>The pattern</em> of bones. Skip <em>of bones</em>, <em>in the wings</em> and <em>of a bat</em>: <em>The pattern resembles.</em>' + PL3)
    q('Female elephants usually stay for life with the herd in which ___ grew up, while males leave as teenagers.',
      ['it', 'she', 'they', 'one'], 2, PN, 'Find the noun and count it',
      'Who grew up in the herd? <em>Female elephants.</em> The noun is plural as the text prints it, so the pronoun is <em>they</em>. <em>She</em> can feel right for a female animal, but it needs a singular noun. <em>It</em> would point to <em>the herd</em>, and a herd does not grow up inside itself.')
    q('Comparing photographs taken forty years apart, ___',
      ['the shoreline had moved sixty feet inland, the researchers found.', 'the researchers found that the shoreline had moved sixty feet inland.',
       "the researchers' measurements showed that the shoreline had moved sixty feet inland.", 'it was found by the researchers that the shoreline had moved sixty feet inland.'], 1, MO, 'Opening phrase',
      'Who compared the photographs? <em>The researchers.</em> They have to come right after the comma. The other choices start with <em>the shoreline</em>, <em>the researchers\' measurements</em> and <em>it</em>. With the apostrophe, the phrase describes the measurements, and measurements cannot compare photographs.')
    q('Paper was first made in China more than two thousand years ago. From there, the craft ___ slowly westward along trade routes, reaching Europe more than a thousand years later.',
      ['moved', 'moves', 'has moved', 'will move'], 0, VT, 'Finished past',
      'The first sentence is set in the past: <em>was first made</em>, <em>more than two thousand years ago</em>. The move westward is finished as well, since it ended when paper reached Europe. The plain past form fits: <em>moved</em>. <em>Has moved</em> would reach the present.')
    q('In her first summer on the farm, Amara learned to drive the tractor, mend the fences, and ___ the goats.',
      ['milking', 'milked', 'she milked', 'milk'], 3, PS, 'List of three',
      'The list follows <em>learned to</em>: <em>drive</em> the tractor, <em>mend</em> the fences. The third item takes the same form: <em>milk</em> the goats. Check the first word of each item: <em>drive</em>, <em>mend</em>, <em>milk</em>.')
    q('Before they published their first novels in 1847, the sisters Charlotte and Emily Bront\u00eb both worked as ___ in schools in the north of England.',
      ['a teacher', 'one teacher', 'teachers', 'the teacher'], 2, PN, 'Nouns match',
      'Who worked in schools? <em>Charlotte and Emily Bront\u00eb</em>, two people, and the text calls them <em>they</em> and <em>the sisters</em>. A noun that renames two people is plural: <em>teachers</em>. Each of the other three choices names one teacher.')
    q('Saffron, which comes from the dried threads of crocus flowers, ___ more per ounce than almost any other spice.',
      ['costs', 'cost', 'have cost', 'are costing'], 0, VA, 'Between commas',
      'Lift out the piece between the commas: <em>Saffron costs more per ounce than almost any other spice.</em> The plural nouns <em>threads</em> and <em>flowers</em> are inside the extra piece.' + PL3)
    q('Quito, the capital of Ecuador, sits high in the Andes, and its air is thinner than ___',
      ['a city at sea level.', 'that of a city at sea level.', 'those of a city at sea level.', "that of a city at sea level's."], 1, CO, 'That of',
      'The sentence compares the air of one city with the air of another. <em>That of</em> stands for <em>the air of</em>: <em>thinner than the air of a city at sea level</em>. Without it, air is compared with a city. <em>Those of</em> is plural, and an apostrophe after <em>level</em> would show ownership a second time.')
    q('In 1947, a young shepherd ___ for a stray animal in the hills near the Dead Sea when he came upon a cave that held clay jars of ancient scrolls.',
      ['searches', 'has searched', 'will search', 'was searching'], 3, VT, 'Was or were + -ing',
      'The search was in progress when something else happened: the shepherd came upon the cave. <em>Was searching</em> shows an action in the middle of happening in the past. The clue <em>In 1947</em> and the past verbs <em>came</em> and <em>held</em> rule out the present and the future.')
    q('Built from more than two million blocks of stone, ___',
      ['workers needed about twenty years to finish the Great Pyramid of Giza.', "the Great Pyramid of Giza's construction lasted about twenty years.",
       'the Great Pyramid of Giza took about twenty years to finish.', 'about twenty years were needed to finish the Great Pyramid of Giza.'], 2, MO, 'Opening phrase',
      'What was built from blocks of stone? <em>The Great Pyramid of Giza.</em> It comes right after the comma in only one choice. The others start with <em>workers</em>, <em>the Great Pyramid of Giza\'s construction</em> and <em>about twenty years</em>. With the apostrophe, the phrase describes the construction.')
    q('For centuries, farmers have alternated crops from year to year, planting beans in a field one season and grain the next. ___ keeps the soil from wearing out, because beans return nitrogen that grain removes.',
      ['This', 'That', 'These', 'This practice'], 3, PN, 'This plus a noun',
      'What keeps the soil from wearing out? Not the beans alone, and not the grain. It is the habit described in the whole first sentence. <em>This</em> and <em>That</em> leave the reader to work out what is meant, and <em>These</em> is plural beside the singular verb <em>keeps</em>. <em>This practice</em> names it.')
    q('The coins that a diver recovered from the harbor floor last summer ___ from a ship that sank more than three hundred years ago.',
      ['come', 'comes', 'has come', 'is coming'], 0, VA, 'That piece in between',
      'What comes from the ship? <em>The coins.</em> The piece <em>that a diver recovered from the harbor floor last summer</em> has its own verb, <em>recovered</em>. Skip it: <em>The coins come.</em>' + SG3)
    q('Volunteers keep the trail open by clearing fallen branches and ___ the wooden steps each spring.',
      ['repairs', 'repairing', 'to repair', 'repaired'], 1, PS, 'Pair joined by and',
      '<em>And</em> joins two things the volunteers do, and both follow <em>by</em>: <em>by clearing</em> fallen branches <em>and repairing</em> the wooden steps. The first half ends in <em>-ing</em>, so the second half does too.')
    q('Mount Erebus in Antarctica, the southernmost active volcano on Earth, ___ a lake of molten lava in its crater.',
      ['containing', 'to contain', 'contains', 'having contained'], 2, VT, 'Real verb',
      'Lift out the piece between the commas: <em>Mount Erebus in Antarctica ___ a lake of molten lava in its crater.</em> The subject has no verb yet, so the blank needs a real one. Try each choice after <em>it</em>: only <em>It contains</em> can stand as a sentence.')
    q("The school's marching band has won the state title three times, and this year ___ is preparing for its first national competition.",
      ['it', 'they', 'she', 'those'], 0, PN, 'Group noun',
      'What is preparing for the competition? <em>The marching band.</em> A band is a group noun and counts as one thing, and the singular verbs <em>has</em> and <em>is</em> agree: <em>it</em>. <em>They is</em> and <em>those is</em> do not agree, and the sentence names no one <em>she</em> could stand for.')
    q('A nurse in army hospitals during the Crimean War, ___',
      ['the British government received charts from Florence Nightingale showing that most soldiers had died of disease, not wounds.', "Florence Nightingale's charts showed that most soldiers had died of disease, not wounds.",
       'Florence Nightingale drew charts showing that most soldiers had died of disease, not wounds.', 'charts drawn by Florence Nightingale showed that most soldiers had died of disease, not wounds.'], 2, MO, 'Opening phrase',
      'Who was a nurse in army hospitals? <em>Florence Nightingale.</em> Her name has to come right after the comma. The other choices start with <em>the British government</em>, <em>Florence Nightingale\'s charts</em> and <em>charts</em>. With the apostrophe, the phrase describes the charts.')
    q('In 1869, the chemist Dmitri Mendeleev left gaps in his table of the elements and predicted that chemists ___ new elements to fill them.',
      ['discover', 'will discover', 'have discovered', 'would discover'], 3, VT, 'Would',
      'Mendeleev made his prediction in 1869 and looked ahead from there. For the future seen from a point in the past, <em>will</em> becomes <em>would</em>: <em>would discover</em>.')
    q('The kiwi is about the size of a chicken, but its eggs are far larger than ___',
      ['a chicken.', 'those of a chicken.', 'that of a chicken.', "those of a chicken's."], 1, CO, 'Those of',
      'The sentence compares eggs with eggs. <em>Eggs</em> is plural, so the phrase that stands for it is <em>those of</em>: <em>larger than the eggs of a chicken</em>. Without it, eggs are compared with a bird. <em>That of</em> is singular, and an apostrophe after <em>chicken</em> would show ownership a second time.')
    q('At the center of the old market square ___ two stone fountains that still supply water to the stalls around them.',
      ['stands', 'has stood', 'is standing', 'stand'], 3, VA, 'Subject after the verb',
      'The order is flipped. What stands at the center of the square? <em>Two stone fountains.</em> Flip it back: <em>Two stone fountains stand at the center of the old market square.</em>' + SG3)
    q('Three features set the new community center apart from the old one: its rooftop garden, its recording studio, and ___',
      ['its bicycle repair workshop.', 'it has a workshop for repairing bicycles.', 'repairing bicycles in its workshop.', 'to repair bicycles in a workshop.'], 0, PS, 'List of three',
      'The list after the colon has two items so far, and each is <em>its</em> plus a noun: <em>its rooftop garden</em>, <em>its recording studio</em>. The third item takes the same form: <em>its bicycle repair workshop</em>. The other choices switch to a full sentence, an <em>-ing</em> phrase and a <em>to</em> phrase.')
    q("The expedition's leader hired four local guides, two of ___ had crossed the pass in winter before.",
      ['who', 'whom', 'which', 'whose'], 1, PN, 'Whom after of',
      'The piece describes the guides, who are people, so <em>which</em> is out. <em>Of</em> comes right before the blank: <em>whom</em>. Check: <em>Two of them had crossed the pass.</em> <em>Whose</em> would need a noun that belongs to the guides right after it.')
    q('___ which carries sixty passengers at a time in a single glass cabin.',
      ['In 2015, the resort replaced its old chairlift with a cable car,', "In 2015, a cable car was installed by the resort's owners,",
       "A cable car replaced the resort's old chairlift in 2015,", 'The cable car that replaced the old chairlift in 2015 climbs the north slope,'], 0, MO, 'A which piece',
      'A <em>which</em> piece describes the noun right before it. What carries passengers in a glass cabin? <em>A cable car.</em> Only one choice ends with those words. The others end with <em>owners</em>, <em>2015</em> and <em>the north slope</em>, and none of those has a cabin.')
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
        card(p('<strong>How to use this.</strong> The timer is optional. The questions are mixed, as they are on the test: %d on verbs, %d on pronouns and nouns, %d on modifiers, %d on parallel structure, and %d on comparisons. For each one, read the choices, name the question type, and use the check that fits. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill and by pattern, and an explanation for each question appear on the My Answers tab.'
               % (counts[VA] + counts[VT], counts[PN], counts[MO], counts[PS], counts[CO]))
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question, so %d minutes for these %d is a reasonable target.' % (TIME // 60, n), 'margin-bottom:0;')),
        bar, '<div class="qgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    links = ' &middot; '.join(ext(u, l) for l, u in SHEETS)
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by skill and by pattern, and the full answer key with explanations will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By skill</h3><div id="skillRows"></div>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By pattern</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row under <em>By skill</em> points to one of the three grammar sheets: the two verb rows to Grammar 8, the pronoun row to Grammar 9, and the last three rows to Grammar 10. A row under about 80%% points to the sheet to review first. With only a few questions in each row, one miss moves the percentage a long way, so read the explanation before deciding.</p>'
        '<p style="font-size:13.5px;margin:10px 0 0;">%s</p></div>' % (h3, h3, links),
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Explanations are also shown under each question on the Practice Section tab now that you have submitted.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Skill</th><th>Pattern</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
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
             tip('Read the choices first', 'What changes from choice to choice tells you the question type: forms of one verb, pronouns, the order of the words, one item of a list, or <em>that of</em> and <em>those of</em>.')
             + tip('One check per type', 'Find the subject. Find the noun. Ask who the opening phrase describes. Match the list. Compare like with like.')
             + tip('Read your answer back', 'Read the whole sentence with your choice in place. A choice can sound fine beside the blank and still clash with a word much earlier in the sentence.'), 0),
        tech('Verbs',
             tip('Start from the verb', 'Ask who or what does it, and skip the pieces in between. The noun right beside the blank is often not the subject.')
             + tip('Subject first, then time', 'When a singular form and a plural form both appear, the subject decides. When every choice fits the subject, a date, a clue word or the other verbs decide.')
             + tip('Count the real verbs', 'If the subject has no verb yet, the blank supplies one. If it already has one, the blank takes an <em>-ing</em> form or a <em>to</em> form, unless a joining word such as <em>and</em> comes first.'), 1),
        tech('Pronouns',
             tip('Point to the noun', 'A pronoun needs one noun in the text to stand for. Put the noun back in its place to check.')
             + tip('Match the word on the page', 'A singular noun takes <em>it</em> or <em>its</em>, even when it names a group or a whole kind of thing. A plural noun takes <em>they</em>, <em>them</em> or <em>their</em>.')
             + tip('Two nouns, or none? Name it', 'If a pronoun could point to two nouns, or to none, choose the answer with a noun in it. <em>This</em> plus a noun is usually clearer than <em>this</em> alone.'), 2),
        tech('Modifiers',
             tip('Read the first words of each choice', 'After an opening phrase and a comma, the next words name who or what the phrase describes. Cross out the choices that start with anyone or anything else.')
             + tip('Watch for an apostrophe', '<em>The researchers\' measurements</em> names the measurements. If the opening phrase describes the researchers, that choice does not work.')
             + tip('Keep a describing phrase next to its noun', 'A <em>which</em> piece describes the noun right before it, so check the last words of each choice.'), 0),
        tech('Parallel Structure and Comparisons',
             tip('Match the first word of each item', 'Items that share a job share a form. In a list or a pair, the items start the same way: <em>drive</em>, <em>mend</em>, <em>milk</em>, or <em>hiking</em>, <em>painting</em>, <em>repairing</em>.')
             + tip('Compare like with like', 'Air is compared with air, and eggs with eggs. <em>That of</em> stands for one thing, and <em>those of</em> stands for more than one.'), 1),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The sound of the waves against the two piers ___ through the town every night.',
                ['carry', 'carries', 'have carried', 'are carrying'], 1,
                'What carries through the town? <em>The sound.</em> Skip <em>of the waves</em> and <em>against the two piers</em>: <em>The sound carries.</em> The other three choices are plural.')
    e2 = exit_q(2, 'The sea lions at the zoo are fed twice a day, and visitors can watch ___ eat through a glass wall.',
                ['them', 'it', 'this', 'her'], 0,
                'What do visitors watch? <em>The sea lions.</em> More than one, so <em>them</em>. <em>The zoo</em> is singular, but it is not what eats.')
    e3 = exit_q(3, 'Worn smooth by centuries of footsteps, ___',
                ['visitors often slip on the stone steps of the cathedral.', 'a sign warns that the stone steps of the cathedral are slippery in the rain.',
                 'rain makes the stone steps of the cathedral slippery.', 'the stone steps of the cathedral are slippery in the rain.'], 3,
                'What was worn smooth by footsteps? <em>The stone steps.</em> They come right after the comma in only one choice. The others start with <em>visitors</em>, <em>a sign</em> and <em>rain</em>.')
    e4 = exit_q(4, 'The class teaches beginners to thread a needle, to pin a pattern, and ___ a straight seam.',
                ['sewing', 'sewed', 'to sew', 'they sew'], 2,
                'Each item in the list starts with <em>to</em>: <em>to thread</em>, <em>to pin</em>. The third matches: <em>to sew</em>.')
    e5 = exit_q(5, 'The sails of a racing yacht are far lighter than ___',
                ['a fishing boat.', 'those of a fishing boat.', 'that of a fishing boat.', "those of a fishing boat's."], 1,
                'Sails are compared with sails, not with a boat. <em>Sails</em> is plural, so <em>those of</em> stands for it. An apostrophe after <em>boat</em> would show ownership a second time.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Five questions, one for each question type. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3, e4, e5,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time you start a grammar question. Make it an if-then. (Shape: "If the choices are ___, I check ___.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('Use your results on the My Answers tab to choose a sheet to revisit:', 'font-size:14px;')
             + ''.join(p(ext(u, l), 'font-size:14px;margin:0 0 4px;') for l, u in SHEETS)
             + p('For mixed practice with transitions and punctuation, try ' + ext(G7, 'SAT Grammar 7: Mixed Review'), 'font-size:14px;margin:12px 0 0;')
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
TAG_SOURCE = 'sat-grammar-verbs-pronouns-and-modifiers-mixed-review'
TAG_DIFFICULTY = {
    'hard': 'P11 P19 P22',
}
TAGS = {
    'tiG1': ('sv-find-the-subject', {'B': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a verb question.')}),
    'skA1': ('sv-find-the-subject', {'B': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a verb question.')}),
    'skA2': ('pronoun-find-the-noun', {'A': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.')}),
    'skA3': ('modifier-opening-phrase', {'A': ('form', 'Names the kind of question wrongly: the choices make it a modifier question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it a modifier question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a modifier question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a modifier question.')}),
    'skA4': ('parallel-list', {'A': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.')}),
    'skA5': ('comparison-like-with-like', {'A': ('form', 'Names the kind of question wrongly: the choices make it a comparison question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it a comparison question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a comparison question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a comparison question.')}),
    'skA6': ('tense-match-the-time', {'B': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a verb question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a verb question.')}),
    'skA7': ('pronoun-who-or-whom', {'A': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'D': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a pronoun question.')}),
    'skA8': ('parallel-list', {'A': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'B': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'C': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.'), 'E': ('form', 'Names the kind of question wrongly: the choices make it a parallel structure question.')}),
    'L1': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts a windmill right after the comma, but the opening phrase describes the inventor.'), 'B': ('form.opening-phrase-other-noun', 'The possessive "the young inventor\'s first machine" names the thing owned, so the opening phrase would describe it, not the inventor.'), 'D': ('form.opening-phrase-other-noun', 'Puts "it" right after the comma, but the opening phrase describes the inventor.')}),
    'L2': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"are" is plural; the subject is singular.'), 'B': ('form.subject-verb', '"were" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"have been" is plural; the subject is singular.')}),
    'L3': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "rivers".'), 'C': ('form.pronoun-number', '"this" does not match "rivers".'), 'D': ('form.pronoun-number', '"her" does not match "rivers".')}),
    'L4': ('comparison-that-of-those-of', {'B': ('form.unlike-comparison', 'Compares bark with trees.'), 'C': ('form.pronoun-number', '"those" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'skB1': ('sv-phrase-in-between', {'B': ('form.subject-verb', '"sit" is plural; the subject is singular.')}),
    'skB2': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"dates" is singular; the subject is plural.')}),
    'skB3': ('sv-phrase-in-between', {'B': ('form.subject-verb', '"open" is plural; the subject is singular.')}),
    'skB4': ('tense-has-have-up-to-now', {'A': ('form.tense', '"took" puts the verb in a different time.'), 'C': ('form.tense', '"will take" puts the verb in a different time.')}),
    'skB5': ('tense-had-earlier-event', {'A': ('form.tense', '"forms" puts the verb in a different time.'), 'C': ('form.tense', '"will form" puts the verb in a different time.')}),
    'skB6': ('verb-already-has-its-verb', {'A': ('form.extra-verb', 'The sentence already has its verb; "draws" adds a second one.')}),
    'skC1': ('pronoun-one-or-more', {'B': ('form.pronoun-number', '"their" does not match "theater".')}),
    'skC2': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"it" does not match "costumes".')}),
    'skC3': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"their" does not match "each", which counts as one.')}),
    'skC4': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'skC5': ('pronoun-one-or-more', {'A': ('form.pronoun-number', 'Two apprentices become more than one stage manager; the noun must match in number.')}),
    'skC6': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".')}),
    'skD1': ('modifier-opening-phrase', {'B': ('form.opening-phrase-other-noun', 'Puts a starfish right after the comma, but the opening phrase describes Priya.')}),
    'skD2': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the mayor right after the comma, but the opening phrase describes the station.')}),
    'skD3': ('parallel-list', {'A': ('form.not-parallel', '"stirring in" does not match the form of the other items.')}),
    'skD4': ('parallel-list', {'A': ('form.not-parallel', '"to repair" does not match the form of the other items.')}),
    'skD5': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares a beak with a whole parrot.')}),
    'skD6': ('comparison-that-of-those-of', {'A': ('form.pronoun-number', '"that" does not match the number of the thing compared.')}),
    'P1': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"resemble" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have resembled" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are resembling" is plural; the subject is singular.')}),
    'P2': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "elephants".'), 'B': ('form.pronoun-number', '"she" does not match "elephants".'), 'D': ('form.pronoun-number', '"one" does not match "elephants".')}),
    'P3': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the shoreline right after the comma, but the opening phrase describes the researchers.'), 'C': ('form.opening-phrase-other-noun', 'The possessive "the researchers\' measurements" names the thing owned, so the opening phrase would describe it, not the researchers.'), 'D': ('form.opening-phrase-other-noun', 'Puts "it" right after the comma, but the opening phrase describes the researchers.')}),
    'P4': ('tense-match-the-time', {'B': ('form.tense', '"moves" puts the verb in a different time.'), 'C': ('form.tense', '"has moved" puts the verb in a different time.'), 'D': ('form.tense', '"will move" puts the verb in a different time.')}),
    'P5': ('parallel-list', {'A': ('form.not-parallel', '"milking" does not match the form of the other items.'), 'B': ('form.not-parallel', '"milked" does not match the form of the other items.'), 'C': ('form.not-parallel', '"she milked" does not match the form of the other items.')}),
    'P6': ('pronoun-one-or-more', {'A': ('form.pronoun-number', 'Two sisters worked as more than one teacher; the noun must match in number.'), 'B': ('form.pronoun-number', 'Two sisters were not one teacher; the noun must match in number.'), 'D': ('form.pronoun-number', 'Two sisters were not one teacher; the noun must match in number.')}),
    'P7': ('sv-clause-in-between', {'B': ('form.subject-verb', '"cost" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have cost" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are costing" is plural; the subject is singular.')}),
    'P8': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares air with a city.'), 'C': ('form.pronoun-number', '"those" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'P9': ('verb-was-were-ing', {'A': ('form.tense', '"searches" puts the verb in a different time.'), 'B': ('form.tense', '"has searched" puts the verb in a different time.'), 'C': ('form.tense', '"will search" puts the verb in a different time.')}),
    'P10': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts workers right after the comma, but the opening phrase describes the pyramid.'), 'B': ('form.opening-phrase-other-noun', 'The possessive "the Great Pyramid of Giza\'s construction" names the thing owned, so the opening phrase would describe it, not the pyramid.'), 'D': ('form.opening-phrase-other-noun', 'Puts twenty years right after the comma, but the opening phrase describes the pyramid.')}),
    'P11': ('pronoun-this-plus-noun', {'A': ('form.pronoun-unclear', '"This" alone does not say what keeps the soil from wearing out.'), 'B': ('form.pronoun-unclear', '"That" alone does not say what keeps the soil from wearing out.'), 'C': ('form.pronoun-unclear', '"These" alone does not say what keeps the soil from wearing out.')}),
    'P12': ('sv-clause-in-between', {'B': ('form.subject-verb', '"comes" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has come" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is coming" is singular; the subject is plural.')}),
    'P13': ('parallel-pair', {'A': ('form.not-parallel', '"repairs" does not match the form of the other items.'), 'C': ('form.not-parallel', '"to repair" does not match the form of the other items.'), 'D': ('form.not-parallel', '"repaired" does not match the form of the other items.')}),
    'P14': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"containing" is not a real verb, and the sentence needs one.'), 'B': ('form.no-real-verb', '"to contain" is not a real verb, and the sentence needs one.'), 'D': ('form.no-real-verb', '"having contained" is not a real verb, and the sentence needs one.')}),
    'P15': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"they" does not match the one band.'), 'C': ('form', '"she" is for a person; the band is a group, so "it".'), 'D': ('form.pronoun-number', '"those" does not match the one band.')}),
    'P16': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts the British government right after the comma, but the opening phrase describes Nightingale.'), 'B': ('form.opening-phrase-other-noun', 'The possessive "Florence Nightingale\'s charts" names the thing owned, so the opening phrase would describe it, not Nightingale.'), 'D': ('form.opening-phrase-other-noun', 'Puts charts right after the comma, but the opening phrase describes Nightingale.')}),
    'P17': ('tense-would', {'A': ('form.tense', '"discover" puts the verb in a different time.'), 'B': ('form.tense', '"will discover" puts the verb in a different time.'), 'C': ('form.tense', '"have discovered" puts the verb in a different time.')}),
    'P18': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares eggs with a chicken.'), 'C': ('form.pronoun-number', '"that" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
    'P19': ('sv-subject-after-verb', {'A': ('form.subject-verb', '"stands" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"has stood" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"is standing" is singular; the subject is plural.')}),
    'P20': ('parallel-list', {'B': ('form.not-parallel', 'A full clause does not match the form of the other items.'), 'C': ('form.not-parallel', '"repairing ..." does not match the form of the other items.'), 'D': ('form.not-parallel', '"to repair ..." does not match the form of the other items.')}),
    'P21': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".'), 'C': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "whom".'), 'D': ('form.pronoun-form', '"whose" is the wrong form here; the sentence needs "whom".')}),
    'P22': ('modifier-next-to-its-noun', {'B': ('form.describing-piece-misplaced', "The which piece lands next to the resort's owners, not the cable car, not the noun it describes."), 'C': ('form.describing-piece-misplaced', 'The which piece lands next to 2015, not the noun it describes.'), 'D': ('form.describing-piece-misplaced', 'The which piece lands next to the north slope, not the noun it describes.')}),
    'E1': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"carry" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have carried" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are carrying" is plural; the subject is singular.')}),
    'E2': ('pronoun-find-the-noun', {'B': ('form.pronoun-number', '"it" does not match "sea lions".'), 'C': ('form.pronoun-number', '"this" does not match "sea lions".'), 'D': ('form.pronoun-number', '"her" does not match "sea lions".')}),
    'E3': ('modifier-opening-phrase', {'A': ('form.opening-phrase-other-noun', 'Puts visitors right after the comma, but the opening phrase describes the steps.'), 'B': ('form.opening-phrase-other-noun', 'Puts a sign right after the comma, but the opening phrase describes the steps.'), 'C': ('form.opening-phrase-other-noun', 'Puts rain right after the comma, but the opening phrase describes the steps.')}),
    'E4': ('parallel-list', {'A': ('form.not-parallel', '"sewing" does not match the form of the other items.'), 'B': ('form.not-parallel', '"sewed" does not match the form of the other items.'), 'D': ('form.not-parallel', '"they sew" does not match the form of the other items.')}),
    'E5': ('comparison-that-of-those-of', {'A': ('form.unlike-comparison', 'Compares sails with a boat.'), 'C': ('form.pronoun-number', '"that" does not match the number of the thing compared.'), 'D': ('form', '"that of" or "those of" already does the owning; the extra -\'s owns it twice.')}),
}
# ---------------------------------------------------------------- END OF TAGS
