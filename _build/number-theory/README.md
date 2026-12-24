# Number Theory series: build files

Each sheet in `number-theory/` is one self-contained HTML file built from the source parts here. Fix content in the source parts and rebuild; do not hand-edit the HTML.

## Layout

- `shell/`: parts shared by every sheet in the series. `head.html` (CSS), `engine.js` (tabs, quizzes, flashcards, Next and Back navigation), `fc_markup_example.html` (flashcard tab markup), `logo-base64.txt`. It also holds the proof kit, which a sheet's `assemble.py` and `verify.py` load when the sheet uses it: `proofkit.py` (the layout done while a page is assembled, and the kit's checks), `proofkit.css`, `proofkit.js` and `proofkit_theorems.json` (see "The proof kit" below).
- `sheet-1-src/`: Number Theory 1: Modular Arithmetic.
  - `body_top.html`: header, tab bar and cheat sheet.
  - `tabs_a.html`, `tabs_b.html`: the five study tabs.
  - `practice.html`: the drill, proof builder, quiz and mastery checklist tabs, and "What comes next".
  - `fc_data.txt`: flashcards, one per record (`code ||| front ||| back`, records separated by `---`).
  - `content_data.py`: quizzes, drill, proof builder and checklist data.
  - `app.js`: the interactive widgets. `extra.css`: styles added to the shell for this sheet.
  - `assemble.py`: joins the parts and lints the result. `verify.py`: the math checker.
- `sheet-2-src/`: Number Theory 2: GCD and the Euclidean Algorithm. The same parts, plus two more:
  - `body_top.tpl.html` and `cheat_figures.py`: the twelve cheat-sheet figures are generated. Edit cheat-sheet text in the template and a figure in `cheat_figures.py`, then run `python3 -B _build/number-theory/sheet-2-src/cheat_figures.py`, which rewrites `body_top.html`.
- `sheet-3-src/`: Number Theory 3: Bézout's Identity and the Extended Euclidean Algorithm. Three parts are generated: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every Euclid run, back-substitution chain and extended table, computed by `nt3.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints of reviewed numbers that `verify.py` reads.
- `sheet-4-src/`: Number Theory 4: Primes and Unique Factorization. Built the same way as Sheet 3: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every prime-power form, list of primes or divisors, trial-division run and table, computed by `nt4.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-5-src/`: Number Theory 5: Modular Inverses and Prime Moduli. Built the same way as Sheet 4: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every row of a times table, Euclid run, extended table, list of solutions, units or zero divisors, and inverse pairing, computed by `nt5.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-6-src/`: Number Theory 6: Euler's Totient Function. Built the same way as Sheet 5: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every list of units, table of totients, strike-out count and sum over divisors, computed by `nt6.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-7-src/`: Number Theory 7: Fermat's Little Theorem and Euler's Theorem. Built the same way as Sheet 6: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every list of units, list of powers, order, table of products, table of orders and square-and-multiply table, computed by `nt7.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-8-src/`: Number Theory 8: The Chinese Remainder Theorem. Built the same way as Sheet 7: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every solution of a system, class, pair of building blocks, grid of remainders, grid of units and table for the formula, computed by `nt8.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-9-src/`: Number Theory 9: RSA. Built the same way as Sheet 8: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every extended Euclidean table, square-and-multiply table, table of exponents with their inverses and table of messages with their ciphertexts, computed by `nt9.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.
- `sheet-10-src/`: Number Theory 10: Probability in Cryptography. Built the same way as Sheet 9: `assemble.py` first runs `build_parts.py`, which fills `body_top.tpl.html`, `tabs_a.tpl.html` and `tabs_b.tpl.html` (the cheat-sheet figures, and every table of fingerprints, birthday probabilities and bounds, fingerprint sizes, bit counts and generator outputs, computed by `nt10.py`) and writes `body_top.html`, `tabs_a.html` and `tabs_b.html`. Edit the templates, never those three files. `reviewed_numbers.txt` holds the fingerprints for this sheet.

