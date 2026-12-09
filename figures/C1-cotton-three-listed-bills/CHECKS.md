# Checks: Tom Cotton's three bills on the list of 34, beside his figure

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed. Each line was printed by the script named, run in this folder at its place in the repository. A check that no script of this folder makes is not claimed here, except where it says "made by a script that is not in this folder".

## build/check.py

What it does: counts the counted rows of `record.tsv` from the tables of `record/` and compares (the senators of Dec. 7, 2026, those with any gift, his amount and place and the figures 10th and 12th; the 34 bills, his three, the Senate and House bills among them; the 10 largest and how many sponsor a bill of the 34; the Senate sponsors of the 34 and the senators with a gift who sponsor none; the sponsors of Senate measures with AI in the title, with and without a gift, the measures by kind and the sponsors by bills alone; the clients whose reports name S. 1705: the client rule applied again to every name as filed, the clients by the rule, by client id and by name as filed, the near pairs and the reports; who names each of his bills, in which quarter; the days of the steps drawn). The 290 is not recounted here, and the table of Senate sponsors is an input: no script of this folder applies the title rule. It tests the numbers, days, bill numbers, titles and namings of 23 of the 37 drawn texts of `elements.tsv` against `record.tsv`, and the words "clients were not counted for the other two bills"; the seven step words and seven other texts are compared only with `figure.html`. It tests that each quotation piece of three words or more in `LIMITS.md`, `claims.tsv` and `sources.tsv` stands in a row of `quotes.tsv`; that every source is cited and every cited source is a row; scans `elements.tsv`, `LIMITS.md` and `claims.tsv` for a gift said to come from Anthropic and nine refused words; tests that the texts of `figure.html` equal the drawn texts of `elements.tsv` and that `figure.png` is 3000 by 3000 pixels; and plants faults, each of which its own test must refuse.

```
recount: 43 items, 0 faults
strings: 34 items, 0 faults
quotes: 9 items, 0 faults
sources: 20 items, 0 faults
words: 3 items, 0 faults
figure: 38 items, 0 faults
planted faults: 19 of 19 refused, each by its own test
check: PASS
```

## build/check_claims.py

What it does: tests each row of `claims.tsv` (one row for every sentence of the two texts) against `record.tsv`, `sources.tsv`, `quotes.tsv` and `record/s1705_client_names.tsv`: the ids it rests on exist; every date, bill number, dollar amount and other number outside quotation marks, in figures or in words, is a value it rests on (the words one, first, second and third are not tested); a sentence resting on nothing prints no number, date, bill or quotation; a client it names is a name as filed in the record and listed in its rests; every quotation piece stands in a row of `quotes.tsv` from a source it rests on; a row resting on a post names the post's address and first words; the word scan, words of order in time included, on every sentence, those that rest on nothing included; and planted faults.

```
claims: 45 sentences, 0 faults
planted faults: 16 of 16 refused
check_claims: PASS
```

## build/gift_split.py

What it does: makes his $106,000 by kind of committee from `record/cotton_gift_lines.tsv`, the shares his own committees report in memo receipts from `record/cotton_jfc_shares.tsv`, Anthropic's PAC and the lobbyists from `record/cotton_member_totals_row.tsv`, and his gift lines against the five days drawn; compares each with `record.tsv`; and plants faults.

```
split: 18 lines, $106000.00: campaign committee 11 lines $38500.00; joint fundraising committee 7 lines $67500.00; other kinds 0
shares in memo receipts: Cotton for Senate $21000.00, Republican Majority Fund $22000.00, together $43000.00; not in their filings on file $24500.00
not in the tile: Anthropic's PAC $2500.00; lobbyists named on Anthropic's filings $11500.00
days: 1 line on a drawn day (2026-05-20 3500.00 campaign committee); 4 of the 5 days drawn carry no line
record.tsv: 18 items, 0 faults
planted faults: 4 of 4 refused
gift_split: PASS
```

## build/reproduce.py --chrome

```
build: wrote figure.html (37 texts); browser 158.0.8127.88; 37 texts measured, page content height 1500 of 1500, headline 2 lines, sub-head 3, foot 4; the bills and the tile 68.3% of the height; the tile 56 px apart; smallest read at 560 px 8.59 px, 21 runs kept on one line, 0 faults; figure.png 3000 by 3000
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It tests boxes, not ink: sizes at 560 pixels, columns, overlaps, lines, the runs kept on one line, the texts read back, the one large red text, the tile apart from the bills, no date in the tile, and the dots and lines of each row.

```
build: wrote figure.html (37 texts); browser 158.0.8127.88; 37 texts measured, page content height 1500 of 1500, headline 2 lines, sub-head 3, foot 4; the bills and the tile 68.3% of the height; the tile 56 px apart; smallest read at 560 px 8.59 px, 21 runs kept on one line, 0 faults
build: PASS
```

## Made by a script that is not in this folder

- The quotations of `quotes.tsv` were found in the saved copies named in `sources.tsv` (the five lobbying reports' print pages, the saved post and the study's METHODS.md at the commit named), with white space and the post's curly apostrophes folded; no script of this folder opens a saved page.
- The ink of `figure.png` was measured: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower; and for every line within half its height of a drawn rule, the clear rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 51 text lines, 43 pairs judged, 6 across a drawn rule; fewest clear rows 7; 5 places where a line stands within half its height of a drawn rule, fewest clear rows there 32; threshold 60, minimum 6; 0 refused"
- Four tests on the picture's pixels and drawn texts, each with a planted control that failed. It printed:

```
the tile apart: ok (gap x 1830 to 1938, y 606 to 1526: 0 pixels off the paper); control: FAILS as it must (gap x 1830 to 1938, y 606 to 1526: 648 pixels off the paper)
red only in the tile: ok (red pixels 90745, outside the tile 0); control: FAILS as it must (red pixels 98745, outside the tile 8000)
no gift date: ok (9 dates drawn, each a bill step or a foot day, none in the tile); control: FAILS as it must (2 faults: a date outside a bill step or the foot, or in the tile)
the eye: the figure is the largest text: ok (largest text side.fig at 92 px; headline 54 px); control: FAILS as it must (largest text h1 at 120 px; headline 120 px)
picture test: PASS
```

- A scan of every text file of this folder, every drawn string and the two texts for a local path, an identifier of the work, words about how the work was made, words of motive or of order in time, and a gift said to come from the company, with planted cases that it refused. It printed:

```
WORD TEST: PASS
texts read: 1803 (drawn strings, entry lines, the two texts); hits: 0
```

## Not checked by a script

- Where the eye lands first is not tested, beyond the size of the figure against the headline.
