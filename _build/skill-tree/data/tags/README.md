# Tag files

One file for each sheet, named `<source>.json`. The thread that builds a sheet writes its file here when the sheet is filed.

- How to choose the tags and what each field means: the tagging guide, https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7
- A file to copy from: `../tag-file-example.json`
- Check a file before you file it: `python3 ../check_tags.py <source>.json`. The result should read "clean".
- Look up the mistakes that usually show up under a skill: `python3 ../check_tags.py --lookup <skill id>`
  It also lists the named mistakes of neighbouring concepts. Use one of those when it fits: a semicolon choice in a
  comma question is still `boundary.fragment`.
- Count the wrong answers that carry a type only, across every tag file, and see which keep coming back: `python3 ../check_tags.py --unnamed`. A slip whose note shows up on 3 or more questions is flagged as worth a named mistake. Give a type-only tag a short `note` on what happened, so the count can group the same slip.
- The lists the tags come from are `../skill-map.json` (skills) and `../mistakes.json` (mistakes). Please do not edit those two.
  A mistake that is missing from the list goes in your tag file under `new_mistakes`, and the map keeper adds it.

Nothing in this folder holds College Board question text or a student's name.
