"""SAT Reading 6: Quantitative Evidence. Content only.

The fourth sheet of the reading-skills series. It covers the questions College Board groups under Command of
Evidence: Quantitative. The text comes with a table or a graph, and the question asks which choice uses the data to
complete the text or to support a conclusion. Fix content here and rebuild. Do not hand-edit the generated HTML.

Data. Six data sets are real and were checked against sources for this build (README.md lists them): the planets,
the Mohs scale, the boiling point of water, the years the world's population reached each billion, the melting
points of seven metals, and five buildings that have held the title of world's tallest. Every other table and graph
is made up for practice: class experiments, school surveys and town records with invented names. The footer of the
page says so. A graph's values sit on a line of the grid or halfway between two lines, so a student can read them.

Tags. SKILLS maps the name a student sees to the skill id in the library's skills map
(diagnostic-platform/skill-map.json, skill "coe-quant"). One skill per question: the skill that makes the right
answer right (reading one value, comparing, or matching the claim). Every choice that is not the answer carries one
mistake from rlib.MISTAKES, with the ids of the library's mistake list (diagnostic-platform/mistakes.json).
write_tags.py turns the items file into the sheet's tag file. Rename a skill or a mistake in its table and nowhere else.

Answer length. Torin's rule for every verbal sheet (2026-12-25): the answer must not be the longest choice more
often than chance. verify_reading6.py measures it in every group, quick choices included.
"""
from rlib import *

TITLE = 'SAT Reading 6: Quantitative Evidence'
FILE = 'SAT-Reading-6-Quantitative-Evidence.html'
SUBTITLE = 'SAT Reading &amp; Writing &bull; Reading Part 6 &bull; Command of Evidence: Quantitative'
TIME = 1200
SOURCE = 'sat-reading-quantitative-evidence'      # the sheet's name in diagnostic-platform/tags/
CSS = FIG_CSS

use_mistakes('off', 'task', 'row', 'scale')
use_guide_ids()
reword('opp', 'It states the reverse of what the table or graph shows, or its data point the other way from the claim.')
reword('off', 'Its data are accurate and on the topic, but they are not the data the claim is about.')
reword('task', 'Its data are accurate, but they cover one part of the claim and leave out another part.')
reword('half', 'One part matches the table or graph, and another part does not.')
reword('strong', 'It says more than the table or graph can show.')

# The name a student sees -> the skill id in the skills map. All seven are rows of My Answers.
TR, TC, TK = 'Table: read a value', 'Table: compare', 'Table: match the claim'
GR, GC, GK = 'Graph: read a value', 'Graph: compare or trend', 'Graph: match the claim'
SC = 'Scatterplot'
SKILL_ORDER = [TR, TC, TK, GR, GC, GK, SC]
use_skills({
    TR: 'quant-table-read-value', TC: 'quant-table-compare', TK: 'quant-table-complete-claim',
    GR: 'quant-graph-read-value', GC: 'quant-graph-compare-trend', GK: 'quant-graph-complete-claim',
    SC: 'quant-scatter-evidence',
})
# Where the sheet teaches each skill: (tab id, tab name). The skills map's "Where it is taught" column reads this.
TAUGHT = {
    TR: ('tables', 'Tables'), TC: ('tables', 'Tables'),
    GR: ('graphs', 'Graphs'), GC: ('graphs', 'Graphs'), SC: ('graphs', 'Graphs'),
    TK: ('claim', 'Match the Claim'), GK: ('claim', 'Match the Claim'),
}
# the type of display, for the second set of rows on My Answers
TAB, BAR, LINE, SCAT = 'Table', 'Bar graph', 'Line graph', 'Scatterplot'

TABS = [
    ('Learn', [('gameplan', 'Game Plan', 'core'), ('tables', 'Tables', 'techniques'), ('graphs', 'Graphs', 'techniques'), ('claim', 'Match the Claim', 'techniques')]),
    ('Practice', [('skill', 'Skill Practice', 'practice'), ('practice', 'Practice Section', 'practice'), ('score', 'My Answers', 'practice')]),
    ('Review', [('tips', 'Strategy Tips', 'core'), ('exit', 'Exit Ticket', 'core')]),
]
R5 = SITE + 'test-prep/sat/SAT-Reading-5-Textual-Evidence.html'
R4 = SITE + 'test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html'
R2 = SITE + 'test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html'
BLANK = '______'


def COMPLETE(fig, what):
    """The question for a text that ends in a blank. `fig` is table or graph; `what` is statement or text."""
    return 'Which choice most effectively uses data from the %s to complete the %s?' % (fig, what)


def DESCRIBE(fig, whose):
    return 'Which choice best describes data from the %s that support %s?' % (fig, whose)


# The shell's footer says every passage is original. This sheet also has to say where its numbers come from.
FOOT_NOTE = ('All texts and questions are original to Learning Curve Collective. The data on the planets, the Mohs scale, boiling points, '
             'world population, melting points and the tallest buildings are real. Every other table and graph is made up for practice.')


def note(s):
    return p(s, 'font-size:14px;color:var(--text-medium);')


def own_words(s):
    return check(small('<strong>One way to say it:</strong> ' + s), 'Compare your sentence')


# ====================================================================== GAME PLAN
def tab_gameplan():
    kinds = tells([
        ('Complete the text', 'The text ends in a blank. The question reads <em>"Which choice most effectively uses data from the table to complete the statement?"</em> or <em>"Which choice most effectively uses data from the graph to complete the text?"</em> Each choice is a way to finish the sentence.'),
        ('Support a conclusion', 'The text states a conclusion. The question reads <em>"Which choice best describes data from the graph that support the researchers\' conclusion?"</em> Each choice is a statement about the data.'),
    ])
    water = txt('Many gardeners water their plants at midday, when the sun is strongest. Much of that water evaporates before it reaches the roots. Watering early in the morning gives the soil time to soak the water up, so more of it reaches the plant.')
    soil = fig_table('Soil Moisture at Root Depth (Percent)', ['Bed watered at', '1 hour after watering', '8 hours after watering'],
                     [['7 a.m.', 36, 30], ['Noon', 36, 15], ['9 p.m.', 36, 33]])
    sort = table(('A choice', 'True to the data?', 'Fits the claim?'), [
        ('Eight hours after watering, the bed watered at 7 a.m. held 30 percent moisture, and the bed watered at noon held 15 percent.', 'Yes.', 'Yes. It compares the two times of day, and morning comes out ahead. This is the answer.'),
        ('One hour after watering, the bed watered at 7 a.m. and the bed watered at noon both held 36 percent moisture.', 'Yes.', 'No. The numbers are right, but they show the two beds starting out the same. ' + mtag('off')),
        ('Eight hours after watering, the bed watered at noon held 30 percent moisture.', 'No. The 30 is in the row for 7 a.m. ' + mtag('row'), 'There is no need to ask. A choice that is not true to the data is out.'),
        ('Eight hours after watering, the bed watered at 7 a.m. held 30 percent moisture.', 'Yes.', 'Only half. Without the bed watered at noon, nothing shows that morning is better. ' + mtag('task')),
    ], minw=640)
    demo = figblock(soil) + pick('tiG1', '<span class="pv"><strong>Claim:</strong> Soil watered at night holds its water best.</span>Which choice uses the table to support the claim?',
                ['One hour after watering, the beds watered at 7 a.m., at noon and at 9 p.m. all held 36 percent moisture, so they started out equal.',
                 'Eight hours after watering, the bed watered at 9 p.m. held 33 percent moisture, more than either of the other beds.',
                 'Eight hours after watering, the bed watered at 9 p.m. held 15 percent moisture.'],
                'Eight hours after watering, the bed watered at 9 p.m. held 33 percent moisture, more than either of the other beds.',
                'It passes both checks. The 33 is in the row for 9 p.m., and it is higher than 30 and 15. It also compares the bed watered at night with both of the others, which is what <em>best</em> takes.',
                'Match the claim', TK,
                {'One hour after watering, the beds watered at 7 a.m., at noon and at 9 p.m. all held 36 percent moisture, so they started out equal.': ('off', 'True to the table, but it shows the beds starting out the same. It does not show which bed held its water.'),
                 'Eight hours after watering, the bed watered at 9 p.m. held 15 percent moisture.': ('row', 'The 15 is in the row for noon. The bed watered at 9 p.m. held 33 percent.')},
                qtext='Claim: Soil watered at night holds its water best. Which choice uses the table to support the claim?')
    labels = table(('Label', 'What the choice does', 'What to check'), [
        (mtag('row'), 'Its number is in the table or graph, but it belongs to a different row, column, bar or line.', 'Put a finger on the row and the column. Is this the cell the choice names?'),
        (mtag('opp'), 'It states the reverse of what the data show: a rise for a fall, or the larger group as the smaller.', 'Which number is larger? Which came first?'),
        (mtag('strong'), 'It says <em>all</em>, <em>every</em> or <em>none</em> where the data show most, or only an average.', 'Does one row, bar or point break the rule?'),
        (mtag('scale'), 'It reads a number without the scale or the units in the label, such as thousands.', 'Read the label on the axis or the head of the column again.'),
        (mtag('half'), 'One part matches the table or graph, and another part does not.', 'Check each number in the choice, not only the first.'),
        (mtag('off'), 'Its data are accurate, but they are about a group or a measure that the claim does not mention.', 'Which groups and which measure does the claim name?'),
        (mtag('task'), 'Its data are accurate, but they cover one part of the claim and leave out another.', 'Name each part of the claim and find it in the choice.'),
    ], minw=600, cls='lab-table')
    return ''.join([
        FIG_DEFS,
        sec(1, 'What This Sheet Covers'),
        card(p('SAT Reading 5 was about evidence in words: a claim, and a finding or a quotation that supports it. On this sheet the evidence is data. The question gives you a short text with a table or a graph, and it asks which choice uses the data to complete or support what the text says. College Board groups these questions under the name Command of Evidence, and they come in two forms.')
             + kinds
             + p('These questions ask you to read numbers and compare them. Any arithmetic is light: a difference, or which of two numbers is larger. Most of the work is in matching the numbers to the claim.', 'margin:12px 0 0;')),
        sec(2, 'The Method: Labels, Claim, Two Checks'),
        card(p('In Reading 5 you found the claim first and tested every choice against it. That still holds. A table or a graph adds one step at the start and one check at the end.')
             + steps3([('Read the labels', 'Before you look at any number, read the title, the heads of the columns or the labels on the axes, the key and the units. Say what one number in the table or graph stands for.'),
                       ('Find the claim', 'It is usually the sentence with the blank, or the sentence that states a conclusion. Say it in your own words and name its parts: which groups, which measure, which direction.'),
                       ('Check each choice twice', 'First check: is it true to the data? Find its numbers in the table or graph. Second check: does it fit the claim, every part of it? The answer passes both.')])
             + p('Here is the text from the Game Plans of the last three sheets one more time.', 'margin:14px 0 0;')
             + water
             + p('Suppose a garden club tests the last sentence. Its members water three beds at different times of day and measure how wet the soil is at root depth, one hour later and eight hours later.', 'margin:12px 0 10px;')
             + soil['html']
             + p('The claim to test is that <em>watering in the morning gets more water to the roots than watering at midday does.</em> Here are four choices and what the two checks say about each.', 'margin:12px 0 0;')
             + sort
             + p('Try it on a new claim, with the same table.', 'margin:14px 0 6px;') + demo
             + hbox(p('<strong>True is not enough.</strong> On these questions, more than one choice usually states the data correctly. The answer is the accurate choice that also fits the claim.', 'margin:0;'))),
        sec(3, 'How a Choice Can Miss'),
        card(p('As in the earlier reading sheets, each choice that is not the answer carries a label that names how it misses, and the My Answers tab counts the labels on the choices you picked. The first five labels below are for choices that are not true to the data. The last two are for choices that are true to the data and do not fit the claim.')
             + labels, green=True),
        idea('<strong>How to use this sheet.</strong> Work through the three lesson tabs, warm up on the Skill Practice tab, then try the Practice Section with or without the timer. As you practice, start by identifying what the table or graph measures. Find the claim before you read the choices. Then check that the choice you pick is true to the data and fits every part of the claim.'),
    ])


