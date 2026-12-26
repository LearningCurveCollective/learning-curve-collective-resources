#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet is Statistics 2 of the SAT Math series: populations and samples, parameters
and statistics, random samples and bias, estimating a population count from a sample, margin of error,
observational studies and experiments (what each lets you conclude), and the names of the sampling
methods (unstarred). All questions use original numbers and contexts.

Source: Tips 61 and 62 of the prep book Torin assigns (question types only, new numbers, our wording).
The book's formula for computing a margin of error from a z-value is left out on purpose: these
questions give the margin of error and ask what it means. Center, spread and data displays are in
Statistics 1 (Center, Spread and Data Displays), which this sheet links back to. This is the last sheet
in the work-through order, so it carries no next-topic link.

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report).
The two figures are number lines, drawn here as plain SVG. No rule carries a Desmos badge: on this
sheet Desmos is only a calculator for the estimates.
Answer key: verify_studies.py (same folder) recomputes every answer."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, 'catalog.js')):
    parent = os.path.dirname(ROOT)
    assert parent != ROOT, 'repo root with catalog.js not found above this script'
    ROOT = parent
sys.path.insert(0, HERE)
import series_links
try:
    import desmos_voice as voice                      # the LCC voice table for shell and results-kit copy
except ImportError:                                   # e.g. when this file sits in the skill folder without it
    sys.path.insert(0, os.path.join(ROOT, '_build', 'skill-update-sat-math-topic-sheet', 'scripts'))
    import desmos_voice as voice

SRC = ROOT + '/test-prep/sat/SAT-Math-1-Linear-Equations.html'
OUT = ROOT + '/test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
STAT1_URL = SITE + 'test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html'
STAT1_NAME = 'Center, Spread and Data Displays'
RATIO_URL = SITE + 'test-prep/sat/SAT-Math-5-Ratios-Rates-Proportions.html'
PCT_URL = SITE + 'test-prep/sat/SAT-Math-6-Percentages.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

MATH_RE = re.compile(r'\$\$.*?\$\$|\$(?:\\.|[^$\\])+?\$', re.S)


def nw(s):
    """Keep inline math glued to the punctuation that follows it (house style)."""
    out, pos = [], 0
    for m in MATH_RE.finditer(s):
        out.append(s[pos:m.start()])
        seg, end = m.group(0), m.end()
        if not seg.startswith('$$'):
            pm = re.match(r'[.,:;?!]+(?=\s|<|$)', s[end:])
            if pm:
                out.append('<span class="nw">' + seg + pm.group(0) + '</span>')
                pos = end + pm.end()
                continue
        out.append(seg)
        pos = end
    out.append(s[pos:])
    return ''.join(out)


def nw_all(o):
    if isinstance(o, str):
        return nw(o)
    if isinstance(o, list):
        return [nw_all(v) for v in o]
    if isinstance(o, dict):
        return {k: (v if k in ('desmos', 'accept', 'fig', 'type', 'diff', 'sec') else nw_all(v)) for k, v in o.items()}
    return o


STAR = '<span class="star">&#9733;</span>'


def rule(n, name, ess, body):
    tag = (STAR if ess else '') + 'Rule ' + str(n)
    return ('<div class="ref-rule' + (' ess' if ess else '') + '"><div class="ref-rule-line"><span class="rtag">' + tag +
            '</span><span class="rname">' + name + '</span></div>\n' + body.strip('\n') + '\n</div>\n')


def frow(label, math_):
    return '<div class="frow"><div class="flabel">' + label + '</div><div class="fmath">' + math_ + '</div></div>\n'


def ex(letter, text):
    return '<div class="ref-ex"><span class="exlab">Example ' + letter + '</span>' + text + '</div>\n'


def note(text):
    return '<div class="ref-note">' + text + '</div>\n'


def mistake(n, name, text):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake ' + str(n) + '</span><span class="rname">' +
            name + '</span></div><div class="ref-ex">' + text + '</div></div>\n')


