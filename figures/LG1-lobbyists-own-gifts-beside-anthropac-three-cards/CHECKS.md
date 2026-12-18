# Checks

No person has checked any of this. The commands of REPRODUCE.md printed these lines when the entry was made.

## The assertion of the owner's point 4

OP1's next company after Anthropic on row 1 is Qualcomm (+23.22), and Qualcomm is one of the 16 companies of the like-for-like count on row 2: asserted by `build/make_record.py` from `record/op1_card_rows.tsv` and `record/c2_first_count.tsv` (the line "OWNER_1 point 4" below).

## Copying the record

```
gather: 19 items; 311 pages match their sha256; originals.tsv in 187 folders for 311 page files, 0 without an address; the 2025 export in 4 parts, the largest 4655298 bytes, joined sha256 fa9cdf6f53362a964d9e831433dd9b319b8b39ac5e29b2383a162ff6999b0cdf
```

## build/make_record.py

```
ok   OP1 card rows: 16 ranked companies: 16
ok   OP1 anthropic: card row equals its corrected cell
ok   OP1 qualcomm: card row equals its corrected cell
ok   OP1 microsoft: card row equals its corrected cell
ok   OP1 meta: card row equals its corrected cell
ok   OP1 google: card row equals its corrected cell
ok   OP1 goldman_sachs: card row equals its corrected cell
ok   OP1 comcast: card row equals its corrected cell
ok   OP1 broadcom: card row equals its corrected cell
ok   OP1 amazon: card row equals its corrected cell
ok   OP1 jpmorgan_chase: card row equals its corrected cell
ok   OP1 intel: card row equals its corrected cell
ok   OP1 lockheed_martin: card row equals its corrected cell
ok   OP1 boeing: card row equals its corrected cell
ok   OP1 att: card row equals its corrected cell
ok   OP1 pfizer: card row equals its corrected cell
ok   OP1 walmart: card row equals its corrected cell
ok   row 1: AnthroPAC first, +55: 55.0126
ok   row 1: the next is Qualcomm, +23: 23.2249
ok   row 2: 16 companies: 16
ok   row 1 and row 2 stand on the same 16 companies
ok   OWNER_1 point 4: OP1's next company after Anthropic (Qualcomm) is one of the 16 of the like-for-like count
ok   row 2: AnthroPAC 61 of 87 against 126 of 446, gap 41.86
ok   row 2: AnthroPAC second, behind Pfizer: 2
ok   row 2: lowest Boeing +25, highest Pfizer +42, AnthroPAC +42
ok   row 2: the public table and the like-for-like count both print +42: ('42.09', '41.86')
ok   recount: 16 companies, AnthroPAC second behind Pfizer, +41
ok   three kinds, the 87: 55, 18, 6, 8: [55, 18, 6, 8]
ok   three kinds, the 446: 50, 85, 75, 236 (gifts from Jan. 1, 2025): [50, 85, 75, 236]
ok   three kinds recounted from per_member.tsv
ok   79 of 87 and 210 of 446 got either
ok   main statistic: 61 of 87 against 125 of 446
ok   main statistic recounted from per_member.tsv
ok   Qualcomm 21 of 28 against 165 of 505
ok   Amazon's largest 87: 63 of 88 against 123 of 445
ok   the lobbyists: 29, of them 28 at 9 outside firms and 1 in-house: (29, 28, 9)
ok   the lobbyists table: first date Jan. 1, 2025 or later, last June 30, 2026
ok   card 2's support line is the first part of card 3's ruled second title sentence, and 21 of 28 against 165 of 505 print 75% against 33%
ok   ruling 1: card 1's foot adds the owner's words after "one on Anthropic's staff", cards 2 and 3 keep theirs
ok   point D: the Sources sentence ends the foot of all three cards, once each
ok   printed row 2 words equal the table
ok   printed +42 on row 2 equals the table
make_record: 42 checks, 0 failed; elements.tsv written (99 rows)
```

## build/build.py

```
tie r1.lab.a (own tick r1.t01): number centre x 2618.6 px, own tick 2618.6 px, nearest other tick r1.t02 1225.6 px away: margin 1225.6 px (at least 25); leader line starts at the number: True; ends on its own tick: True; touches no other tick: TIED
tie r1.lab.next (own tick r1.t02): number centre x 1393.0 px, own tick 1393.0 px, nearest other tick r1.t03 78.1 px away: margin 78.1 px (at least 25); leader line starts at the number: True; ends on its own tick: True; touches no other tick: TIED
tie r2.lab.a (own tick r2.t02): number centre x 2111.5 px, own tick 2111.5 px, nearest other tick r2.t01 11.6 px away: margin 11.6 px (under 25); leader line starts at the number: True; ends on its own tick: True; touches no other tick: TIED
tie r2.lab.first (own tick r2.t01): number centre x 2123.1 px, own tick 2123.1 px, nearest other tick r2.t02 11.6 px away: margin 11.6 px (under 25); leader line starts at the number: True; ends on its own tick: True; touches no other tick: TIED
build 1: PASS (18 texts read back, 32 marks, 4 leader lines; at 390 pixels wide the smallest text is 9.10 px: axis, counted, foot, r1, r2; figure_1.png written)
build 2: PASS (21 texts read back, 8 marks, 0 leader lines; at 390 pixels wide the smallest text is 9.10 px: counted, foot; figure_2.png written)
build 3: PASS (14 texts read back, 6 marks, 0 leader lines; at 390 pixels wide the smallest text is 9.10 px: counted, foot; figure_3.png written)
```

## build/check.py

```
check: make_record.py from record/ alone: exit 0 (make_record: 42 checks, 0 failed; elements.tsv written (99 rows)); elements.tsv made again equal to the entry's, byte for byte
check: plant number, a printed number that is not the table's (+43 for +42 on row 2 of card 1): exit 1 (refused; make_record: 2 checks failed; elements.tsv not written)
check: plant place, a printed place that is not the table's (third for second): exit 1 (refused; make_record: 1 checks failed; elements.tsv not written)
check: record/pages: 311 of 311 saved lda.gov answers match their sha256 in manifest.tsv
check: PASS
```

## build/compare_c2.py

Prints `record/compare_c2.out` again, line for line.