# ====================================================================== TABLES
def tab_tables():
    planets = rq(prose('A planet\'s year is the time it takes to travel once around the Sun. The table lists five planets in order of their distance from the Sun. A student who wants to compare Earth with Mars, the next planet out, reads across the row for Mars and finds that a year there lasts ' + BLANK,
                       fig=fig_table('Five Planets of the Solar System', ['Planet', 'Average distance from the Sun (AU)', 'Time to orbit the Sun (Earth years)'],
                                     [['Mercury', '0.39', '0.24'], ['Venus', '0.72', '0.62'], ['Earth', '1.00', '1.00'], ['Mars', '1.52', '1.88'], ['Jupiter', '5.20', '11.86']],
                                     note='One AU is the average distance from Earth to the Sun.')),
                 COMPLETE('table', 'statement'), [
        ('1.52 Earth years, about one and a half times as long as a year on Earth.', 'row', 'The 1.52 is in the row for Mars, but in the column for distance from the Sun. It is measured in AU, not in years.'),
        ('1.88 Earth years, nearly twice as long as a year on Earth.', OK, 'The row for Mars and the column for time meet at 1.88, and 1.88 is close to 2.', 'a year there lasts'),
        ('0.62 Earth years, a little more than half as long as a year on Earth.', 'row', 'The 0.62 is in the right column, but in the row for Venus.'),
        ('1.88 Earth years, the longest year of the five planets in the table.', 'half', 'The first part is right. The second is not: a year on Jupiter lasts 11.86 Earth years.', '11.86'),
    ], TR, TAB, 'a year there lasts', diff='easy')
    mohs = rq(prose('On the Mohs scale, a mineral can scratch any mineral with a lower number, and it cannot scratch one with a higher number. Geologists use this rule to tell apart minerals that look alike. Clear crystals of calcite and quartz, for example, can be told apart with a piece of fluorite, because ' + BLANK,
                    fig=fig_table('Hardness of Six Minerals on the Mohs Scale', ['Mineral', 'Hardness'],
                                  [['Gypsum', 2], ['Calcite', 3], ['Fluorite', 4], ['Apatite', 5], ['Quartz', 7], ['Topaz', 8]])),
              COMPLETE('table', 'statement'), [
        ('fluorite, at 4, can scratch calcite, at 3, but cannot scratch quartz, at 7.', OK, 'The numbers match the table, and by the rule a 4 scratches a 3 and not a 7. One crystal gets scratched and the other does not, which is how the test tells them apart.', 'can be told apart with a piece of fluorite'),
        ('fluorite, at 4, can scratch quartz, at 7, but it cannot scratch calcite, at 3.', 'opp', 'The numbers are right, but the rule works the other way: a mineral scratches minerals with lower numbers, and 7 is higher than 4.', 'it cannot scratch one with a higher number'),
        ('quartz, at 7, and topaz, at 8, are the two hardest minerals listed in the table, and gypsum is the softest.', 'off', 'True to the table, but it says nothing about fluorite or calcite, so it does not explain the test.'),
        ('fluorite, at 4, can scratch both calcite, at 3, and quartz, at 2.', 'row', 'The 2 is in the row for gypsum. Quartz is at 7, so fluorite cannot scratch it.'),
    ], TC, TAB, 'can be told apart with a piece of fluorite', diff='easy')
    planes = rq(prose('Students in a physics class folded four paper airplane designs and threw each one ten times. Before the test, one student predicted that the design that flew the farthest would also stay in the air the longest. The results did not match her prediction: ' + BLANK,
                      fig=fig_table('Paper Airplane Test Flights (Average of 10 Throws)', ['Design', 'Distance (meters)', 'Time in the air (seconds)'],
                                    [['Dart', 12, '2.1'], ['Glider', 8, '4.6'], ['Stunt', 5, '3.0'], ['Wide wing', 7, '5.2']])),
                COMPLETE('table', 'statement'), [
        ('the Wide wing stayed in the air the longest, 5.2 seconds, and the Glider was next at 4.6 seconds.', 'task', 'True to the table, but it gives only times. The prediction links distance and time, so the choice has to give both.', 'the design that flew the farthest would also stay in the air the longest'),
        ('the Stunt flew the shortest distance, 5 meters, and stayed in the air for 3.0 seconds.', 'off', 'True to the table, but the prediction is about the design that flew the farthest, and that is the Dart.'),
        ('the Dart flew the farthest, 12 meters, but its time in the air, 2.1 seconds, was the shortest.', OK, 'Both numbers are in the row for the Dart. It was first in distance and last in time, which is the reverse of what the student predicted.', 'the design that flew the farthest would also stay in the air the longest'),
        ('the Dart flew the farthest, 12 meters, and it also stayed in the air the longest, 5.2 seconds.', 'row', 'The 5.2 is in the row for the Wide wing. The Dart stayed in the air for 2.1 seconds.'),
    ], TC, TAB, 'the design that flew the farthest would also stay in the air the longest', diff='medium')
    return ''.join([
        sec(1, 'Read the Labels First'),
        card(label('Concept')
             + p('A table holds many numbers in a small space. Each row is one thing that was measured, and each column is one measurement. The title and the heads of the columns tell you what the numbers mean, so read them before you read any number.')
             + tells([('Title', 'What the whole table is about, and often where and when.'),
                      ('Row', 'One thing: a planet, a year, a group in a study.'),
                      ('Column', 'One measurement, with its units in the head: meters, percent, years.'),
                      ('Cell', 'One number. It belongs to its row and to its column at the same time.')])
             + label('Worked Example') + rlesson(planets, 'Tables, worked example')
             + walk(small('<strong>Read the labels.</strong> Each row is a planet. The first column of numbers gives distance from the Sun, in AU. The second gives the time the planet takes to orbit the Sun, in Earth years.')
                    + small('<strong>Find the claim.</strong> The blank needs the length of a year on Mars, so go to the row for Mars and the column for time.')
                    + small('<strong>Check each choice twice.</strong> Choice A takes a number from the row for Mars, but it is the distance. Choice C is in the right column and the row for Venus. Choice D starts with the right number and then says something the last row rules out. Choice B is the right cell, and 1.88 is close to 2.'))),
        sec(2, 'Compare Rows'),
        card(label('Concept')
             + p('Most questions ask you to compare: which row is higher, which is lower, how far apart two rows are. Read both cells before you compare them, and keep each number with its row.')
             + label('Try It') + rlesson(mohs, 'Tables, Try It 1'), green=True),
        sec(3, 'Two Measures in One Table'),
        card(label('Concept')
             + p('Many tables report two or three measurements for each row. A choice can name the right row and still take its number from a different column, so check the head of the column each time. The units help: a number of meters cannot answer a question about seconds.')
             + label('Try It') + rlesson(planes, 'Tables, Try It 2')),
    ])


# ====================================================================== GRAPHS
def tab_graphs():
    bus = rq(prose('In March, a city cut its bus fare from $2.00 to $1.50. The transit office then compared the average number of weekly riders on three routes before and after the change. Its report to the city council noted that the routes did not respond alike and that Route 9 gained the most riders: ' + BLANK,
                   fig=fig_bar('Average Weekly Riders on Three Bus Routes', ['Route 4', 'Route 9', 'Route 12'],
                               [('Before the fare cut', [400, 250, 300]), ('After the fare cut', [450, 400, 300])], 'Riders', 500, 100)),
             COMPLETE('graph', 'text'), [
        ('its weekly average rose from about 400 riders before the fare cut to about 450 riders after it.', 'row', 'These are the two bars for Route 4. Find the pair of bars above the label for Route 9.'),
        ('its weekly average fell from about 400 riders before the fare cut to about 250 after it.', 'opp', 'The two numbers are the bars for Route 9, but the key shows that the shorter bar is the one for <em>before</em> the fare cut. Ridership rose.', 'Route 9 gained the most riders'),
        ('its weekly average held steady at about 300 riders, the same before the fare cut as after it.', 'row', 'These are the two bars for Route 12, the one route that did not change.'),
        ('its weekly average rose from about 250 riders before the fare cut to about 400 after it.', OK, 'Above the label for Route 9, the bar for before the fare cut stops halfway between 200 and 300, and the bar for after it reaches 400.', 'Route 9 gained the most riders'),
    ], GR, BAR, 'Route 9 gained the most riders', diff='easy')
    boil = rq(prose('The higher a kitchen is above sea level, the lower the air pressure around it, and the lower the temperature at which water boils. A cookbook written for mountain towns explains that food boiled at high elevations takes longer to cook, because the water never gets as hot as it does at sea level. For example, ' + BLANK,
                    fig=fig_line('Boiling Point of Water at Four Elevations', ['0', '1,500', '3,000', '4,500'], [('Boiling point', [100, 95, 90, 85])],
                                 'Boiling point (°C)', 100, 5, 'Elevation above sea level (meters)', ymin=80)),
              COMPLETE('graph', 'text'), [
        ('the graph gives the boiling point of water at four elevations, which run from sea level up to 4,500 meters.', 'off', 'True, but it describes the graph without using its numbers, so it is not an example of water boiling at a lower temperature.'),
        ('water boils at about 100°C at sea level but at only about 90°C at an elevation of 3,000 meters.', OK, 'The point above 0 is at 100, and the point above 3,000 is at 90. The two together show the boiling point falling as elevation rises.', 'the water never gets as hot as it does at sea level'),
        ('water boils at about 90°C at sea level but at about 100°C at an elevation of 3,000 meters.', 'opp', 'The two numbers are on the graph, but each is attached to the other elevation. The line falls from left to right.', 'the lower the temperature at which water boils'),
        ('water boils at about 95°C both at an elevation of 1,500 meters and at 4,500 meters.', 'row', 'The point above 1,500 is at 95, but the point above 4,500 is at 85.'),
    ], GC, LINE, 'the water never gets as hot as it does at sea level', diff='easy')
    sleep = rq(prose('For a class project, a psychology student asked twelve classmates how many hours they had slept the night before a memory test. She then plotted each classmate\'s hours of sleep and test score. She concluded that in this group, students who slept longer tended to score higher.',
                     fig=fig_scatter('Hours of Sleep and Memory Test Scores of 12 Students',
                                     [(5, 8), (6, 10), (6, 12), (7, 10), (7, 12), (7, 14), (8, 12), (8, 14), (8, 16), (9, 16), (9, 18), (10, 17)],
                                     'Hours of sleep the night before', 'Score (out of 20)', 4, 11, 1, 0, 20, 2)),
               DESCRIBE('graph', "the student's conclusion"), [
        ('Twelve students took part in the project, and each dot in the graph stands for one student\'s hours of sleep and test score.', 'off', 'True, but it describes how the graph is made. It gives no data about who scored higher.'),
        ('The student who slept the longest, 10 hours, also earned the highest score of anyone in the group, 18 points out of 20.', 'row', 'The dot at 10 hours is at 17. The score of 18 belongs to a student who slept 9 hours.'),
        ('The students who slept 9 hours or more all scored 16 or higher, and those who slept 6 hours or less all scored 12 or lower.', OK, 'The three dots at 9 and 10 hours are at 16, 18 and 17. The three dots at 5 and 6 hours are at 8, 10 and 12. The long sleepers scored higher than the short sleepers, which is the tendency she describes.', 'students who slept longer tended to score higher'),
        ('Three of the students slept 8 hours, and their scores were 12, 14 and 16 points.', 'off', 'True to the graph, but these three students slept the same amount. They cannot show what longer sleep goes with.'),
    ], SC, SCAT, 'students who slept longer tended to score higher', diff='medium')
    return ''.join([
        sec(1, 'Bar Graphs: Axis and Key'),
        card(label('Concept')
             + p('In a bar graph, the height of each bar is a number, and you read it against the scale on the left. When a graph has bars in two colors, the key tells you what each color stands for. Read three things before any bar: the title, the label on the vertical axis, and the key.')
             + p('The lines across the graph mark round numbers. A bar that stops halfway between two lines stands for the number halfway between them, which is why choices about graphs often say <em>about</em>.', 'margin:10px 0 0;')
             + label('Worked Example') + rlesson(bus, 'Graphs, worked example')
             + walk(small('<strong>Read the labels.</strong> The vertical axis counts riders, and each line across adds 100. The key shows two bars for each route: before the fare cut and after it.')
                    + small('<strong>Find the claim.</strong> Route 9 gained the most riders, so the blank needs the two numbers for Route 9.')
                    + small('<strong>Check each choice twice.</strong> Choices A and C describe the other two routes. Choice B has the right two numbers in reverse order. Choice D reads the pair of bars above Route 9 in the order the key gives.'))),
        sec(2, 'Line Graphs: Read the Trend'),
        card(label('Concept')
             + p('A line graph shows how a number changes, usually over time. Each point is one measurement, and the line between two points shows the direction: up, down or flat. Read the labels on both axes first, then follow the line from left to right.')
             + tells([('Rises', 'Each point is higher than the one before.'), ('Falls', 'Each point is lower than the one before.'),
                      ('Levels off', 'The points stop changing.'), ('Peaks', 'The line rises to a high point and then falls.')])
             + label('Try It') + rlesson(boil, 'Graphs, Try It 1'), green=True),
        sec(3, 'Scatterplots: One Dot, One Thing'),
        card(label('Concept')
             + p('A scatterplot has no bars and no line. Each dot stands for one thing that was measured in two ways: one person, one plant, one day. How far right the dot is gives the first measurement, and how high it is gives the second.')
             + p('A question about a scatterplot is usually about the overall pattern. Do the dots rise from left to right, fall, or show no pattern? A pattern in a scatterplot is a tendency, and single dots can break it.', 'margin:10px 0 0;')
             + label('Try It') + rlesson(sleep, 'Graphs, Try It 2')),
    ])


