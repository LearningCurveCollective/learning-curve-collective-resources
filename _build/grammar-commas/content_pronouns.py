"""SAT Grammar 9: Pronouns, Agreement and Clear Reference. Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
A prep-book chapter on pronouns was used for coverage and structure only; none of its sentences or questions are reused.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
import lib
from lib import *
from content_commas1 import ext, inl, rule, tab_score, EX
from content_verbs import chips, two, small, steps3, BAD, GOOD

TITLE = 'SAT Grammar 9: Pronouns, Agreement and Clear Reference'
FILE = 'SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 9 &bull; Pronouns'
TIME = 900
SKILL_ORDER = ['Find the noun', 'One or more than one', 'Name it', 'Who, whom, which']
EXTRA_JS = ['engine_choose.js', 'engine_pron.js']
EXTRA_CSS = ['extra_choose.css', 'extra_pron.css']
G2 = SITE + 'test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html'
C2 = SITE + 'test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html'
G6 = SITE + 'test-prep/sat/SAT-Grammar-6-Apostrophes.html'
G7 = SITE + 'test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html'
G8 = SITE + 'test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html'
G10 = SITE + 'test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('noun', 'Find the Noun', 'techniques'), ('count', 'One or More Than One?', 'techniques'),
               ('name', 'Name It', 'techniques'), ('who', 'Who, Whom, Which', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

CHECKS = ['One or more than one', 'Pronoun or noun', 'Who, whom, which']
CLEAR = ['Clear', 'Not clear']
NOUNQ = []          # tap-the-noun items, for the key check


# ====================================================================== marks and small helpers
def N(t):
    """The noun a pronoun stands for, underlined in green."""
    return '<span class="nn">%s</span>' % t


def P(t):
    """The pronoun, boxed in gold."""
    return '<b class="pb">%s</b>' % t


def U(t):
    """The word next to the blank that decides who or whom, underlined."""
    return '<u class="ul">%s</u>' % t


def noun(sid, parts, ans, core, why, miss=None, scored=False):
    """Tap the noun that the boxed pronoun stands for. `parts` are the pieces of the text in order. The piece written as [pronoun]
    is boxed and cannot be tapped. `ans` is the index of the noun among the pieces that can be tapped, `core` is the clause with the
    noun put back in place of the pronoun, and `miss` gives the note shown when another piece is tapped.
    Painted by engine_pron.js on the tap-to-lift item's markup and saved state."""
    miss = miss or {}
    out, words, k = [], [], 0
    pron = ''
    for part in parts:
        glue = ' ' if out else ''
        if part.startswith('['):
            assert part.endswith(']'), sid
            pron = part[1:-1]
            out.append(glue + P(ty(pron)))
            words.append(glue + pron)
        else:
            out.append(glue + '<span role="button" tabindex="0" class="lift-seg" data-t="%s"%s onclick="liftTap(this)" onkeydown="skKey(event, this)">%s</span>'
                       % (attr(ty(part)), (' data-miss="%s"' % attr_html(miss[k])) if k in miss else '', ty(part)))
            words.append(glue + part)
            k += 1
    tappable = [q for q in parts if not q.startswith('[')]
    assert len(parts) - len(tappable) == 1 and 0 <= ans < k and all(0 <= i < k and i != ans for i in miss), sid
    assert len(miss) == k - 1, sid + ': every piece that is not the noun needs a note'
    sentence = ''.join(words) + '.'
    lib._sk(sid, 'Tap the noun', scored, sentence, core)
    NOUNQ.append({'id': sid, 'sentence': sentence, 'pieces': tappable, 'ans': ans, 'pron': pron, 'core': plain(core)})
    return ('<div class="sk lift nounq" id="%s" data-extra="%d" data-core="%s" data-why="%s"><div class="lift-line">%s<span class="lift-end">.</span></div>'
            '<div class="lift-left"></div><div class="sk-fb"></div></div>' % (sid, ans, attr_html(core), attr_html(why), ''.join(out)))


def demo(before, pron, after, back):
    return ('<div class="liftdemo"><div class="lift-line">%s<span role="button" tabindex="0" class="demo-piece" aria-pressed="false" '
            'onclick="demoTap(this)" onkeydown="skKey(event, this)">%s</span>%s</div>'
            '<div class="lift-left"><span class="lift-lab">With the noun put back</span>%s <span class="vm vm-ok">&#10003;</span></div></div>'
            % (ty(before), ty(pron), ty(after), ty(back)))


MARK_KEY = ('<p class="mark-key">In the examples on this sheet, the ' + P('pronoun') + ' is boxed in gold, and the '
            + N('noun it stands for') + ' is underlined in green.</p>')
NOT_NOUN = 'This piece does not name a person or a thing. A pronoun stands for a noun.'


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Find the noun first',
             'A pronoun stands for a noun. Ask who or what the pronoun means, and point back to that noun before you choose. It is often in the sentence before.'
             + EX % '<em>The lighthouse has stood on the point since 1871. <b>It</b> still guides ferries into the harbor.</em> What guides ferries? <em>The lighthouse.</em>', 'noun', 'Find the Noun'),
        rule(2, True, 'One takes <em>it</em>, and more than one takes <em>they</em>',
             'Count the noun. One thing: <em>it</em>, <em>its</em>, <em>this</em>, <em>itself</em>. More than one: <em>they</em>, <em>them</em>, <em>their</em>, <em>these</em>, <em>themselves</em>.'
             + EX % '<em>The ferry sounds <b>its</b> horn. The ferries sound <b>their</b> horns.</em>', 'count', 'One or More Than One?'),
        rule(3, True, 'If the pronoun is not clear, name it',
             'A pronoun needs one noun to point to. If two nouns could fit, or the noun is not in the text, choose the answer that names the person or thing.'
             + EX % '<em>The lighthouse stands beside the cottage. <b>The cottage</b> was rebuilt in 1920.</em>', 'name', 'Name It'),
        rule(4, False, 'Match the word on the page',
             'A pronoun matches its noun as the text prints it. A singular noun that stands for a whole kind of thing still takes <em>it</em>.'
             + EX % '<em>The gray wolf once lived across most of North America. Today <b>it</b> survives in a much smaller range.</em>', 'noun', 'Find the Noun'),
        rule(5, False, 'Looks plural, counts as one',
             '<em>Each</em>, <em>every</em>, <em>one of</em>, a group noun and an <em>-ing</em> activity are singular, so they take <em>it</em> and <em>its</em>.'
             + EX % '<em>Each of the ferries has <b>its</b> own bell.</em>', 'count', 'One or More Than One?'),
        rule(6, False, '<em>Its</em> or <em>it\'s</em>, <em>their</em> or <em>they\'re</em>: count first, then expand',
             'Count the noun to choose between the <em>it</em> words and the <em>they</em> words. Then expand the contraction to see whether the apostrophe belongs.'
             + EX % '<em>The ferries are old, but <b>their</b> engines are new.</em>', 'count', 'One or More Than One?'),
        rule(7, False, '<em>Who</em> for people, <em>which</em> for things',
             'Use <em>who</em> when a verb comes right after it. Use <em>whom</em> right after a word such as <em>of</em>, <em>with</em> or <em>for</em>.'
             + EX % '<em>the pilot <b>who</b> steers the ferry</em> &middot; <em>the pilot with <b>whom</b> she trained</em>', 'who', 'Who, Whom, Which'),
        rule(8, False, 'Keep <em>we</em>, <em>you</em> or <em>one</em> the same',
             'When a text talks about people in general with one of these words, the blank reuses it.'
             + EX % '<em>As <b>we</b> grow older, <b>our</b> hearing changes.</em>', 'noun', 'Find the Noun'),
    ])


