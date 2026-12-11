# Checks: Lisa Blunt Rochester for Senate, the lines received and refunded (FEC-2023503)

No person has checked any of this. Each check below was made by a script of this folder, run in this folder, and gives the lines it printed.
No other check is claimed here.

## build/check.py

What it does: the tests its own first lines list (recount, numbers, statements, strip, names, cells, words, sixth, election, pronouns,
senator, stage, figure, quotes, limits, claims), then planted faults, each of which its own test must refuse; the count is on its last lines.

```
recount: 105 items, 0 faults
numbers: 79 items, 0 faults
statements: 261 items, 0 faults
strip: 5 items, 0 faults
names: 1899 items, 0 faults
cells: 457 items, 0 faults
words: 544 items, 0 faults
sixth: 247 items, 0 faults
election: 53 items, 0 faults
pronouns: 31 items, 0 faults
senator: 53 items, 0 faults
stage: 31 items, 0 faults
figure: 54 items, 0 faults
quotes: 10 items, 0 faults
limits: 3 items, 0 faults
claims: 35 items, 0 faults
planted faults by test: names 3 of 3; words 2 of 2; statements 6 of 6; strip 4 of 4; recount 2 of 2; sixth 2 of 2; cells 3 of 3; limits 5 of 5; quotes 2 of 2; election 1 of 1; pronouns 1 of 1; senator 1 of 1; stage 1 of 1; figure 1 of 1; claims 1 of 1; numbers 1 of 1
planted faults: 36 of 36 refused, each by its own test
check: PASS
```

## build/reproduce.py

What it does: draws the card again in a new folder from `elements.tsv`, `record.tsv` and `build/` alone, and compares `figure.html` and
`figure.png` with this folder's, byte for byte.

```
build: PASS (53 texts read back equal to elements.tsv, 10 marks on the days of the record rows, 282 squares (20 filled), 58 unbreakable spans; smallest 8.59 px at 560; foot 4 lines; figure.png written)
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## build/build.py

What it tests each time it draws: every text at least 8.5 px when the picture is shown 560 pixels wide; no text outside the margin; no two
texts overlapping; the title at most 4 lines; the foot at most 5 lines; no break inside an unbreakable run; every drawn text read back from
the page equal to its row of `elements.tsv`; each giver's two marks at the days of the record rows; one square for each of the
282 committees, 20 filled. Its planted faults are listed in its first lines.
