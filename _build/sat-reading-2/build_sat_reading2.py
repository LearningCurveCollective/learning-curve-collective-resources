#!/usr/bin/env python3
"""Builds SAT Reading 2: Three Strategies, Mixed Review.

    python3 build_sat_reading2.py [output folder]

Reads content.py (every word a student reads), shell.css, engine.js and
logo-base64.txt from this folder and writes one self-contained HTML file.
With no argument the file is written beside this script.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content as C  # noqa: E402


def read(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


def js_question(q):
    return dict(
        n=q['n'], kind=q['kind'], label=q['label'], domain=q['domain'], intro=q.get('intro', ''),
        text=q['text'], prompt=q['prompt'], options=q['options'], answer=q['answer'],
        tap=q['tap'], tapPrompt=q['tap_prompt'], proof=q['proof'], need=q['need'], ok=q['ok'],
        proofNote=q['proof_note'], why=q['why'], knock=q['knock'], gist=q['gist'],
        qtype=q['qtype'], stemKey=q['stem_key'], job=q['job'], method=q['method'],
        sheet=q['sheet'], choicesWithStem=q['choices_with_stem'])


def data_json():
    data = dict(
        title=C.TITLE, storageKey=C.STORAGE_KEY,
        questions=[js_question(q) for q in C.QUESTIONS],
        strategies=C.STRATEGIES, qtypes=[list(t) for t in C.QTYPES],
        routeNotes=C.ROUTE_NOTES, sheets={k: list(v) for k, v in C.SHEETS.items()},
        cross={k: list(v) for k, v in C.CROSS.items()}, demo=C.DEMO)
    return json.dumps(data, ensure_ascii=False, indent=0).replace('</', '<\\/')


def link(key, text=None):
    name, href = C.SHEETS[key]
    return '<a class="inlink" href="%s">%s</a>' % (href, text or name)


TILE_COLORS = ['#21442B', '#DDA25E', '#8B5E3C']


def game_plan():
    tiles = ''
    for i, s in enumerate(C.STRATEGIES):
        tiles += ('<div class="strat-tile" style="border-color:%s;"><div class="strat-num" style="background:%s;">%d</div>'
                  '<div class="strat-name">%s</div><div class="strat-desc">%s</div>'
                  '<button class="btn ghost" onclick="goTab(\'%s\')">Open this tab</button></div>'
                  % (TILE_COLORS[i], TILE_COLORS[i], i + 1, s['name'], s['line'], s['tab']))
    proof_rows = [
        ('Words in context', 'The clue: the words near the blank, or near the word, that tell you what it must mean.',
         link('wic', 'Words in Context: Strategy')),
        ('Purpose of a sentence', 'The sentence before it and the sentence after it.', ''),
        ('Main idea', 'The sentence that covers the whole text, often the first or the last.', ''),
        ('Evidence', 'The claim that the evidence has to support.', ''),
        ('Inference', 'The facts you have to combine.', ''),
        ('Sentence boundaries', 'The words on each side of the blank: sentence or fragment?', link('g2', 'Grammar 2')),
        ('Commas', 'The piece that lifts out, the word that tells you which one, or the subject and its verb.',
         link('g3', 'Grammar 3') + ', ' + link('g4', 'Grammar 4') + ', ' + link('g5', 'Grammar 5')),
        ('Transitions', 'The sentence before the blank and the sentence with it.', link('g1', 'Grammar 1')),
        ('Student notes', 'The goal stated in the question.', link('r1', 'Reading 1')),
    ]
    rows = ''.join('<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td></tr>' % r for r in proof_rows)
    return '''
<div class="section-header"><div class="section-number">1</div><h2>What This Sheet Is</h2></div>
<div class="card">
<p>This sheet is a mixed review. It has 12 SAT-style questions that cover the Reading and Writing skills taught in this library so far: words in context, the purpose of a sentence, main idea, evidence, inference, sentence boundaries, commas, transitions, and student notes.</p>
<p>On the SAT, each Reading and Writing question comes with its own short text of 25 to 150 words, and questions that test similar skills are grouped together. The 12 questions here follow that format.</p>
<p>The same 12 questions appear on three tabs. Each tab walks you through them with a different strategy, so you can compare the strategies and see which one suits you on each type of question.</p>
</div>

<div class="section-header"><div class="section-number">2</div><h2>The Three Strategies</h2></div>
<div class="card" style="border-left-color:var(--green-dark);">
<p>Each strategy is a different order for the same work.</p>
<div class="strat-row">%(tiles)s</div>
</div>
<div class="idea-box"><strong>Why compare?</strong> Many students find that one order feels natural for reading questions and another for grammar questions. Working the same questions three ways shows you which is which.</div>

<div class="section-header"><div class="section-number">3</div><h2>The Move Each Strategy Shares: Find the Proof</h2></div>
<div class="card">
<p>A correct answer is supported by something you can point to: a clue, a sentence, or a requirement in the question. On each question in this sheet, you tap the part that proves the answer. Then the sheet shows the proof in gold, so you can compare it with what you marked.</p>
<p><strong>Try it here.</strong></p>
<div id="demo" style="margin-top:10px;"></div>
</div>

<div class="section-header"><div class="section-number">4</div><h2>What the Proof Looks Like</h2></div>
<div class="card" style="border-left-color:var(--green-dark);">
<p>The proof is a different kind of thing on each type of question. Knowing what to look for is most of the work.</p>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Question type</th><th>What to mark</th><th>Taught in</th></tr></thead><tbody>%(rows)s</tbody></table></div>
<p class="swipe-note">On a phone, swipe the table sideways to see every column.</p>
</div>

<div class="section-header"><div class="section-number">5</div><h2>How to Use This Sheet</h2></div>
<div class="card">
<p><strong>1.</strong> Pick one strategy tab and work all 12 questions. There is no time limit here.</p>
<p><strong>2.</strong> Open the next strategy tab and work the same 12 questions with the new strategy. You will already know the answers, so pay attention to the route: what you read first, what you marked, and how long it took.</p>
<p><strong>3.</strong> Open Compare to see your three runs side by side, and write your takeaway.</p>
<p><strong>4.</strong> Answers and Evidence lists the 12 questions with the proof and the reason for each choice.</p>
<p class="small">Your answers save automatically in this browser, so you can return to them later. They are not sent to your tutor automatically. To share them, use the download button on the Compare tab.</p>
</div>
<div class="idea-box">As you practice, start by identifying the question type. Then decide which strategy makes more sense for it, and check that your answer addresses what the question asks.</div>
''' % dict(tiles=tiles, rows=rows)


def compare_tab():
    fit_rows = [
        ('Words in context', 'Text first or Question first', 'The question is worded the same way on most of these, so start with the clue in the text.'),
        ('Purpose, main idea, inference', 'Text first', 'It is hard to say what a text adds up to before you have read it.'),
        ('Evidence', 'Question first, then Check each choice', 'The choices are new information, so each one has to be tested against the claim.'),
        ('Sentence boundaries and commas', 'Question first', 'The answer depends on the sentence with the blank.'),
        ('Transitions', 'Question first', 'You can go straight to the sentence before the blank and the sentence with it.'),
        ('Student notes', 'Question first, then Check each choice', 'The goal is in the question, and you can often answer without the notes.'),
    ]
    rows = ''.join('<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td></tr>' % r for r in fit_rows)
    return '''
<div id="compare-live">
<div class="section-header"><div class="section-number">1</div><h2>Your Three Runs</h2></div>
<div class="card"><div id="cmp-top"></div></div>

<div class="section-header"><div class="section-number">2</div><h2>Question by Question</h2></div>
<div class="card" style="border-left-color:var(--green-dark);"><div id="cmp-byq"></div></div>

<div class="section-header"><div class="section-number">3</div><h2>Where Each Strategy Often Fits</h2></div>
<div class="card">
<p>These are starting points that many students find useful. Your own results above matter more.</p>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Question type</th><th>Often a good fit</th><th>Why</th></tr></thead><tbody>%(rows)s</tbody></table></div>
<p class="swipe-note">On a phone, swipe the table sideways to see every column.</p>
</div>

<div class="section-header"><div class="section-number">4</div><h2>How Each Strategy Felt</h2></div>
<div class="card" style="border-left-color:var(--green-dark);">
<p>Rate each strategy you tried. How a strategy feels matters, because you will use it under time limits on test day.</p>
<div id="cmp-feel" style="margin-top:8px;"></div>
</div>

<div class="section-header"><div class="section-number">5</div><h2>Your Key Takeaway</h2></div>
<div class="card">
<p>Write one sentence you can use on test day. Make it an if-then.</p>
<textarea class="take" id="f-take" maxlength="400" placeholder="If the question is about punctuation, then I will read the question first." aria-label="Your key takeaway"></textarea>
</div>

<div class="section-header"><div class="section-number">6</div><h2>Save or Share</h2></div>
<div class="card" style="border-left-color:var(--green-dark);">
<p>Your answers are saved in this browser, but they are not sent to your tutor automatically. To share them, enter your name and download your results.</p>
<input class="name" id="f-name" type="text" maxlength="80" placeholder="Your name (optional)" aria-label="Your name">
<button class="btn" id="dl-report">Download my results</button>
<p style="margin-top:14px;"><button class="linkbtn" id="clear-all">Clear all of my work</button></p>
</div>
</div>
''' % dict(rows=rows)


def answers_tab():
    return '''
<div class="section-header"><div class="section-number">1</div><h2>Answers and Evidence</h2></div>
<p style="margin-bottom:16px;">Each question is shown with its proof in gold, the correct answer, and the reason for each choice. Work at least one strategy tab before you read this page.</p>
<div id="answers-live"></div>
'''


def page():
    logo = read('logo-base64.txt').strip()
    tabs = [
        ('Start here', [('plan', 'core', 'Game Plan')]),
        ('Strategies', [(s['tab'], 'study', '%d %s' % (i + 1, s['name'])) for i, s in enumerate(C.STRATEGIES)]),
        ('Review', [('compare', 'practice', 'Compare'), ('answers', 'practice', 'Answers and Evidence')]),
    ]
    rows, first = '', True
    for label, btns in tabs:
        rows += '<div class="tab-row"><span class="tab-row-label">%s</span>' % label
        for name, group, text in btns:
            rows += ('<button class="tab-button%s" data-tab="%s" data-group="%s" onclick="switchTab(\'%s\', this)">%s</button>'
                     % (' active' if first else '', name, group, name, text))
            first = False
        rows += '</div>'
    runs = ''.join('<div id="tab-%s" class="tab-content"><div id="run-%s" class="run"></div></div>\n' % (s['tab'], s['key'])
                   for s in C.STRATEGIES)
    lib_head = ('<a href="../../index.html" class="lib-back" style="display:inline-block;margin-top:6px;'
                'font-size:13px;font-weight:600;color:var(--gold, #DDA25E);text-decoration:none;">'
                '&larr; Back to the library</a>')
    lib_foot = ('<p class="lib-back-foot" style="margin:0 0 10px;font-size:14px;font-weight:600;">'
                '<a href="../../index.html" style="color:var(--gold-light, #E8C08A);text-decoration:none;">'
                '&larr; Back to the library</a></p>')
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s | Interactive Worksheet</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&display=swap" rel="stylesheet">
<style>
%(css)s</style>
</head>
<body>
<div class="header">
    <div class="header-left">
        <div class="header-logo"><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" aria-label="Learning Curve Collective home" style="display:flex;width:100%%;height:100%%;align-items:center;justify-content:center;"><img src="%(logo)s" alt="Learning Curve Collective logo"></a></div>
        <div class="header-text">
            <h1>%(title)s</h1>
            <div class="subtitle">INTERACTIVE WORKSHEET</div>%(lib_head)s
        </div>
    </div>
    <div class="header-right">
        <a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="font-family: 'Switzer', 'Space Grotesk', sans-serif; font-size: 18px; font-weight: 700; letter-spacing: 0.5px; color: white; text-decoration: none;">Learning Curve Collective</a>
        <div class="subtitle" style="margin-top: 4px;">SAT Reading &amp; Writing &bull; Reading Part 2 &bull; Mixed Review</div>
    </div>
</div>
<div class="container">
    <div class="tab-buttons">%(rows)s</div>
    <div id="tab-plan" class="tab-content active">%(plan)s</div>
%(runs)s    <div id="tab-compare" class="tab-content">%(compare)s</div>
    <div id="tab-answers" class="tab-content">%(answers)s</div>
</div>
<div class="footer">%(lib_foot)s
    <p><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="color: white; text-decoration: none; font-family: 'Switzer', 'Space Grotesk', sans-serif; font-weight: 700; letter-spacing: 0.5px;">Learning Curve Collective</a>: %(title)s</p>
    <p style="font-size: 12px; margin-top: 10px;"><a href="https://learningcurvecollective.com" target="_blank" rel="noopener" style="color: var(--gold-light); text-decoration: none;">learningcurvecollective.com</a></p>
</div>
<script>
window.SHEET_DATA = %(data)s;
</script>
<script>
%(engine)s</script>
</body>
</html>
''' % dict(title=C.TITLE, css=read('shell.css'), logo=logo, lib_head=lib_head, lib_foot=lib_foot, rows=rows,
           plan=game_plan(), runs=runs, compare=compare_tab(), answers=answers_tab(),
           data=data_json(), engine=read('engine.js'))


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else HERE
    path = os.path.join(out_dir, C.FILE_NAME)
    html = page()
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote %s (%d bytes, %d questions)' % (path, len(html.encode('utf-8')), len(C.QUESTIONS)))


if __name__ == '__main__':
    main()
