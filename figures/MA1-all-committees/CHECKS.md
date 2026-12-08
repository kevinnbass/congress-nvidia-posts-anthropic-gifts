# Checks: what was compared with what, by script, and the result

No person checked the figure or its tables. Every comparison below was made by script.

## Made by the scripts in this folder
- `python3 -I -B figures/MA1-all-committees/build/reproduce.py --out reproduced-ma1-checks --self-test` makes `members.tsv` from the study's member table and
  rebuilds the four count tables, `figure_record.tsv`, `elements.tsv` and the picture, and compares each byte for byte with the copy
  held here. It prints `PASS | picture (byte for byte): figure.png equals figures/MA1-all-committees/figure.png` and ends `REPRODUCED` with the build REPRODUCE.md names.
  Its planted faults (the list SELF_TESTS in `build/reproduce.py`), each counted as caught only when every step ran and a value the
  figure prints changed:
  1. one dollar added to the gifts of the first senator with a gift in a copy of data/committees/MA1-all-committees/members.tsv.
- `python3 -I -B figures/MA1-all-committees/build/check_claims.py` finds every number of each sentence of `claims.tsv` in the record rows it names, and
  every capitalised word after the claim's first in the record or the elements table. It prints `claims: PASS (17 claims)`.

## Made before this folder was written, by a script that is not in it
These were made with scripts that are not in this folder; a reader cannot repeat them from it. The
results are given as those scripts printed them.
- The seat rows, their match to the study's members and the committees' sums, recounted from the saved committee pages (the seats on
  each page, the match row by row, the sums of every committee and both chamber lines): `SUMMARY 11 OK, 0 DIFF`. On a copy with one
  gift and one match changed: `SUMMARY 9 OK, 2 DIFF`.
- The figure against the input tables, row by row for all 42 rows (rank, name, dollars rounded to the dollar, "N of M", share, the
  chamber's line), and measured in the picture itself: 42 bars, each bar's length its dollars on the scale the $1 million line gives
  (largest difference 1.74 px); the bars past the line are the six rows over $1,000,000; each dot at its committee's share (largest
  difference 0.71 points); each tick at its own chamber's share. `SUMMARY 85 OK, 1 DIFF`: the one DIFF is that script's own list of
  allowed amounts, which lacked the footnote's sum, $1,216,399.
- Every saved page's sha256 equals its row in `sources.tsv`, every row of `data/committees/MA1-all-committees/seats.tsv` names the sha256 of the page it was read
  from, and the words of `data/committees/MA1-all-committees/chamber_changes.tsv` are found in the saved pages: `pages 85, seat rows 1317, findings 0`.

## Not compared
The study's gift column is taken as published. The rosters are one reading of each page on one day; no page was read twice. The House's
joint committees' other pages (Taxation, Library, Printing) print no names, and the House side of the Joint Economic Committee prints
names without states, so the House sides of the joint committees are in no count.
The House's line is not read from a page: it is the study's 433 House members less the two the Clerk's page of vacancies and
changes shows gone from the House (Jimmy Gomez and Kevin Hern), 431 members; the Clerk's list of members was saved, but no row
here was read from it. Of the 431, 424 are matched to a seat row of a committee page read here; 7 are matched to none: Katherine M. Clark, Hakeem S. Jeffries, Mike Johnson, Nancy Pelosi, Steve Scalise, Victoria Spartz (printed on the Joint Economic Committee's page without a state), Aisha Wahab.
