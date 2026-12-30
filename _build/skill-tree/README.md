# SAT Skill Tree

`test-prep/sat/SAT-Skill-Tree.html` is written by `build_skill_tree.py`. Do not edit the page by hand.

    python3 _build/skill-tree/build_skill_tree.py . --platform _build/skill-tree/data      (from the library root)
    python3 _build/skill-tree/tests/test_skill_tree.py . _build/skill-tree/data            (browser test, 168 checks)

- `template.html` is the page (styles, wording, script). The builder drops the data and the logo into it.
- `data/` is a copy of the diagnostic platform's `skill-map.json`, `mistakes.json` and `tags/` (the working copies
  are in the project files under `diagnostic-platform/`). Refresh the copy, then rebuild, when a sheet is tagged,
  a sheet is filed, or the skills map changes.
- The page changes no sheet. It reads the answers each sheet already saves in the browser and joins them to the
  tags. The top of `build_skill_tree.py` says where each kind of sheet keeps its answers. If a sheet's questions
  stop lining up with its tag file, the build stops and says which question.
- Grammar and Reading sheets: the tree reads the Practice Section (`s.ans`) and every other tagged question (`s.sk`: lesson questions
  `lq<N>` = tag `lesson-NN`, Exit Ticket `exit<N>` = `exit-NN`, Grammar 2's sprint `sp<N>` = `drill-NN`, quick items under their own id).
  For those the first try counts (`f`). The format is in `_build/grammar-commas/README.md`, "What a sheet saves".
- A student hub can show the same page: add `?embed=1` to hide the header, and set
  `window.LCC_SKILL_TREE_STORE = { read: function(key) { ... } }` before the page's script to supply the saved
  answers from the hub's own record.
- Groups: `groups.json` beside the builder gives a long branch one more layer (Form, Structure, and Sense; Boundaries; Nonlinear
  Functions). It is display only: no skill, topic or question id changes, so saved history is untouched. The builder checks that
  every topic named is on that branch and in one group only. A topic in no group stays directly on the branch.
- Study Hub mode: the hub also sets `window.LCC_SKILL_TREE_HUB = { v: 1, name: 'First name', readOnly: false }` before the page's
  script. The wording then speaks of skill checks and the student's Study Hub account instead of sheets and this browser.
  `readOnly: true` is a tutor's view: the page writes nothing, says a finished check was not saved, and hides Load a progress file
  and Clear my history. `recheck()` stays global for the hub to call after a sync. Without the setting the page is unchanged.
- One section at a time: `section: 'math'` or `'rw'` in `LCC_SKILL_TREE_HUB`, and the global `setHubSection('math' | 'rw' | null)` when the hub's
  switch moves. The summary, the drawn tree, the skill list, its search, What to work on next and Mistakes to check then show that section
  only (Foundations go with Math). A running check is left alone and the section applies when it closes.
- Levels: Not tested, Needs practice, Developing, Proficient. Mastered needs mastery-check events (kind 'm'), which only a hub can add.
- History: the page keeps a dated event for each new or changed answer under the storage entry `lcc-skill-tree:events:v1`
  (`{v:1, last:{question: signature}, ev:[{t, q:'source|question', ok, mk, gp, k:'p'|'c'|'m'}]}`). Levels come from that history:
  the latest answer to each question, recent answers weighted more, a corrected retry at half. The numbers are in `RULE` in template.html.
  Spec: https://claude.ai/artifact/4AZR71GduBCtvq5S2u8wsX
- A hub store needs `read(key)` and `write(key, value)`; without `write` the history lasts for the visit only.
  The rule is `levelOf` in `template.html` and is explained on the page's "How this works" tab.

## Skill checks
- The public page holds no check questions and shows no check button. A hub (or a private copy) sets `window.LCC_SKILL_TREE_CHECKS`
  (shape in the comment above `CHECKSRC` in template.html) before the page's script. An open topic in the skill list then offers
  "Check these skills": 8 to 12 unseen questions, no feedback until the end, then one event per answer (kind 'c', or 'm' for a mastery
  check, which is offered once every skill of the topic with questions is Proficient) and a `seen` list in the same history entry.
- A private copy with a pack inside, for trying checks. It refuses to write inside the library, which is a public repository:
    python3 _build/skill-tree/build_skill_tree.py . --platform _build/skill-tree/data --checks PACK.json --out /path/outside/the/library/SAT-Skill-Tree-with-checks.html
- Math in a pack: LaTeX between `$` signs in text, stem, choice text, why and note; `$$...$$` on a line of its own for a display
  equation; `\$` for a money amount. MathJax 3.2.2 (the address the math sheets use) is loaded only when a pack holds a `$`.
  The test serves it from a local copy (`MATHJAX_FILE`, default /tmp/mj/package/es5/tex-svg.js from `npm pack mathjax@3.2.2`).
- Keep an inline formula to about 20 characters: it cannot wrap, and a longer one can run past a 320 px phone. Lone fractions in
  choices read better as `\dfrac`.
- Optional in a pack question: `figure` (inline SVG text with a viewBox, shown under the text and again in the review; scripts,
  styles, links, images and handlers are removed, local `url(#id)` references such as arrowheads are kept) and `figure_alt`;
  a line break inside a choice's text stacks two lines; a typed question has no `choices` and instead
  `accept: ['3/2', '1.5']` and optional `wrong: [{value, mistake, note, gap}]`, matched the way the math sheets match typed answers.
- `<u>...</u>` and `<em>...</em>` in question text, stems, choices, why and notes are kept as marks when they come in complete pairs; all other markup shows as typed.

## The free SAT/PSAT Diagnostic
- The tree reads the result the diagnostic saves in the browser (`lcc-last-submission-<TESTID>`) and records each answered
  question as a first-read event (kind 'd', dated when the test was taken; blanks are skipped). A skill whose only answers are
  from the diagnostic shows a "First read" mark and never more than Developing.
- `data/diagnostic-tags/sat-psat-diagnostic.json` here holds ONLY each question's skill and difficulty. Do not copy the full tag
  file into this repository: the mistake tags on the wrong choices show which choice is right, and the diagnostic hides its key.
  The builder stops if the page's TESTID does not match the tag file.
- Text layout in a pack: an empty line separates paragraphs; lines starting with a bullet or `$$` are one paragraph each; two or more other lines of at most 80 characters are shown as verse (line breaks kept, hanging indent on a wrapped line).
