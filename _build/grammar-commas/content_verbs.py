"""SAT Grammar 8: Verbs, Agreement and Tense. Content only.

Every sentence, passage and question here is original to Learning Curve Collective.
A prep-book chapter on verbs was used for coverage and structure only; none of its sentences or questions are reused.
Fix content here and rebuild. Do not hand-edit the generated HTML.
"""
import lib
from lib import *
from content_commas1 import ext, inl, rule, tab_score, EX

TITLE = 'SAT Grammar 8: Verbs, Agreement and Tense'
FILE = 'SAT-Grammar-8-Verbs-Agreement-and-Tense.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Grammar Part 8 &bull; Verbs'
TIME = 900
SKILL_ORDER = ['Find the subject', 'Singular or plural', 'Match the time', 'Real verb']
EXTRA_JS = ['engine_choose.js', 'engine_subj.js']
EXTRA_CSS = ['extra_choose.css', 'extra_subj.css']
G2 = SITE + 'test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html'
C1 = SITE + 'test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html'
C2 = SITE + 'test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html'
C3 = SITE + 'test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'
G7 = SITE + 'test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html'
G9 = SITE + 'test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('subject', 'Find the Subject', 'techniques'), ('number', 'Singular or Plural?', 'techniques'),
               ('when', 'Match the Time', 'techniques'), ('realverb', 'Is It a Real Verb?', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]

CHECKS = ['Singular or plural', 'The time', 'A real verb']
SUBJ = []           # tap-the-subject items, for the key check


# ====================================================================== marks and small helpers
def S(t):
    """The subject, underlined in green."""
    return '<span class="sj">%s</span>' % t


def V(t):
    """The verb, boxed in gold."""
    return '<b class="vb">%s</b>' % t


def X(t):
    """A piece to skip, crossed out."""
    return '<span class="gone">%s</span>' % t


def U(t):
    """A time clue, underlined."""
    return '<u class="ul">%s</u>' % t


def chips(*words):
    return ' '.join('<span class="tword">%s</span>' % w for w in words)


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


def subj(sid, parts, ans, core, why, miss=None, scored=False):
    """Tap the subject of the boxed verb. `parts` are the pieces of the sentence in order. The piece written as [verb] is the
    boxed verb and cannot be tapped. `ans` is the index of the subject among the pieces that can be tapped, and `miss` gives the
    note shown when another piece is tapped. A piece that starts with a comma attaches to the piece before it.
    Painted by engine_subj.js on the tap-to-lift item's markup and saved state."""
    miss = miss or {}
    out, words, k = [], [], 0
    verb = ''
    for part in parts:
        glue = ' ' if out else ''
        if part.startswith(','):            # the opening comma is printed outside the piece, tight against the word before it
            glue, part = ', ', part[1:].strip()
        if part.startswith('['):
            assert part.endswith(']'), sid
            verb = part[1:-1]
            out.append(glue + V(ty(verb)))
            words.append(glue + verb)
        else:
            out.append(glue + '<span role="button" tabindex="0" class="lift-seg" data-t="%s"%s onclick="liftTap(this)" onkeydown="skKey(event, this)">%s</span>'
                       % (attr(ty(part)), (' data-miss="%s"' % attr_html(miss[k])) if k in miss else '', ty(part)))
            words.append(glue + part)
            k += 1
    tappable = [q.lstrip(', ') for q in parts if not q.startswith('[')]
    assert len(parts) - len(tappable) == 1 and 0 <= ans < k and all(0 <= i < k and i != ans for i in miss), sid
    assert len(miss) == k - 1, sid + ': every piece that is not the subject needs a note'
    sentence = ''.join(words) + '.'
    lib._sk(sid, 'Tap the subject', scored, sentence, core)
    SUBJ.append({'id': sid, 'sentence': sentence, 'pieces': tappable, 'ans': ans, 'verb': verb, 'core': plain(core)})
    return ('<div class="sk lift subjq" id="%s" data-extra="%d" data-core="%s" data-why="%s"><div class="lift-line">%s<span class="lift-end">.</span></div>'
            '<div class="lift-left"></div><div class="sk-fb"></div></div>' % (sid, ans, attr_html(core), attr_html(why), ''.join(out)))


def timeline(rows):
    """One row per verb form. marks: ('dot', pos), ('alt', pos, caption) or ('bar', start, end); pos is a percent, and now sits at 68."""
    out = ['<div class="tl">']
    for form, note, marks in rows:
        m = '<span class="tl-now"></span>'
        for mk in marks:
            if mk[0] == 'bar':
                m += '<span class="tl-bar" style="left:%d%%;width:%d%%;"></span>' % (mk[1], mk[2] - mk[1])
            else:
                m += '<span class="tl-dot%s" style="left:%d%%;"></span>' % (' alt' if mk[0] == 'alt' else '', mk[1])
                if len(mk) > 2:
                    m += '<span class="tl-cap" style="left:%d%%;">%s</span>' % (mk[1], ty(mk[2]))
        out.append('<div class="tl-row"><div class="tl-lab"><b>%s</b>%s</div><div class="tl-track" aria-hidden="true">%s</div></div>' % (ty(form), ty(note), m))
    out.append('<div class="tl-ends" aria-hidden="true"><span></span><span><span>&larr; past</span><span>future &rarr;</span></span></div></div>')
    return ''.join(out)


MARK_KEY = ('<p class="mark-key">In the examples on this sheet, the ' + S('subject') + ' is underlined in green, the ' + V('verb')
            + ' is boxed in gold, and a ' + X('piece you can skip') + ' is crossed out.</p>')


# ====================================================================== GAME PLAN
def rules_card():
    return ''.join([
        '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the skills you will use most often. Start here.</span>'
        '<span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred skills.</span></div>',
        rule(1, True, 'Find the subject first',
             'Start from the verb and ask who or what does it. Skip the pieces in between: a phrase that starts with a word such as <em>of</em> or <em>in</em>, extra information between commas, or a <em>that</em> piece.'
             + EX % '<em>The trail between the two lakes <b>closes</b> every winter.</em> What closes? <em>The trail.</em>', 'subject', 'Find the Subject'),
        rule(2, True, 'On a verb, <em>-s</em> means singular',
             'In the present, a singular subject takes the <em>-s</em> form, and a plural subject takes the form without it. The same split shows up in <em>is / are</em>, <em>was / were</em> and <em>has / have</em>.'
             + EX % '<em>The trail <b>closes</b>. The trails <b>close</b>.</em>', 'number', 'Singular or Plural?'),
        rule(3, True, 'Match the time',
             'Look for a time clue, then look at the other verbs in the passage. Stay in the same time unless a clue signals a change.'
             + EX % '<em>In 1990, the park <b>added</b> six trails. Next year, it <b>will add</b> two more.</em>', 'when', 'Match the Time'),
        rule(4, False, 'When the order is flipped, look after the verb',
             'After <em>there is</em> and <em>there are</em>, and in a sentence that opens with a phrase about a place, the subject follows the verb.'
             + EX % '<em>There <b>are</b> three bridges on the trail.</em>', 'subject', 'Find the Subject'),
        rule(5, False, '<em>And</em> makes a plural, and some subjects only look plural',
             '<em>Each</em>, <em>every</em>, <em>one of</em>, an <em>-ing</em> subject and a group noun are singular.'
             + EX % '<em>Each of the cabins <b>has</b> a wood stove.</em>', 'number', 'Singular or Plural?'),
        rule(6, False, '<em>Has</em> reaches now, and <em>had</em> comes first',
             '<em>Has</em> or <em>have</em> describes something that started in the past and reaches the present. <em>Had</em> marks the earlier of two past events.'
             + EX % '<em>Since 1990, the park <b>has added</b> six trails.</em>', 'when', 'Match the Time'),
        rule(7, False, 'One subject, one real verb',
             'An <em>-ing</em> form, a <em>to</em> form and a <em>having</em> form cannot be the verb of a sentence by themselves. If the subject already has its verb, the blank takes one of those forms instead.'
             + EX % '<em>The river <b>floods</b> every spring, <b>leaving</b> rich soil on the fields.</em>', 'realverb', 'Is It a Real Verb?'),
    ])


