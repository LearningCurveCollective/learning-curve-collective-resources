# Intro to Computer Science: sources

Sources of the Intro to Computer Science series (pages in `computer-science/`). One shared shell and one folder per
sheet. Everything a reader sees is written for this series; the shell (tabs, quiz engine, Flashcard Studier with
Anki export) is the library's own.

    shell/           base.css, engine.js, fc_studier.html, logo-base64.txt
    sheet-1-src/     Intro to CS 1: Inside a Computer

## Rebuild and check a sheet

    cd _build/intro-cs/sheet-1-src
    python3 assemble.py ../../../computer-science/Intro-to-CS-1-Inside-a-Computer.html
    python3 verify.py   ../../../computer-science/Intro-to-CS-1-Inside-a-Computer.html

`assemble.py` builds the page from the templates and lints it. `verify.py` works every number, answer key and
figure rule out again on its own and compares; it needs Node. It also holds a fingerprint of every piece of text
(`reviewed_text.txt`), so a changed sentence fails until it has been read and recorded with `python3 verify.py --pin`.

## Files in a sheet folder

| File | What it holds |
|---|---|
| `facts.py` | Every computed number on the page. Templates use `[[name]]`. |
| `figs.py` | The cheat sheet pictures as SVG. Templates use `[[FIG:name]]`. |
| `body_top.html`, `tabs_a.html`, `tabs_b.html`, `practice.html` | The page text: header and cheat sheet, the lessons, the practice tabs. |
| `fc_data.txt` | Flashcards: `deck ||| front ||| back`, records separated by `---`. |
| `quiz.js` | Skill practice and quiz questions. The first choice listed is the correct one; the page shuffles. |
| `model.js` | The rules of the interactive figures, as plain functions that also run in Node. |
| `app.js` | Draws the figures and wires the buttons. |
| `sheet.css` | Styles for this sheet's figures. |

The browser tests and planted-error tools are kept with the project files, not here.
