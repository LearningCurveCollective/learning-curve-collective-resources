"""Content for SAT Reading 2: Three Strategies, Mixed Review.

Source of truth for every word a student reads. Fix content here and rebuild;
do not hand-edit the generated HTML.

Text format
-----------
`text` and `prompt` are lists of chunks. A chunk is the unit a student taps when
marking proof. The item BLANK stands for a blank that sits between two chunks and
cannot be tapped; a blank inside a chunk is written as ______ in the chunk itself.
<u>..</u> and <em>..</em> are the only tags allowed in chunks and options.

`proof` is the model highlight. `need` is the least a student must tap for the
proof to count as found. `ok` lists extra chunks that may be tapped without
spoiling a match. All three index into the list named by `tap`.
"""

BLANK = '@BLANK'

TITLE = 'SAT Reading 2: Three Strategies, Mixed Review'
FILE_NAME = 'SAT-Reading-2-Three-Strategies-Mixed-Review.html'
STORAGE_KEY = 'lcc-sat-reading-2-three-strategies:v1'

STEM_WORD = 'Which choice completes the text with the most logical and precise word or phrase?'
STEM_SEC = 'Which choice completes the text so that it conforms to the conventions of Standard English?'

# The six question types a student names on the Question First tab.
QTYPES = [
    ('word', 'Word meaning'),
    ('mainpurpose', 'Main idea or purpose'),
    ('evidinf', 'Evidence or inference'),
    ('punct', 'Punctuation'),
    ('trans', 'Transition'),
    ('notes', 'Student notes'),
]

STRATEGIES = [
    dict(key='A', tab='a', name='Text First', short='Text first',
         line='Read the text. Sum it up in a few words. Then read the question and find the proof.',
         steps=['Read the text', 'Read the question and mark the proof', 'Choose']),
    dict(key='B', tab='b', name='Question First', short='Question first',
         line='Read the question. Name the type and your job. Then read the text for that job.',
         steps=['Read the question and name the type', 'Read the text and mark the proof', 'Choose']),
    dict(key='C', tab='c', name='Check Each Choice', short='Check each choice',
         line='Read the question and the text. Test each choice against the text, and cross out what the text does not support.',
         steps=['Cross out three choices', 'Mark the proof']),
]

SHEETS = {
    'wic': ('SAT Words in Context: Strategy', 'SAT-Words-in-Context-Strategy.html'),
    'g1': ('SAT Grammar 1: Transitions', 'SAT-Grammar-1-Transitions.html'),
    'g2': ('SAT Grammar 2: Sentence Boundaries', 'SAT-Grammar-2-Sentence-Boundaries.html'),
    'g3': ('SAT Grammar 3: Commas 1', 'SAT-Grammar-3-Commas-1-Extra-Information.html'),
    'g4': ('SAT Grammar 4: Commas 2', 'SAT-Grammar-4-Commas-2-Essential-or-Extra.html'),
    'g5': ('SAT Grammar 5: Commas 3', 'SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html'),
    'r1': ('SAT Reading 1: Student Notes', 'SAT-Reading-1-Student-Notes.html'),
}

