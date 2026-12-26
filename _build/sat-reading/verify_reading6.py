#!/usr/bin/env python3
"""Answer, data and tag checker for SAT Reading 6: Quantitative Evidence.

Usage:  python3 verify_reading6.py <built html> reading6_items.json [--planted]

The checker has its own answer key, its own skill tag for every question and its own copy of every table and graph,
typed here by hand and never read from the content file. It checks the items file the build writes and then the
built page (what a student's browser will actually show and score against). With --planted it damages copies of the
items and of the page in many small ways and confirms that each one is reported. It needs only the Python standard
library.

Rules this sheet adds to the ones in verify_reading3.py to verify_reading5.py:
- every question has a table or a graph, and its title, labels and numbers equal this checker's copy;
- every choice has a truth test here: a short expression over this checker's copy of the data that says what the
  choice claims. Every number in the choice has to be in its expression, so the expression cannot drift away from
  the words. The answer has to be true to the data; so does a choice labelled "on the topic, off the claim" or "half
  of what the question asks"; a choice labelled "read a different row", "missed the scale" or "half right" must not be;
- the question is one of the two forms College Board uses (complete the text, or data that support a conclusion),
  it names a table exactly when the display is a table, a "complete" text ends in the blank, and a conclusion that
  the question names is a word of the text;
- the skill goes with the display (table, bar or line graph, scatterplot); a question that is more than reading a
  value has a choice that is true to the data and misses the claim, and every question has a choice that is not
  true to the data;
- a value on a graph is on a line of the grid or halfway between two lines, so a student can read it;
- on the page, every bar, point and cell is where this checker's data put it: the height of each bar and the place
  of each point are read back against the labels of the axis, the way a student reads them;
- mistake ids are the ids of the library's mistake list (diagnostic-platform/mistakes.json), types "text" and "data".
"""
import copy, html as H, json, re, sys
from collections import Counter

# ------------------------------------------------------------------ this checker's own key and tags
PRACTICE = 'CADBACBDACBDBADC'
EXIT = 'BDAC'
LESSON = {'Tables, worked example': 'B', 'Tables, Try It 1': 'A', 'Tables, Try It 2': 'C',
          'Graphs, worked example': 'D', 'Graphs, Try It 1': 'B', 'Graphs, Try It 2': 'C',
          'Claim, worked example': 'A', 'Claim, Try It 1': 'D', 'Claim, Try It 2': 'B'}
TR, TC, TK = 'quant-table-read-value', 'quant-table-compare', 'quant-table-complete-claim'
GR, GC, GK = 'quant-graph-read-value', 'quant-graph-compare-trend', 'quant-graph-complete-claim'
SC = 'quant-scatter-evidence'
SKILL_IDS = {TR, TC, TK, GR, GC, GK, SC}       # the 7 ids under "coe-quant" in the skills map
READ_VALUE = {TR, GR}
SKILL_FIGS = {TR: {'table'}, TC: {'table'}, TK: {'table'}, GR: {'bar', 'line'}, GC: {'bar', 'line'}, GK: {'bar', 'line'}, SC: {'scatter'}}
PRACTICE_SKILL = [TR, GR, TK, GC, GK, TC, GK, TK, SC, GK, TR, GC, TK, GR, TC, GK]
EXIT_SKILL = [TK, GK, GC, TC]
LESSON_SKILL = {'Tables, worked example': TR, 'Tables, Try It 1': TC, 'Tables, Try It 2': TC,
                'Graphs, worked example': GR, 'Graphs, Try It 1': GC, 'Graphs, Try It 2': SC,
                'Claim, worked example': TK, 'Claim, Try It 1': GK, 'Claim, Try It 2': TK}
KIND_OF = {'table': 'Table', 'bar': 'Bar graph', 'line': 'Line graph', 'scatter': 'Scatterplot'}
KINDS = set(KIND_OF.values())
STEM_COMPLETE = re.compile(r'^Which choice most effectively uses data from the (table|graph) to complete the (statement|text)\?$')
STEM_DESCRIBE = re.compile(r'^Which choice best describes data from the (table|graph) that support (.+)\?$')
BLANK = '______'
CLAIM_WORDS = {'conclusion': 'conclu', 'claim': 'claim', 'prediction': 'predict', 'hypothesis': 'hypothes'}
OFF, TASK = 'text.off-claim', 'text.half-the-task'
ROW, SCALE, HALF, OPP, STRONGT = 'data.other-row-or-column', 'data.scale-missed', 'text.half-right', 'text.reversed', 'text.too-strong'
MISTAKE_IDS = {'text.too-narrow', 'text.too-broad', 'text.not-in-text', OPP, STRONGT, HALF, 'text.same-words',
               'text.not-the-answer', 'text.outside-knowledge', OFF, TASK, ROW, SCALE}
MUST_BE_TRUE = {'ok', OFF, TASK}          # the choice has to state the data correctly
MUST_BE_FALSE = {ROW, SCALE, HALF}        # the choice has to misstate the data
NEEDS_CITE = {OPP, HALF, TASK, SCALE}     # the reason has to point to words in the text or the display
STRONG = re.compile(r'\b(all|always|never|every|only|none|no|proved|proves|prove|must|entirely|completely|impossible|certain|will)\b', re.I)
DIFFICULTY = {'easy', 'medium', 'hard'}
# subjects of earlier sheets in the library; a text here should not reuse one
USED_BEFORE = ['plastic-eating', 'sea otter', 'cholera', 'bumblebee', "L'Anse aux Meadows", 'Sylvia Earle', 'quipu', 'Rachel Carson', 'Diego Rivera',
               'Eiffel', 'Voyager', 'Maya Lin', 'Mary Anning', 'Harriet Quimby', 'Ramanujan', 'Goodall', 'Dead Sea Scrolls', 'Nightingale', 'Mendeleev',
               'Tutankhamun', 'Golden Gate', 'saffron', 'Mount Erebus',
               'slime mold', 'G\u00f6bekli', 'Lehmann', 'flytrap', 'Rosetta', 'leafcutter', 'Greenland shark', 'Pony Express', 'Asawa', 'Mozart', 'Hokusai',
               'Iyengar', 'H\u014dk\u016ble', 'Roman harbor', 'Hardin', 'Nicaragua', 'gecko', 'Mercator', 'saguaro', 'octopus', 'yogurt', 'hummingbird',
               'Brookfield', 'sourdough', 'flamingo', 'marathon',
               'shipping container', 'Great Wall', 'Cranford', 'Labov', 'Eratosthenes', 'tulip', 'dung beetle', 'Mischel', 'bowerbird', 'Stradivari',
               'Sequoyah', 'Kaufmann', 'Jane Jacobs', 'longitude', 'Bentley', 'Vienna', 'peppered moth', 'Penny Post',
               'tardigrade', 'Tharp', 'Braille', 'waggle', 'goldfish', 'sandwich shop', 'axolotl', 'cuttlefish', 'lyrebird', 'monarch', 'Erie Canal', 'Antikythera',
               'Lamarr', 'Bessie Coleman', 'kintsugi', 'tree ring', 'Douglass', 'continental drift', 'echolocat', 'time zone',
               # SAT Reading 5
               'archerfish', 'godwit', 'Reiniger', 'Vesuvius', 'Francesco Redi', 'Kuuk', 'Loftus', 'Nellie Bly', 'Heyerdahl', 'Monet', 'Chaser', 'Galton', 'Rapa Nui',
               'pitcher plant', 'Latan', 'Jacob Lawrence', 'minimum wage', 'tree shrew', 'Mill Street', 'night heron']
