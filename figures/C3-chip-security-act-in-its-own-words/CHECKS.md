# Checks: the Chip Security Act in its own words

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed. Each line was printed by the script named, run in this folder at its place in the repository. A check that no script of this folder makes is not claimed here, except where it says "made by a script that is not in this folder".

## build/check.py

Each fault it finds carries the name of its test; the lines it printed follow the list.

- Every row of `record.tsv` is either counted again or marked "an input" in its own words, never both and never neither (the line "record.tsv: ..." gives the numbers).
- Counted again from the bill's saved text: the bill's number, from the text's head line; its short title, from Sec. 1; who introduced it; the 180 days, the Secretary and the headings of Sec. 4 and 4(c).
- Counted again from `record/actions.tsv`: the day of introduction, the committee and the actions after that day of S. 1705; the day of introduction, the vote and its day, and the actions after the vote of H.R. 3447.
- Counted again from `record/related_bills.tsv`: H.R. 3447's number and short title, and that each bill's record marks the other a related bill.
- Counted again from `record/cosponsors_s1705.tsv`: the cosponsors, those on the day of introduction, the first and last day, those withdrawn, and those by party letter.
- Counted again from `record/clients_s1705.tsv`, by the rule of `LIMITS.md` point 9 applied again to every name as filed: the clients by each step of the rule, by client id, by name and by report; the joins of the second step; the near pairs and the count if they were one; whether Anthropic is among them; who files for them; the first quarter of naming.
- Counted again from `record/namings_s1705.tsv`: who files the reports filed for Anthropic, in which quarter and in how many activities.
- Not counted again, and marked an input: the sponsor as the bill record prints it; the newest action of the bill record as read, in both bills files; H.R. 3447's sponsor, committee reports, cosponsors and Congressional Budget Office cost estimate; the post's day and video length.
- Every quotation that `quotes.tsv` gives to the bill (source T1) is found in the bill's saved text, and row 2's two pieces in the order drawn.
- 11 of the 20 drawn texts are tested against `record.tsv` and the bill's text, as listed in the next five sentences.
- The kicker: its S. 1705, CHIP SECURITY ACT and R-AR, and its SEN. TOM COTTON, the name built from the sponsor as the record prints it.
- The headline: its "Tom Cotton's Chip Security Act", built from the sponsor and the short title; its 180 days; its Commerce Secretary.
- The sub-head: its S. 1705 and H.R. 3447, its days, its "no later step", its vote, its two committees, its "with a substitute text" and its "a related bill".
- The column: the quarters and firms of its first two texts, its count of clients and its "Anthropic among them", and (A), (B) and (C) of what is covered.
- The rows, the column and the foot: each piece quoted in the rows and the column found in the bill; row 1's lead-in inside the marks and its cut mark; the foot's day against the record's newest action.
- The other 9 drawn texts (the three section labels, the head of the rows, the column's two heads and the foot's three standing lines) are compared only with `figure.html`.
- Each quotation piece of three words or more in `LIMITS.md`, `claims.tsv` and `elements.tsv` stands in a row of `quotes.tsv` (in `LIMITS.md` and `claims.tsv`, a piece may also be the card's own drawn words, which then pass as the card's).
- Every source is cited, and every cited source is a row of `sources.tsv`.
- `elements.tsv`, `LIMITS.md` and `claims.tsv` are scanned for refused words, a gift whose giver is said to be Anthropic and "Anthropic's lobbying list".
- The texts of `figure.html` equal the drawn texts of `elements.tsv`, and it holds no other; no drawn text holds a dollar sign; `figure.png` is 3000 by 3000 pixels.
- Each planted fault changes one input in memory and names one test; it counts as refused only when that test itself finds a fault.