def tab_gameplan():
    K = 'What to check first'
    demo = ('<div class="liftdemo"><div class="lift-line">The trail <span role="button" tabindex="0" class="demo-piece" aria-pressed="false" '
            'onclick="demoTap(this)" onkeydown="skKey(event, this)">between the two lakes</span> closes every winter.</div>'
            '<div class="lift-left"><span class="lift-lab">What is left</span>The trail closes every winter. <span class="vm vm-ok">&#10003;</span></div>'
            '<p class="demo-hint">Tap the gold piece to lift it out. Tap it again to put it back.</p></div>')
    drills = ''.join([
        choose('tiG1', 'Choices: ' + chips('has shaped', 'have shaped', 'are shaping', 'shape'), CHECKS, 0,
               '<em>Has shaped</em> is singular, and the other three are plural. The subject decides.', K,
               qtext='Choices: has shaped, have shaped, are shaping, shape'),
        choose('tiG2', 'Choices: ' + chips('won', 'wins', 'will win', 'had won'), CHECKS, 1,
               'No two choices differ only in number: there is no <em>win</em> beside <em>wins</em>. The choices differ in time, so look for a time clue.', K,
               qtext='Choices: won, wins, will win, had won'),
        choose('tiG3', 'Choices: ' + chips('carrying', 'to carry', 'having carried', 'carries'), CHECKS, 2,
               'Three of these forms cannot be the verb of a sentence by themselves. Check whether the subject already has a real verb.', K,
               qtext='Choices: carrying, to carry, having carried, carries'),
        choose('tiG4', 'Choices: ' + chips('is', 'are', 'was', 'were'), CHECKS, 0,
               'Two pairs differ in number: <em>is / are</em> and <em>was / were</em>. Start with the subject. That removes two choices, and the time clue decides between the two that are left.', K,
               qtext='Choices: is, are, was, were'),
    ])
    return ''.join([
        sec(1, 'What a Verb Question Looks Like'),
        card(p('These questions use the same stem as the other grammar sheets: <em>"%s"</em> Here the four choices are usually four forms of one verb, such as <em>closes</em>, <em>close</em>, <em>have closed</em> and <em>closing</em>. The punctuation around the blank stays the same.' % STEM)
             + p('A verb has to pass three checks. The choices show you which check the question is about.')
             + tells([
                 ('1. Does it agree with its subject?', 'A singular subject takes a singular verb. A plural subject takes a plural verb.<br><em>The trail <b>closes</b>. The trails <b>close</b>.</em>'),
                 ('2. Does it match the time?', 'Past, present or future, to fit the rest of the passage.<br><em>Last winter the trail <b>closed</b>. Next winter it <b>will close</b>.</em>'),
                 ('3. Is it a real verb?', 'A sentence needs a verb that can stand with its subject.<br><em>The trail <b>closing</b> every winter</em> &#10007; is not a sentence yet.'),
             ], 3)
             + p('This sheet spends the most time on the first check, because the subject is often the hard part to see.', 'margin:12px 0 0;')),
        sec(2, 'Agreement: Find the Subject First'),
        card(p('A verb agrees with its <strong>subject</strong>: the person or thing that does the action. It does not agree with whichever noun happens to sit next to it.')
             + demo
             + p('With the piece lifted out, the subject and the verb sit side by side: <em>The trail closes.</em> The plural noun <em>lakes</em> is right beside the verb, but it belongs to the piece that says which trail. The lakes are not what closes.')
             + p('This is the move that SAT Grammar 3 calls <strong>jump the gap</strong>: skip the piece, and read the words on each side of it together. ' + ext(C1, 'Open SAT Grammar 3: Commas 1'), 'margin-bottom:0;'), green=True),
        sec(3, 'Read the Choices First'),
        card(p('Before you study the passage, look at how the four choices differ. That tells you which check to run.')
             + tells([
                 ('A singular form and a plural form', chips('grows / grow', 'is / are', 'has / have') + '<br>Check agreement. Find the subject.'),
                 ('The same fit, different times', chips('walked / walks / will walk') + '<br>Check the time. Look for a time clue and at the other verbs.'),
                 ('<em>-ing</em>, <em>to</em> or <em>having</em> forms', chips('forming / to form / having formed') + '<br>Check for a real verb. Does the subject already have one?'),
             ], 3)
             + p('Some sets of choices mix these. When a singular form and a plural form both appear, start with the subject. A choice whose number does not match the subject is out, whatever time it shows.', 'margin:12px 0 0;')
             + label('Try It')
             + p('Each line shows the four choices from a question. What would you check first?', 'margin:8px 0 0;') + drills),
        sec(4, 'The Method: Three Steps'),
        card(p('Three steps, in the order you make them.')
             + steps3([('Read the choices', 'See what changes from one choice to the next: singular and plural forms, the time, or <em>-ing</em> and <em>to</em> forms.'),
                       ('Find the subject or the time clue', 'For agreement, ask who or what does the action, and skip the pieces in between. For time, look for a date, a clue word, or the other verbs.'),
                       ('Match and reread', 'Pick the form that fits. Then read the subject and the verb together, with nothing between them, to check.')])
             + p('The tabs follow the three checks. <strong>Find the Subject</strong> and <strong>Singular or Plural?</strong> cover agreement. <strong>Match the Time</strong> covers past, present and future. <strong>Is It a Real Verb?</strong> covers the forms that cannot stand as the verb of a sentence.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);')
             + p('As you practice, start by identifying the question type. Then find the subject or the time clue, and check that your answer fits the whole sentence.', 'margin:10px 0 0;font-size:14px;color:var(--text-medium);'), green=True),
        sec(5, 'The Rules on One Card'),
        card(rules_card()),
        idea('<strong>Where this fits.</strong> SAT Grammar 2 defined a sentence as a subject and a real verb that goes with it. This sheet looks closely at that verb. SAT Grammar 3 taught you to lift a piece out and read what is left. You will use that move here to find subjects. ' + ext(G2, 'Open SAT Grammar 2: Sentence Boundaries')),
        idea('<strong>You do not need the names of the tenses.</strong> This sheet describes each verb form by what it tells you about time. The question asks you to choose the form that fits the text. It does not ask you to name the form.'),
        idea('<strong>Digital SAT tip.</strong> The test is on a screen, so the goal is to skip the pieces by eye. On this sheet you can tap to find the subject first. Once that feels comfortable, try it without tapping.'),
    ])


# ====================================================================== FIND THE SUBJECT
def tab_subject():
    we = lq('The notebooks that the botanist kept during her first expedition to the island ___ more than four hundred sketches of plants.',
            ['contains', 'contain', 'has contained', 'is containing'], 1, 'Find the subject worked example', 'That or who piece in between')
    t1 = lq('A recent survey of coral reefs in three oceans ___ that warmer water is changing where young fish settle.',
            ['suggest', 'suggests', 'have suggested', 'are suggesting'], 1, 'Find the subject try it 1', 'Of phrase in between')
    t2 = lq("On the wall of the town's oldest fire station ___ two brass bells that once called volunteers to every fire.",
            ['hangs', 'has hung', 'hang', 'is hanging'], 2, 'Find the subject try it 2', 'Subject after the verb')
    t3 = lq('The telescope, which was assembled from parts donated by four universities, ___ images of stars too faint for older instruments to detect.',
            ['capture', 'are capturing', 'have captured', 'captures'], 3, 'Find the subject try it 3', 'Extra information between commas')
    taps = ''.join([
        subj('tiS1', ['The shelves', 'in the back room', 'of the library', '[hold]', 'the oldest maps'], 0, 'The shelves hold',
             'What holds the maps? <em>The shelves.</em> Skip <em>in the back room</em> and <em>of the library</em>.',
             {1: '<em>Room</em> is inside the phrase that starts with <em>in</em>. A noun inside that kind of phrase is not the subject.',
              2: '<em>Library</em> is inside the phrase that starts with <em>of</em>. A noun inside that kind of phrase is not the subject.',
              3: '<em>The oldest maps</em> are what gets held. Ask what does the holding.'}),
        subj('tiS2', ['The singer', 'who wrote these songs', '[performs]', 'in small theaters'], 0, 'The singer performs',
             'Who performs? <em>The singer.</em> The <em>who</em> piece has its own verb, <em>wrote</em>. Skip it.',
             {1: 'The <em>who</em> piece describes the singer and has its own verb, <em>wrote</em>. Tap the noun it describes.',
              2: '<em>In small theaters</em> says where. Ask who performs there.'}),
        subj('tiS3', ['Near the top', 'of the ridge', '[grow]', 'a few twisted pines'], 2, 'A few twisted pines grow',
             'The order is flipped. What grows near the top of the ridge? <em>A few twisted pines.</em>',
             {0: '<em>Near the top</em> is a phrase about a place. In this sentence the subject comes after the verb.',
              1: '<em>Ridge</em> is inside the phrase that starts with <em>of</em>. In this sentence the subject comes after the verb.'}),
        subj('tiS4', ['The coach', ', along with her players,', '[arrives]', 'an hour early'], 0, 'The coach arrives',
             'Lift out the piece between the commas: <em>The coach arrives.</em> <em>Along with</em> adds information, but it does not add to the subject.',
             {1: '<em>Along with her players</em> is extra information between commas. It lifts out, so it cannot hold the subject.',
              2: '<em>An hour early</em> says when. Ask who arrives.'}),
    ])
    return ''.join([
        sec(1, 'Ask Who or What'),
        card(p('To find the subject, start from the verb and ask <strong>who or what</strong> does it.')
             + txt(S('The trail') + ' between the two lakes ' + V('closes') + ' every winter.')
             + p('What closes every winter? Not the lakes. <em>The trail</em> closes. So <em>trail</em> is the subject. It is singular, and the verb is <em>closes</em>.')
             + p('On an agreement question, the subject and the verb are often not side by side. A piece sits between them, or the order is flipped. There are four common hiding places.', 'margin-bottom:0;')
             + MARK_KEY),
        tech('Hiding Place 1: A Phrase That Starts With <em>Of</em>, <em>In</em> or <em>With</em>', label('Concept')
             + p('Small words such as <em>of</em>, <em>in</em>, <em>on</em>, <em>for</em>, <em>with</em>, <em>by</em>, <em>from</em>, <em>near</em> and <em>between</em> start a phrase that describes the noun before it. Grammar books call these prepositional phrases. A noun inside one of these phrases is not the subject.')
             + two('Singular subject',
                   txt(S('The trail') + ' ' + X('between the two lakes') + ' ' + V('closes') + ' every winter.')
                   + small('Skip <em>between the two lakes</em>: <em>The trail closes.</em>'),
                   'Plural subject',
                   txt(S('The trails') + ' ' + X('near the lake') + ' ' + V('close') + ' every winter.')
                   + small('Skip <em>near the lake</em>: <em>The trails close.</em>'))
             + p('These phrases can come one after another. Skip all of them.')
             + txt(S('The list') + ' ' + X('of repairs') + ' ' + X('for the two old bridges') + ' ' + V('grows') + ' longer every week.')
             + hbox(p('<strong>The check:</strong> read the subject and the verb with nothing between them. <em>The list grows.</em> If that pair agrees, the verb is right, however many other nouns sit in between.', 'margin:0;'))
             + p('<strong>Crossing out is a reading move only.</strong> The subject is not inside a prepositional phrase, so to find the subject and verb, cross those phrases out and read what is left. Crossing a phrase out does not mean it takes commas. In <em>the trail between the two lakes</em>, the phrase says which trail, so it takes none. ' + ext(C3, 'Open SAT Grammar 5: Commas 3'), 'margin:12px 0 0;font-size:14px;'), 0),
        tech('Hiding Place 2: Extra Information Between Commas', label('Concept')
             + p('SAT Grammar 3 showed that extra information takes a mark on each side and lifts out of the sentence. Lift it out here too. The same goes for a piece between two dashes or inside parentheses.')
             + txt(S('The ranger') + X(', who has led hikes on these trails for thirty summers,') + ' ' + V('knows') + ' every shortcut.',
                   S('The cabins') + X(', each built by a different family,') + ' ' + V('share') + ' one well.')
             + p('<em>Along with</em>, <em>as well as</em> and <em>together with</em> often start a piece like this. They add information, but they do not add to the subject. Only <em>and</em> does that.')
             + txt(S('The ranger') + X(', along with two volunteers,') + ' ' + V('checks') + ' the trail each morning.'), 1),
        tech('Hiding Place 3: A <em>That</em> or <em>Who</em> Piece', label('Concept')
             + p('A piece that starts with <em>that</em> or <em>who</em> can sit between the subject and the verb with no commas around it. This kind of piece has a verb of its own, so the sentence has two verbs. Decide which subject each verb belongs to.')
             + txt(S('The maps') + ' ' + X('that the ranger drew last summer') + ' ' + V('show') + ' every spring and stream.')
             + p('<em>Drew</em> belongs to <em>the ranger</em>, inside the piece. <em>Show</em> belongs to <em>the maps</em>. Skip from <em>that</em> to the end of the piece: <em>The maps show.</em>')
             + txt(S('The volunteer') + ' ' + X('who repairs the trail signs') + ' ' + V('carries') + ' a box of tools.')
             + p('SAT Grammar 4 explains why a piece like this takes no commas. ' + ext(C2, 'Open SAT Grammar 4: Commas 2'), 'font-size:14px;margin-bottom:0;'), 2),
        tech('Hiding Place 4: The Subject Comes After the Verb', label('Concept')
             + p('Sometimes the order is flipped, and the subject follows the verb. This happens after <em>there is</em> and <em>there are</em>, and in sentences that open with a phrase about a place.')
             + txt('There ' + V('are') + ' ' + S('three bridges') + ' on the trail.', 'There ' + V('is') + ' ' + S('a spring') + ' near the second bridge.',
                   'Beside the old mill ' + V('stand') + ' ' + S('two stone bridges') + '.')
             + p('<em>There</em> is not the subject. Neither is <em>mill</em>, which is inside the opening phrase. Ask what stands beside the old mill: <em>two stone bridges</em>.')
             + hbox(p('<strong>The check:</strong> flip the sentence back into the usual order. <em>Two stone bridges stand beside the old mill.</em>', 'margin:0;')), 0),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>Contains</em>, <em>has contained</em> and <em>is containing</em> are singular. <em>Contain</em> is plural. The subject decides.')
            + p('<strong>Find the subject.</strong> What contains the sketches? <em>The notebooks.</em> The piece <em>that the botanist kept during her first expedition to the island</em> has its own verb, <em>kept</em>, and the nouns <em>botanist</em>, <em>expedition</em> and <em>island</em> are all inside it.')
            + p('<strong>Match and reread.</strong> <em>The notebooks contain.</em> Plural subject, plural verb: <strong>contain</strong>.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('What suggests? <em>A recent survey.</em> Skip <em>of coral reefs</em> and <em>in three oceans</em>: <strong>A recent survey suggests</strong>. The other three choices are plural.'))
             + t2 + check(
            p('The sentence opens with a phrase about a place, and the subject comes after the blank. What hangs on the wall? <em>Two brass bells.</em> Flip it back: <em>Two brass bells <strong>hang</strong> on the wall.</em>'))
             + t3 + check(
            p('Lift out the piece between the commas: <strong>The telescope captures</strong>. The plural nouns <em>parts</em> and <em>universities</em> are inside the extra piece.')), 2),
        tech('Try It: Tap the Subject', label('Try It')
             + p('The verb is boxed in gold. Tap the piece that is its subject. If you tap another piece, the feedback says why it is not the subject.') + taps, 0),
    ])