LINKS = {'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-5-Textual-Evidence.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html',
         'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html',
         'https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'https://learningcurvecollective.com'}
FOOTER = 'Every other table and graph is made up for practice.'


# ------------------------------------------------------------------ this checker's own copy of every table and graph
def T(title, heads, keys, rows, note=''):
    """A table. `keys` are this checker's short names for the columns after the first, used in the truth tests."""
    return {'type': 'table', 'title': title, 'heads': heads, 'keys': keys, 'rows': rows, 'note': note}


def B(title, cats, series, ylabel, ymax, step, xlabel=''):
    """A bar graph. `series` is [(name on the key, short name, values)]."""
    return {'type': 'bar', 'title': title, 'cats': cats, 'series': series, 'ylabel': ylabel, 'xlabel': xlabel, 'ymin': 0, 'ymax': ymax, 'step': step}


def L(title, xs, series, ylabel, ymax, step, xlabel, ymin=0):
    return {'type': 'line', 'title': title, 'xs': xs, 'series': series, 'ylabel': ylabel, 'xlabel': xlabel, 'ymin': ymin, 'ymax': ymax, 'step': step}


def S(title, points, xlabel, ylabel, xr, yr):
    return {'type': 'scatter', 'title': title, 'points': points, 'xlabel': xlabel, 'ylabel': ylabel, 'xr': xr, 'yr': yr}


FIGS = {
    'soil': T('Soil Moisture at Root Depth (Percent)', ['Bed watered at', '1 hour after watering', '8 hours after watering'], ['h1', 'h8'],
              [['7 a.m.', 36, 30], ['Noon', 36, 15], ['9 p.m.', 36, 33]]),
    'planets': T('Five Planets of the Solar System', ['Planet', 'Average distance from the Sun (AU)', 'Time to orbit the Sun (Earth years)'], ['dist', 'time'],
                 [['Mercury', '0.39', '0.24'], ['Venus', '0.72', '0.62'], ['Earth', '1.00', '1.00'], ['Mars', '1.52', '1.88'], ['Jupiter', '5.20', '11.86']],
                 'One AU is the average distance from Earth to the Sun.'),
    'mohs': T('Hardness of Six Minerals on the Mohs Scale', ['Mineral', 'Hardness'], ['hard'],
              [['Gypsum', 2], ['Calcite', 3], ['Fluorite', 4], ['Apatite', 5], ['Quartz', 7], ['Topaz', 8]]),
    'planes': T('Paper Airplane Test Flights (Average of 10 Throws)', ['Design', 'Distance (meters)', 'Time in the air (seconds)'], ['dist', 'time'],
                [['Dart', 12, '2.1'], ['Glider', 8, '4.6'], ['Stunt', 5, '3.0'], ['Wide wing', 7, '5.2']]),
    'bus': B('Average Weekly Riders on Three Bus Routes', ['Route 4', 'Route 9', 'Route 12'],
             [('Before the fare cut', 'before', [400, 250, 300]), ('After the fare cut', 'after', [450, 400, 300])], 'Riders', 500, 100),
    'boil': L('Boiling Point of Water at Four Elevations', ['0', '1,500', '3,000', '4,500'], [('Boiling point', 'bp', [100, 95, 90, 85])],
              'Boiling point (\u00b0C)', 100, 5, 'Elevation above sea level (meters)', ymin=80),
    'sleep': S('Hours of Sleep and Memory Test Scores of 12 Students',
               [(5, 8), (6, 10), (6, 12), (7, 10), (7, 12), (7, 14), (8, 12), (8, 14), (8, 16), (9, 16), (9, 18), (10, 17)],
               'Hours of sleep the night before', 'Score (out of 20)', (4, 11, 1), (0, 20, 2)),
    'people': T("Year the World's Population Reached Each Billion", ['Population', 'Year reached', 'Years since the billion before'], ['year', 'gap'],
                [['2 billion', '1927', 123], ['3 billion', '1960', 33], ['4 billion', '1974', 14], ['5 billion', '1987', 13],
                 ['6 billion', '1999', 12], ['7 billion', '2011', 12], ['8 billion', '2022', 11]], 'Source: United Nations estimates.'),
    'radish': B('Average Height of Radish Seedlings After 14 Days', ['White light', 'Blue light', 'Red light', 'Green light'],
                [('Height', 'h', [9, 7, 6, 2])], 'Height (centimeters)', 10, 2),
    'school': T('How Students at Lakeview High Get to School (Percent of Each Grade)', ['Grade', 'Bus', 'Car', 'Walk or bike'], ['bus', 'car', 'walk'],
                [['9th', 55, 25, 20], ['10th', 50, 30, 20], ['11th', 35, 45, 20], ['12th', 20, 60, 20]]),
    'garden': T('Tomato Beds in a Community Garden', ['Bed', 'Plants', 'Harvest (kilograms)', 'Sun per day (hours)'], ['plants', 'harvest', 'sun'],
                [['Bed 1', 6, 18, 8], ['Bed 2', 6, 12, 5], ['Bed 3', 8, 20, 7], ['Bed 4', 4, 14, 8], ['Bed 5', 6, 9, 4]]),
    'typing': B('Average Typing Speed Before and After Four Weeks', ['Daily practice', 'Weekly practice', 'No practice'],
                [('Before', 'before', [30, 30, 30]), ('After four weeks', 'after', [45, 35, 30])], 'Words per minute', 50, 10),
    'books': L('Books Checked Out at Two Library Branches', ['2019', '2020', '2021', '2022', '2023', '2024'],
               [('Central', 'central', [8, 8, 9, 10, 11, 12]), ('Eastside', 'east', [6, 7, 7, 6, 5, 4])], 'Books (thousands)', 14, 2, 'Year'),
    'stand': S('Daily High Temperature and Cups of Lemonade Sold on 10 Days',
               [(60, 10), (65, 20), (70, 20), (75, 30), (80, 40), (80, 50), (85, 50), (90, 60), (95, 60), (95, 70)],
               'High temperature (\u00b0F)', 'Cups sold', (50, 100, 10), (0, 80, 20)),
    'mayfly': T('Water Temperature and Mayfly Larvae at Five Stream Sites', ['Site', 'Water temperature (\u00b0C)', 'Mayfly larvae counted'], ['temp', 'larvae'],
                [['A', 11, 64], ['B', 13, 58], ['C', 16, 41], ['D', 19, 22], ['E', 22, 9]]),
    'recycle': L('Households That Recycle in Three Neighborhoods', ['2020', '2021', '2022', '2023', '2024'],
                 [('Northside', 'north', [30, 35, 45, 50, 60]), ('Riverside', 'river', [50, 50, 50, 55, 55]), ('Hilltop', 'hill', [40, 40, 30, 30, 25])],
                 'Percent of households', 70, 10, 'Year'),
    'lights': T('Three Flashlights Tested by a Hiking Club', ['Flashlight', 'Price (dollars)', 'Battery life (hours)'], ['price', 'life'],
                [['Brightline', 10, 8], ['Volta', 12, 5], ['Ember', 9, 7]]),
    'feeders': B('Birds Counted at Four Feeders in One Hour', ['Sunflower seeds', 'Millet', 'Cracked corn', 'Mixed seed'], [('Birds', 'n', [14, 8, 4, 10])], 'Birds', 16, 4),
    'clubs': T('Club Sign-Ups at Oak Hill School', ['Club', '2022', '2023', '2024'], ['2022', '2023', '2024'],
               [['Chess', 18, 22, 31], ['Robotics', 25, 24, 26], ['Drama', 30, 21, 19], ['Garden', 12, 15, 14]]),
    'ice': B('Time for an Ice Cube to Melt, by Wrapping', ['No wrapping', 'Foil', 'Paper towel', 'Bubble wrap', 'Wool sock'],
             [('Time', 't', [20, 25, 40, 55, 65])], 'Time to melt (minutes)', 70, 10),
    'fert': T('Tomatoes Harvested at Five Levels of Fertilizer', ['Fertilizer each week (grams per plant)', 'Average number of tomatoes per plant'], ['n'],
              [[0, 14], [2, 19], [4, 23], [6, 21], [8, 15]]),
    'markets': L("Vendors at Millbrook's Two Farmers' Markets", ['2019', '2020', '2021', '2022', '2023', '2024'],
                 [('Saturday market', 'sat', [20, 25, 30, 30, 35, 40]), ('Wednesday market', 'wed', [20, 20, 20, 15, 15, 10])], 'Number of vendors', 50, 10, 'Year'),
    'recall': B('Average Number of Words Recalled (Out of 20)', ['Silence', 'Instrumental music', 'Music with lyrics'],
                [('Right after studying', 'first', [14, 14, 10]), ('One week later', 'week', [8, 8, 6])], 'Words recalled', 16, 4),
    'metals': T('Melting Points of Seven Metals', ['Metal', 'Melting point (\u00b0C)'], ['mp'],
                [['Tin', 232], ['Lead', 327], ['Aluminum', 660], ['Silver', 962], ['Gold', 1064], ['Copper', 1085], ['Iron', 1538]]),
    'bikes': L('Average Daily Bicycle Trips on Harbor Street', ['2019', '2020', '2021', '2022', '2023', '2024'],
               [('Trips', 'trips', [300, 300, 350, 500, 600, 650])], 'Trips per day', 700, 100, 'Year'),
    'tall': T("Five Buildings That Have Held the Title of World's Tallest", ['Building', 'Year completed', 'Height (meters)'], ['year', 'height'],
              [['Empire State Building', '1931', 381], ['Sears Tower', '1974', 442], ['Petronas Towers', '1998', 452], ['Taipei 101', '2004', 508], ['Burj Khalifa', '2010', 828]],
              note='Source: Council on Tall Buildings and Urban Habitat. Other buildings have also held the title.'),
    'sunflower': S('Hours of Direct Sun and Height of 10 Sunflowers',
                   [(2, 60), (3, 80), (3, 100), (4, 100), (5, 120), (5, 140), (6, 140), (6, 160), (7, 180), (8, 180)],
                   'Hours of direct sun per day', 'Height (centimeters)', (1, 9, 1), (40, 200, 40)),
    'concerts': B('Attendance at Riverside Park Summer Concerts', ['June', 'July', 'August'],
                  [('2023', '2023', [600, 400, 800]), ('2024', '2024', [300, 350, 750])], 'People attending', 900, 100),
    'bridges': T('Model Bridges Built from Craft Sticks', ['Bridge', 'Mass of the bridge (grams)', 'Load held before breaking (kilograms)'], ['mass', 'load'],
                 [['A', 120, 18], ['B', 95, 21], ['C', 150, 24], ['D', 110, 15]]),
    'grades': B('Average Hours of Sleep on School Nights, Westfield Schools', ['6th grade', '8th grade', '10th grade', '12th grade'],
                [('Hours', 'h', [9, 8, 7, 6])], 'Hours of sleep', 10, 2),
    'driving': T('Average Reaction Time in a Driving Simulator (Seconds)', ['Task while driving', 'Drivers aged 18 to 25', 'Drivers aged 60 to 75'], ['young', 'old'],
                 [['No other task', '0.9', '1.1'], ['Listening to the radio', '1.0', '1.2'], ['Hands-free call', '1.3', '1.6'], ['Handheld call', '1.4', '1.6']]),
    'ashby': L('Population of Ashby, 1980 to 2020', ['1980', '1990', '2000', '2010', '2020'], [('Population', 'pop', [20, 25, 40, 45, 45])],
               'Population (thousands)', 50, 10, 'Year'),
    'laptops': T('Three Laptops Compared', ['Model', 'Price (dollars)', 'Battery life (hours)', 'Weight (kilograms)'], ['price', 'battery', 'weight'],
                 [['Aero', 900, 14, '1.2'], ['Bolt', 650, 9, '1.8'], ['Core', 500, 11, '2.1']]),
    'tutoring': B('Average Math Test Scores at Lincoln High School', ['Tutored twice a week', 'Tutored once a week', 'Not tutored'],
                  [('Fall test', 'fall', [60, 65, 70]), ('Spring test', 'spring', [75, 70, 70])], 'Average score', 80, 10),
    'bread': T('Taste Test of Three Versions of a Sandwich Loaf', ['Version', 'Sugar per loaf (grams)', 'Tasters who liked it (out of 40)'], ['sugar', 'liked'],
               [['Original', 30, 35], ['Less sugar', 20, 34], ['No sugar', 0, 18]]),
    'lettuce': B('Lettuce Seeds That Sprouted Within a Week (Out of 50)', ['10\u00b0C', '15\u00b0C', '20\u00b0C', '25\u00b0C', '30\u00b0C'],
                 [('Seeds', 'n', [25, 40, 45, 35, 10])], 'Seeds that sprouted', 50, 10, 'Temperature'),
    'phones': L('Battery Charge of Two Phones During a Video Call', ['0', '1', '2', '3', '4'],
                [('Phone A', 'A', [100, 90, 80, 70, 60]), ('Phone B', 'B', [100, 80, 60, 40, 20])], 'Charge (percent)', 100, 20, 'Hours into the call'),
    'trails': T('Four Trails at Granite Peak Park', ['Trail', 'Length (miles)', 'Climb (feet)', 'Typical time (hours)'], ['len', 'climb', 'time'],
                [['Lakeside', 2, 100, '1.0'], ['Ridge', 4, 1200, '3.0'], ['Meadow', 6, 300, '2.5'], ['Summit', 3, 1800, '3.5']]),
}
# the display of each question, and the truth test of each choice in order A to D
Q = {
    'Tables, worked example': ('planets', ["d['Mars']['time'] == 1.52", "d['Mars']['time'] == 1.88 and 1.5 < d['Mars']['time'] / d['Earth']['time'] < 2",
                                           "d['Mars']['time'] == 0.62", "d['Mars']['time'] == 1.88 and 1.88 == max(col('time'))"]),
    'Tables, Try It 1': ('mohs', ["d['Fluorite']['hard'] == 4 and d['Calcite']['hard'] == 3 and d['Quartz']['hard'] == 7 and 4 > 3 and not 4 > 7",
                                  "d['Fluorite']['hard'] == 4 and d['Quartz']['hard'] == 7 and d['Calcite']['hard'] == 3 and 4 > 7 and not 4 > 3",
                                  "d['Quartz']['hard'] == 7 and d['Topaz']['hard'] == 8 and sorted(col('hard'))[-2:] == [d['Quartz']['hard'], d['Topaz']['hard']] and d['Gypsum']['hard'] == min(col('hard'))",
                                  "d['Fluorite']['hard'] == 4 and d['Calcite']['hard'] == 3 and d['Quartz']['hard'] == 2"]),
    'Tables, Try It 2': ('planes', ["d['Wide wing']['time'] == 5.2 == max(col('time')) and d['Glider']['time'] == 4.6 == sorted(col('time'))[-2]",
                                    "d['Stunt']['dist'] == 5 == min(col('dist')) and d['Stunt']['time'] == 3.0",
                                    "d['Dart']['dist'] == 12 == max(col('dist')) and d['Dart']['time'] == 2.1 == min(col('time'))",
                                    "d['Dart']['dist'] == 12 == max(col('dist')) and d['Dart']['time'] == 5.2"]),
    'Graphs, worked example': ('bus', ["d['Route 9']['before'] == 400 and d['Route 9']['after'] == 450", "d['Route 9']['before'] == 400 and d['Route 9']['after'] == 250",
                                       "d['Route 9']['before'] == 300 == d['Route 9']['after']", "d['Route 9']['before'] == 250 and d['Route 9']['after'] == 400"]),
    'Graphs, Try It 1': ('boil', ["len(d) == 4 and list(d)[0] == '0' and list(d)[-1] == '4,500'", "d['0'] == 100 and d['3,000'] == 90",
                                  "d['0'] == 90 and d['3,000'] == 100", "d['1,500'] == 95 and d['4,500'] == 95"]),
    'Graphs, Try It 2': ('sleep', ["len(pts) == 12", "max(x for x, y in pts) == 10 and ys(10) == [18] and '20' in ylabel",
                                   "all(y >= 16 for x, y in pts if x >= 9) and all(y <= 12 for x, y in pts if x <= 6)", "ys(8) == [12, 14, 16]"]),
    'Claim, worked example': ('people', ["d['2 billion']['gap'] == 123 and d['3 billion']['gap'] == 33 and all(11 <= d[r]['gap'] <= 14 for r in list(d)[2:])",
                                         "d['2 billion']['year'] == 1927 and d['8 billion']['year'] == 2022 and 8 - 2 == 6 and 2022 - 1927 == 95",
                                         "d['3 billion']['gap'] == 33 and d['2 billion']['gap'] - 33 == 90",
                                         "all(d[b]['gap'] > d[a]['gap'] for a, b in zip(list(d)[2:], list(d)[3:])) and d['4 billion']['gap'] == 11 and d['8 billion']['gap'] == 14"]),
    'Claim, Try It 1': ('radish', ["d['White light'] == 9 == max(d.values())", "d['Green light'] == 2 and '14 Days' in title",
                                   "d['Green light'] == 7 and d['Blue light'] == 2", "d['Blue light'] == 7 and d['Red light'] == 6 and d['Green light'] == 2"]),
    'Claim, Try It 2': ('school', ["d['12th']['car'] == 60 == 3 * d['12th']['bus']",
                                   "d['9th']['bus'] == 55 and d['12th']['bus'] == 20 and d['9th']['car'] == 25 and d['12th']['car'] == 60 and set(col('walk')) == {20}",
                                   "d['9th']['bus'] == 55 and d['12th']['bus'] == 20 and d['9th']['car'] == 25 and d['12th']['car'] == 60 and d['12th']['walk'] == 0",
                                   "d['9th']['car'] == 60 and d['12th']['car'] == 25 and d['9th']['bus'] == 20 and d['12th']['bus'] == 55 and set(col('walk')) == {20}"]),
    'practice Q1': ('clubs', ["d['Chess']['2022'] == 25 and d['Chess']['2024'] == 26", "d['Chess']['2022'] == 18 and d['Chess']['2024'] == 22",
                              "d['Chess']['2022'] == 18 and d['Chess']['2024'] == 31", "d['Chess']['2022'] == 30 and d['Chess']['2024'] == 19"]),
    'practice Q2': ('ice', ["d['Foil'] == 25 and 25 - d['No wrapping'] == 5", "d['Foil'] == 40", "d['Foil'] == 20 == d['No wrapping']", "d['Foil'] == 65 == max(d.values())"]),
    'practice Q3': ('fert', ["d['2']['n'] == 19 and d['0']['n'] == 14", "d['8']['n'] == 23 == max(col('n'))", "list(d) == ['0', '2', '4', '6', '8']",
                             "d['0']['n'] == 14 and d['4']['n'] == 23 and d['8']['n'] == 15 and d['0']['n'] < d['4']['n'] > d['8']['n']"]),
    'practice Q4': ('markets', ["d['wed']['2024'] == 40 and d['sat']['2024'] == 10", "d['sat']['2024'] == 40 > d['sat']['2019'] and d['wed']['2024'] == 10 < d['wed']['2019']",
                                "d['sat']['2019'] == 20 == d['wed']['2019'] and d['wed']['2021'] == 20", "d['sat']['2024'] == 40 and d['wed']['2024'] == 20"]),
    'practice Q5': ('recall', ["all(d['Instrumental music'][k] == d['Silence'][k] > d['Music with lyrics'][k] for k in ('first', 'week'))",
                               "d['Music with lyrics']['first'] == 10 < 14 == d['Silence']['first']", "all(d[c]['week'] < d[c]['first'] for c in d)",
                               "d['Instrumental music']['first'] == 10 < 14 == d['Silence']['first']"]),
    'practice Q6': ('metals', ["d['Tin']['mp'] == 232 and d['Lead']['mp'] == 327 and [m for m in d if d[m]['mp'] < 1100] == ['Tin', 'Lead']",
                               "d['Iron']['mp'] == 1085 < 1100 and d['Copper']['mp'] == 1538 > 1100", "d['Copper']['mp'] == 1085 < 1100 and d['Iron']['mp'] == 1538 > 1100",
                               "d['Gold']['mp'] == 1064 < 1100 and d['Silver']['mp'] == 962 < 1100"]),
    'practice Q7': ('bikes', ["d['2021'] == 350 and d['2022'] == 500", "d['2021'] == 350 and d['2022'] == 500 and d['2024'] == 650",
                              "d['2019'] == 300 == d['2020'] and d['2021'] == 350", "d['2021'] == 350 and d['2022'] == 500 and d['2024'] == 300"]),
    'practice Q8': ('tall', ["d['Taipei 101']['height'] == 508 and 508 - d['Petronas Towers']['height'] == 56 and d['Taipei 101']['year'] - d['Petronas Towers']['year'] == 6",
                             "d['Burj Khalifa']['year'] == 2010 and 2010 - d['Taipei 101']['year'] == 6 and 2010 - d['Petronas Towers']['year'] == 12",
                             "d['Burj Khalifa']['height'] == 828 and 828 - d['Taipei 101']['height'] == 56",
                             "d['Burj Khalifa']['height'] == 828 and 828 - d['Taipei 101']['height'] == 320"]),
    'practice Q9': ('sunflower', ["ys(5) == [120, 140]", "ys(2) == [60] and ys(8) == [180]", "ys(6) == [140, 140]", "len([y for x, y in pts if x >= 6]) == 4 and all(y >= 140 for x, y in pts if x >= 6)"]),
    'practice Q10': ('concerts', ["d['June']['2023'] == 600 and d['June']['2024'] == 300 and 300 * 2 == 600",
                                  "all(d['August'][y] == v == max(d[c][y] for c in d) for y, v in (('2023', 800), ('2024', 750)))",
                                  "d['June']['2023'] == 600 and d['June']['2024'] == 300 and d['August']['2023'] == 800 and d['August']['2024'] == 750",
                                  "d['June']['2023'] == 600 and d['June']['2024'] == 300 and d['August']['2023'] == 750 and d['August']['2024'] == 800"]),
    'practice Q11': ('bridges', ["d['B']['mass'] == 95 and d['B']['load'] == 24", "d['B']['mass'] == 95 and d['B']['load'] == 21",
                                 "d['B']['mass'] == 21 and d['B']['load'] == 95", "d['B']['mass'] == 95 and d['B']['load'] == max(col('load'))"]),
    'practice Q12': ('grades', ["d['6th grade'] == 6 and d['12th grade'] == 9", "d['8th grade'] == 8 and 8 <= 8 <= 10",
                                "d['10th grade'] == 7 and d['12th grade'] == 7", "d['10th grade'] == 7 and d['12th grade'] == 6"]),
    'practice Q13': ('driving', ["d['No other task']['young'] == 0.9 and d['No other task']['old'] == 1.1",
                                 "d['Hands-free call']['young'] == 1.3 and d['Hands-free call']['old'] == 1.6 and round(1.3 - d['No other task']['young'], 2) >= 0.4 and round(1.6 - d['No other task']['old'], 2) >= 0.4",
                                 "d['Handheld call']['young'] == 1.4 and round(1.4 - d['No other task']['young'], 2) == 0.5",
                                 "d['Hands-free call']['young'] == 0.9 and d['Hands-free call']['old'] == 1.1"]),
    'practice Q14': ('ashby', ["'thousands' in ylabel and d['1990'] * 1000 == 25000 and d['2000'] * 1000 == 40000", "'thousands' not in ylabel and d['1990'] == 25 and d['2000'] == 40",
                               "d['1990'] * 1000 == 20000 and d['2000'] * 1000 == 25000", "d['1990'] * 1000 == 40000 and d['2000'] * 1000 == 45000"]),
    'practice Q15': ('laptops', ["d['Aero']['price'] == 900 and d['Aero']['battery'] == 14 == max(col('battery'))",
                                 "d['Core']['weight'] == 2.1 and d['Bolt']['weight'] == 1.8 and d['Aero']['weight'] == 1.2",
                                 "d['Core']['price'] == 500 and d['Core']['battery'] == 9 and d['Bolt']['price'] == 650 and d['Bolt']['battery'] == 11",
                                 "d['Core']['price'] == 500 and d['Core']['battery'] == 11 and d['Bolt']['price'] == 650 and d['Bolt']['battery'] == 9"]),
    'practice Q16': ('tutoring', ["gain('Tutored once a week') == 15 and gain('Tutored twice a week') == 5",
                                  "d['Tutored twice a week']['fall'] == 60 and d['Tutored twice a week']['spring'] == 75 and 75 - 60 == 15",
                                  "gain('Tutored twice a week') == 15 and gain('Tutored once a week') == 5 and gain('Not tutored') == 0",
                                  "d['Not tutored']['fall'] == 70 > max(d['Tutored twice a week']['fall'], d['Tutored once a week']['fall'])"]),
    'exit E1': ('bread', ["d['Original']['sugar'] == 30 and d['Original']['liked'] == 35 and '40' in heads[2]",
                          "d['Less sugar']['sugar'] == 20 and d['Less sugar']['liked'] == 34 == d['Original']['liked'] - 1 and d['No sugar']['liked'] == 18",
                          "d['Less sugar']['sugar'] == 20 and d['Less sugar']['liked'] == 34 == d['Original']['liked'] - 1 and '40' in heads[2]",
                          "d['No sugar']['liked'] == 34 and d['Original']['liked'] == 35 and '40' in heads[2]"]),
    'exit E2': ('lettuce', ["d['10\u00b0C'] == 25 and '50' in title and list(d)[0] == '10\u00b0C'", "d['20\u00b0C'] == 45 == max(d.values()) and '50' in title",
                            "d['30\u00b0C'] == 45 and d['20\u00b0C'] == 10", "d['20\u00b0C'] == 45 and d['30\u00b0C'] == 10"]),
    'exit E3': ('phones', ["all(d['B'][a] - d['B'][b] == 20 == 2 * (d['A'][a] - d['A'][b]) for a, b in zip(xs, xs[1:]))",
                           "d['A']['0'] == 100 == d['B']['0'] and d['A']['1'] < 100 > d['B']['1']",
                           "all(d['A'][a] - d['A'][b] == 20 == 2 * (d['B'][a] - d['B'][b]) for a, b in zip(xs, xs[1:]))",
                           "d['A']['4'] == 60 and d['B']['4'] == 0"]),
    'exit E4': ('trails', ["d['Lakeside']['len'] == 2 == min(col('len')) and d['Lakeside']['time'] == 1.0 == min(col('time'))",
                           "d['Meadow']['len'] == 6 == max(col('len')) and d['Meadow']['time'] == 3.5 == max(col('time'))",
                           "d['Summit']['len'] * 2 == d['Meadow']['len'] and d['Summit']['climb'] == 1800 and d['Summit']['time'] - d['Meadow']['time'] == 1",
                           "d['Summit']['climb'] == 1800 == max(col('climb')) and d['Ridge']['climb'] == 1200 == sorted(col('climb'))[-2]"]),
}
# quick items: id -> (index of the answer, skill, display, test). The test is one of four kinds:
#   ('value', expression)   the expression gives the text of the answer
#   ('each', [expressions]) a truth test for each option, as for a question
#   ('match', expression)   the statement is True (matches the data), False (goes against) or None (the data do not say)
#   ('claim', data expression, claim expression or a word)  the data line is true to the display; the claim is True
#       (the data support it) or False (they go against it), or the item is off the claim and the word named, which
#       stands for what the claim is about, is missing from the data line
MATCH = ['Matches the data', 'Goes against the data', 'The data do not say']
CLAIM3 = ['Supports the claim', 'Goes against the claim', 'True, but off the claim']
FIXED = {'Match the data': MATCH, 'Test the claim': CLAIM3}     # the answer-length rule does not apply to these
QUICK = {
    'tiG1': (1, TK, 'soil', ('each', ["d['7 a.m.']['h1'] == d['Noon']['h1'] == d['9 p.m.']['h1'] == 36", "d['9 p.m.']['h8'] == 33 == max(col('h8'))", "d['9 p.m.']['h8'] == 15"])),
    'skA1': (1, TR, 'garden', ('value', "d['Bed 3']['sun']")),
    'skA2': (2, TR, 'garden', ('value', "[b for b in d if d[b]['harvest'] == 12]")),
    'skA3': (0, TR, 'garden', ('value', "d['Bed 5']['plants']")),
    'skA4': (1, TC, 'garden', ('value', "max(d, key=lambda b: d[b]['harvest'])")),
    'skA5': (1, TC, 'garden', ('value', "all(d[b]['plants'] == 6 for b in ('Bed 1', 'Bed 2', 'Bed 5')) and max(['Bed 1', 'Bed 2', 'Bed 5'], key=lambda b: d[b]['sun'])")),
    'skA6': (2, TC, 'garden', ('value', "d['Bed 1']['sun'] == d['Bed 4']['sun'] == 8 and '%d kilograms' % (d['Bed 1']['harvest'] - d['Bed 4']['harvest'])")),
    'skB1': (2, GR, 'typing', ('value', "d['Daily practice']['after']")),
    'skB2': (0, GC, 'typing', ('value', "[c for c in d if d[c]['before'] == d[c]['after']]")),
    'skB3': (2, GR, 'typing', ('value', "d['Weekly practice']['after'] - d['Weekly practice']['before']")),
    'skB4': (1, GC, 'books', ('each', ["d['east']['2024'] > max(d['east'][x] for x in xs[:-1])", "max(d['east'].values()) == 7 > d['east']['2019'] and d['east']['2024'] == 4",
                                       "d['east']['2024'] == 12"])),
    'skB5': (2, GR, 'books', ('value', "'thousands' in ylabel and '{:,}'.format(d['east']['2022'] * 1000)")),
    'skB6': (1, SC, 'stand', ('each', ["trend() < 0", "trend() > 0", "all(y2 > y1 for x1, y1 in pts for x2, y2 in pts if x2 > x1)"])),
    'skC1': (0, TC, 'mayfly', ('match', "d['A']['temp'] == min(col('temp')) and d['A']['larvae'] == max(col('larvae'))")),
    'skC2': (1, TC, 'mayfly', ('match', "d['D']['larvae'] > d['C']['larvae']")),
    'skC3': (2, TC, 'mayfly', ('match', "True if any('kinds' in h for h in heads) else None")),
    'skC4': (0, GC, 'recycle', ('match', "xs[0] == '2020' and xs[-1] == '2024' and all(d['north'][a] < d['north'][b] for a, b in zip(xs, xs[1:]))")),
    'skC5': (1, GC, 'recycle', ('match', "d['north']['2020'] == max(d[s]['2020'] for s in d)")),
    'skC6': (2, GC, 'recycle', ('match', "d['north']['2025'] == 70 if '2025' in xs else None")),
    'skD1': (0, TK, 'lights', ('claim', "d['Volta']['price'] == 12 == max(col('price')) and d['Volta']['life'] == 5 == min(col('life'))",
                               "max(d, key=lambda r: d[r]['price']) != max(d, key=lambda r: d[r]['life'])")),
    'skD2': (2, TK, 'lights', ('claim', "d['Brightline']['price'] == 10 == d['Ember']['price'] + 1", 'battery')),
    'skD3': (1, TK, 'lights', ('claim', "d['Ember']['price'] == 9 == min(col('price')) and d['Ember']['life'] == 7 and d['Volta']['price'] == 12 == max(col('price')) and d['Volta']['life'] == 5",
                               "all((d[a]['price'] > d[b]['price']) == (d[a]['life'] > d[b]['life']) for a in d for b in d if a != b)")),
    'skD4': (0, GK, 'feeders', ('claim', "d['Sunflower seeds'] == 14 and d['Cracked corn'] == 4", "d['Sunflower seeds'] > d['Cracked corn']")),
    'skD5': (2, GK, 'feeders', ('claim', "d['Millet'] == 8 == 2 * d['Cracked corn']", 'sunflower')),
    'skD6': (1, GK, 'feeders', ('claim', "d['Mixed seed'] == 10 and d['Sunflower seeds'] == 14", "d['Mixed seed'] > max(v for c, v in d.items() if c != 'Mixed seed')")),
}
# the displays printed above the quick items, in the order of the page
QUICK_FIGS = ['soil', 'garden', 'typing', 'books', 'stand', 'mayfly', 'recycle', 'lights', 'feeders']
# every display on the page, in order: the Game Plan prints its table twice (in the method and above the quick item)
PAGE_FIGS = (['soil', 'soil', 'planets', 'mohs', 'planes', 'bus', 'boil', 'sleep', 'people', 'radish', 'school'] + QUICK_FIGS[1:]
             + [Q['practice Q%d' % n][0] for n in range(1, 17)] + [Q['exit E%d' % n][0] for n in range(1, 5)])


# ------------------------------------------------------------------ small tools
def flat(s):
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


def shown(c):
    """A choice as a student sees it, for measuring its length."""
    return H.unescape(re.sub(r'<[^>]+>', '', c))


def words(s):
    return re.findall(r"[A-Za-z\u00C0-\u024F\u02BB']+", s)


def printed(v):
    """A cell as the page prints it: 1,064 with a comma; a string as typed."""
    return v if isinstance(v, str) else format(v, ',')


def num(v):
    """The number a cell stands for, or the cell itself when it is a word."""
    if isinstance(v, str) and re.match(r'^-?[\d,]*\.?\d+$', v):
        v = v.replace(',', '')
        return float(v) if '.' in v else int(v)
    return v


def nums(s):
    """The numbers written in a sentence or in a truth test, without the commas inside them."""
    return re.findall(r'\d+(?:\.\d+)?', s.replace(',', ''))


def unused(sentence, expr):
    """The numbers of a sentence that its truth test does not use, counting repeats: a number written twice has to
    be used twice."""
    have = Counter(nums(expr))
    return sorted((Counter(nums(sentence)) - have).elements())


def norm(x):
    if isinstance(x, str):
        return flat(x)
    if isinstance(x, (list, tuple)):
        return [norm(y) for y in x]
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items()}
    return x