```
recount: 45 items, 0 faults
bill: 36 items, 0 faults
strings: 33 items, 0 faults
quotes: 51 items, 0 faults
sources: 20 items, 0 faults
words: 3 items, 0 faults
figure: 22 items, 0 faults
record.tsv: 57 rows; 44 recounted; 13 marked an input; 0 neither
drawn texts tested against record.tsv and the bill: 11 of 20; compared with figure.html only, 9: col.bill, r1.sec, r2.sec, r3.sec, side.head, side.dh, F.caution, F.nogift, F.notice
planted faults: 48 of 48 refused, each by its own test alone
check: PASS
```

## build/check_claims.py

- Each row of `claims.tsv` (one for every sentence of the three texts) rests on ids that are rows of `record.tsv` or `sources.tsv`.
- Every number outside quotation marks, in figures or in words, is a number of what the row rests on: a bill's number, a count, a vote, and a date (a month with its day, its year or both, the month as its number).
- The words one, first, second and third are not tested, nor a month that stands with neither a day nor a year.
- A row that rests on nothing prints no number, bill or quotation.
- Every quotation piece of two words or more stands in a row of `quotes.tsv` from a source the row rests on.
- The word scan: the refused words of `build/check.py`, a gift whose giver is said to be Anthropic, "Anthropic's lobbying list", and a word of order in time in a sentence that names a lobbying report and a step of a bill.
- Each planted fault names the test that must refuse it, and counts as refused only when that test itself finds a fault.

```
claims: 69 sentences, 0 faults
planted faults: 11 of 11 refused, each by its own test alone
check_claims: PASS
```

## build/reproduce.py --chrome

It draws the card again in a new folder and compares `figure.html` and `figure.png` with this folder's, byte for byte.

```
build: wrote figure.html (20 texts); browser 158.0.8127.88; 20 texts measured, page content height 1500 of 1500, headline 3 lines, sub-head 3, foot 4; the rows and the column 63.2% of the height; the column 40 px apart; smallest read at 560 px 8.59 px, 24 runs kept on one line, 0 faults; figure.png 3000 by 3000
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It tests boxes, not ink: sizes at 560 pixels, columns, overlaps, lines, the runs kept on one line, the texts read back, the bill's words the largest text after the headline, the column apart from the rows, no dollar sign.

```
build: wrote figure.html (20 texts); browser 158.0.8127.88; 20 texts measured, page content height 1500 of 1500, headline 3 lines, sub-head 3, foot 4; the rows and the column 63.2% of the height; the column 40 px apart; smallest read at 560 px 8.59 px, 24 runs kept on one line, 0 faults
build: PASS
```

## Made by a script that is not in this folder

- Every quotation that `quotes.tsv` gives to the bill was found again in a second copy of the same bill, the text layer of its PDF at congress.gov (https://www.congress.gov/119/bills/s1705/BILLS-119s1705is.pdf), with letters and digits compared; five planted quotations, each with one word changed or words the bill does not hold, were not found.
- The count of clients, 35, was made again from the published table of figures/MB1-chip-export-bills-map (`record/clients_by_bill.tsv`, its rows for S. 1705) by the same rule; a planted name that says it is another (AKA) was joined, and the fold without its company endings gave another count.
- The ink of `figure.png` was measured: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower; and for every line within half its height of a drawn rule, the clear rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 54 text lines, 52 pairs judged, 0 across a drawn rule; fewest clear rows 10; 0 places where a line stands within half its height of a drawn rule, fewest clear rows there none; threshold 60, minimum 6; 0 refused". Its control, the same page with row 1's quotation pushed 16 page pixels up against its label, printed: "ink: 54 text lines, 52 pairs judged, 0 across a drawn rule; fewest clear rows 4; 0 places where a line stands within half its height of a drawn rule, fewest clear rows there none; threshold 60, minimum 6; 1 refused".
- A scan of every text file of this folder for a local path, an identifier of the work, words about how the work was made, refused words, a gift said to come from the company and "Anthropic's lobbying list": it found none, and refused each planted line.

## Not checked by a script

- Where the eye lands first is not tested, beyond the sizes: the headline, then the bill's words.