# ====================================================================== SINGULAR OR PLURAL?
def forms_table():
    rows = [('The trail <b>closes</b>.', 'The trails <b>close</b>.'), ('The trail <b>is</b> closed.', 'The trails <b>are</b> closed.'),
            ('The trail <b>was</b> closed.', 'The trails <b>were</b> closed.'), ('The trail <b>has</b> closed.', 'The trails <b>have</b> closed.'),
            ('The trail <b>does</b> not close.', 'The trails <b>do</b> not close.')]
    return ('<div style="overflow-x:auto;"><table class="data-table forms-table"><thead><tr><th>Singular subject (<em>it</em>)</th><th>Plural subject (<em>they</em>)</th></tr></thead><tbody>'
            + ''.join('<tr><td>%s</td><td>%s</td></tr>' % r for r in rows) + '</tbody></table></div>')


def tab_number():
    K = 'Singular or plural?'
    SPL = ['Singular', 'Plural']
    we = lq("The discovery of several stone tools and a hearth near the river ___ historians a new picture of the valley's first settlers.",
            ['give', 'gives', 'have given', 'are giving'], 1, 'Singular or plural worked example', 'And inside a phrase')
    t1 = lq("The town's library and its small history museum ___ a single building on Main Street.",
            ['shares', 'share', 'has shared', 'is sharing'], 1, 'Singular or plural try it 1', 'And makes a plural')
    t2 = lq('Each of the twelve panels in the stained-glass window ___ a different month of the year.',
            ['show', 'have shown', 'shows', 'are showing'], 2, 'Singular or plural try it 2', 'Each, every, one of')
    t3 = lq('Measuring the width of tree rings ___ scientists to estimate how much rain fell in past centuries.',
            ['allow', 'allows', 'have allowed', 'are allowing'], 1, 'Singular or plural try it 3', '-ing subject')
    drills = ''.join([
        choose('tiN1', 'The basket of apples ___ on the counter.', ['sits', 'sit'], 0,
               'What sits on the counter? <em>The basket.</em> Skip <em>of apples</em>: <em>The basket sits.</em>', K),
        choose('tiN2', 'The apples in the basket ___ ripe.', ['is', 'are'], 1,
               'What is ripe? <em>The apples.</em> Skip <em>in the basket</em>: <em>The apples are ripe.</em>', K),
        choose('tiN3', 'The coach and the captain ___ to the team before each game.', ['speaks', 'speak'], 1,
               '<em>And</em> joins two subjects, so the subject is plural: <em>They speak.</em>', K),
        choose('tiN4', 'The coach, along with the captain, ___ to the team before each game.', ['speaks', 'speak'], 0,
               'Lift out the piece between the commas: <em>The coach speaks.</em> <em>Along with</em> does not add to the subject.', K),
    ])
    return ''.join([
        sec(1, 'One -s, Not Two'),
        card(p('In the present, the verb changes with its subject. A singular subject takes the form that ends in <em>-s</em>. A plural subject takes the form without it. A few common verbs change more than that.')
             + forms_table()
             + p('This can feel backward. On a noun, <em>-s</em> usually means more than one: <em>trails</em>. On a verb, <em>-s</em> means one: <em>closes</em>. So a matched pair usually has one <em>-s</em>, not two.', 'margin-top:12px;')
             + txt(S('The trail') + ' ' + V('closes') + '.', S('The trails') + ' ' + V('close') + '.')
             + hbox(p('<strong>The check:</strong> swap the subject for <em>it</em> or <em>they</em>. <em>It closes. They close.</em> If the sentence sounds right after the swap, the verb agrees.', 'margin:0;'))
             + p('Some forms do not change at all: <em>closed</em>, <em>will close</em>, <em>had closed</em>, <em>can close</em>, <em>would close</em>. They fit a singular subject and a plural one. Agreement cannot rule them out, so when one of them is a choice, the time decides.', 'margin:12px 0 0;')
             + p('<em>I</em> and <em>you</em> follow their own pattern: <em>I close, you close</em>. The examples on this sheet use subjects that <em>it</em> or <em>they</em> can replace.', 'margin:8px 0 0;font-size:14px;color:var(--text-medium);')),
        tech('<em>And</em> Makes a Plural', label('Concept')
             + p('Two subjects joined by <em>and</em> count as plural, even when each one is singular.')
             + txt(S('The ranger and the volunteer') + ' ' + V('check') + ' the trail each morning.')
             + p('Only <em>and</em> does this. A piece that starts with <em>along with</em> or <em>as well as</em> is extra information, and it lifts out.')
             + two('Joined by <em>and</em>: plural',
                   txt(S('The ranger and the volunteer') + ' ' + V('check') + ' the trail.') + small('<em>They check.</em>'),
                   'Extra information: singular',
                   txt(S('The ranger') + X(', along with the volunteer,') + ' ' + V('checks') + ' the trail.') + small('<em>The ranger checks.</em>'))
             + p('Watch for an <em>and</em> inside a phrase you skip. It joins two things inside the phrase, so it does not change the subject.')
             + txt(S('The sound') + ' ' + X('of wind and rain') + ' ' + V('fills') + ' the cabin.'), 0),
        tech('Singular Subjects That Look Plural', label('Concept')
             + p('Three kinds of subject count as one thing, even when a plural noun sits nearby.')
             + tells([
                 ('<em>Each</em>, <em>every</em>, <em>one of</em>', 'These words point to one at a time, so the verb is singular.<br><em>Each of the cabins <b>has</b> a stove.<br>One of the bridges <b>is</b> closed.</em>'),
                 ('An <em>-ing</em> subject', 'An activity counts as one thing, even when a plural noun follows it.<br><em>Repairing the bridges <b>takes</b> all summer.</em>'),
                 ('A group noun', 'Words such as <em>team</em>, <em>crew</em>, <em>committee</em>, <em>family</em>, <em>class</em> and <em>audience</em> name one group. In American English they usually take a singular verb.<br><em>The crew <b>repairs</b> the bridges.</em>'),
             ], 3)
             + p('The <em>it</em> check works on all three: <em>It has a stove. It takes all summer. It repairs the bridges.</em>', 'margin:12px 0 0;'), 1),
        tech('<em>Which</em>, <em>That</em> and <em>Who</em> Look Back', label('Concept')
             + p('When a verb follows <em>which</em>, <em>that</em> or <em>who</em>, its subject is the noun those words point back to.')
             + txt('The ' + S('cabins') + ', which ' + V('sit') + ' on the ridge, face east.', 'The ' + S('cabin') + ', which ' + V('sits') + ' on the ridge, faces east.')
             + p('Ask what <em>which</em> stands for. In the first sentence it stands for <em>the cabins</em>: <em>They sit on the ridge.</em> In the second it stands for <em>the cabin</em>: <em>It sits on the ridge.</em>')
             + txt('The crew repairs the ' + S('bridge') + ' that ' + V('crosses') + ' both streams.')
             + p('<em>That</em> stands for <em>the bridge</em>: <em>It crosses both streams.</em>', 'margin-bottom:0;'), 2),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>Gives</em> is singular. <em>Give</em>, <em>have given</em> and <em>are giving</em> are plural. The subject decides.')
            + p('<strong>Find the subject.</strong> What gives historians a new picture? <em>The discovery.</em> The phrase <em>of several stone tools and a hearth near the river</em> says what was discovered. The <em>and</em> joins two things inside that phrase, so it does not make the subject plural.')
            + p('<strong>Match and reread.</strong> <em>The discovery gives.</em> Singular subject, singular verb: <strong>gives</strong>.')), 0),
        tech('Try it', label('Try It') + t1 + check(
            p('Two subjects joined by <em>and</em>: <em>the library</em> and <em>its small history museum</em>. <em>They <strong>share</strong> a single building.</em> The other three choices are singular.'))
             + t2 + check(
            p('The subject is <em>Each</em>, which points to one panel at a time. Skip <em>of the twelve panels</em> and <em>in the stained-glass window</em>: <strong>Each shows</strong>. The other three choices are plural.'))
             + t3 + check(
            p('The subject is the activity <em>Measuring</em>, which counts as one thing. Skip <em>the width of tree rings</em>: <strong>Measuring allows</strong>. The other three choices are plural.')), 1),
        tech('Try It: Look-Alike Pairs', label('Try It')
             + p('These come in pairs. The words are nearly the same, and the subject changes.') + drills, 2),
    ])


