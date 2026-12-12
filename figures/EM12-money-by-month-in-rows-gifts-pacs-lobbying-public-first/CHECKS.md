# Checks

`build/check.py` reads the tables of `record/` with its own reader and tests: (1) each copied table has the SHA-256 and size `record/sources.tsv` gives; (2) the tables agree with themselves (in each month of the super PAC table and of the companies' PAC table the four together are the sum of the four; row 1's totals are the sums of its months; the super PAC table's months sum to its committees; the second picture's months are the sums of its lines, and its six filed lines are the super PAC table's Public First line); (3) the pages and the elements tables are what `build/build.py` makes, byte for byte; (4) every bar and line part carries the value of the cell it names, stands at that value on its row's one scale within one pixel of the picture, starts on its row's zero line, and in row 3 spans its quarter's three months; (5) every amount and share printed in a drawn text is one the reader makes from the tables, and none is a sum of two rows or of the two kinds of the second picture; (6) no drawn text says a sum or a word it refuses, and "more than" stands only in row 1's title (the headline of the entry EM11); (7) every amount in `LIMITS.md` and `REPRODUCE.md` is one the reader makes from the tables; (8) each month of row 2 and of the companies' PACs is the sum of the lines of its line table, each quarter of row 3 is the one report version with latest_version yes, and the table by committee holds one row an employer and committee id, each the sum of its lines; (9) `LIMITS.md` gives, twice, what political committees report receiving from Public First Action as the reader counts it in `record/public_first_action_gave.tsv`, and the two lines from an organization named for a company as their table holds them.

`build/build.py --render` tests the layout in the browser before it writes a picture: every text inside its box and the page, no two texts overlapping, no text over a bar or a line, no number broken across lines, no text under 20 pixels on the page of 1500 (40 on the picture), each bar and line read back from the page at its value within half a pixel. `build/reproduce.py` builds into a new folder and compares the files byte for byte.

What `build/check.py` printed:

```
check: 17 tables of record/, lines read 567 (super PACs), 2139 (the PACs), 37 report versions (lobbying), 128 drawn texts, 131 marks, 1086 printed forms made from the tables, 93 sums refused; settings headline=short, company_pac_row=out, row3_form=b, row4_place=apart
PASS
```

What `build/reproduce.py --chrome` printed (its build line cut to its verdict):

```
build: PASS
reproduce: figure.html the same, elements.tsv the same, figure_b.html the same, elements_b.tsv the same, figure.png the same, figure_b.png the same
PASS
```
