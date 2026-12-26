"""SAT Reading 5: Textual Evidence. Content only.

The third sheet of the reading-skills series. It covers the questions College Board groups under Command of
Evidence: Textual. The text states a claim, a hypothesis or a conclusion, and the question asks which finding would
support it or weaken it, or which quotation from a story or a poem illustrates it. Questions that use a table or a
graph belong to SAT Reading 6. Fix content here and rebuild. Do not hand-edit the generated HTML.

Texts. Every text is original to Learning Curve Collective. The informational texts are about real studies and
people, and the facts in each were checked against sources for this build (README.md lists them). The choices of a
support or weaken question are findings that the question asks a student to suppose ("if true"); the reasons say
which of them were reported in fact. In a quotation question the text is ours and the four choices are quoted word
for word from a work in the public domain in the United States; LIT below names each work and the Project Gutenberg
ebook it was checked against, and check_sources.py repeats the check for every quotation. The short claims in Skill
Practice sets A to C (the street trees, the honey loaves, the herons, the later start, the two fields, the museum,
the bees, the notes, the basil, the speed limit, the sparrows) are invented.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, skill "coe-textual"). One skill per question. Every choice that is not the
answer carries one mistake from rlib.MISTAKES, and this sheet uses the ids of the library's mistake list
(diagnostic-platform/mistakes.json): use_guide_ids() below. write_tags.py turns the items file into the sheet's tag
file. Rename a skill or a mistake in its table and nowhere else.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading5.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 5: Textual Evidence'
FILE = 'SAT-Reading-5-Textual-Evidence.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 5 &bull; Command of Evidence: Textual'
TIME = 1200
SOURCE = 'sat-reading-textual-evidence'      # the sheet's name in diagnostic-platform/tags/

use_mistakes('off', 'task')
use_guide_ids()
reword('opp', 'It does the reverse of what the question asks: it would weaken a claim you were asked to support, or support one you were asked to weaken.')
reword('noans', 'It repeats something the text already told you, so it adds no new evidence.')
reword('words', 'It reuses words from the claim but shows something else.')

# The name a student sees -> the skill id in the skills map. The six after the first are rows of My Answers.
STATE = 'State the claim'
SUP, WEAK = 'Support a claim', 'Weaken a claim'
PARTS, EX = 'Match every part', 'Example that illustrates'
QUO, QPOEM = 'Quotation: story', 'Quotation: poem'
SKILL_ORDER = [SUP, WEAK, PARTS, EX, QUO, QPOEM]
use_skills({
    STATE: 'evidence-state-the-claim', SUP: 'evidence-support-claim', WEAK: 'evidence-weaken-claim',
    PARTS: 'evidence-match-every-part', EX: 'evidence-example-illustrates',
    QUO: 'evidence-quotation-illustrates', QPOEM: 'evidence-quotation-poem',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    STATE: ('gameplan', 'Game Plan'), SUP: ('support', 'Support and Weaken'), WEAK: ('support', 'Support and Weaken'),
    PARTS: ('parts', 'Match Every Part'), EX: ('parts', 'Match Every Part'),
    QUO: ('quotes', 'Quotations'), QPOEM: ('quotes', 'Quotations'),
}
SCI, HIS, SOC, ART, FIC, POE = 'Science', 'History', 'Social science', 'Arts', 'Fiction', 'Poetry'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('support', 'Support and Weaken', 'techniques'), ('parts', 'Match Every Part', 'techniques'), ('quotes', 'Quotations', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R4 = SITE + 'test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html'
R3 = SITE + 'test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html'
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'


def SUPPORT(whose):
    return 'Which finding, if true, would most directly support %s?' % whose


def WEAKEN(whose):
    return 'Which finding, if true, would most directly weaken %s?' % whose


def EXAMPLE(whose):
    return 'Which statement, if true, would most effectively illustrate %s?' % whose


def ILLUS(title):
    return 'Which quotation from %s most effectively illustrates the claim?' % title


# The shell's footer says every passage is original. This sheet quotes literature, so the builder swaps in this line.
FOOT_NOTE = 'All texts and questions are original to Learning Curve Collective. Quotations from stories and poems are from works in the public domain.'

# Literary sources. Every quotation on the sheet is word for word from one of these. `gut` is the Project Gutenberg
# ebook number; `repo` and `file` say where check_sources.py reads the same ebook on the GITenberg mirror. `year` is
# the year the quoted work first appeared; `title` is the book the ebook reproduces.
LIT = {
    'burnett': dict(author='Frances Hodgson Burnett', title='A Little Princess', year=1905, gut=146, repo='A-Little-Princess--13-Being-the-whole-story-of-Sara-Crewe-now-told-for-the-first-time_146', file='146.txt'),
    'dickens': dict(author='Charles Dickens', title='Great Expectations', year=1861, gut=1400, repo='Great-Expectations_1400', file='1400.txt'),
    'doyle': dict(author='Arthur Conan Doyle', title='The Adventures of Sherlock Holmes', year=1892, gut=1661, repo='The-Adventures-of-Sherlock-Holmes_1661', file='1661.txt'),
    'twain': dict(author='Mark Twain', title='The Adventures of Tom Sawyer', year=1876, gut=74, repo='The-Adventures-of-Tom-Sawyer_74', file='74.txt'),
    'bronte': dict(author='Charlotte Bronte', title='Jane Eyre', year=1847, gut=1260, repo='Jane-Eyre_1260', file='1260.txt'),
    'carol': dict(author='Charles Dickens', title='A Christmas Carol', year=1843, gut=46, repo='A-Christmas-Carol_46', file='46.txt'),
    'london': dict(author='Jack London', title='The Call of the Wild', year=1903, gut=215, repo='The-Call-of-the-Wild_215', file='215.txt'),
    'whitman': dict(author='Walt Whitman', title='Leaves of Grass', year=1856, gut=1322, repo='Leaves-of-Grass_1322', file='1322.txt'),
    'hardy': dict(author='Thomas Hardy', title='Poems of the Past and the Present', year=1900, gut=3168, repo='Poems-of-the-Past-and-the-Present_3168', file='3168-0.txt'),
    'henley': dict(author='William Ernest Henley', title='Poems', year=1888, gut=1568, repo='Poems_1568', file='1568-0.txt'),
    'yeats': dict(author='William Butler Yeats', title='The Collected Works in Verse and Prose of William Butler Yeats, Volume 1', year=1890, gut=49608,
                  repo='The-Collected-Works-in-Verse-and-Prose-of-William-Butler-Yeats-Vol-1-of-8-Poems-Lyrical-and-N__49608', file='49608-0.txt'),
    'kipling': dict(author='Rudyard Kipling', title='Rewards and Fairies', year=1910, gut=556, repo='Rewards-and-Fairies_556', file='556.txt'),
    'longfellow': dict(author='Henry Wadsworth Longfellow', title='The Complete Poetical Works of Henry Wadsworth Longfellow', year=1838, gut=1365,
                       repo='The-Complete-Poetical-Works-of-Henry-Wadsworth-Longfellow_1365', file='1365.txt'),
    'stevenson': dict(author='Robert Louis Stevenson', title="A Child's Garden of Verses", year=1885, gut=136, repo='A-Child-s-Garden-of-Verses_136', file='136.txt'),
}
# Every quotation on the sheet: (source, the exact words). check_sources.py reads these.
SNIPPETS = []


def qt(src, words):
    """A quotation used as an answer choice. The lines of a poem are separated by ' / '."""
    assert src in LIT, src
    SNIPPETS.append((src, plain(words.replace(' / ', ' '))))
    return '"%s"' % words


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s):
    return check(small('<strong>One way to say it:</strong> ' + s), 'Compare your sentence')


# ====================================================================== GAME PLAN
def tab_gameplan():
    kinds = tells([
        ('Support questions', 'The text describes a study or a debate and states a claim, a hypothesis or a conclusion. The question often reads <em>"Which finding, if true, would most directly support the researchers\' hypothesis?"</em> Each choice is a possible finding.'),
        ('Weaken questions', 'The text is the same kind. This time the question asks which finding would <em>weaken</em> the claim.'),
        ('Quotation questions', 'The text makes a claim about a story or a poem, and the question reads <em>"Which quotation from [the work] most effectively illustrates the claim?"</em> Each choice is a quotation.'),
    ])
    water = txt('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. Watering early in the morning gives the soil time to soak the water up, so more of it reaches the plant.')
    sort = table(('A finding', 'What it does to the claim', 'Why'), [
        ('Soil watered at 7 a.m. is still damp at root depth that evening. Soil watered at noon is dry at root depth by then.', 'Supports', 'It compares the two times of day, and it measures water at the roots. Both parts agree with the claim.'),
        ('Soil watered at noon holds as much water at root depth as soil watered at 7 a.m.', 'Weakens', 'Same comparison, same measurement, and no difference where the claim says there should be one.'),
        ('Most gardeners say they would rather water in the morning, before the day gets hot.', 'Neither', 'It is about watering in the morning, but it tells what gardeners like. It does not tell where the water goes.'),
        ('Soil watered at 7 a.m. is damp at root depth that evening.', 'Not enough', 'It gives one half of the comparison. Without the soil watered at noon, nothing shows that morning is better.'),
    ], minw=600)
    dough = 'A baker claims that bread dough rises faster in a warm kitchen than in a cool one.'
    demo = pick('tiG1', '<span class="pv">%s</span>Which finding would support the claim?' % dough,
                ['Dough left in a warm kitchen doubled in size in about one hour.',
                 'The same dough doubled in one hour at 80 degrees and in three hours at 60 degrees.',
                 'Bread made from dough that rises slowly often has more flavor than bread made from other dough.'],
                'The same dough doubled in one hour at 80 degrees and in three hours at 60 degrees.',
                'The claim compares a warm kitchen with a cool one. This finding gives a time for each, and the warm dough is the faster of the two.', 'Support', SUP,
                {'Dough left in a warm kitchen doubled in size in about one hour.': ('task', 'One hour sounds fast, but fast compared with what? The claim is a comparison, and this finding gives only the warm kitchen.'),
                 'Bread made from dough that rises slowly often has more flavor than bread made from other dough.': ('off', 'This is about dough that rises slowly, so it is on the topic. But the claim is about how fast dough rises, not about how the bread tastes.')},
                qtext=dough + ' Which finding would support the claim?')
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('off'), 'It is about the same subject, but it would be true whether the claim is right or not.', 'Would this finding look any different if the claim were false?'),
        (mtag('opp'), 'It does the reverse of what the question asks: it weakens a claim you were asked to support, or supports one you were asked to weaken.', 'Read the question again. Support or weaken?'),
        (mtag('task'), 'It fits one part of the claim and leaves out another: one side of a comparison, or the cause without the effect.', 'Name each part of the claim and find it in the choice.'),
        (mtag('noans'), 'It repeats something the text already told you, so it adds no new evidence.', 'Is this a new finding, or the starting point?'),
        (mtag('words'), 'It reuses a word from the claim and shows something else.', 'Match what the choice shows, not the words in it.'),
    ], minw=600, cls='lab-table')
    return ''.join([
        sec(1, 'What This Sheet Covers'),
        card(p('SAT Reading 3 was about what a text <em>says</em>, and Reading 4 was about what a text <em>does</em>. This sheet is about evidence. The text gives you a claim, and the question asks which choice supports it. College Board groups these questions under the name Command of Evidence. This sheet covers the ones that use words alone, and they come in three kinds.')
             + kinds
             + p('Notice the words <em>if true</em>. You are not asked whether a finding is real. You are asked what it would show if it were. Questions that use a table or a graph are a separate kind, and a later sheet in this series covers them.', 'margin:12px 0 0;')),
        sec(2, 'The Method: Claim First'),
        card(p('In Reading 3 and Reading 4, you said the answer in your own words before you read the choices. On an evidence question, the thing to say first is the claim, because you test every choice against it.')
             + steps3([('Find the claim', 'The question names it: <em>the hypothesis</em>, <em>the claim</em>, <em>the conclusion</em>. In the text it is often in the last sentence, so read the first and last sentences, as in Reading 3. Then say the claim in your own words.'),
                       ('Say what would show it', 'Before you read the choices, finish this sentence: <em>If the claim is right, we should see ___.</em> For a weaken question: <em>If it is not right, we might see ___.</em>'),
                       ('Test each choice', 'Ask one question of every choice: does this make the claim more likely, less likely, or neither? Then check that the choice fits every part of the claim.')])
             + p('Here is the text from the Game Plans of Reading 3 and Reading 4 one more time.', 'margin:14px 0 0;')
             + water
             + p('Suppose a neighbor doubts the last sentence, so we treat it as a claim to test: <em>watering in the morning gets more water to the roots than watering at midday does.</em> Here are four findings and what each one does to that claim.', 'margin:12px 0 0;')
             + sort
             + p('Try it on a new claim. Name its parts, then choose.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>On the topic is not enough.</strong> Most choices on these questions are about the right subject. The answer is the one that bears on the claim: it makes the claim more likely to be true, or less likely when the question asks you to weaken it.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in Reading 3 and Reading 4, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. These are the labels you will see most on this sheet.')
             + labels
             + p('In Set A of Skill Practice, where you state a claim, four labels from Reading 3 come back: ' + mtag('narrow') + ' ' + mtag('broad') + ' ' + mtag('strong') + ' ' + mtag('notin'), 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type: support, weaken or quotation. Say the claim in your own words before you read the choices. Then check that the choice you pick fits every part of the claim.'),
    ])


# ====================================================================== SUPPORT AND WEAKEN
def tab_support():
    markers = table(('Words in the text', 'What they introduce'), [
        ('<em>hypothesized, predicted, proposed</em>', 'an idea that has not been tested yet'),
        ('<em>claimed, argued, suggested</em>', 'a view that a person holds'),
        ('<em>concluded, explained, attributed</em>', 'an explanation offered for a result'),
    ], minw=440)
    hans = rq(prose('In the early 1900s, a horse in Germany known as Clever Hans seemed able to do arithmetic. Asked a question, he tapped out the answer with a hoof, and he was usually right. In 1907, the psychologist Oskar Pfungst offered an explanation. Hans, he argued, could not calculate at all. The horse watched the person who asked the question, whose face and posture changed slightly as the taps reached the right number, and he stopped tapping when he saw that change.'),
              SUPPORT("Pfungst's explanation"), [
        ('Hans answered questions from complete strangers about as well as he answered questions from his owner.', 'off', 'A stranger who knows the answer can give the same signs that the owner gives. This result fits Pfungst\'s explanation, and it also fits the idea that Hans could calculate, so it does not help you choose between them.'),
        ('Hans was right far less often when the person asking did not know the answer to the question.', OK, 'If Hans reads the questioner, he needs a questioner who knows when to react. Take that knowledge away and Hans should fail, which is what this finding reports. Pfungst reported this result.', 'The horse watched the person who asked the question'),
        ('Hans did better on questions with small answers than on questions that called for many taps.', 'off', 'A long count could be harder for a horse that calculates and for a horse that watches. The finding is about Hans, but it does not point to either explanation.'),
        ('Hans answered just as well when a screen kept him from seeing the person who asked the question.', 'opp', 'This would weaken the explanation. A horse that depends on watching the questioner should do worse when he cannot see that person.', 'The horse watched the person who asked the question'),
    ], SUP, SCI, 'The horse watched the person who asked the question', diff='easy')
    donors = rq(prose('In some European countries nearly every adult is registered as an organ donor, and in others only a small share are. It might seem that people in the first group simply care more about donation. In 2003, the researchers Eric Johnson and Daniel Goldstein proposed another explanation: the difference comes from the form people are given. Where people are counted as donors unless they check a box to leave the program, most stay in. Where they must check a box to join, most never do.'),
                WEAKEN("Johnson and Goldstein's explanation"), [
        ('In countries where people must check a box to join, fewer than one adult in five is registered as a donor.', 'noans', 'The text already says that only a small share register in such countries. This repeats the starting point and adds nothing against the explanation.', 'in others only a small share are'),
        ('In surveys, people in both groups of countries say that they approve of organ donation at about the same rate.', 'opp', 'This would support the explanation. If people in both groups feel the same way about donation, their feelings cannot be what separates the groups, and that leaves the form.', 'the difference comes from the form people are given'),
        ('Countries in both groups run advertising campaigns each year that urge adults to register as donors.', 'off', 'Campaigns that run in both groups cannot explain a gap between the groups, and they say nothing about the form.'),
        ('One country switched to the form that counts people in, and its share of donors did not change.', OK, 'If the form were the cause, changing the form should change the result. Here the form changed and the share of donors stayed where it was, which counts against the explanation.', 'the difference comes from the form people are given'),
    ], WEAK, SOC, 'the difference comes from the form people are given', diff='medium')
    taxi = rq(prose('To earn a license, London taxi drivers must learn how to get between thousands of places in the city, and the training takes about two years on average. In 2000, the neuroscientist Eleanor Maguire and her colleagues reported that in the drivers they scanned, the back part of the hippocampus, a region of the brain used in finding one\'s way, was larger than in other adults. The team\'s explanation was that years of navigating the city had enlarged it. A skeptic could offer a different account: people who start out with that part larger may simply be more likely to become taxi drivers.'),
              SUPPORT("the team's explanation"), [
        ('The drivers scored higher than other adults on a test of how well they remembered London landmarks.', 'off', 'Both accounts expect taxi drivers to know London well. A high score would not tell you whether the region grew or was large from the start.'),
        ('The region was no larger in drivers with thirty years of experience than in drivers with three.', 'opp', 'If navigating enlarges the region, more years should mean a larger region. No difference between newer and longer-serving drivers would count against the team.', 'years of navigating the city had enlarged it'),
        ('The longer a driver had been working, the larger the region tended to be.', OK, 'Growth with experience is what the team\'s account predicts. In the skeptic\'s account the region is large from the start, so there is no reason for its size to keep pace with years on the job. The team reported a link of this kind.', 'years of navigating the city had enlarged it'),
        ('Most of the drivers said that they had been good at finding their way since they were children.', 'opp', 'This supports the skeptic. It suggests that the drivers were strong navigators before any training.', 'people who start out with that part larger may simply be more likely to become taxi drivers'),
    ], SUP, SCI, 'years of navigating the city had enlarged it', diff='medium')
    return ''.join([
        sec(1, 'What a Claim Predicts'),
        card(label('Concept')
             + p('A claim, a hypothesis and a conclusion are all statements that could turn out to be mistaken. Evidence is a fact that makes one of them more likely or less likely to be true. Certain words in the text tell you where the claim is.')
             + markers
             + p('A useful claim predicts something: if it is right, certain things should happen. That prediction is what you look for in the choices.', 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(hans, 'Support, worked example')
             + walk(small('<strong>Find the claim.</strong> The question asks about <em>Pfungst\'s explanation</em>. It is in the last two sentences: Hans could not calculate. He watched the person asking and stopped tapping when that person reacted.')
                    + small('<strong>Say what would show it.</strong> If Pfungst is right, Hans should fail when the person asking cannot give the sign, or when Hans cannot see it.')
                    + small('<strong>Test each choice.</strong> Choices A and C would be true under either explanation. Choice D is what we would expect if Pfungst were mistaken. Choice B is the prediction coming true.'))),
        sec(2, 'Support, Weaken or Neither'),
        card(label('Concept')
             + p('Every choice does one of three things to a claim. Sort each choice before you pick one.')
             + tells([('Supports', 'The finding is what the claim predicts. If the claim were false, you would not expect to see it.'),
                      ('Weakens', 'The finding is the reverse of what the claim predicts, or it removes a difference that the claim depends on.'),
                      ('Neither', 'The finding is about the same subject, but it would look the same whether the claim is true or false.')])
             + p('On a weaken question, one of the choices often supports the claim. It is easy to pick if you have forgotten whether the question says <em>support</em> or <em>weaken</em>, so read the question again before you choose.', 'margin:12px 0 0;')
             + label('Try It')
             + p('Read the text, type the claim in your own words, then press <em>Show the choices</em>. Your sentence is not graded. It gives you something to test the choices against.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(donors, 'Support, Try It 1', first=True, ask='The claim is that &hellip;')
             + own_words('The claim is that the form, not how people feel about donation, decides how many register. To weaken it, look for a case where the form changed and the result did not.'), green=True),
        sec(3, 'Would We See This Anyway?'),
        card(label('Concept')
             + p('Many texts set two explanations side by side. Evidence for one of them has to be something the other would not predict. A finding that both explanations expect is on the topic, and it settles nothing.')
             + hbox(p('<strong>A quick test.</strong> For each choice, ask: <em>would we see this anyway?</em> If the answer is yes, the choice is on the topic and off the claim.', 'margin:0;'))
             + label('Try It') + rlesson(taxi, 'Support, Try It 2')),
    ])


# ====================================================================== MATCH EVERY PART
def tab_parts():
    kinds = table(('Kind of claim', 'Example', 'The parts to match'), [
        ('A comparison', 'Morning watering gets <em>more</em> water to the roots <em>than</em> midday watering does.', 'Both sides, and which side is greater'),
        ('A cause and an effect', 'Shade trees <em>lower</em> the temperature of a street.', 'The cause, the effect, and the direction of the change'),
        ('Two things together', 'The animal gets food, <em>and</em> the plant gets nitrogen.', 'Each of the two'),
        ('A claim about one group', '<em>Adult</em> birds make the trip <em>in autumn</em> without stopping.', 'The same group, doing the same thing, at the same time'),
    ], minw=600)
    pitcher = rq(prose('Most pitcher plants feed on insects: an insect falls into a jug-shaped leaf and is digested there. The biologist Charles Clarke and his colleagues claimed in 2009 that one species on the mountains of Borneo, <em>Nepenthes lowii</em>, lives differently. According to the team, the plant and a small mammal, the mountain tree shrew, each gain from the other. The shrew feeds on a substance that the lid of the pitcher produces, and the plant takes in nitrogen from the droppings that the shrew leaves in the pitcher while it feeds.'),
                 SUPPORT("the team's claim"), [
        ('Shrews fed at the lids daily, and most nitrogen in the leaves was traced to their droppings.', OK, 'The claim has two parts, and this finding has both: the shrews get food at the lid, and the plant gets nitrogen from what they leave behind. The team reported results of this kind.', ['The shrew feeds on a substance that the lid of the pitcher produces', 'the plant takes in nitrogen from the droppings']),
        ('Cameras recorded tree shrews climbing onto the pitchers every day and licking the lids for minutes at a time.', 'task', 'This shows that the shrews feed at the plant. It shows nothing about what the plant gains, which is the other half of the claim.', 'the plant takes in nitrogen from the droppings'),
        ('The pitchers of this plant held far fewer insects than the pitchers of related species growing nearby.', 'off', 'Few insects would suggest that the plant does not catch much. That does not show that shrews feed there or that their droppings feed the plant.'),
        ('Plants growing where tree shrews are common were about as large as plants growing where shrews are rare.', 'opp', 'If the droppings fed the plant, plants with more visits from shrews should do better. Equal growth would count against the plant\'s half of the claim.', 'each gain from the other'),
    ], PARTS, SCI, ['The shrew feeds on a substance that the lid of the pitcher produces', 'the plant takes in nitrogen from the droppings'], diff='easy')
    bystander = rq(prose('In 1968, the psychologists John Darley and Bibb Latan&eacute; tested an idea about emergencies. They predicted that a person who believes that other people also know about an emergency is less likely to act than a person who believes that no one else knows. In their experiment, each student sat alone and talked over an intercom with what seemed to be other students. Partway through, one of the voices seemed to become seriously ill and called for help.'),
                   SUPPORT('Darley and Latan&eacute;\'s prediction'), [
        ('Of the students who believed that four others were listening, fewer than one in three left the room to get help.', 'task', 'This is one side of the comparison. Without the students who believed that they were the only listener, nothing shows that having other listeners made a difference.', 'than a person who believes that no one else knows'),
        ('Students who went for help left the room quickly, most of them within the first minute.', 'off', 'How fast the helpers moved does not compare the two kinds of listener that the prediction is about.'),
        ('Most students who believed they were the only listener went for help, and most who believed four others were listening did not.', OK, 'The prediction compares two groups and says which one acts less. This finding gives both groups, and the difference runs the way the prediction says. Darley and Latan&eacute; reported a gap of this kind.', 'less likely to act than a person who believes that no one else knows'),
        ('Students were about as likely to go for help when they believed four others were listening as when they believed they were the only listener.', 'opp', 'No difference between the two groups is the reverse of what was predicted.', 'less likely to act than a person who believes that no one else knows'),
    ], PARTS, SOC, 'less likely to act than a person who believes that no one else knows', diff='medium')
    lawrence = rq(prose('Jacob Lawrence was twenty-three when he finished <em>The Migration Series</em> in 1941. Its sixty small panels, each with a short caption, tell the story of the African Americans who left the rural South for the cities of the North. Today the panels are divided between two museums, so a visitor to either one usually sees only thirty of them. An art historian claims that this arrangement hides something about how the series was made: Lawrence planned and painted the sixty panels as a single work.'),
                  EXAMPLE("the art historian's claim"), [
        ('Lawrence spent months reading about the migration in a public library before he painted the first panel.', 'off', 'Reading first shows that Lawrence prepared. It does not show whether he then painted sixty separate pictures or one work in sixty parts.'),
        ('Lawrence worked on all sixty panels at once, adding one color to every panel before the next color.', OK, 'A painter who puts each color on all sixty panels before moving to the next color is treating the panels as one work. This is how Lawrence is reported to have painted the series.', 'planned and painted the sixty panels as a single work'),
        ('Lawrence finished and sold several panels before he had decided what the others would show.', 'opp', 'This would count against the claim. Panels finished and sold one by one, with the rest undecided, are separate paintings.', 'planned and painted the sixty panels as a single work'),
        ('Each panel has a caption of a sentence or two, and many of the captions were reworded in 1993.', 'noans', 'The text already mentions the captions. A fact about their wording says nothing about how the panels were painted.', 'each with a short caption'),
    ], EX, ART, 'planned and painted the sixty panels as a single work', diff='medium')
    return ''.join([
        sec(1, 'Claims with More Than One Part'),
        card(label('Concept')
             + p('Many claims have two or three parts, and the evidence has to fit each one. Before you read the choices, name the parts.')
             + kinds
             + label('Worked Example') + rlesson(pitcher, 'Parts, worked example')
             + walk(small('<strong>Find the claim.</strong> It follows <em>According to the team</em>: the plant and the shrew each gain from the other.')
                    + small('<strong>Name the parts.</strong> Part one: the shrew gets food from the plant. Part two: the plant gets nitrogen from the shrew\'s droppings.')
                    + small('<strong>Test each choice.</strong> Choice B shows part one and stops. Choice C shows neither part. Choice D goes against part two. Choice A has both parts in one finding.'))),
        sec(2, 'Comparisons Need Both Sides'),
        card(label('Concept')
             + p('Words such as <em>more</em>, <em>less</em>, <em>faster</em> and <em>than</em> mean that the claim compares two groups. A finding about one group cannot show a difference between two, however striking its number is.')
             + hbox(p('<strong>Ask "compared with what?"</strong> If a choice gives a number for one group only, the comparison is missing.', 'margin:0;'))
             + label('Try It') + rlesson(bystander, 'Parts, Try It 1'), green=True),
        sec(3, 'Examples That Illustrate'),
        card(label('Concept')
             + p('Some texts make a general statement about an artist, a writer or a period, and the question asks which statement would illustrate it. Treat the general statement as the claim. The answer has to show the very thing the claim says. A true fact about the same person is not enough.')
             + label('Try It') + rlesson(lawrence, 'Parts, Try It 2')),
    ])


# ====================================================================== QUOTATIONS
def tab_quotes():
    sara = rq(prose('<em>A Little Princess</em> is a 1905 novel by Frances Hodgson Burnett. Sara Crewe is the richest pupil at a London boarding school until her father dies and leaves her with nothing. The headmistress then puts her to work as a servant. In the novel, Burnett shows that Sara refuses to let the loss of her fortune change who she is.'),
              ILLUS('<em>A Little Princess</em>'), [
        (qt('burnett', 'She was a slim, supple creature, rather tall for her age, and had an intense, attractive little face.'), 'off', 'This describes how Sara looks. It says nothing about what she lost or how she takes the loss.'),
        (qt('burnett', 'She could be sent on errands at any time and in all weathers.'), 'task', 'This shows the hard life Sara has after the loss. It does not show her refusing to be changed by it.', 'refuses to let the loss of her fortune change who she is'),
        (qt('burnett', 'Perhaps, really, Emily can read and talk and walk, but she will only do it when people are out of the room.'), 'off', 'Here Sara imagines that her doll, Emily, has a secret life. The line shows her imagination, not her answer to losing her fortune.'),
        (qt('burnett', 'If I am a princess in rags and tatters, I can be a princess inside.'), OK, '<em>Rags and tatters</em> is what Sara has now. <em>A princess inside</em> is what she says she will go on being. The loss has changed her clothes and not her sense of who she is.', 'refuses to let the loss of her fortune change who she is'),
    ], QUO, FIC, 'refuses to let the loss of her fortune change who she is', diff='easy')
    pip = rq(prose('<em>Great Expectations</em> is an 1861 novel by Charles Dickens. Its narrator, Pip, is raised by his sister and her husband, Joe, a village blacksmith. After Pip begins to visit the house of a wealthy woman, Miss Havisham, his own home looks different to him. In the novel, Pip admits that he has become ashamed of his home, and he also recognizes that this feeling may be ungrateful.'),
             ILLUS('<em>Great Expectations</em>'), [
        (qt('dickens', 'It is a most miserable thing to feel ashamed of home. There may be black ingratitude in the thing, and the punishment may be retributive and well deserved; but that it is a miserable thing, I can testify.'), OK, 'Both parts are here. <em>Ashamed of home</em> is the feeling, and <em>there may be black ingratitude in the thing</em> is Pip judging that feeling as ungrateful.', ['he has become ashamed of his home', 'he also recognizes that this feeling may be ungrateful']),
        (qt('dickens', 'Home had never been a very pleasant place to me, because of my sister\'s temper. But, Joe had sanctified it, and I had believed in it.'), 'off', 'This tells what home used to be for Pip: unpleasant because of his sister, and made good by Joe. It shows neither shame nor a judgment of that shame.'),
        (qt('dickens', 'Now it was all coarse and common, and I would not have had Miss Havisham and Estella see it on any account.'), 'task', 'This shows the shame: Pip would not want his home to be seen. It leaves out the second part, in which he calls the feeling ungrateful.', 'he also recognizes that this feeling may be ungrateful'),
        (qt('dickens', 'I had believed in the forge as the glowing road to manhood and independence.'), 'opp', 'This is the pride Pip once took in the forge, where Joe works. It is the reverse of shame.', 'he has become ashamed of his home'),
    ], QUO, FIC, ['he has become ashamed of his home', 'he also recognizes that this feeling may be ungrateful'], diff='medium')
    invictus = rq(prose('"Invictus" is an 1888 poem by William Ernest Henley. Its speaker looks back on a hard life and ahead to what may come. In the poem, the speaker says both that events outside his control have hurt him and that they have not made him give in.'),
                  ILLUS('"Invictus"'), [
        (qt('henley', 'I am the master of my fate: / I am the captain of my soul.'), 'task', 'The speaker claims control of his own life here, which fits the idea of not giving in. Nothing in these lines says that he has been hurt.', 'events outside his control have hurt him'),
        (qt('henley', 'Under the bludgeonings of chance / My head is bloody, but unbowed.'), OK, 'In plain words: chance has beaten me, and my head is bleeding, but I have not lowered it. <em>Bloody</em> is the hurt, <em>chance</em> is what he could not control, and <em>unbowed</em> is not giving in.', ['events outside his control have hurt him', 'they have not made him give in']),
        (qt('henley', 'Beyond this place of wrath and tears / Looms but the Horror of the shade,'), 'off', 'These lines describe what the speaker sees ahead of him. They do not say how he has met what already happened.'),
        (qt('henley', 'I thank whatever gods may be / For my unconquerable soul.'), 'task', '<em>Unconquerable</em> fits the second part of the claim. The lines do not mention being hurt.', 'events outside his control have hurt him'),
    ], QPOEM, POE, ['events outside his control have hurt him', 'they have not made him give in'], diff='medium')
    return ''.join([
        sec(1, 'The Claim Comes with the Question'),
        card(label('Concept')
             + p('A quotation question gives you a few sentences about a story or a poem. One of them is a claim about a character, a speaker or the writer: what someone feels, wants, believes or does. Each choice is a quotation from the work. The answer is the quotation in which you can see the claim happening.')
             + tells([('Find the claim', 'It usually follows the words <em>In the novel</em>, <em>In the story</em> or <em>In the poem</em>. The sentences before it are background.'),
                      ('Say what the quotation has to show', 'A feeling? A decision? A contrast? Put it in your own words before you read the choices.'),
                      ('Read each quotation for what it shows', 'A quotation that only mentions the character, or the same subject, does not illustrate the claim.')])
             + label('Worked Example') + rlesson(sara, 'Quotations, worked example')
             + walk(small('<strong>Find the claim.</strong> It follows <em>In the novel</em>: Sara refuses to let the loss of her fortune change who she is.')
                    + small('<strong>Say what the quotation has to show.</strong> Sara, after the loss, holding on to her sense of herself.')
                    + small('<strong>Test each choice.</strong> Choice A is about her looks. Choice B shows the loss and not her answer to it. Choice C is about her doll. In choice D she names the loss (<em>rags and tatters</em>) and refuses the change (<em>a princess inside</em>).'))),
        sec(2, 'Two-Part Claims'),
        card(label('Concept')
             + p('Claims about stories and poems often have two parts joined by <em>and</em>, <em>but</em> or <em>even though</em>: a character feels one thing and knows another, or loses something and keeps something. The quotation has to show both parts. A choice that shows one of them is the most tempting choice on the page, so check it against the other part.')
             + label('Try It') + rlesson(pip, 'Quotations, Try It 1'), green=True),
        sec(3, 'Quotations from Poems'),
        card(label('Concept')
             + p('When a choice quotes a poem, a slash ( / ) marks the end of each line. Read each choice as a sentence, as you did with poems in Reading 3, and put it into plain words before you compare it with the claim. Older poems use words you may not know. You can often work around one: in the question below, a <em>bludgeon</em> is a heavy club, and <em>unbowed</em> means not bent down.')
             + label('Try It') + rlesson(invictus, 'Quotations, Try It 2')),
    ])


# ====================================================================== SKILL PRACTICE
SORT = ['Supports', 'Weakens', 'Neither']
CLAIMS = {
    'trees': 'The trees have made Mill Street cooler in summer.',
    'honey': 'Bread made with honey stays moist longer than bread made without it.',
    'herons': 'The new footpath is why fewer herons roost at the pond.',
    'start': 'With the later start, fewer students will arrive late.',
    'soil': 'The soil explains why the east field yields more corn.',
    'museum': 'The late hours drew people who had not visited the museum before.',
}


def claim_item(sid, text, options, key, why, notes):
    return pick(sid, '<span class="pv">%s</span>Which choice states the claim to test?' % text, options, key, why, 'State the claim', STATE, notes, scored=True,
                qtext=text + ' Which choice states the claim to test?')


def sort_item(sid, claim, finding, key, why, notes):
    line = '<span class="pv"><strong>Claim:</strong> %s<br><strong>Finding:</strong> %s</span>What does the finding do to the claim?' % (claim, finding)
    return pick(sid, line, SORT, key, why, 'Sort the finding', WEAK if key == 'Weakens' else SUP, notes, scored=True,
                qtext='Claim: %s Finding: %s What does the finding do to the claim?' % (claim, finding))


def missing(sid, finding, segs, ans, why, miss):
    return tapline(sid, segs, ans, why, miss, 'Find the missing part', PARTS, 'task',
                   lead='<strong>Finding:</strong> %s <br>Tap the part of the claim that this finding leaves out.' % finding, scored=True, unit='part')


def every_part(sid, claim, options, key, why, notes):
    return pick(sid, '<span class="pv"><strong>Claim:</strong> %s</span>Which finding fits every part of the claim?' % claim, options, key, why, 'Match every part', PARTS, notes, scored=True,
                qtext='Claim: %s Which finding fits every part of the claim?' % claim)


def quoted(sid, src, credit, lines, options, key, why, skill, notes):
    """One quotation and three claims. `lines` is one sentence of prose, or the lines of a poem."""
    assert src in LIT, src
    SNIPPETS.append((src, plain(' '.join(lines))))
    words = '<br>'.join(lines) if len(lines) > 1 else '"%s"' % lines[0]
    line = '<span class="yw">%s</span><span class="pv">%s</span>Which claim does this quotation illustrate?' % (credit, words)
    return pick(sid, line, options, key, why, 'Say what it shows', skill, notes, scored=True,
                qtext='%s %s Which claim does this quotation illustrate?' % (credit, ' / '.join(lines)))


def tab_skill():
    A = ''.join([
        claim_item('skA1', 'A city planted shade trees along Mill Street five years ago. A planner now argues that the trees have lowered summer temperatures on the street. She points out that the street was once among the hottest in the city.',
                   [CLAIMS['trees'], 'Mill Street used to be among the hottest streets in the city.', 'Planting trees lowers the temperature of every street in a city.'], CLAIMS['trees'],
                   'The claim follows <em>argues that</em>: the trees have lowered summer temperatures on this street.',
                   {'Mill Street used to be among the hottest streets in the city.': ('narrow', 'The text says so, but this is background. The claim is what the planner argues the trees have done.'),
                    'Planting trees lowers the temperature of every street in a city.': ('broad', 'The planner argues about one street. This stretches her claim to every street.')}),
        claim_item('skA2', 'Some bakers add a spoonful of honey to bread dough. A food scientist hypothesizes that the honey keeps the bread from drying out, because honey holds on to water. Her bakery now sells both kinds of loaf.',
                   ['Honey makes bread taste sweeter than sugar does.', CLAIMS['honey'], 'A bakery sells bread made with honey and bread made without it.'], CLAIMS['honey'],
                   'The claim follows <em>hypothesizes that</em>: honey keeps the bread from drying out. Stated as a comparison, bread with honey stays moist longer.',
                   {'Honey makes bread taste sweeter than sugar does.': ('notin', 'The text says nothing about taste or about sugar.'),
                    'A bakery sells bread made with honey and bread made without it.': ('narrow', 'The text says so, but it is a detail about the bakery. It is not what the scientist hypothesizes.')}),
        claim_item('skA3', 'Night herons roost in the pines beside Carver Pond, and their numbers have fallen for three years. A biologist proposes that the cause is a new footpath that passes under the trees. Walkers use the path from early morning until dusk.',
                   ['The number of herons at the pond has fallen for three years.', 'Footpaths drive away all the birds that nest near them.', CLAIMS['herons']], CLAIMS['herons'],
                   'The claim follows <em>proposes that</em>: the footpath is the cause of the drop in herons.',
                   {'The number of herons at the pond has fallen for three years.': ('narrow', 'This is the fact that needs explaining. The claim is the explanation the biologist proposes for it.'),
                    'Footpaths drive away all the birds that nest near them.': ('strong', 'The biologist proposes a cause for one drop at one pond. <em>All the birds</em> goes much further.')}),
        claim_item('skA4', 'A school moved its first class from 7:30 to 8:30 in the morning. The principal predicted that students would be late less often. Teachers were asked to keep the same attendance records as before.',
                   [CLAIMS['start'], 'With the later start, students will earn higher grades.', 'Teachers kept attendance records before and after the change.'], CLAIMS['start'],
                   'The claim follows <em>predicted that</em>: students would be late less often.',
                   {'With the later start, students will earn higher grades.': ('notin', 'The principal\'s prediction is about arriving late. The text does not mention grades.'),
                    'Teachers kept attendance records before and after the change.': ('narrow', 'The records are how the prediction can be checked. They are not the prediction.')}),
        claim_item('skA5', 'Two fields on a farm get the same seed and the same rain, but the east field yields more corn. The farmer suspects that the difference comes from the soil, which is darker and looser in the east field. He plans to have both soils tested.',
                   ['The east field gets more rain than the west field does.', CLAIMS['soil'], 'Dark, loose soil always produces more corn than other soil.'], CLAIMS['soil'],
                   'The claim follows <em>suspects that</em>: the difference in yield comes from the soil.',
                   {'The east field gets more rain than the west field does.': ('opp', 'The text says the two fields get the same rain.'),
                    'Dark, loose soil always produces more corn than other soil.': ('strong', 'The farmer suspects a cause for a difference between two fields. <em>Always</em> turns that into a rule for every field.')}),
        claim_item('skA6', 'A museum stayed open until nine on Friday nights last year. The director claims that the late hours brought in visitors who had never come before, not just regular visitors at a new time. Ticket records show who had visited in earlier years.',
                   ['Friday nights became the busiest time of the week at the museum.', 'The late hours raised the number of tickets the museum sold on Fridays.', CLAIMS['museum']], CLAIMS['museum'],
                   'The claim follows <em>claims that</em>, and it is about who came: people who had never visited before.',
                   {'Friday nights became the busiest time of the week at the museum.': ('notin', 'The text does not compare Friday nights with other times of the week.'),
                    'The late hours raised the number of tickets the museum sold on Fridays.': ('half', 'More tickets could come from regular visitors. The director\'s claim is about new visitors.')}),
    ])
    B = ''.join([
        sort_item('skB1', CLAIMS['trees'], 'Over the same five years, summer temperatures rose on nearby streets with no trees and fell on Mill Street.', 'Supports',
                  'Streets without trees got warmer while the street with trees got cooler. That difference is what the claim predicts.',
                  {'Weakens': ('opp', 'Check the direction. Mill Street cooled while streets without trees warmed, which is what the claim predicts.'),
                   'Neither': 'The finding compares the street that has trees with streets that have none, and the two changed in different directions. That bears on the claim.'}),
        sort_item('skB2', CLAIMS['honey'], 'After three days, loaves made with honey had lost as much water as loaves made without it.', 'Weakens',
                  'If honey kept bread moist, the honey loaves should have lost less water. They lost the same amount.',
                  {'Supports': ('opp', 'Check the direction. The claim predicts that honey loaves lose less water, and here they lost as much.'),
                   'Neither': 'The finding measures the very thing the claim is about, water lost over time, for both kinds of loaf.'}),
        sort_item('skB3', CLAIMS['herons'], 'The herons at the pond eat mostly small fish and frogs.', 'Neither',
                  'What the herons eat would be the same with or without the footpath. It does not make the claim more likely or less likely.',
                  {'Supports': ('off', 'The finding is about the herons, but their diet says nothing about whether the path drove them away.'),
                   'Weakens': ('off', 'The finding is about the herons, but their diet offers no reason to doubt that the path is the cause.')}),
        sort_item('skB4', CLAIMS['start'], 'In the month after the change, about as many students arrived late as in the month before it.', 'Weakens',
                  'The claim predicts fewer late arrivals. No change after the later start counts against it.',
                  {'Supports': ('opp', 'Check the direction. The claim predicts a drop in late arrivals, and the number stayed about the same.'),
                   'Neither': 'The finding compares late arrivals before and after the change, which is what the claim is about.'}),
        sort_item('skB5', CLAIMS['soil'], 'Soil from the east field was moved to a plot in the west field, and corn on that plot yielded as much as corn in the east field.', 'Supports',
                  'When the soil moved, the high yield moved with it. That is what we would expect if the soil is the cause.',
                  {'Weakens': ('opp', 'Check the direction. East-field soil gave east-field yields even in the west field, which points to the soil.'),
                   'Neither': 'The finding tests the soil directly: same place, different soil, and a different yield.'}),
        sort_item('skB6', CLAIMS['museum'], 'The room that visitors spend the most time in is the hall of fossils.', 'Neither',
                  'Where visitors spend their time says nothing about whether the Friday night visitors were new to the museum.',
                  {'Supports': ('off', 'The finding is about visitors, but it does not tell you whether any of them were new.'),
                   'Weakens': ('off', 'The finding is about visitors, but it gives no reason to doubt that the late hours brought new ones.')}),
    ])
    C = ''.join([
        missing('skC1', 'Forty kinds of bees were counted in city gardens.', ['City gardens', 'attract more kinds of bees', 'than nearby farms do.'], 2,
                'The claim compares gardens with farms. The finding gives a count for gardens only, so it cannot show that gardens have more.',
                {0: 'The finding is about city gardens, so this part is covered.', 1: 'The finding counts kinds of bees, so this part is covered. What it lacks is something to compare the count with.'}),
        missing('skC2', 'Right after a lecture, students who took notes by hand answered more questions about it than students who typed their notes.',
                ['A week after a lecture,', 'students who took notes by hand', 'remember more of it than students who typed.'], 0,
                'The finding tests memory right after the lecture. The claim is about memory a week later.',
                {1: 'The finding is about students who took notes by hand, so this part is covered.', 2: 'The finding compares the two groups and says which did better, so this part is covered.'}),
        missing('skC3', 'Tomato plants grown beside basil produced more fruit than tomato plants grown alone.',
                ['Tomato plants grown beside basil', 'are eaten less by insects', 'and produce more fruit.'], 1,
                'The finding is about fruit. It says nothing about insects, which is one of the two things the claim promises.',
                {0: 'The finding is about tomato plants grown beside basil, so this part is covered.', 2: 'The finding reports more fruit, so this part is covered.'}),
        every_part('skC4', 'Bees visit blue flowers more often than they visit white flowers.',
                   ['In one hour, bees made 90 visits to a bed of blue flowers.',
                    'In one hour, bees made 90 visits to blue flowers and 35 visits to white flowers in the same bed.',
                    'The blue flowers in the bed opened earlier in the morning than the white flowers beside them did.'],
                   'In one hour, bees made 90 visits to blue flowers and 35 visits to white flowers in the same bed.',
                   'The claim compares two colors. This finding counts visits to both, and blue has more.',
                   {'In one hour, bees made 90 visits to a bed of blue flowers.': ('task', 'Ninety visits to blue flowers is one side of the comparison. Compared with what?'),
                    'The blue flowers in the bed opened earlier in the morning than the white flowers beside them did.': ('off', 'This compares the two colors, but on when they open. The claim is about how often bees visit.')}),
        every_part('skC5', 'After the town lowered the speed limit on Bridge Road, there were fewer crashes there.',
                   ['Bridge Road had 14 crashes in the year before the change and 6 in the year after it.',
                    'Bridge Road had 6 crashes in the year after the speed limit was lowered.',
                    'In the year after the change, drivers on Bridge Road received more speeding tickets.'],
                   'Bridge Road had 14 crashes in the year before the change and 6 in the year after it.',
                   '<em>Fewer</em> compares after with before. This finding gives both numbers, and the later one is smaller.',
                   {'Bridge Road had 6 crashes in the year after the speed limit was lowered.': ('task', 'Six crashes after the change is half of the comparison. Fewer than how many?'),
                    'In the year after the change, drivers on Bridge Road received more speeding tickets.': ('off', 'Tickets are about the same road and the same change, but the claim is about crashes.')}),
        every_part('skC6', 'A young sparrow can learn its song only in its first few months.',
                   ['Young sparrows that heard adult song in their first few months sang it well once they were fully grown.',
                    'Adult sparrows sing most often at dawn during the spring.',
                    'Sparrows that heard adult song early learned it. Sparrows that first heard it at one year old did not.'],
                   'Sparrows that heard adult song early learned it. Sparrows that first heard it at one year old did not.',
                   'The word <em>only</em> makes this two claims: an early start works, and a later start is too late. This finding shows both.',
                   {'Young sparrows that heard adult song in their first few months sang it well once they were fully grown.': ('task', 'This shows that early learning works. It does not show that later learning fails, which is what <em>only</em> claims.'),
                    'Adult sparrows sing most often at dawn during the spring.': ('off', 'This is about when adults sing. The claim is about when the young can learn.')}),
    ])
    D = ''.join([
        quoted('skD1', 'bronte', 'Charlotte Bront&euml;, <em>Jane Eyre</em> (1847). Jane is speaking to Mr. Rochester.',
               ['I am no bird; and no net ensnares me; I am a free human being with an independent will, which I now exert to leave you.'],
               ['Jane wishes that she could be as free as a bird.', 'Jane insists that she can decide for herself what to do.', 'Jane feels that she has been caught and cannot get away.'],
               'Jane insists that she can decide for herself what to do.',
               'In plain words: I am not a trapped bird. I am a free person with a will of my own, and I am using it. That is a claim to decide for herself.', QUO,
               {'Jane wishes that she could be as free as a bird.': ('words', 'The word <em>bird</em> is in the line, but Jane says she is <em>no bird</em>. She does not wish for freedom. She says she has it.'),
                'Jane feels that she has been caught and cannot get away.': ('opp', 'She says the reverse: <em>no net ensnares me</em>.')}),
        quoted('skD2', 'carol', 'Charles Dickens, <em>A Christmas Carol</em> (1843). The narrator is describing Scrooge.',
               ['Hard and sharp as flint, from which no steel had ever struck out generous fire; secret, and self-contained, and solitary as an oyster.'],
               ['Scrooge is ungenerous and keeps to himself.', 'Scrooge earns his living by working with flint and steel.', 'Scrooge is generous in secret, when no one is watching.'],
               'Scrooge is ungenerous and keeps to himself.',
               'Two halves, two traits. No one has ever struck <em>generous fire</em> from him, and he is <em>solitary as an oyster</em>, shut up in his shell.', QUO,
               {'Scrooge earns his living by working with flint and steel.': ('words', 'Flint and steel are a comparison. Scrooge is being likened to a hard stone that gives off no spark.'),
                'Scrooge is generous in secret, when no one is watching.': ('opp', 'The words <em>generous</em> and <em>secret</em> are both there, but the line says that no generosity has ever come out of him.')}),
        quoted('skD3', 'london', 'Jack London, <em>The Call of the Wild</em> (1903). Buck, a dog, has just lost a fight with a man who carries a club.',
               ['He was beaten (he knew that); but he was not broken. He saw, once for all, that he stood no chance against a man with a club.'],
               ['Buck decides that he will never again obey any human being.', 'Buck believes that he would have won if the fight had been fair.', 'Buck knows he has lost, but his spirit is not crushed.'],
               'Buck knows he has lost, but his spirit is not crushed.',
               '<em>Beaten</em> is the loss, and Buck knows it. <em>Not broken</em> is what he keeps.', QUO,
               {'Buck decides that he will never again obey any human being.': ('notin', 'The lines say what Buck learned, that he stands no chance against the club. They do not say what he decides to do.'),
                'Buck believes that he would have won if the fight had been fair.': ('opp', 'He sees that he <em>stood no chance</em>. Nothing here suggests that he thinks he could have won.')}),
        quoted('skD4', 'kipling', 'Rudyard Kipling, "If{--}" (1910). The speaker is giving advice to a young person.',
               ['If you can keep your head when all about you', 'Are losing theirs and blaming it on you;'],
               ['A person should stay calm when others panic and hold that person responsible.', 'A person should accept the blame when others have lost something.', 'A person should keep away from people who lose their tempers.'],
               'A person should stay calm when others panic and hold that person responsible.',
               'To <em>keep your head</em> is to stay calm. The people <em>all about you</em> are losing theirs, and they blame you for it.', QPOEM,
               {'A person should accept the blame when others have lost something.': ('words', 'The words <em>losing</em> and <em>blaming</em> are in the lines, but what the others are losing is their heads, and nothing says to accept the blame.'),
                'A person should keep away from people who lose their tempers.': ('notin', 'The lines are about staying calm among such people. They do not say to avoid them.')}),
        quoted('skD5', 'longfellow', 'Henry Wadsworth Longfellow, "A Psalm of Life" (1838).',
               ['Lives of great men all remind us', 'We can make our lives sublime,', 'And, departing, leave behind us', 'Footprints on the sands of time;'],
               ['Great people are soon forgotten, like footprints in the sand.', 'Great lives show that ours can leave a mark too.', 'Only the lives of great people are worth remembering.'],
               'Great lives show that ours can leave a mark too.',
               'In plain words: the lives of great people remind us that we can make our own lives count and leave something behind when we go.', QPOEM,
               {'Great people are soon forgotten, like footprints in the sand.': ('opp', 'The footprints here are what a person leaves behind. The lines are about being remembered, and they do not say the footprints wash away.'),
                'Only the lives of great people are worth remembering.': ('strong', 'The lines say that <em>we</em> can make our lives sublime too. <em>Only</em> shuts out the very people the poem is speaking to.')}),
        quoted('skD6', 'stevenson', 'Robert Louis Stevenson, "Happy Thought" (1885). These two lines are the whole poem.',
               ['The world is so full of a number of things,', "I'm sure we should all be as happy as kings."],
               ['Kings are happier than other people because they own more things.', 'The world is too crowded with things for anyone to be happy.', 'There is so much in the world that everyone has reason to be happy.'],
               'There is so much in the world that everyone has reason to be happy.',
               'The first line gives the reason, a world full of things, and the second gives the result: we should all be happy.', QPOEM,
               {'Kings are happier than other people because they own more things.': ('words', '<em>Kings</em> and <em>things</em> are both in the poem, but kings are only the measure of happiness. The poem says that <em>we</em> should all be that happy.'),
                'The world is too crowded with things for anyone to be happy.': ('opp', 'The fullness of the world is the speaker\'s reason for happiness, not a complaint.')}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the method. Each item gives you feedback right away. There is no time limit here. Building comfort with stating a claim and testing a finding against it is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'State the Claim', 'Each short text holds one claim. Look for the word that introduces it, such as <em>argues</em>, <em>predicted</em> or <em>suspects</em>, then choose the sentence that states the claim.', A, 0),
        setbox('B', 'Supports, Weakens or Neither', 'These are the six claims from Set A, each with one finding. Decide what the finding does to the claim.', B, 1),
        setbox('C', 'Match Every Part', 'In the first three items, the finding leaves out one part of the claim: tap that part. In the last three, choose the finding that fits every part.', C, 2),
        setbox('D', 'Say What the Quotation Shows', 'Each item quotes a story or a poem. Put the quotation into plain words, then choose the claim it illustrates.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        # 1
        rq(prose('Archerfish hunt by spitting jets of water at insects above the surface. In 2016, a team led by the zoologist Cait Newport used that habit to ask whether a fish can tell one human face from another. On a screen above the tank, the researchers showed a fish two photographs of faces and gave it food when it spat at one of them. The team hypothesized that the fish was learning to recognize that particular face, not just reacting to whichever picture looked brighter.'),
           SUPPORT("the team's hypothesis"), [
            ('Shown the trained face beside new faces of the same brightness, the fish still spat mostly at the trained face.', OK, 'If the fish knows the face, it should pick that face out again when the face next to it changes, and brightness cannot be what guides it when the pictures are equally bright. The team reported that the fish did so in most trials.', 'the fish was learning to recognize that particular face'),
            ('The fish needed many more training sessions to learn the first face than pigeons usually need to learn a similar task.', 'off', 'How long the training took does not show what the fish learned. Slow learning fits recognizing a face, and it fits reacting to brightness.'),
            ('When two unfamiliar faces were shown together, the fish spat mostly at whichever photograph was the brighter one.', 'opp', 'This would point to the explanation that the team set aside: a fish reacting to brightness, not to a face.', 'not just reacting to whichever picture looked brighter'),
            ('The fish spat at the screen more often in the last few minutes of a session than they did in the first few minutes.', 'off', 'More spitting at the end of a session is about how active the fish were. It does not show which picture they chose or why.'),
           ], SUP, SCI, 'the fish was learning to recognize that particular face', diff='easy'),
        # 2
        rq(prose('"A Scandal in Bohemia" is an 1891 short story by Arthur Conan Doyle. Its narrator, Dr. Watson, is amazed at how much the detective Sherlock Holmes can tell about him at a glance. In the story, Holmes tells Watson that the difference between them lies not in how well each can see but in how closely each pays attention to what is in front of him.'),
           ILLUS('"A Scandal in Bohemia"'), [
            (qt('doyle', 'It is a capital mistake to theorize before one has data. Insensibly one begins to twist facts to suit theories, instead of theories to suit facts.'), 'off', 'Holmes is talking about method here: get the facts before you form a theory. He does not compare himself with Watson, and he says nothing about seeing or paying attention.'),
            (qt('doyle', 'And yet I believe that my eyes are as good as yours.'), 'task', 'This is Watson speaking, and it covers only the first half: his eyes are as good. The claim is about what Holmes tells him, which is where the difference really lies.', 'in how closely each pays attention to what is in front of him'),
            (qt('doyle', 'You see, but you do not observe. The distinction is clear.'), OK, '<em>You see</em> grants that Watson\'s eyes work. <em>You do not observe</em> names what is missing: close attention. <em>The distinction</em> is the difference between the two.', 'not in how well each can see but in how closely each pays attention'),
            (qt('doyle', 'Obviously they have been caused by someone who has very carelessly scraped round the edges of the sole in order to remove crusted mud from it.'), 'off', 'Here Holmes explains one thing he has noticed, some cuts in the leather of a shoe. The line shows him observing. It does not say how he and Watson differ.'),
           ], QUO, FIC, 'not in how well each can see but in how closely each pays attention', diff='medium'),
        # 3
        rq(prose('A long-standing prediction in economics holds that when a government raises the minimum wage, employers respond by hiring fewer workers. In April 1992, New Jersey raised its minimum wage from $4.25 to $5.05 an hour, while the minimum wage in neighboring Pennsylvania stayed at $4.25. The economists David Card and Alan Krueger saw a chance to test the prediction. They surveyed 410 fast-food restaurants in the two states, once before the increase and once after it.'),
           WEAKEN('the prediction'), [
            ('After the increase, the New Jersey restaurants employed fewer workers than before, and the Pennsylvania restaurants employed about as many.', 'opp', 'This is what the prediction expects: jobs fall where the wage went up and hold steady where it did not. It would support the prediction.', 'employers respond by hiring fewer workers'),
            ('After the increase, the number of workers at the New Jersey restaurants had not fallen compared with the number at the Pennsylvania restaurants.', OK, 'The prediction says that a higher minimum wage means fewer workers. If the New Jersey restaurants kept pace with the Pennsylvania ones, the drop it predicts did not happen. Card and Krueger reported a result of this kind.', 'employers respond by hiring fewer workers'),
            ('Before the increase, most restaurants in both states paid new workers a starting wage close to $4.25 an hour.', 'off', 'Starting wages before the change set the scene. They do not show what happened to hiring after the change.'),
            ('After the increase, a meal cost slightly more at the New Jersey restaurants than it had a year earlier.', 'off', 'Prices are about the same restaurants and the same change, but the prediction is about the number of workers.'),
           ], WEAK, SOC, 'employers respond by hiring fewer workers', diff='medium'),
        # 4
        rq(prose('Many of the bar-tailed godwits that nest in Alaska spend the northern winter in New Zealand, more than 11,000 kilometers away. A trip of that length would usually be made in stages, with stops to rest and feed. A team led by Robert Gill of the U.S. Geological Survey proposed something harder to believe: that in autumn, adult godwits cross the open Pacific in a single flight, without landing to eat or rest.'),
           SUPPORT("the team's proposal"), [
            ('In spring, tagged godwits flying north to Alaska landed on a coast in Asia and stayed there for several weeks.', 'off', 'This is the trip north in spring. The proposal is about the flight south in autumn, so a stop on the way north does not bear on it.'),
            ('Several tagged godwits flying south in autumn came down on Pacific islands and stayed for a few days.', 'opp', 'Stops on islands during the autumn flight are what the proposal says does not happen.', 'without landing to eat or rest'),
            ('Godwits fitted with satellite tags in Alaska in autumn reached New Zealand within two weeks of setting out.', 'task', 'This shows that the birds made the trip, and how long it took. It does not show whether they landed on the way, which is the main point of the proposal.', 'without landing to eat or rest'),
            ('Godwits tagged in Alaska in autumn reached New Zealand in eight days, and their tags recorded no stops.', OK, 'Every part is here: the right season, the whole route, and no landing. The team tracked a bird that made the flight in about eight days.', ['in autumn, adult godwits cross the open Pacific in a single flight', 'without landing to eat or rest']),
           ], PARTS, SCI, ['in autumn, adult godwits cross the open Pacific in a single flight', 'without landing to eat or rest'], diff='medium'),
        # 5
        rq(prose('Lotte Reiniger, a German filmmaker born in 1899, made films out of cut paper. She cut figures from cardboard, joined their limbs with wire so that they could bend, and photographed them one position at a time against a lit background. Histories of animation often begin with the studios that made hand-drawn cartoons. A film historian claims that Reiniger deserves an earlier place in that story, because she completed a full-length animated film before the large studios had made one.'),
           EXAMPLE("the film historian's claim"), [
            ('Reiniger had been fascinated by the art of cutting figures out of paper since she was a young child.', 'off', 'A childhood interest explains where her method came from. It does not show that she made a full-length film or when.'),
            ('Reiniger finished a feature-length animated film in 1926. Disney released its first in 1937.', OK, 'The claim needs a full-length film and an earlier date. This statement gives both: her film in 1926, and the first from a large studio eleven years later. The film was <em>The Adventures of Prince Achmed</em>.', 'she completed a full-length animated film before the large studios had made one'),
            ('In the 1950s, Reiniger made a series of short films based on fairy tales to be shown on television.', 'off', 'These films are short, and the 1950s are long after the large studios had made full-length films.'),
            ('In 1922, Reiniger made short animated films of two fairy tales, <em>Cinderella</em> and <em>The Sleeping Beauty</em>.', 'task', 'The date is early enough, but these are short films. The claim is about a full-length one.', 'a full-length animated film'),
           ], EX, ART, 'she completed a full-length animated film before the large studios had made one', diff='medium'),
        # 6
        rq(prose('"Song of the Open Road" is a poem by Walt Whitman, first published in 1856. Its speaker sets out on foot, glad to leave indoor life behind him. In the poem, the speaker also admits that he does not travel free of his past: the people he has known stay with him.'),
           ILLUS('"Song of the Open Road"'), [
            (qt('whitman', 'Afoot and light-hearted I take to the open road, / Healthy, free, the world before me,'), 'opp', '<em>Light-hearted</em> and <em>free</em> are the reverse of carrying something along. These lines show the gladness, not the admission.', 'he does not travel free of his past'),
            (qt('whitman', 'Henceforth I ask not good-fortune, I myself am good-fortune, / Henceforth I whimper no more, postpone no more, need nothing,'), 'off', 'The speaker says that he needs nothing and will not complain. Nothing here is about people he has known.'),
            (qt('whitman', 'The earth, that is sufficient, / I do not want the constellations any nearer,'), 'off', 'The speaker is content with the earth as it is. The lines do not mention his past or other people.'),
            (qt('whitman', 'Still here I carry my old delicious burdens, / I carry them, men and women, I carry them with me wherever I go,'), OK, 'The <em>burdens</em> are <em>men and women</em>, and he carries them <em>wherever I go</em>. That is the admission that the people he has known stay with him.', 'the people he has known stay with him'),
           ], QPOEM, POE, 'the people he has known stay with him', diff='medium'),
        # 7
        rq(prose('For centuries, historians dated the eruption of Mount Vesuvius that buried the Roman city of Pompeii to August 24 in the year 79. The date comes from copies of a letter by Pliny the Younger, who watched the eruption from across the bay. The copies were made long after his time. Some archaeologists argue that the date was miscopied. They claim that the eruption took place in the autumn, about two months later than the traditional date.'),
           SUPPORT("the archaeologists' claim"), [
            ('A charcoal note on a wall that was being repaired when the city was buried gives a date in mid-October.', OK, 'Someone was alive in Pompeii to write a date in the middle of October, so the city cannot have been buried in August. A note of this kind was found in 2018.', 'the eruption took place in the autumn'),
            ('Wall paintings uncovered in several houses in Pompeii show baskets filled with figs, grapes and pomegranates.', 'off', 'A painting can show fruit at any time of year. It does not tell you the season in which the city was buried.'),
            ('Bodies found in the ash were dressed in light clothing of the kind people wore in the hottest months of the year.', 'opp', 'Light clothing would fit an eruption in August, the traditional date.', 'about two months later than the traditional date'),
            ('Other letters by Pliny describe the eruption as beginning in the early afternoon and lasting into the next day.', 'off', 'This is about the time of day and how long the eruption lasted. The claim is about the time of year.'),
           ], SUP, HIS, 'the eruption took place in the autumn', diff='medium'),
        # 8
        rq(prose('In the 1600s, most people who studied nature believed that maggots formed out of rotting meat itself. They had a reason: leave a piece of meat in the open for a few days, and maggots appear on it. The Italian physician Francesco Redi doubted this account. He noticed that flies gathered on meat before any maggots appeared, and in 1668 he described experiments designed to test the belief that meat alone could produce maggots.'),
           WEAKEN('the belief that Redi tested'), [
            ('Meat that was left in open jars on a table was covered with maggots within a few days.', 'noans', 'The text already reports this, and it is what the believers pointed to. It adds nothing against the belief.', 'leave a piece of meat in the open for a few days, and maggots appear on it'),
            ('Maggots appeared several days sooner on meat kept in a warm room than on meat kept in a cold cellar.', 'off', 'Warmth could speed things up whether maggots come from the meat or from flies. The finding does not choose between the two.'),
            ('Meat in jars covered with fine cloth, which let air in but kept flies out, produced no maggots.', OK, 'If meat alone could make maggots, the covered meat should have made them too. It rotted, and none appeared once flies were kept away. Redi reported this result.', 'meat alone could produce maggots'),
            ('Fish and veal that were left in open jars both produced maggots, though the fish produced them a day sooner.', 'off', 'Flies can reach any meat in an open jar, so maggots there are expected under either account.'),
           ], WEAK, SCI, 'meat alone could produce maggots', diff='easy'),
        # 9
        rq(prose('<em>The Adventures of Tom Sawyer</em> is an 1876 novel by Mark Twain. Ordered to whitewash a long fence, Tom pretends that the job is a rare pleasure, and soon other boys are trading their treasures for a turn with the brush. In the novel, the narrator draws a general lesson from the scene: people want a thing more when it is hard to get.'),
           ILLUS('<em>The Adventures of Tom Sawyer</em>'), [
            (qt('twain', 'There was no lack of material; boys happened along every little while; they came to jeer, but remained to whitewash.'), 'off', 'This reports what happened at the fence: boys came to make fun of Tom and stayed to paint. It is about this one scene, and it states no lesson.'),
            (qt('twain', 'He had discovered a great law of human action, without knowing it{--}namely, that in order to make a man or a boy covet a thing, it is only necessary to make the thing difficult to attain.'), OK, 'To <em>covet</em> a thing is to want it badly, and <em>difficult to attain</em> means hard to get. The sentence states the lesson as a <em>law of human action</em>, which makes it general.', 'people want a thing more when it is hard to get'),
            (qt('twain', 'If he hadn\'t run out of whitewash he would have bankrupted every boy in the village.'), 'task', 'This shows how badly the boys wanted a turn. It does not give the reason, which is the second half of the lesson.', 'when it is hard to get'),
            (qt('twain', 'And when the middle of the afternoon came, from being a poor poverty-stricken boy in the morning, Tom was literally rolling in wealth.'), 'off', 'This tells what Tom gained by the afternoon. It reports a result of the scene and states no lesson about people.'),
           ], QUO, FIC, 'people want a thing more when it is hard to get', diff='easy'),
        # 10
        rq(prose('Speakers of English usually lay out time from left to right: asked to put photographs of a person at different ages in order, they place the youngest on the left. Speakers of Kuuk Thaayorre, a language of the Aboriginal community of Pormpuraaw in Australia, do not use words like <em>left</em> and <em>right</em> to say where things are. They describe positions with compass directions instead. The researchers Lera Boroditsky and Alice Gaby hypothesized that these speakers would lay out time by the compass too, from east to west, whichever way they happened to be facing.'),
           SUPPORT("Boroditsky and Gaby's hypothesis"), [
            ('Facing south, Kuuk Thaayorre speakers put the earliest photograph on their left; facing north, on their right.', OK, 'When you face south, east is on your left. When you face north, east is on your right. A speaker who starts in the east every time will start on the left in one case and on the right in the other, which is what the researchers reported.', 'from east to west, whichever way they happened to be facing'),
            ('Kuuk Thaayorre speakers placed the earliest photograph on their left whether they were facing south or facing north.', 'opp', 'Starting on the left both times is time laid out by the body, the way English speakers do it. It is the reverse of what the hypothesis predicts.', 'whichever way they happened to be facing'),
            ('English speakers placed the earliest photograph on their left whether they were facing south or facing north.', 'task', 'This is the other group. The hypothesis is about what Kuuk Thaayorre speakers do, and this finding does not include them.', 'these speakers would lay out time by the compass too'),
            ('Kuuk Thaayorre speakers pointed to the north, south, east and west more accurately than English speakers did.', 'off', 'Knowing where the directions are is about space. The hypothesis is about how these speakers lay out time.'),
           ], PARTS, SOC, 'from east to west, whichever way they happened to be facing', diff='hard'),
        # 11
        rq(prose('In 1974, the psychologists Elizabeth Loftus and John Palmer showed students short films of car accidents and then asked them questions about what they had seen. One question came in several versions. Some students were asked how fast the cars were going when they <em>hit</em> each other. Others were asked how fast the cars were going when they <em>smashed into</em> each other. Loftus and Palmer hypothesized that the wording of a question can change what a witness reports having seen.'),
           SUPPORT("Loftus and Palmer's hypothesis"), [
            ('Students who had a driver\'s license gave more accurate estimates of speed than students who did not.', 'off', 'This compares drivers with other students. It says nothing about the wording of the question.'),
            ('Students gave higher estimates of speed for the films in which the cars were in fact moving faster.', 'off', 'This shows that the estimates followed the films. It does not show that the wording changed them.'),
            ('Students asked the question with <em>smashed into</em> gave the same estimates of speed as students asked the question with <em>hit</em>.', 'opp', 'If the wording mattered, the two groups should differ. The same estimates from both would count against the hypothesis.', 'the wording of a question can change what a witness reports'),
            ('Students asked the question with <em>smashed into</em> gave higher estimates of speed than students asked the question with <em>hit</em>.', OK, 'Both groups saw the same films. Only the verb in the question differed, and the reports differed with it. Loftus and Palmer reported this result.', 'the wording of a question can change what a witness reports'),
           ], SUP, SOC, 'the wording of a question can change what a witness reports', diff='easy'),
        # 12
        rq(prose('"The Darkling Thrush" is a poem by Thomas Hardy, dated December 1900. On a cold evening at the end of the year, the speaker hears an old thrush begin to sing. In the poem, the speaker says that he can find nothing in the scene around him that would explain a song so joyful.'),
           ILLUS('"The Darkling Thrush"'), [
            (qt('hardy', 'Had chosen thus to fling his soul / Upon the growing gloom.'), 'task', 'In plain words: the thrush had chosen to sing with his whole heart into the gathering dark. These lines give the song. They do not say that the speaker can find no reason for it.', 'he can find nothing in the scene around him that would explain'),
            (qt('hardy', 'An aged thrush, frail, gaunt, and small, / In blast-beruffled plume,'), 'off', 'These lines describe the bird: old, thin, its feathers ruffled by the wind. They say nothing about its song or the reason for it.'),
            (qt('hardy', 'So little cause for carollings / Of such ecstatic sound / Was written on terrestrial things / Afar or nigh around,'), OK, 'In plain words: so little reason for singing so joyfully was written on the things of the earth, far or near. <em>So little cause</em> is the speaker finding nothing that would explain the song.', 'he can find nothing in the scene around him that would explain a song so joyful'),
            (qt('hardy', 'The ancient pulse of germ and birth / Was shrunken hard and dry, / And every spirit upon earth / Seemed fervourless as I.'), 'task', 'These lines give the lifeless scene, before the bird sings. The song, and the speaker\'s search for its cause, are not in them.', 'a song so joyful'),
           ], QPOEM, POE, 'he can find nothing in the scene around him that would explain a song so joyful', diff='hard'),
        # 13
        rq(prose('In the 1880s, women who wrote for American newspapers were often limited to stories about fashion and society. Nellie Bly, who joined the <em>New York World</em> in 1887, wanted other work. A historian of journalism claims that Bly made her name with a new kind of reporting: she hid who she was in order to see for herself conditions that the people in charge kept out of public view.'),
           EXAMPLE("the historian's claim"), [
            ('Bly got her first newspaper job after she wrote a letter objecting to an article in the <em>Pittsburgh Dispatch</em> about working women.', 'off', 'This is how her career began. A letter to an editor is signed and public, and it reports on no hidden conditions.'),
            ('Bly traveled around the world in seventy-two days while her newspaper printed daily reports on her progress.', 'task', 'Bly saw things for herself on this trip, but she did not hide who she was. Her newspaper printed her name and her progress every day.', 'she hid who she was'),
            ('Bly acted the part of a patient to get inside an asylum, then reported on how the people held there were treated.', OK, 'Every part of the claim is here. She hid who she was (<em>acted the part of a patient</em>), she saw for herself (<em>inside an asylum</em>), and the conditions were ones the public did not see. She did this in 1887.', 'she hid who she was in order to see for herself conditions that the people in charge kept out of public view'),
            ('Bly took her pen name from a popular song and signed it to the articles she published.', 'task', 'A pen name is a different name, but it is printed for every reader to see. It did not get her inside any place that was closed to the public.', 'in order to see for herself conditions'),
           ], EX, HIS, 'she hid who she was in order to see for herself conditions that the people in charge kept out of public view', diff='medium'),
        # 14
        rq(prose('In 1947, the Norwegian explorer Thor Heyerdahl and five companions sailed a raft of balsa logs from Peru into the Pacific. After 101 days at sea, the raft reached a reef in the islands of Polynesia. Heyerdahl had built it from materials that were available in ancient South America, and he offered the voyage as support for a larger claim: that the first people to settle Polynesia had come from South America, drifting west on rafts like his.'),
           WEAKEN("Heyerdahl's claim"), [
            ('Ocean currents and steady winds off the coast of Peru generally carry floating objects toward the west.', 'opp', 'Currents and winds that move west would help a raft drift from Peru toward Polynesia. This would support the claim.', 'drifting west on rafts like his'),
            ('Rafts made of balsa logs were in use along the coast of Peru for centuries before Heyerdahl built his.', 'off', 'Old rafts in Peru show that people there had such boats. They do not show who settled Polynesia.'),
            ('Heyerdahl\'s raft stayed afloat for the whole voyage, even though its logs slowly soaked up seawater.', 'noans', 'The text already says that the raft reached Polynesia. This adds a detail about the trip and nothing against the claim.', 'the raft reached a reef in the islands of Polynesia'),
            ('The languages of Polynesia belong to a family whose other members are spoken in Southeast Asia.', OK, 'If the first settlers had come from South America, their languages should be related to languages spoken there. Relatives in Southeast Asia point to settlers who came from the opposite direction. Researchers now think that Polynesia was settled from the west.', 'the first people to settle Polynesia had come from South America'),
           ], WEAK, HIS, 'the first people to settle Polynesia had come from South America', diff='medium'),
        # 15
        rq(prose('In 1995, the psychologist Shigeru Watanabe and his colleagues used color slides to train pigeons to tell paintings by Claude Monet from paintings by Pablo Picasso. The birds learned the task. Watanabe\'s team then made a stronger claim: the pigeons had not simply memorized the particular slides used in training. They had learned something general about how each painter\'s work looks.'),
           SUPPORT("the team's claim"), [
            ('By the end of training, the pigeons responded correctly to the training slides more than nine times out of ten.', 'task', 'This shows that the birds learned the training slides. It cannot show that they learned more than those slides, which is the point of the claim.', 'had not simply memorized the particular slides used in training'),
            ('Shown Monet and Picasso paintings that were new to them, the pigeons still told the two painters apart.', OK, 'A bird that had only memorized slides would be lost with new ones. Telling the painters apart on paintings it has never seen is what general learning predicts. The team reported this result.', 'They had learned something general about how each painter\'s work looks'),
            ('Shown Monet and Picasso paintings that were new to them, the pigeons responded to both in the same way.', 'opp', 'This is what memorizing would look like: once the slides are new, the birds can no longer tell the painters apart.', 'had not simply memorized the particular slides used in training'),
            ('Pigeons trained with color slides learned the task in fewer sessions than pigeons trained with black-and-white slides.', 'off', 'How quickly the birds learned does not show what they learned.'),
           ], PARTS, SCI, 'They had learned something general about how each painter\'s work looks', diff='medium'),
        # 16
        rq(prose('The paintings of Johannes Vermeer, who worked in the Dutch city of Delft in the 1600s, show rooms in remarkable detail. The architect Philip Steadman has argued that Vermeer had help from a camera obscura, a darkened booth with a lens that casts an image of a scene onto a flat surface. In Steadman\'s account, Vermeer set up such a booth at the back of his studio and traced the image that it cast on the wall.'),
           SUPPORT("Steadman's account"), [
            ('For several paintings of one room, the image a lens would cast on the back wall matches the canvas in size.', OK, 'If Vermeer traced an image on the back wall, his painting should be the size of that image. A match in painting after painting is hard to explain any other way, and it is the result Steadman reported for at least six paintings.', 'traced the image that it cast on the wall'),
            ('Vermeer and Antonie van Leeuwenhoek, a famous maker of lenses, were born in Delft in the same year.', 'off', 'Living in the same city as a lens maker does not show that Vermeer used a lens to paint.'),
            ('The list of Vermeer\'s belongings that was drawn up after his death mentions no lens and no camera obscura.', 'opp', 'A list of his belongings with no lens on it would count against the account.', 'Vermeer had help from a camera obscura'),
            ('Several of Vermeer\'s paintings include the same chairs, the same wall map and the same leaded window.', 'off', 'Painting the same room again and again explains this. It would be true with a lens or without one.'),
           ], SUP, ART, 'traced the image that it cast on the wall', diff='hard'),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: find the claim, say what would show it, then test each choice. Check whether the question asks you to support or to weaken. For a quotation question, the claim follows the words <em>In the novel</em>, <em>In the story</em> or <em>In the poem</em>. Use <strong>Highlight</strong> to mark the claim and <strong>Cross out</strong> to remove the choices that do not bear on it. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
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
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row has only two to four questions, so read a low row as a pointer to what to review, not as a score. Supporting and weakening a claim are taught on the <strong>Support and Weaken</strong> tab, matching every part and examples on the <strong>Match Every Part</strong> tab, and quotations on the <strong>Quotations</strong> tab.</p></div>' % (h3, h3),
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
             tip('Read the question first', 'It tells you whose claim to look for, and whether you are asked to support it, weaken it or illustrate it.')
             + tip('Find the claim', 'Look for words such as <em>hypothesized</em>, <em>claimed</em> and <em>argued</em>. The claim is often in the last sentence, so use the first and last sentences, as in Reading 3.')
             + tip('Say what would show it', 'Finish the sentence <em>If the claim is right, we should see ___</em> before you look at a single choice.'), 0),
        tech('Support and Weaken Questions',
             tip('Sort every choice', 'Supports, weakens or neither. Most choices that miss are in the third group: on the topic, off the claim.')
             + tip('Ask whether you would see it anyway', 'A finding that would be true whether the claim is right or not does not support it.')
             + tip('Check the direction', 'On a weaken question, the choice that supports the claim is easy to pick by habit. Read the question again.')
             + tip('Name the parts', 'A comparison needs both sides. A claim with <em>and</em> needs both halves. A claim about one group needs that group.'), 1),
        tech('Quotation Questions',
             tip('Find the claim', 'It follows <em>In the novel</em>, <em>In the story</em> or <em>In the poem</em>. The sentences before it are background.')
             + tip('Put each quotation into plain words', 'Read a poem by the sentence. A slash marks the end of a line, not the end of a thought.')
             + tip('Showing, not mentioning', 'A quotation about the same character or the same subject does not illustrate the claim unless it shows what the claim says.')
             + tip('Both parts', 'When the claim has two parts, the choice that shows one of them is the one to check twice.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common mistakes on evidence questions. Review them so you know what to check when an answer seems off.')
             + tells([('Common mistake 1: choosing a finding because it is on the topic', 'Three or four of the choices are usually about the right subject. <strong>Check:</strong> does this finding make the claim more likely or less likely?'),
                      ('Common mistake 2: losing the direction', 'A choice can bear on the claim and do the reverse of what the question asks. <strong>Check:</strong> does the question say <em>support</em> or <em>weaken</em>?'),
                      ('Common mistake 3: accepting half of a claim', 'One side of a comparison, or one of two parts, can look like enough. <strong>Check:</strong> name each part of the claim and find it in the choice.'),
                      ('Common mistake 4: matching words in a quotation', 'A quotation can share a word with the claim and show something else. <strong>Check:</strong> put the quotation into plain words first.')])),
        idea('<strong>One habit to keep.</strong> Before you choose, finish this sentence in your head: <em>The claim is that ___, so I am looking for ___.</em> Then read the choices.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(prose('Chaser, a border collie trained by the psychologist John Pilley, learned the names of 1,022 toys and could fetch any of them when asked. In a paper published in 2011, Pilley and a colleague made a further claim about her. Chaser, they wrote, could work out the name of an object that she had never been taught, by ruling out the objects whose names she already knew.'),
           SUPPORT("the researchers' claim"), [
            ('Asked to fetch toys whose names she had been taught, Chaser brought back the right toy in nearly every test.', 'task', 'This shows that Chaser knew the names she had been taught. The claim is about a name she had never been taught.', 'the name of an object that she had never been taught'),
            ('Chaser learned the names of new toys faster in her third year of training than in her first.', 'off', 'Faster learning with practice is about training. It does not show Chaser working out a name on her own.'),
            ('Asked for a name she had never heard, with one new toy placed among familiar ones, Chaser brought back the new toy.', OK, 'To pick the new toy, Chaser has to rule out every toy whose name she knows. That is the reasoning the claim describes.', 'by ruling out the objects whose names she already knew'),
            ('Asked for a name she had never heard, with one new toy placed among familiar ones, Chaser brought back a familiar toy.', 'opp', 'A familiar toy has a name she knows, so bringing it back means she did not rule it out. This would count against the claim.', 'by ruling out the objects whose names she already knew'),
           ], SUP, SCI, 'by ruling out the objects whose names she already knew', diff='easy'),
        rq(prose('At a livestock fair in Plymouth, England, about 800 people paid to guess what an ox would weigh after it had been slaughtered and prepared for sale. Some of them were butchers and farmers, and many were visitors with no special knowledge. In 1907, the statistician Francis Galton described what he found when he studied the tickets. They let him test an assumption that many people might make: that the typical guess of such a crowd would be far from the true weight.'),
           WEAKEN('the assumption that Galton tested'), [
            ('The middle guess of the whole crowd was within one percent of the true weight of the ox.', OK, 'The assumption says that the typical guess would be far off. A middle guess within one percent is very close. Galton reported this result.', 'the typical guess of such a crowd would be far from the true weight'),
            ('The guesses of the butchers were closer to the true weight than the guesses of the other visitors.', 'off', 'This compares two parts of the crowd. The assumption is about the typical guess of the crowd as a whole.'),
            ('More than half of the guesses missed the true weight of the ox by at least one hundred pounds.', 'opp', 'Large misses by most of the crowd are what the assumption predicts. This would support it.', 'would be far from the true weight'),
            ('A few of the tickets could not be read and had to be left out of the count.', 'off', 'Unreadable tickets are a detail of how the count was made. They do not show whether the typical guess was close.'),
           ], WEAK, SOC, 'the typical guess of such a crowd would be far from the true weight', diff='medium'),
        rq(prose('The giant stone statues of Rapa Nui, or Easter Island, stand miles from the quarry where they were carved. Many archaeologists have held that the islanders laid each statue flat and moved it on logs. The archaeologists Carl Lipo and Terry Hunt claim instead that the statues were moved standing up: a small team with ropes rocked a statue from side to side so that it "walked" forward a step at a time.'),
           SUPPORT("Lipo and Hunt's claim"), [
            ('Statues that broke on the way and were left lying beside the old roads are found miles from the quarry.', 'off', 'This shows that statues were moved a long way. It does not show how they were moved.'),
            ('In a test, sixty people pulling a wooden frame over logs moved a statue that had been laid flat.', 'opp', 'This shows that the older method works. It is evidence for moving statues lying down.', 'the statues were moved standing up'),
            ('In a test, it took nearly two hundred people with ropes to rock an upright copy of a statue forward.', 'task', 'The statue is upright and it moves by rocking, but two hundred people are not a small team.', 'a small team with ropes'),
            ('In a test, eighteen people with three ropes walked an upright copy of a statue weighing over four tons.', OK, 'Each part of the claim is here: the statue is upright, it is moved with ropes, and eighteen people are a small team for more than four tons of stone. Lipo and Hunt ran this test in 2012.', ['the statues were moved standing up', 'a small team with ropes']),
           ], PARTS, HIS, ['the statues were moved standing up', 'a small team with ropes'], diff='medium'),
        rq(prose('"The Lake Isle of Innisfree" is an 1890 poem by William Butler Yeats. Its speaker plans to leave for a small island in a lake, where he means to live alone. In the poem, the speaker makes clear that the island stays in his mind even when he is in the middle of a city.'),
           ILLUS('"The Lake Isle of Innisfree"'), [
            (qt('yeats', 'There midnight\'s all a glimmer, and noon a purple glow, / And evening full of the linnet\'s wings.'), 'off', 'These lines describe the island at three times of day. The city is not in them.'),
            (qt('yeats', 'While I stand on the roadway, or on the pavements gray, / I hear it in the deep heart\'s core.'), OK, '<em>The roadway</em> and <em>the pavements gray</em> are the city. Even there, he hears the island in <em>the deep heart\'s core</em>.', 'the island stays in his mind even when he is in the middle of a city'),
            (qt('yeats', 'I will arise and go now, for always night and day / I hear lake water lapping with low sounds by the shore;'), 'task', 'He hears the lake <em>always night and day</em>, so the island does stay in his mind. These lines do not place him in a city.', 'even when he is in the middle of a city'),
            (qt('yeats', 'And I shall have some peace there, for peace comes dropping slow, / Dropping from the veils of the morning to where the cricket sings;'), 'off', 'These lines say what he expects to find on the island: peace. They do not say where he is now.'),
           ], QPOEM, POE, 'the island stays in his mind even when he is in the middle of a city', diff='medium'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question asks which finding supports a claim. Make it an if-then. (Shape: "If a question asks which finding supports a claim, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review what a text does and how it is put together, go back to ' + ext(R4, 'SAT Reading 4: Text Structure and Purpose'), 'font-size:14px;')
             + p('To review how to find what a text says, go back to ' + ext(R3, 'SAT Reading 3: Main Idea and Details'), 'font-size:14px;')
             + p('For mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'support': tab_support(), 'parts': tab_parts(), 'quotes': tab_quotes(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
