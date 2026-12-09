# Checks: H.R. 9925, the FRONTIER Act, in its own words, with its sponsor's row

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed. Each line was printed by the script named, run in this folder at its place in the repository. A check that no script of this folder makes is not claimed here, except where it says "made before this folder was written, by a script that is not in it".

## build/check.py

What it does: counts every counted row of `record.tsv` from the tables of `record/` and compares (the House members of Dec. 7, 2026, those with any gift, his amount and place, the first and his amount; his lines by kind of committee and the memo receipts of his joint fundraising committee; the Covered Subject Areas drawn; the cosponsors, those of the first day and the Democrats; the clients, the reports that say they opposed the bill and those that say they support it; the bills and issue areas of Anthropic's report); tests the drawn texts of `elements.tsv` against `record.tsv` and the labels' conditions (row 4 names the Secretary of Commerce and carries the finding in the order's line; row 5 opens Sec. 9(b) with its exception and draws the line on what Sec. 9(c) keeps), the headline's number of areas, row 4's last line opening with its section, the foot's sentence on lobbying reports, and the sums by kind of committee in `LIMITS.md`; tests that every quotation piece of three words or more in a drawn text equals a row of `quotes.tsv` byte for byte, that every such piece in `LIMITS.md` and `claims.tsv` stands in a row, and that `quotes.tsv` holds one row of The Record; scans `elements.tsv`, `LIMITS.md` and `claims.tsv` for a gift said to be "from Anthropic" and six refused words; tests that the texts of `figure.html` equal the drawn texts of `elements.tsv`, that it draws no raised or lowered numeral, and that `figure.png` is 3000 by 3000 pixels; then plants faults, each of which its own test must refuse.

```
recount: 22 items, 0 faults
strings: 20 items, 0 faults
quotes: 128 items, 0 faults
words: 3 items, 0 faults
figure: 31 items, 0 faults
planted faults: 26 of 26 refused, each by its own test
check: PASS
```

## build/check_claims.py

What it does: tests each row of `claims.tsv` (the sentences of the two texts that go with the card that carry a number, a name or a quotation) against `record.tsv`, `sources.tsv` and `quotes.tsv`: the ids it rests on exist; every number outside its quotation marks is a value it rests on; "second", "a third" and "a tenth" against the record; every quotation piece stands in a row of `quotes.tsv` from a source it rests on; a row resting on a post names the post's address and first words; a row that says Anthropic drafted or wrote the bill Sacks writes of rests on a post of Sacks's and on Dario Amodei's own post (X4), or says "Sacks says"; the same word scan; then planted faults.

```
claims: 33 sentences, 0 faults
planted faults: 8 of 8 refused
check_claims: PASS
```

## build/reproduce.py --chrome

```
build: wrote figure.html (31 texts); browser 158.0.8127.88; 31 texts measured, page content height 1500 of 1500, smallest read at 560 px 8.59 px, 19 runs kept on one line, 0 faults; figure.png 3000 by 3000
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It tests boxes, not ink: sizes at 560 pixels, columns, overlaps, lines, the runs kept on one line, the texts read back, the one large red text, and no line under the sponsor's row.

```
build: wrote figure.html (31 texts); browser 158.0.8127.88; 31 texts measured, page content height 1500 of 1500, smallest read at 560 px 8.59 px, 19 runs kept on one line, 0 faults
build: PASS
```

## Made before this folder was written, by a script that is not in it

- The quotations of `quotes.tsv` printed in `elements.tsv`, `LIMITS.md` and `claims.tsv` (93 rows) were each found word for word in a saved copy of the page its row names (the bill's text and XML, The Record's article, the lobbying reports' print pages, Anthropic's framework, the study's METHODS.md, the saved posts), by a script that is not in this folder; it printed 0 not found. The 35 rows printed only in `record/` are carried with their pages and places from the entry ME3-frontier-act-who-named-it, which found them in the print pages each row names in its column source_address (not all of them are in `sources.tsv`). No script of this folder opens a saved page.
- The ink of `figure.png` was measured by a script that is not in this folder: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower; and for every line within half its height of a drawn rule, the clear rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 60 text lines, 52 pairs judged, 7 across a drawn rule; fewest clear rows 6; 13 places where a line stands within half its height of a drawn rule, fewest clear rows there 11; threshold 60, minimum 6; 0 refused"
- Two tests on the picture's pixels, by a script that is not in this folder: no line between the sponsor's row and the row under it, and red only in the amount, the labels and the bars beside quotations. It printed: "no line under the gift row: ok (gift row foot at y 724, row 2 text at y 736: widest inked pixel row 0% of the width); control: FAILS as it must (gift row foot at y 724, row 2 text at y 736: widest inked pixel row 100% of the width)" and "red only where meant: ok (red pixels 117290, outside their boxes 0; red texts over 40 page pixels: ['r1.num']); control: FAILS as it must (red pixels 121290, outside their boxes 4000; red texts over 40 page pixels: ['r1.num'])"

## Not checked by a script

- Where the eye lands on the picture: seen by eye at 1200 and at 560 pixels wide and in full-size crops; no script tests it.
