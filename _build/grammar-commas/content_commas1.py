"""SAT Grammar 3: Commas 1, Extra Information. Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
Source pages were used for coverage and structure only (see claude/commas-series-draft.md, clusters A and C).
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
from lib import *

TITLE = 'SAT Grammar 3: Commas 1, Extra Information'
FILE = 'SAT-Grammar-3-Commas-1-Extra-Information.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 3 &bull; Commas 1'
TIME = 900
SKILL_ORDER = ['Both ends', 'After the closing comma', 'Not every pair', 'Matching marks']
G2 = SITE + 'test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html'
G1 = SITE + 'test-prep/sat/SAT-Grammar-1-Transitions.html'
C2 = SITE + 'test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html'
C3 = SITE + 'test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'

TABS = [  # (row label, [(id, label, group)])
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('lift', 'Lift It Out', 'techniques'), ('ends', 'Both Ends', 'techniques'),
               ('after', 'After the Closing Comma', 'techniques'), ('pair', 'Not Every Pair Is a Pair', 'techniques'),
               ('marks', 'Matching Marks', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

BAKERY = 'The bakery on Kepler Street'


def ext(url, label):
    return '<a href="%s" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">%s &#8594;</a>' % (url, label)


def inl(url, label):
    """A link to another sheet inside a sentence: same look as ext(), without the arrow."""
    return '<a href="%s" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">%s</a>' % (url, label)


# ====================================================================== GAME PLAN
def rule(n, star, name, lead, tab, tablabel):
    return ('<div class="ref-rule%s"><div class="ref-rule-line"><span class="rtag">%sRule %d</span><span class="rname">%s</span></div>'
            '<p class="ref-lead">%s <span class="rule-go">%s</span></p></div>'
            % (' ess' if star else '', '<span class="star">&#9733;</span>' if star else '', n, ty(name), ty(lead), tablink(tab, 'See ' + tablabel)))


EX = '<br><span style="font-size:13px;color:var(--text-medium);"><em>Example:</em> %s</span>'


def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Extra information lifts out',
             'Read the sentence without the piece. If a complete sentence is left, the piece is extra information.' + EX % '<em>The bakery, which opened in 1962, sells rye.</em> Lift it out: <em>The bakery sells rye.</em> &#10003;', 'lift', 'Lift It Out'),
        rule(2, True, 'Two marks or none',
             'In the middle of a sentence, an extra piece takes a mark on each side. At the very start or end of a sentence it takes one, because the edge of the sentence is its other end.' + EX % '<em>The oven, a brick dome, heats slowly.</em> (middle: two) &middot; <em>A baker for thirty years, Ines weighs each loaf.</em> (start: one)', 'ends', 'Both Ends'),
        rule(3, True, 'Jump the gap',
             'Skip over the piece: read the word just before it straight into the word just after it. What you read has to work as a sentence. If it does not, the choice is out.' + EX % '<em>The oven, a brick dome older than the shop, takes two hours to heat.</em> Jump the gap: <em>The oven takes</em>.', 'after', 'After the Closing Comma'),
        rule(4, True, 'The marks match',
             'Two commas, two dashes, or two parentheses. The mark that opens the piece is the mark that closes it.' + EX % '<em>The oven{--}a brick dome{--}takes two hours.</em> &#10003; &middot; <em>The oven{--}a brick dome, takes two hours.</em> &#10007;', 'marks', 'Matching Marks'),
        rule(5, False, 'Test the pair',
             'Two commas in one sentence can have two separate jobs. Lift out what is between them. If what is left is not a sentence, they are not a pair.' + EX % '<em>On most mornings, the bakery sells out, and a line forms.</em> Lift out <em>the bakery sells out</em>: what is left is broken, so these two commas are not a pair.', 'pair', 'Not Every Pair Is a Pair'),
        rule(6, False, 'One job, one mark',
             'Parentheses do not need a comma beside them. Keep a comma next to a parenthesis only when the sentence would need that comma with the parenthetical piece lifted out.' + EX % '<em>The shop (open since 1962) sells rye.</em> No comma goes before or after the parentheses.', 'marks', 'Matching Marks'),
    ])


def tab_gameplan():
    demo = ('<div class="liftdemo"><div class="lift-line">%s<span role="button" tabindex="0" class="demo-piece" aria-pressed="false" '
            'onclick="demoTap(this)" onkeydown="skKey(event, this)">, which opened in 1962,</span> sells out of rye bread by noon.</div>'
            '<div class="lift-left"><span class="lift-lab">What is left</span>%s sells out of rye bread by noon. <span class="vm vm-ok">&#10003;</span></div>'
            '<p class="demo-hint">Tap the gold piece to lift it out. Tap it again to put it back.</p></div>' % (BAKERY, BAKERY))
    steps = ('<div class="beast-row" style="grid-template-columns: repeat(3, 1fr);">'
             '<div class="beast-tile" style="border-color:#5E6C39;"><div class="beast-letter" style="background:#5E6C39;">1</div>'
             '<div class="beast-name">Find the piece</div><div class="beast-desc">' + ty(
                 "Read the whole sentence, from the capital letter to the period. Look for a piece that describes or comments. It often starts with <em>which</em> or <em>who</em>, with a noun phrase that renames the noun before it, or with an <em>-ing</em> or <em>-ed</em> word.") + '</div></div>'
             '<div class="beast-tile" style="border-color:#DDA25E;"><div class="beast-letter" style="background:#DDA25E;">2</div>'
             '<div class="beast-name">Lift it out</div><div class="beast-desc">' + ty(
                 "Read the sentence without the piece. If what is left is a complete sentence, the piece is extra information.") + '</div></div>'
             '<div class="beast-tile" style="border-color:#8B5E3C;"><div class="beast-letter" style="background:#8B5E3C;">3</div>'
             '<div class="beast-name">Mark both ends</div><div class="beast-desc">' + ty(
                 "In the middle of a sentence, extra information takes a mark on each side, and the two marks match. Cross out the choices that mark one end only or that mix two kinds of mark.") + '</div></div></div>')
    return ''.join([
        sec(1, 'What a Comma Question Looks Like'),
        card(p('These questions use the stem you saw in ' + inl(G2, 'SAT Grammar 2: Sentence Boundaries') + '. It reads: <em>"%s"</em> The four choices usually repeat the same words and change the marks around them: a comma here, no comma there, sometimes a dash or a parenthesis. Some also change the form of one word.' % STEM)
             + p('In Grammar 2 the blank sat between two chunks, and you asked whether each chunk was a sentence. This sheet looks inside one sentence. The job is to decide whether a piece of the sentence is <strong>extra information</strong> and, if it is, to mark where it starts and where it ends.', 'margin-bottom:0;')),
        sec(2, 'Extra Information Lifts Out'),
        card(p('Some pieces of a sentence add a description or a comment without holding the sentence up. Lift one of those pieces out and the sentence still stands. That piece is extra information, and it gets a mark on each side so the reader can see where it begins and ends.')
             + demo
             + p('What is left is still a complete sentence, so <em>which opened in 1962</em> is extra information. Notice that its commas leave with it: the piece and the two marks around it come out together. It takes two marks, one on each side. A piece that the sentence cannot stand without takes none.', 'margin-bottom:0;'), green=True),
        card(p('<strong>Now try the other pieces.</strong> The same sentence is printed below without its commas. Tap any piece to lift it out and read what is left. Only one piece leaves a sentence standing.', 'margin-bottom:8px;')
             + lift('gpLift', [BAKERY, 'which opened in 1962', 'sells out of', 'rye bread by noon'], 1,
                    BAKERY + ', which opened in 1962, sells out of rye bread by noon.', 'which part',
                    'The <em>which</em> part is the only piece the sentence can stand without.')),
        sec(3, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.') + steps
             + p('The tabs follow the same order. <strong>Lift It Out</strong> covers steps 1 and 2. <strong>Both Ends</strong>, <strong>After the Closing Comma</strong> and <strong>Matching Marks</strong> cover step 3. <strong>Not Every Pair Is a Pair</strong> shows how the same test tells you when two commas are not working together.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + hbox(p('<strong>Before step 1, check the question type.</strong> Is the blank inside one sentence, around a piece that might be extra? Then use these three steps. Is it a gap between two chunks that could each be a sentence? Then it is a boundary question: use the fence from Grammar 2. Then decide whether a piece lifts out, and check that your answer marks both ends of it.', 'margin:0;')), green=True),
        sec(4, 'The Rules on One Card'),
        card(rules_card()),
        idea("<strong>Where this fits.</strong> Grammar 2 covered the marks between two chunks of a sentence: periods, semicolons, colons, dashes, and commas. This sheet covers the marks around a piece inside one sentence. Grammar 2's chart said that a pair of dashes works like a pair of commas, and the " + tablink('marks', 'Matching Marks') + " tab picks that up. " + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries')),
        idea("<strong>One limit to know about.</strong> Some pieces can be lifted out and leave a sentence behind, yet the sentence needs them to say which person or thing it means. Pieces that start with <em>that</em> are the most common case, and some names work the same way. Commas 2 covers those. On this sheet the pieces are clearly extra, and the work is marking them correctly."),
        idea("<strong>Digital SAT tip.</strong> On the screen you cannot cross words out of the passage with a pencil, so the goal is to see the piece lift out by eye. On this sheet you can tap to lift it first. Once that feels comfortable, try it without tapping."),
    ])


# ====================================================================== LIFT IT OUT
def tab_lift():
    two = ('<div class="two-col">'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Lifts out</strong></p>'
           + txt(BAKERY + '<b>, which opened in 1962,</b> sells out of rye bread by noon.')
           + p('What is left: <em>' + BAKERY + ' sells out of rye bread by noon.</em> &#10003; A complete sentence, so the piece is extra.', 'margin:0;font-size:14px;') + '</div>'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Does not lift out</strong></p>'
           + txt(BAKERY + ', which opened in 1962, <b>sells out of rye bread</b> by noon.')
           + p('What is left: <em>' + BAKERY + ', which opened in 1962, by noon.</em> &#10007; The verb is gone, so that piece belongs to the frame of the sentence.', 'margin:0;font-size:14px;') + '</div></div>')
    shapes = tells([
        ('A <em>which</em> or <em>who</em> part',
         'Starts with <em>which</em>, <em>who</em> or <em>whose</em> and adds a fact about the noun before it.<br><em>Ines Duarte<b>, who has baked there since 1998,</b> arrives at four each morning.</em>'),
        ('A renaming phrase',
         'A noun phrase that says the same thing again in other words. It sits right after the noun it renames. Grammar books call it an appositive.<br><em>The oven<b>, a brick dome older than the shop,</b> takes two hours to heat.</em>'),
        ('An <em>-ing</em> or <em>-ed</em> phrase',
         'Describes the noun before it and has no subject of its own.<br><em>The line<b>, stretching past the tram stop,</b> moves quickly.</em>'),
        ('A comment',
         'A short aside that steps into the sentence: <em>regulars say</em>, <em>for example</em>, <em>in fact</em>, <em>according to the owner</em>.<br><em>The rye bread<b>, regulars say,</b> is worth the wait.</em>'),
    ])
    drills = ''.join([
        lift('tiL1', ['The night train to the coast', 'which leaves at ten', 'carries', "most of the region's mail"], 1,
             "The night train to the coast, which leaves at ten, carries most of the region's mail.", 'which part',
             'A <em>which</em> part adds a fact about the train.'),
        lift('tiL2', ['Marguerite', 'the youngest of the four sisters', 'kept', "the family's only map"], 1,
             "Marguerite, the youngest of the four sisters, kept the family's only map.", 'renaming phrase',
             'The phrase renames Marguerite.',
             {0: 'That leaves a sentence, but it no longer names Marguerite. The name is the subject. The renaming phrase is the piece that comes after it and describes her.'}),
        lift('tiL3', ['The Calder Bridge', "damaged in last spring's flood", 'is', 'closed to traffic until June'], 1,
             "The Calder Bridge, damaged in last spring's flood, is closed to traffic until June.", '-ed phrase',
             'An <em>-ed</em> phrase describes the bridge.'),
        lift('tiL4', ['The new library', 'most residents agree', 'is', 'the best building in town'], 1,
             'The new library, most residents agree, is the best building in town.', 'comment',
             '<em>most residents agree</em> is a comment that steps into the sentence.'),
        lift('tiL5', ['The team', 'finally reached', 'the summit', 'which had been hidden by cloud all week'], 3,
             'The team finally reached the summit, which had been hidden by cloud all week.', 'which part at the end',
             'The piece ends the sentence, so the period is its other end and one comma is enough.'),
        lift('tiL6', ['Trained as a chemist', 'Rosalind Franklin', 'produced', 'the X-ray images that helped reveal the structure of DNA'], 0,
             'Trained as a chemist, Rosalind Franklin produced the X-ray images that helped reveal the structure of DNA.', '-ed phrase at the start',
             'The piece opens the sentence, so the capital letter is its other end and one comma is enough.'),
    ])
    return ''.join([
        sec(1, 'The Lift-Out Test'),
        card(p('Extra information can leave and the sentence still works. To test a piece, read the sentence without it.') + two
             + hbox(p('<strong>The test:</strong> lift out a piece that describes or comments, and read what is left. If a complete sentence is left, the piece is extra information and takes a mark on each side. If what is left is broken, the piece belongs to the frame of the sentence and gets no commas around it.', 'margin:0;'))),
        tech('Four Shapes of Extra Information', label('Concept')
             + p('Extra pieces come in a few common shapes. Knowing them helps with step 1, finding the piece.') + shapes
             + idea('<strong>Position changes the number of marks, not the rule.</strong> In the middle of a sentence the piece needs two marks. At the very start or the very end it needs one, because the edge of the sentence is its other end: <em><b>A baker for thirty years,</b> Ines Duarte still weighs each loaf by hand.</em> &nbsp; <em>The shop still uses its first oven<b>, a brick dome built in 1962.</b></em>'), 0),
        tech('Try It: Tap the Piece That Lifts Out', label('Try It')
             + p('Each sentence is printed without its commas. One piece is extra information. Tap it, and read what is left. If what is left is broken, tap a different piece.') + drills, 1),
    ])


# ====================================================================== BOTH ENDS
def tab_ends():
    wrong = tells([
        ('Opening comma missing &#10007;', '<em>' + BAKERY + ' which opened in 1962<b>,</b> sells out of rye bread by noon.</em>'),
        ('Closing comma missing &#10007;', '<em>' + BAKERY + '<b>,</b> which opened in 1962 sells out of rye bread by noon.</em>'),
        ('Both missing &#10007;', '<em>' + BAKERY + ' which opened in 1962 sells out of rye bread by noon.</em>'),
    ], 3)
    ends = tells([
        ('Blank at the closing end: look back',
         '<em>The bakery<b>,</b> which opened in 1962 ___ out of rye bread by noon.</em><br>A comma already opens the piece before <em>which</em>, so the blank has to close it.'),
        ('Blank at the opening end: read ahead',
         '<em>The ___ opened in 1962<b>,</b> sells out of rye bread by noon.</em><br>A comma closes the piece after <em>1962</em>, so the blank has to open it.'),
    ])
    we = lq('The ___ a salamander native to the lakes near Mexico City, can regrow an entire lost limb.',
            ['axolotl', 'axolotl,', 'axolotl;', 'axolotl:'], 1, 'Both Ends worked example', 'Renaming phrase: opening comma')
    t1 = lq("Bessie Coleman, the first African American woman to earn a pilot's ___ in France because no American flight school would admit her.",
            ['license trained', 'license; trained', 'license, trained', 'license. Trained'], 2, 'Both Ends try it 1', 'Renaming phrase: closing comma')
    t2 = lq("Lake ___ reaches a depth of more than a mile, holds roughly a fifth of the world's unfrozen fresh surface water.",
            ['Baikal which', 'Baikal. Which', 'Baikal; which', 'Baikal, which'], 3, 'Both Ends try it 2', 'Which part: opening comma')
    places = ''.join([
        place('tiP1', 'The saxophone{,} invented by Adolphe Sax in the 1840s{,} is made of brass but played with a reed.',
              '<em>invented by Adolphe Sax in the 1840s</em> lifts out: <em>The saxophone is made of brass but played with a reed.</em>'),
        place('tiP2', 'Maya Lin{,} who was still a college student at the time{,} designed the Vietnam Veterans Memorial.',
              'The <em>who</em> part lifts out: <em>Maya Lin designed the Vietnam Veterans Memorial.</em>'),
        place('tiP3', 'The crew spent a month repairing the hull{,} a job that had been expected to take a week.',
              'The renaming phrase ends the sentence, so the period is its other end and one comma is enough.'),
        place('tiP4', 'When the tide goes out, the causeway{,} a narrow strip of stone{,} is the only road to the island.',
              'The comma after <em>out</em> follows the opener and has its own job. The pair goes around <em>a narrow strip of stone</em>.'),
    ])
    return ''.join([
        sec(1, 'Two Marks or None'),
        card(p('An extra piece in the middle of a sentence has two ends, and each end gets a mark. The answer choices on these questions often offer all four possibilities: a comma before the piece only, a comma after it only, both, or neither.')
             + wrong + txt(BAKERY + '<b>,</b> which opened in 1962<b>,</b> sells out of rye bread by noon. &#10003;')
             + hbox(p('<strong>The method:</strong> once you know a piece is extra, cross out the choices that mark only one end of it.', 'margin:0;'))),
        tech('Find the Other End', label('Concept')
             + p('The blank shows you one end of the piece. The other end is somewhere else in the sentence, and it tells you what the blank needs. Find it before you look at the choices.') + ends
             + idea('<strong>Long pieces.</strong> A long piece can put its opening comma a full line before the blank: <em>The bakery<b>,</b> which opened in 1962 in a former tram depot at the corner of Kepler Street and Fifth Avenue<b>,</b> sells out of rye bread by noon.</em> Read from the start of the sentence before you decide.'), 0),
        tech('At the Edge of the Sentence, One Mark', label('Concept')
             + p('When the extra piece comes first or last in the sentence, the start of the sentence or the period at its end is the piece&rsquo;s other end. So one comma does the job.')
             + txt('<b>A baker for thirty years,</b> Ines Duarte still weighs each loaf by hand.', 'The shop still uses its first oven<b>, a brick dome built in 1962.</b>')
             + p('You met this same comma in Grammar 2, where it sat between a fragment and a sentence. There the question was whether each chunk was a sentence; here the question is whether the piece lifts out. The comma rule is the same. ' + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;color:var(--text-medium);margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the piece.</strong> <em>a salamander native to the lakes near Mexico City</em> renames the axolotl.')
            + p('<strong>Lift it out.</strong> <em>The axolotl can regrow an entire lost limb.</em> A complete sentence, so the piece is extra.')
            + p('<strong>Mark both ends.</strong> A comma already closes the piece after <em>City</em>, so the blank has to open it with a comma: <strong>axolotl,</strong>. A semicolon or a colon would need a complete sentence before it, and <em>The axolotl</em> is not one.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('The comma after <em>Coleman</em> opens a renaming phrase, so the blank has to close it: <strong>license, trained</strong>. Lift the piece out to confirm: <em>Bessie Coleman trained in France because no American flight school would admit her.</em>'))
             + t2 + check(
            p("Read ahead: a comma closes the piece after <em>mile</em>, so the blank has to open it: <strong>Baikal, which</strong>. What is left: <em>Lake Baikal holds roughly a fifth of the world's unfrozen fresh surface water.</em>")), 0),
        tech('Try It: Place the Commas', label('Try It')
             + p('Tap the space after a word to place a comma there. Tap again to remove it. One sentence already has a comma that is doing a different job.') + places, 1),
    ])


# ====================================================================== AFTER THE CLOSING COMMA
def tab_after():
    three = tells([
        ('An <em>-ing</em> form &#10007;',
         '<em>The bakery, which opened in 1962, <b>selling</b> out of rye bread by noon.</em><br>Jump the gap: <em>The bakery selling out of rye bread by noon.</em> There is no working verb.'),
        ('<em>And</em> + verb &#10007;',
         '<em>The bakery, which opened in 1962, <b>and sells</b> out of rye bread by noon.</em><br>Jump the gap: <em>The bakery and sells out of rye bread by noon.</em> <em>And</em> has nothing to join.'),
        ('A new subject &#10007;',
         '<em>The bakery, which opened in 1962, <b>it sells</b> out of rye bread by noon.</em><br>Jump the gap: <em>The bakery it sells out of rye bread by noon.</em> Two subjects for one verb.'),
    ], 3)
    we = lq('Hokusai\'s print <em>The Great Wave off Kanagawa</em>, which he designed when he was about seventy years ___ among the most recognizable works of Japanese art.',
            ['old, being', 'old is', 'old, is', 'old; is'], 2, 'After the Closing Comma worked example', 'Which part, then the verb')
    t1 = lq('The Erie Canal, which opened in 1825 and linked the Hudson River to Lake ___ the cost of shipping grain from the Midwest to New York City.',
            ['Erie, cut', 'Erie, cutting', 'Erie, and cut', 'Erie, it cut'], 0, 'After the Closing Comma try it 1', '-ing, and + verb, new subject')
    t2 = lq('Tardigrades, microscopic animals often called water ___ survive being frozen, dried out, and even exposed to the vacuum of space.',
            ['bears can', 'bears, and can', 'bears, they can', 'bears, can'], 3, 'After the Closing Comma try it 2', 'Renaming phrase, then the verb')
    t3 = lq('The mayor, who took office in ___ the city council have agreed on a new budget for the parks.',
            ['March and', 'March, and', 'March; and', 'March. And'], 1, 'After the Closing Comma try it 3', 'And after the gap')
    return ''.join([
        sec(1, 'The Sentence Picks Up Where It Left Off'),
        card(p('An extra piece often sits between a subject and its verb. When the piece closes, the sentence still owes the reader that verb. To check, read from the word before the piece straight to the word after it. The two have to connect.')
             + txt(BAKERY + '<span class="gone">, which opened in 1962,</span> <b>sells</b> out of rye bread by noon.')
             + p('Jump the gap: <em>' + BAKERY + ' <b>sells</b> out of rye bread by noon.</em> Subject, then verb. &#10003;')
             + hbox(p('<strong>Jump the gap:</strong> cover the extra piece and read across it. If the words on each side do not connect, the choice is out, even when it sounds acceptable with the piece in place.', 'margin:0;'))),
        tech('Three Choices That Do Not Connect', label('Concept')
             + p('When the blank sits at the closing end of a piece, the choices often change the word after the comma as well as the comma. Three versions come up often.')
             + three + txt('The bakery, which opened in 1962, <b>sells</b> out of rye bread by noon. &#10003;')
             + idea('<strong>Why these are easy to miss.</strong> A long piece can make you lose track of the subject. By the time you reach the blank, the piece can feel like the main idea, and several verb forms sound acceptable. Jumping the gap puts the subject and the verb side by side again.'), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Find the other end.</strong> A comma opens a <em>which</em> part after the title, so the blank has to close it. That removes <strong>old is</strong>.')
            + p("<strong>Jump the gap.</strong> <em>Hokusai's print The Great Wave off Kanagawa ___ among the most recognizable works of Japanese art.</em> The sentence needs its verb: <em>is</em>.")
            + p('<strong>Choose.</strong> <em>Being</em> is not a working verb, and a semicolon would need a complete sentence after it. <strong>old, is</strong> closes the piece and supplies the verb.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('Jump the gap: <em>The Erie Canal cut the cost of shipping grain from the Midwest to New York City.</em> Subject, then verb, so <strong>Erie, cut</strong>. <em>Cutting</em> leaves no working verb, and <em>it cut</em> adds a second subject. <em>And cut</em> is the one to watch: it keeps the <em>which</em> part going (<em>which opened... and linked... and cut</em>), so the sentence does not reach a verb of its own.'))
             + t2 + check(
            p('Jump the gap: <em>Tardigrades can survive being frozen...</em> The renaming phrase needs its closing comma, and nothing else belongs between the subject and its verb: <strong>bears, can</strong>.'))
             + t3 + check(
            p('Jump the gap: <em>The mayor ___ the city council have agreed on a new budget for the parks.</em> Two subjects share the verb <em>have agreed</em>, so the sentence needs <em>and</em> here: <strong>March, and</strong>. The word after the closing comma is whatever the sentence needs next. It is often a verb, but not every time.')), 2),
    ])


# ====================================================================== NOT EVERY PAIR IS A PAIR
def tab_pair():
    two = ('<div class="two-col">'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>A pair</strong></p>'
           + txt('The bakery<b>,</b> which opened in 1962<b>,</b> sells out of rye bread by noon.')
           + p('Lift out what is between the commas: <em>The bakery sells out of rye bread by noon.</em> &#10003;', 'margin:0;font-size:14px;') + '</div>'
           '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>Not a pair</strong></p>'
           + txt('On most mornings<b>,</b> the bakery sells out of rye bread by noon<b>,</b> and the line starts forming at dawn.')
           + p('Lift out what is between the commas: <em>On most mornings and the line starts forming at dawn.</em> &#10007; The first comma follows an opener. The second works with <em>and</em> to join two sentences.', 'margin:0;font-size:14px;') + '</div></div>')
    more = tells([
        ('First and second commas &#10003;',
         "Lift out <em>a Japanese method of repairing broken pottery with lacquer and powdered gold</em>. What is left: <em>Kintsugi treats a crack as part of an object's history, which is why the repaired lines are left visible.</em> A pair."),
        ('Second and third commas &#10007;',
         "Lift out <em>treats a crack as part of an object's history</em>. What is left has lost its verb. Not a pair: the third comma opens a <em>which</em> part that runs to the period."),
    ])
    drills = ''.join([
        pair('tiR1', 'After the storm', 'the ferry ran only twice a day', 'and most islanders stayed home.', False,
             'The first comma follows an opener, and the second works with <em>and</em> to join two sentences.'),
        pair('tiR2', 'The ferry', "the island's only link to the mainland", 'ran twice a day.', True,
             'The renaming phrase lifts out, so the two commas are working together.'),
        pair('tiR3', 'If the wind tops forty knots', 'the captain cancels the crossing', 'which strands commuters on both sides.', False,
             'The first comma follows an opener, and the second opens a <em>which</em> part that runs to the period.'),
        pair('tiR4', 'The captain', 'according to the harbor log', 'has canceled only six crossings in ten years.', True,
             'The comment lifts out, so the two commas are working together.'),
    ])
    we = lq('When the reading room opened in 1911, it held about four thousand ___ today the collection fills three floors.',
            ['volumes,', 'volumes', 'volumes;', 'volumes, which'], 2, 'Not Every Pair worked example', 'Opener comma, then a boundary')
    t1 = lq('In the 1950s, Chien-Shiung Wu, a physicist at Columbia ___ an experiment that overturned a long-accepted law of physics.',
            ['University carried out', 'University, carrying out', 'University; carried out', 'University, carried out'], 3, 'Not Every Pair try it', 'Opener, then a pair')
    return ''.join([
        sec(1, 'Two Commas, Two Jobs'),
        card(p('Two commas in a sentence do not always mark one extra piece. Each comma can be doing a job of its own. This tab is about commas that are already in the sentence, outside the blank: before you add a comma that would pair with one of them, check whether the two really work together.') + two
             + hbox(p('<strong>The test is the same one:</strong> lift out what sits between the two commas. If what is left is not a sentence, the commas are not a pair, and the words between them belong to the frame of the sentence.', 'margin:0;'))),
        tech('More Than Two Commas', label('Concept')
             + p('Longer sentences can carry three or four commas. Test one pair at a time until you find the piece that lifts out.')
             + txt("Kintsugi<b>,</b> a Japanese method of repairing broken pottery with lacquer and powdered gold<b>,</b> treats a crack as part of an object's history<b>,</b> which is why the repaired lines are left visible.")
             + more, 0),
        tech('Try It: Pair or Not a Pair?', label('Try It')
             + p('The gold piece sits between two commas. Decide whether it lifts out.') + drills, 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Test the pair.</strong> A comma after <em>volumes</em> would give the sentence two commas. Lift out what would sit between them: <em>When the reading room opened in 1911 today the collection fills three floors.</em> That is not a sentence, so those two commas would not be a pair.')
            + p('<strong>Identify the blank.</strong> It is a boundary between two sentences: <em>it held about four thousand volumes</em> and <em>today the collection fills three floors</em>. That is a Grammar 2 fence, and two sentences need a stop.')
            + p('<strong>Choose.</strong> <strong>volumes;</strong> is the only stop offered. A comma alone is a splice, and no mark is a run-on.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Three commas, so test one pair at a time. The comma after <em>1950s</em> follows an opener. The pair goes around <em>a physicist at Columbia University</em>, which renames Wu. Close it, then jump the gap: <em>Chien-Shiung Wu carried out an experiment...</em> <strong>University, carried out</strong>.')), 0),
    ])


# ====================================================================== MATCHING MARKS
def tab_marks():
    mis = tells([
        ('Comma, then dash &#10007;', '<em>The bakery<b>,</b> which opened in 1962<b>{--}</b>sells out of rye bread by noon.</em>'),
        ('Parenthesis, then comma &#10007;', '<em>The bakery <b>(</b>which opened in 1962<b>,</b> sells out of rye bread by noon.</em>'),
        ('Dash, then parenthesis &#10007;', '<em>The bakery<b>{--}</b>which opened in 1962<b>)</b> sells out of rye bread by noon.</em>'),
    ], 3)
    we = lq('The Antikythera mechanism{--}a set of bronze gears recovered from a shipwreck in ___ built more than two thousand years ago to predict eclipses.',
            ['1901, was', '1901{--}was', '1901 was', '1901) was'], 1, 'Matching Marks worked example', 'Dash opens, dash closes')
    t1 = lq('Pando (a grove of aspen trees in Utah that share a single root ___ considered a single organism.',
            ['system, is', 'system) is', 'system), is', 'system{--}is'], 1, 'Matching Marks try it 1', 'One job, one mark')
    t2 = lq('The trail climbs steadily for six miles (about four hours for most ___ the view from the ridge makes the effort worthwhile.',
            ['hikers) but', 'hikers), but', 'hikers, but', 'hikers); but'], 1, 'Matching Marks try it 2', 'Comma with its own job')
    t3 = lq('Honeybees returning to the hive perform a looping ___ as the waggle dance{--}that tells other workers the direction and distance of a food source.',
            ['movement, known', 'movement{--}known', 'movement known', 'movement (known'], 1, 'Matching Marks try it 3', 'Dash opens, dash closes')
    return ''.join([
        sec(1, 'Three Marks, One Job'),
        card(p('Commas are not the only marks that set off extra information. A pair of dashes or a pair of parentheses does the same job.')
             + txt('The bakery<b>,</b> which opened in 1962<b>,</b> sells out of rye bread by noon.',
                   'The bakery<b>{--}</b>which opened in 1962<b>{--}</b>sells out of rye bread by noon.',
                   'The bakery <b>(</b>which opened in 1962<b>)</b> sells out of rye bread by noon.')
             + p('All three are correct. The difference is style: dashes make the piece stand out, and parentheses make it quieter. Because each question has one correct answer, you will not be asked to pick among correct versions like these. You will be asked to notice when the two ends do not match.')
             + hbox(p('<strong>The rule:</strong> the mark that opens the piece is the mark that closes it. A comma closes a comma, a dash closes a dash, and a parenthesis closes a parenthesis.', 'margin:0;'))
             + mis),
        tech('Find the Mark You Need to Match', label('Concept')
             + p('The mark you need to match can be far from the blank. Before you read the choices, scan the whole sentence for a dash or an open parenthesis.')
             + label('Worked Example') + we + walk(
                 p('<strong>Scan for the opener.</strong> A dash follows <em>mechanism</em>, and no second dash appears before the blank. The piece is still open.')
                 + p('<strong>Lift it out.</strong> <em>The Antikythera mechanism ___ built more than two thousand years ago to predict eclipses.</em> The sentence needs <em>was</em>, and the piece has to close before it.')
                 + p('<strong>Match.</strong> A dash opened the piece, so a dash closes it: <strong>1901{--}was</strong>.')), 0),
        tech('One Job, One Mark', label('Concept')
             + p('Parentheses already mark both ends of a piece. A comma placed beside one of them to do the same job is one mark too many.')
             + txt('The oven<b>,</b> (a brick dome built in 1962)<b>,</b> takes two hours to heat. &#10007;', 'The oven (a brick dome built in 1962) takes two hours to heat. &#10003;')
             + p('<strong>The exception is a comma with its own job.</strong> If the sentence would need a comma at that spot with the parenthetical piece lifted out, the comma stays, and it goes after the close parenthesis.')
             + txt('The oven takes two hours to heat (three in winter)<b>,</b> so the first loaves go in before dawn. &#10003;')
             + p('Lift out the parentheses and everything inside them: <em>The oven takes two hours to heat, so the first loaves go in before dawn.</em> The comma works with <em>so</em> to join two sentences. That job has nothing to do with the parentheses, so the comma stays.')
             + hbox(p('<strong>The check:</strong> lift out the parentheses and what is inside them. If what is left needs a comma at that spot, keep it. If not, cross out the choice.', 'margin:0;'))
             + idea('<strong>A single dash is a different mark.</strong> One dash by itself works like a colon: it follows a complete sentence and introduces an explanation (Grammar 2). Before you treat a dash as half of a pair, check whether a second dash appears in the sentence.'), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('An open parenthesis follows <em>Pando</em>, so the piece has to close with a parenthesis. Lift it out: <em>Pando is considered a single organism.</em> Nothing in that sentence calls for a comma, so <strong>system) is</strong>.'))
             + t2 + check(
            p('The piece opened with a parenthesis, so it closes with one. Lift it out: <em>The trail climbs steadily for six miles ___ the view from the ridge makes the effort worthwhile.</em> Two sentences joined by <em>but</em> need a comma (Grammar 2), so this comma has its own job and goes after the parenthesis: <strong>hikers), but</strong>.'))
             + t3 + check(
            p('Read ahead: a dash follows <em>dance</em>. The blank has to open the piece with a matching dash: <strong>movement{--}known</strong>. What is left: <em>Honeybees returning to the hive perform a looping movement that tells other workers the direction and distance of a food source.</em>')), 2),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    A = ''.join([
        lift('skA1', ['Venus', 'the second planet from the Sun', 'takes', 'longer to spin once than to complete an orbit'], 1,
             'Venus, the second planet from the Sun, takes longer to spin once than to complete an orbit.', 'renaming phrase',
             'The phrase renames Venus.',
             {0: 'That leaves a sentence, but it no longer names Venus. The name is the subject. The renaming phrase is the piece that comes after it.'}, scored=True),
        lift('skA2', ['Grace Hopper', 'who joined the Navy in 1943', 'helped create', 'one of the first programming languages for business'], 1,
             'Grace Hopper, who joined the Navy in 1943, helped create one of the first programming languages for business.', 'who part',
             'A <em>who</em> part adds a fact about Hopper.', scored=True),
        lift('skA3', ['The old depot', 'abandoned since the last train left in 1987', 'is now', 'a market with forty stalls'], 1,
             'The old depot, abandoned since the last train left in 1987, is now a market with forty stalls.', '-ed phrase',
             'An <em>-ed</em> phrase describes the depot.', scored=True),
        lift('skA4', ['Octopuses', 'it turns out', 'have', 'three hearts and blue blood'], 1,
             'Octopuses, it turns out, have three hearts and blue blood.', 'comment',
             '<em>it turns out</em> is a comment that steps into the sentence.', scored=True),
        lift('skA5', ['The expedition', 'relied on', 'a single paper map', 'which no one had thought to copy'], 3,
             'The expedition relied on a single paper map, which no one had thought to copy.', 'which part at the end',
             'The <em>which</em> part ends the sentence, so the period is its other end and one comma is enough.', scored=True),
        lift('skA6', ['Built to last a single season', 'the footbridge', 'has carried', 'hikers across the gorge for sixty years'], 0,
             'Built to last a single season, the footbridge has carried hikers across the gorge for sixty years.', '-ed phrase at the start',
             'The piece opens the sentence, so the capital letter is its other end and one comma is enough.', scored=True),
    ])
    B = ''.join([
        place('skB1', "The Atacama Desert{,} one of the driest places on Earth{,} is home to some of the world's largest telescopes.",
              '<em>one of the driest places on Earth</em> renames the desert and lifts out.', scored=True),
        place('skB2', 'Zaha Hadid{,} who was born in Baghdad{,} became the first woman to win the Pritzker Architecture Prize.',
              'The <em>who</em> part lifts out: <em>Zaha Hadid became the first woman to win the Pritzker Architecture Prize.</em>', scored=True),
        place('skB3', 'Sourdough bread{,} for example{,} needs no packaged yeast.',
              '<em>for example</em> is a comment. It lifts out, so it takes a comma on each side.', scored=True),
        place('skB4', 'Although the summit was only a mile away, the guide{,} worried about the incoming storm{,} turned the group around.',
              'The comma after <em>away</em> follows the opener and has its own job. The pair goes around <em>worried about the incoming storm</em>.', scored=True),
        place('skB5', 'Divers come to see the leafy sea dragon{,} a fish that looks like drifting seaweed.',
              'The renaming phrase ends the sentence, so the period is its other end and one comma is enough.', scored=True),
        place('skB6', 'Mount Kilimanjaro{,} the highest peak in Africa{,} is a dormant volcano{,} which means it could erupt again.',
              'Two extra pieces. The renaming phrase in the middle takes a pair. The <em>which</em> part ends the sentence, so it takes one comma.', scored=True),
        place('skB7', 'When the museum reopened in 2019, its oldest painting{,} a portrait that had sat in storage for decades{,} drew the longest lines{,} which surprised even the curators.',
              'The comma after <em>2019</em> closes the opener. The renaming phrase about the portrait takes a pair. The <em>which</em> part ends the sentence, so it takes one comma.', scored=True),
        place('skB8', 'The bridge{,} designed by an engineer who had never built one before{,} opened in 1883{,} and it is still in use today.',
              'The <em>-ed</em> phrase takes a pair. <em>who had never built one before</em> says which engineer, so it takes none. The last comma works with <em>and</em> to join two sentences.', scored=True),
    ])
    C = ''.join([
        pair('skC1', 'By the time the tide turned', 'the crew had unloaded half the cargo', 'and the rest was stacked on the pier.', False,
             'The first comma follows an opener, and the second works with <em>and</em> to join two sentences.', scored=True),
        pair('skC2', 'The pier', 'built from oak pilings in 1904', 'still holds the weight of a loaded truck.', True,
             'The <em>-ed</em> phrase lifts out, so the commas are working together.', scored=True),
        pair('skC3', 'Katherine Johnson', 'a mathematician at NASA', "checked the orbital calculations for John Glenn's 1962 flight by hand.", True,
             'The renaming phrase lifts out, so the commas are working together.', scored=True),
        pair('skC4', 'In 1962', 'John Glenn orbited Earth three times', "but he first asked Katherine Johnson to check the computer's numbers.", False,
             'The first comma follows an opener, and the second works with <em>but</em> to join two sentences.', scored=True),
        pair('skC5', 'The recipe', 'as far as anyone knows', 'has never been written down.', True,
             'The comment lifts out, so the commas are working together.', scored=True),
        pair('skC6', 'Because the recipe has never been written down', 'each baker learns it by watching', 'which takes most of a year.', False,
             'The first comma follows an opener, and the second opens a <em>which</em> part that runs to the period.', scored=True),
    ])
    D = ''.join([
        jump('skD1', 'The lighthouse, which has guided ships since 1871, ___ open to visitors on weekends.',
             ['being', 'is', 'and is', 'it is'], 1, 'The lighthouse {x} open to visitors on weekends.', scored=True),
        jump('skD2', 'Mangrove forests, whose tangled roots shelter young fish, ___ coastlines from storm waves.',
             ['protecting', 'they protect', 'protect', 'and protect'], 2, 'Mangrove forests {x} coastlines from storm waves.', scored=True),
        jump('skD3', 'The arctic tern, a seabird with a wingspan of less than three feet, ___ from the Arctic to the Antarctic and back each year.',
             ['migrates', 'migrating', 'and migrates', 'it migrates'], 0, 'The arctic tern {x} from the Arctic to the Antarctic and back each year.', scored=True),
        jump('skD4', 'The kit includes a compass, which most hikers never use, ___ a whistle.',
             ['is', 'being', 'it has', 'and'], 3, 'The kit includes a compass {x} a whistle.', scored=True),
        jump('skD5', 'The committee chose Dr. Amara Osei, a soil scientist with twenty years of field experience, ___ its new director.',
             ['is', 'as', 'being', 'she is'], 1, 'The committee chose Dr. Amara Osei {x} its new director.', scored=True),
        jump('skD6', 'Braille, a system of raised dots read with the fingertips, ___ by Louis Braille when he was a teenager.',
             ['developed', 'being developed', 'was developed', 'and was developed'], 2, 'Braille {x} by Louis Braille when he was a teenager.', scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each move. Each item gives you feedback right away. There is no time limit here. Building comfort with the lift-out test is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Lift It Out', 'Each sentence is printed without its commas. Tap the piece that is extra information.', A, 0),
        setbox('B', 'Place the Commas', 'Tap the space after a word to place a comma. Some sentences need one comma, some need two, and one needs three.', B, 1),
        setbox('C', 'Pair or Not a Pair?', 'The gold piece sits between two commas. Decide whether it lifts out.', C, 2),
        setbox('D', 'Jump the Gap', 'Choose what the sentence needs right after the closing comma.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    BE, AF, NP, MM = SKILL_ORDER
    q("The General Sherman Tree, which stands in California's Sequoia National ___ the largest living tree on Earth when measured by volume.",
      ['Park, is', 'Park is', 'Park; is', 'Park, being'], 0, BE, 'Which part',
      'A comma opens the <em>which</em> part after <em>Tree</em>, so a comma has to close it. Jump the gap: <em>The General Sherman Tree is the largest living tree on Earth...</em> The sentence needs <em>is</em>. <em>Being</em> is not a working verb.')
    q('In the Andes, ___ a seed that farmers have grown for thousands of years, is still a staple food.',
      ['quinoa', 'quinoa:', 'quinoa,', 'quinoa;'], 2, BE, 'Renaming phrase',
      '<em>a seed that farmers have grown for thousands of years</em> renames quinoa and lifts out. A comma closes it after <em>years</em>, so a comma opens it. The comma after <em>Andes</em> follows the opener and has its own job.')
    q('Ibn Battuta, a scholar who left his home in Tangier in 1325 and did not return for more than two ___ across much of Africa and Asia.',
      ['decades, traveling', 'decades, traveled', 'decades, and traveled', 'decades traveled'], 1, AF, '-ing form',
      'The renaming phrase opens with a comma after <em>Battuta</em> and has to close with one. Jump the gap: <em>Ibn Battuta traveled across much of Africa and Asia.</em> <em>Traveling</em> is not a working verb, and <em>and traveled</em> keeps the phrase going, so the sentence does not reach a verb of its own.')
    q("The city's oldest ___ a narrow iron footbridge built in 1889{--}was nearly torn down before residents raised the money to repair it.",
      ['bridge,', 'bridge', 'bridge{--}', 'bridge ('], 2, MM, 'Dash opens, dash closes',
      "Read ahead: a dash closes the piece after <em>1889</em>. The mark that opens it has to match, so a dash. What is left: <em>The city's oldest bridge was nearly torn down...</em>")
    q("In the early 1900s, most of the valley's farms grew ___ today, nearly all of them have switched to almonds.",
      ['wheat,', 'wheat', 'wheat, which', 'wheat, but'], 3, NP, 'Comma + FANBOYS',
      "Test the pair. With a comma alone after <em>wheat</em>, the word <em>today</em> would sit between two commas. Lift it out: <em>most of the valley's farms grew wheat nearly all of them have switched to almonds.</em> Two sentences with nothing between them, so those commas are not a pair. The blank is a boundary between two sentences, and comma + <em>but</em> is the only stop offered.")
    q("The festival's ___ has doubled since the event moved to the waterfront.",
      ['attendance, organizers say,', 'attendance, organizers say', 'attendance organizers say,', 'attendance organizers say'], 0, BE, 'Comment',
      "<em>organizers say</em> is a comment that steps into the sentence. Lift it out: <em>The festival's attendance has doubled since the event moved to the waterfront.</em> It takes a comma on each side.")
    q('The Great Green Wall, a project begun in 2007 to plant trees and restore land across the width of ___ countries from Senegal to Djibouti.',
      ['Africa, it involves', 'Africa, involving', 'Africa involves', 'Africa, involves'], 3, AF, 'New subject',
      'The renaming phrase opened with a comma after <em>Wall</em>, so it closes with one. Jump the gap: <em>The Great Green Wall involves countries from Senegal to Djibouti.</em> <em>It involves</em> adds a second subject, and <em>involving</em> is not a working verb.')
    q('Pangolins (the only mammals covered in ___ into a tight ball when threatened.',
      ['scales), roll', 'scales) roll', 'scales, roll', 'scales{--}roll'], 1, MM, 'One job, one mark',
      'An open parenthesis follows <em>Pangolins</em>, so the piece closes with a parenthesis. Lift it out: <em>Pangolins roll into a tight ball when threatened.</em> Nothing there calls for a comma, so no comma goes beside the parenthesis.')
    q('Before sunrise, Ines Duarte, the head baker at the Kepler Street ___ the ovens and weighs out flour for the first hundred loaves.',
      ['shop lights', 'shop, lighting', 'shop, lights', 'shop; lights'], 2, NP, 'Opener, then a pair',
      'Three commas, so test one pair at a time. The comma after <em>sunrise</em> follows the opener. The pair goes around <em>the head baker at the Kepler Street shop</em>. Close it, then jump the gap: <em>Ines Duarte lights the ovens and weighs out flour...</em>')
    q('The Voyager 1 ___ in 1977, became the first human-made object to reach interstellar space.',
      ['spacecraft launched', 'spacecraft, launched', 'spacecraft; launched', 'spacecraft. Launched'], 1, BE, '-ed phrase',
      'Read ahead: a comma closes the piece after <em>1977</em>, so a comma opens it. What is left: <em>The Voyager 1 spacecraft became the first human-made object to reach interstellar space.</em>')
    q('The cellist, who had flown in that ___ the conductor met for the first time an hour before the concert.',
      ['morning, and', 'morning and', 'morning; and', 'morning. And'], 0, AF, 'And after the gap',
      'A comma opens the <em>who</em> part after <em>cellist</em>, so a comma closes it. Jump the gap: <em>The cellist ___ the conductor met for the first time...</em> Two people share the verb <em>met</em>, so the sentence needs <em>and</em>.')
    q('The orchestra rehearsed the new symphony for only two days (far less time than the conductor had ___ the opening-night performance drew a standing ovation.',
      ['wanted) yet', 'wanted, yet', 'wanted); yet', 'wanted), yet'], 3, MM, 'Comma with its own job',
      'The piece opened with a parenthesis, so it closes with one. Lift it out: <em>The orchestra rehearsed the new symphony for only two days ___ the opening-night performance drew a standing ovation.</em> Two sentences joined by <em>yet</em> need a comma, so this comma has its own job and goes after the parenthesis.')
    q('Mary Anning, who began collecting fossils along the English coast as a ___ some of the first complete skeletons of prehistoric marine reptiles.',
      ['child, uncovered', 'child uncovered', 'child, uncovering', 'child; uncovered'], 0, BE, 'Who part',
      'A comma opens the <em>who</em> part after <em>Anning</em>, so a comma closes it. Jump the gap: <em>Mary Anning uncovered some of the first complete skeletons...</em> <em>Uncovering</em> is not a working verb, and a semicolon would need a complete sentence on each side.')
    q('Although the two reefs lie only a few miles ___ support very different communities of fish, which surprised the researchers who surveyed them.',
      ['apart they', 'apart, they', 'apart; they', 'apart. They'], 1, NP, 'Opener, then a which part',
      '<em>Although the two reefs lie only a few miles apart</em> is an opener, and an opener takes a comma before the sentence begins (Grammar 2). The later comma opens a <em>which</em> part. The two commas are not a pair: lifting out what is between them leaves no sentence.')
    q('Petra, an ancient city carved into the sandstone cliffs of southern ___ the capital of the Nabataean kingdom more than two thousand years ago.',
      ['Jordan, serving as', 'Jordan served as', 'Jordan; served as', 'Jordan, served as'], 3, AF, '-ing form',
      'The renaming phrase opened with a comma after <em>Petra</em>, so it closes with one. Jump the gap: <em>Petra served as the capital of the Nabataean kingdom...</em> <em>Serving</em> is not a working verb.')
    q('Gertrude ___ American swimmer who had already won three Olympic medals{--}became the first woman to swim across the English Channel in 1926.',
      ['Ederle, an', 'Ederle an', 'Ederle{--}an', 'Ederle: an'], 2, MM, 'Dash opens, dash closes',
      'Read ahead: a dash closes the piece after <em>medals</em>. The mark that opens it has to match. What is left: <em>Gertrude Ederle became the first woman to swim across the English Channel in 1926.</em>')
    q('Each spring the town floods the lower fields on ___ practice that keeps the soil fertile without chemical fertilizer.',
      ['purpose; a', 'purpose a', 'purpose. A', 'purpose, a'], 3, BE, 'Piece at the end',
      '<em>a practice that keeps the soil fertile...</em> renames the flooding and ends the sentence, so the period is its other end. One comma is enough. A period or a semicolon would leave the phrase standing alone as a fragment.')
    q('The first crossing took nine hours, and the crew, exhausted by the ___ in the harbor for two days.',
      ['headwind, resting', 'headwind rested', 'headwind, rested', 'headwind; rested'], 2, NP, 'FANBOYS comma, then a pair',
      'Three commas. The first works with <em>and</em> to join two sentences. The pair goes around <em>exhausted by the headwind</em>. Close it, then jump the gap: <em>the crew rested in the harbor for two days.</em>')
    q('Leafcutter ants, which carry pieces of leaves back to their underground ___ not eat the leaves themselves; instead, they use them to grow a fungus that feeds the colony.',
      ['nests, do', 'nests{--}do', 'nests do', 'nests) do'], 0, MM, 'Comma opens, comma closes',
      'A comma opens the <em>which</em> part after <em>ants</em>, so a comma closes it, not a dash or a parenthesis. Jump the gap: <em>Leafcutter ants do not eat the leaves themselves.</em>')
    q('The night ferry, carrying two hundred passengers and a hold full of mail, fruit, and bicycle ___ the island just before dawn.',
      ['parts reaches', 'parts, reaches', 'parts, reaching', 'parts; reaches'], 1, BE, 'Long piece with commas inside',
      'The <em>-ing</em> phrase opens with a comma after <em>ferry</em>. The commas inside it separate the items in a list. Close the phrase with a comma, then jump the gap: <em>The night ferry reaches the island just before dawn.</em>')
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: find the piece, lift it out, and mark both ends. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question. Once the lift-out test feels comfortable, these questions usually take less than that, so 15 minutes for these %d is a reasonable target.' % n, 'margin-bottom:0;')),
        bar, '<div class="qgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by move and by feature, and the full answer key with explanations will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By move</h3><div id="skillRows"></div>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By feature</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">A move under about 80%% points to the tab with that name. A feature under 80%% names the pattern to reread.</p></div>' % (h3, h3),
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Explanations are also shown under each question on the Practice Section tab now that you have submitted.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Move</th><th>Feature</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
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
        card('<h3 style="margin:0 0 8px;">The six rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Read the whole sentence first', 'Start at the capital letter and read to the period before you look at the choices. The other end of the piece is often outside the part of the sentence nearest the blank.')
             + tip('Lift it out', 'Read the sentence without the piece. If a complete sentence is left, the piece is extra information and takes a mark on each side.'), 0),
        tech('Both Ends',
             tip('Two marks or none', 'In the middle of a sentence, cross out the choices that mark only one end of an extra piece.')
             + tip('Find the other end', 'Blank at the closing end: look back for the opening mark. Blank at the opening end: read ahead for the closing mark.')
             + tip('At the edge, one mark', 'A piece that starts or ends the sentence needs one comma. The start or the end of the sentence is its other end.'), 1),
        tech('After the Closing Comma',
             tip('Jump the gap', 'Skip over the piece and read the words on each side as one sentence. If that sentence does not work, the choice is out.')
             + tip('Check the word after the comma', 'An <em>-ing</em> form, <em>and</em> + verb, and a new subject such as <em>it</em> often fail the jump. The sentence usually needs its verb there, and sometimes it needs <em>and</em>.'), 2),
        tech('Not Every Pair Is a Pair',
             tip('Test the pair', 'Two commas can have two separate jobs. Lift out what is between them. If what is left is not a sentence, they are not a pair.')
             + tip('One pair at a time', 'With three or four commas, test each neighboring pair until you find the piece that lifts out.'), 0),
        tech('Matching Marks',
             tip('The mark that opens it closes it', 'Commas with commas, dashes with dashes, parentheses with parentheses. Scan the whole sentence for a dash or an open parenthesis before you read the choices.')
             + tip('One job, one mark', 'Keep a comma next to a parenthesis only when the sentence would need it with the parenthetical piece lifted out.')
             + tip('A single dash is not half a pair', 'One dash by itself works like a colon. Check for a second dash before you treat it as part of a pair.'), 1),
        tech('Pacing',
             tip('Build the habit first', 'There is no need to rush these. Once the lift-out test feels comfortable, try it by eye, without tapping or marking the text.')
             + tip('Trust the test', 'If a choice sounds acceptable but fails the lift-out test or the jump, go with the test. A long piece can make several versions sound fine.'), 2),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, "The Giant's Causeway, a stretch of coastline in Northern Ireland made up of about 40,000 basalt ___ formed by volcanic activity more than fifty million years ago.",
                ['columns, was', 'columns was', 'columns, being', 'columns; was'], 0,
                "A comma opens the renaming phrase after <em>Causeway</em>, so a comma closes it. Jump the gap: <em>The Giant's Causeway was formed by volcanic activity...</em>")
    e2 = exit_q(2, "The town's founder (a surveyor who had never planned to stay ___ out the main street in a single afternoon.",
                ['there), laid', 'there, laid', 'there) laid', 'there{--}laid'], 2,
                "An open parenthesis follows <em>founder</em>, so the piece closes with a parenthesis. Lift it out: <em>The town's founder laid out the main street in a single afternoon.</em> Nothing there calls for a comma.")
    e3 = exit_q(3, 'When the bell rang, the students packed their ___ the hallway filled within seconds.',
                ['bags,', 'bags, and', 'bags', 'bags; and'], 1,
                'Test the pair. With a comma alone after <em>bags</em>, lifting out what is between the two commas leaves no sentence, so they are not a pair. The blank joins two sentences, and comma + <em>and</em> is the stop that works.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the answer choices differ only in their commas. Make it an if-then. (Shape: <span style="white-space:nowrap;">"If a piece lifts out, I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<details style="margin-top:10px;font-size:14px;"><summary style="cursor:pointer;font-weight:600;color:var(--green-dark);">See a sample takeaway</summary><p style="margin:6px 0 0;">If a piece lifts out and leaves a complete sentence, I mark both of its ends with the same mark (one mark if the piece starts or ends the sentence). If it does not lift out, I leave it with no commas.</p></details>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('<strong>Commas 2</strong>, the next sheet in this series, covers the pieces a sentence needs: names, titles, and parts that start with <em>that</em> or <em>who</em>. ' + ext(C2, 'Open SAT Grammar 4: Commas 2'), 'font-size:14px;')
             + p('After all three comma sheets, the <strong>The Whole Series</strong> tab of Commas 3 reviews every comma job in one table. ' + ext(C3, 'Open SAT Grammar 5: Commas 3'), 'font-size:14px;')
             + p('For the comma between two chunks of a sentence, review ' + ext(G2, 'SAT Grammar 2: Sentence Boundaries') + ' For transition words such as <em>however</em>, review ' + ext(G1, 'SAT Grammar 1: Transitions'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'lift': tab_lift(), 'ends': tab_ends(), 'after': tab_after(), 'pair': tab_pair(), 'marks': tab_marks(),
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
TAG_SOURCE = 'sat-grammar-commas-extra-information'
TAG_DIFFICULTY = {
    'hard': 'P5 P12 P14 P18',
}
TAGS = {
    'L1': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L2': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.')}),
    'L3': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L4': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"being" is not a real verb, and the subject needs one after the gap.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L5': ('extra-info-jump-the-gap', {'B': ('form.no-real-verb', '"cutting" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.'), 'D': ('form', 'Adds a second subject after the gap; the sentence already has its subject.')}),
    'L6': ('extra-info-jump-the-gap', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.'), 'C': ('form', 'Adds a second subject after the gap; the sentence already has its subject.')}),
    'L7': ('extra-info-jump-the-gap', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.')}),
    'L8': ('extra-info-test-the-pair', {'A': ('boundary.comma-splice', 'Only a comma sits between the two full sentences.'), 'B': ('boundary.run-on', 'Nothing separates the two full sentences.'), 'D': ('boundary', '"which" here leaves the second part with no place in the sentence; the two full sentences need a stop or a FANBOYS word.')}),
    'L9': ('extra-info-test-the-pair', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('form.no-real-verb', '"carrying" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L10': ('dash-pair-like-commas', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L11': ('comma-one-job-one-mark', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.comma-no-job', 'The closing parenthesis already does the job; a comma after it has none.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'L12': ('comma-with-its-own-job', {'A': ('boundary.fanboys-without-comma', 'The FANBOYS word joins two full sentences, so a comma goes before it.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.extra-joining-word', 'A semicolon and a FANBOYS word together are one joining word too many.')}),
    'L13': ('dash-pair-like-commas', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'skD1': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"being" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.'), 'D': ('form', 'Adds a second subject after the gap; the sentence already has its subject.')}),
    'skD2': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"protecting" is not a real verb, and the subject needs one after the gap.'), 'B': ('form', 'Adds a second subject after the gap; the sentence already has its subject.'), 'D': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.')}),
    'skD3': ('extra-info-jump-the-gap', {'B': ('form.no-real-verb', '"migrating" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.'), 'D': ('form', 'Adds a second subject after the gap; the sentence already has its subject.')}),
    'skD4': ('extra-info-jump-the-gap', {'A': ('form.extra-verb', 'The sentence already has its verb; this adds a second one where the list or phrase goes on.'), 'B': ('form', 'After the gap the list goes on; it needs "and", not a verb form.'), 'C': ('form.extra-verb', 'The sentence already has its verb; this adds a second one where the list or phrase goes on.')}),
    'skD5': ('extra-info-jump-the-gap', {'A': ('form.extra-verb', 'The sentence already has its verb; this adds a second one where the list or phrase goes on.'), 'C': ('form', 'After the gap the sentence needs "as"; "being" adds a verb form it does not need.'), 'D': ('form.extra-verb', 'The sentence already has its verb (chose); "she is" adds a second subject and verb.', 'alt:boundary.comma-splice')}),
    'skD6': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"developed" alone is a describing piece here; the sentence needs "was developed".'), 'B': ('form.no-real-verb', '"being developed" is not a real verb, and the subject needs one after the gap.'), 'D': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.')}),
    'P1': ('extra-info-two-marks-or-none', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('form.no-real-verb', '"being" is not a real verb, and the subject needs one after the gap.')}),
    'P2': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P3': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"traveling" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.extra-joining-word', 'After the gap the sentence needs only its verb; "and" is one joining word too many.'), 'D': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.')}),
    'P4': ('extra-info-marks-match', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P5': ('extra-info-test-the-pair', {'A': ('boundary.comma-splice', 'Only a comma sits between the two full sentences.'), 'B': ('boundary.run-on', 'Nothing separates the two full sentences.'), 'C': ('boundary', '"which" here leaves the second part with no place in the sentence; the two full sentences need a stop or a FANBOYS word.')}),
    'P6': ('extra-info-two-marks-or-none', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.extra-info-marks-missing', 'The comment "organizers say" is extra and needs a comma on both sides.')}),
    'P7': ('extra-info-jump-the-gap', {'A': ('form', 'Adds a second subject after the gap; the sentence already has its subject.'), 'B': ('form.no-real-verb', '"involving" is not a real verb, and the subject needs one after the gap.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.')}),
    'P8': ('comma-one-job-one-mark', {'A': ('boundary.comma-no-job', 'The closing parenthesis already does the job; a comma after it has none.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P9': ('extra-info-test-the-pair', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'B': ('form.no-real-verb', '"lighting" is not a real verb, and the subject needs one after the gap.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P10': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.')}),
    'P11': ('extra-info-jump-the-gap', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.')}),
    'P12': ('comma-with-its-own-job', {'A': ('boundary.fanboys-without-comma', 'The FANBOYS word joins two full sentences, so a comma goes before it.'), 'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-joining-word', 'A semicolon and a FANBOYS word together are one joining word too many.')}),
    'P13': ('extra-info-two-marks-or-none', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('form.no-real-verb', '"uncovering" is not a real verb, and the subject needs one after the gap.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P14': ('extra-info-test-the-pair', {'A': ('boundary.opener-comma-missing', 'No comma closes the opener "Although ... apart".'), 'C': ('boundary.fragment', 'The semicolon leaves the opener standing alone as a fragment.'), 'D': ('boundary.fragment', 'The period leaves the opener standing alone as a fragment.')}),
    'P15': ('extra-info-jump-the-gap', {'A': ('form.no-real-verb', '"serving" is not a real verb, and the subject needs one after the gap.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P16': ('extra-info-marks-match', {'A': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P17': ('extra-info-at-end', {'A': ('boundary', 'A semicolon needs a full sentence on both sides; "a practice that ..." is not one.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece at the end needs its comma.'), 'C': ('boundary.fragment', 'The period cuts off a piece that is not a full sentence.')}),
    'P18': ('extra-info-test-the-pair', {'A': ('form.no-real-verb', '"resting" is not a real verb, and the subject needs one after the gap.'), 'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P19': ('extra-info-marks-match', {'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'C': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'P20': ('extra-info-two-marks-or-none', {'A': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('form.no-real-verb', '"reaching" is not a real verb, and the subject needs one after the gap.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'E1': ('extra-info-two-marks-or-none', {'B': ('boundary.extra-info-marks-missing', 'The extra piece needs a mark on both sides.'), 'C': ('form.no-real-verb', '"being" is not a real verb, and the subject needs one after the gap.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'E2': ('comma-one-job-one-mark', {'A': ('boundary.comma-no-job', 'The closing parenthesis already does the job; a comma after it has none.'), 'B': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.'), 'D': ('boundary.marks-do-not-match', 'Opens the extra piece with one mark and closes it with another.')}),
    'E3': ('extra-info-test-the-pair', {'A': ('boundary.comma-splice', 'Only a comma sits between the two full sentences.'), 'C': ('boundary.run-on', 'Nothing separates the two full sentences.'), 'D': ('boundary.extra-joining-word', 'A semicolon and a FANBOYS word together are one joining word too many.')}),
    'skA1': 'extra-info-lifts-out',
    'skA2': 'extra-info-lifts-out',
    'skA3': 'extra-info-lifts-out',
    'skA4': 'extra-info-lifts-out',
    'skA5': 'extra-info-lifts-out',
    'skA6': 'extra-info-lifts-out',
    'skB1': 'extra-info-two-marks-or-none',
    'skB2': 'extra-info-two-marks-or-none',
    'skB3': 'extra-info-two-marks-or-none',
    'skB4': 'extra-info-two-marks-or-none',
    'skB5': 'extra-info-two-marks-or-none',
    'skB6': 'extra-info-two-marks-or-none',
    'skB7': 'extra-info-two-marks-or-none',
    'skB8': 'extra-info-two-marks-or-none',
    'skC1': 'extra-info-test-the-pair',
    'skC2': 'extra-info-test-the-pair',
    'skC3': 'extra-info-test-the-pair',
    'skC4': 'extra-info-test-the-pair',
    'skC5': 'extra-info-test-the-pair',
    'skC6': 'extra-info-test-the-pair',
}
# ---------------------------------------------------------------- END OF TAGS
