# Checks: The six member-days with five or more givers who list Anthropic as their employer

No person has checked any of this. Each block below was printed by the script named, run in this folder at its place in the repository; what was made by scripts that are not in this folder stands under its own heading, last.

## build/check.py

What it does: recounts from the study's table by another route (it sorts the lines by member and date and reads the runs) the lines, givers, members, the lines that share a member and a date with another giver, the member-days in all and of two, three and five or more givers, the calendar dates they fall on (and the dates of all lines, and the dates on which five or more givers gave to any member), and compares each with `record/count.tsv` or `record/limits.tsv`; recomputes the mean, lowest, highest and the runs at or above the observed count from `record/shuffled_runs.tsv`; deals the first 25 shuffles again by code written apart from `build/count.py` (the same seed and order of months) and compares each with its row; compares `record/largest_days.tsv` with the table (that every member-day of three or more givers is there and no other, its givers and lines, and each line's amount, kind and committee); checks the sha256 of the FEC's page and finds its Utah Primary row again, finds its footnote on 48-hour notices whole and counts its rows, and, for each row drawn without a calendar fact, reads the page's rows again by code of its own: no row of the member's own state has a 48-hour notice period that holds the day, and the state's nearest row and the control row (another state's row that holds the day) equal `record.tsv`, and the fixed rows of `record/fec_own_state_rows_2026.tsv` are rows of the page; makes again the rows whose words the drawn texts take (row 1's days to Utah's primary day, row 3's quarter's end, rows 5 and 6 every line a notice, the committees' names and kinds); finds every number and date written in digits in `LIMITS.md` in `record.tsv`, and in each drawn text of `elements.tsv` in the rows that text rests on, or in the list of exceptions typed in `build/check.py`, each with its reason (number words and weekdays are not tested there); and plants faults, each of which must be rejected.

```
check: recounts by sorting, the shuffles' summary, the first 25 runs dealt again, the largest days, the FEC page's Utah row and its rows of the states of the rows without a calendar fact, the numbers of LIMITS.md and elements.tsv: 0 faults
planted faults: 8 of 8 rejected
check: PASS
```

## build/check_claims.py

What it does: tests every sentence of `claims.tsv` (the picture's four sentences that print a number, and the sentences of the two texts that go with the picture that print a number in digits or a number word or name a member) against the rows of `record.tsv` it rests on: that each row is there, the digits, and the number words two to eleven, thousand, third and half; a sentence without them is tested only for its rows. It also tests that each of the four sentences of kind picture in `claims.tsv` stands word for word in a drawn text of `elements.tsv`; planted faults.

```
picture: 0 faults (every sentence drawn word for word)
claims: 24 sentences, 0 faults
planted faults: 7 of 7 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: runs `build/count.py`, `build/make_record.py` and `build/build.py` (without a browser) into a new folder and compares the files they make with this folder's, byte for byte.

```
count: 1317 lines, 454 share member and day with another giver; shuffled mean 239.7, lowest 196, highest 286, 0 of 1000 at or above
make_record: 322 record rows; elements written
reproduce: 9 of 9 files made again byte for byte
reproduce: PASS
```

## build/build.py --render

The picture was measured and rendered by `build/build.py --render` (step 5 of REPRODUCE.md: 0 layout faults).

## What was made before this folder was written, by a script that is not in it
The picture's ink was read (every pair of text lines one above the other, and every line near a drawn rule, at least 6 clear pixel rows apart in the picture's own pixels) by a script kept outside this folder, which printed 0 refused places. The words of this folder and of the two texts were scanned, by a script kept outside this folder, for words the study does not use of its own findings: 0 places.
