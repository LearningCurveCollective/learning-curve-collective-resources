"""Content for ACT Reading: One Passage, Three Strategies.

Source of truth for the passage, the nine questions, the three strategy walks and all the copy.
Fix content here and rebuild; do not hand-edit the generated HTML.

Sentences are named "paragraph.sentence" (for example "4.5" is the fifth sentence of paragraph 4).
Every question is written with its correct CHOICE TEXT (key), not a position, so the letter is
worked out from the order of the choices.
"""

TITLE = 'ACT Reading: One Passage, Three Strategies'
FILE = 'ACT-Reading-One-Passage-Three-Strategies.html'
SUBTITLE = 'ACT Reading &bull; One Passage &bull; Three Strategies'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
ACT_PREP = 'https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html'
ACT_TIPS = 'https://www.act.org/content/act/en/students-and-parents/high-school-success/testing-advice-for-the-act/act-reading-test-tips.html'   # source of the two tips quoted in Game Plan section 3 (checked 2026-12-20)
FACTS_CHECKED = 'December 2026'

# ------------------------------------------------------------------ test facts (checked on act.org, 2026-12-19)
ACT = {'questions': 36, 'minutes': 40, 'scored': 27, 'sets': 4, 'per_set': 9,
       'KID': (44, 52), 'CS': (26, 33), 'IKI': (19, 26)}

CATS = {'KID': 'Key Ideas and Details', 'CS': 'Craft and Structure', 'IKI': 'Integration of Knowledge and Ideas'}

# ------------------------------------------------------------------ the passage
PASSAGE_KIND = 'Informational: this passage was written by Learning Curve Collective for this sheet.'
PASSAGE_TITLE = 'A Calendar Written in Wood'

PARAS = [
    [   # 1
        'By the 1920s, archaeologists in the American Southwest knew a great deal about the people who had built the stone towns of Chaco Canyon and the cliff dwellings of Mesa Verde.',
        'What they could not say was when.',
        'Layers of soil and changes in pottery showed which ruins were older than others, but not how old any of them was, and one common guess put the cliff dwellings at about two thousand years.',
        'The calendar the archaeologists lacked would come from an astronomer who had not set out to study the past at all.',
    ],
    [   # 2
        'Andrew Ellicott Douglass came to Flagstaff, Arizona, in 1894 to help establish an observatory, and by the early 1900s his attention had turned to the Sun.',
        'Sunspots, astronomers knew, grow more and less numerous over a cycle of about eleven years.',
        "Douglass suspected that this cycle left its mark on Earth's weather.",
        'To test the idea he needed weather records that spanned many cycles, and in Arizona such records went back only a few decades.',
        'So he looked for a record that nature had kept.',
        'In dry country, he reasoned, a pine can grow only as much as the rain allows: a wet year leaves a wide ring in the trunk, and a dry year leaves a narrow one.',
        "In 1904 he began collecting sections of pine from Flagstaff's lumberyards and measuring their rings with a ruler and a magnifying lens.",
    ],
    [   # 3
        'Counting rings, however, is not the same as dating them.',
        'In a hard drought a tree may lay down a ring too thin to see, or no ring at all, and a single miscount assigns every earlier ring to the wrong year.',
        "Douglass's solution was to stop reading trees one at a time.",
        'Because the pines of a region live through the same wet and dry years, they carry the same pattern of wide and narrow rings.',
        'By matching that pattern from tree to tree, a method now called crossdating, he could catch a ring missing from one trunk and tie each ring to its exact year.',
        'The method had a second use.',
        'If the inner rings of a living tree matched the outer rings of an old beam, the two could be joined into one longer record, and an older beam could extend it again.',
    ],
    [   # 4
        'Some years later, Clark Wissler of the American Museum of Natural History asked Douglass whether timbers from ancient ruins could be dated, and expeditions began sending him sections of roof beams.',
        'The beams matched one another, and by the late 1920s Douglass had built from them a sequence 585 years long.',
        'It was, however, a floating chronology.',
        'He could say that a beam from the ruin at Aztec, New Mexico, had been cut about forty years after a beam from Pueblo Bonito, but he could not name the calendar year of either.',
        'His dated chronology, which ran backward from living trees through the roof beams of old Hopi villages, reached only to A.D. 1260.',
        'Somewhere before that year, he believed, lay a gap of unknown length, with the floating centuries on its far side.',
    ],
    [   # 5
        'To find wood that would close the gap, the National Geographic Society paid for three "beam expeditions," the last in the summer of 1929.',
        'Its leaders did not dig at random.',
        'Pottery offered a rough clock: earlier ruins held red ware, the Hopi villages held yellow, and an orange ware seemed to belong to the years between.',
        'A ruin scattered with orange pottery had probably been lived in during the missing years, and its roof beams should hold the missing rings.',
        'One such ruin lay in the town of Show Low, Arizona.',
        'There, on June 22, 1929, two archaeologists uncovered a burned log so fragile that they wrapped it in twine before lifting it out.',
        'They labeled it HH-39.',
        'That evening, by the light of a gasoline torch in the village hotel, Douglass read its rings.',
        'The outer rings matched his dated chronology back to 1260, and the rings inside them carried the record on, without a break, to 1237.',
        'Those inner rings matched the last decades of the floating chronology.',
    ],
    [   # 6
        "The beam's surprise was that there had never been a gap.",
        'The two records had overlapped by twenty-six years all along.',
        'The overlap had gone unproven because the timbers that covered those years were few, small, and in poor condition.',
        'Douglass had suspected the match more than a year earlier, but he would not announce dates on evidence that thin.',
        'HH-39, with its long run of rings reaching into both records, settled the question, and the results came quickly.',
        'That December he published construction dates for about forty ruins.',
        'The oldest beam at Pueblo Bonito, he reported, had been cut in A.D. 919.',
        'The cliff dwellings of Mesa Verde turned out to be less than a thousand years old.',
    ],
    [   # 7
        'Douglass never did persuade most scientists that sunspots steer the weather, and the idea that first sent him to the lumberyards has not held up.',
        'The tool he built along the way has fared better.',
        'In 1937 the University of Arizona founded a tree-ring laboratory with Douglass as its director, and crossdating is now used to date old buildings, to reconstruct centuries of drought, and to check dates obtained by other methods.',
        "His story is often told as one evening's triumph in a village hotel.",
        'It is better understood as twenty-five years of patient measurement, much of it spent answering a question he had never meant to ask.',
    ],
]