def as_items(fig):
    """This checker's copy of a display, in the form the build writes to the items file."""
    t = fig['type']
    if t == 'table':
        return {'heads': fig['heads'], 'rows': [[printed(c) for c in r] for r in fig['rows']]}
    if t == 'bar':
        return {'cats': fig['cats'], 'series': [[n, v] for n, _, v in fig['series']], 'ylabel': fig['ylabel'], 'xlabel': fig['xlabel'], 'ymax': fig['ymax'], 'step': fig['step']}
    if t == 'line':
        return {'xs': fig['xs'], 'series': [[n, v] for n, _, v in fig['series']], 'ylabel': fig['ylabel'], 'xlabel': fig['xlabel'],
                'ymin': fig['ymin'], 'ymax': fig['ymax'], 'step': fig['step']}
    return {'points': [list(p) for p in fig['points']], 'xlabel': fig['xlabel'], 'ylabel': fig['ylabel'], 'xmin': fig['xr'][0], 'xmax': fig['xr'][1], 'xstep': fig['xr'][2],
            'ymin': fig['yr'][0], 'ymax': fig['yr'][1], 'ystep': fig['yr'][2]}


def same_fig(rec, fig):
    return bool(rec) and rec.get('type') == fig['type'] and flat(rec.get('title', '')) == flat(fig['title']) and norm(rec.get('data')) == norm(as_items(fig))