# ====================================================================== MATCH THE CLAIM
def tab_claim():
    people = rq(prose('It took all of human history until about 1804 for the world\'s population to reach 1 billion. A geography textbook claims that growth then sped up sharply in the twentieth century, and that since the 1970s it has kept a nearly steady pace, with each new billion arriving about as fast as the one before.',
                      fig=fig_table('Year the World\'s Population Reached Each Billion', ['Population', 'Year reached', 'Years since the billion before'],
                                    [['2 billion', '1927', 123], ['3 billion', '1960', 33], ['4 billion', '1974', 14], ['5 billion', '1987', 13],
                                     ['6 billion', '1999', 12], ['7 billion', '2011', 12], ['8 billion', '2022', 11]], note='Source: United Nations estimates.')),
                DESCRIBE('table', "the textbook's claim"), [
        ('The second billion took 123 years, the third took 33, and each one since has taken between 11 and 14.', OK, 'From 123 years to 33 is the sharp speed-up, and it happened by 1960. The rows from 1974 on show 14, 13, 12, 12 and 11 years, which is the nearly steady pace. Both parts of the claim are covered.', 'since the 1970s it has kept a nearly steady pace'),
        ('The population reached 2 billion in 1927 and 8 billion in 2022, a gain of 6 billion people in 95 years.', 'off', 'True to the table, but a total over 95 years cannot show a pace that first sped up and then held steady.'),
        ('The third billion took 33 years to add, which is 90 years fewer than the second billion took.', 'task', 'True, and it shows the speed-up. It leaves out the second part of the claim, the steady pace since the 1970s.', 'since the 1970s it has kept a nearly steady pace'),
        ('Each billion since the fourth has taken longer to add than the one before it, rising from 11 years to 14 years.', 'opp', 'The numbers 11 and 14 are in the table, but in the reverse order: the time fell from 14 years to 11.', '14'),
    ], TK, TAB, 'since the 1970s it has kept a nearly steady pace', diff='medium')
    radish = rq(prose('Leaves look green because they reflect much of the green light that reaches them and absorb red light and blue light. Students in a biology class therefore predicted that radish seedlings grown under green light alone would grow poorly, and that seedlings grown under red light or blue light would do much better. After 14 days, the results matched both parts of the prediction: ' + BLANK,
                      fig=fig_bar('Average Height of Radish Seedlings After 14 Days', ['White\nlight', 'Blue\nlight', 'Red\nlight', 'Green\nlight'],
                                  [('Height', [9, 7, 6, 2])], 'Height (centimeters)', 10, 2)),
                COMPLETE('graph', 'text'), [
        ('the seedlings under white light averaged about 9 centimeters, the tallest of the four groups.', 'off', 'True to the graph, but the prediction does not mention white light.'),
        ('the seedlings under green light averaged only about 2 centimeters after 14 days of growth.', 'task', 'True, and it covers the first part of the prediction. It says nothing about the seedlings under red light or blue light.', 'seedlings grown under red light or blue light would do much better'),
        ('the seedlings under green light averaged about 7 centimeters, while those under blue light averaged about 2.', 'row', 'Each height is attached to the other bar. The bar for blue light reaches 7, and the bar for green light reaches 2.'),
        ('the blue and red groups averaged about 7 and 6 centimeters, while the green group averaged about 2.', OK, 'The bars for blue and red reach 7 and 6, and the bar for green reaches 2. That covers both parts: green light did poorly, and red and blue did much better.', 'seedlings grown under red light or blue light would do much better'),
    ], GK, BAR, 'seedlings grown under red light or blue light would do much better', diff='medium')
    school = rq(prose('The student council at Lakeview High surveyed every grade about how students get to school. The council concluded that students in the higher grades are less likely to ride the bus and more likely to come by car, while walking and biking stay about as common in every grade.',
                      fig=fig_table('How Students at Lakeview High Get to School (Percent of Each Grade)', ['Grade', 'Bus', 'Car', 'Walk or bike'],
                                    [['9th', 55, 25, 20], ['10th', 50, 30, 20], ['11th', 35, 45, 20], ['12th', 20, 60, 20]])),
                DESCRIBE('table', "the council's conclusion"), [
        ('In 12th grade, 60 percent of students come by car, which is three times the share of 12th graders who ride the bus.', 'off', 'True to the table, but it describes one grade. The conclusion compares the grades with each other.'),
        ('From 9th to 12th grade, the bus share falls from 55 to 20 percent, the car share rises from 25 to 60, and walking and biking hold at 20.', OK, 'All five numbers are in the table. The bus falls, the car rises, and the last column does not change, so every part of the conclusion is covered.', 'less likely to ride the bus and more likely to come by car'),
        ('From 9th to 12th grade, the bus share falls from 55 to 20 percent and the car share rises from 25 to 60, and by 12th grade no students walk or bike.', 'half', 'The first two parts match the table. The last does not: 20 percent of 12th graders walk or bike.', 'Walk or bike'),
        ('From 9th to 12th grade, the car share falls from 60 to 25 percent and the bus share rises from 20 to 55, while walking and biking hold at 20.', 'opp', 'The numbers are in the table, but each pair is in reverse order. The car share rises with grade, and the bus share falls.', 'less likely to ride the bus and more likely to come by car'),
    ], TK, TAB, 'less likely to ride the bus and more likely to come by car', diff='medium')
    return ''.join([
        sec(1, 'Two Checks'),
        card(label('Concept')
             + p('A choice on these questions is a small argument: here are some numbers, and here is what they show. So it can miss in two ways. The numbers can be misread, or the numbers can be right and not be the ones the claim needs. Check both, in that order.')
             + tells([('Check 1: true to the data?', 'Find each number of the choice in the table or graph. If one is in a different row, or a comparison is reversed, cross the choice out.'),
                      ('Check 2: fits the claim?', 'Name the groups, the measure and the direction in the claim. The data in the choice have to be about those.')])
             + label('Worked Example') + rlesson(people, 'Claim, worked example')
             + walk(small('<strong>Read the labels.</strong> Each row is one billion. The last column tells how many years it took to add that billion.')
                    + small('<strong>Find the claim.</strong> It has two parts: growth sped up sharply in the twentieth century, and since the 1970s the pace has been nearly steady.')
                    + small('<strong>Check each choice twice.</strong> Choice D fails the first check, because the years fell from 14 to 11. Choices B and C are true to the table. Choice B is about the total, and choice C covers only the speed-up. Choice A is true to the table and covers both parts.'))),
        sec(2, 'Every Part of the Claim'),
        card(label('Concept')
             + p('Claims on these questions often have two parts: two groups, a change and an exception, or one thing that rose while another fell. A choice that gives accurate data for one part is easy to pick, because nothing in it is false. Before you choose, count the parts of the claim and find each one in the choice.')
             + label('Try It')
             + p('Read the text, type the prediction in your own words, then press <em>Show the choices</em>. Your sentence is not graded. It gives you something to test the choices against.', 'font-size:14px;color:var(--text-medium);')
             + rlesson(radish, 'Claim, Try It 1', first=True, ask='The prediction is that &hellip;')
             + own_words('The prediction is that green light alone grows poor seedlings, and that red light or blue light grows much better ones. So the answer needs the bar for green and the bars for red and blue.'), green=True),
        sec(3, 'Data That Support a Conclusion'),
        card(label('Concept')
             + p('The second form of the question gives you a full conclusion and asks which choice describes data that support it. The method does not change: read the labels, name the parts of the conclusion, and check each choice twice. Watch for a choice that starts with accurate data and then adds something the table or graph does not show.')
             + label('Try It') + rlesson(school, 'Claim, Try It 2')),
    ])


# ====================================================================== SKILL PRACTICE
MATCH = ['Matches the data', 'Goes against the data', 'The data do not say']
CLAIM3 = ['Supports the claim', 'Goes against the claim', 'True, but off the claim']
READ_T, READ_G, MATCH_K, CLAIM_K = 'Read a table', 'Read a graph', 'Match the data', 'Test the claim'


def ask(sid, line, options, key, why, kind, skill, notes):
    return pick(sid, line, options, key, why, kind, skill, notes, scored=True)


def match_item(sid, statement, key, why, skill, notes):
    line = '<span class="pv">%s</span>What do the data say about this statement?' % statement
    return pick(sid, line, MATCH, key, why, MATCH_K, skill, notes, scored=True, qtext='%s What do the data say about this statement?' % statement)