# Where each fact in the passage comes from, for an educator's review (not shown on the sheet).
SOURCES = [
    ('A. E. Douglass, "The Secret of the Southwest Solved by Talkative Tree Rings," National Geographic, December 1929 (copy at sheppard.ltrr.arizona.edu/tour/BridgingTheGap1929-12.pdf)',
     'sunspots as the starting point; rainfall and ring width; three beam expeditions; the 585-year floating sequence; the dated record reaching 1260; red, orange and yellow pottery; Show Low and the charred wood; June 22, 1929; twine and paraffin; the gasoline torch in the village hotel; rings from 1237 to about 1380; the 26-year overlap; few and defective timbers for those years; about 40 ruins dated; Pueblo Bonito beam cut in 919; the 1276 to 1299 drought'),
    ('Laboratory of Tree-Ring Research history page (ltrr.arizona.edu/~grissino/history.htm)',
     'first specimens from Flagstaff lumberyards in 1904; steel ruler and magnifying lens; Clark Wissler; the Laboratory founded in 1937'),
    ('Stephen E. Nash, "Good Science, Eureka, HH-39" (sapiens.org)',
     'the two-thousand-year guess for Mesa Verde; Douglass had suspected the match earlier and waited for better evidence; the single-evening story is a simplification'),
    ('Smithsonian Magazine, "Why an Astronomer Turned to Trees to Try to Solve a Celestial Mystery"',
     'no long weather records to compare with sunspots; the sunspot and climate idea did not hold up'),
]

# ------------------------------------------------------------------ why a choice fails
FAILS = {
    'opposite': ('Opposite', 'It says the reverse of what the passage says.'),
    'absent': ('Not in the passage', 'It may sound reasonable, but the passage does not say it.'),
    'offtask': ('True, but not the answer', 'The passage does say it. It answers a different question.'),
    'mixed': ('Mixed-up detail', 'It uses words from the passage but ties them to a different person, time or cause than the passage does.'),
    'part': ('One part only', 'It fits one paragraph when the question asks about the whole passage.'),
    'meaning': ('Another meaning', 'For a word question: a real meaning of the word that does not fit this sentence.'),
}