# How each strategy tends to fit each kind of question. Shown after a question is finished.
ROUTE_NOTES = {
    'wic': dict(
        A='Text first suits this type. The question is worded the same way on most Words in Context questions, so the text is where the information is. Reading it first lets you find the clue and say your own word.',
        B='The question told you the type in a few seconds. After that, the work was the same as on the Text First tab: find the clue, say your own word, then match.',
        C='Trying each word in the text can work, but each choice can start to sound possible. If you use this route, test each word against the clue, not against how it sounds.'),
    'purpose': dict(
        A='Reading the whole text first helps here. It is hard to say what one sentence does until you know what the sentences around it say.',
        B='The question pointed you at one sentence, so you could read the text with a job: notice what comes before the underlined sentence and what comes after it.',
        C='Each choice names a job: signals, describes, gives an example, argues. Checking that first word against the text removes choices quickly.'),
    'main': dict(
        A='Text first suits a main idea question. If your own summary was close, the choice that matches it is usually easy to spot.',
        B='Knowing the job early lets you read for the big picture and spend less attention on small details.',
        C='Choices that miss the main idea are often true details, or statements that go further than the text. Checking each one works, but it can take longer than matching your own summary.'),
    'evidence': dict(
        A='Reading first works, but notice that the text alone cannot answer this question. The choices are new information, so each one has to be tested.',
        B='The question told you to find one thing in the text: the hypothesis. Once you have it, you know what a supporting finding has to show.',
        C='This route suits evidence questions. Each choice is a possible finding, and your job is to test it against the claim.'),
    'inference': dict(
        A='Text first suits an inference question, because the answer comes from combining facts. A summary in your own words often lands close to the correct choice.',
        B='The question told you the blank is a conclusion, so you could read for the facts that lead to it.',
        C='Checking each choice against the text is a useful safety check on inference questions. A choice that does not work usually adds something the text does not say.'),
    'punct': dict(
        A='Reading the whole text first was not needed here. The answer depends on the sentence with the blank, and a summary of the topic does not help you choose a mark.',
        B='Question first suits punctuation questions. The question names the type, a glance at the choices shows what changes, and you can go straight to the sentence with the blank.',
        C='Checking each choice works well when you can name the rule each one breaks. Going by how a choice sounds is less reliable.'),
    'trans': dict(
        A='Reading from the first word helps on transition questions, because the sentence before the blank matters as much as the sentence with it.',
        B='The question told you to look for a relationship, so you could go straight to the two sentences around the blank. That is the Look step of LINK.',
        C='Sorting the choices by family (Same, So, Switch) is the Knock out step of LINK. It works best after you have named the relationship yourself.'),
    'notes': dict(
        A='Text first costs the most time on this type. All four choices are true to the notes, so reading each note first does not help you choose.',
        B='Question first is the route Reading 1 teaches for this type. The goal is in the question, and each choice either does that job or does not.',
        C='Checking each choice against the goal is the Rate step of SCORE. Notice that you checked the choices against the question, not against the notes.'),
}

# Check Each Choice tab: what to test the choices against, by kind of question,
# and the message shown when a student tries to cross out the answer ({L} is the letter).
CROSS = {
    'default': ('Test each choice against the text. Tap a choice to cross it out when the text does not support it.',
                'The text supports choice {L}, so it stays. Check the text again, then cross out a different choice.'),
    'wic': ('Try each choice in the text and test it against the clue. Tap a choice to cross it out when it does not match the clue.',
            'Choice {L} matches the clue, so it stays. Check the clue again, then cross out a different choice.'),
    'punct': ('Try each choice in the blank. Tap a choice to cross it out when you can name the rule it breaks.',
              'Choice {L} follows the rules, so it stays. Check the sentence again, then cross out a different choice.'),
    'trans': ('Test each choice against the two sentences around the blank. Tap a choice to cross it out when it names a relationship the sentences do not have.',
              'Choice {L} names the relationship between the two sentences, so it stays. Cross out a different choice.'),
    'notes': ('Test each choice against the goal in the question. Tap a choice to cross it out when it does not do the whole job.',
              'Choice {L} does what the question asks, so it stays. Check the goal again, then cross out a different choice.'),
}

