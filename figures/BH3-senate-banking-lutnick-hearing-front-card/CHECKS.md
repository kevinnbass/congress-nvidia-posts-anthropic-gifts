# Checks

Runs of Dec. 17, 2026, on this folder's final files; each line is the run's own last line.

1. The design control. `build/build.py --html-only --elements <Dec. 3 entry>/elements.tsv --record <Dec. 3 entry>/record.tsv` wrote
   the Dec. 3 entry's figure.html byte for byte; with `--render`, its figure.png byte for byte as well.
2. The card. `build/make_card.py`: "make_card: 179 record rows, 142 elements (141 drawn), 6 claims; 20 of 24; p_any 0.579608, p_emp 0.344663".
   `build/build.py --render`: "build: PASS (141 texts read back equal to elements.tsv, 24 rows (20 red, each on a record row with a
   gift), 7 bars at their shares, 71 unbreakable spans; smallest 22 px on the 1500 page; widest empty band 54 px; figure.png written)".
   The Dec. 3 title wording failed the build's title test (4 lines, more than 3); the title says "any of three lines" (LIMITS.md).
3. Two renders. Two runs of `build/build.py --render` wrote byte-equal figure.png files (3000 by 3000 pixels), sha256
   2e8fb468e0d4b16db5fe6f61a85597c85a12aab499fb6ee2354f558f5957c325.
4. Reproduce. `build/reproduce.py --chrome /usr/bin/google-chrome`: "reproduce: 5 of 5 files made again byte for byte", "reproduce: PASS".
5. The check. `build/check.py`: "check: PASS (10 tests, 0 faults)" (inputs 5, recount 3, numbers 99, names 24, none 4, red 24, exact 3,
   words 17, figure 142, manifest 25 items).
6. Planted faults, each in a copy of this folder. Lisa Blunt Rochester's employees' sum changed from $5,000.00 to $7,000.00 in
   elements.tsv: "check: FAIL (10 tests, 4 faults)" (recount, numbers, figure, manifest). A possessive pronoun for a person (the third-person masculine form) added to LIMITS.md:
   "check: FAIL (10 tests, 2 faults)" (words, manifest).
7. The look. A copy reduced to 1500 by 1500 pixels beside the Dec. 3 card's: the same layout, type and colours; nothing cut off or
   overflowing; the 24 names each drawn once, 12 in each column; 20 rows red.
