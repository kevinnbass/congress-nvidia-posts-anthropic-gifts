# Checks: the average given per donor, 13 technology companies

No person has checked any of this. The runs below were made on 2026-12-17 between 22:42:29 and 22:42:52 UTC with Python 3.14.4, from the root of a copy of the repository (its files without the version history), with this folder placed at `figures/EM13-average-given-per-donor-thirteen-companies/`. Nothing else in the copy was changed. Each block is the run's own output; the last line of each gives its exit code.

## Runs 1 and 2: `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py`

Both printed the same lines, and after each `record/averages.tsv` had sha256 `7fe8f3aae16e230885270cd88cbd82046af9333314418cbcc23b954b2e64ea84`, the same as the table in this folder.

```
basis main: Anthropic average 77134.69; pooled 12 average 533.54; ratio 144.57
  pooled 11 without OpenAI 6819128.26 over 13329 donors, average 511.60, ratio 150.77
  pooled 12 leaving out lines of givers in the main Anthropic count: 7014378.89 over 13398 donors, average 523.54, ratio 147.33
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 510.73, ratio 139.90
basis second: Anthropic average 77134.69; pooled 12 average 531.30; ratio 145.18
  pooled 11 without OpenAI 6788622.88 over 13328 donors, average 509.35, ratio 151.44
  pooled 12 leaving out lines of givers in the main Anthropic count: 6983873.51 over 13397 donors, average 521.30, ratio 147.97
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 508.49, ratio 140.51
checks: input sha256 9 of 9; correction rows found, and it changes no row of OpenAI, Qualcomm or Micron; open row found once and its same-day refund in BR1; dollars by donor = dollars by member for 13 companies on 2 bases; pooled rows add up
wrote record/averages.tsv (sha256 7fe8f3aae16e230885270cd88cbd82046af9333314418cbcc23b954b2e64ea84)
run1 exit=0
```

## Run 3: `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py --check`

```
basis main: Anthropic average 77134.69; pooled 12 average 533.54; ratio 144.57
  pooled 11 without OpenAI 6819128.26 over 13329 donors, average 511.60, ratio 150.77
  pooled 12 leaving out lines of givers in the main Anthropic count: 7014378.89 over 13398 donors, average 523.54, ratio 147.33
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 510.73, ratio 139.90
basis second: Anthropic average 77134.69; pooled 12 average 531.30; ratio 145.18
  pooled 11 without OpenAI 6788622.88 over 13328 donors, average 509.35, ratio 151.44
  pooled 12 leaving out lines of givers in the main Anthropic count: 6983873.51 over 13397 donors, average 521.30, ratio 147.97
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 508.49, ratio 140.51
checks: input sha256 9 of 9; correction rows found, and it changes no row of OpenAI, Qualcomm or Micron; open row found once and its same-day refund in BR1; dollars by donor = dollars by member for 13 companies on 2 bases; pooled rows add up
check: record/averages.tsv equals the remade table byte for byte (sha256 7fe8f3aae16e230885270cd88cbd82046af9333314418cbcc23b954b2e64ea84)
check: PASS
run3 exit=0
```

## The planted error: `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py --check --plant-error`

$1.00 is added to one Anthropic line in the tally by donor only. The run must fail.

```
CHECK FAILED: anthropic: dollars by donor 7404931.40 != dollars by member 7404930.40
planted exit=1
```

## Controls

A line `x` appended to `record/averages.tsv` in the copy, then `--check` (the table was then copied back from this folder, and `--check` passed again with exit code 0):

```
basis main: Anthropic average 77134.69; pooled 12 average 533.54; ratio 144.57
  pooled 11 without OpenAI 6819128.26 over 13329 donors, average 511.60, ratio 150.77
  pooled 12 leaving out lines of givers in the main Anthropic count: 7014378.89 over 13398 donors, average 523.54, ratio 147.33
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 510.73, ratio 139.90
basis second: Anthropic average 77134.69; pooled 12 average 531.30; ratio 145.18
  pooled 11 without OpenAI 6788622.88 over 13328 donors, average 509.35, ratio 151.44
  pooled 12 leaving out lines of givers in the main Anthropic count: 6983873.51 over 13397 donors, average 521.30, ratio 147.97
  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: Anthropic 130, 545833.33; the 12 together 900, 305672.33
  with every such extra line taken off the dollars (donors unchanged): Anthropic average 71448.93, pooled 12 508.49, ratio 140.51
checks: input sha256 9 of 9; correction rows found, and it changes no row of OpenAI, Qualcomm or Micron; open row found once and its same-day refund in BR1; dollars by donor = dollars by member for 13 companies on 2 bases; pooled rows add up
DIFFERS at line 30:
  record: x
  remade: (none)
check: FAIL
control exit=1
```

`--check` run from outside the repository's root:

```
CHECK FAILED: data/controls/employee_lines/part-01.tsv not found: run from the repository root
wrongdir exit=1
```

## The numbers the task set

The main basis had to give Anthropic $7,404,930.40 over 96 donors, $77,134.69; the other 12 pooled $7,150,978.89 over 13,403 donors, $533.54; ratio 144.57. The second basis had to give a pooled $7,120,473.51 over 13,402 donors, $531.30, and a ratio of 145.18. The runs gave all of these (rows `main` and `second` of `record/averages.tsv` and the lines above).
