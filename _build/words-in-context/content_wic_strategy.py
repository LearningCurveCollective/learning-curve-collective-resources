"""SAT Words in Context: Strategy. Content only.

Every text and question here is original to Learning Curve Collective. The people, places and studies in the
texts are invented for practice. Fix content here and rebuild. Do not hand-edit the generated HTML.

The answer choices on this sheet avoid the 120 study words of SAT Words in Context Sets 1 to 3, and no SAT-level
choice is used twice. verify_wic.py checks both, along with every key, clue and explanation.
"""
from wic_lib import *

TITLE = 'SAT Words in Context: Strategy'
FILE = 'SAT-Words-in-Context-Strategy.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Words in Context &bull; Strategy'
TIME = 1200
SAME, SO, SWITCH, MEAN = 'Same', 'So', 'Switch', 'More than one meaning'
SKILL_ORDER = [SAME, SO, SWITCH, MEAN]
NEAR, FAR = 'Clue in the same sentence', 'Clue in another sentence'
SAT = SITE + 'test-prep/sat/'
W1 = SAT + 'SAT-Words-in-Context-1-Words-1-40.html'
W2 = SAT + 'SAT-Words-in-Context-2-Words-41-80.html'
W3 = SAT + 'SAT-Words-in-Context-3-Words-81-120.html'
G1 = SAT + 'SAT-Grammar-1-Transitions.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('clue', 'Find the Clue', 'techniques'), ('own', 'Say Your Own Word', 'techniques'),
               ('match', 'Match and Reread', 'techniques'), ('unknown', 'Words You Do Not Know', 'techniques'),
               ('meaning', 'More Than One Meaning', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

DIR = [SAME, SO, SWITCH]
PN = ['Positive', 'Negative']


# ---------------------------------------------------------------------- small helpers
def ext(url, label):
    return '<a href="%s" target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;">%s &#8594;</a>' % (url, label)


def rule(n, star, name, lead, tab, tablabel):
    return ('<div class="ref-rule%s"><div class="ref-rule-line"><span class="rtag">%sRule %d</span><span class="rname">%s</span></div>'
            '<p class="ref-lead">%s <span class="rule-go">%s</span></p></div>'
            % (' ess' if star else '', '<span class="star">&#9733;</span>' if star else '', n, ty(name), ty(lead), tablink(tab, 'See ' + tablabel)))


def two(lh, lbody, rh, rbody):
    def box(h, b):
        return '<div class="highlight-box" style="margin:0;"><p style="margin:0 0 6px;"><strong>%s</strong></p>%s</div>' % (ty(h), b)
    return '<div class="two-col">%s%s</div>' % (box(lh, lbody), box(rh, rbody))


def small(s):
    return p(s, 'margin:0;font-size:14px;')


def steps(items):
    colors = ['#5E6C39', '#DDA25E', '#8B5E3C', '#5E6C39', '#DDA25E']
    return '<div class="beast-row wic-steps">' + ''.join(
        '<div class="beast-tile" style="border-color:%s;"><div class="beast-letter" style="background:%s;">%d</div>'
        '<div class="beast-name">%s</div><div class="beast-desc">%s</div></div>' % (colors[i], colors[i], i + 1, ty(h), ty(b))
        for i, (h, b) in enumerate(items)) + '</div>'


def notes(clue_note, mine):
    return ('<div class="wic-notes"><span class="wic-k">Clue</span><span>%s</span><span class="wic-k">Your word</span><span>%s</span></div>'
            % (ty(clue_note), ty(mine)))


def hl(s):
    return '<span class="hl">%s</span>' % s


def sig(s):
    return '<span class="tword">%s</span>' % s


def yw(s):
    return '<span class="yw">%s</span>' % s


def expl(clue, link, mine, key, meaning, rest):
    """One shape for every explanation: the clue (word for word), a plain word, the answer and what it means, then the other choices."""
    return ('<strong>Clue:</strong> <em>%s</em>%s <strong>Your word:</strong> <em>%s</em>. <strong>%s</strong> means %s. %s'
            % (clue, link, mine, key.capitalize(), meaning, rest))


def mexpl(clue, mine, key, rest):
    return ('<strong>Clue:</strong> <em>%s</em>. <strong>Your word:</strong> <em>%s</em>. The closest choice is <strong>%s</strong>. %s'
            % (clue, mine, key, rest))


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Your word first, then theirs',
             'Keep the choices covered until you have put a plain word of your own in the blank.', 'own', 'Say Your Own Word'),
        rule(2, True, 'The text holds the clue',
             'Some words in the text say what the blank means. Find them before you look at the choices.', 'clue', 'Find the Clue'),
        rule(3, True, 'Signal words set the direction',
             '<em>Same</em> words keep going, <em>So</em> words show a cause or a result, and <em>Switch</em> words turn the meaning around.', 'clue', 'Find the Clue'),
        rule(4, True, 'Match the clue, not the topic',
             'A choice can belong to the subject of the text and still be out. Keep the choice that matches your word.', 'match', 'Match and Reread'),
        rule(5, False, 'An unfamiliar word stays in until you can rule it out',
             'Cross out the choices you know do not fit. If one you know matches, choose it. If none does, choose the word you do not know.', 'unknown', 'Words You Do Not Know'),
        rule(6, False, 'A familiar word can have a less familiar meaning',
             'When a question underlines a word, treat that word as a blank and let the text tell you which meaning is in use.', 'meaning', 'More Than One Meaning'),
    ])


