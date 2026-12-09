# Checks: Jim Banks's committees' reports for April to June 2026, as first filed and as amended

No person has checked any of this. Each check below but the last was made by a script of this folder, run in this folder, and gives the lines it printed; the last, a scan, was made by a script outside this folder. No other check is claimed here.

## build/check.py

What it does: makes every row of `record.tsv` that a table of `record/` can make, from that table, and compares it with the row: the 16 lines, the 12 gifts and their sums by committee, the memo lines, the other lines changed, the lines of the two reports by kind of employer, the base rate by distinct line and by comparison, the reports read and the lines not read, the software split, the lines whose named employer became a word of the list of rule A2 or an empty cell, the text notes and the reports that carry one, the 2025 report's lines, the refunds and the reports' last days, the shares of the joint gifts and the joint committee's transfers, the amount by kind of committee, Team Banks's amendment, the searches behind each negative, his figure and place among the senators, the bills. It tests that the two rules as `LIMITS.md` states them are the rules `build/count_filings.py` states and applies (its sentences and its list of words stand in `LIMITS.md`, each cell of `LIMITS.md`'s table is decided by the code as the table says, and `LIMITS.md` point 11 names the code's fixed list of near cells); that every row of the two rule tables carries the code's decision of its cell, the lines counted IN add up to the base rate's count, the A2 table holds its four groups and its note names the code's fixed list; that each joint gift equals the sum of its memo receipts; that every negative of `record/searches.tsv` found nothing while its control found something; that on each of the 16 lines every cell but the employer is the same in the amendment; that each number of `LIMITS.md`, `REPRODUCE.md` and `CHECKS.md` that its list NUMBERS names stands in its phrase and is a value of its record row or table; that `REPRODUCE.md` prints the pattern `NOBREAK` of `build/build.py` whole. It tests each of the card's 12 rows against its line (date, amount, election, occupation, employer as first filed and as amended); tests that every number in a drawn text of `elements.tsv` is a value of a row it rests on; that every quoted piece of three words or more in `elements.tsv`, `LIMITS.md` and `claims.tsv` stands in `quotes.tsv`; scans them for a gift said to be "from Anthropic" and the refused words; tests that the texts of `figure.html` equal the drawn texts and that `figure.png` is 3000 by 3000 pixels; then plants faults, each of which its own test must refuse.

```
recount: 138 items, 0 faults
rows: 12 items, 0 faults
strings: 53 items, 0 faults
quotes: 8 items, 0 faults
words: 3 items, 0 faults
figure: 54 items, 0 faults
rules: 25 items, 0 faults
rule tables: 303 items, 0 faults
shares: 6 items, 0 faults
searches: 12 items, 0 faults
only the employer: 16 items, 0 faults
numbers: 220 items, 0 faults
pattern: 1 items, 0 faults
planted faults by test: recount 1 of 1; rows 1 of 1; strings 1 of 1; quotes 1 of 1; rules 5 of 5; rule tables 5 of 5; numbers 3 of 3; pattern 1 of 1; shares 1 of 1; searches 2 of 2; only the employer 1 of 1; words 1 of 1; figure 2 of 2
planted faults: 25 of 25 refused, each by its own test
check: PASS
```

## build/check_claims.py

What it does: tests each row of `claims.tsv` (every sentence of the three texts that go with the card: CLAIM, LONG_TO_HIM and LONG_TO_READERS; the texts themselves are not in this folder) against `record.tsv`, `sources.tsv` and `quotes.tsv`; scans for the refused words and for any giver's name (read from the lines as printed in `record/`); then planted faults.

```
claims: 85 sentences, 0 faults (givers looked for: 14 names)
planted faults: 5 of 5 refused, each by its own test (an id it rests on that is no row; a number that is no value; a quotation not in quotes.tsv; a refused word; a giver's name)
check_claims: PASS
```

## build/reproduce.py

```
build: wrote figure.html (53 texts); no browser opened
reproduce: 1 of 1 files made again byte for byte
reproduce: PASS
```

## build/reproduce.py --chrome

```
build: PASS (53 texts read back equal to elements.tsv, 30 unbreakable spans; smallest 8.59 px at 560; foot 6 lines; figure.png written)
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It tests boxes, not ink: sizes at 560 pixels, the margin, overlaps, the title's lines, the foot's lines, the runs kept on one line, the texts read back equal to `elements.tsv`.

```
build: PASS (53 texts read back equal to elements.tsv, 30 unbreakable spans; smallest 8.59 px at 560; foot 6 lines)
```

Planted faults (`--plant`), each refused:

```
foot_small: exit 1; its own test's fault: size foot.made 17px on the 1500 page = 6.35 px at 560; build: FAIL (1 faults)
margin: exit 1; its own test's fault: outside title {'x0': -34, 'x1': 1426.90625, 'y0': 55.046875, 'y1': 110.046875}; build: FAIL (3 faults)
overlap: exit 1; its own test's fault: overlap band.base / band.why; build: FAIL (2 faults)
title_long: exit 1; its own test's fault: lines title: 5 > 3; build: FAIL (9 faults)
foot_long: exit 1; its own test's fault: foot lines 12 > 6; build: FAIL (11 faults)
nobreak: exit 1; its own test's fault: break inside "$56,500" (title); build: FAIL (4 faults)
text: exit 1; its own test's fault: read-back title: the page does not print its row of elements.tsv; build: FAIL (1 faults)
```

## build/count_filings.py

It reads the FEC's daily archive (not in this folder) and writes the tables of `record/` but `bills.tsv`, `lobbying_namings.tsv` and `senators_main_count.tsv`. Run outside this folder on the archive to Dec. 8, 2026, it made the tables of this folder byte for byte; that comparison was made by a script not in this folder, and the lines printed are not repeated here.

## A scan made outside this folder

The script that assembled this folder, which is not in it, scanned every file here (the picture and the fonts as bytes) for a path of a computer, the name of a working folder, an identifier of a run, working words and a model's name, with planted controls. Its last line:

```
scan_entry: PASS (0 hits; 10 of 10 planted controls found)
```