# ====================================================================== MATCH THE TIME
def time_figure():
    return timeline([
        ('added', 'Finished in the past.', [('dot', 30)]),
        ('has added', 'Started in the past and reaches now.', [('bar', 30, 68)]),
        ('had added', 'Earlier than another past event.', [('dot', 16), ('alt', 40, 'the later event')]),
        ('was adding', 'In progress when something else happened.', [('bar', 20, 50), ('alt', 36, 'another event')]),
        ('adds', 'True now, or a general fact or habit.', [('dot', 68)]),
        ('will add', 'Still ahead.', [('dot', 88)]),
        ('would add', 'Ahead, as seen from a point in the past.', [('alt', 22, 'a point in the past'), ('dot', 46)]),
    ])


def tab_when():
    K = 'Match the time'
    we = lq('By the time Maria Mitchell spotted a new comet through her telescope in 1847, she ___ the night sky from a rooftop in Nantucket for more than a decade.',
            ['studies', 'has studied', 'had studied', 'will study'], 2, 'Match the time worked example', 'Had: the earlier event')
    t1 = lq('Lichens are among the slowest-growing living things on Earth. Some kinds that live on bare rock ___ less than a millimeter in a year.',
            ['grew', 'grow', 'had grown', 'were growing'], 1, 'Match the time try it 1', 'Present fact')
    t2 = lq('Since it opened in 2008, the Svalbard Global Seed Vault ___ more than a million seed samples from collections around the world.',
            ['receives', 'received', 'has received', 'will receive'], 2, 'Match the time try it 2', 'Has or have: up to now')
    t3 = lq("In 1903, the Wright brothers' first powered flight lasted only twelve seconds. No one watching that day could have known that, within seventy years, astronauts ___ on the Moon.",
            ['walk', 'will walk', 'have walked', 'would walk'], 3, 'Match the time try it 3', 'Would')
    PF = ['built', 'has built', 'will build']
    drills = ''.join([
        choose('tiT1', 'In 1912, the town ___ its first public library.', PF, 0,
               '<em>In 1912</em> names a finished time in the past, so the plain past form fits.', K),
        choose('tiT2', 'Next spring, the town ___ a second branch.', PF, 2,
               '<em>Next spring</em> is still ahead, so the verb needs <em>will</em>.', K),
        choose('tiT3', 'Since 1912, the library ___ more than two million books.', ['lent', 'has lent', 'will lend'], 1,
               '<em>Since 1912</em> starts in the past and reaches the present, so the verb needs <em>has</em>.', K),
        choose('tiT4', 'Today, the library ___ free classes every week.', ['offered', 'offers', 'had offered'], 1,
               '<em>Today</em> and <em>every week</em> describe what is true now, so the present form fits.', K),
    ])
    return ''.join([
        sec(1, 'Find the Time Clue'),
        card(p('When the choices differ in time, the passage tells you which time to use. Look for two things: a <strong>time clue</strong>, and <strong>the other verbs</strong>.')
             + tells([
                 ('Past', 'Clues: <em>in 1912</em>, <em>last year</em>, <em>two centuries ago</em>, <em>at that time</em>.<br>Form: <em><b>closed</b></em>'),
                 ('Present', 'Clues: <em>today</em>, <em>now</em>, <em>every winter</em>, <em>usually</em>. Also a general fact or a habit.<br>Form: <em><b>closes</b></em> or <em><b>close</b></em>'),
                 ('Future', 'Clues: <em>next year</em>, <em>soon</em>, <em>by 2050</em>, <em>tomorrow</em>.<br>Form: <em><b>will close</b></em>'),
             ], 3)
             + p('<strong>No clue word? Match the other verbs.</strong> A passage usually stays in one time.', 'margin:14px 0 0;')
             + txt('Sea otters ' + V('spend') + ' nearly all of their time in the water. A resting otter ' + V('wraps') + ' itself in kelp so that the current ' + V('does') + ' not carry it away. It also ' + V('grooms') + ' its fur for hours each day.')
             + p('The passage describes what sea otters do in general, so each verb is in the present. A verb in a blank here would be in the present too.')
             + p('<strong>A change of time needs a clue.</strong>')
             + txt('The town ' + V('built') + ' its first library ' + U('in 1912') + '. ' + U('Today') + ', the building ' + V('houses') + ' a museum.')
             + p('<em>Today</em> marks the change from the past to the present. Without a clue like that, stay in the time of the other verbs.', 'margin-bottom:0;')),
        tech('<em>Has</em> and <em>Have</em>: From the Past Up to Now', label('Concept')
             + p('<em>Has</em> or <em>have</em> in front of a verb describes something that started in the past and reaches the present. Common clues are <em>since</em>, <em>for the past</em>, <em>over the last</em> and <em>so far</em>.')
             + two('A finished time: plain past',
                   txt(U('In 1990') + ', the park ' + V('added') + ' six trails.') + small('<em>In 1990</em> names a time that is over.'),
                   'Up to now: <em>has</em> or <em>have</em>',
                   txt(U('Since 1990') + ', the park ' + V('has added') + ' six trails.') + small('<em>Since 1990</em> starts in the past and reaches the present.'))
             + p('<em>Has</em> and <em>have</em> still agree with the subject: <em>The park has added. The parks have added.</em>', 'margin-bottom:0;'), 0),
        tech('<em>Had</em>: The Earlier of Two Past Events', label('Concept')
             + p('When a passage has two past events and one came first, <em>had</em> marks the earlier one. Common clues are <em>by the time</em>, <em>already</em> and <em>before</em>.')
             + txt(U('By the time') + ' the storm ' + V('ended') + ', the river ' + V('had risen') + ' two feet.',
                   'When the hikers ' + V('reached') + ' the cabin, the ranger ' + V('had') + ' ' + U('already') + ' ' + V('lit') + ' the stove.')
             + p('The river rose first, and then the storm ended. The ranger lit the stove first, and then the hikers arrived.')
             + hbox(p('<strong>The check:</strong> <em>had</em> needs two past moments. With only one past event, the plain past form is enough.', 'margin:0;')), 1),
        tech('<em>Was</em> and <em>Were</em> + <em>-ing</em>: In the Middle of It', label('Concept')
             + p('<em>Was</em> or <em>were</em> with an <em>-ing</em> form shows an action that was in progress in the past when something else happened. Common clues are <em>when</em>, <em>while</em> and <em>as</em>.')
             + txt('The crew ' + V('was repairing') + ' the bridge ' + U('when') + ' the storm ' + V('arrived') + '.')
             + p('The repair was under way. The storm arrived in the middle of it.')
             + p('<em>Was</em> and <em>were</em> still agree with the subject: <em>The crew was repairing. The crews were repairing.</em>', 'margin-bottom:0;'), 2),
        tech('<em>Would</em>: The Future, Seen From the Past', label('Concept')
             + p('When a passage is set in the past and looks ahead from there, <em>will</em> becomes <em>would</em>.')
             + two('Looking ahead from now',
                   txt('Scientists ' + V('predict') + ' that the lake ' + V('will dry') + ' up.') + small('<em>Predict</em> is in the present, so <em>will</em>.'),
                   'Looking ahead from the past',
                   txt('In 1905, scientists ' + V('predicted') + ' that the lake ' + V('would dry') + ' up.') + small('<em>Predicted</em> is in the past, so <em>would</em>.')), 0),
        sec(2, 'The Forms on a Timeline'),
        card(p('You do not need a name for any of these forms. You need to know what each one says about time. The dashed line marks now.')
             + time_figure()
             + p('A green dot is the action. A gold bar is an action that lasts. An open dot is another event that the action is measured against.', 'margin:8px 0 0;font-size:14px;color:var(--text-medium);')),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> All four fit the subject <em>she</em>. They differ in time, so look for clues.')
            + p('<strong>Find the time clue.</strong> <em>By the time</em> sets up two past events. Mitchell spotted the comet in 1847. Her years of studying the sky came before that.')
            + p('<strong>Match and reread.</strong> <em>Had</em> marks the earlier of two past events: <strong>had studied</strong>. <em>Has studied</em> would reach the present, which does not fit a passage set in 1847.')), 1),
        tech('Try it', label('Try It') + t1 + check(
            p('No date and no clue word, so match the other verbs. <em>Are</em> and <em>live</em> are in the present, and the passage states a general fact: <strong>grow</strong>.'))
             + t2 + check(
            p('<em>Since it opened in 2008</em> starts in the past and reaches the present, so the verb needs <em>has</em>: <strong>has received</strong>.'))
             + t3 + check(
            p('The passage is set in 1903 and looks ahead from there. For the future seen from the past, <em>will</em> becomes <em>would</em>: <strong>would walk</strong>.')), 2),
        tech('Try It: Same Town, Four Times', label('Try It')
             + p('Find the time clue in each sentence before you choose.') + drills, 0),
    ])


# ====================================================================== IS IT A REAL VERB?
BAD = ' <span class="vm vm-bad">&#10007;</span>'
GOOD = ' <span class="vm vm-ok">&#10003;</span>'