def tab_gameplan():
    demo = predict('tiG1', 'Early maps of the ocean floor were ___: they showed only a few depth readings, taken miles apart, and left most of the seabed blank.',
                   ['vivid', 'rudimentary', 'exhaustive', 'erroneous'], 'rudimentary',
                   'The clue follows the colon: <em>only a few depth readings</em> and <em>most of the seabed blank</em>. A plain word is <em>basic</em> or <em>incomplete</em>, and <strong>rudimentary</strong> means basic and not yet developed.',
                   'they showed only a few depth readings', 'basic',
                   notes={'vivid': '<em>Vivid</em> means bright and full of detail. These maps had very little detail.',
                          'exhaustive': '<em>Exhaustive</em> means covering everything, which is the opposite of the clue.',
                          'erroneous': '<em>Erroneous</em> means mistaken. The text says the maps showed very little. It does not say that what they showed was a mistake.'})
    return ''.join([
        sec(1, 'What a Words in Context Question Asks'),
        card(p('A Words in Context question gives you a short text and asks about one word in it. Most of these questions leave a blank and ask: <em>Which choice completes the text with the most logical and precise word or phrase?</em> A few underline a word and ask what it <em>most nearly means</em> as used in the text.')
             + p('Either way, the text decides the answer. <strong>Logical</strong> means the word fits what the rest of the text says. <strong>Precise</strong> means it is the word a careful writer would use in that spot. You do not have to know every word in the choices to answer well. You need a way to work out what the blank has to mean.')
             + p('This sheet teaches that method. The three Words in Context sets give you 120 words to study and 120 more questions to practice it on. None of the answer choices on this sheet repeats one of those 120 study words, so the practice here is new.')
             + p(ext(W1, 'Open Words in Context: Set 1') + ' ' + ext(W2, 'Set 2') + ' ' + ext(W3, 'Set 3'), 'margin-bottom:0;')),
        sec(2, 'Why You Read the Choices Last'),
        card(p('Each of the four choices is a real word, and each can sound reasonable if you try it in the blank before you know what the blank needs. So the method starts with the text, not with the choices.')
             + p('Try it here. Read the text, type a word of your own for the blank, and then look at the choices.', 'margin:0;') + demo
             + hbox(p('<strong>Your word first, then theirs.</strong> Once you have a word of your own, you are matching the choices against one idea. You are no longer testing four words to see which one sounds best.', 'margin:0;')), green=True),
        sec(3, 'The Method: Five Steps'),
        card(p('Five steps, in the order you make them.')
             + steps([('Cover the choices', 'Do not read them yet. Use your hand, or keep them below the edge of the screen.'),
                      ('Find the clue', 'Read the whole text and say <em>something</em> for the blank. Find the words that tell you what the blank means.'),
                      ('Say your own word', 'Put a plain word or phrase of your own in the blank. If no word comes, decide whether the blank is positive or negative.'),
                      ('Match', 'Now read the choices. Keep the one closest to your word and cross out the others.'),
                      ('Reread', 'Read the text once more with your answer in the blank. It should say what the clue says.')])
             + p('The tabs follow the steps. <strong>Find the Clue</strong> covers steps 1 and 2. <strong>Say Your Own Word</strong> covers step 3. <strong>Match and Reread</strong> covers steps 4 and 5. <strong>Words You Do Not Know</strong> shows how the method works when a choice is unfamiliar, and <strong>More Than One Meaning</strong> covers the questions that underline a word.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then find the clue before you read the choices, and check that your answer fits the whole text.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(4, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> On the SAT, Words in Context questions belong to the Craft and Structure part of Reading and Writing. If you have worked through SAT Grammar 1, you will recognize Same, So and Switch: the three families of transition words also tell you which way a clue points. ' + ext(G1, 'Open SAT Grammar 1: Transitions')),
    ])


# ====================================================================== FIND THE CLUE
def tab_clue():
    K = 'Same, So, or Switch?'
    we = wq('Many visitors expect the desert preserve to be ___, but rangers have counted more than four hundred species of plants and animals along a single trail.',
            ['teeming', 'barren', 'scorching', 'remote'], 'barren', 'Clue worked example', 'Switch',
            'more than four hundred species of plants and animals', 'empty of life')
    taps = ''.join([
        tapclue('tiC1', ['When the play opened at the Grand Theater last spring,', 'its first reviews were ___:', 'critics praised the acting, the staging and the script.'], 2,
                'The colon points the same way, and <em>praised</em> tells you what the reviews were like.', 'very positive',
                {0: 'That part tells you when and where the play opened. It says nothing about the reviews.',
                 1: 'That part holds the blank. Look for the words that describe the reviews.'}),
        tapclue('tiC2', ['In 2019, the botanist Imani Reyes set out to study a moss', 'that most field guides describe as ___.', 'She found it on only two hillsides in the entire country.'], 2,
                'A plant found on only two hillsides is hard to find. The clue is in the next sentence, not beside the blank.', 'rare',
                {0: 'That part tells you who studied the moss and when. It does not describe the moss.',
                 1: 'That part holds the blank. Read on for the words that describe the moss.'}),
        tapclue('tiC3', ['The trail up the north ridge is steep and rocky.', 'The path along the lake, however, is ___,', 'and it begins at the same parking area.'], 0,
                '<em>However</em> is a Switch word, so the blank is the opposite of <em>steep and rocky</em>.', 'flat and easy',
                {1: 'That part holds the blank and the signal word <em>however</em>. The signal tells you to look back for something to turn around.',
                 2: 'That part tells you where the path starts, not what it is like.'}),
    ])
    drills = ''.join([
        quick('tiS1', 'The soup was ___; ' + sig('indeed') + ', two guests asked for the recipe.', DIR, SAME,
              '<em>Indeed</em> keeps going in the same direction. Guests who ask for the recipe liked the soup, so the blank is something like <em>very good</em>.', K,
              qtext='The soup was ___; indeed, two guests asked for the recipe.'),
        quick('tiS2', sig('Despite') + ' its ___ appearance, the old ferry passed every safety inspection.', DIR, SWITCH,
              '<em>Despite</em> turns the meaning around. The ferry is safe, so its appearance suggests the opposite: something like <em>worn out</em>.', K,
              qtext='Despite its ___ appearance, the old ferry passed every safety inspection.'),
        quick('tiS3', sig('Because') + ' the river had ___, the lower streets of the town were under water by morning.', DIR, SO,
              '<em>Because</em> gives a cause. Flooded streets are the result, so the river had <em>risen</em>.', K,
              qtext='Because the river had ___, the lower streets of the town were under water by morning.'),
        quick('tiS4', sig('Rather than') + ' ___ the old barn, the family repaired its roof and turned it into a workshop.', DIR, SWITCH,
              '<em>Rather than</em> sets the blank against what the family did. They kept the barn, so the blank is something like <em>tear down</em>.', K,
              qtext='Rather than ___ the old barn, the family repaired its roof and turned it into a workshop.'),
    ])
    return ''.join([
        sec(1, 'The Text Tells You What the Blank Means'),
        card(p('Each question has a single best answer, so the text has to give you a reason to choose it. Somewhere in the text, other words describe the same thing as the blank, or describe its opposite. Those words are the clue.')
             + txt('Although the two rivers begin on the same mountain, their paths soon ___: ' + hl('one turns north toward the plains, and the other runs south to the sea') + '.')
             + notes('The highlighted words say what the two paths do.', '<em>split apart</em>')
             + p('Two habits make the clue easier to find.')
             + tells([
                 ('Read around the blank', 'Read the whole text and say <em>something</em> where the blank is: <em>their paths soon something</em>. You are reading to learn what the text says, not to pick a word yet.'),
                 ('Ask what you know about the blank', 'Which words describe the same person, thing or action as the blank? Highlight them. The Practice Section on this sheet has a highlighter for this.'),
             ])),
        sec(2, 'Three Directions: Same, So, Switch'),
        card(p('A clue points in one of three directions. Small signal words tell you which.')
             + tells([
                 ('Same: the clue restates the blank', 'The clue says the same idea in other words, explains it, or gives an example.<br><em>Signals:</em> a colon, <em>and</em>, <em>also</em>, <em>indeed</em>, <em>in fact</em>, <em>for example</em>, <em>that is</em>.<br><em>The essay is ___: every paragraph is short and plainly worded.</em><br>Your word: <em>short and clear</em>.'),
                 ('So: a cause and its result', 'The blank is the cause or the result of something the text states.<br><em>Signals:</em> <em>because</em>, <em>since</em>, <em>so</em>, <em>therefore</em>, <em>as a result</em>, <em>led to</em>.<br><em>Because the bridge was closed, traffic downtown ___.</em><br>Your word: <em>got worse</em>.'),
                 ('Switch: the clue is the opposite', 'The blank is the opposite of what the clue says.<br><em>Signals:</em> <em>but</em>, <em>although</em>, <em>however</em>, <em>yet</em>, <em>despite</em>, <em>unlike</em>, <em>rather than</em>, <em>far from</em>.<br><em>Unlike the first exam, which was long and difficult, the second was ___.</em><br>Your word: <em>short and easy</em>.'),
             ], 3)
             + hbox(p('<strong>The check:</strong> find the signal word nearest the blank and name its direction before you choose your word. Missing a Switch word is an easy way to end up with the opposite of the answer.', 'margin:0;')), green=True),
        tech('The Clue Can Be in Another Sentence', label('Concept')
             + p('The clue is often right beside the blank, but not every time. If the sentence with the blank does not tell you enough, read one sentence before it and one sentence after it.')
             + txt("The archive's oldest letters are ___. " + hl('Staff turn each page with padded tools') + ', and visitors may view the letters only through glass.')
             + p('The first sentence alone could end many ways: <em>valuable</em>, <em>famous</em>, <em>hard to read</em>. The second sentence settles it. Pages that need padded tools are <em>easily damaged</em>.', 'margin-bottom:0;'), 0),
        tech('Count the Turns', label('Concept')
             + p('A negative word such as <em>not</em>, <em>never</em>, <em>hardly</em>, <em>without</em> or <em>lack</em> turns the meaning around, just as a Switch word does. Two turns bring you back to where you started.')
             + txt('The plan was not without ___: it would cost twice as much as the road it replaced.')
             + p('<em>Not without</em> means <em>with</em>. The clue after the colon is a cost, so the plan had <em>problems</em>. Read slowly when two negative words sit close together.', 'margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>1. Cover the choices.</strong> Read the text and say <em>something</em> for the blank: <em>Many visitors expect the desert preserve to be something, but rangers have counted more than four hundred species...</em>')
            + p('<strong>2. Find the clue.</strong> The words that describe the preserve are <em>more than four hundred species of plants and animals</em>. The signal word is <em>but</em>, a Switch word, so the blank is the opposite of the clue.')
            + p('<strong>3. Say your own word.</strong> The opposite of full of living things: <em>empty</em>, or <em>lifeless</em>.')
            + p('<strong>4. Match.</strong> <strong>Barren</strong> means empty of life. <em>Teeming</em> means full of life: it matches the clue itself, so it points the other way. <em>Scorching</em> and <em>remote</em> are things a desert can be, but the clue is about how much life there is.')
            + p('<strong>5. Reread.</strong> <em>Many visitors expect the desert preserve to be barren, but rangers have counted more than four hundred species of plants and animals along a single trail.</em> The two halves now contrast, as <em>but</em> says they should.')), 2),
        tech('Try It: Tap the Clue', label('Try It')
             + p('Tap the part of each text that tells you what the blank means. If you tap a different part, the feedback says what that part is doing.') + taps, 0),
        tech('Try It: Same, So, or Switch?', label('Try It')
             + p('The signal word is marked in gold. Decide which way it points.') + drills, 1),
    ])