def figslot(name):
    return '<div class="fig-slot" data-fig="' + name + '"></div>\n'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell."""
    return ('<div class="tbl-wrap"><table class="cases"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td>' + c + '</td>' for c in r[1:]) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


def vtab(xname, xs, yname, ys):
    """A small table of values, the way the SAT prints one inside a question."""
    return ("<table class='vtab'><tr><th>" + xname + "</th>" + ''.join('<td>' + v + '</td>' for v in xs) + "</tr><tr><th>" + yname + "</th>" +
            ''.join('<td>' + v + '</td>' for v in ys) + "</tr></table>")


# ---------------------------------------------------------------- TAB 1: RULES
STAT1_LINK = '<a href="' + STAT1_URL + '" ' + A_STYLE + '>' + STAT1_NAME + '</a>'
PCT_LINK = '<a href="' + PCT_URL + '" ' + A_STYLE + '>Percentages</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">The questions on this sheet rarely ask for a long calculation. They describe a study and ask what it lets you say. Three ideas do most of the work. A random sample can speak for the population it was drawn from. An estimate from a sample comes with a margin of error. Only random assignment to treatments supports a cause-and-effect conclusion. Rules 1 and 2 cover populations, samples and bias. Rules 3 and 4 cover estimates and margin of error. Rule 5 covers observational studies and experiments, and Rule 6 lists the names of the sampling methods, which come up less often. As you practice, start by identifying the question type. Then decide whether it needs a calculation or a careful reading of how the study was done, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span></div>
''',
    rule(1, 'Population, sample, parameter, statistic', True,
         lead(r'The population is the whole group a question is about. A sample is the part of that group that was measured. Each one has its own numbers, and many questions depend on keeping the two apart.') +
         fbox(frow('population', r'every member of the group you want to know about'),
              frow('sample', r'the members that data were collected from'),
              frow('parameter', r'a number that describes the population, such as its mean. It is usually unknown'),
              frow('statistic', r'a number that describes the sample. It is used to estimate the parameter'),
              frow('census', r'data collected from every member of the population. A census gives the parameter itself')) +
         ex('A', r'A school has $1{,}260$ students. A counselor chooses $90$ of them at random and asks how long each one slept last night. The mean for the $90$ students is $7.2$ hours. The population is all $1{,}260$ students, and the sample is the $90$ who were asked. The number $7.2$ is a statistic. The parameter is the mean for all $1{,}260$ students, which the counselor does not know.') +
         ex('B', r'A factory tests $250$ of the $30{,}000$ batteries it made in one week, and $4\%$ of the tested batteries fail. The $4\%$ is a statistic, because it describes the $250$ batteries in the sample. The percent of all $30{,}000$ batteries that would fail is the parameter.') +
         note(r'Some courses write $\bar{x}$ for a sample mean and $\mu$ for a population mean. The questions on this sheet can be answered with the words alone. For the mean, the median and the standard deviation themselves, see ' + STAT1_LINK + r'.')),
    rule(2, 'A random sample speaks for its own population', True,
         lead(r'In a random sample, each member of the population has the same chance of being chosen. A random sample tends to resemble its population, so its results can be applied to that population. There are two limits. The results apply only to the population the sample was drawn from. A sample chosen in a way that favors some members is biased, and its results may lean in one direction.') +
         fbox(frow('random sample', r'chosen by chance from the whole population. Its results can be generalized to that population'),
              frow('how far to generalize', r'to the group the sample was drawn from, and not to a larger or a different group'),
              frow('biased sample', r'some members are more likely to be chosen than others, or people decide for themselves whether to take part'),
              frow('signs of possible bias', r'one place or one time of day, volunteers, or a group with a special interest in the question'),
              frow('sample size', r'a larger sample does not repair a biased method. A large biased sample is still biased')) +
         ex('A', r'A researcher chooses $150$ card holders at random from the list of one city library and asks how many books each one read last month. The results can be generalized to the card holders of that library. They do not describe all residents of the city, and they do not describe card holders at other libraries.') +
         ex('B', r'A city wants to know whether its residents support a new bike lane. Asking $300$ people at a bicycle shop is likely to give a biased sample, because people who ride bicycles are more likely to be there. Choosing $300$ residents at random from a list of all residents is a better plan.') +
         ex('C', r'A news site posts a poll, and $5{,}000$ readers answer it. The sample is large, but the readers chose for themselves whether to answer. People with strong opinions are more likely to respond, so the result may not represent all readers.')),
    rule(3, 'Estimate a population count from a sample', True,
         lead(r'When a sample is random, the fraction of the sample with a trait is the best estimate of the fraction of the population with that trait. To estimate a count, multiply that fraction by the size of the population.') +
         fbox(frow('sample proportion', r'number in the sample with the trait $\div$ sample size'),
              frow('estimated count', r'sample proportion $\times$ population size'),
              frow('a mean', r'the sample mean is the estimate of the population mean'),
              frow('wording', r'the result is an estimate, so write "about" and do not treat it as an exact count')) +
         ex('A', r'An orchard has $2{,}400$ trees. In a random sample of $80$ trees, $14$ have leaf rust. The sample proportion is $14 \div 80 = 0.175$. The estimate is $0.175 \times 2{,}400 = 420$, so about $420$ trees in the orchard have leaf rust.') +
         ex('B', r'In a random sample of $120$ customers of a store, $35\%$ use the store&#39;s app. The store has $5{,}600$ customers. The estimate is $0.35 \times 5{,}600 = 1{,}960$ customers. The sample size of $120$ is not part of this calculation, because the percent is already given.') +
         note(r'This is a proportion: part over whole in the sample equals part over whole in the population. For more on percents of a quantity, see ' + PCT_LINK + r'.')),
    rule(4, 'Margin of error: a range of plausible values', True,
         lead(r'An estimate from a sample is rarely equal to the true value for the population. The margin of error says how far from the estimate the true value could reasonably be. Subtract it and add it to get a range of plausible values for the population.') +
         fbox(frow('plausible values', r'from estimate $-$ margin of error to estimate $+$ margin of error'),
              frow('what the range describes', r'the population parameter, such as the mean or the percent for the whole population. It does not describe individual members, and it does not describe the sample'),
              frow('working backward', r'the estimate is the middle of the range, and the margin of error is half the width of the range'),
              frow('sample size', r'a larger random sample from the same population usually gives a smaller margin of error'),
              frow('how sure', r'the values are plausible, not certain. The true value is likely to be in the range, and it can still fall outside it')) +
         figslot('r4') +
         ex('A', r'In a random sample of the voters in a town, $62\%$ support a new library. The margin of error is $4\%$. Since $62 - 4 = 58$ and $62 + 4 = 66$, it is plausible that between $58\%$ and $66\%$ of all the voters in the town support the library.') +
         ex('B', r'A random sample of a company&#39;s employees has a mean commute of $23.4$ minutes, with a margin of error of $1.8$ minutes. Since $23.4 - 1.8 = 21.6$ and $23.4 + 1.8 = 25.2$, plausible values for the mean commute of all the employees run from $21.6$ to $25.2$ minutes. This does not say that each employee has a commute in that range. One employee may travel $5$ minutes and another $70$.') +
         ex('C', r'A report gives a range of plausible values from $13.7$ to $18.3$. The estimate is the middle: $\dfrac{13.7 + 18.3}{2} = 16$. The margin of error is half the width: $\dfrac{18.3 - 13.7}{2} = 2.3$.') +
         note(r'Each question on this sheet gives the margin of error or the range. A statistics course shows how to compute a margin of error from the sample size and the spread of the data. Here the skill is reading it correctly.')),
    rule(5, 'Random assignment and cause and effect', True,
         lead(r'In an observational study, researchers record what happens and change nothing. A survey is one kind of observational study. In an experiment, researchers give a treatment to some subjects and compare them with subjects who did not receive it. When chance decides who receives the treatment, the groups are alike on average at the start, so a difference at the end can be attributed to the treatment.') +
         fbox(frow('observational study', r'no treatment is assigned. It can show an association between two things. It cannot show that one causes the other'),
              frow('experiment', r'a treatment is assigned. With random assignment, it can support a cause-and-effect conclusion'),
              frow('control group', r'the subjects who do not receive the treatment. They are the comparison'),
              frow('two separate questions', r'Who does the result apply to? Look at how the subjects were selected. Can it show cause? Look at whether the treatment was assigned at random')) +
         table(['', 'Treatment assigned at random', 'No random assignment'],
               [['Subjects are a random sample of a population', 'cause and effect, for that population', 'an association, for that population'],
                ['Subjects are volunteers or a convenient group', 'cause and effect, for subjects like the ones in the study', 'an association, for the subjects in the study']]) +
         ex('A', r'A survey of a random sample of $400$ adults in a county finds that the adults who walk each day report better sleep than the adults who do not. Nothing was assigned, so this is an observational study. It supports an association between daily walking and better sleep for adults in the county. It does not show that walking causes better sleep. For example, adults who already sleep well may have more energy for walking.') +
         ex('B', r'A researcher recruits $200$ volunteers with knee pain. Chance decides which $100$ follow a stretching routine and which $100$ continue as usual. After two months, the stretching group reports less pain on average. The assignment was random, so the routine is the likely cause of the difference. The subjects were volunteers, so the conclusion applies to people like them and not to all people with knee pain.')),
    rule(6, 'Names for sampling methods', False,
         lead(r'Some questions name the way a sample was chosen. The first four methods in this table use chance, so each can produce a sample that represents the population. The last two do not use chance, and they often produce biased samples.') +
         table(['Method', 'How the sample is chosen'],
               [['simple random', 'each member has the same chance, for example when a computer picks names from the full list'],
                ['systematic', r'a random starting point, then every $k$th member of an ordered list, where $k$ is the population size divided by the sample size'],
                ['stratified', 'the population is divided into groups whose members are alike, such as grade levels, and a random sample is taken from each group'],
                ['cluster', 'the population is divided into groups, such as classrooms. Some groups are chosen at random, and everyone in a chosen group is included'],
                ['convenience', 'whoever is easiest to reach. This method is not random'],
                ['voluntary response', 'people decide for themselves whether to respond. This method is not random']]) +
         ex('A', r'A club has $1{,}800$ members on a numbered list and wants a systematic sample of $60$ members. The interval is $k = 1{,}800 \div 60 = 30$. Choose a starting point at random from the first $30$ members, then take every $30$th member after it.') +
         note(r'Stratified and cluster samples both divide the population into groups. A stratified sample takes some members from each group. A cluster sample takes all the members of some groups.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common reading and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'applying a result to a larger group', r'A random sample of the seniors at one school describes the seniors at that school. It does not describe all the students at the school, and it does not describe seniors at other schools. Check which group the sample was drawn from.'),
    mistake(2, 'reading the range as a range for individuals', r'A mean of $30$ with a margin of error of $2$ says that the population mean is plausibly between $28$ and $32$. It does not say that each member of the population has a value between $28$ and $32$.'),
    mistake(3, 'treating plausible as certain', r'A margin of error gives values that are reasonable for the population. Choose the answer that says "plausible" or "likely". Be careful with answers that say the true value must be in the range, or that it equals the estimate.'),
    mistake(4, 'reading a cause into an observational study', r'If the subjects chose their own groups, a difference between the groups shows an association. A cause-and-effect conclusion needs an experiment in which the treatment is assigned at random.'),
    mistake(5, 'trusting a sample because it is large', r'A poll that $8{,}000$ people chose to answer can be less reliable than a random sample of $300$. Check how the sample was chosen before you look at its size.'),
    mistake(6, 'using the whole width as the margin of error', r'For a range from $44$ to $52$, the width is $52 - 44 = 8$ and the margin of error is half of that: $8 \div 2 = 4$. The estimate is the middle of the range, which is $48$.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Population, sample, parameter, statistic",
  "rule": r"population: the whole group &nbsp;·&nbsp; sample: the part that was measured &nbsp;·&nbsp; parameter describes the population &nbsp;·&nbsp; statistic describes the sample",
  "say": r"Before you read the answer choices, name the population and the sample in your own words. Then ask of each number in the question: does it describe the whole group, or only the part that was measured?",
  "prob": r"A wildlife agency wants to know the mean length of the trout in a lake. Workers net $65$ trout, measure them and release them. The mean length of the $65$ trout is $31.4$ centimeters. Name the population, the sample, the statistic and the parameter.",
  "sol": r"<strong>Given:</strong> $65$ trout were measured, and their mean length is $31.4$ centimeters.<br><strong>Population.</strong> All the trout in the lake. That is the group the agency wants to know about.<br><strong>Sample.</strong> The $65$ trout that were measured.<br><strong>Statistic.</strong> $31.4$ centimeters. It describes the sample.<br><strong>Parameter.</strong> The mean length of all the trout in the lake. It is unknown, and $31.4$ is the estimate of it.",
  "trap": r"Calling $31.4$ centimeters the mean length of all the trout in the lake. It is the mean of the $65$ trout that were measured.",
  "micro": {"mc": True, "q": r"A company checks $300$ of the $12{,}000$ phones it made in March and finds that $2\%$ of the checked phones have a cracked screen. The number $2\%$ is a", "opts": ["parameter", "statistic"], "correct": 1,
            "exp": r"The $2\%$ describes the $300$ phones in the sample, so it is a statistic."}},
 {"ess": True, "name": "Rule 2: A random sample speaks for its own population",
  "rule": r"random sample: each member has the same chance &nbsp;·&nbsp; generalize only to the population it was drawn from &nbsp;·&nbsp; a large biased sample is still biased",
  "say": r"For each plan, ask two things. Did chance choose the sample? Did each member of the population have a chance to be in it? If either answer is no, look for the members who were left out.",
  "prob": r"A principal wants to estimate the percent of the $940$ students at a school who would join a robotics club. Which plan gives a sample whose result can be generalized to all the students at the school?<br><strong>Plan 1:</strong> ask each student in the two computer science classes.<br><strong>Plan 2:</strong> ask $70$ students chosen at random from the full school list.<br><strong>Plan 3:</strong> post a form on the school website and count the students who fill it in.",
  "sol": r"<strong>Given:</strong> the population is all $940$ students.<br><strong>Plan 1.</strong> Students in computer science classes are more likely to be interested in robotics, and students outside those classes have no chance of being asked. The sample is biased.<br><strong>Plan 3.</strong> The students decide for themselves whether to respond. Interested students are more likely to fill in the form, so the sample is biased.<br><strong>Plan 2.</strong> Chance chooses the $70$ students, and each of the $940$ students has the same chance.<br><strong>Answer:</strong> Plan 2.",
  "trap": r"Choosing Plan 3 because it could collect the most responses. The number of responses does not change how they were collected.",
  "micro": {"mc": True, "q": r"A random sample of the 11th graders at one high school is surveyed about homework time. The results can be generalized to", "opts": ["all high school students in the state", "all students at the school", "all 11th graders at the school", "only the students who were surveyed"], "correct": 2,
            "exp": r"The sample was drawn from the 11th graders at that school, so that is the population it describes."}},
 {"ess": True, "name": "Rule 3: Estimate a population count from a sample",
  "rule": r"sample proportion = number with the trait ÷ sample size &nbsp;·&nbsp; estimated count = sample proportion × population size",
  "say": r"Find three numbers in the question: the sample size, the number in the sample with the trait, and the population size. Divide first to get the sample proportion. Then multiply by the population size.",
  "prob": r"A warehouse holds $7{,}500$ jars. An inspector chooses $150$ jars at random and finds that $9$ of them have a loose lid. Based on the sample, about how many jars in the warehouse have a loose lid?",
  "sol": r"<strong>Given:</strong> a population of $7{,}500$ jars, a random sample of $150$ jars, and $9$ loose lids in the sample.<br><strong>Step 1: the sample proportion.</strong> $9 \div 150 = 0.06$.<br><strong>Step 2: scale to the population.</strong> $0.06 \times 7{,}500 = 450$.<br><strong>Answer:</strong> about $450$ jars.<br><strong>Check:</strong> $450 \div 7{,}500 = 0.06$, the same proportion as in the sample. ✓",
  "trap": r"Stopping at $9$, which counts only the jars in the sample, or dividing by the population size where the sample size belongs.",
  "micro": {"q": r"In a random sample of $60$ of the $1{,}500$ seats in a theater, $8$ need repair. The estimate for the number of seats in the theater that need repair is", "accept": ["200"],
            "exp": r"The theater has $1{,}500 \div 60 = 25$ times as many seats as the sample, and $8 \times 25 = 200$."}},
 {"ess": True, "name": "Rule 4: Margin of error: a range of plausible values",
  "rule": r"plausible values: estimate − margin to estimate + margin &nbsp;·&nbsp; the range describes the population parameter &nbsp;·&nbsp; margin = half the width of the range",
  "say": r"Write the range first. Then read each claim against it. A claim about the whole population is supported only when it agrees with the plausible values.",
  "prob": r"A random sample of the residents of a town was asked about a plan for a new park. Based on the sample, an estimated $47\%$ of all the residents support the plan, with a margin of error of $2\%$. What are the plausible values for the percent of all the residents who support the plan? Is it plausible that more than half of the residents support it?",
  "sol": r"<strong>Given:</strong> an estimate of $47\%$ and a margin of error of $2\%$.<br><strong>Step 1: the range.</strong> $47 - 2 = 45$ and $47 + 2 = 49$. Plausible values run from $45\%$ to $49\%$.<br><strong>Step 2: the claim.</strong> More than half means more than $50\%$. The plausible values stop at $49\%$.<br><strong>Answer:</strong> between $45\%$ and $49\%$ of all the residents plausibly support the plan. The sample does not support the claim that more than half do.",
  "trap": r"Reading the range as a statement about the sample. The percent for the sample is already known. The range describes all the residents of the town.",
  "micro": {"q": r"A report gives plausible values for a population mean from $52.6$ to $58.2$. The margin of error is", "accept": ["2.8", "14/5"],
            "exp": r"The width is $58.2 - 52.6 = 5.6$, and half of the width is $5.6 \div 2 = 2.8$."}},
 {"ess": True, "name": "Rule 5: Random assignment and cause and effect",
  "rule": r"random selection: who the result applies to &nbsp;·&nbsp; random assignment: whether the treatment caused the difference",
  "say": r"Ask the two questions separately. How were the subjects selected? That tells you who the result applies to. Was the treatment assigned at random? That tells you whether a cause-and-effect conclusion is supported.",
  "prob": r"A researcher recruits $120$ volunteers who have trouble falling asleep. A computer assigns $60$ of them at random to drink herbal tea each evening and the other $60$ to drink warm water. After four weeks, the tea group falls asleep faster on average than the water group. What can the researcher conclude?",
  "sol": r"<strong>Given:</strong> $120$ volunteers, with $60$ assigned at random to each drink.<br><strong>Can it show cause?</strong> Yes. Chance decided who drank the tea, so the two groups were alike on average at the start. The tea is the likely cause of the difference.<br><strong>Who does it apply to?</strong> The subjects were volunteers and not a random sample of a larger population. The result applies to people like the volunteers in the study.<br><strong>Answer:</strong> the tea likely helped these volunteers fall asleep faster. The study does not support the same conclusion for all adults.",
  "trap": r"Applying the result to all adults because the assignment was random. Random assignment answers the cause question. Random selection answers the question of who the result applies to.",
  "micro": {"mc": True, "q": r"A study finds that students who eat breakfast have a higher mean test score than students who do not. The students decided for themselves whether to eat breakfast. Does the study show that eating breakfast causes higher scores?", "opts": ["yes", "no"], "correct": 1,
            "exp": r"No treatment was assigned, so this is an observational study. It shows an association and not a cause."}},
 {"ess": False, "name": "Rule 6: Names for sampling methods",
  "rule": r"systematic: random start, then every $k$th member &nbsp;·&nbsp; $k$ = population size ÷ sample size",
  "say": r"For a systematic sample, divide the population size by the sample size to get the interval. The starting point is chosen at random, and the interval does the rest.",
  "prob": r"A gym has $2{,}100$ members, listed in the order in which they joined. The manager wants a systematic sample of $75$ members. What interval should the manager use, and how is the sample chosen?",
  "sol": r"<strong>Given:</strong> a population of $2{,}100$ members and a sample of $75$ members.<br><strong>Step 1: the interval.</strong> $k = 2{,}100 \div 75 = 28$.<br><strong>Step 2: the sample.</strong> Choose a starting point at random from the first $28$ members. Then take every $28$th member after it.<br><strong>Check:</strong> $75 \times 28 = 2{,}100$, so the sample reaches the end of the list. ✓",
  "trap": r"Starting with the first name on the list. A random starting point is what gives each member a chance of being chosen.",
  "micro": {"q": r"A list has $1{,}170$ names. A systematic sample of $45$ names takes every $k$th name. Then $k =$", "accept": ["26"],
            "exp": r"$k = 1{,}170 \div 45 = 26$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. Population, sample, parameter, statistic", "items": [
   {"mc": True, "q": r"A poll asks $800$ of a state&#39;s registered voters one question. The $800$ voters are the", "opts": ["population", "sample"], "correct": 1, "exp": r"The $800$ voters are the part that was asked. The population is all the registered voters in the state."},
   {"mc": True, "q": r"A librarian records the number of pages in each book in a small library and finds the mean. That mean is a", "opts": ["parameter", "statistic"], "correct": 0, "exp": r"Each book in the population was counted, so the mean describes the whole population."},
   {"mc": True, "q": r"A biologist weighs $35$ of the frogs in a pond. The mean weight of the $35$ frogs is a", "opts": ["parameter", "statistic"], "correct": 1, "exp": r"It describes the $35$ frogs in the sample."},
   {"mc": True, "q": r"A farmer wants to know the mean weight of the pumpkins in a field and weighs $25$ of them. The population is", "opts": ["the 25 pumpkins that were weighed", "all the pumpkins in the field", "all the pumpkins grown in the state"], "correct": 1, "exp": r"The farmer wants to know about the pumpkins in that field."},
   {"mc": True, "q": r"Data are collected from each member of a population. This is called a", "opts": ["census", "sample", "statistic"], "correct": 0, "exp": r"A census includes the whole population."},
 ]},
 {"sec": "B. Random samples and bias", "items": [
   {"mc": True, "q": r"To learn about all the students at a school, a teacher surveys the students who are in the library at lunch. This is", "opts": ["a random sample", "a convenience sample"], "correct": 1, "exp": r"The teacher asked the students who were easy to reach. Students who do not use the library at lunch had no chance of being asked."},
   {"mc": True, "q": r"A computer chooses $85$ names at random from a list of all the employees of a company. The results can be generalized to", "opts": ["all the employees of the company", "all the workers in the city", "only the 85 employees"], "correct": 0, "exp": r"The sample is random, and it was drawn from the employees of that company."},
   {"mc": True, "q": r"A radio host asks listeners to call in with an opinion, and $2{,}000$ listeners call. The sample is", "opts": ["representative, because it is large", "likely biased, because the callers chose themselves"], "correct": 1, "exp": r"The callers decided for themselves whether to take part. A large sample does not repair that."},
   {"mc": True, "q": r"A random sample of the members of one hiking club is asked about trail fees. The results apply to", "opts": ["all hikers", "all the members of that club", "the members of all hiking clubs"], "correct": 1, "exp": r"The sample was drawn from the members of that one club."},
   {"mc": True, "q": r"Which sample of a town&#39;s residents is least likely to be biased?", "opts": ["shoppers at one store on a Saturday", "residents chosen at random from a list of all residents", "residents who answer an online poll", "the first 100 people to arrive at a town meeting"], "correct": 1, "exp": r"Chance chooses the sample, and each resident has the same chance."},
 ]},
 {"sec": "C. Estimates from a sample", "items": [
   {"q": r"In a random sample of students at a school, $30\%$ walk to school. The school has $700$ students. The estimated number of students at the school who walk is", "accept": ["210"], "exp": r"$0.30 \times 700 = 210$."},
   {"q": r"In a random sample of $96$ light bulbs from a shipment, $12$ are dim. The shipment has $4{,}000$ bulbs. The estimated number of dim bulbs in the shipment is", "accept": ["500"], "exp": r"$12 \div 96 = 0.125$, and $0.125 \times 4{,}000 = 500$."},
   {"q": r"In a random sample of $45$ members of a club, $18$ prefer morning meetings. The club has $320$ members. The estimated number of members who prefer morning meetings is", "accept": ["128"], "exp": r"$18 \div 45 = 0.4$, and $0.4 \times 320 = 128$."},
   {"q": r"In a random sample of $200$ voters in a town, $46\%$ favor a measure. The town has $9{,}000$ voters. The estimated number of voters in the town who favor the measure is", "accept": ["4140"], "exp": r"$0.46 \times 9{,}000 = 4{,}140$. The sample size of $200$ is not needed, because the percent is given."},
   {"q": r"In a random sample of $75$ of the hens on a farm, $21$ are brown. The best estimate for the percent of all the hens on the farm that are brown is (number only)", "accept": ["28"], "exp": r"$21 \div 75 = 0.28$, which is $28\%$. The sample percent is the estimate for the farm."},
 ]},
 {"sec": "D. Margin of error", "items": [
   {"q": r"An estimate is $54\%$ with a margin of error of $5\%$. The least plausible value, in percent, is", "accept": ["49"], "exp": r"$54 - 5 = 49$."},
   {"q": r"An estimate is $31\%$ with a margin of error of $4\%$. The greatest plausible value, in percent, is", "accept": ["35"], "exp": r"$31 + 4 = 35$."},
   {"q": r"A mean is estimated as $18.6$ with a margin of error of $0.9$. The least plausible value of the population mean is", "accept": ["17.7"], "exp": r"$18.6 - 0.9 = 17.7$."},
   {"q": r"Plausible values for a population mean run from $26$ to $34$. The margin of error is", "accept": ["4"], "exp": r"The width is $34 - 26 = 8$, and $8 \div 2 = 4$."},
   {"q": r"Plausible values for a population mean run from $7.4$ to $9.8$. The estimate is", "accept": ["8.6", "43/5"], "exp": r"The estimate is the middle of the range: $\dfrac{7.4 + 9.8}{2} = 8.6$."},
   {"mc": True, "q": r"Two random samples are taken from the same population. One has $100$ members and the other has $900$. Which sample is expected to give the smaller margin of error?", "opts": ["the sample of 100", "the sample of 900"], "correct": 1, "exp": r"A larger random sample from the same population usually gives a smaller margin of error."},
   {"mc": True, "q": r"A random sample gives a mean of $12$ hours with a margin of error of $2$ hours. Which statement is supported?", "opts": ["Each member of the population has a value from 10 to 14 hours.", "The population mean is plausibly from 10 to 14 hours."], "correct": 1, "exp": r"The range $12 - 2 = 10$ to $12 + 2 = 14$ describes the population mean. It does not describe individual members."},
 ]},
 {"sec": "E. Studies and conclusions", "items": [
   {"mc": True, "q": r"Researchers record the diets and the heart rates of $500$ adults and change nothing. This is an", "opts": ["observational study", "experiment"], "correct": 0, "exp": r"No treatment was assigned."},
   {"mc": True, "q": r"A researcher assigns plants at random to one of two fertilizers and compares their growth. This is an", "opts": ["observational study", "experiment"], "correct": 1, "exp": r"The researcher assigned the treatment."},
   {"mc": True, "q": r"Which feature of a study makes a cause-and-effect conclusion possible?", "opts": ["a large sample", "random assignment to treatments", "a survey with many questions"], "correct": 1, "exp": r"Random assignment makes the groups alike on average at the start, so a difference can be attributed to the treatment."},
   {"mc": True, "q": r"Which feature of a study makes it possible to generalize to a population?", "opts": ["random assignment to treatments", "a random sample from that population", "a control group"], "correct": 1, "exp": r"A random sample tends to resemble the population it was drawn from."},
   {"mc": True, "q": r"An observational study finds that people who own a dog walk more than people who do not. The study supports", "opts": ["the claim that owning a dog causes more walking", "an association between owning a dog and walking more"], "correct": 1, "exp": r"The people chose for themselves whether to own a dog, so the study shows an association."},
 ]},
 {"sec": "F. Sampling methods", "items": [
   {"q": r"A population has $3{,}150$ members. A systematic sample of $90$ members takes every $k$th member. Then $k =$", "accept": ["35"], "exp": r"$k = 3{,}150 \div 90 = 35$."},
   {"mc": True, "q": r"A school chooses $20$ students at random from each of its four grades. This is a", "opts": ["cluster sample", "stratified sample", "systematic sample", "convenience sample"], "correct": 1, "exp": r"The population is divided into grades, and a random sample is taken from each grade."},
   {"mc": True, "q": r"A district chooses $6$ of its $50$ schools at random and surveys all the teachers at those $6$ schools. This is a", "opts": ["cluster sample", "stratified sample", "systematic sample", "simple random sample"], "correct": 0, "exp": r"Whole groups are chosen at random, and everyone in a chosen group is included."},
   {"mc": True, "q": r"After a random start, a store surveys every $15$th customer who enters. This is a", "opts": ["cluster sample", "stratified sample", "systematic sample", "voluntary response sample"], "correct": 2, "exp": r"A random start and then a fixed interval make a systematic sample."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A city has $20{,}000$ households. In a random sample of $500$ households in the city, $85$ have a rooftop solar panel. Based on the sample, which of the following is the best estimate of the number of households in the city that have a rooftop solar panel?",
  "options": ["$85$", "$340$", "$3{,}400$", "$16{,}600$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a population of $20{,}000$ households, a random sample of $500$, and $85$ households with a panel in the sample.<br><br><strong>The sample proportion.</strong> $85 \div 500 = 0.17$.<br><strong>Scale to the population.</strong> $0.17 \times 20{,}000 = 3{,}400$.<br><strong>Check:</strong> the city has $20{,}000 \div 500 = 40$ times as many households as the sample, and $85 \times 40 = 3{,}400$. ✓",
  "trap": r"Choice A is the count in the sample. Choice D is the estimate for the households without a panel: $20{,}000 - 3{,}400 = 16{,}600$."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"To estimate the mean number of hours of sleep for the students at a college, a researcher selected $130$ students at random from the residents of one dormitory. The mean for the sample was $6.8$ hours. To which of the following groups can the result be generalized?",
  "options": ["All the students at the college", "All the students who live in that dormitory", "All college students in the country", "Only the $130$ students in the sample"], "correct": 1,
  "sol": r"<strong>Given:</strong> a random sample of $130$ students, drawn from the residents of one dormitory.<br><br>A random sample describes the population it was drawn from. Each resident of the dormitory had a chance of being chosen, and no other student did. The result can be generalized to the students who live in that dormitory.",
  "trap": r"Choice A names the group the researcher wanted to study. The sample was not drawn from that whole group, so students who live elsewhere are not represented."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"Based on a random sample, a researcher estimates that the mean mass of the apples in an orchard is $172$ grams, with a margin of error of $6$ grams. What is the greatest plausible value, in grams, of the mean mass of all the apples in the orchard?",
  "label": "greatest plausible value =", "accept": ["178"],
  "sol": r"<strong>Given:</strong> an estimate of $172$ grams and a margin of error of $6$ grams.<br><br>The plausible values run from estimate $-$ margin to estimate $+$ margin. The greatest one is $172 + 6 = 178$ grams.",
  "trap": r"Subtracting. $172 - 6 = 166$ is the least plausible value, and the question asks for the greatest."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A marine biologist selected a random sample of $55$ sea turtles from the turtles that nest on a beach. The mean shell length in the sample was $84$ centimeters, with an associated margin of error of $2.5$ centimeters. Which of the following is the best interpretation of these results?",
  "options": ["Each sea turtle that nests on the beach has a shell length between $81.5$ and $86.5$ centimeters.", "The mean shell length of all the sea turtles that nest on the beach is $84$ centimeters.", "It is plausible that the mean shell length of all the sea turtles that nest on the beach is between $81.5$ and $86.5$ centimeters.", "Each sea turtle in the sample has a shell length between $81.5$ and $86.5$ centimeters."], "correct": 2,
  "sol": r"<strong>Given:</strong> a sample mean of $84$ centimeters and a margin of error of $2.5$ centimeters.<br><br><strong>The range.</strong> $84 - 2.5 = 81.5$ and $84 + 2.5 = 86.5$.<br><strong>What it describes.</strong> The range gives plausible values for the mean of the whole population, which is all the sea turtles that nest on the beach. Choice C says this.",
  "trap": r"Choices A and D describe individual turtles. A margin of error describes a mean, and single turtles can be well outside the range. Choice B treats the estimate as the true value."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A researcher surveyed a random sample of $600$ adults in a large city. On average, the adults in the sample who garden each week reported less stress than the adults who do not garden. Which of the following conclusions is best supported by the survey?",
  "options": ["Gardening each week causes adults in the city to have less stress.", "There is an association between gardening each week and less stress for adults in the city.", "There is an association between gardening each week and less stress for all adults.", "No conclusion can be drawn, because the adults were not assigned to groups."], "correct": 1,
  "sol": r"<strong>Given:</strong> a survey of a random sample of $600$ adults in one city. No treatment was assigned.<br><br><strong>Can it show cause?</strong> No. A survey is an observational study, so it supports an association only.<br><strong>Who does it apply to?</strong> The sample is random and was drawn from the adults in the city, so the association can be generalized to the adults in that city.",
  "trap": r"Choice A reads a cause into an observational study. Choice C applies the result to a larger group than the one that was sampled."},
 {"ess": True, "type": "ne", "diff": "Medium", "fig": "p6",
  "stem": r"Based on a random sample, a report gives a range of plausible values for the percent of a county&#39;s voters who support a measure. The range is shown on the number line. What is the margin of error, in percent? (Enter the number only.)",
  "label": "margin of error =", "accept": ["3.5", "7/2"],
  "sol": r"<strong>Given:</strong> a range from $36.5\%$ to $43.5\%$.<br><br><strong>The width.</strong> $43.5 - 36.5 = 7$.<br><strong>Half the width.</strong> $7 \div 2 = 3.5$, so the margin of error is $3.5\%$.<br><strong>Check:</strong> the estimate is the middle of the range, $40\%$. Then $40 - 3.5 = 36.5$ and $40 + 3.5 = 43.5$. ✓",
  "trap": r"Entering $7$, the whole width of the range. The margin of error is the distance from the estimate to either end."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"The manager of a public swimming pool wants to estimate the percent of the pool&#39;s $1{,}350$ members who would use the pool before 6 a.m. Which of the following methods of choosing a sample is most likely to give a result that represents all the members?",
  "options": ["Asking the members who are at the pool at 6 a.m. on a Monday", "Asking the first $90$ members who reply to an email", "Asking $90$ members of the pool&#39;s swim team", "Asking $90$ members chosen at random from the membership list"], "correct": 3,
  "sol": r"<strong>Given:</strong> the population is all $1{,}350$ members.<br><br>In choice D, chance chooses the sample and each member has the same chance. In choice A, the members who are already at the pool early are the ones most likely to want early hours. In choice B, the members decide for themselves whether to reply. In choice C, the swim team is one group with its own schedule.",
  "trap": r"Choosing a method because it is easy to carry out. Ask who has no chance of being in the sample, or who is more likely to be in it."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A researcher tested a vocabulary app at a middle school with $480$ students. The researcher selected $100$ of the students at random. Half of the $100$ students were assigned at random to use the app for six weeks, and the other half did not use it. At the end, the students who used the app had improved more on a vocabulary test, on average. Which of the following is an appropriate conclusion?",
  "options": ["The app is likely to improve vocabulary scores for students at this middle school.", "The app is likely to improve vocabulary scores for all middle school students.", "The app is likely to improve vocabulary scores for anyone who uses it.", "No conclusion about the app can be drawn, because only $100$ students took part."], "correct": 0,
  "sol": r"<strong>Given:</strong> $100$ students chosen at random from the $480$ students at one school, with the app assigned at random.<br><br><strong>Can it show cause?</strong> Yes. The app was assigned at random, so it is the likely cause of the difference.<br><strong>Who does it apply to?</strong> The students were a random sample of the students at this school, so the conclusion applies to the students at this school.",
  "trap": r"Choices B and C stretch the result past the school. Students at other schools had no chance of being selected."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A polling group surveyed a random sample of $250$ adults in a city and estimated the percent of adults in the city who ride a bus each week, with a margin of error of $6\%$. The group plans a second survey on the same question. Which of the following plans is most likely to give a smaller margin of error?",
  "options": ["Surveying $100$ adults in the city, chosen at random", "Surveying $250$ adults at bus stops in the city", "Surveying $1{,}000$ adults in the city, chosen at random", "Surveying the same $250$ adults a second time"], "correct": 2,
  "sol": r"<strong>Given:</strong> a random sample of $250$ adults gave a margin of error of $6\%$.<br><br>A larger random sample from the same population usually gives a smaller margin of error. Choice C raises the sample size from $250$ to $1{,}000$ and keeps the sample random.",
  "trap": r"Choice B keeps the size and gives up the random sample. Adults at bus stops are more likely to ride a bus, so that sample is biased."},
 {"ess": False, "type": "ne", "diff": "Medium-hard",
  "stem": r"A factory fills $5{,}400$ bottles in one shift, and the bottles are numbered in order. An inspector takes a systematic sample of $120$ bottles: a starting bottle is chosen at random, and then every $k$th bottle is taken. What is the value of $k$?",
  "label": r"$k =$", "accept": ["45"],
  "sol": r"<strong>Given:</strong> a population of $5{,}400$ bottles and a sample of $120$ bottles.<br><br>The interval is the population size divided by the sample size: $k = 5{,}400 \div 120 = 45$.<br><strong>Check:</strong> $120 \times 45 = 5{,}400$. ✓",
  "trap": r"Dividing the other way. $120 \div 5{,}400$ is the fraction of the bottles that are sampled, and it is not the interval."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A university campus has $3{,}200$ students. Based on a random sample of the students, an estimated $41\%$ prefer online registration, with a margin of error of $4\%$. Which of the following is a plausible number of students on the campus who prefer online registration?",
  "options": ["$1{,}120$", "$1{,}400$", "$1{,}472$", "$1{,}600$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a population of $3{,}200$ students, an estimate of $41\%$ and a margin of error of $4\%$.<br><br><strong>The range of percents.</strong> $41 - 4 = 37$ and $41 + 4 = 45$.<br><strong>The range of counts.</strong> $0.37 \times 3{,}200 = 1{,}184$ and $0.45 \times 3{,}200 = 1{,}440$.<br><strong>Compare.</strong> Only $1{,}400$ is between $1{,}184$ and $1{,}440$.",
  "trap": r"Stopping at the percents. The choices are counts of students, so change each end of the range to a count before you compare."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A company invited its customers to take part in a study of a new running shoe, and $160$ customers volunteered. Half of the volunteers were assigned at random to wear the new shoe, and the other half wore the current shoe. After eight weeks, the group with the new shoe reported fewer blisters on average. Which of the following is an appropriate conclusion?",
  "options": ["The new shoe is likely to reduce blisters for all runners.", "The new shoe is likely to reduce blisters for runners like the volunteers in the study.", "The new shoe is associated with fewer blisters, but the study cannot support a cause-and-effect conclusion.", "No conclusion can be drawn, because the customers were not chosen at random."], "correct": 1,
  "sol": r"<strong>Given:</strong> $160$ volunteers, with the shoe assigned at random.<br><br><strong>Can it show cause?</strong> Yes. The shoe was assigned at random, so a cause-and-effect conclusion is supported for the subjects.<br><strong>Who does it apply to?</strong> The subjects volunteered. They are not a random sample of all runners, so the conclusion applies to runners like them.",
  "trap": r"Choice C would fit an observational study. Choice D overlooks the random assignment, which supports a conclusion about the subjects even without a random sample."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"In a random sample of $250$ households in a town, $45$ have no car. Based on the sample, the town estimates that $1{,}530$ of its households have no car. How many households are in the town?",
  "label": "number of households =", "accept": ["8500"],
  "sol": r"<strong>Given:</strong> $45$ of $250$ households in the sample have no car, and the estimate for the town is $1{,}530$ households.<br><br><strong>The sample proportion.</strong> $45 \div 250 = 0.18$.<br><strong>Work backward.</strong> The estimate is $0.18$ times the number of households, so the number of households is $1{,}530 \div 0.18 = 8{,}500$.<br><strong>Check:</strong> $0.18 \times 8{,}500 = 1{,}530$. ✓",
  "trap": r"Multiplying $1{,}530$ by $0.18$. The estimate is already the part, and the question asks for the whole."},
 {"ess": True, "type": "mc", "diff": "Hard",
  "stem": r"In a random sample of $1{,}100$ voters in a district, $53\%$ said they plan to vote for a measure. The margin of error for the estimate is $4\%$. Which of the following claims is supported by these results?",
  "options": ["More than half of all the voters in the district will vote for the measure.", r"Between $49\%$ and $57\%$ of the voters in the sample plan to vote for the measure.", r"The percent of all the voters in the district who plan to vote for the measure is $53\%$.", "It is plausible that fewer than half of all the voters in the district plan to vote for the measure."], "correct": 3,
  "sol": r"<strong>Given:</strong> an estimate of $53\%$ and a margin of error of $4\%$.<br><br><strong>The range.</strong> $53 - 4 = 49$ and $53 + 4 = 57$. Plausible values for the whole district run from $49\%$ to $57\%$.<br><strong>Read the claims.</strong> The range includes values below $50\%$, such as $49\%$, so it is plausible that fewer than half of the voters plan to vote for the measure.",
  "trap": r"Choice A sounds right because $53\%$ is more than half, but values below $50\%$ are also plausible. Choice B describes the sample, where the percent is known to be $53\%$."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A forest preserve has $6{,}800$ trees. Based on a random sample, an estimated $15\%$ of the trees are oaks, with a margin of error of $2.5\%$. What is the greatest plausible number of oak trees in the preserve?",
  "label": "greatest plausible number =", "accept": ["1190"],
  "sol": r"<strong>Given:</strong> a population of $6{,}800$ trees, an estimate of $15\%$ and a margin of error of $2.5\%$.<br><br><strong>The greatest plausible percent.</strong> $15 + 2.5 = 17.5$.<br><strong>Change it to a count.</strong> $0.175 \times 6{,}800 = 1{,}190$.",
  "trap": r"Using $15\%$ alone, which gives the estimate, $0.15 \times 6{,}800 = 1{,}020$. The question asks for the top of the range."},
 {"ess": True, "type": "mc", "diff": "Hard",
  "stem": r"Two researchers each estimate the mean height of the seedlings in the same greenhouse. Researcher 1 measures a random sample of $50$ seedlings. Researcher 2 measures a random sample of $450$ seedlings. Each researcher computes a margin of error in the same way. Which of the following is most likely to be true?",
  "options": ["The margin of error for Researcher 2 is smaller than the margin of error for Researcher 1.", "The two sample means are equal.", "The sample mean for Researcher 2 is equal to the mean height of all the seedlings.", "The margin of error for Researcher 1 is smaller than the margin of error for Researcher 2."], "correct": 0,
  "sol": r"<strong>Given:</strong> two random samples from the same population, with sizes $50$ and $450$.<br><br>A larger random sample usually gives a smaller margin of error, so the margin of error for the sample of $450$ is likely to be the smaller one. Two samples rarely have equal means, and a sample mean is an estimate of the population mean, so choices B and C are not supported.",
  "trap": r"Choice C treats a large sample as a census. A sample mean stays an estimate, however large the sample is."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"A library has $3{,}000$ books. In a random sample of $125$ of the books, $20$ are damaged. Based on the sample, which is the best estimate of the number of damaged books in the library?", "opts": ["$20$", "$375$", "$480$", "$2{,}520$"], "correct": 2,
  "exp": r"The sample proportion is $20 \div 125 = 0.16$, and $0.16 \times 3{,}000 = 480$."},
 {"q": r"Based on a random sample of a city&#39;s bus riders, an estimated $68\%$ are satisfied with the service, with a margin of error of $3\%$. Which conclusion is appropriate?", "opts": [r"Exactly $68\%$ of all the bus riders in the city are satisfied.", r"It is plausible that between $65\%$ and $71\%$ of all the bus riders in the city are satisfied.", r"Between $65\%$ and $71\%$ of the bus riders in the sample are satisfied.", r"At least $71\%$ of all the bus riders in the city are satisfied."], "correct": 1,
  "exp": r"$68 - 3 = 65$ and $68 + 3 = 71$. The range gives plausible values for all the bus riders in the city."},
 {"q": r"Which study can support a cause-and-effect conclusion?", "opts": ["A survey of a random sample of a population", "An observational study with a very large sample", "An experiment in which the treatments are assigned at random", "A census of a population"], "correct": 2,
  "exp": r"Random assignment makes the groups alike on average at the start, so a difference can be attributed to the treatment."},
]

# ---------------------------------------------------------------- FIGURES (number lines, drawn here as plain SVG)
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character.
def _n(v): return ('%.1f' % v).rstrip('0').rstrip('.')


def numline(w, lo, hi, ticks, bar, alt, est=None, above=()):
    """A number line from lo to hi. ticks: (value, label or ''); bar: (a, b) drawn thick with a dot at each end;
    est: a value marked with a dot and the word 'estimate'; above: (from, to, text) notes centred over a stretch."""
    X = lambda v: 26 + (v - lo) / (hi - lo) * (w - 52)
    y = 62
    s = '<line class="ax" x1="12" y1="%d" x2="%d" y2="%d"/>' % (y, w - 12, y)
    for v, lab in ticks:
        s += '<line class="ax" x1="%s" y1="%d" x2="%s" y2="%d"/>' % (_n(X(v)), y - 5, _n(X(v)), y + 5)
        if lab: s += '<text x="%s" y="%d" text-anchor="middle">%s</text>' % (_n(X(v)), y + 22, lab)
    s += '<line class="dom" x1="%s" y1="%d" x2="%s" y2="%d"/>' % (_n(X(bar[0])), y, _n(X(bar[1])), y)
    for v in bar: s += '<circle class="pt" cx="%s" cy="%d" r="4"/>' % (_n(X(v)), y)
    if est is not None:
        s += '<circle class="pt" cx="%s" cy="%d" r="4"/><text class="sm" x="%s" y="%d" text-anchor="middle">estimate</text>' % (_n(X(est)), y, _n(X(est)), y - 38)
        s += '<line class="dash" x1="%s" y1="%d" x2="%s" y2="%d"/>' % (_n(X(est)), y - 33, _n(X(est)), y - 8)
    for a, b, t in above: s += '<text class="sm" x="%s" y="%d" text-anchor="middle">%s</text>' % (_n((X(a) + X(b)) / 2), y - 14, t)
    return {'w': w, 'h': 96, 'alt': alt, 'svg': s}


SVG_FIGS = {
    'r4': numline(300, 55.5, 68.5, [(58, '58%'), (62, '62%'), (66, '66%')], (58, 66),
                  'a number line with the estimate, 62 percent, in the middle; the margin of error of 4 percent reaches down to 58 percent and up to 66 percent',
                  est=62, above=[(58, 62, '− 4%'), (62, 66, '+ 4%')]),
    'p6': numline(320, 34.5, 45.5, [(35, '35'), (36, ''), (37, ''), (38, ''), (39, ''), (40, '40'), (41, ''), (42, ''), (43, ''), (44, ''), (45, '45')], (36.5, 43.5),
                  'a number line from 35 to 45 with a thick bar that runs from 36.5 to 43.5; the two ends of the bar are labeled 36.5 and 43.5',
                  above=[(35.9, 37.1, '36.5'), (42.9, 44.1, '43.5')]),
}
FIGS_JS = ('var FIGS = {\n' + ',\n'.join('    ' + k + ': ' + json.dumps(v, ensure_ascii=False) for k, v in SVG_FIGS.items()) + '\n};\n' +
           "function fig(name) {\n    var f = FIGS[name];\n    if (!f) return '';\n    if (!f.svg) return graphSVG(f);\n"
           "    return '<svg class=\"fig\" viewBox=\"0 0 ' + f.w + ' ' + f.h + '\" width=\"' + f.w + '\" height=\"' + f.h + '\" role=\"img\" aria-label=\"' + f.alt + '\">' + f.svg + '</svg>';\n}")
N_FIGS = len(SVG_FIGS)

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>how the data were collected decides what you can conclude.</strong> '
              r'A random sample lets you generalize to the population it was drawn from. Random assignment lets you conclude that a treatment caused a difference. '
              r'A margin of error tells you how far the estimate could reasonably be from the true value. Each question asks you to read the study before you read the numbers.')
TAB3_TOOLBAR = ('There is no time limit here. For a typed answer, enter the number only, with no percent sign and no comma. '
                'Sections A to E use the starred rules, and section F covers the unstarred one. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Eleven SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. One includes a number line. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: are you estimating a count, reading a margin of error, or deciding what a study lets you conclude? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it. '
              r'On this sheet it works as a calculator for the estimates. Most of the questions depend on reading how the study was done, and a calculator does not help with that part.')
TAB5_INTRO = (r'These five questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (volunteers in an experiment, an estimate worked backward, a claim about a majority, '
              r'a margin of error changed into a count, two samples of different sizes). '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'All five use the starred rules.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a question describes a study. Make it an if-then. '
                   r'(Shape: “When a question asks what a study shows, I check ______ before I read the choices.”)')


# figure classes on top of the shell's figure styles; the fig-row rules match sheet 3
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .dom { stroke: #BC6C26; stroke-width: 6; stroke-linecap: round; opacity: 0.5; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
.ref-ex .vtab { margin: 2px 0 8px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }'''
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}.fig .shade{fill:rgba(221,162,94,0.25);stroke:none}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}.fig text.it{font-style:italic}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES))

# Quick checks and Skill Practice use word answers here, so the option buttons may hold a phrase: let them wrap and line up left.
PAGE_CSS = '.mc-opt { text-align: left; line-height: 1.35; max-width: 100%; }'


def _clean(o):
    """Content strings may arrive with backslash+quote from r-strings; drop the backslash."""
    if isinstance(o, str): return o.replace('\\"', '"')
    if isinstance(o, list): return [_clean(v) for v in o]
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    return o

def js_data(name, data):
    return 'var ' + name + ' = ' + json.dumps(_clean(nw_all(data)), ensure_ascii=False).replace('</', '<\\/') + ';\n'

def sub1(src, pattern, repl, flags=0, count=1):
    new, n = re.subn(pattern, (repl if callable(repl) else (lambda m: repl)), src, count=count, flags=flags)
    if n != count:
        sys.exit('pattern not found (%d of %d): %r' % (n, count, pattern[:80]))
    return new

def replace_once(src, old, new):
    if src.count(old) != 1:
        sys.exit('expected exactly one occurrence (%d): %r' % (src.count(old), old[:100]))
    return src.replace(old, new)

def replace_n(src, old, new, n):
    if src.count(old) != n:
        sys.exit('expected %d occurrences (%d): %r' % (n, src.count(old), old[:100]))
    return src.replace(old, new)




def build(out=OUT):
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Studies and Margin of Error</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Studies and Margin of Error</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; STUDIES AND MARGIN OF ERROR')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Studies and Margin of Error')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Study Design Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Study design rules</h2>')

    # --- tab 1 body
    start = html.index('<div class="ref-page">') + len('<div class="ref-page">')
    end = html.index('</div>\n    </div>\n\n    <!-- ============ TAB 2')
    html = html[:start] + nw(RULES).rstrip('\n') + '\n' + html[end:]

    # --- tab 2 intro card
    html = replace_once(html,
        '<p>Everything on the rules tab runs on one idea: <strong>a line is a starting value plus a constant rate.</strong> The intercept is where you start, the slope is how fast you move, and every SAT question about lines is asking you to find one of those two numbers, or to compare them across two lines.</p>',
        '<p>' + nw(TAB2_INTRO) + '</p>')
    html = replace_once(html,
        "The walkthrough below takes the rules one at a time, each with a worked example, the trap it pairs with, and a quick check. The starred steps are the essentials. Reading a rule isn't knowing it; the check is the point.",
        "The walkthrough covers each rule with a worked example, a common mistake to watch for, and a short check for understanding. Start with the starred rules, and try each problem on paper before you reveal the solution.")

    # --- tab 3 toolbar
    html = replace_once(html,
        'Untimed. Fractions can be entered as 7/3 or 2.333; both count. Negative slopes need the minus sign.',
        TAB3_TOOLBAR)

    # --- tab 4 and tab 5 intro cards (whole paragraphs)
    html = sub1(html, r'(<div id="tab-gauntlet".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB4_INTRO) + m.group(3), flags=re.S)
    html = sub1(html, r'(<div id="tab-challenge".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB5_INTRO) + m.group(3), flags=re.S)

    # --- tab 6: takeaway prompt and the extra-reps card
    html = replace_once(html,
        'One sentence you will say to yourself the next time a line shows up. Make it an if-then. (Shape: “When a system question says no solution, I ______ before I touch the constants.”)',
        nw(TAKEAWAY_PROMPT))
    html = sub1(html,
        r'<p style="font-size:14px; margin-top:10px;">For skill-by-skill reps.*?</p>\s*<p style="font-size:14px; margin-top:10px;">For the calculator side.*?</p>',
        '<p style="font-size:14px; margin-top:10px;">For the mean, the median, spread and data displays, see <a href="' + STAT1_URL + '" ' + A_STYLE + '>' + STAT1_NAME + ' &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">An estimate from a sample is a proportion. For more practice setting one up, see <a href="' + RATIO_URL + '" ' + A_STYLE + '>Ratios, Rates and Proportions &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For percents of a quantity, see <a href="' + PCT_URL + '" ' + A_STYLE + '>Percentages &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS and fig() (the number lines are plain SVG; the shell's graphSVG stays for coordinate graphs)
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + PAGE_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-studies-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The last one covers an idea that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))

    # --- LCC voice pass: visible shell and results-kit copy (the last entry renames a column for the Desmos sheets only)
    html = voice.apply(html, voice.SHELL[:-1], 'shell')

    dash = chr(8212)                                  # the em dash, written this way so this file contains none
    if dash in html:
        i = html.index(dash)
        sys.exit('em dash found: ' + html[max(0, i - 80):i + 40])
    html = series_links.apply(html, os.path.basename(OUT)[:-len('.html')])          # anchors, badges, links between sheets and question tags
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', N_FIGS, 'figures')


# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS
# Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
# wrong choice a mistake tag (an id of the shared mistake list, mistakes.json), for the question bank, the skill tree and
# the diagnostic. The rules are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7); the format of
# this table, and the command that prints the sheet's tag file, are in sat_tags.py. The table is data only: the page this
# builder writes does not change with it. Tagged by Opus 5.5 (high effort) on 2026-12-26, after the sheet was built.
TAG_SOURCE = 'sat-math-studies-and-margin-of-error'
TAG_TITLE = 'SAT Math 21: Studies and Margin of Error'
TAG_DIFFICULTY = {
    'medium': 'Q3 Q4 Q6 F14 F15 F20 F22 F25 F26 F28 F29 F30 F31',
}
_CAUSE = 'concept.association-as-cause'
_BEYOND = 'concept.beyond-the-sample'
_PARAM = 'Mixed up a statistic (from a sample) and a parameter (from the whole population).'
_EASY = 'Chose a method because it is easy to carry out. Some members have no chance of being asked.'
TAGS = {
    'Q1': ('sample-population-vocabulary', {'A': ('concept', _PARAM)}),
    'Q2': ('sample-generalize-scope', {'A': (_BEYOND, 'Stretched the result to every high school student in the state.'),
            'B': (_BEYOND, 'Stretched the result to every student at the school. Only 11th graders were sampled.'),
            'D': ('concept', 'Thought a random sample speaks only for the people asked.')}),
    'Q3': 'sample-estimate-population-count',
    'Q4': 'margin-of-error-from-interval',
    'Q5': ('association-not-causation', {'A': (_CAUSE, 'No treatment was assigned, so the study shows an association only.')}),
    'Q6': 'sampling-method-names',
    'F1': ('sample-population-vocabulary', {'A': ('concept', 'Called the group that was asked the population.')}),
    'F2': ('sample-population-vocabulary', {'B': ('concept', _PARAM)}),
    'F3': ('sample-population-vocabulary', {'A': ('concept', _PARAM)}),
    'F4': ('sample-population-vocabulary', {'A': ('concept', 'Called the sample the population.'),
            'C': (_BEYOND, 'Took a larger group than the one the farmer wants to know about.')}),
    'F5': ('sample-population-vocabulary', {'B': ('concept', 'Called a count of everyone a sample.'),
            'C': ('concept', 'Took a number for the data-collecting method.')}),
    'F6': ('sampling-random-vs-biased', {'A': ('concept', 'Called a sample of whoever is easy to reach random.')}),
    'F7': ('sample-generalize-scope', {'B': (_BEYOND, 'Stretched the result to every worker in the city.'),
            'C': ('concept', 'Thought a random sample speaks only for the people asked.')}),
    'F8': ('sample-size-vs-randomness', {'A': ('concept.large-sample-trusted', 'The callers chose themselves, and size does not repair that.')}),
    'F9': ('sample-generalize-scope', {'A': (_BEYOND, 'Stretched the result to all hikers.'),
            'C': (_BEYOND, 'Stretched the result to the members of all hiking clubs.')}),
    'F10': ('sampling-random-vs-biased', {'A': ('concept', _EASY),
            'C': ('concept', 'Chose a voluntary response sample. People choose themselves.'),
            'D': ('concept', _EASY)}),
    'F11': 'sample-estimate-population-count',
    'F12': 'sample-estimate-population-count',
    'F13': 'sample-estimate-population-count',
    'F14': 'sample-estimate-population-count',
    'F15': 'sample-estimate-population-count',
    'F16': 'margin-of-error-interval',
    'F17': 'margin-of-error-interval',
    'F18': 'margin-of-error-interval',
    'F19': 'margin-of-error-from-interval',
    'F20': 'margin-of-error-from-interval',
    'F21': ('margin-of-error-sample-size', {'A': ('concept', 'Thought a smaller sample gives a smaller margin of error.')}),
    'F22': ('margin-of-error-interpret', {'A': ('concept.range-for-individuals', 'The range describes the population mean, not each member.')}),
    'F23': ('observational-vs-experiment', {'B': ('concept', 'Called a study with no assigned treatment an experiment.')}),
    'F24': ('observational-vs-experiment', {'A': ('concept', 'Called a study with an assigned treatment observational.')}),
    'F25': ('random-assignment-causation', {'A': ('concept.large-sample-trusted', 'Size does not make the groups alike at the start.'),
            'C': ('concept', 'Took the number of survey questions as what supports a cause.')}),
    'F26': ('sample-generalize-scope', {'A': ('concept', 'Mixed up random assignment (for a cause) with random sampling (to generalize).'),
            'C': ('concept', 'Took a control group as what lets a result be generalized.')}),
    'F27': ('association-not-causation', {'A': (_CAUSE, 'The people chose for themselves whether to own a dog.')}),
    'F28': 'sampling-method-names',
    'F29': ('sampling-method-names', {'A': ('concept', 'Called a random sample from each group a cluster sample.'),
            'C': ('concept', 'Called a random sample from each group a systematic sample.'),
            'D': ('concept', 'Called a random sample a convenience sample.')}),
    'F30': ('sampling-method-names', {'B': ('concept', 'Called whole groups chosen at random a stratified sample.'),
            'C': ('concept', 'Called whole groups chosen at random a systematic sample.'),
            'D': ('concept', 'Called whole groups chosen at random a simple random sample.')}),
    'F31': ('sampling-method-names', {'A': ('concept', 'Called a fixed interval a cluster sample.'),
            'B': ('concept', 'Called a fixed interval a stratified sample.'),
            'D': ('concept', 'Called a sample the store picks a voluntary response sample.')}),
    'P1': ('sample-estimate-population-count', {'A': ('misread.other-quantity', 'Gave the count in the sample.'),
            'B': ('arithmetic.decimal-point', 'Off by a factor of 10: 0.017 x 20,000.'),
            'D': ('misread.other-quantity', 'Gave the estimate for the households without a panel.')}),
    'P2': ('sample-generalize-scope', {'A': (_BEYOND, 'Named the group the researcher wanted, not the one sampled.'),
            'C': (_BEYOND, 'Stretched the result to all college students in the country.'),
            'D': ('concept', 'Thought a random sample speaks only for the people asked.')}),
    'P3': 'margin-of-error-interval',
    'P4': ('margin-of-error-interpret', {'A': ('concept.range-for-individuals', 'Took the range as a range for each turtle on the beach.'),
            'B': ('concept.plausible-as-certain', 'Took the estimate as the true mean.'),
            'D': ('concept.range-for-individuals', 'Took the range as a range for each turtle in the sample.')}),
    'P5': ('study-conclusion-choose', {'A': (_CAUSE, 'Read a cause into an observational study.', 'gap:association-not-causation'),
            'C': (_BEYOND, 'Applied the result to all adults, not the adults of the city.', 'gap:sample-generalize-scope'),
            'D': ('concept', 'Thought an observational study supports no conclusion. It supports an association.')}),
    'P6': 'margin-of-error-from-interval',
    'P7': ('sampling-random-vs-biased', {'A': ('concept', 'Asked the members already at the pool at 6 a.m., who are the likely yes answers.'),
            'B': ('concept', 'Chose a voluntary response sample. Members choose themselves.'),
            'C': ('concept', 'Chose one group of members, the swim team, who are not like the rest.')}),
    'P8': ('study-conclusion-choose', {'B': (_BEYOND, 'Stretched the result to all middle school students.', 'gap:sample-generalize-scope'),
            'C': (_BEYOND, 'Stretched the result to anyone who uses the app.', 'gap:sample-generalize-scope'),
            'D': ('concept', 'Thought 100 students is too few for any conclusion. The sample and the assignment are random.')}),
    'P9': ('margin-of-error-sample-size', {'A': ('concept', 'Chose a smaller sample. A smaller sample gives a larger margin of error.'),
            'B': ('concept', 'Kept the size and gave up the random sample. Adults at bus stops are more likely to ride.', 'gap:sampling-random-vs-biased'),
            'D': ('concept', 'Asking the same people again does not make the sample larger.')}),
    'P10': 'sampling-method-names',
    'P11': ('margin-of-error-interval', {'A': ('unclassified', 'A count below the plausible range (35% of 3,200).'),
            'C': ('unclassified', 'A count above the plausible range (46% of 3,200).'),
            'D': ('unclassified', 'A count above the plausible range (50% of 3,200).')}),
    'C1': ('study-conclusion-choose', {'A': (_BEYOND, 'Stretched the result to all runners. The volunteers were not a random sample.', 'gap:sample-generalize-scope'),
            'C': ('concept', 'Overlooked the random assignment, which supports a cause.', 'gap:random-assignment-causation'),
            'D': ('concept', 'Overlooked the random assignment, which supports a conclusion about the subjects.', 'gap:random-assignment-causation')}),
    'C2': 'sample-estimate-population-count',
    'C3': ('margin-of-error-interpret', {'A': ('concept.plausible-as-certain', 'Took 53% as certain. Values below 50% are plausible too.'),
            'B': ('concept', 'Took the range as a range for the sample, where the percent is known.'),
            'C': ('concept.plausible-as-certain', 'Took the estimate as the true percent.')}),
    'C4': 'margin-of-error-interval',
    'C5': ('margin-of-error-sample-size', {'B': ('concept', 'Thought two random samples give the same mean.'),
            'C': ('concept.large-sample-trusted', 'Took a large sample as a census.'),
            'D': ('concept', 'Thought a smaller sample gives a smaller margin of error.')}),
    'X1': ('sample-estimate-population-count', {'A': ('misread.other-quantity', 'Gave the count in the sample.'),
            'B': ('unclassified', 'No common path to 375 found.'),
            'D': ('misread.other-quantity', 'Gave the estimate for the books that are not damaged.')}),
    'X2': ('margin-of-error-interpret', {'A': ('concept.plausible-as-certain', 'Took the estimate as exact.'),
            'C': ('concept', 'Took the range as a range for the sample.'),
            'D': ('concept', 'Took the top of the range as a floor.')}),
    'X3': ('random-assignment-causation', {'A': ('concept', 'Took a random sample as what supports a cause.'),
            'B': ('concept.large-sample-trusted', 'Size does not make the groups alike at the start.'),
            'D': ('concept', 'Took a census as what supports a cause.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
