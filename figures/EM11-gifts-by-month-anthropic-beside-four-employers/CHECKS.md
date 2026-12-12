# Checks: gifts by month, Anthropic beside four other employers, on the corrected lines

No person has checked any of this. Each block below was printed by the script named, run in this folder in a copy of the repository's layout: this folder at `figures/EM11-gifts-by-month-anthropic-beside-four-employers/`, beside `figures/SD6-same-day-employer-bars/` and `figures/BR1-blunt-rochester-campaign-refunds/`, with the study's `data/` two levels up.

## build/check.py

What it does (its own head):

Tests this folder against the study's tables and against itself. Reads only; prints a last line PASS or FAIL.
1. Counts every row of record/months.tsv, record/totals.tsv, record/every_line_count.tsv and record/employers_on_the_rule.tsv,
   and the recipient committees of each month, again by its own code: it reads the line files with Python's csv module,
   takes the rows of lines_went.tsv out and puts those of lines_came.tsv in, sums each member's lines with Python's Decimal, leaves out
   a member whose net from an employer is at or below zero, and only then sums the members (by month and in total).
2. Tests record/open_row.tsv: the one line taken out is among the lines once, and the published entry BR1 holds its receipt line and
   its refund line of the same day and amount.
3. Reads the bars from figure.html's drawing: each bar's value is its month's value in record/months.tsv, each bar starts on the axis at
   0 and is as tall as its value on the axis's scale; the red bars are Anthropic's and no other; one bracket is drawn, under the
   October and November 2026 bars and no other, and its note mark.octnov is drawn.
   Tests the margin of Amazon above JPMorgan Chase in record/cells.tsv against the recount of every employer, and the givers of the
   four together in record/cells.tsv (a giver: a name, column giver_id, under one employer, on gift lines) against the recount.
4. Tests that elements.tsv is record/strings.tsv filled from record/cells.tsv, and that a value is printed above every Anthropic bar of
   more than $500,000 and above September 2026, and above no other.
5. Finds every number written in digits in elements.tsv and LIMITS.md among the values of the record, or in the list of exceptions
   typed below, each with its reason.
6. Tests every sentence of claims.tsv: each number written in digits is a value of the cells it rests on, and each sentence whose
   words carry a comparison or a share is tested against the record by its own rule (CLAIM_TESTS below).
7. Plants faults, each of which must be rejected.

The faults it plants, as its code lists them:

- a month of months.tsv moved by a cent
- a total of totals.tsv moved by a cent
- a bar drawn 20 pixels taller
- a bar given another month's value
- a printed value changed by a dollar
- the legend shortened
- a number of the foot changed
- a value left off a bar over $500,000
- a month's recipient committees moved by one
- a row of the every-line count moved by a cent
- the margin of Amazon above JPMorgan Chase moved by a cent
- the names under two of the four moved by one
- a PACs figure with no row in the record written into LIMITS.md
- the bracket left off
- the bracket stretched over September
- a number in LIMITS.md that the record lacks
- a number of a sentence of claims.tsv changed
- a comparison that fails its rule

```
check: 276 month rows (net dollars and recipient committees), 12 total rows, 144 rows of the every-line count and 21 employers counted again member by member, the margin of Amazon above JPMorgan Chase, the givers of the four together, the open row, the bracket, 46 bars against the record, 47 elements against the strings, the numbers of elements.tsv and LIMITS.md, 19 sentences of claims.tsv: 0 faults
planted faults: 18 of 18 rejected
check: PASS
```

## build/reproduce.py --out <new folder> --chrome <the browser>

It runs steps 1 and 2 of REPRODUCE.md into a new folder and compares the eight tables of `record/` that `build/count.py` writes, `figure.html`, `elements.tsv` and `figure.png` with this folder's, byte for byte.

```
reproduce: 11 of 11 files made again byte for byte
reproduce: PASS
```

## Made before this folder was written, by a script that is not in it

The text of the folder was tested for local paths, working names and refused words by a script outside it, with a planted fault of each kind; it found none.
