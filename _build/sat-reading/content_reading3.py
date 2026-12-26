"""SAT Reading 3: Main Idea and Details. Content only.

The first sheet of the reading-skills series. It covers the questions College Board groups under Central Ideas and
Details: the main idea of a short text, a detail the text states, and what a story or poem says about a character.
Fix content here and rebuild. Do not hand-edit the generated HTML.

Texts. Every informational text is original to Learning Curve Collective and written about a real subject; the
facts in each were checked against sources for this build (README.md lists them). Every literary text is quoted
word for word from a work in the public domain in the United States; LIT below names the work and the Project
Gutenberg ebook it was checked against, and check_sources.py repeats the check. The bus lanes, the science fair
and the three sentences in "Same Meaning?" are invented.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, draft 1 of 2026-12-25, skill "central-ideas"). One skill per question. Every
wrong choice carries one mistake from rlib.MISTAKES. Rename a skill or a mistake in its table and nowhere else.
"""
from rlib import *

use_guide_ids()   # the ids of the library's mistake list (diagnostic-platform/mistakes.json), since 2026-12-25

TITLE = 'SAT Reading 3: Main Idea and Details'
FILE = 'SAT-Reading-3-Main-Idea-and-Details.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 3 &bull; Central Ideas and Details'
TIME = 1200