def claim_item(sid, claim, data, key, why, skill, notes):
    line = '<span class="pv"><strong>Claim:</strong> %s<br><strong>Data:</strong> %s</span>What do these data do to the claim?' % (claim, data)
    return pick(sid, line, CLAIM3, key, why, CLAIM_K, skill, notes, scored=True, qtext='Claim: %s Data: %s What do these data do to the claim?' % (claim, data))


def tab_skill():
    garden = fig_table('Tomato Beds in a Community Garden', ['Bed', 'Plants', 'Harvest (kilograms)', 'Sun per day (hours)'],
                       [['Bed 1', 6, 18, 8], ['Bed 2', 6, 12, 5], ['Bed 3', 8, 20, 7], ['Bed 4', 4, 14, 8], ['Bed 5', 6, 9, 4]])
    A = figblock(garden) + ''.join([
        ask('skA1', 'How many hours of sun does Bed 3 get each day?', ['8', '7', '20'], '7',
            'The row for Bed 3 and the column for sun meet at 7.', READ_T, TR,
            {'8': ('row', 'The 8 is in the row for Bed 3, but in the column for plants.'),
             '20': ('row', 'The 20 is in the row for Bed 3, but it is the harvest, in kilograms.')}),
        ask('skA2', 'Which bed produced 12 kilograms of tomatoes?', ['Bed 1', 'Bed 4', 'Bed 2'], 'Bed 2',
            'Read down the harvest column to 12, then across to the name of the bed.', READ_T, TR,
            {'Bed 1': ('row', 'Bed 1 produced 18 kilograms. The 12 is one row down.'),
             'Bed 4': ('row', 'Bed 4 produced 14 kilograms. The 12 is in the row for Bed 2.')}),
        ask('skA3', 'How many tomato plants grew in Bed 5?', ['6', '9', '4'], '6',
            'The row for Bed 5 and the column for plants meet at 6.', READ_T, TR,
            {'9': ('row', 'The 9 is in the row for Bed 5, but it is the harvest, in kilograms.'),
             '4': ('row', 'The 4 is in the row for Bed 5, but it is the hours of sun.')}),
        ask('skA4', 'Which bed had the largest harvest?', ['Bed 1', 'Bed 3', 'Bed 4'], 'Bed 3',
            'The largest number in the harvest column is 20, in the row for Bed 3.', READ_T, TC,
            {'Bed 1': ('row', 'Bed 1 produced 18 kilograms, the second largest harvest. Bed 3 produced 20.'),
             'Bed 4': ('row', 'Bed 4 has one of the largest numbers for hours of sun. Its harvest was 14 kilograms.')}),
        ask('skA5', 'Beds 1, 2 and 5 each had 6 plants. Which of the three got the most sun?', ['Bed 2', 'Bed 1', 'Bed 5'], 'Bed 1',
            'In the column for sun, Bed 1 has 8, Bed 2 has 5 and Bed 5 has 4.', READ_T, TC,
            {'Bed 2': ('row', 'Bed 2 gets 5 hours of sun. Bed 1 gets 8.'),
             'Bed 5': ('opp', 'Bed 5 gets 4 hours of sun, the fewest of the three.')}),
        ask('skA6', 'Bed 1 and Bed 4 both get 8 hours of sun. How much larger was the harvest of Bed 1?', ['2 kilograms', '8 kilograms', '4 kilograms'], '4 kilograms',
            'The harvests were 18 and 14 kilograms, and 18 minus 14 is 4.', READ_T, TC,
            {'2 kilograms': ('row', 'Two is the difference in plants, 6 and 4. The harvests were 18 and 14 kilograms.'),
             '8 kilograms': ('row', 'Eight is the hours of sun, which the two beds share. Subtract the harvests.')}),
    ])
    typing = fig_bar('Average Typing Speed Before and After Four Weeks', ['Daily\npractice', 'Weekly\npractice', 'No\npractice'],
                     [('Before', [30, 30, 30]), ('After four weeks', [45, 35, 30])], 'Words per minute', 50, 10)
    books = fig_line('Books Checked Out at Two Library Branches', ['2019', '2020', '2021', '2022', '2023', '2024'],
                     [('Central', [8, 8, 9, 10, 11, 12]), ('Eastside', [6, 7, 7, 6, 5, 4])], 'Books (thousands)', 14, 2, 'Year')
    stand = fig_scatter('Daily High Temperature and Cups of Lemonade Sold on 10 Days',
                        [(60, 10), (65, 20), (70, 20), (75, 30), (80, 40), (80, 50), (85, 50), (90, 60), (95, 60), (95, 70)],
                        'High temperature (°F)', 'Cups sold', 50, 100, 10, 0, 80, 20)
    B = figblock(typing) + ''.join([
        ask('skB1', 'About how many words per minute did the daily practice group type after four weeks?', ['30', '35', '45'], '45',
            'Above the label for daily practice, the bar for after four weeks stops halfway between 40 and 50.', READ_G, GR,
            {'30': ('row', 'About 30 is the bar for before. The key shows which bar is which.'),
             '35': ('row', 'About 35 is the bar after four weeks for the weekly practice group.')}),
        ask('skB2', 'Which group typed at the same speed before and after?', ['No practice', 'Weekly practice', 'Daily practice'], 'No practice',
            'The two bars for the group with no practice are the same height, at 30.', READ_G, GC,
            {'Weekly practice': ('row', 'This group rose from about 30 to about 35 words per minute.'),
             'Daily practice': ('opp', 'This group changed the most, from about 30 to about 45.')}),
        ask('skB3', 'About how many words per minute did the weekly practice group gain?', ['35', '15', '5'], '5',
            'The two bars for weekly practice are at 30 and 35, and 35 minus 30 is 5.', READ_G, GR,
            {'35': 'About 35 is where the group ended. The gain is the difference between its two bars.',
             '15': ('row', 'About 15 is the gain of the daily practice group: 45 minus 30.')}),
    ]) + figblock(books) + ''.join([
        ask('skB4', 'Which statement about the Eastside branch matches the graph?',
            ['It checked out more books in 2024 than it did in any earlier year on the graph.',
             'It rose to about 7 thousand books, then fell to about 4 thousand.',
             'It checked out about 12 thousand books in 2024.'],
            'It rose to about 7 thousand books, then fell to about 4 thousand.',
            'The Eastside line starts at 6, reaches 7 in 2020 and 2021, and then falls each year to 4 in 2024.', READ_G, GC,
            {'It checked out more books in 2024 than it did in any earlier year on the graph.': ('opp', 'For Eastside, 2024 is the lowest point on the line, about 4 thousand.'),
             'It checked out about 12 thousand books in 2024.': ('row', 'About 12 thousand is the point for Central in 2024. The key shows which line is which.')}),
        ask('skB5', 'About how many books did the Eastside branch check out in 2022?', ['10,000', '6', '6,000'], '6,000',
            'The Eastside point above 2022 is at 6, and the label on the axis says thousands.', READ_G, GR,
            {'10,000': ('row', 'About 10 thousand is the point for Central in 2022.'),
             '6': ('scale', 'The label on the axis says thousands, so the 6 stands for 6,000 books.')}),
    ]) + figblock(stand) + ''.join([
        ask('skB6', 'Which statement matches the overall pattern of the dots?',
            ['On hotter days, the stand tended to sell fewer cups.',
             'On hotter days, the stand tended to sell more cups.',
             'The stand sold more cups on every hotter day than on any cooler day.'],
            'On hotter days, the stand tended to sell more cups.',
            'The dots rise from left to right: about 10 cups at 60 degrees, and 60 or 70 cups at 95 degrees.', READ_G, SC,
            {'On hotter days, the stand tended to sell fewer cups.': ('opp', 'The dots rise from left to right, so sales went up with the temperature.'),
             'The stand sold more cups on every hotter day than on any cooler day.': ('strong', 'A tendency allows exceptions. The stand sold 20 cups at 65 degrees and 20 cups at 70 degrees.')}),
    ])
    mayfly = fig_table('Water Temperature and Mayfly Larvae at Five Stream Sites', ['Site', 'Water temperature (°C)', 'Mayfly larvae counted'],
                       [['A', 11, 64], ['B', 13, 58], ['C', 16, 41], ['D', 19, 22], ['E', 22, 9]])
    recycle = fig_line('Households That Recycle in Three Neighborhoods', ['2020', '2021', '2022', '2023', '2024'],
                       [('Northside', [30, 35, 45, 50, 60]), ('Riverside', [50, 50, 50, 55, 55]), ('Hilltop', [40, 40, 30, 30, 25])],
                       'Percent of households', 70, 10, 'Year')
    C = figblock(mayfly) + ''.join([
        match_item('skC1', 'Site A had the coldest water and the most mayfly larvae.', 'Matches the data',
                   'In the row for Site A, 11 is the lowest temperature in the table and 64 is the highest count.', TC,
                   {'Goes against the data': 'Check both columns for Site A: 11 is the lowest temperature, and 64 is the highest count.',
                    'The data do not say': 'Both parts are in the table: one in the temperature column and one in the count column.'}),
        match_item('skC2', 'Site D had more mayfly larvae than Site C.', 'Goes against the data',
                   'Site D had 22 larvae and Site C had 41, so Site D had fewer.', TC,
                   {'Matches the data': ('opp', 'The comparison is reversed. Site D had 22 larvae, and Site C had 41.'),
                    'The data do not say': 'Both sites are in the table, so the table can settle it.'}),
        match_item('skC3', 'Site E had fewer kinds of insects than Site A.', 'The data do not say',
                   'The table counts mayfly larvae. It has no column for other kinds of insects, so it cannot settle this.', TC,
                   {'Matches the data': ('strong', 'Site E had fewer mayfly larvae. The table says nothing about other kinds of insects.'),
                    'Goes against the data': 'Nothing in the table goes against it, and nothing supports it. The table counts mayfly larvae only.'}),
    ]) + figblock(recycle) + ''.join([
        match_item('skC4', 'The percent of Northside households that recycle rose every year from 2020 to 2024.', 'Matches the data',
                   'The Northside line goes 30, 35, 45, 50, 60. Each point is higher than the one before.', GC,
                   {'Goes against the data': 'Follow the Northside line from left to right. It never falls or levels off.',
                    'The data do not say': 'The graph has a Northside point for each of the five years.'}),
        match_item('skC5', 'In 2020, Northside had the highest percent of the three neighborhoods.', 'Goes against the data',
                   'Above 2020, the Northside point is the lowest of the three, at 30 percent. Riverside is the highest, at 50.', GC,
                   {'Matches the data': ('opp', 'Northside is the highest in 2024. In 2020 it is the lowest of the three, at 30 percent.'),
                    'The data do not say': 'All three neighborhoods have a point above 2020, so the graph can settle it.'}),
        match_item('skC6', 'Northside will reach 70 percent in 2025.', 'The data do not say',
                   'The graph stops at 2024. A line that has risen may keep rising, but the graph cannot show a year that has not been measured.', GC,
                   {'Matches the data': ('strong', 'The line has risen every year so far. The graph still has no point for 2025.'),
                    'Goes against the data': 'Nothing on the graph rules it out. There is no point for 2025 either way.'}),
    ])
    lights = fig_table('Three Flashlights Tested by a Hiking Club', ['Flashlight', 'Price (dollars)', 'Battery life (hours)'],
                       [['Brightline', 10, 8], ['Volta', 12, 5], ['Ember', 9, 7]])
    feeders = fig_bar('Birds Counted at Four Feeders in One Hour', ['Sunflower\nseeds', 'Millet', 'Cracked\ncorn', 'Mixed\nseed'],
                      [('Birds', [14, 8, 4, 10])], 'Birds', 16, 4)
    C1, C2, C3 = ('The flashlight that costs the most does not last the longest.', 'Brightline has the longest battery life of the three.',
                  'A flashlight that costs more lasts longer.')
    C4, C5 = 'Birds preferred sunflower seeds to cracked corn.', 'The mixed seed drew more birds than any single kind of seed.'
    D = figblock(lights) + ''.join([
        claim_item('skD1', C1, 'Volta costs the most, $12, and its battery lasts 5 hours, the shortest time of the three.', 'Supports the claim',
                   'The data are about the flashlight that costs the most, and they show that its battery life is not the longest.', TK,
                   {'Goes against the claim': ('opp', 'Check the direction. The claim says the flashlight that costs the most does <em>not</em> last the longest, and Volta lasts the shortest time.'),
                    'True, but off the claim': 'The data give the price and the battery life of the flashlight that costs the most, which is what the claim is about.'}),
        claim_item('skD2', C2, 'Brightline costs $10, which is $1 more than Ember.', 'True, but off the claim',
                   'The claim is about battery life. These data are about price, so they do not bear on it.', TK,
                   {'Supports the claim': ('off', 'The data are about Brightline, but they give its price. The claim is about its battery life.'),
                    'Goes against the claim': ('off', 'A higher price says nothing about battery life, so it gives no reason to doubt the claim.')}),
        claim_item('skD3', C3, 'Ember costs the least, $9, and its battery lasts 7 hours. Volta costs the most, $12, and its battery lasts 5 hours.', 'Goes against the claim',
                   'If a higher price meant a longer life, Volta should outlast Ember. It lasts 2 hours less.', TK,
                   {'Supports the claim': ('opp', 'Check the direction. The flashlight that costs more, Volta, has the shorter battery life.'),
                    'True, but off the claim': 'The data give price and battery life for two flashlights, which are the two things the claim links.'}),
    ]) + figblock(feeders) + ''.join([
        claim_item('skD4', C4, 'The feeder with sunflower seeds drew about 14 birds, and the feeder with cracked corn drew about 4.', 'Supports the claim',
                   'The claim compares two feeders. The data give both, and sunflower seeds drew more birds.', GK,
                   {'Goes against the claim': ('opp', 'Check the direction. About 14 birds came to the sunflower seeds and about 4 to the corn.'),
                    'True, but off the claim': 'The data are about the two feeders that the claim names.'}),
        claim_item('skD5', C4, 'The feeder with millet drew about 8 birds, twice as many as the feeder with cracked corn.', 'True, but off the claim',
                   'The claim compares sunflower seeds with cracked corn. These data compare millet with cracked corn.', GK,
                   {'Supports the claim': ('off', 'The data are true to the graph, but they leave out the feeder with sunflower seeds, which is one side of the claim.'),
                    'Goes against the claim': ('off', 'The data say nothing about sunflower seeds, so they give no reason to doubt the claim.')}),
        claim_item('skD6', C5, 'The feeder with mixed seed drew about 10 birds, and the feeder with sunflower seeds drew about 14.', 'Goes against the claim',
                   'Sunflower seeds are a single kind of seed, and that feeder drew more birds than the mixed seed did.', GK,
                   {'Supports the claim': ('opp', 'Check the direction. The mixed seed drew about 10 birds, fewer than the 14 at the sunflower seeds.'),
                    'True, but off the claim': 'The data compare the mixed seed with a single kind of seed, which is what the claim is about.'}),
    ])

    def setbox(letter, title, intro, body, k):
        return tech('Set %s: %s <span class="set-count" data-set="%s"></span>' % (letter, title, letter), p(intro, 'font-size:14px;color:var(--text-medium);') + body, k)
    return ''.join([
        sec(1, 'Skill Practice: Quick Reps'),
        card(p('Four short sets, one for each part of the method. Each item gives you feedback right away. There is no time limit here. Building comfort with reading a table or a graph and testing a statement against it is part of the goal. Once you feel comfortable, try responding without pausing for long.')
             + '<div class="score-hero sk-hero"><div class="readout-item"><div class="readout-label">Correct on the first try</div><div class="readout-value" id="skScore">0 of 24</div></div>'
               '<div class="readout-item"><div class="readout-label">Finished</div><div class="readout-value exact-val" id="skDone">0 of 24</div></div></div>'
             + '<p style="margin:0;font-size:13.5px;color:var(--text-medium);">Your work is saved in this browser. <a href="#" class="tab-link" onclick="skReset(); return false;">Reset Skill Practice</a> clears these four sets.</p>'),
        setbox('A', 'Read a Table', 'One table, six questions. Find the row and the column before you read the number.', A, 0),
        setbox('B', 'Read a Graph', 'A bar graph, a line graph and a scatterplot. Read the title, the labels on the axes and the key before you answer.', B, 1),
        setbox('C', 'Does It Match the Data?', 'Each statement is about the table or the graph above it. Decide whether the data match it, go against it, or do not say.', C, 2),
        setbox('D', 'Test the Claim', 'Each item gives a claim and some data that are true to the table or graph. Decide what the data do to the claim.', D, 0),
    ])


