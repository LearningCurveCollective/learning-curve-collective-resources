"""SAT Grammar 6: Apostrophes. Content only.

Every sentence and question here is original to Learning Curve Collective.
Source pages were used for coverage only: which ideas the sheet teaches, not its wording or its examples.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *
from lib_apos import ptree, tree, wspot
from content_commas1 import ext, rule, tab_score, G2

TITLE = 'SAT Grammar 6: Apostrophes'
FILE = 'SAT-Grammar-6-Apostrophes.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 6 &bull; Apostrophes'
TIME = 900
SKILL_ORDER = ['Plural or possessive', 'The possession tree', 'Two nouns in a row', 'Its, their, whose']
EXTRA_JS = ['engine_choose.js', 'engine_spot.js', 'engine_apos.js']
EXTRA_CSS = ['extra_choose.css', 'extra_spot.css', 'extra_apos.css']
G5 = SITE + 'test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'
G7 = SITE + 'test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('plural', 'Plural or Possessive?', 'techniques'), ('tree', 'The Possession Tree', 'techniques'),
               ('two', 'Two Nouns in a Row', 'techniques'), ('pronouns', 'Its, Their, Whose', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

PO = ['Plain plural: no apostrophe', 'Owner: apostrophe']
WO = ['The first word', 'The second word', 'Both', 'Neither']
# owner words for the tree explorer: (word, path through the tree, possessive form)
EXPLORER = [('bird', 0, "bird's"), ('birds', 3, "birds'"), ('class', 1, "class's"), ('classes', 3, "classes'"),
            ('child', 0, "child's"), ('children', 2, "children's"), ('city', 0, "city's"), ('cities', 3, "cities'"),
            ('woman', 0, "woman's"), ('women', 2, "women's"), ('bus', 1, "bus's"), ('buses', 3, "buses'")]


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


def forms_table(head, rows, bold=()):
    """A small table of word forms. `head` is a list of (title, note); cells in the columns listed in `bold` are set in green."""
    th = ''.join('<th>%s%s</th>' % (ty(h), ('<span class="sub">%s</span>' % ty(n)) if n else '') for h, n in head)
    body = ''.join('<tr>' + ''.join('<td%s>%s</td>' % (' class="fm"' if i in bold else '', ty(c)) for i, c in enumerate(r)) + '</tr>' for r in rows)
    return '<div class="forms-wrap"><table class="data-table forms-table"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, body)


def chip(w):
    return '<span class="tword">%s</span>' % w


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'A plain plural takes no apostrophe',
             'More than one, owning nothing: <em>the scientists agree</em>. If you cannot name a job for the apostrophe, leave it out.', 'plural', 'Plural or Possessive?'),
        rule(2, True, 'An owner takes an apostrophe',
             "Try the <em>of</em> test: <em>the lab's results</em> means <em>the results of the lab</em>. The thing owned usually comes right after the owner.", 'plural', 'Plural or Possessive?'),
        rule(3, True, 'Walk the tree to place it',
             "One owner: add <em>'s</em>. A plural that ends in <em>s</em>: add the apostrophe alone. A plural that does not end in <em>s</em>: add <em>'s</em>.", 'tree', 'The Possession Tree'),
        rule(4, True, 'Possessive pronouns take no apostrophe',
             "<em>Its</em>, <em>their</em>, <em>whose</em> and <em>your</em> already show ownership. With an apostrophe, the word is a contraction: <em>it's</em> means <em>it is</em> or <em>it has</em>.", 'pronouns', 'Its, Their, Whose'),
        rule(5, False, 'Two nouns in a row: check each word',
             'The first noun is usually the owner. The second usually takes no apostrophe, unless a noun that it owns comes next.', 'two', 'Two Nouns in a Row'),
        rule(6, False, "After a noun, <em>'s</em> can also mean <em>is</em> or <em>has</em>",
             "<em>The study's been published</em> means <em>the study has been published</em>. Expand it to check.", 'plural', 'Plural or Possessive?'),
    ])


def jobs_grid():
    return tells([
        ('1. Shows an owner', "<em>the bakery<b>'</b>s ovens</em><br>The ovens belong to the bakery. A noun that owns the next noun takes an apostrophe."),
        ('2. Marks a contraction', "<em>it<b>'</b>s</em> = <em>it is</em><br>Two words are pressed into one, and the apostrophe stands where letters were left out. <em>They're</em> = <em>they are</em>."),
        ('No job &#10007;', "<em>The baker<b>'</b>s start at midnight.</em><br><em>Bakers</em> is a plain plural: more than one baker, owning nothing. That apostrophe comes out."),
    ], 3)


def tab_gameplan():
    demo = wspot('tiG1', "{It's} no surprise that the {bakery's} ovens stay hot all night: the {baker's} start work at midnight.", 2, 'bakers',
                 '<em>Bakers</em> is a plain plural. The next word, <em>start</em>, is a verb, so nothing is owned.',
                 ['That apostrophe marks a contraction: <em>It is no surprise</em>.', 'That apostrophe shows an owner: <em>the ovens of the bakery</em>.', None])
    return ''.join([
        sec(1, 'Where the Series Stands'),
        card(p('Grammar 2 to 5 were about the marks that go between the parts of a sentence: periods, semicolons, colons, dashes and commas. This sheet is about a mark that goes inside a word: the apostrophe.')
             + p("Apostrophe questions look different from comma questions. The choices are forms of the same word or two, such as <em>scientists</em>, <em>scientist's</em> and <em>scientists'</em>. Read aloud, they sound the same, so the sound of the sentence cannot settle the question. One question can: <strong>what job does this apostrophe do?</strong>")
             + p(ext(G5, 'Open SAT Grammar 5: Commas 3'), 'margin-bottom:0;')),
        sec(2, 'Two Jobs'),
        card(p('An apostrophe has two jobs. A word that needs neither job takes no apostrophe.') + jobs_grid()
             + p('Try it on one sentence. Three gold words have an apostrophe, and two of those apostrophes have a job. Tap the word whose apostrophe does not.', 'margin:14px 0 0;') + demo
             + hbox(p('<strong>If you cannot name the job, the apostrophe does not belong.</strong> Making a noun plural is not one of the jobs.', 'margin:0;')), green=True),
        sec(3, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.')
             + steps3([('Find what changes', 'Read the whole sentence. Then compare the choices: one noun, two nouns in a row, or a word such as <em>its</em> or <em>their</em>.'),
                       ('Name the job', 'For each word, ask what an apostrophe would do there. Does the noun own the noun after it? Can the word be expanded to <em>it is</em> or <em>they are</em>? If neither, no apostrophe.'),
                       ('Place the mark', 'For an owner, walk the tree: one owner or more than one, then the last letter of the word. For a contraction, expand it and reread the sentence.')])
             + p('The tabs follow those steps. <strong>Plural or Possessive?</strong> covers the first decision: owner or plain plural. <strong>The Possession Tree</strong> places the apostrophe once you know a noun is an owner. <strong>Two Nouns in a Row</strong> applies both checks when two words change at once. <strong>Its, Their, Whose</strong> covers the pronouns, where the pattern runs the other way.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then name the job of each apostrophe in the choices, and check that your answer fits the whole sentence.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(4, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> The comma sheets asked you to name the job of each comma, and to take out a comma that has none. This sheet asks the same question about apostrophes. ' + ext(G5, 'Open SAT Grammar 5: Commas 3')),
    ])


# ====================================================================== PLURAL OR POSSESSIVE?
def tab_plural():
    K = 'Plural or possessive?'
    we = lq('Each spring, the ___ gather at the reservoir to count the cranes that stop there on their way north.',
            ["volunteer's", "volunteers'", 'volunteers', "volunteers's"], 2, 'Plural worked example', 'Plain plural')
    t1 = lq('The ___ report describes three kinds of moth that had not been recorded in the valley before.',
            ['biologists', "biologist's", "biologists's", 'biologist'], 1, 'Plural try it 1', 'Owner')
    t2 = lq('By the end of the dig, the team had cataloged more than four hundred ___ from the site.',
            ["artifact's", "artifacts'", "artifacts's", 'artifacts'], 3, 'Plural try it 2', 'Plain plural')
    t3 = lq('The ___ been translated into more than thirty languages since it first appeared.',
            ['novels', "novel's", "novels'", 'novel'], 1, 'Plural try it 3', "'s for has")
    drills = ''.join([
        choose('tiP1', 'The %s tools hang in the shed.' % chip('gardeners'), PO, 1,
               '<em>Tools</em> is a noun, and the tools belong to the gardeners: <em>the tools of the gardeners</em>. The word is an owner. The next tab shows where its apostrophe goes.', K),
        choose('tiP2', 'The %s hang their tools in the shed.' % chip('gardeners'), PO, 0,
               '<em>Hang</em> is a verb. Nothing belongs to <em>gardeners</em> here, so it is a plain plural.', K),
        choose('tiP3', 'Several %s in the region flooded in April.' % chip('rivers'), PO, 0,
               '<em>In</em> is a preposition. The word names more than one river and owns nothing.', K),
        choose('tiP4', 'The %s banks were lined with sandbags.' % chip('rivers'), PO, 1,
               '<em>Banks</em> is a noun, and the banks belong to the rivers: <em>the banks of the rivers</em>. The word is an owner.', K),
    ])
    return ''.join([
        sec(1, 'Three Forms That Sound the Same'),
        card(p('A noun that ends in <em>s</em> can be a plural, a possessive, or both at once. The forms sound the same, and each one means something different.')
             + forms_table([('Singular', 'one'), ('Plural', 'more than one'), ('Singular possessive', 'belongs to one'), ('Plural possessive', 'belongs to more than one')],
                           [('painter', 'painters', "painter's", "painters'"), ('class', 'classes', "class's", "classes'")], bold=(2, 3))
             + two('Plural: more than one',
                   txt('The painters share a studio.')
                   + small('More than one painter. Nothing in the sentence belongs to them, so the word takes no apostrophe.'),
                   'Possessive: an owner',
                   txt("The painter<b>'</b>s studio faces north.")
                   + small('The studio belongs to the painter. The apostrophe marks the owner.'))
             + hbox(p('<strong>The question to ask:</strong> does this noun own something? If it does, it takes an apostrophe. If it only names more than one, it does not.', 'margin:0;'))),
        tech('The <em>Of</em> Test', label('Concept')
             + p('A possessive can be rewritten with <em>of</em>. If the rewrite works, the noun is an owner.')
             + txt("the painter's brushes = the brushes of the painter &#10003;", "the river's source = the source of the river &#10003;", "this year's harvest = the harvest of this year &#10003;")
             + p("Ownership is a loose idea here. It covers parts (<em>the bridge's cables</em>), traits (<em>the metal's strength</em>), people connected to a place (<em>the city's residents</em>) and time (<em>today's forecast</em>, <em>this year's harvest</em>).")
             + p('If there is nothing to put after <em>of</em>, nothing is owned, and the noun is a plain plural: <em>The painters arrived early.</em>', 'margin-bottom:0;'), 0),
        tech('Look at the Next Word', label('Concept')
             + p('The thing owned usually comes right after the owner, sometimes with a describing word in between. So the word after the blank is a quick first check.')
             + two('A noun comes next: usually an owner',
                   txt("The painter<b>'</b>s brushes are clean.", "The painter<b>'</b>s oldest brushes are clean.")
                   + small('<em>Brushes</em> is a noun, and the brushes belong to the painter.'),
                   'A verb or a preposition comes next: plain plural',
                   txt('The painters clean their brushes.', 'The painters in the studio clean their brushes.')
                   + small('<em>Clean</em> is a verb and <em>in</em> is a preposition. Nothing is owned.'))
             + hbox(p('<strong>The check:</strong> look at the word after the blank. A noun that belongs to the first noun: apostrophe. A verb, a word such as <em>of</em>, <em>in</em> or <em>from</em>, or the end of the sentence: plain plural.', 'margin:0;'))
             + idea('<strong>Confirm with <em>of</em>.</strong> The next-word check is a first look, not a rule. In <em>The city gave the volunteers awards</em>, a noun follows <em>volunteers</em>, but nothing is owned: the city gave awards to the volunteers. The <em>of</em> test settles it, because <em>the awards of the volunteers</em> is not what the sentence says.'), 1),
        tech("After a Noun, <em>'s</em> Can Mean <em>Is</em> or <em>Has</em>", label('Concept')
             + p("The apostrophe's second job, the contraction, can also appear on a noun. This use is more common in speech than in formal writing. It is worth recognizing so that you can tell it apart from ownership.")
             + txt("The museum<b>'</b>s closed on Mondays. = The museum is closed on Mondays.", "The study<b>'</b>s been published. = The study has been published.")
             + p('Expand the word to check. A verb form usually comes next (<em>closed</em>, <em>been</em>, <em>growing</em>), not a noun that is owned.', 'margin-bottom:0;'), 2),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find what changes.</strong> One noun, in four forms. Three of them have an apostrophe.')
            + p('<strong>Name the job.</strong> Look at the next word: <em>gather</em> is a verb. Try <em>of</em>: nothing in the sentence belongs to the volunteers. The word is not a contraction either, because <em>the volunteer is gather</em> does not work.')
            + p('<strong>No job, no apostrophe.</strong> The sentence needs a plain plural: <strong>volunteers</strong>.')), 0),
        tech('Try it', label('Try It') + t1 + check(
            p("Look at the next word: <em>report</em> is a noun. Try <em>of</em>: <em>the report of the biologist</em>. That works, so the noun is an owner and takes an apostrophe: <strong>biologist's</strong>. <em>Biologists's</em> is not a correct form."))
             + t2 + check(
            p('The next word is <em>from</em>, a preposition. Nothing belongs to the artifacts, so the word is a plain plural: <strong>artifacts</strong>.'))
             + t3 + check(
            p("The next word is <em>been</em>, part of a verb, so nothing is owned. Expand the choice that ends in <em>'s</em>: <em>The novel has been translated.</em> That is a complete sentence, and <em>it</em> later in the sentence points to one novel: <strong>novel's</strong>. Each of the other choices leaves <em>been</em> without <em>has</em>.")), 1),
        tech('Try It: Plural or Possessive?', label('Try It')
             + p('The gold word is written with no apostrophe. Decide whether it needs one. Look at the next word, then confirm with <em>of</em>.') + drills, 2),
    ])


# ====================================================================== THE POSSESSION TREE
def tab_tree():
    we = lq('The two ___ hulls are painted different colors so that passengers can tell the boats apart.',
            ["ferry's", 'ferries', "ferrys'", "ferries'"], 3, 'Tree worked example', 'Plural owner ending in s')
    t1 = lq("The clinic's new wing was planned around ___ needs: low counters, bright colors, and a play area in the waiting room.",
            ['childrens', "childrens'", "children's", 'children'], 2, 'Tree try it 1', 'Plural owner without s')
    t2 = lq('A small ___ first year often decides whether it will last.',
            ["business's", 'businesses', "businesses'", 'business'], 0, 'Tree try it 2', 'One owner ending in s')
    walks = ''.join([
        tree('tiT1', 'the nest of the wasps', 'the ___ nest', 'the wasps', 'wasps', 3, "wasps'",
             'More than one wasp, and <em>wasps</em> ends in <em>s</em>. The apostrophe goes after the whole word.'),
        tree('tiT2', 'the lens of the camera', 'the ___ lens', 'the camera', 'camera', 0, "camera's",
             "One camera, and <em>camera</em> does not end in <em>s</em>. Add <em>'s</em>."),
        tree('tiT3', 'the votes of the women', 'the ___ votes', 'the women', 'women', 2, "women's",
             "More than one woman. <em>Women</em> does not end in <em>s</em>, so it takes <em>'s</em>."),
        tree('tiT4', 'the office of the boss', 'the ___ office', 'the boss', 'boss', 1, "boss's",
             "One boss. The word ends in <em>s</em>, and one owner still takes <em>'s</em>."),
    ])
    return ''.join([
        sec(1, 'Two Questions Place the Apostrophe'),
        card(p('Once you know that a noun is an owner, two questions place the apostrophe. First: is there one owner or more than one? Second: does the owner word end in <em>s</em>?')
             + ptree(EXPLORER)
             + hbox(p("<strong>Three of the four paths end in <em>'s</em>.</strong> Only a plural owner that already ends in <em>s</em> takes the apostrophe alone.", 'margin:0;')), green=True),
        tech('Write the Owner First', label('Concept')
             + p('The apostrophe goes after the whole owner word. So write the owner first, the way it would look with nothing owned: one <em>bird</em>, or several <em>birds</em>. Then add the mark.')
             + two('One owner',
                   txt("bird &rarr; bird<b>'s</b>", "the bird's wings")
                   + small('The wings of one bird.'),
                   'More than one owner',
                   txt("birds &rarr; birds<b>'</b>", "the birds' wings")
                   + small('The wings of several birds. The owner word already ends in <em>s</em>, so the apostrophe goes after it and no second <em>s</em> is added.'))
             + tells([
                 ('Common mistake: splitting the owner word', "<em>the citie's parks</em> &#10007;<br>The owner is <em>city</em> or <em>cities</em>. Neither one is <em>citie</em>, so the apostrophe cannot go there. One city: <em>the city's parks</em>. Several: <em>the cities' parks</em>."),
                 ('Common mistake: a doubled ending', "<em>the birds's wings</em> &#10007;<br>A plural that ends in <em>s</em> takes the apostrophe alone: <em>the birds' wings</em>."),
             ]), 0),
        tech('One Owner That Ends in <em>S</em>', label('Concept')
             + p("Some singular nouns end in <em>s</em>: <em>class</em>, <em>bus</em>, <em>business</em>, <em>witness</em>. One owner still takes <em>'s</em>.")
             + txt("the class's schedule", "the bus's route", "the business's first year")
             + p("Compare the plural owners, which take the apostrophe alone: <em>the classes' schedules</em>, <em>the buses' routes</em>, <em>the businesses' owners</em>.")
             + idea("<strong>Names that end in <em>s</em>.</strong> For a name such as <em>Dickens</em>, some writers add only an apostrophe (<em>Dickens' novels</em>) and others add <em>'s</em> (<em>Dickens's novels</em>). Style guides differ, so this sheet does not practice that case."), 1),
        tech('Plurals That Do Not End in <em>S</em>', label('Concept')
             + p("A few common plurals are formed without <em>s</em>. Because the owner word does not end in <em>s</em>, it takes <em>'s</em>, the same as a singular.")
             + forms_table([('One', ''), ('More than one', ''), ('Owner: more than one', '')],
                           [('child', 'children', "children's"), ('woman', 'women', "women's"), ('man', 'men', "men's"), ('person', 'people', "people's")], bold=(2,))
             + idea("<strong>Common mistake.</strong> <em>The childrens' books</em> puts the apostrophe after a word that does not exist. Write the owner first: <em>children</em>. Then add <em>'s</em>: <em>the children's books</em>."), 2),
        tech('One or More Than One? The Sentence Decides', label('Concept')
             + p("<em>The bird's wings</em> and <em>the birds' wings</em> sound the same. When both forms are in the choices, look for a clue in the rest of the sentence.")
             + tells([
                 ('Words that point to one', "<em>a</em>, <em>an</em>, <em>each</em>, <em>every</em>, <em>this</em>, <em>one</em><br><em>Each hive's queen lays the eggs.</em>"),
                 ('Words that point to more than one', "<em>two</em>, <em>both</em>, <em>several</em>, <em>many</em>, <em>these</em>, <em>various</em><br><em>Both hives' queens survived the winter.</em>"),
                 ('A pronoun elsewhere', "<em>It</em>, <em>he</em> or <em>she</em> points to one owner. <em>They</em> or <em>their</em> points to more than one.<br><em>The explorers' notes describe what they saw.</em>"),
                 ('A kind of thing in general', "With <em>the</em>, a singular noun can stand for a whole kind: <em>the honeybee's dance</em> is the dance that honeybees do."),
             ]), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Name the job.</strong> <em>Hulls</em> is a noun, and the hulls belong to the ferries: <em>the hulls of the two ferries</em>. The noun is an owner, so the plain plural <em>ferries</em> is out.')
            + p('<strong>Question 1: one owner or more than one?</strong> <em>Two</em> and <em>the boats</em> both point to more than one. Write the owner first: <em>ferries</em>.')
            + p("<strong>Question 2: does the owner word end in <em>s</em>?</strong> Yes, so it takes the apostrophe alone: <strong>ferries'</strong>. <em>Ferrys'</em> puts the apostrophe after a word that does not exist.")), 1),
        tech('Try it', label('Try It') + t1 + check(
            p("<em>Needs</em> is a noun, and the needs belong to children. The owner word is <em>children</em>, a plural that does not end in <em>s</em>, so it takes <em>'s</em>: <strong>children's</strong>. <em>Childrens</em> is not a word, and plain <em>children</em> would leave the needs without an owner."))
             + t2 + check(
            p("<em>A</em> and <em>it</em> both point to one business, and the first year belongs to it. One owner takes <em>'s</em>, even when the word already ends in <em>s</em>: <strong>business's</strong>.")), 2),
        tech('Try It: Walk the Tree', label('Try It')
             + p('Read the phrase, then answer the two questions. The tree writes the word.') + walks, 0),
    ])


# ====================================================================== TWO NOUNS IN A ROW
def tab_two():
    K = 'Which word gets an apostrophe?'
    we = lq('Engineers inspect the ___ for rust each spring, after the ice on the river has broken up.',
            ["bridges cable's", "bridge's cables", "bridges' cable's", "bridge's cable's"], 1, 'Two nouns worked example', 'Owner, then plain plural')
    t1 = lq('The two ___ were built a century apart, but both are still opened by hand.',
            ["canal's locks", "canals' locks", "canals lock's", "canals' lock's"], 1, 'Two nouns try it 1', 'Plural owner, then plain plural')
    t2 = lq('The ___ notebooks, which fill three shelves of the archive, record every experiment she ran.',
            ["laboratory's director's", "laboratories director's", "laboratory's directors", "laboratory's directors'"], 0, 'Two nouns try it 2', 'Chain of owners')
    drills = ''.join([
        choose('tiW1', 'The %s %s lead tours in four languages.' % (chip('museums'), chip('guides')), WO, 0,
               "The guides belong to the museum, so the first word is an owner. <em>Lead</em> is a verb, so <em>guides</em> is a plain plural: <em>The museum's guides lead tours.</em>", K),
        choose('tiW2', 'Several %s hired new %s this spring.' % (chip('museums'), chip('guides')), WO, 3,
               '<em>Hired</em> is a verb, and <em>this spring</em> tells when. Neither word owns anything, so both are plain plurals.', K),
        choose('tiW3', 'The %s %s office is on the second floor.' % (chip('museums'), chip('directors')), WO, 2,
               "A chain: the office of the director of the museum. Each owner takes an apostrophe: <em>The museum's director's office</em>.", K),
        choose('tiW4', 'The city has three %s, and the %s union represents workers at all of them.' % (chip('museums'), chip('guides')), WO, 1,
               "A comma and <em>and</em> follow <em>museums</em>, so it owns nothing. The union belongs to the guides: <em>the guides' union</em>.", K),
    ])
    return ''.join([
        sec(1, 'Two Words Change at Once'),
        card(p("Some apostrophe questions put two nouns in the blank. The choices then mix the forms of both words: <em>museum's guides</em>, <em>museums guide's</em>, <em>museums' guide's</em>, <em>museum's guide's</em>. At a glance, they look alike.")
             + p('Take the words one at a time. Each word gets its own check.')
             + txt('The ___ lead tours in four languages.')
             + tells([
                 ('First word: is it an owner?', 'Try <em>of</em> with the second word: <em>the guides of the museum</em>. That works, so the first word takes an apostrophe, and the tree places it.'),
                 ('Second word: is it an owner?', 'Look at what comes after it. <em>Lead</em> is a verb, so the second word owns nothing. It is a plain plural.'),
             ])
             + txt("The museum<b>'</b>s guides lead tours in four languages.")
             + hbox(p('<strong>The usual pattern:</strong> the first noun is the owner and takes the apostrophe. The second noun is the thing owned and takes none.', 'margin:0;'))
             + idea('<strong>One noun in the blank.</strong> The same checks apply when the blank holds only the first noun. Read past the blank: if the next word is a noun that belongs to the first one, the blank needs an owner.')),
        tech('Cross Out by Word', label('Concept')
             + p("Settling one word can remove two or three choices at once. Start with the word that is easier to judge.")
             + p("In the example above, <em>lead</em> is a verb, so <em>guides</em> is a plain plural. That removes the three choices that contain <em>guide's</em>, and one choice is left. When more than one choice is left, walk the tree for the first word.", 'margin-bottom:0;'), 0),
        tech('When the Second Noun Is an Owner Too', label('Concept')
             + p('Sometimes the ownership runs in a chain: the second noun owns a third. Then each owner takes its own apostrophe.')
             + txt("The museum<b>'</b>s founder<b>'</b>s portrait hangs in the lobby.")
             + p('Check each link with <em>of</em>: <em>the portrait of the founder of the museum</em>. The check is the same: look at what follows the second noun.', 'margin-bottom:0;'), 1),
        tech('A Pronoun and a Noun', label('Concept')
             + p('The first word in the blank can be a pronoun such as <em>its</em> or <em>their</em>. Check the two words separately here too.')
             + txt('The comet is visible for only a few weeks before its tail fades.')
             + p('First word: <em>it is tail</em> does not work, so the word is the possessive <em>its</em>, with no apostrophe. Second word: <em>fades</em> is a verb, so <em>tail</em> owns nothing. ' + tablink('pronouns', 'See Its, Their, Whose'), 'margin-bottom:0;'), 2),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find what changes.</strong> Two nouns, <em>bridge</em> and <em>cable</em>, each with or without an apostrophe.')
            + p("<strong>Second word first.</strong> After the blank comes <em>for</em>, a preposition. Nothing belongs to the cables, so the word is a plain plural. Cross out the three choices that contain <em>cable's</em>.")
            + p("<strong>Check what is left.</strong> <em>The cables of the bridge</em> works, so <em>bridge</em> is an owner, and one owner takes <em>'s</em>: <strong>bridge's cables</strong>.")), 0),
        tech('Try it', label('Try It') + t1 + check(
            p("<em>Were</em> is a verb, so <em>locks</em> is a plain plural. <em>Two</em> and <em>both</em> point to more than one canal. Write the owner first: <em>canals</em>. It ends in <em>s</em>, so it takes the apostrophe alone: <strong>canals' locks</strong>."))
             + t2 + check(
            p("A noun follows the second word: the notebooks belong to the director, and the director belongs to the laboratory. Each owner takes an apostrophe. <em>She</em> points to one director, so the second word takes <em>'s</em>: <strong>laboratory's director's</strong>.")), 1),
        tech('Try It: Which Word Gets an Apostrophe?', label('Try It')
             + p('The gold words are written with no apostrophes. Decide which of them is an owner.') + drills, 2),
    ])


# ====================================================================== ITS, THEIR, WHOSE
def tab_pronouns():
    K = 'Expand it'
    we = lq('An octopus can change the color of ___ skin in less than a second, which helps it hide from predators.',
            ["it's", "its'", 'their', 'its'], 3, 'Pronouns worked example', 'its')
    t1 = lq('Although ___ often mistaken for bees, hoverflies have no stinger and are harmless to people.',
            ['their', 'there', "they're", "it's"], 2, 'Pronouns try it 1', "they're")
    t2 = lq('Ada Lovelace, ___ notes on the Analytical Engine were published in 1843, is often described as an early computer programmer.',
            ["who's", 'whose', 'who', 'whom'], 1, 'Pronouns try it 2', 'whose')
    t3 = lq('The lighthouse no longer guides ships, but ___ become one of the most photographed buildings on the coast.',
            ['its', "it's", "its'", 'their'], 1, 'Pronouns try it 3', "it's for it has")
    drills = ''.join([
        choose('tiE1', 'The river overflowed ___ banks twice last spring.', ['its', "it's"], 0,
               '<em>It is banks</em> does not work. The banks belong to the river, and the possessive <em>its</em> takes no apostrophe.', K),
        choose('tiE2', '___ been ten years since the river last flooded.', ['Its', "It's"], 1,
               '<em>It has been ten years.</em> The expanded words fit, so the apostrophe belongs.', K),
        choose('tiE3', 'The engineers checked ___ instruments before the launch.', ['their', "they're", 'there'], 0,
               '<em>They are instruments</em> does not work. The instruments belong to the engineers.', K),
        choose('tiE4', '___ planning to launch before noon.', ['Their', "They're", 'There'], 1,
               '<em>They are planning to launch before noon.</em> The expanded words fit.', K),
        choose('tiE5', '___ are three launch windows this week.', ['Their', "They're", 'There'], 2,
               '<em>They are are</em> does not work, and nothing is owned. <em>There are</em> introduces the three launch windows.', K),
        choose('tiE6', 'The scientist ___ leading the study grew up nearby.', ['whose', "who's"], 1,
               '<em>The scientist who is leading the study.</em> The expanded words fit.', K),
    ])
    return ''.join([
        sec(1, 'Pronouns Run the Other Way'),
        card(p('A noun that owns something takes an apostrophe. A pronoun that owns something does not. <em>Its</em>, <em>their</em>, <em>whose</em> and <em>your</em> are already possessive words, the same way <em>his</em> and <em>her</em> are.')
             + p('With these words, the apostrophe does its other job: it marks a contraction, two words pressed into one.')
             + forms_table([('Possessive', 'no apostrophe'), ('Contraction', 'apostrophe'), ('Expand it', '')],
                           [('its', "it's", 'it is, it has'), ('their', "they're", 'they are'), ('whose', "who's", 'who is, who has'), ('your', "you're", 'you are')], bold=(0, 1))
             + hbox(p('<strong>The check:</strong> expand the contraction and reread the sentence. If the two words fit, keep the apostrophe. If they do not, use the possessive form.', 'margin:0;'))),
        tech("<em>Its</em> and <em>It's</em>", label('Concept')
             + two('Its: belongs to it',
                   txt('The river overflowed its banks.')
                   + small('Expand to check: <em>The river overflowed it is banks.</em> That does not work, so no apostrophe.'),
                   "It's: it is, or it has",
                   txt("It<b>'</b>s the longest river in the state.", "It<b>'</b>s flooded twice this year.")
                   + small('<em>It is the longest river in the state. It has flooded twice this year.</em> Both work.'))
             + tells([
                 ("<em>Its'</em> and <em>its's</em>", 'Neither one is a word. A choice that contains either can be crossed out.'),
                 ('What comes next', "A noun usually follows <em>its</em>, sometimes after a describing word: <em>its banks</em>, <em>its long history</em>. After <em>it's</em>, no noun that belongs to <em>it</em> follows: <em>it's the longest river</em>, <em>it's been ten years</em>."),
             ]), 0),
        tech("<em>Their</em>, <em>They're</em> and <em>There</em>", label('Concept')
             + tells([
                 ('Their: belongs to them', '<em>The bakers hung up their aprons.</em><br>A noun usually follows.'),
                 ("They're: they are", "<em>They<b>'</b>re closing early today.</em><br>Expand it: <em>They are closing early today.</em>"),
                 ('There: a place, or <em>there is</em>', '<em>The oven is over there.</em><br><em>There are six loaves left.</em>'),
             ], 3)
             + p("Try <em>they are</em> first. If it fits, write <em>they're</em>. If not, ask whether something belongs to them: that is <em>their</em>. What is left is <em>there</em>, for a place or for <em>there is</em> and <em>there are</em>.", 'margin:10px 0 0;'), 1),
        tech("<em>Whose</em> and <em>Who's</em>, <em>Your</em> and <em>You're</em>", label('Concept')
             + p('The same check covers the other pairs.')
             + txt('The architect whose design won the contest is from Lagos.', "The architect who<b>'</b>s leading the project is from Lagos.")
             + p("Expand <em>who's</em> to <em>who is</em> or <em>who has</em>. <em>The architect who is design won</em> does not work, so the first sentence takes <em>whose</em>. <em>Whose</em> can point to a thing as well as a person: <em>a bridge whose cables need repair</em>.")
             + txt("Check your work before you<b>'</b>re finished.")
             + p('<em>You are work</em> does not fit, and <em>you are finished</em> does.', 'margin-bottom:0;'), 2),
        tech('<em>Its</em> or <em>Their</em>? Count the Owners', label('Concept')
             + p('Some questions put <em>its</em> and <em>their</em> in the same set of choices. Find the noun that the pronoun stands for. One thing: <em>its</em>. More than one: <em>their</em>.')
             + txt('The glacier has lost a third of its ice.', 'The glaciers have lost a third of their ice.')
             + p("The same count applies to the contractions: <em>it's</em> for one, <em>they're</em> for more than one.", 'margin-bottom:0;'), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find what changes.</strong> The choices are forms of <em>it</em> and <em>they</em>.')
            + p("<strong>Name the job.</strong> Expand the contraction: <em>the color of it is skin</em> does not work, so <em>it's</em> is out. <em>Its'</em> is not a word.")
            + p('<strong>Count the owners.</strong> The skin belongs to <em>an octopus</em>, one animal, and <em>it</em> later in the sentence agrees. The answer is <strong>its</strong>, not <em>their</em>.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p("Expand it: <em>Although they are often mistaken for bees</em>. That fits, and <em>hoverflies</em> is plural, so the answer is <strong>they're</strong>. Nothing belongs to them here, and no place is named."))
             + t2 + check(
            p("Expand <em>who's</em>: <em>who is notes</em> does not work. The notes belong to Lovelace, so the sentence needs the possessive: <strong>whose</strong>."))
             + t3 + check(
            p("Expand it: <em>it has become one of the most photographed buildings</em>. That fits, so the apostrophe belongs: <strong>it's</strong>. The next word, <em>become</em>, is a verb form, not something the lighthouse owns.")), 2),
        tech('Try It: Expand It', label('Try It')
             + p('Choose the word that fits the blank. Expand the contraction and reread.') + drills, 0),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KT, KE = 'Two nouns in a row', 'Expand it'
    A = ''.join([
        tree('skA1', 'the wings of the hawk', 'the ___ wings', 'the hawk', 'hawk', 0, "hawk's",
             "One hawk, and <em>hawk</em> does not end in <em>s</em>. Add <em>'s</em>.", scored=True),
        tree('skA2', 'the wings of the hawks', 'the ___ wings', 'the hawks', 'hawks', 3, "hawks'",
             'More than one hawk, and <em>hawks</em> ends in <em>s</em>. The apostrophe goes after the whole word, with no second <em>s</em>.', scored=True),
        tree('skA3', 'the songs of the children', 'the ___ songs', 'the children', 'children', 2, "children's",
             "More than one child. <em>Children</em> does not end in <em>s</em>, so it takes <em>'s</em>.", scored=True),
        tree('skA4', 'the route of the bus', 'the ___ route', 'the bus', 'bus', 1, "bus's",
             "One bus. The word ends in <em>s</em>, and one owner still takes <em>'s</em>.", scored=True),
        tree('skA5', 'the routes of the buses', 'the ___ routes', 'the buses', 'buses', 3, "buses'",
             'More than one bus, and <em>buses</em> ends in <em>s</em>. The apostrophe goes after the whole word.', scored=True),
        tree('skA6', 'the voices of the people', 'the ___ voices', 'the people', 'people', 2, "people's",
             "More than one person. <em>People</em> does not end in <em>s</em>, so it takes <em>'s</em>.", scored=True),
    ])
    B = ''.join([
        wspot('skB1', "The {library's} oldest {map's} show the {river's} original course.", 1, 'maps',
              '<em>Maps</em> is a plain plural. The next word, <em>show</em>, is a verb, so nothing is owned.',
              ['That apostrophe shows an owner: <em>the oldest maps of the library</em>.', None, 'That apostrophe shows an owner: <em>the original course of the river</em>.'], scored=True),
        wspot('skB2', "The fox slipped back to {it's} den after the {farmer's} dogs chased it from the {orchard's} edge.", 0, 'its',
              'Expand it: <em>back to it is den</em> does not work. The den belongs to the fox, and the possessive <em>its</em> takes no apostrophe.',
              [None, 'That apostrophe shows an owner: <em>the dogs of the farmer</em>.', 'That apostrophe shows an owner: <em>the edge of the orchard</em>.'], scored=True),
        wspot('skB3', "{They're} repairing the {bridge's} railings this week, so {driver's} should expect delays.", 2, 'drivers',
              '<em>Drivers</em> is a plain plural. The next word, <em>should</em>, is part of a verb, so nothing is owned.',
              ['That apostrophe marks a contraction: <em>They are repairing</em>.', 'That apostrophe shows an owner: <em>the railings of the bridge</em>.', None], scored=True),
        wspot('skB4', "The {children's} choir sang at both {concert's}, and {it's} now preparing for a spring tour.", 1, 'concerts',
              '<em>Concerts</em> is a plain plural. A comma follows it, and nothing is owned.',
              ['That apostrophe shows an owner: <em>the choir of the children</em>.', None, 'That apostrophe marks a contraction: <em>it is now preparing</em>.'], scored=True),
        wspot('skB5', "The two {artists'} studio is small, but {they're} paintings fill the {gallery's} largest room.", 1, 'their',
              'Expand it: <em>they are paintings fill</em> does not work. The paintings belong to the artists, so the word is the possessive <em>their</em>.',
              ['That apostrophe shows an owner: <em>the studio of the two artists</em>.', None, 'That apostrophe shows an owner: <em>the largest room of the gallery</em>.'], scored=True),
        wspot('skB6', "The chef {who's} recipes fill the {restaurant's} menu says that {she's} never written one down.", 0, 'whose',
              'Expand it: <em>the chef who is recipes</em> does not work. The recipes belong to the chef, so the word is <em>whose</em>.',
              [None, 'That apostrophe shows an owner: <em>the menu of the restaurant</em>.', 'That apostrophe marks a contraction: <em>she has never written one down</em>.'], scored=True),
    ])
    C = ''.join([
        choose('skC1', 'The ___ are stored in a cool, dry room.', ["archive's letters", "archives letter's", "archive's letter's", 'archives letters'], 0,
               "<em>Are</em> is a verb, so <em>letters</em> is a plain plural. The letters belong to the archive, and one owner takes <em>'s</em>.", KT, scored=True),
        choose('skC2', 'The two ___ meet at the edge of town.', ["river's currents", "rivers' currents", "rivers current's", "rivers' current's"], 1,
               '<em>Meet</em> is a verb, so <em>currents</em> is a plain plural. <em>Two</em> points to more than one river, and <em>rivers</em> ends in <em>s</em>, so it takes the apostrophe alone.', KT, scored=True),
        choose('skC3', 'The ___ were printed in three languages.', ["childrens' books", "children's books", 'childrens books', "children's book's"], 1,
               "<em>Were</em> is a verb, so <em>books</em> is a plain plural. The owner word is <em>children</em>, which does not end in <em>s</em>, so it takes <em>'s</em>.", KT, scored=True),
        choose('skC4', 'The ___ desk still sits in the front hall.', ["schools founder's", "school's founders", "school's founder's", "schools' founders"], 2,
               'A chain: the desk of the founder of the school. A noun follows the second word, so both words are owners.', KT, scored=True),
        choose('skC5', 'The ___ are listed on a card inside the door.', ["bus's stops", "buses stop's", "bus's stop's", 'buses stops'], 0,
               "<em>Are</em> is a verb, so <em>stops</em> is a plain plural. The stops belong to the bus. One owner takes <em>'s</em>, even when the word ends in <em>s</em>.", KT, scored=True),
        choose('skC6', 'Over time, the ___ have worn a path across the field.', ["hikers boot's", "hiker's boots'", "hikers' boots", 'hikers boots'], 2,
               '<em>Have</em> is a verb, so <em>boots</em> is a plain plural. The boots belong to the hikers, so the first word is an owner. <em>Hikers</em> ends in <em>s</em> and takes the apostrophe alone.', KT, scored=True),
    ])
    D = ''.join([
        choose('skD1', 'The museum extended ___ hours for the summer.', ['its', "it's", "its'"], 0,
               "<em>It is hours</em> does not work. The hours belong to the museum, and <em>its</em> takes no apostrophe. <em>Its'</em> is not a word.", KE, scored=True),
        choose('skD2', '___ been open on Sundays since June.', ['Its', "It's", "Its'"], 1,
               '<em>It has been open on Sundays.</em> The expanded words fit, so the apostrophe belongs.', KE, scored=True),
        choose('skD3', 'The bakers start ___ shift at midnight.', ['their', "they're", 'there'], 0,
               '<em>They are shift</em> does not work. The shift belongs to the bakers.', KE, scored=True),
        choose('skD4', 'By four in the morning, ___ shaping the first loaves.', ['their', "they're", 'there'], 1,
               '<em>They are shaping the first loaves.</em> The expanded words fit.', KE, scored=True),
        choose('skD5', 'The trail is steep, and few hikers camp ___ overnight.', ['their', "they're", 'there'], 2,
               'The word names a place: on the trail. <em>They are</em> does not fit, and nothing is owned.', KE, scored=True),
        choose('skD6', 'The author ___ first novel won the prize is writing a second.', ['whose', "who's"], 0,
               '<em>Who is first novel</em> does not work. The novel belongs to the author.', KE, scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with naming the job of an apostrophe is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Walk the Tree', 'Read the phrase and answer the two questions. If the path is not right, the feedback points to the question to try again.', A, 0),
        setbox('B', 'Find the Extra Apostrophe', 'Each sentence has three gold words with an apostrophe. One of those apostrophes has no job. Tap that word. If you tap a word that is correct, the feedback names the job its apostrophe does.', B, 1),
        setbox('C', 'Two Nouns in a Row', 'Choose the pair that fits the blank. Check each word separately.', C, 2),
        setbox('D', 'Expand It', 'Choose the word that fits the blank. Expand the contraction and reread.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    PP, PT, TN, PR = SKILL_ORDER
    q("Each autumn, ___ from across the valley gather in the town square to sell the last of the season's apples.",
      ["farmer's", "farmers'", 'farmers', "farmers's"], 2, PP, 'Plain plural',
      'After the blank comes <em>from</em>, a preposition, and then the verb <em>gather</em>. Nothing belongs to the farmers, so the word is a plain plural with no apostrophe.')
    q('A ___ wings can beat more than fifty times per second, fast enough to let the bird hover in front of a flower.',
      ['hummingbirds', "hummingbird's", "hummingbirds'", "hummingbirds's"], 1, PT, 'One owner',
      "<em>Wings</em> is a noun, and the wings belong to the hummingbird. <em>A</em> and <em>the bird</em> point to one owner, and one owner takes <em>'s</em>.")
    q('The giant sequoia owes ___ long life in part to thick bark that resists fire.',
      ["it's", "its'", 'their', 'its'], 3, PR, 'its',
      "Expand the contraction: <em>owes it is long life</em> does not work. The long life belongs to the sequoia, one tree, so the word is the possessive <em>its</em>. <em>Its'</em> is not a word.")
    q('The observatory sits far from any city, so the ___ can record faint objects that would be lost in a brighter sky.',
      ["telescope's sensors", "telescopes sensor's", "telescopes' sensor's", "telescope's sensor's"], 0, TN, 'Owner, then plain plural',
      "After the blank comes <em>can record</em>, a verb, so <em>sensors</em> is a plain plural. That removes the three choices that contain <em>sensor's</em>. The sensors belong to the telescope, and one owner takes <em>'s</em>.")
    q('Monarch butterflies are known for ___ long autumn migration, which can cover thousands of miles.',
      ["they're", 'there', 'their', 'its'], 2, PR, 'their',
      'Expand the contraction: <em>known for they are long autumn migration</em> does not work. The migration belongs to the butterflies, more than one, so the word is <em>their</em>, not <em>its</em>.')
    q('The two ___ notes agree on nearly every detail, even though the travelers never met.',
      ["explorer's", 'explorers', "explorers's", "explorers'"], 3, PT, 'Plural owner ending in s',
      '<em>Notes</em> is a noun, and the notes belong to the explorers. <em>Two</em> points to more than one owner. <em>Explorers</em> ends in <em>s</em>, so it takes the apostrophe alone.')
    q('The old ___ been converted into apartments, but its clock tower still keeps time.',
      ['factories', "factory's", "factories'", 'factory'], 1, PP, "'s for is or has",
      "The next word is <em>been</em>, part of a verb, so nothing is owned. Expand the choice that ends in <em>'s</em>: <em>The old factory has been converted.</em> That fits, and <em>its</em> points to one factory. Each of the other choices leaves <em>been</em> without <em>has</em>.")
    q('Although the three ___ differ in size, all of them were cast at the same foundry in 1887.',
      ["church's bells", "churches bell's", "churches' bells", "churches' bell's"], 2, TN, 'Plural owner, then plain plural',
      '<em>Differ</em> is a verb, so <em>bells</em> is a plain plural. <em>Three</em> counts the churches, so the owner is plural. <em>Churches</em> ends in <em>s</em> and takes the apostrophe alone.')
    q('The exhibit traces how American ___ roles in the workforce changed during the 1940s.',
      ['womens', "womens'", 'women', "women's"], 3, PT, 'Plural owner without s',
      "<em>Roles</em> is a noun, and the roles belong to women. The owner word is <em>women</em>, a plural that does not end in <em>s</em>, so it takes <em>'s</em>. <em>Womens</em> is not a word, and plain <em>women</em> would leave the roles without an owner.")
    q('Although the red panda shares part of its name with the giant panda, ___ more closely related to raccoons and weasels.',
      ['its', "it's", "its'", "they're"], 1, PR, "it's",
      "Expand it: <em>it is more closely related to raccoons and weasels</em>. That fits, so the apostrophe belongs. <em>The red panda</em> is one kind of animal, so <em>they're</em> does not match it.")
    q('The archive holds more than two thousand ___ from sailors who worked on the Great Lakes in the 1800s.',
      ['letters', "letter's", "letters'", "letters's"], 0, PP, 'Plain plural',
      'After the blank comes <em>from</em>, a preposition. Nothing belongs to the letters, so the word is a plain plural with no apostrophe.')
    q('The ___ journal, which she kept throughout the voyage, describes each island in careful detail.',
      ["expedition's leader's", "expeditions leader's", "expedition's leaders", "expedition's leaders'"], 0, TN, 'Chain of owners',
      "A noun follows the blank: the journal belongs to the leader, and the leader belongs to the expedition. Each owner takes an apostrophe. <em>She</em> points to one leader, so the second word takes <em>'s</em>.")
    q('The award went to Nia Okafor, a chemist ___ research on battery materials has cut charging times in half.',
      ["who's", 'whose', 'whos', 'who'], 1, PR, 'whose',
      "Expand the contraction: <em>a chemist who is research</em> does not work. The research belongs to the chemist, so the sentence needs the possessive <em>whose</em>.")
    q('Each ___ final project is displayed in the main hallway for a week.',
      ["class's", 'classes', "classes'", "classes's"], 0, PT, 'One owner ending in s',
      "<em>Final project</em> belongs to the class, and <em>each</em> points to one class at a time. One owner takes <em>'s</em>, even when the word already ends in <em>s</em>.")
    q("The festival's organizers expect this ___ to be the largest in the event's history.",
      ['years crowds', "year's crowd's", "years' crowds", "year's crowds"], 3, TN, 'Time word as owner',
      "A time word can be an owner: <em>the crowds of this year</em>. <em>This</em> points to one year, so the first word takes <em>'s</em>. After the blank comes <em>to be</em>, a verb, so <em>crowds</em> is a plain plural.")
    q('The reserve protects one of the last old-growth forests in the region, and more than two hundred kinds of birds nest ___',
      ['there.', 'their.', "they're.", "there's."], 0, PR, 'there',
      'The word names a place: in the forest. Nothing follows the blank, so nothing is owned, and <em>they are</em> does not fit after <em>nest</em>.')
    q('After the storm, all four ___ roofs needed repairs, but only the barn nearest the creek had flooded.',
      ["barn's", 'barns', "barns'", "barns's"], 2, PT, 'Plural owner ending in s',
      '<em>Roofs</em> is a noun, and the roofs belong to the barns. <em>All four</em> points to more than one owner. <em>Barns</em> ends in <em>s</em>, so it takes the apostrophe alone.')
    q('Sea otters often wrap themselves in kelp before they sleep so that ___ not carried away by the current.',
      ['their', 'there', 'its', "they're"], 3, PR, "they're",
      'Expand it: <em>so that they are not carried away by the current</em>. That fits, so the apostrophe belongs. Nothing after the blank is owned, and no place is named.')
    q('The ___ decision to close the bridge surprised commuters, who had been told that repairs could wait until spring.',
      ['mayors', 'mayor', "mayor's", "mayors's"], 2, PP, 'Owner',
      "<em>Decision</em> is a noun, and the decision belongs to the mayor: <em>the decision of the mayor</em>. The word is an owner, so it takes an apostrophe. <em>Mayors's</em> is not a correct form.")
    q('The snow leopard is rarely seen in the wild, in part because ___ blend so well with the rocky slopes where it hunts.',
      ["it's spots", 'its spots', "its spot's", "its spots'"], 1, TN, 'Pronoun, then noun',
      'Check each word. <em>It is spots</em> does not work, so the first word is the possessive <em>its</em>. After the blank comes <em>blend</em>, a verb, so <em>spots</em> owns nothing and is a plain plural.')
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: find what changes, name the job of each apostrophe in the choices, and place the mark. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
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
             tip('Name the job', 'An apostrophe shows an owner or marks a contraction. A word that needs neither takes no apostrophe.')
             + tip('The sound cannot decide', "<em>Birds</em>, <em>bird's</em> and <em>birds'</em> sound the same when read aloud. Use the checks instead."), 0),
        tech('Plural or Possessive?',
             tip('Try <em>of</em>', "<em>The lab's results</em> means <em>the results of the lab</em>. If the rewrite works, the noun is an owner.")
             + tip('Look at the next word', 'A noun that belongs to the first noun: apostrophe. A verb, a preposition or the end of the sentence: plain plural.'), 1),
        tech('The Possession Tree',
             tip('Write the owner first', 'Write the owner as a plain word: <em>bird</em> or <em>birds</em>, <em>child</em> or <em>children</em>. The apostrophe goes after that whole word.')
             + tip("Three paths end in <em>'s</em>", "One owner takes <em>'s</em>, and so does a plural that does not end in <em>s</em>. Only a plural that ends in <em>s</em> takes the apostrophe alone.")
             + tip('Find the clue for one or more than one', 'Words such as <em>a</em>, <em>each</em> and <em>this</em> point to one owner. <em>Two</em>, <em>both</em> and <em>several</em> point to more than one.'), 2),
        tech('Two Nouns in a Row',
             tip('One word at a time', 'Check each word separately. Settling one word often removes two or three choices.')
             + tip('The second noun usually takes no apostrophe', 'It takes one only when a noun that it owns comes next.'), 0),
        tech('Its, Their, Whose',
             tip('Expand the contraction', "<em>It's</em> is <em>it is</em> or <em>it has</em>. <em>They're</em> is <em>they are</em>. <em>Who's</em> is <em>who is</em> or <em>who has</em>. If the two words do not fit, use the possessive form.")
             + tip("Cross out <em>its'</em>", "<em>Its'</em> and <em>its's</em> are not words.")
             + tip('Count the owners', '<em>Its</em> stands for one thing, and <em>their</em> stands for more than one.'), 1),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The ___ are printed on the back of every ticket.',
                ["theater's rules", "theaters rule's", "theater's rule's", 'theaters rules'], 0,
                "<em>Are</em> is a verb, so <em>rules</em> is a plain plural. The rules belong to the theater, and one owner takes <em>'s</em>.")
    e2 = exit_q(2, 'Both ___ coaches agreed to move the game to Saturday.',
                ["team's", 'teams', "teams'", "teams's"], 2,
                '<em>Coaches</em> is a noun, and the coaches belong to the teams. <em>Both</em> points to more than one team. <em>Teams</em> ends in <em>s</em>, so it takes the apostrophe alone.')
    e3 = exit_q(3, 'The museum moved ___ oldest paintings to a new gallery in 2019.',
                ["it's", 'its', "its'", 'there'], 1,
                "<em>It is oldest paintings</em> does not work. The paintings belong to the museum, and the possessive <em>its</em> takes no apostrophe. <em>Its'</em> is not a word.")
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices differ only in their apostrophes. Make it an if-then. (Shape: <span style="white-space:nowrap;">"If a noun owns nothing, I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To practice apostrophes mixed with transitions, sentence boundaries and commas, continue with ' + ext(G7, 'SAT Grammar 7: Mixed Review'), 'font-size:14px;')
             + p('To review the jobs a comma can do, go back to ' + ext(G5, 'SAT Grammar 5: Commas 3'), 'font-size:14px;')
             + p('For the stops between two sentences, review ' + ext(G2, 'SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'plural': tab_plural(), 'tree': tab_tree(), 'two': tab_two(), 'pronouns': tab_pronouns(),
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
TAG_SOURCE = 'sat-grammar-apostrophes'
TAG_DIFFICULTY = {
    'hard': 'P12 P15 P16 P20',
}
TAGS = {
    'tiG1': ('apostrophe-plain-plural', {'A': ('form.its-or-it-is', 'Calls a needed apostrophe extra: it marks a shortened "is" or "are".'), 'B': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.')}),
    'L1': ('apostrophe-plain-plural', {'A': ('form.apostrophe-on-plural', '"volunteers" is a plain plural; it takes no apostrophe.'), 'B': ('form.apostrophe-on-plural', '"volunteers" is a plain plural; it takes no apostrophe.'), 'D': ('form.apostrophe-on-plural', '"volunteers" is a plain plural; it takes no apostrophe.')}),
    'L2': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', '"biologist\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"biologists\'s" adds \'s after a plural that already ends in s; the owner is "biologist\'s".'), 'D': ('form.owner-without-apostrophe', '"biologist\'s" owns what follows, so it needs an apostrophe.')}),
    'L3': ('apostrophe-plain-plural', {'A': ('form.apostrophe-on-plural', '"artifacts" is a plain plural; it takes no apostrophe.'), 'B': ('form.apostrophe-on-plural', '"artifacts" is a plain plural; it takes no apostrophe.'), 'C': ('form.apostrophe-on-plural', '"artifacts" is a plain plural; it takes no apostrophe.')}),
    'L4': ('apostrophe-s-for-is-or-has', {'A': ('form.no-real-verb', '"novels" drops the "has" that "\'s" stands for, so the sentence has no real verb.'), 'C': ('form.no-real-verb', '"novels\'" drops the "has" that "\'s" stands for, so the sentence has no real verb.'), 'D': ('form.no-real-verb', '"novel" drops the "has" that "\'s" stands for, so the sentence has no real verb.')}),
    'tiP1': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', 'Reads an owner as a plain plural.')}),
    'tiP2': ('apostrophe-plain-plural', {'B': ('form.apostrophe-on-plural', 'Reads a plain plural as an owner.')}),
    'tiP3': ('apostrophe-plain-plural', {'B': ('form.apostrophe-on-plural', 'Reads a plain plural as an owner.')}),
    'tiP4': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', 'Reads an owner as a plain plural.')}),
    'L5': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"ferry\'s" puts the apostrophe before the s, as for one owner; the owners are "ferries\'".'), 'B': ('form.owner-without-apostrophe', '"ferries\'" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"ferrys\'" places the apostrophe wrongly; the owner is "ferries\'".')}),
    'L6': ('apostrophe-plural-owner-without-s', {'A': ('form.owner-without-apostrophe', '"children\'s" owns what follows, so it needs an apostrophe.'), 'B': ('form.apostrophe-placement', '"childrens\'" adds an s to a plural owner that does not end in s; the owner is "children\'s".'), 'D': ('form.owner-without-apostrophe', '"children\'s" owns what follows, so it needs an apostrophe.')}),
    'L7': ('apostrophe-one-owner-or-more', {'B': ('form.owner-without-apostrophe', '"business\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"businesses\'" puts the apostrophe after the s, as for more than one owner; the owner is "business\'s".'), 'D': ('form.owner-without-apostrophe', '"business\'s" owns what follows, so it needs an apostrophe.')}),
    'tiT1': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'tiT2': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'tiT3': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'D': ('form.apostrophe-placement', 'Places the apostrophe as if the word ended in s.')}),
    'tiT4': ('apostrophe-one-owner-or-more', {'A': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex1': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex2': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'ex3': ('apostrophe-one-owner-or-more', {'A': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex4': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'ex5': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex6': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'D': ('form.apostrophe-placement', 'Places the apostrophe as if the word ended in s.')}),
    'ex7': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex8': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'ex9': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex10': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'D': ('form.apostrophe-placement', 'Places the apostrophe as if the word ended in s.')}),
    'ex11': ('apostrophe-one-owner-or-more', {'A': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'ex12': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'L8': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"bridge\'s" owns what follows, so it needs an apostrophe. "cables" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-placement', '"bridges\'" treats one owner as more than one; the owner is "bridge\'s". "cables" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-on-plural', '"cables" is a plain plural; it takes no apostrophe.')}),
    'L9': ('apostrophe-two-nouns-in-a-row', {'A': ('form.apostrophe-placement', '"canal\'s" treats more than one owner as one; the owners are "canals\'".'), 'C': ('form.owner-without-apostrophe', '"canals\'" owns what follows, so it needs an apostrophe. "locks" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-on-plural', '"locks" is a plain plural; it takes no apostrophe.')}),
    'L10': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"laboratory\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.owner-without-apostrophe', '"director\'s" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"directors\'" treats one owner as more than one; the owner is "director\'s".')}),
    'tiW1': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', 'Leaves the owner "museums" bare and marks the plain plural "guides".', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-on-plural', 'Puts an apostrophe on a plain plural.'), 'D': ('form.owner-without-apostrophe', 'Leaves an owner without its apostrophe.')}),
    'tiW2': ('apostrophe-two-nouns-in-a-row', {'A': ('form.apostrophe-on-plural', 'Puts an apostrophe on a plain plural.'), 'B': ('form.apostrophe-on-plural', 'Puts an apostrophe on a plain plural.'), 'C': ('form.apostrophe-on-plural', 'Puts an apostrophe on a plain plural.')}),
    'tiW3': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', 'Leaves an owner without its apostrophe.'), 'B': ('form.owner-without-apostrophe', 'Leaves an owner without its apostrophe.'), 'D': ('form.owner-without-apostrophe', 'Leaves an owner without its apostrophe.')}),
    'tiW4': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', 'Marks the plain plural "museums" and leaves the owner "guides" bare.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-on-plural', 'Puts an apostrophe on a plain plural.'), 'D': ('form.owner-without-apostrophe', 'Leaves an owner without its apostrophe.')}),
    'L11': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'B': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'C': ('form.pronoun-number', '"their" does not match the number of the noun.')}),
    'L12': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "they\'re" (they are); "their" is the owner word.'), 'B': ('form.word-choice', '"there" is a different word from "they\'re".'), 'D': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.')}),
    'L13': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"who\'s" expands to "who is", which does not fit.'), 'C': ('form.pronoun-form', '"who" is the wrong form; the sentence needs the owner word "whose".'), 'D': ('form.pronoun-form', '"whom" is the wrong form; the sentence needs the owner word "whose".')}),
    'L14': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "it\'s" (it is); "its" is the owner word.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'D': ('form.its-or-it-is', 'The sentence needs "it\'s"; "their" is the owner word.')}),
    'tiE1': ('apostrophe-its-or-it-is', {'B': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.')}),
    'tiE2': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "It\'s" (it is); "Its" is the owner word.')}),
    'tiE3': ('apostrophe-its-or-it-is', {'B': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.'), 'C': ('form.word-choice', '"there" is a different word from "their".')}),
    'tiE4': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "They\'re" (they are); "Their" is the owner word.'), 'C': ('form.word-choice', '"There" is a different word from "They\'re".')}),
    'tiE5': ('apostrophe-its-or-it-is', {'A': ('form.word-choice', '"Their" is a different word from "There".'), 'B': ('form.its-or-it-is', '"They\'re" expands to "they are", which does not fit.')}),
    'tiE6': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "who\'s" (who is); "whose" is the owner word.')}),
    'skA1': ('apostrophe-one-owner-or-more', {'B': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'skA2': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'skA3': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'D': ('form.apostrophe-placement', 'Places the apostrophe as if the word ended in s.')}),
    'skA4': ('apostrophe-one-owner-or-more', {'A': ('form', 'Reads the end of the word wrong; the mark comes out the same here, but the reasoning would not carry over.'), 'C': ('form.apostrophe-placement', 'Counts more than one owner where there is one.'), 'D': ('form.apostrophe-placement', 'Counts more than one owner where there is one.')}),
    'skA5': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'C': ('form.apostrophe-placement', 'Places the apostrophe as if the word did not end in s.')}),
    'skA6': ('apostrophe-plural-owner-without-s', {'A': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'B': ('form.apostrophe-placement', 'Counts one owner where there are more.'), 'D': ('form.apostrophe-placement', 'Places the apostrophe as if the word ended in s.')}),
    'skB1': ('apostrophe-plain-plural', {'A': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.'), 'C': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.')}),
    'skB2': ('apostrophe-possessive-pronouns', {'B': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.'), 'C': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.')}),
    'skB3': ('apostrophe-plain-plural', {'A': ('form.its-or-it-is', 'Calls a needed apostrophe extra: it marks a shortened "is" or "are".'), 'B': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.')}),
    'skB4': ('apostrophe-plain-plural', {'A': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.'), 'C': ('form.its-or-it-is', 'Calls a needed apostrophe extra: it marks a shortened "is" or "are".')}),
    'skB5': ('apostrophe-its-or-it-is', {'A': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.'), 'C': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.')}),
    'skB6': ('apostrophe-its-or-it-is', {'B': ('form.owner-without-apostrophe', 'Calls a needed owner apostrophe extra.'), 'C': ('form.its-or-it-is', 'Calls a needed apostrophe extra: it marks a shortened "is" or "are".')}),
    'skC1': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"archive\'s" owns what follows, so it needs an apostrophe. "letters" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-on-plural', '"letters" is a plain plural; it takes no apostrophe.'), 'D': ('form.owner-without-apostrophe', '"archive\'s" owns what follows, so it needs an apostrophe.')}),
    'skC2': ('apostrophe-two-nouns-in-a-row', {'A': ('form.apostrophe-placement', '"river\'s" treats more than one owner as one; the owners are "rivers\'".'), 'C': ('form.owner-without-apostrophe', '"rivers\'" owns what follows, so it needs an apostrophe. "currents" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-on-plural', '"currents" is a plain plural; it takes no apostrophe.')}),
    'skC3': ('apostrophe-two-nouns-in-a-row', {'A': ('form.apostrophe-placement', '"childrens\'" adds an s to a plural owner that does not end in s; the owner is "children\'s".'), 'C': ('form.owner-without-apostrophe', '"children\'s" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-on-plural', '"books" is a plain plural; it takes no apostrophe.')}),
    'skC4': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"school\'s" owns what follows, so it needs an apostrophe.'), 'B': ('form.owner-without-apostrophe', '"founder\'s" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"schools\'" treats one owner as more than one; the owner is "school\'s". "founder\'s" owns what follows, so it needs an apostrophe.', 'alt:form.owner-without-apostrophe')}),
    'skC5': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"bus\'s" owns what follows, so it needs an apostrophe. "stops" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-on-plural', '"stops" is a plain plural; it takes no apostrophe.'), 'D': ('form.owner-without-apostrophe', '"bus\'s" owns what follows, so it needs an apostrophe.')}),
    'skC6': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"hikers\'" owns what follows, so it needs an apostrophe. "boots" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'B': ('form.apostrophe-placement', '"hiker\'s" treats more than one owner as one; the owners are "hikers\'". "boots" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.owner-without-apostrophe', '"hikers\'" owns what follows, so it needs an apostrophe.')}),
    'skD1': ('apostrophe-its-or-it-is', {'B': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".')}),
    'skD2': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "It\'s" (it is); "Its" is the owner word.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".')}),
    'skD3': ('apostrophe-its-or-it-is', {'B': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.'), 'C': ('form.word-choice', '"there" is a different word from "their".')}),
    'skD4': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "they\'re" (they are); "their" is the owner word.'), 'C': ('form.word-choice', '"there" is a different word from "they\'re".')}),
    'skD5': ('apostrophe-its-or-it-is', {'A': ('form.word-choice', '"their" is a different word from "there".'), 'B': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.')}),
    'skD6': ('apostrophe-its-or-it-is', {'B': ('form.its-or-it-is', '"who\'s" expands to "who is", which does not fit.')}),
    'P1': ('apostrophe-plain-plural', {'A': ('form.apostrophe-on-plural', '"farmers" is a plain plural; it takes no apostrophe.'), 'B': ('form.apostrophe-on-plural', '"farmers" is a plain plural; it takes no apostrophe.'), 'D': ('form.apostrophe-on-plural', '"farmers" is a plain plural; it takes no apostrophe.')}),
    'P2': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', '"hummingbird\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"hummingbirds\'" treats one owner as more than one; the owner is "hummingbird\'s".'), 'D': ('form.apostrophe-placement', '"hummingbirds\'s" adds \'s after a plural that already ends in s; the owner is "hummingbird\'s".')}),
    'P3': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'B': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'C': ('form.pronoun-number', '"their" does not match the number of the noun.')}),
    'P4': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"telescope\'s" owns what follows, so it needs an apostrophe. "sensors" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-placement', '"telescopes\'" treats one owner as more than one; the owner is "telescope\'s". "sensors" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-on-plural', '"sensors" is a plain plural; it takes no apostrophe.')}),
    'P5': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.'), 'B': ('form.word-choice', '"there" is a different word from "their".'), 'D': ('form.pronoun-number', '"its" does not match the number of the noun.')}),
    'P6': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"explorer\'s" treats more than one owner as one; the owners are "explorers\'".'), 'B': ('form.owner-without-apostrophe', '"explorers\'" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"explorers\'s" adds \'s after a plural that already ends in s; the owner is "explorers\'".')}),
    'P7': ('apostrophe-s-for-is-or-has', {'A': ('form.no-real-verb', '"factories" drops the "has" that "\'s" stands for, so the sentence has no real verb.'), 'C': ('form.no-real-verb', '"factories\'" drops the "has" that "\'s" stands for, so the sentence has no real verb.'), 'D': ('form.no-real-verb', '"factory" drops the "has" that "\'s" stands for, so the sentence has no real verb.')}),
    'P8': ('apostrophe-two-nouns-in-a-row', {'A': ('form.apostrophe-placement', '"church\'s" puts the apostrophe before the s, as for one owner; the owners are "churches\'".'), 'B': ('form.owner-without-apostrophe', '"churches\'" owns what follows, so it needs an apostrophe. "bells" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'D': ('form.apostrophe-on-plural', '"bells" is a plain plural; it takes no apostrophe.')}),
    'P9': ('apostrophe-plural-owner-without-s', {'A': ('form.owner-without-apostrophe', '"women\'s" owns what follows, so it needs an apostrophe.'), 'B': ('form.apostrophe-placement', '"womens\'" adds an s to a plural owner that does not end in s; the owner is "women\'s".'), 'C': ('form.owner-without-apostrophe', '"women\'s" owns what follows, so it needs an apostrophe.')}),
    'P10': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "it\'s" (it is); "its" is the owner word.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'D': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.')}),
    'P11': ('apostrophe-plain-plural', {'B': ('form.apostrophe-on-plural', '"letters" is a plain plural; it takes no apostrophe.'), 'C': ('form.apostrophe-on-plural', '"letters" is a plain plural; it takes no apostrophe.'), 'D': ('form.apostrophe-on-plural', '"letters" is a plain plural; it takes no apostrophe.')}),
    'P12': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"expedition\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.owner-without-apostrophe', '"leader\'s" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"leaders\'" treats one owner as more than one; the owner is "leader\'s".')}),
    'P13': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"who\'s" expands to "who is", which does not fit.'), 'C': ('form.pronoun-form', '"whos" is the wrong form; the sentence needs the owner word "whose".'), 'D': ('form.pronoun-form', '"who" is the wrong form; the sentence needs the owner word "whose".')}),
    'P14': ('apostrophe-one-owner-or-more', {'B': ('form.owner-without-apostrophe', '"class\'s" owns what follows, so it needs an apostrophe.'), 'C': ('form.apostrophe-placement', '"classes\'" puts the apostrophe after the s, as for more than one owner; the owner is "class\'s".'), 'D': ('form.apostrophe-placement', '"classes\'s" places the apostrophe wrongly; the owner is "class\'s".')}),
    'P15': ('apostrophe-two-nouns-in-a-row', {'A': ('form.owner-without-apostrophe', '"year\'s" owns what follows, so it needs an apostrophe.'), 'B': ('form.apostrophe-on-plural', '"crowds" is a plain plural; it takes no apostrophe.'), 'C': ('form.apostrophe-placement', '"years\'" treats one owner as more than one; the owner is "year\'s".')}),
    'P16': ('apostrophe-its-or-it-is', {'B': ('form.word-choice', '"their" is a different word from "there".'), 'C': ('form.its-or-it-is', '"they\'re" expands to "they are", which does not fit.'), 'D': ('form.word-choice', '"there\'s" is a different word from "there".')}),
    'P17': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"barn\'s" treats more than one owner as one; the owners are "barns\'".'), 'B': ('form.owner-without-apostrophe', '"barns\'" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"barns\'s" adds \'s after a plural that already ends in s; the owner is "barns\'".')}),
    'P18': ('apostrophe-its-or-it-is', {'A': ('form.its-or-it-is', 'The sentence needs "they\'re" (they are); "their" is the owner word.'), 'B': ('form.word-choice', '"there" is a different word from "they\'re".'), 'C': ('form.its-or-it-is', 'The sentence needs "they\'re"; "its" is the owner word.')}),
    'P19': ('apostrophe-owner', {'A': ('form.owner-without-apostrophe', '"mayor\'s" owns what follows, so it needs an apostrophe.'), 'B': ('form.owner-without-apostrophe', '"mayor\'s" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"mayors\'s" adds \'s after a plural that already ends in s; the owner is "mayor\'s".')}),
    'P20': ('apostrophe-two-nouns-in-a-row', {'A': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'C': ('form.apostrophe-on-plural', '"spots" is a plain plural; it takes no apostrophe.'), 'D': ('form.apostrophe-on-plural', '"spots" is a plain plural; it takes no apostrophe.')}),
    'E1': ('apostrophe-two-nouns-in-a-row', {'B': ('form.owner-without-apostrophe', '"theater\'s" owns what follows, so it needs an apostrophe. "rules" is a plain plural; it takes no apostrophe.', 'alt:form.apostrophe-on-plural'), 'C': ('form.apostrophe-on-plural', '"rules" is a plain plural; it takes no apostrophe.'), 'D': ('form.owner-without-apostrophe', '"theater\'s" owns what follows, so it needs an apostrophe.')}),
    'E2': ('apostrophe-one-owner-or-more', {'A': ('form.apostrophe-placement', '"team\'s" treats more than one owner as one; the owners are "teams\'".'), 'B': ('form.owner-without-apostrophe', '"teams\'" owns what follows, so it needs an apostrophe.'), 'D': ('form.apostrophe-placement', '"teams\'s" adds \'s after a plural that already ends in s; the owner is "teams\'".')}),
    'E3': ('apostrophe-possessive-pronouns', {'A': ('form.its-or-it-is', '"it\'s" expands to "it is", which does not fit.'), 'C': ('form.its-or-it-is', '"its\'" is not a word; the owner word is "its".'), 'D': ('form.word-choice', '"there" is a different word from "its".')}),
}
# ---------------------------------------------------------------- END OF TAGS
