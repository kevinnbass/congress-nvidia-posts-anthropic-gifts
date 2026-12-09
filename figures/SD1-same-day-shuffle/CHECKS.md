# Checks: Gifts dated the same day as another such giver's gift to the same member, against 1,000 shuffles of the days

No person has checked any of this. Each block below was printed by the script named, run in this folder at its place in the repository; what was made by scripts that are not in this folder stands under its own heading, last.

## build/check.py

What it does: recounts from the study's table by another route (it sorts the lines by member and date and reads the runs) the lines, givers, members, the lines that share a member and a date with another giver and the member-days of two and of three or more givers, and compares each with `record/count.tsv`; recomputes the mean, lowest, highest and the runs at or above the observed count from `record/shuffled_runs.tsv`; deals the first 25 shuffles again by code written apart from `build/count.py` (the same seed and order of months) and compares each with its row; compares `record/largest_days.tsv` with the table (that every member-day of three or more givers is there and no other, its givers and lines, and each line's amount, kind and committee); where the folder holds the FEC's page, checks its sha256 and finds its Utah Primary row again; finds every number and date written in digits in `LIMITS.md` and `elements.tsv` in `record.tsv` or in the list of exceptions typed in `build/check.py`, each with its reason (number words and weekdays are not tested there); and plants faults, each of which must be rejected.

```
check: recounts by sorting, the shuffles' summary, the first 25 runs dealt again, the largest days, the FEC page's Utah row, the numbers of LIMITS.md and elements.tsv: 0 faults
planted faults: 4 of 4 rejected
check: PASS
```

## build/check_claims.py

What it does: tests every sentence of `claims.tsv` (the sentences of the two texts that go with the picture that print a number in digits or a number word) against the rows of `record.tsv` it rests on: the digits, and the number words two to eleven, thousand, third and half; a sentence without them is not tested. It also tests that the picture carries every number the short text names; planted faults.

```
picture: 0 faults (the gifts, the count, the shuffles and their highest, as the short text names them)
claims: 17 sentences, 0 faults
planted faults: 10 of 10 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: runs `build/count.py`, `build/make_record.py` and `build/build.py` (without a browser) into a new folder and compares the files they make with this folder's, byte for byte.

```
count: 1317 lines, 454 share member and day with another giver; shuffled mean 239.7, lowest 196, highest 286, 0 of 1000 at or above
make_record: 192 record rows; elements written
reproduce: 9 of 9 files made again byte for byte
reproduce: PASS
```

## What was made before this folder was written, by a script that is not in it
The picture was measured and rendered by `build/build.py --render` (step 5 of REPRODUCE.md: 0 layout faults). Its ink was read (every pair of text lines one above the other, and every line near a drawn rule, at least 6 clear pixel rows apart in the picture's own pixels) by a script kept outside this folder, which printed 0 refused places. Its words were scanned, by a script kept outside this folder, for words the study does not use of its own findings: 0 places.