# ------------------------------------------------------------------ the nine questions
# needs: 'place' = the stem names the place; 'scan' = the stem gives a word to scan for; 'whole' = needs the whole passage
QUESTIONS = [
    dict(n=1, cat='KID', type='Main idea', needs='whole', scan='',
         stem='The main idea of the passage is that:',
         choices=['Douglass proved that the eleven-year sunspot cycle controls rainfall in the Southwest.',
                  'a tree in a dry region records wet and dry years in the width of its rings.',
                  'a method Douglass built to study weather gave archaeologists the calendar they had lacked.',
                  "the dating of the Southwest's ruins was the result of a single lucky discovery in the summer of 1929."],
         key='a method Douglass built to study weather gave archaeologists the calendar they had lacked.',
         model=['1.4', '7.5'], also=['1.2', '1.3', '2.5', '6.6', '7.1', '7.2'],
         where='the frame of the passage: the end of paragraph 1 and the end of paragraph 7',
         own='A way of reading tree rings, first meant for studying weather, ended up dating the ruins.',
         right='The first paragraph ends by promising that the missing calendar <em>would come from an astronomer who had not set out to study the past</em>, and the last sentence says his years of measurement went to <em>answering a question he had never meant to ask</em>. The paragraphs between those two sentences tell how that happened.',
         wrong={'Douglass proved that the eleven-year sunspot cycle controls rainfall in the Southwest.':
                    ('opposite', 'The last paragraph says he <em>never did persuade most scientists</em> of this and that the idea <em>has not held up</em>.'),
                'a tree in a dry region records wet and dry years in the width of its rings.':
                    ('part', 'The passage does say this, in paragraph 2. But it is one step along the way. A main idea has to cover where the passage begins and where it ends: the missing calendar, and how it was found.'),
                "the dating of the Southwest's ruins was the result of a single lucky discovery in the summer of 1929.":
                    ('opposite', 'The author closes by setting that version aside: the story <em>is better understood as twenty-five years of patient measurement</em>.')},
         sort_note='Needs the whole passage. A main idea question has no single spot. Leave it until you have read the most.',
         how={'pf': 'This is where reading first pays off. Look at your seven labels together: where does the passage begin, and where does it end up?',
              'qf': 'You have now read most of the passage in pieces, and you have just skimmed the rest. Ask what the first paragraph sets up and what the last one concludes.',
              'pp': 'You have read the whole passage, one paragraph at a time. Ask what the first paragraph sets up and what the last one concludes.'}),
    dict(n=2, cat='KID', type='Detail', needs='scan', scan='measuring',
         stem='According to the passage, Douglass first began measuring tree rings because he:',
         choices=['had been asked by a museum to find out how old certain roof beams were.',
                  "wanted a record that reached back further than Arizona's weather records.",
                  'hoped to show that a tree can fail to add a ring during a drought.',
                  'needed to know which pines near Flagstaff were old enough to be cut for lumber.'],
         key="wanted a record that reached back further than Arizona's weather records.",
         model=['2.4', '2.5'], also=['2.3', '2.6', '2.7'],
         where='paragraph 2',
         own='He needed a long weather record, and the written ones were too short.',
         right='Paragraph 2 gives the chain of reasons. He <em>needed weather records that spanned many cycles</em>, Arizona&rsquo;s <em>went back only a few decades</em>, and <em>so he looked for a record that nature had kept</em>.',
         wrong={'had been asked by a museum to find out how old certain roof beams were.':
                    ('mixed', 'A museum did ask, but that is paragraph 4, <em>some years later</em>. The question asks why he <em>first</em> began, which was in 1904.'),
                'hoped to show that a tree can fail to add a ring during a drought.':
                    ('mixed', 'Missing rings are a problem he had to solve in paragraph 3. They were not his reason for starting.'),
                'needed to know which pines near Flagstaff were old enough to be cut for lumber.':
                    ('absent', 'The lumberyards are where he found his samples. The passage says nothing about choosing trees to cut.')},
         sort_note='Gives you something to scan for. No paragraph is named, but you can look for the moment the measuring begins.',
         how={'pf': 'No paragraph is named, so use your labels. Which one covers why Douglass turned to tree rings?',
              'qf': 'Scan for the moment the tree-ring work begins: the word <em>measuring</em>, or a year. Then read that whole paragraph, because a reason usually comes before the action.',
              'pp': 'You have just read paragraph 2, which explains how Douglass came to tree rings. Answer this one while the paragraph is fresh.'}),
    dict(n=3, cat='CS', type='Word in context', needs='place', scan='floating',
         stem='As it is used in the fourth paragraph, the word <em>floating</em> most nearly means:',
         choices=['buoyant.', 'fluctuating.', 'wandering.', 'unanchored.'],
         key='unanchored.',
         model=['4.4'], also=['4.3', '4.6'],
         where='paragraph 4, the sentence after the word',
         own='Not tied to real calendar years.',
         right='The next sentence explains the word: he knew how many years separated two beams, but <em>he could not name the calendar year of either</em>. The sequence held together, but it was not fastened to the calendar. That is <strong>unanchored</strong>.',
         wrong={'buoyant.': ('meaning', '<em>Buoyant</em> is the everyday meaning: able to float on water. Nothing here is on water.'),
                'fluctuating.': ('meaning', '<em>Fluctuating</em> means rising and falling. The 585-year sequence itself was not changing.'),
                'wandering.': ('meaning', '<em>Wandering</em> means moving from place to place. The sequence was not moving. It had no fixed place on the calendar yet.')},
         sort_note='Names the place. The stem gives you the paragraph and the word.',
         how={'pf': 'The stem names the paragraph. Go back to it, find the word, and read the sentence after it too.',
              'qf': 'The stem gives you the paragraph and the word. Read the sentence that holds the word, then keep going: the sentence after it is often the explanation.',
              'pp': 'You have just read paragraph 4. Find the word and reread the sentence that follows it.'}),
    dict(n=4, cat='CS', type='Purpose of a detail', needs='place', scan='no ring at all',
         stem='The author most likely mentions that a tree may lay down "no ring at all" (third paragraph) in order to:',
         choices=["explain why counting one tree's rings cannot be trusted to give exact years.",
                  'show that pines are a poor source of information about past rainfall.',
                  'argue that droughts were more severe in the past than they are today.',
                  'suggest that Douglass measured his first samples of pine carelessly.'],
         key="explain why counting one tree's rings cannot be trusted to give exact years.",
         model=['3.1', '3.2'], also=['3.3', '3.5'],
         where='paragraph 3, its first two sentences',
         own='To show why simply counting rings can give the wrong year.',
         right='The paragraph opens with its point: counting rings <em>is not the same as dating them</em>. The missing ring is the reason, because <em>a single miscount assigns every earlier ring to the wrong year</em>. The detail sets up the problem that crossdating solves.',
         wrong={'show that pines are a poor source of information about past rainfall.':
                    ('opposite', 'The whole passage treats pine rings as a good record of rainfall. The missing ring is a problem to solve, not a reason to give up.'),
                'argue that droughts were more severe in the past than they are today.':
                    ('absent', 'The passage does not compare past droughts with present ones.'),
                'suggest that Douglass measured his first samples of pine carelessly.':
                    ('absent', 'The miscount comes from the tree, not from careless work. The passage does not criticize his measuring.')},
         sort_note='Names the place. The stem gives you the paragraph and quotes the words.',
         how={'pf': 'The stem names the paragraph. Check its label on your map, then ask what job this detail does for that paragraph.',
              'qf': 'The stem gives you the paragraph and the quoted words. Read the paragraph from its first sentence: a detail usually serves the point made just before it.',
              'pp': 'You have just read paragraph 3. Find the quoted words and look at the sentence that comes right before them.'}),
    dict(n=5, cat='KID', type='Inference', needs='scan', scan='crossdating',
         stem='It can reasonably be inferred from the passage that crossdating would work least well on wood from trees that:',
         choices=['grew beside a stream that supplied steady water every year.',
                  "grew on a dry hillside where growth depended on each year's rain.",
                  'had been cut and used as roof beams in an ancient building.',
                  'had been burned in a fire before they were buried.'],
         key='grew beside a stream that supplied steady water every year.',
         model=['2.6', '3.4'], also=['3.5'],
         where='paragraph 3, with one sentence from paragraph 2',
         own='Trees whose rings all look alike, because there is no pattern to match.',
         right='Crossdating works by matching <em>the same pattern of wide and narrow rings</em>, and paragraph 2 says the pattern comes from rain: <em>a wet year leaves a wide ring</em> and <em>a dry year leaves a narrow one</em>. A tree with steady water would add rings of about the same width each year, so it would have no pattern to match.',
         wrong={"grew on a dry hillside where growth depended on each year's rain.":
                    ('opposite', 'These are the trees the method depends on. Their rings change with the rain, which creates the pattern.'),
                'had been cut and used as roof beams in an ancient building.':
                    ('opposite', 'Paragraph 4 says the roof beams <em>matched one another</em>. Crossdating worked on them.'),
                'had been burned in a fire before they were buried.':
                    ('opposite', 'HH-39 was a burned log, and Douglass read its rings the evening it was found.')},
         sort_note='Gives you something to scan for. <em>Crossdating</em> is a term you can find quickly. This one then asks you to reason from what you find.',
         how={'pf': 'Your map shows where crossdating is explained. Reread how the matching works, then ask what would leave nothing to match.',
              'qf': 'Scan for <em>crossdating</em>. You were in this paragraph for question 4. The passage does not answer this one directly, so ask what the method needs and which trees would not supply it.',
              'pp': 'You have just read how crossdating works. Paragraph 2 told you what makes one ring wider than another. Put those two ideas together.'}),
    dict(n=6, cat='KID', type='Cause and effect', needs='scan', scan='Show Low',
         stem='According to the passage, the 1929 expedition chose to dig at Show Low mainly because:',
         choices=['Douglass had collected his first sections of pine there in 1904.',
                  'the ruin there was believed to be the oldest in the Southwest.',
                  'pottery there suggested the ruin had been lived in during the missing years.',
                  'the roof beams taken from the old Hopi villages had proved too damaged to measure.'],
         key='pottery there suggested the ruin had been lived in during the missing years.',
         model=['5.4', '5.5'], also=['5.2', '5.3'],
         where='paragraph 5, just before the name Show Low',
         own='Its pottery pointed to the missing years, so its beams might hold the missing rings.',
         right='The reason comes just before the name. <em>A ruin scattered with orange pottery had probably been lived in during the missing years</em>, and then: <em>One such ruin lay in the town of Show Low</em>.',
         wrong={'Douglass had collected his first sections of pine there in 1904.':
                    ('mixed', 'His first sections came from the lumberyards of Flagstaff (paragraph 2), not from Show Low.'),
                'the ruin there was believed to be the oldest in the Southwest.':
                    ('absent', 'The passage does not call any ruin the oldest. The team wanted a ruin from the years in between.'),
                'the roof beams taken from the old Hopi villages had proved too damaged to measure.':
                    ('mixed', 'The Hopi beams were measured: paragraph 4 says the dated chronology ran through them. The weak timbers in paragraph 6 are a different set.')},
         sort_note='Gives you something to scan for. A place name with capital letters is quick to find.',
         how={'pf': 'Your map shows which paragraph covers the 1929 dig. Find the name, then read the sentences before it for the reason.',
              'qf': 'Scan for the capital letters of <em>Show Low</em>. A stem that asks <em>because</em> wants a reason, and reasons often come just before the thing they explain, so read backward from the name.',
              'pp': 'You have just read paragraph 5. Find the name and look at the two sentences before it.'}),
    dict(n=7, cat='IKI', type='Evidence for a claim', needs='scan', scan='HH-39',
         stem="Which of the following details from the passage most directly supports the claim that HH-39 connected Douglass's two tree-ring records?",
         choices=['The log was so fragile that it was wrapped in twine before it was lifted out.',
                  'Its outer rings matched the dated chronology, and its inner rings matched the floating one.',
                  'Its rings carried the dated chronology back from 1260 to 1237.',
                  'It came from a ruin where orange pottery had been found.'],
         key='Its outer rings matched the dated chronology, and its inner rings matched the floating one.',
         model=['5.9', '5.10'], also=['6.2', '6.5'],
         where='paragraph 5, its last two sentences',
         own='One end of the log matched one record and the other end matched the other.',
         right='To connect two records, one piece of wood has to match both. The last two sentences of paragraph 5 say that it did: <em>the outer rings matched his dated chronology</em> and those <em>inner rings matched the last decades of the floating chronology</em>.',
         wrong={'The log was so fragile that it was wrapped in twine before it was lifted out.':
                    ('offtask', 'The passage says this, but it describes the condition of the log. It says nothing about the two records.'),
                'Its rings carried the dated chronology back from 1260 to 1237.':
                    ('offtask', 'The passage says this, and it matters. But it is about one record only. To connect two records, the log has to match both.'),
                'It came from a ruin where orange pottery had been found.':
                    ('offtask', 'The passage says this, but it explains why the team dug there. It does not show that the log matched either record.')},
         sort_note='Gives you something to scan for. <em>HH-39</em> stands out on the page.',
         how={'pf': 'Your map shows where HH-39 turns up. Every choice here is in the passage, so ask which one shows the two records being joined.',
              'qf': 'Scan for <em>HH-39</em>. You were in this paragraph for question 6. Every choice here is in the passage, so ask which one shows the two records being joined.',
              'pp': 'You are still in paragraph 5. Every choice here is in the passage, so ask which one shows the two records being joined.'}),
    dict(n=8, cat='CS', type='Structure', needs='place', scan='',
         stem='The last paragraph differs from the rest of the passage in that it:',
         choices=['returns to a step-by-step explanation of how crossdating is done.',
                  'introduces a scientist who disputed the construction dates that Douglass published.',
                  'describes the events of June 22, 1929, in greater detail.',
                  "turns from telling what happened to weighing what Douglass's work achieved."],
         key="turns from telling what happened to weighing what Douglass's work achieved.",
         model=['7.2', '7.5'], also=['7.1', '7.3', '7.4'],
         where='paragraph 7',
         own='It stops telling the story and judges what came of it.',
         right='Paragraphs 2 to 6 tell events in order. The last paragraph steps back to judge them: the sunspot idea <em>has not held up</em>, the tool <em>has fared better</em>, and the story <em>is better understood</em> a certain way. Those are judgments, not events.',
         wrong={'returns to a step-by-step explanation of how crossdating is done.':
                    ('mixed', 'That explanation is in paragraph 3. The last paragraph only lists what crossdating is used for now.'),
                'introduces a scientist who disputed the construction dates that Douglass published.':
                    ('absent', 'No one in the passage disputes the dates. <em>Most scientists</em> doubted the sunspot idea, which is a different matter.'),
                'describes the events of June 22, 1929, in greater detail.':
                    ('mixed', 'That day is told in paragraph 5. The last paragraph mentions the evening only to say the story is more than that.')},
         sort_note='Names the place. <em>The last paragraph</em> is as exact as a paragraph number.',
         how={'pf': 'The stem names the paragraph. Compare its label on your map with the six labels above it.',
              'qf': 'Read the last paragraph in full. To see how it differs, think back to the paragraphs you have already read for questions 3 and 4: what were they doing?',
              'pp': 'You have just read the last paragraph. Ask what it does that paragraphs 2 to 6 did not.'}),
    dict(n=9, cat='IKI', type="The author's argument", needs='whole', scan='',
         stem="The author makes the case that the usual telling of Douglass's story is incomplete mainly by:",
         choices=['questioning whether the beam labeled HH-39 was really as old as Douglass claimed.',
                  'quoting scientists who doubt that tree rings can be matched to calendar years.',
                  'showing that the 1929 find confirmed what years of earlier work had already built.',
                  'pointing out that the dates Douglass published in 1929 were later corrected.'],
         key='showing that the 1929 find confirmed what years of earlier work had already built.',
         model=['6.4', '7.4', '7.5'], also=['6.2', '6.3', '6.5', '7.2'],
         where='the end of the passage: paragraph 6 and the last two sentences of paragraph 7',
         own='By showing the famous evening only confirmed what years of work had already built.',
         right='The author names the usual telling, <em>one evening&rsquo;s triumph</em>, and answers it with <em>twenty-five years of patient measurement</em>. The passage has already supplied the support: both records were built before 1929, and Douglass <em>had suspected the match more than a year earlier</em>. The beam <em>settled the question</em>. It did not start the work.',
         wrong={'questioning whether the beam labeled HH-39 was really as old as Douglass claimed.':
                    ('absent', 'The author does not doubt the age of the beam.'),
                'quoting scientists who doubt that tree rings can be matched to calendar years.':
                    ('absent', 'No scientist is quoted, and none doubts the dating. The doubt in the last paragraph is about sunspots and weather.'),
                'pointing out that the dates Douglass published in 1929 were later corrected.':
                    ('absent', 'The passage reports his dates and does not say that anyone corrected them.')},
         sort_note='Needs the whole passage. It asks how the author argues, and an argument is built across paragraphs.',
         how={'pf': 'This asks how the author argues, not what happened. Your last two labels mark where the author steps back from the story.',
              'qf': 'Use the last paragraph, which you read for question 8, and paragraph 6, which you have just skimmed. Find where the author names the usual telling and what the author sets against it.',
              'pp': 'Find where the author names the usual telling of the story, then look back one paragraph for the facts that complicate it.'}),
]