# The name a student sees -> the skill id in the skills map. The first eight are the rows of My Answers.
INFO, TURN, STORY, POEM = 'Main idea: informational text', 'Main idea: text with a turn', 'Main idea: story', 'Main idea: poem'
FIND, WHY, FEEL, OLD = 'Detail: find the line', 'Detail: why or how', 'Character: feelings', 'Older language'
OWN, WHOLE, CLAIM = 'Main idea: your own words', 'Main idea: whole text', 'Find the claim'
PARA, TRUE, NARR = 'Detail: same meaning', 'Character: what is true', "Narrator's attitude"
SKILL_ORDER = [INFO, TURN, STORY, POEM, FIND, WHY, FEEL, OLD]
use_skills({
    INFO: 'main-idea-informational', TURN: 'main-idea-author-turn', STORY: 'main-idea-literary', POEM: 'main-idea-poem',
    FIND: 'stated-detail-find', WHY: 'stated-detail-why-how', FEEL: 'attitude-character', OLD: 'literary-older-language',
    OWN: 'main-idea-own-words', WHOLE: 'main-idea-whole-not-part', CLAIM: 'claim-identify',
    PARA: 'stated-detail-paraphrase', TRUE: 'literary-detail-character', NARR: 'attitude-author',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    OWN: ('gameplan', 'Game Plan'), WHOLE: ('mainidea', 'Main Idea'), INFO: ('mainidea', 'Main Idea'), TURN: ('mainidea', 'Main Idea'),
    CLAIM: ('mainidea', 'Main Idea'), STORY: ('stories', 'Stories and Poems'), POEM: ('stories', 'Stories and Poems'),
    OLD: ('stories', 'Stories and Poems'), TRUE: ('stories', 'Stories and Poems'), NARR: ('stories', 'Stories and Poems'),
    FEEL: ('stories', 'Stories and Poems'), FIND: ('details', 'Details'), PARA: ('details', 'Details'), WHY: ('details', 'Details'),
}
SCI, HIS, SOC, ART, FIC, POE = 'Science', 'History', 'Social science', 'Arts', 'Fiction', 'Poetry'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('mainidea', 'Main Idea', 'techniques'), ('stories', 'Stories and Poems', 'techniques'), ('details', 'Details', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'
WIC = SITE + 'test-prep/sat/SAT-Words-in-Context-Strategy.html'
MAIN = 'Which choice best states the main idea of the text?'
# The shell's footer says every passage is original. This sheet quotes literature, so the builder swaps in this line.
FOOT_NOTE = 'Informational passages and all questions are original to Learning Curve Collective. Literary passages are quoted from works in the public domain.'

# Literary sources. Each text that names one of these is quoted word for word. `gut` is the Project Gutenberg ebook
# number; `repo` and `file` say where check_sources.py reads the same ebook on the GITenberg mirror.
LIT = {
    'willows': dict(author='Kenneth Grahame', title='The Wind in the Willows', year=1908, gut=289, repo='The-Wind-in-the-Willows_289', file='289.txt'),
    'frost': dict(author='Robert Frost', title='Mountain Interval', year=1916, gut=29345, repo='Mountain-Interval_29345', file='29345.txt'),
    'alcott': dict(author='Louisa May Alcott', title='Little Women', year=1869, gut=514, repo='Little-Women_514', file='514.txt'),
    'mansfield': dict(author='Katherine Mansfield', title='The Garden Party and Other Stories', year=1922, gut=1429, repo='The-Garden-Party-and-Other-Stories_1429', file='1429.txt'),
    'cather': dict(author='Willa Cather', title='My Antonia', year=1918, gut=242, repo='My-Antonia_242', file='242.txt'),
    'mckay': dict(author='Claude McKay', title='Harlem Shadows', year=1922, gut=64989, repo='Harlem-Shadows-The-Poems-of-Claude-McKay_64989', file='64989-0.txt'),
    'jerome': dict(author='Jerome K. Jerome', title='Three Men in a Boat', year=1889, gut=308, repo='Three-Men-in-a-Boat_308', file='308.txt'),
    'housman': dict(author='A. E. Housman', title='A Shropshire Lad', year=1896, gut=5720, repo='A-Shropshire-Lad_5720', file='5720.txt'),
    'joyce': dict(author='James Joyce', title='Dubliners', year=1914, gut=2814, repo='Dubliners_2814', file='2814.txt'),
    'dickinson': dict(author='Emily Dickinson', title='Poems by Emily Dickinson, Three Series, Complete', year=1896, gut=12242, repo='Poems-by-Emily-Dickinson-Three-Series-Complete_12242', file='12242.txt'),
    'johnson': dict(author='James Weldon Johnson', title='Fifty Years and Other Poems', year=1917, gut=17884, repo='Fifty-years--amp--Other-Poems_17884', file='17884.txt'),
    'montgomery': dict(author='L. M. Montgomery', title='Anne of Green Gables', year=1908, gut=45, repo='Anne-of-Green-Gables_45', file='45.txt'),
    'dunbar': dict(author='Paul Laurence Dunbar', title='The Complete Poems of Paul Laurence Dunbar', year=1913, gut=18338, repo='The-Complete-Poems-of-Paul-Laurence-Dunbar_18338', file='18338.txt'),
    'tagore': dict(author='Rabindranath Tagore', title='Stray Birds', year=1916, gut=6524, repo='Stray-Birds_6524', file='6524.txt'),
    'austen': dict(author='Jane Austen', title='Northanger Abbey', year=1817, gut=121, repo='Northanger-Abbey_121', file='121.txt'),
    'jewett': dict(author='Sarah Orne Jewett', title='The Country of the Pointed Firs', year=1896, gut=367, repo='The-Country-of-the-Pointed-Firs_367', file='367.txt'),
    'zitkala': dict(author='Zitkala-Sa', title='American Indian Stories', year=1921, gut=10376, repo='American-Indian-Stories_10376', file='10376.txt'),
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
        ('Main idea questions', 'The question usually reads <em>"Which choice best states the main idea of the text?"</em> The answer sums up the whole text in one sentence.'),
        ('Detail questions', 'The question often begins <em>"According to the text"</em> or <em>"Based on the text."</em> The answer restates something the text says directly. In a story or a poem, the detail is often about a character: what is true of them, or how they feel.'),
    ])
    water = 'Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. Watering early in the morning gives the soil time to soak the water up, so more of it reaches the plant.'
    demo = pick('tiG1', '<span class="pv">%s</span>Which sentence states the main idea?' % water,
                ['Plants of every kind need a steady supply of water in order to grow.', 'Morning watering gets more water to the roots than midday watering does.', 'In strong midday sun, much of the water evaporates before it reaches the roots.'],
                'Morning watering gets more water to the roots than midday watering does.',
                'This sentence joins the first sentence (watering at midday) to the last (morning watering gets more water to the plant). The middle sentence explains why.', 'Main idea', OWN,
                {'Plants of every kind need a steady supply of water in order to grow.': ('broad', 'This is true of every plant, and the text is about something more specific: the best time of day to water.'),
                 'In strong midday sun, much of the water evaporates before it reaches the roots.': ('narrow', 'The text says this in its middle sentence. It is one step in the explanation, not the point of the whole text.')},
                qtext=water + ' Which sentence states the main idea?')
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('narrow'), 'It is true, but it covers one detail, often from a middle sentence.', 'Does the choice account for the whole text, including the last sentence?'),
        (mtag('broad'), 'It makes a bigger claim than the text does: all plants, all cities, a whole century.', 'Does the text talk about a group that large?'),
        (mtag('notin'), 'It sounds reasonable and it is on the topic, but the text does not say it.', 'Can you point to the words in the text that say it?'),
        (mtag('opp'), 'It reverses what the text says.', 'Who did what? Which way did the change go?'),
        (mtag('strong'), 'It turns <em>some</em> into <em>all</em>, or <em>suggests</em> into <em>proves</em>.', 'Is the choice as careful as the text is?'),
        (mtag('half'), 'It starts well, then adds something the text does not say.', 'Read the choice to its last word.'),
        (mtag('words'), 'It borrows words from the text and makes a different statement with them.', 'Match the meaning, not the words.'),
        (mtag('noans'), 'The text does say it, but it answers a different question.', 'Reread the question.'),
    ], minw=600, cls='lab-table')
    return ''.join([
        sec(1, 'What This Sheet Covers'),
        card(p('On the SAT Reading and Writing section, each question comes with its own short text of 25 to 150 words. This sheet is about the questions that ask what a text <em>says</em>. College Board groups them under the name Central Ideas and Details, and they come in two kinds.')
             + kinds
             + p('The texts can be about science, history, social science or the arts. Some are taken from stories and poems, many of them more than a hundred years old. The method is the same for all of them, and the Stories and Poems tab shows how to apply it to literature.', 'margin:12px 0 0;')),
        sec(2, 'The Method: First and Last, Then Say It'),
        card(p('The answer choices are written to sound right. A choice can use the words of the text and still say something the text does not. So the most useful habit is to decide what the text says before you read the choices. For a main idea, the first and last sentences are the place to start.')
             + steps3([('Read the first and last sentences', 'The main idea is usually in one of them, or in the two together. The middle sentences mostly back it up or add specifics.'),
                       ('Say it in your own words', 'Finish this sentence: <em>This text is about ___, and it says that ___.</em> Then read the middle to confirm that it backs your sentence up. For a detail question, find the line that answers the question.'),
                       ('Match, then check', 'Choose the answer closest to your sentence. Then check that the text supports each part of it.')])
             + p('Try it on a short text. Read its first and last sentences, say the point to yourself, then choose.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>A topic is not a main idea.</strong> The topic of that text is <em>watering plants</em>. The main idea is a full sentence that says something about the topic: <em>morning watering gets more water to the roots.</em>', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('A choice that is not the answer usually misses in one of a few ways. Naming the way makes that choice easier to rule out, and it shows you which kind you tend to pick. On this sheet, each choice that misses carries one of these labels, and the My Answers tab counts the labels on the choices you picked.')
             + labels
             + p('One more label appears now and then: ' + mtag('outside') + ' The choice may be true in the world, but this text does not say it.', 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type. For a main idea, read the first and last sentences and say the point in your own words. Then check that the choice you pick is supported by the text.'),
    ])


# ====================================================================== MAIN IDEA
def tab_mainidea():
    turtles = prose('Sea turtle hatchlings leave the nest at night and crawl toward the brightest part of the horizon. On a dark beach, that is the ocean, where the water reflects the light of the moon and stars. On a beach lined with streetlights and hotels, many hatchlings crawl inland instead. Some coastal towns now require beachfront lights to be switched off or shielded during nesting season.')
    fits = table(('A statement about the text', 'How it fits'), [
        ('On a dark beach, the ocean is the brightest part of the horizon.', mtag('narrow') + ' True, but it is a detail from the middle of the text.'),
        ('People are harming the animals that live along the coast.', mtag('broad') + ' The text is about one animal and one cause.'),
        ('Beach lighting can draw sea turtle hatchlings away from the ocean, so some towns limit it during nesting season.', '<span class="mtag mtag-ok">Main idea</span> It covers the text from its first sentence to its last.'),
    ], minw=520)
    slime = rq(prose("The slime mold <em>Physarum polycephalum</em> is a single giant cell with no brain and no nerves. In a 2010 experiment, researchers set out oat flakes in a pattern that matched the cities around Tokyo and placed the slime mold where Tokyo would be. The slime mold spread across the whole surface, then drew back into a web of thin tubes that linked the flakes. The web looked much like the real rail system around Tokyo, and by the researchers' measures it was about as efficient."),
               MAIN, [
        ('A slime mold spreads across a whole surface before it pulls back into a web of thin tubes.', 'narrow', 'The third sentence says this, but it is one step of the experiment. It leaves out what the web turned out to resemble.', 'then drew back into a web of thin tubes'),
        ('A brainless organism built a network that compares well with a real rail system.', OK, "This covers the whole text: what the slime mold is, what it built, and how the web compared with Tokyo's rail system.", "by the researchers' measures it was about as efficient"),
        ('Slime molds are now used to plan new rail systems in cities around the world.', 'notin', 'The text describes one experiment. It says nothing about how rail systems are planned today.'),
        ('The rail system around Tokyo was designed by engineers who had studied the growth of a slime mold.', 'opp', 'The text says the web came to look like the rail system, which was already there. This choice turns the comparison around.', 'The web looked much like the real rail system'),
    ], INFO, SCI, "by the researchers' measures it was about as efficient")
    ulcer = txt('<u>For years</u>, doctors blamed stomach ulcers on stress and spicy food. <u>But</u> in the 1980s, two Australian researchers showed that a bacterium causes many ulcers.')
    gobekli = rq(prose('G&ouml;bekli Tepe, a hilltop site in southeastern Turkey, holds rings of T-shaped limestone pillars. The tallest stand more than five meters high, and many are carved with foxes, lions and birds. The pillars were raised more than 11,000 years ago, thousands of years before Stonehenge, by people who had no pottery, no metal tools and no farm animals. Cutting, carving and moving the stones would have taken the organized work of a large group.'),
                 MAIN, [
        ('Many of the limestone pillars at G&ouml;bekli Tepe are carved with foxes, lions and birds.', 'narrow', 'True, but it is one detail from the second sentence. The text goes on to say who raised the pillars and what that took.', 'many are carved with foxes, lions and birds'),
        ('The people who built Stonehenge also raised the T-shaped pillars at G&ouml;bekli Tepe.', 'words', 'The text names Stonehenge only to show how old the pillars are. They went up thousands of years earlier.', 'thousands of years before Stonehenge'),
        ('Very early people with simple tools built a monument that took large-scale teamwork.', OK, 'This puts the last two sentences together: who the builders were, what they lacked, and what the work required.', 'would have taken the organized work of a large group'),
        ('The pillars at G&ouml;bekli Tepe show that farming began earlier than historians once believed.', 'notin', 'The text says the builders had no farm animals. It makes no claim about when farming began.'),
    ], OWN, HIS, 'would have taken the organized work of a large group')
    lehmann = rq(prose("In the early twentieth century, scientists pictured the Earth's core as a ball of liquid metal. The evidence came from earthquakes: certain waves that travel through the planet did not show up in a wide zone on the far side, as if a liquid core had bent them away. Yet instruments kept recording faint waves inside that zone. In 1936, the Danish seismologist Inge Lehmann offered an explanation. If the core had a separate inner part, waves would bounce off it and land where none were expected. Later measurements supported her idea, and that inner core is now known to be solid."),
                 MAIN, [
        ('Certain earthquake waves do not show up in a wide zone on the far side of the planet.', 'narrow', 'This is the older evidence, from the second sentence. The text turns at <em>Yet</em> and goes on to what Lehmann proposed.', 'did not show up in a wide zone on the far side'),
        ("Scientists in the early twentieth century already knew that the Earth's core has a solid center.", 'opp', 'The first sentence says they pictured the core as a ball of liquid. An inner core was the new idea.', "pictured the Earth's core as a ball of liquid metal"),
        ('Lehmann designed the instruments that recorded faint waves where none were expected.', 'notin', 'The text says instruments recorded the waves. It does not say who designed them.'),
        ('Lehmann explained puzzling earthquake records by proposing that the core has a separate inner part.', OK, 'The point comes after the turn: faint waves appeared where none were expected, and Lehmann explained them with a separate inner core.', 'If the core had a separate inner part'),
    ], TURN, SCI, 'If the core had a separate inner part')
    return ''.join([
        sec(1, 'First and Last: Topic, Then Point'),
        card(label('Concept')
             + p('A main idea has two parts: the <strong>topic</strong> (what the text is about) and the <strong>point</strong> (what the text says about it). In most informational texts you can find both by reading the first sentence and the last sentence. The sentences in the middle usually support the idea with examples, steps and specifics.')
             + text_html(turtles)
             + notes([('First sentence', 'The topic: hatchlings crawl toward the brightest part of the horizon.'),
                      ('Last sentence', 'Where the text lands: some towns now limit beachfront lights.'),
                      ('Middle', 'The specifics that connect the two: a dark beach, then a lit one.'),
                      ('Main idea', 'Lights on a beach can send hatchlings inland, so some towns limit them.')])
             + p('Here are three statements about that text. Each one is on the topic. Only one fits the whole text.', 'margin:12px 0 0;') + fits
             + hbox(p('<strong>Why a choice from the middle misses.</strong> A middle sentence usually gives an example or a step. A choice built from one is true, and it is too narrow. The answer has to account for where the text begins and where it ends.', 'margin:0;'))
             + label('Worked Example') + rlesson(slime, 'Main Idea, worked example')
             + walk(small('<strong>First and last.</strong> The first sentence introduces a slime mold with no brain. The last says its web looked much like the rail system around Tokyo and was about as efficient.')
                    + small('<strong>Say it.</strong> <em>This text is about</em> a slime mold experiment, <em>and it says that</em> the mold built a web about as good as a real rail system. The middle sentences describe the experiment, which backs that up.')
                    + small('<strong>Match.</strong> Choice B is the closest. It says <em>brainless</em> where the text says <em>no brain and no nerves</em>, and <em>compares well</em> where the text says <em>about as efficient</em>. A correct answer often restates the text in new words.')
                    + small('<strong>Check.</strong> Choice A is true but comes from the middle of the text. Choice C is not in the text. Choice D turns the comparison around.'))),
        sec(2, 'When a Text Turns'),
        card(label('Concept')
             + p('Sometimes the first and last sentences pull in different directions. The text begins with what people used to think, or with what you might expect, and then turns. Words such as <em>but</em>, <em>however</em>, <em>yet</em>, <em>instead</em> and <em>in fact</em> mark the turn. When that happens, the main idea is on the far side of the turn, usually in the last sentence.')
             + ulcer
             + notes([('First sentence', 'What doctors used to think.'), ('After the turn', "The text's point: a bacterium causes many ulcers.")])
             + p('A tempting choice often states the view from the first sentence, because the text does mention it. Mentioning a view is not the same as holding it.', 'margin:10px 0 0;')
             + label('Try It')
             + p('Read the first and last sentences, type the main idea in your own words, then press <em>Show the choices</em>. Your sentence is not graded. It gives you something to match the choices against.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(gobekli, 'Main Idea, Try It 1', first=True)
             + own_words('This text is about very old stone pillars in Turkey, and it says that people with simple tools must have worked together in large numbers to raise them. The last sentence carries the point, and the third tells you who the builders were.')
             + label('Try It') + rlesson(lehmann, 'Main Idea, Try It 2', first=True)
             + own_words("This text is about the Earth's core, and it says that Lehmann explained some unexpected waves by proposing a separate inner core. The first sentence gives the older view, and the turn comes at <em>Yet</em>."), green=True),
    ])


# ====================================================================== STORIES AND POEMS
def tab_stories():
    austen = txt(lit('austen', 'No one who had ever seen Catherine Morland in her infancy would have supposed her born to be an heroine.'))
    mole = rq(prose("The Mole had been working very hard all the morning, spring-cleaning his little home. First with brooms, then with dusters; then on ladders and steps and chairs, with a brush and a pail of whitewash; till he had dust in his throat and eyes, and splashes of whitewash all over his black fur, and an aching back and weary arms. Spring was moving in the air above and in the earth below and around him, penetrating even his dark and lowly little house with its spirit of divine discontent and longing. It was small wonder, then, that he suddenly flung down his brush on the floor, said &lsquo;Bother!&rsquo; and &lsquo;O blow!&rsquo; and also &lsquo;Hang spring-cleaning!&rsquo; and bolted out of the house without even waiting to put on his coat.",
                    intro="The following text is from Kenneth Grahame's 1908 novel <em>The Wind in the Willows</em>.", src='willows'),
              MAIN, [
        ('The Mole enjoys spring-cleaning so much that he works all morning without a rest.', 'opp', 'He does work all morning, but he ends by shouting &lsquo;Hang spring-cleaning!&rsquo; and running out. He does not enjoy it.', 'Hang spring-cleaning!'),
        ('The Mole decides that his dark and lowly house is not worth cleaning and sets out to find a better one.', 'words', 'The words <em>dark and lowly</em> are in the text, but they describe how far the feeling of spring reaches. The Mole is not looking for a new home.', 'dark and lowly little house'),
        ('The pull of spring is so strong that the Mole drops his cleaning and rushes outside.', OK, 'This joins the two halves of the text: the hard, tiring work, and the spring feeling that makes him fling down his brush and bolt.', ['Spring was moving in the air', 'bolted out of the house']),
        ('The Mole gets whitewash on his fur and dust in his eyes while he cleans.', 'narrow', 'True, but it is one detail from the second sentence. It leaves out why he stops and what he does next.', 'splashes of whitewash all over his black fur'),
    ], STORY, FIC, ['Spring was moving in the air', 'bolted out of the house'])
    frost = rq(poem([["When a friend calls to me from the road", "And slows his horse to a meaning walk,", "I don't stand still and look around", "On all the hills I haven't hoed,", "And shout from where I am, What is it?",
                      "No, not as there is a time to talk.", "I thrust my hoe in the mellow ground,", "Blade-end up and five feet tall,", "And plod: I go up to the stone wall", "For a friendly visit."]],
                    intro='The following text is Robert Frost\'s poem "A Time to Talk," from his 1916 collection <em>Mountain Interval</em>.', src='frost'),
               MAIN, [
        ('The speaker is annoyed when a friend on horseback interrupts his work in the field.', 'opp', 'The speaker walks over <em>for a friendly visit</em>. Nothing in the poem shows that he is annoyed.', 'For a friendly visit'),
        ('The speaker gladly sets his work aside when a friend stops by to talk.', OK, 'With hills still to hoe, he sticks his hoe in the ground and walks to the wall. For him, a friend comes before the work.', 'I thrust my hoe in the mellow ground'),
        ('The speaker shouts a greeting to his friend from where he stands among the hills.', 'words', 'The poem does mention shouting, but only as the thing the speaker does <em>not</em> do. Read the sentence from <em>I don&rsquo;t</em> to its end.', 'And shout from where I am'),
        ('The speaker has decided that farm work matters less to him than it once did.', 'notin', 'The poem is about one moment and one choice. It says nothing about how the speaker used to feel about farm work.'),
    ], POEM, POE, 'I thrust my hoe in the mellow ground')
    jo = rq(prose("Every few weeks she would shut herself up in her room, put on her scribbling suit, and &lsquo;fall into a vortex&rsquo;, as she expressed it, writing away at her novel with all her heart and soul, for till that was finished she could find no peace. Her &lsquo;scribbling suit&rsquo; consisted of a black woolen pinafore on which she could wipe her pen at will, and a cap of the same material, adorned with a cheerful red bow, into which she bundled her hair when the decks were cleared for action. This cap was a beacon to the inquiring eyes of her family, who during these periods kept their distance, merely popping in their heads semi-occasionally to ask, with interest, \"Does genius burn, Jo?\"",
                  intro='The following text is from Louisa May Alcott\'s novel <em>Little Women</em>, published in two parts in 1868 and 1869. Jo March is a young writer.', src='alcott'),
            'According to the text, what is true about Jo when she is working on her novel?', [
        ('She asks her family to read each part of the novel as soon as she finishes it.', 'notin', 'The family looks in to ask how the writing is going. The text does not say that anyone reads it.'),
        ('She gives the work her full attention and cannot rest until it is done.', OK, 'The text says she writes <em>with all her heart and soul</em> and can <em>find no peace</em> until the novel is finished.', 'with all her heart and soul, for till that was finished she could find no peace'),
        ('She writes a little each day and then spends the evening with her family.', 'opp', 'The text says she shuts herself up in her room <em>every few weeks</em>, and that her family keeps its distance while she writes.', 'Every few weeks she would shut herself up in her room'),
        ('She wears her cap with the red bow to show her family that she is ready for visitors.', 'opp', 'The cap is a <em>beacon</em> that the family reads the other way. While she wears it, they keep their distance.', 'kept their distance'),
    ], TRUE, FIC, 'with all her heart and soul, for till that was finished she could find no peace')
    return ''.join([
        sec(1, 'Reading a Story Excerpt'),
        card(label('Concept')
             + p('A text taken from a novel or a story has a line above it that names the author and the year, and sometimes the situation. Read that line first. It often tells you who the characters are.')
             + p('In a story, the point is usually about a character: what the character does, feels or comes to see. This frame helps: <em>In this text, ___ (who) ___ (does or feels what), and it shows that ___.</em> First and last still works: the first sentence usually sets the scene, and the last usually shows where the character ends up.')
             + p('<strong>Older language.</strong> Many of these texts were written more than a hundred years ago, and the sentences can run long. Three habits help.', 'margin:14px 0 0;')
             + tells([('Read by the sentence', 'Follow the punctuation to the period. In a poem, the end of a line is not always the end of a thought.'),
                      ('Put it in plain words', 'Restate a long sentence the way you would say it to a friend.'),
                      ('Keep going past a hard word', 'You can often follow who did what without it. The words around it usually show whether it is good or bad, large or small.')], cols=3)
             + austen
             + notes([('In plain words', 'Nobody who saw Catherine as a small child would have guessed that she would be the heroine of a story.')])
             + note('That sentence opens Jane Austen\'s novel <em>Northanger Abbey</em>, published in 1817.')
             + label('Worked Example') + rlesson(mole, 'Stories and Poems, worked example')
             + walk(small('<strong>First and last.</strong> The text opens with the Mole hard at work on his spring-cleaning. It ends with him flinging down his brush and bolting out of the house.')
                    + small('<strong>Say it.</strong> <em>In this text,</em> the Mole is worn out from cleaning, <em>and it shows that</em> spring pulls him away from his work.')
                    + small('<strong>Match.</strong> Choice C is the closest: the pull of spring, and the Mole dropping his cleaning to rush outside.')
                    + small('<strong>Check.</strong> Choice D is true but covers only the cleaning. Choice A gets his feelings backward. Choice B borrows <em>dark and lowly</em>, yet the text does not say he wants a new house.'))),
        sec(2, 'Reading a Poem'),
        card(label('Concept')
             + p('Read a poem twice. The first time, read for the sentences: who is speaking, and what happens? The second time, read for the feeling: what does the speaker want, decide or come to see? The main idea of a poem puts the two together.')
             + p('A poem often says one thing by describing another. When you meet a comparison, ask what it is there to show. Give the last lines extra attention: they often carry what the speaker decides or comes to see.', 'margin-bottom:0;')
             + label('Try It') + rlesson(frost, 'Stories and Poems, Try It 1', first=True)
             + own_words('In this poem, a farmer stops hoeing when a friend rides by, and it shows that he thinks a talk with a friend is worth leaving his work for.'), green=True),
        sec(3, 'Questions About a Character'),
        card(label('Concept')
             + p('Some questions ask what is true about a character, how a character feels, or what attitude the narrator takes toward the subject. Treat each of these as a detail question. Find the lines about that character, and choose the answer those lines support.')
             + tells([('Feelings are often shown, not named', 'Look at what the character does and says. A character who flings down a brush and bolts outside does not need the word <em>restless</em>.'),
                      ('Stay as careful as the text', 'If the text says a character <em>sometimes</em> worries, a choice that says she is <em>terrified</em> goes too far.')])
             + label('Try It') + rlesson(jo, 'Stories and Poems, Try It 2')),
    ])


# ====================================================================== DETAILS
def tab_details():
    flytrap = rq(prose('The Venus flytrap catches insects with leaves that snap shut, but closing a trap costs the plant energy, and a raindrop or a bit of blown dirt is not worth the expense. The plant avoids false alarms by counting. Each trap has trigger hairs, and a single touch does nothing. Only when a second touch follows within about 20 seconds does the trap close. Further touches from the struggling insect then signal the plant to start making digestive juices.'),
                 'According to the text, how does the Venus flytrap avoid closing on something that is not prey?', [
        ('It starts making digestive juices only after an insect struggles inside the trap.', 'noans', 'The last sentence says this, but it describes what happens after the trap has closed. The question asks how the plant decides to close.', 'signal the plant to start making digestive juices'),
        ('It closes at the first touch and opens again if nothing is inside.', 'opp', 'The text says that a single touch does nothing.', 'a single touch does nothing'),
        ('It closes only after its trigger hairs are touched twice within a short time.', OK, 'The fourth sentence gives the answer: the trap closes only when a second touch follows within about 20 seconds.', 'Only when a second touch follows within about 20 seconds does the trap close'),
        ('It can tell an insect from a drop of rain or a speck of dirt by its weight.', 'notin', 'The text never mentions weight. The plant counts touches.'),
    ], WHY, SCI, 'Only when a second touch follows within about 20 seconds does the trap close')
    same = table(('The text says', 'A correct answer might say'), [
        ('a single touch does nothing', 'one touch is not enough to close the trap'),
        ('within about 20 seconds', 'a short time later'),
        ('is not worth the expense', "would waste the plant's energy"),
    ], minw=460)
    rosetta = rq(prose('The Rosetta Stone, found in Egypt in 1799, carries a decree issued in 196 BCE. The decree is written three times: in hieroglyphs, in a later Egyptian script called Demotic, and in ancient Greek. Because scholars could still read ancient Greek, they could use that version as a guide to the other two. In 1822, after years of comparing the texts, Jean-Fran&ccedil;ois Champollion announced that he had worked out how hieroglyphs record the sounds and words of the Egyptian language.'),
                 'According to the text, what made the Rosetta Stone useful to scholars who wanted to read hieroglyphs?', [
        ('It repeats one message in a language that scholars already understood.', OK, 'The third sentence says scholars could still read ancient Greek and used that version as a guide. This choice says the same thing in different words.', 'Because scholars could still read ancient Greek, they could use that version as a guide to the other two'),
        ('It was the first object found with hieroglyphs carved on it.', 'notin', 'The text gives the year the stone was found. It does not say the stone was the first of anything.'),
        ('It carries a decree that was issued in Egypt in 196 BCE.', 'noans', 'The first sentence says this, but the date of the decree is not what made the stone useful. The question asks why it helped scholars read hieroglyphs.', 'carries a decree issued in 196 BCE'),
        ('It was written by Champollion in three different scripts.', 'words', 'Champollion and the three scripts are both in the text, but Champollion studied the stone more than two thousand years after it was carved.', 'Jean-Fran&ccedil;ois Champollion announced'),
    ], PARA, HIS, 'Because scholars could still read ancient Greek, they could use that version as a guide to the other two')
    brill = rq(prose('Only two people shared her "special" seat: a fine old man in a velvet coat, his hands clasped over a huge carved walking-stick, and a big old woman, sitting upright, with a roll of knitting on her embroidered apron. They did not speak. This was disappointing, for Miss Brill always looked forward to the conversation. She had become really quite expert, she thought, at listening as though she didn\'t listen, at sitting in other people\'s lives just for a minute while they talked round her.',
                     intro='The following text is from Katherine Mansfield\'s 1920 short story "Miss Brill." Miss Brill is spending a Sunday afternoon on a bench in a public garden.', src='mansfield'),
               'Based on the text, how does Miss Brill feel when the couple beside her does not speak?', [
        ('Relieved, because she prefers to sit on her bench in silence.', 'opp', 'The text says the silence <em>was disappointing</em>. She looks forward to hearing people talk.', 'This was disappointing'),
        ('Offended, because the old couple has taken her special seat.', 'words', 'The words <em>special seat</em> are in the text, but she shares the seat with the couple. Nothing shows that she minds them being there.', 'shared her "special" seat'),
        ('Embarrassed, because the old couple has noticed her listening to them.', 'notin', 'She thinks of herself as expert at listening without seeming to. The text does not say anyone notices her.'),
        ('Let down, because she enjoys listening to the people around her.', OK, 'The text calls the silence <em>disappointing</em> and gives the reason: she <em>always looked forward to the conversation</em>.', 'This was disappointing, for Miss Brill always looked forward to the conversation'),
    ], FEEL, FIC, 'This was disappointing, for Miss Brill always looked forward to the conversation')
    return ''.join([
        sec(1, 'Find the Line'),
        card(label('Concept')
             + p('A detail question points you to one part of the text. The answer is stated there, so the work is finding the right line and reading it closely.')
             + steps3([('Read the question closely', 'Who or what is it about? Is it asking <em>what</em>, <em>why</em> or <em>how</em>?'),
                       ('Find the line', 'Go back to the sentence that mentions it. For <em>why</em> and <em>how</em> questions, look for words such as <em>because</em>, <em>so</em>, <em>by</em> and <em>to</em>.'),
                       ('Match the meaning', 'The answer usually says the same thing in different words. Check that it answers the question that was asked.')])
             + label('Worked Example') + rlesson(flytrap, 'Details, worked example')
             + walk(small('<strong>Read the question closely.</strong> It asks <em>how</em> the plant avoids closing on something that is not prey.')
                    + small('<strong>Find the line.</strong> <em>The plant avoids false alarms by counting.</em> The next two sentences explain the counting: one touch does nothing, and a second touch within about 20 seconds closes the trap.')
                    + small('<strong>Match the meaning.</strong> Choice C says <em>touched twice within a short time</em>. Choice A is also in the text, but it answers a different question: what happens after the trap has closed.'))),
        sec(2, 'Same Meaning, Different Words'),
        card(label('Concept')
             + p('A correct answer rarely copies the text. It restates the line. Here is how answers could restate three phrases from the flytrap text.')
             + same
             + p('This works in the other direction too. A choice that repeats a phrase from the text word for word is not correct for that reason alone. It has to answer the question.', 'margin:12px 0 0;')
             + label('Try It') + rlesson(rosetta, 'Details, Try It 1')
             + label('Try It')
             + note('In a story, a detail question often asks how a character feels. The method is the same: find the line, then match its meaning.')
             + rlesson(brill, 'Details, Try It 2'), green=True),
    ])


# ====================================================================== SKILL PRACTICE
FIT = ['Main idea', 'Too narrow', 'Too broad', 'Not in the text']


def claim(sid, segs, ans, why):
    miss = {i: 'That sentence gives one example or detail. Look for the sentence that the others support.' for i in range(len(segs)) if i != ans}
    return tapline(sid, segs, ans, why, miss, 'Find the claim', CLAIM, 'narrow', scored=True)


def fit(sid, text, statement, key, why, notes=None):
    return pick(sid, '"%s"' % statement, FIT, key, why, 'How does it fit?', WHOLE, notes, scored=True, qtext='%s Statement: %s' % (text, statement))


def quoted(sid, src, credit, words, question, options, key, why, skill, notes):
    line = '<span class="yw">%s</span><span class="pv">%s</span>%s' % (credit, lit(src, words), question)
    return pick(sid, line, options, key, why, 'Stories and poems', skill, notes, scored=True, qtext='%s %s' % (words.replace('<br>', ' / '), question))


def line_for(sid, lead, segs, ans, why, miss):
    return tapline(sid, segs, ans, why, miss, 'Find the line', FIND, 'noans', lead=lead, scored=True)


def same(sid, sentence, options, key, why, notes):
    return pick(sid, '<span class="pv">%s</span>Which choice says the same thing in different words?' % sentence, options, key, why, 'Same meaning?', PARA, notes, scored=True,
                qtext='%s Which choice says the same thing in different words?' % sentence)


def tab_skill():
    A = ''.join([
        claim('skA1', ['On the familiar Mercator map, Greenland looks about as large as Africa.', 'In fact, Africa is about fourteen times larger.', 'As this example shows, every flat map distorts the round Earth in some way.'], 2,
              'The first two sentences give one example, Greenland and Africa. The last sentence states the claim that the example supports.'),
        claim('skA2', ['A saguaro cactus stores water in its thick stem.', 'A creosote bush has small, waxy leaves that lose little moisture.', 'A mesquite tree sends its roots deep underground.', 'Desert plants have many ways of living on little water.'], 3,
              'Three sentences each describe one plant. The last sentence states what all three examples show.'),
        claim('skA3', ['In the 1890s, the bicycle changed daily life in American cities.', 'Workers could live farther from their jobs.', 'Riders pressed towns to pave their roads.', 'Many women took up cycling and adopted looser clothing that made riding easier.'], 0,
              'The first sentence makes the claim. The three sentences after it each name one change.'),
        claim('skA4', ['An octopus at an aquarium in New Zealand slipped out of its tank one night and escaped down a drain that led to the sea.', 'Octopuses in laboratories have learned to unscrew the lids of jars.', 'These animals are skilled problem solvers.'], 2,
              'The escape and the jar lids are two examples. The last sentence says what they add up to.'),
        claim('skA5', ['Yogurt is milk that bacteria have thickened.', 'Many familiar foods, in fact, are made with the help of microbes.', 'Bread rises because yeast gives off gas.', 'Chocolate begins with cocoa beans that are left to ferment for several days.'], 1,
              'Yogurt, bread and chocolate are examples. The second sentence states the claim they share.'),
        claim('skA6', ["Nearly everything about a hummingbird is shaped by its need for energy.", "Its heart can beat more than a thousand times a minute.", "To fuel a body that works this hard, the bird may visit hundreds of flowers in a day.", "At night, some hummingbirds save energy by letting their body temperature fall."], 0,
              'The first sentence makes the claim. The heart rate, the flowers and the night-time cooling each support it.'),
    ])
    bus = 'Last spring, the city of Brookfield painted bus-only lanes on Grand Avenue. Buses that once crawled through traffic now finish the route about ten minutes sooner, and ridership on the line has grown by a fifth. Drivers complained at first that the lanes took space from cars. Six months later, a city survey found that most people who live along the avenue support keeping the lanes.'
    dough = 'Sourdough bread needs no packaged yeast. A baker mixes flour and water and leaves the mixture out, and wild yeast and bacteria found naturally in the flour begin to grow. Fed with fresh flour each day, this "starter" is ready to raise a loaf in about a week. The bacteria also produce the acids that give the bread its sour taste.'
    B = ''.join([
        sktext(prose(bus)),
        fit('skB1', bus, 'Bus-only lanes on Grand Avenue have sped up the buses and won the support of most people who live nearby.', 'Main idea',
            'This statement covers the whole text: the faster buses, and the survey at the end.'),
        fit('skB2', bus, 'Ridership on the Grand Avenue line has grown by a fifth.', 'Too narrow',
            'The second sentence says this, but it is one result. The text also covers the faster trips, the complaints and the survey.',
            {'Main idea': 'It is true, but it covers only half of one sentence. A main idea has to reach the end of the text.'}),
        fit('skB3', bus, 'Bus-only lanes speed up buses and win over residents in every city that tries them.', 'Too broad',
            'The text reports faster buses and local support on one avenue in one city. The statement stretches that result to every city.',
            {'Not in the text': 'That is close. The text does say this about Grand Avenue. The statement stretches it to every city, so the better label is Too broad.',
             'Main idea': 'The statement would fit if it stopped at Grand Avenue. <em>Every city that tries them</em> goes past what the text reports.'}),
        sktext(prose(dough)),
        fit('skB4', dough, 'Sourdough is healthier than bread made with packaged yeast.', 'Not in the text',
            'The text explains how sourdough rises and where its taste comes from. It says nothing about health.',
            {'Too broad': 'A statement that is too broad stretches a claim the text does make. This text makes no claim about health at all.'}),
        fit('skB5', dough, 'Sourdough rises and gets its sour taste from wild yeast and bacteria that a baker grows in a mix of flour and water.', 'Main idea',
            'This statement covers the whole text: no packaged yeast, the starter, and the source of the taste.'),
        fit('skB6', dough, 'A starter is fed with fresh flour each day.', 'Too narrow',
            'The third sentence says this, but it is one step. The text as a whole explains how sourdough works.',
            {'Main idea': 'It is true, but it is one step in making a starter. The point of the text is larger.'}),
    ])
    C = ''.join([
        quoted('skC1', 'dunbar', 'Paul Laurence Dunbar, "Dawn"',
               'An angel, robed in spotless white,<br>Bent down and kissed the sleeping Night.<br>Night woke to blush; the sprite was gone.<br>Men saw the blush and called it Dawn.',
               'What does the poem do?',
               ["It explains the dawn as the blush of Night after an angel's kiss.", 'It describes an angel who stays beside Night to watch the sun rise.', 'It says that people saw the angel and named it Dawn.'],
               "It explains the dawn as the blush of Night after an angel's kiss.",
               'The poem tells a small story: an angel kisses Night, Night blushes, and people call the blush Dawn.', POEM,
               {'It describes an angel who stays beside Night to watch the sun rise.': ('opp', 'The poem says <em>the sprite was gone</em> by the time Night woke.'),
                'It says that people saw the angel and named it Dawn.': ('words', 'People saw <em>the blush</em>, not the angel, and the blush is what they called Dawn.')}),
        quoted('skC2', 'dickinson', 'Emily Dickinson, "A Word"',
               'A word is dead<br>When it is said,<br>Some say.<br>I say it just<br>Begins to live<br>That day.',
               'What does the speaker believe?',
               ['A word is finished once it has been spoken.', 'A word starts its life when it is spoken.', 'People should think carefully before they speak.'],
               'A word starts its life when it is spoken.',
               'The poem turns at <em>I say</em>. What comes after the turn is the view of the speaker: a spoken word begins to live.', TURN,
               {'A word is finished once it has been spoken.': ('opp', 'That is what <em>some say</em>. The view of the speaker comes after the turn at <em>I say</em>.'),
                'People should think carefully before they speak.': ('notin', 'The poem gives no advice. It states what the speaker believes about a spoken word.')}),
        quoted('skC3', 'tagore', 'Rabindranath Tagore, <em>Stray Birds</em> (1916)',
               'If you shed tears when you miss the sun, you also miss the stars.',
               'Which choice best states the point of this line?',
               ['The stars are harder to see in the sky than the sun is.', 'Grief over one loss can hide what you still have.', 'A person should never let a loss make them feel sad.'],
               'Grief over one loss can hide what you still have.',
               'The sun stands for something lost, and the stars for what remains. Tears over the first can hide the second.', POEM,
               {'The stars are harder to see in the sky than the sun is.': ('words', 'The line uses the sun and the stars to say something about sorrow. It is not comparing how bright they are.'),
                'A person should never let a loss make them feel sad.': ('strong', 'The line warns about what tears can hide. It does not say that sadness is never right.')}),
        quoted('skC4', 'zitkala', 'Zitkala-&Scaron;a, <em>American Indian Stories</em> (1921)',
               'I was a wild little girl of seven. Loosely clad in a slip of brown buckskin, and light-footed with a pair of soft moccasins on my feet, I was as free as the wind that blew my hair, and no less spirited than a bounding deer.',
               'According to the text, what was the narrator like as a child?',
               ['Free and full of energy', 'Shy and careful', 'Eager to leave her home'],
               'Free and full of energy',
               'She calls herself <em>wild</em>, <em>as free as the wind</em> and as <em>spirited</em> as a bounding deer.', TRUE,
               {'Shy and careful': ('opp', 'She calls herself <em>wild</em> and <em>free as the wind</em>, which is close to the opposite.'),
                'Eager to leave her home': ('notin', 'The text describes her freedom and energy. It says nothing about wanting to leave.')}),
        quoted('skC5', 'jewett', 'Sarah Orne Jewett, <em>The Country of the Pointed Firs</em> (1896)',
               'When one really knows a village like this and its surroundings, it is like becoming acquainted with a single person. The process of falling in love at first sight is as final as it is swift in such a case, but the growth of true friendship may be a lifelong affair.',
               'What attitude does the narrator take toward the village?',
               ['Impatience with a place that she finds dull', 'Curiosity about a place that she has only heard described', 'Warm affection that keeps growing with time'],
               'Warm affection that keeps growing with time',
               'She compares knowing the village to falling in love and then to a friendship that grows for a lifetime.', NARR,
               {'Impatience with a place that she finds dull': ('opp', 'She compares knowing the village to love and friendship. Those are not the words of someone who is bored.'),
                'Curiosity about a place that she has only heard described': ('opp', 'She writes of what it is like when one <em>really knows</em> a village like this.')}),
        quoted('skC6', 'austen', 'Jane Austen, <em>Northanger Abbey</em> (1817), on Catherine Morland',
               'No one who had ever seen Catherine Morland in her infancy would have supposed her born to be an heroine. Her situation in life, the character of her father and mother, her own person and disposition, were all equally against her.',
               'Which choice says the second sentence in plain words?',
               ["Nothing in Catherine's life, family, looks or nature suggested a heroine.", "Catherine's mother and father both disapproved of her looks and her personality.", 'Catherine and her parents were equally unhappy with their lives.'],
               "Nothing in Catherine's life, family, looks or nature suggested a heroine.",
               '<em>Against her</em> picks up the first sentence: against her being a heroine. Her <em>situation in life</em> is her circumstances, her <em>person</em> is her appearance, and her <em>disposition</em> is her nature.', OLD,
               {"Catherine's mother and father both disapproved of her looks and her personality.": ('words', 'The sentence lists her parents and her own looks and nature as separate things. They were against the idea of her as a heroine, not against her.'),
                'Catherine and her parents were equally unhappy with their lives.': ('words', '<em>Equally</em> describes how each item on the list counted against her. No one in the sentence is unhappy.')}),
    ])
    D = ''.join([
        line_for('skD1', 'Tap the sentence that tells you why flamingos are pink.',
                 ['Flamingos hatch with gray feathers.', 'They turn pink over their first few years because the algae and small shrimp they eat contain pigments that build up in their feathers.', 'A flamingo in a zoo that does not get these pigments in its food slowly fades.'], 1,
                 'This sentence has the word <em>because</em>, and what follows it is the reason: pigments in the food build up in the feathers.',
                 {0: 'That sentence tells you what color the chicks are. It does not say why the adults are pink.', 2: 'That sentence tells you what happens without the pigments. The reason itself is one sentence earlier.'}),
        line_for('skD2', 'Tap the sentence that tells you when the marathon distance became official.',
                 ['The first modern Olympic marathon, in 1896, was about 40 kilometers long.', 'At the 1908 London Games, the course was stretched to 42.195 kilometers.', 'That distance was adopted as the official standard in 1921.'], 2,
                 'The question asks when the distance became official, and this sentence says <em>adopted as the official standard in 1921</em>.',
                 {0: 'That sentence gives the length of the first race. Look for the words <em>official standard</em>.', 1: 'That sentence tells you when the distance was first run. It became official later.'}),
        line_for('skD3', 'Tap the sentence that tells you what Maya changed in her second trial.',
                 ['For the science fair, Maya tested whether music affects how fast bean plants grow.', 'In her first trial, the plants near the speaker and the plants in the quiet room grew at the same rate.', 'For the second trial, she put each group under the same kind of lamp so that light would not differ between them.', 'The results did not change.'], 2,
                 'This sentence names the second trial and the change: each group went under the same kind of lamp.',
                 {0: 'That sentence tells you what Maya tested. Look for the second trial.', 1: 'That sentence is about the first trial.', 3: 'That sentence gives the result. The change is one sentence earlier.'}),
        same('skD4', 'The bridge was closed for repairs for most of 2019.',
             ['For much of that year, the bridge could not be used.', 'The bridge needed no repairs at any point during 2019.', 'The bridge has been closed to traffic ever since 2019.'],
             'For much of that year, the bridge could not be used.',
             '<em>Most of 2019</em> becomes <em>much of that year</em>, and <em>closed</em> becomes <em>could not be used</em>.',
             {'The bridge needed no repairs at any point during 2019.': ('opp', 'The sentence says the bridge was closed <em>for repairs</em>.'),
              'The bridge has been closed to traffic ever since 2019.': ('words', 'The sentence says <em>most of 2019</em>. It does not say the bridge is still closed.')}),
        same('skD5', 'Few of the seeds sprouted, although the soil was kept moist.',
             ['The seeds failed because the soil was too wet.', 'A few seeds sprouted, so the soil must have been dry.', 'Most of the seeds did not grow, even with enough water.'],
             'Most of the seeds did not grow, even with enough water.',
             '<em>Few sprouted</em> becomes <em>most did not grow</em>, and <em>although the soil was kept moist</em> becomes <em>even with enough water</em>.',
             {'The seeds failed because the soil was too wet.': ('words', '<em>Although</em> does not give a cause. The sentence says the seeds failed in spite of the moist soil.'),
              'A few seeds sprouted, so the soil must have been dry.': ('opp', 'The sentence says the soil was kept moist.')}),
        same('skD6', "The author's first novel sold poorly, but her second made her famous.",
             ['Both of her novels were popular.', 'Her second book brought the success that her first had not.', 'She became famous before she wrote her second novel.'],
             'Her second book brought the success that her first had not.',
             '<em>Sold poorly</em> becomes <em>had not</em> brought success, and <em>made her famous</em> becomes <em>brought the success</em>.',
             {'Both of her novels were popular.': ('opp', 'The sentence says the first novel sold poorly.'),
              'She became famous before she wrote her second novel.': ('opp', 'The sentence says the second novel is what made her famous.')}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the method. Each item gives you feedback right away. There is no time limit here. Building comfort with finding the point of a text is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Find the Claim', 'In each short text, one sentence states the claim and the others support it with examples. Tap the sentence that states the claim.', A, 0),
        setbox('B', 'How Does It Fit?', 'Read each text, then label each statement about it: the main idea, too narrow, too broad, or not in the text.', B, 1),
        setbox('C', 'Stories and Poems', 'Each item quotes a few lines from a poem or a story. Read them by the sentence, put them in plain words, then choose.', C, 2),
        setbox('D', 'Find the Line, Then Match It', 'For the first three, tap the sentence that answers the question. For the last three, choose the sentence that says the same thing in different words.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        rq(prose('Leafcutter ants carry pieces of leaves back to their nests, but the ants do not eat the leaves. Instead, workers chew the pieces into a pulp and use it to feed a fungus that grows in underground chambers. The fungus, in turn, produces swollen tips that the ants eat and feed to their young. Neither partner does well alone: the fungus cannot survive without the ants that tend it, and a colony that loses its fungus garden is unlikely to survive.'),
           MAIN, [
            ('Leafcutter ants chew pieces of leaves into a pulp inside their nests.', 'narrow', 'The second sentence says this, but it is one step. The text goes on to what the pulp is for and why it matters.', 'chew the pieces into a pulp'),
            ('Leafcutter ants damage forests by stripping the leaves from trees.', 'notin', 'The text is about what the ants do with the leaves. It says nothing about harm to forests.'),
            ('Leafcutter ants and the fungus they grow depend on each other to survive.', OK, 'Each sentence builds toward this: the ants feed the fungus, the fungus feeds the ants, and neither does well alone.', 'Neither partner does well alone'),
            ('Leafcutter ants eat the leaves they collect once a fungus has softened them.', 'opp', 'The first sentence says the ants do not eat the leaves. They eat what the fungus produces.', 'the ants do not eat the leaves'),
           ], INFO, SCI, 'Neither partner does well alone'),
        rq(prose('Greenland sharks live in the cold, deep waters of the North Atlantic and grow less than a centimeter a year. Because the sharks have no hard tissues with growth rings, their ages were long a mystery. In 2016, a research team estimated the ages of 28 female sharks by radiocarbon dating proteins at the center of each eye lens, a part that forms before birth and does not change afterward. The largest shark, the team concluded, was probably about 400 years old, which would make Greenland sharks the longest-lived vertebrates known.'),
           "According to the text, what did the researchers examine in order to estimate the sharks' ages?", [
            ("Proteins in the lenses of the sharks' eyes", OK, 'The third sentence says the team estimated the ages by dating proteins at the center of each eye lens.', 'radiocarbon dating proteins at the center of each eye lens'),
            ("Growth rings found in the sharks' hard tissues", 'opp', 'The text says these sharks have no hard tissues with growth rings, which is why their ages were a mystery.', 'have no hard tissues with growth rings'),
            ('The amount that each shark grew in a year', 'words', 'The first sentence gives a growth rate, but the text does not say the team used it to estimate ages.', 'grow less than a centimeter a year'),
            ('The temperature of the water where the sharks lived', 'notin', 'The text mentions cold water. It does not say the researchers measured it.'),
           ], FIND, SCI, 'radiocarbon dating proteins at the center of each eye lens'),
        rq(poem([['Bananas ripe and green, and ginger-root,', 'Cocoa in pods and alligator pears,', 'And tangerines and mangoes and grape fruit,', 'Fit for the highest prize at parish fairs,'],
                 ['Set in the window, bringing memories', 'Of fruit-trees laden by low-singing rills,', 'And dewy dawns, and mystical blue skies', 'In benediction over nun-like hills.'],
                 ['My eyes grew dim, and I could no more gaze;', 'A wave of longing through my body swept,', 'And, hungry for the old, familiar ways,', 'I turned aside and bowed my head and wept.']],
                intro='The following text is Claude McKay\'s poem "The Tropics in New York," from his 1922 collection <em>Harlem Shadows</em>.', src='mckay'),
           MAIN, [
            ('The speaker admires the variety of tropical fruit set out in the window of a shop.', 'narrow', 'That is the first stanza. The poem goes on to what the fruit makes the speaker remember and feel.', 'Bananas ripe and green, and ginger-root'),
            ('The sight of fruit from home fills the speaker with longing for a faraway place.', OK, 'The fruit in the window brings back memories, and the poem ends with <em>a wave of longing</em> and tears.', 'A wave of longing through my body swept'),
            ('The speaker decides to go back to the place where the fruit in the window was grown.', 'notin', 'The poem ends with the speaker in tears. It does not say what the speaker decides to do.'),
            ('The speaker can no longer remember the hills and skies of the place where the fruit grew.', 'opp', 'The fruit brings <em>memories</em> of fruit-trees, dawns and hills. The speaker remembers them well.', 'bringing memories'),
           ], POEM, POE, 'A wave of longing through my body swept'),
        rq(prose('The Pony Express began carrying mail between Missouri and California in April 1860. Riders changed horses at stations spaced along the route and could move a letter nearly 2,000 miles in about ten days, less than half the time a stagecoach needed. The service became famous, but it did not cover its costs. It shut down in October 1861, within days of a telegraph line linking the two coasts, after only about eighteen months.'),
           MAIN, [
            ('The Pony Express could carry a letter in less than half the time a stagecoach needed.', 'narrow', 'True, but it is one fact from the second sentence. The text is also about how quickly the service ended.', 'less than half the time a stagecoach needed'),
            ('The Pony Express shut down after eighteen months because its riders proved too slow.', 'opp', 'The text says the riders were fast: nearly 2,000 miles in about ten days. The service ended when the telegraph arrived.', 'in about ten days'),
            ('New inventions changed the ways in which Americans sent messages during the 1800s.', 'broad', 'The text is about one mail service over eighteen months, not about a century of inventions.'),
            ('The Pony Express was fast and famous, but it lost money and closed when the telegraph arrived.', OK, 'This covers both halves of the text: the speed and the fame, then the losses and the sudden end.', 'It shut down in October 1861, within days of a telegraph line linking the two coasts'),
           ], INFO, HIS, 'It shut down in October 1861, within days of a telegraph line linking the two coasts'),
        rq(prose('The artist Ruth Asawa is known for hanging sculptures made of looped wire. She learned the looping technique in 1947 in Toluca, Mexico, where craftspeople used it to make wire baskets for carrying eggs. Asawa turned the method to a different end. Because a looped-wire surface is open, a viewer can look through one form and see another nested inside it. Hung in a lit room, the sculptures also cast shadows on the walls around them.'),
           "According to the text, why can a viewer see one form inside another in Asawa's sculptures?", [
            ('The sculptures cast shadows on the walls of the rooms in which they are hung.', 'noans', 'The last sentence says this, but shadows are not what lets a viewer see inside a form.', 'cast shadows on the walls'),
            ('A surface made of looped wire has openings that a viewer can look through.', OK, 'The fourth sentence gives the reason after <em>Because</em>: a looped-wire surface is open.', 'Because a looped-wire surface is open'),
            ('Asawa worked with a much thinner wire than the basket makers of Toluca did.', 'notin', 'The text does not compare her wire with theirs.'),
            ('The baskets she saw in Toluca were made to fit one inside another.', 'words', 'The text says the baskets were for carrying eggs. The nested forms are in her sculptures.', 'wire baskets for carrying eggs'),
           ], WHY, ART, 'Because a looped-wire surface is open'),
        rq(prose('The earth was warm under me, and warm as I crumbled it through my fingers. Queer little red bugs came out and moved in slow squadrons around me. Their backs were polished vermilion, with black spots. I kept as still as I could. Nothing happened. I did not expect anything to happen. I was something that lay under the sun and felt it, like the pumpkins, and I did not want to be anything more. I was entirely happy. Perhaps we feel like that when we die and become a part of something entire, whether it is sun and air, or goodness and knowledge. At any rate, that is happiness; to be dissolved into something complete and great. When it comes to one, it comes as naturally as sleep.',
                 intro="The following text is from Willa Cather's 1918 novel <em>My &Aacute;ntonia</em>. The narrator, Jim, recalls sitting in his grandmother's garden soon after he came to Nebraska as a boy.", src='cather'),
           MAIN, [
            ('The narrator notices small red bugs with black spots moving slowly around him in the garden.', 'narrow', 'True, but it is one detail from the second and third sentences. Most of the text is about how he feels.', 'Queer little red bugs'),
            ('The narrator grows restless in the garden as he waits for something interesting to happen.', 'opp', 'He says he <em>did not expect anything to happen</em> and <em>did not want to be anything more</em>. He is at peace, not restless.', 'I did not expect anything to happen'),
            ('Sitting still in the garden, the narrator feels content to be part of something larger.', OK, 'He says <em>I was entirely happy</em>, then defines that happiness: <em>to be dissolved into something complete and great</em>.', ['I was entirely happy', 'to be dissolved into something complete and great']),
            ('The narrator is troubled, as he sits in the garden, by the thought that he will die one day.', 'words', 'Dying is mentioned, but calmly, as a comparison for the happiness he feels. Nothing in the text shows that the thought troubles him.', 'Perhaps we feel like that when we die'),
           ], STORY, FIC, ['I was entirely happy', 'to be dissolved into something complete and great']),
        rq(prose('In 1993, a small study reported that college students scored higher on a test of spatial reasoning after listening to a Mozart sonata for ten minutes. News reports turned the result into a slogan: Mozart makes you smarter. Some parents bought recordings for their babies. But the study had tested only 36 adults, and the gain it measured faded within about fifteen minutes. Later researchers who repeated the experiment often found little or no effect. The evidence for a lasting "Mozart effect" turned out to be thin.'),
           MAIN, [
            ('A popular claim about Mozart and intelligence rests on weaker evidence than its fame suggests.', OK, 'The text sets up the famous claim, turns at <em>But</em>, and ends on its point: the evidence turned out to be thin.', 'The evidence for a lasting "Mozart effect" turned out to be thin'),
            ('A 1993 study found that college students scored higher on a test after they listened to Mozart.', 'narrow', 'This is where the text begins. It turns at <em>But</em> and ends by calling the evidence thin.', 'scored higher on a test of spatial reasoning'),
            ('Researchers have proved that listening to music has no effect on the mind.', 'strong', 'The text says later studies <em>often found little or no effect</em> from one sonata. That is far short of proof about all music.'),
            ('The 1993 study showed that babies learn faster when they hear a Mozart sonata.', 'opp', 'The study tested 36 adults. Babies come up only because some parents bought recordings for them.', 'tested only 36 adults'),
           ], TURN, SOC, 'The evidence for a lasting "Mozart effect" turned out to be thin'),
        rq(prose('She had consented to go away, to leave her home. Was that wise? She tried to weigh each side of the question. In her home anyway she had shelter and food; she had those whom she had known all her life about her. Of course she had to work hard, both in the house and at business. What would they say of her in the Stores when they found out that she had run away with a fellow? Say she was a fool, perhaps; and her place would be filled up by advertisement. Miss Gavan would be glad. She had always had an edge on her, especially whenever there were people listening.',
                 intro='The following text is from "Eveline," a short story in James Joyce\'s 1914 collection <em>Dubliners</em>. Eveline has agreed to leave Dublin with a sailor named Frank.', src='joyce'),
           'Based on the text, how does Eveline feel about her decision to leave home?', [
            ('She is certain that leaving is the wise thing to do.', 'opp', 'She asks herself <em>Was that wise?</em> A person who is certain does not need to ask.', 'Was that wise?'),
            ('She is angry that the people at the Stores will call her a fool.', 'half', 'She does imagine them calling her a fool. But the text shows her weighing the question, not feeling angry.', 'Say she was a fool, perhaps'),
            ('She is afraid that Miss Gavan will try to keep her from leaving.', 'words', 'Miss Gavan is in the text, but Eveline expects her to be <em>glad</em>, not to stand in the way.', 'Miss Gavan would be glad'),
            ('She is unsure whether leaving is the right choice.', OK, 'She asks <em>Was that wise?</em> and tries to weigh each side: what home gives her, and what people would say.', 'Was that wise? She tried to weigh each side of the question.'),
           ], FEEL, FIC, 'Was that wise? She tried to weigh each side of the question.'),
        rq(prose("Katsushika Hokusai's print <em>Under the Wave off Kanagawa</em>, made around 1831, owes its deep blues to a pigment that was new to Japanese printmakers. Prussian blue, a synthetic color invented in Berlin in the early 1700s, became widely available in Japan only in the 1820s. Unlike the plant-based blues that printmakers had relied on, it was intense and slow to fade. Hokusai used it in his series of views of Mount Fuji, and the success of those prints helped make landscapes a popular subject for Japanese printmakers."),
           MAIN, [
            ('Prussian blue is a synthetic color that was invented in Berlin in the early 1700s.', 'narrow', 'True, but it is one fact from the second sentence. The text is about what the pigment did for Hokusai and for the prints that followed.', 'invented in Berlin in the early 1700s'),
            ('Hokusai invented an intense new blue pigment for his series of views of Mount Fuji.', 'words', 'Hokusai and the new pigment are both in the text, but the pigment was invented in Berlin about a century before he used it.', 'a synthetic color invented in Berlin'),
            ("A newly available blue gave Hokusai's prints their look, and those prints helped make landscapes popular.", OK, 'This covers the text from its first sentence, the deep blues of one print, to its last, the popularity of landscape prints.', ['owes its deep blues to a pigment that was new', 'helped make landscapes a popular subject']),
            ('After 1831, printmakers in Japan never again used the plant-based blues they had relied on.', 'strong', 'The text says the new blue was more intense and slower to fade. It does not say the older blues were never used again.'),
           ], INFO, ART, ['owes its deep blues to a pigment that was new', 'helped make landscapes a popular subject']),
        rq(prose('In a study published in 2000, the psychologists Sheena Iyengar and Mark Lepper set up a tasting table in a grocery store. At some hours the table offered 24 kinds of jam, and at others it offered 6. Shoppers who stopped received a coupon for a dollar off a jar. The larger display drew more people, but the researchers cared about what happened next. By tracking the coupons, they found that about 30 percent of the shoppers who had seen 6 jams bought a jar, compared with about 3 percent of those who had seen 24.'),
           'According to the text, how did the researchers determine how many shoppers went on to buy jam?', [
            ('They counted the people who stopped to look at each display.', 'noans', 'The text does say which display drew more people. But that shows how many stopped, not how many bought.', 'The larger display drew more people'),
            ('They followed the coupons that the shoppers had been given.', OK, 'The last sentence begins <em>By tracking the coupons, they found</em>. The coupons showed who went on to buy a jar.', 'By tracking the coupons'),
            ('They asked the shoppers which of the jams they liked best.', 'notin', 'The text does not mention asking shoppers anything.'),
            ('They gave a jar of jam to each shopper who stopped at the table.', 'words', 'Shoppers received a coupon for a dollar off a jar, not a jar. And handing something out does not show who bought.', 'received a coupon for a dollar off a jar'),
           ], WHY, SOC, 'By tracking the coupons'),
        rq(prose('It always does seem to me that I am doing more work than I should do. It is not that I object to the work, mind you; I like work: it fascinates me. I can sit and look at it for hours. I love to keep it by me: the idea of getting rid of it nearly breaks my heart. You cannot give me too much work; to accumulate work has almost become a passion with me: my study is so full of it now, that there is hardly an inch of room for any more.',
                 intro="The following text is from Jerome K. Jerome's 1889 novel <em>Three Men in a Boat</em>. The narrator is describing himself.", src='jerome'),
           MAIN, [
            ('The narrator complains that his study has become too small and crowded for him to work in.', 'words', 'The study is full of work he has not done. He mentions it as part of the joke, not as a complaint about the room.', 'my study is so full of it now'),
            ('The narrator takes pride in finishing each piece of work as quickly as he can.', 'opp', 'He says the idea of getting rid of work <em>nearly breaks my heart</em>. He keeps it. He does not finish it.', 'the idea of getting rid of it nearly breaks my heart'),
            ('The narrator objects to being given more work than he should have to do.', 'half', 'The first sentence does say he seems to do too much. But the second says <em>It is not that I object to the work</em>, and the rest turns the complaint into a joke.', 'It is not that I object to the work'),
            ('The narrator jokes that he likes work so much that he would rather keep it than do it.', OK, 'He can <em>sit and look at it for hours</em> and cannot bear to get rid of it. The humor is that loving work, for him, means never finishing any.', 'I can sit and look at it for hours'),
           ], STORY, FIC, 'I can sit and look at it for hours'),
        rq(prose('In 1976, a double-hulled canoe named H&#333;k&#363;le&#699;a sailed from Hawai&#699;i to Tahiti, a voyage of about 2,400 miles, without a compass or any other instrument. Its navigator, Mau Piailug, came from the Micronesian island of Satawal, where the old methods of finding the way were still taught. He held the course by watching the rising and setting points of stars, the direction of ocean swells, and the flight of birds. The voyage showed that Polynesian sailors could have settled the Pacific on purpose, not by accident.'),
           'According to the text, what did Mau Piailug rely on to keep the canoe on course?', [
            ('Signs in the sky and the sea, such as stars, swells and birds', OK, 'The third sentence lists what he watched: the rising and setting points of stars, the ocean swells, and the flight of birds.', 'by watching the rising and setting points of stars, the direction of ocean swells, and the flight of birds'),
            ('A compass that he had brought with him from the island of Satawal', 'opp', 'The text says the canoe sailed <em>without a compass or any other instrument</em>.', 'without a compass or any other instrument'),
            ('Charts that had been drawn by earlier Polynesian sailors', 'notin', 'The text does not mention charts of any kind.'),
            ('A double-hulled design that kept the canoe steady in rough seas', 'words', 'The canoe was double-hulled, but the text does not connect its design with finding the way.', 'a double-hulled canoe'),
           ], FIND, HIS, 'by watching the rising and setting points of stars, the direction of ocean swells, and the flight of birds'),
        rq(prose("Many Roman harbor walls and domes have survived for two thousand years, and their concrete contains small white lumps of lime. Researchers long took the lumps for a flaw, a sign that the builders had mixed their materials carelessly. A study published in 2023 argues the opposite. When a crack forms and water seeps in, the lumps dissolve and release calcium, which hardens again and seals the gap. According to the study, the Romans' concrete may have lasted because of the lumps, not in spite of them."),
           MAIN, [
            ('Roman builders mixed their materials carelessly, which left white lumps of lime in the concrete.', 'opp', 'This is the older view. The text turns away from it: a 2023 study <em>argues the opposite</em>.', 'A study published in 2023 argues the opposite'),
            ('White lumps once thought to be a flaw in Roman concrete may be what lets it repair its own cracks.', OK, 'The point comes after the turn: the lumps dissolve, seal cracks, and may be the reason the concrete has lasted.', 'may have lasted because of the lumps, not in spite of them'),
            ('Roman concrete is stronger than the concrete that builders make today.', 'notin', 'The text compares two explanations for the white lumps. It does not compare Roman concrete with modern concrete.'),
            ('When water seeps into a crack in Roman concrete, the lumps of lime dissolve and release calcium.', 'narrow', 'True, but it is one step in the explanation. It leaves out what the step shows about why the concrete lasted.', 'the lumps dissolve and release calcium'),
           ], TURN, SCI, 'may have lasted because of the lumps, not in spite of them'),
        rq(poem([['There is no frigate like a book', 'To take us lands away,', 'Nor any coursers like a page', 'Of prancing poetry.', 'This traverse may the poorest take', 'Without oppress of toll;', 'How frugal is the chariot', 'That bears a human soul!']],
                intro='The following text is a poem by Emily Dickinson, printed in an 1896 collection of her work. A frigate is a sailing ship, and coursers are fast horses.', src='dickinson'),
           'According to the text, what is true of the journey that a book offers?', [
            ('It carries a reader to the same lands that a frigate visits.', 'words', 'The frigate is there for comparison. The poem says a book carries us away better than any ship can, not that the two go to the same places.', 'There is no frigate like a book To take us lands away'),
            ('It is one that only a small number of people are able to take.', 'opp', 'The poem says the <em>poorest</em> may take it. It is open to anyone.', 'This traverse may the poorest take'),
            ('It asks a reader to give up the comforts of a settled home.', 'notin', 'The poem says nothing about what a reader gives up. It stresses how little the journey costs.'),
            ('It is open even to people who have no money to spend.', OK, 'In plain words, lines five and six say that the poorest person can make this crossing without paying a fee.', 'This traverse may the poorest take Without oppress of toll'),
           ], OLD, POE, 'This traverse may the poorest take Without oppress of toll'),
        rq(prose('In 1968, the ecologist Garrett Hardin argued that people who share a resource, such as a pasture, will ruin it, because each user gains by taking a little more. Many economists concluded that a shared resource had to be either privately owned or run by a government. The political scientist Elinor Ostrom doubted this. In work that later won her a Nobel Prize in economics, she studied mountain villages in Switzerland and Japan and irrigation systems in Spain and the Philippines, and she found communities that had managed shared resources well for centuries by making and enforcing their own rules.'),
           MAIN, [
            ('Against a common view, Ostrom showed that communities can manage shared resources themselves.', OK, 'The text sets up the common view, turns at <em>Elinor Ostrom doubted this</em>, and then gives what she found.', 'she found communities that had managed shared resources well for centuries by making and enforcing their own rules'),
            ('People who share a resource such as a pasture will ruin it unless an owner or a government takes control.', 'opp', 'This is the view the text starts with. It turns at <em>Elinor Ostrom doubted this</em>.', 'Elinor Ostrom doubted this'),
            ('Ostrom studied mountain villages in Switzerland and Japan and irrigation systems in Spain.', 'narrow', 'True, but it names where she looked, not what she found there.', 'she studied mountain villages in Switzerland and Japan'),
            ('Ostrom proved that shared resources are always managed best without any government.', 'strong', 'The text says she found communities that managed well on their own. It does not say this is always the best way.'),
           ], TURN, SOC, 'she found communities that had managed shared resources well for centuries by making and enforcing their own rules'),
        rq(poem([['Loveliest of trees, the cherry now', 'Is hung with bloom along the bough,', 'And stands about the woodland ride', 'Wearing white for Eastertide.'],
                 ['Now, of my threescore years and ten,', 'Twenty will not come again,', 'And take from seventy springs a score,', 'It only leaves me fifty more.'],
                 ['And since to look at things in bloom', 'Fifty springs are little room,', 'About the woodlands I will go', 'To see the cherry hung with snow.']],
                intro="The following text is a poem from A. E. Housman's 1896 collection <em>A Shropshire Lad</em>. A score is twenty, so <em>threescore years and ten</em> is seventy years.", src='housman'),
           MAIN, [
            ('The speaker looks back with regret on having wasted the first twenty years of his life.', 'notin', 'The speaker counts the years that are gone. He does not say they were wasted.'),
            ('The speaker thinks that cherry trees look their loveliest when they are covered in winter snow.', 'words', 'The <em>snow</em> in the last line is the white blossom from the first stanza. The poem is set in spring.', 'To see the cherry hung with snow'),
            ('With only fifty springs left to him, the speaker resolves to go and see the cherry blossom now.', OK, 'The middle stanza counts the springs he has left, and the last stanza gives his decision: fifty are <em>little room</em>, so he will go.', ['Fifty springs are little room', 'About the woodlands I will go']),
            ('The speaker expects that his life will last for seventy years in all.', 'narrow', 'True, and it is one step in his arithmetic. The poem goes on to what he decides to do with the springs that remain.', 'threescore years and ten'),
           ], POEM, POE, ['Fifty springs are little room', 'About the woodlands I will go']),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: for a main idea, read the first and last sentences, say the point in your own words, then match and check. For a detail, find the line. Use <strong>Highlight</strong> to mark the line that supports your answer and <strong>Cross out</strong> to remove the choices the text does not support. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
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
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Some rows have only one or two questions, so read a low row as a pointer to what to review, not as a score. The main idea skills are taught on the <strong>Main Idea</strong> and <strong>Stories and Poems</strong> tabs, and the detail skills on the <strong>Details</strong> tab.</p></div>' % (h3, h3),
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
             tip('Read the question first', 'Knowing whether it asks for the main idea or for a detail tells you how to read the text.')
             + tip('Start with the first and last sentences', 'For a main idea, the first sentence usually gives the topic and the last usually gives the point. Read the middle to confirm: it usually supplies the examples and specifics.')
             + tip('Say it first', 'For a main idea: <em>This text is about ___, and it says that ___.</em> For a detail, find the line. A sentence of your own gives you something to match the choices against.'), 0),
        tech('When Two Choices Both Seem Right',
             tip('Check each part', 'A correct answer is supported from its first word to its last. One part the text does not support is enough to rule a choice out.')
             + tip('Ask what it leaves out', 'For a main idea, a choice built from one middle sentence, or from the first sentence alone, is too narrow.')
             + tip('Stay as careful as the text', 'When one choice says <em>can</em> or <em>some</em> and another says <em>proves</em> or <em>all</em>, check which one matches the wording of the text.')
             + tip('Match the meaning, not the words', 'A correct answer often uses new words for the same idea. A choice that repeats the words of the text may still say something different.'), 1),
        tech('Stories and Poems',
             tip('Read the line above the text', 'It names the author and the year, and it often tells you who the characters are.')
             + tip('Read a poem by the sentence', 'Follow the punctuation, not the line breaks. Then ask who is speaking, what happens, and what the speaker feels or decides.')
             + tip('Put older language in plain words', 'Restate a long sentence the way you would say it to a friend, and keep going past a word you do not know.')
             + tip('Find the lines about the character', 'For a question about what is true of a character or how a character feels, the answer restates those lines. Look at what the character does and says.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common reading mistakes. Review them so you know what to check when an answer seems off.')
             + tells([('Common mistake 1: choosing by familiar words', 'A choice can borrow a phrase from the text and still change what it says. <strong>Check:</strong> does the choice mean the same thing as the line it borrows from?'),
                      ('Common mistake 2: stopping at a true statement', 'A true detail is not a main idea, and a true statement may answer a different question. <strong>Check:</strong> does it cover the whole text, or answer the question that was asked?'),
                      ('Common mistake 3: choosing the view before the turn', 'A text may describe an older view in order to move past it. When the first and last sentences disagree, the last one usually carries the point. <strong>Check:</strong> which side of the turn is the choice on?'),
                      ('Common mistake 4: adding what you already know', 'A choice can be true in the world and still be missing from the text. <strong>Check:</strong> can you point to the line that says it?')])),
        idea('<strong>One habit to keep.</strong> Before you select an answer, put your finger on the words in the text that support it. If you cannot find them, look at the choices again.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(prose('Before the late 1970s, most deaf children in Nicaragua grew up apart from one another and communicated with their families through simple gestures. When the country opened its first large schools for deaf students, in Managua, teachers tried to teach lip-reading and Spanish, with little success. On the playgrounds and buses, however, the children began combining their home gestures. Younger children who learned the mix from older ones made it richer and more regular. Within about a decade, and without any adult designing it, a full sign language had emerged.'),
           MAIN, [
            ('Teachers at the new schools in Managua designed a sign language for their deaf students to use.', 'opp', 'The text says the language took shape <em>without any adult designing it</em>. The teachers were teaching lip-reading and Spanish.', 'without any adult designing it'),
            ('Once they were brought together, deaf children in Nicaragua created a language of their own.', OK, 'The text moves from children who were apart, to children combining their gestures at school, to a new language that no adult designed.', 'without any adult designing it, a full sign language had emerged'),
            ('Lessons in lip-reading and Spanish had little success in the new schools for deaf students.', 'narrow', 'True, but it is one fact from the second sentence. The text is about what the children did on their own.', 'with little success'),
            ("Children, not adults, are the inventors of the world's languages.", 'broad', 'The text is about one language in one country. It makes no claim about languages in general.'),
           ], INFO, SOC, 'without any adult designing it, a full sign language had emerged'),
        rq(poem([['Sometimes the mist overhangs my path,', 'And blackening clouds about me cling;', 'But, oh, I have a magic way', 'To turn the gloom to cheerful day{--}', 'I softly sing.'],
                 ['And if the way grows darker still,', "Shadowed by Sorrow's somber wing,", 'With glad defiance in my throat,', 'I pierce the darkness with a note,', 'And sing, and sing.'],
                 ['I brood not over the broken past,', 'Nor dread whatever time may bring;', 'No nights are dark, no days are long,', 'While in my heart there swells a song,', 'And I can sing.']],
                intro='The following text is James Weldon Johnson\'s poem "The Gift to Sing," from his 1917 collection <em>Fifty Years and Other Poems</em>.', src='johnson'),
           MAIN, [
            ('The speaker sings only when the weather turns dark and stormy.', 'words', 'The mist and the clouds stand for hard times. The poem is not about the weather.', 'blackening clouds about me cling'),
            ('The speaker wishes for a voice strong enough for others to hear.', 'notin', 'The speaker sings for himself, to lift his own gloom. The poem does not mention an audience.'),
            ('The speaker dreads what the future may bring.', 'opp', 'The last stanza says the reverse: <em>Nor dread whatever time may bring</em>.', 'Nor dread whatever time may bring'),
            ('Singing gives the speaker a way to stay hopeful through hard times.', OK, 'Each stanza names a kind of darkness and answers it the same way: the speaker sings.', 'To turn the gloom to cheerful day'),
           ], POEM, POE, 'To turn the gloom to cheerful day'),
        rq(prose("A gecko can run up a pane of glass and hang from a ceiling, yet its feet are not sticky and leave nothing behind. The secret is hair. The pads of a gecko's toes are covered with millions of tiny hairs, and each hair splits into hundreds of tips too small to see. When a tip comes very close to a surface, a weak attraction forms between the molecules of the two. One such bond is feeble, but so many of them act at once that together they can hold far more than the gecko's weight."),
           "According to the text, how do a gecko's feet hold on to a smooth surface?", [
            ('A weak attraction forms between the surface and each of a great many hair tips.', OK, 'The fourth sentence says a weak attraction forms between a tip and the surface, and the last sentence says a great many of these bonds act at once.', 'a weak attraction forms between the molecules of the two'),
            ('A sticky liquid on the pads of the toes glues each foot to the surface as it lands.', 'opp', 'The first sentence says the feet are not sticky and leave nothing behind.', 'its feet are not sticky'),
            ('Tiny hairs cover the pads of the toes and hook into small cracks in the surface.', 'half', 'Tiny hairs do cover the toe pads. But the text says their tips are attracted to the surface, not hooked into it.', 'covered with millions of tiny hairs'),
            ('The gecko presses its toes flat against the surface to create suction.', 'notin', 'The text does not mention suction.'),
           ], WHY, SCI, 'a weak attraction forms between the molecules of the two'),
        rq(prose('Matthew dreaded all women except Marilla and Mrs. Rachel; he had an uncomfortable feeling that the mysterious creatures were secretly laughing at him. He may have been quite right in thinking so, for he was an odd-looking personage, with an ungainly figure and long iron-gray hair that touched his stooping shoulders, and a full, soft brown beard which he had worn ever since he was twenty.',
                 intro="The following text is from L. M. Montgomery's 1908 novel <em>Anne of Green Gables</em>. Matthew Cuthbert lives with his sister, Marilla. Mrs. Rachel is a neighbor.", src='montgomery'),
           'According to the text, what is true about Matthew?', [
            ('He dreads the company of every woman he knows, including his sister, Marilla.', 'strong', 'The text makes two exceptions: <em>all women except Marilla and Mrs. Rachel</em>.'),
            ('He has only recently grown the full, soft brown beard that he wears.', 'opp', 'The text says he has worn his beard <em>ever since he was twenty</em>, and his hair is now iron-gray.', 'which he had worn ever since he was twenty'),
            ('He is uneasy around most women because he suspects they laugh at him.', OK, 'The first sentence says he dreaded all women but two, and gives the reason: a feeling that they <em>were secretly laughing at him</em>.', 'he had an uncomfortable feeling that the mysterious creatures were secretly laughing at him'),
            ('He stays at home as much as he can because he is ashamed of how he looks.', 'notin', 'The text describes how he looks. It does not say that he is ashamed or that he stays at home.'),
           ], TRUE, FIC, 'he had an uncomfortable feeling that the mysterious creatures were secretly laughing at him'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question asks what a text says. Make it an if-then. (Shape: "If a question asks for the main idea, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('For mixed practice that includes main idea questions, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('For questions that ask what a word means in its sentence, review ' + ext(WIC, 'SAT Words in Context: Strategy'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'mainidea': tab_mainidea(), 'stories': tab_stories(), 'details': tab_details(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