SAFE = {'all': all, 'any': any, 'max': max, 'min': min, 'sorted': sorted, 'len': len, 'list': list, 'set': set, 'zip': zip, 'round': round, 'sum': sum,
        'True': True, 'False': False, 'None': None}


def space(fig):
    """The names a truth test may use, built from this checker's copy of the display."""
    ns = {'__builtins__': {}, 'title': fig['title'], 'heads': fig.get('heads', []), 'ylabel': fig.get('ylabel', ''), 'xlabel': fig.get('xlabel', '')}
    ns.update(SAFE)
    t = fig['type']
    if t == 'table':
        d = {str(printed(r[0])): {k: num(c) for k, c in zip(fig['keys'], r[1:])} for r in fig['rows']}
        ns['col'] = lambda k: [d[r][k] for r in d]
    elif t == 'bar':
        s = fig['series']
        if len(s) == 1:
            d = dict(zip(fig['cats'], s[0][2]))
        else:
            d = {c: {k: v[i] for _, k, v in s} for i, c in enumerate(fig['cats'])}
            ns['gain'] = lambda c: d[c][s[-1][1]] - d[c][s[0][1]]
    elif t == 'line':
        s = fig['series']
        d = dict(zip(fig['xs'], s[0][2])) if len(s) == 1 else {k: dict(zip(fig['xs'], v)) for _, k, v in s}
        ns['xs'] = fig['xs']
    else:
        pts = [tuple(p) for p in fig['points']]
        d = pts
        ns['pts'] = pts
        ns['ys'] = lambda x: sorted(y for a, y in pts if a == x)
        mx, my = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
        ns['trend'] = lambda: sum((x - mx) * (y - my) for x, y in pts)
    ns['d'] = d
    return ns


def truth(expr, fig):
    """What this checker's data say about one choice: True, False, None (the data do not say), or the error."""
    try:
        return eval(expr, space(fig))
    except Exception as e:                      # a row or a column this checker does not have
        return 'error: %s' % e


def on_grid(fig):
    """Every value of a graph is on a line of the grid or halfway between two lines, and inside the plot."""
    def ok(v, lo, hi, step):
        return lo <= v <= hi and abs((v - lo) * 2 / step - round((v - lo) * 2 / step)) < 1e-9
    if fig['type'] in ('bar', 'line'):
        return all(ok(v, fig['ymin'], fig['ymax'], fig['step']) for _, _, vals in fig['series'] for v in vals)
    if fig['type'] == 'scatter':
        return all(ok(x, *fig['xr']) and ok(y, *fig['yr']) for x, y in fig['points'])
    return True


# ------------------------------------------------------------------ the items file
def check_question(q, key, skill, out):
    w = q['where']

    def bad(msg):
        out.append('%s: %s' % (w, msg))
    ch = q['choices']
    if len(ch) != 4 or len(set(ch)) != 4:
        bad('needs four different choices')
        return
    if q['tags'].count('ok') != 1:
        bad('needs exactly one choice marked as the answer')
    elif q['tags'].index('ok') != q['ans']:
        bad('the marked answer and the stored answer differ')
    if 'ABCD'[q['ans']] != key:
        bad('answer is %s, this checker says %s' % ('ABCD'[q['ans']], key))
    if q['skill_id'] != skill:
        bad('skill is %s, this checker says %s' % (q['skill_id'], skill))
    if q['skill_id'] not in SKILL_IDS:
        bad('skill %s is not in the skills map' % q['skill_id'])
    if q.get('difficulty') not in DIFFICULTY:
        bad('needs a difficulty (easy, medium or hard) for the tag file')
    n = len(q['text'].split())
    if not 25 <= n <= 150:
        bad('text has %d words; the SAT range is 25 to 150' % n)
    if q.get('under') or 'underlined' in q['stem']:
        bad('nothing is underlined on this sheet')
    if q['src'] or q['intro']:
        bad('every text on this sheet is ours, so no question has a source line')
    if q['textkind'] != 'prose':
        bad('every text on this sheet is set as prose')
    fig_key, tests = Q[w]
    fig = FIGS[fig_key]
    rec = q.get('fig')
    if not rec:
        bad('needs a table or a graph')
        return
    if not same_fig(rec, fig):
        bad('the table or graph differs from this checker\'s copy (%s)' % fig_key)
    if q['kind'] != KIND_OF[fig['type']]:
        bad('the type of display is %r; this checker has a %s' % (q['kind'], fig['type']))
    if fig['type'] not in SKILL_FIGS.get(skill, ()) or (rec.get('type') not in SKILL_FIGS.get(q['skill_id'], ())):
        bad('the skill %s does not go with a %s' % (q['skill_id'], rec.get('type')))
    text = flat(q['text'])
    word = 'table' if fig['type'] == 'table' else 'graph'
    m1, m2 = STEM_COMPLETE.match(q['stem']), STEM_DESCRIBE.match(q['stem'])
    if m1:
        if m1.group(1) != word:
            bad('the question says %s, and the display is a %s' % (m1.group(1), fig['type']))
        if not text.endswith(BLANK) or text.count(BLANK) != 1:
            bad('a text to complete ends in the blank, and has one blank')
    elif m2:
        if m2.group(1) != word:
            bad('the question says %s, and the display is a %s' % (m2.group(1), fig['type']))
        if BLANK in text or not text.endswith('.'):
            bad('a text with a conclusion to support is a finished text, with no blank')
        claim = m2.group(2).split()[-1]
        if claim not in CLAIM_WORDS:
            bad('the question should name a conclusion, a claim or a prediction of the text')
        elif CLAIM_WORDS[claim] not in text.lower():
            bad('the question asks about a %s, and the text never uses the word' % claim)
        for i, c in enumerate(ch):
            if not shown(c)[:1].isupper():
                bad('choice %s should be a full sentence' % 'ABCD'[i])
    else:
        bad('the question is not one of the two forms this sheet uses')
    for i, c in enumerate(ch):
        if not shown(c).rstrip().endswith('.'):
            bad('choice %s should end with a period' % 'ABCD'[i])
    for pr in q['proof'] or ['']:
        if not pr or flat(pr) not in text:
            bad('proof is not in the text: %r' % pr)
    seen = flat(rec.get('words', ''))
    tags, truths = [], []
    for i, (c, tid, why, cites) in enumerate(zip(ch, q['tag_ids'], q['reasons'], q['cites'])):
        L = 'ABCD'[i]
        if len(why.split()) < 6 or not why.rstrip().endswith(('.', '?', '!')):
            bad('choice %s needs a reason that is a full sentence' % L)
        for ci in cites:
            if flat(ci) not in text and flat(ci) not in seen:
                bad('choice %s points to words that are not in the text or the display: %r' % (L, ci))
        t = truth(tests[i], fig)
        truths.append(t)
        if t not in (True, False):
            bad('choice %s: the truth test did not give true or false (%s)' % (L, t))
        missing = unused(shown(c), tests[i])
        if missing:
            bad('choice %s has a number that its truth test does not use: %s' % (L, ', '.join(missing)))
        if tid in MUST_BE_TRUE and t is not True:
            bad('choice %s is %s, so it has to be true to the data, and this checker finds that it is not' % (L, 'the answer' if tid == 'ok' else 'labelled ' + tid))
        if tid in MUST_BE_FALSE and t is not False:
            bad('choice %s is labelled %s, so it has to misstate the data, and this checker finds that it is true to them' % (L, tid))
        if tid == 'ok':
            continue
        tags.append(tid)
        if tid not in MISTAKE_IDS:
            bad('choice %s has an unknown mistake tag %r' % (L, tid))
        if tid in NEEDS_CITE and not cites:
            bad('choice %s (%s) has to point to words in the text or the display' % (L, tid))
        if tid == STRONGT and not STRONG.search(c):
            bad('choice %s is tagged too strong but has no strong word' % L)
        if c.lower().startswith(('all of the above', 'none of the above')):
            bad('choice %s: no "all of the above" choices' % L)
    if len(tags) == 3 and len(set(tags)) == 1 and skill not in READ_VALUE:
        bad('all three other choices carry the same mistake tag')
    if skill not in READ_VALUE and not {OFF, TASK} & set(tags):
        bad('needs a choice that is true to the data and misses the claim')
    if False not in truths:
        bad('needs a choice that is not true to the data')
    for u in USED_BEFORE:
        if u.lower() in (q['text'] + ' ' + ' '.join(ch)).lower():
            bad('reuses a subject from an earlier sheet: %s' % u)