## Rebuild and check, from the repo root

    python3 -B _build/number-theory/sheet-1-src/assemble.py number-theory/Number-Theory-1-Modular-Arithmetic.html
    python3 -B _build/number-theory/sheet-1-src/verify.py

    python3 -B _build/number-theory/sheet-2-src/assemble.py number-theory/Number-Theory-2-GCD-and-the-Euclidean-Algorithm.html
    python3 -B _build/number-theory/sheet-2-src/verify.py

    python3 -B _build/number-theory/sheet-3-src/assemble.py number-theory/Number-Theory-3-Bezouts-Identity-and-the-Extended-Euclidean-Algorithm.html
    python3 -B _build/number-theory/sheet-3-src/verify.py

    python3 -B _build/number-theory/sheet-4-src/assemble.py number-theory/Number-Theory-4-Primes-and-Unique-Factorization.html
    python3 -B _build/number-theory/sheet-4-src/verify.py

    python3 -B _build/number-theory/sheet-5-src/assemble.py number-theory/Number-Theory-5-Modular-Inverses-and-Prime-Moduli.html
    python3 -B _build/number-theory/sheet-5-src/verify.py

    python3 -B _build/number-theory/sheet-6-src/assemble.py number-theory/Number-Theory-6-Eulers-Totient-Function.html
    python3 -B _build/number-theory/sheet-6-src/verify.py

    python3 -B _build/number-theory/sheet-7-src/assemble.py number-theory/Number-Theory-7-Fermats-Little-Theorem-and-Eulers-Theorem.html
    python3 -B _build/number-theory/sheet-7-src/verify.py

    python3 -B _build/number-theory/sheet-8-src/assemble.py number-theory/Number-Theory-8-The-Chinese-Remainder-Theorem.html
    python3 -B _build/number-theory/sheet-8-src/verify.py

    python3 -B _build/number-theory/sheet-9-src/assemble.py number-theory/Number-Theory-9-RSA.html
    python3 -B _build/number-theory/sheet-9-src/verify.py

    python3 -B _build/number-theory/sheet-10-src/assemble.py number-theory/Number-Theory-10-Probability-in-Cryptography.html
    python3 -B _build/number-theory/sheet-10-src/verify.py

Give `assemble.py` the output path as shown. Without it, the sheet is written into the source folder, and the publish step would upload that second copy. Keep `-B` as well, so Python leaves no `__pycache__` folder to publish.

`assemble.py` prints "lint ok" when the page has no em dash, balanced tags, every tab pane, well-formed flashcard rows and four options per quiz question. `verify.py` recomputes each drill answer, scans the numeric statements printed on the page, and checks the accepted proof orders; it prints "all checks passed" (458 checks for Sheet 1). Neither script needs a package beyond Python 3.

Sheet 2's `verify.py` checks more (1,503 checks). Besides the above, it rebuilds from the numbers every printed division line and the line after it, every list of numbers, every cheat-sheet figure label, the quiz options, and the sentences that state a fact about specific numbers. It also counts the references to tabs, sheets, theorems and examples (`XREF`): after changing one, read it against its target and update the count.

Sheet 3's `verify.py` runs 1,826 checks. On top of the Sheet 2 pattern it checks chains with letters and numbers, congruences and divisibility statements, every printed pair, general solution and extended-table row against the equation in its own text unit, and the reviewed-number fingerprints in `reviewed_numbers.txt`. After a content change, reread the changed text and run `python3 -B verify.py --pin` from the source folder. `assemble.py` also cuts a long inline chain of equalities into side-by-side formulas so it can wrap on a phone.

## The proof kit (2026-12-24)

