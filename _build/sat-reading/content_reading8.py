"""SAT Reading 8: Cross-Text Connections. Content only.

The sixth sheet of the reading-skills series. It covers the questions College Board groups under Cross-Text
Connections: two short texts on one subject and one question about how they connect. The question asks how the author
of Text 2 (or a researcher named in Text 2) would respond to a view in Text 1, which statement both would accept, how
the two texts relate, or where they differ. Fix content here and rebuild. Do not hand-edit the generated HTML.

Texts. Every text is original to Learning Curve Collective. The 30 pairs in the lessons, the Practice Section and the
Exit Ticket are about real studies, people and debates, and the facts in each were checked against sources for this
build (README.md lists them and says which details were not). The pairs on the Game Plan tab (the garden, the mill)
and every text in Skill Practice are invented. Nothing is quoted from a literary work, so the sheet has no table of
sources.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, skill "cross-text"). One skill per question: the rule that makes the answer
right. Every choice that is not the answer carries one mistake from rlib.MISTAKES, with the ids of the library's
mistake list (diagnostic-platform/mistakes.json): use_guide_ids() below. This sheet is the first to use
text.other-author ("The other author's view"). write_tags.py turns the items file into the sheet's tag file. Rename a
skill or a mistake in its table and nowhere else.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading8.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 8: Cross-Text Connections'
FILE = 'SAT-Reading-8-Cross-Text-Connections.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 8 &bull; Cross-Text Connections'
TIME = 1440
SOURCE = 'sat-reading-cross-text'      # the sheet's name in diagnostic-platform/tags/
CSS = PAIR_CSS

use_mistakes('author')
use_guide_ids()
reword('opp', 'It gets the link backward: it says that the authors agree where they differ, or that they differ where they agree.')
reword('strong', 'It turns a limit into a complete rejection, or agreement in part into full agreement, with a word such as entirely, only or no.')
reword('half', 'One part of it matches the texts, and the other part does not.')
reword('notin', 'It brings in a point that neither text raises.')
reword('words', 'It reuses words from the texts but changes what they say.')
reword('noans', 'One of the texts says it, but it is not about the point the question asks about.')

# The name a student sees -> the skill id in the skills map. The last five are the rows of My Answers; the first is
# the habit the whole method depends on, and it is practiced on the Game Plan tab and in Set A of Skill Practice.
EACH = 'Each author\'s view'
RESPOND, PARTIAL = 'How Text 2 responds', 'Agrees in part'
AGREE = 'What both accept'
RELATE, DIFFER = 'How the texts relate', 'Where they differ'
SKILL_ORDER = [RESPOND, PARTIAL, AGREE, RELATE, DIFFER]
use_skills({
    EACH: 'cross-text-each-position', RESPOND: 'cross-text-response', PARTIAL: 'cross-text-partial-agreement',
    AGREE: 'cross-text-agree', RELATE: 'cross-text-relationship', DIFFER: 'cross-text-difference',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    EACH: ('gameplan', 'Game Plan'),
    RESPOND: ('respond', 'How Text 2 Responds'), PARTIAL: ('respond', 'How Text 2 Responds'),
    AGREE: ('agree', 'Where They Agree'),
    RELATE: ('relate', 'How the Texts Relate'), DIFFER: ('relate', 'How the Texts Relate'),
}
SCI, HIS, SOC, ART = 'Science', 'History', 'Social science', 'Arts'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('respond', 'How Text 2 Responds', 'techniques'), ('agree', 'Where They Agree', 'techniques'), ('relate', 'How the Texts Relate', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R7 = SITE + 'test-prep/sat/SAT-Reading-7-Inferences.html'
R5 = SITE + 'test-prep/sat/SAT-Reading-5-Textual-Evidence.html'
R3 = SITE + 'test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html'
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'

# The questions this sheet asks.
UNDERLINED = 'Based on the texts, how would the author of Text 2 most likely respond to the underlined claim in Text 1?'
BOTH = 'Based on the texts, both authors would most likely agree with which statement?'
RELATION = 'Which choice best describes the relationship between the two texts?'


def DESCRIBE(who, what):
    return 'Based on the texts, how would %s (Text 2) most likely describe %s in Text 1?' % (who, what)


def RESPONSE(who, what):
    return 'Based on the texts, how would %s most likely respond to %s in Text 1?' % (who, what)


def AGREEING(one, two):
    return 'Based on the texts, %s (Text 1) and %s (Text 2) would most likely agree with which statement?' % (one, two)


def DIFFERENCE(one, two, what):
    return 'Which choice best describes a difference in how %s (Text 1) and %s (Text 2) %s?' % (one, two, what)


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s):
    return check(small('<strong>One way to say it:</strong> ' + s), 'Compare your sentence')


def two(one, two_):
    """Two short texts inside a quick item."""
    return '<span class="pv"><span class="tx-k">Text 1:</span> %s<br><span class="tx-k">Text 2:</span> %s</span>' % (one, two_)


def two_plain(one, two_):
    return 'Text 1: %s Text 2: %s' % (plain(one), plain(two_))


# ====================================================================== GAME PLAN
GARDEN_1 = ('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. '
            'Water put down early in the morning has hours to soak into the soil before the day heats up. For that reason, the best time to water a garden is early in the morning.')
GARDEN_2 = ('Watering in the morning does save water, and for most gardens it is the right habit. In the hottest, driest weeks of summer, though, morning water alone may not last a plant through the afternoon. '
            'Vegetables in sandy soil can wilt by three o\'clock. In those weeks, a second, lighter watering in the evening keeps them alive.')
MILL_1 = ('Many people in town say that the old mill should be torn down because it is an eyesore. They are mistaken. '
          'The mill is the oldest building in the county, and with a new roof it could house the town museum.')
MILL_2 = ('The old mill is part of the town\'s history, and nobody likes to see history knocked down. But engineers who inspected the mill last spring found that its walls are close to collapse. '
          'Saving it would cost more than building a new museum.')


def tab_gameplan():
    kinds = tells([
        ('How one author would respond', 'Text 1 gives a view. Text 2 gives findings or an argument about the same subject. The question asks how the author of Text 2, or a researcher named in Text 2, would most likely respond to the view in Text 1.'),
        ('What both would accept', 'The two texts disagree about something, but there is also something that both accept. The question asks which statement both authors would agree with.'),
        ('How the texts relate', 'The question asks what Text 2 does with Text 1 (challenges it, supports it, explains it), or asks you to name the point on which the two differ.'),
    ], cols=3)
    garden = text_html(pair(GARDEN_1, GARDEN_2))
    sort = table(('A response', 'Does it match both texts?', 'Why'), [
        ('It is sound for most gardens, but in very hot weeks morning water may not be enough.', 'Yes', 'Text 2 says that morning watering is <em>the right habit</em> for most gardens, then adds a limit: in the hottest weeks a plant may need an evening watering too.'),
        ('It is mistaken, because water put down in the morning evaporates.', 'No. It gets the link backward.', 'Text 2 opens by agreeing: <em>Watering in the morning does save water.</em>'),
        ('It is correct, and a garden needs water at no other time of day.', 'No. It is too strong.', 'Text 2 agrees only in part. It adds a second watering in the evening during the hottest weeks.'),
        ('It is correct, since gardens are best watered at midday.', 'No. It is someone else\'s view.', 'Watering at midday is what <em>many gardeners</em> do in Text 1, and Text 1 argues against it. Neither author holds this view.'),
    ], minw=600)
    q1 = 'What is the view of the author of Text 1?'
    q2 = 'What is the view of the author of Text 2?'
    demo1 = pick('tiG1', '<span class="pv"><span class="tx-k">Text 1:</span> %s</span>%s' % (MILL_1, q1),
                 ['The mill is an eyesore and should be torn down.', 'The mill should be saved and put to use.', 'The mill is the oldest building in the county.'],
                 'The mill should be saved and put to use.',
                 'The author reports what many people say, answers <em>They are mistaken</em>, and then gives reasons to keep the mill.', 'State the view', EACH,
                 {'The mill is an eyesore and should be torn down.': ('author', 'This is what <em>many people in town</em> say. The author reports their view and then rejects it.'),
                  'The mill is the oldest building in the county.': ('narrow', 'The author says this, but it is a reason. The view is what the reason supports: keep the mill.')},
                 qtext='Text 1: %s %s' % (plain(MILL_1), q1))
    demo2 = pick('tiG2', '<span class="pv"><span class="tx-k">Text 2:</span> %s</span>%s' % (MILL_2, q2),
                 ['The mill has no value to the town.', 'The mill should be saved, whatever the price turns out to be.', 'The mill matters, but it costs too much to save.'],
                 'The mill matters, but it costs too much to save.',
                 'The first sentence grants that the mill is part of the town\'s history. <em>But</em> turns to the cost, and the last sentence gives the author\'s view.', 'State the view', EACH,
                 {'The mill has no value to the town.': ('strong', 'The author calls the mill <em>part of the town\'s history</em>. The objection is to the cost, not to the mill.'),
                  'The mill should be saved, whatever the price turns out to be.': ('author', 'Saving the mill is the view of Text 1. This author says that saving it would cost more than a new museum.')},
                 qtext='Text 2: %s %s' % (plain(MILL_2), q2))
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('author'), 'It gives one author a view that belongs to the other author, or to people the author disagrees with.', 'Who holds this view? Find the sentence, then check which text it is in and who is speaking.'),
        (mtag('opp'), 'It gets the link backward: it says that the authors agree where they differ, or that they differ where they agree.', 'Name the link yourself before you read the choices: agrees, disagrees, or agrees in part.'),
        (mtag('strong'), 'It turns a limit into a complete rejection, or agreement in part into full agreement.', 'Look for <em>entirely</em>, <em>only</em>, <em>no</em> and <em>proves</em>. Does Text 2 go that far?'),
        (mtag('half'), 'One part of it matches the texts, and the other part does not.', 'Test each part by itself against the text it is about. Every part has to pass.'),
        (mtag('notin'), 'It brings in a point that neither text raises.', 'Which sentence, in which text, says this? If you cannot point to one, set the choice aside.'),
    ], minw=600, cls='lab-table')
    return ''.join([
        sec(1, 'What This Sheet Covers'),
        card(p('Every earlier sheet in this series gave you one text for each question. This sheet gives you two. The texts are short, they are about the same subject, and they are labeled Text 1 and Text 2. One question follows, and it asks how the two connect. College Board calls these questions Cross-Text Connections. This sheet sorts them into three kinds.')
             + kinds
             + p('Each of these questions has two texts to read, so it takes a little longer than a question with one. The main skill is one you already have from Reading 3: saying what a text claims in a sentence of your own. Here you do it twice and then compare.', 'margin:12px 0 0;')),
        sec(2, 'The Method: One Text at a Time'),
        card(p('Many mistakes on these questions come from mixing up who said what. The method keeps the two texts apart until you know what each one claims.')
             + steps3([('Say what Text 1 claims', 'Read Text 1 and stop. Say its point in one sentence. As in Reading 3, it is usually in the first sentence, the last sentence, or the two together. Then ask whose view it is: the author\'s own, or a view the author only reports.'),
                       ('Say what Text 2 claims', 'Do the same for Text 2. When Text 2 reports a study, its point is what the study found.'),
                       ('Name the link, then match', 'Before you read the choices, decide how Text 2 responds to Text 1: it agrees, it disagrees, or it agrees in part and adds a limit. Then find the choice that says so.')])
             + p('Here is the text from the Game Plans of the earlier sheets, with a second text beside it.', 'margin:14px 0 0;')
             + garden
             + p('<strong>Text 1 claims:</strong> early morning is the best time to water. <strong>Text 2 claims:</strong> morning is right for most gardens, but in the hottest weeks a plant may need an evening watering too. <strong>The link:</strong> Text 2 agrees in part. Now suppose the question is <em>"How would the author of Text 2 most likely respond to the claim in Text 1?"</em> Here are four responses, each checked against both texts.', 'margin:12px 0 0;')
             + sort
             + p('Try the first two steps on a new pair. Each text has its own question.', 'margin:14px 0 0;') + demo1 + demo2
             + p('<strong>The link:</strong> the second author agrees that the mill matters and disagrees that it should be saved. With that sentence in mind, you are ready for any question about the pair.', 'margin:10px 0 0;font-size:14px;')
             + hbox(p('<strong>Reported or held?</strong> Text 1 often opens with what <em>many people</em>, <em>some scholars</em> or <em>a popular story</em> say. That is a view the author reports. It may or may not be the author\'s own view, so read on before you decide what the author thinks.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in the earlier sheets, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. These are the labels you will see most on this sheet. The first one is new.')
             + labels
             + p('Two labels from earlier sheets also appear now and then: ' + mtag('words') + ' ' + mtag('noans'), 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type: a response, a point of agreement, or a relationship. Say what each text claims before you read the choices. Then check that your choice matches both texts and answers what the question asks.'),
    ])


# ====================================================================== HOW TEXT 2 RESPONDS
def tab_respond():
    ways = table(('The response', 'What Text 2 usually contains', 'What a matching choice says'), [
        ('It agrees', 'New evidence that supports the claim in Text 1.', 'The claim is supported, or the new findings are consistent with it.'),
        ('It disagrees', 'A finding that the claim cannot explain, or evidence that goes against it.', 'The claim is mistaken, or the findings do not support it.'),
        ('It agrees in part', 'A sentence that grants something, then <em>but</em>, <em>however</em> or <em>though</em> and a limit.', 'The claim is right about one thing, but it leaves something out or goes too far.'),
    ], minw=560)
    woodpecker = rq(pair(
        'A woodpecker hammers its beak into a tree trunk again and again, and each blow stops its head almost at once. For decades, the usual explanation of why the bird is not hurt was that its skull works like a safety helmet. Spongy bone in the skull was thought to cushion each blow before it reached the brain.',
        'In 2022, the biologist Sam Van Wassenbergh and his colleagues filmed three species of woodpecker with high-speed cameras and measured how quickly the birds\' heads came to a stop. The skull did not cushion the blow at all: the head moved as one stiff piece, like a hammer. A cushion, the team noted, would only weaken each peck. The birds\' brains are safe for a simpler reason. They are small enough to withstand the jolt.'),
        DESCRIBE('Van Wassenbergh and his colleagues', 'the explanation presented'), [
        ('It is largely correct, since their films show the skull softening each blow.', 'opp', 'Their films showed the reverse: the skull did not soften the blow. The team would not call the explanation correct.', 'The skull did not cushion the blow at all'),
        ('It is mistaken, since their measurements show no cushioning at all.', OK, 'Text 1 says that the skull cushions each blow. The team measured the head at impact and found no cushioning, so they would say that the explanation is mistaken.', ['Spongy bone in the skull was thought to cushion each blow', 'The skull did not cushion the blow at all']),
        ('It is right that the skull cushions each blow, but it leaves out the small size of the brain.', 'half', 'The small brain is the team\'s point. The cushion is not: the team found that the skull does not cushion the blow.', 'The skull did not cushion the blow at all'),
        ('It is weakened by its own point that a cushion would weaken each peck.', 'author', 'The point about a weaker peck belongs to the team in Text 2. It is not part of the explanation in Text 1.', 'A cushion, the team noted, would only weaken each peck'),
    ], RESPOND, SCI, ['Spongy bone in the skull was thought to cushion each blow', 'The skull did not cushion the blow at all'], diff='easy')
    qwerty = rq(pair(
        'Almost every keyboard in the English-speaking world begins with the letters Q, W, E, R, T and Y. The layout goes back to the typewriters that Christopher Latham Sholes designed in the early 1870s. According to a popular story, <u>Sholes arranged the keys to slow typists down</u>, because the metal arms of a machine would collide and jam when someone typed fast.',
        'The researchers Koichi Yasuoka and Motoko Yasuoka traced the early history of the layout in a 2011 paper. They found no sign that it was meant to slow anyone down. Among the first people to use the machines were telegraph operators, who needed to take down messages quickly, and the layout changed in response to what they asked for. E and R, one of the most common pairs of letters in English, ended up side by side.'),
        UNDERLINED, [
        ('It is supported by the records that the Yasuokas studied.', 'opp', 'The Yasuokas studied the early records and found nothing to support the story.', 'They found no sign that it was meant to slow anyone down'),
        ('It explains why E and R are next to each other on the keyboard.', 'words', 'A layout meant to keep the arms from jamming would separate a common pair of letters. Text 2 mentions E and R as a point against the story.', 'ended up side by side'),
        ('It has no support in the early history of the layout.', OK, 'The underlined claim is that the keys were arranged to slow typists down. Text 2 reports no sign of that purpose and describes early users who wanted speed.', ['Sholes arranged the keys to slow typists down', 'They found no sign that it was meant to slow anyone down']),
        ('It is true of the first typewriters, but the layout was later changed for telegraph operators.', 'half', 'The second part matches Text 2: the layout changed in response to telegraph operators. The first part does not: the Yasuokas found no sign that the layout was meant to slow typists down.', 'They found no sign that it was meant to slow anyone down'),
    ], RESPOND, HIS, ['Sholes arranged the keys to slow typists down', 'They found no sign that it was meant to slow anyone down'], diff='medium')
    hours = rq(pair(
        'In 1993, the psychologist Anders Ericsson and his colleagues studied violin students at a music academy. The students whom teachers rated highest had practiced far more than the rest: about 10,000 hours, on average, by the age of 20. In his 2008 book <em>Outliers</em>, the writer Malcolm Gladwell built a rule on that figure. Ten thousand hours of practice, he wrote, is what it takes to become an expert in almost any field.',
        'Practice matters, but a 2014 review led by the psychologist Brooke Macnamara suggests that it matters less than the rule implies. Her team pooled the results of earlier studies and asked how much of the difference between stronger and weaker performers could be traced to hours of practice. The answer was about a quarter in games such as chess, about a fifth in music and sports, and very little in school or at work.'),
        DESCRIBE('Macnamara and her team', 'the rule presented'), [
        ('It is right that practice helps, but it gives practice too much of the credit.', OK, 'Text 2 opens with <em>Practice matters, but</em>. The team found that practice explains part of the difference between performers, and much less than the rule claims.', ['is what it takes to become an expert in almost any field', 'it matters less than the rule implies']),
        ('It is mistaken, because hours of practice explain none of the difference between performers.', 'strong', 'Text 2 says that practice matters and gives the share it explains. <em>None</em> turns a limit into a complete rejection.'),
        ('It is right about school and work, but it does not hold for music.', 'opp', 'This reverses the findings. Practice explained about a fifth of the difference in music and very little in school or at work.', 'very little in school or at work'),
        ('It is right about violinists, but it has not been tested in any other field.', 'half', 'Text 2 does not dispute the count for the violin students. But the rule has been tested elsewhere: the review pooled studies of games, music, sports, school and work.', 'pooled the results of earlier studies'),
    ], PARTIAL, SOC, ['is what it takes to become an expert in almost any field', 'it matters less than the rule implies'], diff='medium')
    fungus = rq(pair(
        'The roots of most forest trees are joined to threads of fungus in the soil, and the threads of one fungus can reach the roots of many trees. The ecologist Suzanne Simard has argued that trees use this network to help one another. In her account, old "mother trees" send sugar through the fungus to shaded seedlings, and a tree under attack by insects sends a warning to its neighbors.',
        'In 2023, the ecologist Justine Karst and two colleagues reviewed the field studies behind these claims. They did not deny that fungus can link the roots of neighboring trees. What they questioned was how much passes along the links. Few studies in real forests, they found, had shown that seedlings gain from sugar sent by older trees, and none had shown a warning passing through the fungus. The popular account, they concluded, claims more than the evidence shows.'),
        RESPONSE('Karst and her colleagues (Text 2)', 'Simard\'s account'), [
        ('They would reject all of it, including the claim that fungus can link the roots of trees.', 'strong', 'The reviewers did not deny that fungus can link trees. <em>All</em> turns their doubts about what passes along the links into a rejection of the whole account.'),
        ('They would accept that older trees feed seedlings but doubt that trees send warnings.', 'half', 'The second part matches Text 2. The first does not: the reviewers found few field studies showing that seedlings gain from older trees.', 'Few studies in real forests'),
        ('They would accept that trees send warnings but doubt that fungus links their roots.', 'opp', 'This has the two parts the other way around. The reviewers did not deny the links, and they found no study showing a warning.', 'none had shown a warning passing through the fungus'),
        ('They would accept that fungus can link trees but doubt that the links do what she says.', OK, 'Text 2 grants one thing and questions another: fungus can link the trees, but the field studies do not yet show the sharing of sugar or the warnings.', ['trees use this network to help one another', 'They did not deny that fungus can link the roots of neighboring trees', 'What they questioned was how much passes along the links']),
    ], PARTIAL, SCI, ['trees use this network to help one another', 'They did not deny that fungus can link the roots of neighboring trees', 'What they questioned was how much passes along the links'], diff='hard')
    return ''.join([
        sec(1, 'Three Ways to Respond'),
        card(label('Concept')
             + p('A common question on two texts asks how the author of Text 2, or a researcher named in Text 2, would respond to a claim in Text 1. There are three basic responses, and Text 2 shows you which one applies.')
             + ways
             + p('The question may name the claim (<em>the explanation presented in Text 1</em>) or underline it. Respond to that claim and not to the whole text.', 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(woodpecker, 'Respond, worked example')
             + walk(small('<strong>Say what Text 1 claims.</strong> The usual explanation: spongy bone in the skull cushions each blow. The author reports this view (<em>was thought to</em>) and does not claim it.')
                    + small('<strong>Say what Text 2 claims.</strong> High-speed films showed no cushioning. The head works like a hammer, and the brain is safe because it is small.')
                    + small('<strong>Name the link, then match.</strong> The team disagrees with the explanation, and their evidence is their own measurements. Choice B says so. Its wording is strong (<em>no cushioning at all</em>), and that is fine here, because Text 2 goes that far. Choice A has the team agreeing. Choice C has the team accepting the cushion, which their films ruled out. Choice D takes a point from the team in Text 2 and treats it as part of Text 1.'))),
        sec(2, 'Respond to the Claim the Question Names'),
        card(label('Concept')
             + p('Text 1 often contains more than one statement: a fact that nobody disputes, then a claim. When part of Text 1 is underlined, the question is about that part alone. Say the underlined claim in your own words, then find the sentence in Text 2 that speaks to it.')
             + label('Try It')
             + p('Read both texts, say in your own words how the author of Text 2 would answer the underlined claim, then press <em>Show the choices</em>. Your sentence is not graded. It gives you something to compare the choices with.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(qwerty, 'Respond, Try It 1', first=True, ask='The author of Text 2 would say that the story &hellip;')
             + own_words('The story does not fit the evidence. The early records show no plan to slow typists down, and the first users wanted to type quickly.'), green=True),
        sec(3, 'Agreeing in Part'),
        card(label('Concept')
             + p('Many responses are neither a plain yes nor a plain no. Text 2 accepts part of the claim and limits the rest. The sign is a sentence that grants something (<em>practice matters</em>, <em>it is true that</em>, <em>they did not deny that</em>) followed by <em>but</em>, <em>however</em> or <em>though</em>.')
             + hbox(p('<strong>Two parts, both right.</strong> The answer to one of these questions has two parts: what the author of Text 2 accepts and what that author doubts. Check each part against Text 2. A choice that has the author rejecting everything is too strong, and so is a choice that has the author accepting everything.', 'margin:0;'))
             + label('Try It') + rlesson(hours, 'Respond, Try It 2')
             + label('Try It') + rlesson(fungus, 'Respond, Try It 3')),
    ])


# ====================================================================== WHERE THEY AGREE
def tab_agree():
    moths = rq(pair(
        'Moths and other insects that fly at night often circle a lamp until they are exhausted. They are not drawn to the light for its own sake. These insects steer by the moon. The moon is so far away that an insect can fly straight by keeping it at a fixed angle. A lamp is close, so the angle changes as the insect passes, and each correction bends its path toward the light.',
        'A team led by Samuel Fabian filmed insects around lamps with high-speed cameras and reported in 2024 that the insects were not steering by the light at all. They were turning their backs to it. In nature, the brightest thing above an insect is the sky, so keeping its back to the brightness keeps it upright. Near a lamp, the same reflex tilts the insect and sends it around the bulb in circles.'),
        BOTH, [
        ('Insects circle a lamp because they are trying to reach the moon.', 'words', 'Text 1 says that the insects steer by the moon, not that they are trying to reach it. Text 2 does not mention the moon.', 'These insects steer by the moon'),
        ('Insects near a lamp are steering by keeping the light at a fixed angle.', 'author', 'Only the author of Text 1 says this. The team in Text 2 found that the insects were not steering by the light.', 'the insects were not steering by the light at all'),
        ('Insects near a lamp are trying to keep their backs to the brightest light.', 'author', 'Only the team in Text 2 says this. Text 1 explains the circling by a fixed angle to the light.', 'They were turning their backs to it'),
        ('A lamp upsets a behavior that serves insects well when they fly under the open sky.', OK, 'Each text names a different behavior, but both say the same thing about it: it serves the insect in nature, and a lamp close by makes it fail.', ['an insect can fly straight by keeping it at a fixed angle', 'Near a lamp, the same reflex tilts the insect']),
    ], AGREE, SCI, ['an insect can fly straight by keeping it at a fixed angle', 'Near a lamp, the same reflex tilts the insect'], diff='medium')
    pose = rq(pair(
        'In 2010, three psychologists reported that the way people stand can change how they feel and act. Their 42 volunteers held either wide, open "power poses" or closed, hunched ones. Those who held the open poses said that they felt more powerful. Tests of their saliva also showed more testosterone and less of the stress hormone cortisol, and the authors concluded that a power pose changes the body as well as the mind.',
        'A larger study led by Eva Ranehill repeated the experiment in 2015. People who held the open poses again said that they felt more powerful. Their hormone levels, however, were no different from those of people who held the closed poses, and they behaved no differently in the tasks that followed. The feeling, the team concluded, was the only effect that held up.'),
        AGREEING('the authors of the 2010 study', 'Ranehill\'s team'), [
        ('Holding an open pose raises the level of testosterone in the body.', 'author', 'Only the 2010 study reported this. Ranehill\'s team found hormone levels no different between the two groups.', 'Their hormone levels, however, were no different'),
        ('Holding an open pose leads people to say that they feel more powerful.', OK, 'This is the one result that both studies report. The 2010 volunteers said it, and the 2015 volunteers said it again.', ['Those who held the open poses said that they felt more powerful', 'again said that they felt more powerful']),
        ('Holding an open pose changes how people behave in the tasks that follow.', 'author', 'Only the 2010 study concluded that a pose changes how people act. Ranehill\'s team found that people behaved no differently in the tasks that followed.', 'they behaved no differently in the tasks that followed'),
        ('Holding a closed pose leads people to take bigger risks in later tasks.', 'notin', 'Neither text reports that a closed pose changed what people did afterward.'),
    ], AGREE, SOC, ['Those who held the open poses said that they felt more powerful', 'again said that they felt more powerful'], diff='easy')
    hands = rq(pair(
        'The walls of Ice Age caves in France and Spain carry many hand stencils, made by blowing paint around a hand pressed to the rock. The biologist R. Dale Guthrie measured the hands in a large number of these stencils. Most, he concluded, were too small to be the hands of grown men. He attributed them to boys in their teens.',
        'The archaeologist Dean Snow compared the hand stencils with the hands of living people. In women, the ring finger and the index finger tend to be about the same length, while in men the ring finger tends to be longer. By that measure, Snow reported in 2013, about three quarters of the stencils he studied were made by women. The small hands that Guthrie took for the hands of boys, he argued, were mostly the hands of women.'),
        AGREEING('Guthrie', 'Snow'), [
        ('Most of the hand stencils were made by women.', 'author', 'Only Snow says this. Guthrie attributed the small hands to boys.', 'He attributed them to boys in their teens'),
        ('The stencils are too faint for the hands in them to be measured.', 'opp', 'Both researchers measured the hands, and each built his conclusion on the measurements.', 'measured the hands in a large number of these stencils'),
        ('Most of the hand stencils were not made by grown men.', OK, 'Guthrie found most of the hands too small for grown men. Snow attributed about three quarters of them to women. They disagree about who made the stencils and agree about who mostly did not.', ['were too small to be the hands of grown men', 'about three quarters of the stencils he studied were made by women']),
        ('Most of the hand stencils were made by teenage boys.', 'author', 'Only Guthrie says this. Snow argued that the small hands were mostly the hands of women.', 'were mostly the hands of women'),
    ], AGREE, ART, ['were too small to be the hands of grown men', 'about three quarters of the stencils he studied were made by women'], diff='medium')
    return ''.join([
        sec(1, 'Find What Both Accept'),
        card(label('Concept')
             + p('Two authors who disagree still share something: a fact that both accept, or a problem that both are trying to explain. A question that asks what <em>both authors would most likely agree</em> with is asking for that point. It is often a modest statement, because it has to be true for two people who differ.')
             + hbox(p('<strong>Ask twice.</strong> For each choice, ask: would the author of Text 1 say yes? Would the author of Text 2 say yes? Keep the choice only when both would.', 'margin:0;'))
             + label('Worked Example') + rlesson(moths, 'Agree, worked example')
             + walk(small('<strong>Say what Text 1 claims.</strong> Insects fly straight by keeping the moon at a fixed angle. A lamp is too close for that to work, so their path bends toward it.')
                    + small('<strong>Say what Text 2 claims.</strong> Insects keep their backs to the brightest light, which keeps them upright under the sky. Near a lamp the same reflex sends them in circles.')
                    + small('<strong>Name the link, then match.</strong> The two texts disagree about which behavior is at work. They agree that it is a behavior that serves the insect in nature and fails near a lamp. Choice D says that. Choices B and C each give one author\'s explanation, so only one author would say yes. Choice A changes <em>steer by</em> into <em>reach</em>.'))),
        sec(2, 'A Statement That Only One Author Holds'),
        card(label('Concept')
             + p('A common miss on these questions is a statement that one of the texts makes clearly. It is in the text, so it looks like a good answer. But the other author either says the reverse or never accepts it. That choice carries the label ' + mtag('author') + ' on this sheet.')
             + label('Try It')
             + p('Read both texts, say in your own words what the two studies both found, then press <em>Show the choices</em>.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(pose, 'Agree, Try It 1', first=True, ask='Both studies found that &hellip;')
             + own_words('People who held an open pose said that they felt more powerful. The studies differ about hormones and behavior.')
             + label('Try It') + rlesson(hands, 'Agree, Try It 2'), green=True),
    ])


# ====================================================================== HOW THE TEXTS RELATE
def tab_relate():
    kinds = table(('What Text 2 does', 'How to recognize it'), [
        ('It challenges a claim in Text 1.', 'Text 2 gives a finding that the claim in Text 1 cannot explain.'),
        ('It supports a claim in Text 1.', 'Text 2 gives new evidence for the claim.'),
        ('It explains something that Text 1 describes.', 'Text 1 describes a fact or a puzzle and gives no cause, or a doubtful one. Text 2 supplies a cause.'),
        ('It answers an objection raised in Text 1.', 'Text 1 reports a doubt about a result. Text 2 reports a test that was made because of that doubt.'),
    ], minw=520)
    sledge = rq(pair(
        'A wall painting in the tomb of the Egyptian governor Djehutihotep, made about 1900 BCE, shows 172 workers hauling a huge stone statue on a sledge. At the front of the sledge stands a man who pours liquid onto the sand in its path. Some scholars took the pouring to be a ceremony that had nothing to do with the work of moving the statue.',
        'In 2014, physicists at the University of Amsterdam pulled a weighted sledge across trays of sand. On dry sand, the sledge dug in and pushed up a heap of sand in front of it. When the sand was dampened with the right amount of water, it became about twice as stiff, no heap formed, and the force needed to pull the sledge fell by about half.'),
        RELATION, [
        ('Text 2 reports an experiment that suggests a practical reason for the act shown in Text 1.', OK, 'Text 1 describes a man pouring liquid on the sand and a view of the act as a ceremony. Text 2 shows that wetting sand makes a sledge far easier to pull, which suggests a practical reason for the pouring.', ['pours liquid onto the sand in its path', 'the force needed to pull the sledge fell by about half']),
        ('Text 2 reports an experiment that supports the scholars\' view of the act shown in Text 1.', 'opp', 'The scholars\' view in Text 1 is that the pouring was a ceremony apart from the work. The experiment goes against that view.', 'a ceremony that had nothing to do with the work'),
        ('Text 2 reports an experiment that shows that moving the statue in Text 1 was impossible without water.', 'strong', 'The experiment shows that wet sand makes a sledge easier to pull. <em>Impossible</em> goes further: dry sand made the pulling harder, not hopeless.'),
        ('Text 2 reports an experiment that raises doubts about whether the statue in Text 1 was ever moved.', 'notin', 'Text 2 does not doubt that the statue was moved. Its result makes the job easier to believe, not harder.'),
    ], RELATE, HIS, ['pours liquid onto the sand in its path', 'the force needed to pull the sledge fell by about half'], diff='easy')
    spino = rq(pair(
        '<em>Spinosaurus</em>, one of the largest meat-eating dinosaurs, lived beside rivers and ate fish. In 2020, a team led by Nizar Ibrahim described its newly found tail, which was tall and flat like a paddle. In tests, a model of the tail pushed against water far better than the tails of dinosaurs that lived on land. <em>Spinosaurus</em>, the team concluded, swam after its prey.',
        'In 2022, Paul Sereno and his colleagues built a digital model of the whole skeleton of <em>Spinosaurus</em> and tested how it would float. In deep water, the model was slow and unsteady. The animal could not have chased fish below the surface, the team argued. It more likely stood in the shallows and caught fish from there, and its tall tail may have served mainly for display.'),
        DIFFERENCE('Ibrahim\'s team', 'Sereno\'s team', 'view the way <em>Spinosaurus</em> got its food'), [
        ('Ibrahim\'s team holds that it hunted on land, and Sereno\'s team holds that it hunted in rivers.', 'notin', 'Neither team has the animal hunting on land. Both describe it catching fish, and they differ about how.'),
        ('Ibrahim\'s team holds that it swam after fish, and Sereno\'s team holds that it caught them from the shallows.', OK, 'Each half matches its text. Ibrahim\'s team concluded that the animal swam after its prey, and Sereno\'s team argued that it stood in the shallows.', ['swam after its prey', 'stood in the shallows and caught fish from there']),
        ('Ibrahim\'s team holds that it stood in the shallows, and Sereno\'s team holds that it chased fish underwater.', 'author', 'This gives each team the other team\'s view. Sereno\'s team is the one that argued it could not have chased fish below the surface.', 'could not have chased fish below the surface'),
        ('Ibrahim\'s team holds that it ate fish, and Sereno\'s team holds that it ate other dinosaurs.', 'half', 'The first half is right. The second is not: Sereno\'s team also has the animal catching fish.', 'caught fish from there'),
    ], DIFFER, SCI, ['swam after its prey', 'stood in the shallows and caught fish from there'], diff='medium')
    homer = rq(pair(
        'Readers of Homer\'s <em>Iliad</em> and <em>Odyssey</em> soon notice how often the poems repeat themselves. Achilles is "swift-footed" again and again, whether he is running or sitting still, and whole lines return word for word. For a long time, critics who pictured Homer as a writer at a desk found the habit hard to explain. A poet with time to choose his words should not need the same ones so often.',
        'In the 1930s, the scholar Milman Parry traveled to Yugoslavia to record singers who performed long tales in verse without a written text. The singers did not recite fixed lines. They built each line as they sang it, and they drew on a stock of ready-made phrases that fit the rhythm of the verse. One singer, who could not read or write, produced a song of more than 13,000 lines in this way.'),
        RELATION, [
        ('Text 2 describes singers who learned their songs by reading the poems discussed in Text 1.', 'opp', 'The singers in Text 2 performed without a written text, and Text 2 does not say that they knew Homer\'s poems.', 'without a written text'),
        ('Text 2 argues that the repeated phrases noted in Text 1 may be a fault in the poems.', 'notin', 'Text 2 does not judge Homer\'s poems. It shows a use for ready-made phrases.'),
        ('Text 2 describes a way of composing that could explain the habit noted in Text 1.', OK, 'Text 1 describes repeated phrases that puzzled critics who pictured a writer. Text 2 describes poets who compose aloud and need ready-made phrases to do it. If Homer\'s poems were composed that way, the repeats are no puzzle.', ['found the habit hard to explain', 'they drew on a stock of ready-made phrases']),
        ('Text 2 shows that the critics in Text 1 were right to picture Homer writing at a desk.', 'opp', 'Text 2 describes poets who compose without writing, which goes against that picture.', 'They built each line as they sang it'),
    ], RELATE, ART, ['found the habit hard to explain', 'they drew on a stock of ready-made phrases'], diff='medium')
    return ''.join([
        sec(1, 'What Text 2 Does with Text 1'),
        card(label('Concept')
             + p('Some questions ask about the two texts as wholes: <em>"Which choice best describes the relationship between the two texts?"</em> The answer says what Text 2 does with Text 1. These are four common relationships.')
             + kinds
             + p('The method does not change. Say what each text claims, then say in your own words what the second adds to the first.', 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(sledge, 'Relate, worked example')
             + walk(small('<strong>Say what Text 1 claims.</strong> A painting shows a man pouring liquid in front of a sledge. Some scholars took the act for a ceremony apart from the work.')
                    + small('<strong>Say what Text 2 claims.</strong> In an experiment, damp sand cut the force needed to pull a sledge by about half.')
                    + small('<strong>Name the link, then match.</strong> The experiment suggests a practical reason for the pouring, which goes against the view that it was only a ceremony. Choice A says so. Choice B has the experiment supporting that view. Choice C goes further than the experiment: easier with water is not the same as impossible without it. Choice D brings in a doubt that Text 2 does not have.'))),
        sec(2, 'Name the Point of Difference'),
        card(label('Concept')
             + p('A difference question names a subject and asks how the two sides view it. Each choice has two halves, one for each text. Say what each side holds about that subject, one short sentence each, and then check both halves of every choice. A common miss has the right two views and gives each to the other side.')
             + label('Try It') + rlesson(spino, 'Relate, Try It 1'), green=True),
        sec(3, 'When Text 2 Explains'),
        card(label('Concept')
             + p('Sometimes the two texts do not disagree at all. Text 1 describes something that needs explaining, and Text 2, which may never mention Text 1\'s subject by name, supplies what could explain it. To see the link, ask what Text 1 leaves unexplained and whether Text 2 explains it.')
             + label('Try It') + rlesson(homer, 'Relate, Try It 2')),
    ])


# ====================================================================== SKILL PRACTICE
RESP = ['Agrees', 'Disagrees', 'Agrees in part']
WHO = ['Both authors', 'Only the author of Text 1', 'Only the author of Text 2', 'Neither author']
REL = ['Text 2 supports Text 1.', 'Text 2 challenges Text 1.', 'Text 2 explains what Text 1 describes.']
VIEW_Q = 'Which statement gives the view that this author holds?'
RESP_Q = 'The author of Text 2 &hellip;'
WHO_Q = 'Who would agree with this statement?'
REL_Q = 'How do the two texts relate?'
DIFF_Q = 'The two texts differ about &hellip;'


def view_item(sid, text, options, key, why, notes):
    return pick(sid, '<span class="pv">%s</span>%s' % (text, VIEW_Q), options, key, why, 'State the view', EACH, notes, scored=True,
                qtext=plain(text) + ' ' + VIEW_Q)


def resp_item(sid, one, two_, key, why, notes):
    return pick(sid, two(one, two_) + RESP_Q, RESP, key, why, 'Name the response', PARTIAL if key == 'Agrees in part' else RESPOND, notes, scored=True,
                qtext=two_plain(one, two_) + ' The author of Text 2 ...')


def who_item(sid, statement, key, why, notes):
    return pick(sid, '<span class="pv"><span class="tx-k">Statement:</span> %s</span>%s' % (statement, WHO_Q), WHO, key, why, 'Both or one', AGREE, notes, scored=True,
                qtext='Statement: %s %s' % (plain(statement), WHO_Q))


def rel_item(sid, one, two_, key, why, notes):
    return pick(sid, two(one, two_) + REL_Q, REL, key, why, 'Name the relationship', RELATE, notes, scored=True,
                qtext=two_plain(one, two_) + ' ' + REL_Q)


def diff_item(sid, one, two_, options, key, why, notes):
    return pick(sid, two(one, two_) + DIFF_Q, options, key, why, 'Find the difference', DIFFER, notes, scored=True,
                qtext=two_plain(one, two_) + ' The two texts differ about ...')


PHONES_1 = 'Our school should ban phones during the school day. Students who keep a phone on the desk check it every few minutes, and each check breaks their attention. Lessons would go better without phones in the room.'
PHONES_2 = 'Phones do pull attention away from lessons. A ban, though, would take away a tool that many classes use: students look up words, photograph the board and time their experiments. The school should set rules for when phones may be out, not ban them.'
MARKET_1 = 'The Saturday market should move from the square to the fairground. The square holds only forty stalls, and every week farmers are turned away. The fairground has room for a hundred.'
MARKET_2 = 'The market has outgrown the square, and something has to change. But the fairground is two miles from the center of town, and most shoppers come on foot. Closing Bridge Street on Saturdays would give the market room to spread without moving it.'


def tab_skill():
    A = ''.join([
        view_item('skA1', 'Some coaches say that young athletes should pick one sport early and stay with it. The records of one youth league point the other way. Its players who tried several sports as children were hurt less often and stayed in the league longer.',
                  ['Young athletes should choose one sport early.', 'Children do better when they play several sports.', 'Coaches cause most of the injuries in youth sports.'],
                  'Children do better when they play several sports.',
                  'The author reports what some coaches say, then writes that the records <em>point the other way</em>. The author\'s view comes after that turn.',
                  {'Young athletes should choose one sport early.': ('author', 'This is what <em>some coaches</em> say. The author reports it and then gives evidence against it.'),
                   'Coaches cause most of the injuries in youth sports.': ('notin', 'The text says that players of several sports were hurt less often. It does not blame coaches for injuries.')}),
        view_item('skA2', 'It is tempting to think that a bigger library is a better one. What matters more is whether readers can find what they came for. A small library with a good catalog serves its readers better than a huge one without a catalog.',
                  ['A library should be judged mainly by the number of books it holds.', 'Small libraries ought to buy more books.', 'A good library is one where readers can find things.'],
                  'A good library is one where readers can find things.',
                  '<em>It is tempting to think</em> introduces a view the author is about to set aside. <em>What matters more</em> introduces the author\'s own.',
                  {'A library should be judged mainly by the number of books it holds.': ('author', 'This is the tempting view that the author names in order to set it aside.'),
                   'Small libraries ought to buy more books.': ('notin', 'The author praises a small library with a good catalog and gives no advice about buying books.')}),
        view_item('skA3', 'Critics of the new bridge call it a waste of money, and they are right about the cost: it came in at twice the budget. But the bridge has cut the trip across the river from forty minutes to five. For the people who cross every day, it has already paid for itself.',
                  ['The bridge was worth building, though it went over budget.', 'The bridge was a waste of the town\'s money.', 'The bridge was finished for less than its budget.'],
                  'The bridge was worth building, though it went over budget.',
                  'The author grants the critics one point, the cost, and then turns with <em>But</em>. The view has both parts.',
                  {'The bridge was a waste of the town\'s money.': ('author', 'This is the view of the critics. The author agrees with them about the cost and not about the waste.'),
                   'The bridge was finished for less than its budget.': ('opp', 'The text says that the bridge came in at twice the budget.')}),
        view_item('skA4', 'My grandfather held that a garden should be dug over every spring. Most soil scientists now advise against it, and I have come to agree with them. Digging breaks up the threads of fungus that feed plant roots and brings buried weed seeds to the surface.',
                  ['Yearly digging does a garden more harm than good.', 'Digging a garden every spring improves the soil.', 'Weeds grow only in soil that has been dug.'],
                  'Yearly digging does a garden more harm than good.',
                  'The author reports the grandfather\'s rule, then agrees with the soil scientists and gives their reasons.',
                  {'Digging a garden every spring improves the soil.': ('author', 'This is the grandfather\'s view. The author has come to agree with the scientists who advise against it.'),
                   'Weeds grow only in soil that has been dug.': ('strong', 'The text says that digging brings weed seeds to the surface. <em>Only</em> goes much further than that.')}),
        view_item('skA5', 'According to the mayor, the town\'s new parking fees have driven shoppers away from Main Street. The shop owners tell a different story, and their sales records support them: receipts on Main Street rose in each month after the fees began.',
                  ['The parking fees have hurt the shops on Main Street.', 'The mayor should end the parking fees at once.', 'The parking fees have not driven shoppers away.'],
                  'The parking fees have not driven shoppers away.',
                  'The author reports the mayor\'s claim and then the shop owners\' story, and adds that the sales records support the shop owners.',
                  {'The parking fees have hurt the shops on Main Street.': ('author', 'This is the mayor\'s claim. The author sets the sales records against it.'),
                   'The mayor should end the parking fees at once.': ('notin', 'The text says nothing about what the mayor should do. If receipts rose, there is no case here for ending the fees.')}),
        view_item('skA6', 'Visitors to the museum often assume that the largest painting in a room is the most valuable. The guides know better. In the first gallery, the small portrait by the door is worth more than every other painting in the room together.',
                  ['The largest painting in a room is usually worth the most.', 'The size of a painting does not show what it is worth.', 'Small paintings are always worth more than large ones.'],
                  'The size of a painting does not show what it is worth.',
                  '<em>The guides know better</em> tells you that the author agrees with the guides against what visitors assume.',
                  {'The largest painting in a room is usually worth the most.': ('author', 'This is what visitors <em>often assume</em>. The author says that the guides know better.'),
                   'Small paintings are always worth more than large ones.': ('strong', 'One small portrait is worth more than the rest of its room. <em>Always</em> turns that one case into a rule.')}),
    ])
    B = ''.join([
        resp_item('skB1', 'Schools should start later in the morning, because teenagers who sleep longer learn more.',
                  'When one district moved its first bell from 7:30 to 8:30, attendance and grades both went up.', 'Agrees',
                  'Text 2 reports a result that supports the claim: a later start, then better attendance and grades.',
                  {'Disagrees': ('opp', 'The result in Text 2 supports a later start. Nothing in it goes against the claim.'),
                   'Agrees in part': 'Look for a limit in Text 2, such as <em>but</em> or <em>only</em>. There is none here.'}),
        resp_item('skB2', 'The town\'s deer herd is no longer growing, so there is no need for a longer hunting season.',
                  'This spring\'s count found forty more deer in the herd than last spring\'s count did.', 'Disagrees',
                  'Text 1 depends on the statement that the herd is no longer growing. Text 2 reports a count that shows the herd still growing.',
                  {'Agrees': ('opp', 'Forty more deer than last spring goes against <em>no longer growing</em>.'),
                   'Agrees in part': 'Text 2 has no sentence that accepts any part of the claim. It reports one count, and the count goes against the claim.'}),
        resp_item('skB3', 'Reading on a screen is as good as reading on paper.',
                  'For short articles, readers remember as much from a screen as from paper. For long texts, they remember less.', 'Agrees in part',
                  'Text 2 accepts the claim for short articles and limits it for long texts.',
                  {'Agrees': ('strong', 'Text 2 agrees only for short articles. For long texts it reports that readers remember less from a screen.'),
                   'Disagrees': ('strong', 'Text 2 does not reject the claim. It says that the claim holds for short articles.')}),
        resp_item('skB4', 'The old oak in the square is sick and must be cut down.',
                  'The oak is sick, as anyone can see. But a tree doctor who examined it says that pruning the dead limbs would give it another twenty years.', 'Agrees in part',
                  'Text 2 grants that the oak is sick and rejects the conclusion that it must be cut down.',
                  {'Agrees': ('strong', 'Text 2 agrees about the tree\'s health. It does not agree that the tree must come down.'),
                   'Disagrees': ('strong', 'Text 2 opens by granting part of the claim: <em>The oak is sick</em>.')}),
        resp_item('skB5', 'Nobody uses the footbridge over the canal anymore, so the town should stop repairing it.',
                  'A counter on the footbridge recorded more than four hundred crossings a day last month.', 'Disagrees',
                  'Text 1 depends on the statement that nobody uses the bridge. Text 2 reports a count that shows the reverse.',
                  {'Agrees': ('opp', 'Four hundred crossings a day goes against <em>nobody uses the footbridge</em>.'),
                   'Agrees in part': 'Text 2 grants nothing. Its one fact goes against the reason that Text 1 gives.'}),
        resp_item('skB6', 'Living where a language is spoken helps people learn to speak it.',
                  'In one program, students who spent a year abroad passed the speaking test at twice the rate of students who stayed home.', 'Agrees',
                  'Text 2 gives evidence for the claim: the students who lived where the language is spoken did better at speaking it.',
                  {'Disagrees': ('opp', 'The result favors living abroad, which is what Text 1 claims.'),
                   'Agrees in part': 'Text 2 adds no limit. It reports one result, and the result supports the claim.'}),
    ])
    C = ''.join([
        sktext(pair(PHONES_1, PHONES_2)),
        who_item('skC1', 'Phones can distract students during lessons.', 'Both authors',
                 'Text 1 says that each check of a phone breaks attention. Text 2 opens by granting it: <em>Phones do pull attention away from lessons.</em>',
                 {'Only the author of Text 1': ('half', 'The author of Text 1 says it, and so does the author of Text 2, in the first sentence.'),
                  'Only the author of Text 2': ('half', 'The author of Text 2 says it, and so does the author of Text 1: each check breaks a student\'s attention.'),
                  'Neither author': ('opp', 'Both texts say it. It is the point that the two authors share.')}),
        who_item('skC2', 'The school should ban phones during the school day.', 'Only the author of Text 1',
                 'This is the first sentence of Text 1. Text 2 ends by saying that the school should set rules, <em>not ban them</em>.',
                 {'Both authors': ('author', 'The author of Text 2 argues against a ban and for rules about when phones may be out.'),
                  'Only the author of Text 2': ('author', 'This has the two authors the other way around. Text 2 argues against a ban.'),
                  'Neither author': ('opp', 'The author of Text 1 says exactly this in the first sentence.')}),
        who_item('skC3', 'Phones have uses in class that are worth keeping.', 'Only the author of Text 2',
                 'Text 2 lists the uses: looking up words, photographing the board, timing experiments. Text 1 names no use and says that lessons would go better without phones.',
                 {'Both authors': ('author', 'Text 1 mentions no use for phones in class.'),
                  'Only the author of Text 1': ('author', 'This has the two authors the other way around. The list of uses is in Text 2.'),
                  'Neither author': ('opp', 'The author of Text 2 calls the phone <em>a tool that many classes use</em>.')}),
        sktext(pair(MARKET_1, MARKET_2)),
        who_item('skC4', 'The square is too small for the market as it is now.', 'Both authors',
                 'Text 1 says that farmers are turned away every week. Text 2 says that the market <em>has outgrown the square</em>.',
                 {'Only the author of Text 1': ('half', 'The author of Text 2 agrees: the market has outgrown the square.'),
                  'Only the author of Text 2': ('half', 'The author of Text 1 agrees: the square holds only forty stalls, and farmers are turned away.'),
                  'Neither author': ('opp', 'Both authors accept this fact. They differ about what to do next.')}),
        who_item('skC5', 'The market should close for good.', 'Neither author',
                 'Both authors want the market to have more room. One would move it and the other would spread it along Bridge Street. Neither suggests closing it.',
                 {'Both authors': ('notin', 'Neither text suggests closing the market.'),
                  'Only the author of Text 1': ('notin', 'The author of Text 1 wants to move the market to a bigger place, not to close it.'),
                  'Only the author of Text 2': ('notin', 'The author of Text 2 wants to give the market more room near the square.')}),
        who_item('skC6', 'The market should stay in or near the square.', 'Only the author of Text 2',
                 'Text 2 proposes closing Bridge Street so that the market can spread <em>without moving it</em>. Text 1 wants the market at the fairground.',
                 {'Both authors': ('author', 'The author of Text 1 wants the market moved to the fairground.'),
                  'Only the author of Text 1': ('author', 'This has the two authors the other way around. Text 1 argues for the move.'),
                  'Neither author': ('opp', 'The author of Text 2 argues for exactly this.')}),
    ])
    D = ''.join([
        rel_item('skD1', 'Every autumn, the pond behind the school turns green for a few weeks.',
                 'When fallen leaves rot in still water, they feed tiny algae, and the algae multiply until the water looks green.', REL[2],
                 'Text 1 describes what happens and gives no cause. Text 2 supplies one.',
                 {REL[0]: 'Text 1 makes no claim that needs support. It reports what the pond does each autumn.',
                  REL[1]: ('opp', 'Nothing in Text 2 goes against Text 1. It gives a reason for what Text 1 describes.')}),
        rel_item('skD2', 'The new crosswalk light has made the corner of Elm Street and Third Avenue safer.',
                 'Police records show three crashes at that corner in the year before the light was installed and seven in the year after.', REL[1],
                 'Text 1 claims that the corner is safer. The records in Text 2 show more crashes after the light, which goes against the claim.',
                 {REL[0]: ('opp', 'More crashes after the light is evidence against <em>safer</em>, not for it.'),
                  REL[2]: 'Text 2 gives no cause for anything in Text 1. It gives numbers that test the claim.'}),
        rel_item('skD3', 'Students remember a lesson better when they are quizzed on it soon afterward.',
                 'In one class, students who took a short quiz after each lesson scored ten points higher on the final exam than students who only reread their notes.', REL[0],
                 'Text 1 makes a claim. Text 2 reports a result that supports it.',
                 {REL[1]: ('opp', 'The students who were quizzed did better, which is what Text 1 claims.'),
                  REL[2]: 'Text 2 does not say why quizzes help. It reports a result that fits the claim.'}),
        diff_item('skD4', 'The town\'s first school opened in 1840, in a barn on Orchard Road.',
                  'The town\'s first school opened in 1840, in the back room of the church.',
                  ['when the first school opened.', 'where the first school met.', 'whether the town had a school.'], 'where the first school met.',
                  'The two texts give the same year and different places: a barn and the back room of the church.',
                  {'when the first school opened.': ('opp', 'Both texts give the year 1840. On this point they agree.'),
                   'whether the town had a school.': ('opp', 'Both texts say that the town had a first school. On this point they agree.')}),
        diff_item('skD5', 'The river flooded last spring because of the heavy snow that winter.',
                  'The river flooded last spring because the old dam upstream gave way.',
                  ['whether the river flooded.', 'when the river flooded.', 'why the river flooded.'], 'why the river flooded.',
                  'Both texts report a flood last spring. Each gives a different cause after <em>because</em>.',
                  {'whether the river flooded.': ('opp', 'Both texts say that the river flooded.'),
                   'when the river flooded.': ('opp', 'Both texts say that it flooded last spring.')}),
        diff_item('skD6', 'Sales at the bakery fell after the highway opened, and they have never recovered.',
                  'Sales at the bakery fell after the highway opened, but within a year they were higher than before.',
                  ['what happened to sales in the end.', 'whether sales fell at first.', 'when the highway opened.'], 'what happened to sales in the end.',
                  'The two texts agree that sales fell at first. One says that they never recovered, and the other says that they rose past where they had been.',
                  {'whether sales fell at first.': ('opp', 'Both texts say that sales fell after the highway opened.'),
                   'when the highway opened.': ('notin', 'Neither text gives a date for the highway, so there is nothing here to differ about.')}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the sheet. Each item gives you feedback right away. There is no time limit here. Building comfort with keeping two views apart is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Whose View Is It?', 'Each short text reports one view and holds another. Choose the view that the author holds.', A, 0),
        setbox('B', 'Agrees, Disagrees, or Agrees in Part', 'Each item gives a claim in Text 1 and a short Text 2. Decide how the author of Text 2 responds to the claim.', B, 1),
        setbox('C', 'Would Both Agree?', 'Two pairs of texts, with three statements after each pair. For each statement, decide who would agree with it.', C, 2),
        setbox('D', 'How Do the Texts Relate?', 'The first three items ask what Text 2 does with Text 1. The last three ask you to name the point on which two texts differ.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        # 1
        rq(pair(
            'Many dog owners are sure that their pets know when they have broken a rule. In one survey, 74 percent of owners said that their dogs feel guilt. Owners point to the guilty look as proof: a dog that has stolen food or chewed a shoe lowers its head, flattens its ears and avoids its owner\'s eyes.',
            'In 2009, the researcher Alexandra Horowitz tested the guilty look. Owners told their dogs not to eat a treat and then left the room. Some dogs ate the treat, and some did not. When the owners came back, some were told, whether it was true or not, that their dog had eaten it. The look appeared most when owners scolded their dogs, and it made no difference whether the dog had eaten the treat.'),
           RESPONSE('Horowitz (Text 2)', 'the owners\' view of the guilty look'), [
            ('She would agree with it, since the dogs that ate the treat looked guiltier than the dogs that did not.', 'opp', 'Her test found the reverse: what the dog had done made no difference to the look.', 'it made no difference whether the dog had eaten the treat'),
            ('She would say that dogs do feel guilt but have no way to show it in their faces.', 'notin', 'Text 2 does not say what dogs feel. It reports when the look appears.'),
            ('She would say that the look comes from being scolded and has nothing to do with breaking a rule.', OK, 'Owners take the look as proof that a dog knows it broke a rule. In the test, the look went with scolding and not with what the dog had done.', ['Owners point to the guilty look as proof', 'The look appeared most when owners scolded their dogs']),
            ('She would say that it holds for dogs that ate the treat, but not for dogs that left the treat alone.', 'half', 'Her test found no such split. Whether the dog had eaten the treat made no difference to the look.', 'it made no difference whether the dog had eaten the treat'),
           ], RESPOND, SCI, ['Owners point to the guilty look as proof', 'The look appeared most when owners scolded their dogs'], diff='easy'),
        # 2
        rq(pair(
            'In 2010, the psychologist Daniel Kahneman and the economist Angus Deaton analyzed a large survey of Americans. People with higher incomes reported more happiness from day to day, but only up to a point. Above about $75,000 a year, more income brought no further gain in daily happiness.',
            'In 2021, the researcher Matthew Killingsworth reported results from a phone app that asked people at random moments how they felt. Among the people in his study, happiness rose with income, and it kept rising well past $75,000 a year. He found no point at which more money stopped making a difference.'),
           AGREEING('Kahneman and Deaton', 'Killingsworth'), [
            ('Above about $75,000 a year, more income does not add to daily happiness.', 'author', 'Only Kahneman and Deaton found this. Killingsworth found that happiness kept rising past that income.', 'it kept rising well past $75,000 a year'),
            ('Below about $75,000 a year, more income goes with more happiness.', OK, 'Kahneman and Deaton found that happiness rose with income up to the level where it flattened. Killingsworth found that it rose with income at every level. Below that level, the two findings match.', ['People with higher incomes reported more happiness from day to day', 'happiness rose with income']),
            ('Happiness keeps rising with income, however high the income goes.', 'author', 'Only Killingsworth found this. Kahneman and Deaton found that daily happiness leveled off.', 'more income brought no further gain in daily happiness'),
            ('Income has very little to do with how happy people say they are.', 'opp', 'Both studies found that happiness rises with income over at least part of the range.', 'happiness rose with income'),
           ], AGREE, SOC, ['People with higher incomes reported more happiness from day to day', 'happiness rose with income'], diff='medium'),
        # 3
        rq(pair(
            'Most of the smaller stones at Stonehenge, known as bluestones, match the rock of the Preseli Hills in Wales, about 150 miles away. The geologist Brian John argues that people did not carry them that far. In his view, a glacier carried the stones east long before Stonehenge was built, and the builders collected them much closer to the site.',
            'In 2015, a team of archaeologists reported that it had found the places where some of the bluestones were cut. At two rock outcrops in the Preseli Hills, the team described signs that people had quarried the stone. The stones, the team concluded, were taken from the outcrops by people and were then moved to Stonehenge by people.'),
           AGREEING('John', 'the archaeologists'), [
            ('The Preseli Hills were a source of the bluestones.', OK, 'The two sides disagree about how the stones traveled. They agree about where stones started: Text 1 says that most of them match the rock of the Preseli Hills, and the team in Text 2 found its quarries there.', ['match the rock of the Preseli Hills in Wales', 'At two rock outcrops in the Preseli Hills']),
            ('A glacier moved the bluestones most of the way to Stonehenge.', 'author', 'Only John holds this. The archaeologists concluded that people moved the stones.', 'were then moved to Stonehenge by people'),
            ('People quarried the bluestones from outcrops in Wales.', 'author', 'Only the archaeologists hold this. In John\'s view, a glacier moved the stones, not people.', 'a glacier carried the stones east'),
            ('The bluestones were set up before the larger stones were.', 'notin', 'Neither text says in what order the stones at Stonehenge were set up.'),
           ], AGREE, HIS, ['match the rock of the Preseli Hills in Wales', 'At two rock outcrops in the Preseli Hills'], diff='medium'),
        # 4
        rq(pair(
            'The paleontologist Jack Horner has argued that <em>Tyrannosaurus rex</em> was a scavenger and not a hunter. Its arms were too short to hold struggling prey, he notes, and its legs were built for walking, not for chasing. The large part of its brain given to smell would have helped it find dead animals from far away, and its teeth could crush the bones that other meat-eaters left behind.',
            'In 2013, a team led by Robert DePalma described the tail bones of a plant-eating dinosaur with the tip of a <em>Tyrannosaurus</em> tooth lodged between them. Bone had grown over the tooth, so the animal had been bitten while alive and had escaped. The find shows that <em>Tyrannosaurus</em> attacked living animals. It does not show that <em>Tyrannosaurus</em> passed up dead ones, and most paleontologists now think that it both hunted and scavenged.'),
           RESPONSE('the author of Text 2', 'Horner\'s argument'), [
            ('It is mistaken, since <em>Tyrannosaurus</em> ate only the animals that it had killed itself.', 'strong', 'Text 2 says that the animal probably scavenged as well as hunted. <em>Only</em> turns a limit on Horner\'s argument into a complete rejection.'),
            ('It is right that <em>Tyrannosaurus</em> did not hunt, but it says too little about its sense of smell.', 'opp', 'Text 2 says the reverse of the first part. Bone had grown over the tooth, so the bitten animal was alive, and the find shows an attack on a living animal.', 'the animal had been bitten while alive and had escaped'),
            ('It is right that <em>Tyrannosaurus</em> hunted, but it goes too far in saying that the animal also scavenged.', 'opp', 'This has the two parts the other way around. Horner argued that the animal scavenged, and the tooth is evidence that it hunted.', 'was a scavenger and not a hunter'),
            ('It is right that <em>Tyrannosaurus</em> ate dead animals, but it goes too far in denying that the animal hunted.', OK, 'Text 2 accepts that the animal ate dead animals and rejects the claim that it was not a hunter: it <em>both hunted and scavenged</em>.', ['was a scavenger and not a hunter', 'it both hunted and scavenged']),
           ], PARTIAL, SCI, ['was a scavenger and not a hunter', 'it both hunted and scavenged'], diff='medium'),
        # 5
        rq(pair(
            'The first printed edition of <em>Hamlet</em>, published in 1603, is far shorter than the versions printed in 1604 and 1623, and some of its best-known speeches read very differently. For much of the twentieth century, scholars explained it as a text put together from memory. An actor who had played a minor part, they proposed, wrote down what he could recall of the play, mistakes and all.',
            'The scholar Eric Sams rejected the idea that the 1603 <em>Hamlet</em> was put together from memory. He argued that it was printed from Shakespeare\'s own manuscript of an early version of the play. On this view, the short text is a first draft, and the longer versions show how Shakespeare later revised and expanded it.'),
           DIFFERENCE('the scholars', 'Sams', 'view the 1603 edition of <em>Hamlet</em>'), [
            ('The scholars hold that it is Shakespeare\'s first draft, and Sams holds that an actor wrote it down from memory.', 'author', 'This gives each side the other side\'s view. The memory account belongs to the scholars in Text 1.', 'explained it as a text put together from memory'),
            ('The scholars hold that it was printed in 1603, and Sams holds that it was printed after the longer versions.', 'notin', 'Neither text questions the date of the edition. The two sides differ about where its text came from.'),
            ('The scholars hold that it is a faulty copy of the finished play, and Sams holds that it is an earlier version of it.', OK, 'Each half matches its text. The scholars explained the edition as an actor\'s imperfect recollection, and Sams called it a first draft.', ['wrote down what he could recall of the play, mistakes and all', 'the short text is a first draft']),
            ('The scholars hold that an actor recalled it from memory, and Sams holds that Shakespeare had no hand in it.', 'half', 'The first half is right. The second is not: Sams argued that the edition came from Shakespeare\'s own manuscript.', 'printed from Shakespeare\'s own manuscript'),
           ], DIFFER, ART, ['wrote down what he could recall of the play, mistakes and all', 'the short text is a first draft'], diff='medium'),
        # 6
        rq(pair(
            'For years, the oldest known stone tools were those from Gona, in Ethiopia, which are about 2.6 million years old. The earliest fossils of our own genus, <em>Homo</em>, are only a little older. Many researchers therefore held that <u>toolmaking began with <em>Homo</em></u>: larger brains and more skillful hands, they reasoned, were what made it possible to shape stone.',
            'In 2011, a team led by Sonia Harmand found stone tools at Lomekwi, near Lake Turkana in Kenya, in a layer about 3.3 million years old. That is 700,000 years older than the tools from Gona and about half a million years older than the first known <em>Homo</em>. Whoever struck these stones belonged to an earlier group of human relatives, perhaps <em>Australopithecus</em>.'),
           UNDERLINED, [
            ('It does not fit the age of the tools found at Lomekwi.', OK, 'The tools from Lomekwi are about half a million years older than the first known <em>Homo</em>, so someone was making tools before <em>Homo</em> existed.', ['toolmaking began with Homo', 'about half a million years older than the first known Homo']),
            ('It is supported by the Lomekwi tools, which members of <em>Homo</em> made.', 'opp', 'Text 2 says that the makers belonged to an earlier group, since the tools are older than <em>Homo</em>.', 'belonged to an earlier group of human relatives'),
            ('It is right, although the first toolmakers worked in wood and not in stone.', 'notin', 'Neither text mentions tools made of wood.'),
            ('It is weakened by the Gona tools, which are older than those from Lomekwi.', 'words', 'This reuses the two place names and reverses the dates. The Lomekwi tools are the older ones, by 700,000 years.', '700,000 years older than the tools from Gona'),
           ], RESPOND, HIS, ['toolmaking began with Homo', 'about half a million years older than the first known Homo'], diff='easy'),
        # 7
        rq(pair(
            'Mammoths, giant ground sloths and dozens of other kinds of large mammals vanished from North America near the end of the last ice age. In 1966, the scientist Paul Martin proposed that hunters were the cause. The animals died out not long after skilled human hunters spread across the continent, he argued, and the timing was no accident.',
            'Hunting alone is unlikely to explain the losses. As the ice age ended, the climate of North America changed quickly, and the plants that the largest animals fed on changed with it. Many researchers now favor a combined account: herds already weakened by a changing climate could not survive the added pressure of human hunters.'),
           BOTH, [
            ('Hunting by people is enough to explain the loss of the large mammals.', 'author', 'Only Martin holds this. Text 2 opens by saying that hunting alone is unlikely to explain the losses.', 'Hunting alone is unlikely to explain the losses'),
            ('A changing climate weakened the herds of large mammals.', 'author', 'Only the author of Text 2 says this. Martin\'s explanation in Text 1 names hunters and nothing else.', 'herds already weakened by a changing climate'),
            ('The large mammals died out before people reached the continent.', 'opp', 'Both texts have human hunters on the continent while the animals were still alive.', 'not long after skilled human hunters spread across the continent'),
            ('Human hunters had a part in the disappearance of the large mammals.', OK, 'Martin made hunters the cause. Text 2 makes them one of two causes. Both give hunters a part.', ['proposed that hunters were the cause', 'could not survive the added pressure of human hunters']),
           ], AGREE, SCI, ['proposed that hunters were the cause', 'could not survive the added pressure of human hunters'], diff='medium'),
        # 8
        rq(pair(
            'Beethoven was one of the first composers to mark his music with metronome numbers, which tell performers how fast to play. Many of his numbers are so fast that musicians find them hard to believe, and most conductors take the music more slowly. A common explanation is that Beethoven\'s metronome was broken.',
            'In 2020, two researchers compared Beethoven\'s marks with the speeds in 36 recordings of his symphonies, each led by a different conductor. A damaged metronome, they found, could not account for the gap. A simpler slip could. If Beethoven read the scale from below the sliding weight and not from above it, he would have written numbers about 12 beats per minute too high.'),
           RELATION, [
            ('Text 2 offers new evidence for the explanation that Text 1 reports.', 'opp', 'The explanation in Text 1 is a broken metronome. The researchers found that a damaged metronome could not account for the gap.', 'A damaged metronome, they found, could not account for the gap'),
            ('Text 2 sets aside the explanation that Text 1 reports and offers another one.', OK, 'Text 1 reports the broken-metronome explanation. Text 2 finds that it does not fit and proposes that Beethoven misread the scale.', ['A common explanation is that Beethoven\'s metronome was broken', 'A simpler slip could']),
            ('Text 2 accepts the explanation that Text 1 reports and adds a second cause to it.', 'half', 'Text 2 does offer another cause, a misread scale. But it does not accept the first one: a damaged metronome could not account for the gap.', 'A damaged metronome, they found, could not account for the gap'),
            ('Text 2 argues that conductors should follow the marks that Text 1 describes.', 'notin', 'Text 2 gives no advice to conductors. It explains how the marks may have come to be so high.'),
           ], RELATE, ART, ['A common explanation is that Beethoven\'s metronome was broken', 'A simpler slip could'], diff='medium'),
        # 9
        rq(pair(
            'The dodo, a bird that could not fly, lived only on the island of Mauritius. Dutch sailors first described it in 1598, and the last accepted sighting came in 1662. A popular account blames the sailors\' appetites. The dodo had no fear of people and was easy to catch, the story goes, and hungry crews hunted it until none were left.',
            'People did bring about the end of the dodo, and sailors did kill dodos for food. Hunting, though, was probably not what did the most harm. No more than 50 people lived on Mauritius at any time in the 1600s. But the ships also brought pigs, rats and monkeys, which raided the dodos\' nests and competed with the birds for food. The account that blames hunters alone leaves these animals out.'),
           RESPONSE('the author of Text 2', 'the popular account'), [
            ('It is mistaken, since sailors had nothing to do with the loss of the dodo.', 'strong', 'Text 2 opens by granting that people brought about the end of the dodo. <em>Nothing</em> turns a limit into a complete rejection.'),
            ('It is right that hunting did the most harm, but it leaves out how few sailors there were.', 'opp', 'Text 2 says the reverse of the first part: hunting was probably not what did the most harm.', 'was probably not what did the most harm'),
            ('It is right that sailors hunted the dodo, but it overlooks the storms that struck the island.', 'notin', 'Neither text mentions storms. What Text 2 adds is the animals that came on the ships.'),
            ('It is right that people caused the loss, but it gives hunting too large a share of the blame.', OK, 'Text 2 grants that people brought about the end of the dodo and that sailors killed some. It then says that the animals brought on the ships probably did more harm than hunting did.', ['hungry crews hunted it until none were left', 'was probably not what did the most harm']),
           ], PARTIAL, SCI, ['hungry crews hunted it until none were left', 'was probably not what did the most harm'], diff='easy'),
        # 10
        rq(pair(
            'In 1692, several girls in Salem Village, Massachusetts, began to suffer fits and to report visions, and the Salem witch trials followed. In 1976, the researcher Linnda Caporael proposed a medical cause. Rye, she noted, can carry ergot, a fungus that produces a chemical capable of causing convulsions and hallucinations. The girls, she suggested, had eaten bread made from infected rye.',
            'Later in 1976, the psychologists Nicholas Spanos and Jack Gottlieb examined the trial records. Ergot poisoning, they pointed out, strikes whole households that share the same bread, yet in Salem only certain members of a household were affected. The girls\' fits also started and stopped on cue, in response to what was happening around them. A poison does not work that way.'),
           DESCRIBE('Spanos and Gottlieb', 'Caporael\'s proposal'), [
            ('It does not fit the pattern of who fell ill or when the fits came and went.', OK, 'Their two points are about who and when: ergot would strike whole households, and it would not start and stop on cue.', ['had eaten bread made from infected rye', 'only certain members of a household were affected', 'started and stopped on cue']),
            ('It is supported by the trial records, which show whole households falling ill.', 'opp', 'The records showed the reverse: only certain members of a household were affected.', 'only certain members of a household were affected'),
            ('It is sound, although the fungus more likely grew on wheat than on rye.', 'notin', 'Neither text mentions wheat, and the two psychologists do not call the proposal sound.'),
            ('It depends on the idea that fits can start and stop on cue.', 'author', 'The point about fits on cue is the psychologists\' own, and they use it against the proposal. It is not part of what Caporael proposed.', 'started and stopped on cue'),
           ], RESPOND, HIS, ['had eaten bread made from infected rye', 'only certain members of a household were affected', 'started and stopped on cue'], diff='medium'),
        # 11
        rq(pair(
            'In 1969, the researchers Brent Berlin and Paul Kay compared the basic color words of many languages. Languages differ in how many such words they have, but the two found that languages add them in much the same order. The pattern, they argued, points to limits that all people share and not to the habits of any one culture.',
            'Russian has two basic words where English has one: <em>goluboy</em> for lighter blues and <em>siniy</em> for darker blues. In a 2007 experiment, Russian speakers told two shades of blue apart faster when one was <em>goluboy</em> and the other <em>siniy</em> than when both had the same name. English speakers, who call all of the shades blue, showed no such difference. The words a language provides, it seems, can affect how quickly its speakers see a difference.'),
           BOTH, [
            ('The words of a language can change how quickly its speakers tell two colors apart.', 'author', 'Only Text 2 reports this. Berlin and Kay studied the words themselves and stressed what all people share.', 'can affect how quickly its speakers see a difference'),
            ('Languages add their basic color words in much the same order.', 'author', 'Only Text 1 reports this. Text 2 says nothing about the order in which color words are added.', 'languages add them in much the same order'),
            ('Languages do not all divide colors into the same set of words.', OK, 'Text 1 says that languages differ in how many basic color words they have. Text 2 gives a case: Russian has two basic words for blue where English has one.', ['Languages differ in how many such words they have', 'Russian has two basic words where English has one']),
            ('Languages have about the same number of basic color words as one another.', 'opp', 'Both texts say otherwise. The number differs from one language to another.', 'Languages differ in how many such words they have'),
           ], AGREE, SOC, ['Languages differ in how many such words they have', 'Russian has two basic words where English has one'], diff='hard'),
        # 12
        rq(pair(
            'Generations of schoolchildren learned a familiar story about Christopher Columbus. In it, the scholars who advised the Spanish court warned that his ships would sail off the edge of the world. <u>Columbus alone believed that the Earth was round</u>, the story goes, and his voyage of 1492 showed that the scholars were mistaken.',
            'Educated Europeans of the 1400s knew that the Earth is a sphere, as scholars had known since ancient times. What Columbus and his critics disputed was its size. Columbus held that Asia lay a short sail to the west. His critics said that the distance was far greater, and they were right. The tale of the flat Earth owes much to a biography of Columbus that the American writer Washington Irving published in 1828.'),
           UNDERLINED, [
            ('It is accurate, since the scholars feared that ships would sail off the edge of the world.', 'opp', 'Text 2 says that educated Europeans knew the Earth is a sphere. The fear belongs to the story, not to the scholars.', 'knew that the Earth is a sphere'),
            ('It is false, since the scholars of his day also knew that the Earth is round.', OK, 'The underlined claim is that Columbus alone believed in a round Earth. Text 2 says that educated Europeans of the 1400s all knew it.', ['Columbus alone believed that the Earth was round', 'Educated Europeans of the 1400s knew that the Earth is a sphere']),
            ('It is unfair to the scholars, who knew that the Earth is round but had no evidence for it.', 'notin', 'Text 2 does not say that the scholars lacked evidence. It says that they were right about the distance too.'),
            ('It is partly right, since Columbus judged the size of the Earth correctly.', 'opp', 'Text 2 says the reverse. The critics said that the distance was far greater than Columbus held, and they were right.', 'they were right'),
           ], RESPOND, HIS, ['Columbus alone believed that the Earth was round', 'Educated Europeans of the 1400s knew that the Earth is a sphere'], diff='medium'),
        # 13
        rq(pair(
            'The usual explanation for the giraffe\'s long neck goes back to Charles Darwin. In dry seasons, when food is scarce, a taller animal can reach leaves that others cannot. Giraffes can feed about 4.5 meters above the ground, more than twice as high as a kudu, a large antelope that lives beside them. Over many generations, the giraffes with the longest necks ate best and left the most young.',
            'In 1996, the zoologists Robert Simmons and Lue Scheepers proposed another cause. Male giraffes fight over mates by swinging their necks and striking each other with their heads, and the males with the longest, heaviest necks tend to win. On this view, the neck grew long because it served males as a weapon, and its use in feeding came second.'),
           DIFFERENCE('the usual explanation', 'Simmons and Scheepers', 'account for the giraffe\'s long neck'), [
            ('The usual explanation credits the reach for food, and Simmons and Scheepers credit the fights between males.', OK, 'Each half matches its text. Text 1 has the long neck reaching leaves that others cannot, and Text 2 has it serving males as a weapon.', ['a taller animal can reach leaves that others cannot', 'it served males as a weapon']),
            ('The usual explanation credits male fights, and Simmons and Scheepers credit the reach for food.', 'author', 'This gives each side the other side\'s view. The fights between males are the zoologists\' proposal in Text 2.', 'it served males as a weapon'),
            ('The usual explanation credits the reach for food, and Simmons and Scheepers credit the view of danger.', 'half', 'The first half is right. The second is not: Text 2 says nothing about watching for danger.', 'it served males as a weapon'),
            ('The usual explanation holds that the neck grew long slowly, and Simmons and Scheepers hold that it did not.', 'notin', 'Text 2 does not question how long the change took. The two differ about what the long neck was for.'),
           ], DIFFER, SCI, ['a taller animal can reach leaves that others cannot', 'it served males as a weapon'], diff='easy'),
        # 14
        rq(pair(
            'Nearly everyone has heard that the Inuit have a hundred words for snow. The linguist Geoffrey Pullum retold the history of the claim in a well-known essay. A 1911 book by an anthropologist had listed four words. Later writers raised the number to 50 and then to 100 without checking it. Counted by their roots, Pullum argued, the snow words of these languages are about as numerous as those of English.',
            'It is true that the famous numbers were repeated without being checked. But in 2010, the anthropologist Igor Krupnik reported what he found in dictionaries of about ten Inuit and Yupik dialects. One Yupik dialect had about 40 terms for snow, and a dialect of northern Quebec had at least 53. For sea ice, one Alaskan dialect had about 70. These languages, he concluded, do have far more words for snow and ice than English has.'),
           RESPONSE('the author of Text 2', 'Pullum\'s argument'), [
            ('It is mistaken on every point, since the dictionaries confirm the count of a hundred words for snow.', 'strong', 'Text 2 agrees that the famous numbers were never checked, and none of the counts it reports is a hundred. <em>Every</em> turns agreement in part into a complete rejection.'),
            ('It is right that the numbers were never checked, but the dictionaries support his low count.', 'half', 'The first part matches Text 2. The second does not: the dictionaries showed dozens of terms, about 40 in one dialect and at least 53 in another.', 'a dialect of northern Quebec had at least 53'),
            ('It is right that the languages are rich in snow terms, but it misreports how the claim spread.', 'opp', 'This has the two parts the other way around. Text 2 accepts Pullum\'s history of the claim and disputes his count of the words.', 'It is true that the famous numbers were repeated without being checked'),
            ('It is right about how the claim spread, but it underrates the size of the vocabulary.', OK, 'Text 2 grants that the numbers were repeated without checking, then reports counts far above what Pullum allowed.', ['about as numerous as those of English', 'It is true that the famous numbers were repeated without being checked', 'do have far more words for snow and ice than English has']),
           ], PARTIAL, SOC, ['about as numerous as those of English', 'It is true that the famous numbers were repeated without being checked', 'do have far more words for snow and ice than English has'], diff='hard'),
        # 15
        rq(pair(
            'In 2021, researchers announced that human footprints in the dried lakebed at White Sands, New Mexico, were 21,000 to 23,000 years old, far older than most evidence of people in the Americas. They had dated the seeds of a water plant found in the same layers. Critics raised an objection: plants that grow underwater can take in old carbon from the water, which can make them seem thousands of years older than they are.',
            'In 2023, the team reported two further tests of the same layers. It dated pollen from land plants, which take their carbon from the air, and it measured when grains of quartz in the layers had last been exposed to sunlight. Both methods gave ages in the range that the seeds had given.'),
           RELATION, [
            ('Text 2 reports tests that confirm the critics\' objection described in Text 1.', 'opp', 'The new tests gave the same ages as the seeds. That goes against the objection that the seeds only seemed old.', 'Both methods gave ages in the range that the seeds had given'),
            ('Text 2 reports tests that answer the objection described in Text 1.', OK, 'The objection was that water plants take in old carbon. Text 2 reports two tests that do not depend on water plants, and both agreed with the first dates.', ['plants that grow underwater can take in old carbon from the water', 'Both methods gave ages in the range that the seeds had given']),
            ('Text 2 reports tests that prove when the first people arrived in the Americas.', 'strong', 'The tests support the age of these footprints. They cannot show when the first people arrived.'),
            ('Text 2 reports tests that raise a new objection to the dates given in Text 1.', 'notin', 'Text 2 raises no objection of its own. Both of its tests gave ages in the range that the seeds had given.'),
           ], RELATE, HIS, ['plants that grow underwater can take in old carbon from the water', 'Both methods gave ages in the range that the seeds had given'], diff='medium'),
        # 16
        rq(pair(
            'Basketball players and fans believe in the hot hand: a player who has just made several shots in a row is thought to be more likely to make the next one. In 1985, three psychologists tested the idea with the shooting records of basketball players. Players were no more likely to make a shot after a string of hits than after a string of misses. The hot hand, the researchers concluded, is an illusion.',
            'In 2018, the economists Joshua Miller and Adam Sanjurjo found a flaw in the way the 1985 study counted. When a researcher looks only at the shots that follow a streak of hits, the count is biased: a player whose chance of scoring never changes will still appear to shoot worse after hits. Measured against that, shooting equally well after hits and after misses is a sign that the hot hand exists.'),
           DESCRIBE('Miller and Sanjurjo', 'the researchers\' conclusion'), [
            ('It is sound, because the players shot no better after a string of hits than after misses.', 'opp', 'The two economists found a flaw in the count. They would not call the conclusion sound.', 'found a flaw in the way the 1985 study counted'),
            ('It holds for professional players but not for people who play only for fun.', 'notin', 'Neither text compares professional players with anyone else.'),
            ('It depends on a way of counting that hides the effect the study was looking for.', OK, 'Text 2 says that the count is biased against finding streaks. Once that is allowed for, the records are evidence for a hot hand, not against one.', ['The hot hand, the researchers concluded, is an illusion', 'the count is biased']),
            ('It is mistaken, because the records show players shooting far better after a streak.', 'half', 'The two economists do call the conclusion mistaken. But the records showed players shooting equally well after hits and after misses, not far better.', 'shooting equally well after hits and after misses'),
           ], RESPOND, SOC, ['The hot hand, the researchers concluded, is an illusion', 'the count is biased'], diff='hard'),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: say what Text 1 claims, say what Text 2 claims, name the link, then match. Use <strong>Highlight</strong> to mark the sentence in each text that states its claim, and <strong>Cross out</strong> to remove the choices that fit only one of the texts. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
             + p('The timer is optional, and it starts only when you press <em>Start timer</em>. On the SAT, the Reading and Writing section gives you 64 minutes for 54 questions, a little over a minute each. A question with two texts has more to read than most, so %d minutes for these %d is a reasonable target once the method feels comfortable.' % (TIME // 60, n), 'margin-bottom:0;')),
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
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row has only a few questions, so read a low row as a pointer to what to review, not as a score. The first two rows are taught on the <strong>How Text 2 Responds</strong> tab, the third on the <strong>Where They Agree</strong> tab, and the last two on the <strong>How the Texts Relate</strong> tab. Keeping the two views apart, which every row depends on, is on the <strong>Game Plan</strong> tab.</p></div>' % (h3, h3),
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
             tip('Keep the texts apart', 'Read Text 1 and stop. Say what it claims in one sentence. Then do the same for Text 2. The claim is usually in the first sentence, the last sentence, or the two together.')
             + tip('Ask whose view it is', '<em>Many people say</em>, <em>some scholars held</em> and <em>a popular story</em> introduce a view that the author reports. Read on to see whether the author holds it.')
             + tip('Name the link yourself', 'Decide how Text 2 responds to Text 1 before you look at a single choice: it agrees, it disagrees, or it agrees in part.'), 0),
        tech('Responses and Agreement',
             tip('Respond to the claim the question names', 'When the question names or underlines one claim in Text 1, find the sentence in Text 2 that speaks to that claim.')
             + tip('Check both parts of a two-part answer', 'When Text 2 grants something and then says <em>but</em>, the answer has a part that the author accepts and a part that the author doubts. Both have to match.')
             + tip('Ask twice for agreement', 'For a statement that both authors would accept, ask whether the first author would say yes, then whether the second would. Keep it only if both would.')
             + tip('Expect a modest statement', 'What two people who disagree both accept is usually a fact that both mention, not the conclusion of either one.'), 1),
        tech('Relationships and Differences',
             tip('Say what Text 2 does with Text 1', 'It challenges a claim, supports a claim, explains something that Text 1 describes, or answers an objection.')
             + tip('Check both halves of a difference', 'A choice about a difference has one half for each text. Read each half against its own text, and make sure the views are not given to the opposite sides.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common reading mistakes on questions with two texts. Review them so you know what to check when two choices both look possible.', 'font-size:14px;color:var(--text-medium);')
             + tells([('Common mistake 1: choosing a statement that only one author holds', 'A statement can be clearly in one text and still miss, because the other author would not accept it. <strong>Check:</strong> would each author say yes?'),
                      ('Common mistake 2: taking a reported view for the author\'s own', 'Text 1 often reports what others think before it gives its own view, or gives no view of its own. <strong>Check:</strong> who is speaking in this sentence?'),
                      ('Common mistake 3: turning a limit into a rejection', 'An author who says <em>practice matters, but less than claimed</em> has not said that practice does nothing. <strong>Check:</strong> does Text 2 grant anything before its <em>but</em>?'),
                      ('Common mistake 4: answering about the whole text', 'The question may name one claim, or underline it. <strong>Check:</strong> which claim does the question ask about?')])),
        idea('<strong>One habit to keep.</strong> Before you choose, finish this sentence in your head: <em>Text 1 says ___. Text 2 says ___. So Text 2 ___ Text 1.</em> Then read the choices.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(pair(
            'Around the year 1100, Cahokia, a city of earthen mounds across the Mississippi River from where St. Louis now stands, held thousands of people. By about 1350 it was empty. A long-standing explanation blames the residents themselves: they cut down the forests on the nearby bluffs for fuel and building, and the bare slopes sent floods and mud down onto their fields.',
            'In 2021, the researcher Caitlin Rankin reported what she found when she dug beside one of Cahokia\'s mounds, in low ground where floodwater would have left its mark. The soil from the city\'s busiest centuries showed no layers of flood sediment. The ground had stayed stable until long after the people had gone.'),
           DESCRIBE('Rankin', 'the explanation presented'), [
            ('It is confirmed by the thick layers of flood sediment that she found.', 'opp', 'She found no layers of flood sediment from the years when the city was occupied.', 'showed no layers of flood sediment'),
            ('It is not supported by the soil from the years the city was full.', OK, 'The explanation has floods and mud coming down on the city. Rankin dug where those floods would have left a mark and found none.', ['the bare slopes sent floods and mud down onto their fields', 'showed no layers of flood sediment']),
            ('It overlooks the droughts that drove people away from the city.', 'notin', 'Neither text mentions drought. Text 2 tests the flood explanation and offers no other cause.'),
            ('It is right about the floods, but they came from the river and not from the slopes.', 'half', 'Rankin found no layers of flood sediment from the city\'s busiest centuries, so she would not call the explanation right about floods. Neither text mentions floods from the river.', 'showed no layers of flood sediment'),
           ], RESPOND, HIS, ['the bare slopes sent floods and mud down onto their fields', 'showed no layers of flood sediment'], diff='easy'),
        rq(pair(
            'Ask teachers whether students learn best when lessons match their learning styles, and most will say yes. In survey after survey, a large majority of educators have agreed. The idea is that each student is a visual learner, a listener or a hands-on learner, and that a lesson works best when it is delivered in the student\'s own style.',
            'People do have preferences: asked how they like to take in new material, they answer readily. But a preference is not proof of a benefit. In 2008, a panel led by the psychologist Harold Pashler looked for experiments that had assigned students at random to lessons that matched or did not match their styles and then tested what they learned. Such experiments were rare, and those that existed gave the idea little support.'),
           RESPONSE('the author of Text 2', 'the idea described'), [
            ('It is right that students have preferences, but it lacks evidence that matching them helps.', OK, 'Text 2 grants that people have preferences, then reports that the few sound experiments gave little support to the idea that matching lessons to them helps.', ['a lesson works best when it is delivered in the student\'s own style', 'People do have preferences', 'gave the idea little support']),
            ('It is mistaken from the start, since students have no preferences at all about how they learn.', 'strong', 'Text 2 opens by granting that people do have preferences.'),
            ('It is right that matching helps, but too few experiments have measured how much.', 'half', 'Text 2 does say that such experiments were rare. But those that existed gave the idea little support, so the author does not grant that matching helps.', 'gave the idea little support'),
            ('It is right that matching helps, but it assumes that students can name their own styles.', 'opp', 'This has the two parts the other way around. Text 2 says that people name their preferences readily and doubts that matching helps.', 'People do have preferences'),
           ], PARTIAL, SOC, ['a lesson works best when it is delivered in the student\'s own style', 'People do have preferences', 'gave the idea little support'], diff='medium'),
        rq(pair(
            'At Racetrack Playa, a dry lakebed in Death Valley, California, rocks slide across the flat ground and leave long tracks behind them. For decades, no one saw them move. In 1948, two geologists suggested an explanation. After rain, the floor of the lakebed turns to slick mud, and strong gusts of wind push the rocks across it.',
            'In the winter of 2013 to 2014, a team led by Richard Norris tracked rocks on the lakebed with GPS units and cameras. Rain had left a shallow pond, which froze at night into a sheet of ice a few millimeters thick. On sunny mornings the sheet broke into floating panels, and light winds drove the panels against the rocks. The rocks slid, at up to 5 meters a minute.'),
           AGREEING('the two geologists', 'Norris\'s team'), [
            ('It takes strong gusts of wind to push the rocks across the lakebed.', 'author', 'Only the two geologists say this. Norris\'s team saw light winds do the work, with ice between the wind and the rocks.', 'light winds drove the panels against the rocks'),
            ('Panels of floating ice push against the rocks and set them sliding.', 'author', 'Only Norris\'s team reports this. The explanation in Text 1 names mud and wind, not ice.', 'strong gusts of wind push the rocks across it'),
            ('The rocks slide when the lakebed is dry and the air is still.', 'opp', 'Both texts say otherwise. Each account starts with rain on the lakebed, and each has wind doing the pushing.', 'After rain'),
            ('Wind has a part in moving the rocks after rain has fallen.', OK, 'In Text 1, gusts of wind push the rocks across mud that rain has left. In Text 2, light winds drive ice that formed on a pond that rain had left. Both accounts need rain and wind.', ['strong gusts of wind push the rocks across it', 'light winds drove the panels against the rocks']),
           ], AGREE, SCI, ['strong gusts of wind push the rocks across it', 'light winds drove the panels against the rocks'], diff='medium'),
        rq(pair(
            'The Bayeux Tapestry is a strip of linen nearly 70 meters long, embroidered in wool with scenes of the Norman conquest of England in 1066. In France it was long called Queen Matilda\'s Tapestry. According to this tradition, Matilda, the wife of William the Conqueror, stitched it with the ladies of her court.',
            'Most scholars now trace the tapestry to Bishop Odo, William\'s half-brother, who built the cathedral at Bayeux where it was kept. They think that Odo ordered it in the 1070s and that English embroiderers made it, perhaps near Canterbury. Its pictures resemble the drawings in books made there, and the Latin of its captions shows traces of English.'),
           DIFFERENCE('the tradition', 'the scholars', 'account for the making of the Bayeux Tapestry'), [
            ('The tradition credits English embroiderers working for Odo, and the scholars credit Queen Matilda and her court.', 'author', 'This gives each side the other side\'s view. Matilda belongs to the tradition in Text 1.', 'stitched it with the ladies of her court'),
            ('The tradition holds that it shows the conquest of 1066, and the scholars hold that it shows a later war.', 'notin', 'Neither text has anyone questioning what the tapestry shows. The two sides differ about who made it.'),
            ('The tradition credits Queen Matilda and her court, and the scholars credit English embroiderers working for Odo.', OK, 'Each half matches its text. In the tradition, Matilda stitched it with the ladies of her court. The scholars think that Odo ordered it and that English embroiderers made it.', ['stitched it with the ladies of her court', 'English embroiderers made it']),
            ('The tradition credits Queen Matilda and her court, and the scholars credit the monks of the cathedral at Bayeux.', 'half', 'The first half is right. The second is not: the scholars think that English embroiderers made it, perhaps near Canterbury.', 'English embroiderers made it'),
           ], DIFFER, ART, ['stitched it with the ladies of her court', 'English embroiderers made it'], diff='medium'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question gives you two texts. Make it an if-then. (Shape: "If a question has two texts, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review how to work out what a text leads to, go back to ' + ext(R7, 'SAT Reading 7: Inferences'), 'font-size:14px;')
             + p('To review which finding supports or weakens a claim, go back to ' + ext(R5, 'SAT Reading 5: Textual Evidence'), 'font-size:14px;')
             + p('To review how to say what one text claims, go back to ' + ext(R3, 'SAT Reading 3: Main Idea and Details'), 'font-size:14px;')
             + p('For mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'respond': tab_respond(), 'agree': tab_agree(), 'relate': tab_relate(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