def length_rank(q):
    """1 when no other choice is longer than the answer, up to 4 (or the number of choices) when all are."""
    a = len(shown(q['choices'][q['ans']]))
    return 1 + sum(1 for i, c in enumerate(q['choices']) if i != q['ans'] and len(shown(c)) > a)


def strictly_longest(q):
    a = len(shown(q['choices'][q['ans']]))
    return all(len(shown(c)) < a for i, c in enumerate(q['choices']) if i != q['ans'])


def check_quick(sid, q, out):
    ans, skill, fig_key, test = QUICK[sid]
    fig = FIGS[fig_key]

    def bad(msg):
        out.append('%s: %s' % (sid, msg))
    if q['ans'] != ans:
        bad('answer is option %d, this checker says %d' % (q['ans'] + 1, ans + 1))
    if q['skill_id'] != skill:
        bad('skill is %s, this checker says %s' % (q['skill_id'], skill))
    if fig['type'] not in SKILL_FIGS[skill]:
        bad('the skill %s does not go with a %s' % (skill, fig['type']))
    if len(set(q['choices'])) != len(q['choices']) or len(q['choices']) < 3:
        bad('needs at least three different options')
    if len(q['why'].split()) < 6:
        bad('needs an explanation')
    if set(q['notes']) != {str(i) for i in range(len(q['choices'])) if i != q['ans']}:
        bad('each other option needs its own note')
    for i, t in enumerate(q['tag_ids']):
        if (t == 'ok') != (i == q['ans']) or (t not in MISTAKE_IDS | {'ok', ''}):
            bad('tags and answer disagree, or an unknown tag')
    if sid.startswith('sk') != q['scored']:
        bad('Skill Practice items are scored and lesson items are not')
    said = flat(q['text'])

    def uses(sentence, expr, what):
        missing = unused(sentence, expr)
        if missing:
            bad('%s has a number that its test does not use: %s' % (what, ', '.join(missing)))
    kind = test[0]
    if (q['kind'] in FIXED) != (kind in ('match', 'claim')):
        bad('the kind of item (%s) and this checker\'s test (%s) do not go together' % (q['kind'], kind))
    if kind == 'value':
        v = truth(test[1], fig)
        if isinstance(v, list) and len(v) == 1:
            v = v[0]
        if isinstance(v, bool) or v is None or (isinstance(v, str) and v.startswith('error')):
            bad('this checker could not work out the answer (%s)' % v)
        elif flat(q['choices'][ans]) != (v if isinstance(v, str) else printed(v)):
            bad('this checker reads %s from the display, and the answer says %s' % (v, q['choices'][ans]))
    elif kind == 'each':
        if len(test[1]) != len(q['choices']):
            bad('this checker has %d truth tests for %d options' % (len(test[1]), len(q['choices'])))
            return
        for i, expr in enumerate(test[1]):
            t = truth(expr, fig)
            tid = q['tag_ids'][i]
            uses(q['choices'][i], expr, 'option %d' % (i + 1))
            if t not in (True, False):
                bad('option %d: the truth test did not give true or false (%s)' % (i + 1, t))
            elif (tid in MUST_BE_TRUE and not t) or (tid in MUST_BE_FALSE and t):
                bad('option %d: its label (%s) and what the data say (%s) do not go together' % (i + 1, tid, t))
            elif i != ans and t and tid not in (OFF, TASK):
                bad('option %d is true to the data and is not the answer, so it needs a label that says how it misses the claim' % (i + 1))
    elif kind == 'match':
        if q['choices'] != MATCH:
            bad('a "match the data" item offers: %s' % ', '.join(MATCH))
        m = re.match(r'^(.+) What do the data say about this statement\?$', said)
        if not m:
            bad('a "match the data" item gives a statement and the question')
            return
        uses(m.group(1), test[1], 'the statement')
        v = truth(test[1], fig)
        if v not in (True, False, None):
            bad('the test of the statement did not run (%s)' % v)
        elif {True: 0, False: 1, None: 2}[v] != ans:
            bad('this checker finds that the statement %s' % {True: 'matches the data', False: 'goes against the data', None: 'is not settled by the data'}[v])
    else:
        if q['choices'] != CLAIM3:
            bad('a "test the claim" item offers: %s' % ', '.join(CLAIM3))
        m = re.match(r'^Claim: (.+) Data: (.+) What do these data do to the claim\?$', said)
        if not m:
            bad('a "test the claim" item gives a claim, the data and the question')
            return
        uses(m.group(2), test[1], 'the data line')
        if truth(test[1], fig) is not True:
            bad('the data line is not true to the display')
        if ans == 2:
            if test[2].lower() in m.group(2).lower() or test[2].lower() not in m.group(1).lower():
                bad('an item that is off the claim: the claim is about "%s", and the data line must not be' % test[2])
        else:
            v = truth(test[2], fig)
            if v not in (True, False):
                bad('the test of the claim did not run (%s)' % v)
            elif (0 if v else 1) != ans:
                bad('this checker finds that the display %s the claim' % ('supports' if v else 'goes against'))


def check_items(items):
    out = []
    rq = items['rq']
    groups = {g: [q for q in rq if q['group'] == g] for g in ('practice', 'exit', 'lesson')}
    if len(groups['practice']) != len(PRACTICE) or len(groups['exit']) != len(EXIT) or len(groups['lesson']) != len(LESSON):
        out.append('expected %d practice, %d exit and %d lesson questions; found %d, %d and %d'
                   % (len(PRACTICE), len(EXIT), len(LESSON), len(groups['practice']), len(groups['exit']), len(groups['lesson'])))
        return out
    for i, q in enumerate(groups['practice']):
        if q['where'] != 'practice Q%d' % (i + 1):
            out.append('%s: practice questions out of order' % q['where'])
            continue
        check_question(q, PRACTICE[i], PRACTICE_SKILL[i], out)
    for i, q in enumerate(groups['exit']):
        if q['where'] != 'exit E%d' % (i + 1):
            out.append('%s: exit questions out of order' % q['where'])
            continue
        check_question(q, EXIT[i], EXIT_SKILL[i], out)
    for q in groups['lesson']:
        if q['where'] not in LESSON:
            out.append('%s: a lesson question this checker has no key for' % q['where'])
        else:
            check_question(q, LESSON[q['where']], LESSON_SKILL[q['where']], out)
    for name, fig in FIGS.items():
        if not on_grid(fig):
            out.append('%s: a value of the graph is not on a line of the grid or halfway between two lines' % name)
    # the practice section as a whole
    P = groups['practice']
    for L in 'ABCD':
        k = sum(1 for q in P if 'ABCD'[q['ans']] == L)
        if not 3 <= k <= 5:
            out.append('practice: the answer is %s in %d of %d questions' % (L, k, len(P)))
    # answer length must not give the answer away: by chance the answer is the longest of four choices in about a
    # quarter of the questions, so more than about a third is a pattern a student can learn to use
    for g, G in groups.items():
        ranks = [length_rank(q) for q in G]
        longest = sum(1 for q in G if strictly_longest(q))
        if longest * 3 > len(G) + 1:
            out.append('%s: the answer is the longest choice in %d of %d questions' % (g, longest, len(G)))
        upper = sum(1 for r in ranks if r <= 2)
        if upper * 8 > len(G) * 5:
            out.append('%s: the answer is one of the two longest choices in %d of %d questions' % (g, upper, len(G)))
    if sum(1 for q in P if length_rank(q) == 4) < 3:
        out.append('practice: the answer is the shortest choice in fewer than 3 of %d questions' % len(P))
    worded = [q for q in items['quick'] if q['item'] == 'choose' and q['kind'] not in FIXED]
    longest = sum(1 for q in worded if strictly_longest(q))
    if longest * 3 > len(worded) + 2:
        out.append('quick choices: the answer is the longest choice in %d of %d items' % (longest, len(worded)))
    run = max(len(m.group(0)) for m in re.finditer(r'(.)\1*', ''.join('ABCD'[q['ans']] for q in P)))
    if run > 2:
        out.append('practice: the same answer letter %d times in a row' % run)
    texts = [q['text'] for q in rq]
    if len(set(texts)) != len(texts):
        out.append('two questions share a text')
    order = items.get('skill_order', [])
    if {items['skills'].get(s) for s in order} != {q['skill_id'] for q in P}:
        out.append('the My Answers rows and the skills used in the practice section differ')
    if {q['kind'] for q in P} != KINDS:
        out.append('the practice section should use every type of display: %s' % sorted(KINDS ^ {q['kind'] for q in P}))
    if items.get('snippets') or items.get('lit'):
        out.append('this sheet quotes no book, so nothing should be recorded for the source check')
    # the displays above the quick items
    figs = items.get('figs', [])
    if len(figs) != len(QUICK_FIGS):
        out.append('expected %d tables and graphs above the quick items; found %d' % (len(QUICK_FIGS), len(figs)))
    for rec, name in zip(figs, QUICK_FIGS):
        if not same_fig(rec, FIGS[name]):
            out.append('quick items: the table or graph differs from this checker\'s copy (%s)' % name)
    # quick items
    quick = {q['where'].split()[-1]: q for q in items['quick']}
    if set(quick) != set(QUICK):
        out.append('quick items differ from this checker: %s' % sorted(set(quick) ^ set(QUICK)))
    for sid, q in quick.items():
        if sid in QUICK:
            check_quick(sid, q, out)
    scored = [s['id'] for s in items['skill']]
    if scored != sorted(k for k in QUICK if k.startswith('sk')):
        out.append('the Skill Practice report list should be skA1 to skD6 in order')
    taught = items.get('taught', {})
    if set(taught) != SKILL_IDS:
        out.append('each of the 7 skills needs the tab that teaches it: %s' % sorted(set(taught) ^ SKILL_IDS))
    used = {q['skill_id'] for q in rq} | {q['skill_id'] for q in items['quick']}
    if used != SKILL_IDS:
        out.append('skills with no question, or questions with an unknown skill: %s' % sorted(used ^ SKILL_IDS))
    table = {m['id'] for m in items.get('mistakes', {}).values()}
    if not table or not table <= MISTAKE_IDS:
        out.append('the mistake table holds an id that is not in the list: %s' % sorted(table - MISTAKE_IDS))
    if any('wrong' in (m['label'] + ' ' + m['means']).lower() for m in items.get('mistakes', {}).values()):
        out.append('a mistake label or its meaning says "wrong"')
    return out


# ------------------------------------------------------------------ the built page
def visible(page):
    s = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', ' ', page, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))


def bare(fragment):
    return flat(H.unescape(re.sub(r'<[^>]+>', '', fragment)))