# ====================================================================== SAY YOUR OWN WORD
def tab_own():
    K = 'Positive or negative?'
    we = wq("Dr. Amara Osei's first paper on bird migration drew little notice. Her second, however, was ___: within a year, more than two hundred other researchers had cited it in their own work.",
            ['overlooked', 'lengthy', 'influential', 'preliminary'], 'influential', 'Own word worked example', 'Switch, then Same',
            'more than two hundred other researchers had cited it in their own work', 'widely noticed')
    preds = ''.join([
        predict('tiO1', 'The earliest bowls the glassblower made were thick and plain. Over the years her work grew more ___, and her latest pieces have walls as thin as paper.',
                ['sturdy', 'affordable', 'delicate', 'traditional'], 'delicate',
                'The clue is <em>walls as thin as paper</em>, set against bowls that were <em>thick and plain</em>. A plain word is <em>fine</em>, and <strong>delicate</strong> means fine and easily broken.',
                'her latest pieces have walls as thin as paper', 'fine',
                notes={'sturdy': '<em>Sturdy</em> describes the early bowls, which were thick. The blank describes what her work became.',
                       'affordable': 'Nothing in the text is about what the bowls cost.',
                       'traditional': 'The text does not compare her work with older styles. It describes thick walls and thin ones.'}),
        predict('tiO2', 'The storm caused less damage than forecasters had feared. Winds that were expected to topple trees and power lines instead ___ before reaching the coast, and by evening the rain had stopped.',
                ['intensified', 'howled', 'subsided', 'circulated'], 'subsided',
                'The clue is <em>less damage than forecasters had feared</em>, and <em>instead</em> sets the blank against winds that could topple trees. A plain word is <em>died down</em>, and <strong>subsided</strong> means became weaker.',
                'The storm caused less damage than forecasters had feared', 'died down',
                notes={'intensified': '<em>Intensified</em> means grew stronger. That is what forecasters feared, and <em>instead</em> tells you the opposite happened.',
                       'howled': '<em>Howled</em> is a word about wind, so it fits the topic. It does not explain why the damage was small.',
                       'circulated': '<em>Circulated</em> means moved around. Winds that kept moving would not explain the small amount of damage.'}),
    ])
    drills = ''.join([
        quick('tiP1', "The judges called the young pianist's performance ___ and awarded her first prize.", PN, 'Positive',
              'First prize is good news, and <em>and</em> keeps going the same way. The blank is something like <em>excellent</em>.', K),
        quick('tiP2', 'The bridge was declared ___ and closed to all traffic until it could be rebuilt.', PN, 'Negative',
              'A bridge that is closed and has to be rebuilt has something badly out of order. The blank is something like <em>unsafe</em>.', K),
        quick('tiP3', "Although the hotel's lobby is ___, its rooms are clean, quiet and comfortable.", PN, 'Negative',
              '<em>Although</em> is a Switch word. The rooms are praised, so the lobby is the opposite: something like <em>shabby</em>.', K),
        quick('tiP4', "Critics who had found the author's first book dull were surprised by how ___ her second one was.", PN, 'Positive',
              'The critics were surprised, so the second book was the opposite of <em>dull</em>: something like <em>lively</em>.', K),
    ])
    return ''.join([
        sec(1, 'Your Word First, Then Theirs'),
        card(p('Once you have the clue, put a word of your own in the blank before you look at the choices. It does not have to be an impressive word. <em>Good</em>, <em>bad</em>, <em>grew</em>, <em>shrank</em>, <em>hard to see</em>: plain words like these are enough to sort four choices.')
             + two('Build it from the clue',
                   txt('The first reviews were ___: critics ' + hl('praised') + ' the acting, the staging and the script.')
                   + small('Reuse the clue. The reviews were <em>full of praise</em>.'),
                   'A phrase is fine',
                   txt('Mail reaches the village ' + hl('only twice a month') + ', so news from the capital arrives ___.')
                   + small('<em>Late</em> works. So does <em>long after it happens</em>. A short phrase can say more than a single word.'))
             + hbox(p('<strong>Why it helps:</strong> if you read the choices first, you end up testing four words, and each can sound acceptable on its own. With a word of your own ready, you check each choice against one idea.', 'margin:0;'))),
        tech('When No Word Comes: Positive or Negative', label('Concept')
             + p('Sometimes you understand the text and still cannot think of a word. Decide whether the blank is positive or negative. That alone can remove one or two choices.')
             + txt("Despite the team's ___ start to the season, it finished in first place.")
             + p('<em>Despite</em> is a Switch word, and first place is good news. So the start was something negative, such as <em>poor</em> or <em>slow</em>. A positive choice is out.')
             + idea('<strong>Some blanks are neutral.</strong> A word such as <em>described</em> or <em>measured</em> neither praises nor criticizes. If the text gives you no feeling either way, go by the meaning of the clue.'), 0),
        tech('Keep Your Word the Same Size as the Clue', label('Concept')
             + p('Your word should say as much as the clue says and no more.')
             + two('The clue is mild',
                   txt('Ticket sales ' + hl('dipped slightly') + ' in March.')
                   + small('Your word: <em>dropped a little</em>. A choice that means <em>collapsed</em> goes too far.'),
                   'The clue is strong',
                   txt(hl('Not one ticket') + ' was sold in March.')
                   + small('Your word: <em>stopped completely</em>. A choice that means <em>slowed</em> does not go far enough.')), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>1. Cover the choices.</strong> Read around the blank: <em>Her second, however, was something: within a year, more than two hundred other researchers had cited it in their own work.</em>')
            + p('<strong>2. Find the clue.</strong> Two clues agree. <em>However</em> is a Switch word, so the second paper is the opposite of one that <em>drew little notice</em>. The colon points the same way as what follows it: <em>more than two hundred other researchers had cited it in their own work</em>.')
            + p('<strong>3. Say your own word.</strong> <em>Widely noticed</em>, or <em>important to other researchers</em>.')
            + p('<strong>4. Match.</strong> <strong>Influential</strong> means having a strong effect on others. <em>Overlooked</em> describes the first paper, so it points the other way. <em>Lengthy</em> and <em>preliminary</em> are things a paper can be, but the clue is about how other researchers responded.')
            + p('<strong>5. Reread.</strong> <em>Her second, however, was influential: within a year, more than two hundred other researchers had cited it in their own work.</em> The text agrees with itself.')), 2),
        tech('Try It: Your Word, Then the Choices', label('Try It')
             + p('Type a word or a short phrase of your own, then press <em>Show the choices</em>. Your word is not graded. It is there so you have something to match against.') + preds, 0),
        tech('Try It: Positive or Negative?', label('Try It')
             + p('No choices here. Decide whether the blank needs a positive word or a negative one.') + drills, 1),
    ])


