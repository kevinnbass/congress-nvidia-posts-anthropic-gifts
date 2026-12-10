# Checks: the TRACE Act's two sponsors

No person has checked any of this. Each check below was made by a script of this folder; each says which, and the lines it printed.

## build/check.py

Counts the numbers of `record.tsv` from the tables of `record/` (the gifts, people, dates, committees and places of the two members; the House members with a gift; the namings and clients of H.R. 5885), builds the drawn strings from those counts and compares; tests the line of `LIMITS.md` on Nvidia against the two rows of `record/member_totals_rows.tsv`, the quotations against `quotes.tsv`, the words, the texts of `figure.html` and the size of `figure.png`; plants faults.

A further test of words is made when this folder is added to the repository, by a check that is not a script of this folder.

```
recount: 34 items, 0 faults
strings: 51 items, 0 faults
limits: 4 items, 0 faults
quotes: 17 items, 0 faults
words: 18 items, 0 faults
figure: 37 items, 0 faults
planted faults: 17 of 17 refused, each by its own test
check: PASS
```

## build/check_claims.py

Tests every sentence of the two texts: numbers against `record.tsv`, quotations against `quotes.tsv`; plants faults.

```
claims: 43 sentences, 0 faults
planted faults: 7 of 7 refused
check_claims: PASS
```

## build/build.py --measure

The picture's layout, in the browser.

```
build: browser 158.0.8127.88; 36 texts and 13 blocks measured; smallest text 8.59 px at 560; 0 faults
build: PASS
```

## build/reproduce.py --chrome

```
build: browser 158.0.8127.88; 36 texts and 13 blocks measured; smallest text 8.59 px at 560; 0 faults; figure.png 3000 by 3000
build: PASS
reproduce: 2 of 2 files made again byte for byte
reproduce: PASS
```

## Not made by a script of this folder

The quotations were found in the saved copies of the pages named in `sources.tsv`, with curly quotation marks and apostrophes made straight; no script here opens a saved page. The two posts were read in saved copies of their text. That no lobbying report on file names the bill was found by a search of the filings on the public list; it is not tested here.