def ems(fragment):
    """Words set in italics inside a reason: they are quotations and must be in the text, the choices or the display."""
    return [bare(m) for m in re.findall(r'<em>(.*?)</em>', fragment, flags=re.S)]


def quoted_ok(fragment, source, where, out):
    src = bare(source).lower()
    for e in ems(fragment):
        if e.lower().strip('.,;:?!') not in src and e.lower() not in src:
            out.append('%s: the reason quotes words that are not in the text, the choices or the display: %r' % (where, e))


def read_figs(page):
    """Every table and graph of the page as a student sees it: the cells of a table, and for a graph the value of each
    bar and point, read against the labels of the axis."""
    out = []
    for piece in re.split(r'(?=<div class="fig" data-fig=")', page)[1:]:
        m = re.match(r'<div class="fig" data-fig="(\w+)"><div class="fig-title">(.*?)</div>', piece, flags=re.S)
        if not m:
            out.append({'type': '?'})
            continue
        f = {'type': m.group(1), 'title': bare(m.group(2))}
        kk = re.match(r'.*?</div><div class="fig-key">(.*?)</div>', piece[:piece.find('<svg viewBox="0 0 340')] if '<svg viewBox="0 0 340' in piece else '', flags=re.S)
        f['key'] = [bare(x) for x in re.findall(r'<span>(.*?)</span>', kk.group(1), flags=re.S)] if kk else []
        if f['type'] == 'table':
            tb = re.search(r'<table class="fig-table">(.*?)</table>', piece, flags=re.S)
            body = tb.group(1) if tb else ''
            f['heads'] = [bare(x) for x in re.findall(r'<th scope="col">(.*?)</th>', body, flags=re.S)]
            f['rows'] = [[bare(x) for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in re.findall(r'<tr>(.*?)</tr>', body.split('</thead>')[-1], flags=re.S)]
            nn = re.match(r'.*?</table></div><p class="fig-note">(.*?)</p>', piece, flags=re.S)
            f['note'] = bare(nn.group(1)) if nn else ''
            out.append(f)
            continue
        sv = re.search(r'<svg viewBox="0 0 340 [\d.]+" role="img" aria-label="[^"]*">(.*?)</svg>', piece, flags=re.S)
        svg = sv.group(1) if sv else ''
        ticks = [(float(y) - 4, float(t.replace(',', ''))) for y, t in re.findall(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end">([^<]*)</text>', svg)]
        f['yticks'] = [t for _, t in ticks]
        (y0, v0), (y1, v1) = (ticks[0], ticks[-1]) if len(ticks) > 1 else ((0, 0), (1, 1))
        val = lambda y: v0 + (y0 - y) * (v1 - v0) / (y0 - y1)
        labs = {}
        for x, y, t in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" text-anchor="middle">([^<]*)</text>', svg):
            labs.setdefault(float(x), []).append(H.unescape(t))
        f['xlabels'] = [(x, ' '.join(parts)) for x, parts in sorted(labs.items())]
        f['axes'] = [H.unescape(t) for t in re.findall(r'<text class="fg-ax"[^>]*>([^<]*)</text>', svg)]
        if f['type'] == 'bar':
            f['bars'] = [(int(s), float(x), val(float(base) - float(v) - float(r))) for s, x, base, v, r in
                         re.findall(r'<path class="fg-b(\d)" d="M([\d.]+) ([\d.]+) v-([\d.]+) a([\d.]+) ', svg)]
        elif f['type'] == 'line':
            f['lines'] = [[(float(a), val(float(b))) for a, b in (pt.split(',') for pt in pts.split())] for pts in re.findall(r'<polyline points="([^"]+)"', svg)]
        else:
            xt = [(x, float(t.replace(',', ''))) for x, t in f['xlabels'] if re.match(r'^[\d,.]+$', t)]
            (xa, va), (xb, vb) = (xt[0], xt[-1]) if len(xt) > 1 else ((0, 0), (1, 1))
            f['xticks'] = [t for _, t in xt]
            f['dots'] = [(va + (float(cx) - xa) * (vb - va) / (xb - xa), val(float(cy))) for cx, cy in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="4.5"', svg)]
        out.append(f)
    return out


def steps(lo, hi, step):
    out, v = [], lo
    while v <= hi + 1e-9:
        out.append(float(v))
        v += step
    return out


def fig_problems(seen, fig):
    """How one display of the page differs from this checker's copy; an empty list when it does not."""
    out = []
    if seen.get('type') != fig['type'] or flat(seen.get('title', '')) != flat(fig['title']):
        return ['is a %s titled %r' % (seen.get('type'), seen.get('title'))]
    if fig['type'] == 'table':
        if seen['heads'] != [flat(h) for h in fig['heads']]:
            out.append('the heads of the columns differ')
        if seen['rows'] != [[flat(printed(c)) for c in r] for r in fig['rows']]:
            out.append('a cell differs')
        if seen['note'] != fig['note']:
            out.append('the note under the table differs')
        return out
    lo, hi, step = (fig['ymin'], fig['ymax'], fig['step']) if fig['type'] != 'scatter' else fig['yr']
    tol = (hi - lo) * 0.005
    if seen['yticks'] != steps(lo, hi, step):
        out.append('the labels of the vertical axis differ')
    want_axes = [fig['ylabel']] + ([fig['xlabel']] if fig['xlabel'] else [])
    if seen['axes'] != want_axes:
        out.append('the titles of the axes differ')
    if fig['type'] == 'scatter':
        if seen['xticks'] != steps(*fig['xr']):
            out.append('the labels of the horizontal axis differ')
        xtol = (fig['xr'][1] - fig['xr'][0]) * 0.005
        if len(seen['dots']) != len(fig['points']) or any(abs(a - x) > xtol or abs(b - y) > tol for (a, b), (x, y) in zip(seen['dots'], fig['points'])):
            out.append('a dot is not where the data put it')
        if seen['key']:
            out.append('a scatterplot has no key')
        return out
    names = [n for n, _, _ in fig['series']]
    if seen['key'] != (names if len(names) > 1 else []):
        out.append('the key differs')
    want_x = fig['cats'] if fig['type'] == 'bar' else fig['xs']
    if [t for _, t in seen['xlabels']] != want_x:
        out.append('the labels along the bottom differ')
        return out
    xs = [x for x, _ in seen['xlabels']]
    if fig['type'] == 'bar':
        want = [(si, ci, vals[ci]) for ci in range(len(want_x)) for si, (_, _, vals) in enumerate(fig['series'])]
        if len(seen['bars']) != len(want):
            out.append('the number of bars differs')
        elif any(s != si or abs(v - val) > tol or abs(x - xs[ci]) > 45 for (s, x, v), (si, ci, val) in zip(seen['bars'], want)):
            out.append('a bar is not at the height the data give it')
    else:
        if len(seen['lines']) != len(fig['series']):
            out.append('the number of lines differs')
        for line, (_, _, vals) in zip(seen['lines'], fig['series']):
            if len(line) != len(vals) or any(abs(x - xs[i]) > 0.3 or abs(v - vals[i]) > tol for i, (x, v) in enumerate(line)):
                out.append('a point is not where the data put it')
    return out


def check_page(page, items):
    out = []
    m = re.search(r'var KEY\s*=\s*(\[.*?\]);', page, flags=re.S)
    key = json.loads(m.group(1)) if m else []
    if ''.join('ABCD'[k['ans']] for k in key) != PRACTICE:
        out.append('page: the scoring key is not %s' % PRACTICE)
    if [items['skills'].get(k['skill']) for k in key] != PRACTICE_SKILL:
        out.append('page: the skills in the scoring key differ from this checker')
    if [k.get('place') for k in key] != [KIND_OF[FIGS[Q['practice Q%d' % (i + 1)][0]]['type']] for i in range(len(PRACTICE))]:
        out.append('page: the type of display in the scoring key differs from this checker')
    # every table and graph, as drawn
    seen = read_figs(page)
    if len(seen) != len(PAGE_FIGS):
        out.append('page: expected %d tables and graphs; found %d' % (len(PAGE_FIGS), len(seen)))
    for i, (s, name) in enumerate(zip(seen, PAGE_FIGS)):
        for prob in fig_problems(s, FIGS[name]):
            out.append('page, display %d (%s): %s' % (i + 1, name, prob))
    if page.count('id="fgHatch"') != 1:
        out.append('page: the print pattern for the second series of a bar graph should be defined once')
    P = [q for q in items['rq'] if q['group'] == 'practice']
    blocks = re.split(r'(?=<div class="q rq" id="q\d+")', page)[1:]
    if len(blocks) != len(PRACTICE):
        out.append('page: found %d practice questions' % len(blocks))
    for i, b in enumerate(blocks[:len(PRACTICE)]):
        n = i + 1
        b = b.split('<div class="submit-row">')[0]
        head = re.match(r'<div class="q rq" id="q(\d+)" data-skill="([^"]+)"', b)
        if not head or int(head.group(1)) != n or head.group(2) != PRACTICE_SKILL[i]:
            out.append('page Q%d: number or skill tag differs' % n)
        if b.count('<div class="fig" data-fig="') != 1:
            out.append('page Q%d: needs one table or graph' % n)
        labs = re.findall(r'<label class="choice" id="c%d_(\d)"((?: data-m="[^"]*" data-lab="[^"]*")?)>' % n, b)
        if [x[0] for x in labs] != list('0123'):
            out.append('page Q%d: needs choices 0 to 3' % n)
            continue
        for j, (_, extra) in enumerate(labs):
            mm = re.search(r'data-m="([^"]*)" data-lab="([^"]*)"', extra)
            if (j == 'ABCD'.index(PRACTICE[i])) == bool(mm):
                out.append('page Q%d: choice %s should %s a mistake label' % (n, 'ABCD'[j], 'not carry' if mm else 'carry'))
            elif mm and (mm.group(1) not in MISTAKE_IDS or not mm.group(2)):
                out.append('page Q%d: choice %s has an unknown mistake label' % (n, 'ABCD'[j]))
            elif mm and i < len(P) and mm.group(1) != P[i]['tag_ids'][j]:
                out.append('page Q%d: choice %s carries a different label from the items file' % (n, 'ABCD'[j]))
        rows = re.findall(r'<div class="each-row( each-ok)?" data-i="(\d)">', b)
        if [r[1] for r in rows] != list('0123') or [bool(r[0]) for r in rows] != [j == 'ABCD'.index(PRACTICE[i]) for j in range(4)]:
            out.append('page Q%d: the reasons shown after scoring do not line up with the key' % n)
        if len(re.findall(r'name="q%d" value="\d"' % n, b)) != 4:
            out.append('page Q%d: needs four answer buttons' % n)
        if b.count('<u>'):
            out.append('page Q%d: nothing is underlined on this sheet' % n)
        if i < len(P):
            src = P[i]['text'] + ' ' + ' '.join(P[i]['choices']) + ' ' + P[i]['stem'] + ' ' + P[i].get('fig', {}).get('words', '')
            for why in re.findall(r'<span class="each-why">(.*?)</span></span></div>', b, flags=re.S):
                quoted_ok(why, src, 'page Q%d' % n, out)
            vis = bare(b)
            for c in P[i]['choices']:
                if flat(shown(c)) not in vis:
                    out.append('page Q%d: a choice of the items file is not on the page: %r' % (n, shown(c)[:40]))
    # lesson and exit questions: the answer a tap is checked against, and a note on every choice
    lesson = [q for q in items['rq'] if q['group'] == 'lesson']
    lq = re.findall(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)" data-skill="([^"]+)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(lq) != len(lesson):
        out.append('page: found %d lesson questions' % len(lq))
    for q, (a, sk, body) in zip(lesson, lq):
        if 'ABCD'[int(a)] != LESSON.get(q['where']) or sk != LESSON_SKILL.get(q['where']):
            out.append('page, %s: answer or skill differs from this checker' % q['where'])
        check_lis(body, int(a), q, 'page, ' + q['where'], out)
        if body.count('<div class="fig" data-fig="') != 1:
            out.append('page, %s: needs one table or graph' % q['where'])
    ex = [q for q in items['rq'] if q['group'] == 'exit']
    eq = re.findall(r'<div class="lq exitq rexit" id="exit(\d)" data-ans="(\d)" data-skill="([^"]+)" data-why="([^"]*)">(.*?)<div class="lq-fb">', page, flags=re.S)
    if len(eq) != len(EXIT):
        out.append('page: found %d exit questions' % len(eq))
    for i, (num_, a, sk, why, body) in enumerate(eq[:len(EXIT)]):
        if int(num_) != i + 1 or 'ABCD'[int(a)] != EXIT[i] or sk != EXIT_SKILL[i] or len(why) < 20:
            out.append('page, exit %d: answer, skill or explanation differs from this checker' % (i + 1))
        if i < len(ex):
            check_lis(body, int(a), ex[i], 'page, exit %d' % (i + 1), out)
        if body.count('<div class="fig" data-fig="') != 1:
            out.append('page, exit %d: needs one table or graph' % (i + 1))
    # quick items
    found = {}
    for sk, cls, sid, a in re.findall(r'<div data-skill="([^"]+)" class="sk (tapq|jumpq chooseq)" id="(\w+)" data-ans="(\d)"', page):
        found[sid] = (int(a), sk)
    mine = {k: (v[0], v[1]) for k, v in QUICK.items()}
    if found != mine:
        diff = sorted(k for k in set(found) | set(mine) if found.get(k) != mine.get(k))
        out.append('page: quick items differ from this checker: %s' % diff)
    # the labels the results count, the words, the links
    mm = re.search(r'var MISS\s*=\s*(\{.*?\});', page, flags=re.S)
    miss = json.loads(mm.group(1)) if mm else {}
    labs = set(re.findall(r'data-lab="([^"]+)"', page))
    if not labs or labs - set(miss):
        out.append('page: a label on a choice has no meaning in the results table: %s' % sorted(labs - set(miss)))
    ids = set(re.findall(r'data-m="([^"]*)"', page))
    if not ids <= MISTAKE_IDS:
        out.append('page: a choice carries a mistake id that is not in the list: %s' % sorted(ids - MISTAKE_IDS))
    text = visible(page)
    if '\u2014' in text:
        at = text.index('\u2014')
        out.append('page: an em dash in the copy: ...%s...' % flat(text[max(0, at - 40):at + 30]))
    # labels, notes and explanations kept in attributes and in the results table are shown to the student too
    shown_later = re.findall(r'data-(?:lab|note|why)="([^"]*)"', page) + re.findall(r'aria-label="([^"]*)"', page) + list(miss) + list(miss.values())
    later = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', H.unescape(x))) for x in shown_later)
    if '\u2014' in later:
        out.append('page: an em dash in a label, a note or an explanation')
    text += ' ' + later
    for word in (r'\btraps?\b', r'\breal SAT\b', r'\bwrong\b', r'\bgauntlet\b', r'\btricks?\b', r'!(?=[\s"\u201d]|$)'):
        hits = [h for h in re.finditer(word, text, flags=re.I)]
        if hits:
            out.append('page: wording to reread (%s): ...%s...' % (word, ' '.join(text[max(0, hits[-1].start() - 40):hits[-1].end() + 30].split())))
    links = {l for l in re.findall(r'href="(https?://[^"]+)"', page) if not l.startswith(('https://api.fontshare.com/', 'https://fonts.googleapis.com/'))}
    if 'href="../../index.html"' not in page:
        out.append('page: the link back to the library is missing')
    if not links <= LINKS or not {l for l in LINKS if 'test-prep' in l} <= links:
        out.append('page: links differ from the expected list: %s' % sorted(links ^ LINKS))
    for need in ('id="timerVal"', 'id="keyBody"', 'id="skillRows"', 'id="placeRows"', 'id="missRows"', 'id="skScore"', 'id="ruleBox"', 'id="scoreBody"'):
        if need not in page:
            out.append('page: missing %s' % need)
    if FOOTER not in page or 'All passages and questions are original' in page:
        out.append('page: the footer should say which data are real and which are made up for practice')
    return out


def check_lis(body, ans, q, where, out):
    lis = re.findall(r'<li class="lq-c hl-zone"((?: data-m="[^"]*" data-lab="[^"]*")?) data-note="([^"]*)"', body)
    if len(lis) != 4:
        out.append('%s: needs four choices' % where)
        return
    src = q['text'] + ' ' + ' '.join(q['choices']) + ' ' + q['stem'] + ' ' + q.get('fig', {}).get('words', '')
    for j, (extra, note) in enumerate(lis):
        mm = re.search(r'data-m="([^"]*)"', extra)
        if (j == ans) == bool(mm):
            out.append('%s: choice %s should %s a mistake label' % (where, 'ABCD'[j], 'not carry' if mm else 'carry'))
        elif mm and mm.group(1) != q['tag_ids'][j]:
            out.append('%s: choice %s carries a different label from the items file' % (where, 'ABCD'[j]))
        if len(H.unescape(note)) < 20:
            out.append('%s: choice %s has no note' % (where, 'ABCD'[j]))
        quoted_ok(H.unescape(note), src, where, out)


# ------------------------------------------------------------------ planted errors
OTHER_SKILL = {TR: TC, TC: TK, TK: TR, GR: GC, GC: GK, GK: GR, SC: GK}


def other_stem(stem):
    m = STEM_COMPLETE.match(stem)
    if m:
        return 'Which choice best describes data from the %s that support the conclusion?' % m.group(1)
    m = STEM_DESCRIBE.match(stem)
    return 'Which choice most effectively uses data from the %s to complete the text?' % (m.group(1) if m else 'table')


def swap_word(stem):
    return stem.replace(' table ', ' grraph ').replace(' graph ', ' table ').replace(' grraph ', ' graph ')


def bump(sentence):
    """The same sentence with its first number raised by one, or None when it has no number."""
    m = re.search(r'\d+(?:\.\d+)?', sentence.replace(',', ''))
    if not m:
        return None
    m = re.search(r'\d[\d,]*(?:\.\d+)?', sentence)
    old = m.group(0)
    v = old.replace(',', '')
    new = ('%.' + str(len(v.split('.')[1])) + 'f') % (float(v) + 1) if '.' in v else str(int(v) + 1)
    return sentence[:m.start()] + new + sentence[m.end():]


def damage_fig(rec):
    """Change one number of a display the way a typing slip would."""
    d = rec['data']
    if rec['type'] == 'table':
        for r in d['rows']:
            for j in range(len(r) - 1, 0, -1):
                if re.match(r'^[\d,.]+$', r[j]):
                    r[j] = bump(r[j])
                    return
    elif rec['type'] == 'scatter':
        d['points'][0][1] += d['ystep']
    else:
        d['series'][0][1][-1] += d['step']


def planted(page, items):
    made = caught = 0
    missed = []

    def try_items(name, fn):
        nonlocal made, caught
        it = copy.deepcopy(items)
        if fn(it) is False:
            return
        made += 1
        if check_items(it):
            caught += 1
        else:
            missed.append(name)

    def try_page(name, a, b, count=1):
        nonlocal made, caught
        made += 1
        if not a or page.count(a) < 1:
            missed.append(name + ' (could not plant)')
            return
        if check_page(page.replace(a, b, count) if count else page.replace(a, b), items):
            caught += 1
        else:
            missed.append(name)

    def try_at(name, pattern, change, start=0):
        """Change the first match of a pattern after `start` (change gets the match and returns the new text)."""
        nonlocal made, caught
        made += 1
        m = re.compile(pattern, flags=re.S).search(page, start)
        if not m:
            missed.append(name + ' (could not plant)')
            return
        if check_page(page[:m.start()] + change(m) + page[m.end():], items):
            caught += 1
        else:
            missed.append(name)
    for qi, q in enumerate(items['rq']):
        w = q['where']
        other = (q['ans'] + 1) % 4
        read = q['skill_id'] in READ_VALUE

        def move_key(it, qi=qi, other=other):
            x = it['rq'][qi]
            x['tags'][x['ans']], x['tags'][other] = x['tags'][other], 'ok'
            x['tag_ids'][x['ans']], x['tag_ids'][other] = x['tag_ids'][other], 'ok'
            x['ans'] = other
        try_items(w + ': key moved', move_key)
        try_items(w + ': second answer marked', lambda it, qi=qi, other=other: it['rq'][qi]['tags'].__setitem__(other, 'ok'))
        try_items(w + ': reason removed', lambda it, qi=qi, other=other: it['rq'][qi]['reasons'].__setitem__(other, ''))
        try_items(w + ': proof not in text', lambda it, qi=qi: it['rq'][qi]['proof'].__setitem__(0, it['rq'][qi]['proof'][0] + ' indeed'))
        try_items(w + ': skill changed', lambda it, qi=qi: it['rq'][qi].__setitem__('skill_id', OTHER_SKILL[it['rq'][qi]['skill_id']]))
        try_items(w + ': duplicate choice', lambda it, qi=qi, other=other: it['rq'][qi]['choices'].__setitem__(other, it['rq'][qi]['choices'][(other + 1) % 4]))
        try_items(w + ': unknown tag', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'data.too-wide'))
        try_items(w + ': an older mistake id', lambda it, qi=qi, other=other: it['rq'][qi]['tag_ids'].__setitem__(other, 'reversed'))
        try_items(w + ': text too long', lambda it, qi=qi: it['rq'][qi].__setitem__('text', 'And so on. ' * 60 + it['rq'][qi]['text']))
        try_items(w + ': question mark dropped', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', it['rq'][qi]['stem'].rstrip('?')))
        try_items(w + ': difficulty removed', lambda it, qi=qi: it['rq'][qi].pop('difficulty'))
        for j in range(4):
            if q['cites'][j]:
                try_items('%s: cite of %s not in text' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'][j].__setitem__(0, it['rq'][qi]['cites'][j][0][:-3] + 'xyz'))
                if q['tag_ids'][j] in NEEDS_CITE:
                    try_items('%s: cite of %s removed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['cites'].__setitem__(j, []))
        # the rules this sheet adds
        try_items(w + ': table or graph removed', lambda it, qi=qi: it['rq'][qi].pop('fig'))
        try_items(w + ': a number of the table or graph changed', lambda it, qi=qi: damage_fig(it['rq'][qi]['fig']))
        try_items(w + ': title of the table or graph changed', lambda it, qi=qi: it['rq'][qi]['fig'].__setitem__('title', it['rq'][qi]['fig']['title'] + ' Again'))
        try_items(w + ': question of the other form', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', other_stem(it['rq'][qi]['stem'])))
        try_items(w + ': the question names the other kind of display', lambda it, qi=qi: it['rq'][qi].__setitem__('stem', swap_word(it['rq'][qi]['stem'])))
        try_items(w + ': type of display changed', lambda it, qi=qi: it['rq'][qi].__setitem__('kind', 'Table' if it['rq'][qi]['kind'] != 'Table' else 'Bar graph'))
        try_items(w + ': source line added', lambda it, qi=qi: it['rq'][qi].__setitem__('intro', 'The following text is from a report.'))
        try_items(w + ': underline added', lambda it, qi=qi: it['rq'][qi].__setitem__('under', [it['rq'][qi]['text'].split('. ')[0] + '.']))
        if BLANK in q['text']:
            try_items(w + ': the blank removed', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'].replace(BLANK, 'a number.')))
            try_items(w + ': words after the blank', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' at last.'))
        else:
            try_items(w + ': a blank added', lambda it, qi=qi: it['rq'][qi].__setitem__('text', it['rq'][qi]['text'] + ' ' + BLANK))
            try_items(w + ': the conclusion word taken out of the text', lambda it, qi=qi: it['rq'][qi].__setitem__(
                'text', re.sub('|'.join(CLAIM_WORDS.values()), 'thing', it['rq'][qi]['text'], flags=re.I)) or it['rq'][qi].__setitem__('proof', [it['rq'][qi]['text'].split()[0]]) or it['rq'][qi].__setitem__('cites', [[], [], [], []]))
        for j in range(4):
            if bump(q['choices'][j]):
                try_items('%s: a number in choice %s changed' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['choices'].__setitem__(j, bump(it['rq'][qi]['choices'][j])))
            if q['tag_ids'][j] in MUST_BE_FALSE:
                try_items('%s: choice %s, which misstates the data, labelled as off the claim' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['tag_ids'].__setitem__(j, OFF))
            elif q['tag_ids'][j] in (OFF, TASK):
                try_items('%s: choice %s, which is true to the data, labelled as a misread row' % (w, 'ABCD'[j]), lambda it, qi=qi, j=j: it['rq'][qi]['tag_ids'].__setitem__(j, ROW))
        if not read:
            def no_miss(it, qi=qi):
                x = it['rq'][qi]
                x['tag_ids'] = [OPP if t in (OFF, TASK) else t for t in x['tag_ids']]
                x['cites'] = [c or [x['proof'][0]] for c in x['cites']]
            try_items(w + ': no choice that is true to the data and misses the claim', no_miss)

            def one_tag(it, qi=qi):
                x = it['rq'][qi]
                x['tag_ids'] = [t if t == 'ok' else OPP for t in x['tag_ids']]
                x['cites'] = [c or [x['proof'][0]] for c in x['cites']]
            try_items(w + ': the same label on all three other choices', one_tag)

    def pad_answers(it, group):
        for x in it['rq']:
            if x['group'] == group:
                x['choices'][x['ans']] = x['choices'][x['ans']].rstrip('.') + ', which is the point that the text goes on to make in its last few lines.'
    for g in ('lesson', 'practice', 'exit'):
        try_items(g + ': every answer made the longest choice', lambda it, g=g: pad_answers(it, g))

    def pad_quick(it):
        for x in it['quick']:
            if x['item'] == 'choose' and x['kind'] not in FIXED:
                x['choices'][x['ans']] += ' and that is the point the line goes on to make'
    try_items('quick choices: every answer made the longest choice', pad_quick)

    def trim_other(it):
        # the other way to make the pattern: cut the choices that are not the answer in most practice questions
        n = 0
        for x in it['rq']:
            if x['group'] == 'practice' and n < 10:
                n += 1
                for j in range(4):
                    if j != x['ans']:
                        x['choices'][j] = x['choices'][j][:max(12, len(x['choices'][x['ans']]) - 6 - j)]
    try_items('practice: other choices cut shorter than the answer', trim_other)
    for qi, q in enumerate(items['quick']):
        w = q['where']
        sid = w.split()[-1]
        kind = QUICK[sid][3][0]
        try_items(w + ': answer moved', lambda it, qi=qi: it['quick'][qi].__setitem__('ans', (it['quick'][qi]['ans'] + 1) % len(it['quick'][qi]['choices'])))
        try_items(w + ': skill changed', lambda it, qi=qi: it['quick'][qi].__setitem__('skill_id', OTHER_SKILL[it['quick'][qi]['skill_id']]))
        try_items(w + ': explanation removed', lambda it, qi=qi: it['quick'][qi].__setitem__('why', ''))
        try_items(w + ': a note removed', lambda it, qi=qi: it['quick'][qi]['notes'].pop(sorted(it['quick'][qi]['notes'])[0]))
        if kind in ('match', 'claim'):
            try_items(w + ': an option renamed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(2, 'Does nothing'))
            try_items(w + ': the question removed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', it['quick'][qi]['text'].rsplit(' What do', 1)[0]))
            if bump(q['text']):
                try_items(w + ': a number in the statement changed', lambda it, qi=qi: it['quick'][qi].__setitem__('text', bump(it['quick'][qi]['text'])))
        elif kind == 'value':
            try_items(w + ': the answer option changed', lambda it, qi=qi: it['quick'][qi]['choices'].__setitem__(it['quick'][qi]['ans'], it['quick'][qi]['choices'][it['quick'][qi]['ans']] + '0'))
        else:
            for j in range(len(q['choices'])):
                if bump(q['choices'][j]):
                    try_items('%s: a number in option %d changed' % (w, j + 1), lambda it, qi=qi, j=j: it['quick'][qi]['choices'].__setitem__(j, bump(it['quick'][qi]['choices'][j])))
    for fi in range(len(items['figs'])):
        try_items('quick display %d: a number changed' % (fi + 1), lambda it, fi=fi: damage_fig(it['figs'][fi]))
    try_items('a display above the quick items removed', lambda it: it['figs'].pop())
    try_items('a taught skill dropped', lambda it: it['taught'].pop(SC))
    try_items('a My Answers row dropped', lambda it: it['skill_order'].pop())
    try_items('an older id in the mistake table', lambda it: it['mistakes']['opp'].__setitem__('id', 'reversed'))
    try_items('a quotation recorded for a sheet with no quotations', lambda it: it.__setitem__('snippets', [['x', 'four words of it']]))
    # the page
    for i, L in enumerate(PRACTICE):
        n, a = i + 1, 'ABCD'.index(L)
        o = (a + 1) % 4
        m = re.search(r'\{"n": %d, "ans": %d,' % (n, a), page)
        try_page('page Q%d: key changed' % n, m.group(0) if m else '', '{"n": %d, "ans": %d,' % (n, o))
        try_page('page Q%d: skill tag changed' % n, '<div class="q rq" id="q%d" data-skill="%s"' % (n, PRACTICE_SKILL[i]), '<div class="q rq" id="q%d" data-skill="coe-quant"' % n)
        mm = re.search(r'<label class="choice" id="c%d_%d" data-m="[^"]*" data-lab="[^"]*">' % (n, o), page)
        try_page('page Q%d: label removed from a choice' % n, mm.group(0) if mm else '', '<label class="choice" id="c%d_%d">' % (n, o))
        try_page('page Q%d: label added to the answer' % n, '<label class="choice" id="c%d_%d">' % (n, a), '<label class="choice" id="c%d_%d" data-m="text.off-claim" data-lab="On the topic, off the claim">' % (n, a))
        try_page('page Q%d: an older mistake id on a choice' % n, mm.group(0) if mm else '', re.sub(r'data-m="(?:text|data)\.', 'data-m="', mm.group(0)) if mm else '')
        at = page.find('<div class="q rq" id="q%d"' % n)
        try_at('page Q%d: its table or graph removed' % n, r'<div class="fig" data-fig="', lambda m: '<div class="figure" data-kind="', start=at)
    for m in list(re.finditer(r'<div class="lq rlq(?: sumq)?" data-ans="(\d)"', page)):
        try_page('page lesson: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'<div class="lq exitq rexit" id="exit\d" data-ans="(\d)"', page)):
        try_page('page exit: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 4))
    for m in list(re.finditer(r'class="sk (?:tapq|jumpq chooseq)" id="\w+" data-ans="(\d)"', page)):
        try_page('page quick item: answer changed', m.group(0), m.group(0)[:-2] + '%d"' % ((int(m.group(1)) + 1) % 3))
    # what is drawn: every display, damaged one at a time
    starts = [m.start() for m in re.finditer(r'<div class="fig" data-fig="', page)]
    for k, (at, name) in enumerate(zip(starts, PAGE_FIGS)):
        t = FIGS[name]['type']
        tag = 'page, display %d (%s)' % (k + 1, name)
        try_at(tag + ': title changed', r'<div class="fig-title">', lambda m: m.group(0) + 'About ', start=at)
        if t == 'table':
            try_at(tag + ': a cell changed', r'<td>([\d,.]+)</td>', lambda m: '<td>%s</td>' % bump(m.group(1)), start=at)
            try_at(tag + ': a head changed', r'<th scope="col">', lambda m: m.group(0) + 'Old ', start=at)
            try_at(tag + ': two rows exchanged', r'(<tr><th scope="row"[^>]*>.*?</tr>)(<tr><th scope="row"[^>]*>.*?</tr>)', lambda m: m.group(2) + m.group(1), start=at)
        else:
            try_at(tag + ': a label of the vertical axis changed', r'text-anchor="end">([\d,.]+)</text>(?=<line[^>]*/><text x="[\d.]+" y="[\d.]+" text-anchor="end">)',
                   lambda m: 'text-anchor="end">%s</text>' % bump(m.group(1)), start=at)
            try_at(tag + ': the title of the vertical axis changed', r'(<text class="fg-ax" transform="[^"]*" text-anchor="middle">)', lambda m: m.group(1) + 'Total ', start=at)
            if t == 'bar':
                try_at(tag + ': a bar drawn taller', r'(<path class="fg-b\d" d="M[\d.]+ [\d.]+ v-)([\d.]+)', lambda m: m.group(1) + '%.1f' % (float(m.group(2)) + 9), start=at)
                try_at(tag + ': a bar drawn shorter', r'(<path class="fg-b\d" d="M[\d.]+ [\d.]+ v-)([\d.]+)( a[^>]*/>)(?=<text|<path class="fg-b\d" d="M[\d.]+ [\d.]+ v-[\d.]+ a[^>]*/><text)',
                       lambda m: m.group(1) + '%.1f' % max(0.0, float(m.group(2)) - 9) + m.group(3), start=at)
                try_at(tag + ': a label under the bars changed', r'(text-anchor="middle">)([^<]+)(</text>)', lambda m: m.group(1) + m.group(2) + ' B' + m.group(3), start=at)
                if len(FIGS[name]['series']) > 1:
                    try_at(tag + ': the colors of two bars exchanged', r'<path class="fg-b0"', lambda m: '<path class="fg-b1"', start=at)
            elif t == 'line':
                try_at(tag + ': a point moved up', r'(<polyline points="[\d.]+,)([\d.]+)', lambda m: m.group(1) + '%.1f' % (float(m.group(2)) - 8), start=at)
                try_at(tag + ': the last point moved down', r'(<polyline points="[^"]*,)([\d.]+)(")', lambda m: m.group(1) + '%.1f' % (float(m.group(2)) + 8) + m.group(3), start=at)
                try_at(tag + ': a label along the bottom changed', r'(text-anchor="middle">)([^<]+)(</text>)', lambda m: m.group(1) + m.group(2) + '0' + m.group(3), start=at)
            else:
                try_at(tag + ': a dot moved up', r'(<circle cx="[\d.]+" cy=")([\d.]+)(" r="4.5")', lambda m: m.group(1) + '%.1f' % (float(m.group(2)) - 8) + m.group(3), start=at)
                try_at(tag + ': a dot moved right', r'(<circle cx=")([\d.]+)(" cy="[\d.]+" r="4.5")', lambda m: m.group(1) + '%.1f' % (float(m.group(2)) + 9) + m.group(3), start=at)
                try_at(tag + ': a dot removed', r'<circle cx="[\d.]+" cy="[\d.]+" r="4.5"[^>]*/>', lambda m: '', start=at)
            if len(FIGS[name].get('series', [])) > 1:
                try_at(tag + ': a name on the key changed', r'(<div class="fig-key"><span>.*?)(</span>)', lambda m: m.group(1) + ' two' + m.group(2), start=at)
    try_page('page: the note under a table changed', 'One AU is the average distance from Earth to the Sun.', 'One AU is the average distance from Mars to the Sun.')
    anchor = 'True is not enough.'
    try_page('page: em dash in copy', anchor, anchor + ' \u2014 all of it')
    try_page('page: the word trap', anchor, anchor + ' Avoid the trap.')
    try_page('page: the word wrong', anchor, anchor + ' Skip the wrong choices.')
    try_page('page: exclamation point', anchor, anchor[:-1] + '!')
    try_page('page: stray link', 'href="https://learningcurvecollective.com"', 'href="https://example.com/x"')
    try_page('page: footer line removed', FOOTER, '')
    try_page('page: results box removed', 'id="missRows"', 'id="missRowz"')
    try_page('page: a reason quotes words not in the text', '<span class="each-why">', '<span class="each-why"><em>purple elephants</em> ')
    try_page('page: label meaning removed', '"On the topic, off the claim":', '"On the topic, off the clai":')
    try_page('page: a label that says wrong', '"Read a different row, column or line"', '"Read the wrong row, column or line"', 0)
    try_page('page: the print pattern removed', 'id="fgHatch"', 'id="fgHatchx"')
    first = [q for q in items['rq'] if q['group'] == 'practice'][0]
    lead = re.match(r"[A-Za-z ,]+", first['text']).group(0).rstrip()
    try_page('page, %s: underline added' % first['where'], lead, '<u>' + lead[:20] + '</u>' + lead[20:])
    print('planted errors: %d made, %d caught' % (made, caught))
    for x in missed:
        print('  MISSED:', x)
    return made == caught


def main(argv):
    page = open(argv[0], encoding='utf-8').read()
    items = json.load(open(argv[1], encoding='utf-8'))
    problems = check_items(items) + check_page(page, items)
    n_rq, n_quick = len(items['rq']), len(items['quick'])
    for p in problems:
        print('PROBLEM', p)
    print('%d questions with a reason and a truth test for every choice, %d quick items and %d tables and graphs checked against this checker\'s own key, skill tags and data: %d problem(s)'
          % (n_rq, n_quick, len(PAGE_FIGS), len(problems)))
    if '--planted' in argv:
        if problems:
            print('fix the problems above before planting errors')
            return 1
        return 0 if planted(page, items) else 1
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