def tab_gameplan():
    K = 'What to check first'
    demos = (demo('The ferry left the harbor at dawn. ', 'It', ' returned at noon.', 'The ferry returned at noon.')
             + demo('The ferries left the harbor at dawn. ', 'They', ' returned at noon.', 'The ferries returned at noon.')
             + '<p class="demo-hint" style="margin:0 0 12px;">Tap a gold pronoun to put its noun back. Tap it again to see the pronoun.</p>')
    drills = ''.join([
        choose('tiG1', 'Choices: ' + chips('it', 'they', 'one', 'those'), CHECKS, 0,
               '<em>It</em> and <em>one</em> are singular. <em>They</em> and <em>those</em> are plural. Find the noun and count it.', K,
               qtext='Choices: it, they, one, those'),
        choose('tiG2', 'Choices: ' + chips('its', "it's", 'their', "they're"), CHECKS, 0,
               'Two of these are singular and two are plural, so count the noun first. That removes two choices. Then expand the contraction to choose between the two that are left.', K,
               qtext="Choices: its, it's, their, they're"),
        choose('tiG3', 'Choices: ' + chips('it', 'they', 'she', 'the lighthouse'), CHECKS, 1,
               'One choice is a noun, and the other three are pronouns. Check whether a pronoun would be clear. If two nouns could fit, the noun is the answer.', K,
               qtext='Choices: it, they, she, the lighthouse'),
        choose('tiG4', 'Choices: ' + chips('who', 'whom', 'which', 'they'), CHECKS, 2,
               'Three of the choices are <em>who</em>, <em>whom</em> and <em>which</em>. Ask whether the noun before the blank is a person or a thing, then look at the word next to the blank.', K,
               qtext='Choices: who, whom, which, they'),
    ])
    return ''.join([
        sec(1, 'What a Pronoun Question Looks Like'),
        card(p('These questions use the same stem as the other grammar sheets: <em>"%s"</em> Here the choices are usually short words such as <em>it</em>, <em>they</em>, <em>its</em> and <em>their</em>. Sometimes one of the choices is a noun.' % STEM)
             + p('A <strong>pronoun</strong> is a word that stands for a noun, so that the noun does not have to be repeated. <em>The ferry left at dawn. <b>It</b> returned at noon.</em> The word <em>it</em> stands for <em>the ferry</em>.')
             + p('A pronoun has to pass two checks: it matches its noun, and it is clear which noun it means. A third check covers <em>who</em>, <em>whom</em> and <em>which</em>. The choices show you which check the question is about.')
             + tells([
                 ('1. Does it match its noun?', 'One thing takes <em>it</em> or <em>its</em>. More than one takes <em>they</em>, <em>them</em> or <em>their</em>.<br><em>The ferry sounds <b>its</b> horn. The ferries sound <b>their</b> horns.</em>'),
                 ('2. Is it clear which noun it means?', 'If two nouns could fit, or the noun is not in the text, the sentence needs the noun itself.<br><em>The captain radioed the pilot before <b>she</b> left the dock.</em> &#10007; Who left?'),
                 ('3. <em>Who</em>, <em>whom</em> or <em>which</em>?', '<em>Who</em> and <em>whom</em> are for people. <em>Which</em> is for things.<br><em>the pilot <b>who</b> steers the ferry</em>'),
             ], 3)
             + p('This sheet spends the most time on the first check, because finding the noun is often the hard part.', 'margin:12px 0 0;')),
        sec(2, 'A Pronoun Points Back to a Noun'),
        card(p('A pronoun gets its meaning from a noun that came earlier. Before you choose a pronoun, find that noun. Grammar books call it the <em>antecedent</em>. This sheet calls it <strong>the noun</strong>.')
             + demos
             + p('With the noun put back, each sentence says the same thing as before. That is the check for a pronoun: <strong>put the noun back</strong> and reread. If the sentence still says what the text means, the pronoun points at the right noun.')
             + p('SAT Grammar 8 swapped a subject for <em>it</em> or <em>they</em> to check a verb. A pronoun question runs that swap the other way, and the count is the same: one or more than one. ' + ext(G8, 'Open SAT Grammar 8: Verbs'), 'margin-bottom:0;'), green=True),
        sec(3, 'Read the Choices First'),
        card(p('Before you study the passage, look at how the four choices differ. That tells you which check to run.')
             + tells([
                 ('A singular pronoun and a plural one', chips('it / they', 'its / their', 'this / these') + '<br>Check the match. Find the noun and count it.'),
                 ('A pronoun and a noun', chips('it', 'they', 'the ferry') + '<br>Check whether a pronoun is clear. If it is not, the noun is the answer.'),
                 ('<em>Who</em>, <em>whom</em> or <em>which</em>', chips('who', 'whom', 'which') + '<br>Person or thing? Then look at the word next to the blank.'),
             ], 3)
             + p('Whichever check the choices point to, the first step is the same: find the noun.', 'margin:12px 0 0;')
             + label('Try It')
             + p('Each line shows the four choices from a question. What would you check first?', 'margin:8px 0 0;') + drills),
        sec(4, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.')
             + steps3([('Read the choices', 'See what changes from one choice to the next: singular and plural pronouns, a pronoun and a noun, or <em>who</em>, <em>whom</em> and <em>which</em>.'),
                       ('Find the noun and count it', 'Ask who or what the pronoun stands for, and point back to that noun in the text. Is it one thing or more than one?'),
                       ('Match, then put the noun back', 'Pick the pronoun that matches. Then reread the sentence with the noun in its place to check.')])
             + p('The tabs follow the checks. <strong>Find the Noun</strong> and <strong>One or More Than One?</strong> cover the match. <strong>Name It</strong> covers the questions where a pronoun would not be clear. <strong>Who, Whom, Which</strong> covers those three words.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then find the noun, and check that your answer fits the whole text.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(5, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> SAT Grammar 6 covered how to spell <em>its</em> and <em>it\'s</em>, and <em>their</em> and <em>they\'re</em>. This sheet covers the choice that comes before the spelling: one or more than one. SAT Grammar 8 matched a verb to its subject, and matching a pronoun to its noun uses the same count. ' + ext(G6, 'Open SAT Grammar 6: Apostrophes')),
        idea('<strong>You do not need the grammar terms.</strong> The question asks you to choose the word that fits the text. It does not ask you to name the kind of pronoun.'),
        idea('<strong>Digital SAT tip.</strong> The test is on a screen, so the goal is to find the noun by eye. On this sheet you can tap the noun first. Once that feels comfortable, try it without tapping.'),
    ])


# ====================================================================== FIND THE NOUN
def tab_noun():
    we = lq('The saguaro cactus grows only in the Sonoran Desert. ___ can live for more than 150 years and may not grow its first arm until it is at least 50 years old.',
            ['They', 'It', 'These', 'Those'], 1, 'Find the noun worked example', 'Word on the page')
    t1 = lq('Coral reefs cover less than one percent of the ocean floor, yet ___ shelter about a quarter of all known marine species.',
            ['it', 'this', 'one', 'they'], 3, 'Find the noun try it 1', 'Past a nearer noun')
    t2 = lq('The diet of flamingos, rich in pigments from algae and shrimp, turns ___ pink.',
            ['it', 'them', 'this', 'one'], 1, 'Find the noun try it 2', 'Inside a phrase')
    t3 = lq('As you climb a mountain, the air grows thinner, and ___ lungs take in less oxygen with each breath.',
            ['our', "one's", 'your', 'their'], 2, 'Find the noun try it 3', 'We, you, one')
    taps = ''.join([
        noun('tiP1', ['The ferries', 'leave the harbor', 'at dawn.', '[They]', 'return at noon'], 0, 'The ferries return at noon',
             'What returns at noon? <em>The ferries</em>, in the sentence before.',
             {1: '<em>The harbor</em> is one place, and <em>they</em> is plural. Ask what returns at noon.',
              2: '<em>At dawn</em> says when. Ask what returns at noon.',
              3: '<em>Return at noon</em> is what they do. Ask what <em>they</em> are.'}),
        noun('tiP2', ['The keeper', 'polishes', 'the brass lamps', 'until', '[they]', 'shine'], 2, 'the brass lamps shine',
             'What shines after the polishing? <em>The brass lamps.</em>',
             {0: '<em>The keeper</em> does the polishing. Ask what shines.',
              1: NOT_NOUN, 3: NOT_NOUN, 4: '<em>Shine</em> is what they do. Ask what <em>they</em> are.'}),
        noun('tiP3', ['The price', 'of the ferry tickets', 'rises every summer, but', '[they]', 'still sell out'], 1, 'the ferry tickets still sell out',
             'What sells out? <em>The ferry tickets.</em> The noun is inside the phrase that starts with <em>of</em>. For a pronoun, that is fine.',
             {0: '<em>The price</em> is one thing, and <em>they</em> is plural. Ask what sells out.',
              2: '<em>Summer</em> is one season, and it does not sell out. Ask what does.',
              3: '<em>Still sell out</em> is what they do. Ask what <em>they</em> are.'}),
        noun('tiP4', ['The old map', 'shows', 'three islands,', 'and', 'the harbor office', 'keeps', '[it]', 'under glass'], 0, 'the harbor office keeps the old map under glass',
             'What does the office keep under glass? <em>The old map.</em> It is the first noun in the sentence, not the nearest one.',
             {1: NOT_NOUN, 2: '<em>Three islands</em> is plural, and <em>it</em> stands for one thing. Ask what is kept under glass.',
              3: NOT_NOUN, 4: '<em>The harbor office</em> does the keeping. Ask what it keeps.', 5: NOT_NOUN, 6: '<em>Under glass</em> says where.'}),
    ])
    return ''.join([
        sec(1, 'Ask Who or What'),
        card(p('To find the noun, start from the pronoun and ask <strong>who or what</strong> it stands for.')
             + txt(N('The lighthouse') + ' has stood on the point since 1871. ' + P('It') + ' still guides ferries into the harbor.')
             + p('What guides ferries into the harbor? <em>The lighthouse.</em> So <em>it</em> stands for <em>the lighthouse</em>. There is one lighthouse, so the pronoun is singular.')
             + p('The noun is not always the nearest one, and it is not always in the same sentence. There are three places to look.', 'margin-bottom:0;')
             + MARK_KEY),
        tech('Place 1: In the Sentence Before', label('Concept')
             + p('When the blank opens a sentence, the noun is usually in the sentence before. Read back before you choose.')
             + two('One thing',
                   txt(N('The ferry') + ' leaves the harbor at dawn. ' + P('It') + ' returns at noon.') + small('What returns? <em>The ferry.</em>'),
                   'More than one',
                   txt(N('The ferries') + ' leave the harbor at dawn. ' + P('They') + ' return at noon.') + small('What returns? <em>The ferries.</em>'))
             + p('The verb changes with the pronoun: <em>It returns. They return.</em> When a choice includes a verb, as in <em>it returns</em> and <em>they return</em>, the two words have to match each other and the noun.', 'margin-bottom:0;'), 0),
        tech('Place 2: Past a Nearer Noun', label('Concept')
             + p('The noun right before the blank is often not the one the pronoun stands for. The meaning decides.')
             + txt(N('The lanterns') + ' along the pier come on at dusk, and the keeper switches ' + P('them') + ' off at dawn.')
             + p('Three nouns sit between <em>lanterns</em> and the pronoun: <em>pier</em>, <em>dusk</em> and <em>keeper</em>. Ask what the keeper switches off. Not the pier, and not the dusk. <em>The lanterns.</em> More than one, so <em>them</em>.')
             + hbox(p('<strong>The check:</strong> put the noun back in place of the pronoun. <em>The keeper switches the lanterns off at dawn.</em> If the sentence says what the text means, you have the right noun.', 'margin:0;')), 1),
        tech('Place 3: Inside a Phrase', label('Concept')
             + p('SAT Grammar 8 crossed out phrases that start with words such as <em>of</em>, <em>in</em> and <em>for</em>, because the subject of a verb is not inside one. That move is for verbs. A pronoun can stand for a noun anywhere in the text, including a noun inside one of those phrases.')
             + two('The noun is the subject',
                   txt(N('The schedule') + ' for the ferries changes in winter, and the harbor office posts ' + P('it') + ' on the pier.')
                   + small('What does the office post? <em>The schedule.</em>'),
                   'The noun is inside the phrase',
                   txt('The schedule for ' + N('the ferries') + ' changes in winter, when storms keep ' + P('them') + ' in the harbor.')
                   + small('What do storms keep in the harbor? <em>The ferries.</em>'))
             + p('Both sentences start with the same five words. So for a pronoun, leave every phrase in and ask what the sentence means.', 'margin-bottom:0;'), 2),
        tech('Match the Word on the Page', label('Concept')
             + p('A pronoun matches its noun as the text prints it. Writers often use a singular noun to talk about a whole kind of thing.')
             + txt(N('The gray wolf') + ' once lived across most of North America. Today ' + P('it') + ' survives in a much smaller range.')
             + p('There are many gray wolves, so <em>they</em> can feel right. But the text says <em>the gray wolf</em>, and that noun is singular. The pronoun is <em>it</em>.')
             + p('The reverse also holds. If the text says <em>gray wolves</em>, the pronoun is <em>they</em>.')
             + hbox(p('<strong>The check:</strong> point to the word. A pronoun needs a noun that is printed in the text, and it takes that noun&rsquo;s number.', 'margin:0;')), 0),
        tech('When the Text Says <em>We</em>, <em>You</em> or <em>One</em>', label('Concept')
             + p('Sometimes a text talks about people in general with <em>we</em>, <em>you</em> or <em>one</em>. The word in the blank then points back to that pronoun, and it stays in the same family.')
             + tells([
                 ('<em>we</em>, <em>us</em>, <em>our</em>', '<em>As <b>we</b> grow older, <b>our</b> hearing changes.</em>'),
                 ('<em>you</em>, <em>your</em>', '<em>As <b>you</b> grow older, <b>your</b> hearing changes.</em>'),
                 ('<em>one</em>, <em>one\'s</em>', '<em>As <b>one</b> grows older, <b>one\'s</b> hearing changes.</em>'),
             ], 3)
             + p('If a question uses one of these words, read the sentences around the blank and reuse the word that is already there.', 'margin:12px 0 0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>It</em> is singular. <em>They</em>, <em>These</em> and <em>Those</em> are plural. Find the noun and count it.')
            + p('<strong>Find the noun.</strong> What can live for more than 150 years? <em>The saguaro cactus</em>, in the sentence before. The text uses a singular noun to stand for the whole species.')
            + p('<strong>Match, then put the noun back.</strong> One noun, so <strong>It</strong>. <em>The saguaro cactus can live for more than 150 years.</em> The words <em>its</em> and <em>it</em> later in the sentence agree.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('What shelters marine species? <em>Coral reefs</em>, the subject of the sentence. <em>The ocean floor</em> is nearer to the blank, but it is not what gives shelter. More than one reef: <strong>they</strong>. The verb <em>shelter</em> is plural too.'))
             + t2 + check(
            p('What turns pink? <em>Flamingos.</em> The noun is inside the phrase that starts with <em>of</em>, and the subject of the sentence is <em>the diet</em>. For a pronoun, the meaning decides: the diet does not turn pink, and the birds do. More than one flamingo: <strong>them</strong>.'))
             + t3 + check(
            p('The text speaks to the reader with <em>you</em>: <em>As you climb.</em> The blank stays in the same family: <strong>your</strong> lungs.')), 0),
        tech('Try It: Tap the Noun', label('Try It')
             + p('The pronoun is boxed in gold. Tap the piece that it stands for. If you tap another piece, the feedback says why it is not the noun.') + taps, 1),
    ])


# ====================================================================== ONE OR MORE THAN ONE?
def forms_table():
    rows = [('<b>it</b>', '<b>they</b>, <b>them</b>'), ('<b>its</b>', '<b>their</b>'), ('<b>this</b>, <b>that</b>', '<b>these</b>, <b>those</b>'),
            ('<b>itself</b>', '<b>themselves</b>')]
    return ('<div style="overflow-x:auto;"><table class="data-table forms-table"><thead><tr><th>One thing</th><th>More than one</th></tr></thead><tbody>'
            + ''.join('<tr><td>%s</td><td>%s</td></tr>' % r for r in rows) + '</tbody></table></div>')


def tab_count():
    K = 'One or more than one?'
    we = lq('Emperor penguins breed during the Antarctic winter, when ___ best defense against the cold is a tight huddle of thousands of birds.',
            ['its', "it's", 'their', "they're"], 2, 'One or more worked example', "Its, it's, their, they're")
    t1 = lq('The Vienna Philharmonic has no permanent conductor. Instead, ___ invites a different guest conductor for each series of concerts.',
            ['they', 'it', 'these', 'those'], 1, 'One or more try it 1', 'Group noun')
    t2 = lq('Each of the eight planets in the solar system follows ___ own path around the Sun.',
            ['their', "it's", 'these', 'its'], 3, 'One or more try it 2', 'Each, every, one of')
    t3 = lq('The paint on the cave walls has faded, but the handprints ___ remain easy to see.',
            ['themselves', 'itself', 'himself', 'herself'], 0, 'One or more try it 3', '-self words')
    drills = ''.join([
        choose('tiC1', 'The orchard sells ___ apples at the Saturday market.', ['its', 'their'], 0,
               'Whose apples? <em>The orchard.</em> One orchard: <em>its</em>.', K),
        choose('tiC2', 'The orchards sell ___ apples at the Saturday market.', ['its', 'their'], 1,
               'Whose apples? <em>The orchards.</em> More than one: <em>their</em>.', K),
        choose('tiC3', 'The team keeps ___ equipment in a locked shed.', ['its', 'their'], 0,
               '<em>Team</em> is a group noun. It names one group, and the singular verb <em>keeps</em> agrees: <em>its</em>.', K),
        choose('tiC4', 'The coach and the captain shared ___ plan with the team.', ['its', 'their'], 1,
               '<em>And</em> joins two people, so the noun is plural: <em>their</em> plan.', K),
    ])
    return ''.join([
        sec(1, 'Count the Noun'),
        card(p('Once you have the noun, count it. One thing takes a singular pronoun. More than one takes a plural pronoun.')
             + forms_table()
             + txt(N('The ferry') + ' sounds ' + P('its') + ' horn.', N('The ferries') + ' sound ' + P('their') + ' horns.')
             + p('The plural of <em>it</em> is <em>they</em> or <em>them</em>. The plural of <em>its</em> is <em>their</em>.')
             + hbox(p('<strong>The check:</strong> say the noun, then <em>it</em> or <em>they</em>. <em>The ferry: it. The ferries: they.</em> Then pick the form of that word that fits the blank.', 'margin:0;'))
             + p('<strong>People.</strong> For two or more people, use <em>they</em>, <em>them</em> or <em>their</em>. For one person, look for a pronoun that the text already uses for that person, such as <em>she</em> or <em>he</em>, and stay with it.', 'margin:12px 0 0;')
             + txt(N('Rosa Mar&iacute;n') + ' has piloted the ferry since she was twenty. Passengers know ' + P('her') + ' by name.')
             + p('The text says <em>she</em>, so the blank takes <em>her</em>.', 'margin-bottom:0;')),
        tech('Singular Nouns That Look Plural', label('Concept')
             + p('SAT Grammar 8 listed subjects that count as one thing even when a plural noun sits nearby. The same nouns take <em>it</em> and <em>its</em>.')
             + tells([
                 ('<em>Each</em>, <em>every</em>, <em>one of</em>', 'These words point to one at a time.<br><em>Each of the ferries has <b>its</b> own bell.</em>'),
                 ('A group noun', 'Words such as <em>team</em>, <em>crew</em>, <em>committee</em>, <em>company</em> and <em>orchestra</em> name one group. In American English they usually take <em>it</em> and <em>its</em>.<br><em>The crew stores <b>its</b> gear below deck.</em>'),
                 ('An <em>-ing</em> activity', 'An activity counts as one thing.<br><em>Mending nets takes patience, but <b>it</b> saves money.</em>'),
             ], 3)
             + p('The verb gives you a second clue. <em>Has</em>, <em>stores</em> and <em>takes</em> are singular, so the pronoun is too.', 'margin:12px 0 0;')
             + p('<em>And</em> works the other way. Two nouns joined by <em>and</em> make a plural: <em>The ferry and the tugboat share <b>their</b> dock.</em>', 'margin:8px 0 0;'), 0),
        tech('<em>Its</em> or <em>It\'s</em>, <em>Their</em> or <em>They\'re</em>: Count First, Then Expand', label('Concept')
             + p('Some questions put all four in the choices. Take them in two steps.')
             + two('Step 1: count the noun',
                   small('One thing: keep <em>its</em> and <em>it\'s</em>.<br>More than one: keep <em>their</em> and <em>they\'re</em>.'),
                   'Step 2: expand the contraction',
                   small('<em>It\'s</em> means <em>it is</em> or <em>it has</em>. <em>They\'re</em> means <em>they are</em>. If the two words do not fit the sentence, use the form with no apostrophe.'))
             + txt('The ferries are old, but ___ engines are new.')
             + p('More than one ferry, so <em>their</em> or <em>they\'re</em>. Expand it: <em>they are engines are new</em> does not work. The answer is <em>their</em>.')
             + p('SAT Grammar 6 covers the second step in full. ' + ext(G6, 'Open SAT Grammar 6: Apostrophes'), 'font-size:14px;margin-bottom:0;'), 1),
        tech('<em>-Self</em> Words Match Too', label('Concept')
             + p('<em>Itself</em>, <em>herself</em>, <em>himself</em> and <em>themselves</em> follow the same count. One use of these words is to stress the noun right before them.')
             + txt(N('The lighthouse') + ' ' + P('itself') + ' is small, but its light reaches twenty miles.', N('The keepers') + ' ' + P('themselves') + ' painted the tower.')
             + p('Ask which noun the word stresses, and count that noun.', 'margin-bottom:0;'), 2),
        tech('Nouns Match Too', label('Concept')
             + p('A noun that renames another noun follows the same count. Two people do not become one thing.')
             + two('One person',
                   txt(N('Rosa Mar&iacute;n') + ' trained for two years to become <b>a ferry pilot</b>.'),
                   'More than one',
                   txt(N('Rosa Mar&iacute;n and her brother') + ' trained for two years to become <b>ferry pilots</b>.'))
             + p('The check is the same as for a pronoun: find the noun and count it.', 'margin-bottom:0;'), 0),
        idea('<strong>One person, no name.</strong> For a person whose pronoun the text does not give, such as <em>a student</em> or <em>an architect</em>, many writers now use <em>they</em>, and older guides call for <em>he or she</em>. The questions on this sheet do not depend on that choice.'),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>Its</em> and <em>it\'s</em> are singular. <em>Their</em> and <em>they\'re</em> are plural. Count the noun first.')
            + p('<strong>Find the noun and count it.</strong> Whose best defense? <em>Emperor penguins.</em> More than one, so <em>their</em> or <em>they\'re</em>.')
            + p('<strong>Match, then put the noun back.</strong> Expand the contraction: <em>when they are best defense against the cold is</em> does not work. The answer is <strong>their</strong>. <em>The penguins&rsquo; best defense is a tight huddle.</em>')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('What invites a guest conductor? <em>The Vienna Philharmonic</em>, an orchestra. A group noun counts as one thing, and the singular verbs <em>has</em> and <em>invites</em> agree: <strong>it</strong>.'))
             + t2 + check(
            p('The noun is <em>Each</em>, which points to one planet at a time, and the singular verb <em>follows</em> agrees. One thing that owns a path: <strong>its</strong>. <em>It\'s</em> would mean <em>it is</em>.'))
             + t3 + check(
            p('Which noun does the blank stress? <em>The handprints</em>, right before it. More than one: <strong>themselves</strong>.')), 2),
        tech('Try It: Look-Alike Pairs', label('Try It')
             + p('Find the noun and count it. The first two items are a pair.') + drills, 0),
    ])


