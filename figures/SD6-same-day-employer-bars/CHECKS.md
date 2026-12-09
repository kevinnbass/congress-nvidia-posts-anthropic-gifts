# Checks: the same-day count of 21 employers, each against the average of 1,000 shuffles of its own days

No person has checked any of this. Each block below was printed by the script named, run in this folder in a copy of the repository's layout: this folder at `figures/SD6-same-day-employer-bars/`, beside `figures/SD1-same-day-shuffle/`, with the study's `data/` beside `figures/`. What was made by scripts that are not in this folder stands under its own heading, last.

## build/check.py

What it does:
- It counts again, by its own code and without any shuffle, from the lines that `lines_of` of `build/bars.py` puts together (so which rows are taken out and put in, and the order of the lines, are not made again here), the real count of every row of `record/employers.tsv` (42 rows: every gift and gifts of $1,000 or more, 21 employers each): the lines, givers, members, the lines that share a member and a day with another giver of the same employer, the lines left out as a giver of the main count, and the lines the study's column `gift` marks 0.
- It tests that each ratio is the count over its shuffles' mean, rounded half up.
- It tests each row of the given table `record/second_reports.tsv` against those lines: a row taken out that is in the repository's lines is a row of `record/lines_went.tsv`; one that is not is neither put in nor counted; a row left in is counted; the row each pairs with is a counted line, and for a row taken out one of the same company, member, giver and amount (a 48-hour notice for the second class). It makes the counts by class and by employer from the table and tests that each class's list in `LIMITS.md` equals them. Of the rows taken out because their basis names the committee's line, it counts those whose two employers as filed are the same when letter case is set aside, the same to the letter, and different by more, and tests that `LIMITS.md` prints those three counts.
- It makes from the lines the other counts `LIMITS.md` prints: the member-days of two or more givers of OpenAI and Anthropic; Anthropic's rows taken out and put in; Anthropic's count with the kept lines dated by the conduit's day; and, from the given `record/first_mend.tsv`, the largest move of a ratio from taking the 70 rows out.
- It tests that `record/bars.tsv` is the every-gift rows in order of the ratio before rounding, Anthropic's and OpenAI's marked red and every other employer's grey.
- It reads the bars from `figure.html`'s drawing, taking the distance from the tick 0 to the tick 1 as the unit. It tests that each bar starts at 0 and is as long as its ratio to within 0.005, that the dashed rule stands at 1, and that the red bars are Anthropic's and OpenAI's and the grey bars every other employer's.
- It tests that `elements.tsv` is `record/strings.tsv` filled from the record.
- It tests that the table of `LIMITS.md` is the record's rows of 100 or more lines of $1,000 or more, cell for cell.
- It tests `record/posted_picture_strings.tsv` (the card posted on Dec. 9, 2026, beside this picture): its column `as_here` is this folder's `elements.tsv` and `record/bars.tsv`, value for value; its column `differs` says whether the two columns differ; its header's largest change of a ratio is the largest made from its rows; and `LIMITS.md` opens with that card, beginning with the sentence that the card is not this picture, and prints that change and the count of rows that differ as made here. Its column `as_posted` is tested by `build/posted.py`, below.
- It finds every number and date written in digits in `LIMITS.md` and `elements.tsv` in a record of this folder, in the same-day figure's `record.tsv`, or in the list of exceptions typed in `build/check.py`, each with its reason.
- It plants faults, each of which must be rejected.

```
check: 42 real counts counted again, 231 given rows of record/second_reports.tsv against the lines, the bars against the record and the page's drawing, elements.tsv against the strings, the table and the numbers of LIMITS.md and elements.tsv: 0 faults
planted faults: 16 of 16 rejected
check: PASS
```

## build/check_claims.py

What it does: tests every sentence of `claims.tsv` against the rows of `record.tsv` it rests on: the digits, the dates, and the number words. It also tests that the picture carries what the short text says: the head's 19 others between 0.5 and 1.3, the two red ratios, and the sub-head opening with its basis, every gift dated Jan. 1, 2025 or later. Then planted faults.

```
picture: 0 faults (the head's others and their range, the two red ratios, the sub-head's basis)
claims: 15 sentences, 0 faults
planted faults: 10 of 10 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: runs `build/bars.py` (both bases) and `build/build.py` into a new folder, and compares `record.tsv`, `record/employers.tsv`, `record/bars.tsv`, `record/cells.tsv`, `record/long_runs.tsv`, `record/published.tsv`, `figure.html` and `elements.tsv` with this folder's, byte for byte. With `--chrome <path>`, `build/build.py` also renders, and `figure.png` is compared too. It was run with `--chrome <path>`.

```
reproduce: 9 of 9 files made again byte for byte
reproduce: PASS
```

## build/posted.py

What it does: makes `record/posted_picture_strings.tsv` again from the posted card's own table of drawn values (`study_table_every_gift.tsv` of figures/employer-same-day-bars, github.com/kevinnbass/nvidia-doj-letter-network at commit c3dd461500a461f72428827ac9b7f27d0e25747c, written as that folder's `build_v2.py` draws them) and from this folder's `elements.tsv` and `record/bars.tsv`, and compares it with the file here byte for byte (`--check`). Run with `--posted <that folder> --check`, it printed:

```
posted: the largest change of a ratio 0.02 (Anthropic); rows 162
posted: EQUAL
```

## build/build.py

What it does: draws the page from `record/strings.tsv` and the tables of `build/bars.py`, tests its layout in the browser and renders the picture (step 2 of REPRODUCE.md). Run with `--render --chrome <path>` into a new folder, it printed the lines below. Its `figure.png` equals this folder's byte for byte.

```
build: wrote figure.html (96 texts); browser 158.0.8127.88; layout: 96 texts measured, smallest at 560 px 8.59 px, chart 974 px high (64.9%), 21 bars read back, 0 faults; picture 3000x3000
build: PASS
```

## What was made by scripts that are not in this folder
The picture's ink was read by a script kept outside this folder: every pair of text lines one above the other, and every line near a drawn rule, must stand at least 6 clear pixel rows apart in the picture's own pixels. It printed:

```
ink: 104 text lines, 99 pairs judged, 4 across a drawn rule; fewest clear rows 9; 5 places where a line stands within half its height of a drawn rule, fewest clear rows there 22; threshold 60, minimum 6; 0 refused
```

Which rows are taken out and put in is given with this folder (`record/lines_went.tsv`, `record/lines_came.tsv`, `record/lines_came_places.tsv`). No script here finds them or tests them. From the repository alone a reader can make `record/published.tsv` again; every other number needs the three given files. `record/second_reports.tsv` and `record/first_mend.tsv` are given too: `build/check.py` tests each row of the first against the lines, not how the rows were found, and reads the second as given.

The words of this folder and of the two texts that go with the picture were scanned by a script kept outside this folder. It looked for words the study does not use of its own findings, local paths, a giver's or a member's name, a bill, and a sentence that singles out the two labs without its basis. It printed:

```
files scanned: 36 (this folder, a note that hands it over, the two texts that go with the picture, and two notes for their author); hits: 0; planted faults: 13 of 13 refused
```
