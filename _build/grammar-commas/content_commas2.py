"""SAT Grammar 4: Commas 2, Essential or Extra? Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
Source pages were used for coverage and structure only (see claude/commas-series-draft.md, clusters D and B).
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *
from content_commas1 import ext, inl, rule, tab_score, G1, G2

TITLE = 'SAT Grammar 4: Commas 2, Essential or Extra?'
FILE = 'SAT-Grammar-4-Commas-2-Essential-or-Extra.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 4 &bull; Commas 2'
TIME = 900
SKILL_ORDER = ['Names and titles', 'That, which, who', 'However in the middle', 'Which sentence owns it', 'Another job']
EXTRA_JS = ['engine_choose.js']
EXTRA_CSS = ['extra_choose.css']
C1 = SITE + 'test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html'
C3 = SITE + 'test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('names', 'Names and Titles', 'techniques'), ('that', 'That, Which, Who', 'techniques'),
               ('however', 'However in the Middle', 'techniques'), ('owns', 'Which Sentence Owns It?', 'techniques'),
               ('job', 'When a Comma Has Another Job', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

TWO = ['Two commas', 'No commas']
OWN = ['It ends sentence 2', 'It starts sentence 3']
ONE2 = ['One sentence: a comma on each side', 'Two sentences: a stop before, a comma after']


def tw(word):
    return '<span class="tword">%s</span>' % word


def three(s1, s2, word, s3):
    return ('<span class="snum">1</span>%s <span class="snum">2</span>%s {?} %s {?} <span class="snum">3</span>%s' % (s1, s2, tw(word), s3))


def demo(before, piece, after, left, good, note):
    return ('<div class="liftdemo"><div class="lift-line">%s<span role="button" tabindex="0" class="demo-piece" aria-pressed="false" '
            'onclick="demoTap(this)" onkeydown="skKey(event, this)">%s</span>%s</div>'
            '<div class="lift-left"><span class="lift-lab">What is left</span>%s <span class="vm %s">%s</span> %s</div></div>'
            % (ty(before), ty(piece), ty(after), ty(left), 'vm-ok' if good else 'vm-bad', '&#10003;' if good else '?', ty(note)))


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Names: two commas or none',
             'A name or title in the middle of a sentence takes a comma on each side or no commas. One comma before a name is not an option.', 'names', 'Names and Titles'),
        rule(2, True, 'Ask which one',
             'Lift the name or the <em>who</em> part out. If you can still tell which person or thing the sentence means, the piece is extra: two commas. If you cannot, it is essential: no commas.', 'names', 'Names and Titles'),
        rule(3, True, '<em>That</em> takes no commas',
             'A part that starts with <em>that</em> is essential. No comma goes before <em>that</em> or after it.', 'that', 'That, Which, Who'),
        rule(4, True, 'Count the sentences around a transition',
             'Lift <em>however</em> out. One sentence left: a comma on each side. Two sentences left: a stop before it and a comma after it.', 'however', 'However in the Middle'),
        rule(5, False, 'A transition at the end points back',
             'A transition that closes a sentence connects that sentence to the one before it. Check the sentence before the blank.', 'owns', 'Which Sentence Owns It?'),
        rule(6, False, 'A comma can have its own job',
             'One comma after a name is right when something else calls for it: an opener ends there, two sentences are joined there, or an extra piece follows. Grammar 2 covers the first two.', 'job', 'When a Comma Has Another Job'),
    ])


def tab_gameplan():
    steps = ('<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">'
             '<div class="beast-tile" style="border-color:#5E6C39;"><div class="beast-letter" style="background:#5E6C39;">1</div>'
             '<div class="beast-name">Lift it out</div><div class="beast-desc">' + ty(
                 "Read the whole text first. Then read the sentence without the name, the <em>who</em> part, or the transition.") + '</div></div>'
             '<div class="beast-tile" style="border-color:#DDA25E;"><div class="beast-letter" style="background:#DDA25E;">2</div>'
             '<div class="beast-name">Ask the question</div><div class="beast-desc">' + ty(
                 "For a name or a <em>who</em> part: can I still tell which person or thing the sentence means? For a transition: is what is left one sentence, or two sentences side by side?") + '</div></div>'
             '<div class="beast-tile" style="border-color:#8B5E3C;"><div class="beast-letter" style="background:#8B5E3C;">3</div>'
             '<div class="beast-name">Mark it</div><div class="beast-desc">' + ty(
                 "Extra: a comma on each side. Essential: no commas. A transition between two sentences: a stop before it and a comma after it.") + '</div></div></div>')
    return ''.join([
        sec(1, 'Where Commas 1 Stops'),
        card(p('In Commas 1 every piece was clearly extra information, and the work was marking both ends of it. On this sheet you decide whether a piece is extra at all. The lift-out test still comes first, but here it is not enough, because the sentence can be grammatical with the commas and without them.')
             + p('Two kinds of pieces need that decision: <strong>names</strong> (along with the parts that start with <em>that</em> and <em>who</em>), and <strong>transitions</strong> such as <em>however</em>. ' + ext(C1, 'Open SAT Grammar 3: Commas 1'), 'margin-bottom:0;')),
        sec(2, 'Extra or Essential?'),
        card(p('Lift the name out of each sentence below and read what is left. Both leftovers are complete sentences. The difference is whether you can still tell who the sentence is about.')
             + demo("The shop's head baker", ', Ines Duarte,', ' opens at four.', "The shop's head baker opens at four.", True,
                    'A shop has one head baker, so you still know who. The name is <strong>extra</strong>: two commas.')
             + demo('The baker ', 'Ines Duarte', ' opens at four.', 'The baker opens at four.', False,
                    'Which baker? The shop has several. The sentence needs the name. It is <strong>essential</strong>: no commas.')
             + p('Tap each gold name to lift it out. Tap again to put it back.', 'font-size:13px;color:var(--text-medium);margin:6px 0 10px;')
             + hbox(p('<strong>Essential information</strong> tells you which one. <strong>Extra information</strong> adds a fact about something you can already identify. Commas go around extra information only.', 'margin:0;')), green=True),
        sec(3, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.') + steps
             + p('The tabs follow the two kinds of pieces. <strong>Names and Titles</strong> and <strong>That, Which, Who</strong> cover the question <em>which one?</em> <strong>However in the Middle</strong> and <strong>Which Sentence Owns It?</strong> cover transitions. <strong>When a Comma Has Another Job</strong> explains the single comma that sometimes follows a name.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then decide whether the piece is extra or essential, and check that your answer fits the sentences around it.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(4, 'The Rules on One Card'),
        card(rules_card()),
        idea("<strong>Where this fits.</strong> Grammar 1 taught what transitions mean and where they sit. Grammar 2 taught the stops between two sentences. This sheet puts those together with the lift-out test from Commas 1. " + ext(G1, 'Open SAT Grammar 1: Transitions') + ' ' + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries')),
    ])


# ====================================================================== NAMES AND TITLES
def tab_names():
    four = tells([
        ('One comma before &#10007;', "<em>The shop's head baker<b>,</b> Ines Duarte opens at four.</em><br>The name is opened and not closed."),
        ('One comma after &#10007;', "<em>The shop's head baker Ines Duarte<b>,</b> opens at four.</em><br>Nothing in this sentence gives that comma a job."),
        ('Two commas, or none', "<em>The shop's head baker<b>,</b> Ines Duarte<b>,</b> opens at four.</em> &#10003;<br><em>The baker Ines Duarte opens at four.</em> &#10003;<br>Which one is right depends on the words before the name."),
    ], 3)
    two = ('<div class="two-col">'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Extra: two commas</strong></p>'
           + txt("The shop's head baker<b>,</b> Ines Duarte<b>,</b> opens at four.")
           + p("What is left: <em>The shop's head baker opens at four.</em> A shop has one head baker, so you can still tell who.", 'margin:0;font-size:14px;') + '</div>'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Essential: no commas</strong></p>'
           + txt('The baker Ines Duarte opens at four.')
           + p('What is left: <em>The baker opens at four.</em> The shop has several bakers, so you cannot tell which one.', 'margin:0;font-size:14px;') + '</div></div>')
    patterns = tells([
        ('A job or label, then the name: no commas',
         'A label such as <em>physicist</em>, <em>the poet</em> or <em>her colleague</em> fits many people, so the name is essential.<br><em>The physicist Lise Meitner helped explain nuclear fission.</em>'),
        ('The only one, then the name: two commas',
         "Words such as <em>first</em>, <em>oldest</em>, <em>only</em> or <em>largest</em> already point to one person or thing, so the name is extra.<br><em>Marie Curie's elder daughter<b>,</b> Ir&egrave;ne<b>,</b> also won a Nobel Prize.</em>"),
        ('Titles of works: the same test',
         "<em>Toni Morrison's novel</em> Beloved <em>won the Pulitzer Prize.</em> She wrote many novels, so the title is essential.<br><em>Morrison's first novel<b>,</b></em> The Bluest Eye<em><b>,</b> appeared in 1970.</em> Only one can be first, so the title is extra."),
    ], 3)
    we = lq('In 1962 the marine ___ published <em>Silent Spring</em>, a book that changed how the public thought about pesticides.',
            ['biologist, Rachel Carson,', 'biologist Rachel Carson', 'biologist, Rachel Carson', 'biologist Rachel Carson,'], 1, 'Names worked example', 'Label, then name')
    t1 = lq("The museum's ___ donated the first forty paintings herself.",
            ['founder Adaeze Nwosu,', 'founder, Adaeze Nwosu', 'founder Adaeze Nwosu', 'founder, Adaeze Nwosu,'], 3, 'Names try it 1', 'The only one, then name')
    t2 = lq("Harper Lee's first ___ won the Pulitzer Prize in 1961.",
            ['novel, <em>To Kill a Mockingbird</em>,', 'novel <em>To Kill a Mockingbird</em>', 'novel, <em>To Kill a Mockingbird</em>', 'novel <em>To Kill a Mockingbird</em>,'], 0, 'Names try it 2', 'Title of a work')
    t3 = lq('The ___ was twenty-one years old when her design for the Vietnam Veterans Memorial was chosen.',
            ['artist, Maya Lin,', 'artist, Maya Lin', 'artist Maya Lin', 'artist Maya Lin,'], 2, 'Names try it 3', 'Label, then name')
    K = 'Two commas or none?'
    drills = ''.join([
        choose('tiN1', 'The composer {?} Florence Price {?} wrote more than three hundred works.', TWO, 1,
               '<em>The composer</em> fits many people, so the name is essential: <em>The composer Florence Price wrote more than three hundred works.</em>', K),
        choose('tiN2', "Florence Price's first symphony {?} the Symphony in E minor {?} was performed by the Chicago Symphony in 1933.", TWO, 0,
               "Only one symphony can be her first, so the title is extra: <em>Florence Price's first symphony, the Symphony in E minor, was performed by the Chicago Symphony in 1933.</em>", K),
        choose('tiN3', "The team's captain {?} Lena Brandt {?} scored in the final minute.", TWO, 0,
               "A team has one captain, so you can tell who without the name: <em>The team's captain, Lena Brandt, scored in the final minute.</em>", K),
        choose('tiN4', 'The striker {?} Lena Brandt {?} scored in the final minute.', TWO, 1,
               'A team has more than one striker, so the name is essential: <em>The striker Lena Brandt scored in the final minute.</em>', K),
    ])
    return ''.join([
        sec(1, 'Two Commas or None'),
        card(p('A name or a title in the middle of a sentence is marked like any other piece: a comma on each side, or no commas. The four choices usually cover every combination.') + four
             + hbox(p('<strong>The method:</strong> cross out the choice with a single comma before the name. Treat a single comma after the name with suspicion: it needs a job of its own (the last Learn tab covers that). Then decide between two commas and none.', 'margin:0;'))),
        tech('Ask Which One', label('Concept')
             + p('Lift the name out and read what is left. Then ask: can I still tell which person or thing the sentence means?') + two
             + hbox(p('<strong>Another way to say it:</strong> commas around a name mean <em>the only one</em>. No commas mean the name picks out <em>one of several</em>.', 'margin:0;')), 0),
        tech('Three Patterns to Recognize', label('Concept') + patterns, 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Two or none.</strong> The name sits in the middle of the sentence, so cross out the choice with one comma before it.')
            + p('<strong>Lift it out.</strong> <em>In 1962 the marine biologist published Silent Spring...</em> Which marine biologist? There are many.')
            + p('<strong>Mark it.</strong> The name is essential, so no commas: <strong>biologist Rachel Carson</strong>. The comma after the title later in the sentence belongs to a different piece.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p("A museum has one founder. Lift the name out: <em>The museum's founder donated the first forty paintings herself.</em> You can still tell who, so the name is extra: <strong>founder, Adaeze Nwosu,</strong>."))
             + t2 + check(
            p("Only one novel can be her first. Lift the title out: <em>Harper Lee's first novel won the Pulitzer Prize in 1961.</em> You can still tell which book, so the title is extra and takes two commas."))
             + t3 + check(
            p('<em>The artist</em> could be anyone. Lift the name out: <em>The artist was twenty-one years old...</em> Which artist? The name is essential: <strong>artist Maya Lin</strong>.')), 0),
        tech('Try It: Two Commas or None?', label('Try It')
             + p('Each sentence shows the two places where a comma could go. Decide whether the name takes both commas or neither.') + drills, 1),
    ])


# ====================================================================== THAT, WHICH, WHO
def tab_that():
    who = ('<div class="two-col">'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Essential: no commas</strong></p>'
           + txt('Bakers who work the night shift earn a higher wage.')
           + p('Lift it out: <em>Bakers earn a higher wage.</em> That is a different claim. The sentence is about one group of bakers, and the <em>who</em> part says which group.', 'margin:0;font-size:14px;') + '</div>'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Extra: two commas</strong></p>'
           + txt('Ines Duarte<b>,</b> who works the night shift<b>,</b> earns a higher wage.')
           + p('Lift it out: <em>Ines Duarte earns a higher wage.</em> The name already tells you who. The <em>who</em> part adds a fact.', 'margin:0;font-size:14px;') + '</div></div>')
    we = lq('In a study of commuting habits, researchers found that ___ reported less stress than employees who drove.',
            ['employees, who biked to work,', 'employees who biked to work,', 'employees, who biked to work', 'employees who biked to work'], 3, 'That/Who worked example', 'Who part: a specific group')
    t1 = lq('Sea otters are among the few ___ use tools to open their food.',
            ['mammals, that', 'mammals that,', 'mammals that', 'mammals, that,'], 2, 'That/Who try it 1', 'That')
    t2 = lq('Wangari ___ the Green Belt Movement in 1977, received the Nobel Peace Prize in 2004.',
            ['Maathai who founded', 'Maathai, who founded', 'Maathai; who founded', 'Maathai, she founded'], 1, 'That/Who try it 2', 'Who part with a name')
    t3 = lq('Under the new plan, ___ will pay a higher toll.',
            ['drivers who cross the bridge during the morning rush', 'drivers, who cross the bridge during the morning rush,', 'drivers, who cross the bridge during the morning rush', 'drivers who cross the bridge during the morning rush,'], 0, 'That/Who try it 3', 'Who part: a specific group')
    places = ''.join([
        place('tiP1', 'The bridge that connects the two islands closes every winter.',
              'No commas. <em>that connects the two islands</em> tells you which bridge, so it is essential.'),
        place('tiP2', 'The Calder Bridge{,} which connects the two islands{,} closes every winter.',
              'The name already tells you which bridge. The <em>which</em> part is extra, so it takes a comma on each side.'),
        place('tiP3', 'Students who finish the exam early may leave the room.',
              'No commas. The <em>who</em> part says which students may leave, so it is essential.'),
        place('tiP4', 'Marguerite{,} who finished the exam early{,} left the room.',
              'The name already tells you who. The <em>who</em> part is extra, so it takes a comma on each side.'),
    ])
    return ''.join([
        sec(1, '<em>That</em> Takes No Commas'),
        card(p('A part that starts with <em>that</em> tells you which one. It is essential, so no comma goes before <em>that</em> or after it.')
             + txt('The loaf that sells out first is the rye. &#10003;', 'The loaf<b>,</b> that sells out first<b>,</b> is the rye. &#10007;', 'The loaf that<b>,</b> sells out first is the rye. &#10007;')
             + p('The same holds for <em>that</em> after a verb such as <em>found</em>, <em>said</em> or <em>showed</em>: <em>The survey showed that most customers arrive before eight.</em>')
             + p('A comment can interrupt right after <em>that</em>. The comment takes its usual pair of commas, and <em>that</em> still takes none of its own: <em>The baker found that<b>,</b> as a rule<b>,</b> cold dough rises more slowly.</em>')
             + p('Writers sometimes leave <em>that</em> out. No comma takes its place: <em>The loaf the shop sells most is the rye.</em> &#10003; &nbsp; <em>The loaf<b>,</b> the shop sells most is the rye.</em> &#10007;')
             + hbox(p('<strong>The method:</strong> a choice with a comma right before or right after <em>that</em> is very rarely the answer. Cross those out first, then check what is left.', 'margin:0;'))),
        tech('<em>Which</em> Is Extra', label('Concept')
             + p('On these questions a part that starts with <em>which</em> adds a fact about something already identified. It is extra, so it takes a comma before it and, in the middle of a sentence, another after it.')
             + txt('The loaf that sells out first is the rye.', 'The rye<b>,</b> which sells out first<b>,</b> is baked at four.', 'The shop bakes a dark rye<b>,</b> which sells out by noon.')
             + p('The first sentence uses <em>that</em> to say which loaf. The second already names the rye, so the <em>which</em> part only adds a fact. In the third, the <em>which</em> part ends the sentence, so the period is its other end and one comma is enough. (Phrases such as <em>in which</em> and <em>of which</em> work differently and can be essential.)', 'font-size:14px;color:var(--text-medium);margin-bottom:0;'), 0),
        tech('<em>Who</em> Can Go Either Way', label('Concept')
             + p('A part that starts with <em>who</em> can be essential or extra. Ask which one.') + who
             + idea('<strong>Study findings.</strong> A sentence that reports a result often names a specific group: <em>participants who slept fewer than six hours</em>, <em>students who took notes by hand</em>. The <em>who</em> part defines the group, so it takes no commas.'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Two or none.</strong> The <em>who</em> part sits in the middle of the sentence, so cross out the two choices with one comma.')
            + p('<strong>Lift it out.</strong> <em>...researchers found that employees reported less stress than employees who drove.</em> The comparison no longer makes sense: which employees?')
            + p('<strong>Mark it.</strong> The <em>who</em> part defines the group, so it is essential: <strong>employees who biked to work</strong>, no commas.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('<em>that use tools to open their food</em> says which mammals. No comma before <em>that</em> and none after it: <strong>mammals that</strong>.'))
             + t2 + check(
            p('The name tells you who, so the <em>who</em> part is extra. A comma closes it after <em>1977</em>, so a comma opens it: <strong>Maathai, who founded</strong>. <em>She founded</em> would put a second sentence inside the first.'))
             + t3 + check(
            p('Not every driver will pay more: the plan covers the drivers who cross during the morning rush. The <em>who</em> part says which drivers, so it is essential and takes no commas.')), 0),
        tech('Try It: Place the Commas', label('Try It')
             + p('Tap the space after a word to place a comma. Two of these sentences need no commas at all: for those, press Check with nothing placed.') + places, 1),
    ])


# ====================================================================== HOWEVER IN THE MIDDLE
def tab_however():
    src = tells([
        ('At the start, with <em>that</em>: no comma', '<em>Regulars say that the rye is worth the wait.</em>'),
        ('In the middle: a comma on each side', '<em>The rye<b>,</b> regulars say<b>,</b> is worth the wait.</em>'),
        ('At the end: one comma', '<em>The rye is worth the wait<b>,</b> regulars say.</em>'),
    ], 3)
    we = lq('For more than a century, keeping the light burning was a full-time job. The lighthouse was staffed around the ___ its lamp has been automated since 1996.',
            ['clock, however,', 'clock; however,', 'clock however,', 'clock, however;'], 1, 'However worked example', 'Two sentences')
    t1 = lq("Most of the orchard's trees bloom in April. The oldest ___ often flower two weeks earlier.",
            ['trees however,', 'trees, however', 'trees, however,', 'trees; however,'], 2, 'However try it 1', 'One sentence')
    t2 = lq('Many plants in dry climates store water. The baobab ___ can hold thousands of gallons in its trunk.',
            ['tree, for example,', 'tree for example,', 'tree, for example', 'tree; for example,'], 0, 'However try it 2', 'One sentence')
    t3 = lq('According to the survey, most residents ___ the new bus route has shortened their commute.',
            ['say, that', 'say that', 'say that,', 'say; that'], 1, 'However try it 3', 'Comment with that')
    K = 'One sentence or two?'
    drills = ''.join([
        choose('tiH1', 'The ferry runs every day {?} ' + tw('however') + ' {?} it does not carry cars.', ONE2, 1,
               'Lift <em>however</em> out: <em>The ferry runs every day</em> and <em>it does not carry cars</em> are two sentences. <em>The ferry runs every day; however, it does not carry cars.</em>', K),
        choose('tiH2', 'The ferry {?} ' + tw('however') + ' {?} does not carry cars.', ONE2, 0,
               'Lift <em>however</em> out: <em>The ferry does not carry cars.</em> One sentence, so the transition sits inside it: <em>The ferry, however, does not carry cars.</em>', K),
        choose('tiH3', 'The plan {?} ' + tw('in fact') + ' {?} cost less than half of what the city expected.', ONE2, 0,
               'Lift <em>in fact</em> out: <em>The plan cost less than half of what the city expected.</em> One sentence: <em>The plan, in fact, cost less than half of what the city expected.</em>', K),
    ])
    return ''.join([
        sec(1, 'A Transition Inside One Sentence'),
        card(p(inl(G1, 'SAT Grammar 1: Transitions') + ' showed that a transition can sit at the start, in the middle, or at the end of a sentence. In the middle or at the end it is extra information: lift it out and the sentence still stands.')
             + txt('However<b>,</b> the rye sells out by noon.', 'The rye<b>,</b> however<b>,</b> sells out by noon.', 'The rye sells out by noon<b>,</b> however.')
             + p('Lift <em>however</em> out of any of these and the same sentence is left: <em>The rye sells out by noon.</em> So in the middle it takes a comma on each side, and at the end it takes one comma before it. The same goes for <em>for example</em>, <em>in fact</em>, <em>therefore</em>, <em>indeed</em>, <em>moreover</em>, and <em>though</em> when it means <em>however</em>.', 'margin-bottom:0;')),
        tech('Between Two Sentences, a Transition Does Not Join', label('Concept')
             + txt('The bakery opens at five<b>, however,</b> the rye is not ready until six. &#10007;')
             + p('Lift <em>however</em> out: <em>The bakery opens at five the rye is not ready until six.</em> Two sentences are left with nothing between them. The commas treat <em>however</em> as extra information inside one sentence, but there are two sentences here, and a transition cannot join them.')
             + txt('The bakery opens at five<b>; however,</b> the rye is not ready until six. &#10003;', 'The bakery opens at five<b>. However,</b> the rye is not ready until six. &#10003;')
             + hbox(p('<strong>The test:</strong> lift the transition out and count the sentences. One sentence: a comma on each side. Two sentences: a stop before the transition and a comma after it.', 'margin:0;'))
             + p('Grammar 2 pointed out how often this two-comma version appears among the choices. This is why it does not work. ' + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;color:var(--text-medium);margin:10px 0 0;'), 0),
        tech('Comments From a Source', label('Concept')
             + p('Phrases such as <em>regulars say</em>, <em>scientists believe</em> and <em>according to the report</em> move around a sentence the same way.') + src, 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Lift it out and count.</strong> <em>The lighthouse was staffed around the clock</em> is a sentence. <em>Its lamp has been automated since 1996</em> is a sentence. Two sentences, so the choice with commas only is out, and so is the one with no mark before <em>however</em>.')
            + p('<strong>Which sentence does it belong to?</strong> Staffed around the clock and automated contrast, so <em>however</em> starts the second of these sentences. The first sentence of the text agrees with the one about the staff, so <em>however</em> has nothing to point back to.')
            + p('<strong>Mark it.</strong> A stop before, a comma after: <strong>clock; however,</strong>.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Lift <em>however</em> out: <em>The oldest trees often flower two weeks earlier.</em> One sentence, so the transition sits inside it and takes a comma on each side: <strong>trees, however,</strong>.'))
             + t2 + check(
            p('Lift <em>for example</em> out: <em>The baobab tree can hold thousands of gallons in its trunk.</em> One sentence, so a comma on each side: <strong>tree, for example,</strong>.'))
             + t3 + check(
            p('<em>that the new bus route has shortened their commute</em> is what the residents say. No comma before <em>that</em> and none after it: <strong>say that</strong>.')), 0),
        tech('Try It: One Sentence or Two?', label('Try It')
             + p('Lift the gold transition out and count the sentences that are left.') + drills, 1),
    ])


# ====================================================================== WHICH SENTENCE OWNS IT?
def tab_owns():
    two = ('<div class="two-col">'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>It starts the second sentence</strong></p>'
           + txt('The bakery opens at five<b>. However,</b> the rye is not ready until six.')
           + p('A stop before it, a comma after it. <em>However</em> connects these two sentences: opening at five contrasts with not being ready until six.', 'margin:0;font-size:14px;') + '</div>'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>It ends the first sentence</strong></p>'
           + txt('Most shops on the street open at eight. The bakery opens at five<b>, however.</b> Its first customers are night-shift workers heading home.')
           + p('A comma before it, a stop after it. <em>However</em> connects the bakery sentence to the sentence before it: eight contrasts with five.', 'margin:0;font-size:14px;') + '</div></div>')
    steps = ('<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">'
             '<div class="beast-tile" style="border-color:#5E6C39;"><div class="beast-letter" style="background:#5E6C39;">1</div>'
             '<div class="beast-name">Lift it out</div><div class="beast-desc">' + ty('Read the sentence before the blank and the sentence after it without the transition.') + '</div></div>'
             '<div class="beast-tile" style="border-color:#DDA25E;"><div class="beast-letter" style="background:#DDA25E;">2</div>'
             '<div class="beast-name">Test those two</div><div class="beast-desc">' + ty('Do they have the relationship the transition names? For <em>however</em> and <em>though</em>, that is a contrast. If yes, the transition starts the second sentence.') + '</div></div>'
             '<div class="beast-tile" style="border-color:#8B5E3C;"><div class="beast-letter" style="background:#8B5E3C;">3</div>'
             '<div class="beast-name">Look one sentence back</div><div class="beast-desc">' + ty('If those two agree, check the sentence before them. If the contrast is there, the transition ends the first sentence of the pair.') + '</div></div></div>')
    we = lq("The town's old water tower has not held water since 1988. The structure is still in ___ a local radio station leases the top for its antenna.",
            ['use, however,', 'use, however;', 'use; however,', 'use however,'], 1, 'Owns worked example', 'Ends the first sentence')
    t1 = lq("Most of the valley's vineyards harvest by machine. The Okafor family still picks every grape by ___ slower pace lets the pickers leave unripe clusters on the vine.",
            ['hand, though the', 'hand, though. The', 'hand, though, the', 'hand; though, the'], 1, 'Owns try it', 'Though ends the first sentence')
    K = 'Which sentence owns it?'
    drills = ''.join([
        choose('tiO1', three('The first printing sold slowly.', 'The second sold out in a week', 'however', 'The publisher had added a new cover.'), OWN, 0,
               'Sentences 2 and 3 agree: the new cover helps explain the sales. The contrast is between 1 and 2. <em>The second sold out in a week, however. The publisher had added a new cover.</em>', K),
        choose('tiO2', three('The reservoir was built in 1931.', 'It supplied the whole city for decades', 'however', 'It now meets less than half of the demand.'), OWN, 1,
               'Sentences 2 and 3 contrast: the whole city, then less than half. <em>It supplied the whole city for decades. However, it now meets less than half of the demand.</em>', K),
        choose('tiO3', three('Most owls hunt at night.', 'The burrowing owl is often active during the day', 'however', 'It can be seen standing outside its burrow in full sunlight.'), OWN, 0,
               'Sentences 2 and 3 agree. The contrast is between 1 and 2: night, then day. <em>The burrowing owl is often active during the day, however. It can be seen standing outside its burrow in full sunlight.</em>', K),
    ])
    elim = tells([
        ('<em>However</em> has a mark on each side', 'A choice with no mark before <em>however</em>, or none after it, is out: <em>use however,</em> &#10007;'),
        ('<em>Though</em> at the start of a clause takes no comma', 'There <em>though</em> works like <em>although</em>: <em>Though the tower is empty, it is still in use.</em> No comma follows it, so <em>; though,</em> is out. Set off at the end of a sentence, it works like <em>however</em>: <em>The tower is still in use, though.</em> In the middle of one sentence it takes a comma on each side, also like <em>however</em>: <em>The tower<b>,</b> though empty<b>,</b> is still in use.</em>'),
    ])
    return ''.join([
        sec(1, 'A Transition Between Two Sentences Belongs to One of Them'),
        card(p('When a transition sits where one sentence ends and the next begins, the punctuation shows which sentence it belongs to.') + two
             + hbox(p('<strong>A transition at the end of a sentence points back to the sentence before it.</strong> So a question about the end of one sentence and the start of the next can depend on a third sentence: the one before the blank.', 'margin:0;'))),
        tech('The Method', label('Concept') + steps
             + idea('<strong>From Grammar 1.</strong> <em>However</em> and <em>though</em> are Switch words, so step 2 asks whether two sentences contrast. If they keep going the same way (Same) or one causes the other (So), a Switch word cannot join them. Grammar 1 also covers where a transition sits in a sentence. ' + ext(G1, 'Open SAT Grammar 1: Transitions')), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Lift it out.</strong> <em>The structure is still in use.</em> <em>A local radio station leases the top for its antenna.</em> Two sentences, so the choice with commas only is out, and so is the one with no mark before <em>however</em>.')
            + p('<strong>Test those two.</strong> They agree: the lease is how the tower is still in use. <em>However</em> cannot connect them.')
            + p('<strong>Look one sentence back.</strong> <em>Has not held water since 1988</em> contrasts with <em>is still in use</em>. So <em>however</em> ends the second sentence: a comma before it and a stop after it. <strong>use, however;</strong>')), 1),
        tech('Two Quick Eliminations', label('Concept') + elim
             + idea('<strong>Less common: a colon after a closing transition.</strong> If the next sentence explains the one that just ended, a colon can follow the transition: <em>The tower is still in use, however: a radio station leases the top.</em>'), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Sentences 2 and 3 agree: the slower pace is a reason for picking by hand. <em>Though</em> cannot connect them, which removes the choices that attach it to the third sentence. Look one sentence back: by machine, then by hand. <em>Though</em> ends the second sentence: <strong>hand, though. The</strong>')), 0),
        tech('Try It: Which Sentence Owns It?', label('Try It')
             + p('Each item has three sentences and a transition between the second and the third. Decide which sentence the transition belongs to.') + drills, 1),
    ])


# ====================================================================== WHEN A COMMA HAS ANOTHER JOB
def tab_job():
    cases = tells([
        ('An extra piece follows',
         '<em>In 1987 Toni Morrison published the novel</em> Beloved<em><b>,</b> a story set in the years after the Civil War.</em><br>No comma before the title: <em>the novel</em> could be any novel. The comma after it opens a renaming phrase that runs to the period.'),
        ('An opener ends',
         '<em>According to the baker Ines Duarte<b>,</b> the rye needs a full day to rise.</em><br>The comma closes the opener.'),
        ('Two sentences are joined',
         '<em>The shop was founded by the baker Ines Duarte<b>,</b> and her daughter runs it today.</em><br>The comma works with <em>and</em>.'),
    ], 3)
    rare = tells([
        ('Commas left off in everyday writing',
         'Outside the test, writers sometimes drop the commas around a name that points to only one. If a question offers both versions, follow the rule: the only one takes two commas. A text message might say <em>My sister Ana is visiting</em> about an only sister; the test wants <em>My sister<b>,</b> Ana<b>,</b> is visiting.</em> A news story might print <em>The museum&rsquo;s director Lena Ortiz</em>; a museum has one director, so the test wants commas around her name.'),
    ])
    we = lq("In 1937 Zora Neale Hurston published the ___ story of one woman's search for independence in rural Florida.",
            ['novel, <em>Their Eyes Were Watching God</em>, a', 'novel <em>Their Eyes Were Watching God</em>, a', 'novel <em>Their Eyes Were Watching God</em> a', 'novel, <em>Their Eyes Were Watching God</em> a'], 1, 'Another job worked example', 'Title, then an extra piece')
    t1 = lq('According to the marine ___ coral reefs can recover from bleaching if the water cools quickly enough.',
            ['biologist Lani Kahale', 'biologist, Lani Kahale,', 'biologist Lani Kahale,', 'biologist, Lani Kahale'], 2, 'Another job try it', 'Name, then the opener comma')
    return ''.join([
        sec(1, 'One Comma After a Name Can Be Right'),
        card(p('The two-or-none rule is about commas whose job is to mark the name. A comma that follows a name for a different reason is a separate matter, and it stays.') + cases
             + hbox(p('<strong>The check:</strong> swap the label and the name for <em>she</em>, <em>he</em> or <em>it</em>. If the sentence still needs the comma, the comma has its own job. <em>According to her<b>,</b> the rye needs a full day to rise.</em>', 'margin:0;'))),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Ask which one.</strong> <em>In 1937 Zora Neale Hurston published the novel...</em> Which novel? The title is essential, so no comma before it.')
            + p('<strong>Check for another job.</strong> After the title comes <em>a story of one woman&#39;s search for independence in rural Florida</em>, a renaming phrase that runs to the period. Commas 1: an extra piece at the end of a sentence takes one comma before it.')
            + p('<strong>Mark it.</strong> No comma before the title, one after it.')), 0),
        tech('Try it', label('Try It') + t1 + check(
            p('<em>The marine biologist</em> could be anyone, so the name is essential and takes no comma before it. The comma after it closes the opener <em>According to the marine biologist Lani Kahale</em>. Swap in <em>her</em> to confirm: <em>According to her, coral reefs can recover...</em>')), 1),
        tech('A Less Common Case', label('Concept') + rare, 2),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KA, KC, KD = 'Two commas or none?', 'Which sentence owns it?', 'One sentence or two?'
    A = ''.join([
        choose('skA1', 'The explorer {?} Matthew Henson {?} made several Arctic journeys before the 1909 expedition.', TWO, 1,
               '<em>The explorer</em> fits many people, so the name is essential: <em>The explorer Matthew Henson made several Arctic journeys before the 1909 expedition.</em>', KA, scored=True),
        choose('skA2', "The expedition's leader {?} Robert Peary {?} relied on Henson's skill with sled dogs.", TWO, 0,
               "An expedition has one leader, so the name is extra: <em>The expedition's leader, Robert Peary, relied on Henson's skill with sled dogs.</em>", KA, scored=True),
        choose('skA3', "Jupiter's largest moon {?} Ganymede {?} is bigger than the planet Mercury.", TWO, 0,
               "Only one moon can be the largest, so the name is extra: <em>Jupiter's largest moon, Ganymede, is bigger than the planet Mercury.</em>", KA, scored=True),
        choose('skA4', 'The moon {?} Europa {?} may hide an ocean beneath its ice.', TWO, 1,
               '<em>The moon</em> could be any moon, so the name is essential: <em>The moon Europa may hide an ocean beneath its ice.</em>', KA, scored=True),
        choose('skA5', 'The first person to fly alone across the Atlantic {?} Charles Lindbergh {?} landed near Paris in 1927.', TWO, 0,
               'Only one person can be first, so the name is extra: <em>The first person to fly alone across the Atlantic, Charles Lindbergh, landed near Paris in 1927.</em>', KA, scored=True),
        choose('skA6', 'The poet {?} Gwendolyn Brooks {?} won the Pulitzer Prize in 1950.', TWO, 1,
               '<em>The poet</em> fits many people, so the name is essential: <em>The poet Gwendolyn Brooks won the Pulitzer Prize in 1950.</em>', KA, scored=True),
    ])
    B = ''.join([
        place('skB1', "The telescope that Galileo used to find Jupiter's moons magnified objects about twenty times.",
              "No commas. <em>that Galileo used to find Jupiter's moons</em> tells you which telescope, so it is essential.", scored=True),
        place('skB2', "Galileo's first telescope{,} which he built in 1609{,} magnified objects only a few times.",
              'Only one telescope can be his first, so the <em>which</em> part adds a fact. It takes a comma on each side.', scored=True),
        place('skB3', 'Workers who repair the bridge at night earn extra pay.',
              'No commas. The <em>who</em> part says which workers earn extra pay, so it is essential.', scored=True),
        place('skB4', 'Katherine Johnson{,} who checked the flight path by hand{,} worked at NASA for more than thirty years.',
              'The name tells you who. The <em>who</em> part is extra, so it takes a comma on each side.', scored=True),
        place('skB5', 'The painter Frida Kahlo completed more than fifty self-portraits.',
              'No commas. <em>The painter</em> fits many people, so the name is essential.', scored=True),
        place('skB6', "Kahlo's husband{,} the muralist Diego Rivera{,} was already famous when they met.",
              'She had one husband, so the phrase that names him is extra and takes two commas. Inside it, <em>the muralist Diego Rivera</em> takes none: a label, then a name.', scored=True),
    ])
    C = ''.join([
        choose('skC1', three('The museum is free on weekdays.', 'Weekend visitors pay ten dollars', 'however', 'The fee covers the special exhibits too.'), OWN, 0,
               'Sentences 2 and 3 agree. The contrast is between 1 and 2: free, then ten dollars. <em>Weekend visitors pay ten dollars, however. The fee covers the special exhibits too.</em>', KC, scored=True),
        choose('skC2', three('The first reviews praised the film.', 'Ticket sales rose for a month', 'however', 'They fell sharply once a rival film opened.'), OWN, 1,
               'Sentences 2 and 3 contrast: sales rose, then fell. <em>Ticket sales rose for a month. However, they fell sharply once a rival film opened.</em>', KC, scored=True),
        choose('skC3', three('The recipe looks simple.', 'It uses only flour, water, and salt', 'however', 'The dough needs three days to ferment.'), OWN, 1,
               'Sentences 1 and 2 agree: three ingredients is simple. Sentences 2 and 3 contrast. <em>It uses only flour, water, and salt. However, the dough needs three days to ferment.</em>', KC, scored=True),
        choose('skC4', three('The old bridge was closed to cars in 1990.', 'Cyclists and walkers still use it every day', 'however', 'The city repaved its deck for them last spring.'), OWN, 0,
               'Sentences 2 and 3 agree. The contrast is between 1 and 2: closed, yet still in use. <em>Cyclists and walkers still use it every day, however. The city repaved its deck for them last spring.</em>', KC, scored=True),
        choose('skC5', three('Most of the coast is rocky.', 'The southern tip has a mile of sand', 'though', 'Families fill it every weekend in July.'), OWN, 0,
               'Sentences 2 and 3 agree. The contrast is between 1 and 2: rocky, then sand. <em>The southern tip has a mile of sand, though. Families fill it every weekend in July.</em>', KC, scored=True),
        choose('skC6', three('The clinic opened with two doctors.', 'It grew quickly in its first year', 'however', 'It has not hired anyone since.'), OWN, 1,
               'Sentences 1 and 2 agree. Sentences 2 and 3 contrast: quick growth, then none. <em>It grew quickly in its first year. However, it has not hired anyone since.</em>', KC, scored=True),
    ])
    D = ''.join([
        choose('skD1', 'Orchid seeds are tiny {?} ' + tw('for example') + ' {?} a thousand of them weigh less than a gram.', ONE2, 1,
               'Lift <em>for example</em> out and two sentences are left. <em>Orchid seeds are tiny; for example, a thousand of them weigh less than a gram.</em>', KD, scored=True),
        choose('skD2', 'Orchid seeds {?} ' + tw('for example') + ' {?} are as fine as dust.', ONE2, 0,
               'Lift <em>for example</em> out: <em>Orchid seeds are as fine as dust.</em> One sentence. <em>Orchid seeds, for example, are as fine as dust.</em>', KD, scored=True),
        choose('skD3', 'The plan saved money {?} ' + tw('in fact') + ' {?} the city spent less than half of its budget.', ONE2, 1,
               'Lift <em>in fact</em> out and two sentences are left. <em>The plan saved money; in fact, the city spent less than half of its budget.</em>', KD, scored=True),
        choose('skD4', 'The trail {?} ' + tw('however') + ' {?} stays open through the winter.', ONE2, 0,
               'Lift <em>however</em> out: <em>The trail stays open through the winter.</em> One sentence. <em>The trail, however, stays open through the winter.</em>', KD, scored=True),
        choose('skD5', 'The lodge closes in October {?} ' + tw('however') + ' {?} the trail stays open through the winter.', ONE2, 1,
               'Lift <em>however</em> out and two sentences are left. <em>The lodge closes in October; however, the trail stays open through the winter.</em>', KD, scored=True),
        choose('skD6', 'The lodge {?} ' + tw('therefore') + ' {?} closes each year in October.', ONE2, 0,
               'Lift <em>therefore</em> out: <em>The lodge closes each year in October.</em> One sentence. <em>The lodge, therefore, closes each year in October.</em>', KD, scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each decision on this sheet. Each item gives you feedback right away. There is no time limit here. Building comfort with the two questions, <em>which one?</em> and <em>one sentence or two?</em>, is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Two Commas or None?', 'Each sentence shows the two places where a comma could go around the name. Ask which one.', A, 0),
        setbox('B', 'Place the Commas', 'Tap the space after a word to place a comma. Three of these sentences need no commas: for those, press Check with nothing placed.', B, 1),
        setbox('C', 'Which Sentence Owns It?', 'Three sentences, with a transition between the second and the third. Decide which sentence it belongs to.', C, 2),
        setbox('D', 'One Sentence or Two?', 'Lift the gold transition out and count the sentences that are left.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    NT, TW_, HM, WS, AJ = SKILL_ORDER
    q('In 1965 the ___ developed a fiber five times stronger than steel by weight while working at DuPont.',
      ['chemist, Stephanie Kwolek,', 'chemist Stephanie Kwolek', 'chemist, Stephanie Kwolek', 'chemist Stephanie Kwolek,'], 1, NT, 'Label, then name',
      '<em>The chemist</em> could be anyone. Lift the name out and you cannot tell which chemist, so the name is essential and takes no commas.')
    q('The tallest mountain in North ___ rises more than twenty thousand feet above sea level.',
      ['America Denali', 'America, Denali', 'America, Denali,', 'America Denali,'], 2, NT, 'The only one, then name',
      'Only one mountain can be the tallest. Lift the name out: <em>The tallest mountain in North America rises more than twenty thousand feet...</em> You can still tell which one, so the name is extra and takes two commas.')
    q('The ___ the team built from spare parts worked better than the commercial model.',
      ['device that', 'device, that', 'device that,', 'device, that,'], 0, TW_, 'That',
      '<em>that the team built from spare parts</em> says which device. It is essential, so no comma goes before <em>that</em> or after it.')
    q('Engineers in the 1880s rarely planned for the long term. The original bridge was designed to last fifty ___ it has now carried traffic for more than a century.',
      ['years, however,', 'years; however,', 'years however,', 'years, however;'], 1, HM, 'Two sentences',
      'Lift <em>however</em> out and two sentences are left, so commas alone cannot work. Fifty years and more than a century contrast, so <em>however</em> starts the second of them: a stop before it and a comma after it.')
    q("Mary Shelley's first ___ was published anonymously in 1818.",
      ['novel <em>Frankenstein</em>', 'novel, <em>Frankenstein</em>', 'novel <em>Frankenstein</em>,', 'novel, <em>Frankenstein</em>,'], 3, NT, 'Title of a work',
      "Only one novel can be her first. Lift the title out: <em>Mary Shelley's first novel was published anonymously in 1818.</em> You can still tell which book, so the title is extra and takes two commas.")
    q('The researchers found that ___ remembered more of the lecture a week later than students who typed.',
      ['students, who took notes by hand,', 'students who took notes by hand,', 'students, who took notes by hand', 'students who took notes by hand'], 3, TW_, 'Who part: a specific group',
      'The sentence compares two groups of students. The <em>who</em> part says which group, so it is essential and takes no commas.')
    q("Nearly all of the island's birds nest in trees. The ___ digs a burrow in the cliffside soil.",
      ['puffin, however,', 'puffin however,', 'puffin; however,', 'puffin, however'], 0, HM, 'One sentence',
      'Lift <em>however</em> out: <em>The puffin digs a burrow in the cliffside soil.</em> One sentence, so the transition sits inside it and takes a comma on each side.')
    q("Most people treat wool's tendency to shrink in hot water as a nuisance. Felt makers rely on ___ soak and press the fibers until the fabric is thick enough to cut without fraying.",
      ['it, however, they', 'it, however. They', 'it; however, they', 'it however, they'], 1, WS, 'Ends the first sentence',
      'The last two sentences agree: soaking and pressing is how felt makers use the shrinking. The contrast is with the sentence before, a nuisance for most people. So <em>however</em> ends the second sentence: a comma before it and a stop after it.')
    q('According to the ___ the canal cut the journey between the two cities from two weeks to five days.',
      ['historian, Marta Reyes,', 'historian Marta Reyes', 'historian Marta Reyes,', 'historian, Marta Reyes'], 2, AJ, 'Name, then the opener comma',
      '<em>The historian</em> could be anyone, so the name is essential and takes no comma before it. The comma after it closes the opener. Swap in <em>her</em> to confirm: <em>According to her, the canal cut the journey...</em>')
    q('Toni Morrison published eleven novels. Her ___ won the Pulitzer Prize for Fiction in 1988.',
      ['novel <em>Beloved</em>', 'novel, <em>Beloved</em>,', 'novel, <em>Beloved</em>', 'novel <em>Beloved</em>,'], 0, NT, 'Title of a work',
      'She wrote eleven novels, so <em>her novel</em> does not tell you which one. The title is essential and takes no commas.')
    q('The Channel ___ England and France, runs for about thirty-one miles, most of it beneath the sea.',
      ['Tunnel that links', 'Tunnel, which links', 'Tunnel, that links', 'Tunnel which links'], 1, TW_, 'Which part',
      'The name already tells you which tunnel, so the part about England and France is extra. A comma closes it after <em>France</em>, so a comma opens it, and an extra part starts with <em>which</em>, not <em>that</em>.')
    q("Several of the bakery's breads take more than a day to make. The ___ ferments for forty hours before it is baked.",
      ['rye for example,', 'rye, for example', 'rye; for example,', 'rye, for example,'], 3, HM, 'One sentence',
      'Lift <em>for example</em> out: <em>The rye ferments for forty hours before it is baked.</em> One sentence, so a comma on each side.')
    q('The first reviews praised the film, and ticket sales rose for a ___ they fell sharply once a rival film opened.',
      ['month, however,', 'month, however;', 'month; however,', 'month however;'], 2, WS, 'Starts the second sentence',
      'Lift <em>however</em> out and two sentences are left. Rising and falling contrast, so <em>however</em> starts the second: a stop before it and a comma after it. Nothing earlier in the text contrasts with the rise in sales.')
    q("The largest of the Great ___ holds about a tenth of the world's fresh surface water.",
      ['Lakes Lake Superior', 'Lakes, Lake Superior', 'Lakes, Lake Superior,', 'Lakes Lake Superior,'], 2, NT, 'The only one, then name',
      "Only one lake can be the largest. Lift the name out: <em>The largest of the Great Lakes holds about a tenth of the world's fresh surface water.</em> You can still tell which lake, so the name is extra.")
    q("In 1851 Herman Melville published the ___ story of a sea captain's hunt for a white whale.",
      ['novel, <em>Moby-Dick</em>, a', 'novel <em>Moby-Dick</em> a', 'novel <em>Moby-Dick</em>, a', 'novel, <em>Moby-Dick</em> a'], 2, AJ, 'Title, then an extra piece',
      '<em>The novel</em> could be any novel, so the title is essential and takes no comma before it. The comma after it opens the renaming phrase that runs to the period.')
    q('Jane Goodall, who began studying chimpanzees in Tanzania in ___ that the animals make and use tools.',
      ['1960, discovered', '1960 discovered', '1960, discovering', '1960; discovered'], 0, TW_, 'Who part with a name',
      'The name tells you who, so the <em>who</em> part is extra. It opened with a comma after <em>Goodall</em> and has to close with one. Jump the gap: <em>Jane Goodall discovered that the animals make and use tools.</em>')
    q("Many of the town's older residents ___ the river froze solid every winter when they were children.",
      ['recall, that', 'recall that', 'recall that,', 'recall; that'], 1, HM, 'Comment with that',
      '<em>that the river froze solid every winter</em> is what the residents recall. No comma before <em>that</em> and none after it.')
    q('Seeds of the lodgepole pine can stay sealed inside their cones for years. A forest fire changes ___ heat melts the resin that holds the cones shut, and the seeds fall onto the cleared ground.',
      ['that, though the', 'that, though, the', 'that; though, the', 'that, though. The'], 3, WS, 'Though ends the first sentence',
      'The last two sentences agree: the melting resin is how fire changes things. <em>Though</em> cannot connect them. The contrast is with the sentence before, sealed for years. So <em>though</em> ends the second sentence.')
    q("The orchestra's ___ chose the program herself.",
      ['conductor, Yuki Tanaka,', 'conductor Yuki Tanaka', 'conductor, Yuki Tanaka', 'conductor Yuki Tanaka,'], 0, NT, 'The only one, then name',
      "An orchestra has one conductor. Lift the name out: <em>The orchestra's conductor chose the program herself.</em> You can still tell who, so the name is extra and takes two commas.")
    q('The mural was designed by the ___ a team of forty students painted it over two summers.',
      ['artist Elena Cruz and', 'artist, Elena Cruz, and', 'artist, Elena Cruz and', 'artist Elena Cruz, and'], 3, AJ, 'Name, then comma + FANBOYS',
      '<em>The artist</em> could be anyone, so the name is essential and takes no comma before it. The comma after it works with <em>and</em> to join two sentences (Grammar 2).')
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: lift the piece out, ask which one or count the sentences, then mark it. Read the whole text first, because the sentence before the blank can decide the answer. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question. These questions ask you to read more of the text than the ones in Commas 1, so 15 minutes for these %d is a reasonable target.' % n, 'margin-bottom:0;')),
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
             tip('Read the whole text first', 'The sentence before the blank often decides the answer on these questions, so read from the first word of the text.')
             + tip('Lift it out, then ask the question', 'For a name or a <em>who</em> part: can I still tell which person or thing the sentence means? For a transition: is what is left one sentence, or two sentences side by side?'), 0),
        tech('Names and Titles',
             tip('Two commas or none', 'In the middle of a sentence, cross out the choice with a single comma before the name.')
             + tip('The only one, or one of several', 'Commas around a name mean the only one. No commas mean the name picks out one of several. A label such as <em>the chemist</em> takes no commas. Words such as <em>first</em>, <em>largest</em> or <em>only</em> usually call for two.'), 1),
        tech('That, Which, Who',
             tip('No commas with <em>that</em>', 'Cross out a comma right before or right after <em>that</em>, including after verbs such as <em>found</em> and <em>said</em>.')
             + tip('<em>Which</em> is extra, <em>who</em> depends', 'A <em>which</em> part takes commas. A <em>who</em> part takes commas after a name and none when it defines a group.'), 2),
        tech('However in the Middle',
             tip('Count the sentences', 'Lift the transition out. One sentence: a comma on each side. Two sentences: a stop before it and a comma after it.')
             + tip('A mark on each side', 'A choice with no mark before <em>however</em>, or none after it, is out.'), 0),
        tech('Which Sentence Owns It?',
             tip('Test the two sentences around the blank', 'If they have the relationship the transition names, the transition starts the second one.')
             + tip('Then look one sentence back', 'If they agree, check the sentence before. A transition at the end of a sentence points back to the one before it.'), 1),
        tech('When a Comma Has Another Job',
             tip('Swap in a pronoun', 'For a single comma after a name: replace the label and the name with <em>she</em>, <em>he</em> or <em>it</em>. If the sentence still needs the comma, it has its own job and stays.'), 2),
        tech('Pacing',
             tip('Give these the reading they need', 'These questions take a little longer than the ones in Commas 1, because the answer can depend on a sentence that is not next to the blank.')
             + tip('Trust the test', 'Both versions can sound acceptable. Go with what the lift-out test and the two questions tell you.'), 0),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The first woman to win a Nobel ___ later won a second one in a different field.',
                ['Prize Marie Curie', 'Prize, Marie Curie,', 'Prize, Marie Curie', 'Prize Marie Curie,'], 1,
                'Only one person can be first. Lift the name out and you can still tell who, so the name is extra and takes two commas.')
    e2 = exit_q(2, '___ grow in deep shade often have broad, thin leaves.',
                ['Plants that', 'Plants, that', 'Plants that,', 'Plants, that,'], 0,
                '<em>that grow in deep shade</em> says which plants. It is essential, so no comma goes before <em>that</em> or after it.')
    e3 = exit_q(3, 'The lake looks shallow from the shore. Its ___ is more than two hundred feet deep.',
                ['center however,', 'center, however,', 'center; however,', 'center, however'], 1,
                'Lift <em>however</em> out: <em>Its center is more than two hundred feet deep.</em> One sentence, so the transition sits inside it and takes a comma on each side.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices put commas around a name or a transition. Make it an if-then. (Shape: <span style="white-space:nowrap;">"If I can still tell which one, I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<details style="margin-top:10px;font-size:14px;"><summary style="cursor:pointer;font-weight:600;color:var(--green-dark);">See a sample takeaway</summary><p style="margin:6px 0 0;">If I can still tell which person or thing the sentence means after I lift the piece out, the piece is extra and gets a comma on each side. If I cannot tell, it is essential and gets no commas.</p></details>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('<strong>Commas 3</strong>, the last sheet in this series, covers lists, describing words, and the commas that do not belong. Its last tab, <strong>The Whole Series</strong>, reviews every comma job from all three sheets in one table. ' + ext(C3, 'Open SAT Grammar 5: Commas 3'), 'font-size:14px;')
             + p('To review the lift-out test, go back to ' + ext(C1, 'SAT Grammar 3: Commas 1') + ' For the stops between two sentences, review ' + ext(G2, 'SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'names': tab_names(), 'that': tab_that(), 'however': tab_however(), 'owns': tab_owns(), 'job': tab_job(),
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
TAG_SOURCE = 'sat-grammar-commas-essential-or-extra'
TAG_DIFFICULTY = {
    'hard': 'P8 P11 P18 P20',
}
TAGS = {
    'L1': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'D': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'L2': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'L3': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'L4': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'B': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'D': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'tiN1': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'tiN2': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'tiN3': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'tiN4': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'skA1': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'skA2': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'skA3': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'skA4': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'skA5': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'skA6': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'L5': ('essential-who-part', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'B': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.')}),
    'L6': ('essential-that-no-commas', {'A': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'B': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'D': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'L7': ('essential-who-part', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences'), 'D': ('boundary', 'Puts a full sentence ("she founded ...") where the extra piece goes, so the sentence breaks.')}),
    'L8': ('essential-who-part', {'B': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'D': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'L9': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'C': ('boundary.comma-with-transition', 'No stop before however; a comma after it joins two full sentences.'), 'D': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'L10': ('transition-middle-or-end', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences')}),
    'L11': ('transition-middle-or-end', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences')}),
    'L12': ('essential-that-no-commas', {'A': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'C': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences')}),
    'tiH1': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.')}),
    'tiH2': ('transition-middle-or-end', {'B': ('boundary', 'Treats a transition inside one sentence as if it joined two sentences.')}),
    'tiH3': ('transition-middle-or-end', {'B': ('boundary', 'Treats a transition inside one sentence as if it joined two sentences.')}),
    'skD1': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.')}),
    'skD2': ('transition-middle-or-end', {'B': ('boundary', 'Treats a transition inside one sentence as if it joined two sentences.')}),
    'skD3': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.')}),
    'skD4': ('transition-middle-or-end', {'B': ('boundary', 'Treats a transition inside one sentence as if it joined two sentences.')}),
    'skD5': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.')}),
    'skD6': ('transition-middle-or-end', {'B': ('boundary', 'Treats a transition inside one sentence as if it joined two sentences.')}),
    'L13': ('transition-owner-sentence', {'A': ('boundary.comma-splice', 'Commas around the transition leave two full sentences with no stop between them.'), 'C': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.'), 'D': ('boundary.comma-splice', 'Only a comma after the transition sits between the two full sentences.')}),
    'L14': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Reads though as a joining word for the next part; it belongs at the end of the first sentence, pointing back.'), 'C': ('boundary.comma-splice', 'Commas around the transition leave two full sentences with no stop between them.'), 'D': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'tiO1': ('transition-owner-sentence', {'B': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'tiO2': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'tiO3': ('transition-owner-sentence', {'B': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'skC1': ('transition-owner-sentence', {'B': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'skC2': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'skC3': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'skC4': ('transition-owner-sentence', {'B': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'skC5': ('transition-owner-sentence', {'B': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'skC6': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'L15': ('comma-with-its-own-job', {'A': ('boundary.essential-set-off', 'A comma before the needed title treats it as extra.', 'alt:boundary.extra-info-marks-missing'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece at the end ("a ...") needs its comma.'), 'D': ('boundary.essential-set-off', 'A comma before the needed title treats it as extra.', 'alt:boundary.extra-info-marks-missing')}),
    'L16': ('comma-with-its-own-job', {'A': ('boundary.opener-comma-missing', 'No comma closes the opening phrase "According to ...".'), 'B': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'D': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra and leaves no comma after the opener.', 'alt:boundary.opener-comma-missing')}),
    'P1': ('essential-names-titles', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'D': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'P2': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'P3': ('essential-that-no-commas', {'B': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'C': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'D': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'P4': ('semicolon-before-transition', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'C': ('boundary.comma-with-transition', 'No stop before however; a comma after it joins two full sentences.'), 'D': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'P5': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'P6': ('essential-who-part', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'B': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.')}),
    'P7': ('transition-middle-or-end', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'P8': ('transition-owner-sentence', {'A': ('boundary.comma-splice', 'Commas around the transition leave two full sentences with no stop between them.'), 'C': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.'), 'D': ('boundary.comma-splice', 'Only a comma after the transition sits between the two full sentences.')}),
    'P9': ('comma-with-its-own-job', {'A': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'B': ('boundary.opener-comma-missing', 'No comma closes the opening phrase "According to ...".'), 'D': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra and leaves no comma after the opener.', 'alt:boundary.opener-comma-missing')}),
    'P10': ('essential-names-titles', {'B': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'D': ('boundary.comma-no-job', 'A lone comma between the subject and its verb has no job.')}),
    'P11': ('essential-that-no-commas', {'A': ('boundary.extra-info-marks-missing', 'The name already says which tunnel, so the part is extra: it takes which and commas, not that.'), 'C': ('form', 'That never starts extra information; after a comma it must be which.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.')}),
    'P12': ('transition-middle-or-end', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences')}),
    'P13': ('transition-owner-sentence', {'A': ('boundary.comma-with-transition', 'Only a comma before however, so two full sentences run together.'), 'B': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.'), 'D': ('boundary.transition-with-other-sentence', 'Puts the stop after the transition, so it ends the first sentence instead of opening the next.')}),
    'P14': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'P15': ('comma-with-its-own-job', {'A': ('boundary.essential-set-off', 'A comma before the needed title treats it as extra.', 'alt:boundary.extra-info-marks-missing'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece at the end ("a ...") needs its comma.'), 'D': ('boundary.essential-set-off', 'A comma before the needed title treats it as extra.', 'alt:boundary.extra-info-marks-missing')}),
    'P16': ('essential-who-part', {'B': ('boundary.extra-info-marks-missing', 'The who-part opened with a comma needs a comma to close it.'), 'C': ('form.no-real-verb', '"discovering" is not a real verb, and the subject Jane Goodall needs one.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with a comma and closes it with a semicolon.')}),
    'P17': ('essential-that-no-commas', {'A': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'C': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'D': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences')}),
    'P18': ('transition-owner-sentence', {'A': ('boundary.transition-with-other-sentence', 'Reads though as a joining word for the next part; it belongs at the end of the first sentence, pointing back.'), 'B': ('boundary.comma-splice', 'Commas around the transition leave two full sentences with no stop between them.'), 'C': ('boundary.transition-with-other-sentence', 'Puts the stop before the transition, so it opens the next sentence instead of ending its own.')}),
    'P19': ('essential-names-titles', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'P20': ('comma-with-its-own-job', {'A': ('boundary.fanboys-without-comma', 'No comma before "and", which joins two full sentences.'), 'B': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.'), 'C': ('boundary.essential-set-off', 'A comma before the needed name treats it as extra, and none is left before "and".', 'alt:boundary.fanboys-without-comma')}),
    'E1': ('essential-names-titles', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs commas; this leaves them out.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'E2': ('essential-that-no-commas', {'B': ('boundary.essential-set-off', 'A comma before the needed name or part treats it as extra.'), 'C': ('boundary.comma-no-job', 'A comma around that has no job here.'), 'D': ('boundary.essential-set-off', 'Sets off with commas a name or part that tells which one, so it is needed.')}),
    'E3': ('transition-middle-or-end', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.'), 'C': ('boundary', 'A semicolon needs a full sentence on both sides; one side here is not a sentence.', 'gap:semicolon-two-sentences'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a comma on both sides.')}),
    'skB1': 'essential-that-no-commas',
    'skB2': 'extra-info-two-marks-or-none',
    'skB3': 'essential-who-part',
    'skB4': 'essential-who-part',
    'skB5': 'essential-names-titles',
    'skB6': 'essential-names-titles',
}
# ---------------------------------------------------------------- END OF TAGS