QUESTIONS = [
    dict(
        n=1, kind='wic', label='Words in Context', domain='Craft and Structure',
        text=[
            'When scientists reported in 2016 that they had found a bacterium able to digest a common plastic, some news reports presented the discovery as a possible answer to the problem of plastic waste.',
            'Researchers were more cautious.',
            'The bacterium breaks down only one kind of plastic, and in the laboratory it needed about six weeks to consume a small piece of thin film.',
            "For now, its effect on the world's plastic waste is ______.",
        ],
        prompt=[STEM_WORD],
        options=['conspicuous', 'negligible', 'lucrative', 'inevitable'], answer=1,
        tap='text', tap_prompt='Tap the clue: the part of the text that tells you what the blank must mean.',
        proof=[2], need=[2], ok=[1],
        proof_note='The clue is the sentence before the blank: only one kind of plastic, and about six weeks for a small piece. Your own word might be <em>tiny</em> or <em>small</em>.',
        why=[
            'Conspicuous means easy to notice. A slow bacterium that handles one kind of plastic has an effect that is hard to notice, so this word points the opposite way.',
            'Negligible means too small to matter. That matches the clue: one kind of plastic, and about six weeks for a small piece.',
            'Lucrative means profitable. The text does not mention money.',
            'Inevitable means certain to happen. The clue is about how small the effect is, not about whether it will happen.',
        ],
        knock=['', '', '', ''],
        gist='A plastic-eating bacterium made the news, but it is slow and handles only one plastic.',
        qtype='word', stem_key='most logical and precise word or phrase',
        job='Find the clue near the blank, and say your own word before you look at the choices.',
        method='Find the clue, say your own word, then match.', sheet='wic',
        choices_with_stem=False,
    ),
    dict(
        n=2, kind='wic', label='Words in Context', domain='Craft and Structure',
        text=[
            "Mirela had expected the violin maker's workshop to be grand.",
            'Instead, she found a back room with bare walls and a single window.',
            'Still, every tool hung in its place, and the half-finished violin on the bench made her hold her breath.',
            '"It is a <u>modest</u> room," the old man said, following her eyes, "but the work asks for nothing more."',
        ],
        prompt=['As used in the text, what does the word "modest" most nearly mean?'],
        options=['Bashful', 'Moderate', 'Simple', 'Proper'], answer=2,
        tap='text', tap_prompt='Tap the part of the text that shows what kind of room it is.',
        proof=[1], need=[1], ok=[0, 3],
        proof_note='The room has bare walls and a single window. That description, not the first meaning in a dictionary, tells you what <em>modest</em> means here. Your own word might be <em>plain</em>.',
        why=[
            'Bashful describes a shy person. In the text, modest describes a room.',
            'Moderate means not extreme, as in a moderate amount. The text describes what the room looks like: bare walls and a single window.',
            'The room has bare walls and a single window, and it is not the grand workshop Mirela expected. Modest here means simple.',
            'Proper means suitable or respectable. Nothing in the text is about what is respectable, and proper would not set up the <em>but</em> that follows.',
        ],
        knock=['', '', '', ''],
        gist='Mirela expects a grand workshop and finds a bare room where careful work is done.',
        qtype='word', stem_key='most nearly mean',
        job='Go to the sentence with <em>modest</em>. Then look for the words that describe the room, and say your own word before you look at the choices.',
        method='Find the clue, say your own word, then match.', sheet='wic',
        choices_with_stem=False,
    ),
    dict(
        n=3, kind='purpose', label='Text Structure and Purpose', domain='Craft and Structure',
        text=[
            'Sea otters are often called guardians of kelp forests, and the reasoning is simple: otters eat sea urchins, and urchins can graze a kelp forest down to bare rock.',
            '<u>The full picture is less tidy.</u>',
            "In California's Monterey Bay, ecologist Joshua Smith and his colleagues found that otters ate the healthy urchins living in the remaining patches of kelp but ignored the starving urchins that covered the bare zones.",
            'The otters protected the kelp that was left, yet the bare zones persisted.',
        ],
        prompt=['Which choice best describes the function of the underlined sentence in the text as a whole?'],
        options=[
            'It signals that the simple account in the first sentence will be complicated by what follows.',
            'It describes the method that Smith and his colleagues used in Monterey Bay.',
            'It gives an example that supports the reasoning in the first sentence.',
            'It argues that sea otters have no effect on kelp forests.',
        ], answer=0,
        tap='text', tap_prompt='Tap the parts of the text you need to read to see what the underlined sentence is doing.',
        proof=[0, 2], need=[0, 2], ok=[1],
        proof_note='Before it: a simple account (otters eat urchins, so kelp is protected). After it: a finding that does not fit that account neatly. The underlined sentence is the turn between the two.',
        why=[
            'The first sentence gives a simple account: otters eat urchins, so kelp is protected. The sentences after the underlined one report a finding that does not fit it neatly. The underlined sentence marks that turn.',
            'The underlined sentence says nothing about how the team worked, and the text does not describe a method.',
            'An example would support the simple account. What follows the underlined sentence complicates that account.',
            'This goes further than the text. The last sentence says the otters protected the kelp that was left.',
        ],
        knock=['', 'describes the method', 'gives an example that supports', 'have no effect'],
        gist='Otters are said to save kelp by eating urchins, but a study shows it is not that simple.',
        qtype='mainpurpose', stem_key='function of the underlined sentence',
        job='Read the sentence before the underlined one and the sentence after it. Ask what changes between them.',
        method='Read the sentences on each side, then name what the sentence does.', sheet=None,
        choices_with_stem=False,
    ),
    dict(
        n=4, kind='main', label='Central Ideas and Details', domain='Information and Ideas',
        text=[
            "In 1854, cholera killed hundreds of people in London's Soho district within days.",
            'Most scientists of the time believed that the disease spread through foul air, but the physician John Snow suspected the water.',
            'He recorded the address of each death and found that the deaths clustered around a single public pump on Broad Street.',
            "When Snow showed his evidence to local officials, they removed the pump's handle.",
            'The map he later drew of those deaths did more than explain one outbreak: it showed that plotting illness by location can point to its source, an approach that helped found the field of epidemiology.',
        ],
        prompt=['Which choice best states the main idea of the text?'],
        options=[
            'Officials in Soho removed the handle of the Broad Street pump after Snow showed them his evidence.',
            'Scientists in 1854 correctly identified foul air as the cause of the cholera outbreak in Soho.',
            "Snow's map immediately persuaded scientists everywhere that cholera spreads through water.",
            'By tracking where cholera deaths occurred, Snow traced an outbreak to a water pump and demonstrated a method that shaped the study of disease.',
        ], answer=3,
        tap='text', tap_prompt='Tap the sentence that best sums up the point of the whole text.',
        proof=[4], need=[4], ok=[2],
        proof_note='The last sentence steps back from the story and says why it matters: the deaths pointed to a source, and the map showed a method. A main idea has to cover both the story and its point.',
        why=[
            'This is true, but it is one step in the story. A main idea has to cover the whole text, including the last sentence.',
            'The text says the opposite. Snow suspected the water, and the deaths clustered around a pump.',
            'The text does not say how scientists reacted. The words <em>immediately</em> and <em>everywhere</em> go further than anything in it.',
            'This covers the story (the deaths led Snow to a pump) and its point (the method helped found epidemiology).',
        ],
        knock=['', 'correctly identified foul air', 'immediately persuaded scientists everywhere', ''],
        gist='Snow tracked cholera deaths to one pump, and his map showed a new way to trace disease.',
        qtype='mainpurpose', stem_key='main idea',
        job='Read for the big picture. Ask what the whole text adds up to.',
        method='Sum up the whole text in your own words, then match.', sheet=None,
        choices_with_stem=False,
    ),
    dict(
        n=5, kind='evidence', label='Command of Evidence', domain='Information and Ideas',
        text=[
            'Bumblebees feed their young on pollen, which can be scarce in early spring.',
            'Researchers at ETH Zurich noticed bumblebees cutting small holes in the leaves of plants that were not yet in bloom, and they found that the damaged plants flowered weeks earlier than undamaged ones.',
            'The team hypothesized that the bees damage leaves in response to a shortage of pollen.',
        ],
        prompt=["Which finding, if true, would most directly support the team's hypothesis?"],
        options=[
            'Bees from colonies deprived of pollen damaged leaves far more often than bees from colonies given plenty of pollen did.',
            'Plants whose leaves the researchers cut with metal tools flowered only slightly earlier than undamaged plants did.',
            'Bumblebees from several different species were observed cutting holes in leaves.',
            'The bees did not carry the pieces of leaf back to their nests.',
        ], answer=0,
        tap='text', tap_prompt='Tap the claim that the finding has to support.',
        proof=[2], need=[2], ok=[],
        proof_note='The hypothesis links two things: leaf damage and a shortage of pollen. A finding that supports it has to show more damage when pollen is short.',
        why=[
            'The hypothesis says that a shortage of pollen leads bees to damage leaves. This finding compares bees that are short of pollen with bees that have plenty, and it shows more damage when pollen is short.',
            'This is about what the damage does to the plant. The hypothesis is about why the bees do it.',
            'This shows that the behavior is widespread. It does not show what causes it.',
            'This rules out one use for the leaf pieces. It does not connect the damage to a shortage of pollen.',
        ],
        knock=['', 'flowered only slightly earlier', 'several different species', 'back to their nests'],
        gist='Bees cut holes in leaves, the plants flower sooner, and the team thinks a pollen shortage is the reason.',
        qtype='evidinf', stem_key="most directly support the team's hypothesis",
        job='Find the hypothesis in the text. A supporting finding has to show what the hypothesis predicts.',
        method='Find the claim, then ask what result it predicts.', sheet=None,
        choices_with_stem=False,
    ),
    dict(
        n=6, kind='inference', label='Inferences', domain='Information and Ideas',
        text=[
            "At L'Anse aux Meadows, a site in Newfoundland, Canada, archaeologists found three pieces of wood that had been cut with metal blades.",
            'Metal was not produced by the Indigenous people who lived in the region at the time.',
            'The wood also held a clue to its age.',
            'A solar storm left a chemical trace in the rings that trees formed in 993, and by counting outward from that ring to the bark, researchers determined that all three trees were cut in 1021.',
            'Taken together, these findings suggest that ______',
        ],
        prompt=['Which choice most logically completes the text?'],
        options=[
            'the Indigenous people of the region learned to make metal blades soon after 993.',
            'solar storms were more frequent a thousand years ago than they are today.',
            'people who had brought metal tools from elsewhere were active at the site in 1021.',
            "the site at L'Anse aux Meadows was occupied without interruption from 993 to 1021.",
        ], answer=2,
        tap='text', tap_prompt='Tap the facts you have to combine to complete the text.',
        proof=[0, 1, 3], need=[1, 3], ok=[2],
        proof_note='Combine three facts. The wood was cut with metal blades. The people of the region did not produce metal. The trees were cut in 1021. So people with metal tools from somewhere else were there in 1021.',
        why=[
            'The text says that metal was not produced by the Indigenous people of the region at the time. Nothing suggests that this changed.',
            'The text mentions one solar storm. It gives no information about how often storms happened.',
            'The wood was cut with metal blades, the people of the region did not produce metal, and the trees were cut in 1021. Together these facts point to people with metal tools from somewhere else at the site in that year.',
            '993 is the year of the ring that holds the trace of the storm, not a date for the site. The only date the wood gives for the site is 1021.',
        ],
        knock=['learned to make metal blades', 'more frequent', '', 'without interruption from 993'],
        gist='Wood cut with metal tools was dated to 1021 by a solar storm trace in its rings.',
        qtype='evidinf', stem_key='most logically completes',
        job='Collect the facts that lead up to the blank. The answer has to follow from them and add nothing new.',
        method='Combine the facts. The answer adds nothing new.', sheet=None,
        choices_with_stem=False,
    ),
    dict(
        n=7, kind='punct', label='Sentence Boundaries', domain='Standard English Conventions',
        text=[
            'Oceanographer Sylvia Earle has spent more than 7,000 hours',
            BLANK,
            '1970, she led an all-female team of scientists that lived for two weeks in an underwater laboratory near the U.S. Virgin Islands.',
            'Twenty years later, she became the first woman to serve as chief scientist of the National Oceanic and Atmospheric Administration.',
        ],
        prompt=[STEM_SEC],
        options=['underwater in', 'underwater, in', 'underwater. In', 'underwater in,'], answer=2,
        tap='text', tap_prompt='Tap the two parts you have to judge: sentence or fragment?',
        proof=[0, 2], need=[0, 2], ok=[],
        proof_note='Left side, with <em>underwater</em> added: <em>Oceanographer Sylvia Earle has spent more than 7,000 hours underwater.</em> That is a complete sentence. Right side: <em>In 1970, she led an all-female team of scientists.</em> That is also a complete sentence. Two sentences need a stop between them.',
        why=[
            'With no mark after <em>underwater</em>, two complete sentences run together.',
            'A comma is a pause, not a stop. A comma alone cannot hold two complete sentences apart.',
            'A complete sentence stands on each side of the blank, and a period is a stop.',
            'This still puts no mark between the two sentences, and the comma after <em>in</em> has no job.',
        ],
        knock=['', '', '', ''],
        gist='Sylvia Earle has spent thousands of hours underwater and has set several firsts.',
        qtype='punct', stem_key='conventions of Standard English',
        job='Glance at the choices to see what changes. Here it is the mark after <em>underwater</em>. Then judge the words on each side of the blank: sentence or fragment?',
        method='Judge each side of the blank, then choose a stop or a pause.', sheet='g2',
        choices_with_stem=True,
    ),
    dict(
        n=8, kind='punct', label='Commas: Extra Information', domain='Standard English Conventions',
        text=[
            'The quipu,',
            'a set of knotted ______',
            'served as a record-keeping tool in the Inca Empire.',
            'Trained officials tied knots whose type and position on each cord stood for numbers, a system that let them record information such as the population of a province.',
        ],
        prompt=[STEM_SEC],
        options=['cords', 'cords,', 'cords;', 'cords:'], answer=1,
        tap='text', tap_prompt='Tap the piece you could lift out and still have a complete sentence.',
        proof=[1], need=[1], ok=[],
        proof_note='Lift out <em>a set of knotted cords</em>. What is left is <em>The quipu served as a record-keeping tool in the Inca Empire</em>, a complete sentence. So the piece is extra information in the middle of a sentence, and it takes a mark on each side. It opens with a comma, so it closes with a comma.',
        why=[
            'This marks only the opening end. In the middle of a sentence, an extra piece takes a mark on each side.',
            'The piece <em>a set of knotted cords</em> lifts out, and it opens with a comma. The same mark closes it.',
            'A semicolon is a stop, so it needs a complete sentence on each side. <em>The quipu, a set of knotted cords</em> is not a complete sentence.',
            'A colon needs a complete sentence before it, and it does not match the comma that opens the piece.',
        ],
        knock=['', '', '', ''],
        gist='The Inca kept number records with knotted cords called quipu.',
        qtype='punct', stem_key='conventions of Standard English',
        job='Glance at the choices to see what changes. Here it is the mark after <em>cords</em>. Read the whole sentence and look for a piece that lifts out.',
        method='The lift-out test: extra information takes a mark on each side.', sheet='g3',
        choices_with_stem=True,
    ),
    dict(
        n=9, kind='punct', label='Commas: Essential or Extra', domain='Standard English Conventions',
        text=[
            'Biologist Rachel Carson is best known for <em>Silent Spring</em> (1962), which warned about the dangers of pesticides.',
            "Carson's first",
            BLANK,
            'follows the lives of sea and shore animals along the Atlantic coast.',
            'Published in 1941, it showed that she could explain science in clear, poetic language.',
        ],
        prompt=[STEM_SEC],
        options=[
            'book <em>Under the Sea-Wind</em>',
            'book <em>Under the Sea-Wind</em>,',
            'book, <em>Under the Sea-Wind</em>',
            'book, <em>Under the Sea-Wind</em>,',
        ], answer=3,
        tap='text', tap_prompt='Tap the words that tell you whether the title is extra or needed.',
        proof=[1], need=[1], ok=[],
        proof_note='A writer has only one first book. Lift the title out and you can still tell which book the sentence means, so the title is extra information: a comma on each side. Compare the first sentence, where <em>Biologist</em> does not tell you which biologist. The name is needed there, so it takes no commas.',
        why=[
            'No commas would mean the title is needed to tell which book. The word <em>first</em> already tells you.',
            'A title in the middle of a sentence takes two commas or none. This choice has one.',
            'A title in the middle of a sentence takes two commas or none. This choice has one.',
            'Carson has only one first book, so the title is extra information. It takes a comma on each side.',
        ],
        knock=['', '', '', ''],
        gist='Before Silent Spring, Carson wrote a first book about sea life.',
        qtype='punct', stem_key='conventions of Standard English',
        job='Glance at the choices to see what changes. Here it is the commas around a title. Ask which one: can you tell which book the sentence means without the title?',
        method='Ask which one: two commas if the name or title is extra, none if it is needed.', sheet='g4',
        choices_with_stem=True,
    ),
    dict(
        n=10, kind='punct', label='Commas: Every Comma Needs a Job', domain='Standard English Conventions',
        text=[
            'The murals that Diego Rivera painted at the Detroit Institute of Arts in 1932 and',
            BLANK,
            'blast furnaces, steel mills, and the workers who ran them.',
            "Before he began painting, Rivera toured Ford's River Rouge plant and made sketches of what he saw.",
        ],
        prompt=[STEM_SEC],
        options=['1933 depict', '1933, depict', '1933 depict,', '1933, depict,'], answer=0,
        tap='text', tap_prompt='Tap the subject: the words that say what does the depicting.',
        proof=[0], need=[0], ok=[],
        proof_note='The words from <em>The murals</em> to <em>1933</em> are the subject, and <em>depict</em> is the verb. A subject takes no comma before its verb, however long the subject is. No comma goes between <em>depict</em> and what the murals depict, either.',
        why=[
            'No comma here would have a job. The long subject runs straight into its verb, <em>depict</em>, and the verb runs straight into what the murals depict.',
            'This comma separates the subject from its verb. A pause after a long subject is not a job.',
            'This comma separates the verb from what completes it. A list takes no comma before its first item.',
            'Two commas would mark <em>depict</em> as extra information. Lift it out and no sentence is left.',
        ],
        knock=['', '', '', ''],
        gist="Rivera's Detroit murals show industry and its workers.",
        qtype='punct', stem_key='conventions of Standard English',
        job='Glance at the choices to see what changes. Here it is the commas around <em>depict</em>. Name the job each comma would do.',
        method='Name the job. A comma with no job comes out.', sheet='g5',
        choices_with_stem=True,
    ),
    dict(
        n=11, kind='trans', label='Transitions', domain='Expression of Ideas',
        text=[
            "The Eiffel Tower was built for the 1889 World's Fair in Paris under a permit that ran for only twenty years, and it was supposed to be taken down when the permit ended.",
            '______ the tower still stands.',
            'By the time the permit ended, it had proved so useful as a radio antenna that the city of Paris chose to keep it.',
        ],
        prompt=['Which choice completes the text with the most logical transition?'],
        options=['For example,', 'Therefore,', 'Similarly,', 'However,'], answer=3,
        tap='text', tap_prompt='Tap the two sentences the transition has to connect.',
        proof=[0, 1], need=[0, 1], ok=[],
        proof_note='Before the blank: the tower was supposed to be taken down. With the blank: the tower still stands. The second sentence pushes against the first. That is a Switch.',
        why=[
            'For example is a Same word. The second sentence is not an example of the first.',
            'Therefore is a So word. The tower does not still stand because it was supposed to be taken down.',
            'Similarly is a Same word. The two sentences push against each other.',
            'However is a Switch word. The tower was supposed to be taken down, yet it still stands.',
        ],
        knock=['', '', '', ''],
        gist='The Eiffel Tower was meant to come down, but it was kept as a radio antenna.',
        qtype='trans', stem_key='most logical transition',
        job='Read the sentence before the blank and the sentence with it. Decide Same, So or Switch before you look at the choices.',
        method='LINK: Look both ways, Identify, Name it, Knock out.', sheet='g1',
        choices_with_stem=False,
    ),
    dict(
        n=12, kind='notes', label='Student Notes', domain='Expression of Ideas',
        intro='While researching a topic, a student has taken the following notes:',
        text=[
            'Voyager 1 and Voyager 2 are NASA space probes that were launched in 1977.',
            'Both probes flew past Jupiter and Saturn.',
            'Voyager 2 went on to fly past Uranus in 1986 and Neptune in 1989.',
            'Voyager 2 is the only spacecraft to have visited Uranus and Neptune.',
            'Voyager 1 entered interstellar space in 2012, and Voyager 2 did so in 2018.',
        ],
        prompt=[
            'The student wants to',
            'emphasize a difference between the two probes',
            'to an audience unfamiliar with the Voyager mission.',
            'Which choice most effectively uses relevant information from the notes to accomplish this goal?',
        ],
        options=[
            'Unlike Voyager 1, Voyager 2 flew past Uranus and Neptune.',
            'Voyager 1 and Voyager 2, NASA space probes launched in 1977, both flew past Jupiter and Saturn, but only Voyager 2 went on to fly past Uranus and Neptune.',
            'Voyager 1 and Voyager 2 are NASA space probes that were launched in 1977 and flew past Jupiter and Saturn.',
            'Voyager 2 flew past Uranus in 1986 and Neptune in 1989.',
        ], answer=1,
        tap='prompt', tap_prompt='Tap the parts of the question that say what the answer must do.',
        proof=[1, 2], need=[1, 2], ok=[],
        proof_note='There are two requirements. The answer has to emphasize a difference between the two probes, and it has to suit an audience unfamiliar with the mission, which means it gives background on what the Voyager probes are.',
        why=[
            'Difference: yes. Background: no. A reader who has not heard of the Voyager probes is not told what they are.',
            'Difference: yes (<em>but only Voyager 2</em>). Background: yes (<em>NASA space probes launched in 1977</em>). It is the only choice that does both jobs.',
            'Background: yes. Difference: no. It says only what the two probes have in common.',
            'Difference: no. Background: no. It reports facts about one probe.',
        ],
        knock=['', '', '', ''],
        gist='Notes on the two Voyager probes: what they share and how they differ.',
        qtype='notes', stem_key='The student wants to',
        job='Find what the answer must do. The goal is in the question, so start there and leave the notes for later.',
        method='SCORE: skip the notes, circle the requirements, rate each choice, eliminate.', sheet='r1',
        choices_with_stem=False,
    ),
]

# Sample used on the Game Plan tab to show the tap-the-proof move. It is not one of the 12.
DEMO = dict(
    text=[
        "The town's first library opened in 1902 in a single rented room.",
        'It held about 400 books, most of them donated.',
        'By 1910 it had moved twice, each time to a larger building, because so many residents had joined.',
    ],
    prompt='According to the text, why did the library move?',
    proof=[2],
    note='The last sentence gives the reason in its final words: so many residents had joined. The other two sentences are true, but they do not answer this question.',
)