The proof kit is the set of reading aids that Sheet 3 piloted. It lives in `shell/`: `proofkit.py` (the layout done while a page is assembled, and the kit's checks), `proofkit.css`, `proofkit.js` and `proofkit_theorems.json` (the statement of every theorem in the series, for citations of another sheet). The Growth to Rotation series loads the same files from here.

What the reader gets:

- Stacked Keys: one name per line, with its meaning beside it.
- Citation links: "Theorem 4" or "Sheet 2, Theorem 3" in running text is a link. Hovering over it (or tapping it on a phone) shows the statement, and a click goes to the theorem. A link to another sheet opens that sheet in a new tab.
- Stacked chains: a long chain of equalities in a paragraph or a list item is shown one step per line, with the relation signs lined up.
- Marks in chains, with a switch (Sheet 3 only so far): bold for the expression being replaced and what replaces it, color for matched terms. The reader can turn the marks off with the "Color and bold" button, and the choice is remembered in the browser for every sheet.

How a sheet gets them. The sources stay plain, so `verify.py` goes on reading the same text. While the page is assembled, the kit lays out each static part:

- In `assemble.py`: `KIT = proofkit.Page(HERE, SHELL, sheet=N)`, then `KIT.part(name, text, keep_punct)` for each static part, `KIT.store(keep_punct)` after the last part (hidden copies of the statements cited from other sheets), `proofkit.head(head, SHELL, marks=False)` for the styles (leave out `marks=False` on a sheet that has marks) and `proofkit.js(SHELL)` after the sheet's own `app.js`. The build prints one line that counts what the kit did.
- A Key written on one line, such as "$a$, $b$: any integers. $n$: a positive integer.", becomes a stacked Key. A sentence that does not start with a name and a colon becomes a note inside the Key. "Given" boxes are left alone.
- A citation becomes a link unless it stands in a title, a proof heading, a button, a step label or the theorem's own card. "(Theorem 6)" inside a "Used from Sheet 1:" list means Sheet 1.
- A chain is stacked when it has four or more equalities or congruences, or three and at least 22 visible characters, and no inequality, list or text in it. A chain in a table cell stays on its line. `kit_options.json` in a sheet's folder can name a formula to leave on its line (`"chain_keep"`) or to stack although the rule would not (`"chain_also"`). Sheet 6 has one (`chain_keep`: a line that says four totients are equal is a statement, not a derivation).
- On a phone a formula cannot wrap. `proofkit.js` draws a stacked chain a little smaller when it is wider than its paragraph (never below 80%), and it puts the name of a Key row above its meaning when a formula in that row is wider than its column.
- Markup written by hand is left as it is. Sheet 3 writes its Keys, links and marks by hand: a stacked Key is `<div class="givens keyv"><span class="gk">Key</span><dl class="kv"><dt>symbol</dt><dd>meaning</dd>...</dl></div>` (with an optional `<p class="kv-note">` or `<p class="kv-warn">`), a link is `<a class="ref" href="#" data-ref="thm1">Theorem 1</a>` with `id="ref-thm1"` on its target, and the marks are `\mathbf`, `\boldsymbol` and `\textcolor{#A85A14}` (`#1D5FA8` for a second pair). `<!--marks-toggle-->` in a source becomes the "Color and bold" button (one per card or proof that has marks). The kit writes each marked formula twice, with and without its marks, and the switch shows one of the two. Words that only make sense with the marks on ("shown in bold") go in `<span class="mk-on">...</span>`.

Checks and upkeep:

- The `verify.py` of a sheet that uses the kit ends with a kit block. `proofkit.verify_page(HERE, SHELL, sheet=N)` lays the sources out again and reports a citation of a theorem that does not exist, a link without a target, a Key that should be stacked and is not, and a `proofkit_theorems.json` that no longer matches the sheets. The block also pins what the kit did (`KIT_COUNTS`: Keys, rows, notes, links, chains). When a count changes, read `python3 shell/proofkit.py --report sheet-N-src`, look at the page, and then update the number.
- After a change to a theorem card on any sheet (its title, Key or statement), run `python3 proofkit.py --theorems` in `shell/` and rebuild the sheets that cite that theorem.
- The kit's styles and script are part of every page. After a change to `proofkit.css` or `proofkit.js`, rebuild every sheet that uses the kit.
- On a sheet that uses the kit, an induction proof writes out the hypothesis and the goal in full after "that is", and the sheet's `verify.py` checks the wording.

Sheets that use the kit so far: Sheets 1 to 10, and Growth to Rotation 1 (its build folder loads the kit from this shell). On Sheet 3 the pilot also added the note on the slope under the solution explorer and the proof that the coefficients stay small (a drop-down in tab 3).

Sheet 4's `verify.py` runs 1,960 checks. On top of the Sheet 3 pattern it classifies and checks every list of numbers (primes, divisors, evenly spaced runs), every sentence that calls a number prime or composite, and every quiz key (the option marked correct is right and each other option is wrong); it tests the nine theorems by brute force; and it rebuilds about 150 sentences from computed values. It also keeps a reference list: each "Theorem N", "Sheet N" and "tab N" on the page is listed with the title it has to point at, so a renumbered theorem, tab or series makes every stale reference fail, and a reference that is not on the list fails too. Five of its checks read the titles of Sheets 1 to 3 from the folders beside it.

Sheet 5's `verify.py` runs 2,300 checks. On top of the Sheet 4 pattern it reads every congruence, inverse and division with the modulus named nearest to it ("modulo $12$", `\pmod{12}`), classifies every list of numbers (units, zero divisors, square roots of 1, rows of a times table, evenly spaced solutions), checks every sentence that calls a class a unit, a zero divisor or an inverse, rebuilds the eleven tables and the twelve cheat-sheet figures, tests the nine theorems by brute force, and keeps the reference list and the dated note on Wilson's theorem. Its reference list reads the titles of Sheets 1 to 4 from the folders beside it.

Sheet 6's `verify.py` runs 2,843 checks. On top of the Sheet 5 pattern it checks every printed totient against a count from the definition, reads a product of totients as a splitting and a sum of totients as a sum over divisors, rebuilds every strike-and-add-back count and every share such as $n \cdot \frac{1}{2} \cdot \frac{2}{3}$, tests each identity written with letters (such as $(p - 1)(q - 1) = pq - p - q + 1$) by substituting primes and exponents, requires the value of every totient that a question names to appear in a checked statement, rebuilds the sixteen tables and the twelve cheat-sheet figures, tests the nine theorems by brute force, and ties about 230 sentences to computed conditions. Sheet 6's `assemble.py` also cuts a long sum before a plus or minus sign, so the sum can wrap on a phone. Its reference list reads the titles of Sheets 1 to 5 from the folders beside it.

Sheet 7's `verify.py` runs 3,115 checks. On top of the Sheet 6 pattern it reads every congruence with the modulus named nearest to it, finds every order by listing powers (a statement that gives an order to a class that is not a unit is false), tests each congruence written only with the letters a, p and n by substituting primes, moduli and units (41 forms: 30 must hold in every case, and 11 conditions and wrong options must fail in some case), rebuilds the eighteen tables and the twelve cheat-sheet figures, checks every square-and-multiply table step by step and its count of multiplications, computes the three wrong options of each numeric quiz question from the slip that produces it, tests the nine theorems by brute force, and ties about 470 sentences to computed conditions. Its reference list reads the titles of Sheets 1 to 6 from the folders beside it.

Sheet 8's `verify.py` runs 3,826 checks. On top of the Sheet 7 pattern it solves every system of congruences on the page by search and requires each one to be closed and answered: a modulus is a given one, a restated one, or the least common multiple of the moduli before it, and a solvable system has its class or its smallest solution printed. It reads every substitution line such as $x = 3 + 7t$ against the congruence it starts from and the value of $t$ it leads to, checks every division that reads off a class, requires the value of every power and totient that a question names, checks the numbers in statements written with letters (ranges, indices, exponents, conditions such as $\gcd(m, n) = 1$), rebuilds the twelve tables and the twelve cheat-sheet figures, tests the nine theorems by brute force, and ties about 280 sentences to computed conditions. Its reference list reads the titles of Sheets 1 to 7 from the folders beside it.

Sheet 9's `verify.py` runs 3,260 checks. On top of the Sheet 8 pattern it knows every key on the page (two primes, the modulus, φ(n) and both exponents, each private exponent found by trying every candidate) and requires a sentence that names parts of a key to fit one of them. It recomputes every extended Euclidean table, every square-and-multiply table with its binary digits and used rows, every ciphertext, decryption and signature, the costs in squarings and multiplications, the table of the 55 messages and the lists of messages that do not change, the growth table for trial division, and the three attacks (a shared prime, the product rule and one message sent to three keys). It checks that a question and the givens under it name the same numbers, that a proof step cited by number is the step that says it, that the proof builder and the checklist open the tab that holds what they name, tests the nine theorems by brute force, rebuilds the twelve cheat-sheet figures, and ties the remaining sentences, including the dated facts, to computed conditions. Its reference list reads the titles of Sheets 1 to 8 from the folders beside it.

Sheet 10's `verify.py` runs 3,117 checks. On top of the Sheet 9 pattern it works with exact fractions: it recomputes every probability on the page, every fingerprint of the toy hash function with its collisions, every birthday table (the probability of a repeat, the pair bound and the exponential bound), the table of fingerprint sizes, the bit counts of the two statistical tests, and every output of the linear congruential and Blum Blum Shub generators. Each of the ten boxed formulas and each statement of the proof builder has to be printed as written, next to a count over small cases that makes it the right formula. It reads the lines of `app.js` that carry a rule or a number of the sheet next to the same rule computed in Python, checks the label of every drill item and the topic of every flashcard, tests the nine theorems by brute force, rebuilds the twelve cheat-sheet figures, and ties the remaining sentences, including the dated facts, to computed conditions. Its reference list reads the titles of Sheets 1 to 9 from the folders beside it.

The series has ten sheets (a sheet on primes was added as Sheet 4 on 2026-12-12). The headers, roadmaps and forward references of Sheets 1 to 3 were moved to that numbering on 2026-12-14.

The "Back to the library" links in the header and footer are part of the sources of all ten sheets, so a rebuilt page matches the published one and `_build/add_library_links.py` finds nothing to add.

## What assemble.py does beyond joining the parts

- Wraps each formula together with the punctuation that follows it, so a period or comma does not start a new line. Flashcards are left as written so the Anki export stays clean.
- Copies each comparison table's column headings into its cells so the table stacks on a phone.

## Starting the next sheet

Copy the newest source folder (now `sheet-10-src/`) to `sheet-N-src/`, replace the content parts, and update the title and output name at the top of `assemble.py` and the checks in `verify.py`. The newest folder has the fullest checker.
