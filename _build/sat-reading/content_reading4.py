"""SAT Reading 4: Text Structure and Purpose. Content only.

The second sheet of the reading-skills series. It covers the questions College Board groups under Text Structure
and Purpose: the main purpose of a short text, the function of an underlined sentence or phrase, and the overall
structure of a text. Fix content here and rebuild. Do not hand-edit the generated HTML.

Texts. Every informational text is original to Learning Curve Collective and written about a real subject; the
facts in each were checked against sources for this build (README.md lists them). Every literary text is quoted
word for word from a work in the public domain in the United States; LIT below names the work and the Project
Gutenberg ebook it was checked against, and check_sources.py repeats the check. The short texts in Skill Practice
sets A to C about a town, a person or a business (the pools, the library, the hike, the orchestra, the town pool,
the frost, the lighthouse, the stadium, the bridge, the bakery, the river) are invented, and so are the rain
barrel and ferry texts in the lessons.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, draft 1 of 2026-12-25, skill "text-structure"). One skill per question. Every
choice that is not the answer carries one mistake from rlib.MISTAKES. Rename a skill or a mistake in its table
and nowhere else.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading4.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 4: Text Structure and Purpose'
FILE = 'SAT-Reading-4-Text-Structure-and-Purpose.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 4 &bull; Text Structure and Purpose'
TIME = 1200

use_mistakes('part')
use_guide_ids()   # the ids of the library's mistake list (diagnostic-platform/mistakes.json), since 2026-12-25

# The name a student sees -> the skill id in the skills map. All ten are rows of My Answers.
PURP, VERB, PLIT = 'Purpose: informational text', 'Purpose: test the verb', 'Purpose: story or poem'
FSEN, FLINK, FPHR, FDET = 'Function: a sentence', 'Function: example, reason, contrast', 'Function: a phrase', 'Function: a detail'
MOVES, SHIFT, SPOEM = 'Structure: two moves', 'Structure: find the shift', 'Structure: poem'
SKILL_ORDER = [PURP, VERB, PLIT, FSEN, FLINK, FPHR, FDET, MOVES, SHIFT, SPOEM]
use_skills({
    PURP: 'purpose-whole-text', VERB: 'purpose-verb-of-each-choice', PLIT: 'purpose-literary',
    FSEN: 'function-of-sentence', FLINK: 'function-link-to-neighbors', FPHR: 'function-of-phrase', FDET: 'function-of-detail',
    MOVES: 'structure-sequence-of-moves', SHIFT: 'structure-find-the-shift', SPOEM: 'structure-poem',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    PURP: ('purpose', 'Purpose'), VERB: ('purpose', 'Purpose'), PLIT: ('purpose', 'Purpose'),
    FSEN: ('function', 'Function'), FLINK: ('function', 'Function'), FPHR: ('function', 'Function'), FDET: ('function', 'Function'),
    MOVES: ('structure', 'Structure'), SHIFT: ('structure', 'Structure'), SPOEM: ('structure', 'Structure'),
}
SCI, HIS, SOC, ART, FIC, POE = 'Science', 'History', 'Social science', 'Arts', 'Fiction', 'Poetry'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('purpose', 'Purpose', 'techniques'), ('function', 'Function', 'techniques'), ('structure', 'Structure', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R3 = SITE + 'test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html'
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'
PURPOSE = 'Which choice best states the main purpose of the text?'
FUNC_S = 'Which choice best describes the function of the underlined sentence in the text as a whole?'
FUNC_P = 'Which choice best describes the function of the underlined portion in the text as a whole?'
STRUCT = 'Which choice best describes the overall structure of the text?'
# The shell's footer says every passage is original. This sheet quotes literature, so the builder swaps in this line.
FOOT_NOTE = 'Informational passages and all questions are original to Learning Curve Collective. Literary passages are quoted from works in the public domain.'

# Literary sources. Each text that names one of these is quoted word for word. `gut` is the Project Gutenberg ebook
# number; `repo` and `file` say where check_sources.py reads the same ebook on the GITenberg mirror.
LIT = {
    'flame': dict(author='Sara Teasdale', title='Flame and Shadow', year=1920, gut=591, repo='Flame-and-Shadow_591', file='591.txt'),
    'lovesongs': dict(author='Sara Teasdale', title='Love Songs', year=1917, gut=442, repo='Love-Songs_442', file='442.txt'),
    'rossetti': dict(author='Christina Rossetti', title="Goblin Market, The Prince's Progress, and Other Poems", year=1862, gut=16950, repo='Goblin-Market-The-Prince-s-Progress-and-Other-Poems_16950', file='16950.txt'),
    'millay': dict(author='Edna St. Vincent Millay', title='Renascence and Other Poems', year=1917, gut=109, repo='Renascence-and-Other-Poems_109', file='109.txt'),
    'lowell': dict(author='Amy Lowell', title='Sword Blades and Poppy Seed', year=1914, gut=1020, repo='Sword-Blades-and-Poppy-Seed_1020', file='1020.txt'),
    'wharton': dict(author='Edith Wharton', title='The Age of Innocence', year=1920, gut=541, repo='The-Age-of-Innocence_541', file='541.txt'),
    'crane': dict(author='Stephen Crane', title='The Open Boat and Other Stories', year=1898, gut=45524, repo='The-Open-Boat-and-Other-Stories_45524', file='45524.txt'),
    'forster': dict(author='E. M. Forster', title='A Room with a View', year=1908, gut=2641, repo='A-Room-with-a-View_2641', file='2641.txt'),
    'chopin': dict(author='Kate Chopin', title='The Awakening and Selected Short Stories', year=1897, gut=160, repo='The-Awakening-and-Selected-Short-Stories_160', file='160.txt'),
    'ohenry': dict(author='O. Henry', title='The Four Million', year=1906, gut=2776, repo='The-Four-Million_2776', file='2776.txt'),
    'gaskell': dict(author='Elizabeth Gaskell', title='Cranford', year=1853, gut=394, repo='Cranford_394', file='394-0.txt'),
    'suisinfar': dict(author='Sui Sin Far', title='Mrs. Spring Fragrance', year=1912, gut=62940, repo='Mrs-Spring-Fragrance_62940', file='62940-0.txt'),
}
# Short literary lines quoted inside lessons and quick items: (source, the exact words). check_sources.py reads these too.
SNIPPETS = []


def lit(src, words):
    assert src in LIT, src
    SNIPPETS.append((src, plain(words.replace('<br>', ' '))))
    return words


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s):
    return check(small('<strong>One way to say it:</strong> ' + s), 'Compare your sentence')


# ====================================================================== GAME PLAN
def tab_gameplan():
    kinds = tells([
        ('Purpose questions', 'The question usually reads <em>"Which choice best states the main purpose of the text?"</em> The answer says what the text is for: to explain, to describe, to argue, to tell what happened.'),
        ('Function questions', 'One sentence or phrase is underlined, and the question asks for its function <em>in the text as a whole</em>. The answer names the job that part does: it gives an example, a reason, a contrast, a result.'),
        ('Structure questions', 'The question asks for the overall structure of the text. The answer usually names two moves in order: what the text does first, and what it does next.'),
    ])
    water = txt('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. Watering early in the morning gives the soil time to soak the water up, so more of it reaches the plant.')
    four = table(('The question asks for', 'The answer sounds like this'), [
        ('The main idea (Reading 3)', 'Morning watering gets more water to the roots than midday watering does.'),
        ('The purpose', 'To explain why morning is a better time to water plants than midday'),
        ('The function of the second sentence', 'It gives the reason that watering at midday wastes water.'),
        ('The structure', 'It describes a common habit, then recommends a better one.'),
    ], minw=520)
    barrel = 'A rain barrel collects the water that runs off a roof. One storm can fill it, and the stored water can keep a garden green through a dry week. Setting one up takes an afternoon: put the barrel under a downspout, cover the top with a screen to keep out leaves, and attach a hose near the bottom.'
    demo = pick('tiG1', '<span class="pv">%s</span>What is the main purpose of this text?' % barrel,
                ['To explain what a rain barrel is for and how to set one up', 'To argue that homes in dry regions should be required to have rain barrels', 'To describe the screen that keeps leaves out of a rain barrel'],
                'To explain what a rain barrel is for and how to set one up',
                'The first two sentences say what a rain barrel does, and the last gives the steps for setting one up. The text informs. It does not take a side.', 'Purpose', PURP,
                {'To argue that homes in dry regions should be required to have rain barrels': ('notin', 'The text never says what anyone should do or be required to do. Test the verb: this text explains, and it does not argue.'),
                 'To describe the screen that keeps leaves out of a rain barrel': ('narrow', 'The screen is one step in the last sentence. A purpose has to cover the whole text.')},
                qtext=barrel + ' What is the main purpose of this text?')
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('half'), 'The verb fits and the rest does not, or the first move fits and the second does not.', 'Check each part of the choice against the text.'),
        (mtag('part'), 'It describes a different sentence. On function questions, a choice often gives the job of the sentence before or after the underlined one.', 'Does the choice fit the underlined words themselves?'),
        (mtag('narrow'), 'It gives the purpose of one sentence, not of the whole text.', 'Does the choice account for the text from start to finish?'),
        (mtag('opp'), 'It reverses the text: the moves in the opposite order, or support where the text gives a challenge.', 'Which part came first? Does the second part back up the first or go against it?'),
        (mtag('notin'), 'It names something the text never does: an argument it does not make, a comparison it does not draw.', 'Can you point to the sentence that does it?'),
        (mtag('words'), 'It reuses words from the text and makes a different statement with them.', 'Match the job, not the words.'),
    ], minw=600, cls='lab-table')
    return ''.join([
        sec(1, 'What This Sheet Covers'),
        card(p('SAT Reading 3 was about what a text <em>says</em>. This sheet is about what a text <em>does</em> and how it is put together. College Board groups these questions under the name Text Structure and Purpose, and they come in three kinds.')
             + kinds
             + p('The texts are the same kinds as before: science, history, social science, the arts, and stories and poems.', 'margin:12px 0 0;')),
        sec(2, 'The Method: Say What It Does'),
        card(p('One short text can be asked about in four ways. Here is the text from the Game Plan of Reading 3, with the kind of answer each question is looking for.')
             + water + four
             + p('The main idea is a statement about watering. The other three are statements about the <em>text</em>: what it is for, what one sentence does, how it is arranged. They name an action, and many of them begin with a verb.', 'margin:12px 0 0;')
             + steps3([('Find the main idea', 'Read the first and last sentences, as in Reading 3. You need to know what a text says before you can say what it does.'),
                       ('Say what it does', 'Start with a verb. <em>This text explains ___.</em> For an underlined sentence: <em>This sentence gives a reason for ___.</em>'),
                       ('Match the verb, then the rest', 'Check the first words of each choice against your verb. Then check the rest of the choice against the text.')])
             + p('Try it on a short text. Say what the text does, then choose.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>Says and does.</strong> If a choice only repeats what the text says, it answers a main idea question. A purpose, function or structure answer names an action: <em>explains</em>, <em>gives an example</em>, <em>describes, then questions</em>.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in Reading 3, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. These are the labels you will see most on this sheet.')
             + labels
             + p('One more label from Reading 3 appears now and then: ' + mtag('broad') + ' The choice makes a bigger claim than the text does.', 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type: purpose, function or structure. Say what the text or the underlined part does before you read the choices. Then check that the choice you pick fits the text.'),
    ])


# ====================================================================== PURPOSE
def tab_purpose():
    verbs = table(('If the text mainly', 'The answer may begin', 'What to look for'), [
        ('gives facts, steps or causes', '<em>To explain, To describe</em>', 'The text informs and takes no side.'),
        ('tells what a person did or what happened', '<em>To describe, To tell how</em>', 'Events in order, often with dates.'),
        ('reports a study or a discovery', '<em>To present, To describe</em>', 'A question, a method, a result.'),
        ('gives the view of a person it names', '<em>To summarize, To present</em>', 'Phrases such as <em>she argued</em> and <em>he wrote</em>. The view belongs to that person.'),
        ('sets two things side by side', '<em>To compare, To contrast</em>', 'Both things get attention from start to finish.'),
        ('takes a side of its own', '<em>To argue, To criticize, To question</em>', 'The text itself says what should be done, or who is mistaken.'),
    ], minw=600)
    toys = rq(prose('In January 1992, a storm in the North Pacific swept twelve shipping containers off a cargo ship. One of them held 28,800 plastic bath toys: ducks, beavers, turtles and frogs. Ten months later the toys began washing ashore in Alaska, and an oceanographer named Curtis Ebbesmeyer saw an opportunity. He knew where and when the toys had gone into the water, so each one that a beachcomber reported showed how far the surface currents had carried it. He and a colleague used the reports to test a computer model of those currents.'),
              PURPOSE, [
        ('To report that a storm swept shipping containers off a cargo ship in 1992', 'narrow', 'True, but that is the first sentence. The text goes on to what a scientist learned from the toys.', 'swept twelve shipping containers off a cargo ship'),
        ('To argue that shipping companies should pay for the cargo they lose at sea', 'notin', 'The text takes no side on who is responsible. It reports an accident and what a scientist did with it.'),
        ('To explain how an accident at sea became a source of data about ocean currents', OK, 'The first half reports the spill. The second half explains its use: the starting place and date were known, so each toy found on a beach showed where the currents had carried it.', 'each one that a beachcomber reported showed how far the surface currents had carried it'),
        ('To describe the computer model that first predicted where the toys would land', 'words', 'The model comes up in the last sentence, where the reports are used to test it. The text does not describe the model or say that it predicted anything.', 'used the reports to test a computer model of those currents'),
    ], PURP, SCI, 'each one that a beachcomber reported showed how far the surface currents had carried it')
    check_verbs = table(('First words of the choice', 'They fit only if the text'), [
        ('<em>To argue, To recommend</em>', 'says what should be done or believed'),
        ('<em>To criticize</em>', 'finds fault with someone or something'),
        ('<em>To question, To challenge</em>', 'casts doubt on a claim'),
        ('<em>To compare</em>', 'gives real attention to two things'),
        ('<em>To explain</em>', 'tells how or why something happens'),
        ('<em>To describe, To present</em>', 'reports without judging'),
    ], minw=460)
    wall = rq(prose('A popular claim holds that the Great Wall of China is the only human-made structure that can be seen from space. A newspaper cartoon of 1932 went further and said that it could be seen from the Moon. In 2003, China\'s first astronaut, Yang Liwei, came back from orbit and told reporters that he had not seen the wall. The wall is very long, but it is built of materials close in color to the land around it, so it does not stand out. Highways and airport runways are much easier to pick out. From orbit the wall is easy to miss with the unaided eye, and from the Moon it cannot be seen at all.'),
                PURPOSE, [
        ('To show that a popular claim about the Great Wall does not hold up', OK, 'The first two sentences give the claim. The rest counts against it: an astronaut looked and did not see the wall, the wall blends in with the land, and from the Moon it cannot be seen at all.', 'from the Moon it cannot be seen at all'),
        ('To argue that the Great Wall should be repaired so that it can be seen from orbit', 'notin', 'The text never says what should be done with the wall. It reports what can and cannot be seen.'),
        ('To explain how astronauts in orbit take photographs of highways and runways', 'words', 'Highways and runways are in the text as things that are easier to see than the wall. Nothing is said about photographs.', 'Highways and airport runways are much easier to pick out'),
        ('To praise Yang Liwei for being the first astronaut to see the wall from space', 'opp', 'The text says the reverse: he told reporters that he had not seen it.', 'told reporters that he had not seen the wall'),
    ], VERB, SCI, 'from the Moon it cannot be seen at all')
    cranford = rq(prose('Cranford is in possession of the Amazons; all the holders of houses above a certain rent are women. If a married couple come to settle in the town, somehow the gentleman disappears; he is either fairly frightened to death by being the only man in the Cranford evening parties, or he is accounted for by being with his regiment, his ship, or closely engaged in business all the week in the great neighbouring commercial town of Drumble, distant only twenty miles on a railroad. In short, whatever does become of the gentlemen, they are not at Cranford.',
                        intro="The following text is from Elizabeth Gaskell's 1853 novel <em>Cranford</em>. Cranford is a small English town. The Amazons were women warriors in ancient Greek stories.", src='gaskell'),
                  PURPOSE, [
        ('To explain why the men of Cranford prefer to work in a larger town', 'half', 'Business in Drumble is one of several ways the text accounts for a missing husband. It does not say that the men prefer it.', 'closely engaged in business all the week'),
        ('To criticize the women of Cranford for driving their husbands away', 'notin', 'The narrator is playful, not critical, and blames no one. The text says only that the men are somewhere else.'),
        ('To describe an evening party at which only one man is present', 'words', 'Evening parties are mentioned as one reason a man might leave. The text does not describe a party.', 'being the only man in the Cranford evening parties'),
        ('To introduce, in a playful way, a town of women whose men are somehow absent', OK, 'The first sentence makes the point: the town <em>is in possession of the Amazons</em>. The rest jokes about where the husbands go and ends by saying it again: they are <em>not at Cranford</em>.', ['Cranford is in possession of the Amazons', 'they are not at Cranford']),
    ], PLIT, FIC, ['Cranford is in possession of the Amazons', 'they are not at Cranford'])
    return ''.join([
        sec(1, 'What a Text Does'),
        card(label('Concept')
             + p('Most informational texts on the test do one of a few things. The verb at the start of a purpose answer names which one.')
             + verbs
             + hbox(p('<strong>Reporting an argument is not arguing.</strong> A text can say that a scientist <em>argued</em> or <em>objected</em> without taking that side itself. Its purpose is then to present or summarize the view.', 'margin:0;'))
             + label('Worked Example') + rlesson(toys, 'Purpose, worked example')
             + walk(small('<strong>Main idea first.</strong> The first sentence is about a storm and lost containers. The last is about testing a model of ocean currents. Together: toys lost at sea became information about currents.')
                    + small('<strong>Say what it does.</strong> <em>This text explains</em> how a spill of bath toys turned into a way to study currents.')
                    + small('<strong>Match the verb.</strong> Choice B begins <em>To argue</em>, and the text takes no side. The other three begin with verbs that could fit, so read on.')
                    + small('<strong>Then the rest.</strong> Choice A stops at the first sentence. Choice D makes the computer model the subject, and the model appears only at the end. Choice C covers both the accident and its use.'))),
        sec(2, 'Test the Verb First'),
        card(label('Concept')
             + p('When all four choices are about the same subject, the verb often decides. Before you read a whole choice, read its first two or three words and ask one question: does the text do that?')
             + check_verbs
             + label('Try It')
             + p('Read the first and last sentences, type what the text does, then press <em>Show the choices</em>. Start with a verb: <em>This text shows</em>, <em>explains</em>, <em>argues</em>. Your sentence is not graded. It gives you something to match the choices against.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(wall, 'Purpose, Try It 1', first=True, ask='This text &hellip;')
             + own_words('This text shows that a well-known claim about the Great Wall is not true: an astronaut looked for the wall and did not see it, and the text tells why it is hard to see. Only one choice begins with a verb that fits and also gets the rest right.'), green=True),
        sec(3, 'Stories and Poems'),
        card(label('Concept')
             + p('A story or a poem has a purpose too, but it is rarely to explain or to argue. A literary text on the test usually does one of these things.')
             + tells([('Introduce a character', 'The text shows what a person is like through what they do, say and think.'),
                      ('Set a scene', 'The text describes a place or a moment so that you can picture it.'),
                      ('Show a reaction or a change', 'Something happens, and the text shows how a character takes it.'),
                      ('Express a feeling', 'Common in poems: the speaker voices joy, grief, longing or a decision.')])
             + p('Answers often begin <em>To show</em>, <em>To introduce</em>, <em>To portray</em>, <em>To convey</em> or <em>To express</em>. The method does not change: find what the text is mostly about, then say what it does with it. Read the line above the text first. It tells you who the people are.', 'margin:12px 0 0;')
             + label('Try It') + rlesson(cranford, 'Purpose, Try It 2')),
    ])


# ====================================================================== FUNCTION
def tab_function():
    jobs = table(('Job', 'What the sentence does', 'Words that often mark it'), [
        ('Claim', 'States the point that other sentences support', 'Often the first or the last sentence'),
        ('Example', 'Gives one case of a general statement', '<em>for example, for instance, such as</em>'),
        ('Reason', 'Tells why something is so or why it happened', '<em>because, since</em>'),
        ('Result', 'Tells what followed from something', '<em>so, as a result, therefore</em>'),
        ('Contrast', 'Goes against what came before', '<em>but, however, yet, instead</em>'),
        ('Background', 'Tells what was known or believed earlier', '<em>for years, at the time, once</em>'),
        ('Method', 'Tells how a study or a test was carried out', '<em>asked, measured, compared</em>'),
        ('Finding', 'Reports what a study or a test showed', '<em>found, showed</em>'),
    ], minw=560)
    labov = rq(prose('In the 1960s, the linguist William Labov wanted to know whether the way New Yorkers pronounced the letter <em>r</em> varied with social class. He chose three Manhattan department stores: one expensive, one mid-priced and one cheap. <u>In each store, he asked employees where to find an item that he already knew was sold on the fourth floor.</u> He then pretended not to have heard, so that each person said "fourth floor" a second time, more carefully. Employees of the expensive store pronounced the <em>r</em> most often, and employees of the cheapest store pronounced it least.'),
               FUNC_S, [
        ('It states the question about social class that the study was designed to answer.', 'part', 'The question is in the first sentence. The underlined sentence comes later and describes a step of the study.', 'wanted to know whether the way New Yorkers pronounced the letter r varied with social class'),
        ('It describes how Labov got employees to say the words he wanted to hear.', OK, 'The sentence gives the method. By asking for something on the fourth floor, Labov got each employee to say <em>fourth floor</em>, two words with an <em>r</em> in them.', 'he asked employees where to find an item that he already knew was sold on the fourth floor'),
        ('It reports the difference in pronunciation that Labov found among the three stores.', 'part', 'The result is in the last sentence. The underlined sentence tells what Labov did, not what he found.', 'Employees of the expensive store pronounced the r most often'),
        ('It gives a reason to doubt the answers that the employees gave.', 'notin', 'Nothing in the text casts doubt on the study. The answers the employees gave were the ones Labov was hoping to hear.'),
    ], FSEN, SOC, 'he asked employees where to find an item that he already knew was sold on the fourth floor')
    leaves = rq(prose('In summer, the leaves of many trees are green because they are full of chlorophyll, the pigment that captures sunlight. The leaves also hold yellow and orange pigments, but the green covers them. <u>In autumn, as the days grow shorter and the nights cooler, the tree stops making chlorophyll, and the chlorophyll already in the leaf breaks down.</u> The yellows and oranges, which were there all along, can then be seen.'),
                FUNC_S, [
        ('It gives an example of a pigment that captures sunlight.', 'words', 'The pigment that captures sunlight is chlorophyll, named in the first sentence. The underlined sentence is about chlorophyll disappearing.', 'the pigment that captures sunlight'),
        ('It contrasts the trees that lose their leaves in autumn with those that keep them.', 'notin', 'The text is about leaves changing color. It never mentions trees that keep their leaves.'),
        ('It repeats the point of the first sentence in different words.', 'opp', 'The first sentence says the leaves are full of chlorophyll. The underlined sentence says the chlorophyll goes away.', 'they are full of chlorophyll'),
        ('It describes the change that leads to the result in the next sentence.', OK, 'This is a cause and its effect. The chlorophyll breaks down, and the word <em>then</em> in the next sentence marks the result: the yellows and oranges can be seen.', 'the chlorophyll already in the leaf breaks down'),
    ], FLINK, SCI, 'the chlorophyll already in the leaf breaks down')
    ferry = 'The old ferry made its last crossing in 1998. By then it carried only a few cars a day, and <u>on some mornings the crew outnumbered the passengers</u>. The county replaced it with a bridge.'
    detail = pick('tiF1', '<span class="pv">%s</span>Why does the writer include the underlined detail?' % ferry,
                  ['To show how little the ferry was used by the end', 'To suggest that the ferry had too large a crew', 'To explain why the county built the bridge so quickly'],
                  'To show how little the ferry was used by the end',
                  'Without the detail, the text says only <em>a few cars a day</em>. The detail makes that easy to picture: a boat with more workers on it than riders.', 'Function', FDET,
                  {'To suggest that the ferry had too large a crew': ('words', 'The detail mentions the crew, but its point is the passengers: there were almost none.'),
                   'To explain why the county built the bridge so quickly': ('notin', 'The text does not say how quickly the bridge was built.')},
                  qtext=plain(ferry) + ' Why does the writer include the underlined detail (on some mornings the crew outnumbered the passengers)?')
    magi = rq(prose("One dollar and eighty-seven cents. That was all. And sixty cents of it was in pennies. Pennies saved one and two at a time by bulldozing the grocer and the vegetable man and the butcher until one's cheeks burned with the silent imputation of parsimony that such close dealing implied. Three times Della counted it. <u>One dollar and eighty-seven cents.</u> And the next day would be Christmas.",
                    intro='The following text is from O. Henry\'s 1905 short story "The Gift of the Magi." Della has been saving money to buy a present for her husband. To bulldoze someone is to bully them, and parsimony is stinginess.', src='ohenry'),
              FUNC_P, [
        ('It repeats the sum to stress how little Della has to spend.', OK, 'The text opens with the same words and adds <em>That was all</em>. Coming back to the sum after three counts, just before <em>the next day would be Christmas</em>, presses the point.', ['That was all', 'Three times Della counted it']),
        ("It shows that each of Della's three counts gave a different total.", 'opp', 'The sum is the same at the end as at the start. Counting again did not change it.', 'One dollar and eighty-seven cents. That was all'),
        ('It reveals the price of the present that Della hopes to buy.', 'notin', 'The sum is what Della has saved. The text does not give the price of anything.'),
        ('It explains how Della managed to save her pennies.', 'part', 'That is the long fourth sentence, about bargaining with the grocer and the butcher. The underlined words only give the total again.', 'Pennies saved one and two at a time'),
    ], FPHR, FIC, ['That was all', 'Three times Della counted it'])
    return ''.join([
        sec(1, 'What Is This Sentence Doing?'),
        card(label('Concept')
             + p('A function question underlines one sentence and asks what it does <em>in the text as a whole</em>. The answer is not what the sentence says. It is the job the sentence does for the sentences around it. These are the most common jobs.')
             + jobs
             + label('Worked Example') + rlesson(labov, 'Function, worked example')
             + walk(small('<strong>Read the neighbors.</strong> The sentence before names the three stores. The sentence after says that Labov pretended not to hear.')
                    + small('<strong>Say the job.</strong> <em>This sentence tells</em> what Labov did in each store. It is a step in his method.')
                    + small('<strong>Match.</strong> Choice B says the same thing: how he got employees to say certain words.')
                    + small('<strong>Check the others against the right part of the text.</strong> Choice A describes the first sentence, and Choice C describes the last. Both are true of the text. Neither is the job of the underlined sentence.'))),
        sec(2, 'Read the Neighbors'),
        card(label('Concept')
             + p('A good way to find the job of a sentence is to read it together with the sentence before it and the sentence after it, then name the link.')
             + steps3([('Read the sentence before', 'What has the text just said? A general statement, a problem, an expectation?'),
                       ('Name the link', 'Try a linking word in front of the underlined sentence: <em>for example</em>, <em>because</em>, <em>so</em>, <em>but</em>. The one that fits names the job.'),
                       ('Read the sentence after', 'It often confirms the link. A reason is followed by what it explains, and a step is followed by its result.')])
             + hbox(p('<strong>The link is often not written out.</strong> In <em>The road was closed. A tree had fallen across it</em>, the word <em>because</em> does not appear, but the second sentence gives the reason for the first.', 'margin:0;'))
             + label('Try It') + rlesson(leaves, 'Function, Try It 1'), green=True),
        sec(3, 'A Phrase or a Detail'),
        card(label('Concept')
             + p('Sometimes only part of a sentence is underlined, or the question is about one detail. The method is the same on a smaller scale. One useful test: read the text without the underlined words and ask what is missing.')
             + detail
             + p('In stories and poems, an underlined phrase is often a repetition, a comparison or a vivid detail. Ask what it adds. It may stress a point, show a feeling, or make a general statement easier to picture.', 'margin:12px 0 0;')
             + label('Try It') + rlesson(magi, 'Function, Try It 2')),
    ])


# ====================================================================== STRUCTURE
def tab_structure():
    patterns = table(('Pattern', 'First move', 'Second move'), [
        ('Claim, then support', 'States a point', 'Gives an example or evidence for it'),
        ('Earlier view, then new finding', 'Describes what people believed', 'Presents evidence that changes the picture'),
        ('Problem, then solution', 'Describes a difficulty', 'Tells how it was solved'),
        ('Observation, then explanation', 'Reports something that was noticed', 'Explains what caused it'),
        ('Method, then result', 'Tells how a study was done', 'Reports what it found'),
        ('Scene, then reaction', 'Describes a place, a habit or an event', 'Shows what a character does or feels'),
    ], minw=560)
    earth = rq(prose('Around 240 BCE, Eratosthenes, the chief librarian at Alexandria in Egypt, found a way to measure the Earth. He had learned that at noon on the longest day of the year, sunlight reached the bottom of a deep well in Syene, a city to the south, so the sun there was directly overhead. At the same hour in Alexandria, he measured the shadow of an upright stick. The shadow showed that the sun was about one-fiftieth of a circle away from overhead, so the distance between the two cities had to be about one-fiftieth of the way around the Earth. Surveyors had measured that distance as about 5,000 stadia. Multiplying by fifty, Eratosthenes arrived at about 250,000 stadia, a figure that by most estimates is close to the modern one.'),
               STRUCT, [
        ('It describes two observations, then shows how they were used to calculate the size of the Earth.', OK, 'The first three sentences give what Eratosthenes knew and measured: the well at Syene and the shadow at Alexandria. From <em>The shadow showed</em> on, the text reasons from them to a number.', ['he measured the shadow of an upright stick', 'The shadow showed that the sun was about one-fiftieth of a circle away from overhead']),
        ('It gives the modern figure for the size of the Earth, then explains why the ancient figure was far from it.', 'opp', 'The text ends by saying that the figure Eratosthenes reached was close to the modern one.', 'close to the modern one'),
        ('It describes two observations, then explains why later scholars rejected the result that was based on them.', 'half', 'The first move is right: a well and a shadow. The second is not. No scholar in the text rejects the result.', 'he measured the shadow of an upright stick'),
        ('It tells how surveyors measured distances in ancient Egypt, then compares their methods with modern ones.', 'words', 'Surveyors appear in one sentence, which gives the distance they measured. The text does not say how they worked.', 'Surveyors had measured that distance as about 5,000 stadia'),
    ], MOVES, HIS, ['he measured the shadow of an upright stick', 'The shadow showed that the sun was about one-fiftieth of a circle away from overhead'])
    tulips = rq(prose('The story of "tulip mania" has been told since at least 1841, when Charles Mackay put it in a popular book about the madness of crowds. In the Netherlands of the 1630s, the story goes, people of every class traded their savings and even their houses for rare tulip bulbs, and when prices collapsed in February 1637, the country was ruined. The historian Anne Goldgar went back to the records of the time and found something different. The trade involved a fairly small circle of merchants and craftsmen. She could not find anyone who had gone bankrupt because of it, and the wider economy was barely touched.'),
                STRUCT, [
        ('It describes the tulip trade of the 1630s, then explains why prices fell in February 1637.', 'half', 'The collapse is mentioned, but the text never explains what caused it. The second half is about what a historian found in the records.', 'when prices collapsed in February 1637'),
        ("It summarizes a historian's research, then shows how a popular book later distorted it.", 'opp', "The order is reversed. Mackay's book came first, in 1841, and Goldgar's research corrects the story it told.", 'since at least 1841'),
        ('It retells a familiar story, then presents research that corrects it.', OK, 'The first two sentences give the story as it is usually told. The shift comes at <em>The historian Anne Goldgar went back to the records</em>: few people were involved, and she found no one ruined.', 'went back to the records of the time and found something different'),
        ('It states a theory about crowds, then offers tulip mania as the best evidence for it.', 'notin', "Mackay's book about crowds is named, but the text states no theory of its own, and its second half takes the tulip story apart."),
    ], SHIFT, HIS, 'went back to the records of the time and found something different')
    barter = rq(poem([['Life has loveliness to sell,', 'All beautiful and splendid things,', 'Blue waves whitened on a cliff,', 'Soaring fire that sways and sings,', "And children's faces looking up", 'Holding wonder like a cup.'],
                      ['Life has loveliness to sell,', 'Music like a curve of gold,', 'Scent of pine trees in the rain,', 'Eyes that love you, arms that hold,', "And for your spirit's still delight,", 'Holy thoughts that star the night.'],
                      ['Spend all you have for loveliness,', 'Buy it and never count the cost;', 'For one white singing hour of peace', 'Count many a year of strife well lost,', 'And for a breath of ecstasy', 'Give all you have been, or could be.']],
                     intro='The following text is Sara Teasdale\'s poem "Barter," from her 1917 collection <em>Love Songs</em>. To barter is to trade one thing for another.', src='lovesongs'),
                STRUCT, [
        ('The speaker describes the things she once owned, then explains how she lost them.', 'notin', "The poem is not about the speaker's own belongings or about any loss. It lists what life offers to anyone."),
        ('The speaker lists lovely things that life offers, then urges the reader to buy them at any cost.', OK, 'The first two stanzas begin <em>Life has loveliness to sell</em> and give examples. The third turns to commands: <em>Spend all you have</em>, <em>Buy it</em>, <em>Give all</em>.', ['Life has loveliness to sell', 'Spend all you have for loveliness']),
        ('The speaker praises the beauty of nature, then warns that such beauty costs too much.', 'opp', 'The last stanza says the reverse: buy loveliness <em>and never count the cost</em>.', 'Buy it and never count the cost'),
        ('The speaker asks what makes life worth living, then answers by describing a single peaceful hour.', 'words', '<em>One white singing hour of peace</em> is in the last stanza, but as one thing worth paying for. The poem asks no question.', 'For one white singing hour of peace'),
    ], SPOEM, POE, ['Life has loveliness to sell', 'Spend all you have for loveliness'])
    return ''.join([
        sec(1, 'Two Moves'),
        card(label('Concept')
             + p('A structure question asks how the text is organized. Most answers name two moves in order: <em>It does this, then it does that.</em> To find them, split the text into two parts and give each part a verb. These patterns come up often.')
             + patterns
             + p('Check both halves of a choice. When the first move is right and the second is not, the choice is ' + mtag('half'), 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(earth, 'Structure, worked example')
             + walk(small('<strong>Split it.</strong> The first three sentences tell what Eratosthenes knew and what he measured. <em>The shadow showed</em> starts something new: reasoning from those facts.')
                    + small('<strong>Name each part.</strong> Part one describes two observations: sunlight in a well at Syene and a shadow at Alexandria. Part two calculates from them: one-fiftieth of a circle, 5,000 stadia, times fifty.')
                    + small('<strong>Match both moves.</strong> Choice A has both. Choice C starts the same way, but its second move is not in the text: no one rejects the result.'))),
        sec(2, 'Find the Shift'),
        card(label('Concept')
             + p('The place where a text changes direction is the seam between its two moves. Words such as <em>but</em>, <em>however</em>, <em>yet</em>, <em>instead</em> and <em>then</em> mark many of these places, and so does a new date. Sometimes the shift is a new name: the text stops telling a story and brings in a researcher.')
             + p('This is the turn you looked for in Reading 3. There, the turn told you which side the main idea was on. Here, it tells you where the first move ends and the second begins.')
             + label('Try It')
             + p('Find the sentence where the text changes direction and type the two moves, then press <em>Show the choices</em>. Your sentence is not graded.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(tulips, 'Structure, Try It 1', first=True, ask='First the text &hellip;, then it &hellip;')
             + own_words('First the text retells the tulip mania story, then it reports what a historian found in the records, which does not match the story. The shift is the sentence that brings in Anne Goldgar.'), green=True),
        sec(3, 'Poems'),
        card(label('Concept')
             + p('A poem has moves too. Look at the stanzas: often each one does a job, and the last one turns. Common shapes are a description followed by a feeling or a wish, a list followed by a conclusion, and a question followed by an answer. Read by the sentence, as in Reading 3, and watch for the line where the speaker starts doing something new.')
             + label('Try It') + rlesson(barter, 'Structure, Try It 2')),
    ])


# ====================================================================== SKILL PRACTICE
DO = ['Explains how or why', 'Argues for a view', 'Compares two things', 'Tells what happened']
DO_NOTE = {
    'Explains how or why': 'An explanation gives steps or causes and takes no side. Look again at what this text does from its first sentence to its last.',
    'Argues for a view': 'An argument takes a side, often with a word such as <em>should</em>. This text does not ask you to agree with anything.',
    'Compares two things': 'A comparison keeps two things side by side from start to finish. This text stays with one subject.',
    'Tells what happened': 'A text that tells what happened follows one set of events in time order. This text does something else.',
}
JOB = ['Gives an example', 'Gives a reason', 'Marks a contrast', 'States a result']
JOB_NOTE = {
    'Gives an example': 'An example is one case of a general statement. Check whether the first sentence is general and the underlined one is a case of it.',
    'Gives a reason': 'A reason tells why the first sentence is so. Try putting <em>because</em> in front of the underlined sentence.',
    'Marks a contrast': 'A contrast goes against what came before. Try putting <em>but</em> in front of the underlined sentence.',
    'States a result': 'A result is what happened because of the first sentence. Try putting <em>so</em> in front of the underlined sentence.',
}


def verb(sid, text, key, why):
    notes = {o: DO_NOTE[o] for o in DO if o != key}
    return pick(sid, '<span class="pv">%s</span>What does this text mainly do?' % text, DO, key, why, 'Name the verb', VERB, notes, scored=True,
                qtext='%s What does this text mainly do?' % text)


def job(sid, first, under, key, why):
    notes = {o: JOB_NOTE[o] for o in JOB if o != key}
    return pick(sid, '<span class="pv">%s <u>%s</u></span>What does the underlined sentence do?' % (first, under), JOB, key, why, 'Sentence job', FLINK, notes, scored=True,
                qtext='%s [underlined:] %s What does the underlined sentence do?' % (first, under))


def shift(sid, segs, ans, why, miss):
    return tapline(sid, segs, ans, why, miss, 'Find the shift', SHIFT, 'part', scored=True)


def quoted(sid, src, credit, words, question, options, key, why, skill, notes):
    line = '<span class="yw">%s</span><span class="pv">%s</span>%s' % (credit, lit(src, words), question)
    return pick(sid, line, options, key, why, 'Stories and poems', skill, notes, scored=True, qtext='%s %s' % (words.replace('<br><br>', ' // ').replace('<br>', ' / '), plain(question)))


def tab_skill():
    A = ''.join([
        verb('skA1', "A lunar eclipse happens when the Earth passes between the sun and the moon. The Earth's shadow falls across the moon and dims it. Because the three must line up almost exactly, most full moons pass without an eclipse.", 'Explains how or why',
             'The text gives the cause of an eclipse and the reason eclipses are not more frequent. It takes no side.'),
        verb('skA2', 'Frogs and toads are easy to mix up. Most frogs have smooth, moist skin and long legs built for leaping, while most toads have dry, bumpy skin and shorter legs. Frogs tend to stay near water, and toads often live farther from it.', 'Compares two things',
             'Each sentence sets frogs beside toads: their skin, their legs, where they live.'),
        verb('skA3', 'The city should keep its public pools open through September. The weather stays warm for weeks after the pools now close, and many families have nowhere else to swim. Four more weeks would cost little next to the benefit.', 'Argues for a view',
             'The first sentence says what the city <em>should</em> do, and the other two give reasons for doing it.'),
        verb('skA4', 'Lena left for the trailhead before sunrise. By noon she had reached the ridge, where she ate lunch and watched the clouds gather. She was back at her car just as the first rain fell.', 'Tells what happened',
             'The text follows one day in order: before sunrise, by noon, and the return.'),
        verb('skA5', 'A town library is worth far more than it costs. It lends books and tools that few families could buy for themselves, and it gives people who are looking for work a free place to use a computer. Cutting its hours to save money would be a mistake.', 'Argues for a view',
             'The text makes a judgment (<em>worth far more than it costs</em>, <em>would be a mistake</em>) and backs it with reasons.'),
        verb('skA6', 'Popcorn pops because each kernel holds a little water inside a hard shell. As the kernel heats, the water turns to steam and pressure builds. When the shell gives way, the starch inside bursts outward and cools into a white puff.', 'Explains how or why',
             'The text gives the steps that make a kernel pop, in order, with the cause of each.'),
    ])
    B = ''.join([
        job('skB1', 'Many desert animals stay out of the midday heat.', 'The kangaroo rat spends the day in a cool burrow and comes out to feed at night.', 'Gives an example',
            'The first sentence is about many desert animals. The underlined sentence gives one of them.'),
        job('skB2', "Most of the orchestra's concerts sell out weeks ahead.", 'Its Tuesday afternoon rehearsals, however, are free and open to anyone.', 'Marks a contrast',
            'The concerts are hard to get into, and the rehearsals are not. The word <em>however</em> marks the contrast.'),
        job('skB3', 'The town pool stayed closed for all of June.', 'A pump had failed, and the replacement part took weeks to arrive.', 'Gives a reason',
            'The underlined sentence tells why the pool was closed. You could join the two sentences with <em>because</em>.'),
        job('skB4', 'A late frost killed most of the apple blossoms in April.', 'The fall harvest was the smallest in ten years.', 'States a result',
            'Fewer blossoms meant fewer apples. You could join the two sentences with <em>so</em>.'),
        job('skB5', 'The lighthouse keeper lit the lamp early that evening.', 'A bank of fog was already moving in from the sea.', 'Gives a reason',
            'The fog is why the keeper lit the lamp early. No linking word is written, but <em>because</em> fits.'),
        job('skB6', 'Several shops on Main Street have been open for generations.', 'The hardware store on the corner has belonged to one family since 1921.', 'Gives an example',
            'The first sentence is general. The underlined sentence gives one shop that fits it.'),
    ])
    C = ''.join([
        shift('skC1', ['Everyone in the neighborhood assumed that the old theater would be torn down.', 'The city had other plans.', 'It bought the building that spring and reopened it two years later as a community arts center.'], 1,
              'The first sentence gives what people assumed. The second turns against it, and the third tells what happened.',
              {0: 'That sentence gives what people assumed. The shift is where the text turns against it.', 2: 'That sentence tells what happened. The text had already turned one sentence earlier.'}),
        shift('skC2', ['On long voyages, sailors once fell ill with scurvy, a disease that weakened them and loosened their teeth.', 'On some voyages it killed more than half the crew.', "In 1747, a ship's doctor named James Lind gave oranges and lemons to two of his sick sailors.", 'Within a week, one of them was well enough to go back to work.'], 2,
              'The first two sentences describe the problem. The third begins the move toward a solution.',
              {0: 'That sentence introduces the problem. Look for where the text starts moving toward a solution.', 1: 'That sentence is still describing the problem.', 3: 'That sentence gives the outcome. The shift toward a solution began one sentence earlier.'}),
        shift('skC3', ['Supporters of the new stadium say it will bring jobs to the neighborhood.', 'They point to the restaurants and shops that might open nearby.', 'They also note that the site has stood empty for years.', 'Critics answer that most of the jobs would last only as long as the construction.'], 3,
              'Three sentences give the case for the stadium. The last brings in the other side.',
              {0: 'That sentence begins the case for the stadium. The shift is where the other side comes in.', 1: 'That sentence is still part of the case for the stadium.', 2: 'That sentence adds one more point for the stadium. The shift comes next.'}),
        shift('skC4', ['The engineers expected the new bridge to carry about 20,000 cars a day.', 'In its first year it carried nearly twice that number.', 'Traffic backed up at both ends each morning.', 'Within five years the city was planning a second bridge.'], 1,
              'The first sentence gives what was expected. The second gives what happened, and the rest follows from it.',
              {0: 'That sentence gives the expectation. The shift is where the text turns to what happened.', 2: 'That sentence follows from the shift. The text had already turned one sentence earlier.', 3: 'That sentence gives the final outcome. The shift came earlier.'}),
        shift('skC5', ['The morning passed quietly at the bakery.', 'Regular customers came and went, and the bread sold as it did on any other day.', 'Then, a little after noon, the lights went out.', 'The ovens began to cool, and Rosa stood looking at forty unbaked loaves.'], 2,
              'Two sentences describe an ordinary morning. <em>Then</em> marks the event that changes it.',
              {0: 'That sentence sets the ordinary scene. Look for the event that interrupts it.', 1: 'That sentence is still describing the ordinary morning.', 3: 'That sentence shows what followed. The shift was the event one sentence earlier.'}),
        shift('skC6', ['A century ago, the river that runs through the city was lined with mills, and its water ran with dye.', 'Fish had vanished from it.', 'Today the mills are apartments, the water is clear, and herons hunt along the banks.'], 2,
              'The first two sentences describe the river in the past. <em>Today</em> turns to the present.',
              {0: 'That sentence describes the river a century ago. The shift is where the text moves to the present.', 1: 'That sentence is still about the past.'}),
    ])
    D = ''.join([
        quoted('skD1', 'lovesongs', 'Sara Teasdale, "The Look"',
               "Strephon kissed me in the spring,<br>Robin in the fall,<br>But Colin only looked at me<br>And never kissed at all.<br><br>Strephon's kiss was lost in jest,<br>Robin's lost in play,<br>But the kiss in Colin's eyes<br>Haunts me night and day.",
               'How is the poem organized?',
               ["Each stanza names two kisses, then sets Colin's look against them.", 'The first stanza tells of three kisses, and the second tells how each one ended.', 'The speaker praises Strephon and Robin, then explains why she refused Colin.'],
               "Each stanza names two kisses, then sets Colin's look against them.",
               'Both stanzas have the same shape: two lines for Strephon and Robin, then <em>But</em> and two lines for Colin, whose look has stayed with the speaker.', SPOEM,
               {'The first stanza tells of three kisses, and the second tells how each one ended.': ('half', 'Colin <em>never kissed at all</em>, so there are two kisses, not three. The second stanza says which memory has lasted.'),
                'The speaker praises Strephon and Robin, then explains why she refused Colin.': ('notin', 'The poem does not praise the first two, and it does not say that the speaker refused anyone.')}),
        quoted('skD2', 'flame', 'Sara Teasdale, "The Coin"',
               "Into my heart's treasury<br>I slipped a coin<br>That time cannot take<br>Nor a thief purloin,{--}<br>Oh better than the minting<br>Of a gold-crowned king<br>Is the safe-kept memory<br>Of a lovely thing.",
               'Why does the speaker call the memory <em>a coin</em>?',
               ['To admit that she values money more than she values her memories', 'To present the memory as a treasure that cannot be lost or stolen', 'To suggest that the memory is fading the way an old coin wears down'],
               'To present the memory as a treasure that cannot be lost or stolen',
               'A coin in a treasury is something valuable that is kept safe. The speaker says that time cannot take this one and no thief can purloin, or steal, it. The last lines say what it is: the memory of a lovely thing.', FPHR,
               {'To admit that she values money more than she values her memories': ('opp', 'The poem says the memory is <em>better than</em> any coin a king could mint.'),
                'To suggest that the memory is fading the way an old coin wears down': ('opp', 'The speaker says that <em>time cannot take</em> this coin. The memory is <em>safe-kept</em>.')}),
        quoted('skD3', 'rossetti', 'Christina Rossetti, "A Birthday"',
               'My heart is like a singing bird<br>Whose nest is in a watered shoot;<br>My heart is like an apple-tree<br>Whose boughs are bent with thickset fruit;<br>My heart is like a rainbow shell<br>That paddles in a halcyon sea;<br>My heart is gladder than all these<br>Because my love is come to me.',
               'Why does the speaker name a singing bird, an apple-tree and a rainbow shell?',
               ['To describe the garden where she is waiting for the person whom she loves', 'To list the gifts that she has been given for her birthday this year', 'To picture her gladness, which she then says is greater than all three'],
               'To picture her gladness, which she then says is greater than all three',
               'Each one is a comparison that begins <em>My heart is like</em>. The last two lines go a step further: her heart is <em>gladder than all these</em>, and they give the reason.', FDET,
               {'To describe the garden where she is waiting for the person whom she loves': ('notin', 'The bird, the tree and the shell are comparisons. The lines do not describe a place where the speaker waits.'),
                'To list the gifts that she has been given for her birthday this year': ('notin', 'These are things her heart is <em>like</em>. No gifts are mentioned.')}),
        quoted('skD4', 'suisinfar', 'Sui Sin Far, "Mrs. Spring Fragrance"',
               'When Mrs. Spring Fragrance first arrived in Seattle, she was unacquainted with even one word of the American language. Five years later her husband, speaking of her, said: "There are no more American words for her learning." And everyone who knew Mrs. Spring Fragrance agreed with Mr. Spring Fragrance.',
               "Why does the narrator quote the husband's remark?",
               ['To show how completely she has learned the language in five years', 'To suggest that her husband is tired of hearing her practice', 'To show that she still knows hardly a word of the language'],
               'To show how completely she has learned the language in five years',
               'The first sentence says she arrived knowing not one word. The remark gives the other end of the change: by his account there are no words left for her to learn.', FDET,
               {'To suggest that her husband is tired of hearing her practice': ('notin', 'Nothing in the lines shows that he is tired of anything. The remark is praise, and everyone agrees with it.'),
                'To show that she still knows hardly a word of the language': ('opp', 'That was true when she arrived. The remark comes five years later and says the reverse.')}),
        quoted('skD5', 'lovesongs', 'Sara Teasdale, "Faults"',
               'They came to tell your faults to me,<br>They named them over one by one;<br>I laughed aloud when they were done,<br>I knew them all so well before,{--}<br>Oh, they were blind, too blind to see<br>Your faults had made me love you more.',
               'What is the main purpose of the poem?',
               ["To thank the people who came to warn the speaker about someone's faults", 'To declare that the speaker loves someone more because of their faults', 'To admit that the speaker had been too blind to notice those faults before'],
               'To declare that the speaker loves someone more because of their faults',
               'The poem builds to its last line: <em>Your faults had made me love you more</em>. The visitors and their list lead up to that statement.', PLIT,
               {"To thank the people who came to warn the speaker about someone's faults": ('opp', 'The speaker laughs at them and calls them <em>blind</em>.'),
                'To admit that the speaker had been too blind to notice those faults before': ('words', '<em>Blind</em> describes the people who came. The speaker <em>knew them all so well before</em>.')}),
        quoted('skD6', 'lowell', 'Amy Lowell, "The Taxi"',
               'When I go away from you<br>The world beats dead<br>Like a slackened drum.',
               'What does the comparison to <em>a slackened drum</em> do?',
               ['It suggests that the speaker is glad to leave the noise of the city.', 'It tells the reader that the person being left plays the drums.', 'It shows how lifeless the world seems to the speaker when the two are apart.'],
               'It shows how lifeless the world seems to the speaker when the two are apart.',
               'A drum with a slack skin makes a dull, flat sound. The comparison says that the world sounds that way to the speaker once she has left.', FPHR,
               {'It suggests that the speaker is glad to leave the noise of the city.': ('notin', 'The lines mention no city and no gladness. When the speaker leaves, the world goes dead.'),
                'It tells the reader that the person being left plays the drums.': ('words', 'The drum is a comparison for the world. No one in the lines plays one.')}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the method. Each item gives you feedback right away. There is no time limit here. Building comfort with saying what a text does is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Name the Verb', 'Each short text mainly does one of four things. Choose the one that fits. This is the check to run on the first words of a purpose choice.', A, 0),
        setbox('B', 'What Is the Sentence Doing?', 'Read both sentences, then say what the underlined one does for the sentence before it.', B, 1),
        setbox('C', 'Find the Shift', 'Tap the sentence where the text changes direction: the sentence where the second move begins.', C, 2),
        setbox('D', 'Stories and Poems', 'Each item quotes a few lines. Read them by the sentence, then say what the lines, or one part of them, are doing.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        rq(prose('When a dung beetle has shaped a ball of dung, it rolls the ball away from the pile in a straight line, because other beetles wait near the pile to steal it. The beetles keep to a straight path even on clear nights with no moon, and in 2013 a team of biologists reported how. Beetles fitted with small cardboard caps that blocked their view of the sky rolled around aimlessly. In a planetarium, beetles kept a straight course when the dome showed only the Milky Way, and they wandered when it was dark. The beetles, the team concluded, steer by the band of light that the Milky Way makes across the sky.'),
           PURPOSE, [
            ('To explain why a dung beetle rolls its ball away from the pile where the ball was made', 'narrow', 'The first sentence gives that reason, and the text then leaves it behind. The rest is about how the beetles keep a straight path at night.', 'because other beetles wait near the pile to steal it'),
            ('To describe experiments showing that dung beetles steer by the Milky Way', OK, 'The text raises a question (how do the beetles keep straight on moonless nights?), reports two tests, and ends with what the team concluded.', 'steer by the band of light that the Milky Way makes across the sky'),
            ('To argue that a planetarium is a better place than a field for studying insects', 'notin', 'The text does not compare places to study insects, and it does not argue. It reports what a team found.'),
            ('To question whether dung beetles can keep to a straight path after dark', 'opp', 'The text reports as a fact that they can, even on nights with no moon. Its question is how.', 'The beetles keep to a straight path even on clear nights with no moon'),
           ], PURP, SCI, 'steer by the band of light that the Milky Way makes across the sky'),
        rq(prose('Before 1840, the cost of mailing a letter in Britain depended on how far it traveled and how many sheets of paper it held, and the person who received it usually paid. In 1837, a former schoolteacher named Rowland Hill published a pamphlet calling for one low price for a letter sent anywhere in the country. <u>He expected that people would send many more letters if postage were cheap.</u> In 1840, Britain adopted a single rate of one penny for a letter of up to half an ounce, and a one-penny stamp, the Penny Black, went on sale that May. The number of letters mailed in Britain more than doubled, from 76 million in 1839 to 169 million in 1840.'),
           FUNC_S, [
            ('It explains why the person who received a letter usually paid for it.', 'notin', 'The text says who usually paid. It never says why, and the underlined sentence is about what Hill expected.'),
            ('It describes the system of postage that Hill wanted to replace.', 'part', 'That is the first sentence. The underlined sentence looks ahead to what cheap postage would bring.', 'depended on how far it traveled and how many sheets of paper it held'),
            ('It reports what happened to the mail once the new rate took effect.', 'part', 'That is the last sentence. The underlined sentence comes before the change and gives only what Hill expected.', 'The number of letters mailed in Britain more than doubled'),
            ('It states an expectation that the last sentence shows to be correct.', OK, 'The underlined sentence gives what Hill expected: cheap postage, many more letters. The last sentence reports that the number of letters more than doubled in a year.', 'The number of letters mailed in Britain more than doubled'),
           ], FSEN, HIS, 'The number of letters mailed in Britain more than doubled'),
        rq(prose(['Little Mrs. Sommers one day found herself the unexpected possessor of fifteen dollars. It seemed to her a very large amount of money, and the way in which it stuffed and bulged her worn old porte-monnaie gave her a feeling of importance such as she had not enjoyed for years.',
                  'The question of investment was one that occupied her greatly. For a day or two she walked about apparently in a dreamy state, but really absorbed in speculation and calculation. She did not wish to act hastily, to do anything she might afterward regret.'],
                 intro='The following text is from Kate Chopin\'s 1897 short story "A Pair of Silk Stockings." A porte-monnaie is a small purse.', src='chopin'),
           PURPOSE, [
            ('To show how much an unexpected sum of money matters to a character', OK, 'The text gives the sum, then stays with its effect on her: it seems <em>a very large amount</em>, it makes her feel important, and she spends days deciding how to use it.', ['It seemed to her a very large amount of money', 'The question of investment was one that occupied her greatly']),
            ('To explain how a character lost the comfortable life she once had', 'notin', 'The text suggests that money has been scarce for years. It does not say that she was ever comfortable, or how that changed.'),
            ('To describe a character who spends a gift of money the moment she gets it', 'opp', 'She does the reverse. She thinks for a day or two because she <em>did not wish to act hastily</em>.', 'She did not wish to act hastily'),
            ('To suggest that a character feels guilty about money she has not earned', 'notin', 'Nothing in the text shows guilt. The money gives her <em>a feeling of importance</em>.'),
           ], PLIT, FIC, ['It seemed to her a very large amount of money', 'The question of investment was one that occupied her greatly']),
        rq(prose('In a famous series of experiments that began in the 1960s, the psychologist Walter Mischel offered preschoolers a choice: one treat now, or two if they could wait alone with the first for several minutes. Follow-up studies found that the children who had waited longer tended to do better in school as teenagers, and the test became known as proof that self-control in childhood predicts success later on. In 2018, researchers analyzed the results of a similar test that had been given to a larger and more varied group of children. Once they took family background and early skills into account, most of the link between waiting and later achievement disappeared.'),
           STRUCT, [
            ('It describes how an experiment was carried out, then explains why later researchers could not repeat it.', 'half', 'The first part fits: the text does describe the experiment. But it never says that anyone failed to repeat it. A similar test was given to a larger group.', 'a similar test that had been given to a larger and more varied group of children'),
            ('It states a claim about self-control, then gives two studies that support the claim.', 'opp', 'The 2018 study does not support the claim. It found that most of the link disappeared once family background was taken into account.', 'most of the link between waiting and later achievement disappeared'),
            ('It presents a well-known finding, then describes later research that weakens it.', OK, 'The first two sentences give the experiment and what it was taken to prove. The last two give the 2018 study, in which most of the link disappeared.', 'In 2018, researchers analyzed the results of a similar test'),
            ('It compares two groups of children, then argues that one group was treated unfairly.', 'notin', 'The text mentions an early group and a later, more varied one. It makes no claim about how anyone was treated.'),
           ], MOVES, SOC, 'In 2018, researchers analyzed the results of a similar test'),
        rq(prose('Male bowerbirds, which live in Australia and New Guinea, court females by building a bower, a structure of sticks on the ground, and decorating it with objects they have collected. The males are particular about what they collect. <u>A satin bowerbird, for instance, gathers mostly blue objects: parrot feathers, flowers and, near towns, bottle caps and drinking straws.</u> When a female arrives, he struts and calls in front of the bower, often holding one of his decorations in his bill. If the display impresses her, she chooses him as her mate.'),
           FUNC_S, [
            ('It gives an example of the statement made in the sentence before it.', OK, 'The sentence before it is general: the males are particular about what they collect. The underlined sentence, with <em>for instance</em>, gives one case: a species that gathers mostly blue things.', 'The males are particular about what they collect'),
            ('It explains why female bowerbirds are drawn to the color blue.', 'notin', 'The text never says that females prefer blue or why they would. The underlined sentence is about what one kind of male gathers.'),
            ('It contrasts satin bowerbirds with birds that build no bowers.', 'notin', 'The text does not mention any bird that builds no bower. The underlined sentence gives an example, not a contrast.'),
            ('It describes what a male does when a female comes to his bower.', 'part', 'That is the next sentence. The underlined sentence is about the objects he gathers beforehand.', 'he struts and calls in front of the bower'),
           ], FLINK, SCI, 'The males are particular about what they collect'),
        rq(prose('Violins made by Antonio Stradivari in the years around 1700 sell for millions of dollars, and many musicians say that no modern instrument can match their sound. In 2010, researchers put that belief to a test at a violin competition in Indianapolis. Twenty-one experienced players tried six violins, three old Italian ones and three new ones, in a dim room while wearing dark goggles, so that they could not tell which was which. Most of the players could not pick out the old violins, and the instrument they liked best was a new one.'),
           PURPOSE, [
            ('To argue that old Italian violins should no longer sell for such high prices', 'notin', 'The text reports a test and its result. It does not say what a violin should cost, so it does not argue for anything.'),
            ('To explain how Stradivari built violins that musicians still admire', 'half', 'Musicians do admire the violins. But the text says only when Stradivari made them, not how he built them.', 'many musicians say that no modern instrument can match their sound'),
            ('To criticize the players who failed to recognize a Stradivari', 'notin', 'The text reports that most players could not pick out the old violins. It does not blame them for it.'),
            ('To describe a test of a widely held belief about old violins', OK, 'The first sentence gives the belief, and the rest reports how researchers tested it and what they found. The text describes. It does not take a side.', 'researchers put that belief to a test'),
           ], VERB, ART, 'researchers put that belief to a test'),
        rq(poem([['There will come soft rains and the smell of the ground,', 'And swallows circling with their shimmering sound;'], ['And frogs in the pools singing at night,', 'And wild plum-trees in tremulous white;'],
                 ['Robins will wear their feathery fire', 'Whistling their whims on a low fence-wire;'], ['And not one will know of the war, not one', 'Will care at last when it is done.'],
                 ['Not one would mind, neither bird nor tree', 'If mankind perished utterly;'], ['And Spring herself, when she woke at dawn,', 'Would scarcely know that we were gone.']],
                intro='The following text is Sara Teasdale\'s poem "There Will Come Soft Rains," from her 1920 collection <em>Flame and Shadow</em>.', src='flame'),
           STRUCT, [
            ('The speaker describes a spring ruined by war, then imagines the land slowly healing.', 'opp', 'The spring in the poem is not ruined. Its birds, frogs and trees do not even <em>know of the war</em>.', 'And not one will know of the war'),
            ('The speaker pictures a peaceful spring, then says that nature would not miss humankind.', OK, 'The first three stanzas list the sounds and sights of spring. The last three turn to the war and to people: not one bird or tree would mind if they were gone.', ['There will come soft rains', 'Would scarcely know that we were gone']),
            ('The speaker lists the birds and trees she loves, then explains what each one means to her.', 'half', 'The poem does begin with a list of birds and trees. It never says what they mean to the speaker. It turns to what they would not notice.', 'Robins will wear their feathery fire'),
            ('The speaker asks whether nature cares about people, then lets Spring give the answer.', 'notin', 'The poem asks no question, and Spring does not speak. The speaker makes the statements herself.'),
           ], SPOEM, POE, ['There will come soft rains', 'Would scarcely know that we were gone']),
        rq(prose('"And a Cockney, besides!" said Lucy, who had been further saddened by the Signora\'s unexpected accent. "It might be London." <u>She looked at the two rows of English people who were sitting at the table; at the row of white bottles of water and red bottles of wine that ran between the English people; at the portraits of the late Queen and the late Poet Laureate that hung behind the English people, heavily framed; at the notice of the English church (Rev. Cuthbert Eager, M. A. Oxon.), that was the only other decoration of the wall.</u> "Charlotte, don\'t you feel, too, that we might be in London? I can hardly believe that all kinds of other things are just outside. I suppose it is one\'s being so tired."',
                 intro="The following text is from E. M. Forster's 1908 novel <em>A Room with a View</em>. Lucy and her cousin Charlotte, who are English, have just sat down to dinner at a small hotel in Florence, Italy. The Signora is the woman who runs it.", src='forster'),
           FUNC_S, [
            ('It shows that Lucy is glad to find so many English guests at the hotel.', 'opp', 'Lucy is <em>saddened</em>, not glad. She has come to Italy and finds a room that could be in London.', 'who had been further saddened'),
            ('It introduces the guests who will become important later in the story.', 'notin', 'The sentence names no guest. It mentions rows of English people, bottles, portraits and a notice.'),
            ('It lists what Lucy sees to show why the room reminds her of London.', OK, 'Just before the sentence, Lucy says <em>It might be London</em>. The sentence gives her reasons: English people, English portraits, a notice from the English church.', 'It might be London'),
            ('It suggests that Lucy is too tired to take in the room around her.', 'words', 'Lucy does say she is tired, but the sentence shows her noticing one detail after another.', "I suppose it is one's being so tired"),
           ], FDET, FIC, 'It might be London'),
        rq(prose('In the early 1800s, the Cherokee language had no written form. Sequoyah, a Cherokee silversmith who had never learned to read, spent about twelve years working out a set of symbols, one for each syllable of the spoken language. He finished in the early 1820s with 86 characters. Because each one stood for a sound that speakers already knew, a learner could be reading within weeks, and within a few years thousands of Cherokee could read and write in the new system. In 1828, a newspaper, the <em>Cherokee Phoenix</em>, began printing in both Cherokee and English.'),
           PURPOSE, [
            ('To compare the Cherokee writing system with the English alphabet', 'words', 'English comes up only as the second language of the newspaper. The text does not compare the two ways of writing.', 'began printing in both Cherokee and English'),
            ('To tell how Sequoyah created a way to write Cherokee and how quickly it spread', OK, "The text moves from a language with no writing, to Sequoyah's twelve years of work, to how fast people learned the system and put it to use.", 'within a few years thousands of Cherokee could read and write in the new system'),
            ('To describe a newspaper that began printing in Cherokee in 1828', 'narrow', 'True of the last sentence only. The newspaper is one sign of how far the writing system had spread.', 'began printing in both Cherokee and English'),
            ('To argue that other languages should have a symbol for each of their syllables', 'broad', 'The text describes one writing system. It makes no claim about what other languages should do.'),
           ], PURP, HIS, 'within a few years thousands of Cherokee could read and write in the new system'),
        rq(prose('In 1934, the department store owner Edgar Kaufmann asked the architect Frank Lloyd Wright to design a weekend house on land his family owned in Pennsylvania, beside a waterfall they loved. The Kaufmanns expected a house across the stream from the falls, where they could sit and look at them. <u>Wright placed the house directly on top of the waterfall instead.</u> He wanted the family to live with the falls, not just to look at them. In the finished house, known as Fallingwater, the sound of the water can be heard throughout the house.'),
           FUNC_S, [
            ('It reports a decision that went against what the sentence before it describes.', OK, 'The sentence before gives what the Kaufmanns expected: a house facing the falls. The underlined sentence, with <em>instead</em>, says what Wright did.', 'The Kaufmanns expected a house across the stream from the falls'),
            ('It gives the reason for a choice that Wright makes in the sentence that follows it.', 'opp', 'It is the other way around. The underlined sentence states the choice, and the next sentence gives the reason.', 'He wanted the family to live with the falls'),
            ('It explains why the Kaufmanns hired Wright to design the house.', 'notin', 'The text says that Kaufmann asked Wright to design the house. It does not say why he chose him.'),
            ('It describes what a visitor notices inside the finished house.', 'part', 'That is the last sentence, about the sound of the water. The underlined sentence is about where the house was put.', 'the sound of the water can be heard throughout the house'),
           ], FLINK, ART, 'The Kaufmanns expected a house across the stream from the falls'),
        rq(prose("Newland Archer was a quiet and self-controlled young man. Conformity to the discipline of a small society had become almost his second nature. It was deeply distasteful to him to do anything melodramatic and conspicuous, anything Mr. van der Luyden would have deprecated and the club box condemned as bad form. But he had become suddenly unconscious of the club box, of Mr. van der Luyden, of all that had so long enclosed him in the warm shelter of habit. He walked along the semi-circular passage at the back of the house, and opened the door of Mrs. van der Luyden's box as if it had been a gate into the unknown.",
                 intro="The following text is from Edith Wharton's 1920 novel <em>The Age of Innocence</em>. Newland Archer is at the theater, where he has been sitting with other men in a box that belongs to their club.", src='wharton'),
           STRUCT, [
            ("It recounts a character's reckless youth, then explains how he learned self-control.", 'opp', 'The order is reversed. The text begins with his self-control and ends with him setting it aside.', 'Newland Archer was a quiet and self-controlled young man'),
            ('It describes a crowded theater, then follows a character as he leaves the building.', 'notin', 'The text does not describe a crowd, and Archer does not leave. He walks to another box in the same theater.'),
            ("It describes a character's habit of conforming, then shows him breaking it.", OK, "The first three sentences describe a man who avoids anything conspicuous. At <em>But</em>, he forgets all of that and walks to Mrs. van der Luyden's box.", ['Conformity to the discipline of a small society had become almost his second nature', 'But he had become suddenly unconscious of the club box']),
            ('It presents what other people think of a character, then gives his opinion of them.', 'half', "Other people's judgment does come up: what Mr. van der Luyden and the club box would condemn. But the text never gives Archer's opinion of them.", 'the club box condemned as bad form'),
           ], SHIFT, FIC, ['Conformity to the discipline of a small society had become almost his second nature', 'But he had become suddenly unconscious of the club box']),
        rq(prose("In the early 1900s, astronomers could measure how bright a star looked from Earth, but for most stars they could not tell a dim one nearby from a brilliant one far away. Henrietta Leavitt, who worked at the Harvard College Observatory, studied stars whose brightness rises and falls in a regular cycle. In 1912 she reported a pattern in one group of these stars: the longer the cycle, the brighter the star truly is. Her finding gave astronomers <u>a way to work out how far away such a star is</u>. By timing the cycle, they could learn the star's true brightness, compare it with how bright the star looked, and calculate its distance."),
           FUNC_P, [
            ('It describes the method Leavitt used to measure the cycles of the stars.', 'notin', 'The text says that she studied these stars. It does not describe how she measured them.'),
            ('It explains why the brightness of some stars rises and falls.', 'words', '<em>Rises and falls</em> comes from the second sentence, which says only that these stars change. The text never explains why.', 'whose brightness rises and falls in a regular cycle'),
            ('It restates the problem that astronomers faced in the early 1900s.', 'part', 'The problem is in the first sentence: no way to tell a near star from a far one. The underlined words name the answer to it.', 'they could not tell a dim one nearby from a brilliant one far away'),
            ("It states what Leavitt's finding made possible for astronomers.", OK, "The words follow <em>Her finding gave astronomers</em>, so they name what the pattern was good for: a way to find a star's distance. The last sentence explains how.", 'a way to work out how far away such a star is'),
           ], FPHR, SCI, 'a way to work out how far away such a star is'),
        rq(prose('In her 1961 book <em>The Death and Life of Great American Cities</em>, Jane Jacobs challenged the city planners of her day. Many planners wanted to clear crowded old neighborhoods and replace them with apartment towers set in open parkland. Jacobs objected that such plans removed the very thing that keeps a street safe. A busy sidewalk lined with shops and front doors, she wrote, is watched all day by the people who live and work along it. These "eyes upon the street," in her phrase, do more to discourage crime than an empty lawn can.'),
           PURPOSE, [
            ("To summarize Jane Jacobs's objection to the city planning of her time", OK, 'The text reports what planners wanted and what Jacobs said against it. Phrases such as <em>Jacobs objected</em> and <em>she wrote</em> show that the argument is hers. The text summarizes it.', 'Jacobs objected that such plans removed the very thing that keeps a street safe'),
            ('To argue that crowded old neighborhoods ought to be torn down', 'opp', "That was the planners' view, and the text is about Jacobs's case against it.", 'Many planners wanted to clear crowded old neighborhoods'),
            ('To compare the crime rates of busy streets and quiet ones', 'notin', "The text gives Jacobs's claim that watched streets discourage crime. It reports no crime rates and makes no comparison of its own."),
            ('To question whether Jacobs understood the planners she criticized', 'notin', 'The text never doubts Jacobs. It presents her objection without judging it.'),
           ], VERB, SOC, 'Jacobs objected that such plans removed the very thing that keeps a street safe'),
        rq(prose('<u>None of them knew the colour of the sky.</u> Their eyes glanced level, and were fastened upon the waves that swept toward them. These waves were of the hue of slate, save for the tops, which were of foaming white, and all of the men knew the colours of the sea. The horizon narrowed and widened, and dipped and rose, and at all times its edge was jagged with waves that seemed thrust up in points like rocks.',
                 intro='The following text is from Stephen Crane\'s 1897 short story "The Open Boat." Four men are in a small boat on a rough sea.', src='crane'),
           FUNC_S, [
            ('It establishes that the events of the story take place at night.', 'notin', 'Nothing says it is night. The men can see that the waves are slate with white tops, so there is light to see by.'),
            ("It suggests how completely the men's attention is fixed on the sea.", OK, 'The next sentence explains it: their eyes <em>were fastened upon the waves</em>. They know the colours of the sea and not of the sky because the waves are all they watch.', 'were fastened upon the waves that swept toward them'),
            ('It shows that the men disagree about what they are looking at.', 'opp', '<em>None of them</em> and <em>all of the men</em> treat the men as one group that sees the same thing.', 'all of the men knew the colours of the sea'),
            ('It explains why the waves appear to be the hue of slate.', 'words', '<em>The hue of slate</em> describes the waves in the third sentence. The first sentence gives no reason for their colour.', 'These waves were of the hue of slate'),
           ], FSEN, FIC, 'were fastened upon the waves that swept toward them'),
        rq(prose('For centuries, sailors out of sight of land could work out how far north or south they were, but they could only guess how far east or west, and many ships were lost as a result. In 1714, the British Parliament offered a large prize for a practical way to find longitude at sea. Leading astronomers expected the answer to come from the moon and stars. It came instead from John Harrison, a carpenter who had taught himself to make clocks and who spent decades building timekeepers that stayed accurate on a rolling ship. On a voyage to Jamaica that began in 1761, his fourth design lost only about five seconds.'),
           STRUCT, [
            ('It describes an invention, then lists the reasons it failed when it was tested at sea.', 'opp', 'The timekeeper did not fail. On the voyage to Jamaica it lost only about five seconds.', 'his fourth design lost only about five seconds'),
            ('It compares two ways of finding longitude, then explains why Parliament rejected both.', 'half', 'Two approaches do appear: the moon and stars, and a clock. The text does not say that Parliament rejected either one.', 'Leading astronomers expected the answer to come from the moon and stars'),
            ('It tells the story of one shipwreck, then describes the law that was passed in response.', 'notin', "The text mentions lost ships in general and tells no single ship's story. It also goes on past the prize to the solution."),
            ('It presents a long-standing problem, then tells how an unlikely person solved it.', OK, 'The first two sentences set out the problem and the prize. The rest tells who solved it: a carpenter with a clock, when astronomers were expected to.', 'It came instead from John Harrison'),
           ], MOVES, HIS, 'It came instead from John Harrison'),
        rq(poem([['I will be the gladdest thing', 'Under the sun!', 'I will touch a hundred flowers', 'And not pick one.'], ['I will look at cliffs and clouds', 'With quiet eyes,', 'Watch the wind bow down the grass,', 'And the grass rise.'],
                 ['And when lights begin to show', 'Up from the town,', 'I will mark which must be mine,', 'And then start down!']],
                intro='The following text is Edna St. Vincent Millay\'s poem "Afternoon on a Hill," from her 1917 collection <em>Renascence and Other Poems</em>.', src='millay'),
           PURPOSE, [
            ('To recall a hill where the speaker gathered flowers as a child', 'opp', 'The poem looks ahead, not back: each stanza says <em>I will</em>. And the speaker means to touch the flowers and <em>not pick one</em>.', 'And not pick one'),
            ('To explain why the speaker has left the town for good', 'opp', 'The speaker plans to go back. When the lights come on, she will find her own and <em>then start down</em>.', 'And then start down'),
            ("To express the speaker's joy at the thought of a quiet day outdoors", OK, 'From the first line, <em>I will be the gladdest thing</em>, the speaker looks forward to a day of touching, looking and watching, and then to going home.', 'I will be the gladdest thing'),
            ('To contrast the calm of the hill with the noise of the town down below', 'notin', 'The town appears only as lights in the last stanza. The poem says nothing about noise and draws no contrast.'),
           ], PLIT, POE, 'I will be the gladdest thing'),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: find the main idea, say what the text or the underlined part does, then match the verb and check the rest. For a function question, read the sentence before and the sentence after the underlined one. For a structure question, find the shift and name the two moves. Use <strong>Highlight</strong> to mark the words that support your answer and <strong>Cross out</strong> to remove the choices that do not fit the text. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
             + p('The timer is optional, and it starts only when you press <em>Start timer</em>. On the SAT, the Reading and Writing section gives you 64 minutes for 54 questions, a little over a minute each. Reading questions tend to take longer than grammar questions, so %d minutes for these %d is a reasonable target once the method feels comfortable.' % (TIME // 60, n), 'margin-bottom:0;')),
        bar, '<div class="qgrid rgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by skill, a count of how your choices missed, and the full answer key will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By skill</h3><div id="skillRows"></div>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By type of text</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row has only one or two questions, so read a low row as a pointer to what to review, not as a score. The purpose skills are taught on the <strong>Purpose</strong> tab, the function skills on the <strong>Function</strong> tab, and the structure skills on the <strong>Structure</strong> tab.</p></div>' % (h3, h3),
        '<div class="card" style="border-left-color: var(--copper);"><h3 style="%scolor:var(--brown-dark);margin-bottom:6px;">How your choices missed</h3>'
        '<p style="font-size:13.5px;">On this sheet, each choice that misses carries a label. These are the labels on the choices you picked. If one label keeps coming up, that is the check to make before you choose: the table on the <strong>Game Plan</strong> tab lists a check for each one.</p>'
        '<div id="missRows"></div></div>' % h3,
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Now that you have submitted, the reason for each choice is also shown under each question on the Practice Section tab.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Skill</th><th>Text</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
        '<div style="text-align:center;margin-top:16px;"><button class="btn btn-ghost" onclick="resetAll()">Reset &amp; try again</button></div></div></div>' % h3,
    ])


# ====================================================================== STRATEGY TIPS
def tab_tips():
    num = [0]

    def tip(title, body):
        num[0] += 1
        return '<div class="tip"><h4><span class="tip-num">%d</span>%s</h4><p>%s</p></div>' % (num[0], ty(title), ty(body))
    return ''.join([
        sec(1, 'Strategy Tips: The Whole Guide in One Page'),
        tech('Before You Read the Choices',
             tip('Read the question first', 'It tells you whether to think about the whole text or about one underlined part.')
             + tip('Find the main idea', 'Use the first and last sentences, as in Reading 3. Purpose, function and structure all depend on knowing what the text says.')
             + tip('Say what it does', 'Start with a verb: this text <em>explains</em>, this sentence <em>gives an example</em>, the text <em>describes, then questions</em>.'), 0),
        tech('Purpose Questions',
             tip('Test the verb first', 'Read the first words of each choice. A text that only reports does not argue, criticize or question.')
             + tip('Then test the rest', 'The verb can fit while the rest of the choice names something the text does not cover.')
             + tip('Whole text, not one sentence', 'A choice that gives the purpose of a single sentence is too narrow.')
             + tip('Ask whose view it is', 'A text that says a person <em>argued</em> something is presenting that view. The text itself is not arguing.'), 1),
        tech('Function and Structure Questions',
             tip('Read the neighbors', 'The job of a sentence shows in how it connects to the sentence before it and the sentence after it.')
             + tip('Try a linking word', 'Put <em>for example</em>, <em>because</em>, <em>so</em> or <em>but</em> in front of the underlined sentence. The one that fits names the job.')
             + tip('Split the text in two', 'For a structure question, find the shift and give each part a verb.')
             + tip('Check both moves', 'A structure choice has to be right about the first part and about the second.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common mistakes on purpose, function and structure questions. Review them so you know what to check when an answer seems off.')
             + tells([('Common mistake 1: answering what the text says', 'A purpose or function answer names an action. <strong>Check:</strong> does the choice say what the text or the sentence <em>does</em>?'),
                      ('Common mistake 2: describing a different sentence', 'On a function question, a choice can describe the sentence before or after the underlined one. <strong>Check:</strong> does the choice fit the underlined words themselves?'),
                      ('Common mistake 3: accepting half a choice', 'A choice can begin with the right verb or the right first move and then stop fitting the text. <strong>Check:</strong> read the choice to its last word.'),
                      ('Common mistake 4: reading an argument into a report', 'Many texts describe a study or a view without taking a side. <strong>Check:</strong> does the text itself say what should be done or who is right?')])),
        idea('<strong>One habit to keep.</strong> Before you choose, finish this sentence in your head: <em>This text (or this sentence) ___.</em> Then look for the choice that says the same thing.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(prose('Wilson Bentley, a farmer in Jericho, Vermont, wanted a way to record snow crystals before they melted. He caught falling flakes on a dark surface, moved each one quickly onto a glass slide, and photographed it through a microscope joined to a camera. He made his first successful photograph on January 15, 1885, when he was nineteen, and he went on to take more than 5,000. In all of them, he reported, he never found two crystals that were alike.'),
           PURPOSE, [
            ('To argue that snow crystals should be studied by trained scientists', 'notin', 'The text does not say who should study snow, and it does not argue. It tells what one farmer did.'),
            ('To describe a winter on a farm in the hills of northern Vermont', 'words', 'The farm in Vermont is only where Bentley lived. The text says nothing about farm life or about one winter.', 'a farmer in Jericho, Vermont'),
            ('To tell how Bentley photographed snow crystals and what he found', OK, 'The text gives his aim, his method (a dark surface, a slide, a microscope joined to a camera), how many photographs he took, and what they showed him.', 'he never found two crystals that were alike'),
            ('To report that Bentley took his first successful photograph in January 1885', 'narrow', 'True, but that is one detail in the middle. The text also covers his method and what he found.', 'He made his first successful photograph on January 15, 1885'),
           ], PURP, HIS, 'he never found two crystals that were alike'),
        rq(prose('In 1847, a hospital in Vienna had two maternity clinics. In the first, where doctors and medical students worked, about one mother in ten died of a fever after giving birth. In the second, which was staffed by midwives, the rate was less than half as high. <u>A doctor named Ignaz Semmelweis noticed that the students, unlike the midwives, often came to the ward straight from examining dead bodies.</u> That May, he ordered them to wash their hands in a chlorine solution first. Within a few months, the death rate in the first clinic had fallen to about that of the second.'),
           FUNC_S, [
            ('It gives the observation that led Semmelweis to order a change.', OK, 'The sentences before it describe a puzzle: two clinics with very different death rates. The underlined sentence gives the difference Semmelweis noticed, and the next sentence gives what he did about it.', 'he ordered them to wash their hands in a chlorine solution first'),
            ('It reports the result of the change that Semmelweis ordered.', 'part', 'The result comes in the last sentence. The underlined sentence comes before any change was made.', 'the death rate in the first clinic had fallen to about that of the second'),
            ('It shows that the midwives had more training than the students.', 'notin', 'The text does not compare their training. The underlined sentence is about where the students had been before they came to the ward.'),
            ('It explains why the hospital divided its patients into two clinics.', 'notin', 'The text says that there were two clinics. It never says why the hospital had two.'),
           ], FSEN, SCI, 'he ordered them to wash their hands in a chlorine solution first'),
        rq(prose('In the early 1800s, almost every peppered moth in England was pale with dark speckles, a pattern that hid it against the lichen on tree trunks. By 1895, about 98 percent of the peppered moths around the city of Manchester were black. The cause was the soot from coal-burning factories, which had killed the lichen and darkened the bark. On the blackened trees, birds could easily spot a pale moth, while a dark moth was hard to see and more likely to live long enough to lay eggs.'),
           STRUCT, [
            ('It describes an experiment with moths, then reports that the results surprised the researchers.', 'notin', 'The text describes no experiment and no researchers. It reports a change and then explains it.'),
            ('It explains how factories produce soot, then lists the animals that the soot harmed.', 'half', 'Soot from factories is in the text, but only as the cause of one change. The text does not explain how soot is made or list other animals.', 'the soot from coal-burning factories'),
            ('It presents two explanations for a change, then argues that the second one is correct.', 'notin', 'The text gives one explanation, not two: soot darkened the trees, and birds caught the moths that showed.'),
            ('It reports a change in a population of moths, then explains what caused the change.', OK, 'The first two sentences give the change: pale moths, then black ones. <em>The cause was</em> begins the explanation, which runs to the end.', 'The cause was the soot from coal-burning factories'),
           ], MOVES, SCI, 'The cause was the soot from coal-burning factories'),
        rq(poem([['Does the road wind up-hill all the way?', 'Yes, to the very end.', "Will the day's journey take the whole long day?", 'From morn to night, my friend.'],
                 ['But is there for the night a resting-place?', 'A roof for when the slow dark hours begin.', 'May not the darkness hide it from my face?', 'You cannot miss that inn.'],
                 ['Shall I meet other wayfarers at night?', 'Those who have gone before.', 'Then must I knock, or call when just in sight?', 'They will not keep you standing at that door.'],
                 ['Shall I find comfort, travel-sore and weak?', 'Of labour you shall find the sum.', 'Will there be beds for me and all who seek?', 'Yea, beds for all who come.']],
                intro='The following text is Christina Rossetti\'s poem "Up-Hill," from her 1862 collection <em>Goblin Market and Other Poems</em>.', src='rossetti'),
           STRUCT, [
            ('One speaker describes a hard journey, then looks back on what it taught her.', 'notin', 'The journey has not happened yet. The questions ask what it will be like, and no one looks back on it.'),
            ('One voice asks questions about a journey, and a second voice answers each of them.', OK, 'In each stanza the first and third lines ask (<em>Does the road wind up-hill all the way?</em>) and the second and fourth answer (<em>Yes, to the very end</em>). The pattern holds from the first line to the last.', ['Does the road wind up-hill all the way?', 'Yes, to the very end.']),
            ('Two travelers take turns describing the inn where they plan to spend the night.', 'half', 'An inn does come up, and two voices do take turns. But only one of them is asking, and the other already knows the way.', 'You cannot miss that inn'),
            ('One voice gives a traveler a list of warnings, and the traveler ignores them.', 'opp', 'The second voice reassures. It promises a resting-place and beds for all who come.', 'Yea, beds for all who come'),
           ], SPOEM, POE, ['Does the road wind up-hill all the way?', 'Yes, to the very end.']),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question asks what a text or a sentence does. Make it an if-then. (Shape: "If a question asks for the function of a sentence, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review how to find what a text says, go back to ' + ext(R3, 'SAT Reading 3: Main Idea and Details'), 'font-size:14px;')
             + p('For mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'purpose': tab_purpose(), 'function': tab_function(), 'structure': tab_structure(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