# ====================================================================== MATCH AND REREAD
def tab_match():
    we = wq("When the city replaced its buses' paper tickets with a phone app, officials expected riders to welcome the change. Many older riders, however, found the app ___: its menus were crowded, its text was tiny, and buying a single ticket took six separate steps.",
            ['convenient', 'digital', 'dangerous', 'cumbersome'], 'cumbersome', 'Match worked example', 'Three kinds of choice that do not match',
            'buying a single ticket took six separate steps', 'hard to use')
    t1 = wq("The valley's farmers once grew a dozen kinds of wheat. Today nearly all of them plant a single variety, and agricultural scientists worry that this ___ crop could be wiped out by one disease.",
            ['uniform', 'diverse', 'fertile', 'ancient'], 'uniform', 'Match try it 1', 'Topic word and opposite',
            'nearly all of them plant a single variety', 'all the same')
    t2 = wq('After the factory installed quieter machines, complaints from nearby residents ___: the city received about half as many calls as it had the year before.',
            ['ceased', 'multiplied', 'declined', 'resounded'], 'declined', 'Match try it 2', 'Too strong',
            'the city received about half as many calls', 'went down')
    TW = 'Find the twins'
    twins = ''.join([
        quick('tiT1', 'The mountain road is ___ in winter.' + yw('A. treacherous &nbsp; B. scenic &nbsp; C. hazardous &nbsp; D. paved'), ['A and B', 'A and C', 'B and D'], 'A and C',
              '<em>Treacherous</em> and <em>hazardous</em> both mean dangerous. If one fit the text, the other would too, so both go out together. That leaves <em>scenic</em> and <em>paved</em> to check against the clue.', TW,
              qtext='The mountain road is ___ in winter. A. treacherous B. scenic C. hazardous D. paved'),
        quick('tiT2', "The speaker's remarks were ___." + yw('A. heartfelt &nbsp; B. terse &nbsp; C. rambling &nbsp; D. curt'), ['A and C', 'C and D', 'B and D'], 'B and D',
              '<em>Terse</em> and <em>curt</em> both mean very brief. Both go out together. <em>Rambling</em> is their opposite, not their twin.', TW,
              qtext="The speaker's remarks were ___. A. heartfelt B. terse C. rambling D. curt"),
    ])
    MK = 'Match the word'
    matches = ''.join([
        quick('tiK1', 'Your word: ' + sig('got worse'), ['accelerated', 'deteriorated', 'accumulated', 'alternated'], 'deteriorated',
              '<em>Deteriorated</em> means got worse. <em>Accelerated</em> means sped up, <em>accumulated</em> means piled up, and <em>alternated</em> means took turns.', MK, qtext='Your word: got worse'),
        quick('tiK2', 'Your word: ' + sig('praised'), ['audited', 'evicted', 'drafted', 'lauded'], 'lauded',
              '<em>Lauded</em> means praised. <em>Audited</em> means checked the records of, <em>evicted</em> means forced to leave a home, and <em>drafted</em> means wrote a first version of.', MK, qtext='Your word: praised'),
        quick('tiK3', 'Your word: ' + sig('careful with money'), ['frugal', 'lavish', 'feeble', 'frantic'], 'frugal',
              '<em>Frugal</em> means careful with money. <em>Lavish</em> is close to its opposite. <em>Feeble</em> means weak, and <em>frantic</em> means wild with worry.', MK, qtext='Your word: careful with money'),
        quick('tiK4', 'Your word: ' + sig('found everywhere'), ['unanimous', 'ominous', 'ubiquitous', 'ambidextrous'], 'ubiquitous',
              '<em>Ubiquitous</em> means found everywhere. <em>Unanimous</em> means agreed on by everyone, <em>ominous</em> means threatening, and <em>ambidextrous</em> means able to use both hands equally well.', MK, qtext='Your word: found everywhere'),
    ])
    return ''.join([
        sec(1, 'Match Their Words to Yours'),
        card(p('Now uncover the choices and compare each one with your word. Keep a choice that means about the same thing. Cross out a choice that does not. You are matching, not deciding which word sounds best.')
             + p('The choices that do not match tend to fall into a few groups. These are common mistakes. Review them so you know what to check when a choice is tempting.')
             + tells([
                 ('Common mistake 1: the topic word', 'It belongs to the subject of the text but not to the clue. In a text about a volcano, <em>molten</em> fits the topic. It is the answer only if the clue points to it.<br><strong>Check:</strong> does it match your word, or only the subject?'),
                 ('Common mistake 2: the opposite', 'It is about the right idea but points the other way. It is tempting when a Switch word goes unnoticed.<br><strong>Check:</strong> read the signal word again.'),
                 ('Common mistake 3: too strong', 'It goes further than the clue does. The clue says <em>fewer</em>, and the choice says <em>none</em>.<br><strong>Check:</strong> is the choice the same size as the clue?'),
             ], 3)),
        tech('Twins Go Out Together', label('Concept')
             + p('Each question has a single best answer. So if two choices mean about the same thing in the sentence, neither is likely to be the answer, because nothing in the text would favor one over the other.')
             + txt("The new evidence ___ the detective's theory.")
             + '<div class="opt-row"><span><b>A.</b>bolstered</span><span><b>B.</b>undermined</span><span><b>C.</b>reinforced</span><span><b>D.</b>predated</span></div>'
             + p('<em>Bolstered</em> and <em>reinforced</em> both mean <em>made stronger</em>. If one fit, the other would too, so both can go. Two choices are left to check against the clue.')
             + idea('<strong>Check that they really are twins.</strong> Two words can be close in meaning and still differ in strength or in how they are used. Use twins to narrow the choices, then let the clue decide. SAT Grammar 1 uses the same idea for transition words. ' + ext(G1, 'Open SAT Grammar 1: Transitions')), 0),
        tech('Reread With Your Answer In', label('Concept')
             + p('Put your choice in the blank and read the whole text one more time. Check two things.')
             + tells([
                 ('It says what the clue says', 'The text should now agree with itself from start to finish. If a Switch word is there, the two sides should contrast.'),
                 ('It reads as natural English', 'The question asks for the most logical <em>and precise</em> word. A choice can be close in meaning and still not be the word a writer would use there: a price can be <em>steep</em>, but it is not <em>tall</em>.'),
             ]), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>1. Cover the choices.</strong> Read around the blank: <em>Many older riders, however, found the app something: its menus were crowded, its text was tiny, and buying a single ticket took six separate steps.</em>')
            + p('<strong>2. Find the clue.</strong> The colon points the same way as the list after it: crowded menus, tiny text, six steps for one ticket. <em>However</em> also sets these riders against the welcome that officials expected.')
            + p('<strong>3. Say your own word.</strong> <em>Hard to use</em>.')
            + p('<strong>4. Match.</strong> <strong>Cumbersome</strong> means awkward and hard to use. Now name what is off about the other three. <em>Convenient</em> is the opposite: it is what officials expected. <em>Digital</em> is a topic word: an app is digital, but the clue is about how hard it was to use. <em>Dangerous</em> is too strong: six steps are a nuisance, and nothing in the text puts anyone at risk.')
            + p('<strong>5. Reread.</strong> <em>Many older riders, however, found the app cumbersome: its menus were crowded, its text was tiny...</em> The list now explains the word before the colon.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('<strong>Clue:</strong> <em>nearly all of them plant a single variety</em>. <strong>Your word:</strong> <em>all the same</em>. <strong>Uniform</strong> means the same throughout. <em>Diverse</em> is the opposite: it describes the dozen kinds the farmers once grew. <em>Fertile</em> is a topic word about farming, and nothing in the text says the crop is <em>ancient</em>.'))
             + t2 + check(
            p('<strong>Clue:</strong> <em>the city received about half as many calls</em>. <strong>Your word:</strong> <em>went down</em>. <strong>Declined</strong> means went down. <em>Ceased</em> means stopped completely, which is too strong: half of the calls still came in. <em>Multiplied</em> is the opposite, and <em>resounded</em> is a topic word about noise.')), 0),
        tech('Try It: Find the Twins', label('Try It')
             + p('Two of the four choices mean about the same thing. Which two?') + twins, 1),
        tech('Try It: Match the Word', label('Try It')
             + p('Here your own word is given. Pick the choice closest to it.') + matches, 2),
    ])


# ====================================================================== WORDS YOU DO NOT KNOW
def tab_unknown():
    we = wq("The senator's speech was ___: she spoke for nearly two hours, returned to the same three points again and again, and lost most of her audience before she finished.",
            ['verbose', 'brief', 'persuasive', 'humorous'], 'verbose', 'Unknown word worked example', 'None of the known choices matches',
            'she spoke for nearly two hours', 'far too long')
    t1 = wq("The museum's new director is known for being ___: she answers every question from reporters directly, even when the answer is unflattering.",
            ['evasive', 'punctual', 'laconic', 'candid'], 'candid', 'Unknown word try it 1', 'A known choice matches',
            'she answers every question from reporters directly', 'honest and open')
    t2 = wq("The treaty's wording was deliberately ___: each side could read the same sentence and find its own position supported.",
            ['precise', 'equivocal', 'hostile', 'ceremonial'], 'equivocal', 'Unknown word try it 2', 'None of the known choices matches',
            'each side could read the same sentence and find its own position supported', 'open to more than one reading')
    PK = 'Use the parts'
    parts = ''.join([
        quick('tiW1', '<em>Counterproductive</em> most likely means:', ['producing a great deal', 'working against the goal', 'counted twice'], 'working against the goal',
              '<em>Counter-</em> means against, as in <em>counterattack</em>. Something counterproductive works against what you are trying to produce.', PK, qtext='Counterproductive most likely means:'),
        quick('tiW2', '<em>Misconception</em> most likely means:', ['a mistaken idea', 'a missing idea', 'a new idea'], 'a mistaken idea',
              '<em>Mis-</em> means wrongly, as in <em>misspell</em>. A conception is an idea, so a misconception is an idea that is mistaken.', PK, qtext='Misconception most likely means:'),
        quick('tiW3', '<em>Interdependent</em> most likely means:', ['not relying on anyone', 'relying on a leader', 'relying on each other'], 'relying on each other',
              '<em>Inter-</em> means between, as in <em>international</em>. Interdependent things depend on one another.', PK, qtext='Interdependent most likely means:'),
        quick('tiW4', '<em>Invaluable</em> means:', ['worthless', 'extremely valuable', 'not for sale'], 'extremely valuable',
              'Here the parts mislead. Something invaluable is so useful that its value cannot be measured. Word parts give a hint. The text has the final say.', PK, qtext='Invaluable means:'),
    ])
    return ''.join([
        sec(1, 'When a Choice Is Unfamiliar'),
        card(p('Sooner or later a question includes a choice you have not seen before. The method still works, because you can judge the choices you do know.')
             + tells([
                 ('1. Use the method as usual', 'Find the clue and say your own word. This part does not depend on the choices.'),
                 ('2. Cross out what you can', 'Cross out each choice you know that does not match your word.'),
                 ('3. If a choice you know matches, choose it', 'An unfamiliar word is not a better answer because it looks harder.'),
                 ('4. If none of them matches, choose the word you do not know', 'It is the one choice you have not ruled out.'),
             ])
             + hbox(p('<strong>The rule:</strong> an unfamiliar word stays in until you can rule it out. Do not choose it because it looks impressive, and do not cross it out because it looks strange.', 'margin:0;'))),
        tech('Use the Parts of the Word', label('Concept')
             + p('An unfamiliar word is often built from parts you know, or it resembles a word you know.')
             + tells([
                 ('<em>Not</em> or <em>opposite</em>', '<em>un-</em>, <em>in-</em>, <em>im-</em>, <em>ir-</em>, <em>dis-</em>, <em>non-</em><br><em>irreversible</em>: not able to be reversed'),
                 ('<em>Badly</em> or <em>wrongly</em>', '<em>mis-</em>, <em>mal-</em><br><em>malfunction</em>: to work badly'),
                 ('Time and order', '<em>pre-</em> and <em>fore-</em> (before), <em>post-</em> (after), <em>re-</em> (again)<br><em>predate</em>: to come before in time'),
                 ('Position', '<em>inter-</em> (between), <em>sub-</em> (under), <em>trans-</em> (across)<br><em>subterranean</em>: under the ground'),
                 ('<em>Against</em>', '<em>counter-</em>, <em>contra-</em>, <em>anti-</em><br><em>counterattack</em>: an attack made in reply'),
                 ('A relative you know', '<em>elongate</em> contains <em>long</em>.<br><em>revitalize</em> contains <em>vital</em>, as in <em>full of life</em>.'),
             ], 3)
             + idea('<strong>Parts give a hint, not a definition.</strong> Use them to judge whether a word could match your own, then let the clue decide.'), 0),
        tech('A Hard Word in the Text', label('Concept')
             + p('Sometimes the unfamiliar word is in the text, not in the choices. You can usually keep going without it. A text that uses a technical term often explains it right away: look for a comma, a dash, parentheses, or the words <em>or</em>, <em>called</em> and <em>known as</em>.')
             + txt('Crickets produce their song by stridulation, ' + hl('the rubbing of one wing against the other') + '. When a predator is near, the insects ___ their song: they chirp more quietly and less often.')
             + p('You do not need to have seen <em>stridulation</em> before. The text explains it after the comma. The clue for the blank comes after the colon: <em>more quietly and less often</em>. Your word: <em>turn down</em>.', 'margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>1 to 3. Clue and your own word.</strong> The colon points the same way as the list after it: <em>nearly two hours</em>, <em>the same three points again and again</em>, <em>lost most of her audience</em>. Your word: <em>far too long</em>.')
            + p('<strong>4. Match.</strong> Suppose you do not know <em>verbose</em>. Judge the three you do know. <em>Brief</em> is the opposite of your word. <em>Persuasive</em> does not fit a speech that lost its audience. Nothing in the text is funny, so <em>humorous</em> is out.')
            + p('All three choices you know are out, so the answer is the one you could not rule out: <strong>verbose</strong>, which means using more words than needed.')
            + p('<strong>5. Reread.</strong> <em>The senator&rsquo;s speech was verbose: she spoke for nearly two hours...</em> The list explains the word.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('<strong>Clue:</strong> <em>she answers every question from reporters directly</em>. <strong>Your word:</strong> <em>honest and open</em>. <strong>Candid</strong> means honest and direct, so it matches. You can choose it even if <em>laconic</em> is new to you: a choice you know fits, and that is enough. (<em>Laconic</em> means using very few words.) <em>Evasive</em> is the opposite, and <em>punctual</em> means on time.'))
             + t2 + check(
            p('<strong>Clue:</strong> <em>each side could read the same sentence and find its own position supported</em>. <strong>Your word:</strong> <em>open to more than one reading</em>. <em>Precise</em> is the opposite. Nothing in the text is unfriendly (<em>hostile</em>) or about a ceremony (<em>ceremonial</em>). That leaves <strong>equivocal</strong>, which means open to more than one reading. Its parts help: <em>equi-</em> means equal, as in <em>equal voices</em>.')), 0),
        tech('Try It: Use the Parts', label('Try It')
             + p('Use the beginning of each word, or a relative you know, to choose a likely meaning.') + parts, 1),
    ])


# ====================================================================== MORE THAN ONE MEANING
def mean_table():
    rows = [
        ('table', 'a piece of furniture', 'to set aside for later', 'The council <em>tabled</em> the proposal until May.'),
        ('weather', 'rain, wind and sun', 'to come through a hard time', 'The bookstore <em>weathered</em> two floods.'),
        ('champion', 'a winner', 'to fight for', 'She <em>championed</em> the clean-water bill.'),
        ('plastic', 'a material', 'easily shaped', 'Young brains are remarkably <em>plastic</em>.'),
        ('pedestrian', 'a person on foot', 'ordinary and dull', 'The plot was <em>pedestrian</em>.'),
        ('stock', 'goods in a store', 'standard and unoriginal', 'He gave a <em>stock</em> answer.'),
        ('fashion', 'a style of dress', 'to make or shape', 'She <em>fashioned</em> a splint from two branches.'),
        ('want', 'to wish for', 'a lack', 'The crops failed for <em>want</em> of rain.'),
    ]
    head = ''.join('<th>%s</th>' % h for h in ('Word', 'The meaning you know', 'A less familiar meaning', 'Example'))
    body = ''.join('<tr><td style="font-weight:600;color:var(--green-dark);">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % r for r in rows)
    return ('<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin-top:10px;"><table class="data-table mean-table" style="min-width:560px;">'
            '<thead><tr>' + head + '</tr></thead><tbody>' + body + '</tbody></table></div>'
            + p('On a phone, swipe the table sideways to see every column.', 'font-size:12.5px;color:var(--text-medium);margin:8px 0 0;'))


def tab_meaning():
    we = wq('Although the engineers approved the bridge design, several of them <u>harbored</u> doubts about its cost, which they kept to themselves until the final meeting.',
            ['sheltered', 'held', 'shipped', 'announced'], 'held', 'Meaning worked example', 'harbored',
            'which they kept to themselves', 'had', word='harbored')
    t1 = wq("New levees <u>checked</u> the river's spread, and for the first time in a decade the fields on the east bank stayed dry through the spring.",
            ['examined', 'recorded', 'limited', 'confirmed'], 'limited', 'Meaning try it 1', 'checked',
            'the fields on the east bank stayed dry', 'held back', word='checked')
    t2 = wq("The doctor's voice was <u>grave</u> as she explained how much damage the X-ray showed, and the family listened without a word.",
            ['serious', 'loud', 'cheerful', 'hollow'], 'serious', 'Meaning try it 2', 'grave',
            'how much damage the X-ray showed', 'heavy with bad news', word='grave')
    WM = 'Which meaning?'
    drills = ''.join([
        quick('tiV1', 'Over many years, the two scientists ' + sig('cultivated') + ' a friendship through letters.', ['slowly built', 'farmed', 'harvested'], 'slowly built',
              'A friendship that grows through years of letters is built up over time. The farming meaning is the familiar one, and the text borrows the idea of slow growth from it.', WM,
              qtext='Over many years, the two scientists cultivated a friendship through letters.'),
        quick('tiV2', 'After a year in Lima, she had a strong ' + sig('command') + ' of Spanish.', ['order', 'mastery', 'leadership'], 'mastery',
              'A year of living in Lima would leave a person skilled in the language. <em>Command</em> here means control of a skill.', WM,
              qtext='After a year in Lima, she had a strong command of Spanish.'),
        quick('tiV3', 'Drivers should ' + sig('exercise') + ' caution on the mountain road.', ['train', 'use', 'strengthen'], 'use',
              'Caution is something a driver puts to use on a risky road. Nothing here is about a workout.', WM,
              qtext='Drivers should exercise caution on the mountain road.'),
        quick('tiV4', 'The lecture ' + sig('engaged') + ' the students for a full hour.', ['hired', 'promised to marry', 'held the attention of'], 'held the attention of',
              'A lecture cannot hire or marry anyone. It can hold the attention of the people listening.', WM,
              qtext='The lecture engaged the students for a full hour.'),
    ])
    return ''.join([
        sec(1, 'A Familiar Word, a Less Familiar Meaning'),
        card(p('Some questions underline a word in the text and ask: <em>As used in the text, what does the word most nearly mean?</em> The underlined word is usually a common one. That is what makes the question worth care: the word has several meanings, and the first one that comes to mind may not be the one the text is using.')
             + txt('The hikers reached the <u>bank</u> of the river by noon.', 'After the new ferry opened, the town could <u>bank</u> on a busy summer.')
             + p('One word, two meanings: <em>edge</em> in the first sentence and <em>count</em> in the second. Only the text can tell you which is meant.')
             + hbox(p('<strong>The method: treat the underlined word as a blank.</strong> Read around it, find the clue, say your own word, and then match. Finish by reading the text with your choice in place of the underlined word.', 'margin:0;')), green=True),
        tech('Common Words With a Second Meaning', label('Concept')
             + p('These familiar words are often used in a less familiar way. The list is not for memorizing. It is here to show how far a second meaning can be from the first.')
             + mean_table()
             + idea('<strong>This helps with blanks too.</strong> A common word among the choices can be the answer in its less familiar meaning. If a council puts off a vote, it has <em>tabled</em> the vote.'), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>1. Treat the word as a blank.</strong> <em>Although the engineers approved the bridge design, several of them something doubts about its cost, which they kept to themselves until the final meeting.</em>')
            + p('<strong>2. Find the clue.</strong> The doubts are something the engineers <em>kept to themselves</em>.')
            + p('<strong>3. Say your own word.</strong> They <em>had</em> doubts, quietly.')
            + p('<strong>4. Match.</strong> <strong>Held</strong> is the closest. <em>Sheltered</em> comes from the familiar meaning of <em>harbor</em>, a safe place for ships, and so does <em>shipped</em>. <em>Announced</em> is the opposite of keeping doubts to yourself.')
            + p('<strong>5. Reread.</strong> <em>Although the engineers approved the bridge design, several of them held doubts about its cost, which they kept to themselves until the final meeting.</em> The sentence means what it meant before.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('<strong>Clue:</strong> <em>the fields on the east bank stayed dry</em>. <strong>Your word:</strong> <em>held back</em>. The closest choice is <strong>limited</strong>. <em>Examined</em>, <em>recorded</em> and <em>confirmed</em> come from the familiar meaning of <em>check</em>: to look something over, mark it off, or make sure of it. Levees do none of those. They hold a river back.'))
             + t2 + check(
            p('<strong>Clue:</strong> <em>how much damage the X-ray showed</em>. <strong>Your word:</strong> <em>heavy with bad news</em>. The closest choice is <strong>serious</strong>. Bad news and a silent family do not go with a <em>cheerful</em> voice, and nothing in the text is about how <em>loud</em> or <em>hollow</em> the voice was.')), 2),
        tech('Try It: Which Meaning?', label('Try It')
             + p('The word marked in gold is a familiar one. Choose the meaning it has in this sentence.') + drills, 0),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    A = ''.join([
        tapclue('skA1', ['Before the road was paved in 1962,', 'the trip to the coast was ___:', 'it took two days and crossed three rivers that had no bridges.'], 2,
                'The colon points the same way. Two days and three rivers without bridges describe the trip.', 'long and hard',
                {0: 'That part tells you when. It does not describe the trip.',
                 1: 'That part holds the blank. Look for the words that describe the trip.'}, scored=True),
        tapclue('skA2', ['The east side of the island gets rain nearly every day.', 'The west side, by contrast, is ___,', "and most of the island's visitors arrive there by ferry."], 0,
                '<em>By contrast</em> is a Switch signal, so the blank is the opposite of <em>rain nearly every day</em>.', 'dry',
                {1: 'That part holds the blank and the signal <em>by contrast</em>. The signal tells you to look back for something to turn around.',
                 2: 'That part tells you how visitors arrive. It says nothing about the weather.'}, scored=True),
        tapclue('skA3', ["The museum's oldest paintings are more than four hundred years old.", 'Because their colors would otherwise ___,', 'the paintings are kept in a dim room, far from any window.'], 2,
                '<em>Because</em> links a cause to a result. The paintings are kept away from light, so light must harm the colors.', 'fade',
                {0: 'That part tells you how old the paintings are. Ask why they are kept where they are.',
                 1: 'That part holds the blank and the signal word <em>Because</em>. Look for the result that the blank explains.'}, scored=True),
        tapclue('skA4', ['The harbor seal is a ___ animal on land.', 'It cannot walk on its flippers, so it moves by wriggling forward on its belly.', 'Seals come ashore mainly to rest and to raise their young.'], 1,
                'The clue is in the next sentence: an animal that wriggles on its belly does not move easily.', 'clumsy',
                {0: 'That part holds the blank. Read on for the words that describe how the seal moves.',
                 2: 'That part tells you why seals come ashore. It does not describe how they move.'}, scored=True),
        tapclue('skA5', ['Although the recipe looks ___,', 'it calls for only four ingredients and takes ten minutes,', 'according to the baker who wrote it.'], 1,
                '<em>Although</em> is a Switch word, so the blank is the opposite of four ingredients and ten minutes.', 'complicated',
                {0: 'That part holds the blank and the signal word <em>Although</em>. Look for what the blank is set against.',
                 2: 'That part tells you who wrote the recipe. It does not describe the recipe.'}, scored=True),
        tapclue('skA6', ['The two reporters had ___ for years,', 'so no one in the newsroom was surprised when they refused to share credit for the story,', 'which ran on the front page.'], 1,
                '<em>So</em> links a cause to its result. Refusing to share credit is the result, and it tells you how the two got along.', 'disliked each other',
                {0: 'That part holds the blank. Look for the result that the blank explains.',
                 2: 'That part tells you where the story ran. It says nothing about the two reporters.'}, scored=True),
    ])
    PW = 'Pick the plain word'
    B = ''.join([
        quick('skB1', "The mayor's speech was meant to calm the crowd, but it only ___ their anger.", ['described', 'increased', 'reduced'], 'increased',
              '<em>But</em> is a Switch word. The speech was meant to calm the crowd, so it did the opposite.', PW, scored=True),
        quick('skB2', 'Because the vaccine has to be kept frozen, shipping it to distant clinics is ___.', ['difficult', 'simple', 'unnecessary'], 'difficult',
              '<em>Because</em> is a So word. Keeping something frozen over a long trip takes work, so shipping is hard.', PW, scored=True),
        quick('skB3', "The author's style is ___: she does not use three words where one will do.", ['long and decorated', 'hard to follow', 'brief and direct'], 'brief and direct',
              'The colon points the same way. One word in place of three is brief.', PW, scored=True),
        quick('skB4', 'Far from being ___, the new tax was supported by nearly every business owner in town.', ['welcome', 'unpopular', 'fair'], 'unpopular',
              '<em>Far from</em> turns the meaning around. Nearly everyone supported the tax, so the blank is the opposite of well liked.', PW, scored=True),
        quick('skB5', "The frog's bright orange skin is a ___: it tells predators that the animal is poisonous.", ['warning', 'disguise', 'weakness'], 'warning',
              'The colon points the same way. Skin that tells predators something is sending a message to stay away.', PW, scored=True),
        quick('skB6', 'Once thought to be ___, the bird was photographed last year on a distant island, the first sighting since 1937.', ['common', 'harmless', 'gone for good'], 'gone for good',
              '<em>Once thought</em> sets up a belief that turned out to be mistaken. The bird was seen again, so people had believed it was gone.', PW, scored=True),
    ])
    C = ''.join([
        predict('skC1', "The drought ___ the region's farmers, many of whom lost their entire crop.",
                ['intrigued', 'devastated', 'compensated', 'instructed'], 'devastated',
                'The clue is <em>lost their entire crop</em>. A plain word is <em>hurt badly</em>, and <strong>devastated</strong> means caused great harm to.',
                'many of whom lost their entire crop', 'hurt badly',
                notes={'intrigued': '<em>Intrigued</em> means made curious.', 'compensated': '<em>Compensated</em> means paid back for a loss, which points the other way.',
                       'instructed': '<em>Instructed</em> means taught.'}, scored=True),
        predict('skC2', 'The two studies produced ___ results: one found that the new drug helped patients sleep, and the other found that it kept them awake.',
                ['matching', 'overdue', 'modest', 'divergent'], 'divergent',
                'The clue is the pair of findings after the colon: <em>helped patients sleep</em> and <em>kept them awake</em>. A plain word is <em>opposite</em>, and <strong>divergent</strong> means going in different directions.',
                'one found that the new drug helped patients sleep, and the other found that it kept them awake', 'opposite',
                notes={'matching': '<em>Matching</em> is the opposite of the clue: the two findings disagree.', 'overdue': '<em>Overdue</em> means late. Nothing in the text is about timing.',
                       'modest': '<em>Modest</em> means small or humble. The clue is about two findings that disagree.'}, scored=True),
        predict('skC3', "The club's rules are ___: a member who misses a single meeting loses the right to vote for a year.",
                ['stringent', 'lenient', 'obsolete', 'informal'], 'stringent',
                'The clue is <em>misses a single meeting</em> and <em>loses the right to vote for a year</em>: a heavy penalty for a small lapse. A plain word is <em>strict</em>, and <strong>stringent</strong> means strict.',
                'a member who misses a single meeting loses the right to vote for a year', 'strict',
                notes={'lenient': '<em>Lenient</em> means easygoing about rules, the opposite of the clue.', 'obsolete': '<em>Obsolete</em> means no longer in use. These rules are being enforced.',
                       'informal': '<em>Informal</em> means relaxed. A year without a vote is not relaxed.'}, scored=True),
        predict('skC4', 'Her interest in astronomy proved ___: within a month she had sold the telescope and taken up chess.',
                ['profound', 'costly', 'fleeting', 'contagious'], 'fleeting',
                'The clue is <em>within a month she had sold the telescope</em>. A plain word is <em>short-lived</em>, and <strong>fleeting</strong> means lasting only a short time.',
                'within a month she had sold the telescope', 'short-lived',
                notes={'profound': '<em>Profound</em> means deep. An interest that is gone in a month is not deep.', 'costly': 'A telescope costs money, so <em>costly</em> fits the topic. The clue is about how long the interest lasted.',
                       'contagious': '<em>Contagious</em> means spreading to other people. No one else is mentioned.'}, scored=True),
        predict('skC5', 'The report ___ the need for more nurses, returning to the point on nearly every page.',
                ['neglected', 'underscored', 'questioned', 'rejected'], 'underscored',
                'The clue is <em>returning to the point on nearly every page</em>. A plain word is <em>stressed</em>, and <strong>underscored</strong> means stressed. Its parts help: to score a line under a word is to underline it.',
                'returning to the point on nearly every page', 'stressed',
                notes={'neglected': '<em>Neglected</em> means paid too little attention to, the opposite of the clue.', 'questioned': 'A report that keeps returning to a need is supporting it, not doubting it.',
                       'rejected': 'A report that keeps returning to a need is supporting it, not turning it down.'}, scored=True),
        predict('skC6', 'The actor is known for his ___ memory: he can recite an entire play after reading it once.',
                ['faulty', 'selective', 'ordinary', 'prodigious'], 'prodigious',
                'The clue is <em>an entire play after reading it once</em>. A plain word is <em>amazing</em>, and <strong>prodigious</strong> means amazingly great.',
                'he can recite an entire play after reading it once', 'amazing',
                notes={'faulty': '<em>Faulty</em> means having flaws, the opposite of the clue.', 'selective': '<em>Selective</em> means keeping only some things. He remembers the entire play.',
                       'ordinary': 'Reciting a play after one reading is far from <em>ordinary</em>.'}, scored=True),
    ])
    WM = 'Which meaning?'
    D = ''.join([
        quick('skD1', 'By driving so fast on the icy road, he was ' + sig('courting') + ' disaster.', ['dating', 'inviting', 'judging'], 'inviting',
              'Fast driving on ice makes a crash more likely, so he was inviting disaster.', WM, scored=True,
              qtext='By driving so fast on the icy road, he was courting disaster.'),
        quick('skD2', 'The biologist ' + sig('coined') + ' a term for the behavior she had observed.', ['created', 'paid for', 'flattened'], 'created',
              'A behavior that is newly observed has no name yet, so she made one up.', WM, scored=True,
              qtext='The biologist coined a term for the behavior she had observed.'),
        quick('skD3', 'At the town meeting, residents ' + sig('aired') + ' their complaints about the new parking rules.', ['dried', 'refreshed', 'voiced'], 'voiced',
              'A town meeting is a place to speak, so the residents said their complaints out loud.', WM, scored=True,
              qtext='At the town meeting, residents aired their complaints about the new parking rules.'),
        quick('skD4', 'The essay is admired for its ' + sig('economy') + ': it makes a complex argument in two pages.', ['system of trade', 'careful use of words', 'low price'], 'careful use of words',
              'The clue after the colon is <em>in two pages</em>. The essay wastes no words.', WM, scored=True,
              qtext='The essay is admired for its economy: it makes a complex argument in two pages.'),
        quick('skD5', "The engineer's advice was " + sig('sound') + ', and the bridge has stood for eighty years.', ['reliable', 'noisy', 'deep'], 'reliable',
              'A bridge that has stood for eighty years shows that the advice could be trusted.', WM, scored=True,
              qtext="The engineer's advice was sound, and the bridge has stood for eighty years."),
        quick('skD6', 'The old orchard still ' + sig('yields') + ' more fruit than the family can sell.', ['surrenders', 'slows', 'produces'], 'produces',
              'An orchard with more fruit than the family can sell is producing a great deal.', WM, scored=True,
              qtext='The old orchard still yields more fruit than the family can sell.'),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the method. Each item gives you feedback right away. There is no time limit here. Building comfort with finding the clue and saying your own word is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Tap the Clue', 'Tap the part of each text that tells you what the blank means. If you tap a different part, the feedback says what that part is doing.', A, 0),
        setbox('B', 'Pick the Plain Word', 'Find the signal word, decide which way it points, and pick the plain word that fits the blank.', B, 1),
        setbox('C', 'Your Word, Then Theirs', 'Type a word of your own for the blank, then press <em>Show the choices</em> and pick the closest match. Your word is not graded, but it goes in your results so your tutor can see how you read the clue.', C, 2),
        setbox('D', 'Which Meaning?', 'The word marked in gold is a familiar one. Choose the meaning it has in this sentence.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, key, skill, feature, clue, link, mine, meaning, rest):
        Q.append((text, choices, key, skill, feature, expl(clue, link, mine, key, meaning, rest), clue, mine, None))

    def m(text, word, choices, key, feature, clue, mine, rest):
        Q.append((text, choices, key, MEAN, feature, mexpl(clue, mine, key, rest), clue, mine, word))

    q('The instructions that came with the telescope were ___: each step was a single short sentence, and nothing was repeated.',
      ['elaborate', 'concise', 'technical', 'outdated'], 'concise', SAME, NEAR,
      'each step was a single short sentence, and nothing was repeated', '. The colon points the same way.', 'short and clear', 'saying what is needed in few words',
      '<em>Elaborate</em> means detailed and complicated, the opposite of the clue. <em>Technical</em> fits the topic of a telescope, but the clue is about length. Nothing in the text says the instructions were old (<em>outdated</em>).')
    q('Since the island has no rivers or lakes, fresh water there is ___, and residents collect rain in rooftop tanks to get through the dry season.',
      ['scarce', 'stagnant', 'abundant', 'purified'], 'scarce', SO, NEAR,
      'the island has no rivers or lakes', '. <em>Since</em> gives the cause.', 'hard to find', 'in short supply',
      '<em>Abundant</em> is the opposite. <em>Stagnant</em> and <em>purified</em> are words about water, but nothing in the text says the water is still or has been cleaned.')
    q('The committee expected the proposal to meet with ___, but not one resident spoke against it at the public hearing.',
      ['approval', 'apathy', 'confusion', 'resistance'], 'resistance', SWITCH, NEAR,
      'not one resident spoke against it', '. <em>But</em> is a Switch word, so the blank is the opposite.', 'opposition', 'opposition',
      '<em>Approval</em> is close to what the proposal received, so it points the other way after <em>but</em>. Nothing in the text is about <em>apathy</em> (a lack of interest) or <em>confusion</em>.')
    q('The discovery proved to be a ___ for the small laboratory: within a year it had won three new grants and doubled its staff.',
      ['setback', 'boon', 'formality', 'gamble'], 'boon', SAME, NEAR,
      'it had won three new grants and doubled its staff', '. The colon points the same way.', 'big help', 'something that brings a great benefit',
      '<em>Setback</em> is the opposite. A <em>formality</em> is a step done only because the rules call for it, and a <em>gamble</em> is a risk. The text describes neither.')
    q("Because a late frost killed most of the blossoms, the orchard's harvest ___ this year: growers picked barely a third of their usual crop.",
      ['fluctuated', 'ripened', 'plummeted', 'flourished'], 'plummeted', SO, NEAR,
      'growers picked barely a third of their usual crop', '. <em>Because</em> gives the cause, and the colon gives the size of the result.', 'dropped sharply', 'fell fast and far',
      '<em>Flourished</em> is the opposite. <em>Fluctuated</em> means went up and down, and the text describes one large drop. <em>Ripened</em> is a word about fruit, but the clue is about how much was picked.')
    m('For most of the century, the two towns had <u>entertained</u> the idea of sharing a single school, and committees met every few years to study the costs. No plan went further than a report until 1958.',
      'entertained', ['delighted', 'hosted', 'considered', 'performed'], 'considered', NEAR,
      'committees met every few years to study the costs', 'thought about',
      'The towns kept studying the idea without acting on it, so they were thinking it over. <em>Delighted</em>, <em>hosted</em> and <em>performed</em> all come from the more familiar meaning of <em>entertain</em>, which has to do with guests and audiences.')
    q('Although the mayor had promised to ___ the old library, the new budget set aside no money for repairs, and the building closed within a year.',
      ['revitalize', 'relocate', 'inspect', 'demolish'], 'revitalize', SWITCH, NEAR,
      'the new budget set aside no money for repairs', '. <em>Although</em> is a Switch word, so the promise was the opposite.', 'fix up', 'to bring new life to',
      '<em>Demolish</em> points the same way as the closing, so it does not fit after <em>Although</em>. <em>Relocate</em> and <em>inspect</em> are things a city can do to a building, but neither is the opposite of leaving it without repairs.')
    q('Critics have described the painter Odile Faure as ___. In a career of forty years she worked in oil, watercolor, woodcut and ceramic, and she changed styles nearly as often as she changed materials.',
      ['reclusive', 'consistent', 'acclaimed', 'versatile'], 'versatile', SAME, FAR,
      'she worked in oil, watercolor, woodcut and ceramic', '. The next sentence explains the blank.', 'able to do many things', 'able to do many different things well',
      '<em>Consistent</em> is close to the opposite: she kept changing. The text does not say that she kept away from people (<em>reclusive</em>) or that her work was praised (<em>acclaimed</em>).')
    q("The first edition of the atlas contained dozens of mistakes. Its publisher, worried about the firm's reputation, hired a team of geographers to ___ every map before the second edition went to press.",
      ['embellish', 'abridge', 'scrutinize', 'duplicate'], 'scrutinize', SO, FAR,
      'The first edition of the atlas contained dozens of mistakes', '. The mistakes are the cause, and the blank is what the publisher did about them.', 'check carefully', 'to examine closely',
      'To <em>embellish</em> is to decorate, to <em>abridge</em> is to shorten, and to <em>duplicate</em> is to copy. None of those would deal with mistakes.')
    q("The frog's skin is ___ to water: moisture passes straight through it, which is how the animal takes in water without drinking.",
      ['impenetrable', 'permeable', 'sensitive', 'impervious'], 'permeable', SAME, NEAR,
      'moisture passes straight through it', '. The colon points the same way.', 'open; it lets water through', 'letting liquid pass through',
      '<em>Impenetrable</em> and <em>impervious</em> both mean that water is kept out. They are twins here, and both are the opposite of the clue. <em>Sensitive</em> means easily affected, which is not what the clue describes.')
    m('Since the new schedule began in September, there has been a <u>marked</u> drop in late arrivals at the school: the number has fallen by half.',
      'marked', ['labeled', 'graded', 'targeted', 'noticeable'], 'noticeable', NEAR,
      'the number has fallen by half', 'large; easy to see',
      'A drop of half is easy to see. <em>Labeled</em> and <em>graded</em> come from the more familiar meaning of <em>mark</em>, and nothing in the text says the drop was aimed at anything (<em>targeted</em>).')
    q('Economists had predicted that the new toll would ___ traffic on the bridge. Instead, the number of cars crossing each day barely changed.',
      ['curtail', 'maintain', 'monitor', 'tolerate'], 'curtail', SWITCH, FAR,
      'the number of cars crossing each day barely changed', '. <em>Instead</em> is a Switch word, so the prediction was a change, and a toll gives drivers a reason to stay away.', 'cut down', 'to cut back',
      '<em>Maintain</em> matches what happened, so it does not fit before <em>Instead</em>. A toll does not <em>monitor</em> (watch) or <em>tolerate</em> (put up with) traffic.')
    q('A new exhibit at the city museum aims to ___ the work of Lena Okoro, a weaver whose tapestries hung in the town hall for decades without any label naming her. Each piece now carries her name, a short biography, and notes on her methods.',
      ['emulate', 'downplay', 'acknowledge', 'appraise'], 'acknowledge', SAME, FAR,
      'Each piece now carries her name', '. The last sentence says what the exhibit does.', 'give credit for', 'to recognize; to give credit to',
      'To <em>downplay</em> her work would be the opposite. To <em>emulate</em> is to imitate, and to <em>appraise</em> is to judge what something is worth. The exhibit does neither: it names her.')
    q('Because the new canal cut the trip to the coast from a week to a day, trade in the region ___, and a handful of farming villages grew into busy market towns.',
      ['burgeoned', 'stalled', 'wavered', 'resumed'], 'burgeoned', SO, NEAR,
      'a handful of farming villages grew into busy market towns', '. <em>Because</em> gives the cause: a much shorter trip.', 'grew quickly', 'grew quickly',
      '<em>Stalled</em> is the opposite. <em>Wavered</em> means went back and forth, and <em>resumed</em> means started again after a stop. The text describes steady growth, with no stop before it. If <em>burgeoned</em> is new to you, it is the one choice left.')
    q("The newly found letters contradicted the historian's published account of the battle. Rather than ___ the letters, she rewrote the account to reflect them and thanked the archivist who had found them.",
      ['translate', 'accept', 'photograph', 'disregard'], 'disregard', SWITCH, FAR,
      'she rewrote the account to reflect them', '. <em>Rather than</em> sets the blank against what she did.', 'ignore', 'to pay no attention to',
      'She used the letters, so the blank is the opposite. <em>Accept</em> matches what she did, so it points the other way. <em>Translate</em> and <em>photograph</em> are things a historian can do with letters, but neither is the opposite of using them.')
    m("Chen admired the architect's drawings, but she had <u>reservations</u> about the plan. The roof garden looked expensive to keep up, and she was not sure the old walls could bear its weight.",
      'reservations', ['bookings', 'concerns', 'arrangements', 'secrets'], 'concerns', FAR,
      'she was not sure the old walls could bear its weight', 'worries',
      '<em>But</em> sets her reservations against her admiration, and the next sentence lists what worried her. <em>Bookings</em> and <em>arrangements</em> come from the more familiar meaning of <em>reservation</em>. Nothing in the text is hidden, so <em>secrets</em> does not fit.')
    q('Wolves had been absent from the park for seventy years, and their return had wide ___: elk herds moved away from the riverbanks, young willows grew back, and beavers returned to build dams.',
      ['restrictions', 'motives', 'ramifications', 'precautions'], 'ramifications', SAME, NEAR,
      'elk herds moved away from the riverbanks, young willows grew back, and beavers returned to build dams', '. The colon points the same way: the list gives examples of the blank.', 'effects', 'effects that spread out from an event',
      '<em>Motives</em> are reasons for acting, which come before an event, not after it. <em>Restrictions</em> are limits and <em>precautions</em> are safety steps. The text lists neither.')
    q("The director's earlier thrillers were loud and fast. Her new film, by contrast, is ___, and reviewers who expected another chase movie have been surprised.",
      ['subdued', 'frenetic', 'suspenseful', 'amateurish'], 'subdued', SWITCH, FAR,
      'loud and fast', '. <em>By contrast</em> is a Switch signal, so the blank is the opposite.', 'quiet and slow', 'quiet and low-key',
      '<em>Frenetic</em> means wildly fast, which describes the earlier films. <em>Suspenseful</em> fits the topic of a thriller, and nothing in the text says the film is poorly made (<em>amateurish</em>).')
    q('Tomas was a ___ gardener. He weighed the soil for each pot, recorded the hours of sunlight in a notebook, and trimmed every plant with a pair of nail scissors.',
      ['reluctant', 'fastidious', 'careless', 'seasonal'], 'fastidious', SAME, FAR,
      'He weighed the soil for each pot', '. The next sentence explains the blank.', 'very careful', 'very careful about every detail',
      '<em>Careless</em> is the opposite. Nothing suggests that Tomas gardened unwillingly (<em>reluctant</em>) or only at certain times of year (<em>seasonal</em>). If <em>fastidious</em> is new to you, it is the one choice left after you cross out the other three.')
    q("Far from being ___, the survey's results were mixed: about half of the residents favored the new bus route, and half opposed it.",
      ['confidential', 'divided', 'voluntary', 'conclusive'], 'conclusive', SWITCH, NEAR,
      'about half of the residents favored the new bus route, and half opposed it', '. <em>Far from</em> turns the meaning around: the results were split, so the blank is the opposite of split.', 'clear', 'settling a question; leaving no doubt',
      '<em>Divided</em> matches the clue itself, so it points the other way. <em>Confidential</em> and <em>voluntary</em> are words about surveys, but the clue is about what the results showed.')
    return Q


def clock(secs):
    return '%d:%02d' % (secs // 60, secs % 60)


def tab_practice(Q):
    n = len(Q)
    qs = ''.join(practice_wq(i + 1, row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]) for i, row in enumerate(Q))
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
        card(p('<strong>How to use this.</strong> Work each question with the method: cover the choices, find the clue, say your own word, match, and reread. Use <strong>Highlight</strong> to mark the clue and <strong>Cross out</strong> to remove the choices that do not match your word. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by clue direction, and an explanation for each question appear on the My Answers tab.')
             + p('The timer is optional, and it starts only when you press <em>Start timer</em>. On the SAT you have a little over a minute per Reading &amp; Writing question, so %d minutes for these %d is a reasonable target once the method feels comfortable.' % (TIME // 60, n), 'margin-bottom:0;')),
        bar, '<div class="qgrid">', qs, '</div>',
        '<div class="submit-row"><button class="btn btn-gold" style="font-size:15px;padding:12px 26px;" onclick="submitAll()">Submit &amp; Score</button></div>',
    ])


def tab_score(n):
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif;"
    return ''.join([
        sec(1, 'Your Score'),
        '<div id="scoreEmpty" class="card"><p style="margin-bottom:0;">Nothing to show yet. Work the <strong>Practice Section</strong> tab and press <em>Submit &amp; Score</em>. Your results, a breakdown by clue direction, and the full answer key with explanations will appear here.</p></div>',
        '<div id="scoreBody" style="display:none;"><div class="score-hero">'
        '<div class="readout-item"><div class="readout-label">Correct</div><div class="readout-value" id="sCorrect">0 / %d</div></div>'
        '<div class="readout-item"><div class="readout-label">Time used</div><div class="readout-value exact-val" id="sTime">untimed</div></div>'
        '<div class="readout-item"><div class="readout-label">Unanswered</div><div class="readout-value error-val" id="sBlank">0</div></div>'
        '<div class="readout-item"><div class="readout-label">Flagged</div><div class="readout-value" id="sFlag">0</div></div></div>' % n,
        '<div class="card" style="border-left-color: var(--green-dark);"><h3 style="%scolor:var(--green-dark);margin-bottom:12px;">By clue direction</h3><div id="skillRows"></div>'
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By where the clue sits</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">A row under about 80%% shows what to review. Same, So and Switch are on the <strong>Find the Clue</strong> tab, and <strong>More Than One Meaning</strong> has a tab of its own. If the clues in another sentence gave you more trouble, reread one sentence before and after the blank.</p></div>' % (h3, h3),
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Explanations are also shown under each question on the Practice Section tab now that you have submitted. The words you met here are listed with their meanings on the Strategy Tips tab.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Clue direction</th><th>Where the clue sits</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
        '<div style="text-align:center;margin-top:16px;"><button class="btn btn-ghost" onclick="resetAll()">Reset &amp; try again</button></div></div></div>' % h3,
    ])


# ====================================================================== STRATEGY TIPS
WORDS = [
    ('acknowledge', 'to recognize; to give credit to'), ('barren', 'empty of life'),
    ('boon', 'something that brings a great benefit'), ('burgeon', 'to grow quickly'), ('candid', 'honest and direct'),
    ('concise', 'saying what is needed in few words'), ('conclusive', 'settling a question; leaving no doubt'),
    ('cumbersome', 'awkward and hard to use'), ('curtail', 'to cut back'), ('decline', 'to go down'),
    ('delicate', 'fine and easily broken'), ('deteriorate', 'to get worse'), ('devastate', 'to cause great harm to'),
    ('disregard', 'to pay no attention to'), ('divergent', 'going in different directions'), ('durable', 'lasting a long time without damage'),
    ('equivocal', 'open to more than one reading'), ('fastidious', 'very careful about every detail'), ('fleeting', 'lasting only a short time'),
    ('frugal', 'careful with money'), ('influential', 'having a strong effect on others'), ('laud', 'to praise'),
    ('permeable', 'letting liquid pass through'), ('plummet', 'to fall fast and far'), ('prodigious', 'amazingly great'),
    ('ramifications', 'effects that spread out from an event'), ('resistance', 'opposition'), ('revitalize', 'to bring new life to'),
    ('rudimentary', 'basic and not yet developed'), ('scarce', 'in short supply'), ('scrutinize', 'to examine closely'),
    ('stringent', 'strict'), ('subdued', 'quiet and low-key'), ('subside', 'to die down; to become weaker'),
    ('tranquil', 'calm and quiet'), ('ubiquitous', 'found everywhere'), ('underscore', 'to stress; to draw attention to'), ('uniform', 'the same throughout'),
    ('verbose', 'using more words than needed'), ('versatile', 'able to do many different things well'),
]
SECOND = [
    ('air', 'to say publicly'), ('check', 'to hold back'), ('coin', 'to invent a word or phrase'), ('court', 'to invite'),
    ('economy', 'careful use, with no waste'), ('entertain', 'to consider'), ('grave', 'serious'), ('harbor', 'to hold a thought or feeling'),
    ('marked', 'easy to notice'), ('reservations', 'doubts'), ('sound', 'reliable'), ('temper', 'to soften'), ('yield', 'to produce'),
]


def glossbox(pairs):
    return '<div class="gloss">%s</div>' % ''.join('<div><b>%s</b><span>%s</span></div>' % (w, ty(d)) for w, d in pairs)


def tab_tips():
    num = [0]

    def tip(title, body):
        num[0] += 1
        return '<div class="tip"><h4><span class="tip-num">%d</span>%s</h4><p>%s</p></div>' % (num[0], ty(title), ty(body))
    for w, d in WORDS:
        gloss(w, d)
    return ''.join([
        sec(1, 'Strategy Tips: The Whole Guide in One Page'),
        card('<h3 style="margin:0 0 8px;">The six rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Your word first, then theirs', 'Cover the choices, find the clue, and put a plain word of your own in the blank. Then match.')
             + tip('Know your words well', 'The method tells you what the blank means. You still have to recognize the choice that says it. Study the word lists in the three Words in Context sets until you can give each meaning without looking.'), 0),
        tech('Find the Clue',
             tip('Read around the blank', 'Read the whole text and say <em>something</em> for the blank. Then ask which words describe the same thing as the blank.')
             + tip('Name the direction', 'Same words keep going. So words link a cause and a result. Switch words turn the meaning around. Find the signal nearest the blank.')
             + tip('Look one sentence away', 'If the sentence with the blank does not tell you enough, read the sentence before it and the sentence after it.'), 1),
        tech('Say Your Own Word',
             tip('Plain is enough', 'A plain word or a short phrase is all you need. You can build it from the clue itself.')
             + tip('Positive or negative', 'If no word comes, decide whether the blank is positive or negative. That alone can remove a choice or two.')
             + tip('Same size as the clue', 'If the clue is mild, your word is mild. If the clue is strong, your word is strong.'), 2),
        tech('Match and Reread',
             tip('Match the clue, not the topic', 'A word that belongs to the subject of the text is the answer only when the clue points to it.')
             + tip('Check the opposite', 'A choice that matches the clue word for word can still point the other way after a Switch word.')
             + tip('Twins go out together', 'Two choices that mean about the same thing in the sentence are both unlikely to be the answer.')
             + tip('Reread with your answer in', 'The text should agree with itself, and the word should read as natural English.'), 0),
        tech('Words You Do Not Know',
             tip('Judge the choices you know', 'If one of them matches your word, choose it. If none does, choose the word you do not know.')
             + tip('Use the parts', 'Beginnings such as <em>mis-</em>, <em>inter-</em> and <em>counter-</em> give a hint. Let the clue make the final call.'), 1),
        tech('More Than One Meaning',
             tip('Treat the underlined word as a blank', 'Read around it, say your own word, and match. The first meaning that comes to mind may not be the one in use.'), 2),
        sec(2, 'Words From This Sheet'),
        card(p('These %d words were answers on this sheet. None of them is one of the 120 study words in the Words in Context sets, so this is a list of new words to learn.' % len(WORDS))
             + glossbox(WORDS)),
        card(p('These familiar words appeared with a less familiar meaning.') + glossbox(SECOND), green=True),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_wq(1, "Unlike the museum's main hall, which is crowded and noisy, the reading room upstairs is ___.",
                 ['bustling', 'dusty', 'tranquil', 'historic'], 'tranquil',
                 '<strong>Clue:</strong> <em>crowded and noisy</em>. <em>Unlike</em> is a Switch word, so the blank is the opposite. <strong>Your word:</strong> <em>quiet</em>. <strong>Tranquil</strong> means calm and quiet. <em>Bustling</em> describes the main hall, so it points the other way. Nothing in the text says whether the reading room is <em>dusty</em> or <em>historic</em>.',
                 'crowded and noisy', 'quiet')
    e2 = exit_wq(2, "The bridge's designers chose a steel that would be ___ enough to last through a century of storms, floods and heavy trucks.",
                 ['durable', 'inexpensive', 'decorative', 'lightweight'], 'durable',
                 '<strong>Clue:</strong> <em>to last through a century of storms, floods and heavy trucks</em>. <strong>Your word:</strong> <em>tough</em>. <strong>Durable</strong> means lasting a long time without damage. <em>Inexpensive</em>, <em>decorative</em> and <em>lightweight</em> are things steel can be, but the clue is about lasting.',
                 'to last through a century of storms, floods and heavy trucks', 'tough')
    e3 = exit_wq(3, 'The editor asked the reviewer to <u>temper</u> his criticism: the review was accurate, she said, but its harsh tone would discourage a first-time author.',
                 ['anger', 'soften', 'repeat', 'publish'], 'soften',
                 '<strong>Clue:</strong> <em>its harsh tone would discourage a first-time author</em>. <strong>Your word:</strong> <em>tone down</em>. The closest choice is <strong>soften</strong>. <em>Anger</em> comes from the more familiar meaning of <em>temper</em>, a mood. <em>Repeat</em> and <em>publish</em> are things a reviewer can do with criticism, but the editor is asking about its tone.',
                 'its harsh tone would discourage a first-time author', 'tone down', word='temper')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question has a blank and four words. Make it an if-then. (Shape: "If I see a blank, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('Use the method on the three Words in Context sets. Each has 40 study words with flashcards and 40 questions. ' + ext(W1, 'Open Set 1') + ' ' + ext(W2, 'Set 2') + ' ' + ext(W3, 'Set 3'), 'font-size:14px;')
             + p('For Same, So and Switch as transition words, review ' + ext(G1, 'SAT Grammar 1: Transitions'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'clue': tab_clue(), 'own': tab_own(), 'match': tab_match(), 'unknown': tab_unknown(), 'meaning': tab_meaning(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': row[1].index(row[2]), 'skill': row[3], 'place': row[4], 'L': 'ABCD'} for i, row in enumerate(Q)]
    return tabs, key