# ====================================================================== NAME IT
def tab_name():
    K = 'Clear or not clear?'
    we = lq('Jupiter and Saturn are the two largest planets in the solar system. ___ has more than three times the mass of the other.',
            ['It', 'They', 'This', 'Jupiter'], 3, 'Name it worked example', 'Two nouns could fit')
    t1 = lq('A new footbridge across the river opened last spring. It cut the walk from the east bank to the market to five minutes. ___ can now make the trip without crossing a busy road.',
            ['They', 'Residents', 'It', 'Those'], 1, 'Name it try it 1', 'Noun not in the text')
    t2 = lq('In the 1850s, the physician John Snow mapped cases of cholera in London and traced them to a single water pump. ___ helped launch the modern study of how diseases spread.',
            ['This', 'That', 'This investigation', 'These'], 2, 'Name it try it 2', 'This plus a noun')
    t3 = lq('The Tigris and the Euphrates rise in the mountains of eastern Turkey. ___ flow southeast through Iraq before joining near the Persian Gulf.',
            ['They', 'It', 'This', 'The Tigris'], 0, 'Name it try it 3', 'A pronoun is clear')
    drills = ''.join([
        choose('tiK1', 'The ferry passed the tugboat as <b>it</b> entered the harbor.', CLEAR, 1,
               '<em>It</em> could be the ferry or the tugboat. Both are one thing, and either could enter the harbor. Name it: <em>as the tugboat entered the harbor</em>.', K,
               qtext='The ferry passed the tugboat as it entered the harbor. (it)'),
        choose('tiK2', 'The ferry passed the fishing boats as <b>they</b> entered the harbor.', CLEAR, 0,
               '<em>They</em> is plural, and the only plural noun is <em>the fishing boats</em>. One noun to point to, so the pronoun is clear.', K,
               qtext='The ferry passed the fishing boats as they entered the harbor. (they)'),
        choose('tiK3', 'Rosa told her sister that <b>she</b> had won the race.', CLEAR, 1,
               '<em>She</em> could be Rosa or her sister. Name it: <em>Rosa told her sister that her sister had won</em>, or reword the sentence.', K,
               qtext='Rosa told her sister that she had won the race. (she)'),
        choose('tiK4', 'Rosa told her brothers that <b>they</b> had won the race.', CLEAR, 0,
               '<em>They</em> is plural, and the only plural noun is <em>her brothers</em>. The pronoun is clear.', K,
               qtext='Rosa told her brothers that they had won the race. (they)'),
    ])
    return ''.join([
        sec(1, 'When a Pronoun Is Not Enough'),
        card(p('A pronoun works only when the reader can tell which noun it stands for. It can be unclear in two ways.')
             + tells([
                 ('Two nouns could fit', '<em>The captain radioed the harbor pilot before <b>she</b> left the dock.</em><br>Who left the dock, the captain or the pilot? The sentence does not say.'),
                 ('The noun is not in the text', '<em>The ferry has a small caf&eacute; on its upper deck. <b>They</b> pour coffee from six in the morning.</em><br>Who are <em>they</em>? No plural noun has appeared.'),
             ])
             + p('In both cases the fix is the same: <strong>name it</strong>. Use a noun in place of the pronoun.', 'margin:12px 0 6px;')
             + txt('The captain radioed the harbor pilot before <b>the pilot</b> left the dock.' + GOOD,
                   'The ferry has a small caf&eacute; on its upper deck. <b>The servers</b> pour coffee from six in the morning.' + GOOD)
             + hbox(p('<strong>The check:</strong> point from the pronoun to one noun in the text. If you can point to two, or to none, the pronoun is not clear.', 'margin:0;'))),
        tech('A Noun Among the Pronouns', label('Concept')
             + p('In these questions, most of the choices are pronouns and one choice is a noun. That noun is often the answer, but check before you choose it.')
             + p('<strong>1.</strong> Try each pronoun. Point to its noun in the text.<br><strong>2.</strong> If one pronoun has one noun to point to, and it matches that noun, the pronoun is right.<br><strong>3.</strong> If the pronouns point to two nouns, or to none, choose the noun.')
             + two('The noun is needed',
                   txt('The lighthouse stands beside the keeper\'s cottage. ___ was rebuilt after a storm in 1920.')
                   + small('Choices: ' + chips('It', 'They', 'This', 'The cottage') + '<br><em>It</em> could be the lighthouse or the cottage. <strong>The cottage</strong> names it.'),
                   'A pronoun is clear',
                   txt('The lighthouse and the keeper\'s cottage were built in 1871. ___ still stand on the point.')
                   + small('Choices: ' + chips('It', 'They', 'This', 'The cottage') + '<br>Two buildings joined by <em>and</em>, and the plural verb <em>stand</em>: <strong>They</strong>.'))
             + p('In the second pair, <em>The cottage still stand</em> does not agree, and it leaves out the lighthouse. A noun in the choices still has to fit the sentence.', 'margin-bottom:0;'), 0),
        tech('<em>This</em> and <em>That</em> Often Need a Noun', label('Concept')
             + p('<em>This</em>, <em>that</em>, <em>these</em> and <em>those</em> can stand alone, but alone they are often vague. When one choice adds a noun after the word, that choice is usually the clear one.')
             + two('Vague',
                   txt('Keepers once trimmed the lamp\'s wick every four hours through the night. <b>This</b> ended when the light was wired for electricity.')
                   + small('This what? The wick, the lamp or the night?'),
                   'Clear',
                   txt('Keepers once trimmed the lamp\'s wick every four hours through the night. <b>This routine</b> ended when the light was wired for electricity.')
                   + small('<em>Routine</em> sums up what the sentence before described.'))
             + p('The added noun has to fit what the text described. <em>This routine</em> fits a task repeated every four hours. <em>This building</em> would not.', 'margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> Three pronouns and one noun. Check whether a pronoun would be clear.')
            + p('<strong>Find the noun.</strong> The verb <em>has</em> is singular, so <em>They</em> is out. <em>It</em> needs one noun to point to, and the text has just named two planets. <em>This</em> has the same problem.')
            + p('<strong>Name it.</strong> Only <strong>Jupiter</strong> tells the reader which planet has more mass.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('Who can make the trip? The text has named a footbridge, a river, a bank, a market and a walk, and none of them walks to the market. <em>They</em> and <em>Those</em> have no noun to point to. <em>It</em> would be the bridge. Only <strong>Residents</strong> names the people.'))
             + t2 + check(
            p('What helped launch the study of how diseases spread? Not the pump and not the cases. It was the work described in the whole first sentence. <em>This</em> and <em>That</em> leave the reader to guess, and <em>These</em> is plural. <strong>This investigation</strong> names it.'))
             + t3 + check(
            p('Two rivers joined by <em>and</em>, and the plural verb <em>flow</em>: <strong>They</strong> is clear. <em>It flow</em> and <em>The Tigris flow</em> do not agree, and one river cannot join itself.')), 0),
        tech('Try It: Clear or Not Clear?', label('Try It')
             + p('Look at the pronoun in bold. Can you point to one noun that it stands for?') + drills, 1),
    ])


# ====================================================================== WHO, WHOM, WHICH
def tab_who():
    K = 'Who, whom or which?'
    we = lq('The marine geologist Marie Tharp, ___ drew the first detailed maps of the Atlantic Ocean floor, showed that a deep valley runs along the Mid-Atlantic Ridge.',
            ['whom', 'who', 'which', 'she'], 1, 'Who whom which worked example', 'Who before a verb')
    t1 = lq("The museum's new exhibit honors the lighthouse keepers and ferry pilots for ___ the harbor was a second home.",
            ['who', 'which', 'whom', 'whose'], 2, 'Who whom which try it 1', 'Whom after of, with, for')
    t2 = lq('The Voyager 1 spacecraft, ___ left Earth in 1977, is now the most distant object that humans have built.',
            ['which', 'who', 'whom', 'it'], 0, 'Who whom which try it 2', 'Which for a thing')
    t3 = lq("The 1893 World's Fair in Chicago drew about 27 million visitors, many of ___ saw electric lights on a grand scale for the first time.",
            ['who', 'them', 'which', 'whom'], 3, 'Who whom which try it 3', 'Whom after of, with, for')
    drills = ''.join([
        choose('tiW1', 'The neighbor ___ feeds our cat lives upstairs.', ['who', 'whom'], 0,
               'A verb, <em>feeds</em>, comes right after the blank: <em>who</em>. Check: <em>She feeds our cat.</em>', K),
        choose('tiW2', 'The neighbor to ___ we gave a key lives upstairs.', ['who', 'whom'], 1,
               '<em>To</em> comes right before the blank: <em>whom</em>. Check: <em>We gave a key to her.</em>', K),
        choose('tiW3', 'The clock, ___ was built in 1890, still keeps time.', ['who', 'which'], 1,
               'A clock is a thing: <em>which</em>.', K),
        choose('tiW4', 'The class has thirty students, most of ___ walk to school.', ['who', 'whom'], 1,
               'After <em>most of</em>, the word is <em>whom</em>, even with a verb next. Check: <em>Most of them walk to school.</em>', K),
    ])
    return ''.join([
        sec(1, 'Person or Thing?'),
        card(p('<em>Who</em>, <em>whom</em>, <em>which</em> and <em>whose</em> start a piece that describes the noun right before them. The first question is whether that noun is a person or a thing.')
             + tells([
                 ('People: <em>who</em>, <em>whom</em>', '<em>the pilot <b>who</b> steers the ferry</em>'),
                 ('Things: <em>which</em>', '<em>the ferry, <b>which</b> leaves at dawn</em>'),
                 ('Both: <em>whose</em>', '<em>a pilot <b>whose</b> route crosses the bay</em><br><em>a town <b>whose</b> harbor stays free of ice</em>'),
             ], 3)
             + p('<em>That</em> can also start one of these pieces for a thing: <em>the ferry that leaves at dawn</em>. SAT Grammar 4 covers the commas that go with <em>that</em> and <em>which</em>. ' + ext(C2, 'Open SAT Grammar 4: Commas 2'), 'margin:12px 0 0;')
             + p('<em>Whose</em> is a possessive, like <em>its</em> and <em>their</em>, so it has no apostrophe. <em>Who\'s</em> means <em>who is</em> or <em>who has</em>.', 'margin:8px 0 0;')
             + p('Agreement and clear reference are the main part of this sheet. Work through the first three Learn tabs before this one.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);')),
        tech('<em>Who</em> or <em>Whom</em>?', label('Concept')
             + p('Two checks cover most <em>who</em> and <em>whom</em> choices. Both look at the word next to the blank.')
             + two('A verb comes right after: <em>who</em>',
                   txt('The pilot ' + P('who') + ' ' + U('steers') + ' the ferry has worked here for twenty years.')
                   + small('<em>Steers</em> is a verb, so <em>who</em>.'),
                   '<em>Of</em>, <em>with</em> or <em>for</em> comes right before: <em>whom</em>',
                   txt('The pilot ' + U('with') + ' ' + P('whom') + ' she trained has retired.')
                   + small('<em>With</em> comes right before, so <em>whom</em>.'))
             + p('Other words that take <em>whom</em> after them include <em>to</em>, <em>from</em>, <em>by</em> and <em>about</em>. Grammar books call these words prepositions.')
             + hbox(p('<strong>The check:</strong> answer the piece with <em>he</em> or <em>him</em>, or with <em>they</em> or <em>them</em>. <em>He steers the ferry</em>: <em>who</em>. <em>She trained with him</em>: <em>whom</em>. <em>Him</em>, <em>them</em> and <em>whom</em> all end in <em>m</em>.', 'margin:0;'))
             + p('<strong>One pattern to know.</strong> After <em>some of</em>, <em>many of</em>, <em>most of</em>, <em>all of</em> and <em>both of</em>, the word is <em>whom</em>, even when a verb follows. The word <em>of</em> decides.', 'margin:12px 0 6px;')
             + txt('The ferry carries sixty passengers, most ' + U('of') + ' ' + P('whom') + ' commute to the city.')
             + p('The check agrees: <em>Most of them commute to the city.</em>', 'margin-bottom:0;'), 0),
        tech('<em>Where</em>, <em>When</em> and <em>In Which</em>', label('Concept')
             + p('In formal writing, <em>where</em> points back to a place and <em>when</em> points back to a time. For anything else, such as a book, a study or a process, use <em>in which</em>.')
             + txt('the harbor ' + P('where') + ' the ferries dock', 'the winter ' + P('when') + ' the bay froze', 'a logbook ' + P('in which') + ' the keeper recorded each ship')
             + p('<em>In which</em> can also take the place of <em>where</em> or <em>when</em>. Either way, <em>in</em> appears once: <em>the harbor in which the ferries dock</em>, not <em>the harbor in which the ferries dock in</em>.', 'margin-bottom:0;'), 1),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>Who</em>, <em>whom</em> and <em>which</em>, plus <em>she</em>. Start with person or thing.')
            + p('<strong>Find the noun.</strong> The piece describes <em>Marie Tharp</em>, a person, so <em>which</em> is out. A verb, <em>drew</em>, comes right after the blank.')
            + p('<strong>Match and check.</strong> A verb right after: <strong>who</strong>. Check: <em>She drew the first detailed maps.</em> <em>She</em> in the blank would put a whole sentence between the two commas, and the piece would no longer lift out.')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('The piece describes keepers and pilots, who are people, so <em>which</em> is out. <em>For</em> comes right before the blank: <strong>whom</strong>. Check: <em>The harbor was a second home for them.</em> <em>Whose</em> would need a noun that belongs to them right after it.'))
             + t2 + check(
            p('A spacecraft is a thing: <strong>which</strong>. <em>It</em> would put a whole sentence between the two commas.'))
             + t3 + check(
            p('<em>Many of</em> comes right before the blank, and visitors are people: <strong>whom</strong>. Check: <em>Many of them saw electric lights.</em> In the blank, <em>them</em> would leave a complete sentence on each side of a comma, which SAT Grammar 2 calls a comma splice.')), 0),
        tech('Try It: Who, Whom or Which?', label('Try It')
             + p('Person or thing? Then look at the word next to the blank.') + drills, 1),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KN, KC, KW = 'One or more than one?', 'Clear or not clear?', 'Who, whom or which?'
    A = ''.join([
        noun('skA1', ['The tide pools', 'fill', 'at high tide.', '[They]', 'drain again', 'about six hours later'], 0, 'The tide pools drain again about six hours later',
             'What drains again? <em>The tide pools</em>, in the sentence before.',
             {1: NOT_NOUN, 2: '<em>High tide</em> is one event, and <em>they</em> is plural. Ask what drains.',
              3: '<em>Drain again</em> is what they do. Ask what <em>they</em> are.', 4: '<em>About six hours later</em> says when. Ask what drains.'}, scored=True),
        noun('skA2', ['The letters', 'in the old trunk', 'had faded, so', 'the archivist', 'copied', '[them]', 'by hand'], 0, 'the archivist copied the letters by hand',
             'What did the archivist copy? <em>The letters.</em> The noun is at the start of the sentence, past two nearer nouns.',
             {1: '<em>The old trunk</em> is one thing, and <em>them</em> is plural. Ask what the archivist copied.', 2: NOT_NOUN,
              3: '<em>The archivist</em> does the copying. Ask what gets copied.', 4: NOT_NOUN, 5: '<em>By hand</em> says how. Ask what gets copied.'}, scored=True),
        noun('skA3', ['The cost', 'of the repairs', 'worried', 'the owner', 'until the city agreed to pay for', '[them]'], 1, 'the city agreed to pay for the repairs',
             'What did the city agree to pay for? <em>The repairs.</em> The noun is inside the phrase that starts with <em>of</em>. For a pronoun, that is fine.',
             {0: '<em>The cost</em> is one thing, and <em>them</em> is plural. Ask what the city pays for.', 2: NOT_NOUN,
              3: '<em>The owner</em> is one person, and <em>them</em> is plural. Ask what the city pays for.',
              4: '<em>The city</em> does the paying, and it is one thing. Ask what the city pays for.'}, scored=True),
        noun('skA4', ['The volcano', 'has been quiet for centuries, but', 'scientists', 'still watch', '[it]', 'closely'], 0, 'scientists still watch the volcano closely',
             'What do scientists watch? <em>The volcano.</em> One thing, so <em>it</em>.',
             {1: '<em>Centuries</em> says how long, and the word is plural. <em>It</em> stands for one thing. Ask what scientists watch.',
              2: '<em>Scientists</em> do the watching, and the word is plural. <em>It</em> stands for one thing.', 3: NOT_NOUN, 4: NOT_NOUN}, scored=True),
        noun('skA5', ['After the storm,', 'the farmers', 'checked', 'the orchard', 'and counted', '[its]', 'fallen trees'], 3, "the farmers counted the orchard's fallen trees",
             'Whose fallen trees? <em>The orchard</em>&rsquo;s. One orchard, so <em>its</em>.',
             {0: '<em>The storm</em> knocked the trees down, but the trees belong to the orchard. Ask whose trees were counted.',
              1: '<em>The farmers</em> is plural, and <em>its</em> stands for one thing. Ask whose trees were counted.', 2: NOT_NOUN, 4: NOT_NOUN,
              5: '<em>Fallen trees</em> are what the orchard has. Ask whose they are.'}, scored=True),
        noun('skA6', ['The Arctic tern', 'spends the northern summer', 'in the Arctic.', '[It]', 'then flies to Antarctica', 'for the southern summer'], 0,
             'The Arctic tern then flies to Antarctica for the southern summer',
             'What flies to Antarctica? <em>The Arctic tern.</em> A summer and a place do not fly.',
             {1: '<em>The northern summer</em> is a season, and a season does not fly. Ask what flies to Antarctica.',
              2: '<em>The Arctic</em> is a place, and a place does not fly. Ask what flies to Antarctica.',
              3: '<em>Then flies to Antarctica</em> is what it does. Ask what <em>it</em> is.',
              4: '<em>The southern summer</em> says when. Ask what makes the flight.'}, scored=True),
    ])
    B = ''.join([
        choose('skB1', 'The library extended ___ hours for exam week.', ['its', 'their'], 0,
               'Whose hours? <em>The library.</em> One library: <em>its</em>.', KN, scored=True),
        choose('skB2', 'The two libraries extended ___ hours for exam week.', ['its', 'their'], 1,
               'Whose hours? <em>The two libraries.</em> More than one: <em>their</em>.', KN, scored=True),
        choose('skB3', 'Every one of the bridges has ___ own name.', ['its', 'their'], 0,
               '<em>Every one</em> points to one bridge at a time, and the singular verb <em>has</em> agrees: <em>its</em>.', KN, scored=True),
        choose('skB4', 'The committee publishes ___ report each spring.', ['its', 'their'], 0,
               '<em>Committee</em> is a group noun. It names one group, and the singular verb <em>publishes</em> agrees: <em>its</em>.', KN, scored=True),
        choose('skB5', 'The first solar panels on the school faced east. ___ panels were moved to the south roof a year later.', ['This', 'These'], 1,
               '<em>Panels</em> is plural, so the word in front of it is plural too: <em>These panels</em>.', KN, scored=True),
        choose('skB6', 'The recipe is simple, but the ingredients ___ are hard to find.', ['itself', 'themselves'], 1,
               'The blank stresses <em>the ingredients</em>, right before it. More than one: <em>themselves</em>.', KN, scored=True),
    ])
    C = ''.join([
        choose('skC1', 'When the bus reached the station, <b>it</b> was already full.', CLEAR, 1,
               '<em>It</em> could be the bus or the station. Both are one thing, and either could be full. Name it: <em>the bus was already full</em>.', KC, scored=True,
               qtext='When the bus reached the station, it was already full. (it)'),
        choose('skC2', 'When the buses reached the station, <b>they</b> were already full.', CLEAR, 0,
               '<em>They</em> is plural, and the only plural noun is <em>the buses</em>. The pronoun is clear.', KC, scored=True,
               qtext='When the buses reached the station, they were already full. (they)'),
        choose('skC3', 'Maya emailed her aunt after <b>she</b> got home.', CLEAR, 1,
               '<em>She</em> could be Maya or her aunt. Name it: <em>after her aunt got home</em>.', KC, scored=True,
               qtext='Maya emailed her aunt after she got home. (she)'),
        choose('skC4', 'Maya emailed her cousins after <b>they</b> got home.', CLEAR, 0,
               '<em>They</em> is plural, and the only plural noun is <em>her cousins</em>. The pronoun is clear.', KC, scored=True,
               qtext='Maya emailed her cousins after they got home. (they)'),
        choose('skC5', 'The park has a new playground. <b>They</b> finished the work in May.', CLEAR, 1,
               'Who are <em>they</em>? The text has named a park and a playground, and no plural noun. Name it: <em>The builders finished the work in May.</em>', KC, scored=True,
               qtext='The park has a new playground. They finished the work in May. (They)'),
        choose('skC6', 'The builders gave the park a new playground. <b>They</b> finished the work in May.', CLEAR, 0,
               '<em>They</em> is plural, and the only plural noun is <em>the builders</em>. The pronoun is clear.', KC, scored=True,
               qtext='The builders gave the park a new playground. They finished the work in May. (They)'),
    ])
    D = ''.join([
        choose('skD1', 'The doctor ___ treated my grandfather has retired.', ['who', 'whom'], 0,
               'A verb, <em>treated</em>, comes right after the blank: <em>who</em>. Check: <em>She treated my grandfather.</em>', KW, scored=True),
        choose('skD2', 'The doctor from ___ I got the advice has retired.', ['who', 'whom'], 1,
               '<em>From</em> comes right before the blank: <em>whom</em>. Check: <em>I got the advice from her.</em>', KW, scored=True),
        choose('skD3', 'The essay, ___ won a state prize, is about her hometown.', ['who', 'which'], 1,
               'An essay is a thing: <em>which</em>.', KW, scored=True),
        choose('skD4', 'The author ___ wrote the essay is sixteen.', ['who', 'which'], 0,
               'An author is a person: <em>who</em>.', KW, scored=True),
        choose('skD5', 'The team has twelve players, all of ___ are under eighteen.', ['who', 'whom'], 1,
               'After <em>all of</em>, the word is <em>whom</em>, even with a verb next. Check: <em>All of them are under eighteen.</em>', KW, scored=True),
        choose('skD6', 'She thanked the coach ___ had taught her to swim.', ['who', 'whom'], 0,
               'A verb, <em>had taught</em>, comes right after the blank: <em>who</em>. Check: <em>He had taught her to swim.</em>', KW, scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with finding the noun is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Tap the Noun', 'The pronoun is boxed in gold. Tap the piece that it stands for. If you tap another piece, the feedback says why it is not the noun.', A, 0),
        setbox('B', 'One or More Than One?', 'Find the noun and count it, then choose the word that matches. The first two items are a pair.', B, 1),
        setbox('C', 'Clear or Not Clear?', 'Look at the pronoun in bold. Can you point to one noun that it stands for? The items come in pairs.', C, 2),
        setbox('D', 'Who, Whom or Which?', 'Person or thing? Then look at the word next to the blank.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    FN, OM, NI, WW = SKILL_ORDER
    q('The baobab tree stores water in its swollen trunk during the rainy season. ___ can then survive months of drought that would kill most other trees.',
      ['They', 'It', 'These', 'Those'], 1, FN, 'Sentence before',
      'What can survive months of drought? <em>The baobab tree</em>, in the sentence before. The text uses a singular noun, and <em>its</em> agrees with it. One tree: <em>It</em>.')
    q('Wind turbines are often built along ridges, where steady wind keeps ___ blades turning for much of the year.',
      ['its', "one's", 'their', 'your'], 2, OM, 'Its or their',
      'Whose blades? <em>Wind turbines</em>, at the start of the sentence. More than one turbine: <em>their</em>. The singular noun <em>wind</em> is nearer, but wind has no blades.')
    q('Tenzing Norgay and Edmund Hillary reached the summit of Mount Everest on May 29, 1953. ___ was a beekeeper from New Zealand and had first climbed in the Himalayas only two years earlier.',
      ['He', 'They', 'It', 'Hillary'], 3, NI, 'Two nouns could fit',
      'The text has just named two men, so <em>He</em> could be either one. <em>They was</em> does not agree, and <em>It</em> is not used for a person. Only <em>Hillary</em> tells the reader who the beekeeper was.')
    q('The mathematician Emmy Noether, ___ showed in 1915 that symmetries in physics are linked to conservation laws, taught for years without pay.',
      ['who', 'whom', 'which', 'she'], 0, WW, 'Who before a verb',
      'The piece describes <em>Emmy Noether</em>, a person, and a verb, <em>showed</em>, comes right after the blank: <em>who</em>. Check: <em>She showed.</em> In the blank, <em>she</em> would put a whole sentence between the two commas.')
    q('Tardigrades are tiny animals that live in moss and wet soil. When their home dries out, ___ into a dry ball and can stay that way for years.',
      ['it curls', 'this curls', 'they curl', 'one curls'], 2, FN, 'Past a nearer noun',
      'What curls into a ball? <em>Tardigrades.</em> The nearer noun <em>home</em> is singular, but the home is what dries out. More than one animal: <em>they curl</em>. The word <em>their</em> earlier in the sentence agrees.')
    q("Founded in 1958, NASA is best known for sending astronauts to the Moon, but ___ also studies Earth's climate from orbit.",
      ['it', 'they', 'he', 'these'], 0, OM, 'Group noun',
      'What studies the climate? <em>NASA.</em> An organization counts as one thing, and the singular verb <em>studies</em> agrees: <em>it</em>. The plural noun <em>astronauts</em> is nearer, but <em>they studies</em> does not agree.')
    q('The nest of leafcutter ants can reach several meters underground, where ___ grow a fungus on chewed leaves.',
      ['it', 'this', 'that', 'they'], 3, FN, 'Inside a phrase',
      'What grows a fungus? <em>Leafcutter ants.</em> The noun is inside the phrase that starts with <em>of</em>, and the subject of the sentence is <em>the nest</em>. For a pronoun, the meaning decides. More than one ant: <em>they</em>. The plural verb <em>grow</em> agrees.')
    q('In 1810, the French cook Nicolas Appert showed that food sealed in a glass jar and then boiled would keep for months. ___ made it possible to carry safe meals on long sea voyages.',
      ['This', 'This discovery', 'That', 'It'], 1, NI, 'This plus a noun',
      'What made safe meals possible? Not the jar and not the food. It was what Appert showed, which the whole first sentence describes. <em>This</em>, <em>That</em> and <em>It</em> leave the reader to guess. <em>This discovery</em> names it.')
    q('The cheetah is the fastest land animal, but ___ speed comes at a cost: after a sprint, the cat often has to rest before it can eat.',
      ["it's", 'their', "they're", 'its'], 3, OM, "Its, it's, their, they're",
      'Count first: the text says <em>The cheetah</em> and <em>the cat</em>, one animal, so <em>their</em> and <em>they\'re</em> are out. Then expand: <em>it is speed comes at a cost</em> does not work. The answer is <em>its</em>.')
    q('Archaeologists found the clay tablets in the ruins of a palace library, where a fire had baked ___ hard enough to last more than two thousand years.',
      ['them', 'it', 'this', 'one'], 0, FN, 'Past a nearer noun',
      'What did the fire bake hard? <em>The clay tablets.</em> The nearer nouns <em>library</em> and <em>fire</em> are singular, but clay is what a fire bakes hard. More than one tablet: <em>them</em>.')
    q('The astronomer Caroline Herschel began her career as an assistant to her brother William, for ___ she recorded observations night after night.',
      ['who', 'whom', 'which', 'he'], 1, WW, 'Whom after of, with, for',
      'The piece describes <em>William</em>, a person, and <em>for</em> comes right before the blank: <em>whom</em>. Check: <em>She recorded observations for him.</em>')
    q('Europa, one of the moons of Jupiter, is thought to hide a salty ocean beneath ___ icy surface.',
      ['their', "it's", 'its', 'these'], 2, OM, 'Each, every, one of',
      'Whose icy surface? <em>Europa</em>, which is one moon. The plural noun <em>moons</em> sits inside the piece between the commas. One thing that owns a surface: <em>its</em>. <em>It\'s</em> would mean <em>it is</em>.')
    q('Braille is a system of raised dots that stand for letters and numbers. By moving a fingertip across each line, ___ can read more than a hundred words per minute.',
      ['they', 'it', 'these', 'experienced readers'], 3, NI, 'Noun not in the text',
      'Who can read a hundred words per minute? The text has named dots, letters and numbers, and none of them reads. No noun for the people has appeared, so a pronoun has nothing to point to. <em>Experienced readers</em> names them.')
    q('The human eye can tell apart millions of colors, yet ___ sees only a narrow band of the light that reaches Earth.',
      ['it', 'they', 'these', 'we'], 0, FN, 'Word on the page',
      'What sees a narrow band of light? <em>The human eye.</em> The text uses a singular noun for eyes in general, and the singular verb <em>sees</em> agrees: <em>it</em>. The plural noun <em>colors</em> is nearer, but colors do not see.')
    q('The physicist Chien-Shiung Wu left China in 1936, when she was twenty-four, to study in California. Two decades later, ___ experiments overturned a principle that had gone unquestioned for thirty years.',
      ['their', 'her', 'its', "one's"], 1, OM, 'A named person',
      'Whose experiments? <em>Chien-Shiung Wu</em>&rsquo;s. She is one person, and the text already uses <em>she</em> for her, so the blank takes <em>her</em>.')
    q('The Polynesian navigators who settled the islands of the Pacific carried no compass. Out of sight of land, ___ steered by the stars, the ocean swells and the flight of birds.',
      ['he', 'it', 'they', 'one'], 2, FN, 'Sentence before',
      'Who steered by the stars? <em>The Polynesian navigators</em>, in the sentence before. More than one navigator: <em>they</em>.')
    q('The viola and the cello are both tuned to the notes C, G, D and A. ___ differ in size, and the cello sounds an octave lower.',
      ['It', 'They', 'This', 'The viola'], 1, NI, 'A pronoun is clear',
      'Two instruments joined by <em>and</em>, and the plural verb <em>differ</em>: <em>They</em> is clear. <em>The viola differ</em> does not agree, and one instrument cannot differ from itself. A noun in the choices still has to fit the sentence.')
    q('The frames in the gallery are covered in gold leaf, but the paintings ___ are plain ink drawings.',
      ['itself', 'herself', 'themselves', 'himself'], 2, OM, '-self words',
      'The blank stresses <em>the paintings</em>, right before it. More than one painting: <em>themselves</em>.')
    q('The Hubble Space Telescope, ___ astronauts repaired in orbit in 1993, has made more than a million observations.',
      ['which', 'who', 'whom', 'it'], 0, WW, 'Which for a thing',
      'The piece describes <em>the Hubble Space Telescope</em>, a thing: <em>which</em>. <em>Who</em> and <em>whom</em> are for people. <em>Astronauts</em> comes after the blank, but the blank points back to the noun before it.')
    q('When we look at the night sky, we are seeing old light. The glow that reaches ___ eyes from the nearest large galaxy left it about 2.5 million years ago.',
      ["one's", 'your', 'their', 'our'], 3, FN, 'We, you, one',
      'The text talks about people in general with <em>we</em>: <em>When we look, we are seeing.</em> The blank stays in the same family: <em>our</em> eyes.')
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: read the choices, find the noun and count it, then match and put the noun back. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. Highlighting the noun is a good habit here. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
             + p('On the SAT you have a little over a minute per Reading &amp; Writing question. Most of these are one or two sentences, so 15 minutes for these %d is a reasonable target.' % n, 'margin-bottom:0;')),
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
        card('<h3 style="margin:0 0 8px;">The eight rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Read the choices first', 'A singular pronoun beside a plural one means a match question. A noun among the pronouns means a clarity check. <em>Who</em>, <em>whom</em> and <em>which</em> mean person or thing.')
             + tip('Put the noun back', 'After you choose, reread the sentence with the noun in place of the pronoun: <em>The ferries return at noon.</em> It is a quick check, and it can catch a slip before you move on.'), 0),
        tech('Find the Noun',
             tip('Ask who or what', 'Start from the pronoun and ask who or what it stands for. The nearest noun is often not the answer.')
             + tip('Read the sentence before', 'When the blank opens a sentence, the noun is usually one sentence back.')
             + tip('Leave the phrases in', 'Crossing out a phrase that starts with <em>of</em> or <em>in</em> is a move for finding the subject of a verb. A pronoun can stand for a noun inside one of those phrases, so here the meaning decides.')
             + tip('Match the word on the page', '<em>The gray wolf</em> is singular even though there are many wolves. The pronoun is <em>it</em>.'), 1),
        tech('One or More Than One?',
             tip('Say the noun, then <em>it</em> or <em>they</em>', '<em>The ferry: it. The ferries: they.</em> Then pick the form that fits the blank: <em>its</em> or <em>their</em>, <em>this</em> or <em>these</em>, <em>itself</em> or <em>themselves</em>.')
             + tip('Looks plural, counts as one', '<em>Each</em>, <em>every</em>, <em>one of</em>, a group noun and an <em>-ing</em> activity take <em>it</em> and <em>its</em>. A singular verb nearby is a second clue.')
             + tip('Count first, then expand', 'With <em>its</em>, <em>it\'s</em>, <em>their</em> and <em>they\'re</em> in the choices, count the noun to remove two. Then expand the contraction.'), 2),
        tech('Name It',
             tip('Point to one noun', 'If a pronoun could point to two nouns, or to none, it is not clear. Choose the answer that names the person or thing.')
             + tip('A noun still has to fit', 'When one choice is a noun, check it the same way as the others. If a pronoun has one noun to point to and matches it, the pronoun is right.')
             + tip('<em>This</em> plus a noun', '<em>This</em> alone is often vague. <em>This routine</em> or <em>this discovery</em> tells the reader what is meant.'), 0),
        tech('Who, Whom, Which',
             tip('Person or thing first', '<em>Who</em> and <em>whom</em> are for people. <em>Which</em> is for things. <em>Whose</em> works for both.')
             + tip('Look at the word next to the blank', 'A verb right after: <em>who</em>. A word such as <em>of</em>, <em>with</em> or <em>for</em> right before: <em>whom</em>. To check, answer with <em>he</em> or <em>him</em>.'), 1),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The rings of Saturn look solid from Earth, but ___ are made of countless pieces of ice and rock.',
                ['it', 'they', 'this', 'one'], 1,
                'What is made of ice and rock? <em>The rings.</em> The singular nouns <em>Saturn</em> and <em>Earth</em> are nearer to the blank, but the rings are what the sentence describes. More than one ring, and the plural verb <em>are</em> agrees: <em>they</em>.')
    e2 = exit_q(2, 'Fireflies are not flies at all: they are beetles. On summer evenings, ___ flashes help males and females find each other.',
                ['its', "it's", "they're", 'their'], 3,
                'Count first: <em>Fireflies</em> is plural, so <em>its</em> and <em>it\'s</em> are out. Then expand: <em>they are flashes help</em> does not work. The answer is <em>their</em>.')
    e3 = exit_q(3, 'The new water tower was designed by an engineer and built by a local contractor. Twenty years later, ___ still inspects its tank every spring.',
                ['he', 'the engineer', 'they', 'it'], 1,
                'The text has named two people, so <em>he</em> could be either one. <em>They inspects</em> does not agree, and <em>it</em> would be the tower inspecting its own tank. Only <em>the engineer</em> tells the reader who does the inspecting.')
    e4 = exit_q(4, "The orchestra's first conductor was a violinist ___ had never led a group that large.",
                ['whom', 'which', 'who', 'he'], 2,
                'A violinist is a person, and a verb, <em>had</em>, comes right after the blank: <em>who</em>. Check: <em>He had never led a group that large.</em>')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3, e4,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices are pronouns. Make it an if-then. (Shape: "If the choices are <em>it</em> and <em>they</em>, <span style="white-space:nowrap;">I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review <em>its</em> and <em>it\'s</em>, and <em>their</em> and <em>they\'re</em>, go back to ' + ext(G6, 'SAT Grammar 6: Apostrophes'), 'font-size:14px;')
             + p('To review matching a verb to its subject, go back to ' + ext(G8, 'SAT Grammar 8: Verbs'), 'font-size:14px;')
             + p('For mixed practice with transitions and punctuation, try ' + ext(G7, 'SAT Grammar 7: Mixed Review'), 'font-size:14px;')
             + p('The grammar series continues with ' + ext(G10, 'SAT Grammar 10: Modifiers, Parallel Structure and Comparisons'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'noun': tab_noun(), 'count': tab_count(), 'name': tab_name(), 'who': tab_who(),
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
TAG_SOURCE = 'sat-grammar-pronouns-agreement-and-clear-reference'
TAG_DIFFICULTY = {
    'hard': 'P3 P13 P14 P15',
}
TAGS = {
    'tiG1': ('pronoun-one-or-more', {'B': ('form', 'Checked pronoun or noun first; the choices differ in one or more than one.'), 'C': ('form', 'Checked who, whom or which first; the choices differ in one or more than one.')}),
    'tiG2': ('pronoun-one-or-more', {'B': ('form', 'Checked pronoun or noun first; the choices differ in one or more than one.'), 'C': ('form', 'Checked who, whom or which first; the choices differ in one or more than one.')}),
    'tiG3': ('pronoun-unclear-name-it', {'A': ('form', 'Checked one or more than one first; the choices differ in a pronoun or a named noun.'), 'C': ('form', 'Checked who, whom or which first; the choices differ in a pronoun or a named noun.')}),
    'tiG4': ('pronoun-who-or-whom', {'A': ('form', 'Checked one or more than one first; the choices differ in who, whom and which.'), 'B': ('form', 'Checked pronoun or noun first; the choices differ in who, whom and which.')}),
    'L1': ('pronoun-word-on-the-page', {'A': ('form.pronoun-number', '"They" does not match the one word on the page, "cactus".'), 'C': ('form.pronoun-number', '"These" does not match "cactus".'), 'D': ('form.pronoun-number', '"Those" does not match "cactus".')}),
    'L2': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "reefs".'), 'B': ('form.pronoun-number', '"this" does not match "reefs".'), 'C': ('form.pronoun-number', '"one" does not match "reefs".')}),
    'L3': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "flamingos".'), 'C': ('form.pronoun-number', '"this" does not match "flamingos".'), 'D': ('form.pronoun-number', '"one" does not match "flamingos".')}),
    'L4': ('pronoun-keep-we-you-one', {'A': ('form.pronoun-shift', '"our" shifts away from "you", used in the rest of the text.'), 'B': ('form.pronoun-shift', '"one\'s" shifts away from "you", used in the rest of the text.'), 'D': ('form.pronoun-shift', '"their" shifts away from "you", used in the rest of the text.')}),
    'L5': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match "penguins".'), 'B': ('form.its-or-it-is', '"it\'s" expands to "it is"; the sentence needs the owner word.'), 'D': ('form.its-or-it-is', '"they\'re" expands to "they are"; the sentence needs the owner word.')}),
    'L6': ('pronoun-looks-plural-counts-as-one', {'A': ('form.pronoun-number', '"they" does not match the one orchestra.'), 'C': ('form.pronoun-number', '"these" does not match the one orchestra.'), 'D': ('form.pronoun-number', '"those" does not match the one orchestra.')}),
    'L7': ('pronoun-looks-plural-counts-as-one', {'A': ('form.pronoun-number', '"their" does not match "each", which counts as one.'), 'B': ('form.its-or-it-is', '"it\'s" expands to "it is"; the sentence needs the owner word.'), 'C': ('form.pronoun-number', '"these" does not match "each".')}),
    'L8': ('pronoun-self-words', {'B': ('form.pronoun-number', '"itself" does not match "handprints".'), 'C': ('form.pronoun-number', '"himself" does not match "handprints".'), 'D': ('form.pronoun-number', '"herself" does not match "handprints".')}),
    'tiC1': ('pronoun-one-or-more', {'B': ('form.pronoun-number', '"their" does not match "orchard".')}),
    'tiC2': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match "orchards".')}),
    'tiC3': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"their" does not match the one team.')}),
    'tiC4': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match two people joined by "and".')}),
    'L9': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', '"It" could mean Jupiter or Saturn.'), 'B': ('form.pronoun-number', '"They" does not match "has", which is about one planet.'), 'C': ('form.pronoun-unclear', '"This" could mean either planet.')}),
    'L10': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', '"They" stands for no noun in the text.'), 'C': ('form.pronoun-unclear', '"It" would mean the footbridge, which makes no trip.'), 'D': ('form.pronoun-unclear', '"Those" stands for no noun in the text.')}),
    'L11': ('pronoun-this-plus-noun', {'A': ('form.pronoun-unclear', '"This" alone does not say what helped.'), 'B': ('form.pronoun-unclear', '"That" alone does not say what helped.'), 'D': ('form.pronoun-unclear', '"These" alone does not say what helped.')}),
    'L12': ('pronoun-unclear-name-it', {'B': ('form.pronoun-number', '"It" does not match two rivers.'), 'C': ('form.pronoun-number', '"This" does not match two rivers.'), 'D': ('form', 'Names one river where both flow southeast; "They" is clear.')}),
    'tiK1': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'tiK2': ('pronoun-unclear-name-it', {'B': ('form', 'Calls a pronoun unclear when only one noun fits.')}),
    'tiK3': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'tiK4': ('pronoun-unclear-name-it', {'B': ('form', 'Calls a pronoun unclear when only one noun fits.')}),
    'skC1': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'skC2': ('pronoun-unclear-name-it', {'B': ('form', 'Calls a pronoun unclear when only one noun fits.')}),
    'skC3': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'skC4': ('pronoun-unclear-name-it', {'B': ('form', 'Calls a pronoun unclear when only one noun fits.')}),
    'skC5': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', 'Accepts a pronoun that could stand for two nouns.')}),
    'skC6': ('pronoun-unclear-name-it', {'B': ('form', 'Calls a pronoun unclear when only one noun fits.')}),
    'L13': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".'), 'C': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "who".'), 'D': ('boundary', '"she" starts a full sentence where the extra piece goes, so the sentence breaks.')}),
    'L14': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".'), 'B': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "whom".'), 'D': ('form.pronoun-form', '"whose" is the wrong form here; the sentence needs "whom".')}),
    'L15': ('pronoun-who-or-which', {'B': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "which".'), 'C': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "which".'), 'D': ('boundary', '"it" starts a full sentence where the extra piece goes, so the sentence breaks.')}),
    'L16': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".'), 'B': ('boundary.comma-splice', '"many of them saw ..." is a full sentence after only a comma.'), 'C': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "whom".')}),
    'tiW1': ('pronoun-who-or-whom', {'B': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".')}),
    'tiW2': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".')}),
    'tiW3': ('pronoun-who-or-which', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "which".')}),
    'tiW4': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".')}),
    'skD1': ('pronoun-who-or-whom', {'B': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".')}),
    'skD2': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".')}),
    'skD3': ('pronoun-who-or-which', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "which".')}),
    'skD4': ('pronoun-who-or-which', {'B': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "who".')}),
    'skD5': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".')}),
    'skD6': ('pronoun-who-or-whom', {'B': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".')}),
    'skB1': ('pronoun-one-or-more', {'B': ('form.pronoun-number', '"their" does not match "library".')}),
    'skB2': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match "libraries".')}),
    'skB3': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"their" does not match "every one", which counts as one.')}),
    'skB4': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"their" does not match the one committee.')}),
    'skB5': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"This" does not match "panels".')}),
    'skB6': ('pronoun-self-words', {'A': ('form.pronoun-number', '"itself" does not match "ingredients".')}),
    'P1': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"They" does not match "tree".'), 'C': ('form.pronoun-number', '"These" does not match "tree".'), 'D': ('form.pronoun-number', '"Those" does not match "tree".')}),
    'P2': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match "turbines".'), 'B': ('form.pronoun-shift', '"one\'s" shifts away from "the turbines", used in the rest of the text.'), 'D': ('form.pronoun-shift', '"your" shifts away from "the turbines", used in the rest of the text.')}),
    'P3': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', '"He" could mean Norgay or Hillary.'), 'B': ('form.pronoun-number', '"They" does not match "was", which is about one man.'), 'C': ('form.pronoun-unclear', '"It" stands for no person in the text.')}),
    'P4': ('pronoun-who-or-whom', {'B': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".'), 'C': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "who".'), 'D': ('boundary', '"she" starts a full sentence where the extra piece goes, so the sentence breaks.')}),
    'P5': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "tardigrades".'), 'B': ('form.pronoun-number', '"this" does not match "tardigrades".'), 'D': ('form.pronoun-number', '"one" does not match "tardigrades".')}),
    'P6': ('pronoun-looks-plural-counts-as-one', {'B': ('form.pronoun-number', '"they" does not match NASA, one agency.'), 'C': ('form', '"he" is for a person; NASA is an agency, so "it".'), 'D': ('form.pronoun-number', '"these" does not match NASA, one agency.')}),
    'P7': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "ants".'), 'B': ('form.pronoun-number', '"this" does not match "ants".'), 'C': ('form.pronoun-number', '"that" does not match "ants".')}),
    'P8': ('pronoun-this-plus-noun', {'A': ('form.pronoun-unclear', '"This" alone does not say what made it possible.'), 'C': ('form.pronoun-unclear', '"That" alone does not say what made it possible.'), 'D': ('form.pronoun-unclear', '"It" alone does not say what made it possible.')}),
    'P9': ('pronoun-one-or-more', {'A': ('form.its-or-it-is', '"it\'s" expands to "it is"; the sentence needs the owner word.'), 'B': ('form.pronoun-number', '"their" does not match "cheetah".'), 'C': ('form.its-or-it-is', '"they\'re" expands to "they are"; the sentence needs the owner word.')}),
    'P10': ('pronoun-find-the-noun', {'B': ('form.pronoun-number', '"it" does not match "tablets".'), 'C': ('form.pronoun-number', '"this" does not match "tablets".'), 'D': ('form.pronoun-number', '"one" does not match "tablets".')}),
    'P11': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "whom".'), 'C': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "whom".'), 'D': ('form.pronoun-form', '"he" is the wrong form here; the sentence needs "whom".')}),
    'P12': ('pronoun-looks-plural-counts-as-one', {'A': ('form.pronoun-number', '"their" does not match Europa, one moon.'), 'B': ('form.its-or-it-is', '"it\'s" expands to "it is"; the sentence needs the owner word.'), 'D': ('form.pronoun-number', '"these" does not match Europa, one moon.')}),
    'P13': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', '"they" stands for no noun in the text.'), 'B': ('form.pronoun-unclear', '"it" would mean Braille, which cannot read.'), 'C': ('form.pronoun-unclear', '"these" stands for no noun in the text.')}),
    'P14': ('pronoun-word-on-the-page', {'B': ('form.pronoun-number', '"they" does not match the one word on the page, "eye".'), 'C': ('form.pronoun-number', '"these" does not match "eye".'), 'D': ('form.pronoun-shift', '"we" shifts away from "the eye", used in the rest of the text.')}),
    'P15': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"their" does not match Wu, one person.'), 'C': ('form', '"its" is for a thing; Wu is a person, so "her".'), 'D': ('form.pronoun-shift', '"one\'s" shifts away from "Wu", used in the rest of the text.')}),
    'P16': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"he" does not match "navigators".'), 'B': ('form.pronoun-number', '"it" does not match "navigators".'), 'D': ('form.pronoun-number', '"one" does not match "navigators".')}),
    'P17': ('pronoun-unclear-name-it', {'A': ('form.pronoun-number', '"It" does not match two instruments.'), 'C': ('form.pronoun-number', '"This" does not match two instruments.'), 'D': ('form', 'Names one instrument where both differ in size; "They" is clear.')}),
    'P18': ('pronoun-self-words', {'A': ('form.pronoun-number', '"itself" does not match "paintings".'), 'B': ('form.pronoun-number', '"herself" does not match "paintings".'), 'D': ('form.pronoun-number', '"himself" does not match "paintings".')}),
    'P19': ('pronoun-who-or-which', {'B': ('form.pronoun-form', '"who" is the wrong form here; the sentence needs "which".'), 'C': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "which".'), 'D': ('boundary', '"it" starts a full sentence where the extra piece goes, so the sentence breaks.')}),
    'P20': ('pronoun-keep-we-you-one', {'A': ('form.pronoun-shift', '"one\'s" shifts away from "we", used in the rest of the text.'), 'B': ('form.pronoun-shift', '"your" shifts away from "we", used in the rest of the text.'), 'C': ('form.pronoun-shift', '"their" shifts away from "we", used in the rest of the text.')}),
    'E1': ('pronoun-find-the-noun', {'A': ('form.pronoun-number', '"it" does not match "rings".'), 'C': ('form.pronoun-number', '"this" does not match "rings".'), 'D': ('form.pronoun-number', '"one" does not match "rings".')}),
    'E2': ('pronoun-one-or-more', {'A': ('form.pronoun-number', '"its" does not match "fireflies".'), 'B': ('form.its-or-it-is', '"it\'s" expands to "it is"; the sentence needs the owner word.'), 'C': ('form.its-or-it-is', '"they\'re" expands to "they are"; the sentence needs the owner word.')}),
    'E3': ('pronoun-unclear-name-it', {'A': ('form.pronoun-unclear', '"he" could mean the engineer or the contractor.'), 'C': ('form.pronoun-unclear', '"they" could mean either person, or both.'), 'D': ('form.pronoun-unclear', '"it" cannot stand for a person.')}),
    'E4': ('pronoun-who-or-whom', {'A': ('form.pronoun-form', '"whom" is the wrong form here; the sentence needs "who".'), 'B': ('form.pronoun-form', '"which" is the wrong form here; the sentence needs "who".'), 'D': ('boundary.run-on', '"he had never led ..." is a full sentence run straight onto the first.')}),
    'skA1': 'pronoun-find-the-noun',
    'skA2': 'pronoun-find-the-noun',
    'skA3': 'pronoun-find-the-noun',
    'skA4': 'pronoun-find-the-noun',
    'skA5': 'pronoun-find-the-noun',
    'skA6': 'pronoun-find-the-noun',
}
# ---------------------------------------------------------------- END OF TAGS
