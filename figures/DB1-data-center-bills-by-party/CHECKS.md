# Checks: members of Congress on bills about data centers, by party

No person has checked any of this. Each check below was made by a script of this folder, run in this folder, and gives the lines it
printed. No other check is claimed here. A scan of the text files of this folder for local paths of a computer, names of working
folders and words of how the entry was made was run outside the folder, on these files, and found none. The entry quotes the one post
the record holds (its deciding words), two passages of the release of Dec. 9, 2026 and the deciding words of the held text of S. 5889
(`quotes.tsv`); the titles of bills are printed as the bills table, the release or the text prints them.

## build/check.py

What it does: counts every figure of `record.tsv` a second time from the input tables by code of its own (the members of S. 5889 from
its held status file), counts each p-value again in floating point with a control, reads the held text of S. 5889 with pdftotext, reads
the held status files again against the bills table of HK1, and tests the rules its first lines list; then plants faults, each of which
its own test must refuse. The planted faults are of these kinds: a changed count in record.tsv, an empty read_from_sha256 cell in
record.tsv and in record/counted_rows.tsv, a changed count drawn, a party's count drawn without its party's size, a changed party size
beside a count, a base drawn in smaller type than its count, an emphasis without its record row, a word of motive in what is drawn, a
refused word of degree in the title, a sum of the members of two classes in a claim, a party left out of a row, the third row dropped, a
date changed in the foot, a pronoun for a person in LIMITS.md, a claim on rows that do not hold its numbers, LIMITS.md without its first
point, an input table's changed sha256, a withdrawn cosponsor counted, a manifest that lists the other, a drawn text unlike elements.tsv,
a changed p-value in record.tsv, the post row unlike the chip-bills table, the row from the release dropped (the Republican count back to
0), the saved release's sha256 changed, the small line on the bill dropped, the bill's day changed, the foot's day of reading changed,
the deciding words of the text changed, a cosponsor added to a status file read again, and the control of the search left out.
Run here with `--own <a folder holding the saved release>` and `--bulk <a folder holding govinfo's eight zips>`, and without `--posts`:
the post was not looked up in the posts table, as its line says.

```
inputs: 25 items, 0 faults
recount: 313 items, 0 faults
withdrawn: 1 items, 0 faults
numbers: 43 items, 0 faults
base: 9 items, 0 faults
words: 99 items, 0 faults
pronouns: 5 items, 0 faults
emphasis: 43 items, 0 faults
manifest: 49 items, 0 faults
readfrom: 391 items, 0 faults
figure: 43 items, 0 faults
limits: 7 items, 0 faults
basesize: 9 items, 0 faults
sum: 78 items, 0 faults
party: 9 items, 0 faults
rows: 1 items, 0 faults
dates: 19 items, 0 faults
exact: 4 items, 0 faults
post: 1 items, 0 faults (not tested (the public posts table not given: --posts <its file>))
claims: 35 items, 0 faults
release: 2 items, 0 faults (the saved release found (release_hawley_20261209.html), both passages in it, no bill number and no cosponsor word (each search with its control))
text: 4 items, 0 faults
smallline: 1 items, 0 faults
billday: 1 items, 0 faults
readday: 1 items, 0 faults
reread: 15 items, 0 faults
search: 3 items, 0 faults (the search made again from 8 zips: 20495 files, 256 introduced from Dec. 1, 2026, 3 found, newest act 2026-12-09; the listing of Senate texts searched: a text of S. 5889 none listed (control: S. 5874 found: True))
planted faults by kind: a changed count in record.tsv: refused; an empty read_from_sha256 cell in record.tsv: refused; an empty read_from_sha256 cell in record/counted_rows.tsv: refused; a changed count drawn: refused; a party's count drawn without its party's size: refused; a changed party size beside a count: refused; a base drawn in smaller type than its count: refused; an emphasis without its record row: refused; a word of motive in what is drawn: refused; a refused word of degree in the title: refused; a sum of the members of two classes in a claim: refused; a party left out of a row: refused; the last row dropped (on the card, the third): refused; a date changed in the foot: refused; a pronoun for a person in LIMITS.md: refused; a claim on rows that do not hold its numbers: refused; LIMITS.md without its first point: refused; an input table's changed sha256: refused; a withdrawn cosponsor counted: refused; a manifest that lists the other: refused; a drawn text unlike elements.tsv: refused; a changed p-value in record.tsv: refused; the post row unlike the chip-bills table: refused; the row from the release dropped (the Republican count back to 0): refused; the saved release's sha256 changed: refused; the small line on the bill dropped: refused; the bill's day changed: refused; the foot's day of reading changed: refused; the deciding words of the text changed: refused; a cosponsor added to a status file read again: refused; the control of the search left out: refused
planted faults: 31 of 31 refused, each by its own test
check: PASS
```

## build/reproduce.py

What it does: makes `record.tsv`, `record/counted_rows.tsv`, `record/post_not_counted.tsv`, `record/bill_by_release.tsv`,
`record/input_tables.tsv`, `elements.tsv`, `figure.html` and `figure.png` again in a new folder from this folder's input tables and
`build/`, and compares each with this folder's, byte for byte. Run as `python3 -I -B build/reproduce.py --out <new folder> --chrome <path to Google Chrome>`.

```
make_record: 6 files written (252 record rows, 107 counted rows, 43 elements); imposes a pause 23 members on 3 bills (D 21, I 1, R 1; p 2.58e-06); bars or condi
build: PASS (43 texts read back equal to elements.tsv, 9 bars at their shares, every count in one string and one size with its base, red only on its emphasis row, 51 unbreakable spans; smallest 22 px on the 1500 page; widest empty band 9 px; figure.png written)
reproduce: 8 of 8 files made again byte for byte (record.tsv, record/counted_rows.tsv, record/post_not_counted.tsv, record/bill_by_release.tsv, record/input_tables.tsv, elements.tsv, figure.html, figure.png)
reproduce: PASS
```

## build/build.py

What it tests each time it draws: every text at least 22 px on the 1500-pixel page; no text outside the margin; no two texts
overlapping; the title at most two lines; no break inside a count, a bill number or a date; every drawn text read back from the page
equal to its row of `elements.tsv`; every party's count drawn in one string with its party's members in Congress, every part of the
string in the same type; the one red count is the row named in the emphasis column of `elements.tsv`, and that row is the largest party
count of its class; each bar as long as its count's share of the party's members; no empty band over 90 px. Its planted faults are
listed in its first lines.

```
build: PASS (43 texts read back equal to elements.tsv, 9 bars at their shares, every count in one string and one size with its base, red only on its emphasis row, 51 unbreakable spans; smallest 22 px on the 1500 page; widest empty band 9 px; figure.png written)
```
