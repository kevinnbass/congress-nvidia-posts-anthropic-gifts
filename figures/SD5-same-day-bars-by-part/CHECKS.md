# Checks: the same-day count as bars, by part of the gifts

No person has checked any of this. Each block below was printed by the script named, run in this folder in a staged copy of the repository (this folder in `figures/` beside `figures/SD1-same-day-shuffle/` as published, and the study's `data/`); what was made by scripts that are not in this folder stands under its own heading, last.

## build/check.py

What it does: compares, for each row of `record/bars.tsv`, 33 of its 63 cells with the same-day figure's published record (`../SD1-same-day-shuffle/record.tsv`, made there by that figure's own run; for every line, each kind of committee and the two counts without some lines: lines, count, the shuffles' mean and highest, ratio; for the lines of $1,000 or more: lines, count and mean); the other 30 cells (givers, the mean to the whole gift, the runs at or above, the seeds, and the highest and the ratio of the lines of $1,000 or more) are compared with nothing here, though that record also holds nine of them (the givers and the runs at or above of every line and of each kind, and the seed of every line); compares the rows of `record.tsv` with that record line for line and with `record/bars.tsv` and `record/cells.tsv`, and that record's SHA-256 with `sources.tsv`; finds every number and date written in digits in `LIMITS.md` and `elements.tsv` in `record.tsv` or in the list of exceptions typed in `build/check.py`, each with its reason; and plants faults, each of which must be rejected.

```
check: 33 cells of the bars against the same-day figure's record, the rows of record.tsv, the numbers of LIMITS.md and elements.tsv: 0 faults
planted faults: 4 of 4 rejected
check: PASS
```

## build/check_claims.py

What it does: tests every sentence of `claims.tsv` (the sentences of the two texts that go with the picture that print a number in digits or a number word) against the rows of `record.tsv` it rests on: the digits, and the number words two to eleven, thousand, third and half; a sentence without them (row 11) is tested for its ids alone. It also tests that the picture carries every number the short text names, and the red bar's ratio the long text's first line gives; planted faults.

```
picture: 0 faults (the gifts, the count, the shuffles, their highest and their average, as the short text names them; the red bar's ratio, as the long text's first line gives it)
claims: 19 sentences, 0 faults
planted faults: 13 of 13 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: runs `build/bars.py`, `build/make_record.py` and `build/build.py` (without a browser) into a new folder and compares the five files they make with this folder's, byte for byte.

```
reproduce: 5 of 5 files made again byte for byte
reproduce: PASS
```

## The picture, and what scripts kept outside this folder printed
The picture was measured and rendered by `build/build.py --render` (step 5 of REPRODUCE.md). Run again there, with the Chrome and Playwright `REPRODUCE.md` names, it printed the lines below and wrote `figure.png`, `figure.html` and `elements.tsv` equal to this folder's, byte for byte.

```
build: wrote figure.html (24 texts); browser 158.0.8127.88; layout: 24 texts measured, smallest at 560 px 8.59 px, chart 930 px high (62.0%), 6 bars read back, 0 faults; picture 3000x3000
build: PASS
```

Its ink was read (every pair of text lines one above the other, and every line near a drawn rule or bar, at least 6 clear pixel rows apart in the picture's own pixels) by a script kept outside this folder, which printed 0 refused places. Its words were scanned, by a script kept outside this folder, for words the study does not use of its own findings: 0 places.
