# Checks: the BH1 card, the senators who spoke at the Senate Banking hearing of Dec. 3, 2026, and three lines of gifts

No person has checked any of this. Each check below was made by a script of this folder, run in this folder, and gives the lines it printed.
No other check is claimed here. A scan of the 48 text files of this folder for local paths of a computer, names of working folders and
words of how the entry was made was run outside the folder, on these files, and found none.

## build/check.py

What it does: the tests its own first lines list, then planted faults, each of which its own test must refuse; the count is on its last
lines. The planted faults are of these kinds: a changed sum on the card, a changed record value, a missing base, the other senators' count
dropped from the head, a word of degree without the rate, a refused phrase about the company, a word of order or cause (in a drawn text and
in claims.tsv), a sum of the three lines under the company's name, a dropped name of those with no gift, an emphasis without a record row,
rows out of the record's order, a small sum drawn as nothing, a pronoun for a person, a manifest that lists the other, a changed date,
LIMITS.md not opening on the two gifts left out, a drawn text unlike elements.tsv, a quotation not in quotes.tsv, a claim on rows that do
not hold its facts, a speaker label planted for the member with none, an input table's changed sha256, more than 14 words of an outside
page (made-up words), a changed p-value in record.tsv, the card without the line of the exact test, that line with a changed p, that line
moved into the foot, an empty read_from_sha256 cell in record.tsv and in record/card_rows.tsv, and a p-value row that does not name
all_members_flags.tsv.

```
inputs: 19 items, 0 faults
recount: 233 items, 0 faults
spoke: 26 items, 0 faults
numbers: 100 items, 0 faults
base: 8 items, 0 faults
lines: 6 items, 0 faults
words: 20 items, 0 faults
none: 4 items, 0 faults
emphasis: 26 items, 0 faults
small: 72 items, 0 faults
pronouns: 20 items, 0 faults
manifest: 50 items, 0 faults
dates: 2 items, 0 faults
limits: 22 items, 0 faults
figure: 143 items, 0 faults
quotes: 3 items, 0 faults
claims: 59 items, 0 faults
exact: 9 items, 0 faults (the control, 23 of 23 beside 10 of 76: p = 4.83e-15)
readfrom: 242 items, 0 faults
pages: not tested (no folder of saved outside pages given; the entry quotes no outside page)
planted faults by test: numbers 1 of 1; recount 1 of 1; base 3 of 3; words 3 of 3; lines 1 of 1; none 1 of 1; emphasis 2 of 2; small 1 of 1; pronouns 1 of 1; manifest 1 of 1; dates 1 of 1; limits 1 of 1; figure 1 of 1; quotes 1 of 1; claims 1 of 1; spoke 1 of 1; inputs 1 of 1; pages 1 of 1; exact 4 of 4; readfrom 3 of 3
planted faults: 30 of 30 refused, each by its own test
check: PASS
```

The entry quotes no page of a news site or of another party; `build/check.py --pages <folder>` counts the words held from any saved
outside page given to it.

## build/reproduce.py

What it does: makes `record/`, `record.tsv`, `figure.html` and `figure.png` again in a new folder from this folder's held files,
`elements.tsv` and `build/`, and compares each with this folder's, byte for byte.

```
make_record: done (1037 caption segments; 23 of 24 members with a speaker label)
build: PASS (142 texts read back equal to elements.tsv, 24 rows (19 red, each on a record row with a gift), 7 bars at their shares, 71 unbreakable spans; smallest 22 px on the 1500 page; widest empty band 10 px; figure.png written)
reproduce: 31 of 31 files made again byte for byte (record/: 28, record.tsv, figure.html and figure.png)
reproduce: PASS
```

## build/build.py

What it tests each time it draws: every text at least 22 px on the 1500-pixel page; no text outside the margin; no two texts overlapping;
the head at most 3 lines; no break inside an unbreakable run; every drawn text read back from the page equal to its row of `elements.tsv`;
every red row on a member who spoke with a gift, and every such member red; each bar as long as its share of record rows; no empty band
over 90 px; the line of the exact test directly under the four bars, on one line, in type no smaller than the bars' labels. Its planted
faults are listed in its first lines.

```
build: PASS (142 texts read back equal to elements.tsv, 24 rows (19 red, each on a record row with a gift), 7 bars at their shares, 71 unbreakable spans; smallest 22 px on the 1500 page; widest empty band 10 px; figure.png written)
```
