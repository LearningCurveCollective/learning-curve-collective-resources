"""SAT Grammar 5: Commas 3, Every Comma Needs a Job. Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
Source pages were used for coverage and structure only (see claude/commas-series-draft.md, clusters E and F).
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *
from content_commas1 import ext, rule, tab_score, G2

TITLE = 'SAT Grammar 5: Commas 3, Every Comma Needs a Job'
FILE = 'SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 5 &bull; Commas 3'
TIME = 900
SKILL_ORDER = ['Lists and pairs', 'Describing words', 'Openers and long subjects', 'No comma needed', 'Series review']
EXTRA_JS = ['engine_choose.js', 'engine_spot.js']
EXTRA_CSS = ['extra_choose.css', 'extra_spot.css']
C1 = SITE + 'test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html'
C2 = SITE + 'test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html'
G6 = SITE + 'test-prep/sat/SAT-Grammar-6-Apostrophes.html'
G8 = SITE + 'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('lists', 'Lists and Pairs', 'techniques'), ('describe', 'Describing Words', 'techniques'),
               ('openers', 'Openers and Long Subjects', 'techniques'), ('nojob', 'Where Commas Do Not Go', 'techniques'),
               ('series', 'The Whole Series', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

CN = ['Comma', 'No comma']
OS = ['Opener: comma', 'Subject: no comma']
JOBS = ['Marks extra information', 'Joins two sentences', 'Closes an opener', 'Separates list items', 'Separates two describing words', 'No job: take it out']
JC = '<b class="jc">,</b>'


def two(lh, lbody, rh, rbody):
    def box(h, b):
        return '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>%s</strong></p>%s</div>' % (ty(h), b)
    return '<div class="two-col">%s%s</div>' % (box(lh, lbody), box(rh, rbody))


def small(s):
    return p(s, 'margin:0;font-size:14px;')


def steps3(items):
    colors = ['#5E6C39', '#DDA25E', '#8B5E3C']
    return '<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">' + ''.join(
        '<div class="beast-tile" style="border-color:%s;"><div class="beast-letter" style="background:%s;">%d</div>'
        '<div class="beast-name">%s</div><div class="beast-desc">%s</div></div>' % (colors[i], colors[i], i + 1, ty(h), ty(b))
        for i, (h, b) in enumerate(items)) + '</div>'


def job(sid, line, ans, why, scored=False):
    """Name the Job item: `line` marks the comma in question as [,]."""
    assert line.count('[,]') == 1, sid
    return choose(sid, line.replace('[,]', JC), JOBS, ans, why, 'Name the job', scored=scored, qtext=line)


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Name the job',
             'A comma marks extra information, joins two sentences, closes an opener, separates list items, or separates two describing words. If it does none of these, take it out.', 'series', 'The Whole Series'),
        rule(2, True, 'A list of three or more takes commas',
             'A comma follows each item before the last. No comma goes before the first item or after <em>and</em>.', 'lists', 'Lists and Pairs'),
        rule(3, True, 'Two things joined by <em>and</em> take no comma',
             'The exception: a complete sentence on each side. Swap the comma and <em>and</em> for a period to check.', 'lists', 'Lists and Pairs'),
        rule(4, True, 'A subject takes no comma before its verb',
             'That holds however long the subject is. An opener is different: lift it out and a complete sentence is left.', 'openers', 'Openers and Long Subjects'),
        rule(5, False, 'Describing words: try the swap',
             'If two describing words can trade places, a comma goes between them. If they cannot, no comma. No comma goes before the noun.', 'describe', 'Describing Words'),
        rule(6, False, 'Words that work together stay together',
             'No comma between a verb and what completes it, around a preposition, or around a <em>-self</em> word, unless the comma has one of the five jobs.', 'nojob', 'Where Commas Do Not Go'),
    ])


def jobs_grid():
    return tells([
        ('1. Marks extra information', '<em>The bakery<b>,</b> which opened in 1962<b>,</b> sells out of rye by noon.</em><br>Commas 1 and Commas 2.'),
        ('2. Joins two sentences', '<em>The rye sells out by noon<b>,</b> but the bagels last all day.</em><br>With <em>and</em>, <em>but</em>, <em>so</em> or another FANBOYS word. Grammar 2.'),
        ('3. Closes an opener', '<em>By noon<b>,</b> the rye is gone.</em><br>Grammar 2, reviewed here.'),
        ('4. Separates list items', '<em>The bakery sells rye<b>,</b> bagels<b>,</b> and seeded rolls.</em><br>This sheet.'),
        ('5. Separates two describing words', '<em>It is a small<b>,</b> crowded shop.</em><br>This sheet.'),
        ('No job &#10007;', '<em>The bakery on Kepler Street<b>,</b> sells out of rye by noon.</em><br>That comma does none of the five jobs, so it comes out.'),
    ], 3)


def tab_gameplan():
    demo = spot('tiG1', 'On weekends, the bakery on Kepler Street, sells rye, bagels, and seeded rolls.', 1,
                '<em>The bakery on Kepler Street</em> is the subject and <em>sells</em> is its verb. No comma separates them.',
                ['That comma closes the opener <em>On weekends</em>.', None,
                 'That comma separates the first two items in the list.', 'That comma separates the last two items in the list.'])
    return ''.join([
        sec(1, 'Where the Series Stands'),
        card(p('Commas 1 and Commas 2 were about one job: marking extra information. This sheet covers the other jobs a comma can have. Then it turns to the other half of the skill: recognizing a comma that has no job at all.')
             + p('On some questions the answer adds a comma. On others it takes one out. One question settles both: <strong>what job does this comma do?</strong>')
             + p(ext(C1, 'Open SAT Grammar 3: Commas 1') + ' ' + ext(C2, 'Open SAT Grammar 4: Commas 2'), 'margin-bottom:0;')),
        sec(2, 'Five Jobs'),
        card(p('These five jobs cover most of the commas that SAT questions ask about.') + jobs_grid()
             + p('Try it on one sentence. Three of these commas have a job. Tap the one that does not.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>If you cannot name the job, the comma does not belong.</strong> A place where a reader would pause is not a reason for a comma.', 'margin:0;')), green=True),
        sec(3, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.')
             + steps3([('Find the commas', 'Read the whole sentence. Notice where the choices put commas and where they leave them out.'),
                       ('Name the job', 'For each comma, name the job it does: extra information, two sentences, an opener, a list, or two describing words.'),
                       ('No job, no comma', 'If you cannot name a job for a comma, cross out the choices that include it.')])
             + p('The tabs come in pairs of look-alikes. <strong>Lists and Pairs</strong>: three items take commas, two do not. <strong>Describing Words</strong>: words that swap take a comma, and words that stack (each one builds on the next, as in <em>three red bricks</em>) do not. <strong>Openers and Long Subjects</strong>: an opener takes a comma, a subject does not. <strong>Where Commas Do Not Go</strong> covers the remaining places, and <strong>The Whole Series</strong> puts all three comma sheets in one table.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then name the job of each comma in the choices, and check that your answer fits the whole sentence.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(4, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> Grammar 2 taught the comma that joins two sentences and the comma after an opener. Commas 1 and 2 taught the commas around extra information. This sheet adds lists and describing words, and it reviews the rest. ' + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries')),
    ])


# ====================================================================== LISTS AND PAIRS
def tab_lists():
    K = 'Comma or no comma?'
    we = lq("Before the museum reopened, conservators cleaned the mural's ___ three cracks in the plaster, and brushed a clear varnish over the whole wall.",
            ['surface repaired', 'surface, repaired', 'surface; repaired', 'surface and, repaired'], 1, 'Lists worked example', 'List of three')
    t1 = lq('The orchard grows more than forty kinds of ___ sells most of them at its own roadside stand.',
            ['apples, and', 'apples and', 'apples and,', 'apples; and'], 1, 'Lists try it 1', 'Two verbs, one subject')
    t2 = lq('The orchard grows more than forty kinds of ___ visitors can pick most of them from August through October.',
            ['apples,', 'apples and,', 'apples and', 'apples, and'], 3, 'Lists try it 2', 'Two sentences')
    t3 = lq("The cafe's weekend menu ___ fresh bread, and three kinds of pie.",
            ['features, a daily soup,', 'features a daily soup', 'features a daily soup,', 'features a daily soup;'], 2, 'Lists try it 3', 'List of three')
    drills = ''.join([
        choose('tiL1', 'The ferry carries cars {?} and bicycles.', CN, 1,
               'Two things joined by <em>and</em>: <em>cars and bicycles</em>. No comma.', K),
        choose('tiL2', 'The ferry carries cars {?} bicycles, and freight.', CN, 0,
               'Three items, so a comma follows each item before the last: <em>cars, bicycles, and freight</em>.', K),
        choose('tiL3', 'The ferry carries cars {?} and it runs every hour.', CN, 0,
               'Try the period: <em>The ferry carries cars. It runs every hour.</em> Two sentences, so the comma belongs before <em>and</em>.', K),
        choose('tiL4', 'The ferry carries cars {?} and runs every hour.', CN, 1,
               'Try the period: <em>The ferry carries cars. Runs every hour.</em> The second part is not a sentence. Two verbs share one subject, so no comma.', K),
    ])
    return ''.join([
        sec(1, 'Three or More: Commas Between the Items'),
        card(p('A list of three or more items takes a comma after each item before the last. The items can be single words or longer phrases.')
             + txt('The bakery sells rye<b>,</b> bagels<b>,</b> and seeded rolls.', 'Ines mixes the dough<b>,</b> shapes the loaves<b>,</b> and loads the oven before sunrise.')
             + tells([
                 ('No comma before the first item', '<em>The bakery sells<b>,</b> rye, bagels, and seeded rolls.</em> &#10007;<br>That comma would split the verb from the things it sells.'),
                 ('No comma after <em>and</em>', '<em>The bakery sells rye, bagels, and<b>,</b> seeded rolls.</em> &#10007;'),
                 ('No comma after the last item', '<em>Rye, bagels, and seeded rolls<b>,</b> sell out early.</em> &#10007;<br>The list is the subject, and no comma separates a subject from its verb.'),
             ], 3)
             + idea('<strong>The comma before <em>and</em>.</strong> Some writers leave out the last comma in a list: <em>rye, bagels and seeded rolls</em>. Both versions are accepted in standard writing, so a question is unlikely to depend on that comma alone. Look at the other commas in the choices.')),
        tech('Two Joined by <em>And</em>: No Comma', label('Concept')
             + p('Two things joined by <em>and</em> or <em>or</em> take no comma between them. That holds for two nouns, two verbs, or two longer phrases.')
             + txt('The bakery sells rye and bagels.', 'Ines mixes the dough and shapes the loaves.', 'The shop is known for its dark rye and for its long lines.')
             + p('The exception comes from Grammar 2: when a complete sentence stands on each side of <em>and</em>, the comma and <em>and</em> join two sentences.')
             + two('Two sentences: comma',
                   txt('Ines mixes the dough<b>,</b> and her daughter shapes the loaves.')
                   + small('Swap the comma and <em>and</em> for a period: <em>Ines mixes the dough. Her daughter shapes the loaves.</em> Two sentences.'),
                   'Two verbs, one subject: no comma',
                   txt('Ines mixes the dough and shapes the loaves.')
                   + small('Try the period: <em>Ines mixes the dough. Shapes the loaves.</em> The second part is not a sentence.'))
             + hbox(p('<strong>The period test:</strong> when a choice puts a comma before <em>and</em> and only two things are joined, swap the comma and <em>and</em> for a period. Two complete sentences: the comma belongs. Anything else: take it out.', 'margin:0;'))
             + p(ext(G2, 'Open SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;margin:10px 0 0;'), 0),
        tech('Long List Items: Semicolons', label('Concept')
             + p('When the items in a list have commas of their own, semicolons separate the items so a reader can tell where each one ends.')
             + txt('The bakery ships to Portland, Maine<b>;</b> Albany, New York<b>;</b> and Dayton, Ohio.')
             + p('The separators match. A list uses commas between all of its items or semicolons between all of them, not a mix of the two.', 'margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the commas.</strong> The choices differ in the mark after <em>surface</em>.')
            + p('<strong>Name the job.</strong> Count what the conservators did: <em>cleaned the mural&rsquo;s surface</em>, <em>repaired three cracks in the plaster</em>, <em>brushed a clear varnish over the whole wall</em>. Three items, so this is a list, and a comma follows each item before the last.')
            + p('<strong>Mark it.</strong> The sentence already has the comma after <em>plaster</em>. The blank needs the one after <em>surface</em>: <strong>surface, repaired</strong>. A semicolon there would not match the comma after <em>plaster</em>.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Only two things are joined: <em>grows more than forty kinds of apples</em> and <em>sells most of them</em>. Try the period: <em>Sells most of them at its own roadside stand.</em> That is not a sentence, so no comma goes before <em>and</em>: <strong>apples and</strong>.'))
             + t2 + check(
            p('Try the period: <em>The orchard grows more than forty kinds of apples. Visitors can pick most of them from August through October.</em> Two sentences, so the comma goes before <em>and</em>: <strong>apples, and</strong>. A comma alone cannot join them.'))
             + t3 + check(
            p('Three items: <em>a daily soup</em>, <em>fresh bread</em>, <em>three kinds of pie</em>. A comma follows the first item, and no comma goes before it, because <em>features</em> needs the list to complete it: <strong>features a daily soup,</strong>.')), 0),
        tech('Try It: Comma or No Comma?', label('Try It')
             + p('The square shows where a comma could go. Count the things that are joined, and try the period when there are two.') + drills, 1),
    ])


# ====================================================================== DESCRIBING WORDS
def tab_describe():
    K = 'Comma or no comma?'
    we = lq("The exhibit's centerpiece is a ___ carved in the ninth century.",
            ['small, jade, mask', 'small jade mask', 'small, jade mask', 'small jade, mask'], 1, 'Describing words worked example', 'Words that stack')
    t1 = lq('The trail ends at a ___ that few hikers reach before noon.',
            ['cold, clear lake', 'cold clear, lake', 'cold, clear, lake', 'cold clear lake,'], 0, 'Describing words try it 1', 'Words that swap')
    t2 = lq("Volunteers repainted the library's ___ over a single weekend.",
            ['two, large, reading rooms', 'two, large reading rooms', 'two large, reading rooms', 'two large reading rooms'], 3, 'Describing words try it 2', 'Words that stack')
    drills = ''.join([
        choose('tiD1', 'The bus turned onto a quiet {?} empty street.', CN, 0,
               '<em>An empty, quiet street</em> works, and so does <em>a quiet and empty street</em>. The two words can swap, so a comma goes between them.', K),
        choose('tiD2', 'The bus passed two {?} empty parking lots.', CN, 1,
               'A number cannot trade places with the word after it: <em>empty two parking lots</em> does not work. No comma.', K),
        choose('tiD3', 'The driver wore a dark {?} green jacket.', CN, 1,
               '<em>Dark</em> describes the shade of green. <em>A green dark jacket</em> does not work, so the words stack and take no comma.', K),
        choose('tiD4', 'The route has a patient {?} friendly driver.', CN, 0,
               '<em>A friendly, patient driver</em> works, and so does <em>a patient and friendly driver</em>. The two words can swap, so a comma goes between them.', K),
    ])
    return ''.join([
        sec(1, 'Two Describing Words Before a Noun'),
        card(p('When two describing words come before a noun, some pairs take a comma between them and some do not. The test is whether the two words can trade places.')
             + two('They can swap: comma',
                   txt('a long<b>,</b> narrow canyon')
                   + small('<em>A narrow, long canyon</em> works, and so does <em>a long and narrow canyon</em>. Each word describes the canyon on its own.'),
                   'They cannot swap: no comma',
                   txt('a bright red door')
                   + small('<em>A red bright door</em> does not work. <em>Bright</em> describes the shade of red, so the two words stay together.'))
             + hbox(p('<strong>The test:</strong> swap the two words, or put <em>and</em> between them. If the phrase still reads naturally and means the same thing, a comma goes between them. If not, leave the comma out.', 'margin:0;'))),
        tech('Words That Usually Stack', label('Concept')
             + p('Words for number, age, color, material and origin usually cannot trade places with the word next to them, so they take no comma.')
             + txt('three small boats', 'an old stone bridge', 'a dark green jacket', 'a small French bakery')
             + p('In <em>an old stone bridge</em>, the words <em>stone bridge</em> work as one idea, and <em>old</em> describes all of it. <em>A stone old bridge</em> does not work.', 'margin-bottom:0;'), 0),
        tech('No Comma Before the Noun', label('Concept')
             + p('The comma separates the two describing words from each other. It does not separate the last one from the noun.')
             + txt('a long, narrow canyon &#10003;', 'a long, narrow<b>,</b> canyon &#10007;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the commas.</strong> The choices put a comma after <em>small</em>, after <em>jade</em>, after both, or after neither.')
            + p('<strong>Name the job.</strong> Try the swap: <em>a jade small mask</em>. Try <em>and</em>: <em>a small and jade mask</em>. Neither works. <em>Jade mask</em> is one idea, and <em>small</em> describes all of it, so no comma goes between the two words.')
            + p('<strong>Check the noun.</strong> A comma after <em>jade</em> would separate a describing word from its noun. The answer has no commas: <strong>small jade mask</strong>.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Try the swap: <em>a clear, cold lake</em>. Try <em>and</em>: <em>a cold and clear lake</em>. Both work, so a comma goes between the two words. No comma goes before <em>lake</em>, and none goes before <em>that</em>: <strong>cold, clear lake</strong>.'))
             + t2 + check(
            p('A number does not trade places: <em>large two reading rooms</em> does not work. <em>Reading rooms</em> is one idea, and <em>large</em> describes it. The words stack, so the answer has no commas.')), 0),
        tech('Try It: Comma or No Comma?', label('Try It')
             + p('The square shows where a comma could go. Try the swap.') + drills, 1),
    ])


# ====================================================================== OPENERS AND LONG SUBJECTS
def tab_openers():
    K = 'Opener or subject?'
    we = lq('The sailing ships that carried tea from China to London in the ___ built for speed rather than for cargo space.',
            ['1860s, were', '1860s were', '1860s; were', '1860s were,'], 1, 'Openers worked example', 'Long subject')
    t1 = lq('When the tide goes ___ pools along the rocks hold crabs, sea stars, and anemones.',
            ['out the', 'out; the', 'out. The', 'out, the'], 3, 'Openers try it 1', 'Opener')
    t2 = lq('The main reason that the old canal fell out of ___ that railroads could move the same freight in a fraction of the time.',
            ['use, was', 'use was,', 'use was', 'use; was'], 2, 'Openers try it 2', 'Long subject')
    drills = ''.join([
        choose('tiS1', 'At the far end of the valley {?} a waterfall drops two hundred feet.', OS, 0,
               'Lift out the words before the square: <em>A waterfall drops two hundred feet.</em> A complete sentence is left, so those words are an opener.', K),
        choose('tiS2', 'The waterfall at the far end of the valley {?} drops two hundred feet.', OS, 1,
               'Lift out the words before the square: <em>Drops two hundred feet.</em> The verb is left without its subject, so those words are the subject.', K),
        choose('tiS3', 'Climbing the last mile of the trail {?} takes most hikers an hour.', OS, 1,
               'Lift out the words before the square: <em>Takes most hikers an hour.</em> The verb is left without its subject. <em>Climbing the last mile of the trail</em> is the subject.', K),
        choose('tiS4', 'Climbing the last mile of the trail {?} most hikers stop to rest twice.', OS, 0,
               'Lift out the words before the square: <em>Most hikers stop to rest twice.</em> A complete sentence is left, so those words are an opener.', K),
    ])
    return ''.join([
        sec(1, 'An Opener Ends With a Comma'),
        card(p('An opener is a word, a phrase or a clause that comes before the main part of a sentence. A comma marks where the opener ends and the main part begins.')
             + txt('By noon<b>,</b> the rye is gone.', 'Because the dough rises slowly<b>,</b> the bakers start at midnight.', 'Kneading by hand<b>,</b> Ines can feel when the dough is ready.')
             + p('Lift each opener out and a complete sentence is left, starting with its subject: <em>The rye is gone. The bakers start at midnight. Ines can feel when the dough is ready.</em>')
             + tells([
                 ('Common mistake: a comma after the first word', '<em>Because<b>,</b> the dough rises slowly the bakers start at midnight.</em> &#10007;<br>The comma goes where the opener ends, not after <em>because</em>, <em>although</em>, <em>when</em> or <em>while</em>.'),
                 ('Very short openers', 'After a very short opener such as <em>In 1962</em> or <em>Today</em>, some writers leave the comma out. Both versions are accepted, so a question is unlikely to depend on it.'),
             ])),
        tech('A Subject Takes No Comma Before Its Verb', label('Concept')
             + p('A subject can be long. However long it is, no comma separates it from its verb.')
             + txt('The bakery on the corner of Kepler Street and Second Avenue<b>,</b> opens at five. &#10007;', 'The bakery on the corner of Kepler Street and Second Avenue opens at five. &#10003;')
             + p('This is an easy mistake to make, because a reader tends to pause after a long subject. A pause is not a job.')
             + two('Opener: comma',
                   txt('On the corner of Kepler Street<b>,</b> a bakery opens at five.')
                   + small('Lift out the words before the comma: <em>A bakery opens at five.</em> A complete sentence is left.'),
                   'Long subject: no comma',
                   txt('The bakery on the corner of Kepler Street opens at five.')
                   + small('Lift out the words before the verb: <em>Opens at five.</em> The verb is left without its subject, so those words are not an opener.'))
             + hbox(p('<strong>The test:</strong> lift out everything before the comma. If a complete sentence is left, the words were an opener and the comma belongs. If a verb is left without its subject, take the comma out.', 'margin:0;')), 0),
        tech('Subjects That Do Not Look Like Subjects', label('Concept')
             + p('Some subjects are whole phrases or clauses. They follow the same rule.')
             + txt('Baking forty loaves before sunrise takes three people.', 'What the regulars want most is the rye.', 'The idea that bread needs a full day to rise surprises new bakers.')
             + idea('<strong>The exception from Commas 1.</strong> An extra piece between the subject and the verb still takes its pair: <em>The bakery, which opened in 1962, opens at five.</em> Two commas, one job. A single comma between a subject and its verb has none.'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the commas.</strong> The choices put a mark before <em>were</em>, after it, or nowhere.')
            + p('<strong>Name the job.</strong> Lift out everything before the verb: <em>Were built for speed rather than for cargo space.</em> The verb is left without its subject. So <em>The sailing ships that carried tea from China to London in the 1860s</em> is the subject, not an opener, and no comma separates it from <em>were built</em>.')
            + p('<strong>Check the rest.</strong> A comma after <em>were</em> would split the verb. The answer has no mark: <strong>1860s were</strong>.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Lift out <em>When the tide goes out</em>: <em>Pools along the rocks hold crabs, sea stars, and anemones.</em> A complete sentence is left, so those words are an opener, and a comma closes it: <strong>out, the</strong>. A period or a semicolon would leave <em>When the tide goes out</em> standing alone.'))
             + t2 + check(
            p('Lift out everything before the verb: <em>Was that railroads could move the same freight...</em> The verb is left without its subject, so no comma goes before <em>was</em>. No comma goes before <em>that</em> either (Commas 2): <strong>use was</strong>.')), 0),
        tech('Try It: Opener or Subject?', label('Try It')
             + p('Lift out the words before the square and read what is left.') + drills, 1),
    ])


# ====================================================================== WHERE COMMAS DO NOT GO
def tab_nojob():
    we = lq('The mural on the north ___ was painted by students in 1978.',
            ['wall, of the station', 'wall of the station,', 'wall of the station', 'wall of, the station'], 2, 'No comma worked example', 'Preposition')
    t1 = lq("The new ___ more than two hundred photographs of the city's bridges.",
            ['exhibit includes,', 'exhibit, includes', 'exhibit, includes,', 'exhibit includes'], 3, 'No comma try it 1', 'Verb and what completes it')
    t2 = lq("The composer did not hire a pianist for the premiere. She played the solo ___ the orchestra's regular pianist turned the pages.",
            ['part herself and', 'part, herself, and', 'part herself, and', 'part, herself and'], 2, 'No comma try it 2', '-self word')
    spots = ''.join([
        spot('tiX1', 'In the spring, the gardeners plant rows, of tulips, daffodils, and irises.', 1,
             '<em>Of tulips, daffodils, and irises</em> finishes the idea of <em>rows</em>. No comma goes before a preposition phrase that does that.',
             ['That comma closes the opener <em>In the spring</em>.', None,
              'That comma separates the first two items in the list.', 'That comma separates the last two items in the list.']),
        spot('tiX2', "New York's first subway line, which opened in 1904, ran from City Hall, to 145th Street.", 2,
             '<em>From City Hall to 145th Street</em> is one phrase. No comma goes before <em>to</em>.',
             ['That comma opens the extra piece <em>which opened in 1904</em>.', 'That comma closes the extra piece <em>which opened in 1904</em>.', None]),
    ])
    return ''.join([
        sec(1, 'Words That Work Together Stay Together'),
        card(p('Some words in a sentence work as a unit. A comma between them has no job, even where a reader might pause.')
             + tells([
                 ('A verb and what completes it', '<em>The survey showed<b>,</b> a sharp rise in ridership.</em> &#10007;<br><em>The guide explained<b>,</b> that the bridge was closed.</em> &#10007;<br>No comma goes between a verb and the thing it acts on, or before <em>that</em>.'),
                 ('A preposition and its phrase', '<em>the history<b>,</b> of the canal</em> &#10007;<br><em>a bridge between<b>,</b> the two islands</em> &#10007;<br>Words such as <em>of</em>, <em>in</em>, <em>for</em>, <em>with</em>, <em>from</em>, <em>to</em> and <em>between</em> tie a phrase to the word before it.'),
                 ('A <em>-self</em> word and the word it stresses', '<em>The mayor<b>,</b> herself<b>,</b> cut the ribbon.</em> &#10007;<br><em>The mayor herself cut the ribbon.</em> &#10003;'),
             ], 3)
             + hbox(p('<strong>The method:</strong> when a choice puts a comma in one of these places, ask what job it does. If it does none of the five, cross the choice out.', 'margin:0;'))),
        tech('When the Comma Has a Job After All', label('Concept')
             + p('A comma can sit next to a preposition or a <em>-self</em> word when it is doing one of the five jobs.')
             + tells([
                 ('It marks extra information', "<em>The canal<b>,</b> in its first ten years<b>,</b> carried most of the region's grain.</em><br>The piece lifts out, so it takes a pair."),
                 ('It closes an opener', "<em>In its first ten years<b>,</b> the canal carried most of the region's grain.</em>"),
                 ('It joins two sentences', '<em>The mayor cut the ribbon herself<b>,</b> and the first train left at noon.</em>'),
             ], 3)
             + p('So the useful question is not whether a preposition is nearby. It is what job the comma does.', 'margin:10px 0 0;')
             + p('SAT Grammar 8 crosses out phrases like these to find the subject of a verb. Crossing a phrase out is a reading move only. It does not make the phrase extra information, and it does not mean the phrase takes commas. ' + ext(G8, 'Open SAT Grammar 8: Verbs'), 'margin:10px 0 0;font-size:14px;'), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the commas.</strong> The choices put a comma before <em>of</em>, after <em>of</em>, after <em>station</em>, or nowhere.')
            + p('<strong>Name the job.</strong> Before <em>of</em>: the phrase <em>of the station</em> says which wall, so it stays attached. After <em>of</em>: that comma would split a preposition from its phrase. After <em>station</em>: <em>The mural on the north wall of the station</em> is the subject, and no comma separates it from <em>was painted</em>.')
            + p('<strong>No job, no comma.</strong> None of those commas has a job, so the answer has none: <strong>wall of the station</strong>.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('<em>The new exhibit</em> is the subject, <em>includes</em> is the verb, and <em>more than two hundred photographs</em> is what it includes. No comma goes between a subject and its verb, or between a verb and what completes it: <strong>exhibit includes</strong>.'))
             + t2 + check(
            p('No comma goes before <em>herself</em>. The comma after it has a job of its own. Try the period: <em>She played the solo part herself. The orchestra&rsquo;s regular pianist turned the pages.</em> Two sentences, so the comma goes before <em>and</em>: <strong>part herself, and</strong>.')), 2),
        tech('Try It: Find the Extra Comma', label('Try It')
             + p('Each sentence has one comma with no job. Tap it.') + spots, 0),
    ])


# ====================================================================== THE WHOLE SERIES
def series_table():
    th = 'text-align:left;'
    td = 'text-align:left;vertical-align:top;'
    rows = [
        ('Marks extra information', 'The bakery<b>,</b> which opened in 1962<b>,</b> sells rye.', 'Lift the piece out. A complete sentence is left.', 'A comma at each end. At the start or end of the sentence, one comma.', ext(C1, 'Commas 1')),
        ('Marks a name or a <em>who</em> part as extra', 'Her brother<b>,</b> Leo<b>,</b> bakes the rolls.', 'Ask which one. If you can still tell who or what, it is extra.', 'Extra: a comma at each end. Needed to tell which one: no commas.', ext(C2, 'Commas 2')),
        ('Joins two sentences', 'The rye sells out by noon<b>,</b> but the bagels last all day.', 'Swap the comma and the FANBOYS word for a period. Two sentences are left.', 'A comma before the FANBOYS word.', ext(G2, 'Grammar 2')),
        ('Sets off a transition between two sentences', 'The rye sold out<b>;</b> however<b>,</b> the bagels lasted.', 'A complete sentence stands on each side of <em>however</em>.', 'A semicolon or period before it, a comma after it.', ext(C2, 'Commas 2')),
        ('Closes an opener', 'By noon<b>,</b> the rye is gone.', 'Lift out everything before the comma. A complete sentence is left.', 'One comma after the opener.', ext(G2, 'Grammar 2') + ', ' + tablink('openers', 'this sheet')),
        ('Separates list items', 'The bakery sells rye<b>,</b> bagels<b>,</b> and seeded rolls.', 'Count the items. There are three or more.', 'A comma after each item before the last.', tablink('lists', 'This sheet')),
        ('Separates two describing words', 'It is a small<b>,</b> crowded shop.', 'Swap the two words, or put <em>and</em> between them.', 'A comma between them. None before the noun.', tablink('describe', 'This sheet')),
        ('No job', 'The bakery on Kepler Street sells rye.', 'You cannot name one of the jobs above.', 'No comma. Take it out.', tablink('nojob', 'This sheet')),
    ]
    head = ''.join('<th style="%s">%s</th>' % (th, h) for h in ('Comma job', 'Example', 'Quick test', 'Marks', 'Taught in'))
    body = ''.join('<tr>' + ''.join('<td style="%s">%s</td>' % (td + ('font-weight:600;color:var(--green-dark);' if i == 0 else ''), c) for i, c in enumerate(r)) + '</tr>' for r in rows)
    return ('<div class="series-table-wrap" style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin-top:10px;">'
            '<table class="data-table series-table" style="min-width:640px;width:100%;">'
            '<thead><tr>' + head + '</tr></thead><tbody>' + body + '</tbody></table></div>'
            + p('On a phone, swipe the table sideways to see every column.', 'font-size:12.5px;color:var(--text-medium);margin:8px 0 0;'))


def tab_series():
    chart = tells([
        ('Marks extra information', 'Lift the piece out. A complete sentence is left, and you can still tell which person or thing it means. Mark both ends, or the one end that is inside the sentence.<br>' + ext(C1, 'Commas 1') + ' ' + ext(C2, 'Commas 2')),
        ('Joins two sentences', 'Swap the comma and the FANBOYS word for a period. Two complete sentences are left.<br>' + ext(G2, 'Grammar 2')),
        ('Closes an opener', 'Lift out everything before the comma. A complete sentence is left.<br>' + tablink('openers', 'See Openers and Long Subjects')),
        ('Separates list items', 'Count the items. There are three or more.<br>' + tablink('lists', 'See Lists and Pairs')),
        ('Separates two describing words', 'Swap the two words, or put <em>and</em> between them. The phrase still works.<br>' + tablink('describe', 'See Describing Words')),
        ('No job: take it out', 'Between a subject and its verb. Between a verb and what completes it. Around a preposition. Between two things joined by <em>and</em>. Before the noun. Around a <em>-self</em> word.<br>' + tablink('nojob', 'See Where Commas Do Not Go')),
    ], 3)
    order = tells([
        ('1. Two sentences?', 'If a complete sentence stands on each side of the blank, the question is about the stop between them (Grammar 2) or about a transition such as <em>however</em> (Commas 2).'),
        ('2. A piece that lifts out?', 'Mark both ends or neither (Commas 1). For a name or a <em>who</em> part, ask which one (Commas 2).'),
        ('3. A list, an opener, or two describing words?', 'Use the tests on this sheet: count the items, lift out the opener, try the swap.'),
        ('4. A comma left over?', 'Name its job. If you cannot, take it out.'),
    ])
    we = lq("The festival's ___ a parade, a concert, and a fireworks show over the harbor.",
            ['final day, which draws the largest crowds includes', 'final day which draws the largest crowds, includes', 'final day, which draws the largest crowds, includes', 'final day, which draws the largest crowds, includes,'], 2, 'Series worked example', 'Extra information, then a list')
    t1 = lq("The bridge's chief engineer, Lucia ___ every cable herself before the opening.",
            ['Marin inspected', 'Marin, inspected', 'Marin, inspecting', 'Marin; inspected'], 1, 'Series try it 1', 'Commas 2: the only one, then name')
    t2 = lq('Wind turbines along the ridge supply most of the power for the ___ it still draws electricity from the regional grid on calm days.',
            ['town, but', 'town but', 'town, but,', 'town but,'], 0, 'Series try it 2', 'Grammar 2: two sentences')
    jobs = ''.join([
        job('tiJ1', 'Ines Duarte, who runs the bakery[,] starts work at midnight.', 0,
            'It closes the pair around <em>who runs the bakery</em>. Lift the piece out: <em>Ines Duarte starts work at midnight.</em>'),
        job('tiJ2', 'The line outside the bakery[,] stretches around the corner by seven.', 5,
            '<em>The line outside the bakery</em> is the subject and <em>stretches</em> is its verb. No comma separates them.'),
    ])
    return ''.join([
        sec(1, 'The Whole Series at a Glance'),
        card(p('Every comma question in Grammar 2 to 5 comes down to one check: name the job. This table puts each job from the four sheets in one place.') + series_table(), green=True),
        sec(2, 'Name the Job: Three Sheets on One Page'),
        card(p('The comma questions in this series come down to one check: name the job. Here are the five jobs, the test for each, and where it is taught.') + chart),
        tech('An Order for Checking', label('Concept')
             + p('When the choices differ only in punctuation, these four checks cover the series.') + order, 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>A piece that lifts out?</strong> <em>Which draws the largest crowds</em> lifts out: <em>The festival&rsquo;s final day includes a parade...</em> It needs a comma at both ends, which removes the two choices with one comma around it.')
            + p('<strong>A list?</strong> After the verb comes a list of three: <em>a parade, a concert, and a fireworks show</em>. No comma goes before the first item, so <em>includes,</em> is out.')
            + p('<strong>Name each job.</strong> In the answer, two commas mark the extra piece and two separate the list items. No comma is left without a job: <strong>final day, which draws the largest crowds, includes</strong>.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('A bridge project has one chief engineer, so the name is extra (Commas 2) and takes a comma on each side. The first comma is after <em>engineer</em>, so the second goes after <em>Marin</em>. Jump the gap: <em>The bridge&rsquo;s chief engineer inspected every cable herself.</em> No comma goes near <em>herself</em>.'))
             + t2 + check(
            p('Try the period: <em>Wind turbines along the ridge supply most of the power for the town. It still draws electricity from the regional grid on calm days.</em> Two sentences, so the comma goes before <em>but</em>, and none goes after it: <strong>town, but</strong>.')), 2),
        tech('Try It: Name the Job', label('Try It')
             + p('One comma in each sentence is marked in gold. Name the job it does.') + jobs, 0),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KC = 'Comma or no comma?'
    A = ''.join([
        spot('skA1', 'After the rain stopped, the crew cleared the mud, repaired the fence, and reopened, the trail.', 3,
             '<em>Reopened</em> is the verb and <em>the trail</em> is what the crew reopened. No comma goes between them.',
             ['That comma closes the opener <em>After the rain stopped</em>.', 'That comma separates the first two items in the list.',
              'That comma separates the last two items in the list.', None], scored=True),
        spot('skA2', "The museum's newest wing, which opened in May, holds paintings, and sculptures from West Africa.", 2,
             'Only two things are joined: <em>paintings and sculptures</em>. Two things joined by <em>and</em> take no comma.',
             ['That comma opens the extra piece <em>which opened in May</em>.', 'That comma closes the extra piece <em>which opened in May</em>.', None], scored=True),
        spot('skA3', 'The long, winding road to the summit, closes in winter, but hikers can still reach the lower lakes.', 1,
             '<em>The long, winding road to the summit</em> is the subject and <em>closes</em> is its verb. No comma separates them.',
             ['That comma separates two describing words that can swap: <em>a winding, long road</em>.', None,
              'That comma works with <em>but</em> to join two sentences.'], scored=True),
        spot('skA4', 'At low tide, the pools along this stretch, of the coast shelter crabs, sea stars, and anemones.', 1,
             '<em>Of the coast</em> finishes the idea of <em>this stretch</em>. No comma goes before a preposition phrase that does that.',
             ['That comma closes the opener <em>At low tide</em>.', None,
              'That comma separates the first two items in the list.', 'That comma separates the last two items in the list.'], scored=True),
        spot('skA5', 'Her apprentice painted the vase blue, and the potter added a tall, graceful, handle.', 2,
             'No comma goes between the last describing word and its noun: <em>a tall, graceful handle</em>.',
             ['That comma works with <em>and</em> to join two sentences.', 'That comma separates two describing words that can swap: <em>a graceful, tall handle</em>.', None], scored=True),
        spot('skA6', 'The director, herself answered the letters, signed each one, and mailed them the same day.', 0,
             'No comma separates a <em>-self</em> word from the word it stresses: <em>The director herself</em>.',
             [None, 'That comma separates the first two items in the list.', 'That comma separates the last two items in the list.'], scored=True),
    ])
    B = ''.join([
        place('skB1', 'The recipe calls for flour{,} water, and salt.',
              'Three items, so a comma follows each item before the last. No comma goes after <em>for</em>.', scored=True),
        place('skB2', 'The recipe calls for a pinch of salt and a cup of warm water.',
              'No commas. Two things are joined by <em>and</em>: <em>a pinch of salt</em> and <em>a cup of warm water</em>.', scored=True),
        place('skB3', 'Before the first frost{,} farmers in the valley cover the youngest vines.',
              'Lift out <em>Before the first frost</em> and a complete sentence is left, so it is an opener. One comma closes it.', scored=True),
        place('skB4', 'Farmers in the valley near the river cover the youngest vines before the first frost.',
              'No commas. <em>Farmers in the valley near the river</em> is the subject, and no comma separates it from <em>cover</em>.', scored=True),
        place('skB5', 'The steep{,} rocky trail ends at an old stone lighthouse.',
              '<em>Steep</em> and <em>rocky</em> can swap, so a comma goes between them. <em>Old stone lighthouse</em> stacks: no comma.', scored=True),
        place('skB6', 'The keeper{,} who lived alone{,} painted the tower{,} trimmed the lamp, and logged every passing ship.',
              'A pair marks the extra piece <em>who lived alone</em>. Then a list of three: <em>painted the tower, trimmed the lamp, and logged every passing ship</em>.', scored=True),
    ])
    C = ''.join([
        choose('skC1', 'The gallery displays paintings {?} and photographs by local artists.', CN, 1,
               'Two things joined by <em>and</em>: <em>paintings and photographs</em>. No comma.', KC, scored=True),
        choose('skC2', 'The gallery displays paintings {?} and it sells prints in the lobby.', CN, 0,
               'Try the period: <em>The gallery displays paintings. It sells prints in the lobby.</em> Two sentences, so the comma belongs.', KC, scored=True),
        choose('skC3', 'The path follows a cold {?} fast river for six miles.', CN, 0,
               '<em>A fast, cold river</em> works, and so does <em>a cold and fast river</em>. The two words can swap, so a comma goes between them.', KC, scored=True),
        choose('skC4', 'The path crosses three {?} narrow bridges.', CN, 1,
               'A number cannot trade places with the word after it: <em>narrow three bridges</em> does not work. No comma.', KC, scored=True),
        choose('skC5', 'During the last week of August {?} the town holds a kite festival.', CN, 0,
               'Lift out the words before the square: <em>The town holds a kite festival.</em> A complete sentence is left, so those words are an opener.', KC, scored=True),
        choose('skC6', 'The kite festival held during the last week of August {?} draws thousands of visitors.', CN, 1,
               'Lift out the words before the square: <em>Draws thousands of visitors.</em> The verb is left without its subject, so no comma goes there.', KC, scored=True),
    ])
    D = ''.join([
        job('skD1', 'The lake, which freezes by December[,] draws skaters from three counties.', 0,
            'It closes the pair around <em>which freezes by December</em>. Lift the piece out: <em>The lake draws skaters from three counties.</em>', scored=True),
        job('skD2', 'The lake freezes by December[,] and skaters arrive soon after.', 1,
            'Try the period: <em>The lake freezes by December. Skaters arrive soon after.</em> The comma works with <em>and</em> to join two sentences.', scored=True),
        job('skD3', 'When the lake freezes[,] skaters arrive from three counties.', 2,
            'Lift out <em>When the lake freezes</em>: <em>Skaters arrive from three counties.</em> A complete sentence is left, so the comma closes an opener.', scored=True),
        job('skD4', 'Skaters bring thermoses[,] blankets, and folding chairs.', 3,
            'Three items: <em>thermoses</em>, <em>blankets</em>, <em>folding chairs</em>. The comma separates the first two.', scored=True),
        job('skD5', 'Skaters from three counties[,] gather on the lake each December.', 5,
            '<em>Skaters from three counties</em> is the subject and <em>gather</em> is its verb. No comma separates them.', scored=True),
        job('skD6', 'They skate on smooth[,] clear ice until dark.', 4,
            '<em>Clear, smooth ice</em> works, and so does <em>smooth and clear ice</em>. The comma separates two describing words that can swap.', scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with naming the job of a comma is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Find the Extra Comma', 'Each sentence has one comma with no job. Tap it. If you tap a comma that belongs, the feedback names its job.', A, 0),
        setbox('B', 'Place the Commas', 'Tap the space after a word to place a comma. Two of these sentences need no commas: for those, press Check with nothing placed.', B, 1),
        setbox('C', 'Comma or No Comma?', 'The square shows where a comma could go. The items come in look-alike pairs.', C, 2),
        setbox('D', 'Name the Job', 'One comma in each sentence is marked in gold. Name the job it does, or decide that it has none.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    LP, DW, OL, NC, SR = SKILL_ORDER
    q('Nectar, pollen, and tree ___ all carried back to the hive by worker bees.',
      ['resin, are', 'resin; are', 'resin are', 'resin are,'], 2, LP, 'After the last item',
      'The list <em>Nectar, pollen, and tree resin</em> is the subject, and <em>are carried</em> is its verb. No comma follows the last item of a list when the verb comes next.')
    q('The trail ___ a grove of redwoods that are more than a thousand years old.',
      ['winds through', 'winds through,', 'winds, through', 'winds, through,'], 0, NC, 'Preposition',
      '<em>Through a grove of redwoods</em> says where the trail winds. No comma goes before the preposition <em>through</em> or after it.')
    q('The river floods the lower ___ leaves behind a layer of rich soil each spring.',
      ['fields, and', 'fields and,', 'fields; and', 'fields and'], 3, LP, 'Two verbs, one subject',
      'Try the period: <em>Leaves behind a layer of rich soil each spring.</em> That is not a sentence. Two verbs share one subject, so no comma goes before <em>and</em>.')
    q("The canyon's ___ make it difficult to photograph before noon.",
      ['steep, narrow, walls', 'steep, narrow walls', 'steep narrow, walls', 'steep, narrow walls,'], 1, DW, 'Words that swap',
      '<em>Narrow, steep walls</em> works, so a comma goes between the two describing words. No comma goes before the noun <em>walls</em>, and none separates the subject from <em>make</em>.')
    q('After the glacier ___ left behind a chain of small, deep lakes.',
      ['retreated it', 'retreated; it', 'retreated, it', 'retreated. It'], 2, OL, 'Opener',
      'Lift out <em>After the glacier retreated</em>: <em>It left behind a chain of small, deep lakes.</em> A complete sentence is left, so those words are an opener and a comma closes it. A semicolon or a period would leave the opener standing alone.')
    q('The saguaro ___ can live for more than 150 years, does not usually grow its first arm until it is more than fifty years old.',
      ['cactus which', 'cactus, which', 'cactus; which', 'cactus, it'], 1, SR, 'Commas 1: both ends',
      'The piece <em>which can live for more than 150 years</em> lifts out, and a comma closes it after <em>years</em>. A comma has to open it as well.')
    q("The committee's final ___ three changes to the city's recycling program.",
      ['report recommends', 'report recommends,', 'report, recommends', 'report, recommends,'], 0, NC, 'Verb and what completes it',
      '<em>The committee&rsquo;s final report</em> is the subject, <em>recommends</em> is the verb, and <em>three changes</em> is what it recommends. No comma goes between any of them.')
    q('One reason that monarch butterflies gather in the same mountain forests each ___ that the dense trees hold in warmth at night.',
      ['winter, is', 'winter is,', 'winter; is', 'winter is'], 3, OL, 'Long subject',
      'Lift out everything before the verb: <em>Is that the dense trees hold in warmth at night.</em> The verb is left without its subject, so no comma goes before <em>is</em>. No comma goes before <em>that</em> either.')
    q("The town's oldest building is a ___ built in 1840.",
      ['red, brick schoolhouse', 'red brick, schoolhouse', 'red, brick, schoolhouse', 'red brick schoolhouse'], 3, DW, 'Words that stack',
      '<em>A brick red schoolhouse</em> would mean something else, so the two words cannot swap. <em>Brick schoolhouse</em> is one idea, and <em>red</em> describes it. No commas.')
    q('The ___ spent four years cataloging the orchids of the cloud forest.',
      ['botanist, Mei Tanaka,', 'botanist Mei Tanaka,', 'botanist Mei Tanaka', 'botanist, Mei Tanaka'], 2, SR, 'Commas 2: label, then name',
      '<em>The botanist</em> could be anyone. Lift the name out and you cannot tell which botanist, so the name is essential and takes no commas. No comma separates the subject from <em>spent</em>.')
    q('The old mill stopped grinding grain in ___ its water wheel still turns for visitors every weekend.',
      ['1952 but', '1952, but', '1952 but,', '1952,'], 1, LP, 'Two sentences',
      'Try the period: <em>The old mill stopped grinding grain in 1952. Its water wheel still turns for visitors every weekend.</em> Two sentences, so a comma goes before <em>but</em>. A comma alone cannot join them.')
    q('The oldest ___ shows the river nearly a mile east of where it runs today.',
      ["map of the valley in the library's collection", "map of the valley, in the library's collection", "map, of the valley in the library's collection", "map of the valley in the library's collection,"], 0, NC, 'Preposition',
      'Each of the other choices has one comma, and none of those commas has a job. <em>Of the valley</em> and <em>in the library&rsquo;s collection</em> say which map, and the whole phrase is the subject of <em>shows</em>.')
    q("Restoring the theater's painted ___ a team of six artists nearly two years.",
      ['ceiling, took', 'ceiling took', 'ceiling, taking', 'ceiling took,'], 1, OL, 'A phrase as the subject',
      'Lift out everything before the verb: <em>Took a team of six artists nearly two years.</em> The verb is left without its subject. <em>Restoring the theater&rsquo;s painted ceiling</em> is the subject, so no comma follows it.')
    q('Sea turtles are built for life in the water. They spend nearly all of their lives in the ___ females return to land to lay their eggs.',
      ['ocean, however,', 'ocean however,', 'ocean; however,', 'ocean, however;'], 2, SR, 'Commas 2: however',
      'Lift <em>however</em> out and two sentences are left, so commas alone cannot work. Life in the ocean and a return to land contrast, so <em>however</em> starts the second of them: a stop before it and a comma after it. The first sentence of the text agrees with the second, so <em>however</em> has nothing to point back to.')
    q('Although assistants mixed the pigments, the ___ painted every figure on the ceiling of the chapel.',
      ['artist, herself,', 'artist herself,', 'artist, herself', 'artist herself'], 3, NC, '-self word',
      'No comma goes before or after <em>herself</em> here. It stresses <em>the artist</em>, and <em>the artist herself</em> is the subject of <em>painted</em>.')
    q('The kakapo {--} a flightless parrot that can weigh as much as a house ___ is active mostly at night.',
      ['cat {--}', 'cat,', 'cat', 'cat;'], 0, SR, 'Commas 1: matching marks',
      'A dash opens the extra piece after <em>kakapo</em>, so a dash closes it. Lift the piece out: <em>The kakapo is active mostly at night.</em>')
    q('The tour stops in Lyon, France; Turin, ___ Zurich, Switzerland.',
      ['Italy, and', 'Italy; and', 'Italy and', 'Italy; and,'], 1, LP, 'Semicolon list',
      'Each item is a city and a country with a comma between them, so semicolons separate the items. The separators match: a semicolon follows <em>France</em>, so a semicolon follows <em>Italy</em>.')
    q('Using only hand tools and local ___ rebuilt the footbridge in a single summer.',
      ['stone volunteers', 'stone, volunteers,', 'stone; volunteers', 'stone, volunteers'], 3, OL, 'Opener',
      'Lift out <em>Using only hand tools and local stone</em>: <em>Volunteers rebuilt the footbridge in a single summer.</em> A complete sentence is left, so a comma closes the opener. No comma separates <em>volunteers</em> from <em>rebuilt</em>.')
    q('A ___ covers the floor of the old-growth forest.',
      ['thick, damp carpet of moss', 'thick, damp, carpet of moss', 'thick damp carpet, of moss', 'thick, damp carpet of moss,'], 0, DW, 'Words that swap',
      '<em>A damp, thick carpet</em> works, so a comma goes between the two describing words. No comma goes before the noun, before <em>of</em>, or between the subject and <em>covers</em>.')
    q('Marie Tharp, a geologist who mapped the ocean floor in the ___ that a deep rift runs down the middle of the Atlantic.',
      ['1950s showed', '1950s, showing', '1950s, showed', '1950s; showed'], 2, SR, 'Commas 1: after the closing comma',
      'The renaming phrase opens with a comma after <em>Tharp</em> and has to close with one. Jump the gap: <em>Marie Tharp showed that a deep rift runs down the middle of the Atlantic.</em>')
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: find the commas, name the job of each one, and cross out a choice when a comma in it has no job. Fifteen of these questions use the skills on this sheet. Five review Commas 1 and Commas 2. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question. Most of these are a single sentence, so 15 minutes for these %d is a reasonable target.' % n, 'margin-bottom:0;')),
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
        card('<h3 style="margin:0 0 8px;">The six rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Name the job', 'For each comma in a choice, name what it does: extra information, two sentences, an opener, a list, or two describing words.')
             + tip('A pause is not a job', 'Reading aloud can suggest a comma after a long subject or before a long phrase. Check the job instead of the pause.'), 0),
        tech('Lists and Pairs',
             tip('Count the items', 'Three or more items take a comma after each item before the last. Two things joined by <em>and</em> take none.')
             + tip('Try the period', 'With a comma before <em>and</em> and only two things joined, swap the comma and <em>and</em> for a period. Two sentences: keep the comma. Otherwise take it out.')
             + tip('Matching separators', 'When list items have their own commas, semicolons separate the items, and the same mark is used between all of them.'), 1),
        tech('Describing Words',
             tip('Try the swap', 'If two describing words can trade places or take <em>and</em> between them, a comma goes between them. Numbers, colors and materials usually stack and take none.')
             + tip('Not before the noun', 'No comma goes between the last describing word and the noun.'), 2),
        tech('Openers and Long Subjects',
             tip('Lift out what comes before the comma', 'A complete sentence left over means an opener, and the comma belongs. A verb left without its subject means the words were the subject, and the comma comes out.')
             + tip('The comma goes where the opener ends', 'It does not go right after <em>because</em>, <em>although</em>, <em>when</em> or <em>while</em>.'), 0),
        tech('Where Commas Do Not Go',
             tip('Keep the units together', 'No comma between a verb and what completes it, around a preposition, or around a <em>-self</em> word.')
             + tip('Unless the comma has a job', 'A comma next to one of those words can still close an opener, mark an extra piece, or join two sentences.'), 1),
        tech('The Whole Series',
             tip('Two sentences first', 'If a complete sentence stands on each side of the blank, start with Grammar 2 and the <em>however</em> test from Commas 2.')
             + tip('Then the piece that lifts out', 'Mark both ends or neither (Commas 1), and ask which one for a name or a <em>who</em> part (Commas 2).')
             + tip('Then name what is left', 'A comma that is left over needs one of the five jobs. If it has none, take it out.'), 2),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, "The city's new buses run on ___ produce no exhaust.",
                ['electricity, and', 'electricity and', 'electricity and,', 'electricity; and'], 1,
                'Try the period: <em>Produce no exhaust.</em> That is not a sentence. Two verbs share one subject, so no comma goes before <em>and</em>.')
    e2 = exit_q(2, 'The bridge that connects the old town to the ___ closed for repairs until May.',
                ['harbor is', 'harbor, is', 'harbor is,', 'harbor; is'], 0,
                '<em>The bridge that connects the old town to the harbor</em> is the subject, and <em>is closed</em> is its verb. No comma separates them.')
    e3 = exit_q(3, 'The kit includes a ___ a compass, and a first-aid guide.',
                ['map', 'map;', 'map,', 'map and,'], 2,
                'Three items: <em>a map</em>, <em>a compass</em>, <em>a first-aid guide</em>. A comma follows each item before the last, and the separators match.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices differ only in their commas. Make it an if-then. (Shape: &ldquo;If I cannot name a comma&rsquo;s job, <span style="white-space:nowrap;">I ___.&rdquo;</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('This is the last sheet in the comma series. To review a job, go back to ' + ext(C1, 'SAT Grammar 3: Commas 1') + ' or ' + ext(C2, 'SAT Grammar 4: Commas 2'), 'font-size:14px;')
             + p('For the stops between two sentences, review ' + ext(G2, 'SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;')
             + p('The grammar series continues with ' + ext(G6, 'SAT Grammar 6: Apostrophes'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'lists': tab_lists(), 'describe': tab_describe(), 'openers': tab_openers(), 'nojob': tab_nojob(), 'series': tab_series(),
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
TAG_SOURCE = 'sat-grammar-commas-every-comma-needs-a-job'
TAG_DIFFICULTY = {
    'hard': 'P13 P16 P17 P20',
}
TAGS = {
    'tiG1': ('no-comma-subject-verb', {'A': ('boundary.opener-comma-missing', 'This comma closes the opener; it has a job.'), 'C': ('boundary.list-punctuation', 'This comma separates list items; it has a job.'), 'D': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'L1': ('series-three-or-more', {'A': ('boundary.list-punctuation', 'A list of three or more takes a comma after each item but the last.'), 'C': ('boundary.list-punctuation', 'Separates list items with a semicolon where commas do the job.'), 'D': ('boundary.list-punctuation', 'The list comma goes before "and", not after it.')}),
    'L2': ('boundary-fanboys-no-new-subject', {'A': ('boundary.comma-no-job', 'No new subject follows "and", so the comma before it has no job.'), 'C': ('boundary.comma-no-job', 'A comma after the joining word has no job.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'L3': ('boundary-comma-fanboys', {'A': ('boundary.comma-splice', 'Only a comma sits between the two full sentences; it needs "and" with it.'), 'B': ('boundary.fanboys-without-comma', 'The comma goes before the FANBOYS word, not after it.'), 'C': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.')}),
    'L4': ('series-three-or-more', {'A': ('boundary.comma-no-job', 'A comma between "features" and what it lists has no job.', 'alt:boundary.list-punctuation'), 'B': ('boundary.list-punctuation', 'A list of three or more takes a comma after each item but the last.'), 'D': ('boundary.list-punctuation', 'Separates list items with a semicolon where commas do the job.')}),
    'tiL1': ('series-pair-no-comma', {'A': ('boundary.comma-no-job', 'Two things joined by "and" take no comma.')}),
    'tiL2': ('series-three-or-more', {'B': ('boundary.list-punctuation', 'A list of three or more takes a comma after each item but the last.')}),
    'tiL3': ('boundary-comma-fanboys', {'B': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.')}),
    'tiL4': ('boundary-fanboys-no-new-subject', {'A': ('boundary.comma-no-job', 'No new subject follows "and", so the comma before it has no job.')}),
    'L5': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.'), 'C': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.'), 'D': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.')}),
    'L6': ('describing-words-swap-test', {'B': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.'), 'C': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.'), 'D': ('boundary.comma-no-job', 'Leaves out the comma between cold and clear, and puts one before "that", where it has no job.')}),
    'L7': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.'), 'B': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.'), 'C': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.')}),
    'tiD1': ('describing-words-swap-test', {'B': ('boundary', 'Leaves out the comma between two describing words that can swap places.')}),
    'tiD2': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'A number cannot swap places with the describing word after it, so no comma.')}),
    'tiD3': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.')}),
    'tiD4': ('describing-words-swap-test', {'B': ('boundary', 'Leaves out the comma between two describing words that can swap places.')}),
    'L8': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.'), 'D': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.')}),
    'L9': ('intro-comma-opening-phrase', {'A': ('boundary.opener-comma-missing', 'No comma closes the opener.'), 'B': ('boundary.fragment', 'The stop leaves the opener standing alone as a fragment.'), 'C': ('boundary.fragment', 'The stop leaves the opener standing alone as a fragment.')}),
    'L10': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'B': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'tiS1': ('intro-comma-opening-phrase', {'B': ('boundary.opener-comma-missing', 'No comma closes the opener.')}),
    'tiS2': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'tiS3': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', '"Climbing the last mile of the trail" is the subject, not an opener; no comma before its verb.')}),
    'tiS4': ('intro-comma-opening-phrase', {'B': ('boundary.opener-comma-missing', 'No comma closes the opener.')}),
    'L11': ('no-comma-before-preposition', {'A': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.'), 'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'D': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.')}),
    'L12': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.'), 'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'C': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'L13': ('comma-name-the-job', {'A': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.'), 'B': ('boundary.comma-no-job', 'The -self word only adds stress to the noun; a comma beside it has no job.'), 'D': ('boundary.comma-no-job', 'The comma beside the -self word has no job, and none is left before "and".', 'alt:boundary.fanboys-without-comma')}),
    'tiX1': ('no-comma-before-preposition', {'A': ('boundary.opener-comma-missing', 'This comma closes the opener; it has a job.'), 'C': ('boundary.list-punctuation', 'This comma separates list items; it has a job.'), 'D': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'tiX2': ('no-comma-before-preposition', {'A': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.'), 'B': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.')}),
    'L14': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.')}),
    'L15': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('form.no-real-verb', '"inspecting" is not a real verb, and the engineer needs one.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L16': ('boundary-comma-fanboys', {'B': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.'), 'C': ('boundary.comma-no-job', 'A comma after the joining word has no job.'), 'D': ('boundary.fanboys-without-comma', 'The comma goes before the FANBOYS word, not after it.')}),
    'tiJ1': ('comma-name-the-job', {'B': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'C': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'D': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'E': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'F': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.')}),
    'tiJ2': ('comma-name-the-job', {'A': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'B': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'C': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'D': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'E': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.')}),
    'skA1': ('no-comma-verb-and-completer', {'A': ('boundary.opener-comma-missing', 'This comma closes the opener; it has a job.'), 'B': ('boundary.list-punctuation', 'This comma separates list items; it has a job.'), 'C': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'skA2': ('series-pair-no-comma', {'A': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.'), 'B': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.')}),
    'skA3': ('no-comma-subject-verb', {'A': ('boundary', 'This comma separates two describing words that can swap places; it has a job.'), 'C': ('boundary.fanboys-without-comma', 'This comma comes before a FANBOYS word that joins two sentences; it has a job.')}),
    'skA4': ('no-comma-before-preposition', {'A': ('boundary.opener-comma-missing', 'This comma closes the opener; it has a job.'), 'C': ('boundary.list-punctuation', 'This comma separates list items; it has a job.'), 'D': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'skA5': ('describing-words-swap-test', {'A': ('boundary.fanboys-without-comma', 'This comma comes before a FANBOYS word that joins two sentences; it has a job.'), 'B': ('boundary', 'This comma separates two describing words that can swap places; it has a job.')}),
    'skA6': ('no-comma-subject-verb', {'B': ('boundary.list-punctuation', 'This comma separates list items; it has a job.'), 'C': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'skC1': ('series-pair-no-comma', {'A': ('boundary.comma-no-job', 'Two things joined by "and" take no comma.')}),
    'skC2': ('boundary-comma-fanboys', {'B': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.')}),
    'skC3': ('describing-words-swap-test', {'B': ('boundary', 'Leaves out the comma between two describing words that can swap places.')}),
    'skC4': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'A number cannot swap places with the describing word after it, so no comma.')}),
    'skC5': ('intro-comma-opening-phrase', {'B': ('boundary.opener-comma-missing', 'No comma closes the opener.')}),
    'skC6': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'skD1': ('comma-name-the-job', {'B': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'C': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'D': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'E': ('boundary', 'Names a job this comma does not do here: it marks extra information.'), 'F': ('boundary.extra-info-marks-missing', 'This comma is one of the pair around extra information; it has a job.')}),
    'skD2': ('comma-name-the-job', {'A': ('boundary', 'Names a job this comma does not do here: it joins two sentences with a FANBOYS word.'), 'C': ('boundary', 'Names a job this comma does not do here: it joins two sentences with a FANBOYS word.'), 'D': ('boundary', 'Names a job this comma does not do here: it joins two sentences with a FANBOYS word.'), 'E': ('boundary', 'Names a job this comma does not do here: it joins two sentences with a FANBOYS word.'), 'F': ('boundary.fanboys-without-comma', 'This comma comes before a FANBOYS word that joins two sentences; it has a job.')}),
    'skD3': ('comma-name-the-job', {'A': ('boundary', 'Names a job this comma does not do here: it closes an opener.'), 'B': ('boundary', 'Names a job this comma does not do here: it closes an opener.'), 'D': ('boundary', 'Names a job this comma does not do here: it closes an opener.'), 'E': ('boundary', 'Names a job this comma does not do here: it closes an opener.'), 'F': ('boundary.opener-comma-missing', 'This comma closes the opener; it has a job.')}),
    'skD4': ('comma-name-the-job', {'A': ('boundary', 'Names a job this comma does not do here: it separates list items.'), 'B': ('boundary', 'Names a job this comma does not do here: it separates list items.'), 'C': ('boundary', 'Names a job this comma does not do here: it separates list items.'), 'E': ('boundary', 'Names a job this comma does not do here: it separates list items.'), 'F': ('boundary.list-punctuation', 'This comma separates list items; it has a job.')}),
    'skD5': ('comma-name-the-job', {'A': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'B': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'C': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'D': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.'), 'E': ('boundary.comma-no-job', 'Gives a job to a comma that has none here.')}),
    'skD6': ('comma-name-the-job', {'A': ('boundary', 'Names a job this comma does not do here: it separates two describing words.'), 'B': ('boundary', 'Names a job this comma does not do here: it separates two describing words.'), 'C': ('boundary', 'Names a job this comma does not do here: it separates two describing words.'), 'D': ('boundary', 'Names a job this comma does not do here: it separates two describing words.'), 'F': ('boundary', 'This comma separates two describing words that can swap places; it has a job.')}),
    'P1': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'B': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.'), 'D': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.')}),
    'P2': ('no-comma-before-preposition', {'B': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.'), 'C': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.'), 'D': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.')}),
    'P3': ('boundary-fanboys-no-new-subject', {'A': ('boundary.comma-no-job', 'No new subject follows "and", so the comma before it has no job.'), 'B': ('boundary.comma-no-job', 'A comma after the joining word has no job.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'P4': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.'), 'C': ('boundary.comma-no-job', 'Moves the comma from between the two describing words to before the noun.'), 'D': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'P5': ('intro-comma-opening-phrase', {'A': ('boundary.opener-comma-missing', 'No comma closes the opener.'), 'B': ('boundary.fragment', 'The stop leaves the opener standing alone as a fragment.'), 'D': ('boundary.fragment', 'The stop leaves the opener standing alone as a fragment.')}),
    'P6': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary', 'Puts a full sentence ("it can live ...") where the extra piece goes, so the sentence breaks.')}),
    'P7': ('no-comma-subject-verb', {'B': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.'), 'C': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'D': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'P8': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'B': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'P9': ('describing-words-swap-test', {'A': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.'), 'B': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.'), 'C': ('boundary.comma-no-job', 'The describing words cannot swap places, so no comma goes between them.')}),
    'P10': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name that tells which botanist, so it is needed.'), 'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'D': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra.')}),
    'P11': ('boundary-comma-fanboys', {'A': ('boundary.fanboys-without-comma', 'A new subject follows the FANBOYS word, so the comma goes before it.'), 'C': ('boundary.fanboys-without-comma', 'The comma goes before the FANBOYS word, not after it.'), 'D': ('boundary.comma-splice', 'Only a comma sits between the two full sentences.')}),
    'P12': ('no-comma-before-preposition', {'B': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.'), 'C': ('boundary.comma-no-job', 'A comma before or after a preposition splits words that work together.'), 'D': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'P13': ('no-comma-subject-verb', {'A': ('boundary.comma-no-job', '"Restoring the theater\'s painted ceiling" is the subject, not an opener; no comma before its verb.'), 'C': ('form.no-real-verb', '"taking" is not a real verb, and the sentence needs one.'), 'D': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.')}),
    'P14': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'B': ('boundary.comma-with-transition', 'No stop before however; a comma after it joins two full sentences.'), 'D': ('boundary.transition-with-other-sentence', 'Puts the stop after however, so it ends the first sentence instead of opening the next.')}),
    'P15': ('comma-name-the-job', {'A': ('boundary.comma-no-job', 'The -self word only adds stress to the noun; a comma beside it has no job.'), 'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'C': ('boundary.comma-no-job', 'The -self word only adds stress to the noun; a comma beside it has no job.')}),
    'P16': ('extra-info-marks-match', {'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-info-marks-missing', 'The dash that opens the extra piece needs a dash to close it.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P17': ('series-semicolon-list', {'A': ('boundary.list-punctuation', 'The items have commas inside them, so a semicolon separates them, also before "and".'), 'C': ('boundary.list-punctuation', 'Leaves out the semicolon before the last item.'), 'D': ('boundary.comma-no-job', 'A comma after the joining word has no job.')}),
    'P18': ('intro-comma-opening-phrase', {'A': ('boundary.opener-comma-missing', 'No comma closes the opener.'), 'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'C': ('boundary.fragment', 'The stop leaves the opener standing alone as a fragment.')}),
    'P19': ('describing-words-swap-test', {'B': ('boundary.comma-no-job', 'A comma between the last describing word and its noun has no job.'), 'C': ('boundary.comma-no-job', 'Leaves out the comma between thick and damp, and puts one before "of", where it has no job.'), 'D': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.')}),
    'P20': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece opened with a comma needs a comma to close it.'), 'B': ('form.no-real-verb', '"showing" is not a real verb, and Marie Tharp needs one.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'E1': ('boundary-fanboys-no-new-subject', {'A': ('boundary.comma-no-job', 'No new subject follows "and", so the comma before it has no job.'), 'C': ('boundary.comma-no-job', 'A comma after the joining word has no job.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'E2': ('no-comma-subject-verb', {'B': ('boundary.comma-no-job', 'A comma between the subject and its verb has no job.'), 'C': ('boundary.comma-no-job', 'A comma between the verb and what completes it has no job.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.')}),
    'E3': ('series-three-or-more', {'A': ('boundary.list-punctuation', 'A list of three or more takes a comma after each item but the last.'), 'B': ('boundary.list-punctuation', 'Separates list items with a semicolon where commas do the job.'), 'D': ('boundary.list-punctuation', 'Puts "and" and a comma after the first item, not before the last.')}),
    'skB1': 'series-three-or-more',
    'skB2': 'series-pair-no-comma',
    'skB3': 'intro-comma-opening-phrase',
    'skB4': 'no-mark-needed',
    'skB5': 'describing-words-swap-test',
    'skB6': 'comma-name-the-job',
}
# ---------------------------------------------------------------- END OF TAGS