BINS = [('place', 'Names the place', 'The stem names a paragraph. Go straight there and read all of it.'),
        ('scan', 'Gives you something to scan for', 'No paragraph is named, but the stem holds a name, a term or a number you can find quickly.'),
        ('whole', 'Needs the whole passage', 'Main idea, the passage as a whole, how the author argues. Leave these for last.')]

# ------------------------------------------------------------------ model labels for the passage map (Passage First)
LABELS = ['The problem: the ruins had an order but no dates',
          'Douglass: sunspots, weather, and why he turned to tree rings',
          'Crossdating: match ring patterns; join old wood to new',
          'Two records: one floating (585 years), one dated (back to 1260), a gap between',
          'The 1929 dig at Show Low: HH-39 matches both records',
          'No gap after all; dates for the ruins',
          'Looking back: the method lasted, the sunspot idea did not']

# ------------------------------------------------------------------ the three walks
RUN_ORDER = ['pf', 'qf', 'pp']
RUN_NAMES = {'pf': 'Passage First', 'qf': 'Questions First', 'pp': 'Paragraph by Paragraph'}


def q(n, **kw):
    d = {'t': 'q', 'n': n}
    d.update(kw)
    return d


RUNS = {
    'pf': {
        'name': 'Passage First',
        'short': 'Read it all and label each paragraph, then answer in order.',
        'steps': [
            {'t': 'intro', 'title': 'Strategy 1: Passage First',
             'html': '<p><strong>The order of work.</strong> Read the whole passage once, at a steady pace. After each paragraph, stop for a moment and label it in a few words. Then answer the questions in the order they are printed, using your labels to find the proof.</p>'
                     '<p><strong>Why label?</strong> You are not trying to remember every detail. You are making a map, so that when a question asks about the 1929 dig you know which paragraph to return to.</p>'
                     '<p style="margin-bottom:0;"><strong>Watch for:</strong> reading so carefully that little time is left for the questions. A label is a few words, not a summary.</p>'},
            {'t': 'map', 'title': 'Read and label',
             'html': '<p>Read the passage. After each paragraph, type a label of three to eight words, then compare it with a model label. Your label does not have to match the model. It has to tell you what the paragraph is for.</p>'},
            q(1), q(2), q(3), q(4), q(5), q(6), q(7), q(8), q(9),
            {'t': 'done'},
        ],
    },
    'qf': {
        'name': 'Questions First',
        'short': 'Sort the stems, answer the easiest to find first, and read only what each one needs.',
        'steps': [
            {'t': 'intro', 'title': 'Strategy 2: Questions First',
             'html': '<p><strong>The order of work.</strong> Do not read the passage yet. Read the nine stems, without their choices, and sort each one by how much of the passage it needs. Then work in that order: stems that name a place first, stems that give you something to scan for next, and whole-passage stems last.</p>'
                     '<p><strong>Why sort?</strong> A stem that names a paragraph can be answered after reading that paragraph. By the time you reach the whole-passage questions, you have read most of the passage in pieces.</p>'
                     '<p style="margin-bottom:0;"><strong>Watch for:</strong> answering from a single sentence. Read the whole paragraph a stem sends you to, and the sentence before it if the paragraph opens with a word like <em>however</em>.</p>'},
            {'t': 'sort', 'title': 'Sort the nine stems',
             'html': '<p>Read each stem and choose how much of the passage it needs. The passage stays covered until you finish.</p>'},
            {'t': 'note', 'title': 'Group 1: stems that name the place', 'veil': 'none',
             'html': '<p>Questions 4, 3 and 8 each name a paragraph. Take them in the order the paragraphs appear, so that you move down the passage once: paragraph 3, then 4, then the last one.</p><p style="margin-bottom:0;">For each one, read the whole paragraph the stem names. The paragraph is outlined in the passage.</p>'},
            q(4, focus=[3]), q(3, focus=[4]), q(8, focus=[7]),
            {'t': 'note', 'title': 'Group 2: stems that give you something to scan for', 'veil': 'none',
             'html': '<p>Questions 2, 5, 6 and 7 name no paragraph, but each holds something you can look for: the start of the <em>measuring</em>, the term <em>crossdating</em>, the name <em>Show Low</em>, the label <em>HH-39</em>.</p><p style="margin-bottom:0;">Let your eyes move down the passage until the word appears. Then stop and read that paragraph properly.</p>'},
            q(2), q(5), q(6), q(7),
            {'t': 'note', 'title': 'Group 3: stems that need the whole passage', 'veil': 'none', 'focus': [1, 6],
             'html': '<p>You have now read paragraphs 2, 3, 4, 5 and 7 closely. Two paragraphs are left: 1 and 6. They are outlined in the passage. Skim them now.</p><p style="margin-bottom:0;">Then answer questions 1 and 9 with the whole passage in mind.</p>'},
            q(1), q(9),
            {'t': 'done'},
        ],
    },
    'pp': {
        'name': 'Paragraph by Paragraph',
        'short': 'Glance at the stems, then read one paragraph at a time and answer what it can answer.',
        'steps': [
            {'t': 'intro', 'title': 'Strategy 3: Paragraph by Paragraph',
             'html': '<p><strong>The order of work.</strong> Glance at the stems first, so that you know what is being asked. Then read one paragraph, stop, and answer any question that paragraph can answer. Read the next paragraph and do the same. Whole-passage questions wait until the end.</p>'
                     '<p><strong>Why stop so often?</strong> Each answer is chosen while its paragraph is fresh, so there is less to hold in your head and less rereading.</p>'
                     '<p style="margin-bottom:0;"><strong>Watch for:</strong> losing the thread. The stops can make the passage feel like seven separate pieces, and main idea questions need it whole. A short pause after each paragraph to say what it added helps.</p>'},
            {'t': 'stems', 'title': 'Glance at the stems', 'upto': 0,
             'html': '<p>Take about half a minute. Read the nine stems below, not the choices. Notice which stems name a paragraph and which give you a name or a term to watch for as you read.</p>'},
            {'t': 'read', 'para': 1, 'upto': 1, 'title': 'Read paragraph 1',
             'html': '<p>Read paragraph 1, then stop.</p><p><strong>Can you answer anything yet?</strong> No stem points here, and that is common for an opening paragraph. It does set up the problem the passage will solve, so it will matter for question 1 at the end.</p><p style="margin-bottom:0;">Say to yourself what the paragraph added, then read on.</p>'},
            {'t': 'read', 'para': 2, 'upto': 2, 'title': 'Read paragraph 2',
             'html': '<p>Read paragraph 2, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> Yes: question 2 asks why Douglass first began measuring tree rings, and this paragraph ends with him measuring them.</p>'},
            q(2, upto=2, focus=[2]),
            {'t': 'read', 'para': 3, 'upto': 3, 'title': 'Read paragraph 3',
             'html': '<p>Read paragraph 3, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> Yes, two: question 4 names this paragraph, and question 5 asks about crossdating, which this paragraph explains.</p>'},
            q(4, upto=3, focus=[3]), q(5, upto=3, focus=[3]),
            {'t': 'read', 'para': 4, 'upto': 4, 'title': 'Read paragraph 4',
             'html': '<p>Read paragraph 4, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> Yes: question 3 asks about a word in this paragraph.</p>'},
            q(3, upto=4, focus=[4]),
            {'t': 'read', 'para': 5, 'upto': 5, 'title': 'Read paragraph 5',
             'html': '<p>Read paragraph 5, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> Yes, two: question 6 asks about Show Low and question 7 asks about HH-39. Both appear here.</p>'},
            q(6, upto=5, focus=[5]), q(7, upto=5, focus=[5]),
            {'t': 'read', 'para': 6, 'upto': 6, 'title': 'Read paragraph 6',
             'html': '<p>Read paragraph 6, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> No stem is answered by this paragraph alone. It does change the story: notice what the beam showed about the gap. That will matter for question 9.</p>'},
            {'t': 'read', 'para': 7, 'upto': 7, 'title': 'Read paragraph 7',
             'html': '<p>Read paragraph 7, then stop.</p><p style="margin-bottom:0;"><strong>Can you answer anything yet?</strong> Yes: question 8 names the last paragraph.</p>'},
            q(8, upto=7, focus=[7]),
            {'t': 'note', 'title': 'Now the whole-passage questions', 'upto': 7,
             'html': '<p>Two questions are left, and both need the whole passage: question 1 asks for the main idea, and question 9 asks how the author argues.</p><p style="margin-bottom:0;">Before you start, run through the seven paragraphs in your head: what did each one add?</p>'},
            q(1, upto=7), q(9, upto=7),
            {'t': 'done'},
        ],
    },
}