def tab_realverb():
    K = 'Real verb or not?'
    we = lq("The quilt makers of Gee's Bend, a small community in Alabama, ___ bold patterns from worn work clothes and scraps of fabric.",
            ['creating', 'to create', 'having created', 'created'], 3, 'Real verb worked example', 'No verb yet')
    t1 = lq('Many desert plants open their tiny pores only at night, ___ water that would evaporate in the heat of the day.',
            ['saves', 'saved', 'saving', 'they save'], 2, 'Real verb try it 1', 'Already has its verb')
    t2 = lq('A honeybee that has found a rich patch of flowers ___ a looping dance that shows other bees where to fly.',
            ['performing', 'to perform', 'performs', 'having performed'], 2, 'Real verb try it 2', 'No verb yet')
    drills = ''.join([
        choose('tiR1', 'The bridge ___ in 1931 and still carries trains.', ['opened', 'opening'], 0,
               'The subject <em>The bridge</em> needs a real verb before <em>and</em>: <em>The bridge opened.</em> <em>The bridge opening</em> cannot stand as a sentence.', K),
        choose('tiR2', 'The bridge opened in 1931, ___ the two halves of the city.', ['connects', 'connecting'], 1,
               'The sentence already has its verb, <em>opened</em>. After a comma with no joining word, the <em>-ing</em> form adds a description.', K),
        choose('tiR3', 'The bridge opened in 1931 and ___ the two halves of the city.', ['connected', 'connecting'], 0,
               '<em>And</em> joins two real verbs that share one subject: <em>The bridge opened and connected.</em>', K),
        choose('tiR4', 'Engineers added steel cables ___ the bridge.', ['strengthen', 'to strengthen'], 1,
               'The sentence already has its verb, <em>added</em>. <em>To strengthen</em> gives the purpose of the cables.', K),
    ])
    return ''.join([
        sec(1, 'Forms That Cannot Stand as the Verb'),
        card(p('SAT Grammar 2 defined a sentence as a subject and a <strong>real verb</strong> that goes with it. Three forms look like verbs but cannot be the verb of a sentence by themselves.')
             + tells([
                 ('An <em>-ing</em> form', '<em>closing</em>, <em>being</em><br><em>The trail closing every winter</em>' + BAD),
                 ('A <em>to</em> form', '<em>to close</em>, <em>to be</em><br><em>The trail to close every winter</em>' + BAD),
                 ('A <em>having</em> form', '<em>having closed</em><br><em>The trail having closed every winter</em>' + BAD),
             ], 3)
             + hbox(p('<strong>The check:</strong> put the form right after <em>it</em>. If the result can stand as a sentence, the form is a real verb.', 'margin:0 0 6px;')
                    + p('<em>It closes.</em>' + GOOD + ' &nbsp; <em>It closed.</em>' + GOOD + ' &nbsp; <em>It will close.</em>' + GOOD + ' &nbsp; <em>It has closed.</em>' + GOOD, 'margin:0 0 4px;')
                    + p('<em>It closing.</em>' + BAD + ' &nbsp; <em>It to close.</em>' + BAD + ' &nbsp; <em>It having closed.</em>' + BAD, 'margin:0;'))
             + p('An <em>-ing</em> form becomes part of a real verb when <em>is</em>, <em>are</em>, <em>was</em> or <em>were</em> stands in front of it: <em>The trail is closing.</em>', 'margin:12px 0 0;')
             + p('When the choices include these forms, read the sentence without the blank and ask one question: <strong>does the subject already have a real verb?</strong>', 'margin:10px 0 0;')),
        tech('Case 1: The Subject Has No Verb Yet', label('Concept')
             + p('If the subject has no verb, the blank has to supply a real one.')
             + txt('The trail between the two lakes ___ every winter.')
             + p('Choices: ' + chips('closing', 'to close', 'having closed', 'closes'))
             + p('Read it without the blank: <em>The trail between the two lakes every winter.</em> There is no verb yet. Only <em>closes</em> can stand with <em>The trail</em>.')
             + p('A <em>that</em> or <em>who</em> piece has a verb of its own, and that verb does not count.')
             + txt(S('The trail') + ' ' + X('that leads to the lakes') + ' ___ every winter.')
             + p('<em>Leads</em> belongs to the <em>that</em> piece. <em>The trail</em> still needs its verb: <em>closes</em>.', 'margin-bottom:0;'), 0),
        tech('Case 2: The Subject Already Has Its Verb', label('Concept')
             + p('If the subject already has its verb, a second real verb cannot follow a comma with no joining word. The blank takes an <em>-ing</em> form or a <em>to</em> form instead.')
             + txt('The river ' + V('floods') + ' every spring, <b>leaving</b> rich soil on the fields.' + GOOD,
                   'The river ' + V('floods') + ' every spring, <b>leaves</b> rich soil on the fields.' + BAD)
             + p('<em>Leaving</em> describes what the flood does. <em>Leaves</em> would be a second real verb with only a comma in front of it.')
             + p('A joining word changes that. With <em>and</em>, two real verbs can share one subject:')
             + txt('The river ' + V('floods') + ' every spring and ' + V('leaves') + ' rich soil on the fields.' + GOOD)
             + p('A <em>to</em> form gives a purpose:')
             + txt('Farmers ' + V('plant') + ' reeds along the bank <b>to hold</b> the soil.' + GOOD)
             + p('An <em>-ed</em> form can also describe a noun. In the next sentence, <em>built</em> describes the bridge, and <em>carries</em> is the verb.')
             + txt('The bridge, <b>built</b> in 1931, still ' + V('carries') + ' trains.' + GOOD), 1),
        idea('<strong>Set phrases.</strong> Some verbs are followed by a <em>to</em> form and some by an <em>-ing</em> form: <em>decided to stay</em>, <em>finished building</em>, <em>succeeded in finding</em>. No rule predicts these. You learn them from reading, so when one comes up, go with the phrase you have seen in print.'),
        tech('Worked example', label('Worked Example') + we + walk(
            p('<strong>Read the choices.</strong> <em>Creating</em>, <em>to create</em> and <em>having created</em> cannot be the verb of a sentence by themselves. Check whether the subject already has a real verb.')
            + p('<strong>Find the subject.</strong> Lift out the piece between the commas: <em>The quilt makers of Gee&rsquo;s Bend ___ bold patterns.</em> The subject has no verb yet.')
            + p('<strong>Match and reread.</strong> The blank needs a real verb: <strong>created</strong>. <em>The quilt makers created bold patterns.</em>')), 2),
        tech('Try it', label('Try It') + t1 + check(
            p('The sentence already has its verb: <em>plants open</em>. After the comma, the <em>-ing</em> form adds a description: <strong>saving</strong>. <em>Saves</em> and <em>saved</em> would be a second real verb with only a comma in front. <em>They save</em> would put a sentence on each side of a comma, which SAT Grammar 2 calls a comma splice.'))
             + t2 + check(
            p('<em>Has found</em> belongs to the <em>that</em> piece. Skip it: <em>A honeybee ___ a looping dance.</em> The subject still needs a real verb: <strong>performs</strong>.')), 0),
        tech('Try It: One Bridge, Four Sentences', label('Try It')
             + p('Ask whether the subject already has a real verb, and look for a joining word.') + drills, 1),
    ])


