"""SAT Reading 7: Inferences. Content only.

The fifth sheet of the reading-skills series. It covers the questions College Board groups under Inferences: the text
gives facts and stops at a blank, and the question asks which choice most logically completes it. The sheet also has
a short tab on the logic of claims (if-then, only if, and a link that is not a cause), written without formal names,
and two questions on what a story implies. Fix content here and rebuild. Do not hand-edit the generated HTML.

Texts. Every informational text is original to Learning Curve Collective. Most are about real studies, people and
events, and the facts in each were checked against sources for this build (README.md lists them and says which
details were not). The two story excerpts are word for word from works in the public domain in the United States;
LIT below names each work and the Project Gutenberg ebook it was checked against, and check_sources.py repeats the
check. The short texts in Skill Practice and the two short texts on the Game Plan tab (the gardener, the town pool)
are invented, and so are the rules and findings in Sets C and D.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, skill "inferences"). One skill per question: the rule that makes the answer
right. Every choice that is not the answer carries one mistake from rlib.MISTAKES, with the ids of the library's
mistake list (diagnostic-platform/mistakes.json): use_guide_ids() below. write_tags.py turns the items file into the
sheet's tag file. Rename a skill or a mistake in its table and nowhere else.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading7.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 7: Inferences'
FILE = 'SAT-Reading-7-Inferences.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 7 &bull; Inferences'
TIME = 1200
SOURCE = 'sat-reading-inferences'      # the sheet's name in diagnostic-platform/tags/

use_mistakes('ifthen', 'cause')
use_guide_ids()
reword('notin', 'It could be true, but no fact in the text leads to it.')
reword('noans', 'It repeats a fact the text already gave. The blank needs what follows from the facts.')
reword('strong', 'It claims more than the facts in the text show, with a word such as all, never or proves.')
reword('broad', 'It stretches a finding about one group or one case to a bigger group.')
reword('opp', 'It goes against a fact the text gives.')
reword('words', 'It reuses words from the text but says something the facts do not lead to.')

# The name a student sees -> the skill id in the skills map. All twelve are rows of My Answers.
FOLLOW, MUST = 'Follow the facts', 'Must be true'
CHAIN, TURN, RULE, LIT_SK = 'Cause and effect', 'After a turn', 'Rule out an explanation', 'What a story implies'
RESULTS, EXPLAIN, NOTSTRONG = 'What the results show', 'Explain a result', 'Not too strong'
IF, ONLY, LINK = 'If-then claims', 'Only if and requires', 'A link is not a cause'
SKILL_ORDER = [FOLLOW, MUST, CHAIN, TURN, RULE, LIT_SK, RESULTS, EXPLAIN, NOTSTRONG, IF, ONLY, LINK]
use_skills({
    FOLLOW: 'completion-follow-the-logic', MUST: 'completion-must-be-true', CHAIN: 'completion-cause-effect-chain',
    TURN: 'completion-after-contrast', RULE: 'completion-rule-out-alternative', LIT_SK: 'literary-inference-implied',
    RESULTS: 'conclusion-from-results', EXPLAIN: 'conclusion-explain-result', NOTSTRONG: 'conclusion-not-too-strong',
    IF: 'logic-if-then-allowed', ONLY: 'logic-only-if-requires', LINK: 'logic-link-not-cause',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    FOLLOW: ('gameplan', 'Game Plan'), MUST: ('gameplan', 'Game Plan'),
    CHAIN: ('argue', 'Finish the Argument'), TURN: ('argue', 'Finish the Argument'), RULE: ('argue', 'Finish the Argument'),
    LIT_SK: ('argue', 'Finish the Argument'),
    RESULTS: ('results', 'Study Results'), EXPLAIN: ('results', 'Study Results'), NOTSTRONG: ('results', 'Study Results'),
    IF: ('logic', 'If-Then Claims'), ONLY: ('logic', 'If-Then Claims'), LINK: ('logic', 'If-Then Claims'),
}
SCI, HIS, SOC, ART, FIC = 'Science', 'History', 'Social science', 'Arts', 'Fiction'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('argue', 'Finish the Argument', 'techniques'), ('results', 'Study Results', 'techniques'), ('logic', 'If-Then Claims', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R6 = SITE + 'test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html'
R5 = SITE + 'test-prep/sat/SAT-Reading-5-Textual-Evidence.html'
R3 = SITE + 'test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html'
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'

COMPLETE = 'Which choice most logically completes the text?'


def IMPLIED(who):
    return 'Based on the text, what is most likely true about %s?' % who


# The shell's footer says every passage is original. This sheet quotes two stories, so the builder swaps in this line.
FOOT_NOTE = 'All informational texts and all questions are original to Learning Curve Collective. The two story excerpts are from works in the public domain.'

# Literary sources. Each excerpt on the sheet is word for word from one of these. `gut` is the Project Gutenberg ebook
# number; `repo` and `file` say where check_sources.py reads the same ebook on the GITenberg mirror. `year` is the year
# the work first appeared as a book or in a magazine; `title` is the book the ebook reproduces.
LIT = {
    'island': dict(author='Robert Louis Stevenson', title='Treasure Island', year=1883, gut=120, repo='Treasure-Island_120', file='120.txt'),
    'ghost': dict(author='Oscar Wilde', title='The Canterville Ghost', year=1887, gut=14522, repo='The-Canterville-Ghost_14522', file='14522.txt'),
}


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s):
    return check(small('<strong>One way to say it:</strong> ' + s), 'Compare your sentence')


# ====================================================================== GAME PLAN
def tab_gameplan():
    kinds = tells([
        ('An argument to finish', 'The text gives facts about a subject in history, science or the arts, and its last sentence stops at a blank. The words before the blank are often <em>therefore</em>, <em>so</em> or <em>this suggests that</em>.'),
        ('A study to conclude', 'The text tells what researchers did and what they found. The blank is what the finding shows.'),
        ('A claim with a condition', 'The text states a rule with <em>if</em>, <em>only if</em> or <em>requires</em>, then gives a fact. The blank is what the rule and the fact give you together.'),
    ])
    water = txt('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. Water put down early in the morning has hours to soak into the soil before the day heats up. A gardener who wants more water to reach the roots should therefore ___')
    sort = table(('An ending', 'Do the facts make it certain?', 'Why'), [
        ('water early in the morning and not at midday.', 'Yes', 'Fact one: midday water evaporates. Fact two: morning water soaks in. Put the two together and this is what a gardener should do.'),
        ('give the plants twice as much water at midday.', 'No. It could be true.', 'More water at midday might help, or most of it might evaporate too. No fact in the text settles which.'),
        ('never water at any hour except dawn.', 'No. It is too strong.', 'The text compares morning with midday. It says nothing about the evening, and <em>never</em> rules out every other hour.'),
        ('water at midday, when the sun can warm the wet soil.', 'No. It is the opposite.', 'The text says that midday water evaporates before it reaches the roots.'),
    ], minw=600)
    pool = 'The town pool opens only when a lifeguard is on duty. This Saturday, the pool\'s only two lifeguards will be away all day at a training course. On Saturday, the pool will ___'
    demo = pick('tiG1', '<span class="pv">%s</span>Which ending do the facts lead to?' % pool,
                ['open later in the day than usual.', 'stay closed.', 'charge a lower price.'], 'stay closed.',
                'Fact one: no lifeguard, no pool. Fact two: both lifeguards are away all day. Together they leave one ending.', 'Finish the text', FOLLOW,
                {'open later in the day than usual.': ('opp', 'The lifeguards are away <em>all day</em>, so there is no later hour when one of them is on duty.'),
                 'charge a lower price.': ('notin', 'Nothing in the text is about prices. It could be true of some pool, but no fact here leads to it.')},
                qtext=plain(pool) + ' Which ending do the facts lead to?')
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('notin'), 'It could be true, but no fact in the text leads to it. The answer is not stated in the text either. The difference is that the facts leave no other way for the answer to turn out.', 'Which sentence of the text makes this certain? If you cannot point to one, set the choice aside.'),
        (mtag('strong'), 'It claims more than the facts show: <em>all</em> where the text shows <em>some</em>, <em>proves</em> where the text shows <em>suggests</em>.', 'Look for <em>all</em>, <em>never</em>, <em>only</em> and <em>proves</em>. Does the text go that far?'),
        (mtag('broad'), 'It stretches a finding about one group or one case to a bigger group.', 'Who or what does the text describe? Does the choice stay with that group?'),
        (mtag('opp'), 'It goes against a fact the text gives.', 'Reread the fact. Does the choice agree with it?'),
        (mtag('noans'), 'It repeats a fact the text already gave.', 'Is this what follows, or what you were told?'),
        (mtag('ifthen'), 'It turns an if-then statement around, or treats something that is needed as if it were enough.', 'Which side of the if-then did the text give you?'),
        (mtag('cause'), 'It treats two things that go together as if one of them caused the other.', 'Does the text say <em>causes</em>, or only <em>goes with</em>?'),
    ], minw=600, cls='lab-table')
    return ''.join([
        sec(1, 'What This Sheet Covers'),
        card(p('Reading 5 and Reading 6 gave you a claim and asked which evidence supports it. This sheet does the reverse. The text gives you the evidence, and you choose the claim that follows from it. College Board groups these questions under the name Inferences. The text ends with a blank, and the question usually reads <em>"Which choice most logically completes the text?"</em> The texts come in three kinds.')
             + kinds
             + p('An inference is a statement that the text does not make but that its facts lead to. On these questions the answer is the choice the facts make certain, or as close to certain as the text allows.', 'margin:12px 0 0;')),
        sec(2, 'The Method: Finish It First'),
        card(p('In the earlier sheets of this series, you said the answer in your own words before you read the choices. The same habit works here: finish the text yourself, then look for your ending among the choices.')
             + steps3([('List the facts', 'Read the whole text. Then say, in a few words each, the two or three facts it gives you. Most of the text is there to supply them.'),
                       ('Finish it yourself', 'Read the words just before the blank. <em>Therefore</em> and <em>this suggests that</em> ask for what the facts show. <em>Because</em> asks for a reason. <em>However</em> and <em>although</em> ask for a turn. Then finish the sentence in your own words.'),
                       ('Keep what must be true', 'Ask one question of every choice: <em>do the facts in the text make this certain?</em> A choice that only could be true is not the answer.')])
             + p('Here is the text from the Game Plans of the earlier sheets, rewritten so that it ends with a blank.', 'margin:14px 0 0;')
             + water
             + p('The facts: water put down at midday mostly evaporates, and water put down in the morning soaks in. Here are four endings and what the facts do for each one.', 'margin:12px 0 0;')
             + sort
             + p('Try it on a new text. List the facts, finish the sentence, then choose.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>Must be true, not could be true.</strong> Several choices on these questions are statements that might well be true in the world. The answer is the one that the facts in this text lead to. If you need a fact the text never gave you to make a choice work, set that choice aside.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in the earlier sheets, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. These are the labels you will see most on this sheet. The last two are new, and the If-Then Claims tab explains them.')
             + labels
             + p('Two labels from earlier sheets also appear now and then: ' + mtag('half') + ' ' + mtag('words'), 'margin:12px 0 0;font-size:14px;'), green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying the question type: an argument to finish, a study to conclude, or a claim with a condition. Finish the text in your own words before you read the choices. Then check that the facts in the text make your choice certain.'),
    ])


# ====================================================================== FINISH THE ARGUMENT
def tab_argue():
    signals = table(('Words before the blank', 'What the blank needs'), [
        ('<em>therefore, so, thus, this suggests that, implying that</em>', 'what the facts show'),
        ('<em>because, since, the reason is that</em>', 'a reason for what the text just said'),
        ('<em>however, but, although, yet</em>', 'a turn: something that goes against what came before'),
        ('<em>if &hellip; then, should, would</em>', 'a result that depends on a condition'),
    ], minw=440)
    stomata = rq(prose('Leaves take in carbon dioxide through tiny pores called stomata. In experiments, many plants that are grown in air with extra carbon dioxide produce leaves with fewer stomata. A likely reason is that when the gas is plentiful, a leaf can take in enough of it through fewer pores. The amount of carbon dioxide in the air has risen since the late 1700s. In 1987, the botanist Ian Woodward compared leaves of the same kinds of trees that had been collected and dried at different times over the previous 200 years. If trees outdoors respond as plants in experiments do, the leaves collected most recently should ___'),
                 COMPLETE, [
        ('take in carbon dioxide through pores called stomata.', 'noans', 'The first sentence already says this, and it is true of every leaf in the study. The blank needs what should be different about the newest leaves.', 'Leaves take in carbon dioxide through tiny pores called stomata'),
        ('have more stomata than the leaves collected 200 years earlier.', 'opp', 'More carbon dioxide goes with fewer stomata, and the newest leaves grew in the most carbon dioxide. This ending turns the result around.', 'produce leaves with fewer stomata'),
        ('have fewer stomata than the leaves collected 200 years earlier.', OK, 'Fact one: more carbon dioxide, fewer stomata. Fact two: carbon dioxide has risen. The newest leaves grew in the most carbon dioxide, so they should have the fewest stomata. Woodward reported that they did.', ['produce leaves with fewer stomata', 'has risen since the late 1700s']),
        ('be larger than the leaves collected 200 years earlier.', 'notin', 'Leaves may or may not have grown larger. The text gives facts about the number of pores and none about the size of a leaf.'),
    ], CHAIN, SCI, ['produce leaves with fewer stomata', 'has risen since the late 1700s'], diff='easy')
    spelling = rq(prose('English spelling can look careless. <em>Knee</em>, <em>knot</em> and <em>knight</em> all begin with a <em>k</em> that no one pronounces. Yet the letter was not always silent. When printers began to settle how English words were spelled, in the late 1400s, speakers still pronounced the <em>k</em> in these words. The sound dropped out of speech during the 1600s, and by then the printed spellings had largely settled. The silent <em>k</em> is therefore not a careless mistake but ___'),
                  COMPLETE, [
        ('a record of how the words used to be pronounced.', OK, 'The spelling was set while people still said the <em>k</em>. The sound left and the letter stayed. So the letter shows how the words once sounded.', ['speakers still pronounced the <em>k</em> in these words', 'by then the printed spellings had largely settled']),
        ('a sign that printers of the 1400s spelled words however they liked.', 'opp', 'The printers wrote a <em>k</em> because speakers said one. That is spelling by sound, not spelling at will.', 'speakers still pronounced the <em>k</em> in these words'),
        ('a letter that English speakers will begin to pronounce again.', 'notin', 'The text tells how the sound was lost. It gives no fact about what speakers will do next.'),
        ('proof that every English spelling matches an older pronunciation.', 'strong', 'The text explains one silent letter in a few words. <em>Every English spelling</em> goes much further than that.'),
    ], TURN, ART, ['speakers still pronounced the <em>k</em> in these words', 'by then the printed spellings had largely settled'], diff='medium')
    wug = rq(prose('In 1958, the psychologist Jean Berko Gleason showed young children a drawing of a small bird-like creature and told them, "This is a wug." Then she showed them a drawing of two of the creatures and asked them to finish a sentence that began, "There are two..." Most of the children said "wugs." One view of language learning holds that children pick up the forms of words by memorizing the ones they hear adults use. But <em>wug</em> was a word that Berko Gleason had made up, so no child could have heard its plural before. The children who answered "wugs" must therefore have ___'),
             COMPLETE, [
        ('heard an adult say the word "wugs" at some earlier time.', 'opp', 'The word was made up for the study, so there was no earlier time when a child could have heard it.', 'no child could have heard its plural before'),
        ('learned the plural of every English word by the age of four.', 'strong', 'The children formed one plural. That shows something about how they make plurals, not that they know every plural in the language.'),
        ('guessed the answer from the drawing of the two creatures.', 'notin', 'The drawing shows that there are two. It does not supply the ending of the word. No fact in the text says the answer was a guess.'),
        ('formed the plural by a rule and not from memory.', OK, 'There are two ways to get a plural: remember it or build it. The children could not have remembered a word they had never heard. That leaves building it by a rule.', ['children pick up the forms of words by memorizing the ones they hear adults use', 'no child could have heard its plural before']),
    ], RULE, SOC, ['children pick up the forms of words by memorizing the ones they hear adults use', 'no child could have heard its plural before'], diff='medium')
    island = rq(prose('For me, at least, there was no secret about the matter, for I was, in a way, a sharer in his alarms. He had taken me aside one day and promised me a silver fourpenny on the first of every month if I would only keep my "weather-eye open for a seafaring man with one leg" and let him know the moment he appeared. Often enough when the first of the month came round and I applied to him for my wage, he would only blow through his nose at me and stare me down, but before the week was out he was sure to think better of it, bring me my four-penny piece, and repeat his orders to look out for "the seafaring man with one leg."',
                      intro='The following text is from Robert Louis Stevenson\'s 1883 novel <em>Treasure Island</em>. Jim, the narrator, lives at an inn where an old sea captain has taken a room. The captain keeps away from other sailors, and the people at the inn wonder why.', src='island'),
                IMPLIED('the captain'), [
        ('He means to leave the inn on the day the one-legged man arrives.', 'notin', 'The text tells what the captain wants to know. It does not tell what he will do once he knows it.'),
        ('He is anxious about the possible arrival of one particular sailor.', OK, 'Jim calls the captain\'s feelings <em>alarms</em>. The captain pays for a watch, wants to hear <em>the moment</em> the man appears, and repeats the order every month. A person does that about someone whose arrival worries him.', ['a sharer in his alarms', 'let him know the moment he appeared']),
        ('He pays the narrator gladly because he enjoys the boy\'s company.', 'opp', 'When Jim asks for his wage, the captain only stares him down. He pays later, and what he wants in return is the watch.', 'he would only blow through his nose at me and stare me down'),
        ('He lost one of his legs in a fight with another sailor.', 'words', 'The man with one leg is the person the captain is watching for. The text says nothing about the captain\'s own legs.', 'a seafaring man with one leg'),
    ], LIT_SK, FIC, ['a sharer in his alarms', 'let him know the moment he appeared'], diff='medium')
    return ''.join([
        sec(1, 'Read the Words Before the Blank'),
        card(label('Concept')
             + p('Most of a completion text is there to give you facts. The last sentence starts a thought and stops. The words just before the blank tell you what kind of statement is missing.')
             + signals
             + p('Many of these texts are chains of cause and effect: one thing leads to a second, and the second leads to a third. Follow the chain one link at a time, and the blank is usually the last link.', 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(stomata, 'Argue, worked example')
             + walk(small('<strong>List the facts.</strong> More carbon dioxide in the air goes with fewer stomata on a leaf. Carbon dioxide in the air has risen for more than 200 years.')
                    + small('<strong>Finish it yourself.</strong> The words before the blank are <em>If &hellip; the leaves collected most recently should</em>. That asks for a result. The newest leaves grew in the most carbon dioxide, so they should have the fewest stomata.')
                    + small('<strong>Keep what must be true.</strong> Choice A repeats the first sentence. Choice B turns the result around. Choice D is about size, which the text never mentions. Choice C is the last link of the chain.'))),
        sec(2, 'When the Text Turns'),
        card(label('Concept')
             + p('Some texts open with a view that seems natural and then go against it with <em>yet</em>, <em>however</em> or <em>but</em>. The blank comes after the turn, so the answer agrees with the facts that follow the turn. A choice that fits the opening view is easy to pick if you stop reading early.')
             + label('Try It')
             + p('Read the text, finish the last sentence in your own words, then press <em>Show the choices</em>. Your sentence is not graded. It gives you something to compare the choices with.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(spelling, 'Argue, Try It 1', first=True, ask='The silent k is &hellip;')
             + own_words('The spelling was set while people still said the <em>k</em>. Later the sound changed and the spelling did not. So the silent letter shows how the words used to sound.'), green=True),
        sec(3, 'Ruling Out the Other Explanation'),
        card(label('Concept')
             + p('Some texts offer two ways to explain the same thing and then give a fact that does not fit one of them. Once that explanation is ruled out, the other is what remains, and the blank asks you to say so.')
             + hbox(p('<strong>Name both explanations.</strong> Before you read the choices, say what the two explanations are and which one the new fact rules out.', 'margin:0;'))
             + label('Try It') + rlesson(wug, 'Argue, Try It 2')),
        sec(4, 'When the Text Is a Story'),
        card(label('Concept')
             + p('Now and then a question asks what a story implies about a character, and the text has no blank. The method is the same. The facts are what the character says and does, and the answer is what those words and actions make very likely. Be as strict as you are with a study: a guess about what the character might do next is not something the text shows.')
             + label('Try It') + rlesson(island, 'Argue, Try It 3'), green=True),
    ])


# ====================================================================== STUDY RESULTS
def tab_results():
    parts = table(('Part of the text', 'What it tells you', 'Words that mark it'), [
        ('The question', 'what the researchers wanted to know', '<em>wanted to know, asked whether, set out to test</em>'),
        ('The method', 'what they did', '<em>placed, measured, compared, gave</em>'),
        ('The finding', 'what happened', '<em>found, observed, reported</em>, or a plain statement of the result'),
        ('The blank', 'what the finding shows', '<em>this result suggests that, the researchers concluded that</em>'),
    ], minw=600)
    wasp = rq(prose('The beewolf, a kind of digger wasp, nests in a burrow in sandy ground and leaves it again and again to hunt. The biologist Niko Tinbergen wanted to know how a returning wasp finds her own burrow among many others. While one wasp was inside, he laid a ring of pine cones around the entrance. After she had flown off, he moved the ring a short distance to one side. When the wasp came back, she landed in the middle of the ring of cones and not at the entrance she had left. This result suggests that the wasp ___'),
              COMPLETE, [
        ('finds her burrow by the objects that surround its entrance.', OK, 'The entrance stayed where it was and the cones moved. The wasp followed the cones. So what she had learned was the look of the things around the entrance.', 'she landed in the middle of the ring of cones and not at the entrance she had left'),
        ('finds her burrow by a scent that comes from the burrow itself.', 'opp', 'A scent from the burrow would have led her to the entrance. She went to the cones.', 'she landed in the middle of the ring of cones and not at the entrance she had left'),
        ('cannot find her burrow again once she has left it to hunt.', 'strong', 'She missed this once, after the cones had been moved. The text says that she leaves again and again to hunt, and nothing suggests that she is lost on an ordinary day.'),
        ('prefers to dig a new burrow wherever she finds pine cones.', 'notin', 'The wasp landed among the cones. The text does not say that she dug there, or that she likes cones.'),
    ], RESULTS, SCI, 'she landed in the middle of the ring of cones and not at the entrance she had left', diff='easy')
    wald = rq(prose('During World War II, the U.S. military studied bombers that had come back from missions and recorded where each had been hit. In an often-told account of this work, the returning planes had many bullet holes in the wings and the body and very few in the engines. That pattern was a surprise, because nothing suggested that enemy fire was aimed away from the engines. The statistician Abraham Wald pointed out that the record left out every plane that had been shot down. The most likely reason that so few of the returning planes had holes in their engines, he reasoned, was that ___'),
              COMPLETE, [
        ('enemy gunners had been trained to aim at the wings of a bomber.', 'opp', 'The text says that nothing suggested the fire was aimed away from the engines. This ending needs the fact that the text rules out.', 'nothing suggested that enemy fire was aimed away from the engines'),
        ('the engines were too small for the people recording the damage to inspect.', 'notin', 'This would explain the pattern, but no fact in the text points to it. The fact Wald added is about the planes that were missing from the record.'),
        ('planes that were hit in the engines usually did not make it back.', OK, 'Bullets should strike every part of a plane. The record covers only the planes that returned. If engine hits are missing from the record, the planes with engine hits are the ones that are missing too.', 'the record left out every plane that had been shot down'),
        ('the bombers that returned had not been fired on at all.', 'opp', 'The returning planes had many bullet holes in the wings and the body, so they had been fired on.', 'many bullet holes in the wings and the body'),
    ], EXPLAIN, HIS, 'the record left out every plane that had been shot down', diff='medium')
    magpie = rq(prose('Many chimpanzees, on seeing in a mirror that a spot of paint has been put on their forehead, will reach up and touch the spot. Researchers treat this as a sign that the animal knows the reflection is its own, and for years only a few mammals were known to pass the test. In 2008, the psychologist Helmut Prior and his colleagues tried a version of it on five magpies. They placed a colored sticker on each bird\'s throat, where the bird could see it only in a mirror. In front of a mirror, two of the five magpies scratched at the sticker. With no mirror, the birds showed almost no interest in it. These results suggest that ___'),
                COMPLETE, [
        ('every magpie can recognize its own reflection in a mirror.', 'strong', 'Two of the five birds reacted to the sticker, and three did not. <em>Every magpie</em> claims more than two birds can show.'),
        ('magpies may be smarter than chimpanzees are.', 'notin', 'The text never compares how the two animals did, and passing one test is not a measure of intelligence as a whole.'),
        ('birds of every kind can recognize themselves in a mirror.', 'broad', 'Only magpies were tested. The result tells you nothing about sparrows, owls or any other bird.'),
        ('some magpies may recognize themselves in a mirror.', OK, 'Two magpies went for the sticker when they could see it in the mirror and ignored it when they could not. That is what self-recognition predicts, and two of five supports <em>some</em>. A later study with more magpies did not get the same result, which is one more reason to keep the conclusion small.', 'two of the five magpies scratched at the sticker'),
    ], NOTSTRONG, SCI, 'two of the five magpies scratched at the sticker', diff='medium')
    return ''.join([
        sec(1, 'From a Finding to a Conclusion'),
        card(label('Concept')
             + p('Many completion texts describe a study. In Reading 5 you were given a claim and looked for the finding that supports it. Here you are given the finding and look for the claim it supports. A study text usually has four parts.')
             + parts
             + p('The conclusion has to fit the finding: the same group, the same thing measured, and the same direction. Say what happened in one plain sentence, then ask what it shows.', 'margin:12px 0 0;')
             + label('Worked Example') + rlesson(wasp, 'Results, worked example')
             + walk(small('<strong>List the facts.</strong> The entrance stayed in place. The ring of cones was moved. The wasp went to the ring.')
                    + small('<strong>Finish it yourself.</strong> The words before the blank are <em>This result suggests that the wasp</em>. She followed the cones, so she must find her burrow by what lies around it.')
                    + small('<strong>Keep what must be true.</strong> Choice B predicts that she would land at the entrance, and she did not. Choice C turns one miss into a rule. Choice D adds digging, which the text never mentions. Choice A says what the result shows and no more.'))),
        sec(2, 'When a Result Is a Surprise'),
        card(label('Concept')
             + p('Some texts report a result that nobody expected, and the blank asks for the reason. Words such as <em>surprisingly</em>, <em>yet</em> and <em>the most likely reason is that</em> mark this kind. The answer has to do two things: it must explain the surprise, and it must use a fact that the text supplies. A choice can explain the result well and still use nothing from the text.')
             + label('Try It')
             + p('Read the text, finish the last sentence in your own words, then press <em>Show the choices</em>.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(wald, 'Results, Try It 1', first=True, ask='There were few holes in the engines because &hellip;')
             + own_words('A plane that was hit in the engine was likely to go down, so nobody recorded it. The planes that came back were the ones that had been hit somewhere else.'), green=True),
        sec(3, 'How Far Do the Results Go?'),
        card(label('Concept')
             + p('A finding supports a conclusion only about what was studied. Two birds out of five can show that some birds do something. They cannot show that all birds do it. A study of one school, one city or one month does not tell you about every school, every city or every year.')
             + tells([('What was studied?', 'Name the group: these five birds, this one town, these 200 students. The conclusion should stay with that group or say <em>some</em>.'),
                      ('How sure is the wording?', '<em>Suggests</em>, <em>may</em> and <em>some</em> make small claims. <em>Proves</em>, <em>all</em> and <em>never</em> make large ones. Pick the claim that the finding is enough to support.')])
             + label('Try It') + rlesson(magpie, 'Results, Try It 2')),
    ])


# ====================================================================== IF-THEN CLAIMS
def tab_logic():
    rain = table(('What you learn', 'What you can say', 'Why'), [
        ('It is raining.', 'The game is canceled.', 'This is what the rule says.'),
        ('The game was <em>not</em> canceled.', 'It did not rain.', 'Rain would have canceled the game. The game went on, so there was no rain.'),
        ('The game was canceled.', 'Nothing about the rain.', 'A game can be canceled for other reasons: a flooded field, a missing referee.'),
        ('It did <em>not</em> rain.', 'Nothing about the game.', 'The rule says what rain does. It says nothing about dry days.'),
    ], minw=560)
    needs = table(('The statement', 'What it says is needed', 'What it does not say'), [
        ('A seed sprouts <em>only if</em> it has water.', 'Water. No water, no sprout.', 'That water is enough. A seed with water may still need warmth.'),
        ('Fire <em>requires</em> oxygen.', 'Oxygen. No oxygen, no fire.', 'That oxygen is enough. Air full of oxygen does not burst into flame.'),
        ('You cannot vote <em>unless</em> you are registered.', 'Being registered. Not registered, no vote.', 'That every registered person votes.'),
    ], minw=560)
    vinland = rq(prose('In 1965, Yale University announced that it owned a map of the North Atlantic that was said to have been drawn in the 1400s. The map shows part of the coast of North America, so it seemed to show that Europeans had mapped that coast before Columbus sailed. A map of that age, however, could only have been drawn with the inks of its time. In 2021, researchers at Yale reported that the ink in the map\'s lines contains a titanium compound that was first used in inks in the 1920s. The map, therefore, ___'),
                 COMPLETE, [
        ('shows that no European reached North America before Columbus did.', 'strong', 'The ink tells you about one map. It cannot tell you who did or did not cross the ocean.'),
        ('cannot have been drawn before the 1920s.', OK, 'If the map were from the 1400s, its ink would be from the 1400s. The ink holds a compound that was first used in the 1920s. So the map was drawn in the 1920s or later, about five hundred years after the date first given for it.', ['could only have been drawn with the inks of its time', 'first used in inks in the 1920s']),
        ('proves that any map without this compound dates from the 1400s.', 'ifthen', 'This turns the rule around. A map from the 1400s has no such compound, but a map with no such compound could come from any year before the 1920s, or from last week.'),
        ('was drawn by Columbus soon after his first voyage.', 'notin', 'No fact in the text connects the map to Columbus, and the ink points to a time long after him.'),
    ], IF, HIS, ['could only have been drawn with the inks of its time', 'first used in inks in the 1920s'], diff='medium')
    figs = rq(prose('The Smyrna fig ripens only if its flowers are pollinated by a tiny wasp. In the 1880s, growers in California planted thousands of Smyrna fig trees that had been raised from cuttings shipped from Turkey. The wasp did not come with them. The trees grew well in the California sun, but the growers did not yet understand what the fruit required. Until the wasp was brought to California, in 1899, the orchards ___'),
              COMPLETE, [
        ('produced ripe figs only in the warmest years.', 'notin', 'The text gives one thing that the fruit needs, the wasp, and says nothing about warm or cool years.'),
        ('ripened as many figs as the orchards in Turkey did.', 'opp', 'A fig ripens only if the wasp pollinates it, and California had no wasp. The orchards could not have matched ones that did.', 'ripens only if its flowers are pollinated by a tiny wasp'),
        ('could not ripen figs, however well the trees grew.', OK, '<em>Only if</em> names something that is needed. The wasp was needed, and the wasp was missing. So there could be no ripe figs, healthy trees or not.', ['ripens only if its flowers are pollinated by a tiny wasp', 'The wasp did not come with them']),
        ('were missing the one thing that guarantees ripe figs.', 'ifthen', 'The text says the wasp is needed. It does not say the wasp is enough, so nothing in it <em>guarantees</em> ripe figs. A fig may also need water, warmth and time.'),
    ], ONLY, SCI, ['ripens only if its flowers are pollinated by a tiny wasp', 'The wasp did not come with them'], diff='medium')
    lights = rq(prose('In 1999, a study in the journal <em>Nature</em> reported a link between light at night and poor eyesight. Children who had slept with a light on before the age of two were more likely to be nearsighted years later than children who had slept in the dark. Many readers took this to mean that the light was harming the children\'s eyes. Two studies published the next year pointed to another possibility. Nearsighted parents, they found, are more likely than other parents to leave a light on in a young child\'s room, and nearsightedness tends to run in families. The link reported in 1999, therefore, ___'),
                COMPLETE, [
        ('may come from the parents\' eyesight and not from the light.', OK, 'Nearsighted parents leave lights on more often, and they also pass nearsightedness to their children. That one fact can produce both halves of the link, with no help from the light.', ['Nearsighted parents, they found, are more likely than other parents to leave a light on', 'nearsightedness tends to run in families']),
        ('shows that sleeping with a light on damages a young child\'s eyes.', 'cause', 'This is how many readers took the study. The later studies give another reason that light and nearsightedness could go together, so the link by itself does not show a cause.'),
        ('may come from a fear of the dark in nearsighted children.', 'notin', 'The text says that parents leave the light on. It gives no fact about what the children fear or ask for.'),
        ('proves that a child\'s eyesight depends on the parents alone.', 'strong', 'The text says that nearsightedness <em>tends to</em> run in families. <em>Proves</em> and <em>alone</em> go further than that.'),
    ], LINK, SCI, ['Nearsighted parents, they found, are more likely than other parents to leave a light on', 'nearsightedness tends to run in families'], diff='medium')
    return ''.join([
        sec(1, 'What an If-Then Lets You Say'),
        card(label('Concept')
             + p('Some texts give you a rule: <em>if</em> one thing is true, <em>then</em> another is true. A rule like this lets you reason in two directions and no more. Take the rule <em>If it rains, the game is canceled.</em>')
             + rain
             + hbox(p('<strong>In short.</strong> From <em>if A, then B</em> you may say: A happened, so B happened. You may also say: B did not happen, so A did not happen. You may not say: B happened, so A happened.', 'margin:0;'))
             + p('A choice that says the third thing carries the label ' + mtag('ifthen') + ' on this sheet.', 'margin:12px 0 0;font-size:14px;')
             + label('Worked Example') + rlesson(vinland, 'Logic, worked example')
             + walk(small('<strong>List the facts.</strong> The rule: if a map was drawn in the 1400s, its ink is from the 1400s. The fact: this ink holds a compound from the 1920s.')
                    + small('<strong>Finish it yourself.</strong> The <em>then</em> part of the rule turned out to be false for this map. So the <em>if</em> part is false too: the map was not drawn in the 1400s.')
                    + small('<strong>Keep what must be true.</strong> Choice A is about voyages, which ink cannot settle. Choice C turns the rule around. Choice D adds a claim about Columbus that no fact supports. Choice B is the one statement the rule allows.'))),
        sec(2, 'Only If, Requires, Unless'),
        card(label('Concept')
             + p('<em>Only if</em>, <em>requires</em>, <em>must have</em> and <em>unless</em> each name something that is needed. Being needed is different from being enough.')
             + needs
             + p('So a statement of this kind lets you say two things. If the needed thing is missing, the result cannot happen. If the result happened, the needed thing was there. It does not let you say that the result will happen whenever the needed thing is present.', 'margin:12px 0 0;')
             + label('Try It') + rlesson(figs, 'Logic, Try It 1'), green=True),
        sec(3, 'A Link Is Not a Cause'),
        card(label('Concept')
             + p('Studies often report that two things go together: people who do more of one thing tend to have more of another. A link like that can come about in three ways.')
             + tells([('The first causes the second', 'This is the reading most people choose first.'),
                      ('The second causes the first', 'The cause and the effect may be the other way around.'),
                      ('A third thing causes both', 'On hot days, more people buy ice cream and more people go to the beach. The two rise together, and neither causes the other.')], cols=3)
             + p('Look at the verbs. <em>Is linked to</em>, <em>is associated with</em> and <em>tends to go with</em> report a link. <em>Causes</em>, <em>leads to</em>, <em>produces</em> and <em>makes</em> claim a cause. When the text gives only a link, the answer does not claim a cause. A choice that does carries the label ' + mtag('cause') + '.', 'margin:12px 0 0;')
             + label('Try It') + rlesson(lights, 'Logic, Try It 2')),
    ])


# ====================================================================== SKILL PRACTICE
SURE = ['Must be true', 'Could be true', 'Cannot be true']
NOTHING = 'Nothing follows.'


def sure_item(sid, facts, statement, key, why, notes):
    line = '<span class="pv">%s<br><strong>Statement:</strong> %s</span>Given these facts, the statement &hellip;' % (facts, statement)
    return pick(sid, line, SURE, key, why, 'Must or could', MUST, notes, scored=True,
                qtext='%s Statement: %s Given these facts, the statement ...' % (plain(facts), plain(statement)))


def finish_item(sid, text, options, key, why, skill, notes, ask='Which ending do the facts lead to?'):
    return pick(sid, '<span class="pv">%s</span>%s' % (text, ask), options, key, why, 'Finish the thought', skill, notes, scored=True,
                qtext=plain(text) + ' ' + plain(ask))


def rule_item(sid, rule, fact, options, key, why, skill, notes):
    line = '<span class="pv"><strong>Rule:</strong> %s<br><strong>Fact:</strong> %s</span>What follows?' % (rule, fact)
    return pick(sid, line, options, key, why, 'Use the rule', skill, notes, scored=True,
                qtext='Rule: %s Fact: %s What follows?' % (plain(rule), plain(fact)))


def far_item(sid, finding, options, key, why, skill, notes):
    line = '<span class="pv"><strong>Finding:</strong> %s</span>Which conclusion does the finding support?' % finding
    return pick(sid, line, options, key, why, 'Size the conclusion', skill, notes, scored=True,
                qtext='Finding: %s Which conclusion does the finding support?' % plain(finding))


def tab_skill():
    A = ''.join([
        sure_item('skA1', 'The town library is closed every Sunday. Yesterday was a Sunday.', 'The library was closed yesterday.', 'Must be true',
                  '<em>Every Sunday</em> leaves no exceptions, and yesterday was a Sunday.',
                  {'Could be true': 'It is more than possible. <em>Every Sunday</em> covers yesterday, so the facts make it certain.',
                   'Cannot be true': ('opp', 'The facts say the reverse: the library is closed on Sundays, and yesterday was one.')}),
        sure_item('skA2', 'All four of Maya\'s cousins are older than she is. Maya is sixteen.', 'Maya\'s youngest cousin is fifteen.', 'Cannot be true',
                  'Every cousin is older than Maya, so every cousin is older than sixteen. A cousin of fifteen does not fit.',
                  {'Must be true': ('opp', 'A fifteen-year-old is younger than Maya, and the facts say that all four cousins are older.'),
                   'Could be true': 'Check it against <em>all four</em>. No cousin can be younger than sixteen, so fifteen is ruled out.'}),
        sure_item('skA3', 'On most days, the bakery sells out of rye bread by 9 a.m. Leo reached the bakery at 10 a.m. today.', 'There was no rye bread left when Leo arrived.', 'Could be true',
                  '<em>Most days</em> is not every day. Today may have been one of the days when some rye was left.',
                  {'Must be true': ('strong', 'This treats <em>most days</em> as <em>every day</em>. The facts leave room for a day with rye still on the shelf.'),
                   'Cannot be true': 'It can be true. On most days the rye is gone by nine, and Leo came at ten.'}),
        sure_item('skA4', 'Only students who turned in a permission form went on the museum trip. Sam went on the trip.', 'Sam turned in a permission form.', 'Must be true',
                  'The form was needed for the trip, and Sam went. So Sam had turned in the form.',
                  {'Could be true': 'It is more than possible. Nobody went without a form, and Sam went.',
                   'Cannot be true': ('opp', 'The facts point the other way: the trip was open only to students with a form.')}),
        sure_item('skA5', 'The last ferry to the island leaves at 6 p.m., and there is no other way to get there. At 7 p.m., Ana was still on the mainland.', 'Ana reached the island at 8 p.m. that evening.', 'Cannot be true',
                  'The only way to the island had already left. From the mainland at seven, there was no way to arrive at eight.',
                  {'Must be true': ('opp', 'Ana missed the last ferry, and the facts say there is no other way across.'),
                   'Could be true': 'Look for a way she could have crossed. The facts close every one: the last ferry had left, and there is no other way.'}),
        sure_item('skA6', 'The three tallest students in a class of thirty all play basketball. Kim is the shortest student in the class.', 'Kim does not play basketball.', 'Could be true',
                  'The facts tell you about the three tallest students and nobody else. Kim may play or may not.',
                  {'Must be true': ('ifthen', 'This turns the facts around. The tallest students play basketball, but that does not mean that only tall students play.'),
                   'Cannot be true': 'Nothing in the facts says that Kim plays. The statement is possible, just not certain.'}),
    ])
    B = ''.join([
        finish_item('skB1', 'The ferry cannot sail when the waves are higher than six feet, and everything the island\'s store sells arrives by ferry. During a week of eight-foot waves, the store will ___',
                    ['raise its prices.', 'receive no new goods.', 'close for the season.'], 'receive no new goods.',
                    'Eight-foot waves stop the ferry, and the ferry is the only way goods arrive. So nothing new arrives that week.', CHAIN,
                    {'raise its prices.': ('notin', 'A store that runs short might raise prices, but no fact in the text says that this one will.'),
                     'close for the season.': ('strong', 'One week without deliveries is all the text gives you. Closing for the season goes much further.')}),
        finish_item('skB2', 'When the reservoir is full, the dam opens its gates. When the gates open, the river rises and covers the footpath below the dam. Last night heavy rain filled the reservoir, so this morning the footpath is ___',
                    ['under water.', 'closed for repairs.', 'drier than usual.'], 'under water.',
                    'Follow the chain: a full reservoir opens the gates, open gates raise the river, and the risen river covers the path.', CHAIN,
                    {'closed for repairs.': ('notin', 'The text says the path is covered by the river. It says nothing about repairs.'),
                     'drier than usual.': ('opp', 'The chain ends with the river covering the path, which is the reverse of dry.')}),
        finish_item('skB3', 'Most of the shops on Main Street close at six, and by seven the street is dark. The bookstore, however, ___',
                    ['closes at six with the others.', 'sells more books than the other shops do.', 'stays open late into the evening.'], 'stays open late into the evening.',
                    '<em>However</em> sets the bookstore against the shops that close at six. So it must stay open later.', TURN,
                    {'closes at six with the others.': ('opp', 'After <em>however</em>, the bookstore has to differ from the other shops, not match them.'),
                     'sells more books than the other shops do.': ('notin', 'The text is about closing times. It gives no fact about sales.')},
                    ask='Which ending fits the word <em>however</em>?'),
        finish_item('skB4', 'Lena had planned for the hike to the top of the ridge to take the whole day. Although the trail was steeper than she expected, she ___',
                    ['reached the top before noon.', 'needed until dark to finish.', 'had never hiked before.'], 'reached the top before noon.',
                    '<em>Although</em> tells you that the steep trail did not have its usual effect. A steep trail should slow a hiker, so the ending has her finishing early.', TURN,
                    {'needed until dark to finish.': ('opp', 'A long, slow day is what a steep trail would cause. After <em>although</em>, the ending has to go against that.'),
                     'had never hiked before.': ('notin', 'Nothing in the text tells how much hiking Lena has done.')},
                    ask='Which ending fits the word <em>although</em>?'),
        finish_item('skB5', 'The kitchen light has gone out. Either the bulb has burned out or the power is off in the whole house. The lamp in the hallway still turns on, so ___',
                    ['the power is off in the whole house.', 'both the bulb and the power have failed.', 'the bulb has burned out.'], 'the bulb has burned out.',
                    'There are two explanations. A lamp that works means the house has power, which rules out one of them. The bulb is what is left.', RULE,
                    {'the power is off in the whole house.': ('opp', 'The lamp in the hallway works, so the house has power.'),
                     'both the bulb and the power have failed.': ('half', 'The bulb may have failed, but the hallway lamp shows that the power has not.')}),
        finish_item('skB6', 'A gardener\'s tomato plants are wilting. Tomato plants wilt for one of two reasons: too little water or a disease of the roots. The soil around these plants has had plenty of water all week, so the wilting ___',
                    ['comes from a disease of the roots.', 'comes from too little water in the soil.', 'will stop as soon as it rains again.'], 'comes from a disease of the roots.',
                    'Soil with plenty of water rules out the first explanation. Of the two the text gives, the root disease is the one that remains.', RULE,
                    {'comes from too little water in the soil.': ('opp', 'The soil has had plenty of water all week, so the plants have not lacked it.'),
                     'will stop as soon as it rains again.': ('opp', 'Rain would help only if the plants were short of water, and the text says that the soil has had plenty.')}),
    ])
    C = ''.join([
        rule_item('skC1', 'If the alarm is set, the red light is on.', 'The red light is off.',
                  ['The alarm is set.', 'The alarm is not set.', NOTHING], 'The alarm is not set.',
                  'A set alarm would turn the light on. The light is off, so the alarm cannot be set.', IF,
                  {'The alarm is set.': ('opp', 'A set alarm means a red light, and the light is off.'),
                   NOTHING: 'Something does follow. The <em>then</em> part of the rule is false, so the <em>if</em> part must be false too.'}),
        rule_item('skC2', 'If more than a foot of snow falls, school is closed.', 'School is closed today.',
                  ['More than a foot of snow fell.', 'Less than a foot of snow fell.', NOTHING], NOTHING,
                  'The rule says what deep snow does. It does not say that deep snow is the only thing that closes a school. A holiday or a broken furnace would close it too.', IF,
                  {'More than a foot of snow fell.': ('ifthen', 'This turns the rule around. Snow closes the school, but a closed school does not have to mean snow.'),
                   'Less than a foot of snow fell.': ('notin', 'The closed school tells you nothing about the snow in either direction.')}),
        rule_item('skC3', 'If a package weighs more than five pounds, it ships by truck.', 'This package weighs two pounds.',
                  ['It ships by truck.', 'It does not ship by truck.', NOTHING], NOTHING,
                  'The rule covers heavy packages. It says nothing about light ones, which may go by truck or some other way.', IF,
                  {'It ships by truck.': ('notin', 'The rule sends packages over five pounds by truck. This one weighs two, so the rule does not apply.'),
                   'It does not ship by truck.': ('ifthen', 'The rule says heavy packages go by truck. It does not say that light packages never do.')}),
        rule_item('skC4', 'Students go on the trip only if a parent has signed the form.', 'Rosa went on the trip.',
                  ['A parent signed Rosa\'s form.', 'No parent signed Rosa\'s form.', NOTHING], 'A parent signed Rosa\'s form.',
                  '<em>Only if</em> names something that is needed. Rosa went, so the needed thing was there.', ONLY,
                  {'No parent signed Rosa\'s form.': ('opp', 'Without a signed form, Rosa would not have gone on the trip.'),
                   NOTHING: 'Something does follow. When the result happened, whatever it needed must have been in place.'}),
        rule_item('skC5', 'Bread dough rises only if the yeast in it is alive.', 'The yeast in this dough is alive.',
                  ['The dough will rise.', 'The dough will not rise.', NOTHING], NOTHING,
                  'Live yeast is needed. The rule does not say it is enough: dough left in a cold place may not rise even with live yeast.', ONLY,
                  {'The dough will rise.': ('ifthen', 'This treats something that is needed as if it were enough. The rule only says that dough cannot rise without live yeast.'),
                   'The dough will not rise.': ('opp', 'The one thing the rule says is needed is present, so the rule gives no reason for the dough to fail.')}),
        rule_item('skC6', 'Winning the science fair requires a finished project.', 'Ty did not finish his project.',
                  ['Ty won the science fair.', NOTHING, 'Ty did not win the science fair.'], 'Ty did not win the science fair.',
                  '<em>Requires</em> names something that is needed. Ty did not have it, so the result could not happen.', ONLY,
                  {'Ty won the science fair.': ('opp', 'A win requires a finished project, and Ty did not have one.'),
                   NOTHING: 'Something does follow. When a needed thing is missing, the result cannot happen.'}),
    ])
    D = ''.join([
        far_item('skD1', 'In a survey of 200 students at one high school, most said that they study better with music on.',
                 ['Most teenagers everywhere study better when they have music on.', 'Most of the students surveyed say that music helps them study.', 'Listening to music while studying raises a student\'s grades.'],
                 'Most of the students surveyed say that music helps them study.',
                 'The finding is about what 200 students at one school said. This conclusion stays with those students and with what they said.', NOTSTRONG,
                 {'Most teenagers everywhere study better when they have music on.': ('broad', 'One school does not tell you about teenagers everywhere, and saying that you study better is not the same as doing so.'),
                  'Listening to music while studying raises a student\'s grades.': ('notin', 'Nobody measured grades. The survey asked students what they think.')}),
        far_item('skD2', 'Two of the five parrots in a study learned to open a latch after watching another parrot open it.',
                 ['Some parrots can open a latch after seeing it done.', 'All parrots learn the tasks they know by watching one another.', 'Parrots learn new tasks faster than any other kind of bird does.'],
                 'Some parrots can open a latch after seeing it done.',
                 'Two parrots did it, and that is enough to show that some can. The conclusion says what happened and stops there.', NOTSTRONG,
                 {'All parrots learn the tasks they know by watching one another.': ('strong', 'Three of the five parrots did not learn the task, so <em>all</em> is already false inside the study.'),
                  'Parrots learn new tasks faster than any other kind of bird does.': ('notin', 'No other birds were tested, and nothing was timed.')}),
        far_item('skD3', 'In its first month, a new bus route cut the average trip downtown from 40 minutes to 30.',
                 ['Every rider on the new route now reaches downtown ten minutes sooner.', 'The new route will be faster in every month to come.', 'In its first month, the new route shortened the average trip downtown.'],
                 'In its first month, the new route shortened the average trip downtown.',
                 'The finding is an average, and it covers one month. This conclusion keeps both limits.', NOTSTRONG,
                 {'Every rider on the new route now reaches downtown ten minutes sooner.': ('strong', 'An average can fall while some riders\' trips stay the same or get longer.'),
                  'The new route will be faster in every month to come.': ('strong', 'One month of data does not tell you about later months.')}),
        far_item('skD4', 'Towns with more bookstores per person also tend to have higher average incomes.',
                 ['Opening a new bookstore raises the incomes of the people in a town.', 'Bookstores and higher incomes tend to be found in the same towns.', 'People with high incomes read more books than other people do.'],
                 'Bookstores and higher incomes tend to be found in the same towns.',
                 'The finding is a link between two things. This conclusion reports the link and claims no cause.', LINK,
                 {'Opening a new bookstore raises the incomes of the people in a town.': ('cause', 'The finding does not say which one causes the other. Towns with more money may simply support more bookstores.'),
                  'People with high incomes read more books than other people do.': ('notin', 'The finding counts stores and incomes in towns. It does not say who reads what.')}),
        far_item('skD5', 'Students at one school who eat breakfast score higher, on average, on morning tests than students who skip it.',
                 ['Skipping breakfast lowers a student\'s scores on morning tests.', 'Every student who eats breakfast will do well on a morning test.', 'At this school, breakfast goes along with higher morning scores.'],
                 'At this school, breakfast goes along with higher morning scores.',
                 'The two things go together in this group. The finding does not say why, and this conclusion does not either.', LINK,
                 {'Skipping breakfast lowers a student\'s scores on morning tests.': ('cause', 'Students who eat breakfast may also sleep longer or have more time in the morning. The link does not show that the meal makes the difference.'),
                  'Every student who eats breakfast will do well on a morning test.': ('strong', '<em>On average</em> describes the group. It does not say how each student will do.')}),
        far_item('skD6', 'On days when a beach stand sells more ice cream, lifeguards at the beach rescue more swimmers. Both numbers are highest on the hottest days.',
                 ['Hot weather may explain both numbers.', 'Eating ice cream makes swimming more dangerous.', 'Rescues at the beach make people want ice cream.'],
                 'Hot weather may explain both numbers.',
                 'A hot day brings more people to the beach. More people buy ice cream, and more people swim. So a third thing can explain both numbers, and neither has to cause the other.', LINK,
                 {'Eating ice cream makes swimming more dangerous.': ('cause', 'The two numbers rise together, but the finding gives a simpler reason: both follow the heat.'),
                  'Rescues at the beach make people want ice cream.': ('cause', 'This reads the link as a cause too, with the cause and the effect the other way around.')}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the sheet. Each item gives you feedback right away. There is no time limit here. Building comfort with what a set of facts does and does not let you say is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Must Be True or Could Be True', 'Each item gives two facts and a statement. Decide whether the facts make the statement certain, leave it possible, or rule it out.', A, 0),
        setbox('B', 'Finish the Thought', 'Each short text stops at a blank. Read the words before the blank, then choose the ending that the facts lead to.', B, 1),
        setbox('C', 'Use the Rule', 'Each item gives a rule and one fact. Decide what the two give you together. Sometimes the answer is that nothing follows.', C, 2),
        setbox('D', 'How Far Does the Finding Go?', 'Each item reports one finding. Choose the conclusion that the finding supports.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        # 1
        rq(prose('In Renaissance Italy, the blue pigment ultramarine was made by grinding lapis lazuli, a stone carried to Europe from mines in what is now Afghanistan. Fine ultramarine was valued about as highly as gold, and painters used it sparingly. They often saved it for the robe of the most important figure in a picture, such as the Virgin Mary. A viewer of the time who saw a large area of ultramarine in a painting could therefore tell that ___'),
           COMPLETE, [
            ('the painter was among the best known of the time.', 'notin', 'A famous painter might have used a great deal of ultramarine, and so might an unknown one. The text ties the pigment to its cost, not to the fame of the painter.'),
            ('the blue areas of the painting were the least important parts of it.', 'opp', 'Painters saved ultramarine for the most important figure, so a blue area marked what mattered most.', 'They often saved it for the robe of the most important figure in a picture'),
            ('gold was cheaper than any pigment a painter could buy.', 'words', 'Gold comes up in the text as a measure of what ultramarine cost. The text does not compare gold with other pigments.', 'valued about as highly as gold'),
            ('a good deal of money had been spent on the picture.', OK, 'Ultramarine cost about as much as gold, and painters used little of it. A large area of it means that someone paid for a lot of a costly material.', 'Fine ultramarine was valued about as highly as gold'),
           ], FOLLOW, ART, 'Fine ultramarine was valued about as highly as gold', diff='easy'),
        # 2
        rq(prose('In April 1815, the volcano Tambora, in what is now Indonesia, erupted with enormous force. It was one of the largest eruptions in recorded history, and it sent a haze of sulfur-rich particles high into the atmosphere. Over the following months, winds carried the haze around the world, and it stayed in the upper air well into the next year. A haze of this kind reflects part of the Sun\'s light back into space before that light can warm the ground. In the summer of 1816, people in Europe and in New England ___'),
           COMPLETE, [
            ('heard the eruption from thousands of miles away.', 'notin', 'The text follows the haze, not the sound, and the summer of 1816 came more than a year after the eruption.'),
            ('lived through weather that was colder than usual.', OK, 'Follow the chain: the eruption made a haze, winds spread the haze around the world, and the haze kept some sunlight from warming the ground. Less warmth means a colder summer. 1816 is remembered as the year without a summer.', ['winds carried the haze around the world', 'reflects part of the Sun\'s light back into space']),
            ('gave up farming for the rest of the century.', 'strong', 'A cold summer would hurt that year\'s crops. Nothing in the text supports a change that lasted for decades.'),
            ('received more sunlight than in the summer before.', 'opp', 'The haze sends sunlight back into space, so less of it reached the ground.', 'reflects part of the Sun\'s light back into space'),
           ], CHAIN, HIS, ['winds carried the haze around the world', 'reflects part of the Sun\'s light back into space'], diff='easy'),
        # 3
        rq(prose('In 1935, the psychologist John Ridley Stroop gave people lists of color names printed in ink of a different color: the word <em>red</em>, for example, printed in blue ink. Their task was to say the color of the ink and to pay no attention to the word. People named the ink colors much more slowly on these lists than they did when the same colors appeared as plain squares. Since reading the words could only get in the way of the task, the delay suggests that the participants ___'),
           COMPLETE, [
            ('read the words even though they were trying not to.', OK, 'The only difference between the two lists was the words. If the words slowed people down, people must have been reading them, although the task gave them every reason not to.', 'People named the ink colors much more slowly on these lists'),
            ('named colors faster in words than in the squares.', 'opp', 'The text says the reverse: people were slower with the words than with the plain squares.', 'People named the ink colors much more slowly on these lists'),
            ('did not understand what the task asked them to do.', 'notin', 'People named the ink colors in both tasks, only more slowly in one. No fact in the text says that the instructions confused them.'),
            ('would be slowed by printed words in every kind of task.', 'strong', 'The study timed one task. <em>Every kind of task</em> turns one result into a rule about everything people do.'),
           ], RESULTS, SOC, 'People named the ink colors much more slowly on these lists', diff='medium'),
        # 4
        rq(prose('Barn owls hunt at night, and their large eyes might suggest that they find mice by sight. But experiments by the biologist Roger Payne pointed elsewhere. In a room with no light at all, an owl still struck mice as they ran across dry leaves. Then Payne had a mouse walk silently on soft foam while it pulled a rustling wad of paper behind it. The owl struck the paper and not the mouse. In complete darkness, then, a barn owl ___'),
           COMPLETE, [
            ('sees its prey as clearly as it does by day.', 'opp', 'This fits the view the text starts with. An owl that could see the mouse would not have struck the paper behind it.', 'The owl struck the paper and not the mouse'),
            ('finds its prey by the warmth of the animal\'s body.', 'opp', 'A wad of paper has no body heat, and the owl struck the paper. The mouse was the warm one.', 'The owl struck the paper and not the mouse'),
            ('finds its prey by the sounds that movement produces.', OK, 'After <em>But</em>, the text gives two results. The owl caught mice with no light, and it went for whatever rustled. Both show that it hunts by hearing.', ['In a room with no light at all, an owl still struck mice', 'The owl struck the paper and not the mouse']),
            ('hunts only on ground that is covered with dry leaves.', 'words', 'The dry leaves made the mice easy to hear in the first test. The text does not say that owls hunt nowhere else, and the second test used soft foam.', 'an owl still struck mice as they ran across dry leaves'),
           ], TURN, SCI, ['In a room with no light at all, an owl still struck mice', 'The owl struck the paper and not the mouse'], diff='medium'),
        # 5
        rq(prose('In the early 1900s, a disease called pellagra was spreading through the American South, and many doctors believed that a germ carried it from one person to the next. In 1914, the physician Joseph Goldberger visited orphanages and hospitals where the disease was common. If a germ were passing between people, he reasoned, the staff who worked beside the patients every day should have been catching it. None of the staff he observed had the disease. He also noticed that the staff ate a more varied diet than the patients did. Goldberger concluded that pellagra ___'),
           COMPLETE, [
            ('spread more quickly among the staff than among the patients.', 'opp', 'None of the staff he observed had the disease, so it was not spreading among them at all.', 'None of the staff he observed had the disease'),
            ('could be cured only by doctors who had studied germs.', 'notin', 'The text is about what causes the disease. It gives no fact about who could cure it, and Goldberger no longer thought that a germ was the cause.'),
            ('was not being passed from one person to another.', OK, 'Two explanations were possible: a germ passed between people, or something else. A germ would have reached the staff, and it did not. That rules out the germ. Goldberger went on to show that the cause was in the diet.', ['the staff who worked beside the patients every day should have been catching it', 'None of the staff he observed had the disease']),
            ('was caused by a germ found in the food that the staff ate.', 'half', 'Food is where Goldberger looked next, so that part fits. But the staff were the healthy ones, and a germ is the explanation his reasoning ruled out.', 'the staff ate a more varied diet than the patients did'),
           ], RULE, SCI, ['the staff who worked beside the patients every day should have been catching it', 'None of the staff he observed had the disease'], diff='medium'),
        # 6
        rq(prose('<em>The Federalist</em> is a set of 85 essays that argued for the U.S. Constitution, all published under one pen name. Alexander Hamilton and James Madison each later claimed to have written the same twelve. In 1964, the statisticians Frederick Mosteller and David Wallace compared how often each man used certain small words in writing known to be his. Hamilton used <em>upon</em> about three times in every thousand words, and Madison used it far less often. In the twelve disputed essays, <em>upon</em> rarely appears. On this evidence, the twelve essays ___'),
           COMPLETE, [
            ('are more likely to be by Madison than by Hamilton.', OK, 'The disputed essays use <em>upon</em> the way Madison did and not the way Hamilton did. That makes Madison the likelier author. Word counts cannot make it certain, and this choice does not claim that they do.', ['Madison used it far less often', '<em>upon</em> rarely appears']),
            ('were probably written by the two men working together.', 'notin', 'This could be true of some essays, but no fact in the text supports it. The evidence given matches one man\'s habits, not a mix of the two.'),
            ('were certainly written by Madison without any help.', 'strong', 'Counting words makes one author more likely. It cannot make him certain, and the text says nothing about whether he had help.'),
            ('are more likely to be by Hamilton than by Madison.', 'opp', 'Hamilton used <em>upon</em> often, and the disputed essays rarely use it. That fits Madison\'s habit, not Hamilton\'s.', 'In the twelve disputed essays, <em>upon</em> rarely appears'),
           ], MUST, HIS, ['Madison used it far less often', '<em>upon</em> rarely appears'], diff='medium'),
        # 7
        rq(prose('In the 1860s, the island of Ceylon, now Sri Lanka, was one of the world\'s great coffee producers. Late in that decade, a fungus called coffee leaf rust appeared on its estates. The fungus makes coffee trees drop their leaves, and a tree with few leaves bears few berries. Year after year the rust spread, and growers found no way to stop it. Tea bushes, meanwhile, are not harmed by the fungus, and they grow well in the same hills. A planter who wanted a healthy crop from that land in the 1880s therefore had good reason to ___'),
           COMPLETE, [
            ('plant coffee on more of the land than before.', 'opp', 'More coffee trees would give the rust more trees to strip, and a tree with few leaves bears few berries.', 'a tree with few leaves bears few berries'),
            ('wait a year or two for the rust to die out.', 'opp', 'The text says that the rust spread year after year and that growers found no way to stop it.', 'growers found no way to stop it'),
            ('grow tea bushes among the coffee trees as a cure.', 'words', 'Tea is in the text as a crop that the rust does not harm. Nothing says that tea bushes protect or cure coffee trees.', 'Tea bushes, meanwhile, are not harmed by the fungus'),
            ('replace the coffee trees with tea bushes.', OK, 'Follow the chain: the rust cut the coffee harvest, nothing stopped the rust, and tea grew well in the same hills without harm. Tea was the crop that would stay healthy. Many planters did switch, and the island became known for its tea.', ['growers found no way to stop it', 'Tea bushes, meanwhile, are not harmed by the fungus']),
           ], CHAIN, HIS, ['growers found no way to stop it', 'Tea bushes, meanwhile, are not harmed by the fungus'], diff='medium'),
        # 8
        rq(prose('In the ultimatum game, one player is handed a sum of money and proposes how to split it with a second player. If the second player accepts, each keeps the proposed share. If the second player refuses, neither gets anything. A player who cared only about money would accept any offer above zero, since a small amount is more than nothing. Yet in experiments, which the economist Werner G&uuml;th and his colleagues first ran in 1982, offers of less than 30 percent of the money are often refused. These results suggest that many players ___'),
           COMPLETE, [
            ('do not understand that refusing leaves them with nothing.', 'notin', 'No fact in the text says that the players misread the rules. The rules are simple, and both players know them.'),
            ('care about something besides the money they would receive.', OK, 'A player who cared only about money would take any offer above zero. Many players turn low offers down. So money is not the only thing they care about.', ['A player who cared only about money would accept any offer above zero', 'offers of less than 30 percent of the money are often refused']),
            ('care about nothing except how much money they take home.', 'opp', 'A player like that would accept every offer above zero, and many players refuse low ones.', 'offers of less than 30 percent of the money are often refused'),
            ('refuse every offer that is not an even split.', 'strong', 'The text says that offers below 30 percent are <em>often</em> refused. It does not say that every uneven offer is.'),
           ], RESULTS, SOC, ['A player who cared only about money would accept any offer above zero', 'offers of less than 30 percent of the money are often refused'], diff='medium'),
        # 9
        rq(prose('Male field crickets sing at night to attract females. On the Hawaiian island of Kauai, the song also attracts a fly whose young burrow into a singing male and kill him. By 2003, the biologist Marlene Zuk found, more than 90 percent of the males on Kauai had wings of a new shape that cannot produce a song at all. The flies rarely find these silent males. Females, however, also find mates by following a song, and yet the silent males still father young. Zuk\'s team observed that silent males tend to settle close to the few males that still sing. This behavior may explain how silent males find mates: ___'),
           COMPLETE, [
            ('they meet the females that a singing neighbor attracts.', OK, 'The surprise is that males with no song still find mates. The fact the text supplies is where they wait: beside a singer. Females walk toward the song, and the silent males are in their path.', ['Females, however, also find mates by following a song', 'silent males tend to settle close to the few males that still sing']),
            ('they sing more quietly than the flies are able to hear.', 'opp', 'These males do not sing quietly. Their wings cannot produce a song at all.', 'cannot produce a song at all'),
            ('they drive the singing males away from the females.', 'notin', 'The text says that silent males settle near singers. It does not say that they fight them or drive them off.'),
            ('they are found by females that dislike any song.', 'opp', 'The text says that females find mates by following a song.', 'Females, however, also find mates by following a song'),
           ], EXPLAIN, SCI, ['Females, however, also find mates by following a song', 'silent males tend to settle close to the few males that still sing'], diff='hard'),
        # 10
        rq(prose('In 2002, researchers at the University of Oxford gave a New Caledonian crow named Betty a straight piece of wire. A small bucket of food sat at the bottom of a tube, out of reach. No one had shown Betty how to bend wire, and she had almost no experience with it. Nine times, she bent the wire into a hook and used the hook to lift the bucket out by its handle. The study\'s other crow, a male, never bent the wire. The study shows, therefore, that ___'),
           COMPLETE, [
            ('all New Caledonian crows bend wire into hooks.', 'broad', 'One crow did this, and the other crow in the study did not. Her success does not tell you what every crow of her kind does.'),
            ('crows are better at making tools than any other bird.', 'notin', 'The study did not test any other kind of bird, so it gives nothing to compare crows with.'),
            ('Betty needed many lessons before she could bend wire.', 'opp', 'The text says that no one had shown Betty how to bend wire.', 'No one had shown Betty how to bend wire'),
            ('a crow can shape a tool without being taught how.', OK, 'Betty made a hook from wire nine times, and no one had shown her how. One crow is enough to show that a crow <em>can</em> do this. It is not enough to show that crows in general do.', ['No one had shown Betty how to bend wire', 'she bent the wire into a hook']),
           ], NOTSTRONG, SCI, ['No one had shown Betty how to bend wire', 'she bent the wire into a hook'], diff='medium'),
        # 11
        rq(prose('"My dear sir," said Mr. Otis, "I really must insist on your oiling those chains, and have brought you for that purpose a small bottle of the Tammany Rising Sun Lubricator. It is said to be completely efficacious upon one application, and there are several testimonials to that effect on the wrapper from some of our most eminent native divines. I shall leave it here for you by the bedroom candles, and will be happy to supply you with more, should you require it." With these words the United States Minister laid the bottle down on a marble table, and, closing his door, retired to rest.',
                 intro='The following text is from Oscar Wilde\'s 1887 story "The Canterville Ghost." Mr. Otis, an American diplomat, has moved with his family into an old English house that is said to be haunted. A clanking noise wakes him in the night. Outside his bedroom door he finds the ghost: an old man with eyes like burning coals, dressed in rags, with heavy chains hanging from his wrists and ankles.', src='ghost'),
           IMPLIED('Mr. Otis'), [
            ('He takes the ghost for a servant who has come to oil his door.', 'words', 'Oil is in the text, but it is Mr. Otis who offers it, and it is for the ghost\'s chains. Nothing suggests that he thinks the ghost is a servant.', 'I really must insist on your oiling those chains'),
            ('He is too frightened by the ghost to say what he thinks.', 'opp', 'He says what he thinks at once, and firmly: <em>I really must insist</em>. Then he goes back to bed.', 'I really must insist on your oiling those chains'),
            ('He treats the ghost as a noisy nuisance, not as a danger.', OK, 'The ghost looks terrifying, and Mr. Otis answers with a polite complaint about the noise and a bottle of oil. Then he closes his door and goes to sleep. A frightened man does none of that.', ['I really must insist on your oiling those chains', 'closing his door, retired to rest']),
            ('He expects the ghost to leave the house before morning.', 'opp', 'He offers to supply more oil if the ghost needs it, which is an offer to someone who is staying.', 'will be happy to supply you with more, should you require it'),
           ], LIT_SK, FIC, ['I really must insist on your oiling those chains', 'closing his door, retired to rest'], diff='medium'),
        # 12
        rq(prose('Trilobites were sea animals with hard shells, and their fossils are common in some rocks. The last trilobites died out about 252 million years ago. A layer of rock that formed with trilobites buried in it must therefore be at least that old. On a hillside, a geologist finds trilobite fossils in a layer of limestone. Other layers nearby hold no fossils at all. From the fossils alone, the geologist can conclude that ___'),
           COMPLETE, [
            ('the layers with no fossils formed after the trilobites died out.', 'ifthen', 'This turns the rule around. Trilobites in a layer mean that the layer is old. A layer with no trilobites could be old or young: plenty of old rock holds no fossils.'),
            ('the limestone formed at least 252 million years ago.', OK, 'The rule: if a layer formed with trilobites in it, it is at least 252 million years old. The fact: this limestone holds trilobites. The rule applies directly.', ['must therefore be at least that old', 'finds trilobite fossils in a layer of limestone']),
            ('the limestone is the oldest layer of rock on the hillside.', 'notin', 'The fossils give an age for the limestone. They give no age for the other layers, so nothing can be said about which is oldest.'),
            ('trilobites lived on land as well as in the sea.', 'opp', 'The text calls trilobites sea animals, and finding their fossils on a hillside today does not change where they lived.', 'Trilobites were sea animals with hard shells'),
           ], IF, SCI, ['must therefore be at least that old', 'finds trilobite fossils in a layer of limestone'], diff='easy'),
        # 13
        rq(prose('Under the U.S. Constitution, a treaty takes effect only if two thirds of the senators present approve it. In 1919, President Woodrow Wilson helped to write the Treaty of Versailles, which ended World War I and set up the League of Nations. When the Senate voted on the treaty in March 1920, 49 senators voted for it and 35 voted against it. Two thirds of those 84 votes would have been 56. So although most of the senators who voted were in favor, the treaty ___'),
           COMPLETE, [
            ('took effect, since it had more votes for than against.', 'opp', 'More votes for than against is a majority. The text says that a treaty needs two thirds, and 49 is short of 56.', 'only if two thirds of the senators present approve it'),
            ('did not receive the approval that the Constitution requires.', OK, '<em>Only if</em> names what is needed: two thirds, or 56 of 84. The treaty had 49. The needed thing was missing, so the result could not happen.', ['only if two thirds of the senators present approve it', 'Two thirds of those 84 votes would have been 56']),
            ('was opposed by two thirds of the senators who voted.', 'words', '<em>Two thirds</em> is in the text as the number a treaty needs. Only 35 of 84 senators voted against this one, which is well under half.', '35 voted against it'),
            ('would have passed if Wilson had been allowed to vote.', 'notin', 'The treaty was seven votes short, and the text says nothing about a vote for the president.'),
           ], ONLY, HIS, ['only if two thirds of the senators present approve it', 'Two thirds of those 84 votes would have been 56'], diff='medium'),
        # 14
        rq(prose('Why do zebras have stripes? One idea is that stripes keep biting flies away. In 2019, the biologist Tim Caro and his colleagues watched horseflies around zebras and horses on a farm in England. The flies circled both kinds of animal equally often, but far fewer of them landed on the zebras. Zebras and horses differ in more than their coats, however: they may smell different, and they behave differently. So the team dressed horses in cloth coats, some plain black, some plain white and some striped. The same horses got fewer landings in a striped coat than in a plain one. Because the horse under the coat was the same, the drop in landings ___'),
           COMPLETE, [
            ('shows that flies cannot see a horse in a white coat.', 'notin', 'Flies landed on horses in white coats, so the text gives no reason to think the flies could not see them.'),
            ('must come from the way that horses smell to a fly.', 'opp', 'The same horses wore each kind of coat, so their smell did not change. The landings did.', 'the horse under the coat was the same'),
            ('cannot come from a difference in smell or in behavior.', OK, 'Three explanations were possible: the stripes, the smell, or the behavior of the animal. With the same horses under every coat, smell and behavior did not differ. Only the pattern changed.', ['they may smell different, and they behave differently', 'the horse under the coat was the same']),
            ('proves that stripes serve no purpose except to stop flies.', 'strong', 'The test shows that stripes reduce landings. It does not rule out other uses for stripes.'),
           ], RULE, SCI, ['they may smell different, and they behave differently', 'the horse under the coat was the same'], diff='hard'),
        # 15
        rq(prose('In 2012, the physician Franz Messerli published a short and not entirely serious study in a leading medical journal. For 23 countries, he compared the amount of chocolate that people eat each year with the number of Nobel Prizes the country has won for every ten million people. The two numbers rose together: countries that ate more chocolate tended to have more prizes. Wealthy countries, however, can afford both to buy a great deal of chocolate and to pay for universities and research. The pattern that Messerli found, therefore, ___'),
           COMPLETE, [
            ('does not show that eating chocolate leads to prizes.', OK, 'The two numbers go together, and the text gives a third thing, wealth, that could raise both. A link with another possible reason behind it is not evidence of a cause.', 'Wealthy countries, however, can afford both'),
            ('shows that chocolate improves the work of scientists.', 'cause', 'This reads the link as a cause. The text points to wealth as a reason the two numbers could rise together.'),
            ('shows that winning a prize makes people buy chocolate.', 'cause', 'This also reads the link as a cause, with the cause and the effect the other way around. Nothing in the text supports it.'),
            ('does not appear in countries that can afford research.', 'notin', 'The text gives no fact about where the pattern is missing. It says that wealthy countries can afford both chocolate and research, which is a reason the two numbers rise together.'),
           ], LINK, SOC, 'Wealthy countries, however, can afford both', diff='medium'),
        # 16
        rq(prose('In 1900, the archaeologist Arthur Evans began to dig at Knossos, on the island of Crete, and found a great many clay tablets written in a script that no one could read. He named the script Linear B. Evans held that the people of Knossos had spoken a language of their own, unrelated to Greek, and that the tablets recorded it. In 1952, however, the architect Michael Ventris worked out what sounds the signs stood for. The words they spelled turned out to be an early form of Greek. If Ventris was right, then at the time the tablets were written, ___'),
           COMPLETE, [
            ('the people of Knossos had not yet learned to write.', 'opp', 'The tablets are writing, and they come from Knossos.', 'clay tablets written in a script'),
            ('Greek was spoken nowhere outside the island of Crete.', 'strong', 'The tablets show that Greek was used at Knossos. They cannot show where else it was or was not spoken.'),
            ('the tablets recorded a language unrelated to Greek.', 'opp', 'This is the view Evans held. After <em>however</em>, the text reports that the words were an early form of Greek.', 'an early form of Greek'),
            ('Greek was already in use at Knossos.', OK, 'After <em>however</em>, the text turns from Evans to Ventris. If the tablets spell Greek words, then whoever wrote them at Knossos was using Greek.', ['The words they spelled turned out to be an early form of Greek']),
           ], TURN, HIS, 'The words they spelled turned out to be an early form of Greek', diff='hard'),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: list the facts, finish the text in your own words, then keep the choice that the facts make certain. One question uses a story and has no blank. Use <strong>Highlight</strong> to mark the facts and the words before the blank, and <strong>Cross out</strong> to remove the choices that the facts do not lead to. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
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
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row has only one or two questions, so read a low row as a pointer to what to review, not as a score. Following the facts and keeping what must be true are taught on the <strong>Game Plan</strong> tab. Cause and effect, turns, ruling out an explanation and stories are on the <strong>Finish the Argument</strong> tab, the three kinds of study question on the <strong>Study Results</strong> tab, and the last three rows on the <strong>If-Then Claims</strong> tab.</p></div>' % (h3, h3),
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
             tip('List the facts', 'Say the two or three facts the text gives you, in a few words each. Most of the text is there to supply them.')
             + tip('Read the words before the blank', '<em>Therefore</em> asks for what the facts show. <em>Because</em> asks for a reason. <em>However</em> and <em>although</em> ask for a turn.')
             + tip('Finish it yourself', 'Say your own ending before you look at a single choice. Then look for the choice that matches it.'), 0),
        tech('Arguments and Studies',
             tip('Must be true, not could be true', 'Ask of every choice: which sentence of the text makes this certain? If you need a fact the text never gave you, set the choice aside.')
             + tip('Follow the chain one link at a time', 'In a text about causes, each fact leads to the next. The blank is usually the last link.')
             + tip('Go with the facts after the turn', 'When a text opens with one view and then says <em>however</em>, the answer agrees with what comes after.')
             + tip('Name both explanations', 'When a fact rules out one explanation, the answer is the one that remains.')
             + tip('Claim only what the finding shows', 'Two birds of five support <em>some</em>. One town supports a claim about that town. Prefer <em>suggests</em> and <em>may</em> to <em>proves</em> and <em>all</em>.'), 1),
        tech('Claims with a Condition',
             tip('Two things an if-then lets you say', 'From <em>if A, then B</em>: A happened, so B happened. B did not happen, so A did not happen. Nothing else.')
             + tip('Needed is not enough', '<em>Only if</em>, <em>requires</em> and <em>unless</em> name something that is needed. Having it does not mean that the result will happen.')
             + tip('A link is not a cause', 'When two things go together, ask whether a third thing could explain both, and whether the second could be causing the first.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common reading and reasoning mistakes on completion questions. Review them so you know what to check when two choices both look possible.', 'font-size:14px;color:var(--text-medium);')
             + tells([('Common mistake 1: choosing a statement because it sounds true', 'Several choices are things that could be true in the world. <strong>Check:</strong> which sentence of the text makes this certain?'),
                      ('Common mistake 2: going further than the facts', 'A choice with <em>all</em>, <em>never</em> or <em>proves</em> often claims more than the text shows. <strong>Check:</strong> how many cases does the text give, and how sure is its wording?'),
                      ('Common mistake 3: turning an if-then around', 'From <em>if it rains, the game is canceled</em>, a canceled game does not tell you that it rained. <strong>Check:</strong> which side of the rule did the text give you?'),
                      ('Common mistake 4: reading a link as a cause', 'Two things that rise together may share a cause. <strong>Check:</strong> does the text say <em>causes</em>, or only <em>goes with</em>?')])),
        idea('<strong>One habit to keep.</strong> Before you choose, finish this sentence in your head: <em>The facts are ___ and ___, so ___.</em> Then read the choices.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(prose('In 1991, hikers in the Alps found the frozen body of a man who had died about 5,300 years ago. Scientists who studied the body, now known as &Ouml;tzi, found pollen from the hop hornbeam tree in his gut. This tree releases its pollen in late spring and early summer. The pollen was so well preserved that it must have been fresh when &Ouml;tzi swallowed it, and he swallowed it not long before he died. Researchers concluded that &Ouml;tzi ___'),
           COMPLETE, [
            ('had spent his whole life among hop hornbeam trees.', 'strong', 'The pollen shows where he was near the end of his life. It cannot show where he spent the rest of it.'),
            ('died during the coldest weeks of an Alpine winter.', 'opp', 'Fresh hop hornbeam pollen is in the air in late spring and early summer, not in winter.', 'This tree releases its pollen in late spring and early summer'),
            ('ate hop hornbeam pollen as part of every meal.', 'notin', 'The text says that pollen was in his gut. It does not say that he ate it on purpose, or how often.'),
            ('met his death in late spring or early summer.', OK, 'Follow the chain: the pollen was fresh, fresh pollen is in the air only in late spring and early summer, and he swallowed it shortly before he died. So he died in that season.', ['This tree releases its pollen in late spring and early summer', 'he swallowed it not long before he died']),
           ], CHAIN, SCI, ['This tree releases its pollen in late spring and early summer', 'he swallowed it not long before he died'], diff='easy'),
        rq(prose('In the 1950s, the psychologist Solomon Asch asked college students to say which of three lines matched a fourth line in length. The task was easy: students who answered alone were right more than 99 percent of the time. Other students answered aloud in a group, after hearing several people give the same mistaken answer. Those people were actors working with Asch. On about a third of these trials, the students went along with the group\'s mistaken answer. These results suggest that people ___'),
           COMPLETE, [
            ('will sometimes agree with a group that is plainly mistaken.', OK, 'Alone, students almost never missed, so the task was easy. In the group they gave the group\'s mistaken answer on about a third of the trials. The difference between the two cases is the group.', ['students who answered alone were right more than 99 percent of the time', 'the students went along with the group\'s mistaken answer']),
            ('may see lines differently when other people are in the room.', 'notin', 'This could be true, but the text reports only what the students said. It gives no fact about a change in what they saw.'),
            ('give more accurate answers in a group than they do alone.', 'opp', 'Alone, the students were right more than 99 percent of the time. In the group they were often mistaken.', 'students who answered alone were right more than 99 percent of the time'),
            ('always repeat whatever answer the people sitting around them give.', 'strong', 'The students went along on about a third of the trials. On the other two thirds they did not.'),
           ], RESULTS, SOC, ['students who answered alone were right more than 99 percent of the time', 'the students went along with the group\'s mistaken answer'], diff='medium'),
        rq(prose('Every living bird has feathers, and for a long time fossil hunters assumed that the rule also ran the other way: an animal with feathers had to be a bird. Then, in 1996, a farmer in northeastern China uncovered the fossil of a small dinosaur, later named <em>Sinosauropteryx</em>. Its body had been covered in simple, hair-like feathers, yet its skeleton showed that it was not a bird. Since that discovery and others like it, most scientists have accepted that a fossil animal with feathers ___'),
           COMPLETE, [
            ('must have been a bird, since every bird has feathers.', 'ifthen', 'This turns the rule around. Every bird has feathers, but <em>Sinosauropteryx</em> shows that an animal with feathers need not be a bird.'),
            ('could not have lived at the same time as any dinosaur.', 'opp', 'The feathered animal in the text was a dinosaur.', 'the fossil of a small dinosaur'),
            ('cannot be called a bird because of its feathers alone.', OK, 'The rule is: if an animal is a bird, it has feathers. The fossil shows that the rule does not hold in reverse. Feathers alone do not tell you whether an animal was a bird.', ['Every living bird has feathers', 'yet its skeleton showed that it was not a bird']),
            ('must have been a dinosaur, as <em>Sinosauropteryx</em> was.', 'broad', 'One feathered fossil turned out to be a dinosaur. That does not make every feathered fossil a dinosaur: birds have feathers too.'),
           ], IF, SCI, ['Every living bird has feathers', 'yet its skeleton showed that it was not a bird'], diff='medium'),
        rq(prose('In 2010, the anthropologist Joseph Henrich and two colleagues looked at who takes part in psychology experiments. A large majority of the participants in studies from leading journals, they noted, came from Western, industrialized countries, where only about 12 percent of the world\'s people live. Many were college students. The authors also reviewed studies that had tested people from many societies. On tasks that ranged from judging fairness to judging the length of lines, the Western participants often scored near one end of the range. A finding that rests on Western participants alone, the authors argued, ___'),
           COMPLETE, [
            ('is certain to be false for people in every other society.', 'strong', 'The authors showed that Western participants are often unusual. That is a reason for caution, not proof that a finding fails everywhere else.'),
            ('should not be assumed to hold for people everywhere.', OK, 'The participants come from a small share of the world, and on many tasks they are not typical of it. A finding from that group may or may not hold elsewhere, so it should not be assumed to.', ['only about 12 percent of the world\'s people live', 'the Western participants often scored near one end of the range']),
            ('shows that students think alike in all countries.', 'broad', 'The text says that many participants were students in Western countries. It gives no finding about students everywhere.'),
            ('probably came from a study that was badly run.', 'notin', 'The concern is who was tested, not how well any one experiment was run.'),
           ], NOTSTRONG, SOC, ['only about 12 percent of the world\'s people live', 'the Western participants often scored near one end of the range'], diff='medium'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a text ends with a blank. Make it an if-then. (Shape: "If a text ends with a blank, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review evidence in tables and graphs, go back to ' + ext(R6, 'SAT Reading 6: Quantitative Evidence'), 'font-size:14px;')
             + p('To review which finding supports or weakens a claim, go back to ' + ext(R5, 'SAT Reading 5: Textual Evidence'), 'font-size:14px;')
             + p('To review how to find what a text says, go back to ' + ext(R3, 'SAT Reading 3: Main Idea and Details'), 'font-size:14px;')
             + p('For mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'argue': tab_argue(), 'results': tab_results(), 'logic': tab_logic(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
