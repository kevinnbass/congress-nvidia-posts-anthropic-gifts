# Checks: the same-day count as two bars, the real calendar against the average of 1,000 shuffles

No person has checked any of this. Each block below was printed by the script named, run in this folder in a copy of the repository's layout (this folder at `figures/SD4-same-day-bars/`, beside `figures/SD1-same-day-shuffle/`, the study's `data/` beside `figures/`); what was made by scripts that are not in this folder stands under its own heading, last.

## build/check.py

What it does: compares, for each row of `record/bars.tsv`, the cells that folder's `record.tsv` also holds (43 of 84: every gift: lines, givers, count, the shuffles' mean, lowest and highest, the runs at or above, the ratio and the seed; each kind of committee: lines, givers, count, mean, highest, runs at or above, ratio; the two counts without some lines: lines, count, mean, highest, ratio; the lines of $1,000 or more: lines, count and mean); the other cells are made by `build/bars.py` alone; reads the two bars from `figure.html`'s drawing, takes the grey bar's height as the unit and tests that each bar stands on the axis line at 0 and that the red bar's height over the grey bar's equals the ratio of `record/bars.tsv` to within 0.005; tests that `elements.tsv` is `record/strings.tsv` filled from `record.tsv`; finds every number and date written in digits in `LIMITS.md` and `elements.tsv` in `record.tsv`, in the same-day figure's `record.tsv` or in the list of exceptions typed in `build/check.py`, each with its reason (number words are not tested there); and plants faults, each of which must be rejected.

```
check: 7 bars against the same-day figure's record, the two drawn bars against the record, elements.tsv against the strings, the numbers of LIMITS.md and elements.tsv: 0 faults
planted faults: 5 of 5 rejected
check: PASS
```

## build/check_claims.py

What it does: tests every sentence of `claims.tsv` (the sentences of the two texts that go with the picture that print a number in digits or a number word) against the rows of `record.tsv`, or of the same-day figure's `record.tsv` (ids written SD1:<id>), it rests on: the digits, and the number words two to eleven, thousand, third and half; a sentence without them (row 11) is tested for its ids alone. It also tests that the picture carries every number the short text names; planted faults.

```
picture: 0 faults (the gifts, the count, the shuffles, their highest and their average, as the short text names them)
claims: 19 sentences, 0 faults
planted faults: 12 of 12 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: runs `build/bars.py` and `build/build.py` into a new folder and compares `record.tsv`, `record/bars.tsv`, `record/cells.tsv`, `figure.html` and `elements.tsv` with this folder's, byte for byte; with `--chrome <path>`, `build/build.py` also renders and `figure.png` is compared too (6 files). It was run with `--chrome <path>`.

```
reproduce: 6 of 6 files made again byte for byte
reproduce: PASS
```

## build/build.py

What it does: draws the page from `record/strings.tsv` and the tables of `build/bars.py`, tests its layout in the browser and renders the picture (step 2 of REPRODUCE.md). Run with `--render --chrome <path>` into a new folder, it printed the lines below, and its `figure.png` equals this folder's byte for byte: yes.

```
build: wrote figure.html (11 texts); browser 158.0.8127.88; layout: 11 texts measured, smallest at 560 px 8.59 px, chart 930 px high (62.0%), 2 bars read back, 0 faults; picture 3000x3000
build: PASS
```

## What was made by scripts that are not in this folder
The picture's ink was read (every pair of text lines one above the other, and every line near a drawn rule, at least 6 clear pixel rows apart in the picture's own pixels) by a script kept outside this folder, which printed 0 refused places. The words of this folder were scanned, by a script kept outside this folder, for words the study does not use of its own findings: 0 places.