# ------------------------------------------------------------------ what covers the passage
COVER = {'pf': '', 'qf': 'Covered until the stems are sorted.', 'pp': 'Not read yet.'}
COVERED_AT_START = {'qf': ('intro', 'sort'), 'pp': ('intro',)}


def _join(nums):
    nums = [str(n) for n in nums]
    return nums[0] if len(nums) == 1 else ', '.join(nums[:-1]) + ' and ' + nums[-1]


def order_line(run):
    """The order of work a strategy leads to, in words."""
    qs = [s['n'] for s in RUNS[run]['steps'] if s['t'] == 'q']
    if run != 'qf':
        return 'questions ' + _join(qs) + '.'
    need = {q['n']: q['needs'] for q in QUESTIONS}
    parts = []
    for key, label in (('place', 'they name the place'), ('scan', 'they give you something to scan for'), ('whole', 'they need the whole passage')):
        group = [n for n in qs if need[n] == key]
        parts.append('%s %s (%s)' % ('questions' if len(group) > 1 else 'question', _join(group), label))
    return parts[0] + ', then ' + parts[1] + ', then ' + parts[2] + '.'


# ------------------------------------------------------------------ tabs
TABS = [('Learn', [('gameplan', 'Game Plan', 'core')]),
        ('Strategies', [('pf', '1. Passage First', 'techniques'), ('qf', '2. Questions First', 'techniques'), ('pp', '3. Paragraph by Paragraph', 'techniques')]),
        ('Decide', [('compare', 'Compare', 'practice')])]