# ====================================================================== SKILL PRACTICE
def tab_skill():
    KN, KT, KR = 'Singular or plural?', 'Match the time', 'Real verb or not?'
    INSIDE = '<em>%s</em> is inside the phrase that starts with <em>%s</em>. A noun inside that kind of phrase is not the subject.'
    A = ''.join([
        subj('skA1', ['A pile', 'of unopened letters', '[sits]', 'on the desk', 'by the window'], 0, 'A pile sits',
             'What sits on the desk? <em>A pile.</em> Skip <em>of unopened letters</em>: <em>A pile sits.</em>',
             {1: INSIDE % ('Letters', 'of'), 2: '<em>On the desk</em> says where. Ask what sits there.', 3: '<em>By the window</em> says where. Ask what sits there.'}, scored=True),
        subj('skA2', ['The painters', 'who restored the ceiling', '[work]', 'only in the early morning'], 0, 'The painters work',
             'Who works in the early morning? <em>The painters.</em> The <em>who</em> piece has its own verb, <em>restored</em>. Skip it.',
             {1: 'The <em>who</em> piece describes the painters and has its own verb, <em>restored</em>. Tap the noun it describes.',
              2: '<em>Only in the early morning</em> says when. Ask who works then.'}, scored=True),
        subj('skA3', ['At the edge', 'of the field', '[stand]', 'three tall oaks'], 2, 'Three tall oaks stand',
             'The order is flipped. What stands at the edge of the field? <em>Three tall oaks.</em>',
             {0: '<em>At the edge</em> is a phrase about a place. In this sentence the subject comes after the verb.',
              1: INSIDE % ('Field', 'of') + ' Look after the verb.'}, scored=True),
        subj('skA4', ['The director', ', as well as her two assistants,', '[reads]', 'every script'], 0, 'The director reads',
             'Lift out the piece between the commas: <em>The director reads.</em> <em>As well as</em> does not add to the subject.',
             {1: '<em>As well as her two assistants</em> is extra information between commas. It lifts out, so it cannot hold the subject.',
              2: '<em>Every script</em> is what gets read. Ask who does the reading.'}, scored=True),
        subj('skA5', ['There', '[are]', 'several reasons', 'for the delay'], 1, 'Several reasons are',
             'After <em>there</em>, the subject follows the verb: <em>several reasons</em>. That is why the verb is <em>are</em>.',
             {0: '<em>There</em> only opens the sentence. The subject comes after the verb.', 2: INSIDE % ('Delay', 'for')}, scored=True),
        subj('skA6', ['The results', 'of the study', 'that the team published last year', '[surprise]', 'many doctors'], 0, 'The results surprise',
             'What surprises many doctors? <em>The results.</em> Skip <em>of the study</em> and the <em>that</em> piece, which has its own verb, <em>published</em>.',
             {1: INSIDE % ('Study', 'of'), 2: 'The <em>that</em> piece has its own subject and verb: <em>the team published</em>. Skip it.',
              3: '<em>Many doctors</em> are the ones who get surprised. Ask what does the surprising.'}, scored=True),
    ])
    B = ''.join([
        choose('skB1', 'The price of the tickets ___ every summer.', ['rises', 'rise'], 0,
               'What rises? <em>The price.</em> Skip <em>of the tickets</em>: <em>The price rises.</em>', KN, scored=True),
        choose('skB2', 'The tickets for the evening show ___ twice as much.', ['costs', 'cost'], 1,
               'What costs twice as much? <em>The tickets.</em> Skip <em>for the evening show</em>: <em>The tickets cost.</em>', KN, scored=True),
        choose('skB3', 'One of the new buses ___ on electricity.', ['runs', 'run'], 0,
               'The subject is <em>One</em>. Skip <em>of the new buses</em>: <em>One runs.</em>', KN, scored=True),
        choose('skB4', 'The new buses and the old tram ___ the same track.', ['uses', 'use'], 1,
               '<em>And</em> joins two subjects, so the subject is plural: <em>They use the same track.</em>', KN, scored=True),
        choose('skB5', 'Growing orchids ___ patience.', ['takes', 'take'], 0,
               'The subject is the activity <em>Growing</em>, which counts as one thing: <em>It takes patience.</em>', KN, scored=True),
        choose('skB6', 'The committee ___ on the first Monday of each month.', ['meets', 'meet'], 0,
               '<em>Committee</em> is a group noun. It names one group, so the verb is singular: <em>It meets.</em>', KN, scored=True),
    ])
    C = ''.join([
        choose('skC1', 'Two centuries ago, most people in the valley ___ on small farms.', ['lived', 'live', 'will live'], 0,
               '<em>Two centuries ago</em> names a finished time in the past, so the plain past form fits.', KT, scored=True),
        choose('skC2', 'Engineers predict that the new bridge ___ for at least a hundred years.', ['lasted', 'had lasted', 'will last'], 2,
               '<em>Predict</em> is in the present and looks ahead, so the verb needs <em>will</em>.', KT, scored=True),
        choose('skC3', "Since 2015, the town's population ___ by half.", ['grew', 'has grown', 'will grow'], 1,
               '<em>Since 2015</em> starts in the past and reaches the present, so the verb needs <em>has</em>.', KT, scored=True),
        choose('skC4', 'By the time the rescue boat arrived, the storm ___.', ['passes', 'had passed', 'will pass'], 1,
               'Two past events: the storm passed first, and then the boat arrived. <em>Had</em> marks the earlier one.', KT, scored=True),
        choose('skC5', 'The hikers ___ the last ridge when the fog rolled in.', ['climb', 'were climbing', 'will climb'], 1,
               'The climb was in progress when the fog rolled in. <em>Were</em> with an <em>-ing</em> form shows an action in the middle of happening in the past.', KT, scored=True),
        choose('skC6', 'Humpback whales swim to cold water each summer, where they ___ on krill and small fish.', ['feed', 'fed', 'had fed'], 0,
               '<em>Each summer</em> and the present verb <em>swim</em> describe a habit, so the verb stays in the present.', KT, scored=True),
    ])
    D = ''.join([
        choose('skD1', 'The museum ___ at ten every morning.', ['opening', 'opens'], 1,
               'The subject has no verb yet. <em>It opens</em> can stand as a sentence. <em>It opening</em> cannot.', KR, scored=True),
        choose('skD2', 'The museum opens at ten, ___ visitors two hours before the crowds arrive.', ['giving', 'gives'], 0,
               'The sentence already has its verb, <em>opens</em>. After a comma with no joining word, the <em>-ing</em> form adds a description.', KR, scored=True),
        choose('skD3', 'The museum opens at ten and ___ at six.', ['closes', 'closing'], 0,
               '<em>And</em> joins two real verbs that share one subject: <em>The museum opens and closes.</em>', KR, scored=True),
        choose('skD4', 'The guide who leads the morning tour ___ four languages.', ['speaking', 'speaks'], 1,
               '<em>Leads</em> belongs to the <em>who</em> piece. <em>The guide</em> still needs a real verb: <em>The guide speaks.</em>', KR, scored=True),
        choose('skD5', 'Volunteers planted reeds along the bank ___ the soil in place.', ['to hold', 'hold'], 0,
               'The sentence already has its verb, <em>planted</em>. <em>To hold</em> gives the purpose of the reeds.', KR, scored=True),
        choose('skD6', 'The reeds, planted in thick rows, ___ the water down.', ['slowing', 'slowed'], 1,
               'Lift out the piece between the commas: <em>The reeds ___ the water down.</em> <em>Planted</em> only describes the reeds, so the subject still needs a real verb: <em>slowed</em>.', KR, scored=True),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets. Each item gives you feedback right away. There is no time limit here. Building comfort with finding the subject and the time clue is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Tap the Subject', 'The verb is boxed in gold. Tap the piece that is its subject. If you tap another piece, the feedback says why it is not the subject.', A, 0),
        setbox('B', 'Singular or Plural?', 'Find the subject, then choose the verb that agrees with it. The items come in look-alike pairs.', B, 1),
        setbox('C', 'Match the Time', 'Find the time clue or the other verb, then choose the form that fits.', C, 2),
        setbox('D', 'Real Verb or Not?', 'Ask whether the subject already has a real verb, and look for a joining word.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    Q = []

    def q(text, choices, ans, skill, feature, why):
        Q.append((text, choices, ans, skill, feature, why))
    FS, SP, MT, RV = SKILL_ORDER
    PL3 = ' The other three choices are plural.'
    SG3 = ' The other three choices are singular.'
    q('Each spring, the migration of gray whales along the coast of California ___ thousands of visitors to the cliffs above the water.',
      ['draw', 'draws', 'have drawn', 'are drawing'], 1, FS, 'Phrase in between',
      'What draws visitors? <em>The migration.</em> Skip <em>of gray whales</em> and <em>along the coast of California</em>: <em>The migration draws.</em>' + PL3)
    q('In 1928, the biologist Alexander Fleming ___ that a mold growing in one of his laboratory dishes had killed the bacteria around it.',
      ['notices', 'will notice', 'noticed', 'has noticed'], 2, MT, 'Finished past',
      '<em>In 1928</em> names a finished time in the past, so the plain past form fits: <em>noticed</em>. <em>Has noticed</em> would reach the present, which does not fit a date that is over.')
    q("A violin's shape and the wood used to build it ___ the sound that the instrument makes.",
      ['affects', 'has affected', 'is affecting', 'affect'], 3, SP, 'And makes a plural',
      'Two subjects joined by <em>and</em> make a plural: <em>a violin&rsquo;s shape</em> and <em>the wood</em>. Swap in <em>they</em>: <em>They affect the sound.</em>' + SG3)
    q('The axolotl, a salamander found in the canals of Lake Xochimilco in Mexico City, ___ known for its ability to regrow lost limbs.',
      ['is', 'are', 'were', 'have been'], 0, FS, 'Between commas',
      'Lift out the piece between the commas: <em>The axolotl is known for its ability to regrow lost limbs.</em> The plural noun <em>canals</em> is inside the extra piece.' + PL3)
    q('Wangari Maathai founded the Green Belt Movement in Kenya in 1977. Since then, its members ___ more than 50 million trees.',
      ['have planted', 'plant', 'will plant', 'had planted'], 0, MT, 'Has or have: up to now',
      '<em>Since then</em> starts in 1977 and reaches the present, so the verb needs <em>have</em>: <em>have planted</em>. <em>Had planted</em> would need a later past event for the planting to come before.')
    q('Scattered across the floor of the cave ___ fragments of pottery that no one had touched for two thousand years.',
      ['was', 'is', 'has been', 'were'], 3, FS, 'Subject after the verb',
      'The order is flipped. What was scattered across the floor? <em>Fragments of pottery.</em> Flip it back: <em>Fragments of pottery were scattered across the floor of the cave.</em>' + SG3)
    q('Katherine Johnson joined a government research laboratory in Hampton, Virginia, in 1953. Over the next 33 years, she ___ flight paths for missions that carried astronauts into orbit and to the Moon.',
      ['calculates', 'has calculated', 'calculated', 'will calculate'], 2, MT, 'Finished past',
      'The passage starts in 1953, and <em>the next 33 years</em> ended in 1986. That time is over, so the plain past form fits: <em>calculated</em>. <em>Has calculated</em> would reach the present.')
    q('One of the oldest known musical instruments ___ a flute carved from the wing bone of a vulture more than 35,000 years ago.',
      ['are', 'were', 'is', 'have been'], 2, SP, 'Each, every, one of',
      'The subject is <em>One</em>. Skip <em>of the oldest known musical instruments</em>: <em>One is a flute.</em>' + PL3)
    q('A hummingbird hovering at a flower ___ nectar with a long, forked tongue.',
      ['drinking', 'drinks', 'to drink', 'having drunk'], 1, RV, 'No verb yet',
      '<em>Hovering at a flower</em> describes the hummingbird, but it is not a real verb. The subject still needs one. Try each choice after <em>it</em>: only <em>It drinks</em> can stand as a sentence.')
    q('The stone walls that a farmer built across this hillside two centuries ago still ___ the edges of the old fields.',
      ['mark', 'marks', 'has marked', 'is marking'], 0, FS, 'That or who piece in between',
      'What marks the edges of the fields? <em>The stone walls.</em> The piece <em>that a farmer built across this hillside two centuries ago</em> has its own verb, <em>built</em>. Skip it: <em>The stone walls still mark.</em>' + SG3)
    q('When Jean-François Champollion announced in 1822 that he could read Egyptian hieroglyphs, scholars ___ the Rosetta Stone for more than twenty years.',
      ['study', 'had studied', 'will study', 'have studied'], 1, MT, 'Had: the earlier event',
      'Two past events: scholars studied the stone, and then Champollion made his announcement in 1822. <em>Had</em> marks the earlier one: <em>had studied</em>. <em>Have studied</em> would reach the present.')
    q('Counting the birds that stop at the marsh each fall ___ biologists track changes in the routes the flocks follow.',
      ['help', 'have helped', 'are helping', 'helps'], 3, SP, '-ing subject',
      'The subject is the activity <em>Counting</em>, which counts as one thing. Skip <em>the birds that stop at the marsh each fall</em>: <em>Counting helps.</em>' + PL3)
    q('The rings in the trunk of a bristlecone pine ___ a record of wet and dry years that can reach back thousands of years.',
      ['preserve', 'preserves', 'has preserved', 'is preserving'], 0, FS, 'Phrase in between',
      'What preserves a record? <em>The rings.</em> Skip <em>in the trunk</em> and <em>of a bristlecone pine</em>: <em>The rings preserve.</em>' + SG3)
    q('In 1964, two radio astronomers in New Jersey ___ a large horn-shaped antenna when they picked up a faint hiss that seemed to come from every part of the sky.',
      ['test', 'will test', 'have tested', 'were testing'], 3, MT, 'Was or were + -ing',
      'The testing was in progress in 1964 when something else happened: the astronomers picked up a hiss. <em>Were testing</em> shows an action in the middle of happening in the past.')
    q("Every December, the city's youth orchestra ___ its winter season with a free concert in the park.",
      ['open', 'opens', 'have opened', 'are opening'], 1, SP, 'Group noun',
      '<em>Orchestra</em> is a group noun, and it counts as one thing. The word <em>its</em> later in the sentence confirms that: <em>The orchestra opens its winter season.</em>' + PL3)
    q('Although the island is small, there ___ dozens of bird species that nest nowhere else.',
      ['is', 'was', 'are', 'were'], 2, FS, 'Subject after the verb',
      'After <em>there</em>, the subject follows the verb: <em>dozens of bird species</em>, which is plural. That leaves <em>are</em> and <em>were</em>. The other verbs, <em>is</em> and <em>nest</em>, are in the present, so <em>are</em> fits.')
    q('In notes published in 1843, Ada Lovelace imagined that calculating machines ___ music one day.',
      ['would compose', 'will compose', 'compose', 'have composed'], 0, MT, 'Would',
      'Lovelace wrote in 1843 and looked ahead from there. For the future seen from a point in the past, <em>will</em> becomes <em>would</em>: <em>would compose</em>.')
    q('Mangrove trees grow along muddy tropical coasts, ___ their tangled roots into water too salty for most other trees.',
      ['sinks', 'they sink', 'sank', 'sinking'], 3, RV, 'Already has its verb',
      'The sentence already has its verb: <em>Mangrove trees grow.</em> After the comma, the <em>-ing</em> form adds a description. A real verb such as <em>sinks</em> or <em>sank</em> cannot follow a comma with no joining word, and <em>they sink</em> would put a sentence on each side of a comma.')
    q('The argument that the historian makes in her final three chapters ___ on letters that were discovered only recently.',
      ['rely', 'relies', 'have relied', 'are relying'], 1, FS, 'That or who piece in between',
      'What relies on letters? <em>The argument.</em> The piece <em>that the historian makes in her final three chapters</em> has its own verb, <em>makes</em>. Skip it: <em>The argument relies.</em>' + PL3)
    q("The clock's face has two small dials, which ___ the phases of the Moon and the day of the week.",
      ['shows', 'has shown', 'show', 'is showing'], 2, SP, 'Which looks back',
      '<em>Which</em> points back to <em>two small dials</em>, so its verb is plural: <em>They show the phases of the Moon.</em>' + SG3)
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
        card(p('<strong>How to use this.</strong> The timer is optional. Work each question with the method: read the choices, find the subject or the time clue, then match and reread. The <strong>Highlight</strong> and <strong>Cross out</strong> tools in the bar let you mark up the text as you go. Highlighting the subject is a good habit here. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by move and by feature, and an explanation for each question appear on the My Answers tab.')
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
        card('<h3 style="margin:0 0 8px;">The seven rules</h3>' + rules_card()),
        tech('By Test Day',
             tip('Read the choices first', 'A singular form beside a plural form means agreement. The same fit at different times means time. <em>-ing</em>, <em>to</em> and <em>having</em> forms mean a real-verb check.')
             + tip('Say the subject and the verb together', 'After you choose, read the two words with nothing between them: <em>The trail closes.</em> It is a quick check, and it can catch a slip before you move on.'), 0),
        tech('Find the Subject',
             tip('Start from the verb', 'Ask who or what does it. The noun right beside the verb is often not the answer.')
             + tip('Skip what sits between', 'A phrase that starts with a word such as <em>of</em> or <em>in</em>, extra information between commas, and a <em>that</em> or <em>who</em> piece can all sit between the subject and the verb.')
             + tip('Look after the verb when the order is flipped', 'After <em>there is</em> and <em>there are</em>, and after an opening phrase about a place, the subject follows the verb. Flip the sentence back to check.'), 1),
        tech('Singular or Plural?',
             tip('One <em>-s</em>, not two', 'On a verb, <em>-s</em> means singular: <em>The trail closes. The trails close.</em> Swap in <em>it</em> or <em>they</em> to check.')
             + tip('Only <em>and</em> adds', 'Two subjects joined by <em>and</em> are plural. <em>Along with</em> and <em>as well as</em> start extra information, and it lifts out.')
             + tip('Looks plural, counts as one', '<em>Each</em>, <em>every</em>, <em>one of</em>, an <em>-ing</em> subject and a group noun take a singular verb.'), 2),
        tech('Match the Time',
             tip('Find the clue', 'A date or a word such as <em>today</em>, <em>since</em> or <em>next year</em> sets the time.')
             + tip('Stay with the other verbs', 'With no clue word, use the time of the verbs around the blank. A change of time needs a clue.')
             + tip('<em>Has</em> reaches now, and <em>had</em> comes first', '<em>Since 1990, the park has added six trails. By the time the storm ended, the river had risen.</em>'), 0),
        tech('Is It a Real Verb?',
             tip('Test the form after <em>it</em>', '<em>It closes</em> can stand as a sentence. <em>It closing</em> and <em>It to close</em> cannot.')
             + tip('Count the verbs', 'If the subject has no verb, the blank supplies a real one. If it already has one, the blank takes an <em>-ing</em> form or a <em>to</em> form, unless a joining word such as <em>and</em> comes first.'), 1),
    ])


# ====================================================================== EXIT TICKET
def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    e1 = exit_q(1, 'The collection of letters that the poet wrote to her sisters ___ kept in a climate-controlled room at the university library.',
                ['are', 'is', 'were', 'have been'], 1,
                'What is kept in the room? <em>The collection.</em> Skip <em>of letters</em> and the <em>that</em> piece: <em>The collection is kept.</em> The other three choices are plural.')
    e2 = exit_q(2, "New York City's subway opened in 1904 with a single line. Since then, the system ___ to more than 400 stations.",
                ['grows', 'grew', 'has grown', 'had grown'], 2,
                '<em>Since then</em> starts in 1904 and reaches the present, so the verb needs <em>has</em>: <em>has grown</em>.')
    e3 = exit_q(3, 'In a small workshop on the island, glassmakers ___ each vase by hand, using tools that have changed little in three hundred years.',
                ['shaping', 'to shape', 'shape', 'having shaped'], 2,
                'The subject <em>glassmakers</em> has no verb yet, so the blank needs a real one. Try each choice after <em>they</em>: only <em>They shape</em> can stand as a sentence.')
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Three questions to check the main ideas. Each one takes your first answer, then shows the explanation.', 'margin-bottom:0;')),
        e1, e2, e3,
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time the choices are four forms of one verb. Make it an if-then. (Shape: "If two choices differ only in number, <span style="white-space:nowrap;">I ___."</span>)', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review what makes a complete sentence, go back to ' + ext(G2, 'SAT Grammar 2: Sentence Boundaries'), 'font-size:14px;')
             + p('To review lifting a piece out of a sentence, go back to ' + ext(C1, 'SAT Grammar 3: Commas 1'), 'font-size:14px;')
             + p('For mixed practice with transitions and punctuation, try ' + ext(G7, 'SAT Grammar 7: Mixed Review'), 'font-size:14px;')
             + p('The grammar series continues with ' + ext(G9, 'SAT Grammar 9: Pronouns, Agreement and Clear Reference'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'subject': tab_subject(), 'number': tab_number(), 'when': tab_when(), 'realverb': tab_realverb(),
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
TAG_SOURCE = 'sat-grammar-verbs-agreement-and-tense'
TAG_DIFFICULTY = {
    'medium': 'L1 L2 L3 L4 L5 L6 L7 L8 L9 L10 L11 L12 L13 L14 L15',
    'hard': 'P11 P16 P17 P20',
}
TAGS = {
    'tiG1': ('sv-find-the-subject', ('form', 'Checked something other than number first; the choices differ in singular and plural.')),
    'tiG2': ('tense-match-the-time', ('form', 'Checked something other than the time first; the choices differ in time.')),
    'tiG3': ('verb-real-verb-needed', ('form', 'Checked something other than real verb first; the choices mix -ing, to and real verbs.')),
    'tiG4': ('sv-find-the-subject', ('form', 'Checked something other than number first; the choices differ in singular and plural.')),
    'L1': ('sv-clause-in-between', {'A': ('form.subject-verb', '"contains" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has contained" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is containing" is singular; the subject is plural.')}),
    'L2': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"suggest" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have suggested" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are suggesting" is plural; the subject is singular.')}),
    'L3': ('sv-subject-after-verb', {'A': ('form.subject-verb', '"hangs" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"has hung" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is hanging" is singular; the subject is plural.')}),
    'L4': ('sv-clause-in-between', {'A': ('form.subject-verb', '"capture" is plural; the subject is singular.'), 'B': ('form.subject-verb', '"are capturing" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have captured" is plural; the subject is singular.')}),
    'L5': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"give" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have given" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are giving" is plural; the subject is singular.')}),
    'L6': ('sv-and-makes-plural', {'A': ('form.subject-verb', '"shares" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has shared" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is sharing" is singular; the subject is plural.')}),
    'L7': ('sv-looks-plural-is-singular', {'A': ('form.subject-verb', '"show" is plural; the subject is singular.'), 'B': ('form.subject-verb', '"have shown" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are showing" is plural; the subject is singular.')}),
    'L8': ('sv-looks-plural-is-singular', {'A': ('form.subject-verb', '"allow" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have allowed" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are allowing" is plural; the subject is singular.')}),
    'tiN1': ('sv-s-means-singular', {'B': ('form.subject-verb', '"sit" is plural; the subject is singular.')}),
    'tiN2': ('sv-s-means-singular', {'A': ('form.subject-verb', '"is" is singular; the subject is plural.')}),
    'tiN3': ('sv-s-means-singular', {'A': ('form.subject-verb', '"speaks" is singular; the subject is plural.')}),
    'tiN4': ('sv-s-means-singular', {'B': ('form.subject-verb', '"speak" is plural; the subject is singular.')}),
    'L9': ('tense-had-earlier-event', {'A': ('form.tense', '"studies" puts the verb in a different time.'), 'B': ('form.tense', '"has studied" puts the verb in a different time.'), 'D': ('form.tense', '"will study" puts the verb in a different time.')}),
    'L10': ('tense-match-the-time', {'A': ('form.tense', '"grew" puts the verb in a different time.'), 'C': ('form.tense', '"had grown" puts the verb in a different time.'), 'D': ('form.tense', '"were growing" puts the verb in a different time.')}),
    'L11': ('tense-has-have-up-to-now', {'A': ('form.tense', '"receives" puts the verb in a different time.'), 'B': ('form.tense', '"received" puts the verb in a different time.'), 'D': ('form.tense', '"will receive" puts the verb in a different time.')}),
    'L12': ('tense-would', {'A': ('form.tense', '"walk" puts the verb in a different time.'), 'B': ('form.tense', '"will walk" puts the verb in a different time.'), 'C': ('form.tense', '"have walked" puts the verb in a different time.')}),
    'tiT1': ('tense-match-the-time', {'B': ('form.tense', '"has built" puts the verb in a different time.'), 'C': ('form.tense', '"will build" puts the verb in a different time.')}),
    'tiT2': ('tense-match-the-time', {'A': ('form.tense', '"built" puts the verb in a different time.'), 'B': ('form.tense', '"has built" puts the verb in a different time.')}),
    'tiT3': ('tense-match-the-time', {'A': ('form.tense', '"lent" puts the verb in a different time.'), 'C': ('form.tense', '"will lend" puts the verb in a different time.')}),
    'tiT4': ('tense-match-the-time', {'A': ('form.tense', '"offered" puts the verb in a different time.'), 'C': ('form.tense', '"had offered" puts the verb in a different time.')}),
    'L13': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"creating" is not a real verb, and the sentence needs one.'), 'B': ('form.no-real-verb', '"to create" is not a real verb, and the sentence needs one.'), 'C': ('form.no-real-verb', '"having created" is not a real verb, and the sentence needs one.')}),
    'L14': ('verb-already-has-its-verb', {'A': ('form.extra-verb', 'The sentence already has its verb; "saves" adds a second one.'), 'B': ('form.extra-verb', 'The sentence already has its verb; "saved" adds a second one.'), 'D': ('boundary.comma-splice', '"they save" starts a second sentence after the comma.', 'alt:form.extra-verb')}),
    'L15': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"performing" is not a real verb, and the sentence needs one.'), 'B': ('form.no-real-verb', '"to perform" is not a real verb, and the sentence needs one.'), 'D': ('form.no-real-verb', '"having performed" is not a real verb, and the sentence needs one.')}),
    'tiR1': ('verb-real-verb-needed', {'B': ('form.no-real-verb', '"opening" is not a real verb, and the sentence needs one.')}),
    'tiR2': ('verb-real-verb-needed', {'A': ('form.extra-verb', 'The sentence already has its verb; "connects" adds a second one.')}),
    'tiR3': ('verb-real-verb-needed', {'B': ('form.no-real-verb', '"connecting" is not a real verb, and the sentence needs one.')}),
    'tiR4': ('verb-real-verb-needed', {'A': ('form.extra-verb', 'The sentence already has its verb; "strengthen" adds a second one.')}),
    'skB1': ('sv-s-means-singular', {'B': ('form.subject-verb', '"rise" is plural; the subject is singular.')}),
    'skB2': ('sv-s-means-singular', {'A': ('form.subject-verb', '"costs" is singular; the subject is plural.')}),
    'skB3': ('sv-s-means-singular', {'B': ('form.subject-verb', '"run" is plural; the subject is singular.')}),
    'skB4': ('sv-s-means-singular', {'A': ('form.subject-verb', '"uses" is singular; the subject is plural.')}),
    'skB5': ('sv-s-means-singular', {'B': ('form.subject-verb', '"take" is plural; the subject is singular.')}),
    'skB6': ('sv-s-means-singular', {'B': ('form.subject-verb', '"meet" is plural; the subject is singular.')}),
    'skC1': ('tense-match-the-time', {'B': ('form.tense', '"live" puts the verb in a different time.'), 'C': ('form.tense', '"will live" puts the verb in a different time.')}),
    'skC2': ('tense-match-the-time', {'A': ('form.tense', '"lasted" puts the verb in a different time.'), 'B': ('form.tense', '"had lasted" puts the verb in a different time.')}),
    'skC3': ('tense-match-the-time', {'A': ('form.tense', '"grew" puts the verb in a different time.'), 'C': ('form.tense', '"will grow" puts the verb in a different time.')}),
    'skC4': ('tense-match-the-time', {'A': ('form.tense', '"passes" puts the verb in a different time.'), 'C': ('form.tense', '"will pass" puts the verb in a different time.')}),
    'skC5': ('tense-match-the-time', {'A': ('form.tense', '"climb" puts the verb in a different time.'), 'C': ('form.tense', '"will climb" puts the verb in a different time.')}),
    'skC6': ('tense-match-the-time', {'B': ('form.tense', '"fed" puts the verb in the past; the text is a present habit.'), 'C': ('form.tense', '"had fed" puts the verb in a different time.')}),
    'skD1': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"opening" is not a real verb, and the sentence needs one.')}),
    'skD2': ('verb-real-verb-needed', {'B': ('form.extra-verb', 'The sentence already has its verb; "gives" adds a second one.')}),
    'skD3': ('verb-real-verb-needed', {'B': ('form.no-real-verb', '"closing" is not a real verb, and the sentence needs one.')}),
    'skD4': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"speaking" is not a real verb, and the sentence needs one.')}),
    'skD5': ('verb-real-verb-needed', {'B': ('form.extra-verb', 'The sentence already has its verb; "hold" adds a second one.')}),
    'skD6': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"slowing" is not a real verb, and the sentence needs one.')}),
    'P1': ('sv-phrase-in-between', {'A': ('form.subject-verb', '"draw" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have drawn" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are drawing" is plural; the subject is singular.')}),
    'P2': ('tense-time-clues', {'A': ('form.tense', '"notices" puts the verb in a different time.'), 'B': ('form.tense', '"will notice" puts the verb in a different time.'), 'D': ('form.tense', '"has noticed" puts the verb in a different time.')}),
    'P3': ('sv-and-makes-plural', {'A': ('form.subject-verb', '"affects" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"has affected" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"is affecting" is singular; the subject is plural.')}),
    'P4': ('sv-clause-in-between', {'B': ('form.subject-verb', '"are" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"were" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"have been" is plural; the subject is singular.')}),
    'P5': ('tense-has-have-up-to-now', {'B': ('form.tense', '"plant" puts the verb in a different time.'), 'C': ('form.tense', '"will plant" puts the verb in a different time.'), 'D': ('form.tense', '"had planted" puts the verb in a different time.')}),
    'P6': ('sv-subject-after-verb', {'A': ('form.subject-verb', '"was" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"is" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has been" is singular; the subject is plural.')}),
    'P7': ('tense-time-clues', {'A': ('form.tense', '"calculates" puts the verb in a different time.'), 'B': ('form.tense', '"has calculated" puts the verb in a different time.'), 'D': ('form.tense', '"will calculate" puts the verb in a different time.')}),
    'P8': ('sv-looks-plural-is-singular', {'A': ('form.subject-verb', '"are" is plural; the subject is singular.'), 'B': ('form.subject-verb', '"were" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"have been" is plural; the subject is singular.')}),
    'P9': ('verb-real-verb-needed', {'A': ('form.no-real-verb', '"drinking" is not a real verb, and the sentence needs one.'), 'C': ('form.no-real-verb', '"to drink" is not a real verb, and the sentence needs one.'), 'D': ('form.no-real-verb', '"having drunk" is not a real verb, and the sentence needs one.')}),
    'P10': ('sv-clause-in-between', {'B': ('form.subject-verb', '"marks" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has marked" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is marking" is singular; the subject is plural.')}),
    'P11': ('tense-had-earlier-event', {'A': ('form.tense', '"study" puts the verb in a different time.'), 'C': ('form.tense', '"will study" puts the verb in a different time.'), 'D': ('form.tense', '"have studied" puts the verb in a different time.')}),
    'P12': ('sv-looks-plural-is-singular', {'A': ('form.subject-verb', '"help" is plural; the subject is singular.'), 'B': ('form.subject-verb', '"have helped" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"are helping" is plural; the subject is singular.')}),
    'P13': ('sv-phrase-in-between', {'B': ('form.subject-verb', '"preserves" is singular; the subject is plural.'), 'C': ('form.subject-verb', '"has preserved" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is preserving" is singular; the subject is plural.')}),
    'P14': ('verb-was-were-ing', {'A': ('form.tense', '"test" puts the verb in a different time.'), 'B': ('form.tense', '"will test" puts the verb in a different time.'), 'C': ('form.tense', '"have tested" puts the verb in a different time.')}),
    'P15': ('sv-looks-plural-is-singular', {'A': ('form.subject-verb', '"open" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have opened" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are opening" is plural; the subject is singular.')}),
    'P16': ('sv-subject-after-verb', {'A': ('form.subject-verb', '"is" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"was" is singular; the subject is plural.'), 'D': ('form.tense', '"were" puts the verb in a different time.')}),
    'P17': ('tense-would', {'B': ('form.tense', '"will compose" puts the verb in a different time.'), 'C': ('form.tense', '"compose" puts the verb in a different time.'), 'D': ('form.tense', '"have composed" puts the verb in a different time.')}),
    'P18': ('verb-already-has-its-verb', {'A': ('form.extra-verb', 'The sentence already has its verb; "sinks" adds a second one.'), 'B': ('boundary.comma-splice', '"they sink" starts a second sentence after the comma.', 'alt:form.extra-verb'), 'C': ('form.extra-verb', 'The sentence already has its verb; "sank" adds a second one.')}),
    'P19': ('sv-clause-in-between', {'A': ('form.subject-verb', '"rely" is plural; the subject is singular.'), 'C': ('form.subject-verb', '"have relied" is plural; the subject is singular.'), 'D': ('form.subject-verb', '"are relying" is plural; the subject is singular.')}),
    'P20': ('sv-verb-after-who-which-that', {'A': ('form.subject-verb', '"shows" is singular; the subject is plural.'), 'B': ('form.subject-verb', '"has shown" is singular; the subject is plural.'), 'D': ('form.subject-verb', '"is showing" is singular; the subject is plural.')}),
    'E1': ('sv-clause-in-between', 'form.subject-verb'),
    'E2': ('tense-has-have-up-to-now', 'form.tense'),
    'E3': ('verb-real-verb-needed', 'form.no-real-verb'),
    'skA1': 'sv-phrase-in-between',
    'skA2': 'sv-clause-in-between',
    'skA3': 'sv-subject-after-verb',
    'skA4': 'sv-phrase-in-between',
    'skA5': 'sv-subject-after-verb',
    'skA6': 'sv-phrase-in-between',
}
# ---------------------------------------------------------------- END OF TAGS