# ====================================================================== PRACTICE SECTION
def practice_questions():
    return [
        # 1
        rq(prose('Each fall, students at Oak Hill School sign up for after-school clubs, and the school newspaper prints the totals. This year\'s article reported that three of the four clubs had changed little or had lost members since 2022. The chess club was the exception. Its sign-ups rose from ' + BLANK,
                 fig=fig_table('Club Sign-Ups at Oak Hill School', ['Club', '2022', '2023', '2024'],
                               [['Chess', 18, 22, 31], ['Robotics', 25, 24, 26], ['Drama', 30, 21, 19], ['Garden', 12, 15, 14]])),
           COMPLETE('table', 'statement'), [
            ('25 students in 2022 to 26 students in 2024, a gain of one.', 'row', 'These two numbers are in the row for Robotics. The chess club is one row up.'),
            ('18 students in 2022 to 22 students in 2024.', 'row', 'The 18 is right. The 22 is in the row for Chess, but under 2023. Under 2024 the table has 31.'),
            ('18 students in 2022 to 31 students in 2024.', OK, 'In the row for Chess, the column for 2022 has 18 and the column for 2024 has 31.', 'Its sign-ups rose from'),
            ('30 students in 2022 to 19 students in 2024, a change of eleven.', 'row', 'These two numbers are in the row for Drama, and they show a fall.'),
           ], TR, TAB, 'Its sign-ups rose from', diff='easy'),
        # 2
        rq(prose('For a science fair project, a student wrapped ice cubes of the same size in different materials and timed how long each one took to melt at room temperature. She expected the wool sock to work best, and it did. What surprised her was how little the aluminum foil helped: the cube wrapped in foil ' + BLANK,
                 fig=fig_bar('Time for an Ice Cube to Melt, by Wrapping', ['No\nwrapping', 'Foil', 'Paper\ntowel', 'Bubble\nwrap', 'Wool\nsock'],
                             [('Time', [20, 25, 40, 55, 65])], 'Time to melt (minutes)', 70, 10)),
           COMPLETE('graph', 'text'), [
            ('melted in about 25 minutes, only about 5 minutes later than the cube with no wrapping.', OK, 'The bar for foil stops halfway between 20 and 30, and the bar for no wrapping stops at 20. A gain of 5 minutes is small next to the other wrappings.', 'how little the aluminum foil helped'),
            ('melted in about 40 minutes, about twice as long as the cube with no wrapping had lasted.', 'row', 'About 40 minutes is the bar for the paper towel. The bar for foil is the second from the left.'),
            ('melted in about 20 minutes, which is the same time as the cube that had no wrapping at all.', 'row', 'About 20 minutes is the bar for no wrapping. The bar for foil is a little taller, at about 25.'),
            ('melted in about 65 minutes, which was later than any other cube in the test.', 'row', 'About 65 minutes is the bar for the wool sock, the one she expected to work best.'),
           ], GR, BAR, 'how little the aluminum foil helped', diff='easy'),
        # 3
        rq(prose('Gardeners often assume that if some fertilizer helps a plant, more will help it more. Students in an agriculture class tested that idea on tomato plants, giving five groups of plants different amounts of fertilizer each week for a season. Their results suggest that the assumption holds only up to a point: ' + BLANK,
                 fig=fig_table('Tomatoes Harvested at Five Levels of Fertilizer', ['Fertilizer each week (grams per plant)', 'Average number of tomatoes per plant'],
                               [[0, 14], [2, 19], [4, 23], [6, 21], [8, 15]])),
           COMPLETE('table', 'statement'), [
            ('plants that got 2 grams a week averaged 19 tomatoes, and plants that got no fertilizer averaged 14.', 'task', 'True to the table, and it shows that some fertilizer helps. It leaves out the other part: what happens when more is added.', 'holds only up to a point'),
            ('plants that got 8 grams a week averaged 23 tomatoes per plant, the highest number in the table.', 'row', 'The 23 is in the row for 4 grams. Plants that got 8 grams averaged 15.'),
            ('the five groups got 0, 2, 4, 6 and 8 grams of fertilizer per plant in each week of the season.', 'off', 'True to the table, but it only lists the amounts of fertilizer. It says nothing about how many tomatoes the plants produced.'),
            ('the average rose from 14 tomatoes at 0 grams to 23 at 4 grams and then fell to 15 at 8 grams.', OK, 'The rise from 14 to 23 is the assumption holding. The fall to 15 is the point where it stops holding. Both parts are needed.', 'holds only up to a point'),
           ], TK, TAB, 'holds only up to a point', diff='medium'),
        # 4
        rq(prose('The town of Millbrook runs two farmers\' markets, one on Saturdays and one on Wednesdays. In 2019 the two were the same size. A report prepared for the town council shows how far apart they have grown since then: ' + BLANK,
                 fig=fig_line('Vendors at Millbrook\'s Two Farmers\' Markets', ['2019', '2020', '2021', '2022', '2023', '2024'],
                              [('Saturday market', [20, 25, 30, 30, 35, 40]), ('Wednesday market', [20, 20, 20, 15, 15, 10])], 'Number of vendors', 50, 10, 'Year', shared_ok=True)),
           COMPLETE('graph', 'text'), [
            ('by 2024 the Wednesday market had grown to about 40 vendors, while the Saturday market had shrunk to about 10.', 'row', 'Each number is attached to the other line. The key shows that the line that rises to 40 is the Saturday market.'),
            ('by 2024 the Saturday market had grown to about 40 vendors, while the Wednesday market had shrunk to about 10.', OK, 'The Saturday line ends at 40 and the Wednesday line ends at 10. Both started at 20, so the two numbers show how far apart the markets have grown.', 'how far apart they have grown since then'),
            ('both markets had about 20 vendors in 2019, and the Wednesday market still had about 20 vendors two years later.', 'off', 'True to the graph, but these are the years before the two markets pulled apart.'),
            ('by 2024 the Saturday market had grown to about 40 vendors, while the Wednesday market had stayed at about 20.', 'half', 'The first part matches the graph. The second does not: the Wednesday line falls to about 10 by 2024.', 'Wednesday market'),
           ], GC, LINE, 'how far apart they have grown since then', diff='medium'),
        # 5
        rq(prose('Students in a psychology class studied a list of 20 words for five minutes. One group studied in silence, one with instrumental music playing, and one with songs that had lyrics. Each group was tested right after studying and again a week later. The class concluded that music with lyrics interfered with learning the list, while instrumental music made no difference.',
                 fig=fig_bar('Average Number of Words Recalled (Out of 20)', ['Silence', 'Instrumental\nmusic', 'Music\nwith lyrics'],
                             [('Right after studying', [14, 14, 10]), ('One week later', [8, 8, 6])], 'Words recalled', 16, 4)),
           DESCRIBE('graph', "the class's conclusion"), [
            ('On both tests, the instrumental group matched the silent group, and the lyrics group recalled fewer words.', OK, 'The bars for silence and for instrumental music are the same height on each test, about 14 and 8. The bars for music with lyrics are lower, about 10 and 6. That covers both parts of the conclusion.', 'music with lyrics interfered with learning the list, while instrumental music made no difference'),
            ('On the first test, the group that studied with lyrics recalled about 10 words, fewer than the 14 that the silent group recalled.', 'task', 'True to the graph, and it supports the part about lyrics. It says nothing about instrumental music.', 'while instrumental music made no difference'),
            ('All three groups recalled fewer words on the test one week later than they had recalled right after studying.', 'off', 'True to the graph, but it is about forgetting over time. The conclusion compares kinds of music.'),
            ('On the first test, the instrumental group recalled about 10 words, fewer than the 14 that the silent group recalled.', 'row', 'About 10 is the bar for music with lyrics. The instrumental group recalled about 14 words, the same as the silent group.'),
           ], GK, BAR, 'music with lyrics interfered with learning the list, while instrumental music made no difference', diff='medium'),
        # 6
        rq(prose('People were casting objects from copper, silver and gold thousands of years before they could cast iron. One reason is heat. In the earliest ironworking furnaces, the metal never became liquid: workers heated the ore until the iron formed a spongy solid, and then they hammered it into shape. A furnace that can reach 1,100°C shows why, since at that temperature ' + BLANK,
                 fig=fig_table('Melting Points of Seven Metals', ['Metal', 'Melting point (°C)'],
                               [['Tin', 232], ['Lead', 327], ['Aluminum', 660], ['Silver', 962], ['Gold', 1064], ['Copper', 1085], ['Iron', 1538]])),
           COMPLETE('table', 'text'), [
            ('tin and lead, which melt at 232°C and 327°C, are the only metals in the table that would become liquid.', 'half', 'The two melting points are right. <em>The only metals</em> is not: every metal in the table except iron melts below 1,100°C.', 'Melting point'),
            ('iron, which melts at 1,085°C, would become liquid, but copper, which melts at 1,538°C, would stay solid.', 'row', 'Each melting point is attached to the other metal. Copper melts at 1,085°C and iron at 1,538°C.'),
            ('copper, which melts at 1,085°C, would become liquid, but iron, which melts at 1,538°C, would stay solid.', OK, 'A furnace at 1,100°C is hot enough to melt copper and not hot enough to melt iron. That is why copper could be cast and iron had to be hammered.', 'the metal never became liquid'),
            ('gold, which melts at 1,064°C, and silver, which melts at 962°C, would both become liquid.', 'task', 'True to the table, and it explains why gold and silver could be cast. It leaves out iron, which is what the sentence has to explain.', 'the metal never became liquid'),
           ], TC, TAB, 'the metal never became liquid', diff='medium'),
        # 7
        rq(prose('In the spring of 2022, the city of Dalton added a protected bike lane to Harbor Street. Before then, bicycle traffic on the street had been growing slowly, if at all. A member of the city council argues that the lane changed that, and that the growth has continued in the years since it opened: ' + BLANK,
                 fig=fig_line('Average Daily Bicycle Trips on Harbor Street', ['2019', '2020', '2021', '2022', '2023', '2024'],
                              [('Trips', [300, 300, 350, 500, 600, 650])], 'Trips per day', 700, 100, 'Year')),
           COMPLETE('graph', 'text'), [
            ('daily trips rose from about 350 in 2021 to about 500 in 2022, the year in which the lane opened.', 'task', 'True to the graph, and it shows the jump when the lane opened. It leaves out the growth in the years since.', 'the growth has continued in the years since it opened'),
            ('daily trips rose from about 350 in 2021 to about 500 in 2022 and reached about 650 by 2024.', OK, 'The jump from 350 to 500 is the change when the lane opened, and the rise to 650 is the growth since. Both parts of the argument are covered.', 'the growth has continued in the years since it opened'),
            ('daily trips held at about 300 in 2019 and 2020 and then rose to about 350 in 2021, before the lane opened.', 'off', 'True to the graph, but all three years come before the lane. They show the slow growth, not the change.'),
            ('daily trips rose from about 350 in 2021 to about 500 in 2022 and then fell back to about 300 by 2024.', 'half', 'The first part matches the graph. The second does not: the line keeps rising to about 650 in 2024.', 'Trips per day'),
           ], GK, LINE, 'the growth has continued in the years since it opened', diff='medium'),
        # 8
        rq(prose('The table lists five of the buildings that have held the title of world\'s tallest. Among the first four, no building is more than 61 meters taller than the one listed before it. An architecture critic writes that the Burj Khalifa broke that pattern. It did not edge past Taipei 101, the building that held the title before it. It left that building far below: ' + BLANK,
                 fig=fig_table('Five Buildings That Have Held the Title of World\'s Tallest', ['Building', 'Year completed', 'Height (meters)'],
                               [['Empire State Building', '1931', 381], ['Sears Tower', '1974', 442], ['Petronas Towers', '1998', 452], ['Taipei 101', '2004', 508], ['Burj Khalifa', '2010', 828]],
                               note='Source: Council on Tall Buildings and Urban Habitat. Other buildings have also held the title.')),
           COMPLETE('table', 'text'), [
            ('at 508 meters, Taipei 101 is 56 meters taller than the Petronas Towers, which were completed six years before it.', 'off', 'True to the table, but it compares two earlier buildings. The sentence is about the Burj Khalifa.'),
            ('the Burj Khalifa was completed in 2010, six years after Taipei 101 and twelve years after the Petronas Towers.', 'off', 'True to the table, but it compares years. <em>Far below</em> is about height.'),
            ('at 828 meters, the Burj Khalifa is 56 meters taller than Taipei 101, the tallest building before it.', 'half', 'The height matches the table. The difference does not: 56 meters is the gap between Taipei 101 and the Petronas Towers.', 'Height (meters)'),
            ('at 828 meters, the Burj Khalifa is 320 meters taller than Taipei 101.', OK, 'The table gives 828 and 508 meters, and 828 minus 508 is 320. The earlier gaps in the table are 61, 10 and 56 meters, so 320 is far outside the pattern.', 'It left that building far below'),
           ], TK, TAB, 'It left that building far below', diff='medium'),
        # 9
        rq(prose('A student measured ten sunflowers growing in different parts of a school garden and recorded how many hours of direct sun each one received per day. She reported that the sunflowers that got more sun tended to be taller. A classmate agreed but claimed that sun alone cannot explain a sunflower\'s height, since plants that got the same amount of sun did not always grow to the same height.',
                 fig=fig_scatter('Hours of Direct Sun and Height of 10 Sunflowers',
                                 [(2, 60), (3, 80), (3, 100), (4, 100), (5, 120), (5, 140), (6, 140), (6, 160), (7, 180), (8, 180)],
                                 'Hours of direct sun per day', 'Height (centimeters)', 1, 9, 1, 40, 200, 40)),
           DESCRIBE('graph', "the classmate's claim"), [
            ('The two sunflowers that got 5 hours of sun were about 120 and 140 centimeters tall.', OK, 'Two dots are above 5 hours, one at 120 and one at 140. The sun was the same and the heights were not, which is what the classmate claims.', 'plants that got the same amount of sun did not always grow to the same height'),
            ('The sunflower that got 2 hours of sun was about 60 centimeters tall, and the one that got 8 hours was about 180.', 'off', 'True to the graph, but it compares plants that got different amounts of sun. It supports the first student\'s report, not the classmate\'s claim.'),
            ('The two sunflowers that got 6 hours of sun were both about 140 centimeters tall.', 'opp', 'One dot above 6 hours is at 140, and the other is at 160. Two plants of the same height would not support the claim in any case.', 'did not always grow to the same height'),
            ('The four sunflowers that got 6 hours of sun or more were all at least 140 centimeters tall.', 'off', 'True to the graph, but it shows how tall the plants with the most sun grew. The claim is about plants that got the same amount of sun.'),
           ], SC, SCAT, 'plants that got the same amount of sun did not always grow to the same height', diff='hard'),
        # 10
        rq(prose('Riverside Park holds one outdoor concert in each month of the summer. In 2024 the city began charging $5 for tickets to the concerts, which had been free the year before. A local reporter writes that attendance fell at all three concerts but that the size of the drop varied widely. For example, ' + BLANK,
                 fig=fig_bar('Attendance at Riverside Park Summer Concerts', ['June', 'July', 'August'],
                             [('2023', [600, 400, 800]), ('2024', [300, 350, 750])], 'People attending', 900, 100)),
           COMPLETE('graph', 'text'), [
            ('attendance at the June concert fell by half, from about 600 people in 2023 to about 300 people in 2024.', 'task', 'True to the graph, but one concert cannot show that the size of the drop varied. That takes a second concert to compare.', 'the size of the drop varied widely'),
            ('the August concert drew the largest audience of the summer in 2023 and again in 2024, about 800 and 750 people.', 'off', 'True to the graph, but it compares August with the other months. The reporter\'s point is how much each concert fell.'),
            ('attendance in June fell from about 600 people to about 300, while attendance in August fell only from about 800 to about 750.', OK, 'June lost about 300 people and August lost about 50. Two drops of such different sizes are an example of what the reporter describes.', 'the size of the drop varied widely'),
            ('attendance in June fell from about 600 people to about 300, while attendance in August rose slightly, from about 750 to about 800.', 'half', 'The first part matches the graph. The second does not: the key shows that the taller August bar, about 800, is the one for 2023.', 'attendance fell at all three concerts'),
           ], GK, BAR, 'the size of the drop varied widely', diff='medium'),
        # 11
        rq(prose('Teams in an engineering class each built a model bridge from craft sticks and glue. The teacher then hung weights from each bridge until it broke. The prize did not go to the bridge that held the most weight. It went to Bridge B, the lightest of the four, which ' + BLANK,
                 fig=fig_table('Model Bridges Built from Craft Sticks', ['Bridge', 'Mass of the bridge (grams)', 'Load held before breaking (kilograms)'],
                               [['A', 120, 18], ['B', 95, 21], ['C', 150, 24], ['D', 110, 15]])),
           COMPLETE('table', 'statement'), [
            ('had a mass of 95 grams and held 24 kilograms.', 'row', 'The 95 is in the row for Bridge B. The 24 is one row down, in the row for Bridge C.'),
            ('had a mass of 95 grams and held 21 kilograms.', OK, 'The row for Bridge B has 95 in the column for mass and 21 in the column for load.', 'It went to Bridge B'),
            ('had a mass of 21 grams and held 95 kilograms.', 'row', 'Each number is in the other column. The heads of the columns give grams for the 95 and kilograms for the 21.'),
            ('had a mass of 95 grams and held more weight than any other bridge.', 'half', 'The mass is right. The second part is not: Bridge C held the most, 24 kilograms, and the text says the prize did not go to that bridge.', 'The prize did not go to the bridge that held the most weight'),
           ], TR, TAB, 'It went to Bridge B', diff='medium'),
        # 12
        rq(prose('The American Academy of Sleep Medicine recommends that teenagers aged 13 to 18 sleep 8 to 10 hours a night. A survey of students in the Westfield school district suggests that many older students fall short of that range, and that the shortfall grows as students move up through the grades: ' + BLANK,
                 fig=fig_bar('Average Hours of Sleep on School Nights, Westfield Schools', ['6th\ngrade', '8th\ngrade', '10th\ngrade', '12th\ngrade'],
                             [('Hours', [9, 8, 7, 6])], 'Hours of sleep', 10, 2)),
           COMPLETE('graph', 'text'), [
            ('the average rises from about 6 hours in 6th grade to about 9 hours in 12th grade.', 'opp', 'Each number is attached to the other grade. The bars get shorter from left to right: about 9 hours in 6th grade and about 6 in 12th.', 'the shortfall grows as students move up through the grades'),
            ('the average is about 8 hours in 8th grade, which is inside the recommended range of 8 to 10 hours.', 'off', 'True to the graph, but a grade that meets the recommendation cannot show a shortfall, or a shortfall that grows.'),
            ('the average is about 7 hours a night in 10th grade, and it is still about 7 hours in 12th grade.', 'half', 'The first part matches the graph. The second does not: the bar for 12th grade stops at about 6.', 'Hours of sleep'),
            ('the average is about 7 hours in 10th grade and falls to only about 6 hours in 12th grade.', OK, 'Both bars are below 8 hours, so both grades fall short. The gap grows from about 1 hour in 10th grade to about 2 hours in 12th.', 'the shortfall grows as students move up through the grades'),
           ], GC, BAR, 'the shortfall grows as students move up through the grades', diff='medium'),
        # 13
        rq(prose('Researchers measured how quickly drivers in a simulator hit the brakes when the car ahead of them stopped suddenly. Each driver was tested while doing nothing else, while listening to the radio, and while talking on a phone, either handheld or hands-free. The researchers concluded that a phone conversation slows drivers in both age groups, and that keeping both hands on the wheel does little to prevent the slowing.',
                 fig=fig_table('Average Reaction Time in a Driving Simulator (Seconds)', ['Task while driving', 'Drivers aged 18 to 25', 'Drivers aged 60 to 75'],
                               [['No other task', '0.9', '1.1'], ['Listening to the radio', '1.0', '1.2'], ['Hands-free call', '1.3', '1.6'], ['Handheld call', '1.4', '1.6']])),
           DESCRIBE('table', "the researchers' conclusion"), [
            ('With no other task, the younger drivers reacted in 0.9 seconds on average, and the older drivers reacted in 1.1 seconds.', 'off', 'True to the table, but it compares the two age groups when no one is on the phone.'),
            ('On a hands-free call, the two groups averaged 1.3 and 1.6 seconds, each at least 0.4 seconds slower than with no other task.', OK, 'The younger drivers went from 0.9 to 1.3 seconds and the older drivers from 1.1 to 1.6. Both groups slowed down, and they did so on the call that leaves both hands on the wheel.', 'keeping both hands on the wheel does little to prevent the slowing'),
            ('On a handheld call, the younger drivers reacted in 1.4 seconds, half a second slower than with no other task.', 'task', 'True to the table, but it covers one age group and the handheld call. The conclusion is about both groups, and about hands-free calls too.', 'in both age groups'),
            ('On a hands-free call, both groups reacted as quickly as they did with no other task, in 0.9 and 1.1 seconds.', 'opp', 'The numbers 0.9 and 1.1 are in the row for no other task. On a hands-free call the times were 1.3 and 1.6 seconds, so both groups were slower.', 'a phone conversation slows drivers in both age groups'),
           ], TK, TAB, 'keeping both hands on the wheel does little to prevent the slowing', diff='hard'),
        # 14
        rq(prose('The town of Ashby grew slowly until a highway reached it in 1990. A local historian writes that in the decade that followed, the town grew faster than it has in any decade since. Between 1990 and 2000, she notes, the population rose from ' + BLANK,
                 fig=fig_line('Population of Ashby, 1980 to 2020', ['1980', '1990', '2000', '2010', '2020'], [('Population', [20, 25, 40, 45, 45])],
                              'Population (thousands)', 50, 10, 'Year')),
           COMPLETE('graph', 'text'), [
            ('about 25,000 people to about 40,000 people.', OK, 'The point above 1990 is halfway between 20 and 30, and the point above 2000 is at 40. The label on the axis says thousands.', 'Between 1990 and 2000'),
            ('about 25 people to about 40 people.', 'scale', 'The points are at 25 and 40, but the label on the axis says thousands. They stand for 25,000 and 40,000 people.', 'Population (thousands)'),
            ('about 20,000 people to about 25,000 people.', 'row', 'These are the points above 1980 and 1990, the decade before the highway.'),
            ('about 40,000 people to about 45,000 people.', 'row', 'These are the points above 2000 and 2010, the decade after the one the historian describes.'),
           ], GR, LINE, 'Between 1990 and 2000', diff='medium'),
        # 15
        rq(prose('A consumer magazine compared three laptops for students. Its reviewer warned readers not to assume that a lower price means giving up everything else. The cheapest of the three models is the heaviest, she wrote, but it is not the weakest on battery life: ' + BLANK,
                 fig=fig_table('Three Laptops Compared', ['Model', 'Price (dollars)', 'Battery life (hours)', 'Weight (kilograms)'],
                               [['Aero', 900, 14, '1.2'], ['Bolt', 650, 9, '1.8'], ['Core', 500, 11, '2.1']])),
           COMPLETE('table', 'text'), [
            ('the Aero costs $900 and runs for 14 hours, the longest battery life of the three models.', 'off', 'True to the table, but it is about the most expensive model. The sentence is about the cheapest one, the Core.'),
            ('the Core weighs 2.1 kilograms, while the Bolt weighs 1.8 kilograms and the Aero weighs 1.2.', 'task', 'True to the table, and it shows that the Core is the heaviest. The blank has to show the other part, its battery life.', 'it is not the weakest on battery life'),
            ('the Core costs $500 and runs for only 9 hours, while the Bolt costs $650 and runs for 11 hours.', 'row', 'The two battery lives are attached to the other models. The Core runs for 11 hours and the Bolt for 9.'),
            ('the Core costs $500 and runs for 11 hours, while the Bolt costs $650 and runs for only 9 hours.', OK, 'The Core has the lowest price, and its battery lasts 11 hours. The Bolt costs more and lasts 9, so the Core is not the weakest on battery life.', 'it is not the weakest on battery life'),
           ], TC, TAB, 'it is not the weakest on battery life', diff='medium'),
        # 16
        rq(prose('Last year, Lincoln High School offered free math tutoring. Some students attended twice a week, some attended once a week, and some did not attend, and every student took the same kind of test in the fall and in the spring. The principal concluded that students who were tutored improved more than students who were not, and that those tutored more often improved the most.',
                 fig=fig_bar('Average Math Test Scores at Lincoln High School', ['Tutored\ntwice a week', 'Tutored\nonce a week', 'Not\ntutored'],
                             [('Fall test', [60, 65, 70]), ('Spring test', [75, 70, 70])], 'Average score', 80, 10)),
           DESCRIBE('graph', "the principal's conclusion"), [
            ('Students tutored once a week gained about 15 points, and students tutored twice a week gained only about 5.', 'row', 'Each gain is attached to the other group. The group tutored twice a week rose from about 60 to about 75, a gain of about 15.'),
            ('Students tutored twice a week gained about 15 points from fall to spring, rising from about 60 to about 75.', 'task', 'True to the graph, but one group cannot show that tutored students improved more than the others, or that more tutoring went with a larger gain. That takes the other two groups.', 'those tutored more often improved the most'),
            ('Students tutored twice a week gained about 15 points, those tutored once gained about 5, and those not tutored gained none.', OK, 'The three pairs of bars show gains of about 15, 5 and 0. Both tutored groups gained and the group that was not tutored did not: that is the first part. Twice a week gained more than once a week: that is the second part.', 'those tutored more often improved the most'),
            ('In the fall, students who were not tutored averaged about 70, higher than either group of students who went on to be tutored.', 'off', 'True to the graph, but it describes where the groups started. The conclusion is about how much each group changed.'),
           ], GK, BAR, 'those tutored more often improved the most', diff='hard'),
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
        card(p('<strong>How to use this.</strong> Work each question with the method: read the labels of the table or graph, find the claim, then check each choice twice. A choice has to be true to the data and fit every part of the claim. Use <strong>Highlight</strong> to mark the claim and <strong>Cross out</strong> to remove the choices that fail a check. Click an answer to select it, and flag anything you want to revisit. When you finish, press <em>Submit &amp; Score</em>. Your score, a breakdown by skill, and the reason for each choice appear on the My Answers tab and under each question.')
             + p('The timer is optional, and it starts only when you press <em>Start timer</em>. On the SAT, the Reading and Writing section gives you 64 minutes for 54 questions, a little over a minute each. A question with a table or a graph has more to read than a grammar question, so %d minutes for these %d is a reasonable target once the method feels comfortable.' % (TIME // 60, n), 'margin-bottom:0;')),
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
        '<h3 style="%scolor:var(--green-dark);margin:18px 0 12px;">By type of display</h3><div id="placeRows"></div>'
        '<p style="font-size:13px;color:var(--text-medium);margin:10px 0 0;">Each row has only one to four questions, so read a low row as a pointer to what to review, not as a score. Reading and comparing the rows of a table are taught on the <strong>Tables</strong> tab, bar graphs, line graphs and scatterplots on the <strong>Graphs</strong> tab, and matching data to a claim on the <strong>Match the Claim</strong> tab.</p></div>' % (h3, h3),
        '<div class="card" style="border-left-color: var(--copper);"><h3 style="%scolor:var(--brown-dark);margin-bottom:6px;">How your choices missed</h3>'
        '<p style="font-size:13.5px;">On this sheet, each choice that misses carries a label. These are the labels on the choices you picked. If one label keeps coming up, that is the check to make before you choose: the table on the <strong>Game Plan</strong> tab lists a check for each one.</p>'
        '<div id="missRows"></div></div>' % h3,
        '<div class="card"><h3 style="%scolor:var(--brown-dark);margin-bottom:12px;">Answer key</h3>'
        '<p style="font-size:13.5px;">Now that you have submitted, the reason for each choice is also shown under each question on the Practice Section tab.</p>'
        '<div style="overflow-x:auto;"><table class="key-table"><thead><tr><th>#</th><th>Skill</th><th>Display</th><th>Key</th><th>You</th><th>Why</th></tr></thead><tbody id="keyBody"></tbody></table></div>'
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
             tip('Read the labels', 'Title, heads of the columns or labels on the axes, key, units. Say what one number in the table or graph stands for.')
             + tip('Find the claim', 'It is usually the sentence with the blank, or the sentence that states a conclusion. The last sentence of the text is the first place to look.')
             + tip('Name its parts', 'Which groups, which measure, which direction? A claim about two groups needs a number for each.'), 0),
        tech('Reading the Data',
             tip('Row and column', 'A cell belongs to its row and to its column. Check the head of the column each time you take a number.')
             + tip('Key before bars', 'When a graph has two colors or two lines, read the key before you read any value.')
             + tip('Between the lines', 'A bar or a point that stops halfway between two lines stands for the number halfway between them.')
             + tip('Units', 'Thousands, percent, grams, hours. The label on the axis or the head of the column tells you what the number counts.'), 1),
        tech('Choosing',
             tip('Two checks, in order', 'First: is the choice true to the data? Second: does it fit the claim? The answer passes both.')
             + tip('True is not enough', 'More than one choice usually states the data correctly. Keep going until you find the one the claim needs.')
             + tip('Both sides of a comparison', 'A claim with <em>more</em>, <em>less</em> or <em>than</em> needs both numbers, and so does a claim about a change.')
             + tip('Stay inside the data', 'A table cannot speak for a year, a group or a measure that it does not include.'), 2),
        sec(2, 'Common Mistakes and What to Check'),
        card(p('These are common mistakes on questions with a table or a graph. Review them so you know what to check when an answer seems off.')
             + tells([('Common mistake 1: stopping at the first accurate choice', 'A choice can match the table and still not be about the claim. <strong>Check:</strong> does it cover every part of the claim?'),
                      ('Common mistake 2: taking a number from the next row or column', 'The number is in the table, but it belongs to something else. <strong>Check:</strong> read the row label and the head of the column again.'),
                      ('Common mistake 3: reversing a comparison', 'Two numbers can be right and attached to each other\'s groups. <strong>Check:</strong> which bar, line or row does the key give each number to?'),
                      ('Common mistake 4: dropping the units', 'A point at 25 on an axis marked in thousands stands for 25,000. <strong>Check:</strong> read the label on the axis before you read the point.')])),
        idea('<strong>One habit to keep.</strong> Before you choose, finish this sentence in your head: <em>One number here stands for ___, and the claim is that ___.</em> Then check each choice twice.'),
    ])


# ====================================================================== EXIT TICKET
def exit_questions():
    return [
        rq(prose('A bakery wanted to know how much sugar its sandwich bread needs. Forty customers tasted three versions of the loaf without being told which was which. The baker concluded that she could cut the sugar by a third and keep nearly all of the loaf\'s appeal, but that she could not leave the sugar out.',
                 fig=fig_table('Taste Test of Three Versions of a Sandwich Loaf', ['Version', 'Sugar per loaf (grams)', 'Tasters who liked it (out of 40)'],
                               [['Original', 30, 35], ['Less sugar', 20, 34], ['No sugar', 0, 18]])),
           DESCRIBE('table', "the baker's conclusion"), [
            ('The original version has 30 grams of sugar in each loaf, and 35 of the 40 tasters said that they liked it.', 'off', 'True to the table, but it describes the original loaf alone. The conclusion is about what happens when sugar is taken out.'),
            ('The loaf with 20 grams was liked by 34 tasters, one fewer than the original, and the loaf with no sugar by only 18.', OK, 'From 30 grams to 20 is a cut of a third, and 34 tasters is nearly as many as 35. With no sugar, the number falls to 18. Both parts of the conclusion are covered.', 'she could not leave the sugar out'),
            ('The loaf with 20 grams of sugar was liked by 34 of the 40 tasters, only one fewer than liked the original loaf.', 'task', 'True to the table, and it supports the first part. It says nothing about leaving the sugar out.', 'she could not leave the sugar out'),
            ('The loaf with no sugar was liked by 34 of the 40 tasters, nearly as many as the 35 tasters who liked the original loaf.', 'row', 'The 34 is in the row for the loaf with 20 grams of sugar. The loaf with no sugar was liked by 18 tasters.'),
           ], TK, TAB, 'she could not leave the sugar out', diff='medium'),
        rq(prose('Seed packets for lettuce often advise planting in early spring or in fall. Students in a botany class tested the reason behind that advice. They kept trays of 50 lettuce seeds at five temperatures and counted how many seeds had sprouted after a week. Their results suggest that lettuce seeds sprout best in mild conditions and poorly in heat: ' + BLANK,
                 fig=fig_bar('Lettuce Seeds That Sprouted Within a Week (Out of 50)', ['10°C', '15°C', '20°C', '25°C', '30°C'],
                             [('Seeds', [25, 40, 45, 35, 10])], 'Seeds that sprouted', 50, 10, 'Temperature')),
           COMPLETE('graph', 'text'), [
            ('about 25 of the 50 seeds sprouted at 10°C, which was the coolest of the five temperatures.', 'off', 'True to the graph, but the claim is about mild conditions and heat. This is the coldest tray.'),
            ('about 45 of the 50 seeds sprouted at 20°C, more than sprouted at any of the other temperatures.', 'task', 'True to the graph, and it shows that mild conditions are best. It leaves out the second part, what happens in heat.', 'poorly in heat'),
            ('about 45 seeds sprouted at 30°C, but only about 10 sprouted at 20°C.', 'row', 'Each number is attached to the other bar. The tallest bar is at 20°C, and the shortest is at 30°C.'),
            ('about 45 seeds sprouted at 20°C, but only about 10 sprouted at 30°C.', OK, 'The bar at 20°C is the tallest, about 45, and the bar at 30°C is the shortest, about 10. That covers mild conditions and heat.', 'sprout best in mild conditions and poorly in heat'),
           ], GK, BAR, 'sprout best in mild conditions and poorly in heat', diff='medium'),
        rq(prose('A technology reviewer charged two phones fully and then ran the same video call on both of them for four hours. Both batteries drained steadily, she reported, but not at the same rate: ' + BLANK,
                 fig=fig_line('Battery Charge of Two Phones During a Video Call', ['0', '1', '2', '3', '4'],
                              [('Phone A', [100, 90, 80, 70, 60]), ('Phone B', [100, 80, 60, 40, 20])], 'Charge (percent)', 100, 20, 'Hours into the call', shared_ok=True)),
           COMPLETE('graph', 'text'), [
            ('Phone B\'s charge fell by about 20 percentage points each hour, twice as fast as Phone A\'s.', OK, 'The line for Phone B falls from 100 to 80 in the first hour and by the same amount each hour after. The line for Phone A falls by about 10 each hour.', 'not at the same rate'),
            ('both phones started the call at 100 percent, and both had less charge one hour into the call.', 'off', 'True to the graph, but it shows only that both phones drained. It does not compare how fast.'),
            ('Phone A\'s charge fell by about 20 percentage points each hour, twice as fast as Phone B\'s.', 'row', 'Each rate is attached to the other line. The key shows that the steeper line is Phone B.'),
            ('after four hours, Phone A was still at about 60 percent, and Phone B had no charge left at all.', 'half', 'The first part matches the graph. The second does not: the line for Phone B ends at about 20 percent.', 'Charge (percent)'),
           ], GC, LINE, 'not at the same rate', diff='medium'),
        rq(prose('A guidebook to Granite Peak Park warns hikers not to judge a trail by its length alone. How long a hike takes, the guide explains, depends heavily on how much climbing the trail involves. The park\'s own figures bear this out: ' + BLANK,
                 fig=fig_table('Four Trails at Granite Peak Park', ['Trail', 'Length (miles)', 'Climb (feet)', 'Typical time (hours)'],
                               [['Lakeside', 2, 100, '1.0'], ['Ridge', 4, 1200, '3.0'], ['Meadow', 6, 300, '2.5'], ['Summit', 3, 1800, '3.5']])),
           COMPLETE('table', 'text'), [
            ('the Lakeside Trail is the shortest of the four, at 2 miles, and it takes the least time, about 1.0 hour.', 'off', 'True to the table, but here the shortest trail is also the quickest. It gives no reason to look past length.'),
            ('the Meadow Trail is the longest of the four, at 6 miles, and it takes the most time, about 3.5 hours.', 'row', 'The 3.5 is in the row for the Summit Trail. The Meadow Trail takes about 2.5 hours.'),
            ('the Summit Trail is half as long as the Meadow Trail, but it climbs 1,800 feet and takes an hour longer.', OK, 'The Summit Trail is 3 miles and the Meadow Trail is 6. The shorter trail climbs 1,800 feet against 300 and takes 3.5 hours against 2.5. Length alone would have predicted the reverse.', 'depends heavily on how much climbing the trail involves'),
            ('the Summit Trail climbs 1,800 feet, the most of the four, and the Ridge Trail is next at 1,200 feet.', 'task', 'True to the table, but it gives only the climbs. Without the lengths and the times, it cannot show what the climbing does.', 'How long a hike takes'),
           ], TC, TAB, 'depends heavily on how much climbing the trail involves', diff='medium'),
    ]


def tab_exit():
    h3 = "font-family:'Switzer','Space Grotesk',sans-serif; color:var(--brown-dark); margin-bottom:8px;"
    E = exit_questions()
    return ''.join([
        sec(1, 'Exit Ticket'),
        card(p('Four questions to check the main ideas of this sheet. Each one takes your first answer, then shows the reason.', 'margin-bottom:0;')),
        ''.join(rexit(i + 1, q) for i, q in enumerate(E)),
        card('<h3 style="%s">Your Key Takeaway</h3>' % h3
             + p('Write one sentence you can use the next time a question comes with a table or a graph. Make it an if-then. (Shape: "If a question comes with a table or a graph, I ___ before I read the choices.")', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<textarea class="rule-write" id="ruleBox" placeholder="My takeaway:" oninput="saveRule()"></textarea>'
               '<div style="margin-top:10px; display:flex; gap:10px; align-items:center;"><button class="btn btn-gold" onclick="copyRule()">Copy takeaway</button>'
               '<span id="ruleStatus" style="font-size:12.5px; color:var(--green-light); font-weight:600; opacity:0; transition:opacity 0.3s;">saved &#10003;</span></div>'),
        card('<h3 style="%s">Send your results to your tutor</h3>' % h3
             + p('Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, download the results file and text or email it, or copy a short summary into a message.', 'font-size:14px; color:var(--text-medium); margin-bottom:10px;')
             + '<button class="btn btn-gold" onclick="if (typeof rkgOpen === &quot;function&quot;) rkgOpen();">&#8681; Download results for your tutor</button>', style='border-left-color: var(--green-light);'),
        card('<h3 style="%s">Where to go next</h3>' % h3
             + p('To review evidence in words, such as findings and quotations, go back to ' + ext(R5, 'SAT Reading 5: Textual Evidence'), 'font-size:14px;')
             + p('To review what a text does and how it is put together, go back to ' + ext(R4, 'SAT Reading 4: Text Structure and Purpose'), 'font-size:14px;')
             + p('For mixed practice across reading skills, try ' + ext(R2, 'SAT Reading 2: Three Strategies, Mixed Review'), 'font-size:14px;')
             + p('<strong>Bluebook</strong> uses the same interface you will see on test day and offers official full-length practice tests. This sheet builds the strategies; Bluebook is where you meet the real questions. ' + ext('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'Open Bluebook practice'), 'font-size:14px; margin-bottom:0;'), style='border-left-color:#8B5E3C;'),
    ])


def build_tabs():
    Q = practice_questions()
    tabs = {
        'gameplan': tab_gameplan(), 'tables': tab_tables(), 'graphs': tab_graphs(), 'claim': tab_claim(),
        'skill': tab_skill(), 'practice': tab_practice(Q), 'score': tab_score(len(Q)), 'tips': tab_tips(), 'exit': tab_exit(),
    }
    key = [{'n': i + 1, 'ans': q['ans'], 'skill': q['skill'], 'place': q['kind'], 'L': 'ABCD'} for i, q in enumerate(Q)]
    return tabs, key