def build_tabs():
    from ar_lib import sec, card, p, ty, tablink, walk_html, plain
    L = 'ABCD'
    A = ACT
    per_q = A['minutes'] / A['questions']
    assert 1.0 < per_q < 1.25 and A['sets'] * A['per_set'] == A['questions'] and A['minutes'] / A['sets'] == 10
    tabs = {}

    # ---------------- Game Plan
    g = sec(1, 'What ACT Reading Asks')
    facts = ''.join('<div class="gp-fact"><b>%s</b><span>%s</span></div>' % (a, ty(b)) for a, b in [
        (A['questions'], 'questions'), (A['minutes'], 'minutes'),
        (A['per_set'], "questions with each passage on ACT's practice test"), (4, 'answer choices for each question')])
    rows = ''.join('<tr><td><strong>%s</strong></td><td>%d to %d percent</td><td>%s</td></tr>' % (CATS[k], A[k][0], A[k][1], ty(d)) for k, d in [
        ('KID', 'Main ideas, details, inferences, and how events or ideas relate: order, comparison, cause and effect.'),
        ('CS', "What a word means in context, why the author includes a detail, how the text is organized, the author's point of view."),
        ('IKI', 'Claims and the evidence for them, facts and opinions, and connections between two texts.')])
    g += card(
        '<div class="gp-facts">%s</div>' % facts
        + p("The Reading section gives you %d questions in %d minutes. ACT's description of the test lists %d of the %d as scored. You cannot tell which ones those are, so give each question the same care."
            % (A['questions'], A['minutes'], A['scored'], A['questions']))
        + p("The questions come in sets. The practice test in ACT's free guide, <em>Preparing for the ACT</em>, has four sets of %d questions: three long passages and one pair of shorter passages. That works out to a little over a minute for each question with the reading included, or about 10 minutes for one passage and its %d questions."
            % (A['per_set'], A['per_set']))
        + p('ACT sorts Reading questions into three categories:')
        + '<div class="tbl-wrap"><table class="data-table gp-table"><thead><tr><th>Category</th><th>Share of scored questions</th><th>What it asks about</th></tr></thead><tbody>%s</tbody></table></div>' % rows
        + '<p class="gp-note">%s</p>' % ty("Test facts on this page were checked against ACT's website in %s. The paper test points to line numbers. This sheet points to paragraphs, because line breaks move when the screen changes size." % FACTS_CHECKED))
    g += card(p('<strong>About the passage on this sheet.</strong> The passage and its nine questions were written for this sheet. They are ACT-style: they follow the format and the question types of the test, and they are not taken from an official ACT.', 'margin:0;'), green=True)

    g += sec(2, 'The Habit Behind All Three Strategies: Prove It, Then Pick It')
    tiles = [('Read the stem', 'Say what it asks in your own words. Do not read the choices yet.'),
             ('Find the proof', 'Go to the passage and put your finger on the sentence or sentences that answer it.'),
             ('Say your answer', 'Answer in a few plain words, using only what the proof says.'),
             ('Match', 'Now read the choices. Keep the one that says what you said.'),
             ('Cross out for a reason', 'For each choice you reject, name what is off. Section 4 lists six things to check.')]
    colors = ['#5E6C39', '#DDA25E', '#8B5E3C']
    g += card(
        p('The correct answer to a Reading question is the one the passage supports. So the most useful habit is the same in whatever order you work: find the proof before you choose.')
        + '<div class="beast-row ar-steps">%s</div>' % ''.join(
            '<div class="beast-tile" style="border-color:%s;"><div class="beast-letter" style="background:%s;">%d</div><div class="beast-name">%s</div><div class="beast-desc">%s</div></div>'
            % (colors[i % 3], colors[i % 3], i + 1, ty(a), ty(b)) for i, (a, b) in enumerate(tiles))
        + p('On this sheet, steps 2 and 4 are built in. For each question you mark the proof in the passage, compare it with a model, and only then see the four choices. After you choose, you see why each choice works or does not.', 'margin:12px 0 0;font-size:14px;color:var(--text-medium);'),
        green=True)

    g += sec(3, 'Three Orders of Work')
    strat = [('pf', 'Read the whole passage once and label each paragraph in a few words. Then answer the questions in the order they are printed, using your labels to find the proof.',
              'readers who keep a steady pace and remember where things are.', 'reading so carefully that little time is left for the questions.'),
             ('qf', 'Sort the stems before you read. Answer the ones that name a place first, then the ones that give you something to scan for. Leave whole-passage questions for last.',
              'readers who run short of time, because the first answers come sooner.', 'answering from one sentence when the proof needs the sentences around it.'),
             ('pp', 'Glance at the stems. Then read one paragraph at a time, and answer what that paragraph can answer before you read on.',
              'readers who forget details by the time they reach the questions.', 'losing the thread of the whole passage, which main idea questions need.')]
    g += card(
        p("No rule sets the order in which you work a Reading passage. ACT's own tips are to read the entire passage carefully before you begin answering, and to refer back to it as you answer. That is close to the first order below. Some students find one of the other two a better fit, especially when time runs short. This sheet lets you try all three on the same passage and the same nine questions, so that the order is the only thing that changes.")
        + '<div class="strat-grid">%s</div>' % ''.join(
            '<div class="strat"><h3>%d. %s</h3><p>%s</p><p><span class="strat-k">Often suits</span>%s</p><p><span class="strat-k">Watch for</span>%s</p>'
            '<button type="button" class="btn btn-green" onclick="goTab(\'%s\')">Open %s &rarr;</button></div>'
            % (i + 1, RUNS[k]['name'], ty(a), ty(b), ty(c), k, RUNS[k]['name']) for i, (k, a, b, c) in enumerate(strat)))

    g += sec(4, 'When a Choice Does Not Work: Six Things to Check')
    g += card(
        p('These are common ways a choice goes off. Review them so that you can name what to check when a choice seems almost right. The explanations on this sheet use the same six labels.')
        + '<div class="fail-grid">%s</div>' % ''.join('<div class="fail"><b>%s</b>%s</div>' % (ty(a), ty(b)) for a, b in FAILS.values()))

    g += sec(5, 'How to Use This Sheet')
    g += card(
        '<ul style="margin:0 0 10px 20px;line-height:1.7;">'
        + ''.join('<li>%s</li>' % ty(x) for x in [
            'Each strategy tab walks you through the same passage and the same nine questions. The first strategy you try will usually take the longest.',
            'You can do all three in one sitting or come back later. Your work is saved in this browser.',
            'By your second and third run you will remember some answers. That is expected. Pay attention to what the new order changes: how much you read before your first answer, how often you go back, and how sure you feel about where the proof is.',
            'The <strong>Compare</strong> tab collects your time, your answers and your own rating for each strategy. Use it to choose one order to try on your next practice passage.'])
        + '</ul>'
        + p('As you practice, start by identifying the question type. Then decide how much of the passage it needs, and check that your answer addresses what the question asks.', 'margin:0;'))
    tabs['gameplan'] = g

    # ---------------- the three strategy tabs
    for k in RUN_ORDER:
        tabs[k] = walk_html(__import__(__name__), k)

    # ---------------- Compare
    c = sec(1, 'Your Three Runs')
    c += card(
        '<p id="cmpNote" style="font-size:14px;color:var(--text-medium);"></p>'
        '<div class="tbl-wrap cmp-wrap"><table class="data-table cmp-table"><thead><tr><th>Strategy</th><th>Time</th><th>Correct on the first pick</th><th>Proof found</th><th>Your rating, 1 to 5</th></tr></thead><tbody id="cmpBody"></tbody></table></div>'
        + '<p class="rate-ends" style="margin:6px 0 0;">%s</p>' % ty('Rating: 1 = not for me. 5 = I would use it on test day. You can change a rating here at any time.')
        + '<div class="idea-box" style="margin-bottom:0;">%s</div>' % ty(
            '<strong>Read the table with care.</strong> The clock includes marking the proof and reading the explanations, so the times here are longer than test pace. Your second and third runs also cover a passage you have already read, so they will usually be quicker than your first. For a fair reading, compare how each order felt: how soon you reached your first answer, how often you had to go back, and how sure you were about where the proof was.'))

    c += sec(2, 'Choosing an Order')
    opts = [(k, '<b>%s.</b> %s' % (RUNS[k]['name'], ty(RUNS[k]['short']))) for k in RUN_ORDER] + [('unsure', '<b>I am not sure yet.</b> I will try two of them again on a new passage.')]
    c += card(
        p('No single order is best for every reader. These patterns can help you decide:')
        + '<ul style="margin:0 0 12px 20px;line-height:1.7;">' + ''.join('<li>%s</li>' % ty(x) for x in [
            'If you found the proof on most questions with <strong>Passage First</strong> and did not feel rushed, reading first is working for you. Practice making your labels shorter.',
            'If you often run out of time on practice sections, <strong>Questions First</strong> may help, because the first answers come sooner. Check that you still read the whole paragraph a stem sends you to.',
            'If you tend to forget details by the time you reach the questions, <strong>Paragraph by Paragraph</strong> keeps each question next to its text. Leave a moment at the end to think about the passage as a whole.']) + '</ul>'
        + p('<strong>The order I will try on my next practice passage:</strong>', 'margin-bottom:4px;')
        + '<div class="pick-list">%s</div>' % ''.join(
            '<label class="pick-opt"><input type="radio" name="arNext" value="%s" onchange="arPickNext(this.value)"><span>%s</span></label>' % (k, t) for k, t in opts),
        green=True)

    c += sec(3, 'Your Key Takeaway')
    c += card(
        p('Write one sentence you can use the next time you start a Reading passage. Make it an if-then.')
        + p('<em>Example: If a stem names a paragraph, then I will reread that whole paragraph before I look at the choices.</em>', 'font-size:14px;color:var(--text-medium);')
        + '<textarea class="take-write" id="arTake" maxlength="600" aria-label="Your key takeaway" placeholder="If ..., then I will ..." oninput="arTakeInput(this)"></textarea>')

    c += sec(4, 'Answer Key and Model Proof')
    key = ''
    for q in QUESTIONS:
        ans = q['choices'].index(q['key'])
        quotes = ''.join('<blockquote><span class="pmark">Paragraph %s</span>%s</blockquote>' % (s.split('.')[0], ty(PARAS[int(s.split('.')[0]) - 1][int(s.split('.')[1]) - 1])) for s in q['model'])
        others = ''.join('<li><strong>%s.</strong> <em>%s.</em> %s</li>' % (L[i], ty(FAILS[q['wrong'][ch][0]][0]), ty(q['wrong'][ch][1])) for i, ch in enumerate(q['choices']) if i != ans)
        key += ('<div class="key-q" id="key-%d"><p><span class="skill-tag">%s</span><span class="skill-tag alt">%s</span></p><p><strong>%d.</strong> %s</p>'
                '<p><strong>Answer: <span class="key-letter">%s</span>.</strong> <span class="key-text">%s</span></p><p><strong>Model proof:</strong></p>%s<p>%s</p><ul>%s</ul></div>'
                % (q['n'], CATS[q['cat']], ty(q['type']), q['n'], ty(q['stem']), L[ans], ty(q['key']), quotes, ty(q['right']), others))
    c += card(
        p('For review after you finish, or for a tutor. Each answer is shown with the sentences that prove it and the reason each other choice does not work.')
        + '<button class="example-toggle" onclick="toggleExample(this)"><span class="arrow">&#9654;</span> Show the answer key</button><div class="example-body">%s</div>' % key)

    c += sec(5, 'Where to Practice Next')
    c += card(
        '<div class="next-links">'
        + p('<strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. This sheet builds the strategy; an official practice test is where you meet the real questions. Try the order you chose on one full passage, and give yourself about 10 minutes for the passage and its questions. <a href="%s" target="_blank" rel="noopener">Open ACT test prep &#8594;</a>' % ACT_PREP)
        + p('Question 3 on this sheet asks what a word most nearly means. <a href="%stest-prep/sat/SAT-Words-in-Context-Strategy.html" target="_blank" rel="noopener">SAT Words in Context: Strategy &#8594;</a> teaches a five-step method for that question type, and the same steps can be used on ACT questions that ask about a word.' % SITE)
        + p('Your answers are saved in this browser, but they are not sent to your tutor automatically.', 'margin-bottom:0;')
        + '</div><div id="cmpShare"></div>')
    tabs['compare'] = c
    return tabs
